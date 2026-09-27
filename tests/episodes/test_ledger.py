"""P4 step 2: the accumulator and the decay.

The arithmetic is not invented here. Section 5.3 of the workspace plan gives a
worked changelog line:

    long case 0.62, up from 0.48: sweep-reclaim (+0.10),
    absorption HELD (+0.08), delta divergence still open (-0.04)

0.48 + 0.10 + 0.08 - 0.04 = 0.62 exactly, so the case score is the decayed
additive sum clamped to [0, 1] and needs no squashing curve and no second
parameter. The three magnitudes in that line are the weights this file asserts.

The decay arms assert the score at EXACTLY one half-life and at exactly two,
not merely that it fell. A statistic asserted only at saturation is what the
mutation pass hands back: arms that straddle a boundary pin which side each
case falls on, and only an arm ON the boundary pins where the boundary is.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest
from structlog.testing import capture_logs

from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import BiasLedger, LedgerConfig

T0 = datetime(2026, 8, 25, 14, 0, 0, tzinfo=timezone.utc)
HALF_LIFE = timedelta(seconds=LedgerConfig().decay_half_life_s)


def _event(
    side: str = "LONG",
    *,
    verdict: EpisodeVerdict = EpisodeVerdict.PROMOTED,
    episode_type: str = "STOP_RUN_RECLAIM",
    resolved_at: datetime = T0,
) -> EpisodeEvent:
    return EpisodeEvent(
        episode_type=episode_type,
        instrument="GCZ6",
        side=side,
        level_price=3400.0,
        verdict=verdict,
        opened_at=resolved_at - timedelta(minutes=5),
        resolved_at=resolved_at,
        session_bucket="NY",
        instant_regime="TRENDING_LONG",
        confirmed_regime="TRENDING_LONG",
    )


def test_a_promoted_episode_adds_its_weight():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event())
    assert ledger.score("LONG", T0) == pytest.approx(0.10)


def test_score_at_exactly_one_half_life_is_exactly_half():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event())
    assert ledger.score("LONG", T0 + HALF_LIFE) == pytest.approx(0.05)


def test_score_at_exactly_two_half_lives_is_exactly_a_quarter():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event())
    assert ledger.score("LONG", T0 + 2 * HALF_LIFE) == pytest.approx(0.025)


def test_contributions_accumulate_additively():
    """Section 5.3's three magnitudes, at one instant so decay is not in play."""
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(episode_type="STOP_RUN_RECLAIM"))  # +0.10
    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION"))  # +0.08
    ledger.observe(  # -0.04, half of FLOW_ABSORPTION's 0.08
        _event("SHORT", episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
    )
    assert ledger.score("LONG", T0) == pytest.approx(0.14)


def test_an_invalidated_episode_files_negative_evidence_on_its_own_side():
    """It subtracts from the case it belongs to rather than adding to the other.

    A long setup that armed and failed is evidence against the long case; it is
    not, by itself, a reason to be short.
    """
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(verdict=EpisodeVerdict.PROMOTED))
    ledger.observe(_event(verdict=EpisodeVerdict.INVALIDATED))
    assert ledger.score("LONG", T0) == pytest.approx(0.05)
    assert ledger.score("SHORT", T0) == 0.0


def test_an_expired_episode_contributes_nothing():
    """EXPIRED is the deadline passing with nothing decided. It counts against
    the prior that set the deadline, which is a fit the log supports and not a
    statement about direction, so it moves no case."""
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(verdict=EpisodeVerdict.EXPIRED))
    assert ledger.score("LONG", T0) == 0.0


def test_the_score_is_clamped_to_one():
    ledger = BiasLedger("GCZ6")
    for _ in range(11):  # 11 * 0.10 = 1.10
        ledger.observe(_event())
    assert ledger.score("LONG", T0) == 1.0


def test_the_score_is_clamped_at_zero():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(verdict=EpisodeVerdict.INVALIDATED))
    assert ledger.score("LONG", T0) == 0.0


def test_the_two_cases_are_independent():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("LONG"))
    assert ledger.score("LONG", T0) == pytest.approx(0.10)
    assert ledger.score("SHORT", T0) == 0.0


def test_a_contribution_resolved_after_the_scored_instant_has_not_decayed():
    """An episode that resolved after the instant being scored has not aged.

    The runner scores on minute closes, so a resolution landing mid-minute is
    legitimately ahead of the close it is read at. Full weight, not a negative
    exponent, and not a raise.
    """
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(resolved_at=T0 + timedelta(seconds=30)))
    assert ledger.score("LONG", T0) == pytest.approx(0.10)


def test_a_contribution_below_epsilon_is_pruned_on_write():
    """0.10 decayed over five half-lives is 0.003125, under the 0.005 floor.

    Asserted as an exact equality against the surviving contribution alone: if
    the stale one were merely decayed rather than dropped the score would read
    0.103125, so this arm distinguishes pruning from decaying.
    """
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(resolved_at=T0))
    late = T0 + 5 * HALF_LIFE
    ledger.observe(_event(resolved_at=late))
    assert ledger.score("LONG", late) == pytest.approx(0.10)


def test_fresh_negative_evidence_survives_the_prune():
    """The prune drops what has DECAYED away, and it judges that on MAGNITUDE.

    The order is the whole arm. `test_an_invalidated_episode_files_negative_
    evidence_on_its_own_side` files the negative one SECOND, where it is never
    at the head when a prune runs, so a prune comparing the signed value rather
    than its magnitude passes that test untouched. Filed first, the -0.05 sits
    at the head of the deque when the next episode writes, and a signed
    comparison drops it: every value below +0.005 is "spent", which is every
    negative contribution however fresh. That silently discards exactly the
    evidence saying the case just failed, and the score reads 0.10 instead of
    0.05.
    """
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(verdict=EpisodeVerdict.INVALIDATED))  # -0.05, at the head
    ledger.observe(_event(verdict=EpisodeVerdict.PROMOTED))  # +0.10, prunes on write
    assert ledger.score("LONG", T0) == pytest.approx(0.05)


def test_an_unknown_side_raises():
    ledger = BiasLedger("GCZ6")
    with pytest.raises(KeyError, match="SIDEWAYS"):
        ledger.score("SIDEWAYS", T0)


def test_every_detector_files_into_a_case_the_ledger_knows():
    """The cross-detector vocabulary guard, and it nearly went unnoticed.

    `EpisodeEvent.side` is LONG/SHORT for all six detectors, but three of them
    also carry a BUY/SELL map for a different purpose - `_DEFENDING_SIDE` gates
    a confirmation, `_SIDE_BY_AGGRESSOR` translates INTO the episode
    vocabulary - and reading one of those as the event's side is an easy
    mistake to make. A seventh detector that filed BUY would open a case
    nothing reads and would show up as a pattern that fires and never moves
    the score. Fail here instead.

    The list below covers FIVE modules, not four, and the fifth is the one
    the name collision hid. `loading.py:82` defines its own
    `_SIDE_BY_AGGRESSOR`, distinct from `flow_absorption.py`'s and used at
    `:194` and `:299` to set the side on both LOADING_AGGRESSIVE and
    LOADING_PASSIVE. Importing the name once reads as covering both modules
    that define it, so two of the six episode types were unguarded while this
    docstring said "all six". The two maps are identical today - the guard was
    weaker than it claimed rather than wrong. Aliased on import so the
    collision cannot re-form.
    """
    from booksmart.episodes.detectors.break_accept import _SIDE_BY_EDGE
    from booksmart.episodes.detectors.flow_absorption import (
        _SIDE_BY_AGGRESSOR as _ABSORPTION_SIDE,
    )
    from booksmart.episodes.detectors.level_resolution import _SIDE_BY_TREND
    from booksmart.episodes.detectors.loading import (
        _SIDE_BY_AGGRESSOR as _LOADING_SIDE,
    )
    from booksmart.episodes.detectors.stop_run_reclaim import _SIDE_BY_ROLE

    for source in (
        _SIDE_BY_EDGE,
        _ABSORPTION_SIDE,
        _SIDE_BY_TREND,
        _LOADING_SIDE,
        _SIDE_BY_ROLE,
    ):
        assert set(source.values()) <= set(BiasLedger.SIDES), source


# P4 step 3: the changelog.
#
# The plan said to reproduce 5.3's worked line "byte-for-byte". Its NUMBERS
# are reproduced exactly here and its PROSE is not, deliberately. The glosses in
# that line - "sweep-reclaim", "absorption HELD", "delta divergence still open"
# - are not derivable from an `EpisodeEvent`: the first two are English for an
# episode type, and the third describes an episode that has not resolved, which
# the ledger by contract never sees. Reproducing them would mean hardcoding a
# prose table that belongs to P7's Telegram layer. So the assertion is on the
# score, the "up from", and the three signed magnitudes in order, with labels
# built from the row.


def _reach_048(ledger: BiasLedger) -> None:
    """0.10 x 4 + 0.08 = 0.48, the worked example's starting score."""
    for _ in range(4):
        ledger.observe(_event(episode_type="STOP_RUN_RECLAIM"))
    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION"))


def test_the_changelog_reproduces_the_worked_examples_arithmetic():
    ledger = BiasLedger("GCZ6")
    _reach_048(ledger)
    assert ledger.changelog("LONG", T0).startswith("long case 0.48, up from 0.00: ")

    ledger.observe(_event(episode_type="STOP_RUN_RECLAIM"))
    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION"))
    ledger.observe(
        _event("SHORT", episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
    )
    assert ledger.changelog("LONG", T0) == (
        "long case 0.62, up from 0.48: "
        "STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10), "
        "FLOW_ABSORPTION PROMOTED (SHORT, counted for LONG) at 3400 (+0.08), "
        "FLOW_ABSORPTION INVALIDATED (SHORT, counted for LONG) at 3400 (-0.04)"
    )


def test_a_case_that_has_not_moved_reports_nothing():
    """A changelog logs changes. Per-minute output on dead tape is what makes a
    log unreadable, and unreadable is the same as absent in an incident."""
    ledger = BiasLedger("GCZ6")
    assert ledger.changelog("LONG", T0) is None
    ledger.observe(_event())
    assert ledger.changelog("LONG", T0) is not None
    assert ledger.changelog("LONG", T0) is None


def test_a_move_below_epsilon_is_suppressed():
    """0.10 decayed over 60 s is 0.0977, a move of 0.0023 against a 0.005 floor."""
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event())
    ledger.changelog("LONG", T0)
    assert ledger.changelog("LONG", T0 + timedelta(seconds=60)) is None


def test_decay_alone_is_a_reportable_move_and_names_itself():
    """The decay term now carries its magnitude, so the line's terms sum to the
    move in this case exactly as they do in the mixed one. It used to be a bare
    label, which is what let the mixed case drop the term entirely (C3)."""
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event())
    ledger.changelog("LONG", T0)
    assert (
        ledger.changelog("LONG", T0 + HALF_LIFE)
        == "long case 0.05, down from 0.10: decay (-0.05)"
    )


def test_a_reported_contribution_is_not_listed_twice():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(episode_type="STOP_RUN_RECLAIM"))
    ledger.changelog("LONG", T0)
    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION"))
    line = ledger.changelog("LONG", T0)
    assert line.count("STOP_RUN_RECLAIM") == 0
    assert line.count("FLOW_ABSORPTION") == 1


def test_an_expired_episode_is_absent_from_the_changelog():
    """Filing NOTHING and filing a ZERO are different, and only this tells them
    apart.

    `test_an_expired_episode_contributes_nothing` asserts the score, which a
    zero-weight contribution also leaves at 0.00 - so it passes either way. The
    changelog is where the two diverge: a zero contribution is still a
    contribution, so it joins the pending list and gets listed in whatever line
    the next real episode produces. That is a log line crediting an episode
    that decided nothing, in the one artifact P5 will fit priors against.
    """
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(verdict=EpisodeVerdict.EXPIRED))
    ledger.observe(_event(verdict=EpisodeVerdict.PROMOTED))
    assert ledger.changelog("LONG", T0) == (
        "long case 0.10, up from 0.00: STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10)"
    )


def test_the_two_cases_report_independently():
    """Reporting the long case must not consume the short case's move."""
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("LONG"))
    ledger.observe(_event("SHORT"))
    assert ledger.changelog("LONG", T0) is not None
    assert ledger.changelog("SHORT", T0) == (
        "short case 0.10, up from 0.00: STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10)"
    )


# P4 step 4: the emission predicate.
#
# High conviction AND a fresh confirming episode. The AND is the whole phase:
# conviction alone is what produced "right signal, wrong timing", and a fresh
# episode alone is what the detectors already emit. Each limb is asserted on
# its own, and each boundary is asserted ON the boundary and one step either
# side of it.

WINDOW = timedelta(seconds=LedgerConfig().freshness_window_s)


def _stack(ledger: BiasLedger, n: int, *, at: datetime = T0, side: str = "LONG") -> None:
    """n episodes at 0.10 each, so conviction is n/10 before any decay."""
    for _ in range(n):
        ledger.observe(_event(side, episode_type="STOP_RUN_RECLAIM", resolved_at=at))


def test_both_limbs_together_is_a_yes():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)  # 0.70
    assert ledger.emission_check("LONG", T0, enabled=True).emit is True


def test_a_fresh_episode_with_low_conviction_is_a_no():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 1)  # 0.10
    decision = ledger.emission_check("LONG", T0, enabled=True)
    assert decision.emit is False
    assert decision.fresh_confirmation is not None
    assert decision.conviction_met is False


def test_high_conviction_with_a_stale_episode_is_a_no():
    """This is the timing bug, stated as a test.

    0.90 of evidence decayed over 901 s still reads 0.64, comfortably over the
    threshold, and nothing has confirmed in over fifteen minutes. Conviction
    alone must not fire.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 9)  # 0.90
    at = T0 + WINDOW + timedelta(seconds=1)
    decision = ledger.emission_check("LONG", at, enabled=True)
    assert decision.emit is False
    assert decision.conviction_met is True
    assert decision.fresh_confirmation is None


def test_the_flag_off_is_a_no_whatever_the_numbers():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    decision = ledger.emission_check("LONG", T0, enabled=False)
    assert decision.emit is False
    # Both limbs still evaluated and still reported, so the log shows what
    # WOULD have fired. A breaker that hides the numbers cannot be reasoned
    # about while it is pulled, which is exactly when someone needs them.
    assert decision.conviction_met is True
    assert decision.fresh_confirmation is not None


def test_the_flag_is_read_per_evaluation_and_never_captured():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    assert ledger.emission_check("LONG", T0, enabled=False).emit is False
    # A fresh confirmation between the calls, because C4's limb spends one per
    # arm whatever the breaker says. Without it the second call is refused for
    # re-use and this arm stops pinning anything about the flag.
    at = T0 + timedelta(seconds=60)
    _stack(ledger, 1, at=at)
    assert ledger.emission_check("LONG", at, enabled=True).emit is True


def test_conviction_exactly_at_the_threshold_counts():
    """ON the boundary, and reaching it takes a binary-exact weight.

    This arm used to stack the shipped 0.10 six times and call the result
    "exactly 0.60". It is not: `sum([0.1] * 6)` is 0.6000000000000001, which
    sits just ABOVE the threshold, so `>` and `>=` agree on it and the arm
    pinned nothing at all. The mutation pass is what caught it - `conviction >
    threshold` survived the whole file. 0.25 and 0.5 are exact in binary, so
    0.25 x 2 lands exactly on the threshold, and the exact equality below is
    what proves the arm is standing where it claims to be.
    """
    ledger = BiasLedger(
        "GCZ6", LedgerConfig(conviction_threshold=0.5, weight_stop_run_reclaim=0.25)
    )
    _stack(ledger, 2)
    decision = ledger.emission_check("LONG", T0, enabled=True)
    assert decision.conviction == 0.5  # exact; approx would re-open the same gap
    assert decision.conviction_met is True


def test_conviction_one_weight_below_the_threshold_does_not():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 5)  # 0.50
    assert ledger.emission_check("LONG", T0, enabled=True).conviction_met is False


def test_an_episode_exactly_at_the_freshness_window_still_confirms():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 1)
    decision = ledger.emission_check("LONG", T0 + WINDOW, enabled=True)
    assert decision.fresh_confirmation is not None


def test_an_episode_one_second_past_the_window_does_not_confirm():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 1)
    at = T0 + WINDOW + timedelta(seconds=1)
    assert ledger.emission_check("LONG", at, enabled=True).fresh_confirmation is None


# C3 in D454: the window has an upper bound and no floor, so a contribution
# stamped in the FUTURE of the decision confirms it. Boundary at the 2 s skew
# tolerance; the two arms named CONTROL below are green on both sides.


SKEW_TOLERANCE = timedelta(seconds=2)


def test_a_contribution_stamped_from_the_future_does_not_confirm():
    """The floor, and it is the arming limb rather than the score.

    Both halves of the plumbing point the same way. `decayed` floors its age at
    zero, so a future-stamped contribution scores its FULL weight at every
    instant from now until its own stamp, and the window here has no floor, so
    it also confirms at every one of them. Conviction is met on evidence that
    has not happened yet and a fresh confirmation is standing for it, which is
    both limbs satisfied by one bad stamp.

    `conviction_met` is asserted True on purpose: it is what says the refusal
    came from the freshness limb. An arm that only asserted `emit is False`
    would pass against a ledger that had simply scored the case too low.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)  # 0.70 at T0, all of it ahead of the instant scored
    at = T0 - timedelta(seconds=30)
    decision = ledger.emission_check("LONG", at, enabled=True)
    assert decision.conviction_met is True
    assert decision.fresh_confirmation is None
    assert decision.emit is False


def test_a_contribution_one_second_past_the_skew_tolerance_does_not_confirm():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 1)
    at = T0 - SKEW_TOLERANCE - timedelta(seconds=1)
    assert ledger.emission_check("LONG", at, enabled=True).fresh_confirmation is None


def test_a_contribution_exactly_at_the_skew_tolerance_still_confirms():
    """A CONTROL, green before the fix and after it, and it is why the floor is
    a tolerance rather than a hard zero.

    Stamps here come from several detectors reading two clocks, and `reset` and
    `drain` both clamp a resolution FORWARD past the transition behind it. A
    strict floor turns that ordering artifact into a silently dropped
    confirmation, which is a miss nothing logs.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 1)
    at = T0 - SKEW_TOLERANCE
    assert (
        ledger.emission_check("LONG", at, enabled=True).fresh_confirmation is not None
    )


def test_a_contradiction_from_the_future_still_blocks_a_confirmation():
    """A CONTROL for the asymmetry, and the asymmetry is deliberate.

    The floor gates what may CONFIRM, never what may contradict. Both refusals
    then point the same way, which is at not arming: a stamp from the future is
    not evidence, and a contradiction whose stamp is unreliable is still a
    disagreement. Applying the floor to both lists instead would let an older
    positive confirm past a contradiction the guard blocks today, which moves
    the change into the arming direction.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    ledger.observe(
        _event(
            "SHORT",
            episode_type="FLOW_ABSORPTION",
            verdict=EpisodeVerdict.INVALIDATED,
            resolved_at=T0 + timedelta(seconds=30),
        )
    )
    assert ledger.emission_check("LONG", T0, enabled=True).fresh_confirmation is None


# C4 in D454: one confirmation arms at every evaluation until the per-session
# cap is spent. Leg B emitted three decisions citing one confirmation, which
# persisted as ordinals 1, 2 and 3. Two arms below are declared CONTROLS.


def test_one_confirmation_cannot_arm_twice():
    """The limb, and the case is deliberately left ABOVE the threshold.

    Conviction is 0.68 at the second evaluation, so `conviction_met` is True and
    the confirmation is still inside its window and still reported. Nothing
    about the evidence changed; what changed is that this confirmation has
    already been spent. Asserting a low score instead would pass against a
    ledger with no consumption state at all.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    assert ledger.emission_check("LONG", T0, enabled=True).emit is True

    at = T0 + timedelta(seconds=60)
    again = ledger.emission_check("LONG", at, enabled=True)
    assert again.emit is False
    assert again.conviction_met is True
    assert again.fresh_confirmation is not None
    assert again.confirmation_is_new is False


def test_a_newer_confirmation_arms_again():
    """A CONTROL. The limb bounds re-use, it does not close the side.

    Without this arm the fix could be "arm once per side per process" and every
    other arm here would still pass, which is a breaker rather than a gate.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    assert ledger.emission_check("LONG", T0, enabled=True).emit is True

    at = T0 + timedelta(seconds=60)
    _stack(ledger, 1, at=at)
    assert ledger.emission_check("LONG", at, enabled=True).emit is True


def test_a_second_confirmation_at_the_spent_stamp_does_not_re_arm():
    """Strictly newer, and this is the arm that says strictly.

    A minute close files several detectors at one `closed_at`, so a distinct
    contribution sharing the spent stamp is the ordinary case rather than a
    contrived one. It is a different episode and it is not newer evidence of
    anything, so `>` and `>=` differ here and only this arm separates them.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    assert ledger.emission_check("LONG", T0, enabled=True).emit is True

    _stack(ledger, 1, at=T0)
    assert ledger.emission_check("LONG", T0 + timedelta(seconds=60), enabled=True).emit is False


def test_the_two_sides_spend_their_confirmations_independently():
    """Per side. A long arm must not silence the short case."""
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    _stack(ledger, 7, side="SHORT")
    assert ledger.emission_check("LONG", T0, enabled=True).emit is True
    assert ledger.emission_check("SHORT", T0, enabled=True).emit is True


def test_a_no_on_a_spent_confirmation_names_that_limb():
    """The refusal has to be diagnosable from the shadow line alone.

    Every other limb already names itself in `reason`, and a fourth one that
    reports as a generic no is a line saying the gate ran and nothing about
    what it decided.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    ledger.emission_check("LONG", T0, enabled=True)
    reason = ledger.emission_check(
        "LONG", T0 + timedelta(seconds=60), enabled=True
    ).reason
    assert "conviction" not in reason
    assert "already" in reason


def test_a_confirmation_seen_below_the_threshold_is_not_spent():
    """A confirmation is spent where it ARMS, never merely where it is seen.

    The gate runs every cycle, so most evaluations are cold. Burning the
    confirmation on those would leave a case that later crosses the threshold
    with nothing left to confirm it, and the miss is silent.

    Reachable only through out-of-order arrival, which this module already
    assumes: the bus promises no order. Six contributions stamped BEHIND the
    confirmation land after it, so conviction crosses on evidence that is older
    than the newest positive and nothing newer ever arrives to replace it.
    """
    ledger = BiasLedger("GCZ6")
    at = T0 + timedelta(seconds=50)
    _stack(ledger, 1, at=T0 + timedelta(seconds=40))
    assert ledger.emission_check("LONG", at, enabled=True).conviction_met is False

    _stack(ledger, 6, at=T0 + timedelta(seconds=10))
    late = ledger.emission_check("LONG", at, enabled=True)
    assert late.conviction_met is True
    assert late.fresh_confirmation.at == T0 + timedelta(seconds=40)
    assert late.emit is True


def test_a_disabled_evaluation_still_spends_its_confirmation():
    """A CONTROL, and it pins the decided call rather than an implementation.

    Consumption does not read `enabled`. The shadow record exists to be a
    faithful counterfactual of the armed system, and a record whose SHAPE
    changes when the breaker flips is not one: P5 fits the threshold against
    these lines, so a shadow run showing three would-arms off one confirmation
    fits against a distribution the armed system never produces.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    first = ledger.emission_check("LONG", T0, enabled=False)
    assert first.emit is False
    assert first.confirmation_is_new is True

    again = ledger.emission_check("LONG", T0 + timedelta(seconds=60), enabled=True)
    assert again.emit is False
    assert again.confirmation_is_new is False


def test_an_invalidated_episode_does_not_confirm():
    """It is fresh and it is on this side, but it is evidence AGAINST the case.

    Letting it satisfy the confirm limb would mean a long case that is high on
    older evidence fires the moment a long setup fails, which is worse than the
    timing bug this predicate exists to fix.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    ledger.observe(
        _event(verdict=EpisodeVerdict.INVALIDATED, resolved_at=T0 + 3 * WINDOW)
    )
    at = T0 + 3 * WINDOW
    decision = ledger.emission_check("LONG", at, enabled=True)
    assert decision.fresh_confirmation is None
    assert decision.emit is False


def test_the_confirmation_named_is_the_freshest_one():
    """WHICH episode confirmed, not merely that one did.

    Every other arm here asks whether `fresh_confirmation` is None, and that
    question cannot see the difference between scanning the case newest-first
    and oldest-first: while anything inside the window confirms, both return
    something. The identity is what differs, and the identity is what the reason
    string reports and what P7 will name in a message. Crediting a
    fifteen-minute-old episode for a break that just happened is the timing bug
    wearing the fix's clothes.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)  # STOP_RUN_RECLAIM x7, all at T0
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION", resolved_at=later))

    decision = ledger.emission_check("LONG", later, enabled=True)

    assert decision.fresh_confirmation.episode_type == "FLOW_ABSORPTION"
    assert decision.reason.endswith("confirmed by FLOW_ABSORPTION")


def test_a_no_names_the_limb_that_refused():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 1)
    assert "conviction" in ledger.emission_check("LONG", T0, enabled=True).reason
    stale = BiasLedger("GCZ6")
    _stack(stale, 9)
    late = T0 + WINDOW + timedelta(seconds=1)
    assert "confirm" in stale.emission_check("LONG", late, enabled=True).reason
    off = BiasLedger("GCZ6")
    _stack(off, 7)
    assert "disabled" in off.emission_check("LONG", T0, enabled=False).reason


def test_the_two_cases_are_evaluated_independently():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7, side="LONG")
    assert ledger.emission_check("LONG", T0, enabled=True).emit is True
    assert ledger.emission_check("SHORT", T0, enabled=True).emit is False


# --- P4 review: the four behaviour findings ----------------------------------
#
# From `docs/signal-redesign-p4-consolidated.md`, which reconciles the two
# review legs. Each arm below reproduces one finding's failure scenario with
# exact arithmetic, so it fails against `911305c5` for the stated reason rather
# than because a number moved.


def test_an_invalidation_stops_an_older_positive_confirming():
    """C2. `_fresh_confirmation` skipped the negative and kept scanning, so a
    promotion from a minute earlier confirmed at the instant a long setup
    failed. Its own docstring already forbids exactly that outcome.

    Seven promotions at T0 give 0.70. Sixty seconds later an INVALIDATED files
    -0.05, leaving 0.70 * 0.5 ** (60/1800) - 0.05 = 0.634, so conviction is
    still met and only the confirm limb can refuse.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event(verdict=EpisodeVerdict.INVALIDATED, resolved_at=later))

    decision = ledger.emission_check("LONG", later, enabled=True)

    assert decision.conviction_met is True, "the finding is about the other limb"
    assert decision.fresh_confirmation is None
    assert decision.emit is False


def test_a_contradiction_at_the_same_instant_does_not_confirm():
    """ON the boundary of the comparison, which is where it was unpinned.

    The arm above puts the invalidation a minute after the promotion, so it
    only ever exercises the strictly-newer side. `_fresh_confirmation` refuses
    on `>=`, and its docstring says why in as many words - "two episodes
    resolving on one minute close disagree, and disagreement is not
    confirmation" - but relaxing that to `>` survived the whole suite. The
    property was stated and unpinned, which is the shape six of the eight
    review majors took.

    Same instant is not a contrived case here: the detectors resolve on minute
    closes, so two of them landing on one stamp is the ordinary way a
    disagreement arrives rather than a coincidence.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 7)
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event(resolved_at=later))
    ledger.observe(_event(verdict=EpisodeVerdict.INVALIDATED, resolved_at=later))

    decision = ledger.emission_check("LONG", later, enabled=True)

    assert decision.conviction_met is True, "the finding is about the other limb"
    assert decision.fresh_confirmation is None
    assert decision.emit is False


def test_the_changelog_names_the_decay_that_moved_the_case():
    """C3. `_describe` prints the raw undecayed weight, so the line asserted
    `previous + sum(weights) == current`, true only at zero elapsed time. The
    "decay" label fired only when nothing else was pending, which is the one
    case production does not produce.

    0.10 reported, then one half-life later a +0.08 arrives: 0.05 + 0.08 = 0.13
    against a reported 0.10, so the unstated term is -0.05, ten times epsilon.
    """
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event())
    assert ledger.changelog("LONG", T0) is not None

    later = T0 + HALF_LIFE
    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION", resolved_at=later))
    line = ledger.changelog("LONG", later)

    assert "FLOW_ABSORPTION PROMOTED (SHORT, counted for LONG) at 3400 (+0.08)" in line
    assert "decay (-0.05)" in line


def test_the_changelog_names_the_clamp_rather_than_calling_it_decay():
    """C3, second breach. At the ceiling the residual is the clamp, not ageing,
    and labelling it "decay" would mislead the reader of the one artifact P5
    fits against. 0.95 reported, +0.10 arrives, the case reports 1.00.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 9)
    ledger.observe(_event(episode_type="LOADING_PASSIVE"))
    assert ledger.changelog("LONG", T0) is not None

    ledger.observe(_event())
    line = ledger.changelog("LONG", T0)

    assert line.startswith("long case 1.00, up from 0.95")
    assert "clamped (-0.05)" in line


def test_a_contribution_pruned_while_the_case_was_clamped_is_not_credited_later():
    """C4. A contribution filed while the case sits at a clamp bound never
    cleared, because `changelog` returns None without reaching the clear. It
    was then listed in whatever line the next real episode produced, crediting
    an episode that had already been pruned out of the case.

    One INVALIDATED at T0 pins the case at 0.00. Four half-lives later
    0.05 * 2**-4 = 0.003125 < 0.005, so the prune drops it in the very call
    that files the promotion.
    """
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(verdict=EpisodeVerdict.INVALIDATED))
    assert ledger.score("LONG", T0) == 0.0
    assert ledger.changelog("LONG", T0) is None

    later = T0 + 4 * HALF_LIFE
    ledger.observe(_event(resolved_at=later))
    line = ledger.changelog("LONG", later)

    assert "INVALIDATED" not in line
    assert line.count("STOP_RUN_RECLAIM PROMOTED") == 1


def test_the_pending_list_never_outgrows_the_case():
    """C4, the bounded-memory half. `_unreported` was the one structure in this
    design that is not a bounded deque, which is what section 5.4 costs the
    whole thing against. A case held at a clamp bound never cleared it.
    """
    ledger = BiasLedger("GCZ6")
    for i in range(200):
        at = T0 + timedelta(seconds=i)
        ledger.observe(_event(verdict=EpisodeVerdict.INVALIDATED, resolved_at=at))
        assert ledger.changelog("LONG", at) is None, "clamped at zero throughout"

    assert len(ledger._unreported["LONG"]) <= BiasLedger.MAX_CONTRIBUTIONS


def test_spent_contributions_behind_a_live_one_are_pruned():
    """C5, and it is the finding neither review leg holds on its own. `_prune`
    popped only from the head, which is correct only if contributions are
    non-increasing along the deque. Weights differ by episode type, so a later
    small one spends out while an earlier large one has not.

    One +0.10 at T0, then sixty-two INVALIDATED passive loadings at -0.025.
    At T0+4860s the head is 0.10 * 0.5**2.7 = 0.0154, above the floor, so the
    head-only loop stopped immediately; each negative is 0.0038, individually
    under epsilon and collectively -0.239. That is the whole case.
    """
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event())
    just_after = T0 + timedelta(seconds=1)
    for _ in range(62):
        ledger.observe(
            _event(
                episode_type="LOADING_PASSIVE",
                verdict=EpisodeVerdict.INVALIDATED,
                resolved_at=just_after,
            )
        )

    later = T0 + timedelta(seconds=4860)
    ledger.observe(_event(resolved_at=later))

    assert ledger.score("LONG", later) == pytest.approx(0.1154, abs=1e-4)


def test_the_decision_carries_the_raw_total_the_clamp_hides():
    """C6, the observability half. Thirteen live promotions are a raw 1.30 and
    a reported 1.00, so above the bound the reported number stops responding to
    anything that arrives - including six consecutive failures.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 13)

    decision = ledger.emission_check("LONG", T0, enabled=False)

    assert decision.conviction == 1.0
    assert decision.raw_conviction == pytest.approx(1.30)


def test_the_clamp_still_saturates_and_that_is_deliberate():
    """C6 is HALF-fixed on purpose, and this arm is the record of that.

    Leg A's suggested fix caps the raw sum on write. Its own confidence line
    reads "high on the mechanism, unmeasured on reachability" - it could not
    establish how large the raw sum actually gets. Changing the accumulator's
    arithmetic on an unmeasured estimate is a stopgap taken as a default, which
    the design principles forbid, so P4 ships the measurement and P5 decides.

    Delete this arm when P5 has the number. Until then it exists so the dead
    zone cannot be closed by accident and reported as a fix.
    """
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 13)
    assert ledger.score("LONG", T0) == 1.0

    for _ in range(6):
        ledger.observe(_event(verdict=EpisodeVerdict.INVALIDATED))

    assert ledger.score("LONG", T0) == 1.0, "raw 1.30 - 0.30 is still above the bound"
    assert ledger.emission_check("LONG", T0, enabled=False).raw_conviction == (
        pytest.approx(1.00)
    )


def test_the_ledger_logs_its_priors_once_at_construction():
    """C1, items 2 and 3. Locked decision 6 ships priors as stated constants
    AND logs them, so the later fits have something to move away from. The
    detectors honour that through `EpisodeEvent.priors`; the ledger's own
    priors reached neither a row nor a log line, so a template that later moved
    a weight would leave the log before and after indistinguishable, and any
    fit pooled across the change would be against a moving definition.
    """
    with capture_logs() as logs:
        BiasLedger("GCZ6")

    (entry,) = [e for e in logs if e["event"] == "episodes.ledger_priors"]
    assert entry["instrument"] == "GCZ6"
    assert entry["conviction_threshold"] == 0.60
    assert entry["decay_half_life_s"] == 1800.0
    assert entry["weight_stop_run_reclaim"] == 0.10


# --- D565: a PROMOTED BREAK_ACCEPT files against the opposite case ---


@pytest.mark.parametrize(("side", "opposite"), [("LONG", "SHORT"), ("SHORT", "LONG")])
def test_a_promoted_break_accept_files_against_the_opposite_case(side, opposite):
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    ledger.observe(_event(side, episode_type="BREAK_ACCEPT"))
    assert ledger.score(opposite, T0) == pytest.approx(0.10)
    assert ledger.score(side, T0) == 0.0


def test_the_fade_prunes_the_case_it_files_into():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    ledger.observe(_event("SHORT"))
    late = T0 + 5 * HALF_LIFE
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT", resolved_at=late))
    assert ledger.score("SHORT", late) == pytest.approx(0.10)


def test_a_fade_does_not_coerce_an_unknown_side_into_a_case():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    with pytest.raises(KeyError, match="unknown ledger side"):
        ledger.observe(_event("BUY", episode_type="BREAK_ACCEPT"))


def test_the_changelog_marks_a_faded_contribution():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT"))
    line = ledger.changelog("SHORT", T0)
    assert line is not None
    assert "BREAK_ACCEPT PROMOTED (LONG, counted for SHORT) at 3400 (+0.10)" in line


def test_a_faded_contribution_stays_off_its_own_sides_changelog():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    ledger.observe(_event("LONG"))
    ledger.changelog("LONG", T0)
    later = T0 + HALF_LIFE
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT", resolved_at=later))
    line = ledger.changelog("LONG", later)
    assert line is not None
    assert "BREAK_ACCEPT" not in line


def test_a_faded_break_accept_confirms_the_case_it_files_into():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    _stack(ledger, 6, side="SHORT")
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT", resolved_at=later))
    decision = ledger.emission_check("SHORT", later, enabled=True)
    assert decision.emit
    assert decision.fresh_confirmation.episode_type == "BREAK_ACCEPT"
    assert decision.fresh_confirmation.side == "LONG"


def test_the_fade_switched_off_files_on_the_episodes_own_side():
    ledger = BiasLedger(
        "GCZ6", LedgerConfig(fade_promoted_break_accept=False, file_break_accept=True)
    )
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT"))
    assert ledger.score("LONG", T0) == pytest.approx(0.10)
    assert ledger.score("SHORT", T0) == 0.0


@pytest.mark.parametrize(
    "episode_type",
    [
        "LOADING_AGGRESSIVE",
        "LOADING_PASSIVE",
        "LEVEL_RESOLUTION",
        "STOP_RUN_RECLAIM",
    ],
)
def test_the_other_promoted_types_file_on_their_own_side(episode_type):
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("LONG", episode_type=episode_type))
    assert ledger.score("LONG", T0) == pytest.approx(ledger.config.weight_for(episode_type))
    assert ledger.score("SHORT", T0) == 0.0


def test_an_invalidated_break_accept_still_counts_against_its_own_case():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    ledger.observe(_event("LONG"))
    invalidated = _event(
        "LONG", episode_type="BREAK_ACCEPT", verdict=EpisodeVerdict.INVALIDATED
    )
    ledger.observe(invalidated)
    assert ledger.score("LONG", T0) == pytest.approx(0.05)
    assert ledger.score("SHORT", T0) == 0.0


# --- D581: BREAK_ACCEPT files nothing while `file_break_accept` is off ---


def test_break_accept_files_nothing_when_filing_is_off():
    """Both sides are asserted: the fade is on by default, so a guard that
    only stopped the own-side filing would still score 0.10 on SHORT."""
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT"))
    assert ledger.score("LONG", T0) == 0.0
    assert ledger.score("SHORT", T0) == 0.0


def test_break_accept_cannot_confirm_an_emission_when_filing_is_off():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))
    _stack(ledger, 6, side="SHORT")
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT", resolved_at=later))
    decision = ledger.emission_check("SHORT", later, enabled=True)
    assert decision.emit is False


def test_an_invalidated_break_accept_files_nothing_when_filing_is_off():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))
    ledger.observe(_event("LONG"))
    ledger.observe(
        _event("LONG", episode_type="BREAK_ACCEPT", verdict=EpisodeVerdict.INVALIDATED)
    )
    assert ledger.score("LONG", T0) == pytest.approx(0.10)
    assert ledger.score("SHORT", T0) == 0.0


@pytest.mark.parametrize(
    "episode_type",
    [
        "FLOW_ABSORPTION",
        "LOADING_AGGRESSIVE",
        "LOADING_PASSIVE",
        "LEVEL_RESOLUTION",
        "STOP_RUN_RECLAIM",
    ],
)
def test_no_other_episode_type_is_silenced(episode_type):
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))
    ledger.observe(_event("LONG", episode_type=episode_type))
    filed = ledger.score("LONG", T0) + ledger.score("SHORT", T0)
    assert filed == pytest.approx(ledger.config.weight_for(episode_type))


def test_filing_switched_on_restores_the_faded_break():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT"))
    assert ledger.score("SHORT", T0) == pytest.approx(0.10)
    assert ledger.score("LONG", T0) == 0.0


def test_an_invalidated_break_accept_does_not_veto_when_filing_is_off():
    """The veto goes with the vote. A contradiction is a negative contribution
    sitting in the case, so a type that files nothing files no contradiction
    either and an emission it would have blocked now goes through.

    Seven, not six: six decays to 0.593 against the 0.6 threshold over the
    minute, so conviction would fail for a reason that is not the veto."""
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))
    _stack(ledger, 7, side="LONG")
    later = T0 + timedelta(seconds=60)
    ledger.observe(
        _event(
            "LONG",
            episode_type="BREAK_ACCEPT",
            verdict=EpisodeVerdict.INVALIDATED,
            resolved_at=later,
        )
    )
    assert ledger.emission_check("LONG", later, enabled=True).emit is True


def test_an_invalidated_break_accept_still_vetoes_when_filing_is_on():
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    _stack(ledger, 7, side="LONG")
    later = T0 + timedelta(seconds=60)
    ledger.observe(
        _event(
            "LONG",
            episode_type="BREAK_ACCEPT",
            verdict=EpisodeVerdict.INVALIDATED,
            resolved_at=later,
        )
    )
    assert ledger.emission_check("LONG", later, enabled=True).emit is False


def test_a_silenced_break_accept_never_reaches_the_changelog():
    """Files nothing has to mean files nothing, not files zero.

    A zero-weight contribution moves no score, so every conviction assertion
    above passes either way. It is still appended to the case and to the
    pending list, and `changelog` prints the pending list, so the line a human
    reads names an episode the ledger was told to ignore. That line is the
    seam; the score is not.
    """
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))
    _stack(ledger, 3, side="LONG")
    ledger.changelog("LONG", T0)
    later = T0 + timedelta(seconds=60)
    ledger.observe(
        _event(
            "LONG",
            episode_type="BREAK_ACCEPT",
            verdict=EpisodeVerdict.INVALIDATED,
            resolved_at=later,
        )
    )
    line = ledger.changelog("LONG", later)
    assert line is not None, "the case decayed past epsilon, so a line was due"
    assert "decay" in line, f"expected the move attributed to decay, got {line!r}"
    assert "BREAK_ACCEPT" not in line, f"a silenced episode reached the log: {line!r}"


# --- D608: absorption and a held level file for the side they argue for ---


def _level(side: str, last_phase: str, *, resolved_at: datetime = T0) -> EpisodeEvent:
    """A LEVEL_RESOLUTION whose phase history ends in ``last_phase``."""
    return replace(
        _event(side, episode_type="LEVEL_RESOLUTION", resolved_at=resolved_at),
        transitions=(
            ("CONTESTED", resolved_at - timedelta(minutes=5)),
            ("DEFENDED_ONCE", resolved_at - timedelta(minutes=2)),
            (last_phase, resolved_at),
        ),
    )


@pytest.mark.parametrize(("side", "opposite"), [("LONG", "SHORT"), ("SHORT", "LONG")])
def test_a_promoted_absorption_files_for_the_side_the_aggressor_ran_into(side, opposite):
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(side, episode_type="FLOW_ABSORPTION"))
    assert ledger.score(opposite, T0) == pytest.approx(0.08), (
        f"a {side} aggressor absorbed is evidence for {opposite}"
    )
    assert ledger.score(side, T0) == 0.0


def test_an_invalidated_absorption_counts_against_the_absorbed_side():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("SHORT"))
    ledger.observe(
        _event("LONG", episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
    )
    assert ledger.score("SHORT", T0) == pytest.approx(0.06), (
        "a LONG aggressor that was not absorbed takes 0.04 off the SHORT case"
    )
    assert ledger.score("LONG", T0) == 0.0


@pytest.mark.parametrize(("side", "opposite"), [("LONG", "SHORT"), ("SHORT", "LONG")])
def test_a_held_level_files_against_the_trend_it_held_against(side, opposite):
    ledger = BiasLedger("GCZ6")
    ledger.observe(_level(side, "RESOLVED_HOLD"))
    assert ledger.score(opposite, T0) == pytest.approx(0.08), (
        f"a level that held against a {side} trend is evidence for {opposite}"
    )
    assert ledger.score(side, T0) == 0.0


def test_a_broken_level_still_files_with_the_trend():
    """A CONTROL: it passes before and after the fix, and guards the hold test
    against a fix that flips every LEVEL_RESOLUTION."""
    ledger = BiasLedger("GCZ6")
    ledger.observe(_level("LONG", "RESOLVED_BREAK"))
    assert ledger.score("LONG", T0) == pytest.approx(0.08)
    assert ledger.score("SHORT", T0) == 0.0


def test_a_held_level_confirms_the_case_it_files_into():
    """Six at 0.10 decay to 0.586 over the minute; the hold's 0.08 lifts it to 0.666."""
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 6, side="SHORT")
    later = T0 + timedelta(seconds=60)
    ledger.observe(_level("LONG", "RESOLVED_HOLD", resolved_at=later))
    decision = ledger.emission_check("SHORT", later, enabled=True)
    assert decision.emit, f"a held LONG-trend level should confirm SHORT: {decision.reason}"
    assert decision.fresh_confirmation.episode_type == "LEVEL_RESOLUTION"
    assert decision.fresh_confirmation.side == "LONG"
