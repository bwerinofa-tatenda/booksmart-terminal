"""The bridge feed-age hold: a late tape emits nothing.

The shipped gate reads the Python-side tick age, which measures arrival and so
reads near zero on a tape that arrives late. These arms pin the hold on the
bridge's own stamp. Plan and mutation table: tasks/feed-age-gate-2026-09-26.md.
"""

from __future__ import annotations

import ast
import inspect
import logging
from datetime import datetime, timezone

_SLOT_AT = datetime(2026, 9, 22, 14, 10, tzinfo=timezone.utc)


class _FeedReporting:
    """A feed whose bridge reports ``age`` as its feed age."""

    def __init__(self, age: float | None) -> None:
        self.age = age

    def get_status(self) -> dict:
        return {"bridge.feed_age_seconds": self.age}


class _FeedWithoutABridge:
    """The synthetic and replay shape: no bridge key at all."""

    def get_status(self) -> dict:
        return {"state": "STREAMING", "feed_type": "synthetic"}


def _hold(feed):
    from booksmart.signals.feed_age_gate import bridge_feed_age_hold

    return bridge_feed_age_hold(feed)


def test_a_late_bridge_feed_holds_the_signal():
    assert _hold(_FeedReporting(61.0)) == "age=61s limit=60s"


def test_the_limit_itself_is_not_late():
    assert _hold(_FeedReporting(60.0)) is None


def test_a_healthy_feed_passes():
    assert _hold(_FeedReporting(6.0)) is None


def test_an_unmeasured_age_holds_rather_than_passes():
    assert _hold(_FeedReporting(None)) == "age=unmeasured limit=60s"


def test_a_feed_without_a_bridge_is_left_alone():
    assert _hold(_FeedWithoutABridge()) is None


def test_the_live_feed_carries_the_key_the_gate_reads():
    """A renamed key would turn production into the no-bridge case silently."""
    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig

    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))

    assert _hold(feed) == "age=unmeasured limit=60s"


def _recorder():
    """Stand-in for ``_record_specialist_live_pipeline_skip``."""
    calls: list[dict] = []

    async def record(**kwargs):
        calls.append(kwargs)
        return len(calls)

    return calls, record


async def _slot(feed):
    """Run the live loop's hold on one slot. Returns (held, recorded)."""
    from booksmart.main import _record_bridge_feed_age_skip

    calls, record = _recorder()
    held = await _record_bridge_feed_age_skip(
        instrument="GCZ6:COMEX", slot_at=_SLOT_AT, feed=feed, record=record
    )
    return held, calls


async def test_a_late_slot_is_held_and_leaves_an_attempt_row(caplog):
    from booksmart.signals import attempts as signal_attempts

    with caplog.at_level(logging.WARNING, logger="booksmart.main"):
        held, calls = await _slot(_FeedReporting(900.0))

    assert held is True
    assert len(calls) == 1, f"expected one attempt row for a held slot, recorded {calls}"
    assert calls[0]["reason"] == "BRIDGE_FEED_STALE"
    assert calls[0]["outcome"] == signal_attempts.OUTCOME_SKIPPED
    assert calls[0]["error_message"] == "age=900s limit=60s"
    assert calls[0]["instrument"] == "GCZ6:COMEX"
    assert calls[0]["slot_at"] == _SLOT_AT
    assert any("reason=bridge_feed_stale" in r.getMessage() for r in caplog.records), (
        "a held slot must log why it was held"
    )


async def test_an_unmeasured_slot_is_held_and_says_so():
    held, calls = await _slot(_FeedReporting(None))

    assert held is True
    assert [c["error_message"] for c in calls] == ["age=unmeasured limit=60s"]


async def test_a_fresh_slot_passes_and_records_nothing():
    held, calls = await _slot(_FeedReporting(6.0))

    assert held is False
    assert calls == []


async def test_a_slot_on_a_feed_without_a_bridge_passes():
    held, calls = await _slot(_FeedWithoutABridge())

    assert held is False
    assert calls == []


def _main_tree() -> ast.Module:
    import booksmart.main as main_module

    return ast.parse(inspect.getsource(main_module))


def _calls_named(root: ast.AST, name: str) -> list[ast.Call]:
    return [
        node
        for node in ast.walk(root)
        if isinstance(node, ast.Call)
        and (
            (isinstance(node.func, ast.Name) and node.func.id == name)
            or (isinstance(node.func, ast.Attribute) and node.func.attr == name)
        )
    ]


def test_the_live_loop_holds_on_bridge_feed_age_before_any_work():
    """The arms above pin the helper; this pins that the loop calls it, and where.

    The loop stands up a database, NATS and a bot, so its wiring is read from
    source, as ``test_specialist_live_runtime`` does for the tick gate.
    """
    loops = [
        node
        for node in ast.walk(_main_tree())
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "specialist_live_signal_loop"
    ]
    assert len(loops) == 1, "no specialist_live_signal_loop found - the parse is wrong"
    gates = [
        node
        for node in ast.walk(loops[0])
        if isinstance(node, ast.If)
        and isinstance(node.test, ast.Await)
        and _calls_named(node.test, "_record_bridge_feed_age_skip")
    ]
    assert len(gates) == 1, "the live loop does not gate on bridge feed age"
    gate = gates[0]
    assert [type(s) for s in gate.body] == [ast.Continue], "a held slot must end the slot"
    wiring = {k.arg: ast.unparse(k.value) for k in gate.test.value.keywords}
    assert wiring == {
        "instrument": "active_instrument",
        "slot_at": "slot_at",
        "feed": "feed",
        "record": "_record_specialist_live_pipeline_skip",
    }
    tick_gate = _calls_named(loops[0], "_record_stale_feed_skip")
    bias_reads = _calls_named(loops[0], "get_live_specialist_bias")
    assert tick_gate and bias_reads, "the loop's landmarks are gone - the parse is wrong"
    assert tick_gate[0].lineno < gate.lineno < min(b.lineno for b in bias_reads), (
        "the hold must sit after the tick gate and before the bias read"
    )
