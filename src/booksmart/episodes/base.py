"""The episode framework: phase transitions and the terminal verdict.

This generalizes ``LevelReactionMonitor`` (locked decision 2, LIQ.4) rather than
competing with it: the same shape of tracked state per level, phase transitions
and terminal verdicts, over more patterns. The monitor is not modified and keeps
producing S1-S6.

The split of responsibility is the design, and it is what makes one log
queryable across patterns that share no vocabulary. **Phase names belong to the
pattern.** A reclaim goes ARMED to BROKEN to RECLAIMED; an acceptance episode
counts closes outside a value area and has no use for any of those words. So the
base class owns none of them. What it owns is the ordering, the stamps, the
terminal verdict and the guards, which every pattern needs identically.
"""

from __future__ import annotations

from datetime import datetime

from booksmart.killzones.scheduler import KillzoneScheduler

from .events import EpisodeEvent, EpisodeVerdict

_SCHEDULER = KillzoneScheduler()


class EpisodeCandidate:
    """A candidate in flight, and the log of how it got where it is.

    Not a dataclass: ``transitions`` is a tuple that is replaced rather than
    appended to, and the resolved state is a pair of fields the detector sets
    together, so there is no shape here for a generated ``__init__`` to help
    with. Construct through ``EpisodeDetector.open_candidate``.
    """

    def __init__(
        self,
        *,
        episode_type: str,
        instrument: str,
        side: str,
        level_price: float,
        opened_at: datetime,
        session_bucket: str,
        phase: str,
        instant_regime: str,
        confirmed_regime: str,
        priors: dict[str, object],
        observed: dict[str, object] | None = None,
    ) -> None:
        self.episode_type = episode_type
        self.instrument = instrument
        self.side = side
        self.level_price = level_price
        self.opened_at = opened_at
        self.session_bucket = session_bucket
        self.phase = phase
        self.instant_regime = instant_regime
        self.confirmed_regime = confirmed_regime
        self.priors = priors
        # Copied rather than aliased: a detector that measures at a later hook
        # replaces this, and an optional argument defaulting to a literal dict
        # would share one across every candidate the process ever opens.
        self.observed: dict[str, object] = dict(observed or {})
        self.transitions: tuple[tuple[str, datetime], ...] = ((phase, opened_at),)
        self.verdict: EpisodeVerdict | None = None
        self.resolved_at: datetime | None = None

    @property
    def resolved(self) -> bool:
        return self.verdict is not None

    @property
    def last_transition_at(self) -> datetime:
        return self.transitions[-1][1]


class EpisodeDetector:
    """Base for one pattern. Subclasses set ``episode_type`` and add their own
    entry conditions; the transition machinery is inherited unchanged."""

    episode_type: str = ""

    def open_candidate(
        self,
        *,
        instrument: str,
        side: str,
        level_price: float,
        at: datetime,
        phase: str,
        instant_regime: str,
        confirmed_regime: str,
        priors: dict[str, object],
        observed: dict[str, object] | None = None,
    ) -> EpisodeCandidate:
        """Start tracking a candidate, stamping its session from ``at``.

        ``observed`` is optional where ``priors`` is required, because a gate
        always has parameters and the tape has not always spoken yet: a pattern
        whose measurement arrives at a later hook opens with nothing, and the
        detector fills it there.

        The timezone check sits here rather than in ``KillzoneScheduler``, and
        only here rather than on every transition, because this is the one call
        that derives a session bucket. Python reads a naive datetime as the local
        zone in every conversion, so a naive stamp would not fail; it would
        bucket by the replaying machine's offset and say nothing about having
        done so, corrupting the per-session-bucket fits these rows exist to
        produce. A naive stamp on a later transition has no such silent path: it
        raises on the comparison against the previous one.
        """
        if at.tzinfo is None or at.tzinfo.utcoffset(at) is None:
            raise ValueError(
                f"episode timestamp must be timezone-aware, got {at!r}; a naive "
                "stamp would take the session bucket from the local zone"
            )
        return EpisodeCandidate(
            episode_type=self.episode_type,
            instrument=instrument,
            side=side,
            level_price=level_price,
            opened_at=at,
            session_bucket=_SCHEDULER.get_current_session(at),
            phase=phase,
            instant_regime=instant_regime,
            confirmed_regime=confirmed_regime,
            priors=priors,
            observed=observed,
        )

    def advance(self, candidate: EpisodeCandidate, phase: str, *, at: datetime) -> None:
        """Move the candidate to ``phase``, recording the stamp it happened at."""
        self._require_open(candidate, "advance")
        self._require_forward(candidate, at)
        candidate.phase = phase
        candidate.transitions = candidate.transitions + ((phase, at),)

    def resolve(
        self, candidate: EpisodeCandidate, verdict: EpisodeVerdict, *, at: datetime
    ) -> EpisodeEvent:
        """Close the candidate and return its row.

        Every verdict returns a row, including the two that mean the pattern did
        not work. They are the denominator (locked decision 3), so discarding
        them would leave the log unable to answer the base-rate questions it
        exists for.
        """
        self._require_open(candidate, "resolve")
        self._require_forward(candidate, at)
        candidate.verdict = verdict
        candidate.resolved_at = at
        return EpisodeEvent(
            episode_type=candidate.episode_type,
            instrument=candidate.instrument,
            side=candidate.side,
            level_price=candidate.level_price,
            verdict=verdict,
            opened_at=candidate.opened_at,
            resolved_at=at,
            session_bucket=candidate.session_bucket,
            instant_regime=candidate.instant_regime,
            confirmed_regime=candidate.confirmed_regime,
            transitions=candidate.transitions,
            priors=candidate.priors,
            observed=dict(candidate.observed),
        )

    @staticmethod
    def _require_open(candidate: EpisodeCandidate, action: str) -> None:
        """A resolved episode is finished. A second verdict on one candidate
        would double-count it in every base rate the log is meant to answer, and
        a phase recorded after the verdict would sit outside the duration the
        row reports."""
        if candidate.resolved:
            raise ValueError(
                f"cannot {action} a candidate already resolved as "
                f"{candidate.verdict.value} at {candidate.resolved_at}"
            )

    @staticmethod
    def _require_forward(candidate: EpisodeCandidate, at: datetime) -> None:
        """Replay feeds events in tape order, so a backwards stamp means the
        harness fed them out of order. Failing loudly is the difference between
        a broken fixture and a silently negative duration in every fitted row.
        Equal stamps pass: two events inside one tape millisecond are ordinary.
        """
        previous = candidate.last_transition_at
        if at < previous:
            raise ValueError(
                f"episode time ran backwards: {at} precedes the previous "
                f"transition at {previous}"
            )
