from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from headroom.proxy.handlers import openai
from headroom.proxy.outcome import RequestOutcome
from headroom.tokenizers.base import BaseTokenizer

FIXTURE = Path(__file__).parent / "fixtures" / "headroom_data_truth" / "responses_list_input.json"


class _CharacterTokenizer(BaseTokenizer):
    def count_text(self, text: str) -> int:
        return len(text)


def _fixture() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_responses_list_input_counts_every_supported_token_bearing_item() -> None:
    request = _fixture()["responses_request"]
    tokenizer = _CharacterTokenizer()

    counted = openai._count_openai_responses_request_tokens(tokenizer, request)
    legacy_messages = [
        {"role": "system", "content": request["instructions"]},
    ]
    legacy_count = tokenizer.count_messages(legacy_messages)

    assert counted > legacy_count
    assert counted > tokenizer.count_text(request["instructions"])


def test_responses_string_missing_and_zero_inputs_are_supported() -> None:
    tokenizer = _CharacterTokenizer()

    string_count = openai._count_openai_responses_request_tokens(
        tokenizer,
        {"input": "bounded input"},
    )
    missing_count = openai._count_openai_responses_request_tokens(tokenizer, {})
    empty_count = openai._count_openai_responses_request_tokens(tokenizer, {"input": []})

    assert string_count > 0
    assert missing_count == 0
    assert empty_count == 0


def test_stream_finalizer_enforces_canonical_token_accounting() -> None:
    outcome = RequestOutcome.from_stream(
        body={"input": []},
        provider="openai",
        model="gpt-redacted",
        request_id="req-redacted",
        original_tokens=3,
        optimized_tokens=0,
        output_tokens=17,
        tokens_saved=22623,
        transforms_applied=[],
        total_latency_ms=1.0,
        overhead_ms=0.5,
        tags={},
        client="codex",
    )

    assert 0 <= outcome.tokens_saved <= outcome.original_tokens
    assert outcome.optimized_tokens == outcome.original_tokens - outcome.tokens_saved


def test_fixture_reproduces_installed_and_upstream_legacy_divergence() -> None:
    fixture = _fixture()
    invalid = fixture["historical_invalid_row"]
    request = fixture["responses_request"]
    tokenizer = _CharacterTokenizer()

    legacy_messages = [
        {"role": "system", "content": request["instructions"]},
    ]
    legacy_original = tokenizer.count_messages(legacy_messages)
    item_aware_original = openai._count_openai_responses_request_tokens(tokenizer, request)

    assert invalid["tokens_saved"] > invalid["input_tokens_original"]
    assert invalid["input_tokens_optimized"] == 0
    assert legacy_original < item_aware_original
