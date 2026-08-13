"""Options engine: orchestrates fetch → calculate → hedging pressure → store."""

from __future__ import annotations

import asyncio
import logging
import math
import time
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import TYPE_CHECKING, Callable

import numpy as np
from scipy.stats import norm

from ..core.event_bus import EventBus
from ..core.types import HedgingDirection, HedgingPressureUpdate, HedgingRegime, OptionsUpdate
from ..products.base import CboeIndexOptionsSpec, OptionsSpec
from ..products.gc import GC
from .config import OptionsEngineConfig
from .feeds.base import BaseOptionsFeed
from .gex import strike_gex
from .greeks import MIN_TIME_TO_EXPIRY_YEARS
from .types import OptionQuote, OptionsChainSnapshot

if TYPE_CHECKING:
    from ..monitoring.service import MonitoringService
    from .repository import OptionsRepository
    from .uoa.snapshot_adapter import UOASnapshotAdapter

logger = logging.getLogger(__name__)


class OptionsEngine:
    """Orchestrates the options analytics pipeline.

    Pipeline: fetch chains (via feed) → calculate GEX/walls/zero-gamma →
              compute hedging pressure → store → emit events

    The engine is schedule-agnostic — it processes data whenever the feed provides it.
    Scheduling logic is encapsulated in each feed implementation.
    """

    # Throttle constants
    PIPELINE_INTERVAL_SEC: int = 30 * 60  # 30 minutes

    # T20: a restart empties ``_latest_hedging_pressure`` and only a pipeline run
    # refills it, so a product that cannot poll outside RTH stays dark for the
    # whole overnight. ``hydrate_latest`` restores it from persistence within this
    # bound. 24 h matches ``seed_oi_baseline``'s cut and is NOT a new tolerance:
    # the system already serves a 6.67 h-old in-process value as HEALTHY, so this
    # only restores parity with in-process behaviour across the restart.
    HYDRATE_MAX_AGE: timedelta = timedelta(hours=24)

    # The keys ``classify_options`` reads (``mech_dimensions.py:858-871``). A row
    # missing any of them cannot produce an answer, so it is refused rather than
    # restored: restoring it would only move the failure class sideways, turning
    # "no input" into "unusable input" while the outage continues.
    HYDRATE_REQUIRED_KEYS: tuple[str, ...] = (
        "regime",
        "direction",
        "call_wall_strike",
        "put_wall_strike",
        "wall_gravity",
    )

    # Table columns that are storage bookkeeping rather than payload
    # (``core/models.py:219-237``). The read takes the whole row, so these are
    # dropped here; ``created_at`` in particular is a ``datetime`` and the
    # hedging payload is JSON-serialised on the way to the dashboard.
    HYDRATE_NON_PAYLOAD_COLUMNS: frozenset[str] = frozenset({"id", "symbol", "created_at"})

    # GEX weighting constants
    DTE_VOLUME_PREFERRED_MAX: int = 1  # DTE<=1 weights by volume (OI is structurally stale)
    OI_COVERAGE_FALLBACK_THRESHOLD: float = 0.20  # DTE>=2 valve: <20% OI coverage -> volume
    ZERO_GAMMA_GRID_LEVELS: int = 201  # zero-gamma profile sample count (inclusive endpoints)
    ZERO_GAMMA_GRID_RANGE: float = 0.05  # zero-gamma profile half-width as fraction of spot
    # WP7c: gflows builds its exposure profiles on a 300-level 0.5x-1.5x spot grid.
    # The CBOE analytics path adopts that resolution (range from
    # ``CboeIndexOptionsSpec.profile_range``); the GC/Rithmic path keeps the two
    # constants above, so GC's zero-gamma flip stays byte-identical (golden-safe).
    CBOE_PROFILE_GRID_LEVELS: int = 300

    def __init__(
        self,
        feed: BaseOptionsFeed | None = None,
        config: OptionsEngineConfig | None = None,
        event_bus: EventBus | None = None,
        repository: "OptionsRepository | None" = None,
        uoa_adapter: "UOASnapshotAdapter | None" = None,
        monitoring: "MonitoringService | None" = None,
        greeks_sink: "Callable[[dict[str, float]], None] | None" = None,
        oi_sink: "Callable[[dict[str, int]], None] | None" = None,
        options_spec: OptionsSpec | None = None,
        risk_free_curve_provider: "Callable[[], dict[str, float]] | None" = None,
        contract_multiplier: int = GC.contract_multiplier,
    ) -> None:
        self.feed = feed
        self.config = config or OptionsEngineConfig()
        # Per-product options/GEX contract multiplier (GC 100, ES 50, NQ 20). The
        # GEX/hedging analytics scale by this; sourced from the active ProductSpec
        # in main.py so ES/NQ are no longer 2x/5x overstated. Default = GC → the
        # pre-refactor byte-identical value for any caller that omits it.
        self._contract_multiplier = contract_multiplier
        self.event_bus = event_bus
        self.repository = repository
        self.uoa_adapter = uoa_adapter
        # WP7c dealer-flow enrichment gate: additive greek-exposure outputs
        # (zero_delta / net_vanna / net_charm) are computed ONLY when the active
        # product's options arm is the CBOE index-options spec (ES/NQ). GC uses
        # the Rithmic arm (or None) so the dealer-flow path never fires and GC
        # output is byte-identical. The curve provider is injectable for tests so
        # the pipeline never hits the network in a unit test.
        self._options_spec = options_spec
        self._risk_free_curve_provider = risk_free_curve_provider
        # Loop-side pipeline-duration WARNING sink (2026-06-09 slow-consumer
        # incident). Set after construction in main.py because the monitoring
        # service is built later; left None in tests/degraded paths.
        self.monitoring: MonitoringService | None = monitoring
        # Optional per-symbol delta sink (UOADetector.update_greeks). Set in
        # __init__ or post-construction (mirrors self.monitoring). Fed the FULL
        # "all" chain's computed deltas after each full pipeline run.
        self._greeks_sink: Callable[[dict[str, float]], None] | None = greeks_sink
        # Optional per-symbol open-interest sink (UOADetector.update_open_interest).
        # Fed the FULL "all" chain's OI after each pipeline run so the detector's
        # volume/OI dimension has a live denominator.
        self._oi_sink: Callable[[dict[str, int]], None] | None = oi_sink

        # Latest state
        self._latest_snapshot: dict | None = None
        self._latest_hedging_pressure: dict | None = None
        self._latest_chain: OptionsChainSnapshot | None = None
        # Enriched per-symbol delta map of the most recent _calculate_from_chain
        # call. Overwritten by every call (incl. bucket subsets) — read it
        # immediately after the TOP-LEVEL call, before _compute_buckets runs.
        self._last_calc_deltas: dict[str, float] = {}
        # Enriched quotes (delta/gamma/iv populated) of the most recent
        # _calculate_from_chain call. Read it alongside _last_calc_deltas right
        # after the TOP-LEVEL call so the persist path writes the full "all"
        # chain's per-strike Greeks, not a bucket subset.
        self._last_calc_quotes: list[OptionQuote] = []
        self._seeded_oi_by_symbol: dict[str, int] = {}

        # Throttle state
        self._last_pipeline_run: datetime | None = None

    @staticmethod
    def _seeded_oi_symbol_key(
        expiration: datetime,
        *,
        is_call: bool,
        strike: float,
    ) -> str:
        """Collision-free per-strike OI key: ``{expiry_date}|{C/P}|{strike}``.

        The old compact-symbol key (``OG`` + month + year) collapsed weekly and
        monthly strikes that share a month/year onto the same key. Writer and
        reader share this helper, so there is no back-compat constraint.
        """
        return f"{expiration.date().isoformat()}|{'C' if is_call else 'P'}|{strike:g}"

    async def run(self) -> None:
        """Execute the full options pipeline once.

        Fetches chain from feed, calculates metrics, and emits events.
        For polling feeds (CBOE), call this on schedule.
        For streaming feeds (Rithmic), call this from the stream consumer.
        """
        if not self.feed:
            logger.debug("Options pipeline skipped: no feed configured")
            return

        try:
            chain = await self.feed.fetch_chain(self.config.symbol)
            if not chain or not chain.quotes:
                logger.warning("No options chain data fetched")
                return

            # Spot provenance guard: never price GEX off a stale/fallback spot.
            # Skip the whole cycle (no pipeline, no persist, no broadcast) when
            # the feed could not stamp a live spot.
            spot_source = getattr(chain, "spot_source", "live")
            if spot_source != "live":
                logger.warning(
                    "Options pipeline skipped (degraded): spot_source=%s", spot_source
                )
                self._set_spot_degraded(
                    f"Options spot {spot_source} — pipeline skipped"
                )
                return
            self._set_spot_degraded(None)

            self._latest_chain = chain
            # One reference instant for the whole calc so the DTE gate is consistent
            # between the top-level snapshot and the per-bucket subsets.
            now = datetime.now(timezone.utc)
            # Real OI-shift score from the EOD oi_daily baselines (once per run).
            # Loaded loop-side (async repo read) and handed to the worker, which
            # must never touch the repository. Ordering vs the GEX calc is free:
            # it keys off chain.spot_price only, which is set before either.
            oi_shift = await self._load_oi_shift(chain.spot_price)
            # Compute on a worker thread — SAME reason run_stream does (2026-06-09
            # incident, see _run_pipeline_blocking). This POLLING path did not have
            # the offload until 2026-07-27 (6fc42e9): on the CBOE path
            # _calculate_from_chain carries the full-chain greeks AND
            # _compute_dealer_flow's 300-point profile grid, measured at 2.5-4.8 min
            # per run on ES — far past the NATS write deadline, so the server cut
            # the feed every ~20 min, and each reconnect wiped SVI's warmup
            # (main.py reset_market_runtime_state). GC never hit it:
            # _compute_dealer_flow is CBOE-only and GC streams.
            #
            # The offload is necessary and not sufficient. Measured 2026-08-13, a
            # poll still degrades the loop about 30x while it runs (an unrelated
            # scheduled job fired 1.19s late against a normal 0.04s) because the
            # worker's dominant cost held the GIL. That is what #68's vectorisation
            # addresses; this comment is not the place to claim it is closed.
            (
                snapshot,
                hedging,
                total_ms,
                breakdown,
                delta_map,
                snapshot_data,
                persist_quotes,
            ) = await asyncio.to_thread(self._run_pipeline_blocking, chain, now, oi_shift)

            self._latest_snapshot = snapshot
            self._latest_hedging_pressure = hedging

            # Loop-side, for the reason run_stream states: _safe_alert schedules on
            # the running loop the worker thread does not have. Until #68 this path
            # dropped both values, so the ONE product slow enough to need
            # options.pipeline_duration_ms was the only one never emitting it.
            if self.monitoring:
                self.monitoring.report_pipeline_duration_ms(total_ms, breakdown=breakdown)

            if self.repository:
                try:
                    # snapshot_data is built in the worker; it hardcodes a "live"
                    # spot_source, which is exact here — the guard above returns
                    # early on anything else.
                    await self.repository.insert_snapshot_with_strikes(
                        snapshot_data=snapshot_data,
                        quotes=persist_quotes,
                        spot_price=chain.spot_price,
                        multiplier=self._contract_multiplier,
                    )
                except Exception:
                    logger.exception("Failed to store options snapshot to booksmart_data")

            if self.event_bus:
                await self.event_bus.publish(
                    OptionsUpdate(
                        symbol=self.config.symbol,
                        timestamp=datetime.now(timezone.utc),
                    )
                )
                await self.event_bus.publish(
                    HedgingPressureUpdate(
                        symbol=self.config.symbol,
                        timestamp=datetime.now(timezone.utc),
                        score=hedging.get("score", 0.0),
                        direction=HedgingDirection(hedging.get("direction", "NEUTRAL")),
                        regime=HedgingRegime(hedging.get("regime", "MEAN_REVERSION")),
                        regime_intensity=hedging.get("regime_intensity", 0.0),
                        call_wall_strike=hedging.get("call_wall_strike", 0.0),
                        put_wall_strike=hedging.get("put_wall_strike", 0.0),
                        narrative=hedging.get("narrative", ""),
                        gex_regime_score=hedging.get("gex_regime_score", 0.0),
                        wall_gravity=hedging.get("wall_gravity", 0.0),
                        zero_gamma_score=hedging.get("zero_gamma_score", 0.0),
                        pc_trend_score=hedging.get("pc_trend_score", 0.0),
                        oi_shift_score=hedging.get("oi_shift_score", 0.0),
                    )
                )

            logger.info(
                "Options pipeline complete: GEX=%.2f, HP=%.3f (%s)",
                snapshot.get("total_gex", 0),
                hedging.get("score", 0),
                hedging.get("direction", "N/A"),
            )

            # Push the full-chain computed deltas + open interest to the UOA
            # detector. Guarded so a sink failure never breaks the pipeline.
            if self._greeks_sink is not None:
                try:
                    self._greeks_sink(delta_map)
                except Exception:
                    logger.exception("greeks_sink failed")
            self._push_oi(persist_quotes)

            # UOA snapshot hook: the trade-fed detector is streaming-only, so a
            # snapshot provider derives volume-spike-only UOA here. Shares the
            # ADVFetcher instance. No provider wires an adapter today (the OIC
            # path that did was removed), so this stays None outside tests.
            if self.uoa_adapter and self.event_bus:
                try:
                    for event in self.uoa_adapter.process_snapshot(chain):
                        await self.event_bus.publish(event)
                except Exception:
                    logger.exception("UOA snapshot processing failed")

        except Exception:
            logger.exception("Options pipeline failed")

    def _enriched_chain(self, chain, quotes):
        """Wrap already-enriched quotes in a chain for reuse by ``_compute_buckets``."""
        return OptionsChainSnapshot(
            underlying=chain.underlying,
            spot_price=chain.spot_price,
            quotes=quotes,
            timestamp=chain.timestamp,
            provider=chain.provider,
        )

    def _set_spot_degraded(self, reason: str | None) -> None:
        """Propagate/clear a spot-provenance degraded status via the feed.

        The feed folds ``reason`` into its status so a subscribed+quoting feed
        stops reporting healthy while the pipeline skips cycles on stale/fallback
        spot. No-op for feeds that do not expose the setter.
        """
        setter = getattr(self.feed, "set_spot_degraded", None)
        if setter is not None:
            setter(reason)

    def _push_oi(self, quotes) -> None:
        """Push the FULL 'all' chain's per-symbol open interest to the OI sink."""
        if self._oi_sink is None:
            return
        try:
            self._oi_sink({q.symbol: q.open_interest for q in quotes})
        except Exception:
            logger.exception("oi_sink failed")

    def _build_snapshot_data(
        self, provider: str, snapshot: dict, buckets: dict, fetched_at: datetime, spot_source: str
    ) -> dict:
        """Assemble the persisted snapshot row from the computed snapshot dict.

        Carries the disambiguated GEX-contract columns (P9.13): ``total_gex_weighted``
        (the mixed weighted net), the pure ``total_gex_oi``, ``gross_gex``,
        ``gex_basis``, ``oi_coverage``, ``spot_source``, and the strike-aggregated
        ``top_5_gex``.
        """
        return {
            "symbol": self.config.symbol,
            "provider": provider,
            "fetched_at": fetched_at,
            "total_gex": snapshot.get("total_gex", 0.0),
            "total_gex_weighted": snapshot.get("total_gex", 0.0),
            "total_gex_oi": snapshot.get("total_gex_oi", 0.0),
            "gross_gex": snapshot.get("gross_gex", 0.0),
            "gex_basis": snapshot.get("gex_basis"),
            "oi_coverage": snapshot.get("oi_coverage"),
            "spot_source": spot_source,
            "zero_gamma": snapshot.get("zero_gamma"),
            "call_wall_strike": snapshot.get("call_wall_strike"),
            "call_wall_gex": snapshot.get("call_wall_gex"),
            "put_wall_strike": snapshot.get("put_wall_strike"),
            "put_wall_gex": snapshot.get("put_wall_gex"),
            "pc_ratio": snapshot.get("pc_ratio"),
            "top_5_gex": snapshot.get("top_5_gex"),
            "bucket_metrics": buckets,
        }

    async def _load_oi_shift(self, spot: float):
        """Load the two most recent near-spot oi_daily baselines for OI-shift.

        Returns ``(today_map, prev_map)`` of ``{symbol: (option_type, oi)}`` near
        spot, or None when the repository is absent or fewer than two EOD
        observations exist. Fail-open — never breaks the pipeline.
        """
        if self.repository is None:
            return None
        try:
            return await self.repository.get_oi_shift_inputs(spot)
        except Exception:
            logger.exception("options.oi_shift_load_failed")
            return None

    def _calculate_from_chain(
        self,
        chain: OptionsChainSnapshot,
        now: datetime | None = None,
        *,
        pre_enriched: bool = False,
        compute_zero_gamma: bool = True,
    ) -> dict:
        """Calculate GEX, walls, zero-gamma, P/C ratio from OptionsChainSnapshot.

        ``pre_enriched`` skips the greeks enrichment when the caller already
        enriched the quotes (the bucket subsets reuse the top-level run's single
        enrichment pass). ``compute_zero_gamma`` gates the expensive zero-gamma
        profile so it runs only for the views that consume it.
        """
        from .greeks import GreeksCalculator

        quotes = chain.quotes
        spot = chain.spot_price
        # Reference instant for the DTE gate only; the snapshot "timestamp" field
        # below stays a fresh wall-clock value as before.
        ref_now = now or datetime.now(timezone.utc)
        # Contract multiplier sourced from the active product spec (GC 100, ES 50,
        # NQ 20); the GEX/hedging analytics stay source-agnostic through this value.
        multiplier = self._contract_multiplier

        # Spot guard: a non-positive spot makes every GEX/Greek meaningless and would
        # produce divide-by-zero / garbage downstream. Return a minimal safe dict.
        if spot <= 0:
            logger.warning("Options chain has non-positive spot (%s); skipping GEX calc", spot)
            self._last_calc_deltas = {}
            self._last_calc_quotes = []
            return {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "symbol": self.config.symbol,
                "spot_price": spot,
                "total_gex": 0.0,
                "gross_gex": 0.0,
                "call_wall_strike": 0.0,
                "call_wall_gex": 0.0,
                "put_wall_strike": 0.0,
                "put_wall_gex": 0.0,
                "zero_gamma": None,
                "pc_ratio": 1.0,
                "total_call_volume": 0,
                "total_put_volume": 0,
                "total_gex_oi": 0.0,
                "oi_coverage": 0.0,
                "gex_basis": "oi",  # nominal — no quotes to weight
                "gex_ladder": {"basis": "oi", "above": [], "below": []},
                "top_5_gex": [],
                "provider": chain.provider,
            }

        # If feed doesn't provide greeks, compute them (skipped when the caller
        # already enriched the quotes — single greeks pass per pipeline run).
        if not pre_enriched and not self.feed.provides_greeks():
            calculator = GreeksCalculator(spot_price=spot)
            quotes = [calculator.enrich_quote(q) for q in quotes]

        # Stash the enriched per-symbol delta map of the quotes just processed so
        # run()/run_stream() can push the FULL "all" chain's deltas to the UOA
        # detector. Overwritten by every call (incl. bucket subsets); callers must
        # read it before _compute_buckets runs.
        self._last_calc_deltas = {
            q.symbol: q.delta for q in quotes if q.delta is not None
        }
        # Stash the enriched quotes (Greeks now populated) so the persist path
        # writes per-strike delta/gamma/iv and nonzero gex_oi/gex_vol. Same
        # capture-before-_compute_buckets contract as _last_calc_deltas.
        self._last_calc_quotes = list(quotes)

        total_call_gex = 0.0
        total_put_gex = 0.0
        total_call_volume = 0
        total_put_volume = 0
        call_wall_strike = 0.0
        call_wall_gex = 0.0
        put_wall_strike = 0.0
        put_wall_gex = 0.0
        # Per-strike aggregation across expirations: GC lists overlapping weekly +
        # monthly strikes, so the wall is the strike whose GEX SUMS largest, not the
        # single largest per-quote GEX.
        call_gex_by_strike: dict[float, float] = {}
        put_gex_by_strike: dict[float, float] = {}
        # OI-weighted coverage of the GEX surface (lets the AI discount GEX/walls
        # computed mostly from intraday volume).
        all_weight_total = 0.0
        oi_weight_total = 0.0
        # OI-only signed net GEX per strike for the ladder; falls back to the mixed
        # per-strike net (call+put side dicts) when no OI is present anywhere.
        net_gex_by_strike_oi: dict[float, float] = {}

        # ── Pass 1: classify quotes, accumulate availability (oi_coverage's basis)
        # and the DTE>=2 structural surface that the safety valve measures. ──
        records: list[tuple] = []
        # DTE>=2 structural-only accumulators for the safety valve. The valve measures
        # and rescues ONLY the structural surface; the 0/1DTE volume preference below
        # is by design and is NEVER altered by it.
        structural_avail_total = 0.0
        structural_oi_avail = 0.0
        for q in quotes:
            gamma = q.gamma or 0.0
            seeded_symbol = self._seeded_oi_symbol_key(
                q.expiration,
                is_call=q.is_call,
                strike=q.strike,
            )
            oi = (
                q.open_interest
                if q.open_interest > 0
                else self._seeded_oi_by_symbol.get(seeded_symbol, 0)
            )
            volume = q.volume
            dte = self._bucket_dte(q.expiration, ref_now)
            # Second line of defense against expiry hygiene gaps: an already-
            # expired quote (calendar DTE < 0) contributes no live gamma exposure.
            if dte < 0:
                continue
            # Availability weight: OI when present else session volume. This is the
            # UNCHANGED basis for oi_coverage — decoupled from the GEX weight chosen
            # in pass 2, so OI-strict zeros never inflate coverage.
            avail_weight = oi if oi > 0 else volume

            all_weight_total += avail_weight
            if oi > 0:
                oi_weight_total += avail_weight

            if dte >= 2:
                structural_avail_total += avail_weight
                if oi > 0:
                    structural_oi_avail += avail_weight

            records.append((q, gamma, dte, oi, volume))

        # Safety valve (DTE>=2 structural subset only): if OI covers <20% of the
        # structural surface, fall back to volume there. A chain with no DTE>=2 quotes
        # leaves the valve vacuous -> nominal "oi". The 0/1DTE rule is never affected.
        fallback = structural_avail_total > 0 and (
            structural_oi_avail / structural_avail_total
        ) < self.OI_COVERAGE_FALLBACK_THRESHOLD
        gex_basis = "volume_fallback" if fallback else "oi"

        # ── Pass 2: accumulate GEX/walls/ladder using the per-DTE weight rule. ──
        weighted_records: list[tuple] = []
        for q, gamma, dte, oi, volume in records:
            strike = q.strike
            # Weight rule: DTE<=1 prefers volume (OI is structurally stale for the
            # front expiry); DTE>=2 is OI-strict and only borrows volume when the
            # structural valve fired.
            if dte <= self.DTE_VOLUME_PREFERRED_MAX:
                weight = volume if volume > 0 else oi
            else:
                weight = oi if oi > 0 else (volume if fallback else 0)

            if q.is_call:
                gex = strike_gex(gamma, weight, spot, multiplier=multiplier, is_call=True)
                total_call_gex += gex
                total_call_volume += q.volume
                call_gex_by_strike[strike] = call_gex_by_strike.get(strike, 0.0) + gex
            else:
                gex = strike_gex(gamma, weight, spot, multiplier=multiplier, is_call=False)
                total_put_gex += abs(gex)
                total_put_volume += q.volume
                put_gex_by_strike[strike] = put_gex_by_strike.get(strike, 0.0) + gex

            if oi > 0:
                # OI-only signed net per strike for the ladder. gex_ladder["basis"]
                # ("oi"/"mixed") is a DIFFERENT flag from gex_basis
                # ("oi"/"volume_fallback") — the ladder surface is weight-rule-independent.
                oi_gex = strike_gex(gamma, oi, spot, multiplier=multiplier, is_call=q.is_call)
                net_gex_by_strike_oi[strike] = net_gex_by_strike_oi.get(strike, 0.0) + oi_gex

            weighted_records.append((q, weight))

        # Walls: strike with the largest aggregated GEX (calls) / |GEX| (puts).
        for strike, agg in call_gex_by_strike.items():
            if agg > call_wall_gex:
                call_wall_gex = agg
                call_wall_strike = strike
        for strike, agg in put_gex_by_strike.items():
            if abs(agg) > put_wall_gex:
                put_wall_gex = abs(agg)
                put_wall_strike = strike

        oi_coverage = oi_weight_total / all_weight_total if all_weight_total > 0 else 0.0
        gex_ladder = self._build_gex_ladder(
            spot, net_gex_by_strike_oi, call_gex_by_strike, put_gex_by_strike
        )

        total_gex = total_call_gex - total_put_gex
        gross_gex = total_call_gex + total_put_gex
        # Pure OI-only net GEX (unmixed with the volume-weighted front expiry) —
        # the honest OI-basis surface, distinct from the mixed weighted net above.
        total_gex_oi = sum(net_gex_by_strike_oi.values())
        # Strike-aggregated top-5 GEX (matches the wall surface): net per strike
        # over the mixed weighted call/put dicts, ranked by magnitude.
        top_5_gex = self._top_5_gex_by_strike(call_gex_by_strike, put_gex_by_strike)
        # When call volume is zero, P/C is undefined; use 1.0 (neutral) rather than a
        # directional value.
        pc_ratio = total_put_volume / total_call_volume if total_call_volume > 0 else 1.0

        # Zero gamma: re-evaluate the weighted book's net GEX across hypothetical spot
        # levels and return the crossing nearest spot. None when the book is one-sided
        # in the grid (incomplete coverage should not imply a valid level). Gated so it
        # runs only for the views that consume it (all + 0dte).
        zero_gamma = (
            self._zero_gamma_profile(weighted_records, spot, multiplier)
            if compute_zero_gamma
            else None
        )

        result = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "symbol": self.config.symbol,
            "spot_price": spot,
            "total_gex": total_gex,
            "gross_gex": gross_gex,
            "total_gex_oi": total_gex_oi,
            "call_wall_strike": call_wall_strike,
            "call_wall_gex": call_wall_gex,
            "put_wall_strike": put_wall_strike,
            "put_wall_gex": put_wall_gex,
            "zero_gamma": zero_gamma,
            "pc_ratio": pc_ratio,
            "total_call_volume": total_call_volume,
            "total_put_volume": total_put_volume,
            "oi_coverage": oi_coverage,
            "gex_basis": gex_basis,
            "gex_ladder": gex_ladder,
            "top_5_gex": top_5_gex,
            "provider": chain.provider,
        }

        # WP7c dealer-flow enrichment (CBOE analytics path only, §5.7). Additive:
        # keys are inserted ONLY when enabled AND the profile is being computed (the
        # same {all, 0dte} views that carry zero_gamma), so the GC/Rithmic snapshot
        # dict is byte-identical (no keys added). None-on-no-crossing for zero_delta
        # mirrors zero_gamma's sentinel.
        if self._dealer_flow_enabled and compute_zero_gamma:
            dealer_flow = self._compute_dealer_flow(weighted_records, spot, ref_now)
            if dealer_flow is not None:
                result["zero_delta"] = dealer_flow["zero_delta"]
                result["net_vanna"] = dealer_flow["net_vanna"]
                result["net_charm"] = dealer_flow["net_charm"]

        return result

    @staticmethod
    def _top_5_gex_by_strike(
        call_gex_by_strike: dict[float, float],
        put_gex_by_strike: dict[float, float],
    ) -> list[dict]:
        """Top-5 strikes by |net GEX| over the mixed weighted per-strike surface.

        Strike-aggregated (matches the walls), not the old per-quote ranking, so
        overlapping weekly + monthly strikes sum before ranking.
        """
        net_by_strike: dict[float, float] = dict(call_gex_by_strike)
        for strike, agg in put_gex_by_strike.items():
            net_by_strike[strike] = net_by_strike.get(strike, 0.0) + agg
        top = sorted(net_by_strike, key=lambda s: abs(net_by_strike[s]), reverse=True)[:5]
        return [{"strike": s, "gex": net_by_strike[s]} for s in top]

    @property
    def _dealer_flow_enabled(self) -> bool:
        """True when the active options arm is the CBOE index spec (ES/NQ, §5.7)."""
        return isinstance(self._options_spec, CboeIndexOptionsSpec)

    def _profile_grid(self) -> tuple[int, float]:
        """(level count, half-width fraction) for the spot-level flip profiles.

        CBOE analytics path -> gflows' 300-level 0.5x-1.5x grid (range from the
        spec's ``profile_range``); GC/Rithmic path -> the byte-identical 201-level
        ±5% grid. Both the zero-gamma and the WP7c zero-delta profiles share it.
        """
        if isinstance(self._options_spec, CboeIndexOptionsSpec):
            return self.CBOE_PROFILE_GRID_LEVELS, self._options_spec.profile_range
        return self.ZERO_GAMMA_GRID_LEVELS, self.ZERO_GAMMA_GRID_RANGE

    def _zero_gamma_profile(
        self, weighted_records: list[tuple], spot: float, multiplier: int
    ) -> float | None:
        """Zero-gamma flip via the gflows profile method.

        Re-evaluates the book's aggregate net GEX at hypothetical spot levels (each
        contract's gamma recomputed at the level), then returns the price where the
        aggregate dealer gamma flips sign — the crossing NEAREST current spot. Returns
        None when the book is one-sided across the whole grid (no crossing).

        Perf: the grid is levels x contribs, and on the CBOE arm that is 300 LEVELS
        over ~4,900 contributing strikes, not the "~300 quotes x 201 levels" this
        note used to claim. Per-element it was 1.47M scalar ``scipy.stats.norm.pdf``
        calls at ~100us each, measured at 156s of a 447s ES poll by the pipeline's
        own ``options.pipeline_timing`` log, holding the GIL throughout and starving
        the NATS reader. It is now a single broadcast over the whole grid, the same
        shape ``dealer_flow.calc_dp_cdf_pdf`` uses: measured at 175.6ms for 300 x
        4,908. The cost guard is ``test_cboe_scale_profile_is_not_quadratic_python``;
        the arithmetic is held to the old scalar form by
        ``test_profile_matches_scalar_reference``.

        The broadcast allocates where the scalar loop did not: about 81 MiB of
        transient (levels x contribs) float64 at that same ES scale, freed on
        return. That is the deliberate trade and it is small against a container,
        but it is the reason not to widen the grid casually, since the arrays scale
        with the product of both dimensions.
        """
        from .greeks import GreeksCalculator

        # One spot-independent helper instance for the time-to-expiry calc (the
        # _time_to_expiry method does not use spot_price).
        calc = GreeksCalculator(spot_price=spot)
        contribs: list[tuple] = []
        for q, weight in weighted_records:
            if q.iv is None or q.iv <= 0 or weight <= 0:
                continue
            t = max(calc._time_to_expiry(q.expiration, q.timestamp), MIN_TIME_TO_EXPIRY_YEARS)
            if t <= 0:
                continue
            contribs.append((q.strike, t, q.iv, weight, q.is_call))

        if not contribs:
            return None

        n, grid_range = self._profile_grid()
        lo = spot * (1.0 - grid_range)
        hi = spot * (1.0 + grid_range)
        step = (hi - lo) / (n - 1)
        levels = [lo + step * i for i in range(n)]

        # b76_gamma -> strike_gex transcribed term for term onto the (n, m) grid, so
        # the per-element value is unchanged rather than merely close: Black-76 gamma
        # has no rate term and dividend_yield is 0, which makes its discount factor
        # exactly 1.0, and strike_gex is gamma * weight * multiplier * level**2 * 0.01
        # with the put sign applied last. norm.pdf is CALLED, not reimplemented, so d1
        # maps to the identical density. The one thing that does change is summation
        # order (numpy sums pairwise, Python summed left to right), which moves each
        # level's total in the last bits and the interpolated crossing with it.
        m = len(contribs)
        strikes = np.fromiter((c[0] for c in contribs), dtype=float, count=m)
        times = np.fromiter((c[1] for c in contribs), dtype=float, count=m)
        ivs = np.fromiter((c[2] for c in contribs), dtype=float, count=m)
        weights = np.fromiter((c[3] for c in contribs), dtype=float, count=m)
        signs = np.fromiter((1.0 if c[4] else -1.0 for c in contribs), dtype=float, count=m)

        level_col = np.asarray(levels, dtype=float).reshape(-1, 1)
        sqrt_t = np.sqrt(times)
        d1 = (np.log(level_col / strikes) + 0.5 * ivs * ivs * times) / (ivs * sqrt_t)
        gamma = norm.pdf(d1) / (level_col * ivs * sqrt_t)
        profile = (
            (gamma * weights * multiplier * level_col**2 * 0.01 * signs).sum(axis=1).tolist()
        )

        crossings: list[float] = []
        for i in range(1, n):
            prev, cur = profile[i - 1], profile[i]
            if prev == 0.0:
                crossings.append(levels[i - 1])
            elif prev * cur < 0:
                crossings.append(
                    levels[i - 1] + step * abs(prev) / (abs(prev) + abs(cur))
                )
        if profile[-1] == 0.0:
            crossings.append(levels[-1])

        if not crossings:
            return None
        return min(crossings, key=lambda x: abs(x - spot))

    def _risk_free_curve(self) -> dict[str, float]:
        """Tenor-matched treasury curve (injectable; defaults to the cached fetch)."""
        if self._risk_free_curve_provider is not None:
            return self._risk_free_curve_provider()
        from .dealer_flow import fetch_treasury_yield_curve

        return fetch_treasury_yield_curve()

    def _compute_dealer_flow(
        self, weighted_records: list[tuple], spot: float, now: datetime
    ) -> "dict | None":
        """WP7c gflows dealer-flow: zero_delta / net_vanna / net_charm for one view.

        Reuses the engine's post-valve GEX weight per quote (``weighted_records``)
        and the vendor IV so the exposure profile matches the GEX surface's weight
        rule. Each leg gets a tenor-matched risk-free rate from the (cached) curve;
        the flip grid is ``_profile_grid`` (0.5x-1.5x / 300 on the CBOE path).
        CBOE-path only — never reached for GC (guarded by ``_dealer_flow_enabled``).
        """
        from .dealer_flow import compute_dealer_flow, get_tenor_matched_rate
        from .greeks import GreeksCalculator

        calc = GreeksCalculator(spot_price=spot)
        curve = self._risk_free_curve()
        legs: list[dict] = []
        for q, weight in weighted_records:
            if q.iv is None or q.iv <= 0 or weight <= 0:
                continue
            t = max(calc._time_to_expiry(q.expiration, q.timestamp), MIN_TIME_TO_EXPIRY_YEARS)
            if t <= 0:
                continue
            days = max((q.expiration.date() - now.date()).days, 0)
            legs.append(
                {
                    "strike": q.strike,
                    "iv": q.iv,
                    "T": t,
                    "weight": float(weight),
                    "is_call": q.is_call,
                    "r": get_tenor_matched_rate(days, curve),
                }
            )
        if not legs:
            return None

        n, grid_range = self._profile_grid()
        return compute_dealer_flow(
            legs,
            spot,
            from_strike=spot * (1.0 - grid_range),
            to_strike=spot * (1.0 + grid_range),
            n_levels=n,
        )

    @staticmethod
    def _build_gex_ladder(
        spot: float,
        net_gex_by_strike_oi: dict[float, float],
        call_gex_by_strike: dict[float, float],
        put_gex_by_strike: dict[float, float],
    ) -> dict:
        """Build the GEX ladder: 5 highest-|net GEX| strikes above and below spot.

        Prefers the OI-only signed net surface; if that is empty (volume-only
        chain) falls back to the mixed-weight per-strike net derived from the
        call/put side dicts. Each side is ranked by |net_gex|, truncated to 5,
        and returned strike-descending for display.
        """
        if net_gex_by_strike_oi:
            basis = "oi"
            net_by_strike = net_gex_by_strike_oi
        else:
            basis = "mixed"
            net_by_strike = dict(call_gex_by_strike)
            for strike, agg in put_gex_by_strike.items():
                net_by_strike[strike] = net_by_strike.get(strike, 0.0) + agg

        def _top(strikes: list[float]) -> list[dict]:
            top5 = sorted(strikes, key=lambda s: abs(net_by_strike[s]), reverse=True)[:5]
            top5.sort(reverse=True)
            return [{"strike": s, "net_gex": net_by_strike[s]} for s in top5]

        above = _top([s for s in net_by_strike if s > spot])
        below = _top([s for s in net_by_strike if s <= spot])
        return {"basis": basis, "spot": spot, "above": above, "below": below}

    def _compute_hedging_pressure(self, snapshot: dict, oi_shift=None) -> dict:
        """Compute composite hedging-pressure direction from options data.

        Direction = directional tilt only:
        - regime-conditioned wall gravity (35%)
        - zero-gamma flip distance (25%)
        - symmetric P/C trend (25%)
        - near-spot OI-shift d/d (15%)

        ``oi_shift`` is the ``(today_map, prev_map)`` pair of near-spot EOD OI
        loaded once per pipeline run; None (buckets, standalone calls) yields a
        zero OI-shift term. The GEX sign is NOT part of direction; it lives in
        ``regime`` / ``regime_intensity`` / ``gex_regime_score`` (emitted but
        unweighted) as an amplify/dampen diagnostic. Range: [-1, +1].
        """
        spot = snapshot.get("spot_price", 0)
        total_gex = snapshot.get("total_gex", 0)
        gross_gex = snapshot.get("gross_gex", 0.0)
        call_wall = snapshot.get("call_wall_strike", 0)
        put_wall = snapshot.get("put_wall_strike", 0)
        zero_gamma = snapshot.get("zero_gamma", 0)
        pc_ratio = snapshot.get("pc_ratio", 1.0)
        oi_coverage = snapshot.get("oi_coverage", 0.0)
        gex_basis = snapshot.get("gex_basis", "oi")

        # Regime diagnostic (sign × intensity). Positive net GEX = dealers long
        # gamma = MEAN_REVERSION; negative = short gamma = MOMENTUM. Emitted but
        # UNWEIGHTED in the composite — it amplifies/dampens, never directs.
        regime_intensity = min(max(abs(total_gex) / gross_gex, 0.0), 1.0) if gross_gex > 0 else 0.0
        gex_sign = 1.0 if total_gex > 0 else (-1.0 if total_gex < 0 else 0.0)
        gex_regime_score = gex_sign * regime_intensity
        # A flat / balanced book (net GEX >= 0) is pinned, not trending; only a
        # genuinely negative net GEX is MOMENTUM. (Exactly-zero is MEAN_REVERSION.)
        if total_gex >= 0:
            regime = "MEAN_REVERSION"
        else:
            regime = "MOMENTUM"

        # 1. Regime-conditioned wall gravity.
        # MEAN_REVERSION (long gamma): walls are magnets — in-band tilt toward the
        # nearer wall via (call_dist-put_dist)/total_dist; beyond either wall the
        # magnet is broken (0.0). MOMENTUM (short gamma): a cleared wall is a
        # continuation signal — spot above the call wall is +1, below the put wall
        # is -1, between walls is 0.
        if call_wall > 0 and put_wall > 0 and spot > 0:
            if regime == "MEAN_REVERSION":
                if put_wall <= spot <= call_wall:
                    call_dist = abs(call_wall - spot)
                    put_dist = abs(spot - put_wall)
                    total_dist = call_dist + put_dist
                    wall_gravity = (call_dist - put_dist) / total_dist if total_dist > 0 else 0.0
                else:
                    wall_gravity = 0.0
            else:  # MOMENTUM
                if spot > call_wall:
                    wall_gravity = 1.0
                elif spot < put_wall:
                    wall_gravity = -1.0
                else:
                    wall_gravity = 0.0
        else:
            wall_gravity = 0.0

        # 2. Zero gamma score (None means no cumulative-GEX crossing was found).
        # Saturates at a 2% spot-flip distance (×50).
        if zero_gamma is not None and zero_gamma > 0 and spot > 0:
            zero_gamma_score = min(max((spot - zero_gamma) / max(abs(zero_gamma), 1) * 50, -1), 1)
        else:
            zero_gamma_score = 0.0

        # 3. Symmetric P/C trend: (1-pc)/(1+pc). pc=1 -> 0, pc=0 -> +1, pc=2 -> -1/3.
        pc_trend_score = (1.0 - pc_ratio) / (1.0 + pc_ratio) if pc_ratio >= 0 else 0.0
        pc_trend_score = min(max(pc_trend_score, -1.0), 1.0)

        # 4. Near-spot OI-shift d/d: fresh call vs put positioning between the two
        # most recent EOD OI baselines (tanh-squashed). Zero when no oi_daily.
        oi_shift_score = self._oi_shift_score(oi_shift)

        # Composite direction (weights sum to 1.0; gex regime is unweighted).
        score = (
            0.35 * wall_gravity
            + 0.25 * zero_gamma_score
            + 0.25 * pc_trend_score
            + 0.15 * oi_shift_score
        )
        score = min(max(score, -1.0), 1.0)

        # Direction classification
        if score > 0.5:
            direction = "STRONG_BULLISH"
        elif score > 0.2:
            direction = "BULLISH"
        elif score < -0.5:
            direction = "STRONG_BEARISH"
        elif score < -0.2:
            direction = "BEARISH"
        else:
            direction = "NEUTRAL"

        # Narrative: regime (GEX sign + intensity) stated separately from direction;
        # cleared walls called out explicitly.
        if spot > 0 and call_wall > 0 and spot > call_wall:
            wall_phrase = f"spot above call wall {call_wall:.0f} (cleared)"
        elif spot > 0 and put_wall > 0 and spot < put_wall:
            wall_phrase = f"spot below put wall {put_wall:.0f} (cleared)"
        else:
            wall_phrase = "spot between walls"
        # GEX phrase reads honestly at the boundaries: no weighted data at all,
        # a flat net book, or a genuine positive/negative tilt.
        if gross_gex == 0:
            gex_phrase = "no GEX data"
        elif total_gex == 0:
            gex_phrase = "flat / no net GEX"
        elif total_gex > 0:
            gex_phrase = "positive GEX"
        else:
            gex_phrase = "negative GEX"
        narrative = (
            f"{regime} regime ({gex_phrase}, "
            f"intensity {regime_intensity:.2f}); {wall_phrase}. "
            f"P/C ratio: {pc_ratio:.2f}."
        )
        # Flag the structural volume fallback so the AI discounts the GEX surface.
        if gex_basis == "volume_fallback":
            narrative += " GEX weighting fell back to volume (low OI coverage)."

        hedging = {
            "score": round(score, 4),
            "direction": direction,
            "regime": regime,
            "regime_intensity": round(regime_intensity, 3),
            "gex_regime_score": round(gex_regime_score, 6),
            "wall_gravity": round(wall_gravity, 6),
            "zero_gamma_score": round(zero_gamma_score, 6),
            "pc_trend_score": round(pc_trend_score, 6),
            "oi_shift_score": round(oi_shift_score, 4),
            "oi_coverage": round(oi_coverage, 4),
            "gex_basis": gex_basis,
            "call_wall_strike": call_wall,
            "put_wall_strike": put_wall,
            "narrative": narrative,
        }

        # WP7c: carry the additive dealer-flow outputs through to the hedging
        # payload ONLY when the snapshot produced them (CBOE analytics path). The
        # GC/Rithmic snapshot never carries these keys, so its hedging dict is
        # byte-identical.
        if "net_vanna" in snapshot:
            hedging["zero_delta"] = snapshot.get("zero_delta")
            hedging["net_vanna"] = snapshot["net_vanna"]
            hedging["net_charm"] = snapshot["net_charm"]

        return hedging

    @staticmethod
    def _oi_shift_score(oi_shift) -> float:
        """tanh-squashed near-spot OI-shift score from two EOD OI baselines.

        ``oi_shift`` is ``(today_map, prev_map)`` where each map is
        ``{symbol: (option_type, open_interest)}`` for near-spot strikes. Calls
        and puts accumulate ``OI_today - OI_prev`` separately; the score is
        ``tanh((call_shift - put_shift) / max(1.0, 0.1 * total_near_oi))``. Zero
        when no comparison is available.
        """
        if not oi_shift:
            return 0.0
        today_map, prev_map = oi_shift
        call_shift = 0.0
        put_shift = 0.0
        total_near_oi = 0.0
        for symbol, (opt_type, oi_today) in today_map.items():
            prev = prev_map.get(symbol)
            if prev is None:
                continue
            delta = oi_today - prev[1]
            if str(opt_type).upper().startswith("C"):
                call_shift += delta
            elif str(opt_type).upper().startswith("P"):
                put_shift += delta
            total_near_oi += oi_today
        if total_near_oi <= 0:
            return 0.0
        return math.tanh((call_shift - put_shift) / max(1.0, 0.1 * total_near_oi))

    @staticmethod
    def _bucket_dte(expiration: datetime, now: datetime | None = None) -> int:
        """Calendar-date days-to-expiry for bucket filtering.

        Uses a calendar-date diff (``expiration.date() - now.date()``) rather than
        ``timedelta.days`` flooring so an option keeps DTE==0 for the whole expiry
        day regardless of intraday time — matching the discovery filter's DTE math.
        The uoa ``calendar_dte`` helper shares this exact calendar-diff logic.
        """
        ref = now or datetime.now(timezone.utc)
        return (expiration.date() - ref.date()).days

    # Bucket views that consume a zero-gamma flip (the only readers of per-bucket
    # zero_gamma: the 0DTE Telegram/context view + the "all" surface). All other
    # buckets skip the expensive profile (P9.17).
    _ZERO_GAMMA_BUCKETS = frozenset({"all", "0dte"})

    def _compute_buckets(
        self,
        chain: OptionsChainSnapshot,
        now: datetime | None = None,
        *,
        pre_enriched: bool = False,
        all_snapshot: dict | None = None,
    ) -> dict:
        """Compute per-expiry-filter GEX/hedging views over the chain.

        Builds five OVERLAPPING views (not a partition): 0dte (DTE==0), 1dte
        (DTE==1), weekly (weekly-product quotes), monthly (the monthly OG chain),
        and all (every quote). Each non-empty bucket runs the existing stateless
        ``_calculate_from_chain`` + ``_compute_hedging_pressure`` on its quote subset
        and is stored as ``{"snapshot": ..., "hedging": ..., "quote_count": n}``.
        An empty bucket is omitted entirely — the absent ``0dte`` key is the
        no-0DTE-expiration-today signal consumers rely on.

        ``pre_enriched`` (set on the live run path) reuses the top-level run's
        single greeks pass instead of re-enriching each subset. Only the
        zero-gamma-consuming buckets compute the flip profile.

        ``all_snapshot`` is the caller's own full-chain result. The ``all``
        predicate admits every quote, so with pre-enriched quotes that view IS the
        top-level pass, recomputed -- including the zero-gamma profile, which was
        about 156s of the 290s of bucket time measured on an ES poll. Passing it in
        skips the second run. Its ``hedging`` is still computed here, and still
        WITHOUT ``oi_shift``, exactly as before: the top-level call passes the shift
        and the bucket view deliberately does not, and hedging is single-digit ms.
        Callers with no top-level result omit it and get the original five passes.
        """
        predicates = {
            "0dte": lambda q: self._bucket_dte(q.expiration, now) == 0,
            "1dte": lambda q: self._bucket_dte(q.expiration, now) == 1,
            "weekly": lambda q: q.is_weekly,
            "monthly": lambda q: not q.is_weekly,
            "all": lambda q: True,
        }

        buckets: dict = {}
        for name, predicate in predicates.items():
            subset = [q for q in chain.quotes if predicate(q)]
            if not subset:
                continue
            subset_chain = OptionsChainSnapshot(
                underlying=chain.underlying,
                spot_price=chain.spot_price,
                quotes=subset,
                timestamp=chain.timestamp,
                provider=chain.provider,
            )
            if name == "all" and all_snapshot is not None:
                snapshot = all_snapshot
            else:
                snapshot = self._calculate_from_chain(
                    subset_chain,
                    now=now,
                    pre_enriched=pre_enriched,
                    compute_zero_gamma=name in self._ZERO_GAMMA_BUCKETS,
                )
            buckets[name] = {
                "snapshot": snapshot,
                "hedging": self._compute_hedging_pressure(snapshot),
                "quote_count": len(subset),
            }
        return buckets

    async def seed_oi_baseline(self, now: datetime | None = None) -> int:
        """Prime per-symbol OI fallbacks from the latest persisted snapshot."""
        if self.repository is None:
            logger.info("options.oi_seed_skipped: repository unavailable")
            return 0

        reference_now = now or datetime.now(timezone.utc)
        self._seeded_oi_by_symbol.clear()

        latest = await self.repository.get_latest_snapshot(self.config.symbol)
        if latest is None:
            logger.info("options.oi_seed_skipped: no snapshot symbol=%s", self.config.symbol)
            return 0

        fetched_at = latest.get("fetched_at")
        if isinstance(fetched_at, datetime):
            snapshot_ts = (
                fetched_at
                if fetched_at.tzinfo is not None
                else fetched_at.replace(tzinfo=timezone.utc)
            ).astimezone(timezone.utc)
        else:
            logger.info("options.oi_seed_skipped: snapshot timestamp missing")
            return 0

        if snapshot_ts < reference_now - timedelta(hours=24):
            logger.info(
                "options.oi_seed_skipped: latest snapshot stale snapshot_ts=%s",
                snapshot_ts.isoformat(),
            )
            return 0

        seeded = 0
        for row in await self.repository.get_strikes_by_snapshot(int(latest["id"])):
            open_interest = int(row.get("open_interest") or 0)
            expiration_raw = row.get("expiration")
            option_type_raw = str(row.get("option_type") or "").lower()
            if open_interest <= 0 or not expiration_raw or option_type_raw not in {"call", "put"}:
                continue
            try:
                expiration = datetime.fromisoformat(str(expiration_raw))
            except ValueError:
                continue
            symbol = self._seeded_oi_symbol_key(
                expiration,
                is_call=option_type_raw == "call",
                strike=float(row.get("strike") or 0.0),
            )
            self._seeded_oi_by_symbol[symbol] = open_interest
            seeded += 1

        logger.info(
            "options.oi_seeded strikes=%d symbol=%s snapshot_ts=%s",
            seeded,
            self.config.symbol,
            snapshot_ts.isoformat(),
        )
        return seeded

    async def hydrate_latest(self, row: dict | None, now: datetime | None = None) -> bool:
        """Restore ``_latest_hedging_pressure`` from a persisted row (T20).

        ``row`` is a ``public.hedging_pressure`` row as SQLAlchemy returns it. The
        engine does not read it itself: that table is written by ``BatchWriter``
        off the event bus from ``main.py``, and ``OptionsRepository`` speaks only
        the ``booksmart_data`` schema, so the read stays where the write already
        lives and the engine takes the result.

        Three things this deliberately does NOT do.

        * **It never touches ``_latest_snapshot``.** ``gex_ladder`` is persisted
          nowhere, so a rebuilt snapshot would be a fiction; snapshot and hedging
          are assigned together from one pipeline run and consumers rely on them
          describing the same spot (``mech_dimensions.py:789-790``); and
          ``_wall_geometry_measured`` PASSES on an absent snapshot while FAILING
          on a present one with a bad ``spot_price``, so that arm can only lose.
        * **It never overwrites a live value.** If the pipeline has already run,
          its value is current and this one is not.
        * **It never lets a restored read pass as live.** The payload carries its
          own ``timestamp`` and ``source``, because the freshness block inherits
          from the options snapshot and would otherwise grade an absent snapshot
          as ``live`` (``context_engine.py:696-701``).

        Returns True when the value was restored.
        """
        if not row:
            logger.info("options.hydrate_skipped: no persisted row")
            return False

        if self._latest_hedging_pressure is not None:
            logger.info("options.hydrate_skipped: live value already present")
            return False

        timestamp = row.get("timestamp")
        if not isinstance(timestamp, datetime):
            logger.info("options.hydrate_skipped: row timestamp missing")
            return False
        row_ts = (
            timestamp if timestamp.tzinfo is not None else timestamp.replace(tzinfo=timezone.utc)
        ).astimezone(timezone.utc)

        reference_now = now or datetime.now(timezone.utc)
        if row_ts < reference_now - self.HYDRATE_MAX_AGE:
            logger.info("options.hydrate_skipped: row stale row_ts=%s", row_ts.isoformat())
            return False

        # ``Numeric`` columns come back as ``Decimal``, and every downstream guard
        # tests ``isinstance(x, (int, float))``, which ``Decimal`` fails. Coercing
        # here is what makes the restore reach the classifier instead of moving it
        # onto a different DEFER.
        payload = {
            key: float(value) if isinstance(value, Decimal) else value
            for key, value in row.items()
            if key not in self.HYDRATE_NON_PAYLOAD_COLUMNS
        }

        for key in self.HYDRATE_REQUIRED_KEYS:
            if payload.get(key) is None:
                logger.info("options.hydrate_skipped: row missing %s", key)
                return False
        for key in ("call_wall_strike", "put_wall_strike"):
            wall = payload.get(key)
            if not isinstance(wall, (int, float)) or isinstance(wall, bool) or wall <= 0:
                logger.info("options.hydrate_skipped: unusable %s", key)
                return False

        payload["timestamp"] = row_ts.isoformat()
        payload["source"] = "persistence"
        self._latest_hedging_pressure = payload

        logger.info(
            "options.hydrated symbol=%s row_ts=%s age_s=%d",
            self.config.symbol,
            row_ts.isoformat(),
            int((reference_now - row_ts).total_seconds()),
        )
        return True

    async def get_latest_snapshot(self) -> dict | None:
        return self._latest_snapshot

    async def get_latest_hedging_pressure(self) -> dict | None:
        return self._latest_hedging_pressure

    async def get_latest_chain(self) -> OptionsChainSnapshot | None:
        return self._latest_chain

    def _pipeline_due(self, now: datetime) -> bool:
        """Return True if the full pipeline (GEX + hedging + store) is due."""
        if self._last_pipeline_run is None:
            return True
        elapsed = (now - self._last_pipeline_run).total_seconds()
        return elapsed >= self.PIPELINE_INTERVAL_SEC

    def _run_pipeline_blocking(
        self, chain: OptionsChainSnapshot, now: datetime, oi_shift=None
    ) -> tuple[dict, dict, float, str, dict[str, float], dict, list]:
        """Compute GEX/hedging/buckets (worker thread); DOES NOT persist.

        Runs OFF the event loop via ``asyncio.to_thread`` — must stay fully
        synchronous and must not touch loop-side state OR the async repository.
        A calculation failure propagates to the caller. Returns ``(snapshot,
        hedging, total_ms, breakdown, delta_map, snapshot_data, persist_quotes)``
        — the caller reports total_ms/breakdown to monitoring on the loop side
        (``_safe_alert`` needs the running loop, which this thread lacks), pushes
        delta_map (the FULL "all" chain) to the greeks sink, and awaits the async
        ``insert_snapshot_with_strikes`` persist with ``snapshot_data`` +
        ``persist_quotes``.
        """
        # Per-stage wall-time split (2026-06-09 slow-consumer incident:
        # quantify compute vs insert). gex_ms covers ALL of
        # _calculate_from_chain (GEX + walls + zero-gamma + P/C), not just the
        # GEX ladder; hedging/buckets/insert are measured separately below.
        pipeline_t0 = time.perf_counter()
        snapshot = self._calculate_from_chain(chain, now)
        # Capture the FULL "all" chain's delta map BEFORE _compute_buckets
        # overwrites _last_calc_deltas with a bucket subset.
        delta_map = dict(self._last_calc_deltas)
        # Same ordering rule: capture the enriched quotes before buckets so the
        # persist path writes the full "all" chain's per-strike Greeks.
        persist_quotes = list(self._last_calc_quotes)
        gex_ms = (time.perf_counter() - pipeline_t0) * 1000.0
        stage_t0 = time.perf_counter()
        hedging = self._compute_hedging_pressure(snapshot, oi_shift)
        hedging_ms = (time.perf_counter() - stage_t0) * 1000.0
        # Expiry-filter buckets reuse the already-enriched quotes (single greeks
        # pass); computed AFTER the top-level "all" snapshot/hedging so those stay
        # byte-identical; never fed back. The "all" view IS that top-level snapshot
        # over the identical quote set, so it is handed in rather than recomputed.
        # Consequence: the last bucket to run _calculate_from_chain is now "monthly",
        # so the capture-before-buckets rule above is load-bearing rather than
        # incidentally satisfied by "all" running last.
        stage_t0 = time.perf_counter()
        buckets = self._compute_buckets(
            self._enriched_chain(chain, persist_quotes),
            now,
            pre_enriched=True,
            all_snapshot=snapshot,
        )
        buckets_ms = (time.perf_counter() - stage_t0) * 1000.0
        hedging["buckets"] = buckets

        # The persist payload is assembled here (worker thread), but the async
        # repository commit runs loop-side in run_stream after this returns — the
        # worker must never touch the async repository. ``live`` spot_source is a
        # given: run_stream gates the whole pipeline on it upstream.
        snapshot_data = self._build_snapshot_data(
            chain.provider, snapshot, buckets, now, "live"
        )

        total_ms = (time.perf_counter() - pipeline_t0) * 1000.0
        breakdown = (
            f"gex_ms={gex_ms:.1f} hedging_ms={hedging_ms:.1f} "
            f"buckets_ms={buckets_ms:.1f} strikes={len(chain.quotes)}"
        )
        logger.info("options.pipeline_timing: %s total_ms=%.1f", breakdown, total_ms)
        return snapshot, hedging, total_ms, breakdown, delta_map, snapshot_data, persist_quotes

    async def run_stream(self) -> None:
        """Run the pipeline continuously from a streaming feed.

        For streaming feeds (Rithmic), this consumes the stream and
        processes each snapshot as it arrives.

        Throttling:
        - Full pipeline (GEX + hedging + store + emit) runs every 30 min.
        - Between runs the stream is consumed to keep the connection alive
          and ``_latest_chain`` is always up-to-date.
        """
        if not self.feed:
            logger.debug("run_stream skipped: no feed configured")
            return

        if not self.feed.is_streaming():
            logger.warning("run_stream called on non-streaming feed; use run() instead")
            return

        async for chain in self.feed.stream():
            now = datetime.now(timezone.utc)
            self._latest_chain = chain

            # Spot provenance guard: skip pipeline/persist/broadcast for any cycle
            # whose spot is not live (the stream is still consumed for liveness).
            if getattr(chain, "spot_source", "live") != "live":
                logger.debug(
                    "options.stream_cycle_skipped (degraded): spot_source=%s",
                    getattr(chain, "spot_source", "?"),
                )
                self._set_spot_degraded(
                    f"Options spot {getattr(chain, 'spot_source', '?')} "
                    "— pipeline skipped"
                )
                continue
            self._set_spot_degraded(None)

            # ── Full pipeline (GEX + hedging + store) ────────────────────
            if self._pipeline_due(now):
                # Snapshot the inputs before handing off: OptionQuote is frozen
                # and the feed builds a fresh quotes list per stream message,
                # so a shallow copy is enough insurance against mutation while
                # the worker thread reads them.
                pipeline_chain = OptionsChainSnapshot(
                    underlying=chain.underlying,
                    spot_price=chain.spot_price,
                    quotes=list(chain.quotes),
                    timestamp=chain.timestamp,
                    provider=chain.provider,
                )
                # Real OI-shift score is loaded loop-side (async repo read) and
                # handed to the worker — the worker never touches the repository.
                oi_shift = await self._load_oi_shift(pipeline_chain.spot_price)
                try:
                    # Compute + store run on a worker thread so the 30-min run
                    # never blocks the event loop (2026-06-09 incident: a 20s+
                    # loop stall starved the NATS read path and the server cut
                    # the feed at its 10s write deadline). Inline await: stream
                    # consumption pauses here, so runs stay self-serialized.
                    (
                        snapshot,
                        hedging,
                        total_ms,
                        breakdown,
                        delta_map,
                        snapshot_data,
                        persist_quotes,
                    ) = await asyncio.to_thread(
                        self._run_pipeline_blocking, pipeline_chain, now, oi_shift
                    )
                except Exception:
                    logger.exception("Options pipeline calculation failed for snapshot")
                    self._last_pipeline_run = now
                    continue

                self._latest_snapshot = snapshot
                self._latest_hedging_pressure = hedging
                self._last_pipeline_run = now

                # Persist loop-side: the async repository commit no longer runs on
                # the worker thread. Best-effort — a store failure never drops the
                # computed snapshot or its downstream events.
                if self.repository:
                    try:
                        await self.repository.insert_snapshot_with_strikes(
                            snapshot_data=snapshot_data,
                            quotes=persist_quotes,
                            spot_price=pipeline_chain.spot_price,
                            multiplier=self._contract_multiplier,
                        )
                    except Exception:
                        logger.exception(
                            "Failed to store options snapshot to booksmart_data"
                        )

                # Loop-side: feed the run duration to monitoring so a slow run
                # fires the WARNING and populates options.pipeline_duration_ms.
                # Must happen here (not in the worker) — _safe_alert schedules on
                # the running loop the worker thread does not have.
                if self.monitoring:
                    self.monitoring.report_pipeline_duration_ms(total_ms, breakdown=breakdown)

                # Emit events (loop-side, after the worker returns)
                if self.event_bus:
                    await self.event_bus.publish(
                        OptionsUpdate(
                            symbol=self.config.symbol,
                            timestamp=now,
                        )
                    )
                    await self.event_bus.publish(
                        HedgingPressureUpdate(
                            symbol=self.config.symbol,
                            timestamp=now,
                            score=hedging.get("score", 0.0),
                            direction=HedgingDirection(hedging.get("direction", "NEUTRAL")),
                            regime=HedgingRegime(hedging.get("regime", "MEAN_REVERSION")),
                            regime_intensity=hedging.get("regime_intensity", 0.0),
                            call_wall_strike=hedging.get("call_wall_strike", 0.0),
                            put_wall_strike=hedging.get("put_wall_strike", 0.0),
                            narrative=hedging.get("narrative", ""),
                            gex_regime_score=hedging.get("gex_regime_score", 0.0),
                            wall_gravity=hedging.get("wall_gravity", 0.0),
                            zero_gamma_score=hedging.get("zero_gamma_score", 0.0),
                            pc_trend_score=hedging.get("pc_trend_score", 0.0),
                            oi_shift_score=hedging.get("oi_shift_score", 0.0),
                        )
                    )

                logger.info(
                    "Options pipeline (stream): GEX=%.2f, HP=%.3f (%s)",
                    snapshot.get("total_gex", 0),
                    hedging.get("score", 0),
                    hedging.get("direction", "N/A"),
                )

                # Push the full-chain computed deltas + open interest to the UOA
                # detector. Guarded so a sink failure never breaks the pipeline.
                if self._greeks_sink is not None:
                    try:
                        self._greeks_sink(delta_map)
                    except Exception:
                        logger.exception("greeks_sink failed")
                self._push_oi(persist_quotes)

                # Snapshot-provider UOA hook (inert for the trade-fed Rithmic
                # feed, where uoa_adapter is None).
                if self.uoa_adapter and self.event_bus:
                    try:
                        uoa_events = self.uoa_adapter.process_snapshot(chain)
                        for event in uoa_events:
                            await self.event_bus.publish(event)
                            logger.debug(
                                "UOA event emitted: %s %s (severity=%s)",
                                event.symbol,
                                event.signal_type.value,
                                event.severity.value,
                            )
                    except Exception:
                        logger.exception("UOA processing failed for snapshot")
                continue

            # Throttled — log next-run info periodically.
            if self._last_pipeline_run:
                remaining = (
                    self.PIPELINE_INTERVAL_SEC - (now - self._last_pipeline_run).total_seconds()
                )
                remaining_min = max(0, remaining) / 60
                logger.debug(
                    "Options pipeline throttled: next run in %.1f min",
                    remaining_min,
                )
