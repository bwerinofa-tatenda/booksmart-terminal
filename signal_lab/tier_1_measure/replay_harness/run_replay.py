#!/usr/bin/env python
"""CLI entry point for the offline signal-replay harness.

Reads ``booksmart_data.signal_attempts`` over the read-only ``booksmart_ro``
Postgres role by default (``$BOOKSMART_RO_URL``; see
``scripts/sql/booksmart_ro.sql``). Pass ``--db-path`` only to override with an
explicit SQLAlchemy URL or a local SQLite copy.

Usage (stub mode — no tokens spent)::

    python signal_lab/tier_1_measure/replay_harness/run_replay.py \\
        --since 2026-05-10 --until 2026-05-17 \\
        --label baseline \\
        --output signal_lab/tier_1_measure/results/baseline.csv

Live mode (real LLM calls)::

    set RUN_REPLAY_LIVE=1
    python signal_lab/tier_1_measure/replay_harness/run_replay.py \\
        --since 2026-05-10 --until 2026-05-17 \\
        --label candidate \\
        --output signal_lab/tier_1_measure/results/candidate.csv

Compare two runs::

    python signal_lab/tier_1_measure/replay_harness/run_replay.py \\
        --compare signal_lab/tier_1_measure/results/baseline.csv \\
                  signal_lab/tier_1_measure/results/candidate.csv \\
        --output signal_lab/tier_1_measure/results/report.md
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from booksmart.ai.prompt_builder import PromptBuilder

from . import loaders, report, runner



def _parse_date(s: str) -> datetime:
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


def _run_replay(args: argparse.Namespace) -> None:
    attempts = loaders.load_attempts(
        args.db_path,
        since=_parse_date(args.since) if args.since else None,
        until=_parse_date(args.until) if args.until else None,
        limit=args.limit,
    )

    if not attempts:
        print("No attempts found in the given window.")
        return

    prompt_builder = PromptBuilder()

    if runner.is_live_mode():
        print(
            f"WARNING: Live mode enabled. Approximately {len(attempts)} LLM "
            f"calls will be made. Press Ctrl+C to abort.",
            file=sys.stderr,
        )
        # Lazy import to avoid pulling in provider deps in stub mode
        from booksmart.ai.providers import ProviderManager

        pm = ProviderManager()
        provider = _LiveProviderAdapter(pm)
    else:
        provider = runner.StubReplayProvider()

    results: list[dict] = []
    for i, attempt in enumerate(attempts, 1):
        result = runner.replay_one(attempt, prompt_builder, provider)
        results.append(result)
        tag = f"[{i}/{len(attempts)}]"
        orig = result["original_outcome"]
        replay = result["replay_outcome"]
        print(f"{tag} id={result['id']} {orig} -> {replay}")

    report.write_csv(results, args.output)
    print(f"\nWrote {len(results)} rows to {args.output}")


def _run_compare(args: argparse.Namespace) -> None:
    md = report.compare(args.compare[0], args.compare[1])
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    print(f"Report written to {args.output}")


class _LiveProviderAdapter:
    """Adapts ``ProviderManager`` to the ``ReplayProvider`` protocol."""

    def __init__(self, pm) -> None:
        self._pm = pm

    def generate(self, system: str, user: str) -> str:
        import asyncio

        async def _call():
            return await self._pm.generate(
                system_prompt=system,
                user_prompt=user,
                provider="deepseek",
                model="deepseek-v4-flash",
            )

        return asyncio.run(_call())


def main(argv: list[str] | None = None) -> None:
    # Load .env at CLI time (NOT import time): importing this module for its
    # helpers in tests must not leak host/prod env into the test session.
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")
    parser = argparse.ArgumentParser(
        description="Offline signal-replay harness",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--db-path",
        default=None,
        help=(
            "booksmart_data connection URL (or a local SQLite copy). "
            "Defaults to $BOOKSMART_RO_URL."
        ),
    )
    parser.add_argument("--since", help="Start date (ISO 8601)")
    parser.add_argument("--until", help="End date (ISO 8601)")
    parser.add_argument("--limit", type=int, default=500, help="Max attempts to load (default 500)")
    parser.add_argument("--label", default="run", help="Label for the run (informational)")
    parser.add_argument("--output", required=True, help="Output path (CSV for replay, MD for compare)")
    parser.add_argument(
        "--compare",
        nargs=2,
        metavar=("BASELINE", "CANDIDATE"),
        help="Compare two CSV files instead of running a replay",
    )
    parser.add_argument("--live", action="store_true", help="Enable live LLM calls (alias for RUN_REPLAY_LIVE=1)")

    args = parser.parse_args(argv)

    if args.live:
        import os
        os.environ["RUN_REPLAY_LIVE"] = "1"

    if args.compare:
        _run_compare(args)
    else:
        _run_replay(args)


if __name__ == "__main__":
    main()
