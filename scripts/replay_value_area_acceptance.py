#!/usr/bin/env python3
"""Replay the value-area acceptance tracker over stored tape. READ-ONLY.

Layer 2, leg L2e of ``tasks/vp-upgrade-implementation-2026-09-22.md``. The
measurement lives in two modules the script only drives: ``acceptance_replay``
segments and runs the real tracker over ``Session`` objects, and
``acceptance_scoring`` scores the runs against the tape that followed. Nothing
here reimplements either half, and no phase writes to the database.

The phases run in order, because each one's verdict is the next one's
precondition: ``parity`` is the control that says the live code and the replay
agree at all, ``fit`` may not start until parity passed, and ``holdout`` may not
start until the fit is committed and unchanged. The refusals are the plan's
I16, I17 and the frozen-contract rule, not politeness.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from datetime import datetime

from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker
from booksmart.research.acceptance_replay import EpisodeKey, Session

PHASES = ("parity", "fit", "holdout", "r8", "bar")
PRODUCTS = ("GC", "ES", "NQ")
DEFAULT_OUT = "tasks/vp-acceptance-replay"


def assemble_sessions(
    print_rows: list[dict[str, str]],
    close_rows: list[dict[str, str]],
    bar_rows: list[dict[str, str]],
) -> list[Session]:
    """One CME day per kept instrument, with every minute of its tape."""
    raise NotImplementedError


def assemble_bar_sessions(bar_rows: list[dict[str, str]], tick: float) -> list[Session]:
    """The same sessions, with each bar's volume spread over its own tick grid."""
    raise NotImplementedError


def current_cme_day_start(now: datetime) -> datetime:
    """The last 17:00 New York at or before ``now``, in UTC."""
    raise NotImplementedError


def live_profile_factory(product_id: str) -> Callable[[], VolumeProfileTracker]:
    """A tracker built exactly as the product's own service builds one."""
    raise NotImplementedError


def parity_universe(
    stored: list[EpisodeKey], sessions: list[Session]
) -> tuple[list[EpisodeKey], list[EpisodeKey]]:
    """The stored rows the replay covered, and the rest."""
    raise NotImplementedError


def precision_eligible(
    key: EpisodeKey,
    spans: dict[str, tuple[datetime, datetime]],
    live_minutes: set[tuple[str, datetime]],
) -> bool:
    """Whether a replayed episode is inside the instrument's stored span."""
    raise NotImplementedError


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Replay the value-area acceptance tracker over stored tape. READ-ONLY."
    )
    parser.add_argument("--phase", required=True, choices=PHASES)
    parser.add_argument("--product", default="all", choices=(*PRODUCTS, "all"))
    parser.add_argument("--out", default=DEFAULT_OUT)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run one phase. The ``VOLUME_PROFILE_`` refusal is not wired up yet."""
    _parser().parse_args(argv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
