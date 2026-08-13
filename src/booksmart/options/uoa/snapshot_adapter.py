"""UOA adapter for snapshot-based feeds.

Converts options chain snapshots into UOA events using volume-delta
derivation. This is a degraded path for feeds that don't provide
individual trade data (like Rithmic BBO quotes).

Supported signals:
- VOLUME_SPIKE: Detected via volume-delta from snapshots

Unsupported signals (require individual trade data):
- BLOCK_TRADE: Requires trade-by-trade size information
- SHORT_DATED_OTM: Requires individual trade data
- SKEW_SHIFT: Requires IV surface data not available from BBO quotes
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from .config import DEFAULT_UOA_CONFIG, UOAConfig
from .types import Moneyness, OptionSide, Severity, TradeSide, UOAEvent, UOASignalType

if TYPE_CHECKING:
    from ...options.types import OptionQuote, OptionsChainSnapshot
    from .adv_fetcher import ADVFetcher

logger = logging.getLogger(__name__)


@dataclass
class SymbolVolumeState:
    """Track volume history for a symbol to compute deltas."""

    symbol: str
    last_volume: int = 0
    last_update: datetime | None = None
    cumulative_volume_delta: int = 0


@dataclass
class WarmupState:
    """Track warmup progress for ADV auto-population."""

    snapshots_seen: int = 0
    cumulative_volume: int = 0
    warmup_complete: bool = False


class UOASnapshotAdapter:
    """Adapts options chain snapshots to UOA detection.

    For feeds that provide quote snapshots (BBO + volume + OI) but not
    individual trades, this adapter derives volume-based UOA signals.

    ADV note: the "ADV" baseline established here during warmup is an
    average PER-SNAPSHOT (per-interval) volume delta over the warmup
    window, NOT a daily ADV. Consequently the volume_vs_adv emitted on
    events is a per-interval multiple, not a multiple of daily volume.
    A true daily-ADV detector requires the trade-fed path (Phase 2).

    Limitations:
    - Cannot detect block trades (need individual trade sizes)
    - Volume spike timing is approximate (snapshot-based)
    """

    def __init__(
        self,
        config: UOAConfig | None = None,
        adv_warmup_snapshots: int = 10,
        adv_fetcher: "ADVFetcher | None" = None,
    ) -> None:
        self._config = config or DEFAULT_UOA_CONFIG
        self._adv_warmup_snapshots = adv_warmup_snapshots
        # Shared rolling-ADV source (P9.16). When wired, the adapter uses this
        # fetcher's rolling/seed baseline as the per-symbol denominator instead
        # of building its own per-snapshot warmup baseline. Nothing in main.py
        # wires this adapter today; the OIC snapshot path that did was removed.
        self._adv_fetcher = adv_fetcher
        self._adv_cache: dict[str, float] = {}
        self._volume_states: dict[str, SymbolVolumeState] = {}
        self._warmup_state: dict[str, WarmupState] = {}
        self._last_snapshot_time: datetime | None = None

    def set_adv(self, symbol: str, adv: float) -> None:
        """Set ADV baseline for a symbol."""
        self._adv_cache[symbol] = adv

    def get_adv(self, symbol: str) -> float:
        """Get ADV for a symbol (0.0 if not set)."""
        return self._adv_cache.get(symbol, 0.0)

    def process_snapshot(
        self,
        snapshot: "OptionsChainSnapshot",
        adv_lookup: dict[str, float] | None = None,
    ) -> list[UOAEvent]:
        """Process a chain snapshot and emit any UOA events.

        Args:
            snapshot: Options chain snapshot with quotes
            adv_lookup: Optional mapping of symbol -> ADV for volume spike detection

        Returns:
            List of UOA events detected from this snapshot
        """
        events: list[UOAEvent] = []
        now = datetime.now(timezone.utc)

        # Update ADV cache if provided
        if adv_lookup:
            for symbol, adv in adv_lookup.items():
                self._adv_cache[symbol] = adv

        spot_price = snapshot.spot_price

        for quote in snapshot.quotes:
            symbol = quote.symbol

            # Shared rolling ADV (P9.16): when an ADVFetcher is wired, use its
            # rolling/seed baseline as the denominator so the snapshot path
            # tracks the same ADV state as the trade-fed detector instead of a
            # separate per-snapshot warmup baseline.
            if self._adv_fetcher is not None:
                shared_adv = self._adv_fetcher.get_adv(symbol)
                if shared_adv is not None:
                    self._adv_cache[symbol] = shared_adv

            # Initialize warmup state if needed
            if symbol not in self._warmup_state:
                self._warmup_state[symbol] = WarmupState()

            warmup = self._warmup_state[symbol]

            # Initialize or update volume state
            volume_state = self._volume_states.get(symbol)
            if volume_state is None:
                volume_state = SymbolVolumeState(symbol=symbol, last_volume=quote.volume)
                self._volume_states[symbol] = volume_state
                # First update - just record baseline, don't emit
                volume_state.last_update = now
                # Count this as first warmup snapshot
                warmup.snapshots_seen = 1
                warmup.cumulative_volume = quote.volume
                continue

            # Compute volume delta
            volume_delta = quote.volume - volume_state.last_volume
            if volume_delta < 0:
                # Volume reset (new session) or data issue - treat as new baseline
                volume_state.last_volume = quote.volume
                volume_state.cumulative_volume_delta = 0
                volume_state.last_update = now
                # Reset warmup on volume reset
                warmup.snapshots_seen = 1
                warmup.cumulative_volume = quote.volume
                warmup.warmup_complete = False
                continue

            # Track warmup progress if ADV not yet set
            if symbol not in self._adv_cache and not warmup.warmup_complete:
                warmup.snapshots_seen += 1
                warmup.cumulative_volume += volume_delta

                # Check if warmup is complete
                if warmup.snapshots_seen >= self._adv_warmup_snapshots:
                    # Average volume delta PER SNAPSHOT (per interval) over the
                    # warmup window. This is a per-interval baseline, not a daily
                    # ADV; downstream volume_vs_adv is therefore a per-interval
                    # multiple.
                    session_adv = warmup.cumulative_volume / warmup.snapshots_seen
                    self.set_adv(symbol, session_adv)
                    warmup.warmup_complete = True
                    logger.info(
                        "ADV baseline established for %s: %.1f contracts",
                        symbol,
                        session_adv,
                    )

                # Update state but don't emit events during warmup
                volume_state.last_volume = quote.volume
                volume_state.last_update = now
                continue

            # Check for volume spike if we have ADV data
            if volume_delta > 0 and symbol in self._adv_cache:
                volume_state.cumulative_volume_delta += volume_delta

                # Check if this symbol should trigger a volume spike
                event = self._check_volume_spike(quote, volume_state, now, spot_price)
                if event:
                    events.append(event)

            # Update state
            volume_state.last_volume = quote.volume
            volume_state.last_update = now

        self._last_snapshot_time = now
        return events

    def _check_volume_spike(
        self,
        quote: "OptionQuote",
        volume_state: SymbolVolumeState,
        timestamp: datetime,
        spot_price: float | None = None,
    ) -> UOAEvent | None:
        """Check if accumulated volume delta warrants a spike event.

        Uses a simple threshold: if cumulative delta exceeds the ADV
        threshold since last check, emit an event. Here "ADV" is the
        warmup-derived average per-snapshot (per-interval) volume-delta
        baseline, so volume_ratio / volume_vs_adv is a per-interval
        multiple rather than a multiple of daily volume.
        """
        adv = self._adv_cache.get(quote.symbol, 0.0)
        if adv <= 0:
            return None

        cfg = self._config.volume
        volume_ratio = volume_state.cumulative_volume_delta / adv

        if volume_ratio < cfg.low_multiplier:
            return None

        # Determine severity
        if volume_ratio >= cfg.extreme_multiplier:
            severity = Severity.EXTREME
        elif volume_ratio >= cfg.high_multiplier:
            severity = Severity.HIGH
        elif volume_ratio >= cfg.medium_multiplier:
            severity = Severity.MEDIUM
        else:
            severity = Severity.LOW

        # Calculate metrics
        dte = self._calculate_dte(quote.expiration)
        moneyness = self._classify_moneyness(
            delta=quote.delta,
            strike=quote.strike,
            spot_price=spot_price,
            is_call=quote.option_type.value == "CALL",
        )
        vol_oi_ratio = quote.volume / quote.open_interest if quote.open_interest > 0 else 0.0

        # Estimate premium
        mid = (quote.bid + quote.ask) / 2 if quote.bid > 0 and quote.ask > 0 else 0.0
        premium = mid * volume_state.cumulative_volume_delta * 100

        # Capture volume before resetting
        captured_volume = volume_state.cumulative_volume_delta

        # Reset cumulative delta after emitting
        volume_state.cumulative_volume_delta = 0

        option_side = OptionSide.CALL if quote.option_type.value == "CALL" else OptionSide.PUT

        return UOAEvent(
            timestamp=timestamp,
            symbol=quote.symbol,
            underlying=quote.underlying,
            strike=quote.strike,
            expiry=quote.expiration,
            option_type=option_side,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=captured_volume,
            open_interest=quote.open_interest,
            volume_oi_ratio=vol_oi_ratio,
            volume_vs_adv=volume_ratio,
            delta=abs(quote.delta) if quote.delta else 0.0,
            premium=premium,
            trade_side=TradeSide.UNKNOWN,  # Cannot infer from snapshots
            dte=dte,
            moneyness=moneyness,
            severity=severity,
        )

    def _classify_moneyness(
        self,
        delta: float | None,
        strike: float | None = None,
        spot_price: float | None = None,
        is_call: bool = True,
    ) -> Moneyness:
        """Classify moneyness from delta, falling back to strike/spot comparison.

        When delta is available, uses delta thresholds from config.
        When delta is None (e.g., Rithmic doesn't provide it), uses
        strike vs spot price to determine moneyness.
        """
        if delta is not None:
            abs_delta = abs(delta)
            cfg = self._config.moneyness

            if abs_delta >= cfg.atm_delta_max:
                return Moneyness.ITM
            if abs_delta >= cfg.atm_delta_min:
                return Moneyness.ATM
            return Moneyness.OTM

        # Fallback: use strike vs spot price
        if strike is not None and spot_price is not None and spot_price > 0:
            ratio = strike / spot_price
            if is_call:
                if ratio > 1.03:
                    return Moneyness.OTM
                if ratio < 0.97:
                    return Moneyness.ITM
                return Moneyness.ATM
            # For puts: higher strike = ITM, lower strike = OTM
            if ratio < 0.97:
                return Moneyness.OTM
            if ratio > 1.03:
                return Moneyness.ITM
            return Moneyness.ATM

        # True fallback — no information available
        return Moneyness.ATM

    def _calculate_dte(self, expiry: datetime) -> int:
        """Calculate days to expiration."""
        now = datetime.now(timezone.utc)
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)
        delta = expiry - now
        return max(0, delta.days)

    def reset(self) -> None:
        """Reset all tracked state."""
        self._volume_states.clear()
        self._adv_cache.clear()
        self._warmup_state.clear()
        self._last_snapshot_time = None

    @property
    def config(self) -> UOAConfig:
        """Access the configuration."""
        return self._config

    def get_supported_signals(self) -> list[str]:
        """Return list of signal types supported by this adapter."""
        return ["VOLUME_SPIKE"]

    def get_unsupported_signals(self) -> list[str]:
        """Return list of signal types NOT supported due to data limitations."""
        return ["BLOCK_TRADE", "SHORT_DATED_OTM", "SKEW_SHIFT"]
