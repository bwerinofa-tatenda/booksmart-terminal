"""Quick smoke test for AI providers -- verifies API keys and connectivity.

Runs on the host (scripts/ is NOT copied into the Docker image). Makes a few
real API calls (a few cents). Use to de-risk provider wiring + the
cross-provider fallback chain before a real boot.

    python scripts/test_ai_providers.py
    BOOKSMART_ENV_FILE=.env.prod python scripts/test_ai_providers.py
"""

import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault("PYTHONIOENCODING", "utf-8")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Ensure project root is on path
_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "src"))

from dotenv import load_dotenv  # noqa: E402

_ENV_FILE_EXPLICIT = "BOOKSMART_ENV_FILE" in os.environ
_env_file_raw = Path(os.environ.get("BOOKSMART_ENV_FILE", ".env"))
_ENV_FILE = _env_file_raw if _env_file_raw.is_absolute() else _REPO_ROOT / _env_file_raw
load_dotenv(_ENV_FILE, override=_ENV_FILE_EXPLICIT)


def _mask(key: str) -> str:
    if not key:
        return "(empty)"
    if len(key) <= 16:
        return key[:4] + "..." + key[-4:]
    return key[:12] + "..." + key[-4:]


async def test_deepseek():
    from booksmart.ai.providers import DeepSeekProvider
    from booksmart.config import load_ai_config

    cfg = load_ai_config()
    print(f"\n{'=' * 50}")
    print("DEEPSEEK TEST")
    print(f"{'=' * 50}")
    print(f"  API key: {_mask(cfg.deepseek_api_key)}")

    provider = DeepSeekProvider(cfg.deepseek_api_key)
    if not provider.is_available():
        print("  [SKIP] no API key")
        return False

    results = []
    for model in ("deepseek-chat", "deepseek-v4-flash", "deepseek-v4-pro"):
        try:
            resp = await provider.generate(
                system_prompt="You are a helpful assistant. Reply in one sentence.",
                user_prompt="What is gold futures trading?",
                model=model,
                max_tokens=100,
            )
            print(f"  [OK] {model}: {resp.text[:100]}...")
            print(f"        Tokens: {resp.total_tokens} | Latency: {resp.latency_ms:.0f}ms")
            results.append(True)
        except Exception as e:
            print(f"  [FAIL] {model}: {e}")
            results.append(False)
    return all(results)


async def test_anthropic():
    from booksmart.ai.providers import ClaudeProvider
    from booksmart.config import load_ai_config

    cfg = load_ai_config()
    print(f"\n{'=' * 50}")
    print("ANTHROPIC (CLAUDE OPUS 4.6) TEST")
    print(f"{'=' * 50}")
    print(f"  API key: {_mask(cfg.anthropic_api_key)}")

    provider = ClaudeProvider(cfg.anthropic_api_key)
    if not provider.is_available():
        print("  [SKIP] no API key")
        return None

    try:
        resp = await provider.generate(
            system_prompt="You are a helpful assistant. Reply in one sentence.",
            user_prompt="What is gold futures trading?",
            model="claude-opus-4-6",
            max_tokens=100,
        )
        print(f"  [OK] Response: {resp.text[:120]}...")
        print(f"  Tokens: {resp.total_tokens} | Latency: {resp.latency_ms:.0f}ms")
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        return False


async def test_alibaba():
    """Alibaba (Bailian/DashScope) Qwen-direct. Confirms the configured private
    MaaS workspace host resolves the qwen3.7-max / qwen3.7-plus model ids, and
    that the explicit context-cache marker is accepted. The second call reuses
    the same system prompt so the prefix cache should hit (cached_tokens > 0
    once the prefix is >= ~1024 tokens)."""
    from booksmart.ai.providers import AlibabaProvider
    from booksmart.config import load_ai_config

    cfg = load_ai_config()
    print(f"\n{'=' * 50}")
    print("ALIBABA (QWEN-DIRECT) TEST")
    print(f"{'=' * 50}")
    print(f"  API key:  {_mask(cfg.alibaba_api_key)}")
    print(f"  Base URL: {cfg.alibaba_base_url}")
    print(f"  Explicit cache: {cfg.alibaba_explicit_cache}")

    provider = AlibabaProvider(
        cfg.alibaba_api_key,
        base_url=cfg.alibaba_base_url,
        explicit_cache=cfg.alibaba_explicit_cache,
    )
    if not provider.is_available():
        print("  [SKIP] no API key")
        return False

    # A long-ish stable system prompt so the explicit cache prefix threshold
    # (~1024 tokens for qwen3.7-max) can be met and a hit observed on call 2.
    long_system = (
        "You are BookSmart, a senior gold-futures (GC on COMEX) analyst. "
        "You translate order-flow microstructure into concise, actionable bias. "
        + ("Always ground every claim in the provided indicator evidence. " * 60)
    )

    results = []
    for model in ("qwen3.7-max", "qwen3.7-plus"):
        for call in (1, 2):
            try:
                resp = await provider.generate(
                    system_prompt=long_system,
                    user_prompt=(
                        f"Reply with one short sentence. (cache test call {call})"
                    ),
                    model=model,
                    max_tokens=60,
                    temperature=0.0,
                )
                cache_note = (
                    f", cached_tokens={resp.cached_tokens}" if resp.cached_tokens else ""
                )
                print(
                    f"  [OK] {model} call{call}: {resp.text[:80]}... "
                    f"(tokens={resp.total_tokens}, lat={resp.latency_ms:.0f}ms{cache_note})"
                )
                results.append(True)
            except Exception as e:
                print(f"  [FAIL] {model} call{call}: {e}")
                results.append(False)
    return all(results)


async def test_provider_manager():
    from booksmart.ai.providers import (
        AlibabaProvider,
        ClaudeProvider,
        DeepSeekProvider,
        OpenRouterProvider,
        ProviderManager,
    )
    from booksmart.config import load_ai_config

    cfg = load_ai_config()
    print(f"\n{'=' * 50}")
    print("PROVIDER MANAGER TEST")
    print(f"{'=' * 50}")

    mgr = ProviderManager(default=cfg.default_provider.value)
    if cfg.anthropic_api_key:
        mgr.register("claude", ClaudeProvider(cfg.anthropic_api_key))
    if cfg.deepseek_api_key:
        mgr.register("deepseek", DeepSeekProvider(cfg.deepseek_api_key))
    if cfg.alibaba_api_key:
        mgr.register(
            "alibaba",
            AlibabaProvider(
                cfg.alibaba_api_key,
                base_url=cfg.alibaba_base_url,
                explicit_cache=cfg.alibaba_explicit_cache,
            ),
        )
    if cfg.openrouter_api_key:
        mgr.register("openrouter", OpenRouterProvider(cfg.openrouter_api_key))

    stats = mgr.get_stats()
    print(f"  Default:    {stats['default']}")
    print(f"  Registered: {stats['available_providers']}")

    try:
        resp = await mgr.generate(
            system_prompt="You are a trading assistant. Reply in one sentence.",
            user_prompt="Summarize the current gold market in one line.",
            max_tokens=100,
        )
        print(f"  [OK] Default ({resp.provider}/{resp.model}): {resp.text[:120]}...")
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        return False


async def print_routing_chains():
    """Build each role's attempt chain from the live config and print it, so the
    cross-provider hops are visible without forcing a failure. Uses a stub
    ProviderManager so every provider/model is 'registered' for the print."""
    from booksmart.ai.providers import BaseProvider, ProviderManager
    from booksmart.config import load_ai_config

    cfg = load_ai_config()

    class _Stub(BaseProvider):
        async def generate(self, *a, **kw):  # pragma: no cover - never called
            raise RuntimeError("stub")

        def is_available(self) -> bool:
            return True

    # A manager that claims every provider is registered, so the chain builder
    # keeps every entry (the real has_provider gate would drop unconfigured ones).
    mgr = ProviderManager(default="deepseek")
    for name in ("deepseek", "alibaba", "openrouter", "claude", "grok", "gemini"):
        mgr._providers[name] = _Stub()  # noqa: SLF001 - intentional for the print

    def _csv(raw):
        return tuple(m.strip() for m in str(raw).split(",") if m.strip())

    from booksmart.ai.orchestrator import AIOrchestrator

    orch = AIOrchestrator.__new__(AIOrchestrator)  # bypass __init__ (print only)
    orch.providers = mgr

    roles = [
        ("brief(runtime)", cfg.brief_provider, cfg.brief_model,
         _csv(cfg.brief_fallback_models)),
        ("micro", cfg.micro_provider, cfg.micro_model,
         _csv(cfg.micro_fallback_models)),
        ("specialist", cfg.specialist_provider, cfg.specialist_model,
         _csv(cfg.specialist_fallback_models)),
        ("veto", cfg.veto_provider, cfg.veto_model,
         _csv(cfg.veto_fallback_models)),
    ]
    print(f"\n{'=' * 50}")
    print("ROUTING CHAINS (from live config)")
    print(f"{'=' * 50}")
    print(
        "  note: the canonical market brief path currently uses AI_BRIEF_* at runtime;"
        f" AI_MACRO_* remains configured as {cfg.macro_provider}/{cfg.macro_model}"
    )
    for name, prov, model, fallbacks in roles:
        chain = orch._build_attempt_chain(prov, model, fallbacks)  # noqa: SLF001
        print(f"  {name:12s} primary={prov}/{model}  fallbacks={list(fallbacks)}")
        for i, (p, m) in enumerate(chain, 1):
            print(f"      {i}. {p}/{m}")


async def main():
    print("BookSmart AI Provider Smoke Test")
    print("=" * 50)
    print(f"Env file: {_ENV_FILE}")

    await print_routing_chains()

    results = {}
    results["deepseek"] = await test_deepseek()
    results["alibaba"] = await test_alibaba()
    results["anthropic"] = await test_anthropic()
    results["manager"] = await test_provider_manager()

    print(f"\n{'=' * 50}")
    print("SUMMARY")
    print(f"{'=' * 50}")
    for name, ok in results.items():
        if ok is True:
            status = "[PASS]"
        elif ok is False:
            status = "[FAIL]"
        else:
            status = "[SKIP]"
        print(f"  {name:20s} {status}")

    if all(ok is not False for ok in results.values()):
        print("\nNo required provider checks failed -- ready for end-to-end testing!")
    else:
        print("\nSome providers failed -- check output above.")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
