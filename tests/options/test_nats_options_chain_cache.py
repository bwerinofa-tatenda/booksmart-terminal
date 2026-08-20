"""The discovered options chain survives a discovery timeout (F3a).

Measured 2026-08-20 at the COMEX reopen: a HEALTHY discovery walk spent at most
140.7 seconds against its 150.0-second ceiling, about 6% of margin, on a gateway
whose heartbeat RTT was a healthy 251-357 ms. The attempt one hour earlier timed
out at exactly 150s. So a timeout is not the signature of an outage here, it is
the normal outcome of a slow night, and today it blanks the whole chain and
takes the options dimension dark until the next retry succeeds.

The chain itself barely changes between sessions, so the previous one is a far
better answer than nothing. What makes reuse safe is that nothing downstream
trusts the cached list: ``_filter_discovered_options`` re-applies the strike
band against the CURRENT spot and drops any root whose DTE has gone negative,
both computed at call time rather than at discovery time, so an expired option
cannot survive into a subscription no matter how old the file is.
"""

from __future__ import annotations

import importlib.util
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

pytestmark = pytest.mark.skipif(
    not (importlib.util.find_spec("msgpack") and importlib.util.find_spec("nats")),
    reason="nats-py / msgpack not installed",
)

_INSTRUMENTS = [
    {"symbol": "OGZ6 C4600", "product_code": "OG", "strike_price": 4600.0},
    {"symbol": "OGZ6 P4500", "product_code": "OG", "strike_price": 4500.0},
]


class _FakeSub:
    async def unsubscribe(self) -> None:
        return None


class _FakeNats:
    """Minimal bridge stand-in.

    ``reply`` of ``None`` models the bridge never answering, which is the state
    the 150-second ceiling exists to bound. Otherwise the reply is delivered
    synchronously from inside ``publish``, before the caller reaches its
    ``wait_for``; resolving a future early is legal and keeps the test free of
    sleeps and of wall-clock ordering.
    """

    def __init__(self, reply: list[dict] | None) -> None:
        self.is_connected = True
        self._reply = reply
        self._cb = None

    async def subscribe(self, subject, cb=None):
        self._cb = cb
        return _FakeSub()

    async def publish(self, subject, data) -> None:
        if self._reply is None:
            return
        payload = json.dumps({"instruments": self._reply}).encode()
        await self._cb(SimpleNamespace(data=payload))


def _feed(cache_dir, reply):
    from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

    feed = NatsOptionsFeed(chain_cache_dir=cache_dir)
    feed._connected = True
    feed._shared_nc = _FakeNats(reply)
    return feed


def _write_cache(cache_dir, *, age_days: float, contract: str = "GCZ6") -> None:
    saved_at = datetime.now(timezone.utc) - timedelta(days=age_days)
    (cache_dir / f"{contract}_COMEX.json").write_text(
        json.dumps(
            {
                "saved_at": saved_at.isoformat(),
                "contract": contract,
                "exchange": "COMEX",
                "instruments": _INSTRUMENTS,
            }
        ),
        encoding="utf-8",
    )


def _no_reply_arrives(monkeypatch) -> None:
    """Collapse the 150-second ceiling so the timeout branch runs immediately."""
    from booksmart.options.feeds import nats_options_feed

    monkeypatch.setattr(nats_options_feed, "_DISCOVERY_TIMEOUT_SECONDS", 0.01)


async def test_a_successful_discovery_persists_the_chain(tmp_path):
    feed = _feed(tmp_path, _INSTRUMENTS)

    got = await feed._discover_listed_options("GCZ6", "COMEX", 4574.5)

    assert got == _INSTRUMENTS
    saved = json.loads((tmp_path / "GCZ6_COMEX.json").read_text(encoding="utf-8"))
    assert saved["instruments"] == _INSTRUMENTS
    assert saved["contract"] == "GCZ6"


async def test_a_timed_out_discovery_serves_the_persisted_chain(tmp_path, monkeypatch):
    """The whole point: a slow night returns yesterday's chain instead of nothing."""
    _write_cache(tmp_path, age_days=1.0)
    _no_reply_arrives(monkeypatch)
    feed = _feed(tmp_path, None)

    got = await feed._discover_listed_options("GCZ6", "COMEX", 4574.5)

    assert got == _INSTRUMENTS


async def test_a_cached_chain_past_the_age_cap_is_refused(tmp_path, monkeypatch):
    """Seven days is the cap, so an eight-day-old chain is not an answer.

    The cap is not about expiry, which the DTE filter already handles on every
    reuse. It is about the strike band: spot drifts, and a chain discovered
    around a spot far from today's brackets the wrong strikes even where every
    root in it is still listed.
    """
    _write_cache(tmp_path, age_days=8.0)
    _no_reply_arrives(monkeypatch)
    feed = _feed(tmp_path, None)

    assert await feed._discover_listed_options("GCZ6", "COMEX", 4574.5) == []


async def test_a_cached_chain_for_another_contract_is_refused(tmp_path, monkeypatch):
    """The roll hazard. GCZ6's options are not GCG7's, however fresh the file is."""
    _write_cache(tmp_path, age_days=0.5, contract="GCZ6")
    _no_reply_arrives(monkeypatch)
    feed = _feed(tmp_path, None)

    assert await feed._discover_listed_options("GCG7", "COMEX", 4574.5) == []


async def test_a_timed_out_discovery_with_no_cache_is_unchanged(tmp_path, monkeypatch):
    _no_reply_arrives(monkeypatch)
    feed = _feed(tmp_path, None)

    assert await feed._discover_listed_options("GCZ6", "COMEX", 4574.5) == []


async def test_no_cache_directory_disables_the_feature_entirely(tmp_path, monkeypatch):
    """Bare construction must stay byte-identical, because tests and the UOA tap use it."""
    _no_reply_arrives(monkeypatch)
    feed = _feed(None, _INSTRUMENTS)

    assert await feed._discover_listed_options("GCZ6", "COMEX", 4574.5) == _INSTRUMENTS
    assert list(tmp_path.iterdir()) == []


async def test_a_recovered_discovery_stops_reporting_the_cache(tmp_path, monkeypatch):
    """Recovery has to clear the flag, and mutation testing is what found this.

    The degraded status above is only worth having if it goes away. A feed that
    served a cache on a bad night and then got a first-hand answer an hour later
    is healthy, and reporting it as degraded anyway is the failure that teaches
    an operator to ignore the field. Pinned because the mutation that deleted
    the clearing line passed the whole set.
    """
    _write_cache(tmp_path, age_days=2.0)
    _no_reply_arrives(monkeypatch)
    feed = _feed(tmp_path, None)
    await feed._discover_listed_options("GCZ6", "COMEX", 4574.5)
    assert feed._cached_chain_age_days is not None

    feed._shared_nc = _FakeNats(_INSTRUMENTS)
    assert await feed._discover_listed_options("GCZ6", "COMEX", 4574.5) == _INSTRUMENTS

    assert feed._cached_chain_age_days is None


async def test_an_empty_cached_chain_is_not_an_answer(tmp_path, monkeypatch):
    """An empty file is the same as no file, and must not claim to be a chain.

    Serving it would return the same ``[]`` the caller already handles, but
    would ALSO set the age, so the status line would report a cache in use
    while the options dimension was dark. That is worse than the darkness.
    """
    (tmp_path / "GCZ6_COMEX.json").write_text(
        json.dumps(
            {
                "saved_at": datetime.now(timezone.utc).isoformat(),
                "contract": "GCZ6",
                "exchange": "COMEX",
                "instruments": [],
            }
        ),
        encoding="utf-8",
    )
    _no_reply_arrives(monkeypatch)
    feed = _feed(tmp_path, None)

    assert await feed._discover_listed_options("GCZ6", "COMEX", 4574.5) == []
    assert feed._cached_chain_age_days is None


async def test_serving_a_cached_chain_reports_degraded_rather_than_healthy(
    tmp_path, monkeypatch
):
    """A served cache is visible, and it follows the file's own precedent.

    ``_spot_degraded_reason`` already reports a feed that is connected,
    subscribed and quoting as NOT healthy when the pipeline is skipping cycles.
    A chain the bridge never re-confirmed is the same class of state, so it gets
    the same treatment rather than a silent pass.
    """
    _write_cache(tmp_path, age_days=2.0)
    _no_reply_arrives(monkeypatch)
    feed = _feed(tmp_path, None)
    await feed._discover_listed_options("GCZ6", "COMEX", 4574.5)

    feed._subscribe_requested_underlying = "GC"
    feed._last_discovered_count = len(_INSTRUMENTS)
    feed._last_matched_count = len(_INSTRUMENTS)
    feed._subscribed_symbols = {"OGZ6 C4600"}
    feed._quotes["OGZ6 C4600"] = object()

    connected, message = feed.current_options_status()

    assert connected is False
    assert "cached options chain" in message
