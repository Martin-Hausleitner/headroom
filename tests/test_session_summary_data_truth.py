from __future__ import annotations

from types import SimpleNamespace

from headroom.ccr.mcp_server import _format_session_summary
from headroom.proxy.cost import build_session_summary


def _proxy_with_logs(logs: list[SimpleNamespace]) -> SimpleNamespace:
    return SimpleNamespace(
        config=SimpleNamespace(mode="token"),
        logger=SimpleNamespace(_logs=logs),
        cost_tracker=SimpleNamespace(stats=lambda: {}),
    )


def _metrics() -> SimpleNamespace:
    return SimpleNamespace(
        requests_by_model={"gpt-redacted": 4},
        tokens_saved_total=22673,
    )


def test_session_summary_withholds_headline_when_historical_row_is_invalid() -> None:
    valid = SimpleNamespace(
        model="gpt-redacted",
        input_tokens_original=100,
        input_tokens_optimized=50,
        tokens_saved=50,
        savings_percent=50.0,
        transforms_applied=["redacted"],
    )
    invalid = SimpleNamespace(
        model="gpt-redacted",
        input_tokens_original=3,
        input_tokens_optimized=0,
        tokens_saved=22623,
        savings_percent=754100.0,
        transforms_applied=["redacted"],
    )

    summary = build_session_summary(
        _proxy_with_logs([valid, invalid]),
        _metrics(),
        {},
        cli_tokens_avoided=0,
        total_tokens_before=0,
    )

    compression = summary["compression"]
    assert compression["audit_status"] == "INVALID"
    assert compression["headline_available"] is False
    assert compression["avg_compression_pct"] is None
    assert compression["best_compression_pct"] is None
    assert compression["data_quality"]["invalid"] == 1
    assert summary["uncompressed_requests"]["invalid_token_accounting"] == 1


def test_session_summary_keeps_valid_headline_and_reports_missing_coverage() -> None:
    valid = SimpleNamespace(
        model="gpt-redacted",
        input_tokens_original=100,
        input_tokens_optimized=75,
        tokens_saved=25,
        savings_percent=25.0,
        transforms_applied=["redacted"],
    )
    missing = SimpleNamespace(
        model="gpt-redacted",
        input_tokens_original=None,
        input_tokens_optimized=None,
        tokens_saved=None,
        savings_percent=None,
        transforms_applied=[],
    )

    summary = build_session_summary(
        _proxy_with_logs([valid, missing]),
        _metrics(),
        {},
        cli_tokens_avoided=0,
        total_tokens_before=0,
    )

    compression = summary["compression"]
    assert compression["audit_status"] == "MEASURED"
    assert compression["headline_available"] is True
    assert compression["avg_compression_pct"] == 25.0
    assert compression["data_quality"] == {
        "total": 2,
        "valid": 1,
        "invalid": 0,
        "missing": 1,
        "partial": 0,
        "zero_denominator": 0,
    }


def test_text_summary_replaces_invalid_headline_with_quality_warning() -> None:
    summary = {
        "mode": "token",
        "api_requests": 2,
        "primary_model": "gpt-redacted",
        "compression": {
            "requests_compressed": 1,
            "avg_compression_pct": None,
            "best_compression_pct": None,
            "audit_status": "INVALID",
            "data_quality": {"invalid": 1},
        },
    }

    rendered = _format_session_summary(summary, {})

    assert "headline withheld (1 invalid token-accounting rows)" in rendered
    assert "None%" not in rendered
