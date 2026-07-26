"""Offline evaluation harness for micro signals.

Replays historical signal outputs through the LLM judge and scores them
against the B.11 rubric.

Usage (from project root — NOT inside Docker):

    python scripts/eval_signals.py --limit 10
    python scripts/eval_signals.py --output signal_results.json

Requires at least one AI provider API key in .env.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add project root to sys.path for direct script execution
_SCRIPT_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRIPT_DIR.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()

from src.booksmart.ai.eval import (  # noqa: E402
    SIGNAL_AXES,
    SignalJudge,
    format_eval_report,
)
from src.booksmart.ai.providers import (  # noqa: E402
    ClaudeProvider,
    DeepSeekProvider,
    ProviderManager,
)

logger = logging.getLogger(__name__)


def _build_provider_manager() -> ProviderManager:
    """Build a ProviderManager from env vars."""
    providers = ProviderManager(default="claude")

    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
    deepseek_key = os.getenv("DEEPSEEK_API_KEY", "")

    if anthropic_key:
        providers.register("claude", ClaudeProvider(anthropic_key))
    if deepseek_key:
        providers.register("deepseek", DeepSeekProvider(deepseek_key))

    return providers


def _load_signals_from_db(*, limit: int = 50) -> list[dict]:
    """Load historical signal responses from the PostgreSQL database.

    Falls back to loading from a JSONL file if the database is unavailable.
    """
    signals: list[dict] = []

    # Try loading from JSONL log first (more portable for eval)
    signal_log = os.getenv(
        "SIGNAL_EVAL_LOG",
        os.path.join(os.getenv("DATA_ROOT", "D:/booksmart-data"), "signal_eval_log.jsonl"),
    )
    if Path(signal_log).exists():
        with open(signal_log) as fh:
            for line in fh:
                line = line.strip()
                if line:
                    try:
                        signals.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
                if len(signals) >= limit:
                    break
        return signals

    logger.warning(
        "No signal eval log found at %s. "
        "To use this script, export signal data to a JSONL file with 'raw_response' entries.",
        signal_log,
    )
    return signals


async def run_eval(
    *,
    limit: int = 10,
    output_path: str | None = None,
    judge_provider: str = "claude",
    judge_model: str = "claude-opus-4-6",
) -> None:
    """Run the signal evaluation pipeline."""
    providers = _build_provider_manager()

    available = providers.get_stats()["available_providers"]
    if not available:
        print("ERROR: No AI providers configured. Set ANTHROPIC_API_KEY or DEEPSEEK_API_KEY.")
        sys.exit(1)

    if judge_provider not in available:
        print(f"WARNING: Judge provider '{judge_provider}' not available. Using: {available[0]}")
        judge_provider = available[0]

    # Load signals
    print(f"Loading signals (limit={limit})...")
    signals = _load_signals_from_db(limit=limit)

    if not signals:
        print(
            "No signals found. Create a signal eval log at "
            f"{os.getenv('DATA_ROOT', 'D:/booksmart-data')}/signal_eval_log.jsonl "
            "with one JSON object per line containing a 'raw_response' field."
        )
        sys.exit(0)

    print(f"Loaded {len(signals)} signals")

    # Judge
    judge = SignalJudge(
        providers,
        judge_provider=judge_provider,
        judge_model=judge_model,
    )

    signal_texts = [s.get("raw_response", str(s)) for s in signals]
    results = await judge.score_batch(signal_texts)

    # Report
    report = format_eval_report(results, axes=SIGNAL_AXES, title="Signal Evaluation")
    print("\n" + report)

    # Save results
    if output_path:
        output_data = {
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
            "judge_provider": judge_provider,
            "judge_model": judge_model,
            "total_signals": len(signals),
            "results": [],
        }
        for signal, result in zip(signals, results, strict=True):
            entry = {
                "signal_type": signal.get("signal_type"),
                "timestamp": signal.get("timestamp"),
                "mean_score": result.mean_score,
                "passes_threshold": result.passes_threshold(),
                "axis_scores": result.scores_dict,
                "error": result.error,
            }
            output_data["results"].append(entry)

        Path(output_path).write_text(json.dumps(output_data, indent=2))
        print(f"\nResults saved to {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate signals with LLM judge")
    parser.add_argument("--limit", type=int, default=10, help="Max signals to evaluate")
    parser.add_argument("--output", type=str, default=None, help="Output JSON path")
    parser.add_argument("--judge-provider", type=str, default="claude", help="Judge AI provider")
    parser.add_argument("--judge-model", type=str, default="claude-opus-4-6", help="Judge model")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    asyncio.run(
        run_eval(
            limit=args.limit,
            output_path=args.output,
            judge_provider=args.judge_provider,
            judge_model=args.judge_model,
        )
    )


if __name__ == "__main__":
    main()
