"""Plan 2 Commit C gating tests (tasks/regime-transitions-build-sheet.md §C.4).

Pins the §1.7 send matrix truth table, the directional 30-min key, the
directionless VOL key, the global hourly cap, FADE/FLAP_RESOLVE never reaching
the formatter, and the combined handler's decide-once → send → INSERT order.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.types import RegimeTransition
from booksmart.main import _decide_regime_advisory, _handle_regime_transition

_T0 = datetime(2026, 7, 8, 16, 0, tzinfo=timezone.utc)


def _evt(**overrides) -> RegimeTransition:
    base = {
        "instrument": "GCQ6",
        "timestamp": _T0,
        "axis": "PRICE",
        "window": "30m",
        "previous_label": "BALANCED",
        "new_label": "DRIFT_UP",
        "magnitude": 12.5,
        "vol_regime": "ELEVATED",
        "window_fill_pct": 0.9,
        "confirmed_minutes": 3,
        "kind": "ONSET",
        "direction": "LONG",
        "conjunction": {
            "C1_VOL": True,
            "C3_FLOW": True,
            "C4_BRIEF": True,
            "grade": "ALIGNED",
        },
        "message": "test",
    }
    base.update(overrides)
    return RegimeTransition(**base)


def _decide(event, now, *, sent_at=None, hour_log=None, cap=4):
    return _decide_regime_advisory(
        event,
        now,
        sent_at=sent_at if sent_at is not None else {},
        hour_log=hour_log if hour_log is not None else [],
        max_per_hour=cap,
    )


def _grade(g: str) -> dict:
    return {"C1_VOL": True, "C3_FLOW": True, "C4_BRIEF": False, "grade": g}


# ── send-matrix truth table ──────────────────────────────────────────────────


@pytest.mark.parametrize(
    "kind,overrides,expected",
    [
        ("ONSET", {"conjunction": _grade("ALIGNED")}, True),
        ("ONSET", {"conjunction": _grade("WATCH")}, True),
        ("ONSET", {"conjunction": _grade("MUTE")}, False),
        (
            "REVERSAL",
            {
                "previous_label": "TRENDING_DOWN",
                "conjunction": _grade("ALIGNED"),
            },
            True,
        ),
        (
            "REVERSAL",
            {"previous_label": "TRENDING_DOWN", "conjunction": _grade("WATCH")},
            True,
        ),
        (
            "REVERSAL",
            {"previous_label": "TRENDING_DOWN", "conjunction": _grade("MUTE")},
            False,
        ),
        (
            "ESCALATION",
            {
                "previous_label": "DRIFT_UP",
                "new_label": "TRENDING_UP",
                "direction": None,
                "conjunction": None,
            },
            True,
        ),
        (
            "ESCALATION",
            {
                "window": "1h",
                "previous_label": "DRIFT_UP",
                "new_label": "TRENDING_UP",
                "direction": None,
                "conjunction": None,
            },
            True,
        ),
        (
            "ESCALATION",
            {
                "window": "15m",
                "previous_label": "DRIFT_UP",
                "new_label": "TRENDING_UP",
                "direction": None,
                "conjunction": None,
            },
            False,
        ),
        (
            "VOL_SHIFT",
            {
                "axis": "VOL",
                "previous_label": "ELEVATED",
                "new_label": "EXPANDED",
                "direction": None,
                "conjunction": None,
                "vol_regime": None,
            },
            True,
        ),
        (
            "VOL_SHIFT",
            {
                "axis": "VOL",
                "previous_label": "QUIET",
                "new_label": "ELEVATED",
                "direction": None,
                "conjunction": None,
                "vol_regime": None,
            },
            False,
        ),
        (
            "VOL_SHIFT",
            {
                "axis": "VOL",
                "previous_label": "QUIET",
                "new_label": "EXPANDED",
                "direction": None,
                "conjunction": None,
                "vol_regime": None,
            },
            False,
        ),
        (
            "FADE",
            {
                "previous_label": "TRENDING_UP",
                "new_label": "DRIFT_UP",
                "direction": None,
                "conjunction": None,
            },
            False,
        ),
        (
            "FLAP_RESOLVE",
            {
                "previous_label": "DRIFT_UP",
                "new_label": "BALANCED",
                "direction": None,
                "conjunction": None,
            },
            False,
        ),
    ],
)
def test_send_matrix(kind, overrides, expected):
    assert _decide(_evt(kind=kind, **overrides), _T0) is expected


# ── rate limits ──────────────────────────────────────────────────────────────


def test_directional_30min_key_shared_by_onset_reversal_escalation():
    sent_at: dict = {}
    hour_log: list = []
    # ONSET LONG 30m sends and stamps (30m, LONG).
    assert _decide(_evt(), _T0, sent_at=sent_at, hour_log=hour_log) is True
    # A REVERSAL to the same (window, direction) 10 min later is suppressed.
    rev = _evt(
        kind="REVERSAL",
        previous_label="TRENDING_DOWN",
        conjunction=_grade("ALIGNED"),
    )
    assert (
        _decide(rev, _T0 + timedelta(minutes=10), sent_at=sent_at, hour_log=hour_log)
        is False
    )
    # Opposite direction is a different key — allowed.
    short = _evt(
        new_label="DRIFT_DOWN",
        direction="SHORT",
        conjunction=_grade("WATCH"),
    )
    assert (
        _decide(short, _T0 + timedelta(minutes=10), sent_at=sent_at, hour_log=hour_log)
        is True
    )
    # After 30 minutes the original key frees up.
    assert (
        _decide(_evt(), _T0 + timedelta(minutes=31), sent_at=sent_at, hour_log=hour_log)
        is True
    )


def test_vol_key_is_directionless_axis_window_label():
    sent_at: dict = {}
    hour_log: list = []
    vol = {
        "axis": "VOL",
        "kind": "VOL_SHIFT",
        "previous_label": "ELEVATED",
        "new_label": "EXPANDED",
        "direction": None,
        "conjunction": None,
        "vol_regime": None,
    }
    assert _decide(_evt(**vol), _T0, sent_at=sent_at, hour_log=hour_log) is True
    assert ("VOL", "30m", "EXPANDED") in sent_at
    # Same edge on the other window is a different key.
    assert (
        _decide(
            _evt(window="1h", **vol), _T0, sent_at=sent_at, hour_log=hour_log
        )
        is True
    )


def test_global_hourly_cap_across_keys():
    sent_at: dict = {}
    hour_log: list = []
    variants = [
        _evt(),  # (30m, LONG)
        _evt(new_label="DRIFT_DOWN", direction="SHORT", conjunction=_grade("WATCH")),
        _evt(window="15m", conjunction=_grade("ALIGNED")),
        _evt(window="1h", conjunction=_grade("ALIGNED")),
    ]
    for i, evt in enumerate(variants):
        assert (
            _decide(
                evt,
                _T0 + timedelta(minutes=i),
                sent_at=sent_at,
                hour_log=hour_log,
                cap=4,
            )
            is True
        )
    # 5th distinct-key advisory inside the hour: capped.
    fifth = _evt(
        window="15m",
        new_label="DRIFT_DOWN",
        direction="SHORT",
        conjunction=_grade("WATCH"),
    )
    assert (
        _decide(fifth, _T0 + timedelta(minutes=5), sent_at=sent_at, hour_log=hour_log, cap=4)
        is False
    )
    # Once the rolling hour clears, sends resume.
    assert (
        _decide(
            fifth,
            _T0 + timedelta(minutes=62),
            sent_at=sent_at,
            hour_log=hour_log,
            cap=4,
        )
        is True
    )


def test_rejected_decisions_consume_no_tokens():
    sent_at: dict = {}
    hour_log: list = []
    mute = _evt(conjunction=_grade("MUTE"))
    assert _decide(mute, _T0, sent_at=sent_at, hour_log=hour_log) is False
    assert sent_at == {} and hour_log == []


# ── combined handler: decide once → send → INSERT once ──────────────────────


class _Recorder:
    def __init__(self, decision: bool, broadcast_raises: bool = False):
        self.decision = decision
        self.decide_calls = 0
        self.broadcasts: list = []
        self.rows: list = []
        self.broadcast_raises = broadcast_raises

    def decide(self, event, now) -> bool:
        self.decide_calls += 1
        return self.decision

    async def broadcast(self, message) -> None:
        if self.broadcast_raises:
            raise RuntimeError("telegram down")
        self.broadcasts.append(message)

    def writer_add(self, table: str, row: dict) -> bool:
        self.rows.append((table, row))
        return True


async def test_handler_send_path_one_decision_one_insert():
    rec = _Recorder(decision=True)
    result = await _handle_regime_transition(
        _evt(),
        now=_T0,
        decide=rec.decide,
        broadcast=rec.broadcast,
        writer_add=rec.writer_add,
    )
    assert result is True
    assert rec.decide_calls == 1
    assert len(rec.broadcasts) == 1
    assert len(rec.rows) == 1
    table, row = rec.rows[0]
    assert table == "regime_transitions"
    assert row["advisory_sent"] is True


async def test_handler_rejected_path_inserts_with_false_and_never_formats():
    rec = _Recorder(decision=False)
    fade = _evt(
        kind="FADE",
        previous_label="TRENDING_UP",
        new_label="DRIFT_UP",
        direction=None,
        conjunction=None,
    )
    result = await _handle_regime_transition(
        fade,
        now=_T0,
        decide=rec.decide,
        broadcast=rec.broadcast,
        writer_add=rec.writer_add,
    )
    assert result is False
    assert rec.decide_calls == 1
    assert rec.broadcasts == []  # formatter/broadcast never reached
    assert len(rec.rows) == 1
    assert rec.rows[0][1]["advisory_sent"] is False


async def test_handler_broadcast_failure_never_drops_the_row():
    rec = _Recorder(decision=True, broadcast_raises=True)
    result = await _handle_regime_transition(
        _evt(),
        now=_T0,
        decide=rec.decide,
        broadcast=rec.broadcast,
        writer_add=rec.writer_add,
    )
    assert result is True
    assert len(rec.rows) == 1
    # advisory_sent records the step-1 decision, not delivery success (§C.3).
    assert rec.rows[0][1]["advisory_sent"] is True


async def test_handler_none_writer_is_safe():
    rec = _Recorder(decision=True)
    result = await _handle_regime_transition(
        _evt(),
        now=_T0,
        decide=rec.decide,
        broadcast=rec.broadcast,
        writer_add=None,
    )
    assert result is True and len(rec.broadcasts) == 1


# ── real-chain wiring: detector → real EventBus → handler → note ─────────────


async def test_real_bus_chain_detector_to_handler_to_note():
    """Council fix 2026-07-16: pin the real dispatch chain end-to-end.

    A real detector publishes through a real EventBus to an async handler
    mirroring the main.py closure body (§C.3/§D.2: decide → broadcast →
    INSERT, then note_regime_transition). Pins the awaited publish, the
    exact-type subscriber dispatch identity, and the call order — the class
    of bug a sync bus stub concealed (council blocker, f518ec7).
    """
    from booksmart.core.event_bus import EventBus
    from booksmart.signals.regime_transitions import RegimeTransitionDetector

    ladder: dict = {}

    async def none_svi():
        return None

    bus = EventBus()
    detector = RegimeTransitionDetector(
        ladder_getter=lambda: ladder,
        svi_getter=none_svi,
        snapshot_getter=(lambda: None),
        event_bus=bus,
        instrument="GCQ6",
        confirm_minutes=3,
        cooldown_seconds=600,
    )

    calls: list[str] = []
    rows: list = []

    def decide(evt, when) -> bool:
        calls.append("decide")
        return True

    async def broadcast(message) -> None:
        calls.append("broadcast")

    def writer_add(table, row) -> bool:
        calls.append("writer_add")
        rows.append((table, row))
        return True

    async def on_regime_transition(event: RegimeTransition):
        await _handle_regime_transition(
            event,
            now=_T0,
            decide=decide,
            broadcast=broadcast,
            writer_add=writer_add,
        )
        calls.append("note")

    bus.subscribe(RegimeTransition, on_regime_transition)

    def base_row(price: str, vol: str) -> dict:
        return {
            "price_regime": price,
            "vol_regime": vol,
            "returns_points": 12.0,
            "range_points": 31.0,
            "window_fill_pct": 0.9,
        }

    for w in ("15m", "30m", "1h"):
        ladder[w] = base_row("BALANCED", "QUIET")
    await detector.evaluate_minute(_T0)  # seed, no events
    assert calls == []

    ladder["15m"] = base_row("DRIFT_UP", "QUIET")  # only 15m flips
    for i in range(1, 4):
        await detector.evaluate_minute(_T0 + timedelta(minutes=i))

    # Exactly one confirmed ONSET delivered through the REAL bus, and the
    # handler ran in sheet order before evaluate_minute returned.
    assert calls == ["decide", "broadcast", "writer_add", "note"]
    table, row = rows[0]
    assert table == "regime_transitions"
    assert row["instrument"] == "GCQ6" and row["advisory_sent"] is True
