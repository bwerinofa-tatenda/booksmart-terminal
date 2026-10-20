"""Unit tests for the OpenCode Go inference backend wiring (no network calls)."""

import http.client

from booksmart.outlook import models


def test_main_model_is_deepseek_v41_flash_first():
    assert models.MODELS[0]["label"] == "DeepSeek V4.1 Flash"
    assert models.MODELS[0]["id"] == "deepseek-v4.1-flash"


def test_uses_the_go_subscription_endpoint_and_key():
    assert models.OPENCODE_URL == "https://opencode.ai/zen/go/v1/chat/completions"
    assert models.API_KEY_ENV == "OPENCODE_API_KEY"


def test_fallbacks_are_models_that_answer_on_chat_completions():
    ids = [model["id"] for model in models.MODELS]
    assert ids[1:] == ["qwen3.7-plus", "glm-5.3-flash", "mimo-v2.6-flash"]
    assert not any("muse-spark" in model_id for model_id in ids), "Muse refuses this protocol"


def test_the_token_budget_leaves_room_for_thinking():
    assert models.MAX_TOKENS >= 16000
    assert models.CALL_TIMEOUT_S >= 120


def test_missing_key_short_circuits_before_any_network(monkeypatch):
    monkeypatch.delenv(models.API_KEY_ENV, raising=False)  # a real key must not reach the network
    result = models.ask("ES", "FACTS for ES", {"S1": "NONE"})
    assert result == {"answer": None, "model": None, "attempts": ["OPENCODE_API_KEY is not set."]}


def test_the_frame_reaches_both_messages(monkeypatch):
    sent = {}

    def fake_chat(model, messages, key, session):
        sent.setdefault("frames", []).append(messages)
        return "{}"

    monkeypatch.setenv(models.API_KEY_ENV, "test-key")
    monkeypatch.setattr(models, "_chat", fake_chat)
    monkeypatch.setattr(
        models,
        "validate",
        lambda raw, facts, leans: (
            {
                "permission": "NONE",
                "confidence": "LOW",
                "summary": "s",
                "reasons": [{"stance": "FOR", "text": "t", "facts": ["S1"]}],
                "would_change": [{"text": "t", "facts": ["S1"]}],
            },
            [],
        ),
    )

    assert models.ask("ES", "FACTS", {"S1": "NONE"}, "4h")["answer"]["permission"] == "NONE"
    system, user = sent["frames"][0]
    assert "last closed 4h candle" in system["content"]
    assert user["content"].startswith("Bias 4H ES")


def test_the_sheets_checks_reach_the_validator_with_the_session_prompt(monkeypatch):
    sent, seen = [], []

    def fake_chat(model, messages, key, session):
        sent.append(messages)
        return "{}"

    def fake_validate(raw, facts, leans, **checks):
        seen.append(checks)
        return _answer(), []

    monkeypatch.setenv(models.API_KEY_ENV, "test-key")
    monkeypatch.setattr(models, "_chat", fake_chat)
    monkeypatch.setattr(models, "validate", fake_validate)

    result = models.ask(
        "ES", "FACTS", {"S1": "NONE"}, "session", change_family="L", ahead=("E1",)
    )

    assert result["answer"] is not None
    assert seen == [{"change_family": "L", "ahead": ("E1",)}]
    system, user = sent[0]
    assert "last closed session candle is the main input" in system["content"]
    assert user["content"].startswith("Bias session ES")



def test_only_plain_chat_completions_parameters_are_sent():
    for model in models.MODELS:
        assert "reasoning" not in model["extra"]
        assert set(model["extra"]) <= {"temperature"}


class FakeResponse:
    """Minimal stand-in for the urlopen response object."""

    status = 200

    def __init__(self, payload: dict) -> None:
        self._payload = payload

    def read(self) -> bytes:
        import json

        return json.dumps(self._payload).encode("utf-8")

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *exc_info: object) -> bool:
        return False


def test_chat_sends_identity_and_session_headers(monkeypatch):
    captured: dict = {}

    def fake_urlopen(req, timeout=None):  # noqa: ANN001, ARG001
        captured["headers"] = {k.lower(): v for k, v in req.headers.items()}
        captured["url"] = req.full_url
        return FakeResponse({"choices": [{"message": {"content": "{}"}}]})

    monkeypatch.setattr(models.urllib.request, "urlopen", fake_urlopen)

    text = models._chat(models.MODELS[0], [{"role": "user", "content": "hi"}], "k", "sess-123")

    assert text == "{}"
    assert captured["url"] == models.OPENCODE_URL
    assert captured["headers"]["user-agent"]  # Cloudflare blocks a missing UA (403/1010)
    assert captured["headers"]["x-opencode-session"] == "sess-123"
    assert captured["headers"]["authorization"] == "Bearer k"


def _answer():
    return {
        "permission": "NONE",
        "confidence": "LOW",
        "summary": "s",
        "reasons": [{"stance": "FOR", "text": "t", "facts": ["S1"]}],
        "would_change": [{"text": "t", "facts": ["S1"]}],
    }


def _ask_with(monkeypatch, replies):
    """Run ask() with _chat replaying ``replies`` (an exception is raised, a string returned)."""
    calls = []

    def fake_chat(model, messages, key, session):
        calls.append(model["id"])
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setenv(models.API_KEY_ENV, "test-key")
    monkeypatch.setattr(models, "_chat", fake_chat)
    monkeypatch.setattr(models, "validate", lambda raw, facts, leans: (_answer(), []))
    return models.ask("ES", "FACTS", {"S1": "NONE"}), calls


def test_a_response_cut_off_while_thinking_is_reported_as_such(monkeypatch):
    def fake_urlopen(req, timeout=None):  # noqa: ANN001, ARG001
        return FakeResponse({"choices": [{"finish_reason": "length", "message": {"content": ""}}]})

    monkeypatch.setattr(models.urllib.request, "urlopen", fake_urlopen)
    try:
        models._chat(models.MODELS[0], [{"role": "user", "content": "hi"}], "k", "s")
    except models.EmptyAnswer as exc:
        assert "length" in str(exc) and "thinking" in str(exc)
    else:
        raise AssertionError("an empty response must raise EmptyAnswer")


def test_an_empty_answer_is_asked_again_on_the_same_model(monkeypatch):
    result, calls = _ask_with(monkeypatch, [models.EmptyAnswer("empty answer"), "{}"])
    assert result["answer"] is not None
    assert result["model"] == models.MODELS[0]["label"]
    assert calls == [models.MODELS[0]["id"]] * 2


def test_two_empty_answers_fall_through_to_the_next_model(monkeypatch):
    empty = models.EmptyAnswer("empty answer")
    result, calls = _ask_with(monkeypatch, [empty, empty, "{}"])
    assert result["model"] == models.MODELS[1]["label"]
    assert calls == [models.MODELS[0]["id"]] * 2 + [models.MODELS[1]["id"]]


def test_an_unavailable_model_is_skipped_without_a_retry(monkeypatch):
    result, calls = _ask_with(monkeypatch, [models.ModelError("HTTP 400"), "{}"])
    assert result["model"] == models.MODELS[1]["label"]
    assert calls == [models.MODELS[0]["id"], models.MODELS[1]["id"]]


def test_a_dropped_connection_falls_through_to_the_next_model(monkeypatch):
    outcomes = [
        http.client.RemoteDisconnected("Remote end closed connection without response"),
        FakeResponse({"choices": [{"message": {"content": "{}"}}]}),
    ]

    def fake_urlopen(req, timeout=None):  # noqa: ANN001, ARG001
        outcome = outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setenv(models.API_KEY_ENV, "test-key")
    monkeypatch.setattr(models.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(models, "validate", lambda raw, facts, leans: (_answer(), []))

    result = models.ask("ES", "FACTS", {"S1": "NONE"})

    assert result["answer"] is not None, f"the run failed instead of falling through: {result}"
    assert result["model"] == models.MODELS[1]["label"]

