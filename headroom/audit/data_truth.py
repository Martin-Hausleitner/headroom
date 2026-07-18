from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from argparse import ArgumentParser
from enum import Enum
from pathlib import Path
from typing import Any


class TruthState(str, Enum):
    MEASURED = "MEASURED"
    DERIVED = "DERIVED"
    ESTIMATED = "ESTIMATED"
    UNAVAILABLE = "UNAVAILABLE"
    INVALID = "INVALID"


_TOKEN_FIELDS = (
    "input_tokens_original",
    "input_tokens_optimized",
    "tokens_saved",
    "savings_percent",
)
_PROMETHEUS_SAMPLE = re.compile(
    r"^([a-zA-Z_:][a-zA-Z0-9_:]*)(?:\{[^}]*\})?\s+"
    r"([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)$"
)


def _number(value: Any) -> int | float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    if not math.isfinite(float(value)):
        return None
    return value


def _token_integer(value: Any) -> int | None:
    number = _number(value)
    if number is None or not float(number).is_integer():
        return None
    return int(number)


def classify_token_row(row: dict[str, Any]) -> dict[str, Any]:
    present = [field in row and row[field] is not None for field in _TOKEN_FIELDS]
    if not any(present):
        return {"state": TruthState.UNAVAILABLE.value, "coverage": "missing"}
    if not all(present):
        return {"state": TruthState.UNAVAILABLE.value, "coverage": "partial"}

    original = _token_integer(row["input_tokens_original"])
    optimized = _token_integer(row["input_tokens_optimized"])
    saved = _token_integer(row["tokens_saved"])
    savings_percent = _number(row["savings_percent"])
    if None in (original, optimized, saved, savings_percent):
        return {"state": TruthState.INVALID.value, "coverage": "invalid"}

    assert original is not None
    assert optimized is not None
    assert saved is not None
    assert savings_percent is not None
    expected_percent = saved / original * 100 if original > 0 else 0.0
    valid = (
        original >= 0
        and optimized >= 0
        and 0 <= saved <= original
        and optimized == original - saved
        and math.isclose(
            float(savings_percent),
            expected_percent,
            rel_tol=0.0,
            abs_tol=0.05,
        )
    )
    if not valid:
        return {"state": TruthState.INVALID.value, "coverage": "invalid"}

    percent: dict[str, Any] = {
        "state": TruthState.DERIVED.value,
        "value": round(expected_percent, 6),
    }
    if original == 0:
        percent = {"state": TruthState.UNAVAILABLE.value, "value": None}
    return {
        "state": TruthState.MEASURED.value,
        "coverage": "valid",
        "original": original,
        "optimized": optimized,
        "saved": saved,
        "output": _token_integer(row.get("output_tokens")),
        "percent": percent,
        "zero_denominator": original == 0,
    }


def audit_jsonl_copy(path: Path) -> dict[str, Any]:
    before = path.stat()
    digest = hashlib.sha256()
    byte_count = 0
    line_count = 0
    parse_errors = 0
    coverage = {
        "total": 0,
        "valid": 0,
        "invalid": 0,
        "missing": 0,
        "partial": 0,
        "zero_denominator": 0,
    }
    aggregates = {
        "input_tokens_original": 0,
        "input_tokens_optimized": 0,
        "output_tokens": 0,
        "tokens_saved": 0,
    }

    with path.open("rb") as source:
        for raw_line in source:
            digest.update(raw_line)
            byte_count += len(raw_line)
            line_count += 1
            try:
                row = json.loads(raw_line)
            except (json.JSONDecodeError, UnicodeDecodeError):
                parse_errors += 1
                continue
            if not isinstance(row, dict):
                parse_errors += 1
                continue
            coverage["total"] += 1
            classified = classify_token_row(row)
            category = str(classified["coverage"])
            coverage[category] += 1
            if category != "valid":
                continue
            if classified["zero_denominator"]:
                coverage["zero_denominator"] += 1
            aggregates["input_tokens_original"] += classified["original"]
            aggregates["input_tokens_optimized"] += classified["optimized"]
            aggregates["tokens_saved"] += classified["saved"]
            output_tokens = classified["output"]
            if output_tokens is not None:
                aggregates["output_tokens"] += output_tokens

    after = path.stat()
    if (
        before.st_size != after.st_size
        or before.st_mtime_ns != after.st_mtime_ns
        or before.st_ino != after.st_ino
    ):
        raise RuntimeError("JSONL source changed during read-only audit")

    original_total = aggregates["input_tokens_original"]
    percent: dict[str, Any] = {
        "state": TruthState.UNAVAILABLE.value,
        "value": None,
    }
    if original_total > 0:
        percent = {
            "state": TruthState.DERIVED.value,
            "value": round(aggregates["tokens_saved"] / original_total * 100, 6),
        }
    return {
        "source": {
            "name": path.name,
            "bytes": byte_count,
            "sha256": digest.hexdigest(),
            "mtime_ns": before.st_mtime_ns,
            "lines": line_count,
            "parse_errors": parse_errors,
        },
        "coverage": coverage,
        "trusted_aggregates": {
            key: {"state": TruthState.DERIVED.value, "value": value}
            for key, value in aggregates.items()
        },
        "trusted_savings_percent": percent,
    }


def _read_capture(path: Path) -> tuple[bytes, dict[str, Any]]:
    before = path.stat()
    payload = path.read_bytes()
    after = path.stat()
    if (
        before.st_size != after.st_size
        or before.st_mtime_ns != after.st_mtime_ns
        or before.st_ino != after.st_ino
    ):
        raise RuntimeError(f"capture changed during audit: {path.name}")
    return payload, {
        "name": path.name,
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "mtime_ns": before.st_mtime_ns,
    }


def _nested(data: Any, dotted_path: str) -> Any:
    current = data
    for part in dotted_path.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def _first_number(data: dict[str, Any], paths: tuple[str, ...]) -> int | float | None:
    for path in paths:
        value = _number(_nested(data, path))
        if value is not None:
            return value
    return None


def audit_stats_capture(path: Path) -> dict[str, Any]:
    payload, source = _read_capture(path)
    try:
        parsed = json.loads(payload)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {
            "source": source,
            "state": TruthState.INVALID.value,
            "metrics": {},
            "headline": {"state": TruthState.INVALID.value, "value": None},
        }
    if not isinstance(parsed, dict):
        return {
            "source": source,
            "state": TruthState.INVALID.value,
            "metrics": {},
            "headline": {"state": TruthState.INVALID.value, "value": None},
        }

    metric_paths = {
        "requests": ("requests.total", "summary.api_requests"),
        "input_tokens_optimized": ("tokens.input",),
        "output_tokens": ("tokens.output",),
        "tokens_saved": (
            "tokens.proxy_compression_saved",
            "summary.compression.total_tokens_removed",
        ),
        "estimated_compression_savings_usd": (
            "cost.compression_savings_usd",
            "summary.cost.breakdown.compression_savings_usd",
        ),
    }
    metrics: dict[str, dict[str, Any]] = {}
    for name, paths in metric_paths.items():
        value = _first_number(parsed, paths)
        state = TruthState.UNAVAILABLE
        if value is not None:
            state = TruthState.ESTIMATED if name.startswith("estimated_") else TruthState.DERIVED
        metrics[name] = {"state": state.value, "value": value}

    avg = _first_number(
        parsed,
        ("summary.compression.avg_compression_pct", "compression.avg_compression_pct"),
    )
    best = _first_number(
        parsed,
        ("summary.compression.best_compression_pct", "compression.best_compression_pct"),
    )
    audit_status = _nested(parsed, "summary.compression.audit_status")
    invalid_count = _first_number(
        parsed,
        ("summary.compression.data_quality.invalid", "compression.data_quality.invalid"),
    )
    headline_invalid = (
        audit_status == TruthState.INVALID.value
        or (invalid_count is not None and invalid_count > 0)
        or (avg is not None and not 0 <= avg <= 100)
        or (best is not None and not 0 <= best <= 100)
    )
    headline_state = TruthState.INVALID if headline_invalid else TruthState.DERIVED
    if avg is None and best is None and not headline_invalid:
        headline_state = TruthState.UNAVAILABLE
    return {
        "source": source,
        "state": TruthState.DERIVED.value,
        "metrics": metrics,
        "headline": {
            "state": headline_state.value,
            "value": None if headline_invalid else avg,
            "invalid_rows": int(invalid_count or 0),
        },
    }


def audit_metrics_capture(path: Path) -> dict[str, Any]:
    before = path.stat()
    digest = hashlib.sha256()
    byte_count = 0
    parse_errors = 0
    samples: dict[str, float] = {}
    with path.open("rb") as source_file:
        for raw_line in source_file:
            digest.update(raw_line)
            byte_count += len(raw_line)
            try:
                line = raw_line.decode("utf-8").strip()
            except UnicodeDecodeError:
                parse_errors += 1
                continue
            if not line or line.startswith("#"):
                continue
            match = _PROMETHEUS_SAMPLE.fullmatch(line)
            if match is None:
                parse_errors += 1
                continue
            value = float(match.group(2))
            if not math.isfinite(value):
                parse_errors += 1
                continue
            samples[match.group(1)] = samples.get(match.group(1), 0.0) + value
    after = path.stat()
    if (
        before.st_size != after.st_size
        or before.st_mtime_ns != after.st_mtime_ns
        or before.st_ino != after.st_ino
    ):
        raise RuntimeError("Prometheus capture changed during read-only audit")

    names = {
        "requests": "headroom_requests_total",
        "input_tokens_optimized": "headroom_tokens_input_total",
        "output_tokens": "headroom_tokens_output_total",
        "tokens_saved": "headroom_tokens_saved_total",
        "errors": "headroom_requests_failed_total",
    }
    metrics = {
        name: {
            "state": (
                TruthState.MEASURED.value
                if prometheus_name in samples
                else TruthState.UNAVAILABLE.value
            ),
            "value": samples.get(prometheus_name),
        }
        for name, prometheus_name in names.items()
    }
    return {
        "source": {
            "name": path.name,
            "bytes": byte_count,
            "sha256": digest.hexdigest(),
            "mtime_ns": before.st_mtime_ns,
            "parse_errors": parse_errors,
        },
        "state": TruthState.MEASURED.value,
        "metrics": metrics,
    }


def metric_lineage_registry() -> list[dict[str, Any]]:
    return [
        {
            "metric": "proxy_request_token_accounting",
            "source": "copied_jsonl",
            "source_fields": list(_TOKEN_FIELDS),
            "producer": "RequestOutcome -> RequestLog",
            "formula": "saved = original - optimized",
            "unit": "tokens",
            "population": "proxy request log rows",
            "window": "source copy contents",
            "reset": "append-only source; no audit reset",
            "truth_state": TruthState.MEASURED.value,
        },
        {
            "metric": "stats_proxy_compression_saved",
            "source": "captured_stats",
            "source_fields": [
                "tokens.proxy_compression_saved",
                "summary.compression.total_tokens_removed",
            ],
            "producer": "runtime SavingsTracker/session summary",
            "formula": "sum request tokens_saved in runtime window",
            "unit": "tokens",
            "population": "successful proxy requests",
            "window": "runtime session since reset",
            "reset": "runtime reset or process start",
            "truth_state": TruthState.DERIVED.value,
        },
        {
            "metric": "prometheus_proxy_compression_saved",
            "source": "captured_prometheus",
            "source_fields": ["headroom_tokens_saved_total"],
            "producer": "PrometheusMetrics.record_request",
            "formula": "counter sum of request tokens_saved",
            "unit": "tokens",
            "population": "successful proxy requests",
            "window": "runtime counter since reset",
            "reset": "runtime reset or process start",
            "truth_state": TruthState.MEASURED.value,
        },
        {
            "metric": "stats_compression_savings_usd",
            "source": "captured_stats",
            "source_fields": ["cost.compression_savings_usd"],
            "producer": "CostTracker price-table derivation",
            "formula": "tokens_saved * model input list price",
            "unit": "USD estimate",
            "population": "priced successful proxy requests",
            "window": "runtime session since reset",
            "reset": "runtime reset or process start",
            "truth_state": TruthState.ESTIMATED.value,
        },
    ]


def _reconcile_metric(
    name: str,
    raw_value: int | float,
    stats_metric: dict[str, Any],
    prometheus_metric: dict[str, Any],
    same_window: bool,
) -> dict[str, Any]:
    result = {
        "metric": name,
        "unit": "requests" if name == "requests" else "tokens",
        "population": "successful proxy requests",
        "window_equivalent": same_window,
        "raw": raw_value,
        "stats": stats_metric.get("value"),
        "prometheus": prometheus_metric.get("value"),
    }
    if not same_window:
        result.update(
            {
                "state": TruthState.UNAVAILABLE.value,
                "reconciled": False,
                "reason": "window_not_declared_equivalent",
            }
        )
        return result
    stats_value = stats_metric.get("value")
    prometheus_value = prometheus_metric.get("value")
    if stats_value is None or prometheus_value is None:
        result.update(
            {
                "state": TruthState.UNAVAILABLE.value,
                "reconciled": False,
                "reason": "surface_metric_unavailable",
            }
        )
        return result
    reconciled = all(
        math.isclose(float(raw_value), float(value), rel_tol=0.0, abs_tol=1e-9)
        for value in (stats_value, prometheus_value)
    )
    result.update(
        {
            "state": (TruthState.DERIVED.value if reconciled else TruthState.INVALID.value),
            "reconciled": reconciled,
            "reason": "exact_match" if reconciled else "surface_mismatch",
        }
    )
    return result


def build_data_truth_report(
    jsonl_copy: Path,
    stats_capture: Path,
    metrics_capture: Path,
    *,
    installed_version: str,
    source_revision: str,
    same_window: bool = False,
) -> dict[str, Any]:
    raw = audit_jsonl_copy(jsonl_copy)
    stats = audit_stats_capture(stats_capture)
    prometheus = audit_metrics_capture(metrics_capture)
    raw_metrics = {
        "requests": raw["coverage"]["total"],
        "input_tokens_optimized": raw["trusted_aggregates"]["input_tokens_optimized"]["value"],
        "output_tokens": raw["trusted_aggregates"]["output_tokens"]["value"],
        "tokens_saved": raw["trusted_aggregates"]["tokens_saved"]["value"],
    }
    reconciliations = [
        _reconcile_metric(
            name,
            value,
            stats["metrics"][name],
            prometheus["metrics"][name],
            same_window,
        )
        for name, value in raw_metrics.items()
    ]
    invalid_quality = raw["coverage"]["invalid"] > 0 or raw["source"]["parse_errors"] > 0
    invalid_surfaces = stats["headline"]["state"] == TruthState.INVALID.value or any(
        item["state"] == TruthState.INVALID.value for item in reconciliations
    )
    if invalid_quality or invalid_surfaces:
        headline = {
            "state": TruthState.INVALID.value,
            "value": None,
            "reason": "invalid_or_unreconciled_token_accounting",
        }
    elif raw["trusted_savings_percent"]["state"] == TruthState.UNAVAILABLE.value:
        headline = {
            "state": TruthState.UNAVAILABLE.value,
            "value": None,
            "reason": "zero_or_missing_denominator",
        }
    else:
        headline = {
            "state": TruthState.DERIVED.value,
            "value": raw["trusted_savings_percent"]["value"],
            "reason": "trusted_valid_rows_only",
        }
    return {
        "schema_version": "headroom-data-truth-audit-v1",
        "revisions": {
            "installed_version": installed_version,
            "source_revision": source_revision,
        },
        "privacy": {
            "publication_fields": "aggregate_allowlist_only",
            "raw_prompts_published": False,
            "raw_identifiers_published": False,
            "raw_secrets_published": False,
        },
        "lineage": metric_lineage_registry(),
        "raw_jsonl": raw,
        "stats": stats,
        "prometheus": prometheus,
        "reconciliation": reconciliations,
        "headline": headline,
    }


def main(argv: list[str] | None = None) -> int:
    parser = ArgumentParser(prog="python -m headroom.audit.data_truth")
    parser.add_argument("--jsonl-copy", type=Path, required=True)
    parser.add_argument("--stats-capture", type=Path, required=True)
    parser.add_argument("--metrics-capture", type=Path, required=True)
    parser.add_argument("--installed-version", required=True)
    parser.add_argument("--source-revision", required=True)
    parser.add_argument("--same-window", action="store_true")
    args = parser.parse_args(argv)
    report = build_data_truth_report(
        args.jsonl_copy,
        args.stats_capture,
        args.metrics_capture,
        installed_version=args.installed_version,
        source_revision=args.source_revision,
        same_window=args.same_window,
    )
    sys.stdout.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
