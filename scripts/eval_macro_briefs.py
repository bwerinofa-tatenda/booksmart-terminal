"""Offline evaluation harness for macro briefs.

Replays historical contexts through the brief pipeline and scores them
with an LLM judge. Supports comparison of technique stacks.

Usage (from project root — NOT inside Docker):

    python scripts/eval_macro_briefs.py --limit 10
    python scripts/eval_macro_briefs.py --killzone NY2 --output results.json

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
    BRIEF_AXES,
    BriefJudge,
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


def _load_briefs_from_db(
    *,
    limit: int = 50,
    killzone: str | None = None,
) -> list[dict]:
    """Load historical briefs from ``booksmart_data.market_briefs``.

    Reads over the read-only ``booksmart_ro`` Postgres role (``$BOOKSMART_RO_URL``;
    see ``scripts/sql/booksmart_ro.sql``), falling back to ``$DATABASE_URL``.
    Returns dicts with 'content', 'killzone', 'session', 'generated_at'.
    """
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from src.booksmart.briefs.repository import MarketBriefModel

    ro_url = os.getenv("BOOKSMART_RO_URL")
    if not ro_url:
        if os.getenv("DATABASE_SQLITE_PATH"):
            logger.warning(
                "DATABASE_SQLITE_PATH is deprecated (options.db retired). Set "
                "BOOKSMART_RO_URL to the booksmart_data read-only role."
            )
        ro_url = os.getenv("DATABASE_URL", "").replace("+asyncpg", "+psycopg2")
    if not ro_url:
        raise SystemExit(
            "No database URL configured — set BOOKSMART_RO_URL (preferred) or DATABASE_URL."
        )
    engine = create_engine(ro_url)
    ReadOnlySession = sessionmaker(bind=engine)

    briefs = []
    with ReadOnlySession() as db:
        query = db.query(MarketBriefModel).filter(
            MarketBriefModel.is_weekly.is_(False)
        )
        if killzone:
            query = query.filter(MarketBriefModel.killzone == killzone)
        query = query.order_by(MarketBriefModel.generated_at.desc()).limit(limit)

        for row in query.all():
            briefs.append({
                "id": row.id,
                "content": row.content,
                "killzone": row.killzone,
                "session": row.session,
                "generated_at": row.generated_at.isoformat() if row.generated_at else None,
            })

    return briefs


async def run_eval(
    *,
    limit: int = 10,
    killzone: str | None = None,
    output_path: str | None = None,
    judge_provider: str = "claude",
    judge_model: str = "claude-opus-4-6",
) -> None:
    """Run the evaluation pipeline."""
    providers = _build_provider_manager()

    available = providers.get_stats()["available_providers"]
    if not available:
        print("ERROR: No AI providers configured. Set ANTHROPIC_API_KEY or DEEPSEEK_API_KEY.")
        sys.exit(1)

    if judge_provider not in available:
        print(f"WARNING: Judge provider '{judge_provider}' not available. Using: {available[0]}")
        judge_provider = available[0]

    # Load briefs
    print(f"Loading briefs from database (limit={limit}, killzone={killzone or 'all'})...")
    briefs = _load_briefs_from_db(limit=limit, killzone=killzone)

    if not briefs:
        print("No briefs found in database. Run the system first to generate briefs.")
        sys.exit(0)

    print(f"Loaded {len(briefs)} briefs")

    # Judge
    judge = BriefJudge(
        providers,
        judge_provider=judge_provider,
        judge_model=judge_model,
    )

    brief_texts = [b["content"] for b in briefs]
    results = await judge.score_batch(brief_texts)

    # Report
    report = format_eval_report(results, axes=BRIEF_AXES, title="Macro Brief Evaluation")
    print("\n" + report)

    # Save results
    if output_path:
        output_data = {
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
            "judge_provider": judge_provider,
            "judge_model": judge_model,
            "total_briefs": len(briefs),
            "results": [],
        }
        for brief, result in zip(briefs, results, strict=True):
            entry = {
                "brief_id": brief.get("id"),
                "killzone": brief.get("killzone"),
                "generated_at": brief.get("generated_at"),
                "mean_score": result.mean_score,
                "passes_threshold": result.passes_threshold(),
                "axis_scores": result.scores_dict,
                "error": result.error,
            }
            output_data["results"].append(entry)

        Path(output_path).write_text(json.dumps(output_data, indent=2))
        print(f"\nResults saved to {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate macro briefs with LLM judge")
    parser.add_argument("--limit", type=int, default=10, help="Max briefs to evaluate")
    parser.add_argument("--killzone", type=str, default=None, help="Filter by killzone name")
    parser.add_argument("--output", type=str, default=None, help="Output JSON path")
    parser.add_argument("--judge-provider", type=str, default="claude", help="Judge AI provider")
    parser.add_argument("--judge-model", type=str, default="claude-opus-4-6", help="Judge model")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    asyncio.run(
        run_eval(
            limit=args.limit,
            killzone=args.killzone,
            output_path=args.output,
            judge_provider=args.judge_provider,
            judge_model=args.judge_model,
        )
    )


if __name__ == "__main__":
    main()
