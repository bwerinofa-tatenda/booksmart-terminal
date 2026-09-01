"""The episode row: one per resolved candidate, whatever the verdict.

Locked decision 3 is that every fit named in a DE row must be computable from
the episode log alone. A base rate is a ratio, so a log carrying only the
episodes that worked has no denominator and cannot produce one. That single
requirement is what fixes the shape here: invalidated and expired candidates
are rows, not discards, and the verdict travels as a field rather than being
implied by presence in the table.

Fields arrive with their producers, following the marker row's own history
(migrations 0030, 0032 and 0033 each added geometry once something filled it).
So magnitude components and the 60 s / 300 s follow-through samples named in
locked decision 3 are not declared here yet: they land in the commit that
computes them, with the migration that stores them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class EpisodeVerdict(str, Enum):
    """How an episode ended.

    Three terminal states, kept distinct because they say different things to a
    later fit. PROMOTED is the numerator. INVALIDATED is a rule saying no, so it
    counts against the pattern. EXPIRED is the pattern's own deadline passing
    with nothing decided, which counts against the prior that set the deadline.
    Collapsing the last two would hide which of the two needs moving.
    """

    PROMOTED = "PROMOTED"
    INVALIDATED = "INVALIDATED"
    EXPIRED = "EXPIRED"


@dataclass
class EpisodeEvent:
    """One resolved episode, ready to be logged.

    ``transitions`` carries the whole phase history rather than a fixed set of
    named columns, because phase names belong to the pattern and no two patterns
    share a vocabulary. The queryable fields that locked decision 3 requires as
    columns are the ones every pattern has in common and they are named here;
    the per-pattern history rides alongside.
    """

    episode_type: str
    instrument: str
    side: str
    level_price: float
    verdict: EpisodeVerdict
    opened_at: datetime
    resolved_at: datetime
    session_bucket: str
    """Stamped from ``opened_at``, never from the wall clock, so a replayed
    fixture carries the tape's session rather than the replay's."""
    instant_regime: str
    confirmed_regime: str
    """SVI.2: instant for the episode timestamp, confirmed for bias. Both are
    recorded as they stood when the episode opened, because the ledger reads the
    confirmed one later and the row has to say what was true at the time."""
    transitions: tuple[tuple[str, datetime], ...] = ()
    priors: dict[str, object] = field(default_factory=dict)
    """The prior parameters in force for this episode (locked decision 6). They
    ship as stated constants, so logging them per episode is what gives the
    later calibration something to move away from."""
    observed: dict[str, object] = field(default_factory=dict)
    """What the tape supplied where a prior said what was demanded. A prior
    alone makes DE-2 and DE-7 studies rather than queries: the row can say the
    bar was five ticks and not that the sweep ran 7.5, so no fit can see the
    distribution it would move the bar through. Empty is honest, and means the
    detector has nothing measured against its own gate yet."""

    @property
    def duration_seconds(self) -> float:
        """Derived rather than stored, so it cannot disagree with the stamps."""
        return (self.resolved_at - self.opened_at).total_seconds()
