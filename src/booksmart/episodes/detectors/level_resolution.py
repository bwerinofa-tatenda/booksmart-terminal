"""LEVEL_RESOLUTION: the trend arrives at a level and the level answers (8(e)).

Section 8(e) is explicit that this is not a setup: "large prints in trend
arriving at a level with heavy resting orders is not one setup, it is a
question, and the answer is the level's outcome." A break with a real sweep is
continuation; a level that holds repeatedly while the aggression is absorbed
means "the trend side is being inventoried against", which is reversal risk.

**Both answers are PROMOTED, and the answer itself rides in the terminal phase**
(`RESOLVED_BREAK` or `RESOLVED_HOLD`, planning decision 4). PROMOTED here means
the question got an answer, which is what `events.py` documents INVALIDATED as
not being: a rule saying no. The only rules that say no to this pattern are the
roll and the shutdown drain.

**The aggressor has to be the TREND SIDE.** That is the clause section 8(e)
turns on, because "the trend side is being inventoried against" presupposes that
the trend side is the one doing the aggression. So a large BUY at resistance in
TRENDING_LONG opens a candidate, a large SELL at support in TRENDING_SHORT
opens one, and nothing else does. A large BUY at support in an uptrend is the
trend being defended rather than a level being asked a question, and it belongs
to LOADING rather than here.

⚠️ **That gate is narrow against real GC tape, and it is narrow on purpose.**
Measured 2026-08-25: `flow_regime` is trending on about 1% of GCZ6 `svi_metrics`
rows over 30 days, in two windows across 14 days, and exactly one of the
thirteen large in-band prints inside those windows passes the gate. The
temptation is to widen it so the log fills up. The rate IS the finding, and this
layer is log-only precisely so a rate that low can be measured rather than
guessed at.

⚠️ **The level's role flickers, so it is recorded rather than merely read.**
`liquidity_key_levels` alternates support and resistance at one price about once
a minute while price crosses it: 4620.0 flipped four times in ninety seconds on
2026-08-21. The runner's grid is last-writer-wins, so which side of a flicker a
print lands on can decide whether a candidate opens at all. The role goes on the
row so a later re-cut can ask how many opens turned on that, the same
re-labelability rule planning decision 2 applies to the break class.

**The resolving event's own fields are deliberately not copied onto the row.**
The row carries its stamps and its instrument, so the sweep or the absorption
that answered it is one join away in `sweep_events` or `absorption_events`.
Copying `displacement_ticks` here would put a second copy of a fact in the log
and give it somewhere to disagree with the first.
"""

from __future__ import annotations

from datetime import datetime

from ..base import EpisodeCandidate, EpisodeDetector
from ..events import EpisodeEvent, EpisodeVerdict

# The trend side, and the role that stands against it. A long trend attacks
# resistance and a short trend attacks support; the pairing is the whole of what
# "attacking" means here, so it is stated once as data rather than as branches.
_ATTACK_BY_TREND: dict[str, tuple[str, str]] = {
    "TRENDING_LONG": ("resistance", "BUY"),
    "TRENDING_SHORT": ("support", "SELL"),
}

_SIDE_BY_TREND = {"TRENDING_LONG": "LONG", "TRENDING_SHORT": "SHORT"}


class LevelResolutionDetector(EpisodeDetector):
    """Track contested levels and resolve each one to a break or a hold."""

    episode_type = "LEVEL_RESOLUTION"

    RESOLUTION_DEADLINE_S = 900.0
    CONFIRMING_MARKERS = frozenset({"DEFENDED_LEVEL", "ABSORPTION"})
    HOLD_SIGNALS_REQUIRED = 2

    def __init__(self, *, instrument: str, tick_size: float) -> None:
        self.instrument = instrument
        self.tick_size = tick_size
        self.tracked: list[EpisodeCandidate] = []

    def on_trade(
        self,
        *,
        at: datetime,
        side: str,
        level_price: float,
        level_role: str,
        match_band_ticks: float,
        min_contracts: int,
        instant_regime: str,
        confirmed_regime: str,
    ) -> list[EpisodeEvent]:
        """Feed one large print the runner has matched to a level.

        No volume and no traded price. The runner has already applied both, the
        size floor and the match, and re-applying either here would put a second
        copy of a rule one file along from its owner. What comes across instead
        is what those rules WERE, as `min_contracts` and `match_band_ticks`, so
        the row can say which gate wrote it.
        """
        return []

    def on_sweep(
        self, *, at: datetime, level_price: float, outcome: str
    ) -> list[EpisodeEvent]:
        """Feed one `SweepEvent`. A BROKEN one at the level is the answer."""
        return []

    def on_absorption(
        self, *, at: datetime, price_level: float, outcome: str
    ) -> list[EpisodeEvent]:
        """Feed one `AbsorptionEvent`. A HELD one at the level is a defence."""
        return []

    def on_marker(
        self, *, at: datetime, state: str, price_level: float
    ) -> list[EpisodeEvent]:
        """Feed one liquidity marker. A stack at the level is a defence."""
        return []

    def on_bar(self, *, closed_at: datetime) -> list[EpisodeEvent]:
        """Feed one completed minute bar: the detector's only clock."""
        return []

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Rebind to a new contract, resolving what is in flight."""
        if new_instrument is not None:
            self.instrument = new_instrument
        return []

    def _close(
        self, candidate: EpisodeCandidate, verdict: EpisodeVerdict, *, at: datetime
    ) -> EpisodeEvent:
        """Resolve FIRST, then stop tracking: the candidate is the only handle on
        an episode that has not produced its row yet, so dropping it before a
        `resolve` that can raise loses the row for good."""
        event = self.resolve(candidate, verdict, at=at)
        self.tracked.remove(candidate)
        return event
