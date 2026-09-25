"""WP7b slice i — CBOE index-options analytics adapter (`CboeOptionsFeed`).

Covers, against a recorded `_SPX`-shape fixture:
  * snapshot golden — field mapping, greeks passthrough, filter (strike band /
    DTE / zero-bid), additive basis translation, `is_weekly`, provider;
  * parity-basis — F0 (ATM put-call parity) + own-futures basis, rolling median,
    carry clamp, and the stale-futures / missing-parity → `spot_source="stale"`
    safe no-op;
  * which leg made the basis stale — one reason string per exit, since a single
    string for five causes is unreadable in a log;
  * the NQ (`rth_only`) market-hours + poll-window gate;
  * the non-streaming / provides-greeks feed posture;
  * `fetch_chain` keeping the event loop live across the parse.

No snapshot-UOA path is built or tested (§5.7 — ES/NQ UOA is CME-sourced).
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
import pytest

from booksmart.options.feeds.cboe_feed import CboeOptionsFeed
from booksmart.options.types import OptionType
from booksmart.products.base import CboeIndexOptionsSpec

_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "cboe_spx.json"
_UTC = timezone.utc
# The fixture timestamp is 2026-03-18 16:00 ET → snapshot ts = 15:45 ET; "today"
# (ET) = 2026-03-18. now_fn only governs own-futures freshness.
_NOW = datetime(2026, 3, 18, 19, 50, tzinfo=_UTC)
_FUTURES_TS = datetime(2026, 3, 18, 19, 49, tzinfo=_UTC)  # 60 s old → fresh


def _payload() -> dict:
    return json.loads(_FIXTURE.read_text(encoding="utf-8"))


def _es_spec() -> CboeIndexOptionsSpec:
    return CboeIndexOptionsSpec(
        underlying_symbol="ES",
        endpoint_path="delayed_quotes/options/_SPX.json",
        rth_only=False,
    )


def _nq_spec() -> CboeIndexOptionsSpec:
    return CboeIndexOptionsSpec(
        underlying_symbol="NQ",
        endpoint_path="delayed_quotes/options/_NDX.json",
        rth_only=True,
    )


def _feed(futures: tuple[float, datetime] | None, spec=None) -> CboeOptionsFeed:
    return CboeOptionsFeed(
        spec=spec or _es_spec(),
        futures_price_source=(lambda: futures),
        now_fn=lambda: _NOW,
    )


def _by_symbol(snapshot):
    return {q.symbol: q for q in snapshot.quotes}



def test_snapshot_golden_field_mapping_and_filters():
    feed = _feed((5010.0, _FUTURES_TS))
    snap = feed._snapshot_from_payload(_payload())

    assert snap.provider == "cboe"
    assert snap.underlying == "ES"
    assert snap.spot_source == "live"
    assert snap.spot_price == 5010.0
    # ts = payload (16:00 ET) − 15 min = 15:45 ET = 19:45 UTC.
    assert snap.timestamp == datetime(2026, 3, 18, 19, 45, tzinfo=_UTC)

    # 14 legs → drop the out-of-band 5500 strike, the DTE-75 June leg, and the
    # zero-bid monthly 5050 put = 11 kept.
    assert len(snap.quotes) == 11
    quotes = _by_symbol(snap)
    assert "SPX260318C05500000" not in quotes  # strike band
    assert "SPX260601C05000000" not in quotes  # DTE > 45
    assert "SPX260320P05050000" not in quotes  # zero-bid wing


def test_snapshot_greeks_passthrough_and_basis_translation():
    feed = _feed((5010.0, _FUTURES_TS))
    snap = feed._snapshot_from_payload(_payload())
    quotes = _by_symbol(snap)

    atm = quotes["SPX260318C05000000"]
    # Basis = futures(5010) − F0(5001) = +9 → additive strike shift.
    assert atm.strike == pytest.approx(5009.0)
    # Vendor greeks pass through verbatim (Black-76 recompute bypassed).
    assert atm.delta == pytest.approx(0.50)
    assert atm.gamma == pytest.approx(0.010)
    assert atm.iv == pytest.approx(0.15)
    assert atm.volume == 100
    assert atm.open_interest == 500
    assert atm.option_type == OptionType.CALL
    # 0-DTE 2026-03-18 is NOT the 3rd-Friday monthly (2026-03-20) → weekly.
    assert atm.is_weekly is True

    monthly = quotes["SPX260320C05000000"]
    assert monthly.strike == pytest.approx(5009.0)
    assert monthly.is_weekly is False  # 2026-03-20 is the 3rd-Friday monthly


def test_basis_is_additive_across_all_strikes():
    feed = _feed((5010.0, _FUTURES_TS))
    snap = feed._snapshot_from_payload(_payload())
    quotes = _by_symbol(snap)
    # Every raw strike shifted by the same +9 basis.
    assert quotes["SPX260318C04950000"].strike == pytest.approx(4959.0)
    assert quotes["SPX260318P05050000"].strike == pytest.approx(5059.0)
    assert quotes["SPX260320C04950000"].strike == pytest.approx(4959.0)


# ── Parity basis: stale, median, clamp ──────────────────────────────────────


def test_missing_futures_marks_stale_and_skips_translation():
    feed = _feed(None)  # no own-futures price
    snap = feed._snapshot_from_payload(_payload())
    assert snap.spot_source == "stale"
    assert snap.spot_price == 0.0
    # Basis 0 when stale → strikes are the raw index strikes (engine will skip).
    assert _by_symbol(snap)["SPX260318C05000000"].strike == pytest.approx(5000.0)


def test_stale_futures_timestamp_marks_stale():
    old_ts = datetime(2026, 3, 18, 19, 0, tzinfo=_UTC)  # 50 min old > 300 s window
    feed = _feed((5010.0, old_ts))
    snap = feed._snapshot_from_payload(_payload())
    assert snap.spot_source == "stale"


def test_basis_uses_rolling_median_over_fetches():
    holder: dict[str, tuple[float, datetime]] = {"f": (5010.0, _FUTURES_TS)}
    feed = CboeOptionsFeed(
        spec=_es_spec(),
        futures_price_source=lambda: holder["f"],
        now_fn=lambda: _NOW,
    )
    # F0 = 5001 → raw basis = futures − 5001.
    s1 = feed._snapshot_from_payload(_payload())  # raw 9 → median[9] = 9
    assert _by_symbol(s1)["SPX260318C05000000"].strike == pytest.approx(5009.0)

    holder["f"] = (5020.0, _FUTURES_TS)  # raw 19 → median[9,19] = 14
    s2 = feed._snapshot_from_payload(_payload())
    assert _by_symbol(s2)["SPX260318C05000000"].strike == pytest.approx(5014.0)

    holder["f"] = (5006.0, _FUTURES_TS)  # raw 5 → median[9,19,5] = 9
    s3 = feed._snapshot_from_payload(_payload())
    assert _by_symbol(s3)["SPX260318C05000000"].strike == pytest.approx(5009.0)


def test_wild_basis_is_carry_clamped():
    feed = _feed((6000.0, _FUTURES_TS))  # raw basis 999 — implausible
    snap = feed._snapshot_from_payload(_payload())
    # carry = 5000 × (0.043 − 0.013) × 90/365 ≈ 36.99 → clamp ±110.96.
    basis = _by_symbol(snap)["SPX260318C05000000"].strike - 5000.0
    assert basis == pytest.approx(3.0 * 5000.0 * 0.030 * (90 / 365), abs=1e-6)
    assert basis < 999.0


# ── Which leg made the basis stale ──────────────────────────────────────────

_STALE_EVENT = "options.basis_stale"
_FEED_LOGGER = "booksmart.options.feeds.cboe_feed"


def _stale_records(caplog):
    return [r for r in caplog.records if str(r.msg).startswith(_STALE_EVENT)]


def _stale_reason(feed, payload, caplog) -> str:
    """The reason field of the one basis-stale warning the parse emits."""
    with caplog.at_level(logging.WARNING, logger=_FEED_LOGGER):
        feed._snapshot_from_payload(payload)
    records = _stale_records(caplog)
    assert len(records) == 1, (
        f"expected exactly one {_STALE_EVENT} warning, got {len(records)}: "
        f"{[str(r.msg) % r.args for r in records]}"
    )
    return records[0].args[0]


def test_stale_reason_names_the_futures_leg(caplog):
    """Parity is computable here (F0 = 5001); only the own-futures price is gone."""
    assert _stale_reason(_feed(None), _payload(), caplog) == "futures_stale"


def test_stale_reason_names_a_missing_index_level(caplog):
    payload = _payload()
    payload["data"]["current_price"] = 0.0
    feed = _feed((5010.0, _FUTURES_TS))
    assert _stale_reason(feed, payload, caplog) == "no_current_price"


def test_stale_reason_names_an_empty_chain(caplog):
    payload = _payload()
    payload["data"]["options"] = []
    feed = _feed((5010.0, _FUTURES_TS))
    assert _stale_reason(feed, payload, caplog) == "no_legs"


def test_stale_reason_names_a_chain_quoted_on_one_side(caplog):
    """Legs arrive and every one is zero-bid, so none can carry a parity."""
    payload = _payload()
    for leg in payload["data"]["options"]:
        leg["bid"] = 0.0
    feed = _feed((5010.0, _FUTURES_TS))
    assert _stale_reason(feed, payload, caplog) == "no_quotable_legs"


def test_stale_reason_names_a_chain_with_no_paired_atm_strike(caplog):
    """Quotable calls arrive with no put at any strike, so parity has no pair.

    Distinct from the zero-bid case above: legs survive the freshness filter,
    and it is the CALL-and-PUT pairing at the ATM strike that is missing.
    """
    payload = _payload()
    payload["data"]["options"] = [
        leg
        for leg in payload["data"]["options"]
        if CboeOptionsFeed._parse_expiry_type(leg["option"])[1] is OptionType.CALL
    ]
    feed = _feed((5010.0, _FUTURES_TS))
    assert _stale_reason(feed, payload, caplog) == "no_two_sided_atm"


def test_a_live_basis_logs_no_stale_reason(caplog):
    """Control: both legs fresh emits no basis-stale warning at all."""
    with caplog.at_level(logging.WARNING, logger=_FEED_LOGGER):
        snap = _feed((5010.0, _FUTURES_TS))._snapshot_from_payload(_payload())
    assert snap.spot_source == "live"
    assert [str(r.msg) % r.args for r in _stale_records(caplog)] == []


def test_stale_reason_keeps_the_futures_leg_visible_when_both_fail(caplog):
    """Both legs fail: the parity reason wins and futures_fresh carries the other."""
    payload = _payload()
    payload["data"]["options"] = []
    with caplog.at_level(logging.WARNING, logger=_FEED_LOGGER):
        _feed(None)._snapshot_from_payload(payload)
    (record,) = _stale_records(caplog)
    assert record.args[0] == "no_legs"
    assert record.args[1] is False


# ── Feed posture + NQ hours gate ────────────────────────────────────────────


def test_feed_posture_non_streaming_provides_greeks():
    feed = _feed(None)
    assert feed.is_streaming() is False
    assert feed.provides_greeks() is True
    assert feed.get_status().provider == "cboe"


def test_nq_rth_only_market_hours_gate():
    feed = CboeOptionsFeed(spec=_nq_spec())
    et = timezone(__import__("datetime").timedelta(hours=-4))  # EDT on 2026-03-18

    def at(h, m, day=18):
        return datetime(2026, 3, day, h, m, tzinfo=et)

    # RTH 09:30–16:15 ET, weekday.
    assert feed.is_market_open(at(10, 0)) is True
    assert feed.is_market_open(at(9, 0)) is False  # pre-open
    assert feed.is_market_open(at(16, 30)) is False  # post-close
    assert feed.is_market_open(at(11, 0, day=21)) is False  # Saturday

    # Poll window widens RTH by ±15 min (09:15–16:30).
    assert feed.is_poll_window_open(at(9, 20)) is True
    assert feed.is_poll_window_open(at(9, 0)) is False
    assert feed.is_poll_window_open(at(16, 25)) is True
    assert feed.is_poll_window_open(at(16, 40)) is False


def test_es_gth_is_open_any_weekday():
    feed = CboeOptionsFeed(spec=_es_spec())  # rth_only=False
    et = timezone(__import__("datetime").timedelta(hours=-4))
    assert feed.is_market_open(datetime(2026, 3, 18, 3, 0, tzinfo=et)) is True  # overnight
    assert feed.is_market_open(datetime(2026, 3, 21, 3, 0, tzinfo=et)) is False  # Saturday


async def test_fetch_chain_follows_the_endpoint_to_its_new_host(monkeypatch):
    """CBOE answered the old host with a 307 to cdn-api.cboe.com from 2026-09-24."""
    payload = _payload()

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "cdn.cboe.com":
            moved = request.url.copy_with(host="cdn-api.cboe.com")
            return httpx.Response(307, headers={"Location": str(moved)})
        return httpx.Response(200, json=payload)

    real_client = httpx.AsyncClient
    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kwargs: real_client(transport=httpx.MockTransport(handler), **kwargs),
    )
    feed = CboeOptionsFeed(
        spec=_es_spec(),
        base_url="https://cdn.cboe.com/api/global",
        futures_price_source=lambda: (5010.0, _FUTURES_TS),
        now_fn=lambda: _NOW,
    )

    snapshot = await feed.fetch_chain("ES")

    assert snapshot is not None, "a 307 to the new host yielded no chain"
    assert snapshot.spot_source == "live"
    assert len(snapshot.quotes) == 11


def test_set_futures_price_source_post_construction():
    """main.py injects the basis leg AFTER factory construction (F11 wiring):
    a feed built without a source is stale; the setter flips it live."""
    feed = CboeOptionsFeed(spec=_es_spec(), now_fn=lambda: _NOW)
    snap = feed._snapshot_from_payload(_payload())
    assert snap.spot_source == "stale"

    feed.set_futures_price_source(lambda: (5010.0, _FUTURES_TS))
    snap = feed._snapshot_from_payload(_payload())
    assert snap.spot_source == "live"
    assert snap.spot_price == 5010.0
    assert _by_symbol(snap)["SPX260318C05000000"].strike == pytest.approx(5009.0)


_BLOCK_S = 0.20


async def test_fetch_chain_keeps_the_loop_live_across_the_parse():
    """The parse is CPU-bound and sized by the payload, so it belongs off the loop.

    `fetch_chain` awaits only the HTTP; `_snapshot_from_payload` then walks every
    leg with a regex, recomputes parity over them and builds every surviving
    quote, all synchronously. Measured 2026-08-14 against production's own spec:
    10 to 14 us per leg, and the loop gap equals the parse duration to within
    0.2 ms because nothing in it yields. At 10,800 legs that is a 155 ms stall on
    ES and NQ, upstream of the `to_thread` offload the pipeline already has, and a
    contiguous stall of that size is the shape that overflows a NATS pending
    buffer.

    The seam is a parse that blocks its calling thread, run beside a task ticking
    every 10 ms. On the loop the ticker cannot run at all; off it, it keeps
    ticking. The fixture is 14 legs, so the block is simulated rather than grown:
    this pins WHERE the parse runs, which is the behaviour, not how fast it is.
    """
    feed = _feed((5000.0, _FUTURES_TS))
    payload = _payload()

    async def _payload_source():
        return payload

    real_parse = feed._snapshot_from_payload

    def _blocking_parse(p):
        time.sleep(_BLOCK_S)
        return real_parse(p)

    feed._fetch_payload = _payload_source
    feed._snapshot_from_payload = _blocking_parse

    ticks = 0
    stop = False

    async def ticker():
        nonlocal ticks
        while not stop:
            await asyncio.sleep(0.01)
            ticks += 1

    task = asyncio.create_task(ticker())
    await asyncio.sleep(0.05)  # let the ticker reach its first await
    ticks = 0

    snapshot = await feed.fetch_chain("ES")

    stop = True
    task.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await task

    # fetch_chain degrades to None on any exception, so prove the parse ran.
    assert snapshot is not None
    assert snapshot.spot_source == "live"
    # A 10 ms sleep on Windows resolves at ~15.6 ms, so ~12 ticks fit in 200 ms.
    assert ticks >= 5, f"loop starved across the parse: {ticks} ticks in {_BLOCK_S}s"
