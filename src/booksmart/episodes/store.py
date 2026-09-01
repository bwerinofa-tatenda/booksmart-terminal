"""The one seam between a detector and the episode log.

Detectors resolve candidates; they do not know a table key, a row shape or when
persistence is off. Keeping that in one place is what lets locked decision 3's
"every verdict produces a row" hold across every pattern rather than depending on
each detector remembering it.
"""

from __future__ import annotations

from typing import Protocol

from booksmart.core import runtime_flags
from booksmart.core.models import episode_event_to_row_dict, gate_decision_to_row_dict

from .events import EpisodeEvent
from .ledger import EmissionDecision

TABLE_KEY = "pattern_episodes"
GATE_TABLE_KEY = "ledger_gate_decisions"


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


def record_gate_decision(
    decision: EmissionDecision,
    *,
    instrument: str,
    decay_half_life_s: float,
    batch_writer: _BatchWriter | None,
) -> None:
    """Queue one gate evaluation for the batch writer.

    Every evaluation, not only the ones that armed. A store holding the
    numerator alone can say how often the gate fired and never how often it was
    reached and refused, which is the question a threshold fit asks.

    Seeding is suppressed for the reason above: the replayed window would be
    counted twice in exactly that fit.
    """
    if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
        return
    batch_writer.add(
        GATE_TABLE_KEY,
        gate_decision_to_row_dict(
            decision, instrument=instrument, decay_half_life_s=decay_half_life_s
        ),
    )
