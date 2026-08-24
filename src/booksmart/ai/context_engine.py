"""Context engine — assembles raw data from all modules for AI analysis.

This is the DATA LAYER of the AI pipeline. It gathers:
- Delta state (all timeframes)
- Absorption events
- SVI regime and current state
- Liquidity heatmap analytics
- Options analytics + hedging pressure
- Calendar
- Session state
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from ..indicators.liquidity.grid import admit_far_stacks, grid_config_from_heatmap
from ..indicators.liquidity.tiering import rank_targets, tier_config_from_heatmap
from ..indicators.svi.config import SVIConfig
from ..options.engine import OptionsEngine

# Imported, not replicated: the onset stamp must accept exactly the values the
# construction module accepts, and sharing the function is the only thing that
# makes drift impossible. No cycle — ``signals.construction`` imports nothing
# from ``booksmart`` (stdlib only), and ``ai`` → ``signals`` already exists.
from ..signals.construction import _as_float

# Volume-clock staleness ceiling, applied to BOTH the last closed bucket's
# duration and the age of the newest update. Named because it is used twice and
# the two uses must not drift apart. See _compute_freshness_meta for the
# calibration; 600s was mis-set below GC's p75 and gated out normal operation.
_SVI_STALL_SECONDS = 1800


def _svi_update_age_seconds(svi: dict, now: datetime) -> float | None:
    """Seconds since the newest SVI update, or None if it cannot be determined.

    Returns None rather than raising or guessing: an absent/malformed timestamp
    must not turn a freshness computation into an exception on the live path,
    and it must not silently read as "fresh" either — callers treat None as
    "no opinion" and let the warmup arm decide.
    """
    raw = svi.get("last_update_timestamp")
    if not raw:
        return None
    try:
        ts = datetime.fromisoformat(raw)
    except (TypeError, ValueError):
        return None
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return (now - ts).total_seconds()


def _excursion_reference_price(context: dict) -> float | None:
    """Legs 1-2 of ``_resolve_live_reference`` (construction.py:434), from ctx only.

    Leg 3 (heatmap reconstruction) is ``params.tick``-dependent and unobtainable
    here; the divergence is one-sided — in a dark-tick window the onset is frozen
    rather than stamped against a price construction would not have used. Reads
    the already-frozen context entries: re-calling a tracker would see newer
    state than the rest of this context, and ``large_trades.get_state`` mutates.
    """
    delta = context.get("delta") or {}
    last_price = _as_float(delta.get("last_price"))
    if last_price is not None and last_price > 0:
        return last_price

    large_trades = context.get("large_trades") or {}
    trade_price = _as_float(large_trades.get("last_seen_trade_price"))
    if trade_price is not None and trade_price > 0:
        return trade_price

    return None


logger = logging.getLogger(__name__)


class ContextEngine:
    """Assembles context data from all system components.

    Responsibilities:
    - Gather raw data from indicators, options, calendar
    - Compute derived analytics (liquidity distribution, weekly state)
    - Return a structured context dict ready for prompt building
    """

    def __init__(
        self,
        delta_tracker=None,
        absorption_detector=None,
        liquidity_heatmap=None,
        options_engine=None,
        calendar=None,
        killzone_scheduler=None,
        trade_handler=None,
        svi_tracker=None,
        large_trade_tracker=None,
        volume_profile_tracker=None,
        level_reaction_monitor=None,
    ) -> None:
        self.delta_tracker = delta_tracker
        self.absorption_detector = absorption_detector
        self.liquidity_heatmap = liquidity_heatmap
        self.options_engine = options_engine
        self.calendar = calendar
        self.killzone_scheduler = killzone_scheduler
        self.trade_handler = trade_handler
        self.svi_tracker = svi_tracker
        self.large_trade_tracker = large_trade_tracker
        self.volume_profile_tracker = volume_profile_tracker
        self.level_reaction_monitor = level_reaction_monitor

        self._previous_session_snapshot: dict | None = None
        self._current_session: str | None = None
        self._excursion_onset: dict[str, tuple[str, str, float] | None] = {}

    async def build_context(self, instrument: str) -> dict:
        """Build full context dict for AI analysis.

        Returns a structured dict with all available data. Missing
        components return None/empty — the prompt builder handles
        graceful degradation.
        """
        now = datetime.now(timezone.utc)
        context: dict = {
            "timestamp": now.isoformat(),
            "instrument": instrument,
        }

        # 1. Delta state
        if self.delta_tracker:
            context["delta"] = self.delta_tracker.get_state(instrument)

        # 2. Absorption events + sweeps
        if self.absorption_detector:
            context["absorption"] = await self.absorption_detector.get_recent(instrument, now=now)
            context["absorption_sweeps"] = await self.absorption_detector.get_recent_sweeps(instrument, now=now)

        if self.svi_tracker:
            context["svi"] = await self.svi_tracker.get_current_state(instrument)

        if self.volume_profile_tracker:
            context["volume_profile"] = self.volume_profile_tracker.get_state(instrument)

        if self.large_trade_tracker:
            context["large_trades"] = self.large_trade_tracker.get_state(instrument, now=now)

        # 4. Liquidity heatmap analytics
        if self.liquidity_heatmap:
            heatmap_data = await self.liquidity_heatmap.get_heatmap_summary(instrument)
            context["heatmap_key_levels"] = heatmap_data.get("key_levels", [])
            context["heatmap_targets"] = heatmap_data.get("targets", [])
            context["heatmap_dynamics"] = heatmap_data.get("dynamics", {})
            context["heatmap_regime"] = heatmap_data.get("regime", {})
            context["heatmap_removed_levels"] = heatmap_data.get(
                "recent_removed_levels", []
            )

            # Cross-reference absorption events with key liquidity levels
            absorption_events = context.get("absorption", [])
            if absorption_events:
                context[
                    "absorption_at_levels"
                ] = await self.liquidity_heatmap.get_absorption_at_levels(
                    instrument, absorption_events
                )

            # COB blocks + tier-ranked targets (resting-liquidity preference).
            # Defensive: never let ranking failure break context assembly.
            cob = {"mid": None, "blocks": []}
            try:
                cob = self.liquidity_heatmap.get_cob_context()
            except Exception:  # pragma: no cover - defensive
                logger.debug("get_cob_context failed", exc_info=True)
            context["cob_blocks"] = cob.get("blocks", [])
            heatmap_targets = context.get("heatmap_targets") or []
            if cob.get("mid") is not None and heatmap_targets:
                try:
                    cfg = tier_config_from_heatmap(self.liquidity_heatmap.config)
                    context["heatmap_targets_ranked"] = rank_targets(
                        heatmap_targets,
                        cob_blocks=cob.get("blocks", []),
                        mid_price=cob.get("mid"),
                        cfg=cfg,
                        phantom_prices=self._phantom_prices(),
                    )
                except Exception:  # pragma: no cover - defensive
                    logger.debug("rank_targets failed", exc_info=True)
                    context["heatmap_targets_ranked"] = heatmap_targets
            else:
                context["heatmap_targets_ranked"] = heatmap_targets

            # LIQ.3: far stacks are a target source the grid never saw. A
            # MAGNET_TARGET names a target at its own price and reached no target
            # list, because targets come off the clustering path. Both inputs are
            # already on the context, so this is a wire rather than a computation.
            #
            # Deliberately its own try, outside the ranking one above: a failure
            # here degrades to the ranked grid, where folding it into that block
            # would degrade all the way back to the unranked list.
            if cob.get("mid") is not None:
                try:
                    context["heatmap_targets_ranked"] = admit_far_stacks(
                        context["heatmap_targets_ranked"],
                        stacking=(context.get("heatmap_dynamics") or {}).get(
                            "active_stacking"
                        ),
                        mid_price=cob.get("mid"),
                        cfg=grid_config_from_heatmap(self.liquidity_heatmap.config),
                    )
                except Exception:  # pragma: no cover - defensive
                    logger.debug("admit_far_stacks failed", exc_info=True)
        else:
            context["cob_blocks"] = []

        # Value-area excursion onset. Runs here, not at the volume_profile
        # publish site, because both price legs must already be on the context;
        # it mutates the published dict rather than moving that block, which
        # would reorder the persisted context_payload keys.
        self._update_excursion_onset(context, instrument, now)

        # Level-reaction monitor state (S1-S6 touch classification). Optional —
        # omitted when no monitor is injected so the prompt builder degrades.
        if self.level_reaction_monitor is not None:
            try:
                context["level_reaction"] = self.level_reaction_monitor.get_state(
                    instrument
                )
            except Exception:  # pragma: no cover - defensive
                logger.debug("level_reaction get_state failed", exc_info=True)

        # 5. Options analytics + hedging pressure
        if self.options_engine:
            context["options"] = await self.options_engine.get_latest_snapshot()
            hedging_pressure = await self.options_engine.get_latest_hedging_pressure()
            context["hedging_pressure"] = hedging_pressure

            # 0DTE sub-view (D12) — same-day dealer positioning, reused verbatim
            # from the already-computed 0dte expiry bucket (the same output that
            # feeds the dedicated 0DTE Telegram broadcast). No new computation.
            options_0dte = self._build_options_0dte(hedging_pressure)
            if options_0dte is not None:
                context["options_0dte"] = options_0dte

        # 6. Calendar
        # TODO: 4-hour calendar context may be too short for session planning. Consider
        # separate windows for immediate signal risk, same-day risk, and weekly briefs.
        if self.calendar:
            context["calendar"] = await self.calendar.get_upcoming(hours=4)

        # 7. Macro context (holiday info)
        context["macro"] = self._build_macro_context()

        # 8. Session
        if self.killzone_scheduler:
            context["session"] = self.killzone_scheduler.get_current_session()

        # 9. Derived analytics
        context["derived"] = self._compute_derived(context)

        # 10. Previous session recap
        if self._previous_session_snapshot:
            context["previous_session"] = self._previous_session_snapshot

        # 11. Freshness metadata for prompt builder XML attributes
        context["_freshness_meta"] = self._compute_freshness_meta(context, now)

        return context

    async def capture_session_snapshot(self, instrument: str) -> dict:
        """Build a snapshot from current indicator states for session recap.

        Called at session boundaries to preserve a summary of the ending
        session before indicators reset or drift.
        """
        now = datetime.now(timezone.utc)
        snapshot: dict = {
            "session_name": self._current_session or "Unknown",
            "captured_at": now.isoformat(),
        }

        if self.delta_tracker:
            delta_state = self.delta_tracker.get_state(instrument)
            if delta_state:
                snapshot["session_cvd"] = delta_state.get("session_cvd", 0)

        # Absorption summary
        if self.absorption_detector:
            recent = await self.absorption_detector.get_recent(instrument, now=now)
            if recent:
                snapshot["absorption_count"] = len(recent)
                buy_abs = sum(1 for a in recent if a.get("side") == "BUY")
                sell_abs = len(recent) - buy_abs
                snapshot["absorption_dominant_side"] = (
                    "BUY" if buy_abs > sell_abs else "SELL" if sell_abs > buy_abs else "BALANCED"
                )
            sweeps = await self.absorption_detector.get_recent_sweeps(instrument, now=now)
            if sweeps:
                snapshot["sweep_count"] = len(sweeps)
                impact_count = sum(1 for s in sweeps if s.get("detection_method") == "IMPACT")
                snapshot["sweep_impact_count"] = impact_count
                snapshot["sweep_ratio_count"] = len(sweeps) - impact_count

        if self.svi_tracker:
            svi_state = await self.svi_tracker.get_current_state(instrument)
            if svi_state and svi_state.get("buckets_completed", 0) > 0:
                # Both pressure terms, and the depth they were computed over.
                # long is the session-scale one and is why it is in a recap at
                # all; short is what the session ENDED on. Depth goes with them
                # because the 50-bucket window is frequently not full at a
                # session boundary, so long alone claims a span it may not have.
                snapshot["svi_signed_pressure_short"] = svi_state.get("signed_pressure_short", 0)
                snapshot["svi_signed_pressure_long"] = svi_state.get("signed_pressure_long", 0)
                snapshot["svi_buckets_completed"] = svi_state.get("buckets_completed", 0)
                snapshot["svi_persistence_lag1"] = svi_state.get("persistence_lag1", 0)
                snapshot["svi_flow_regime"] = svi_state.get("flow_regime", "N/A")

        if self.large_trade_tracker:
            large_trade_state = self.large_trade_tracker.get_state(instrument, now=now)
            recent_alerts = large_trade_state.get("recent_alerts", [])
            recent_followthroughs = large_trade_state.get("recent_followthroughs", [])
            active_windows = large_trade_state.get("active_followthrough_windows", [])
            if recent_alerts:
                snapshot["large_trade_alert_count"] = len(recent_alerts)
                snapshot["large_trade_last_alert"] = recent_alerts[-1]
            if recent_followthroughs:
                snapshot["large_trade_followthrough_count"] = len(recent_followthroughs)
                snapshot["large_trade_last_followthrough"] = recent_followthroughs[-1]
            if active_windows:
                snapshot["large_trade_active_followthrough_windows"] = active_windows

        # Hedging pressure direction and score
        if self.options_engine:
            hp = await self.options_engine.get_latest_hedging_pressure()
            if hp:
                snapshot["hedging_direction"] = hp.get("direction", "N/A")
                snapshot["hedging_score"] = hp.get("score", 0)

        # Key levels (nearest bracket + best remaining)
        if self.liquidity_heatmap:
            heatmap_data = await self.liquidity_heatmap.get_heatmap_summary(instrument)
            key_levels = heatmap_data.get("key_levels", [])
            if key_levels:
                def _distance_key(lv: dict) -> float:
                    dist = lv.get("distance_ticks")
                    return float(dist) if isinstance(dist, (int, float)) else float("inf")

                def _score_key(lv: dict) -> float:
                    score = lv.get("score", 0.0)
                    return float(score) if isinstance(score, (int, float)) else 0.0

                selected = []
                resistances = [lv for lv in key_levels if lv.get("above_price") is True]
                supports = [lv for lv in key_levels if lv.get("above_price") is False]
                if resistances:
                    selected.append(min(resistances, key=_distance_key))
                if supports:
                    selected.append(min(supports, key=_distance_key))

                selected_ids = {id(lv) for lv in selected}
                remaining = [lv for lv in key_levels if id(lv) not in selected_ids]
                if len(selected) < 3 and remaining:
                    selected.append(max(remaining, key=_score_key))

                snapshot["key_levels"] = [
                    {
                        "price": lv.get("price_zone", 0.0),
                        "role": lv.get("role", "unknown"),
                    }
                    for lv in selected[:3]
                ]

        return snapshot

    async def on_session_change(self, new_session: str, instrument: str) -> None:
        """Handle session transition — capture snapshot of ending session.

        Called when a session boundary is detected
        (e.g. LONDON → NEW_YORK). Stores the ending session's summary
        so the next macro prompt can reference it.
        """
        if self._current_session and self._current_session != new_session:
            logger.info(
                "Capturing session snapshot for %s before transition to %s",
                self._current_session,
                new_session,
            )
            self._previous_session_snapshot = await self.capture_session_snapshot(instrument)

        self._current_session = new_session

    def _phantom_prices(self) -> set[float] | None:
        """Phantom (spoof) price set from the level-reaction monitor, or None.

        Fed into ``rank_targets`` so a level with a pull-on-approach history is
        demoted out of Tier-A preference (spec 1.3.3 / S6). Returns ``None`` when
        no monitor is injected (ranking treats it as the empty set).
        """
        if self.level_reaction_monitor is None:
            return None
        try:
            return self.level_reaction_monitor.phantom_prices()
        except Exception:  # pragma: no cover - defensive
            logger.debug("phantom_prices failed", exc_info=True)
            return None

    def _update_excursion_onset(
        self, context: dict, instrument: str, now: datetime
    ) -> None:
        """Stamp when price left value, and how far past it the excursion ran.

        Publishes three keys. ``excursion_started_at`` is set when price crosses
        outside the settled ``[VAL, VAH]``, carried unchanged while it stays on
        the same side, cleared on re-entry. ``excursion_extreme`` is the running
        extreme of the reference price over that same run — the high while
        above VAH, the low while below VAL — seeded at the onset slot and reset
        with it. Spec Q1 rules that extreme to be the fade's ``anchor_price``
        and ``stop_reference``, and no other tracker publishes the quantity:
        the VP tracker's ``session_high``/``session_low`` are session-scoped
        and cleared at ``reset_session``, which is a different number.

        ``excursion_side`` is the run's own side, and it exists because the
        extreme alone is not self-describing. A consumer can ask "is this price
        outside the boundary" but not "which side's run produced it", and those
        differ: hold the state through a price-unknown slot (the carry branch
        below) while the settled value area jumps past the carried extreme, and
        an above-side poke high reads as a legitimate anchor for a below-side
        LONG. Publishing the side lets construction reject that by provenance
        instead of inferring it from arithmetic.

        All three keys are always present (``None`` when no excursion is
        active) and nothing else in the dict is touched. Never raises: this
        context feeds every product, including the one running enforce.

        State is **side-aware** (``above``/``below``), a deliberate departure
        from D1's side-blind prose ("carried while outside"): spec §1's
        condition table is per side, so an above-VAH → below-VAL flip with no
        observed sample inside value starts a *new* excursion whose condition
        became true at the flip. Side-blind carry would publish the old side's
        stamp — either mis-timestamping the opposite-side candidate or, once
        that stamp ages past ``event_freshness_s``, suppressing the whole
        excursion. Only the stamp is published, so the ctx key's type is
        unchanged.

        Onset state is in-memory and per instrument, so a restart with price
        already outside stamps at the first observation — the alternative
        starves the trigger for hours after every restart. The extreme inherits
        that: after a restart it is seeded from the first observed slot, so a
        poke that ran before the restart is under-measured, never over.
        """
        vp = context.get("volume_profile")
        if not isinstance(vp, dict):
            return

        stamp = None
        extreme = None
        side_out = None
        try:
            vah = _as_float(vp.get("value_area_high"))
            val = _as_float(vp.get("value_area_low"))
            price = _excursion_reference_price(context)
            if vah is None or val is None:
                self._excursion_onset[instrument] = None  # no boundary, no state
            elif price is None:
                pass  # carry: construction may still resolve its heatmap leg
            elif price > vah or price < val:
                side = "above" if price > vah else "below"
                prior = self._excursion_onset.get(instrument)
                if prior is None or prior[0] != side:  # new side ⇒ new onset
                    self._excursion_onset[instrument] = (side, now.isoformat(), price)
                else:
                    run = max(prior[2], price) if side == "above" else min(prior[2], price)
                    self._excursion_onset[instrument] = (side, prior[1], run)
            else:
                self._excursion_onset[instrument] = None
            active = self._excursion_onset.get(instrument)
            stamp = active[1] if active else None
            extreme = active[2] if active else None
            side_out = active[0] if active else None
        except Exception:  # pragma: no cover - defensive
            logger.debug("excursion onset update failed", exc_info=True)

        vp["excursion_started_at"] = stamp
        vp["excursion_extreme"] = extreme
        vp["excursion_side"] = side_out

    def _compute_derived(self, context: dict) -> dict:
        """Compute derived analytics from raw context."""
        derived = {}

        # Day pattern hint (rendered in <frame>)
        now = datetime.now(timezone.utc)
        derived["day_of_week"] = now.strftime("%A")

        return derived

    def _build_macro_context(self) -> dict:
        """Build macro-level context including holiday information."""
        macro: dict = {}

        if self.calendar:
            holiday = self.calendar.get_holiday_today()
            if holiday:
                holiday_type = holiday.get("type", "UNKNOWN")
                impact_map = {
                    "CLOSED": "Market closed — no trading possible",
                    "EARLY_CLOSE": f"Early close at {holiday.get('close_time', 'TBD')} ET — reduced liquidity after midday",
                    "LOW_LIQUIDITY": "Bank holiday — expect thin order books and erratic price action",
                }
                macro["holiday"] = {
                    "name": holiday.get("name"),
                    "type": holiday_type,
                    "close_time": holiday.get("close_time"),
                    "impact": impact_map.get(holiday_type, "Trading conditions may be affected"),
                }

        return macro

    @staticmethod
    def _build_options_0dte(hedging_pressure: dict | None) -> dict | None:
        """Extract the 0DTE expiry bucket into a flat ``options_0dte`` view.

        Reuses the already-computed ``buckets["0dte"]`` entry verbatim (snapshot +
        hedging) — the same output that feeds the dedicated 0DTE Telegram
        broadcast. Returns ``None`` when there is no 0DTE expiration today (the
        absent ``0dte`` key is the no-0DTE signal consumers rely on), so the
        prompt builder omits the sub-block. No new computation, no recompute.
        """
        if not hedging_pressure:
            return None
        bucket = (hedging_pressure.get("buckets") or {}).get("0dte")
        if not bucket:
            return None
        snapshot = bucket.get("snapshot", {})
        hedging = bucket.get("hedging", {})
        return {
            "spot_price": snapshot.get("spot_price"),
            "call_wall_strike": snapshot.get("call_wall_strike"),
            "put_wall_strike": snapshot.get("put_wall_strike"),
            "zero_gamma": snapshot.get("zero_gamma"),
            "total_gex": snapshot.get("total_gex"),
            "hedging_score": hedging.get("score"),
            "hedging_direction": hedging.get("direction"),
            "regime": hedging.get("regime"),
            "timestamp": snapshot.get("timestamp"),
        }

    @staticmethod
    def _freshness_label(data_age_seconds: float) -> str:
        """Classify data age into a qualitative freshness label.

        Returns one of: ``live``, ``{N}s``, ``{N}m``, ``stale``.
        """
        if data_age_seconds <= 60:
            return "live"
        if data_age_seconds <= 300:
            return f"{int(data_age_seconds)}s"
        if data_age_seconds <= 600:
            return f"{int(data_age_seconds / 60)}m"
        return "stale"

    @staticmethod
    def _structural_freshness_label(data_age_seconds: float, interval_seconds: float) -> str:
        """Freshness graded on a structural pipeline horizon, not the tactical clock.

        Options structure refreshes every ``interval_seconds`` (30 min), so a
        snapshot within one interval is ``live``, within two intervals is ``{N}m``,
        and beyond is ``stale``. Returns one of: ``live``, ``{N}m``, ``stale``.
        """
        if data_age_seconds <= interval_seconds:
            return "live"
        if data_age_seconds <= 2 * interval_seconds:
            return f"{int(data_age_seconds / 60)}m"
        return "stale"

    @staticmethod
    def _iso_age_seconds(value, now: datetime) -> float | None:
        """Age in seconds of an ISO timestamp, or None when there isn't one.

        None means "this payload states no age of its own", which is the live
        case: ``_compute_hedging_pressure`` emits no timestamp. Returning None
        rather than 0 keeps that case on the inherited grade instead of
        asserting freshness the payload never claimed.
        """
        if not value:
            return None
        try:
            if isinstance(value, str):
                value = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if value.tzinfo is None:
                value = value.replace(tzinfo=timezone.utc)
            return max(0.0, (now - value).total_seconds())
        except (ValueError, TypeError, AttributeError):
            return None

    def _compute_freshness_meta(self, context: dict, now: datetime) -> dict:
        """Build per-section freshness metadata for prompt builder XML attributes.

        Introspects each context section for timestamps, warmup state,
        and coverage flags. Sections fed by real-time streams default
        to ``live``; sections with known staleness issues get explicit
        age annotations.
        """
        meta: dict = {}

        # Delta — live-streamed, always fresh when present
        if context.get("delta"):
            meta["delta"] = {
                "freshness": "live",
                "coverage_complete": True,
            }

        # SVI — has warmup and bucket duration staleness concerns
        svi = context.get("svi")
        if svi:
            buckets = svi.get("buckets_completed", 0)
            bucket_dur = svi.get("bucket_duration_seconds", 0)
            # T11: the threshold comes from the tracker's own config, not from a
            # literal here. The literal was a second copy of
            # SVIConfig.warm_up_buckets, so a template that moved the threshold
            # left this gate where it was and the edit read as refuted rather
            # than as inert. The fallback is the dataclass default rather than a
            # number, so there is no figure in this module left to drift.
            warm_up_buckets = svi.get("warm_up_buckets")
            if not isinstance(warm_up_buckets, int):
                warm_up_buckets = SVIConfig.warm_up_buckets
            warmup_complete = buckets >= warm_up_buckets
            # Volume clock stalling means metrics are stale even if "live".
            # 1800s, not 600s. Measured on LIVE PANEL CYCLES — the unit this
            # gate actually samples — 600s was gating SVI out of 59.6% of GC
            # cycles and 86.0% of NQ; at 1800s that is 14.6% / 55.3%, so 44.9%
            # of GC and 30.7% of NQ cycles regain a flow vote. A slow bucket in
            # a quiet overnight session is not a stalled clock.
            #
            # On ES this is a measured NO-OP: 0 of 111 cycles flip, because
            # 99.1% are warmup-gated (100 tracker resets in 5 days). ES's
            # blocker is reconnect frequency, not this threshold. Do not read
            # the loosening as helping ES.
            #
            # Do NOT quote the per-bucket percentiles as the operational
            # rate. svi_metrics is one row per CLOSED bucket, so long buckets
            # are event-underweighted and clock-overweighted: the row CDF
            # (600s -> 18-34%) and the cycle rate (600s -> 59.6% on GC) measure
            # different things and disagree by ~2x.
            #
            # Calibration window is 14 days on GC but only 5 on ES/NQ — their
            # svi_metrics tables begin 2026-07-19 and the quoted denominators
            # are their entire tables, spanning the relaunch.
            #
            # The AGE arm is not optional, and it is why this is safe to loosen.
            # bucket_duration is the duration of the last CLOSED bucket, so on
            # its own it CANNOT see an in-progress stall: during an outage it
            # stays frozen at the previous (short) value and reads healthy.
            # Loosening the closed-bucket ceiling therefore widens exactly that
            # blind spot — measured time-weighted, wall-time spent votable on
            # frozen data would have gone from 17.7% to 27.7% on GC (~+50
            # min/day) and 3.4% -> 8.7% on NQ. So 1800s WITHOUT this age check
            # is strictly worse on the stall axis than the old 600s was.
            #
            # Same ceiling for both on purpose: a bucket legitimately open for
            # up to _SVI_STALL_SECONDS is a quiet tape, and no update for that
            # long is the same judgement viewed live rather than in arrears.
            # Age is None only before the first update, where `warmup` gates.
            age_s = _svi_update_age_seconds(svi, now)
            clock_healthy = bucket_dur <= _SVI_STALL_SECONDS and (
                age_s is None or age_s <= _SVI_STALL_SECONDS
            )
            meta["svi"] = {
                "freshness": "live" if clock_healthy else "stale",
                "warmup": "complete" if warmup_complete else "incomplete",
                "bucket_duration_s": int(bucket_dur),
                "buckets_completed": buckets,
                "coverage_complete": warmup_complete and clock_healthy,
            }

        # Volume profile — live, session-accumulated traded volume per price bin
        vp = context.get("volume_profile")
        if vp and vp.get("poc") is not None:
            meta["volume_profile"] = {
                "freshness": "live",
                "source": "volume_profile_tracker",
                "coverage_complete": True,
            }

        # Absorption — live-streamed events
        if context.get("absorption"):
            meta["absorption"] = {"freshness": "live", "coverage_complete": True}

        if context.get("absorption_sweeps"):
            meta["absorption_sweeps"] = {"freshness": "live", "coverage_complete": True}

        if context.get("large_trades"):
            state = context["large_trades"]
            age = state.get("last_alert_age_seconds")
            freshness = "unavailable" if age is None else self._freshness_label(float(age))
            meta["large_trades"] = {
                "freshness": freshness,
                "source": "large_trade_tracker",
                "coverage_complete": True,
            }

        # Heatmap — live, but regime can be THIN/UNKNOWN
        regime = context.get("heatmap_regime", {})
        regime_label = regime.get("regime", "UNKNOWN") if regime else "UNKNOWN"
        if context.get("heatmap_key_levels"):
            meta["heatmap"] = {
                "freshness": "live",
                "regime": regime_label,
                "is_thin": regime_label in ("THIN", "UNKNOWN"),
                "coverage_complete": regime_label not in ("UNKNOWN",),
            }

        # Options — snapshot-based, may be stale
        options = context.get("options")
        if options:
            # Try to compute age from snapshot_time if available
            snapshot_time_str = options.get("snapshot_time") or options.get("timestamp")
            if snapshot_time_str:
                try:
                    from datetime import datetime as dt
                    if isinstance(snapshot_time_str, str):
                        snap_dt = dt.fromisoformat(snapshot_time_str.replace("Z", "+00:00"))
                    else:
                        snap_dt = snapshot_time_str
                    age_s = max(0, (now - snap_dt).total_seconds())
                except (ValueError, TypeError):
                    age_s = 0
            else:
                age_s = 0
            # Options structure refreshes on the 30-min pipeline horizon, so grade
            # it structurally rather than on the 5/10-min tactical clock.
            interval = OptionsEngine.PIPELINE_INTERVAL_SEC
            meta["options"] = {
                "freshness": self._structural_freshness_label(age_s, interval),
                "data_age_seconds": int(age_s),
                "coverage_complete": age_s < 2 * interval,  # stale beyond 2x horizon
            }

        # Hedging pressure — derived from options, same staleness.
        #
        # T20: a payload restored by ``OptionsEngine.hydrate_latest`` arrives with
        # no snapshot beside it, so there is no ``meta["options"]`` to inherit and
        # the defaults below would label a 16-hour-old read "live". A restored
        # payload carries its own ``timestamp`` and ``source``, and is graded on
        # the same structural horizon the snapshot would have been graded on.
        hp = context.get("hedging_pressure")
        if hp:
            opts_meta = meta.get("options", {})
            hp_meta = {
                "freshness": opts_meta.get("freshness", "live"),
                "source": hp.get("source", "options_engine"),
                "coverage_complete": opts_meta.get("coverage_complete", True),
            }
            own_age_s = self._iso_age_seconds(hp.get("timestamp"), now)
            if own_age_s is not None:
                interval = OptionsEngine.PIPELINE_INTERVAL_SEC
                hp_meta["freshness"] = self._structural_freshness_label(own_age_s, interval)
                hp_meta["data_age_seconds"] = int(own_age_s)
                hp_meta["coverage_complete"] = own_age_s < 2 * interval
            # The restored payload is the only options-derived read there is, so
            # grade the options block with it too. Without this the key is absent,
            # `_freshness_stamp` returns "" and the specialist falls back to its
            # standing "at most 30 minutes" caveat on a value that can be a day old.
            if own_age_s is not None and "options" not in meta:
                meta["options"] = {
                    "freshness": hp_meta["freshness"],
                    "data_age_seconds": hp_meta["data_age_seconds"],
                    "coverage_complete": hp_meta["coverage_complete"],
                }
            meta["hedging_pressure"] = hp_meta

        # Calendar
        if context.get("calendar"):
            meta["calendar"] = {
                "freshness": "live",
                "window_hours": 4,
                "coverage_complete": True,
            }

        return meta

