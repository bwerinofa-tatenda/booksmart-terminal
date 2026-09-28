"""FAILED_AUCTION, the detector alone: the census's probe rule restated bar by bar.

The parity arm runs ``probe_events`` from ``scripts/failed_auction_census.py``
and this detector over the same bars and requires the same first events, so the
live type counts what the census counted (tasks/book1-route-a-plan-2026-09-27.md).
"""

from __future__ import annotations

import importlib.util
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.episodes.detectors import failed_auction as fa
from booksmart.episodes.events import EpisodeVerdict
from booksmart.indicators.liquidity.session_references import Ref

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "failed_auction_census.py"
_spec = importlib.util.spec_from_file_location("failed_auction_census_parity", _SCRIPT)
assert _spec and _spec.loader
C = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = C
_spec.loader.exec_module(C)

_UTC = timezone.utc
_T0 = datetime(2026, 9, 21, 14, 0, tzinfo=_UTC)
_FROM = _T0 + timedelta(minutes=30)
_UNTIL = _FROM + timedelta(hours=6)
_MINUTE = timedelta(minutes=1)
_HIGH = Ref("prior_day_high", 100.5, "high", _FROM, _UNTIL)
_LOW = Ref("prior_day_low", 99.5, "low", _FROM, _UNTIL)
# Five ticks through 100.5, then a close back inside: the hammer.
_HAMMER = (100.2, 101.0, 100.1, 100.3)
# Five ticks through 100.5 and a close outside: a probe left in flight.
_PROBE_OUT = (100.2, 101.0, 100.1, 100.6)
_BACK_IN = (100.6, 100.6, 100.3, 100.4)
_STAY_OUT = (100.6, 100.7, 100.6, 100.6)


def _detector() -> fa.FailedAuctionDetector:
    return fa.FailedAuctionDetector(instrument="GCZ6", tick_size=0.10, min_penetration_ticks=5.0)


def _bar(at: datetime, o: float, h: float, lo: float, c: float) -> fa.ClosedBar:
    return fa.ClosedBar(
        at=at, open=o, high=h, low=lo, close=c,
        instant_regime="BALANCED", confirmed_regime="TRENDING",
    )


def _feed(detector: fa.FailedAuctionDetector, bars: list[fa.ClosedBar]) -> list:
    events = []
    for bar in bars:
        events += detector.on_bar(bar)
    return events


def _installed(*refs: Ref) -> fa.FailedAuctionDetector:
    detector = _detector()
    assert detector.set_references(list(refs), at=_T0) == []
    return detector


def _verdicts(events: list) -> list[tuple]:
    return [(e.verdict, e.opened_at, e.resolved_at) for e in events]


def test_a_hammer_promotes_at_its_own_close_on_the_fade_side():
    events = _feed(_installed(_HIGH), [_bar(_FROM, *_HAMMER)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]
    event = events[0]
    assert (event.episode_type, event.side, event.level_price) == ("FAILED_AUCTION", "SHORT", 100.5)
    assert event.observed == {"reference": "prior_day_high", "penetration_ticks": pytest.approx(5.0)}
    assert (event.instant_regime, event.confirmed_regime) == ("BALANCED", "TRENDING")


def test_a_low_is_the_mirror_and_fades_long():
    events = _feed(_installed(_LOW), [_bar(_FROM, 99.8, 99.9, 99.0, 99.7)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]
    assert events[0].side == "LONG"


def test_a_close_on_the_level_is_not_back_inside():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM, 100.2, 101.0, 100.1, 100.5),
        _bar(_FROM + _MINUTE, 100.5, 100.6, 100.5, 100.5),
        _bar(_FROM + 2 * _MINUTE, 100.5, 100.6, 100.5, 100.5),
    ])
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 3 * _MINUTE)]


def test_the_reclaim_window_is_three_bars_counting_the_probe_bar():
    third = _feed(_installed(_HIGH), [
        _bar(_FROM, *_PROBE_OUT),
        _bar(_FROM + _MINUTE, *_STAY_OUT),
        _bar(_FROM + 2 * _MINUTE, *_BACK_IN),
    ])
    fourth = _feed(_installed(_HIGH), [
        _bar(_FROM, *_PROBE_OUT),
        _bar(_FROM + _MINUTE, *_STAY_OUT),
        _bar(_FROM + 2 * _MINUTE, *_STAY_OUT),
        _bar(_FROM + 3 * _MINUTE, *_BACK_IN),
    ])
    assert _verdicts(third) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + 3 * _MINUTE)]
    assert _verdicts(fourth) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 3 * _MINUTE)]


def test_a_reclaim_closing_exactly_600_s_after_the_probe_promotes():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM, *_PROBE_OUT),
        _bar(_FROM + 9 * _MINUTE, *_BACK_IN),
    ])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + 10 * _MINUTE)]


def test_a_reclaim_past_600_s_is_invalidated_at_the_deadline():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM, *_PROBE_OUT),
        _bar(_FROM + 10 * _MINUTE, *_BACK_IN),
    ])
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 10 * _MINUTE)]


def test_the_deadline_stops_at_the_end_of_the_span():
    events = _feed(_installed(_HIGH), [
        _bar(_UNTIL - 2 * _MINUTE, *_PROBE_OUT),
        _bar(_UNTIL, *_BACK_IN),
    ])
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _UNTIL - 2 * _MINUTE, _UNTIL)]


def test_a_bar_starting_at_the_end_of_the_span_opens_nothing():
    assert _feed(_installed(_HIGH), [_bar(_UNTIL, *_HAMMER)]) == []


def test_a_bar_before_the_span_opens_nothing():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM - _MINUTE, *_HAMMER),
        _bar(_FROM, 100.3, 100.4, 100.2, 100.3),
    ])
    assert events == []


def test_the_state_carries_the_last_close_before_the_span():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM - _MINUTE, 100.4, 100.8, 100.4, 100.7),
        _bar(_FROM, *_HAMMER),
    ])
    assert events == []


def test_with_no_bar_before_the_span_the_first_open_sets_the_state():
    assert _feed(_installed(_HIGH), [_bar(_FROM, 100.7, 101.0, 100.3, 100.4)]) == []


def test_a_probe_needs_the_close_before_it_inside():
    deep_outside = (100.7, 101.0, 100.6, 100.7)
    events = _feed(
        _installed(_HIGH),
        [_bar(_FROM, 100.3, 101.0, 100.3, 100.7)]
        + [_bar(_FROM + n * _MINUTE, *deep_outside) for n in range(1, 6)],
    )
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 3 * _MINUTE)]


def test_a_probe_on_the_gate_counts_despite_float_error():
    # (4096.4 - 4095.9) / 0.10 is 4.9999999999954525 in floats.
    ref = Ref("prior_day_high", 4095.9, "high", _FROM, _UNTIL)
    events = _feed(_installed(ref), [_bar(_FROM, 4095.6, 4096.4, 4095.5, 4095.7)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]


def test_the_first_promotion_retires_the_reference_for_its_day():
    detector = _installed(_HIGH)
    first = _feed(detector, [_bar(_FROM, *_HAMMER)])
    later = _feed(detector, [_bar(_FROM + 5 * _MINUTE, *_HAMMER)])
    resent = detector.set_references([_HIGH], at=_FROM + 6 * _MINUTE)
    assert _verdicts(first) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]
    assert (later, resent) == ([], [])


def test_a_reference_retired_on_one_day_is_tracked_on_the_next():
    day = timedelta(days=1)
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_HAMMER)])
    tomorrow = Ref("prior_day_high", 100.5, "high", _FROM + day, _UNTIL + day)
    assert detector.set_references([tomorrow], at=_FROM + day - _MINUTE) == []
    events = _feed(detector, [_bar(_FROM + day, *_HAMMER)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM + day, _FROM + day + _MINUTE)]


def test_a_late_install_replays_the_minutes_it_missed():
    detector = _detector()
    _feed(detector, [_bar(_FROM, *_HAMMER), _bar(_FROM + _MINUTE, 100.3, 100.4, 100.2, 100.3)])
    events = detector.set_references([_HIGH], at=_FROM + 2 * _MINUTE)
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]


def test_references_at_one_price_file_one_episode():
    rth = Ref("prior_rth_high", 100.5, "high", _FROM, _UNTIL)
    events = _feed(_installed(_HIGH, rth), [_bar(_FROM, *_HAMMER)])
    assert [e.observed["reference"] for e in events] == ["prior_day_high+prior_rth_high"]


def test_a_changed_reference_abandons_its_probe():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    moved = Ref("prior_day_high", 100.8, "high", _FROM, _UNTIL)
    events = detector.set_references([moved], at=_FROM + 2 * _MINUTE)
    assert [(e.verdict, e.level_price, e.resolved_at) for e in events] == [
        (EpisodeVerdict.INVALIDATED, 100.5, _FROM + 2 * _MINUTE)
    ]


def test_a_removed_reference_abandons_its_probe():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    events = detector.set_references([], at=_FROM + 2 * _MINUTE)
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 2 * _MINUTE)]


def test_an_abandon_after_the_deadline_is_stamped_at_the_deadline():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    events = detector.set_references([], at=_FROM + 30 * _MINUTE)
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 10 * _MINUTE)]


def test_an_unchanged_reference_keeps_its_probe():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    assert detector.set_references([_HIGH], at=_FROM + _MINUTE) == []
    events = _feed(detector, [_bar(_FROM + _MINUTE, *_BACK_IN)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + 2 * _MINUTE)]


def test_a_roll_invalidates_what_is_in_flight_and_forgets_the_day():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    rolled = detector.reset(at=_FROM + 2 * _MINUTE, new_instrument="GCG7")
    assert [(e.verdict, e.instrument, e.resolved_at) for e in rolled] == [
        (EpisodeVerdict.INVALIDATED, "GCZ6", _FROM + 2 * _MINUTE)
    ]
    assert detector.instrument == "GCG7"
    assert detector.set_references([_HIGH], at=_FROM + 2 * _MINUTE) == []
    assert _feed(detector, [_bar(_FROM + 2 * _MINUTE, *_BACK_IN)]) == []


_STEPS = (-0.4, -0.2, -0.1, 0.0, 0.1, 0.2, 0.4)
_WICKS = (0.0, 0.1, 0.3, 0.6)
# Minutes between bars; 9 and 11 put a reclaim either side of the 600 s bound.
_GAPS = (1, 1, 1, 1, 1, 2, 9, 11)


def _walk(seed: int) -> list:
    """400 bars wandering around 100.0, both references in reach."""
    rng = random.Random(seed)
    at, close, rows = _T0, 100.0, []
    for _ in range(400):
        open_ = close
        drift = -0.1 if close > 100.8 else (0.1 if close < 99.2 else 0.0)
        close = round(open_ + drift + rng.choice(_STEPS), 1)
        high = round(max(open_, close) + rng.choice(_WICKS), 1)
        low = round(min(open_, close) - rng.choice(_WICKS), 1)
        rows.append(C.MinuteRow(at, "GCZ6", open_, high, low, close, 1.0, 1.0, 1.0))
        at += timedelta(minutes=rng.choice(_GAPS))
    return rows


def _installed_at(rows: list, install: str) -> list:
    bars = [_bar(r.at, r.open, r.high, r.low, r.close) for r in rows]
    split = {
        "before": 0,
        "midway": next(i for i, r in enumerate(rows) if r.at >= _FROM + timedelta(hours=2)),
        "after": len(bars),
    }[install]
    detector = _detector()
    events = _feed(detector, bars[:split])
    events += detector.set_references([_HIGH, _LOW], at=rows[split - 1].at if split else _T0)
    return events + _feed(detector, bars[split:])


@pytest.mark.parametrize("install", ["before", "midway", "after"])
@pytest.mark.parametrize("seed", range(20))
def test_the_detector_counts_what_the_census_counted(seed, install):
    rows = _walk(seed)
    events = _installed_at(rows, install)
    for ref in (_HIGH, _LOW):
        probes = C.probe_events(
            rows, ref, tick=0.10, penetration_ticks=5.0, window_bars=3,
            window_s=600.0, scan_bars=30,
        )
        first = next((i for i, p in enumerate(probes) if p.failed), len(probes) - 1)
        census = [
            (p.probe_at, p.failed, p.reclaim_at + _MINUTE if p.failed else None)
            for p in probes[: first + 1]
        ]
        mine = [
            (e.opened_at, e.verdict is EpisodeVerdict.PROMOTED,
             e.resolved_at if e.verdict is EpisodeVerdict.PROMOTED else None)
            for e in events
            if e.observed["reference"] == ref.name
        ]
        assert mine == census, f"seed {seed}, install {install}, {ref.name}"
