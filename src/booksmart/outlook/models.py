"""OpenCode Go subscription calls with a fallback chain, one retry per failed validation.

Docs: https://opencode.ai/v2/docs/console/go
Endpoint: POST https://opencode.ai/zen/go/v1/chat/completions
Auth: Authorization: Bearer <key> (the OPENCODE_API_KEY env var).
Model IDs are verified against GET https://opencode.ai/zen/go/v1/models.
"""

from __future__ import annotations

import http.client
import json
import os
import time
import urllib.error
import urllib.request
import uuid

from . import prompt as bp
from .validate import validate

OPENCODE_URL = "https://opencode.ai/zen/go/v1/chat/completions"
API_KEY_ENV = "OPENCODE_API_KEY"
# The reasoning models think before they answer and the thinking counts against max_tokens. At
# 8000 about one DeepSeek call in six spent the whole budget thinking and returned nothing
# (finish_reason "length"), so the budget leaves room, and the timeout leaves room to spend it.
MAX_TOKENS = 24000
CALL_TIMEOUT_S = 150
# Cloudflare fronts opencode.ai and answers 403 (Cloudflare error 1010) when a
# request arrives with no User-Agent, so every call identifies itself. Go also
# asks clients to name themselves rather than use a generic library string.
USER_AGENT = "halfhour-chime/1.0 (bias page)"
# OpenCode Go wants a stable session id per conversation for routing/caching.
SESSION_PREFIX = "halfhour-chime-bias-"

# budget: copied from the half-hour chime application as it is
# Order is the fallback order: DeepSeek V4.1 Flash is the main model.
# IDs are the OpenCode Go model ids (GET https://opencode.ai/zen/go/v1/models) that answer on
# the Chat Completions endpoint (Muse Spark answers "Model does not support this protocol");
# only plain parameters the Chat Completions API accepts are sent.
MODELS = [
    {"label": "DeepSeek V4.1 Flash", "id": "deepseek-v4.1-flash", "extra": {"temperature": 0.2}},
    {"label": "Qwen 3.7 Plus", "id": "qwen3.7-plus", "extra": {"temperature": 0.2}},
    {"label": "GLM 5.3 Flash", "id": "glm-5.3-flash", "extra": {"temperature": 0.2}},
    {"label": "MiMo 2.6 Flash", "id": "mimo-v2.6-flash", "extra": {"temperature": 0.2}},
]


class ModelError(RuntimeError):
    pass


class EmptyAnswer(ModelError):
    """The call worked but carried no answer, typically because thinking used the whole budget.

    Sampling differs on every call, so asking the same model again is worth one more try.
    """


def _chat(model: dict, messages: list[dict], key: str, session: str) -> str:
    body = {"model": model["id"], "messages": messages, "max_tokens": MAX_TOKENS, **model["extra"]}
    req = urllib.request.Request(
        OPENCODE_URL,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
            "x-opencode-session": session,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=CALL_TIMEOUT_S) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise ModelError(f"HTTP {exc.code}: {detail}") from exc
    except (OSError, http.client.HTTPException) as exc:
        raise ModelError(f"no response: {exc}") from exc
    if "error" in data:
        raise ModelError(str(data["error"])[:300])
    try:
        choice = data["choices"][0]
        content = choice["message"]["content"] or ""
    except (KeyError, IndexError, TypeError) as exc:
        raise ModelError("response has no message content") from exc
    if not content.strip():
        reason = choice.get("finish_reason")
        why = " (it ran out of tokens while thinking)" if reason == "length" else ""
        raise EmptyAnswer(f"empty answer, finish_reason {reason}{why}")
    return content


def ask(
    product: str, facts_text: str, leans: dict[str, str], frame: str = "30m", **checks: object
) -> dict:
    """Returns {"answer", "model", "attempts"}; answer is None when every model failed.

    ``checks`` are the sheet's extra answer checks, handed to the validator as they are.
    """
    key = os.environ.get(API_KEY_ENV, "").strip()
    if not key:
        return {"answer": None, "model": None, "attempts": [f"{API_KEY_ENV} is not set."]}
    attempts: list[str] = []
    user = bp.user_message(product, facts_text, frame)
    session = SESSION_PREFIX + uuid.uuid4().hex
    for model in MODELS:
        messages = [
            {"role": "system", "content": bp.system_prompt(frame)},
            {"role": "user", "content": user},
        ]
        for attempt in (1, 2):
            t0 = time.monotonic()
            try:
                raw = _chat(model, messages, key, session)
            except EmptyAnswer as exc:
                attempts.append(f"{model['label']} attempt {attempt}: {exc}")
                continue  # the next call samples again, so it may finish in time
            except ModelError as exc:
                attempts.append(f"{model['label']}: {exc}")
                break  # an unavailable model gets no retry; go to the next one
            answer, errors = validate(raw, facts_text, leans, **checks)
            secs = time.monotonic() - t0
            if answer is not None:
                attempts.append(f"{model['label']}: valid on attempt {attempt} ({secs:.0f} s)")
                return {"answer": answer, "model": model["label"], "attempts": attempts}
            attempts.append(
                f"{model['label']} attempt {attempt} failed checks ({secs:.0f} s): "
                + " | ".join(errors)
            )
            messages += [
                {"role": "assistant", "content": raw},
                {
                    "role": "user",
                    "content": bp.RETRY_TEMPLATE.format(errors="\n".join(f"- {e}" for e in errors)),
                },
            ]
    return {"answer": None, "model": None, "attempts": attempts}
