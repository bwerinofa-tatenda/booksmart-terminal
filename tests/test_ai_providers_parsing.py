import httpx
import pytest

from booksmart.ai.providers import DeepSeekProvider, _extract_chat_content, _response_error_detail


def test_extract_chat_content_supports_string_messages():
    payload = {
        "choices": [
            {
                "message": {
                    "content": "Hello from provider",
                }
            }
        ]
    }

    assert _extract_chat_content(payload, "deepseek") == "Hello from provider"


def test_extract_chat_content_supports_block_messages():
    payload = {
        "choices": [
            {
                "message": {
                    "content": [
                        {"type": "text", "text": "Line 1"},
                        {"type": "text", "text": "Line 2"},
                    ]
                }
            }
        ]
    }

    assert _extract_chat_content(payload, "openrouter") == "Line 1\nLine 2"


def test_extract_chat_content_raises_with_api_error_payload():
    payload = {
        "error": {
            "message": "insufficient balance",
        }
    }

    with pytest.raises(RuntimeError, match="insufficient balance"):
        _extract_chat_content(payload, "deepseek")


def test_response_error_detail_prefers_nested_error_message():
    response = httpx.Response(
        429,
        json={
            "error": {
                "message": "rate limit exceeded",
            }
        },
    )

    assert _response_error_detail(response) == "rate limit exceeded"


def test_response_error_detail_falls_back_to_text_body():
    response = httpx.Response(500, text="upstream gateway timeout")

    assert _response_error_detail(response) == "upstream gateway timeout"


@pytest.mark.asyncio
async def test_deepseek_v4_pro_omits_default_reasoning_effort(monkeypatch):
    captured_payload = {}

    class FakeAsyncClient:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return None

        async def post(self, url, headers, json):
            captured_payload.update(json)
            return httpx.Response(
                200,
                json={
                    "model": "deepseek-v4-pro",
                    "choices": [{"message": {"content": "ok"}}],
                    "usage": {},
                },
            )

    monkeypatch.setattr(httpx, "AsyncClient", FakeAsyncClient)

    response = await DeepSeekProvider("test-key").generate(
        "system",
        "user",
        model="deepseek-v4-pro",
    )

    assert response.text == "ok"
    assert captured_payload["model"] == "deepseek-v4-pro"
    assert "reasoning_effort" not in captured_payload


@pytest.mark.asyncio
async def test_deepseek_v4_pro_uses_requested_reasoning_effort(monkeypatch):
    captured_payload = {}

    class FakeAsyncClient:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return None

        async def post(self, url, headers, json):
            captured_payload.update(json)
            return httpx.Response(
                200,
                json={
                    "model": "deepseek-v4-pro",
                    "choices": [{"message": {"content": "ok"}}],
                    "usage": {},
                },
            )

    monkeypatch.setattr(httpx, "AsyncClient", FakeAsyncClient)

    response = await DeepSeekProvider("test-key").generate(
        "system",
        "user",
        model="deepseek-v4-pro",
        reasoning_effort="high",
    )

    assert response.text == "ok"
    assert captured_payload["model"] == "deepseek-v4-pro"
    assert captured_payload["reasoning_effort"] == "high"


def test_openrouter_reasoning_param_translation():
    from booksmart.ai.providers import _openrouter_reasoning_param as f

    assert f(None) is None
    assert f("") is None
    assert f("   ") is None
    assert f("medium") == {"effort": "medium"}
    assert f("HIGH") == {"effort": "high"}
    assert f("max") == {"effort": "xhigh"}  # deepseek-direct level -> OpenRouter level
    assert f("none") == {"enabled": False}  # disable thinking (NOT exclude, which still thinks)
    assert f("off") == {"enabled": False}
    assert f("bogus") is None  # unknown -> omit (never sends a 400-able value)


@pytest.mark.asyncio
async def test_openrouter_sends_reasoning_and_parses_cached_tokens(monkeypatch):
    from booksmart.ai.providers import OpenRouterProvider

    captured = {}

    class FakeAsyncClient:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return None

        async def post(self, url, headers, json):
            captured["payload"] = json
            captured["headers"] = headers
            return httpx.Response(
                200,
                json={
                    "model": "xiaomi/mimo-v2.5-pro",
                    "choices": [{"message": {"content": "SIGNAL"}}],
                    "usage": {
                        "prompt_tokens": 1000,
                        "completion_tokens": 50,
                        "total_tokens": 1050,
                        "prompt_tokens_details": {"cached_tokens": 800},
                    },
                },
            )

    monkeypatch.setattr(httpx, "AsyncClient", FakeAsyncClient)

    resp = await OpenRouterProvider("k").generate(
        "system", "user", model="xiaomi/mimo-v2.5-pro", reasoning_effort="medium",
    )

    assert resp.text == "SIGNAL"
    assert resp.cached_tokens == 800
    assert resp.prompt_tokens == 1000
    assert captured["payload"]["reasoning"] == {"effort": "medium"}
    assert captured["payload"]["usage"] == {"include": True}
    assert captured["headers"]["Authorization"] == "Bearer k"


@pytest.mark.asyncio
async def test_openrouter_reasoning_none_disables(monkeypatch):
    from booksmart.ai.providers import OpenRouterProvider

    captured = {}

    class FakeAsyncClient:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return None

        async def post(self, url, headers, json):
            captured["payload"] = json
            return httpx.Response(
                200,
                json={
                    "model": "deepseek/deepseek-v4-flash",
                    "choices": [{"message": {"content": "PASS"}}],
                    "usage": {},
                },
            )

    monkeypatch.setattr(httpx, "AsyncClient", FakeAsyncClient)

    resp = await OpenRouterProvider("k").generate(
        "system", "user", model="deepseek/deepseek-v4-flash", reasoning_effort="none",
    )

    assert resp.text == "PASS"
    assert captured["payload"]["reasoning"] == {"enabled": False}
    assert resp.cached_tokens == 0
