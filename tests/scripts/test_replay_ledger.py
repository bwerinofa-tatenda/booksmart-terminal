"""The bias-ledger replay's own tests. EI-2's red half.

Three ledger entries and a threshold recommendation rest on this replay, and
until now it existed only as scratchpad probes. The load-bearing arm is
``test_replay_agrees_with_a_hand_driven_ledger``: it is EI-1's live validation
in miniature, and what it pins is that the replay DRIVES a real ``BiasLedger``
rather than reimplementing its arithmetic, so the two cannot drift apart when
either changes.

Loaded by path following ``test_score_episode_outcomes.py`` next door, and
registered in ``sys.modules`` before exec for the same reason it gives: a frozen
dataclass resolves its field types through its own module.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.config import load_episodes_config
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import BiasLedger, LedgerConfig
from booksmart.products.registry import get_product
from booksmart.products.templates import load_product_template
from booksmart.research.episode_outcomes import Bar

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "replay_ledger.py"
_spec = importlib.util.spec_from_file_location("replay_ledger", _SCRIPT)
assert _spec and _spec.loader
R = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = R
_spec.loader.exec_module(R)

GC = "GCZ6"
NQ = "NQU6"
T0 = datetime(2026, 9, 1, 12, 0, tzinfo=timezone.utc)
HALF = timedelta(seconds=900)
FULL = timedelta(seconds=1800)


def _event(episode_type, side, verdict, at, instrument=GC):
    return EpisodeEvent(
        episode_type=episode_type,
        instrument=instrument,
        side=side,
        level_price=3400.0,
        verdict=verdict,
        opened_at=at - timedelta(minutes=5),
        resolved_at=at,
        session_bucket="RTH",
        instant_regime="BALANCED",
        confirmed_regime="BALANCED",
    )


@pytest.fixture
def events():
    """Six episodes, deliberately out of chronological order in the list.

    Covers both sides at one stamp, two instruments interleaved, a negative
    contribution, and an EXPIRED episode that files nothing yet still triggers
    an evaluation of its side.
    """
    return [
        _event("LEVEL_RESOLUTION", "LONG", EpisodeVerdict.EXPIRED, T0 + FULL),
        _event("LOADING_AGGRESSIVE", "LONG", EpisodeVerdict.PROMOTED, T0),
        _event("BREAK_ACCEPT", "SHORT", EpisodeVerdict.PROMOTED,
               T0 + timedelta(seconds=300), instrument=NQ),
        _event("STOP_RUN_RECLAIM", "LONG", EpisodeVerdict.INVALIDATED, T0 + HALF),
        _event("LOADING_PASSIVE", "SHORT", EpisodeVerdict.PROMOTED, T0),
        _event("BREAK_ACCEPT", "LONG", EpisodeVerdict.PROMOTED, T0),
    ]


def _drive_by_hand(events, config):
    """The naive reference: what ``_flush_ledger`` does, written out longhand."""
    ledgers: dict[str, BiasLedger] = {}
    out = {}
    keys = sorted({(e.instrument, e.resolved_at) for e in events},
                  key=lambda k: (k[1], k[0]))
    for instrument, at in keys:
        ledger = ledgers.get(instrument)
        if ledger is None:
            ledger = ledgers[instrument] = BiasLedger(instrument, config)
        sides = []
        for event in events:
            if event.instrument != instrument or event.resolved_at != at:
                continue
            ledger.observe(event)
            side = ledger.filing_side(event)
            if side not in sides:
                sides.append(side)
        for side in sides:
            decision = ledger.emission_check(side, at, enabled=True)
            out[(instrument, side, at)] = (decision.conviction,
                                           decision.raw_conviction)
    return out


def test_replay_agrees_with_a_hand_driven_ledger(events):
    config = LedgerConfig()
    expected = _drive_by_hand(events, config)
    anchors = R.replay(events, config)

    got = {(a.instrument, a.side, a.at): (a.conviction, a.raw_conviction)
           for a in anchors}
    assert len(anchors) == len(got), "one anchor per instrument, side and stamp"
    assert got.keys() == expected.keys()
    for key, (conviction, raw) in expected.items():
        assert got[key][0] == pytest.approx(conviction, abs=1e-12)
        assert got[key][1] == pytest.approx(raw, abs=1e-12)


def test_replay_conviction_matches_hand_computed_decay(events):
    """The arithmetic itself, independent of any driver, so this is not a mirror.

    Files BREAK_ACCEPT explicitly, because the SHORT figure below is the D565
    fade: a LONG promotion carrying its weight to the opposite case. Under a
    template that turns filing off (D582) this would pin 0.05 and stop covering
    the fade at all.
    """
    config = LedgerConfig(file_break_accept=True)
    got = {(a.instrument, a.side, a.at): a.conviction for a in R.replay(events, config)}

    assert got[(GC, "LONG", T0)] == pytest.approx(0.08)
    assert got[(GC, "SHORT", T0)] == pytest.approx(0.15)
    assert got[(NQ, "LONG", T0 + timedelta(seconds=300))] == pytest.approx(0.10)
    assert got[(GC, "LONG", T0 + HALF)] == pytest.approx(
        0.08 * 0.5**0.5 - 0.05, abs=1e-12
    )
    assert got[(GC, "LONG", T0 + FULL)] == pytest.approx(
        0.08 * 0.5 - 0.05 * 0.5**0.5, abs=1e-12
    )


def test_an_expired_episode_files_nothing_but_still_evaluates_its_side(events):
    got = {(a.instrument, a.side, a.at) for a in R.replay(events)}
    assert (GC, "LONG", T0 + FULL) in got
    assert (GC, "SHORT", T0 + FULL) not in got


def test_anchors_come_back_in_time_order(events):
    stamps = [a.at for a in R.replay(events)]
    assert stamps == sorted(stamps)


def test_replay_honours_the_config_it_is_given(events):
    low = R.replay(events, LedgerConfig(conviction_threshold=0.05))
    high = R.replay(events, LedgerConfig(conviction_threshold=0.60))

    assert any(a.emit for a in low)
    assert not any(a.emit for a in high)


def _bars(*rows):
    return [Bar(at=T0 + timedelta(minutes=i), high=h, low=lo, close=c)
            for i, (h, lo, c) in enumerate(rows)]


@pytest.mark.parametrize(
    "side,high,low,expected",
    [
        ("LONG", 101.0, 99.5, "WIN"),
        ("SHORT", 101.0, 99.5, "LOSS"),
        ("LONG", 100.5, 99.0, "LOSS"),
        ("SHORT", 100.5, 99.0, "WIN"),
        ("LONG", 101.0, 99.0, "AMBIG"),
        ("LONG", 100.5, 99.5, "NEITHER"),
    ],
)
def test_race_first_touch(side, high, low, expected):
    series = _bars((100.0, 100.0, 100.0), (high, low, 100.0))
    series += [Bar(at=T0 + timedelta(minutes=i), high=100.2, low=99.8, close=100.0)
               for i in range(2, 62)]
    assert R.race(GC, side, T0, {GC: series}, 1.0) == expected


def test_race_counts_a_touch_exactly_on_the_distance():
    series = _bars((100.0, 100.0, 100.0), (101.0, 99.5, 100.0))
    series += [Bar(at=T0 + timedelta(minutes=i), high=100.2, low=99.8, close=100.0)
               for i in range(2, 62)]
    assert R.race(GC, "LONG", T0, {GC: series}, 1.0) == "WIN"


def test_race_returns_none_when_the_horizon_runs_past_the_tape():
    series = _bars((100.0, 100.0, 100.0), (101.0, 99.5, 100.0))
    assert R.race(GC, "LONG", T0, {GC: series}, 1.0) is None


def test_clusters_split_on_a_gap_wider_than_the_rule():
    stamps = [T0, T0 + timedelta(minutes=29), T0 + timedelta(minutes=60)]
    assert [len(run) for run in R.clusters(stamps, gap_min=30)] == [2, 1]


def test_a_gap_exactly_on_the_rule_stays_one_cluster():
    stamps = [T0, T0 + timedelta(minutes=30)]
    assert [len(run) for run in R.clusters(stamps, gap_min=30)] == [2]


def test_clusters_sorts_before_splitting():
    stamps = [T0 + timedelta(minutes=60), T0, T0 + timedelta(minutes=29)]
    assert [len(run) for run in R.clusters(stamps, gap_min=30)] == [2, 1]


def test_binom_p_known_values():
    assert R.binom_p(5, 10) == pytest.approx(1.0)
    assert R.binom_p(0, 10) == pytest.approx(2 * 0.5**10)
    assert R.binom_p(10, 10) == pytest.approx(2 * 0.5**10)


def test_binom_p_of_an_empty_sample_is_not_a_number():
    assert R.binom_p(0, 0) != R.binom_p(0, 0)


def test_run_level_collapses_each_cluster_to_its_majority():
    scored = [
        (T0, "WIN"), (T0 + timedelta(minutes=1), "WIN"),
        (T0 + timedelta(minutes=2), "LOSS"),
        (T0 + timedelta(minutes=90), "LOSS"),
    ]
    wins, losses, _ = R.run_level(scored)
    assert (wins, losses) == (1, 1)


def _template_threshold(product):
    template = load_product_template(get_product(product))
    return load_episodes_config(template).conviction_threshold


def test_the_default_thresholds_are_the_templates():
    got = R._parse_thresholds(None)
    assert got == {p: _template_threshold(p) for p in ("GC", "ES", "NQ")}


def test_the_thresholds_are_read_off_whatever_the_profiles_name(tmp_path, monkeypatch):
    template = tmp_path / "probe.yaml"
    template.write_text("episodes:\n  conviction_threshold: 0.77\n", encoding="utf-8")
    monkeypatch.setattr(R, "template_path_by_product", lambda: {"GC": template})
    got = R._parse_thresholds(None)
    assert got == {"GC": 0.77}


def test_a_threshold_override_keeps_the_products_it_does_not_name():
    got = R._parse_thresholds("es=0.5")
    assert got == {**{p: _template_threshold(p) for p in ("GC", "ES", "NQ")}, "ES": 0.5}


@pytest.mark.parametrize(
    ("episode_type", "verdict", "fade", "expected"),
    [
        ("BREAK_ACCEPT", EpisodeVerdict.PROMOTED, True, "SHORT"),
        ("BREAK_ACCEPT", EpisodeVerdict.INVALIDATED, True, "SHORT"),
        ("FLOW_ABSORPTION", EpisodeVerdict.PROMOTED, True, "SHORT"),
        ("LOADING_AGGRESSIVE", EpisodeVerdict.PROMOTED, True, "LONG"),
        ("BREAK_ACCEPT", EpisodeVerdict.EXPIRED, True, "LONG"),
        ("BREAK_ACCEPT", EpisodeVerdict.PROMOTED, False, "LONG"),
    ],
)
def test_the_race_bets_the_side_the_ledger_files_for(episode_type, verdict, fade, expected):
    ledger = BiasLedger(GC, LedgerConfig(fade_promoted_break_accept=fade))
    assert R.bet_side(ledger, _event(episode_type, "LONG", verdict, T0)) == expected


def _stored_row(transitions: str) -> dict[str, str]:
    """One ``pattern_episodes`` row as ``query`` returns it: every value a CSV string."""
    return {
        "episode_type": "LEVEL_RESOLUTION",
        "instrument": GC,
        "side": "LONG",
        "verdict": "PROMOTED",
        "level_price": "3400.0",
        "opened_at": "2026-09-01 11:55:00+00",
        "resolved_at": "2026-09-01 12:00:00+00",
        "session_bucket": "RTH",
        "instant_regime": "BALANCED",
        "confirmed_regime": "BALANCED",
        "transitions": transitions,
    }


def _serve(monkeypatch, row):
    def query(sql):
        selected = sql.split("FROM", 1)[0]
        assert "transitions" in selected, "EPISODES_SQL does not select transitions"
        return [row]

    monkeypatch.setattr(R, "query", query)


def test_a_stored_hold_reaches_the_ledger_with_its_phases(monkeypatch):
    stored = (
        '[["CONTESTED", "2026-09-01T11:55:00+00:00"], '
        '["RESOLVED_HOLD", "2026-09-01T12:00:00+00:00"]]'
    )
    _serve(monkeypatch, _stored_row(stored))
    (event,) = R.load_events()
    assert event.transitions == (
        ("CONTESTED", T0 - timedelta(minutes=5)),
        ("RESOLVED_HOLD", T0),
    )


def test_an_episode_stored_without_transitions_loads_with_none(monkeypatch):
    _serve(monkeypatch, _stored_row(""))
    (event,) = R.load_events()
    assert event.transitions == ()
