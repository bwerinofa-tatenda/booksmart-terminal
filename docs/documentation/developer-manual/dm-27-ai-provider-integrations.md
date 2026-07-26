# Section 27 — AI Provider Integrations

> **Scope:** `ProviderManager`, `BaseProvider`, fallback chain logic, and all five provider implementations.

---

## 27.1 `BaseProvider` Interface

**File:** `src/booksmart/ai/providers.py`

```python
class BaseProvider(ABC):
    @abstractmethod
    async def generate(self, system: str, user: str, model: str | None = None) -> AIResponse: ...

    @abstractmethod
    def is_available(self) -> bool: ...
```

`AIResponse` standardises the output: `text`, `provider`, `model`, `prompt_tokens`, `completion_tokens`, `total_tokens`, `latency_ms`.

---

## 27.2 `ProviderManager` — Registration, Preference, and Fallback Chain

**File:** `src/booksmart/ai/providers.py` — `ProviderManager`

`ProviderManager.generate()` accepts a `preferred_provider` string. It tries the preferred provider first, then falls back in registration order:

```python
async def generate(self, system, user, preferred_provider=None, model=None):
    providers = self._get_ordered_providers(preferred_provider)
    for provider in providers:
        try:
            return await provider.generate(system, user, model=model)
        except Exception as e:
            self._record_error(provider.name, e)
            continue
    raise AllProvidersFailedError(...)
```

`is_available()` is checked before each attempt — providers that have hit rate limits or errored repeatedly are skipped. Error counts per provider are tracked in `_error_counts` and providers with recent errors are deprioritised.

---

## 27.3 Provider Implementations

Five concrete providers, each wrapping its vendor SDK:

| Provider | Class | Model Default | SDK |
|---|---|---|---|
| Claude | `ClaudeProvider` | `claude-opus-4-6` | `anthropic` |
| Grok | `GrokProvider` | `grok-3` | `openai` (compatible) |
| Gemini | `GeminiProvider` | `gemini-2.5-pro` | `google-genai` |
| DeepSeek | `DeepSeekProvider` | `deepseek-chat` | `openai` (compatible) |
| OpenRouter | `OpenRouterProvider` | model passed by caller | `httpx` (direct API) |

All are async implementations wrapping `await client.messages.create()` or equivalent. Each records `latency_ms` using `time.monotonic()` around the API call.

---

## 27.4 API Key Configuration

Each provider reads its key from the environment on `ProviderManager.register()`:

| Provider | Environment Variable |
|---|---|
| Claude | `ANTHROPIC_API_KEY` |
| Grok | `GROK_API_KEY` |
| Gemini | `GEMINI_API_KEY` |
| DeepSeek | `DEEPSEEK_API_KEY` |
| OpenRouter | `OPENROUTER_API_KEY` |

`is_available()` returns `False` if the key is absent or empty, ensuring the provider is silently skipped during generation rather than raising a configuration error mid-session.

**Warning:** Never commit API keys to the repository. Store all keys in `.env` (gitignored). The `.env.example` file documents all required variables.
