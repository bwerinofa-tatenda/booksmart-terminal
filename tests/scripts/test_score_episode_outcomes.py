"""The P5 driver's own tests, which is P5 review F6.

The review's own words for why this file exists: everything hard went into a
file with no coverage and everything easy went into a file with 26 arms. The
window arithmetic, the completeness rule, the control's bounds and the pooling
of three verdicts all live in the driver, and every published number came out
of it. ``tests/research/test_episode_outcome_scorer.py`` pins the half that did
not produce the result.

Loaded by path rather than imported, following ``tests/scripts/`` next door.
Nothing here touches Postgres: ``query`` is the only door to the container and
no arm goes through it.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.research.episode_outcomes import Bar, EpisodeScore, OutcomeVerdict

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "score_episode_outcomes.py"
_spec = importlib.util.spec_from_file_location("score_episode_outcomes", _SCRIPT)
assert _spec and _spec.loader
S = importlib.util.module_from_spec(_spec)
# Registered BEFORE exec: `Episode` is a dataclass, and `dataclasses` resolves a
# field's type through `sys.modules[cls.__module__]`, which is None for a module
# loaded by path and never registered. The failure is an AttributeError on
# NoneType raised from inside dataclasses, naming neither this file nor the
# script, so it reads as a corrupt dataclass rather than a missing registration.
sys.modules[_spec.name] = S
_spec.loader.exec_module(S)

HORIZON = timedelta(minutes=60)
T0 = datetime(2026, 8, 25, 18, 0, tzinfo=timezone.utc)


def _bars(minutes: list[int], *, close: float = 3400.0) -> list[Bar]:
    """A flat series at the given minute offsets from ``T0``.

    Flat on purpose: every arm here is about which bars are in the window, not
    about what the price did in them, and a flat series scores MISS so a HIT
    can only come from a bar deliberately given an excursion.
    """
    return [
        Bar(at=T0 + timedelta(minutes=m), high=close, low=close, close=close)
        for m in minutes
    ]


def _stamps(series: list[Bar]) -> list[datetime]:
    return [b.at for b in series]


def _episode(**kw) -> S.Episode:
    base = {
        "id": 1,
        "episode_type": "BREAK_ACCEPT",
        "instrument": "GCZ6",
        "side": "LONG",
        "verdict": "PROMOTED",
        "resolved_at": T0 + timedelta(minutes=30),
        "session_bucket": "LONDON",
        "confirmed_regime": "TREND",
    }
    return S.Episode(**{**base, **kw})


# ── F2: an interior gap must not read as a complete window ───────────────────


def test_a_contiguous_hour_is_complete():
    series = _bars(list(range(121)))
    _, window, complete = S.forward_window(
        series, _stamps(series), T0 + timedelta(minutes=30, seconds=20), HORIZON
    )
    assert complete is True
    assert len(window) == 60


def test_a_window_with_an_interior_hole_is_not_complete():
    """The published run's actual shape. The 21:00 hour holds no bars, so a
    window opened at 20:55 skips straight over it and comes back an hour later
    with four bars in hand. ``series[start:end]`` returns those four silently
    and the episode is scored MISS rather than UNSCORABLE, which is the
    difference between the tape being flat and there being no tape."""
    series = _bars(list(range(40)) + list(range(50, 121)))  # 40..49 missing
    _, window, complete = S.forward_window(
        series, _stamps(series), T0 + timedelta(minutes=30, seconds=20), HORIZON
    )
    assert complete is False, f"{len(window)} bars spanning a 10-minute hole"


def test_a_window_that_starts_on_the_far_side_of_a_gap_is_not_complete():
    """The hole's other position, and contiguity alone cannot see it. Here the
    missing minutes sit immediately after the resolution, so the bars that come
    back ARE consecutive and they DO reach the horizon; what is missing is the
    quarter hour right after the episode resolved, which is the part of the
    window it has most to say about."""
    series = _bars(list(range(31)) + list(range(45, 121)))  # 31..44 missing
    _, window, complete = S.forward_window(
        series, _stamps(series), T0 + timedelta(minutes=30, seconds=20), HORIZON
    )
    assert window and window[0].at == T0 + timedelta(minutes=45)
    assert complete is False


def test_a_window_that_runs_off_the_end_of_the_series_is_not_complete():
    series = _bars(list(range(61)))
    _, _, complete = S.forward_window(
        series, _stamps(series), T0 + timedelta(minutes=30, seconds=20), HORIZON
    )
    assert complete is False


def test_the_reference_is_the_bar_containing_the_resolution_not_the_next_one():
    series = _bars(list(range(121)))
    series[30] = Bar(at=T0 + timedelta(minutes=30), high=1.0, low=1.0, close=1.0)
    reference, window, _ = S.forward_window(
        series, _stamps(series), T0 + timedelta(minutes=30, seconds=20), HORIZON
    )
    assert reference == 1.0
    assert window[0].at == T0 + timedelta(minutes=31)


# ── F3: the control must be measured under the episode's rule ────────────────


def test_the_control_window_is_the_same_length_as_the_episodes():
    """A control measured under a different rule is not a control. The episode
    window is the bars in the half-open interval after the resolution instant;
    the control's reference sits exactly ON a bar stamp, so a rule keyed on
    ``bisect_left`` gives it one bar fewer and every lift inherits the
    difference as a positive bias."""
    series = _bars(list(range(241)))
    bars = {"GCZ6": series}
    samples = S.control_samples(bars, HORIZON, T0, T0 + timedelta(minutes=180))

    _, episode_window, _ = S.forward_window(
        series, _stamps(series), T0 + timedelta(minutes=30, seconds=20), HORIZON
    )
    control_at_30 = S.control_window(series, _stamps(series), 30, HORIZON)
    assert len(control_at_30) == len(episode_window)
    assert samples[("GCZ6", "LONG")], "the control produced no samples at all"


def test_an_episode_resolving_on_a_stamp_gets_the_control_s_window_exactly():
    """The other half of F3, and the arm above cannot see it. That one holds
    the episode off a stamp, where the two rules already agree; the bias is
    born on the boundary itself. An episode CAN resolve on a stamp, and when it
    does it must get the same interval as the control minute standing there, or
    the two rules differ on exactly the rows where they are compared."""
    series = _bars(list(range(241)))
    stamps = _stamps(series)
    _, window, _ = S.forward_window(series, stamps, T0 + timedelta(minutes=30), HORIZON)
    assert [b.at for b in window] == [
        b.at for b in S.control_window(series, stamps, 30, HORIZON)
    ]


def test_the_control_skips_a_minute_whose_window_has_an_interior_hole():
    """F2's other half. The completeness check the phase added tests the last
    stamp of the whole series, so on this data it never fired once on either
    side and the mechanism is inert against the only gaps the tape has."""
    series = _bars(list(range(40)) + list(range(50, 241)))
    samples = S.control_samples(
        {"GCZ6": series}, HORIZON, T0, T0 + timedelta(minutes=180)
    )
    kept = {at for at, _ in samples[("GCZ6", "LONG")]}
    assert T0 + timedelta(minutes=30) not in kept, "a window spanning the hole was kept"
    assert T0 + timedelta(minutes=60) in kept, "a clean window after the hole was dropped"


# ── P5 review P5-1 and P5-2: the two rules must agree ON a stamp ─────────────


def test_a_control_minute_missing_only_the_last_bar_of_its_window_is_dropped():
    """P5-1. ``reaches_horizon`` compares ``last + BAR`` against
    ``at + horizon``, and the ``+ BAR`` slack exists because an episode
    resolves BETWEEN stamps. A control minute sits exactly ON one, so at
    ``s = 0`` the slack is worth a whole bar and a window missing its final bar
    is admitted. Every control minute sits on that boundary, so this is the
    control's rule being one bar laxer than the episodes' on every row.

    The hole is at the window's LAST stamp, which is the only position where
    ``reaches_horizon`` decides: ``contiguous`` catches an interior hole and
    ``starts_immediately`` catches one at the front."""
    series = _bars(list(range(60)) + list(range(61, 241)))  # minute 60 missing
    samples = S.control_samples(
        {"GCZ6": series}, HORIZON, T0, T0 + timedelta(minutes=120)
    )
    kept = {at for at, _ in samples[("GCZ6", "LONG")]}
    assert T0 not in kept, "a window one bar short of the horizon was admitted"
    assert T0 + timedelta(minutes=61) in kept, "a clean window after the hole was dropped"


def test_the_control_keeps_a_minute_that_hit_before_its_window_ran_out():
    """P5-2, and it is the same asymmetry seen from the other side.
    ``score_episode`` tests the target BEFORE completeness, so an episode with a
    truncated window enters the tables if and only if it ALREADY HIT.
    ``control_samples`` drops the minute before it ever computes the excursion,
    so the control population has no equivalent set.

    That is right-censoring on one side only. The scored episodes are
    ``{complete} union {incomplete that hit}``, and the second set has a hit
    rate of 1.0 by construction, so every such episode adds ``(1 - p)`` to the
    lift numerator with nothing on the control side to match it."""
    series = _bars(list(range(40)) + list(range(50, 241)))  # 40..49 missing
    series[5] = Bar(at=T0 + timedelta(minutes=5), high=3409.0, low=3400.0, close=3400.0)
    samples = S.control_samples(
        {"GCZ6": series}, HORIZON, T0, T0 + timedelta(minutes=120)
    )
    kept = dict(samples[("GCZ6", "LONG")])

    _, window, complete = S.forward_window(
        series, _stamps(series), T0 + timedelta(seconds=20), HORIZON
    )
    episode = S.score_episode(
        "GCZ6", "LONG", 3400.0, window, window_complete=complete
    )
    assert complete is False, "the fixture no longer truncates the window"
    assert episode.outcome is OutcomeVerdict.HIT, "the episode rule kept it"
    assert kept.get(T0) is True, "the control rule discarded the same touch"


def test_the_control_and_the_episode_agree_on_the_same_stamp_end_to_end():
    """P5-7. The control used to compute its excursion inline while the episode
    path went through ``favourable_excursion``, so the one statistic behind
    every published number had two implementations and nothing compared them.
    They agreed, so no published number was wrong; F3 was the same class of
    drift caught after it had already biased a table.

    This arm is the end-to-end agreement check the suite lacked: for the same
    stamp, the same series and the same side, the control's boolean and the
    episode's verdict must be the same answer. It kills a re-inlined control
    that reads a different field, which is the state this fix left."""
    series = _bars(list(range(241)))
    series[45] = Bar(at=T0 + timedelta(minutes=45), high=3409.0, low=3400.0, close=3400.0)
    stamps = _stamps(series)
    samples = S.control_samples(
        {"GCZ6": series}, HORIZON, T0, T0 + timedelta(minutes=120)
    )
    control = dict(samples[("GCZ6", "LONG")])

    for minute in (0, 30, 44, 45, 60):
        at = T0 + timedelta(minutes=minute)
        reference, window, complete = S.forward_window(series, stamps, at, HORIZON)
        episode = S.score_episode(
            "GCZ6", "LONG", reference, window, window_complete=complete
        )
        assert control[at] is (episode.outcome is OutcomeVerdict.HIT), at


# ── F4: the neighbourhood must be two-sided at both ends of the sample ───────


def test_the_control_covers_the_neighbourhood_on_both_sides_of_the_sample():
    """An episode resolving in the first minute of the sample needs control
    minutes BEFORE it, and the bars were already loaded: ``load`` pads by two
    hours back and four forward and the bounds then throw that away, so every
    episode within an hour of either end is scored against a one-sided
    neighbourhood without anything saying so."""
    series = _bars(list(range(-120, 241)))
    lo, hi = T0, T0 + timedelta(minutes=60)
    samples = S.control_samples({"GCZ6": series}, HORIZON, lo, hi, pad=HORIZON)
    stamps = {at for at, _ in samples[("GCZ6", "LONG")]}
    assert min(stamps) <= lo - timedelta(minutes=59)
    assert max(stamps) >= hi


# ── F1: the three verdicts must not pool ─────────────────────────────────────


def test_an_expired_episode_is_held_out_of_the_directional_tables():
    """EXPIRED is the deadline passing with nothing decided. The ledger files
    it as ``None`` and says in as many words that it says nothing about
    direction, so asking whether price moved ``side`` afterwards is asking a
    question the row does not answer. It is counted, separately."""
    assert S.is_directional("PROMOTED") is True
    assert S.is_directional("INVALIDATED") is True
    assert S.is_directional("EXPIRED") is False


def test_the_tally_keys_carry_the_verdict_so_the_three_cannot_pool():
    """The blocker. ``side`` is fixed when the candidate OPENS and rides onto
    the row unchanged whatever the verdict, so a PROMOTED long and an
    INVALIDATED long are the same two letters and opposite claims. Pooled, a
    negative lift is the expected reading of the mixture even for a detector
    working perfectly."""
    series = _bars(list(range(241)))
    bars = {"GCZ6": series}
    episodes = [
        _episode(id=1, verdict="PROMOTED"),
        _episode(id=2, verdict="INVALIDATED"),
        _episode(id=3, verdict="EXPIRED"),
    ]
    scored = S.score_all(episodes, bars, HORIZON)
    samples = S.control_samples(bars, HORIZON, T0, T0 + timedelta(minutes=180))
    counted = S.tally(scored, S.keyed(lambda e: e.episode_type), samples, HORIZON)

    assert len(counted) == 3, counted
    assert {k.verdict for k in counted} == {"PROMOTED", "INVALIDATED", "EXPIRED"}
    assert all(k.key == ("BREAK_ACCEPT",) for k in counted)


def test_an_invalidated_episode_is_scored_on_its_own_side_not_the_opposite():
    """The review recommended scoring INVALIDATED against the OPPOSITE side.
    That is not what the ledger asserts and it is not taken: ``observe`` files
    the negative weight into ``_case(event.side)``, the episode's OWN case, so
    the claim is that the long case is weaker and NOT that the short case is
    stronger. Flipping the side would test a symmetry the ledger declines to
    make. Scored on its own side, the reading is simply inverted: for an
    INVALIDATED row a lift BELOW the baseline is the detector working."""
    series = _bars(list(range(241)))
    series[45] = Bar(at=T0 + timedelta(minutes=45), high=3420.0, low=3400.0, close=3400.0)
    scored = S.score_all([_episode(verdict="INVALIDATED")], {"GCZ6": series}, HORIZON)
    (_, score) = scored[0]
    assert score.outcome is OutcomeVerdict.HIT, "a LONG excursion scored a LONG row"


def test_the_tally_sorts_a_hit_a_miss_and_an_unscorable_into_their_own_columns():
    """P5-3, and it is the one gap F6 left. Every published rate and every
    published lift comes out of eight lines in ``tally``, and before this arm no
    test asserted that a scorable episode lands in ``hits`` rather than in
    ``misses``. Measured: replacing that branch with ``if True:`` makes every
    episode UNSCORABLE, every rate and lift print ``n/a``, and all 43 arms still
    pass, because the bucket is created by ``out[key(episode)]`` before the
    branch and the report arms assert on headers and keys.

    So the quadruple is asserted whole. The expected term is deliberately 0.5
    rather than 0.0: zero is also the value of an accumulator that was never
    added to, which is what makes the neighbouring side arm unable to tell a
    correctly scored row from a dropped one."""
    series = _bars(list(range(241)))
    series[45] = Bar(at=T0 + timedelta(minutes=45), high=3409.0, low=3400.0, close=3400.0)
    episodes = [
        _episode(id=1, episode_type="HIT_ROW"),
        _episode(id=2, episode_type="MISS_ROW", resolved_at=T0 + timedelta(minutes=60)),
        _episode(id=3, episode_type="NO_CONTROL_ROW", side="SHORT"),
    ]
    scored = S.score_all(episodes, {"GCZ6": series}, HORIZON)
    samples = {
        ("GCZ6", "LONG"): [(T0 + timedelta(minutes=m), m < 30) for m in range(60)]
    }
    counted = S.tally(scored, S.keyed(lambda e: e.episode_type), samples, HORIZON)
    by_type = {k.key[0]: v for k, v in counted.items()}

    assert by_type["HIT_ROW"] == (1, 0, 0, pytest.approx(0.5))
    assert by_type["MISS_ROW"] == (0, 1, 0, pytest.approx(0.5))
    assert by_type["NO_CONTROL_ROW"] == (0, 0, 1, 0.0), "scored against no control"


def test_the_expected_rate_uses_the_side_the_row_was_scored_on():
    """The control is keyed by (instrument, side) and the lift is observed
    minus expected. A row scored on one side and credited against the other
    side's baseline would carry the difference between the two baselines as
    lift, and the two differ here by up to 19 points."""
    series = _bars(list(range(241)))
    bars = {"GCZ6": series}
    scored = S.score_all([_episode(side="SHORT")], bars, HORIZON)
    samples = S.control_samples(bars, HORIZON, T0, T0 + timedelta(minutes=180))
    samples[("GCZ6", "LONG")] = [(T0 + timedelta(minutes=m), True) for m in range(120)]

    counted = S.tally(scored, S.keyed(lambda e: e.episode_type), samples, HORIZON)
    ((_, (h, m, _, expected)),) = counted.items()
    assert h + m == 1, "the row was dropped, so 0.0 below proves nothing"
    assert expected == 0.0, "credited against the LONG baseline for a SHORT row"


# ── P5-4: how wide the neighbourhood behind each lift actually was ───────────


def test_the_widths_report_the_narrowest_reach_each_way_and_count_the_truncated():
    """P5-4. F4 padded the minutes SAMPLED, which fixes the artificial bound and
    leaves the real one: a control minute only survives if its own forward
    window is complete, so the last usable one sits about a horizon before the
    tape ends however far the padding reaches. An episode resolving there is
    scored against a neighbourhood drawn entirely from before it, at half the
    intended width, and the lift it produces looks like every other lift.

    Two episodes, identical but for when they resolved, against control minutes
    that stop at 120. The first stands in the middle of them and the second at
    the very end of them."""
    series = _bars(list(range(241)))
    episodes = [
        _episode(id=1, resolved_at=T0 + timedelta(minutes=60)),
        _episode(id=2, resolved_at=T0 + timedelta(minutes=120)),
    ]
    scored = S.score_all(episodes, {"GCZ6": series}, HORIZON)
    samples = {
        ("GCZ6", "LONG"): [(T0 + timedelta(minutes=m), False) for m in range(121)]
    }
    widths = S.neighbourhood_widths(scored, samples, HORIZON)
    counted, back, forward, truncated = widths[("GCZ6", "LONG")]

    assert counted == 2
    assert back == timedelta(minutes=60), "both reach a full window backwards"
    assert forward == timedelta(0), "the one at the end of the tape has no forward side"
    assert truncated == 1, "and exactly one of the two is short of a full neighbourhood"


def test_an_episode_resolving_off_a_minute_boundary_is_not_called_truncated():
    """Bars sit on minute boundaries and episodes do not. An episode resolving
    at :40.79 past the minute can never reach a bar exactly 60 minutes away on
    both sides, because the far one lands at 60:19 and falls outside the window,
    so its widest possible neighbourhood is a bar short by construction.

    Every arm above resolves exactly on a boundary, which is the one dimension
    where the fixture was tidier than the tape: measured on the 321-episode run,
    290 of the 290 rows reaching a lift read truncated while only 21 were short
    by more than a bar, and the median shortfall was 6.8 seconds. A column that
    fires on every row is not a diagnostic. The tolerance is one bar, the same
    slack and the same reason as ``_window_complete``'s ``+ BAR``."""
    series = _bars(list(range(241)))
    at = T0 + timedelta(minutes=90, seconds=40, microseconds=795649)
    scored = S.score_all([_episode(resolved_at=at)], {"GCZ6": series}, HORIZON)
    samples = {
        ("GCZ6", "LONG"): [(T0 + timedelta(minutes=m), False) for m in range(181)]
    }
    counted, back, forward, truncated = S.neighbourhood_widths(
        scored, samples, HORIZON
    )[("GCZ6", "LONG")]

    assert counted == 1
    assert HORIZON - back < S.BAR, "short of the full window only by the offset"
    assert HORIZON - forward < S.BAR
    assert truncated == 0, "and a bar of quantisation is not a truncated neighbourhood"


def test_a_neighbourhood_short_by_more_than_a_bar_is_still_truncated():
    """The other side of the tolerance, which is the finding P5-4 actually is.
    Two minutes of missing tape is the control running out, not the clock, and
    it stays reported. Without this arm the fix above could be written as
    dropping the column."""
    series = _bars(list(range(241)))
    at = T0 + timedelta(minutes=90, seconds=40, microseconds=795649)
    scored = S.score_all([_episode(resolved_at=at)], {"GCZ6": series}, HORIZON)
    samples = {
        ("GCZ6", "LONG"): [(T0 + timedelta(minutes=m), False) for m in range(149)]
    }
    counted, _, forward, truncated = S.neighbourhood_widths(
        scored, samples, HORIZON
    )[("GCZ6", "LONG")]

    assert counted == 1
    assert HORIZON - forward > S.BAR, "the premise: the tape stops inside the window"
    assert truncated == 1


def test_an_episode_with_no_control_is_absent_from_the_widths_not_zero_wide():
    """It is already counted as UNSCORABLE and contributes to no lift, so a zero
    width for it would report a truncation that no published number depends on.
    The diagnostic has to cover the rows the tables actually used."""
    series = _bars(list(range(241)))
    scored = S.score_all([_episode(side="SHORT")], {"GCZ6": series}, HORIZON)
    samples = {("GCZ6", "LONG"): [(T0 + timedelta(minutes=m), False) for m in range(121)]}

    assert S.neighbourhood_widths(scored, samples, HORIZON) == {}


def test_an_unscorable_episode_with_a_control_around_it_is_absent_too():
    """The other way a row reaches no lift: its own forward window ran out, so
    it is UNSCORABLE however good the control minutes around it look. Counting
    its width would report a truncation that no published number rests on,
    which is a false alarm in a diagnostic whose whole job is alarms."""
    series = _bars(list(range(91)))
    scored = S.score_all([_episode(resolved_at=T0 + timedelta(minutes=60))], {"GCZ6": series}, HORIZON)
    ((_, score),) = scored
    assert score.outcome is OutcomeVerdict.UNSCORABLE, "the premise of this arm"
    samples = {("GCZ6", "LONG"): [(T0 + timedelta(minutes=m), False) for m in range(91)]}

    assert S.neighbourhood_widths(scored, samples, HORIZON) == {}


# ── The report itself, which is the only thing anybody reads ─────────────────


def test_the_report_splits_by_verdict_and_reports_expired_apart(monkeypatch, capsys):
    """The tables are where the split has to survive, and printing is the one
    path with nothing else pinning it. A verdict column on every table and an
    EXPIRED section under them is the whole shape of the F1 fix as a reader
    meets it; the arms above only prove the counts underneath are separable."""
    series = _bars(list(range(241)))
    episodes = [
        _episode(id=1, verdict="PROMOTED"),
        _episode(id=2, verdict="INVALIDATED"),
        _episode(id=3, verdict="EXPIRED"),
    ]
    monkeypatch.setattr(S, "load", lambda: (episodes, {"GCZ6": series}))
    monkeypatch.setattr(sys, "argv", ["score_episode_outcomes.py"])
    S.main()

    out = capsys.readouterr().out
    tables = out.split("\n## ")
    scored_tables = [t for t in tables if t.startswith(("By ", "The 5.5"))]
    assert len(scored_tables) == 4, [t.splitlines()[0] for t in tables]
    for section in scored_tables:
        header = next(ln for ln in section.splitlines() if ln.startswith("| "))
        assert "verdict" in header, section
        assert "EXPIRED" not in section, section

    (held_out,) = [t for t in tables if t.startswith("EXPIRED, held out")]
    header = next(ln for ln in held_out.splitlines() if ln.startswith("| "))
    assert "lift" not in header, header
    assert "BREAK_ACCEPT" in held_out


def test_the_report_carries_the_neighbourhood_widths_beside_the_lifts(
    monkeypatch, capsys
):
    """P5-4's delivery half. The whole point of the finding is that a truncated
    neighbourhood is invisible to the person reading the lift, so computing the
    widths and not printing them closes nothing."""
    series = _bars(list(range(241)))
    monkeypatch.setattr(S, "load", lambda: ([_episode()], {"GCZ6": series}))
    monkeypatch.setattr(sys, "argv", ["score_episode_outcomes.py"])
    S.main()

    (widths,) = [
        t for t in capsys.readouterr().out.split("\n## ") if t.startswith("Neighbourhood")
    ]
    header = next(ln for ln in widths.splitlines() if ln.startswith("| "))
    assert "back" in header and "forward" in header and "truncated" in header, header
    assert "GCZ6" in widths


# ── T2: the fourth matrix axis, whose data half is DE-33 ─────────────────────


def test_load_reads_the_value_position_out_of_the_priors_json(monkeypatch):
    """The code half of T2. DE-33 is the data half: no stored row carries a
    value position yet. If the driver does not READ the field, closing DE-33
    stamps it and the matrix still reports UNKNOWN on every row, with nothing
    pointing at the line that dropped it."""
    rows = [
        {
            "id": "1",
            "episode_type": "BREAK_ACCEPT",
            "instrument": "GCZ6",
            "side": "LONG",
            "verdict": "PROMOTED",
            "resolved_at": (T0 + timedelta(minutes=30)).isoformat(),
            "session_bucket": "LONDON",
            "confirmed_regime": "TREND",
            "priors": priors,
        }
        for priors in ('{"value_position": "ABOVE", "other": 1}', "{}", "")
    ]
    monkeypatch.setattr(S, "query", lambda sql: rows if "pattern_episodes" in sql else [])
    episodes, _ = S.load()

    assert [e.value_position for e in episodes] == ["ABOVE", None, None]


def test_the_matrix_reports_the_value_position_rather_than_unknown(monkeypatch, capsys):
    """And it has to survive as far as the printed axis, which is the only
    place a reader meets it."""
    series = _bars(list(range(241)))
    episodes = [_episode(id=1, value_position="ABOVE"), _episode(id=2)]
    monkeypatch.setattr(S, "load", lambda: (episodes, {"GCZ6": series}))
    monkeypatch.setattr(sys, "argv", ["score_episode_outcomes.py"])
    S.main()

    (matrix,) = [
        t for t in capsys.readouterr().out.split("\n## ") if t.startswith("The 5.5")
    ]
    values = [ln.split("|")[4].strip() for ln in matrix.splitlines() if "BREAK_ACCEPT" in ln]
    assert sorted(values) == ["ABOVE", "UNKNOWN"], matrix


# ── T1: the evidence label 5.5 asks every cell to carry ──────────────────────


def test_effective_n_counts_blocks_of_tape_not_rows():
    """Overlapping forward windows drawn from one tape are not independent
    samples. The most a bucket can contain is the number of non-overlapping
    horizon-length blocks its episodes span, which for episodes clustered
    inside one move is a small number however many rows there are.

    Three episodes an hour apart on a 60 minute horizon span two hours, so
    three blocks; three inside the same minute span one."""
    spread = [
        _episode(id=i, resolved_at=T0 + timedelta(minutes=60 * i)) for i in range(3)
    ]
    clustered = [_episode(id=i) for i in range(3)]
    miss = EpisodeScore(0.0, OutcomeVerdict.MISS)

    key = S.keyed(lambda e: e.episode_type)
    assert S.effective_n([(e, miss) for e in spread], key, HORIZON).popitem()[1] == 3.0
    assert S.effective_n([(e, miss) for e in clustered], key, HORIZON).popitem()[1] == 1.0


def test_an_unscorable_row_does_not_widen_the_effective_n_of_its_bucket():
    """It reaches no lift, so letting it stretch the span would credit the
    bucket with resolving power drawn from a row that contributed nothing."""
    key = S.keyed(lambda e: e.episode_type)
    rows = [
        (_episode(id=1), EpisodeScore(0.0, OutcomeVerdict.MISS)),
        (
            _episode(id=2, resolved_at=T0 + timedelta(hours=6)),
            EpisodeScore(None, OutcomeVerdict.UNSCORABLE),
        ),
    ]
    assert S.effective_n(rows, key, HORIZON).popitem()[1] == 1.0


def test_the_label_turns_measured_exactly_at_the_bar_that_resolves_a_lift():
    """The bar is P5-6's arithmetic: SE is sqrt(p(1-p)/n_eff), worst case at
    p = 0.5, so resolving a 10 point lift at two standard errors needs SE at
    or under 0.05 and therefore n_eff at or over 100. Asserted ON the boundary
    in both directions, because a threshold checked only far from it does not
    say where it is."""
    assert S.evidence_label(S.RESOLVABLE_N_EFF) == "measured"
    assert S.evidence_label(S.RESOLVABLE_N_EFF - 0.1) == "not measured and it matters"


def test_the_matrix_labels_every_cell_and_the_label_is_derived(monkeypatch, capsys):
    """5.5's final clause: each cell carries the manual's evidence label, so the
    matrix never hides which kind of number it is showing. Derived from the
    effective n beside it rather than typed, so it cannot go stale against the
    counts it sits next to, and derived from the EFFECTIVE n rather than the
    row count because that is the one the lift's resolving power turns on."""
    series = _bars(list(range(241)))
    monkeypatch.setattr(S, "load", lambda: ([_episode()], {"GCZ6": series}))
    monkeypatch.setattr(sys, "argv", ["score_episode_outcomes.py"])
    S.main()

    (matrix,) = [
        t for t in capsys.readouterr().out.split("\n## ") if t.startswith("The 5.5")
    ]
    header = next(ln for ln in matrix.splitlines() if ln.startswith("| "))
    assert "n_eff" in header and "label" in header, header
    row = next(ln for ln in matrix.splitlines() if "BREAK_ACCEPT" in ln)
    assert "not measured and it matters" in row, row
