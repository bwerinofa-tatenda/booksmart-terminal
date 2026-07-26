# Section 19 — Provider Manager

This section covers the AI provider layer: how providers are registered, how requests are routed and retried, what each supported provider actually does under the hood, and how `AIOrchestrator` wires everything together into a coherent two-stage pipeline. The relevant source files are:

- `src/booksmart/ai/providers.py` — `BaseProvider`, all concrete providers, `ProviderManager`, `AIResponse`
- `src/booksmart/ai/orchestrator.py` — `AIOrchestrator`
- `src/booksmart/config.py` — `AIConfig`, `AIProviderChoice`
- `.env.example` — canonical environment variable names

---

## 19.1 ProviderManager — Registration, Fallback Chain, and Stats

### Overview

`ProviderManager` (defined in `providers.py`) is the single object responsible for knowing which AI providers are alive, dispatching requests to them, and recovering gracefully when one fails. It is not a singleton; it is constructed explicitly and injected into `AIOrchestrator`. You will typically have exactly one instance per application process.

### Registration

Providers are registered by name at startup using `register(name, provider)`:

```python
mgr = ProviderManager(default="claude")
mgr.register("claude", ClaudeProvider(api_key))
mgr.register("deepseek", DeepSeekProvider(api_key))
mgr.register("grok", GrokProvider(api_key))
mgr.register("gemini", GeminiProvider(api_key))
mgr.register("openrouter", OpenRouterProvider(api_key))
```

`register` calls `provider.is_available()` before adding it to the internal `_providers` dict. Every concrete provider implements `is_available()` as a simple truthiness check on the API key string — a provider with an empty key string is silently skipped. This means the set of usable providers is determined at startup, not at request time. If a key is added to the environment after the process starts, it won't be picked up without a restart.

The default provider is set in the constructor and can be updated later via `set_default(name)`, which will raise `ValueError` if the name is not in `_providers`. This is intentional: setting a default to an unavailable provider would silently degrade service.

### Fallback Chain

The core of `ProviderManager` is the `generate()` method:

```python
async def generate(
    self,
    system_prompt: str,
    user_prompt: str,
    *,
    model: str = "",
    temperature: float = 0.7,
    max_tokens: int = 4096,
    preferred_provider: str = "",
) -> AIResponse:
```

The try-order is constructed at call time, not at startup:

1. If `preferred_provider` is supplied and registered, it goes first. If not supplied, the `_default` is used in its place.
2. The `DEFAULT_FALLBACK_ORDER` class constant — `["claude", "deepseek", "grok", "gemini", "openrouter"]` — then fills in the rest, excluding whatever was already placed first.

Providers not currently registered are simply skipped when iterating the fallback order, so the actual fallback list at runtime is the intersection of `DEFAULT_FALLBACK_ORDER` and `_providers.keys()`.

Each provider in the order is attempted with a `try/except`. On exception, `_error_count` is incremented and the next provider is tried. If every provider raises, a `RuntimeError` is raised with the message `"All AI providers failed. Last error: <last exception>"`. There is no retry delay between attempts — a failed provider is tried once and then bypassed for this request.

**Design Decision:** The fallback list is hardcoded as a class-level constant rather than being configurable per-call. This trades per-call flexibility for predictability: you always know what order providers will be tried in. The alternative — making the fallback order a constructor argument or config field — was implicitly rejected, keeping the class simple. If you need to change the fallback priority, you change `DEFAULT_FALLBACK_ORDER` and redeploy.

**Assumptions:**
- Provider failures are transient. The system tries the next provider in the chain on any exception, including auth errors, which are not transient. If your Claude key is invalid, every request will attempt Claude, fail, and fall through — adding latency and error log noise on every request.
- `is_available()` is a sufficient liveness check. It is not. A provider can return `True` from `is_available()` and then fail at request time (network partition, quota exhaustion, upstream outage).

**Warnings & Constraints:**
- There is no circuit breaker. A provider that's been failing for hours will still be tried first on every request if it's the default or preferred provider. This adds real latency on each call as the failing provider times out before the fallback is used.
- `httpx.AsyncClient` timeout is hardcoded at `120.0` seconds in `GrokProvider`, `DeepSeekProvider`, and `OpenRouterProvider`. `ClaudeProvider` uses the `anthropic` SDK's own defaults. Under sustained load, 120-second timeouts mean a single stuck provider can hold coroutines for two minutes before fallback triggers.
- `_request_count` and `_error_count` are in-memory integers on the instance. They reset on process restart and are not thread-safe beyond Python's GIL semantics.

### Stats

`get_stats()` returns a plain dict:

```python
{
    "available_providers": ["claude", "deepseek"],
    "default": "claude",
    "request_count": 142,
    "error_count": 3,
}
```

This is lightweight diagnostic data, not observability. It's suitable for a `/health` endpoint or a log-on-startup call, but it gives no per-provider breakdown, no latency percentiles, and no success-rate signal per provider. If you need those, you'll want to instrument `generate()` with your own telemetry layer.

**Scalability:** At 10× request volume, the in-memory counters remain accurate (assuming single-process deployment). The real constraint at scale is not `ProviderManager` itself but the downstream provider rate limits and the absence of a circuit breaker — failed providers will be retried on every single request, compounding latency under load.

---

## 19.2 Supported Providers: Claude, DeepSeek, Grok, Gemini, OpenRouter

All five concrete providers inherit from `BaseProvider`, which defines two abstract methods: `generate()` and `is_available()`. The `generate()` signature is uniform across all implementations, making them substitutable.

### `ClaudeProvider`

Uses the official `anthropic` Python SDK (`anthropic.AsyncAnthropic`). It is the only provider that does *not* use `httpx` directly — the SDK manages the HTTP client internally. The system prompt is passed as Anthropic's top-level `system` parameter (not injected into the messages list), which is the correct way to use Claude's system prompt position and preserves the intended context window layout.

Default model: `claude-sonnet-4-20250514`. Token usage is read directly from `message.usage.input_tokens` and `message.usage.output_tokens`, which are always present in the Anthropic API response.

**Note for the macro stage:** `AIOrchestrator` overrides the model to `claude-opus-4-6` for macro analysis. The provider default is therefore only relevant if someone calls `ClaudeProvider.generate()` directly without specifying a model.

### `GrokProvider`

xAI's Grok exposes an OpenAI-compatible chat completions API at `https://api.x.ai/v1/chat/completions`. The system prompt is injected as a message with `"role": "system"` in the messages list — the standard OpenAI pattern. Uses `httpx.AsyncClient` with a 120-second timeout. Default model: `grok-3-mini`.

Token counts are read from the `usage` key in the JSON response. The `data.get("usage", {})` pattern means a missing `usage` key silently yields zero counts rather than an exception, which can mask billing/quota issues.

### `GeminiProvider`

Uses the `google-genai` SDK (`google.genai.Client`). This is the only provider where the system prompt is *not* natively separated from the user prompt at the API level — instead, both are concatenated as a single string: `f"System: {system_prompt}\n\nUser: {user_prompt}"`. This is a protocol-level difference from the other providers; Gemini's `generate_content` call does not have a dedicated system instruction field in this implementation (the Gemini API does support system instructions, but they are not used here). Default model: `gemini-2.5-flash`.

Token counts come from `response.usage_metadata`, which may be `None`; the code guards this with `if response.usage_metadata else 0`. `total_tokens` is not populated on `AIResponse` for Gemini (the constructor default of `0` is used).

### `DeepSeekProvider`

Direct API call to `https://api.deepseek.com/chat/completions`, which is OpenAI-compatible. System prompt is injected as a `"role": "system"` message. Default model: `deepseek-chat`. This is the designated micro/signal provider in the two-stage pipeline.

### `OpenRouterProvider`

Routes to `https://openrouter.ai/api/v1/chat/completions` with an OpenAI-compatible interface. OpenRouter is positioned as the last-resort fallback in `DEFAULT_FALLBACK_ORDER`. Its default model is `anthropic/claude-sonnet-4-20250514`, using the OpenRouter model naming convention (provider-prefixed).

OpenRouter's value proposition here is resilience: if every direct provider is unavailable, OpenRouter can still reach them (or alternatives) through its own routing layer. The tradeoff is an extra hop, an additional vendor dependency, and potential latency overhead.

**Design Decision:** All non-Claude providers use raw `httpx` calls rather than vendor SDKs. This keeps the dependency tree lean — only `anthropic` and `google-genai` are required as SDK dependencies; everything else is just `httpx` plus JSON parsing. The downside is that SDK-level retry logic, streaming support, and structured error types are not available for those providers.

**Assumptions:**
- The `data["choices"][0]["message"]["content"]` access pattern (used by Grok, DeepSeek, OpenRouter) assumes the response is always well-formed and non-empty. A content-filtered or rate-limited response that returns a non-standard shape will raise a `KeyError`, which is caught by the outer try/except in `ProviderManager.generate()` and counted as a provider failure.

**Warnings & Constraints:**
- The `anthropic` SDK is imported inside `ClaudeProvider.generate()`, and `google.genai` is imported inside `GeminiProvider.generate()`. This defers import errors to call time rather than startup. If a package is missing, the first actual request to that provider will raise an `ImportError`, which `ProviderManager` will catch and treat as a provider failure, falling through to the next one.

**Scalability:** Each `httpx.AsyncClient` for Grok, DeepSeek, and OpenRouter is created fresh per `generate()` call (using `async with httpx.AsyncClient(...) as client`). At high call rates this means no connection pooling across requests. For `ClaudeProvider`, the `anthropic.AsyncAnthropic` client is also re-instantiated per call. At 10× volume this becomes a noticeable overhead in connection setup. Refactoring to a shared, long-lived client would be the first performance improvement to reach for.

---

## 19.3 `preferred_provider` and `model` Override Parameters

Both parameters are optional keyword-only arguments on `ProviderManager.generate()`.

### `preferred_provider`

```python
response = await mgr.generate(
    system, user,
    preferred_provider="grok",
)
```

When supplied, `preferred_provider` replaces `self._default` as the first provider tried. The fallback chain still applies: if Grok fails, the remaining registered providers in `DEFAULT_FALLBACK_ORDER` are tried in order.

`AIOrchestrator` uses this parameter to separate macro and micro responsibilities:

- **Macro stage** (`_run_macro`): `preferred_provider=self._macro_provider` (default `"claude"`)
- **Micro stage** (`generate_signal`): `preferred_provider=self._micro_provider` (default `"deepseek"`)
- **Confirmation** (`check_confirmation`): `preferred_provider=self._micro_provider`

This gives you semantic routing without needing separate `ProviderManager` instances for different pipeline stages.

**Design Decision:** `preferred_provider` is a per-call parameter rather than a persistent `set_default()` call because the two pipeline stages run within the same request context and need different providers. Mutating the manager's default mid-request would create a race condition in any concurrent scenario.

### `model`

```python
response = await mgr.generate(
    system, user,
    model="claude-opus-4-6",
)
```

When `model` is a non-empty string, it is forwarded as a `model=` kwarg to the provider's `generate()` method, overriding that provider's default. When `model` is empty (the default), the `model` kwarg is omitted from the call entirely — the provider's own default model is used.

```python
kwargs: dict[str, Any] = {"temperature": temperature, "max_tokens": max_tokens}
if model:
    kwargs["model"] = model
response = await provider.generate(system_prompt, user_prompt, **kwargs)
```

The conditional `if model:` check means passing `model=""` explicitly and passing nothing are equivalent — both use the provider's default. This is fine in practice since `model=""` is the default value of the parameter.

**Warnings & Constraints:**
- The `model` override is passed to every provider in the fallback chain, not just the first one. If Claude fails with `model="claude-opus-4-6"` and the fallback is DeepSeek, `DeepSeek.generate()` will be called with `model="claude-opus-4-6"` — a model string that doesn't exist on the DeepSeek API. DeepSeek will reject it, and you'll lose the fallback benefit. This is a genuine brittleness in the current design. If you care about fallback reliability, avoid passing a provider-specific model string to `ProviderManager.generate()`.

**Scalability:** No scalability concern specific to these parameters. They are stateless per-call values.

---

## 19.4 API Key Aliasing — Legacy and Standard Environment Variable Names

`AIConfig` in `config.py` uses Pydantic's `AliasChoices` to accept multiple environment variable names for each API key. This allows operators to use either the standard unprefixed names or the `AI_`-prefixed variants:

| Provider     | Standard Env Var         | Legacy / Prefixed Alias     |
|--------------|--------------------------|-----------------------------|
| Claude       | `ANTHROPIC_API_KEY`      | `AI_ANTHROPIC_API_KEY`      |
| DeepSeek     | `DEEPSEEK_API_KEY`       | `AI_DEEPSEEK_API_KEY`       |
| Grok         | `GROK_API_KEY`           | `AI_GROK_API_KEY`           |
| Gemini       | `GEMINI_API_KEY`         | `AI_GEMINI_API_KEY`         |
| OpenRouter   | `OPENROUTER_API_KEY`     | `AI_OPENROUTER_API_KEY`     |

The `model_config = {"env_prefix": "AI_"}` on `AIConfig` applies a prefix to fields that *don't* have an explicit `validation_alias`. Fields with `AliasChoices` bypass the prefix entirely, which is how `ANTHROPIC_API_KEY` (no `AI_` prefix) is still picked up correctly.

`AIConfig` also exposes model selection fields that map to `AIOrchestrator`'s constructor defaults:

```
AI_MACRO_PROVIDER=claude
AI_MACRO_MODEL=claude-opus-4-6
AI_MICRO_PROVIDER=deepseek
AI_MICRO_MODEL=deepseek-chat
```

The `.env.example` file shows the standard (unprefixed) key names as the primary form — `ANTHROPIC_API_KEY=`, `DEEPSEEK_API_KEY=` — which is what most developers will reach for. The `AI_`-prefixed aliases exist for environments where all app-specific variables are namespaced under `AI_` for clarity (e.g., Kubernetes ConfigMaps).

`AIConfig` also retains two legacy fields:

```python
model_signals: str = "deepseek-chat"
model_briefs: str = "claude-opus-4-6"
```

These predate the `macro_provider`/`micro_provider` split. They are not currently consumed by `AIOrchestrator` (which reads `macro_model` and `micro_model` directly), but they persist in the config class, likely for backward compatibility with older startup or CLI code.

**Design Decision:** `AliasChoices` was chosen over a custom validator or a `@model_validator` because it requires zero procedural code — Pydantic resolves the alias at field-load time with no branching logic. The alternative of just picking one canonical name and documenting it would have required a coordinated env-var rename across all deployment environments, which is risky in production.

**Assumptions:**
- Pydantic-settings resolves `AliasChoices` with left-to-right priority: the first alias in the list that is present in the environment wins. For `ANTHROPIC_API_KEY`, that means the unprefixed form takes priority over `AI_ANTHROPIC_API_KEY`. If both are set to different values (unlikely but possible in misconfigured environments), the unprefixed one wins silently.

**Warnings & Constraints:**
- `AIConfig` is loaded via `load_ai_config()` as a separate `BaseSettings` instance from the root `Settings`. If you call `load_config()` and `load_ai_config()` separately, each triggers its own `.env` file parse. They are not shared. Ensure `.env` is consistent.
- The `AI_DEFAULT_PROVIDER` field maps to `AIConfig.default_provider` as an `AIProviderChoice` enum. Supplying an invalid string (e.g., `AI_DEFAULT_PROVIDER=anthropic` rather than `claude`) will raise a Pydantic `ValidationError` at startup, not silently fall back to a default. This is correct behavior but worth knowing when debugging deployment failures.

**Scalability:** Config loading is a startup concern, not a throughput concern. No impact at 10× volume.

---

## 19.5 AIOrchestrator as the Coordination Layer — Wiring Providers to Context and Events

### Architecture

`AIOrchestrator` (in `orchestrator.py`) does not know about HTTP, model APIs, or prompt templates in isolation — it composes four collaborators:

| Collaborator       | Type               | Responsibility                                      |
|--------------------|--------------------|-----------------------------------------------------|
| `providers`        | `ProviderManager`  | AI call dispatch, fallback, stats                  |
| `context`          | `ContextEngine`    | Build the market/instrument context dict           |
| `prompts`          | `PromptBuilder`    | Assemble system and user prompt strings from context |
| `event_bus`        | `EventBus`         | Publish `SignalGenerated` events to downstream consumers |

All are constructor-injected — no globals, no module-level state. This makes `AIOrchestrator` unit-testable by swapping any collaborator with a mock.

### Two-Stage Signal Pipeline

The flagship method is `generate_signal(instrument: str) -> dict | None`. It executes a strict two-stage pipeline:

**Stage 1 — Macro (Opus via Claude):**  
`_run_macro(ctx)` calls `ProviderManager.generate()` with `preferred_provider=self._macro_provider` and `model=self._macro_model`. The defaults are `"claude"` and `"claude-opus-4-6"`. This stage produces a macro brief: regime context, directional bias, high-level market narrative. If it fails for any reason, `_run_macro` catches the exception, logs it, and returns an empty string — the pipeline continues without a macro brief rather than aborting. This is a deliberate resilience choice: a macro brief is contextually enriching, not structurally required.

**Stage 2 — Micro (DeepSeek):**  
`generate_signal` calls `ProviderManager.generate()` with `preferred_provider=self._micro_provider` and `model=self._micro_model`. The macro brief from Stage 1 is injected into the micro prompt via `PromptBuilder.build_signal_prompt(ctx, macro_brief=macro_brief, uoa_context=uoa_context)`. Stage 2 is not fault-tolerant in the same way — an exception here propagates to the outer try/except which returns `None` and logs the failure.

**Design Decision:** The asymmetric fault tolerance (macro failure is absorbed, micro failure aborts) reflects the roles of each stage. The macro brief is enrichment; the micro response is the actual trade signal. Generating a signal without a structural response from the micro model would be meaningless. Generating a signal without the macro context is degraded but still valid.

### Market State Gating

Before either AI call, `generate_signal` checks the `holiday` field from the context:

- `type == "CLOSED"` → return `None` immediately, no AI calls made.
- `type == "EARLY_CLOSE"` → proceed, but multiply confidence by `0.7` post-generation (stored as `signal["holiday_adjustment"]`).
- `type == "LOW_LIQUIDITY"` → proceed, multiply confidence by `0.8`.

This is gate logic, not AI logic — it happens in `AIOrchestrator`, not in `PromptBuilder` or `ProviderManager`.

### Signal Lifecycle

A successfully generated signal is:
1. Assigned an auto-incrementing `id` from `_signal_counter`.
2. Stored in `_active_signals: dict[int, dict]` — an in-memory dict keyed by signal ID.
3. Published to the event bus as a `SignalGenerated` event with `full_signal=signal`.

The signal dict carries full provenance: `ai_provider`, `ai_model`, `macro_provider`, `macro_model`, `prompt_tokens`, `completion_tokens`, `timestamp`, and `raw_response`. The `AIResponse` dataclass's `provider` and `model` fields (populated from the actual provider that responded, which may be a fallback) feed into `signal["ai_provider"]` and `signal["ai_model"]`. This means you can tell from the stored signal whether fallback was triggered.

### Additional Entry Points

- `generate_brief(instrument)` — macro-only, no micro stage. Uses `preferred_provider=self._macro_provider`. Used for scheduled daily market briefs.
- `generate_weekly_brief(instrument, daily_briefs)` — macro-only, includes the week's daily brief history as context.
- `check_confirmation(signal_id, instrument)` — micro-only, uses `preferred_provider=self._micro_provider`. Checks whether an active signal should be confirmed or invalidated based on fresh context. The action is determined by a naive `"CONFIRMED" in response.text.upper()` string match.

### Late Binding: UOA Components

`AIOrchestrator` accepts `uoa_detector` and `uoa_signal_provider` as optional constructor arguments (both default to `None`) and exposes `set_uoa_detector()` and `set_uoa_signal_provider()` for post-construction injection. This allows the UOA (Unusual Options Activity) subsystem to be wired in after the orchestrator is already running, which is useful when UOA data sources require their own async initialization sequence.

**Assumptions:**
- `_active_signals` is in-memory only. Signals do not survive a process restart. If the process crashes between signal generation and trade execution, the signal is lost from the orchestrator's perspective (though the `SignalGenerated` event may have been consumed by downstream listeners that persisted it independently).
- `_parse_signal_response()` uses naive string matching on the raw response (`"LONG" in text_upper`, `"HIGH" in text_upper`). This works as long as the prompt templates constrain the model to structured output. It will misfire on free-form responses or if the model produces output like `"NOT LONG"`.

**Warnings & Constraints:**
- `check_confirmation()`'s action detection — `"CONFIRMED" in response.text.upper()` — is similarly brittle. A response that says `"The signal is not yet CONFIRMED"` would be incorrectly interpreted as a confirmation.
- There is no request queuing or concurrency control at the orchestrator level. If `generate_signal` is called concurrently for the same instrument, both will run simultaneously, both will increment `_signal_counter`, and both signals will be published to the event bus. Deduplication is the consumer's problem.

**Scalability:** At 10× signal generation volume, `_active_signals` grows unboundedly — there is no eviction policy for signals that are no longer `"ACTIVE"`. Over a long-running session with many instruments and frequent signals, this dict will slowly consume memory. The fix is a simple max-size or TTL eviction, or persisting closed signals to the database and removing them from memory.

---

*Source files referenced in this section:*
- `src/booksmart/ai/providers.py`
- `src/booksmart/ai/orchestrator.py`
- `src/booksmart/config.py`
- `.env.example`
