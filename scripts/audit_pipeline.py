"""Full audit of the BookSmart backend + Telegram pipeline.

This script:
1. Loads config from .env
2. Sends a test message to EVERY Telegram topic thread
3. Tests each configured AI provider API with a minimal prompt
4. Prints a summary report

Usage:
    python -m scripts.audit_pipeline
"""

from __future__ import annotations

import asyncio
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# Ensure the project root is on sys.path so imports work
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(PROJECT_ROOT / ".env")


# ═══════════════════════════════════════════════════════════════════════════════
# 1. TELEGRAM PIPELINE AUDIT
# ═══════════════════════════════════════════════════════════════════════════════

async def audit_telegram() -> dict[str, str]:
    """Send a test message to every configured Telegram topic thread.

    Returns a dict of {thread_name: "OK" | error_message}.
    """
    from telegram import Bot

    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    group_id = os.getenv("TELEGRAM_GROUP_ID", "")

    if not token:
        return {"_global": "TELEGRAM_BOT_TOKEN not set — skipping Telegram audit"}
    if not group_id:
        return {"_global": "TELEGRAM_GROUP_ID not set — skipping Telegram audit"}

    bot = Bot(token=token)

    # All topic threads from .env / config.py
    threads: dict[str, int] = {
        "Liquidity":    int(os.getenv("TELEGRAM_LIQUIDITY_THREAD_ID", "1037")),
        "SVI":          int(os.getenv("TELEGRAM_SVI_THREAD_ID", "1035")),
        "Buy/Sell":     int(os.getenv("TELEGRAM_BUYSELL_THREAD_ID", "1033")),
        "Delta":        int(os.getenv("TELEGRAM_DELTA_THREAD_ID", "1041")),
        "Hedging":      int(os.getenv("TELEGRAM_HEDGING_THREAD_ID", "1046")),
        "Large Trades": int(os.getenv("TELEGRAM_LARGE_TRADES_THREAD_ID", "1039")),
        "Absorption":   int(os.getenv("TELEGRAM_ABSORPTION_THREAD_ID", "1050")),
        "Monitoring":   int(os.getenv("TELEGRAM_MONITORING_THREAD_ID", "1")),
        "UOA":          int(os.getenv("TELEGRAM_UOA_THREAD_ID", "2")),
        "Briefs":       int(os.getenv("TELEGRAM_BRIEFS_THREAD_ID", "3")),
    }

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    results: dict[str, str] = {}

    for name, thread_id in threads.items():
        try:
            kwargs: dict[str, object] = {
                "chat_id": group_id,
                "text": f"[AUDIT] {name} thread test -- {now}",
            }
            # thread_id == 1 means the General topic — no message_thread_id needed
            if thread_id != 1:
                kwargs["message_thread_id"] = thread_id

            await bot.send_message(**kwargs)
            results[name] = "OK"
        except Exception as exc:
            results[name] = f"FAIL: {exc}"

    return results


# ═══════════════════════════════════════════════════════════════════════════════
# 2. AI PROVIDER API AUDIT
# ═══════════════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = "You are a test assistant. Reply with exactly: AUDIT_OK"
USER_PROMPT = "Respond with the single word AUDIT_OK and nothing else."


async def test_claude(api_key: str) -> dict:
    """Test Anthropic Claude API."""
    import anthropic

    start = time.monotonic()
    client = anthropic.AsyncAnthropic(api_key=api_key)
    message = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=64,
        temperature=0.0,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": USER_PROMPT}],
    )
    elapsed = (time.monotonic() - start) * 1000
    text = message.content[0].text.strip()
    return {
        "status": "OK" if "AUDIT_OK" in text else f"UNEXPECTED: {text[:100]}",
        "model": "claude-sonnet-4-20250514",
        "tokens": message.usage.input_tokens + message.usage.output_tokens,
        "latency_ms": round(elapsed),
        "response": text[:200],
    }


async def test_deepseek(api_key: str) -> dict:
    """Test DeepSeek API."""
    import httpx

    start = time.monotonic()
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            "https://api.deepseek.com/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": USER_PROMPT},
                ],
                "temperature": 0.0,
                "max_tokens": 64,
            },
        )
    elapsed = (time.monotonic() - start) * 1000
    data = resp.json()

    if resp.status_code != 200:
        return {
            "status": f"FAIL: HTTP {resp.status_code}",
            "model": "deepseek-chat",
            "error": str(data),
            "latency_ms": round(elapsed),
        }

    text = data["choices"][0]["message"]["content"].strip()
    usage = data.get("usage", {})
    return {
        "status": "OK" if "AUDIT_OK" in text else f"UNEXPECTED: {text[:100]}",
        "model": "deepseek-chat",
        "tokens": usage.get("total_tokens", 0),
        "latency_ms": round(elapsed),
        "response": text[:200],
    }


async def test_grok(api_key: str) -> dict:
    """Test xAI Grok API."""
    import httpx

    start = time.monotonic()
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            "https://api.x.ai/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "grok-3-mini",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": USER_PROMPT},
                ],
                "temperature": 0.0,
                "max_tokens": 64,
            },
        )
    elapsed = (time.monotonic() - start) * 1000
    data = resp.json()

    if resp.status_code != 200:
        return {
            "status": f"FAIL: HTTP {resp.status_code}",
            "model": "grok-3-mini",
            "error": str(data),
            "latency_ms": round(elapsed),
        }

    text = data["choices"][0]["message"]["content"].strip()
    usage = data.get("usage", {})
    return {
        "status": "OK" if "AUDIT_OK" in text else f"UNEXPECTED: {text[:100]}",
        "model": "grok-3-mini",
        "tokens": usage.get("total_tokens", 0),
        "latency_ms": round(elapsed),
        "response": text[:200],
    }


async def test_gemini(api_key: str) -> dict:
    """Test Google Gemini API."""
    start = time.monotonic()
    from google import genai

    client = genai.Client(api_key=api_key)
    response = await client.aio.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"System: {SYSTEM_PROMPT}\n\nUser: {USER_PROMPT}",
        config=genai.types.GenerateContentConfig(
            temperature=0.0,
            max_output_tokens=64,
        ),
    )
    elapsed = (time.monotonic() - start) * 1000
    text = (response.text or "").strip()
    tokens = 0
    if response.usage_metadata:
        tokens = (
            getattr(response.usage_metadata, "prompt_token_count", 0)
            + getattr(response.usage_metadata, "candidates_token_count", 0)
        )
    return {
        "status": "OK" if "AUDIT_OK" in text else f"UNEXPECTED: {text[:100]}",
        "model": "gemini-2.5-flash",
        "tokens": tokens,
        "latency_ms": round(elapsed),
        "response": text[:200],
    }


async def test_openrouter(api_key: str) -> dict:
    """Test OpenRouter API."""
    import httpx

    start = time.monotonic()
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "anthropic/claude-sonnet-4-20250514",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": USER_PROMPT},
                ],
                "temperature": 0.0,
                "max_tokens": 64,
            },
        )
    elapsed = (time.monotonic() - start) * 1000
    data = resp.json()

    if resp.status_code != 200:
        return {
            "status": f"FAIL: HTTP {resp.status_code}",
            "model": "anthropic/claude-sonnet-4-20250514",
            "error": str(data),
            "latency_ms": round(elapsed),
        }

    text = data["choices"][0]["message"]["content"].strip()
    usage = data.get("usage", {})
    return {
        "status": "OK" if "AUDIT_OK" in text else f"UNEXPECTED: {text[:100]}",
        "model": "anthropic/claude-sonnet-4-20250514",
        "tokens": usage.get("total_tokens", 0),
        "latency_ms": round(elapsed),
        "response": text[:200],
    }


AI_PROVIDERS = {
    "Claude": ("ANTHROPIC_API_KEY", test_claude),
    "DeepSeek": ("DEEPSEEK_API_KEY", test_deepseek),
    "Grok": ("GROK_API_KEY", test_grok),
    "Gemini": ("GEMINI_API_KEY", test_gemini),
    "OpenRouter": ("OPENROUTER_API_KEY", test_openrouter),
}


async def audit_ai_providers() -> dict[str, dict]:
    """Test all configured AI providers. Returns {provider_name: result_dict}."""
    results: dict[str, dict] = {}

    for name, (env_key, test_fn) in AI_PROVIDERS.items():
        api_key = os.getenv(env_key, "")
        if not api_key:
            results[name] = {"status": "SKIPPED (no API key)", "env_var": env_key}
            continue

        try:
            results[name] = await test_fn(api_key)
        except Exception as exc:
            results[name] = {"status": f"ERROR: {exc}"}

    return results


# ═══════════════════════════════════════════════════════════════════════════════
# 3. BACKEND STRUCTURE AUDIT
# ═══════════════════════════════════════════════════════════════════════════════

def audit_backend_structure() -> dict[str, str]:
    """Verify that all critical backend modules can be imported."""
    modules = [
        ("Config", "booksmart.config"),
        ("EventBus", "booksmart.core.event_bus"),
        ("Core Types", "booksmart.core.types"),
        ("Telegram Bot", "booksmart.telegram.bot"),
        ("Telegram Formatters", "booksmart.telegram.formatters"),
        ("AI Providers", "booksmart.ai.providers"),
        ("AI Orchestrator", "booksmart.ai.orchestrator"),
        ("AI Context Engine", "booksmart.ai.context_engine"),
        ("AI Prompt Builder", "booksmart.ai.prompt_builder"),
        ("Monitoring Service", "booksmart.monitoring.service"),
        ("Monitoring Watchdog", "booksmart.monitoring.watchdog"),
        ("Delta Tracker", "booksmart.indicators.delta.tracker"),
        ("SVI Tracker", "booksmart.indicators.svi.tracker"),
        ("Buy/Sell Detection", "booksmart.indicators.buysell_program.detection_manager"),
        ("Absorption Detector", "booksmart.indicators.absorption.detector"),
        ("Liquidity Heatmap", "booksmart.indicators.liquidity.heatmap"),
        ("Killzone Scheduler", "booksmart.killzones.scheduler"),
        ("Signals Repository", "booksmart.signals.repository"),
        ("Briefs Repository", "booksmart.briefs.repository"),
    ]

    results: dict[str, str] = {}
    for name, module_path in modules:
        try:
            __import__(module_path)
            results[name] = "OK"
        except Exception as exc:
            results[name] = f"IMPORT FAIL: {exc}"

    return results


# ═══════════════════════════════════════════════════════════════════════════════
# 4. EVENT BUS WIRING AUDIT
# ═══════════════════════════════════════════════════════════════════════════════

def audit_event_wiring() -> dict[str, str]:
    """Check that every event type used in main.py has a corresponding formatter."""
    results: dict[str, str] = {}

    # Check formatters exist for each broadcast type
    from booksmart.telegram import formatters

    formatter_checks = {
        "format_liquidity_cob": hasattr(formatters, "format_liquidity_cob"),
        "format_svi_alert": hasattr(formatters, "format_svi_alert"),
        "format_buysell_program": hasattr(formatters, "format_buysell_program"),
        "format_delta_snapshot": hasattr(formatters, "format_delta_snapshot"),
        "format_liquidity_marker_event": hasattr(formatters, "format_liquidity_marker_event"),
        "format_hedging_pressure": hasattr(formatters, "format_hedging_pressure"),
        "format_large_trade": hasattr(formatters, "format_large_trade"),
        "format_absorption": hasattr(formatters, "format_absorption"),
        "format_signal": hasattr(formatters, "format_signal"),
        "format_signal_update": hasattr(formatters, "format_signal_update"),
    }

    for name, present in formatter_checks.items():
        results[name] = "OK" if present else "MISSING"

    # Check bot broadcast methods
    from booksmart.telegram.bot import BookSmartBot

    broadcast_checks = {
        "broadcast_liquidity_snapshot": hasattr(BookSmartBot, "broadcast_liquidity_snapshot"),
        "broadcast_svi": hasattr(BookSmartBot, "broadcast_svi"),
        "broadcast_buysell": hasattr(BookSmartBot, "broadcast_buysell"),
        "broadcast_delta_snapshot": hasattr(BookSmartBot, "broadcast_delta_snapshot"),
        "broadcast_hedging": hasattr(BookSmartBot, "broadcast_hedging"),
        "broadcast_large_trade": hasattr(BookSmartBot, "broadcast_large_trade"),
        "broadcast_absorption": hasattr(BookSmartBot, "broadcast_absorption"),
        "broadcast_monitoring": hasattr(BookSmartBot, "broadcast_monitoring"),
        "broadcast_uoa": hasattr(BookSmartBot, "broadcast_uoa"),
        "broadcast_brief": hasattr(BookSmartBot, "broadcast_brief"),
        "broadcast_signal": hasattr(BookSmartBot, "broadcast_signal"),
        "broadcast_signal_update": hasattr(BookSmartBot, "broadcast_signal_update"),
        "broadcast_program": hasattr(BookSmartBot, "broadcast_program"),
        "broadcast_svi_alert": hasattr(BookSmartBot, "broadcast_svi_alert"),
    }

    for name, present in broadcast_checks.items():
        results[name] = "OK" if present else "MISSING"

    return results


# ═══════════════════════════════════════════════════════════════════════════════
# 5. CONFIG CONSISTENCY AUDIT
# ═══════════════════════════════════════════════════════════════════════════════

def audit_config_consistency() -> dict[str, str]:
    """Verify .env config values are consistent with code defaults."""
    results: dict[str, str] = {}

    # Check required env vars
    critical_vars = [
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_GROUP_ID",
        "ANTHROPIC_API_KEY",
        "DEEPSEEK_API_KEY",
    ]
    for var in critical_vars:
        val = os.getenv(var, "")
        results[var] = "SET" if val else "EMPTY"

    # Check AI role config
    macro_provider = os.getenv("AI_MACRO_PROVIDER", "claude")
    micro_provider = os.getenv("AI_MICRO_PROVIDER", "deepseek")
    macro_key_var = {
        "claude": "ANTHROPIC_API_KEY",
        "deepseek": "DEEPSEEK_API_KEY",
        "grok": "GROK_API_KEY",
        "gemini": "GEMINI_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
    }

    macro_key = os.getenv(macro_key_var.get(macro_provider, ""), "")
    micro_key = os.getenv(macro_key_var.get(micro_provider, ""), "")
    results[f"Macro provider ({macro_provider})"] = "KEY SET" if macro_key else "KEY MISSING"
    results[f"Micro provider ({micro_provider})"] = "KEY SET" if micro_key else "KEY MISSING"

    return results


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def print_section(title: str, results: dict, indent: int = 2) -> None:
    """Pretty-print an audit section."""
    prefix = " " * indent
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")
    for key, value in results.items():
        if isinstance(value, dict):
            status = value.get("status", "?")
            icon = "+" if "OK" in status else ("-" if "SKIP" in status else "X")
            print(f"{prefix}[{icon}] {key}: {status}")
            for k, v in value.items():
                if k != "status":
                    print(f"{prefix}    {k}: {v}")
        else:
            icon = "+" if value == "OK" or value == "SET" or value == "KEY SET" else (
                "-" if "SKIP" in str(value) else "X"
            )
            print(f"{prefix}[{icon}] {key}: {value}")


async def run_audit() -> None:
    print("\n" + "=" * 60)
    print("  BOOKSMART FULL PIPELINE AUDIT")
    print(f"  {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print("=" * 60)

    # 1. Backend structure
    print("\n>>> Checking backend module imports...")
    backend_results = audit_backend_structure()
    print_section("BACKEND MODULE IMPORTS", backend_results)

    # 2. Event wiring
    print("\n>>> Checking event bus wiring...")
    wiring_results = audit_event_wiring()
    print_section("EVENT BUS WIRING (Formatters + Broadcast Methods)", wiring_results)

    # 3. Config consistency
    print("\n>>> Checking config consistency...")
    config_results = audit_config_consistency()
    print_section("CONFIG CONSISTENCY", config_results)

    # 4. Telegram audit
    print("\n>>> Sending test messages to all Telegram threads...")
    telegram_results = await audit_telegram()
    print_section("TELEGRAM TOPIC THREADS", telegram_results)

    # 5. AI provider audit
    print("\n>>> Testing AI provider APIs...")
    ai_results = await audit_ai_providers()
    print_section("AI PROVIDER APIS", ai_results)

    # Summary
    total_checks = 0
    passed = 0
    failed = 0
    skipped = 0

    for section in [backend_results, wiring_results, config_results, telegram_results, ai_results]:
        for key, value in section.items():
            total_checks += 1
            status = value.get("status", value) if isinstance(value, dict) else value
            if status in ("OK", "SET", "KEY SET"):
                passed += 1
            elif "SKIP" in str(status):
                skipped += 1
            else:
                failed += 1

    print(f"\n{'=' * 60}")
    print("  AUDIT SUMMARY")
    print(f"{'=' * 60}")
    print(f"  Total checks: {total_checks}")
    print(f"  Passed:       {passed}")
    print(f"  Failed:       {failed}")
    print(f"  Skipped:      {skipped}")
    print(f"{'=' * 60}")

    if failed > 0:
        print("\n  !!! AUDIT FOUND FAILURES — review above for details !!!")
    else:
        print("\n  All checks passed or skipped (no failures).")
    print()


if __name__ == "__main__":
    asyncio.run(run_audit())
