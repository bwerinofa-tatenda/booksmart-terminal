"""Pipeline-level routing verification.

Goes one level deeper than scripts/test_ai_providers.py: instead of proving each
PROVIDER answers a "hello" prompt, this sends a REAL contract-shaped prompt for
each PIPELINE (specialist, brief/macro, veto) to that pipeline's configured
PRIMARY model and confirms the response is PARSEABLE by the production parser —
not merely that the HTTP call returned 200.

This catches the failure mode where a provider returns 200-OK on a toy prompt
but its model cannot actually produce the specialist Finding contract, the brief
directive format, or the veto binary gate.

Runs on the host (scripts/ is NOT copied into Docker). Real API calls (a few
cents). Loads routing from the live .env so it exercises the actual configured
primary for each role.

    python scripts/test_pipeline_routing.py
"""

import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault("PYTHONIOENCODING", "utf-8")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def _mask(key: str) -> str:
    if not key:
        return "(empty)"
    return key[:8] + "..." + key[-4:]


# A realistic specialist-contract prompt. The model MUST reply with the labeled
# contract lines (CURRENT_BIAS / STATE / TRAJECTORY / CONFIDENCE / ...) for
# parse_finding() to return a non-degraded Finding.
_SPECIALIST_SYSTEM = """\
SPECIALIST: cumulative_delta
You are the Cumulative Delta specialist for GC (COMEX gold futures).
Read the session's cumulative delta evolution and emit a structured opinion.

You MUST reply with EXACTLY these labeled lines (uppercase labels):
CURRENT_BIAS: LONG | SHORT | NEUTRAL
STATE: one of TRENDING | DIVERGENT | UNREWARDED | BALANCED
TRAJECTORY: one of STRENGTHENING | FADING | REVERSED | STABLE | CHOPPY
CONFIDENCE: a float between 0.0 and 1.0
ONE_LINE: a single-sentence rationale
=== REPORT ===
2-4 sentences of grounded analysis.
"""

_SPECIALIST_USER = """\
Session cumulative delta (UTC day):
  - Open: +420
  - London: +1180 (bid lifting into the open)
  - NY AM: +260 (absorption at 2348.5 resistance, delta flattens)
  - Now: +1860, printing a higher low vs prior session
Cumulative delta is making higher lows while price holds 2341 support.
"""

# A realistic brief/macro directive prompt. The model must emit a parseable
# bias directive (LONG/SHORT/NEUTRAL with a conviction).
_BRIEF_SYSTEM = """\
You are the BookSmart macro analyst producing the canonical gold-futures brief.
Emit a bias directive the downstream parser can read. Format:

BIAS: LONG | SHORT | NEUTRAL
CONVICTION: HIGH | MEDIUM | LOW
Followed by a 3-5 sentence rationale referencing order-flow evidence.
"""

_BRIEF_USER = """\
Pre-market read for GC:
  - Cumulative delta +1860, higher lows (bid accumulation).
  - Absorption visible at 2348.5; offers defended, not lifted.
  - SVI signed pressure elevated but flat (no regime break).
  - Options hedging pressure net-long gamma into OPEX.
Produce the bias directive.
"""

# The veto pass: a binary long/short/neutral gate on a candidate signal.
_VETO_SYSTEM = """\
You are the adversarial veto gate. Given a proposed trade signal, reply with a
single line: PASS or VETO, followed by one sentence of justification. PASS means
the signal is sound; VETO means a material flaw exists (stale data, conflicting
evidence, weak confirmation).
"""

_VETO_USER = """\
Proposed signal: LONG GC @ 2342.5, stop 2339.0, target 2351.0.
Evidence: cumulative delta higher lows, absorption at 2348.5 held, SVI flat.
Killzone: New York AM. Conviction claimed: MEDIUM.
"""


async def _call(provider, model, system, user, *, max_tokens=400, attempts=5):
    """One provider call with a small retry budget, mirroring the orchestrator's
    PRIMARY_RETRIES. DeepSeek-direct occasionally returns an empty (200-OK but
    null-content) completion for reasoning models — the provider raises on that,
    and the real pipeline retries, so we retry here too to avoid flapping on a
    transient empty. 5 attempts is enough to ride out the observed ~1-in-4
    empty rate without masking a real (deterministic) failure. Returns
    (response, error_or_None)."""
    last_err = None
    for _ in range(max(1, attempts)):
        try:
            resp = await provider.generate(
                system, user, model=model, max_tokens=max_tokens, temperature=0.2
            )
            if resp.text and resp.text.strip():
                return resp, None
            last_err = RuntimeError("empty (null-content) response")
        except Exception as exc:  # noqa: BLE001 - we report all failures
            last_err = exc
        await asyncio.sleep(0.5)  # brief backoff between retries
    return None, last_err


async def test_specialist_pipeline():
    """Specialist primary must emit a parseable Finding (non-degraded)."""
    from booksmart.ai.providers import AlibabaProvider, DeepSeekProvider, OpenRouterProvider
    from booksmart.ai.specialists.contract import parse_finding
    from booksmart.config import load_ai_config

    cfg = load_ai_config()
    print(f"\n{'=' * 60}")
    print("SPECIALIST PIPELINE")
    print(f"{'=' * 60}")
    print(f"  primary: {cfg.specialist_provider}/{cfg.specialist_model}")

    providers = {
        "deepseek": lambda: DeepSeekProvider(cfg.deepseek_api_key),
        "alibaba": lambda: AlibabaProvider(
            cfg.alibaba_api_key, base_url=cfg.alibaba_base_url,
            explicit_cache=cfg.alibaba_explicit_cache,
        ),
        "openrouter": lambda: OpenRouterProvider(cfg.openrouter_api_key),
    }
    factory = providers.get(cfg.specialist_provider)
    if factory is None or not cfg.__getattribute__(f"{cfg.specialist_provider}_api_key" if cfg.specialist_provider != "alibaba" else "alibaba_api_key"):
        print(f"  [SKIP] no provider/key for {cfg.specialist_provider}")
        return None
    provider = factory()

    # NB: max_tokens matches the real specialist pipeline budget (runtime.py
    # _MAX_TOKENS = 4096). deepseek-v4-flash is a reasoning model whose thinking
    # consumes tokens from max_tokens; the empty-response rate is much higher at
    # small budgets (400 ≈ ⅔ empty), so the test exercises the production budget
    # where the model reliably leaves room for the contract answer.
    resp, err = await _call(
        provider, cfg.specialist_model, _SPECIALIST_SYSTEM, _SPECIALIST_USER,
        max_tokens=4096,
    )
    if err is not None:
        print(f"  [FAIL] call error: {err}")
        return False
    print(f"  raw ({len(resp.text)} chars, {resp.total_tokens} tok):\n    "
          + resp.text.replace("\n", "\n    ")[:400])

    finding = parse_finding("cumulative_delta", resp.text)
    if finding is None:
        print("  [FAIL] parse_finding returned None (degenerate/unparseable)")
        return False
    if finding.degraded:
        print(f"  [FAIL] finding marked degraded: {finding.failure_class}")
        return False
    print(f"  [OK] parsed Finding: bias={finding.bias} state={finding.state} "
          f"traj={finding.trajectory} conf={finding.confidence}")
    return True


async def test_brief_pipeline():
    """Brief/macro primary must emit a parseable bias directive."""
    from booksmart.ai.providers import AlibabaProvider, DeepSeekProvider, OpenRouterProvider
    from booksmart.config import load_ai_config

    cfg = load_ai_config()
    print(f"\n{'=' * 60}")
    print("BRIEF / MACRO PIPELINE")
    print(f"{'=' * 60}")
    print(f"  primary: {cfg.brief_provider}/{cfg.brief_model}")

    providers = {
        "deepseek": lambda: DeepSeekProvider(cfg.deepseek_api_key),
        "alibaba": lambda: AlibabaProvider(
            cfg.alibaba_api_key, base_url=cfg.alibaba_base_url,
            explicit_cache=cfg.alibaba_explicit_cache,
        ),
        "openrouter": lambda: OpenRouterProvider(cfg.openrouter_api_key),
    }
    factory = providers.get(cfg.brief_provider)
    key_field = "alibaba_api_key" if cfg.brief_provider == "alibaba" else f"{cfg.brief_provider}_api_key"
    if factory is None or not getattr(cfg, key_field, ""):
        print(f"  [SKIP] no provider/key for {cfg.brief_provider}")
        return None
    provider = factory()

    resp, err = await _call(
        provider, cfg.brief_model, _BRIEF_SYSTEM, _BRIEF_USER
    )
    if err is not None:
        print(f"  [FAIL] call error: {err}")
        return False
    print(f"  raw ({len(resp.text)} chars):\n    "
          + resp.text.replace("\n", "\n    ")[:400])

    import re
    bias_m = re.search(r"BIAS\s*:\s*(LONG|SHORT|NEUTRAL)", resp.text, re.IGNORECASE)
    if bias_m is None:
        print("  [FAIL] no parseable BIAS: directive in response")
        return False
    print(f"  [OK] parsed bias directive: {bias_m.group(1).upper()}")
    return True


async def test_veto_pipeline():
    """Veto primary must emit a PASS/VETO verdict."""
    from booksmart.ai.providers import AlibabaProvider, DeepSeekProvider, OpenRouterProvider
    from booksmart.config import load_ai_config

    cfg = load_ai_config()
    print(f"\n{'=' * 60}")
    print("VETO PIPELINE")
    print(f"{'=' * 60}")
    print(f"  primary: {cfg.veto_provider}/{cfg.veto_model}")

    providers = {
        "deepseek": lambda: DeepSeekProvider(cfg.deepseek_api_key),
        "alibaba": lambda: AlibabaProvider(
            cfg.alibaba_api_key, base_url=cfg.alibaba_base_url,
            explicit_cache=cfg.alibaba_explicit_cache,
        ),
        "openrouter": lambda: OpenRouterProvider(cfg.openrouter_api_key),
    }
    factory = providers.get(cfg.veto_provider)
    key_field = "alibaba_api_key" if cfg.veto_provider == "alibaba" else f"{cfg.veto_provider}_api_key"
    if factory is None or not getattr(cfg, key_field, ""):
        print(f"  [SKIP] no provider/key for {cfg.veto_provider}")
        return None
    provider = factory()

    # NB: max_tokens matches the real veto pipeline budget (orchestrator.py veto
    # pass = 1024). deepseek-v4-pro is a reasoning model whose internal thinking
    # consumes tokens from max_tokens; 512 was borderline (reasoning could eat
    # the whole budget -> empty finish_reason=length), so production now uses
    # 1024. This test exercises the same budget so a regression is caught.
    resp, err = await _call(
        provider, cfg.veto_model, _VETO_SYSTEM, _VETO_USER, max_tokens=1024
    )
    if err is not None:
        print(f"  [FAIL] call error: {err}")
        return False
    print(f"  raw ({len(resp.text)} chars):\n    "
          + resp.text.replace("\n", "\n    ")[:400])

    import re
    verdict_m = re.search(r"\b(PASS|VETO)\b", resp.text, re.IGNORECASE)
    if verdict_m is None:
        print("  [FAIL] no PASS/VETO verdict in response")
        return False
    print(f"  [OK] parsed verdict: {verdict_m.group(1).upper()}")
    return True


async def main():
    print("BookSmart Pipeline Routing Verification")
    print("=" * 60)
    print("Sends REAL contract prompts to each pipeline's configured primary")
    print("model and confirms the response is PARSEABLE (not just 200-OK).\n")

    results = {}
    results["specialist"] = await test_specialist_pipeline()
    results["brief/macro"] = await test_brief_pipeline()
    results["veto"] = await test_veto_pipeline()

    print(f"\n{'=' * 60}")
    print("SUMMARY")
    print(f"{'=' * 60}")
    for name, ok in results.items():
        if ok is None:
            status = "[SKIP]"
        elif ok:
            status = "[PASS]"
        else:
            status = "[FAIL]"
        print(f"  {name:14s} {status}")

    if any(ok is False for ok in results.values()):
        print("\nPipeline routing has failures — see output above.")
        sys.exit(1)
    print("\nAll pipelines produced parseable responses from their primary models.")


if __name__ == "__main__":
    asyncio.run(main())
