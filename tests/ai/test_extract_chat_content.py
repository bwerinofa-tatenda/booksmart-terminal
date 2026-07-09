"""Tests for ``_extract_chat_content`` — the shared OpenAI-compatible response
parser used by deepseek, alibaba, openrouter, and grok.

Pins the empty-content guard: a 200-OK response with empty (or whitespace-only)
message content must RAISE, not return an empty string. Without this, DeepSeek's
reasoning models intermittently return content="" (after spending the max_tokens
budget on internal reasoning) and the orchestrator treats the empty AIResponse
as a successful generation — never retrying or falling back. Raising here makes
the retry + fallback chain fire on empty output.
"""

from __future__ import annotations

import pytest

from booksmart.ai.providers import _extract_chat_content


def _resp(content):
    return {"choices": [{"message": {"role": "assistant", "content": content}}]}


def test_normal_content_extracted():
    assert _extract_chat_content(_resp("hello"), "deepseek") == "hello"


def test_string_with_parts_list_extracted():
    payload = {
        "choices": [
            {"message": {"role": "assistant", "content": [{"type": "text", "text": "a"}, {"type": "text", "text": "b"}]}}
        ]
    }
    assert _extract_chat_content(payload, "alibaba") == "a\nb"


def test_missing_choices_raises():
    with pytest.raises(RuntimeError, match="choices"):
        _extract_chat_content({}, "deepseek")


def test_error_payload_raises_with_message():
    payload = {"error": {"message": "rate limited"}}
    with pytest.raises(RuntimeError, match="rate limited"):
        _extract_chat_content(payload, "openrouter")


def test_missing_message_object_raises():
    with pytest.raises(RuntimeError, match="missing message object"):
        _extract_chat_content({"choices": [{"delta": {}}]}, "grok")


def test_none_content_raises():
    # The original behaviour: null content -> raise.
    with pytest.raises(RuntimeError, match="missing message content"):
        _extract_chat_content(_resp(None), "deepseek")


@pytest.mark.parametrize("empty", ["", "   ", "\n\t  "])
def test_empty_or_whitespace_content_raises(empty):
    """The fix: empty/whitespace content must raise so the retry + fallback
    chain fires, instead of silently returning an empty AIResponse."""
    with pytest.raises(RuntimeError, match="empty message content"):
        _extract_chat_content(_resp(empty), "deepseek")
