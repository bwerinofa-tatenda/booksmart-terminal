"""AI provider interfaces and implementations.

All providers implement the same BaseProvider interface,
enabling fallback chains and A/B testing.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import httpx

logger = logging.getLogger(__name__)


def _response_error_detail(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        payload = None

    if isinstance(payload, dict):
        error = payload.get("error")
        if isinstance(error, dict):
            message = error.get("message") or error.get("type")
            if message:
                return str(message)
            return str(error)
        if error is not None:
            return str(error)
        message = payload.get("message")
        if message:
            return str(message)

    raw_text = response.text.strip()
    if raw_text:
        one_line = " ".join(raw_text.split())
        if len(one_line) > 300:
            one_line = f"{one_line[:297]}..."
        return one_line
    return response.reason_phrase or "unknown error"


def _coerce_chat_message_content(content: Any, provider_name: str) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        text_parts: list[str] = []
        for item in content:
            if isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    text_parts.append(text)
        if text_parts:
            return "\n".join(text_parts)
    raise RuntimeError(f"{provider_name} API response missing message content")


def _extract_chat_content(payload: dict[str, Any], provider_name: str) -> str:
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        error = payload.get("error")
        if isinstance(error, dict):
            message = error.get("message") or error.get("type") or str(error)
        elif error is not None:
            message = str(error)
        else:
            message = "missing 'choices'"
        raise RuntimeError(f"{provider_name} API response error: {message}")

    first = choices[0]
    message = first.get("message") if isinstance(first, dict) else None
    if not isinstance(message, dict):
        raise RuntimeError(f"{provider_name} API response missing message object")
    content = _coerce_chat_message_content(message.get("content"), provider_name)
    # Treat an empty (or whitespace-only) completion as a failure. DeepSeek's
    # reasoning models intermittently return 200-OK with content="" when the
    # model spends its max_tokens budget on internal reasoning and emits nothing.
    # Without this guard the provider returns an empty AIResponse, which the
    # orchestrator treats as a successful generation and never retries or falls
    # back. Raising here makes the retry + fallback chain fire on empty output
    # for all OpenAI-compatible providers (deepseek, alibaba, openrouter, grok).
    if not content or not content.strip():
        raise RuntimeError(
            f"{provider_name} API response has empty message content "
            "(model likely exhausted max_tokens on reasoning)"
        )
    return content


_OPENROUTER_EFFORT_LEVELS = {"minimal", "low", "medium", "high", "xhigh"}


def _openrouter_reasoning_param(reasoning_effort: str | None) -> dict[str, Any] | None:
    """Translate an internal ``reasoning_effort`` string into OpenRouter's
    unified ``reasoning`` request object.

    - ``None`` / empty -> omit the param (let the model use its own default).
    - ``none`` / ``off`` / ``disabled`` -> disable reasoning via ``{"enabled": false}``.
      NOTE: ``{"exclude": true}`` does NOT disable thinking — it only hides the
      trace while the model still reasons (and is billed). Verified empirically
      that exclude=true left deepseek-v4-flash/mimo reasoning ON, so we use
      ``enabled: false`` to actually turn it off.
    - ``max`` -> ``xhigh`` (DeepSeek-direct used ``max``; OpenRouter has no such level).
    - ``minimal|low|medium|high|xhigh`` -> pass through as ``effort``.
    - anything unrecognised -> omit (safe: never sends a value that 400s).
    """
    if reasoning_effort is None:
        return None
    eff = reasoning_effort.strip().lower()
    if not eff:
        return None
    if eff in ("none", "off", "disabled", "disable", "false"):
        return {"enabled": False}
    if eff == "max":
        eff = "xhigh"
    if eff in _OPENROUTER_EFFORT_LEVELS:
        return {"effort": eff}
    return None


# DeepSeek-direct accepts exactly these reasoning_effort variants (verified
# against api.deepseek.com: any other value 400s with "unknown variant").
_DEEPSEEK_EFFORT_LEVELS = {"high", "low", "medium", "max", "xhigh"}


def _deepseek_reasoning_effort(
    reasoning_effort: str | None, model: str
) -> str | None:
    """Translate an internal ``reasoning_effort`` string into a value
    DeepSeek-direct accepts, or ``None`` to omit the field.

    Same internal vocabulary as ``_openrouter_reasoning_param``:
    - ``None`` / empty / ``none`` / ``off`` / ``disabled`` -> omit. DeepSeek has
      no "disable" variant (sending ``none`` 400s), so the only way to get the
      model's default thinking behaviour is to omit the field.
    - ``max`` -> ``max`` (DeepSeek accepts it natively; OpenRouter maps it to
      xhigh because it has no max).
    - ``minimal|low|medium|high|xhigh`` -> pass through when accepted.
    - anything unrecognised -> omit (safe: never sends a value that 400s).

    Only the deepseek-v4 reasoning models honour ``reasoning_effort``; older
    models (deepseek-chat, deepseek-reasoner) ignore or reject it, so it is only
    returned for ``deepseek-v4-*`` models and ``deepseek-flash`` (V4.1 Flash).
    """
    if not (model.startswith("deepseek-v4-") or model == "deepseek-flash"):
        return None
    if reasoning_effort is None:
        return None
    eff = reasoning_effort.strip().lower()
    if not eff or eff in ("none", "off", "disabled", "disable", "false"):
        return None
    if eff in _DEEPSEEK_EFFORT_LEVELS:
        return eff
    return None


@dataclass
class AIResponse:
    """Standardised response from any AI provider."""

    text: str
    provider: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cached_tokens: int = 0
    latency_ms: float = 0.0


class BaseProvider(ABC):
    """Abstract AI provider interface."""

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        reasoning_effort: str | None = None,
        top_p: float | None = None,
        frequency_penalty: float | None = None,
        presence_penalty: float | None = None,
    ) -> AIResponse: ...

    @abstractmethod
    def is_available(self) -> bool: ...


_CLAUDE_EFFORT_LEVELS = ("low", "medium", "high", "xhigh", "max")
_CLAUDE_EFFORT_ALIASES = {"minimal": "low"}
_CLAUDE_DEEP_EFFORTS = ("xhigh", "max")
_CLAUDE_DEEP_EFFORT_MIN_MAX_TOKENS = 64000


def _claude_effort(reasoning_effort: str | None, max_tokens: int) -> str | None:
    """Translate an internal ``reasoning_effort`` into an Anthropic effort tier.

    The configured scale is OpenRouter's (minimal|low|medium|high|xhigh) and
    Anthropic's is low|medium|high|xhigh|max, so ``minimal`` folds onto ``low``.
    Anything unrecognised, including the disabling words, omits the param rather
    than sending a value that 400s.

    Args:
        reasoning_effort: the configured effort, a disabling word, or None.
        max_tokens: the output budget, which caps the two deep tiers (D528).
    """
    if reasoning_effort is None:
        return None
    eff = reasoning_effort.strip().lower()
    eff = _CLAUDE_EFFORT_ALIASES.get(eff, eff)
    if eff not in _CLAUDE_EFFORT_LEVELS:
        return None
    if eff in _CLAUDE_DEEP_EFFORTS and max_tokens < _CLAUDE_DEEP_EFFORT_MIN_MAX_TOKENS:
        logger.warning(
            "Claude effort %s needs max_tokens >= %d, got %d - capping to high",
            eff,
            _CLAUDE_DEEP_EFFORT_MIN_MAX_TOKENS,
            max_tokens,
        )
        return "high"
    return eff


def _claude_text(content: list[Any]) -> str:
    """Return the first text block of a Claude response.

    With thinking enabled ``content[0]`` is a thinking block, so indexing it
    returns the reasoning or raises. A response with no text block at all is a
    failure, and raising here is what makes the orchestrator's retry and
    fallback chain fire, exactly as the empty-completion guard above does.
    """
    for block in content:
        if getattr(block, "type", None) == "text":
            return block.text
    raise RuntimeError(
        "claude API response has no text block "
        "(model likely exhausted max_tokens on thinking)"
    )


class ClaudeProvider(BaseProvider):
    """Anthropic Claude provider."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "claude-opus-5",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        reasoning_effort: str | None = None,
        top_p: float | None = None,
        frequency_penalty: float | None = None,
        presence_penalty: float | None = None,
    ) -> AIResponse:
        # Sampling parameters are accepted for the BaseProvider interface and
        # dropped: temperature with top_p is a 400 on every Claude 4+ model, and
        # all three are a 400 on Opus 4.7 and later. Effort replaces them (D528).
        del temperature, top_p, frequency_penalty, presence_penalty
        import time

        import anthropic

        client = anthropic.AsyncAnthropic(api_key=self.api_key)
        start = time.monotonic()

        request: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "system": [
                {
                    "type": "text",
                    "text": system_prompt,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            "messages": [{"role": "user", "content": user_prompt}],
        }
        effort = _claude_effort(reasoning_effort, max_tokens)
        if effort is not None:
            request["thinking"] = {"type": "adaptive"}
            request["output_config"] = {"effort": effort}

        message = await client.messages.create(**request)

        elapsed = (time.monotonic() - start) * 1000

        return AIResponse(
            text=_claude_text(message.content),
            provider="claude",
            model=model,
            prompt_tokens=message.usage.input_tokens,
            completion_tokens=message.usage.output_tokens,
            total_tokens=message.usage.input_tokens + message.usage.output_tokens,
            cached_tokens=getattr(message.usage, "cache_read_input_tokens", 0) or 0,
            latency_ms=elapsed,
        )

    def is_available(self) -> bool:
        return bool(self.api_key)


class GrokProvider(BaseProvider):
    """xAI Grok provider (OpenAI-compatible API)."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "grok-3-mini",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        reasoning_effort: str | None = None,
        top_p: float | None = None,
        frequency_penalty: float | None = None,
        presence_penalty: float | None = None,
    ) -> AIResponse:
        import time

        start = time.monotonic()
        async with httpx.AsyncClient(timeout=120.0) as client:
            payload: dict[str, object] = {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
            }
            if top_p is not None:
                payload["top_p"] = top_p
            if frequency_penalty is not None:
                payload["frequency_penalty"] = frequency_penalty
            if presence_penalty is not None:
                payload["presence_penalty"] = presence_penalty
            resp = await client.post(
                "https://api.x.ai/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload,
            )

        if resp.status_code >= 400:
            raise RuntimeError(
                f"grok API request failed ({resp.status_code}): {_response_error_detail(resp)}"
            )
        elapsed = (time.monotonic() - start) * 1000
        try:
            data = resp.json()
        except ValueError as exc:
            raise RuntimeError("grok API returned non-JSON response") from exc

        content = _extract_chat_content(data, "grok")
        usage = data.get("usage", {})

        return AIResponse(
            text=content,
            provider="grok",
            model=data.get("model", model),
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            latency_ms=elapsed,
        )

    def is_available(self) -> bool:
        return bool(self.api_key)


class GeminiProvider(BaseProvider):
    """Google Gemini provider."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "gemini-2.5-flash",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        reasoning_effort: str | None = None,
        top_p: float | None = None,
        frequency_penalty: float | None = None,
        presence_penalty: float | None = None,
    ) -> AIResponse:
        import time

        from google import genai

        start = time.monotonic()
        client = genai.Client(api_key=self.api_key)

        response = await client.aio.models.generate_content(
            model=model,
            contents=f"System: {system_prompt}\n\nUser: {user_prompt}",
            config=genai.types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            ),
        )

        elapsed = (time.monotonic() - start) * 1000

        return AIResponse(
            text=response.text or "",
            provider="gemini",
            model=model,
            prompt_tokens=getattr(response.usage_metadata, "prompt_token_count", 0)
            if response.usage_metadata
            else 0,
            completion_tokens=getattr(response.usage_metadata, "candidates_token_count", 0)
            if response.usage_metadata
            else 0,
            latency_ms=elapsed,
        )

    def is_available(self) -> bool:
        return bool(self.api_key)


class DeepSeekProvider(BaseProvider):
    """DeepSeek direct API provider (OpenAI-compatible)."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "deepseek-v4-flash",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        reasoning_effort: str | None = None,
        top_p: float | None = None,
        frequency_penalty: float | None = None,
        presence_penalty: float | None = None,
    ) -> AIResponse:
        import time

        start = time.monotonic()
        payload: dict[str, object] = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        deepseek_effort = _deepseek_reasoning_effort(reasoning_effort, model)
        if deepseek_effort is not None:
            payload["reasoning_effort"] = deepseek_effort
        if top_p is not None:
            payload["top_p"] = top_p
        if frequency_penalty is not None:
            payload["frequency_penalty"] = frequency_penalty
        if presence_penalty is not None:
            payload["presence_penalty"] = presence_penalty

        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                "https://api.deepseek.com/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload,
            )

        if resp.status_code >= 400:
            raise RuntimeError(
                f"deepseek API request failed ({resp.status_code}): {_response_error_detail(resp)}"
            )
        elapsed = (time.monotonic() - start) * 1000
        try:
            data = resp.json()
        except ValueError as exc:
            raise RuntimeError("deepseek API returned non-JSON response") from exc

        content = _extract_chat_content(data, "deepseek")
        usage = data.get("usage", {})

        return AIResponse(
            text=content,
            provider="deepseek",
            model=data.get("model", model),
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            latency_ms=elapsed,
        )

    def is_available(self) -> bool:
        return bool(self.api_key)


class OpenRouterProvider(BaseProvider):
    """OpenRouter multi-model fallback provider."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        # Default to a currently-valid slug. The previous default
        # (anthropic/claude-sonnet-4-20250514) was retired by OpenRouter and
        # 400-rejected on any no-model call. deepseek/deepseek-v4-flash is a
        # stable, cheap, non-:free slug already used elsewhere in the project.
        # Production paths always pass an explicit model; this only matters for
        # bare/no-model calls (e.g. the smoke-test manager path).
        model: str = "deepseek/deepseek-v4-flash",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        reasoning_effort: str | None = None,
        top_p: float | None = None,
        frequency_penalty: float | None = None,
        presence_penalty: float | None = None,
    ) -> AIResponse:
        import time

        start = time.monotonic()
        async with httpx.AsyncClient(timeout=120.0) as client:
            payload: dict[str, object] = {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
            }
            if top_p is not None:
                payload["top_p"] = top_p
            if frequency_penalty is not None:
                payload["frequency_penalty"] = frequency_penalty
            if presence_penalty is not None:
                payload["presence_penalty"] = presence_penalty
            reasoning_param = _openrouter_reasoning_param(reasoning_effort)
            if reasoning_param is not None:
                payload["reasoning"] = reasoning_param
            # Ask OpenRouter to return detailed usage accounting (cost + cached
            # prompt-token count) so we can observe prompt-cache hit rates.
            payload["usage"] = {"include": True}
            resp = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "HTTP-Referer": "https://booksmart.local",
                    "X-Title": "BookSmart",
                },
                json=payload,
            )

        if resp.status_code >= 400:
            raise RuntimeError(
                f"openrouter API request failed ({resp.status_code}): {_response_error_detail(resp)}"
            )
        elapsed = (time.monotonic() - start) * 1000
        try:
            data = resp.json()
        except ValueError as exc:
            raise RuntimeError("openrouter API returned non-JSON response") from exc

        content = _extract_chat_content(data, "openrouter")
        usage = data.get("usage", {})
        prompt_details = usage.get("prompt_tokens_details") or {}
        cached_tokens = prompt_details.get("cached_tokens", 0) or 0

        return AIResponse(
            text=content,
            provider="openrouter",
            model=data.get("model", model),
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            cached_tokens=cached_tokens,
            latency_ms=elapsed,
        )

    def is_available(self) -> bool:
        return bool(self.api_key)


class AlibabaProvider(BaseProvider):
    """Alibaba Cloud Model Studio (Bailian/DashScope) — Qwen-direct.

    OpenAI-compatible Chat Completions against a configurable base URL (the
    operator's models are served from a private MaaS workspace host, not a
    public fixed URL like the other providers). When ``explicit_cache`` is on
    (the default), the system-prompt prefix is marked with an Anthropic-style
    ``cache_control`` block so Bailian's context cache creates a deterministic
    prefix cache (~10% bill on hit). The server ignores the marker for prefixes
    under ~1024 tokens, so always-on is safe.
    """

    def __init__(self, api_key: str, base_url: str, explicit_cache: bool = True) -> None:
        self.api_key = api_key
        # Normalise a trailing slash so {base_url}/chat/completions is well-formed.
        self.base_url = base_url.rstrip("/")
        self.explicit_cache = explicit_cache

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "qwen3.7-plus",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        reasoning_effort: str | None = None,
        top_p: float | None = None,
        frequency_penalty: float | None = None,
        presence_penalty: float | None = None,
    ) -> AIResponse:
        # NOTE: ``reasoning_effort`` is intentionally ignored for this cut.
        # Qwen 3.7 is a hybrid model with thinking ON by default, and the
        # OpenRouter ``reasoning`` object is OpenRouter-specific (not part of
        # the OpenAI-compatible schema Bailian accepts). Native
        # ``enable_thinking`` mapping is a follow-up.
        del reasoning_effort
        import time

        start = time.monotonic()
        # When explicit cache is on, send the system prompt as a content array
        # carrying a cache_control marker on the prefix (Anthropic-style, which
        # Bailian's OpenAI-compatible mode honours). When off, a plain string —
        # identical to the other OpenAI-compatible providers.
        if self.explicit_cache:
            system_message: dict[str, object] = {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": system_prompt,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
            }
        else:
            system_message = {"role": "system", "content": system_prompt}

        payload: dict[str, object] = {
            "model": model,
            "messages": [
                system_message,
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if top_p is not None:
            payload["top_p"] = top_p
        if frequency_penalty is not None:
            payload["frequency_penalty"] = frequency_penalty
        if presence_penalty is not None:
            payload["presence_penalty"] = presence_penalty

        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload,
            )

        if resp.status_code >= 400:
            raise RuntimeError(
                f"alibaba API request failed ({resp.status_code}): {_response_error_detail(resp)}"
            )
        elapsed = (time.monotonic() - start) * 1000
        try:
            data = resp.json()
        except ValueError as exc:
            raise RuntimeError("alibaba API returned non-JSON response") from exc

        content = _extract_chat_content(data, "alibaba")
        usage = data.get("usage", {})
        # Bailian reports cached prompt tokens in two different shapes depending
        # on protocol/region. Read both defensively.
        prompt_details = usage.get("prompt_tokens_details") or {}
        cached_tokens = prompt_details.get("cached_tokens", 0) or 0
        if not cached_tokens:
            # DashScope-native shape: top-level prompt_cache_hit_tokens.
            cached_tokens = usage.get("prompt_cache_hit_tokens", 0) or 0

        return AIResponse(
            text=content,
            provider="alibaba",
            model=data.get("model", model),
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            cached_tokens=cached_tokens,
            latency_ms=elapsed,
        )

    def is_available(self) -> bool:
        return bool(self.api_key)


class ProviderManager:
    """Manages AI providers with fallback chains.

    Usage::

        mgr = ProviderManager(default="deepseek")
        mgr.register("deepseek", DeepSeekProvider(key))
        mgr.register("grok", GrokProvider(key))

        response = await mgr.generate(system, user)  # Tries default, then fallbacks
    """

    DEFAULT_FALLBACK_ORDER = ["deepseek", "alibaba", "claude", "grok", "gemini", "openrouter"]

    def __init__(self, default: str = "deepseek") -> None:
        self._providers: dict[str, BaseProvider] = {}
        self._default = default
        self._request_count: int = 0
        self._error_count: int = 0

    def register(self, name: str, provider: BaseProvider) -> None:
        if provider.is_available():
            self._providers[name] = provider
            logger.info("Registered AI provider: %s", name)
        else:
            logger.info("Skipped AI provider %s — credentials not available", name)

    def set_default(self, name: str) -> None:
        if name not in self._providers:
            raise ValueError(f"Provider '{name}' is not registered or unavailable")
        self._default = name
        logger.info("Default AI provider set to %s", name)

    @property
    def default(self) -> str:
        return self._default

    def has_provider(self, name: str) -> bool:
        return name in self._providers

    async def generate_with_provider(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        provider_name: str,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        reasoning_effort: str | None = None,
        top_p: float | None = None,
        frequency_penalty: float | None = None,
        presence_penalty: float | None = None,
    ) -> AIResponse:
        self._request_count += 1

        provider = self._providers.get(provider_name)
        if provider is None:
            raise RuntimeError(f"AI provider '{provider_name}' is not registered")

        try:
            kwargs: dict[str, Any] = {"temperature": temperature, "max_tokens": max_tokens}
            if model:
                kwargs["model"] = model
            if reasoning_effort is not None:
                kwargs["reasoning_effort"] = reasoning_effort
            if top_p is not None:
                kwargs["top_p"] = top_p
            if frequency_penalty is not None:
                kwargs["frequency_penalty"] = frequency_penalty
            if presence_penalty is not None:
                kwargs["presence_penalty"] = presence_penalty
            response = await provider.generate(
                system_prompt,
                user_prompt,
                **kwargs,
            )
            logger.info(
                "AI response from %s (%s): %d tokens (%d cached prompt), %.0fms",
                provider_name,
                response.model,
                response.total_tokens,
                response.cached_tokens,
                response.latency_ms,
            )
            return response
        except Exception as e:
            self._error_count += 1
            logger.warning("AI provider %s failed: %s", provider_name, e)
            raise

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        preferred_provider: str = "",
        reasoning_effort: str | None = None,
        top_p: float | None = None,
        frequency_penalty: float | None = None,
        presence_penalty: float | None = None,
    ) -> AIResponse:
        """Generate a response, trying the default provider first then fallbacks.

        The explicit ``model`` argument is only forwarded to the preferred
        provider. Fallback providers fall back to their own default model
        because model names are provider-specific (e.g. ``claude-opus-4-6``
        is rejected by DeepSeek with HTTP 400).
        """
        self._request_count += 1

        # Build try order: preferred → default → rest of fallbacks
        order = []
        pref = preferred_provider or self._default
        if pref in self._providers:
            order.append(pref)
        for name in self.DEFAULT_FALLBACK_ORDER:
            if name not in order and name in self._providers:
                order.append(name)

        last_error = None
        for name in order:
            provider = self._providers[name]
            kwargs: dict[str, Any] = {"temperature": temperature, "max_tokens": max_tokens}
            if top_p is not None:
                kwargs["top_p"] = top_p
            if frequency_penalty is not None:
                kwargs["frequency_penalty"] = frequency_penalty
            if presence_penalty is not None:
                kwargs["presence_penalty"] = presence_penalty
            if model and name == pref:
                kwargs["model"] = model
                if reasoning_effort is not None:
                    kwargs["reasoning_effort"] = reasoning_effort
            elif model and name != pref:
                logger.info(
                    "AI fallback to provider '%s' — dropping requested model '%s' "
                    "(provider-specific); using its default model instead",
                    name,
                    model,
                )
            try:
                response = await provider.generate(
                    system_prompt,
                    user_prompt,
                    **kwargs,
                )
                logger.info(
                    "AI response from %s (%s): %d tokens, %.0fms",
                    name,
                    response.model,
                    response.total_tokens,
                    response.latency_ms,
                )
                return response
            except Exception as e:
                self._error_count += 1
                last_error = e
                logger.warning("AI provider %s failed: %s — trying next", name, e)

        raise RuntimeError(f"All AI providers failed. Last error: {last_error}")

    def get_stats(self) -> dict:
        return {
            "available_providers": list(self._providers.keys()),
            "default": self._default,
            "request_count": self._request_count,
            "error_count": self._error_count,
        }
