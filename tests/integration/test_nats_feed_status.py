"""Integration tests for NatsFeed.get_status() — verify bridge metrics are exposed.

Verifies that get_status() returns the correct merged dict of NATS connection
state and bridge status payload from rithmic.status messages.
"""

from __future__ import annotations

import asyncio
import time
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401

    from booksmart.core.types import BBOEvent, OrderBookSnapshot, Side, TradeEvent
    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

pytestmark = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")


class TestNatsFeedGetStatus:
    """Verify get_status() returns correct bridge metrics."""

    def test_status_with_no_bridge_data(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()

        assert isinstance(status, dict)
        assert status["nats_connected"] is False
        assert status["bridge.state"] == "unknown"
        assert status["bridge.heartbeat_rtt_ms"] == 0
        assert status["bridge.reconnects"] == 0
        assert status["bridge.trade_count"] == 0
        assert status["connected"] is False
        assert status["warming_up"] is False

    def test_status_with_bridge_data(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        # Simulate a bridge status message
        feed._last_status = {
            "state": "STREAMING",
            "heartbeat_rtt_ms": 12.5,
            "reconnects": 1,
            "trade_count": 5000,
            "bbo_count": 10000,
            "mbo_count": 25000,
            "mbp_count": 3000,
            "uptime_seconds": 3600,
            "nats_publish_errors": 0,
            "memory_mb": 45,
            "options_subscribed_count": 200,
        }
        feed._last_status_time = time.monotonic()

        status = feed.get_status()

        assert status["bridge.state"] == "STREAMING"
        assert status["bridge.heartbeat_rtt_ms"] == 12.5
        assert status["bridge.reconnects"] == 1
        assert status["bridge.trade_count"] == 5000
        assert status["bridge.bbo_count"] == 10000
        assert status["bridge.mbo_count"] == 25000
        assert status["bridge.mbp_count"] == 3000
        assert status["bridge.uptime_seconds"] == 3600
        assert status["bridge.nats_publish_errors"] == 0
        assert status["bridge.memory_mb"] == 45
        assert status["bridge.options_subscribed_count"] == 200

    def test_status_includes_nats_url(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://custom:5222"))
        status = feed.get_status()
        assert status["nats_url"] == "nats://custom:5222"

    def test_status_includes_subscribed_instruments(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._subscribed_instruments = {"GCM6:COMEX", "GCQ6:COMEX"}
        status = feed.get_status()
        assert set(status["subscribed_instruments"]) == {"GCM6:COMEX", "GCQ6:COMEX"}

    def test_status_age_seconds(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._last_status = {"state": "STREAMING"}
        feed._last_status_time = time.monotonic() - 10.0

        status = feed.get_status()
        assert status["status_age_seconds"] >= 9.0
        assert status["status_age_seconds"] <= 12.0

    def test_status_age_zero_when_no_status(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()
        assert status["status_age_seconds"] == 0.0

    def test_status_nats_connected_true(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        status = feed.get_status()
        assert status["nats_connected"] is True

    def test_status_nats_connected_false_when_nc_none(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._nc = None
        status = feed.get_status()
        assert status["nats_connected"] is False

    def test_status_warming_up_field(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()
        assert "warming_up" in status
        assert status["warming_up"] is False

    def test_status_includes_queue_overflow_drop_count(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._queue_overflow_drops = 7

        status = feed.get_status()
        assert status["queue_overflow_drops"] == 7

    def test_enqueue_event_keeps_latest_on_overflow(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._event_queue = asyncio.Queue(maxsize=1)

        first = MagicMock(name="first")
        second = MagicMock(name="second")

        feed._enqueue_event(first)
        feed._enqueue_event(second)

        assert feed._queue_overflow_drops == 1
        assert feed._event_queue.get_nowait() is second


_TS = datetime(2026, 7, 29, 13, 30, tzinfo=timezone.utc)


def _trade(price: float = 5000.0):
    return TradeEvent(
        instrument="ESU6",
        exchange_timestamp=_TS,
        price=price,
        volume=7,
        side=Side.BUY,
        trade_id=f"ESU6:1:{price}",
    )


def _bbo(bid: float = 4999.75):
    return BBOEvent(
        instrument="ESU6", timestamp=_TS, bid=bid, bid_size=10, ask=bid + 0.25, ask_size=12
    )


def _mbp():
    return OrderBookSnapshot(
        instrument="ESU6",
        timestamp=_TS,
        bids=[(4999.75, 10)],
        asks=[(5000.0, 12)],
        update_type=1,
    )


class TestOverflowShedsTheQuoteNotTheTrade:
    """#68 fix 2 — a full queue costs exactly one event; these pin WHICH one.

    D141 measured ES pinned at the 50,000 cap on 2.30 % of samples (GC never),
    and eviction was unconditionally drop-oldest, so the destroyed event was
    whatever sat at the head — trades included. A trade is unrecoverable: it
    accumulates into CVD, delta, the volume profile and the SVI volume buckets.
    A quote is a pure overwrite and the next one supersedes it.
    """

    @staticmethod
    def _full_feed(head):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._event_queue = asyncio.Queue(maxsize=1)
        feed._event_queue.put_nowait(head)
        return feed

    def test_an_incoming_quote_is_shed_rather_than_the_queued_trade(self):
        trade = _trade()
        feed = self._full_feed(trade)

        feed._enqueue_event(_bbo())

        assert feed._event_queue.get_nowait() is trade, (
            "a queued trade was evicted to make room for a replaceable quote"
        )

    def test_shedding_a_quote_evicts_nothing(self):
        feed = self._full_feed(_trade())

        feed._enqueue_event(_bbo())

        assert feed._event_queue.qsize() == 1
        assert feed.get_status()["dropped_from_queue_by_type"] == {}

    def test_a_shed_quote_is_still_counted_as_a_lost_event(self):
        feed = self._full_feed(_trade())

        feed._enqueue_event(_bbo())

        status = feed.get_status()
        assert status["queue_overflow_drops"] == 1
        assert status["queue_overflow_drops_by_type"] == {"bbo": 1}

    def test_an_incoming_trade_still_evicts_the_oldest(self):
        feed = self._full_feed(_bbo())
        trade = _trade()

        feed._enqueue_event(trade)

        assert feed._event_queue.get_nowait() is trade
        assert feed.get_status()["dropped_from_queue_by_type"] == {"bbo": 1}

    def test_a_book_delta_is_never_shed(self):
        """MBO/MBP carry increments, not snapshots — shedding one corrupts the book."""
        feed = self._full_feed(_bbo())
        mbp = _mbp()

        feed._enqueue_event(mbp)

        assert feed._event_queue.get_nowait() is mbp
        assert feed.get_status()["dropped_from_queue_by_type"] == {"bbo": 1}

    def test_a_queue_of_trades_still_admits_the_newest_trade(self):
        first, second = _trade(price=5000.0), _trade(price=5000.25)
        feed = self._full_feed(first)

        feed._enqueue_event(second)

        assert feed._event_queue.get_nowait() is second
        assert feed.get_status()["dropped_from_queue_by_type"] == {"trade": 1}

    def test_get_drop_counts_reads_the_two_keys_M8_names(self):
        """The heatmap's divergence monitor reads this 20 times a second.

        Separate from get_status() for that reason: get_status() assembles the
        whole health dict, including the per-instrument MBO sequence totals,
        which is the wrong cost at the column cadence.

        The two keys are the ones D21 names and they come from DIFFERENT
        counters, which is the part that is easy to get wrong: the MBP key is
        read from ``dropped_from_queue_by_type`` and says the reconstructed
        book may be corrupt, while the BBO key is read from
        ``queue_overflow_drops_by_type`` and says the quote we compare it
        against went stale. Note that an overflowing MBP stamps the overflow
        counter too, so reading the MBP number from that one would count a
        snapshot that survived.
        """
        feed = self._full_feed(_mbp())
        feed._enqueue_event(_mbp())  # evicts the queued snapshot: one mbp queue drop
        feed._enqueue_event(_bbo())  # shed, twice, and the queue is left alone
        feed._enqueue_event(_bbo())

        status = feed.get_status()
        assert status["dropped_from_queue_by_type"] == {"mbp": 1}
        assert status["queue_overflow_drops_by_type"] == {"mbp": 1, "bbo": 2}

        # One and two, so a reader that returned the pair the other way round
        # is visible here rather than passing on equal numbers.
        assert feed.get_drop_counts() == (1, 2), "mbp queue drops first, bbo overflow second"

    def test_an_mbp_that_overflowed_but_survived_is_not_a_queue_drop(self):
        """The two MBP numbers, separated. The arm above cannot tell them apart.

        Every overflow stamps ``queue_overflow_drops_by_type`` with the
        INCOMING event's type before the shed/evict branch runs, while
        ``dropped_from_queue_by_type`` is stamped with the EVICTED event's
        type. They agree only when those two types happen to match, which is
        what the arm above sets up, so it passes just as well against a reader
        that took the MBP number off the overflow counter.

        Here the incoming MBP is enqueued and a trade is evicted, so the
        overflow counter reads mbp=1 for a snapshot that was never lost. D12
        calls that key a guaranteed false positive for exactly this reason, and
        a monitor reading it would suppress its own true divergences at the
        moment of maximum load.
        """
        feed = self._full_feed(_trade())
        mbp = _mbp()

        feed._enqueue_event(mbp)

        assert feed._event_queue.get_nowait() is mbp, "the incoming snapshot was not kept"
        status = feed.get_status()
        assert status["queue_overflow_drops_by_type"] == {"mbp": 1}
        assert status["dropped_from_queue_by_type"] == {"trade": 1}
        assert feed.get_drop_counts() == (0, 0), (
            "an MBP that overflowed and was then enqueued is not an MBP the queue lost"
        )

    def test_get_drop_counts_reads_the_mbp_key_of_the_queue_counter(self):
        """A trade eviction must not read as an MBP eviction.

        ``dropped_from_queue_by_type`` is keyed by type and D12 is explicit
        that it is read per key and never in aggregate: the same counter's
        ``mbp`` key means the book may be corrupt and its ``bbo`` key means a
        quote was lost, which are different remedies.
        """
        feed = self._full_feed(_trade())
        feed._enqueue_event(_trade(price=5000.25))

        assert feed.get_status()["dropped_from_queue_by_type"] == {"trade": 1}
        assert feed.get_drop_counts() == (0, 0)


class TestNatsFeedGetStatusBridgeKeys:
    """Verify all expected bridge.* keys are present in get_status()."""

    EXPECTED_BRIDGE_KEYS = [
        "bridge.state",
        "bridge.heartbeat_rtt_ms",
        "bridge.reconnects",
        "bridge.trade_count",
        "bridge.bbo_count",
        "bridge.mbo_count",
        "bridge.mbp_count",
        "bridge.uptime_seconds",
        "bridge.nats_publish_errors",
        "bridge.memory_mb",
        "bridge.options_subscribed_count",
        # #151: the frame ledger. Every one of these is an EXIT from the C#
        # HandleTrade, and the identity below is what they are for.
        "bridge.trade_frames_received",
        "bridge.trade_dropped_presence",
        "bridge.trade_dropped_unflagged_no_data",
        "bridge.trade_dropped_unflagged_partial",
        "bridge.trade_dropped_flagged_no_price",
        "bridge.trade_dropped_flagged_no_size",
        "bridge.trade_dropped_flagged_no_data",
        "bridge.options_trade_count",
    ]

    def test_all_bridge_keys_present(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()
        for key in self.EXPECTED_BRIDGE_KEYS:
            assert key in status, f"Missing key: {key}"

    def test_bridge_keys_default_to_zero_or_unknown(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()
        assert status["bridge.state"] == "unknown"
        for key in self.EXPECTED_BRIDGE_KEYS:
            if key == "bridge.state":
                continue
            assert status[key] == 0, f"Key {key} should default to 0, got {status[key]}"


# Every exit from the C# ``MessageRouter.HandleTrade``. ``RecordTradeFrameReceived``
# is unconditional at the top of it, so a frame that enters leaves by exactly one
# of these. ``trade_count`` and ``options_trade_count`` are the two branches of the
# single ``PublishTrade`` call, not two separate publishes.
_TRADE_EXITS = (
    "trade_count",
    "options_trade_count",
    "trade_dropped_presence",
    "trade_dropped_unflagged_no_data",
    "trade_dropped_unflagged_partial",
    "trade_dropped_flagged_no_price",
    "trade_dropped_flagged_no_size",
    "trade_dropped_flagged_no_data",
)


def _feed_reporting(**counters):
    """A feed whose last bridge status is exactly the counters given."""
    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
    feed._last_status = dict(counters)
    return feed


class TestTradeFrameLedgerIsTotal:
    """#151: every received trade frame must be attributable to one exit.

    The point of splitting ``trade_dropped_invalid`` was to make the residual
    readable. A residual is only readable if the exits are exhaustive, so that
    is the property worth pinning, not the presence of any single key.
    """

    def test_the_exits_account_for_every_received_frame(self):
        counters = {name: (i + 1) * 3 for i, name in enumerate(_TRADE_EXITS)}
        counters["trade_frames_received"] = sum(counters.values())

        status = _feed_reporting(**counters).get_status()

        assert status["bridge.trade_frames_received"] == sum(
            status[f"bridge.{name}"] for name in _TRADE_EXITS
        )

    def test_an_unexported_exit_shows_up_as_a_residual(self):
        """CONTROL, and the load-bearing half.

        Without it the test above passes just as happily against a status dict
        that silently drops an exit, because a missing key defaults to 0 and 0
        is invisible in a sum. Here the option prints are real, so omitting
        ``options_trade_count`` from the sum must leave 12 unexplained. That is
        precisely the failure that made this key worth exporting.
        """
        counters = {name: (i + 1) * 3 for i, name in enumerate(_TRADE_EXITS)}
        counters["trade_frames_received"] = sum(counters.values())

        status = _feed_reporting(**counters).get_status()
        without_options = sum(
            status[f"bridge.{name}"] for name in _TRADE_EXITS if name != "options_trade_count"
        )

        assert counters["options_trade_count"] > 0, "the control needs real option prints"
        assert (
            status["bridge.trade_frames_received"] - without_options
            == counters["options_trade_count"]
        )
        assert status["bridge.options_trade_count"] == counters["options_trade_count"]

    def test_a_frame_that_never_decoded_is_not_in_the_ledger_at_all(self):
        """The fourth exit, and why it does NOT break the identity.

        ``MessageRouter.cs:139`` catches InvalidProtocolBufferException, which is
        a real exit from Route. It sits UPSTREAM of ``RecordTradeFrameReceived``,
        so such a frame is never counted as received and the identity still
        closes. The unqualified claim "there is no fourth exit" was wrong; the
        correct claim is that the fourth exit is above the ledger, not inside it.
        """
        counters = dict.fromkeys(_TRADE_EXITS, 0)
        counters["trade_count"] = 7
        counters["trade_frames_received"] = 7

        status = _feed_reporting(**counters).get_status()

        assert status["bridge.trade_frames_received"] == sum(
            status[f"bridge.{name}"] for name in _TRADE_EXITS
        )


# The bridge's own wire format. ``BridgeMetrics.ToStatusJson`` writes
# ``LastHeartbeatUtc.ToString("yyyy-MM-ddTHH:mm:ssZ")`` at
# ``services/rithmic-bridge/src/Metrics/BridgeMetrics.cs:154``, so every stamp
# below is shaped exactly like one production sends. Building the healthy case
# out of ``datetime.isoformat()`` instead would let a parser that only handles
# the offset form pass its own control.
_BRIDGE_STAMP_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def _stamp(seconds_ago: float) -> str:
    return (datetime.now(timezone.utc) - timedelta(seconds=seconds_ago)).strftime(
        _BRIDGE_STAMP_FORMAT
    )


def _feed_stamped(**bridge_fields):
    """A feed whose last bridge status carries the given fields."""
    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
    feed._last_status = {"state": "STREAMING", **bridge_fields}
    feed._last_status_time = time.monotonic()
    return feed


class TestBridgeHeartbeatAgeIsExported:
    """The RTT gauge freezes rather than rising, so age is the honest measure.

    ``HeartbeatRttMs`` is written only on the path that handles a heartbeat
    REPLY. When Rithmic stops answering, the field keeps its last good value —
    a small, healthy-looking number — and nothing downstream can tell that from
    a genuinely fast link. ``last_heartbeat_utc`` is the field that does move,
    and the bridge has published it all along; it was simply never extracted.
    """

    def test_age_is_derived_from_the_stamp(self):
        status = _feed_stamped(last_heartbeat_utc=_stamp(300.0)).get_status()

        assert 299.0 <= status["bridge.heartbeat_age_seconds"] <= 302.0

    def test_a_live_bridge_reads_near_zero(self):
        """CONTROL: the healthy case must be readable as fresh, not merely absent."""
        status = _feed_stamped(last_heartbeat_utc=_stamp(0.0)).get_status()

        assert status["bridge.heartbeat_age_seconds"] <= 2.0

    def test_a_frozen_rtt_does_not_hide_a_stale_heartbeat(self):
        """The defect, in one assertion.

        Ten minutes without a reply, and the only heartbeat number exported
        today still reads 30.5 ms. Both facts come out of the same payload.
        """
        status = _feed_stamped(
            heartbeat_rtt_ms=30.5, last_heartbeat_utc=_stamp(600.0)
        ).get_status()

        assert status["bridge.heartbeat_rtt_ms"] == 30.5
        assert status["bridge.heartbeat_age_seconds"] >= 599.0


class TestUnreadableStampIsNotFreshness:
    """None, never 0.0.

    Zero means "replied this instant", which is maximum freshness. Defaulting
    an absent or malformed stamp to 0.0 would make every one of these cases
    read healthier than any real bridge ever does — the same failure as the
    frozen RTT, reintroduced by the fix for it.
    """

    def test_a_missing_stamp(self):
        assert _feed_stamped().get_status()["bridge.heartbeat_age_seconds"] is None

    def test_an_empty_stamp(self):
        status = _feed_stamped(last_heartbeat_utc="").get_status()
        assert status["bridge.heartbeat_age_seconds"] is None

    def test_an_unparseable_stamp(self):
        status = _feed_stamped(last_heartbeat_utc="not-a-timestamp").get_status()
        assert status["bridge.heartbeat_age_seconds"] is None

    def test_no_bridge_status_at_all(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        assert feed.get_status()["bridge.heartbeat_age_seconds"] is None

    def test_a_stamp_from_the_future_clamps_to_zero(self):
        """Clock skew between the bridge host and this process reads as fresh.

        Fresh is the safe direction: a negative age would be below every
        threshold anyway, and clamping keeps the gauge a duration.
        """
        status = _feed_stamped(last_heartbeat_utc=_stamp(-45.0)).get_status()
        assert status["bridge.heartbeat_age_seconds"] == 0.0


def _ssboe(seconds_ago: float) -> int:
    """The bridge's own exchange stamp for a trade that old, in epoch seconds."""
    return int(datetime.now(timezone.utc).timestamp() - seconds_ago)


class TestBridgeFeedAgeIsExported:
    """Liveness is not currency, and every liveness gauge read green.

    On 2026-08-21 the bridge fell to ~38% of real time under the ES/NQ option
    chains and served data 470-489s old for most of the cash session. It stayed
    connected throughout: one reconnect in 6.5h, zero gateway rotations, zero
    dropped ticks, a drained NATS queue, heartbeats answered. Every signal the
    bridge publishes describes the bridge reporting on ITSELF - frames received,
    replies returned, queue emptied - and not one of them measures whether the
    data crossing it is current.

    ``LastTradeSsboe`` is the field that does move, the bridge has published it
    all along (``BridgeMetrics.cs:129``, commented "for staleness detection"),
    and nothing has ever read it.
    """

    def test_age_is_derived_from_the_exchange_stamp(self):
        status = _feed_stamped(last_trade_ssboe=_ssboe(480.0)).get_status()

        assert 478.0 <= status["bridge.feed_age_seconds"] <= 483.0

    def test_a_current_feed_reads_near_zero(self):
        """CONTROL: the healthy case must read as fresh, not merely as absent.

        This is the state the same bridge was in until 13:22 UTC that day, on
        the same gateway, with the same subscriptions.
        """
        status = _feed_stamped(last_trade_ssboe=_ssboe(0.0)).get_status()

        assert status["bridge.feed_age_seconds"] <= 2.0

    def test_an_answered_heartbeat_does_not_hide_a_stale_feed(self):
        """The defect, in one assertion.

        The measured payload from the incident: the link is alive and answering
        inside a second, and the tape it carries is eight minutes behind the
        market. Both facts come out of the same status message, and today only
        the reassuring one is exported.
        """
        status = _feed_stamped(
            heartbeat_rtt_ms=766.0,
            last_heartbeat_utc=_stamp(1.0),
            last_trade_ssboe=_ssboe(489.0),
        ).get_status()

        assert status["bridge.heartbeat_rtt_ms"] == 766.0
        assert status["bridge.heartbeat_age_seconds"] <= 3.0
        assert status["bridge.feed_age_seconds"] >= 487.0


class TestUnreadableSsboeIsNotFreshness:
    """None, never 0.0, and never an age measured from 1970.

    ``LastTradeSsboe`` is a C# ``long``, so a bridge that has not yet seen a
    trade publishes 0 rather than omitting the key. Treating that as an epoch
    second yields an age of ~56 years, which trips every threshold the moment a
    process starts; treating it as an age of 0.0 says "traded this instant",
    which is the frozen-RTT blindness wearing a new number. Both are wrong in
    the direction that costs an alarm its credibility, so it is neither.
    """

    def test_a_zero_ssboe_is_not_a_1970_trade(self):
        status = _feed_stamped(last_trade_ssboe=0).get_status()
        assert status["bridge.feed_age_seconds"] is None

    def test_a_missing_ssboe(self):
        assert _feed_stamped().get_status()["bridge.feed_age_seconds"] is None

    def test_an_unreadable_ssboe(self):
        status = _feed_stamped(last_trade_ssboe="not-a-number").get_status()
        assert status["bridge.feed_age_seconds"] is None

    def test_no_bridge_status_at_all(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        assert feed.get_status()["bridge.feed_age_seconds"] is None

    def test_a_stamp_from_the_future_clamps_to_zero(self):
        """Exchange clocks run ahead of this process often enough to matter."""
        status = _feed_stamped(last_trade_ssboe=_ssboe(-45.0)).get_status()
        assert status["bridge.feed_age_seconds"] == 0.0
