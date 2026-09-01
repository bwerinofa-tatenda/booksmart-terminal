from datetime import datetime, timedelta, timezone

import pytest

from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import BiasLedger
from booksmart.research.episode_population import (
    EpisodeRow,
    active_hours,
    contributes,
    roll_up,
    tally,
)

T0 = datetime(2026, 9, 1, 12, 0, tzinfo=timezone.utc)


def _event(verdict: EpisodeVerdict, at: datetime = T0) -> EpisodeEvent:
    return EpisodeEvent(
        episode_type="STOP_RUN_RECLAIM",
        instrument="GCZ6",
        side="LONG",
        level_price=3400.0,
        verdict=verdict,
        opened_at=at - timedelta(minutes=5),
        resolved_at=at,
        session_bucket="NY",
        instant_regime="TRENDING_LONG",
        confirmed_regime="TRENDING_LONG",
    )


def _row(
    verdict: EpisodeVerdict,
    *,
    episode_type: str = "STOP_RUN_RECLAIM",
    instrument: str = "GCZ6",
    at: datetime = T0,
) -> EpisodeRow:
    return EpisodeRow(
        episode_type=episode_type,
        instrument=instrument,
        verdict=verdict,
        resolved_at=at,
    )


def test_the_verdict_enum_still_has_three_members():
    # Guards the parametrize below: over an empty set it would collect zero
    # tests and report no failure at all.
    assert len(list(EpisodeVerdict)) == 3


@pytest.mark.parametrize("verdict", list(EpisodeVerdict))
def test_contributes_agrees_with_what_the_ledger_actually_files(verdict):
    """The census must not carry its own copy of the ledger's filing rule.

    Resolved through `observe` and `score`, the production path, against a
    positive baseline. Without the baseline an INVALIDATED-only case clamps to
    0.00 and reads identical to an EXPIRED one, so the arm would pass on a rule
    that got INVALIDATED backwards.
    """
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(EpisodeVerdict.PROMOTED))
    baseline = ledger.score("LONG", T0)

    ledger.observe(_event(verdict))
    moved = ledger.score("LONG", T0) != baseline

    assert moved is contributes(verdict)


def test_expired_is_the_only_verdict_that_contributes_nothing():
    assert contributes(EpisodeVerdict.EXPIRED) is False
    assert contributes(EpisodeVerdict.PROMOTED) is True
    assert contributes(EpisodeVerdict.INVALIDATED) is True


def test_tally_keys_on_type_and_product_together():
    cells = tally(
        [
            _row(EpisodeVerdict.PROMOTED),
            _row(EpisodeVerdict.INVALIDATED),
            _row(EpisodeVerdict.EXPIRED),
            _row(EpisodeVerdict.PROMOTED, instrument="ESU6"),
            _row(EpisodeVerdict.PROMOTED, episode_type="BREAK_ACCEPT"),
        ]
    )

    gc = cells[("STOP_RUN_RECLAIM", "GCZ6")]
    assert (gc.total, gc.promoted, gc.invalidated, gc.expired) == (3, 1, 1, 1)
    assert cells[("STOP_RUN_RECLAIM", "ESU6")].total == 1
    assert cells[("BREAK_ACCEPT", "GCZ6")].total == 1


def test_contributing_excludes_expired_rows():
    # Three expired against two contributing on purpose. At two and two the
    # rate reads 0.5 whichever of the counts it divides by, and a mutant
    # dividing by the wrong one survives.
    cells = tally(
        [
            _row(EpisodeVerdict.PROMOTED),
            _row(EpisodeVerdict.INVALIDATED),
            _row(EpisodeVerdict.EXPIRED),
            _row(EpisodeVerdict.EXPIRED),
            _row(EpisodeVerdict.EXPIRED),
        ]
    )

    cell = cells[("STOP_RUN_RECLAIM", "GCZ6")]
    assert cell.total == 5
    assert cell.contributing == 2
    assert cell.expiry_rate == pytest.approx(0.6)


def test_roll_up_sums_the_products_of_one_type():
    cells = tally(
        [
            _row(EpisodeVerdict.PROMOTED),
            _row(EpisodeVerdict.EXPIRED, instrument="ESU6"),
            _row(EpisodeVerdict.PROMOTED, instrument="NQU6"),
            _row(EpisodeVerdict.PROMOTED, episode_type="BREAK_ACCEPT"),
        ]
    )

    totals = roll_up(cells)

    assert totals["STOP_RUN_RECLAIM"].total == 3
    assert totals["STOP_RUN_RECLAIM"].contributing == 2
    assert totals["BREAK_ACCEPT"].total == 1


def test_active_hours_counts_occupied_hours_not_rows():
    stamps = [T0, T0 + timedelta(minutes=1), T0 + timedelta(minutes=59)]

    assert active_hours(stamps) == 1


def test_active_hours_skips_the_gap_a_weekend_leaves():
    """The denominator the rates use, and why it is not the span.

    Two occupied hours two days apart is 2, not the 49 the span would give.
    A wall-clock span counts a closed market as tape.
    """
    stamps = [T0, T0 + timedelta(days=2)]

    assert active_hours(stamps) == 2
