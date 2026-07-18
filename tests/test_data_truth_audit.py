from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from headroom.audit.data_truth import (
    TruthState,
    build_data_truth_report,
    classify_token_row,
)


def _write_captures(
    root: Path,
    rows: list[dict[str, object]],
    *,
    invalid_headline: bool,
    malformed_line: bool = False,
) -> tuple[Path, Path, Path]:
    jsonl = root / "copied-ledger.jsonl"
    lines = [json.dumps(row, sort_keys=True) for row in rows]
    if malformed_line:
        lines.append("{malformed")
    jsonl.write_text("\n".join(lines) + "\n", encoding="utf-8")

    valid_rows = [row for row in rows if classify_token_row(row)["coverage"] == "valid"]
    optimized = sum(int(row["input_tokens_optimized"]) for row in valid_rows)
    output = sum(int(row.get("output_tokens", 0)) for row in valid_rows)
    saved = sum(int(row["tokens_saved"]) for row in valid_rows)
    stats = {
        "requests": {"total": len(rows)},
        "tokens": {
            "input": optimized,
            "output": output,
            "proxy_compression_saved": saved,
        },
        "cost": {"compression_savings_usd": 1.25},
        "summary": {
            "compression": {
                "avg_compression_pct": 3200.0 if invalid_headline else 35.0,
                "best_compression_pct": 754100.0 if invalid_headline else 35.0,
            }
        },
        "recent_requests": [
            {
                "request_messages": "PROMPT_MARKER_MUST_NOT_PUBLISH",
                "authorization": "SECRET_MARKER_MUST_NOT_PUBLISH",
            }
        ],
    }
    stats_path = root / "stats.json"
    stats_path.write_text(json.dumps(stats), encoding="utf-8")

    metrics_path = root / "metrics.txt"
    metrics_path.write_text(
        "\n".join(
            [
                f"headroom_requests_total {len(rows)}",
                f"headroom_tokens_input_total {optimized}",
                f"headroom_tokens_output_total {output}",
                f"headroom_tokens_saved_total {saved}",
                "headroom_requests_failed_total 0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return jsonl, stats_path, metrics_path


def _valid_row() -> dict[str, object]:
    return {
        "input_tokens_original": 1000,
        "input_tokens_optimized": 650,
        "output_tokens": 20,
        "tokens_saved": 350,
        "savings_percent": 35.0,
        "request_messages": "PROMPT_MARKER_MUST_NOT_PUBLISH",
        "api_key": "SECRET_MARKER_MUST_NOT_PUBLISH",
    }


@pytest.mark.parametrize(
    ("row", "state", "coverage"),
    [
        (_valid_row(), TruthState.MEASURED.value, "valid"),
        ({}, TruthState.UNAVAILABLE.value, "missing"),
        ({"input_tokens_original": 10}, TruthState.UNAVAILABLE.value, "partial"),
        (
            {
                "input_tokens_original": 0,
                "input_tokens_optimized": 0,
                "tokens_saved": 0,
                "savings_percent": 0.0,
            },
            TruthState.MEASURED.value,
            "valid",
        ),
        (
            {
                "input_tokens_original": 3,
                "input_tokens_optimized": 0,
                "tokens_saved": 22623,
                "savings_percent": 754100.0,
            },
            TruthState.INVALID.value,
            "invalid",
        ),
    ],
)
def test_truth_state_classification(
    row: dict[str, object],
    state: str,
    coverage: str,
) -> None:
    result = classify_token_row(row)
    assert result["state"] == state
    assert result["coverage"] == coverage
    if row.get("input_tokens_original") == 0:
        assert result["percent"] == {
            "state": TruthState.UNAVAILABLE.value,
            "value": None,
        }


def test_streaming_audit_quarantines_invalid_rows_and_never_publishes_content(
    tmp_path: Path,
) -> None:
    rows = [
        _valid_row(),
        {
            "input_tokens_original": 0,
            "input_tokens_optimized": 0,
            "output_tokens": 0,
            "tokens_saved": 0,
            "savings_percent": 0.0,
        },
        {"provider": "openai"},
        {"input_tokens_original": 10, "tokens_saved": 2},
        {
            "input_tokens_original": 3,
            "input_tokens_optimized": 0,
            "tokens_saved": 22623,
            "savings_percent": 754100.0,
        },
    ]
    jsonl, stats, metrics = _write_captures(
        tmp_path,
        rows,
        invalid_headline=True,
        malformed_line=True,
    )
    before = {
        path: (path.stat().st_mtime_ns, path.read_bytes()) for path in (jsonl, stats, metrics)
    }

    report = build_data_truth_report(
        jsonl,
        stats,
        metrics,
        installed_version="0.31.0",
        source_revision="0.32.0@bd5dd9e4",
        same_window=True,
    )

    assert report["raw_jsonl"]["coverage"] == {
        "total": 5,
        "valid": 2,
        "invalid": 1,
        "missing": 1,
        "partial": 1,
        "zero_denominator": 1,
    }
    assert report["raw_jsonl"]["trusted_aggregates"]["tokens_saved"]["value"] == 350
    assert report["raw_jsonl"]["source"]["parse_errors"] == 1
    assert report["stats"]["headline"]["state"] == TruthState.INVALID.value
    assert report["headline"] == {
        "state": TruthState.INVALID.value,
        "value": None,
        "reason": "invalid_or_unreconciled_token_accounting",
    }
    serialized = json.dumps(report, sort_keys=True)
    assert "PROMPT_MARKER_MUST_NOT_PUBLISH" not in serialized
    assert "SECRET_MARKER_MUST_NOT_PUBLISH" not in serialized
    assert report["privacy"]["raw_prompts_published"] is False
    for path, (mtime_ns, payload) in before.items():
        assert path.stat().st_mtime_ns == mtime_ns
        assert path.read_bytes() == payload
    assert report["raw_jsonl"]["source"]["sha256"] == hashlib.sha256(before[jsonl][1]).hexdigest()


def test_equivalent_captures_reconcile_exactly(tmp_path: Path) -> None:
    jsonl, stats, metrics = _write_captures(
        tmp_path,
        [_valid_row()],
        invalid_headline=False,
    )

    report = build_data_truth_report(
        jsonl,
        stats,
        metrics,
        installed_version="0.31.0",
        source_revision="0.32.0@bd5dd9e4",
        same_window=True,
    )

    assert all(item["reconciled"] for item in report["reconciliation"])
    assert all(item["state"] == TruthState.DERIVED.value for item in report["reconciliation"])
    assert report["headline"] == {
        "state": TruthState.DERIVED.value,
        "value": 35.0,
        "reason": "trusted_valid_rows_only",
    }


def test_reconciliation_fails_closed_without_equivalent_window(tmp_path: Path) -> None:
    jsonl, stats, metrics = _write_captures(
        tmp_path,
        [_valid_row()],
        invalid_headline=False,
    )

    report = build_data_truth_report(
        jsonl,
        stats,
        metrics,
        installed_version="0.31.0",
        source_revision="0.32.0@bd5dd9e4",
    )

    assert all(item["reconciled"] is False for item in report["reconciliation"])
    assert all(
        item["reason"] == "window_not_declared_equivalent" for item in report["reconciliation"]
    )
