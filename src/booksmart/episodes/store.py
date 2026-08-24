"""The one seam between a detector and the episode log.

Detectors resolve candidates; they do not know a table key, a row shape or when
persistence is off. Keeping that in one place is what lets locked decision 3's
"every verdict produces a row" hold across every pattern rather than depending on
each detector remembering it.
"""

from __future__ import annotations

from typing import Protocol

from booksmart.core import runtime_flags
from booksmart.core.models import episode_event_to_row_dict

from .events import EpisodeEvent

TABLE_KEY = "pattern_episodes"


class _BatchWriter(Protocol):
    def add(self, table_key: str, row: dict) -> None: ...


def record_episode(event: EpisodeEvent, *, batch_writer: _BatchWriter | None) -> None:
    """Queue one resolved episode for the batch writer.

    Suppressed while the seeder runs, which every other persister here does for
    the same reason and which matters more for this table than for any of them.
    The seeder replays a bounded recent window on every restart, so an episode
    logged during seeding is logged again on the next one; that double-counts the
    exact base rate the log exists to measure, which is worse than losing the row.
    """
    if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
        return
    batch_writer.add(TABLE_KEY, episode_event_to_row_dict(event))
