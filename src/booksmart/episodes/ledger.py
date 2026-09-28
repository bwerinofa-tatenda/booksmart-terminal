"""The bias ledger (P4): a per-product long case and short case, each an
evidence score that resolved episodes move and time decays.

The config half of this module is what reaches `config/templates/`, which is a
live bind mount, so it has its own deploy ordering and its own guard test.

Every value here is a stated prior, not a measurement. Locked decision 6 ships
priors as constants and logs them so P5's scorer has something to move away
from; none of them has been fitted, and the log is what will fit them. The two
weights that are not arbitrary are STOP_RUN_RECLAIM and FLOW_ABSORPTION, taken
from the worked example in section 5.3 of the workspace plan, which is also
where the additive-on-a-0..1-scale arithmetic comes from:

    long case 0.62, up from 0.48: sweep-reclaim (+0.10),
    absorption HELD (+0.08), delta divergence still open (-0.04)

0.48 + 0.10 + 0.08 - 0.04 = 0.62 exactly, so the case score is the decayed
additive sum clamped to [0, 1] and needs no squashing curve.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import asdict, dataclass
from datetime import datetime

import structlog

from .events import EpisodeEvent, EpisodeVerdict

logger = structlog.get_logger(__name__)

# Episode type to the field carrying its weight. A mapping rather than a
# `weights: dict` field because template sections are validated key by key
# (`_section` in products/templates.py rejects unknown keys), and a dict field
# would take any key at all - including a typo'd episode type that then scores
# nothing and looks like a pattern that simply never fired.
_WEIGHT_FIELDS = {
    "STOP_RUN_RECLAIM": "weight_stop_run_reclaim",
    "BREAK_ACCEPT": "weight_break_accept",
    "FLOW_ABSORPTION": "weight_flow_absorption",
    "LOADING_AGGRESSIVE": "weight_loading_aggressive",
    "LOADING_PASSIVE": "weight_loading_passive",
    "LEVEL_RESOLUTION": "weight_level_resolution",
    "FAILED_AUCTION": "weight_failed_auction",
}

# How far ahead of a decision a stamp may sit and still confirm it (C3, D454).
# Not a per-product prior, so not a template key: it covers ordering between
# detectors reading two clocks, and the forward clamps in `reset` and `drain`.
_FUTURE_TOLERANCE_S = 2.0


def _argues_for_the_other_side(event: EpisodeEvent) -> bool:
    """Absorption and a held level argue against the side they record (D608).

    FLOW_ABSORPTION records the aggressor, and a LEVEL_RESOLUTION that held
    records the trend it held against.
    """
    if event.episode_type == "FLOW_ABSORPTION":
        return True
    return (
        event.episode_type == "LEVEL_RESOLUTION"
        and bool(event.transitions)
        and event.transitions[-1][0] == "RESOLVED_HOLD"
    )


@dataclass(frozen=True)
class LedgerConfig:
    """Priors for the bias ledger. Template-feedable, all scalars."""

    # An episode's evidence is half spent within the session leg it happened
    # in. Not measured.
    decay_half_life_s: float = 1800.0
    # "A fresh episode confirms" has to be tighter than the half-life or the
    # AND limb admits everything still carrying weight and stops constraining.
    freshness_window_s: float = 900.0
    conviction_threshold: float = 0.60
    # Below this a contribution is dropped on write and a case move is not
    # worth a changelog line.
    epsilon: float = 0.005
    # An INVALIDATED episode is evidence against its own side, but weaker than
    # a PROMOTED one is for it: the pattern armed, which means the conditions
    # were there, and only the follow-through failed.
    invalidated_fraction: float = 0.5

    weight_stop_run_reclaim: float = 0.10
    weight_break_accept: float = 0.10
    weight_flow_absorption: float = 0.08
    weight_loading_aggressive: float = 0.08
    # Passive loading is the weaker read of the two: resting size can be
    # pulled, where lifted size is already spent.
    weight_loading_passive: float = 0.05
    weight_level_resolution: float = 0.08
    # STOP_RUN_RECLAIM's weight, whose penetration gate it reuses. Not measured.
    weight_failed_auction: float = 0.10

    # A backstop against a misfiring detector, not a fitted prior: D433 measured
    # zero emissions at the shipped threshold, so there is no distribution to
    # fit one from. It bounds a burst; a sustained fault is the breaker's job.
    max_emissions_per_session: int = 3

    # The two breakers, per product (P7.4a, DE-24). Not priors: they sit here
    # because the template is the per-product mechanism, where an env var would
    # move all three products from one shared file. Restart to take effect.
    # Opposite defaults on purpose, and D439 has the reasoning for each.
    emission_enabled: bool = False
    log_enabled: bool = True

    # A PROMOTED BREAK_ACCEPT files against the opposite case (D565).
    fade_promoted_break_accept: bool = True

    # BREAK_ACCEPT files nothing while this is off (D581): no conviction and no
    # confirmation. On by default again (D602); a template may turn it off (D582).
    file_break_accept: bool = True

    def __post_init__(self) -> None:
        """Refuse a prior outside its range, at construction.

        `_section` in products/templates.py validates key NAMES and `_pick`
        takes any value that is not `None`, so every bound below is reachable
        from an `episodes:` block the moment one is written. Nothing downstream
        rejects them either: a zero half-life divides by zero on the first
        episode, a negative one makes evidence GROW with age, and a negative
        `invalidated_fraction` files an invalidation as evidence FOR the side
        it invalidated, which is what locked decision 7 forbids.

        None of those raises where it is used. The first is caught by
        `_feed_ledger`'s containment and logged once per episode forever; the
        other two do not raise at all. All three leave a ledger that runs and
        is wrong, with a healthy process around it - so the check belongs at
        construction, where it fails the boot the bad block ships on.
        """
        for field_name, value in (
            ("decay_half_life_s", self.decay_half_life_s),
            ("freshness_window_s", self.freshness_window_s),
        ):
            if value <= 0:
                raise ValueError(f"{field_name} must be positive, got {value!r}")
        if self.epsilon < 0:
            raise ValueError(f"epsilon must not be negative, got {self.epsilon!r}")
        if not 0.0 < self.invalidated_fraction <= 1.0:
            raise ValueError(
                f"invalidated_fraction must be within (0, 1], got "
                f"{self.invalidated_fraction!r} (zero files a contribution with "
                f"no sign, and the freshness limb sorts evidence by sign; an "
                f"invalidation that should count for nothing is EXPIRED's "
                f"semantics, which is a weight of None)"
            )
        if self.max_emissions_per_session < 1:
            raise ValueError(
                f"max_emissions_per_session must be at least 1, got "
                f"{self.max_emissions_per_session!r} (a zero budget is the "
                f"breaker spelled where the breaker is not: the gate arms, logs "
                f"that it armed, and delivers nothing)"
            )
        for field_name in (
            "emission_enabled",
            "log_enabled",
            "fade_promoted_break_accept",
            "file_break_accept",
        ):
            flag = getattr(self, field_name)
            if not isinstance(flag, bool):
                raise ValueError(
                    f"{field_name} must be a bool, got {flag!r} (a quoted YAML "
                    f'scalar such as "false" arrives as a truthy STRING, so '
                    f"a flag written as off is read as on; these are the "
                    f"only non-numeric keys in the section, so no range check "
                    f"catches them)"
                )
        if not 0.0 < self.conviction_threshold <= 1.0:
            raise ValueError(
                f"conviction_threshold must be within (0, 1], got "
                f"{self.conviction_threshold!r}"
            )
        for episode_type, field_name in _WEIGHT_FIELDS.items():
            weight = getattr(self, field_name)
            if weight <= 0:
                raise ValueError(
                    f"{field_name} must be positive, got {weight!r} "
                    f"(a non-positive weight makes {episode_type} present as a "
                    f"pattern that fires and never moves the score)"
                )
        # Last, because it reads four fields the checks above have just cleared,
        # and because each of those raises a message naming its own field. D457.
        if self.epsilon > 0:
            smallest = (
                min(getattr(self, f) for f in _WEIGHT_FIELDS.values())
                * self.invalidated_fraction
            )
            survival_s = self.decay_half_life_s * math.log2(smallest / self.epsilon)
            if survival_s < self.freshness_window_s:
                raise ValueError(
                    f"epsilon {self.epsilon!r} prunes the smallest contribution "
                    f"({smallest:g}) after {survival_s:.1f}s, inside "
                    f"freshness_window_s {self.freshness_window_s!r}: a pruned "
                    f"INVALIDATION is invisible to the confirmation veto while it "
                    f"is still fresh, so an older promotion confirms in its place "
                    f"(D457)"
                )

    def weight_for(self, episode_type: str) -> float:
        """The base weight for a resolved episode of this type.

        Raises rather than returning zero for an unknown type. A seventh
        detector reaching the ledger with no weight is a defect, and a silent
        zero would present it as an episode that simply did not move the case.
        """
        try:
            field = _WEIGHT_FIELDS[episode_type]
        except KeyError:
            raise KeyError(
                f"no ledger weight for episode type {episode_type!r}; known types are "
                f"{sorted(_WEIGHT_FIELDS)} (a new detector adds its weight to LedgerConfig "
                f"and to EpisodesTemplate together)"
            ) from None
        return getattr(self, field)


@dataclass(frozen=True)
class EvidenceContribution:
    """One resolved episode's contribution to one case.

    Kept with its own stamp so it decays individually. `weight` is signed: an
    INVALIDATED episode files a negative contribution on the side it belonged
    to rather than a positive one on the other side, because a long setup that
    armed and failed is evidence against the long case and is not, by itself, a
    reason to be short.

    `side` is the episode's own, which is not always the case holding it: a
    PROMOTED BREAK_ACCEPT files against the opposite case (D565).
    """

    at: datetime
    weight: float
    episode_type: str
    side: str
    verdict: EpisodeVerdict
    level_price: float

    def decayed(self, at: datetime, half_life_s: float) -> float:
        """The contribution's weight as of `at`.

        Exponential on the half-life, so at exactly one half-life the weight is
        exactly half, which is what makes the decay assertable on the boundary
        rather than only in the tail.

        `dt` floors at zero. The runner scores on minute closes, so a
        resolution landing mid-minute is legitimately ahead of the close it is
        first read at; that is a stamp ordering, not evidence that has yet to
        age, and letting the exponent go negative would amplify it.
        """
        dt = max((at - self.at).total_seconds(), 0.0)
        return self.weight * 0.5 ** (dt / half_life_s)


@dataclass(frozen=True)
class EmissionDecision:
    """The predicate's answer, with the numbers that produced it.

    Both limbs are evaluated and reported even when `enabled` is False, so the
    log shows what would have fired while the breaker is pulled. A breaker that
    hides the numbers cannot be reasoned about at the one moment anyone needs
    them.
    """

    side: str
    at: datetime
    emit: bool
    enabled: bool
    conviction: float
    # The sum before the clamp. Above 1.0 `conviction` stops responding to
    # anything that arrives, so the two numbers together are what make the size
    # of that dead zone measurable from the shadow record rather than only
    # arguable from the code. P5 decides what to do about it.
    raw_conviction: float
    threshold: float
    conviction_met: bool
    fresh_confirmation: EvidenceContribution | None
    freshness_window_s: float
    # False once this confirmation has already armed the side (C4, D454).
    confirmation_is_new: bool = True

    @property
    def reason(self) -> str:
        if not self.enabled:
            return "emission disabled"
        if not self.conviction_met:
            return f"conviction {self.conviction:.2f} below {self.threshold:.2f}"
        if self.fresh_confirmation is None:
            return f"no confirming episode within {self.freshness_window_s:.0f}s"
        if not self.confirmation_is_new:
            return (
                f"{self.fresh_confirmation.episode_type} at "
                f"{self.fresh_confirmation.at.isoformat()} has already armed "
                f"{self.side}"
            )
        return f"conviction {self.conviction:.2f} confirmed by {self.fresh_confirmation.episode_type}"


@dataclass(frozen=True)
class EpisodeArmed:
    """A decision that armed, put on the bus for the delivery path to build on.

    Here rather than in ``events.py`` because it wraps ``EmissionDecision``,
    which lives here and cannot be imported there without a cycle.
    """

    instrument: str
    decision: EmissionDecision
    # Carried, not recomputed downstream: a trader reads this line and a second
    # derivation of it is a second thing that can disagree.
    changelog: str | None


class BiasLedger:
    """The long case and short case for one product.

    Not thread-safe and not asyncio-safe by design: it is driven from
    `EpisodeRunner`, which is single-consumer on the event bus.
    """

    SIDES = ("LONG", "SHORT")

    # A backstop, not the real bound. The epsilon prune is what actually keeps
    # a case short: at the smallest shipped weight (0.05) and the 0.005 floor a
    # contribution survives log2(0.05 / 0.005) = 3.3 half-lives, under two
    # hours, and the detectors do not produce anything like 64 resolutions per
    # side in that window. The cap exists so a detector that starts flapping
    # cannot grow the deque without limit between prunes.
    MAX_CONTRIBUTIONS = 64

    def __init__(self, instrument: str, config: LedgerConfig | None = None) -> None:
        self.instrument = instrument
        self.config = config or LedgerConfig()
        self._cases: dict[str, deque[EvidenceContribution]] = {
            side: deque(maxlen=self.MAX_CONTRIBUTIONS) for side in self.SIDES
        }
        # The changelog's state: the score each case was last reported at, and
        # the contributions filed since that report. Separate from `_cases`
        # because a case is pruned on its own schedule and a contribution that
        # has decayed away still belongs in the line that first announced it.
        self._reported: dict[str, float] = dict.fromkeys(self.SIDES, 0.0)
        self._unreported: dict[str, list[EvidenceContribution]] = {
            side: [] for side in self.SIDES
        }
        # The confirmation stamp each side last armed on (C4, D454). Process-
        # local: the cases go on restart too, so durable state would outlive
        # the evidence it guards.
        self._spent: dict[str, datetime | None] = dict.fromkeys(self.SIDES, None)
        # Locked decision 6: priors ship as stated constants AND are logged, so
        # P5's fits have something to move away from. The detectors honour that
        # per row through `EpisodeEvent.priors`; these are per ledger, so they
        # go out once here. Without them a template that later moves a weight
        # leaves the log before and after indistinguishable, and a fit pooled
        # across the change is against a moving definition.
        logger.info(
            "episodes.ledger_priors", instrument=instrument, **asdict(self.config)
        )

    def filing_side(self, event: EpisodeEvent) -> str:
        """The case ``observe`` files this episode against."""
        faded_break = (
            self.config.fade_promoted_break_accept
            and event.episode_type == "BREAK_ACCEPT"
            and event.verdict is EpisodeVerdict.PROMOTED
        )
        if faded_break or _argues_for_the_other_side(event):
            return {"LONG": "SHORT", "SHORT": "LONG"}.get(event.side, event.side)
        return event.side

    def observe(self, event: EpisodeEvent) -> None:
        """File a resolved episode's evidence against the case ``filing_side`` names."""
        weight = self._signed_weight(event)
        if weight is None:
            return
        side = self.filing_side(event)
        self._prune(side, event.resolved_at)
        case = self._case(side)
        contribution = EvidenceContribution(
            at=event.resolved_at,
            weight=weight,
            episode_type=event.episode_type,
            side=event.side,
            verdict=event.verdict,
            level_price=event.level_price,
        )
        case.append(contribution)
        pending = self._unreported[side]
        pending.append(contribution)
        # One rule, and it is what bounds this list: pending never holds a
        # contribution the case no longer holds. That covers both ways a
        # contribution leaves - the epsilon prune above and the deque's own
        # maxlen eviction on this append - so `_unreported` cannot exceed the
        # case, and a contribution filed while the case sat at a clamp bound
        # cannot be credited in a line it did not move.
        held = {id(c) for c in case}
        self._unreported[side] = [c for c in pending if id(c) in held]

    def changelog(self, side: str, at: datetime) -> str | None:
        """The line for this case, or None if it has not meaningfully moved.

        Section 5.3's form, and its arithmetic is what generates it:

            long case 0.62, up from 0.48: STOP_RUN_RECLAIM PROMOTED at 3400
            (+0.10), FLOW_ABSORPTION PROMOTED at 3400 (+0.08),
            FLOW_ABSORPTION INVALIDATED at 3400 (-0.04)

        None on a move smaller than epsilon, which includes the common case of
        no move at all. A changelog logs changes: a line every minute on dead
        tape is what makes a log unreadable, and unreadable is the same as
        absent at the moment someone needs it.

        Calling this REPORTS the case - it advances the baseline and clears the
        pending contributions - so it is not a query and must not be called to
        peek. `score` is the query.
        """
        current = self.score(side, at)
        previous = self._reported[side]
        if abs(current - previous) < self.config.epsilon:
            return None
        pending = self._unreported[side]
        terms = [self._describe(c, side) for c in pending]
        # The episodes alone do not account for the move. `_describe` prints
        # the raw weight, so without this the line asserts
        # `previous + sum(weights) == current`, which holds only when no time
        # passed since the last report - and reports are minutes apart, while
        # a case at 0.62 loses ten times epsilon in five minutes. The residual
        # is ageing in the ordinary case and the clamp at either bound, and
        # naming it "decay" at the ceiling would mislead the one reader this
        # artifact exists for.
        residual = current - previous - sum(c.weight for c in pending)
        if abs(residual) >= self.config.epsilon:
            label = "clamped" if current in (0.0, 1.0) else "decay"
            terms.append(f"{label} ({residual:+.2f})")
        reason = ", ".join(terms) if terms else "decay"
        self._reported[side] = current
        pending.clear()
        return (
            f"{side.lower()} case {current:.2f}, "
            f"{'up' if current > previous else 'down'} from {previous:.2f}: {reason}"
        )

    def emission_check(self, side: str, at: datetime, *, enabled: bool) -> EmissionDecision:
        """High conviction AND a fresh confirming episode.

        The AND is the phase. Conviction on its own is what produced "right
        signal, wrong timing": a case can sit above the threshold on evidence
        that is minutes old, and firing off that is firing off memory. A fresh
        episode on its own is what the detectors already emit, and emitting
        that would be P3 with a Telegram message attached.

        `enabled` is passed in per call rather than read here, and it is never
        captured onto the ledger. Where the flag itself lives is DE-24 and is
        not decided by this phase; taking it as an argument is what keeps the
        ledger indifferent to that answer.

        Third limb, C4 in D454: a confirmation arms its side once. Calling this
        SPENDS one that would arm, so it is not a query and must not be called
        to peek; `score` is the query. Spending ignores `enabled`, so a shadow
        run keeps the armed system's shape.
        """
        raw = self._raw_score(side, at)
        conviction = min(1.0, max(0.0, raw))
        threshold = self.config.conviction_threshold
        conviction_met = conviction >= threshold
        fresh = self._fresh_confirmation(side, at)
        spent = self._spent[side]
        is_new = fresh is not None and (spent is None or fresh.at > spent)
        if conviction_met and is_new:
            self._spent[side] = fresh.at
        return EmissionDecision(
            side=side,
            at=at,
            emit=enabled and conviction_met and is_new,
            enabled=enabled,
            conviction=conviction,
            raw_conviction=raw,
            threshold=threshold,
            conviction_met=conviction_met,
            fresh_confirmation=fresh,
            freshness_window_s=self.config.freshness_window_s,
            confirmation_is_new=is_new,
        )

    def _fresh_confirmation(self, side: str, at: datetime) -> EvidenceContribution | None:
        """The newest positive contribution inside the freshness window.

        Positive only, and nothing negative may be newer. An INVALIDATED
        episode is fresh and it is on this side, so a naive freshness test
        admits it, but it is evidence AGAINST the case: letting it confirm
        would fire a high long case at the moment a long setup failed, which is
        worse than the timing bug this predicate exists to fix.

        Skipping the negative and continuing the scan is not enough, and that
        is the half this used to implement. An older promotion inside the same
        window then confirms in its place, so the invalidation changes nothing
        and the outcome the paragraph above forbids happens anyway. A
        contradiction at the same instant refuses too: two episodes resolving
        on one minute close disagree, and disagreement is not confirmation.

        Floored as well as capped (C3 in D454), and the floor is on the
        CONFIRMING side alone: a contradiction whose stamp is unreliable is
        still a disagreement, so `against` keeps the unfloored window.
        """
        window = self.config.freshness_window_s
        in_window = [
            c for c in self._case(side) if (at - c.at).total_seconds() <= window
        ]
        # Strictly positive. A zero-weight contribution would sit on neither
        # side of this split and could then confirm the case it was filed
        # against; `__post_init__` refuses the one config that produces one, so
        # this is now defensive rather than reachable. Mutating it to `>= 0`
        # survives the suite for exactly that reason.
        positives = [
            c
            for c in in_window
            if c.weight > 0 and (at - c.at).total_seconds() >= -_FUTURE_TOLERANCE_S
        ]
        if not positives:
            return None
        newest = max(positives, key=lambda c: c.at)
        against = [c.at for c in in_window if c.weight < 0]
        if against and max(against) >= newest.at:
            return None
        return newest

    @staticmethod
    def _describe(contribution: EvidenceContribution, side: str) -> str:
        faded = ""
        if contribution.side != side:
            faded = f" ({contribution.side}, counted for {side})"
        return (
            f"{contribution.episode_type} {contribution.verdict.value}{faded} "
            f"at {contribution.level_price:g} ({contribution.weight:+.2f})"
        )

    def score(self, side: str, at: datetime) -> float:
        """The case's conviction as of `at`, on 0..1.

        The decayed additive sum, clamped. Additive because section 5.3's
        worked example is exactly additive on this scale; clamped rather than
        squashed for the same reason, since a curve would put the worked
        arithmetic out by an amount that depends on where on the curve it sat.
        """
        return min(1.0, max(0.0, self._raw_score(side, at)))

    def _raw_score(self, side: str, at: datetime) -> float:
        """The decayed sum before the clamp.

        Split out so the emission decision can carry both. Above 1.0 the
        clamped score is constant, so contrary evidence arriving is invisible
        in it; the raw total is what makes the size of that dead zone
        measurable rather than only arguable.
        """
        half_life_s = self.config.decay_half_life_s
        return sum(c.decayed(at, half_life_s) for c in self._case(side))

    def _signed_weight(self, event: EpisodeEvent) -> float | None:
        """The signed contribution, or None for an episode that files nothing.

        EXPIRED files nothing. It is the deadline passing with nothing decided,
        which counts against the prior that set the deadline - a fit the
        episode log supports and P5 will use - and says nothing about
        direction, so it must not move a case.
        """
        if event.episode_type == "BREAK_ACCEPT" and not self.config.file_break_accept:
            return None
        if event.verdict is EpisodeVerdict.EXPIRED:
            return None
        base = self.config.weight_for(event.episode_type)
        if event.verdict is EpisodeVerdict.INVALIDATED:
            return -base * self.config.invalidated_fraction
        return base

    def _case(self, side: str) -> deque[EvidenceContribution]:
        try:
            return self._cases[side]
        except KeyError:
            raise KeyError(
                f"unknown ledger side {side!r}; the cases are {list(self.SIDES)} "
                f"(EpisodeEvent.side is LONG/SHORT for every detector; a BUY/SELL "
                f"value reaching here is a detector filing in the wrong vocabulary)"
            ) from None

    def _prune(self, side: str, at: datetime) -> None:
        """Drop every contribution decayed below epsilon, wherever it sits.

        On write rather than on read so the score stays a pure function of the
        contributions held, and so a case that stops receiving episodes keeps
        its last few rather than being silently emptied by a query.

        Scans the whole case. A head-only loop is correct only if the
        contributions are non-increasing along the deque, and two independent
        things break that: weights differ by episode type and INVALIDATED
        halves them, so a later small contribution spends out while an earlier
        large one has not; and the event bus promises no arrival order, so a
        late sweep can sit behind a newer one. Each survivor is individually
        under epsilon, which is what makes the head-only version look safe -
        but they sum, and sixty-odd of them come to a fifth of the whole scale.
        """
        case = self._case(side)
        half_life_s = self.config.decay_half_life_s
        epsilon = self.config.epsilon
        live = [c for c in case if abs(c.decayed(at, half_life_s)) >= epsilon]
        if len(live) == len(case):
            return
        case.clear()
        case.extend(live)
