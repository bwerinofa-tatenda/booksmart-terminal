"""P4 step 2: the accumulator and the decay.

The arithmetic is not invented here. Section 5.3 of the workspace plan gives a
worked changelog line:

    long case 0.62, up from 0.48: sweep-reclaim (+0.10),
    absorption HELD (+0.08), delta divergence still open (-0.04)

0.48 + 0.10 + 0.08 - 0.04 = 0.62 exactly, so the case score is the decayed
additive sum clamped to [0, 1] and needs no squashing curve and no second
parameter. The three magnitudes in that line are the weights this file asserts.

⚠️ The decay arms assert the score at EXACTLY one half-life and at exactly two,
not merely that it fell. A statistic asserted only at saturation is what the
mutation pass hands back: arms that straddle a boundary pin which side each
case falls on, and only an arm ON the boundary pins where the boundary is.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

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
    ledger.observe(_event(episode_type="FLOW_ABSORPTION"))  # +0.08
    ledger.observe(  # -0.04, half of FLOW_ABSORPTION's 0.08
        _event(episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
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
    """
    from booksmart.episodes.detectors.break_accept import _SIDE_BY_EDGE
    from booksmart.episodes.detectors.flow_absorption import _SIDE_BY_AGGRESSOR
    from booksmart.episodes.detectors.level_resolution import _SIDE_BY_TREND
    from booksmart.episodes.detectors.stop_run_reclaim import _SIDE_BY_ROLE

    for source in (_SIDE_BY_EDGE, _SIDE_BY_AGGRESSOR, _SIDE_BY_TREND, _SIDE_BY_ROLE):
        assert set(source.values()) <= set(BiasLedger.SIDES), source


# --------------------------------------------------------------------------
# P4 step 3: the changelog.
#
# ⚠️ The plan said to reproduce 5.3's worked line "byte-for-byte". Its NUMBERS
# are reproduced exactly here and its PROSE is not, deliberately. The glosses in
# that line - "sweep-reclaim", "absorption HELD", "delta divergence still open"
# - are not derivable from an `EpisodeEvent`: the first two are English for an
# episode type, and the third describes an episode that has not resolved, which
# the ledger by contract never sees. Reproducing them would mean hardcoding a
# prose table that belongs to P7's Telegram layer. So the assertion is on the
# score, the "up from", and the three signed magnitudes in order, with labels
# built from the row.
# --------------------------------------------------------------------------


def _reach_048(ledger: BiasLedger) -> None:
    """0.10 x 4 + 0.08 = 0.48, the worked example's starting score."""
    for _ in range(4):
        ledger.observe(_event(episode_type="STOP_RUN_RECLAIM"))
    ledger.observe(_event(episode_type="FLOW_ABSORPTION"))


def test_the_changelog_reproduces_the_worked_examples_arithmetic():
    ledger = BiasLedger("GCZ6")
    _reach_048(ledger)
    assert ledger.changelog("LONG", T0).startswith("long case 0.48, up from 0.00: ")

    ledger.observe(_event(episode_type="STOP_RUN_RECLAIM"))
    ledger.observe(_event(episode_type="FLOW_ABSORPTION"))
    ledger.observe(
        _event(episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
    )
    assert ledger.changelog("LONG", T0) == (
        "long case 0.62, up from 0.48: "
        "STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10), "
        "FLOW_ABSORPTION PROMOTED at 3400 (+0.08), "
        "FLOW_ABSORPTION INVALIDATED at 3400 (-0.04)"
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
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event())
    ledger.changelog("LONG", T0)
    assert (
        ledger.changelog("LONG", T0 + HALF_LIFE) == "long case 0.05, down from 0.10: decay"
    )


def test_a_reported_contribution_is_not_listed_twice():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(episode_type="STOP_RUN_RECLAIM"))
    ledger.changelog("LONG", T0)
    ledger.observe(_event(episode_type="BREAK_ACCEPT"))
    line = ledger.changelog("LONG", T0)
    assert line.count("STOP_RUN_RECLAIM") == 0
    assert line.count("BREAK_ACCEPT") == 1


def test_the_two_cases_report_independently():
    """Reporting the long case must not consume the short case's move."""
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("LONG"))
    ledger.observe(_event("SHORT"))
    assert ledger.changelog("LONG", T0) is not None
    assert ledger.changelog("SHORT", T0) == (
        "short case 0.10, up from 0.00: STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10)"
    )
