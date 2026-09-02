"""HistoricalLevelProvider — multi-horizon hi/lo candidate construction.

Covers correct hi/lo reduction per horizon, family-tag encoding, the
mid±distance_clip_dollars clip, coverage_meta short-history flagging, the
empty-before-refresh contract, and best-effort error swallowing.
"""

from __future__ import annotations

import logging
from datetime import date, datetime, time, timezone

import pytest
from freezegun import freeze_time

from booksmart.core.market_hours import ET_TZ
from booksmart.feeds.bars.series import SOURCE_HISTORY, Bar
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.historical_levels import (
    HistoricalLevelProvider,
    hilo_horizon,
    parse_hilo_tag,
)
from booksmart.killzones.scheduler import (
    recent_trading_dates,
    session_group_window_utc,
)

# Friday 2026-06-12 20:00 UTC — a CME trading date, mid-DST.
_NOW = datetime(2026, 6, 12, 20, 0, tzinfo=timezone.utc)


def _bar(epoch: int, high: float, low: float, *, volume: int = 100) -> Bar:
    return Bar(
        epoch=epoch,
        open=(high + low) / 2,
        high=high,
        low=low,
        close=(high + low) / 2,
        volume=volume,
        bid_volume=volume // 2,
        ask_volume=volume - volume // 2,
        num_trades=10,
        source=SOURCE_HISTORY,
    )


class FakeBarRepository:
    """Returns canned bars for every front-month call (range/symbol-agnostic).

    The provider now resolves the front month by VOLUME and queries by ROOT, so
    the fake exposes ``load_front_month_range`` (not ``load_range``); it stays
    symbol-agnostic — same canned bars regardless of root — so the single-contract
    legacy assertions stay green.
    """

    def __init__(self, bars: list[Bar] | None = None) -> None:
        self._bars = bars if bars is not None else [_bar(0, 3400.0, 3350.0)]
        self.calls: list[tuple[int, int]] = []

    async def load_front_month_range(
        self, root: str, start_epoch: int, end_epoch: int, *, sources
    ):
        self.calls.append((start_epoch, end_epoch))
        return list(self._bars)


class RaisingBarRepository:
    async def load_front_month_range(
        self, root: str, start_epoch: int, end_epoch: int, *, sources
    ):
        raise RuntimeError("postgres down")


def _gold_cfg(**overrides) -> HeatmapConfig:
    cfg = HeatmapConfig()
    for key, value in overrides.items():
        setattr(cfg, key, value)
    return cfg


# ── Tag parse helper ──────────────────────────────────────────────────────────


class TestParseHiloTag:
    def test_parses_each_family(self):
        assert parse_hilo_tag("dhi:0610") == ("dhi", "0610")
        assert parse_hilo_tag("sglo:LON:Mon0609") == ("sglo", "LON:Mon0609")
        assert parse_hilo_tag("mhi:Jun") == ("mhi", "Jun")

    def test_returns_none_for_non_hilo_sources(self):
        assert parse_hilo_tag("poc") is None
        assert parse_hilo_tag("resting") is None
        assert parse_hilo_tag("prior_high") is None  # no colon -> flat source

    def test_horizon_mapping(self):
        assert hilo_horizon("sghi") == "session"
        assert hilo_horizon("dlo") == "daily"
        assert hilo_horizon("whi") == "weekly"
        assert hilo_horizon("mlo") == "monthly"
        assert hilo_horizon("poc") is None



class TestCandidatesContract:
    def test_empty_before_refresh(self):
        provider = HistoricalLevelProvider(FakeBarRepository(), "GCM6", _gold_cfg())
        assert provider.candidates() == []

    async def test_candidates_is_identity_stable_until_refresh(self):
        provider = HistoricalLevelProvider(
            FakeBarRepository(), "GCM6", _gold_cfg(distance_clip_dollars=0.0)
        )
        await provider.refresh(3380.0)
        first = provider.candidates()
        second = provider.candidates()
        assert first is second  # same object -> clusterer cache stays warm

    async def test_disabled_config_yields_no_candidates(self):
        cfg = _gold_cfg(hilo_enabled=False)
        provider = HistoricalLevelProvider(FakeBarRepository(), "GCM6", cfg)
        candidates, coverage = await provider.compute(3380.0, now=_NOW)
        assert candidates == []
        assert coverage == {}


# ── hi/lo reduction + tags ────────────────────────────────────────────────────


class TestComputeHiLo:
    async def test_per_horizon_hi_lo_and_family_tags(self):
        bars = [_bar(0, 3400.0, 3350.0), _bar(60, 3420.0, 3360.0), _bar(120, 3410.0, 3340.0)]
        provider = HistoricalLevelProvider(
            FakeBarRepository(bars), "GCM6", _gold_cfg(distance_clip_dollars=0.0)
        )
        candidates, _ = await provider.compute(3380.0, now=_NOW)
        by_tag = dict(candidates)

        # Every horizon's hi/lo reduces to max(high)=3420 / min(low)=3340.
        fams = {parse_hilo_tag(tag)[0] for tag in by_tag}
        assert {"sghi", "sglo", "dhi", "dlo", "whi", "wlo", "mhi", "mlo"} <= fams

        for tag, price in candidates:
            fam, _ = parse_hilo_tag(tag)
            if fam in {"sghi", "dhi", "whi", "mhi"}:
                assert price == 3420.0
            else:
                assert price == 3340.0

    async def test_daily_tag_uses_most_recent_trading_date_mmdd(self):
        provider = HistoricalLevelProvider(
            FakeBarRepository(), "GCM6", _gold_cfg(distance_clip_dollars=0.0)
        )
        candidates, _ = await provider.compute(3375.0, now=_NOW)
        daily_details = {
            parse_hilo_tag(tag)[1] for tag, _ in candidates
            if parse_hilo_tag(tag)[0] in {"dhi", "dlo"}
        }
        # Friday 2026-06-12 is itself a trading date -> 0612 present.
        assert "0612" in daily_details

    async def test_session_tag_carries_group_and_weekday(self):
        provider = HistoricalLevelProvider(
            FakeBarRepository(), "GCM6", _gold_cfg(distance_clip_dollars=0.0)
        )
        candidates, _ = await provider.compute(3375.0, now=_NOW)
        session = [tag for tag, _ in candidates if parse_hilo_tag(tag)[0] in {"sghi", "sglo"}]
        # One hi + one lo per group (ASIA/LON/NY) -> 6 session candidates.
        assert len(session) == 6
        groups = {tag.split(":")[1] for tag in session}
        assert groups == {"ASIA", "LON", "NY"}

    async def test_monthly_label_is_month_abbrev(self):
        provider = HistoricalLevelProvider(
            FakeBarRepository(), "GCM6",
            _gold_cfg(distance_clip_dollars=0.0, hilo_monthly_months=1),
        )
        candidates, _ = await provider.compute(3375.0, now=_NOW)
        monthly = {
            parse_hilo_tag(tag)[1] for tag, _ in candidates
            if parse_hilo_tag(tag)[0] in {"mhi", "mlo"}
        }
        assert monthly == {"Jun"}



class TestDistanceClip:
    async def test_200_dollar_clip_drops_far_buckets(self):
        # mid 3380, clip $200 -> keep [3180, 3580]. hi=3650 (drop), lo=3300 (keep).
        bars = [_bar(0, 3650.0, 3300.0)]
        provider = HistoricalLevelProvider(
            FakeBarRepository(bars), "GCM6", _gold_cfg(distance_clip_dollars=200.0)
        )
        candidates, _ = await provider.compute(3380.0, now=_NOW)
        prices = {price for _, price in candidates}
        assert prices == {3300.0}  # every 3650 hi clipped away, 3300 lo kept
        # No hi-family tags survive (all his were 3650, beyond +$200).
        fams = {parse_hilo_tag(tag)[0] for tag, _ in candidates}
        assert fams.isdisjoint({"sghi", "dhi", "whi", "mhi"})

    async def test_zero_clip_keeps_everything(self):
        bars = [_bar(0, 9999.0, 1.0)]
        provider = HistoricalLevelProvider(
            FakeBarRepository(bars), "GCM6", _gold_cfg(distance_clip_dollars=0.0)
        )
        candidates, _ = await provider.compute(3380.0, now=_NOW)
        prices = {price for _, price in candidates}
        assert prices == {9999.0, 1.0}


# ── coverage_meta + data guard ────────────────────────────────────────────────


class TestCoverageMeta:
    # Frozen: refresh() takes no `now` and reads the real clock, so on a live
    # clock this expires once _NOW leaves the monthly lookback.
    @freeze_time("2026-06-12 20:00:00")
    async def test_flags_short_history_month(self, caplog):
        # Monthly lookback of 3 months, but only one month has bars -> short.
        class OneMonthRepo(FakeBarRepository):
            async def load_front_month_range(self, root, start_epoch, end_epoch, *, sources):
                self.calls.append((start_epoch, end_epoch))
                # Only the most recent month's per-date windows return bars; older
                # months come back empty. The per-date window END (just before the
                # 17:00 ET close) reliably carries the trading date's calendar
                # month, so gate on its month matching NOW's (June).
                end_dt = datetime.fromtimestamp(end_epoch, tz=timezone.utc).astimezone(
                    ET_TZ
                )
                if (end_dt.year, end_dt.month) == (_NOW.year, _NOW.month):
                    return [_bar(start_epoch, 3400.0, 3350.0)]
                return []

        cfg = _gold_cfg(distance_clip_dollars=0.0, hilo_monthly_months=3)
        provider = HistoricalLevelProvider(OneMonthRepo(), "GCM6", cfg)
        with caplog.at_level(logging.WARNING):
            await provider.refresh(3375.0)

        meta = provider.coverage["monthly"]
        assert meta["requested_months"] == 3
        assert meta["actual_months"] == 1
        assert meta["short"] is True
        assert any("hilo.coverage_short" in r.getMessage() for r in caplog.records)
        assert any("horizon=monthly" in r.getMessage() for r in caplog.records)

    # The other coverage arms all assert the SHORT case, so `covered <= months`
    # passed the whole file until this arm existed.
    @freeze_time("2026-06-12 20:00:00")
    async def test_complete_history_is_not_short(self, caplog):
        cfg = _gold_cfg(distance_clip_dollars=0.0, hilo_monthly_months=3)
        provider = HistoricalLevelProvider(FakeBarRepository(), "GCM6", cfg)
        with caplog.at_level(logging.WARNING):
            await provider.refresh(3375.0)

        meta = provider.coverage["monthly"]
        assert meta["requested_months"] == 3
        assert meta["actual_months"] == 3
        assert meta["short"] is False
        assert not any("horizon=monthly" in r.getMessage() for r in caplog.records)


# ── trading-date attribution (R5: ET session vs UTC day) ──────────────────────


class RangeAwareBarRepository:
    """Returns only the canned bars whose epoch falls inside the queried range.

    Unlike FakeBarRepository (range-agnostic), this honours the front-month
    range's [start, end] epoch bounds, so it can catch a window mis-attributing a
    bar to the wrong trading date.
    """

    def __init__(self, bars: list[Bar]) -> None:
        self._bars = list(bars)
        self.calls: list[tuple[int, int]] = []

    async def load_front_month_range(
        self, root: str, start_epoch: int, end_epoch: int, *, sources
    ):
        self.calls.append((start_epoch, end_epoch))
        return [b for b in self._bars if start_epoch <= b.epoch <= end_epoch]


class TestTradingDateAttribution:
    async def test_prior_session_rth_bar_not_in_next_trading_date(self):
        # now = Tue 2026-06-16 20:00 UTC (EDT, a trading date).
        # Tue 06-16 session = [Mon 22:00 UTC, Tue 21:00 UTC) (open 18:00 ET prior day).
        # Mon 06-15 session = [Sun 22:00 UTC, Mon 21:00 UTC).
        now = datetime(2026, 6, 16, 20, 0, tzinfo=timezone.utc)
        # A single bar at Mon 2026-06-15 15:00 ET = Mon 19:00 UTC — Monday RTH
        # afternoon. It belongs to Monday's trading date, NOT Tuesday's. Under the
        # old fixed -6h..23:59:59 bracket Tue's window started Mon 18:00 UTC and
        # wrongly swept this bar into dhi:0616.
        mon_rth = datetime(2026, 6, 15, 19, 0, tzinfo=timezone.utc)
        bars = [_bar(int(mon_rth.timestamp()), 3500.0, 3490.0)]
        provider = HistoricalLevelProvider(
            RangeAwareBarRepository(bars),
            "GCM6",
            _gold_cfg(distance_clip_dollars=0.0, hilo_daily_days=2),
        )
        candidates, _ = await provider.compute(3495.0, now=now)
        daily = {
            tag: price
            for tag, price in candidates
            if parse_hilo_tag(tag)[0] in {"dhi", "dlo"}
        }
        # The Monday-RTH bar is attributed to Monday (0615), never Tuesday (0616).
        assert daily.get("dhi:0615") == 3500.0
        assert daily.get("dlo:0615") == 3490.0
        assert "dhi:0616" not in daily
        assert "dlo:0616" not in daily


# ── roll-aware volume-based front-month continuity ────────────────────────────

# Liquidity crossover (live-prod investigation): GCM6 dominant through ~2026-05-24
# (May-18 week 532k vs 47k); GCQ6 dominant from the week of 2026-05-25 (177k vs
# 446k). 2026-05-25 itself is Memorial Day (CME holiday). Trading dates up to Fri
# 2026-05-22 serve GCM6; Tue 2026-05-26 onward serve GCQ6.
_CROSSOVER = date(2026, 5, 25)


def _noon_et_epoch(d: date) -> int:
    """An epoch at 12:00 ET on ``d`` — safely inside that date's CME session."""
    return int(datetime.combine(d, time(12, 0), tzinfo=ET_TZ).timestamp())


class MultiContractBarRepository:
    """Volume-aware multi-contract fake mirroring ``load_front_month_range``.

    Holds ``(instrument, Bar)`` records and, for each per-date window query,
    filters to bars in [start, end] whose instrument starts with ``root``, groups
    by instrument, sums volume, and returns the MAX-volume instrument's bars
    (recording which instrument it served per call). This is exactly the contract
    of the real repository method, so a window spanning the roll resolves GCM6 for
    pre-crossover dates and GCQ6 after — purely from volume.
    """

    def __init__(self, records: list[tuple[str, Bar]]) -> None:
        self._records = list(records)
        self.calls: list[tuple[int, int]] = []
        # Winning instrument per call (None when the window had no bars), aligned
        # 1:1 with ``calls`` so callers can zip them.
        self.served: list[str | None] = []

    async def load_front_month_range(
        self, root: str, start_epoch: int, end_epoch: int, *, sources
    ):
        self.calls.append((start_epoch, end_epoch))
        in_window = [
            (sym, bar)
            for sym, bar in self._records
            if sym.startswith(root) and start_epoch <= bar.epoch <= end_epoch
        ]
        if not in_window:
            self.served.append(None)
            return []
        sums: dict[str, int] = {}
        for sym, bar in in_window:
            sums[sym] = sums.get(sym, 0) + bar.volume
        winner = max(sums, key=sums.get)
        self.served.append(winner)
        return sorted(
            (bar for sym, bar in in_window if sym == winner), key=lambda b: b.epoch
        )


def _session_anchor_epochs(d: date) -> list[int]:
    """One in-window epoch per session group (ASIA/LON/NY) plus noon ET on ``d``.

    Seeding a bar in every session-group window guarantees the multi-contract
    fake covers each (group, date) just like the range-agnostic single fake, so
    the session-tag attribution matches in the tags-unchanged test.
    """
    epochs = {_noon_et_epoch(d)}
    for group in ("ASIA", "LON", "NY"):
        start, _end = session_group_window_utc(group, d)
        epochs.add(int(start.timestamp()) + 60)
    return sorted(epochs)


def _crossover_records(dates: list[date]) -> list[tuple[str, Bar]]:
    """Seed two contracts per date with volumes that flip at the crossover.

    Pre-crossover dates: GCM6 dominant (high volume) in a LOW price band
    (3400-3420); GCQ6 present but thin with a WILD range (~9000) that must never
    leak. Post-crossover dates: GCQ6 dominant in a HIGH band (3500-3520); GCM6
    thin with a wild range. So the aggregated max(high)/min(low) reflects only the
    per-date dominant contract. Bars are seeded across every session group so
    session/daily/weekly/monthly horizons all see them.
    """
    records: list[tuple[str, Bar]] = []
    for d in dates:
        for epoch in _session_anchor_epochs(d):
            if d < _CROSSOVER:
                records.append(("GCM6", _bar(epoch, 3420.0, 3400.0, volume=500)))
                records.append(("GCQ6", _bar(epoch, 9100.0, 8900.0, volume=20)))
            else:
                records.append(("GCM6", _bar(epoch, 9100.0, 8900.0, volume=20)))
                records.append(("GCQ6", _bar(epoch, 3520.0, 3500.0, volume=500)))
    return records


class TestRollAwareContinuity:
    async def test_monthly_window_spanning_roll_picks_per_date_contract(self):
        # now = Fri 2026-05-29 -> the (single) monthly window is May 2026, which
        # spans the 2026-05-25 crossover: early-May dates serve GCM6, late-May GCQ6.
        now = datetime(2026, 5, 29, 20, 0, tzinfo=timezone.utc)
        may_dates = recent_trading_dates(40, now=now)
        may_dates = [d for d in may_dates if d.month == 5 and d.year == 2026]
        repo = MultiContractBarRepository(_crossover_records(may_dates))
        provider = HistoricalLevelProvider(
            repo, "GCQ6", _gold_cfg(distance_clip_dollars=0.0, hilo_monthly_months=1)
        )
        candidates, _ = await provider.compute(3460.0, now=now)
        by_tag = dict(candidates)
        # GCM6 pre-crossover hi=3420, GCQ6 post-crossover hi=3520 -> month hi=3520.
        # Lows: GCM6 3400 (pre) vs GCQ6 3500 (post) -> month lo=3400.
        assert by_tag["mhi:May"] == 3520.0
        assert by_tag["mlo:May"] == 3400.0
        # The thin non-dominant contract's wild ~9000 range never leaks.
        assert all(price < 4000.0 for price in by_tag.values())
        # Both contracts were served across the month (pre + post crossover).
        assert "GCM6" in repo.served
        assert "GCQ6" in repo.served

    async def test_monthly_served_instruments_match_date_side_of_crossover(self):
        now = datetime(2026, 5, 29, 20, 0, tzinfo=timezone.utc)
        may_dates = recent_trading_dates(40, now=now)
        may_dates = [d for d in may_dates if d.month == 5 and d.year == 2026]
        repo = MultiContractBarRepository(_crossover_records(may_dates))
        provider = HistoricalLevelProvider(
            repo, "GCQ6", _gold_cfg(distance_clip_dollars=0.0, hilo_monthly_months=1)
        )
        await provider.compute(3460.0, now=now)
        # For each in-month trading date, EVERY window containing its noon epoch
        # (session/daily/monthly per-date) must serve the correct side of the
        # crossover (GCM6 pre, GCQ6 post) — the resolution is purely by volume.
        for d in may_dates:
            epoch = _noon_et_epoch(d)
            expected = "GCM6" if d < _CROSSOVER else "GCQ6"
            served = {
                w
                for (start, end), w in zip(repo.calls, repo.served, strict=True)
                if w is not None and start <= epoch <= end
            }
            assert served == {expected}, f"{d}: {served} != {{{expected}}}"

    async def test_weekly_window_spanning_roll_aggregates_both_contracts(self):
        # now = Tue 2026-05-26 -> a weekly window covering Wed 05-20..Tue 05-26
        # spans the crossover: 05-20/21/22 serve GCM6, 05-26 serves GCQ6.
        now = datetime(2026, 5, 26, 20, 0, tzinfo=timezone.utc)
        span_dates = recent_trading_dates(10, now=now)
        repo = MultiContractBarRepository(_crossover_records(span_dates))
        provider = HistoricalLevelProvider(
            repo, "GCQ6", _gold_cfg(distance_clip_dollars=0.0, hilo_weekly_weeks=1)
        )
        candidates, _ = await provider.compute(3460.0, now=now)
        weekly = {
            tag: price
            for tag, price in candidates
            if parse_hilo_tag(tag)[0] in {"whi", "wlo"}
        }
        hi = max(price for tag, price in weekly.items() if tag.startswith("whi"))
        lo = min(price for tag, price in weekly.items() if tag.startswith("wlo"))
        # GCQ6 post-crossover hi=3520 dominates the week's hi; GCM6 pre lo=3400.
        assert hi == 3520.0
        assert lo == 3400.0
        assert "GCM6" in repo.served
        assert "GCQ6" in repo.served

    async def test_daily_and_session_pre_and_post_crossover_serve_each_contract(self):
        # Span Fri 2026-05-22 (GCM6) .. Wed 2026-05-27 (GCQ6) inclusive.
        now = datetime(2026, 5, 27, 20, 0, tzinfo=timezone.utc)
        span_dates = recent_trading_dates(6, now=now)
        repo = MultiContractBarRepository(_crossover_records(span_dates))
        provider = HistoricalLevelProvider(
            repo,
            "GCQ6",
            _gold_cfg(distance_clip_dollars=0.0, hilo_daily_days=6, hilo_session_days=6),
        )
        candidates, _ = await provider.compute(3460.0, now=now)
        daily = {
            tag: price
            for tag, price in candidates
            if parse_hilo_tag(tag)[0] in {"dhi", "dlo"}
        }
        # 2026-05-22 (pre) -> GCM6 band 3400-3420.
        assert daily["dhi:0522"] == 3420.0
        assert daily["dlo:0522"] == 3400.0
        # 2026-05-26 (post) -> GCQ6 band 3500-3520.
        assert daily["dhi:0526"] == 3520.0
        assert daily["dlo:0526"] == 3500.0
        # Per-date served instruments straddle the crossover.
        assert "GCM6" in repo.served and "GCQ6" in repo.served

    async def test_tags_unchanged_multi_vs_single_contract(self):
        # Tags are DATE-based and unchanged: only the PRICE source (which
        # contract's bars) changes, never the tag encoding. With FLAT prices
        # across all dates (so the contract pick is the only difference — GCM6
        # pre, GCQ6 post, decided purely by volume), a multi-contract repo and a
        # single-contract repo must emit the identical TAG SET.
        now = datetime(2026, 5, 29, 20, 0, tzinfo=timezone.utc)
        cfg = _gold_cfg(distance_clip_dollars=0.0)
        all_dates = recent_trading_dates(60, now=now)
        flat_records: list[tuple[str, Bar]] = []
        for d in all_dates:
            for epoch in _session_anchor_epochs(d):
                # Same flat 3400/3350 band for both contracts; volume alone (which
                # flips at the crossover) decides which contract is served.
                if d < _CROSSOVER:
                    flat_records.append(("GCM6", _bar(epoch, 3400.0, 3350.0, volume=500)))
                    flat_records.append(("GCQ6", _bar(epoch, 3400.0, 3350.0, volume=20)))
                else:
                    flat_records.append(("GCM6", _bar(epoch, 3400.0, 3350.0, volume=20)))
                    flat_records.append(("GCQ6", _bar(epoch, 3400.0, 3350.0, volume=500)))
        multi = HistoricalLevelProvider(
            MultiContractBarRepository(flat_records), "GCQ6", cfg
        )
        single = HistoricalLevelProvider(FakeBarRepository(), "GCM6", cfg)
        multi_cands, _ = await multi.compute(3460.0, now=now)
        single_cands, _ = await single.compute(3460.0, now=now)
        assert {t for t, _ in multi_cands} == {t for t, _ in single_cands}

    async def test_no_bars_date_contributes_no_candidate_and_flips_short(self):
        # Daily lookback 3, but only the most recent trading date returns bars;
        # the older dates' front-month loads come back empty -> short coverage.
        now = datetime(2026, 5, 29, 20, 0, tzinfo=timezone.utc)
        recent = recent_trading_dates(1, now=now)[0]

        class OneDayMulti(MultiContractBarRepository):
            async def load_front_month_range(self, root, start_epoch, end_epoch, *, sources):
                self.calls.append((start_epoch, end_epoch))
                epoch = _noon_et_epoch(recent)
                if start_epoch <= epoch <= end_epoch:
                    self.served.append("GCQ6")
                    return [_bar(epoch, 3520.0, 3500.0, volume=500)]
                return []

        repo = OneDayMulti([])
        provider = HistoricalLevelProvider(
            repo, "GCQ6", _gold_cfg(distance_clip_dollars=0.0, hilo_daily_days=3)
        )
        candidates, coverage = await provider.compute(3460.0, now=now)
        daily = [t for t, _ in candidates if parse_hilo_tag(t)[0] in {"dhi", "dlo"}]
        # Only the one covered date yields a candidate pair.
        assert len(daily) == 2
        assert coverage["daily"]["actual_days"] == 1
        assert coverage["daily"]["requested_days"] == 3
        assert coverage["daily"]["short"] is True


# ── best-effort error handling ────────────────────────────────────────────────


class TestErrorSwallowing:
    async def test_refresh_swallows_raising_repo(self):
        provider = HistoricalLevelProvider(
            RaisingBarRepository(), "GCM6", _gold_cfg(distance_clip_dollars=0.0)
        )
        result = await provider.refresh(3380.0)
        assert result == []
        assert provider.candidates() == []

    async def test_repoint_clears_cache(self):
        provider = HistoricalLevelProvider(
            FakeBarRepository(), "GCM6", _gold_cfg(distance_clip_dollars=0.0)
        )
        await provider.refresh(3380.0)
        assert provider.candidates()
        provider.repoint("GCQ6")
        assert provider.candidates() == []


if __name__ == "__main__":  # pragma: no cover
    pytest.main([__file__, "-q"])
