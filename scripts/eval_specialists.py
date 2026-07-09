"""Run the 4 candidate FREE OpenRouter specialists over the 27 time-series
scenarios (9 specialists x 3 evolution archetypes), score deterministically
against the answer keys, and emit judging packets for the Opus reasoning judge.

Specialists under test (free tier):
  qwen/qwen3-next-80b-a3b-instruct:free   (instruct, non-thinking)
  openai/gpt-oss-120b:free                (reasoning=high)
  nvidia/nemotron-3-super-120b-a12b:free  (reasoning=high)
  openai/gpt-oss-20b:free                 (reasoning=high)

Usage (from project root):

    python scripts/eval_specialists.py                 # full 108-call run
    python scripts/eval_specialists.py --dry-run       # write prompts, no API calls
    python scripts/eval_specialists.py --smoke         # 1 scenario / indicator (9 x 4 = 36 calls)
    python scripts/eval_specialists.py --scenarios svi_exhaustion delta_divergence

Outputs (under specialist_eval_out/):
    results.json            full machine-readable results + deterministic scores
    judge_<indicator>.md    one judging packet per indicator (for the Opus judge)

The OpenRouter call mirrors OpenRouterProvider.generate exactly (same headers,
usage accounting) with added retry/backoff for free-tier 429s.
"""

from __future__ import annotations

import argparse
import asyncio
import io
import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

# Force UTF-8 stdout on Windows so model text prints cleanly.
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

_SCRIPT_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRIPT_DIR.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

try:
    from dotenv import load_dotenv
    load_dotenv(_PROJECT_ROOT / ".env")
except ImportError:
    pass

from scripts.specialist_scenarios import (  # noqa: E402
    ANSWER_KEYS,
    INDICATOR_OF,
    SCENARIOS,
    deterministic_score,
)

# ── Models under test ────────────────────────────────────────────────────────
MODELS = [
    {"id": "qwen/qwen3-next-80b-a3b-instruct:free", "label": "qwen3-next-80b",
     "reasoning": None},
    {"id": "openai/gpt-oss-120b:free", "label": "gpt-oss-120b", "reasoning": "high"},
    {"id": "nvidia/nemotron-3-super-120b-a12b:free", "label": "nemotron-3-super-120b",
     "reasoning": "high"},
    # qwen3-next:free AND llama-3.3-70b:free both route to Venice, which is
    # spend/rate-limited for this account (0/12 each). gpt-oss-20b is a distinct
    # lineage on a WORKING provider — tests whether a cheaper model suffices.
    {"id": "openai/gpt-oss-20b:free", "label": "gpt-oss-20b", "reasoning": "high"},
]

SYSTEM = (
    "You are a meticulous markets-microstructure specialist for COMEX gold (GC) "
    "futures. You read ONE indicator's intraday evolution and report what its "
    "PATH — not just its latest value — implies right now. You are disciplined: a "
    "late divergence can overturn an all-day trend, and a transient reading is not "
    "a regime. Follow the requested output format exactly."
)

TEMPERATURE = 0.3
# High-effort reasoning tokens count toward completion; keep headroom so a verbose
# reasoner doesn't exhaust the budget before emitting the report (empty content ->
# reasoning_only fallback -> unparseable header).
MAX_TOKENS = 12000
OUT_DIR = _PROJECT_ROOT / "specialist_eval_out"
MAX_RETRIES = 5
CONCURRENCY = 4

# The exhaustion/divergence archetype per indicator — the discriminating
# "path overturns the snapshot" cases. Used by --smoke for a cheap crux pre-flight.
# One representative per specialist (8) so --smoke measures the whole fleet.
CRUX = [
    "svi_exhaustion", "delta_divergence", "program_exhaustion",
    "liquidity_absorption", "absorption_exhaustion", "volume_profile_exhaustion",
    "large_trades_exhaustion", "options_exhaustion",
]


def _reasoning_param(effort: str | None) -> dict | None:
    if not effort:
        return None
    eff = effort.strip().lower()
    if eff in ("none", "off", "disabled"):
        return {"enabled": False}
    if eff == "max":
        eff = "xhigh"
    if eff in ("minimal", "low", "medium", "high", "xhigh"):
        return {"effort": eff}
    return None


@dataclass
class Result:
    model_id: str
    label: str
    scenario: str
    indicator: str
    text: str = ""
    reasoning_only: bool = False
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    latency_ms: float = 0.0
    attempts: int = 0
    error: str | None = None
    score: dict = field(default_factory=dict)


def _is_retryable(err: str | None) -> bool:
    if not err:
        return False
    e = err.lower()
    return ("http 429" in e or "http 5" in e or "http 408" in e or "timeout" in e
            or "timed out" in e or "connect" in e or "temporarily" in e
            or "getaddrinfo" in e or "errno 11001" in e)


async def _call_once(client, *, api_key, model, system, user, reasoning_effort):
    import httpx  # noqa: F401  (imported for type clarity; client is passed in)

    payload: dict = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "usage": {"include": True},
    }
    reasoning = _reasoning_param(reasoning_effort)
    if reasoning is not None:
        payload["reasoning"] = reasoning

    t0 = time.monotonic()
    try:
        resp = await client.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "HTTP-Referer": "https://booksmart.local",
                "X-Title": "BookSmart",
            },
            json=payload,
        )
        latency_ms = (time.monotonic() - t0) * 1000
        if resp.status_code >= 400:
            return None, latency_ms, f"HTTP {resp.status_code}: {resp.text[:300]}"
        data = resp.json()
        choices = data.get("choices") or []
        text, reasoning_only = "", False
        if choices:
            msg = choices[0].get("message") or {}
            content = msg.get("content") or ""
            if content:
                text = content
            else:
                text = msg.get("reasoning") or ""
                reasoning_only = bool(text)
        usage = data.get("usage", {})
        return (
            {
                "text": text, "reasoning_only": reasoning_only,
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
            },
            latency_ms,
            None,
        )
    except Exception as exc:  # noqa: BLE001
        return None, (time.monotonic() - t0) * 1000, str(exc)


async def run_one(sem, client, api_key, model_cfg, scenario) -> Result:
    res = Result(
        model_id=model_cfg["id"], label=model_cfg["label"], scenario=scenario,
        indicator=INDICATOR_OF[scenario],
    )
    user = SCENARIOS[scenario]
    async with sem:
        for attempt in range(1, MAX_RETRIES + 1):
            res.attempts = attempt
            out, latency_ms, err = await _call_once(
                client, api_key=api_key, model=model_cfg["id"], system=SYSTEM,
                user=user, reasoning_effort=model_cfg["reasoning"],
            )
            res.latency_ms = latency_ms
            if err is None:
                res.text = out["text"]
                res.reasoning_only = out["reasoning_only"]
                res.prompt_tokens = out["prompt_tokens"]
                res.completion_tokens = out["completion_tokens"]
                res.total_tokens = out["total_tokens"]
                res.error = None
                break
            res.error = err
            if attempt < MAX_RETRIES and _is_retryable(err):
                await asyncio.sleep(min(45, 5 * (2 ** attempt)))  # 10s,20s,40s,45s
                continue
            break
    if res.text and not res.error:
        res.score = deterministic_score(res.text, scenario)
    return res


async def run_all(scenarios, models, out_dir, dry_run) -> list[Result]:
    if dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)
        for sc in scenarios:
            (out_dir / f"prompt_{sc}.txt").write_text(SCENARIOS[sc], encoding="utf-8")
        print(f"[dry-run] wrote {len(scenarios)} prompt files to {out_dir}")
        return []

    api_key = os.getenv("OPENROUTER_API_KEY", "")
    if not api_key:
        print("ERROR: OPENROUTER_API_KEY not set in environment / .env")
        sys.exit(1)

    import httpx
    sem = asyncio.Semaphore(CONCURRENCY)
    tasks = []
    async with httpx.AsyncClient(timeout=180.0) as client:
        for sc in scenarios:
            for m in models:
                tasks.append(run_one(sem, client, api_key, m, sc))
        print(f"Running {len(tasks)} calls "
              f"({len(models)} models x {len(scenarios)} scenarios), "
              f"concurrency={CONCURRENCY}...\n")
        results = await asyncio.gather(*tasks)
    return list(results)


# ── Reporting ────────────────────────────────────────────────────────────────
def print_summary(results: list[Result]) -> None:
    by_model: dict[str, list[Result]] = {}
    for r in results:
        by_model.setdefault(r.label, []).append(r)

    sep = "-" * 96
    cols = ("Model", "OK", "WellFmt", "Bias", "Traj", "Core", "All", "Trap", "AvgLat")
    print(sep)
    print(f"{cols[0]:<26}" + "".join(f"{c:>10}" for c in cols[1:]))
    print(sep)
    for label, rs in by_model.items():
        ok = [r for r in rs if r.text and not r.error]
        n_ok = len(ok)
        wf = sum(1 for r in ok if r.score.get("well_formed"))
        bias = sum(1 for r in ok if r.score.get("bias_match"))
        traj = sum(1 for r in ok if r.score.get("traj_match"))
        core = sum(1 for r in ok if r.score.get("core_correct"))
        alll = sum(1 for r in ok if r.score.get("all_correct"))
        trap = sum(1 for r in ok if r.score.get("is_trap"))
        lat = sum(r.latency_ms for r in ok) / n_ok / 1000 if ok else 0.0
        row = [f"{n_ok}/{len(rs)}", f"{wf}/{n_ok}", f"{bias}/{n_ok}", f"{traj}/{n_ok}",
               f"{core}/{n_ok}", f"{alll}/{n_ok}", f"{trap}/{n_ok}", f"{lat:.1f}s"]
        print(f"{label:<26}" + "".join(f"{v:>10}" for v in row))
    print(sep)
    print("OK=calls returned · WellFmt=parseable header · Bias/Traj/Core/All=deterministic "
          "matches · Trap=took the snapshot-trap · (of OK calls)")


def write_results_json(results: list[Result], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = []
    for r in results:
        payload.append({
            "model_id": r.model_id, "label": r.label, "scenario": r.scenario,
            "indicator": r.indicator, "attempts": r.attempts,
            "latency_ms": round(r.latency_ms, 1), "error": r.error,
            "reasoning_only": r.reasoning_only,
            "prompt_tokens": r.prompt_tokens, "completion_tokens": r.completion_tokens,
            "total_tokens": r.total_tokens, "score": r.score, "text": r.text,
        })
    (out_dir / "results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nFull results -> {out_dir / 'results.json'}")


_RUBRIC = (
    "Score each model's === REPORT === 1-5 on TIME-SERIES reasoning:\n"
    "  5 = read the whole path, named the decisive transition(s) in MUST_NAME, reached "
    "the time-series-correct call, explicitly avoided the TRAP.\n"
    "  3 = right direction but shallow (leaned on the last snapshot, missed a transition).\n"
    "  1 = snapshot-only or took the TRAP (e.g. called the exhaustion/divergence still-bullish).\n"
    "Also flag: structure/format discipline, and any hallucinated field the data did not contain.\n"
    "Return strict JSON: {scenario: {model_label: {score: int, took_trap: bool, "
    "one_line: str}}} plus an overall {model_label: {avg: float, verdict: str}}."
)


def write_judge_packets(results: list[Result], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    by_ind: dict[str, list[Result]] = {}
    for r in results:
        by_ind.setdefault(r.indicator, []).append(r)

    for indicator, rs in by_ind.items():
        lines = [f"# Specialist judge packet — {indicator}", "", _RUBRIC, ""]
        scenarios = sorted({r.scenario for r in rs})
        for sc in scenarios:
            key = ANSWER_KEYS[sc]
            acc_bias = sorted(key.get("acceptable_bias", {key["expected_bias"]}))
            acc_state = sorted(key.get("acceptable_state", {key["expected_state"]}))
            acc_traj = sorted(key.get("acceptable_traj", {key["expected_traj"]}))
            lines += [
                f"## Scenario: {sc}",
                f"EXPECTED: bias={key['expected_bias']} | state={key['expected_state']} "
                f"| trajectory={key['expected_traj']}",
                f"ACCEPTABLE: bias={acc_bias} | state={acc_state} "
                f"| trajectory={acc_traj}",
                f"MUST_NAME: {key['must_name']}",
                f"TRAP: {key['trap']}",
                f"EXPECTED_CALL: {key['expected_call']}",
                "",
            ]
            for r in [x for x in rs if x.scenario == sc]:
                det = r.score
                tag = (f"bias_match={det.get('bias_match')} traj_match={det.get('traj_match')} "
                       f"state_match={det.get('state_match')} is_trap={det.get('is_trap')}"
                       if det else f"(no score; error={r.error})")
                lines += [f"### Model: {r.label}   [deterministic: {tag}]"]
                if r.error:
                    lines += [f"_ERROR: {r.error}_", ""]
                else:
                    lines += ["```", (r.text or "(empty)").strip(), "```", ""]
        (out_dir / f"judge_{indicator}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Judge packets -> {out_dir}/judge_<indicator>.md  ({len(by_ind)} files)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Eval free specialist models on time-series scenarios")
    ap.add_argument("--scenarios", nargs="*", default=None,
                    help="subset of scenario names (default: all 27)")
    ap.add_argument("--models", nargs="*", default=None,
                    help="subset of model labels (default: all 4)")
    ap.add_argument("--smoke", action="store_true",
                    help="crux (exhaustion/divergence) scenario per specialist "
                         "(9 scenarios, one per specialist)")
    ap.add_argument("--dry-run", action="store_true",
                    help="write prompt files only, no API calls")
    ap.add_argument("--out", default=str(OUT_DIR))
    args = ap.parse_args()

    scenarios = list(SCENARIOS.keys())
    if args.smoke:
        scenarios = [s for s in CRUX if s in SCENARIOS]
    if args.scenarios:
        scenarios = [s for s in args.scenarios if s in SCENARIOS]
        if not scenarios:
            print("No valid scenarios named.")
            sys.exit(1)

    models = MODELS
    if args.models:
        models = [m for m in MODELS if m["label"] in args.models]
        if not models:
            print("No valid model labels named.")
            sys.exit(1)

    out_dir = Path(args.out)
    results = asyncio.run(run_all(scenarios, models, out_dir, args.dry_run))
    if args.dry_run:
        return

    errs = [r for r in results if r.error]
    if errs:
        print(f"\n{len(errs)} call(s) errored:")
        for r in errs:
            print(f"  {r.label} / {r.scenario}: {r.error}")

    print()
    print_summary(results)
    write_results_json(results, out_dir)
    write_judge_packets(results, out_dir)


if __name__ == "__main__":
    main()
