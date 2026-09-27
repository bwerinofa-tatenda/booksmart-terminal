"""UOA (Unusual Options Activity) detector implementation."""

from __future__ import annotations

import logging
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from ..trading_dte import trading_dte
from .config import DEFAULT_UOA_CONFIG, UOAConfig
from .types import (
    Moneyness,
    OptionSide,
    OptionTrade,
    Severity,
    TradeSide,
    UOAEvent,
    UOASignalType,
    UOASummary,
)

if TYPE_CHECKING:
    from ..types import OptionQuote

logger = logging.getLogger(__name__)


# Replayed-print guard (#133/D143). A re-subscription republishes a symbol's
# most recent print, so one trade reaches the detector many times.
#
# Sized from the tape, not guessed: over 2026-07-22..29 the busiest single hour
# was 23,591 option prints for ES (GC 10,612, NQ 7,983), and a print stays a
# symbol's "most recent" -- i.e. replayable -- for a median of 279 s and a p95
# of 4,826 s. 50,000 keys therefore covers >2 h even at ES's peak hour and far
# longer at typical rates, which clears that p95. It is also the cap the feed's
# event queue already uses, so there is one number to reason about.
#
# Overflow evicts oldest-first and so fails OPEN: a forgotten print is processed
# again, which is merely today's behaviour, rather than dropped forever.
_SEEN_TRADES_MAX = 50_000

# Volume-spike severity tiers (ordered) for the storm latch and conviction bump.
_SEVERITY_ORDER = [Severity.LOW, Severity.MEDIUM, Severity.HIGH, Severity.EXTREME]
_SEVERITY_TIER = {sev: i + 1 for i, sev in enumerate(_SEVERITY_ORDER)}


def _bump_severity(severity: Severity) -> Severity:
    """Return the next-higher severity, clamped at EXTREME."""
    idx = min(_SEVERITY_ORDER.index(severity) + 1, len(_SEVERITY_ORDER) - 1)
    return _SEVERITY_ORDER[idx]


@dataclass
class SymbolState:
    """Internal state for a single option symbol."""

    symbol: str
    underlying: str
    strike: float
    expiry: datetime
    option_type: OptionSide
    session_volume: int = 0
    session_premium: float = 0.0
    open_interest: int = 0
    adv: float = 0.0
    last_quote_time: datetime | None = None
    delta: float | None = None
    bid: float = 0.0
    ask: float = 0.0
    underlying_price: float | None = None
    trades: list[OptionTrade] = field(default_factory=list)
    # Volume-spike storm latch: last emitted spike tier + volume/ADV multiple.
    last_spike_tier: int = 0
    last_spike_mult: float = 0.0


class UOADetector:
    """Detects unusual options activity from trade and quote data.

    Volume spikes (vs ADV), block trades, short-dated OTM activity and IV
    skew shifts. Feed it via ``set_adv``, then ``process_quote_update`` and
    ``process_trade`` (which returns an event or ``None``) as data arrives;
    ``get_session_summary`` at session end.
    """

    def __init__(self, config: UOAConfig | None = None, adv_fetcher=None):
        self._config = config or DEFAULT_UOA_CONFIG
        self._symbol_states: dict[str, SymbolState] = {}
        self._events: list[UOAEvent] = []
        self._adv_cache: dict[str, float] = {}
        self._adv_fetcher = adv_fetcher  # ADVFetcher (optional, for auto-seeding)
        self._session_start: datetime | None = None
        # Engine-computed per-symbol deltas pushed in between pipeline runs.
        self._greeks_delta: dict[str, float] = {}
        # Engine-pushed per-symbol open interest (live trades carry none), so the
        # volume/OI dimension has a real denominator.
        self._oi_by_symbol: dict[str, int] = {}
        # Per-(ts, symbol, signal_type) sequence so events colliding at the same
        # instant persist as distinct rows (uoa_events PK carries event_seq).
        self._event_seq_counter: dict[tuple, int] = defaultdict(int)
        # Tape prints already seen, oldest first (#133). Bounded; see
        # _SEEN_TRADES_MAX.
        self._seen_trades: OrderedDict[tuple[str, int, float], None] = OrderedDict()
        self._replayed_trades_declined = 0

    @property
    def config(self) -> UOAConfig:
        """Current configuration."""
        return self._config

    @property
    def replayed_trades_declined(self) -> int:
        """Prints declined this session as republished copies (#133).

        Exposed because a suppression nothing can count is the failure mode
        this codebase has already paid for twice (D141's discarded overflow
        counter, #121's traceless window flush). Nothing exports it to
        ``system_metrics`` yet.
        """
        return self._replayed_trades_declined

    def set_adv(self, symbol: str, adv: float) -> None:
        """Set ADV baseline for a symbol."""
        self._adv_cache[symbol] = adv
        if symbol in self._symbol_states:
            self._symbol_states[symbol].adv = adv

    def update_greeks(self, deltas: dict[str, float]) -> None:
        """Store engine-computed per-symbol deltas for moneyness resolution.

        Called by the options engine's greeks sink after each full pipeline
        run so live trades (which carry delta=None) can still be classified
        by real delta instead of the coarse strike/spot fallback.
        """
        self._greeks_delta = dict(deltas)

    def update_open_interest(self, oi_by_symbol: dict[str, int]) -> None:
        """Store engine-computed per-symbol open interest.

        Called by the options engine's OI sink after each full pipeline run.
        Live option trades carry no OI, so without this the volume/OI dimension
        (:meth:`check_volume_spike`) has a zero denominator and stays dead. The
        map both seeds newly-created states and refreshes existing ones so
        ``vol_oi_ratio`` computes naturally.
        """
        self._oi_by_symbol = dict(oi_by_symbol)
        # Refresh EVERY tracked state from the new map — including symbols that
        # fell out of the chain entirely (get -> 0). Iterating only the incoming
        # map would leave a dropped symbol's stale positive denominator in place
        # and vol_oi_ratio would never recover. _oi_by_symbol is retained for
        # seeding states created after this refresh.
        for symbol, state in self._symbol_states.items():
            state.open_interest = int(oi_by_symbol.get(symbol, 0) or 0)

    def _effective_delta(self, symbol: str, explicit_delta: float | None) -> float | None:
        """Resolve an effective delta: explicit trade/state delta, else pushed map."""
        if explicit_delta is not None:
            return explicit_delta
        return self._greeks_delta.get(symbol)

    def get_session_volumes(self) -> dict[str, int]:
        """Return {symbol: session_volume} for all tracked symbols.

        Used at end-of-day to feed into ADVFetcher.record_session_volumes()
        for the rolling 5-day ADV baseline.
        """
        return {
            sym: state.session_volume
            for sym, state in self._symbol_states.items()
            if state.session_volume > 0
        }

    def reset_session(self) -> None:
        """Reset session state for new trading day."""
        self._events.clear()
        self._event_seq_counter.clear()
        # Tape ids embed an absolute epoch second, so yesterday's cannot recur;
        # clearing reclaims the memory (#133).
        self._seen_trades.clear()
        self._replayed_trades_declined = 0
        self._session_start = datetime.now(timezone.utc)
        for state in self._symbol_states.values():
            state.session_volume = 0
            state.session_premium = 0.0
            state.trades.clear()
            state.last_spike_tier = 0
            state.last_spike_mult = 0.0

        # Re-seed each tracked symbol's ADV so day N+1 picks up the new
        # rolling baseline (or the seed) instead of the stale latched value.
        if self._adv_fetcher is not None:
            for sym, state in self._symbol_states.items():
                new_adv = self._adv_fetcher.seed_symbol(sym)
                state.adv = new_adv
                self._adv_cache[sym] = new_adv

        # _symbol_states is never pruned: the loops above clear each state's
        # fields and no branch anywhere deletes a key, so the dict only grows
        # for the life of the process. That is deliberate (D236 item 7 sized it
        # and ruled record-don't-fix), but it was also unobservable, so the
        # sizing had to be done by a database proxy over distinct traded
        # symbols instead of by reading the dict. This fires once per daily
        # rollover, when the day's peak has been reached; successive lines in
        # one container's log are the growth curve.
        logger.info("UOA session reset: tracked_symbols=%d", len(self._symbol_states))

    def process_quote_update(self, quote: OptionQuote) -> None:
        """Update internal state from quote data.

        Args:
            quote: Option quote with bid/ask, volume, OI, delta
        """
        symbol = quote.symbol
        option_type = OptionSide.CALL if quote.option_type.value == "CALL" else OptionSide.PUT

        if symbol not in self._symbol_states:
            adv = self._adv_cache.get(symbol, 0.0)
            if adv == 0.0 and self._adv_fetcher is not None:
                adv = self._adv_fetcher.seed_symbol(symbol)
                self._adv_cache[symbol] = adv
            self._symbol_states[symbol] = SymbolState(
                symbol=symbol,
                underlying=quote.underlying,
                strike=quote.strike,
                expiry=quote.expiration,
                option_type=option_type,
                adv=adv,
            )

        state = self._symbol_states[symbol]
        # TODO: quote.volume may be exchange session cumulative volume, while process_trade
        # increments session_volume. Verify we are not mixing cumulative and incremental paths.
        state.session_volume = quote.volume
        state.open_interest = quote.open_interest
        state.bid = quote.bid
        state.ask = quote.ask
        state.last_quote_time = quote.timestamp
        if quote.delta is not None:
            state.delta = quote.delta

    def process_trade(self, trade: OptionTrade) -> list[UOAEvent]:
        """Process a single trade and check for UOA signals.

        A trade can trip several checks at once (e.g. a block that is also
        short-dated OTM), so every check runs and all hits are returned; the
        old first-match early return dropped that downstream context.

        Args:
            trade: Option trade to process

        Returns:
            List of UOA events detected (empty when nothing tripped).
        """
        # #133. A re-subscription republishes the symbol's most recent print, so
        # this can be a copy of a trade already counted. Decline it BEFORE the
        # state mutation below: session_volume and session_premium accumulate
        # ahead of every check, so a replay inflated the volume-spike numerator
        # as well as duplicating the row.
        #
        # Identity is the tape id PLUS size and price. The id alone is
        # ``symbol:ssboe:usecs``, which two genuinely distinct fills of one
        # option in the same microsecond share -- CME reports that routinely --
        # and the detector, unlike the options_trades primary key, holds the
        # whole trade and can afford to be stricter. A republished copy carries
        # identical size and price, so nothing that is really a replay escapes.
        #
        # No id means the snapshot adapter or a pre-2026-07-08 row: fail open.
        if trade.source_trade_id is not None:
            seen_key = (trade.source_trade_id, trade.size, trade.price)
            if seen_key in self._seen_trades:
                self._replayed_trades_declined += 1
                logger.debug(
                    "Declined republished option print %s (size=%s price=%s)",
                    trade.source_trade_id,
                    trade.size,
                    trade.price,
                )
                return []
            self._seen_trades[seen_key] = None
            if len(self._seen_trades) > _SEEN_TRADES_MAX:
                self._seen_trades.popitem(last=False)

        if self._session_start is None:
            self._session_start = datetime.now(timezone.utc)

        symbol = trade.symbol

        # Initialize state if needed
        if symbol not in self._symbol_states:
            adv = self._adv_cache.get(symbol, 0.0)
            if adv == 0.0 and self._adv_fetcher is not None:
                adv = self._adv_fetcher.seed_symbol(symbol)
                self._adv_cache[symbol] = adv
            self._symbol_states[symbol] = SymbolState(
                symbol=symbol,
                underlying=trade.underlying,
                strike=trade.strike,
                expiry=trade.expiry,
                option_type=trade.option_type,
                adv=adv,
                open_interest=self._oi_by_symbol.get(symbol, 0),
            )

        state = self._symbol_states[symbol]
        # Refresh the resolved expiry when a later trade (e.g. after discovery
        # replaces the heuristic) carries a more accurate one.
        if trade.expiry is not None and state.expiry != trade.expiry:
            state.expiry = trade.expiry
        state.session_volume += trade.size
        state.trades.append(trade)
        state.session_premium += trade.premium
        if trade.underlying_price is not None:
            state.underlying_price = trade.underlying_price

        if trade.delta is not None:
            state.delta = trade.delta
        if trade.bid is not None:
            state.bid = trade.bid
        if trade.ask is not None:
            state.ask = trade.ask

        # Evaluate every check; collect all hits (block + short-dated + spike).
        events: list[UOAEvent] = []
        for candidate in (
            self.check_block_trade(trade),
            self.check_short_dated_otm(trade),
            self.check_volume_spike(symbol),
        ):
            if candidate is not None:
                events.append(candidate)

        for event in events:
            event.source_trade_id = trade.source_trade_id
            key = (event.timestamp, event.symbol, event.signal_type)
            event.event_seq = self._event_seq_counter[key]
            self._event_seq_counter[key] += 1
            self._events.append(event)
        return events

    def check_volume_spike(self, symbol: str) -> UOAEvent | None:
        """Check if symbol has unusual volume vs ADV.

        Args:
            symbol: Option symbol to check

        Returns:
            UOAEvent if volume spike detected, None otherwise
        """
        state = self._symbol_states.get(symbol)
        if not state or state.adv <= 0:
            return None

        # TODO: this is session-to-date volume vs daily ADV. Early in the session, the
        # same ratio may mean something different than late NY; consider time-of-day ADV.
        volume_ratio = state.session_volume / state.adv
        cfg = self._config.volume

        # Determine severity
        if volume_ratio < cfg.low_multiplier:
            return None

        severity = self._classify_volume_severity(volume_ratio)
        tier = _SEVERITY_TIER[severity]

        # Storm latch: session-to-date volume only grows, so an unchanged spike
        # would re-fire on every subsequent print. Emit only when the spike
        # escalates a tier OR its volume/ADV multiple has advanced materially
        # (>= +0.5x) since the last emission for this symbol.
        if not (tier > state.last_spike_tier or volume_ratio >= state.last_spike_mult + 0.5):
            return None

        # Calculate metrics
        dte = self._calculate_dte(state.expiry)
        effective_delta = self._effective_delta(symbol, state.delta)
        moneyness = self._classify_moneyness(
            effective_delta,
            state.strike,
            state.underlying_price,
            state.option_type == OptionSide.CALL,
        )
        vol_oi_ratio: float | None = (
            state.session_volume / state.open_interest if state.open_interest > 0 else None
        )

        # OI dimension: a high volume/OI ratio means fresh positioning (not
        # rolls) — bump conviction one tier (single clamp at EXTREME).
        if vol_oi_ratio is not None and vol_oi_ratio > self._config.volume_oi_ratio_threshold:
            severity = _bump_severity(severity)

        # Latch the volume tier + multiple that fired (pre-OI-bump).
        state.last_spike_tier = tier
        state.last_spike_mult = volume_ratio

        # Premium is the sum of actual execution premiums for this session.
        premium = state.session_premium

        return UOAEvent(
            timestamp=datetime.now(timezone.utc),
            symbol=symbol,
            underlying=state.underlying,
            strike=state.strike,
            expiry=state.expiry,
            option_type=state.option_type,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=state.session_volume,
            session_volume=state.session_volume,
            open_interest=state.open_interest,
            volume_oi_ratio=vol_oi_ratio,
            volume_vs_adv=volume_ratio,
            delta=abs(effective_delta) if effective_delta is not None else 0.0,
            premium=premium,
            trade_side=TradeSide.UNKNOWN,
            dte=dte,
            moneyness=moneyness,
            severity=severity,
        )

    def check_block_trade(self, trade: OptionTrade) -> UOAEvent | None:
        """Check if trade qualifies as a block trade.

        Args:
            trade: Single trade to check

        Returns:
            UOAEvent if block trade detected, None otherwise
        """
        cfg = self._config.block

        # Premium-only gate.
        # TODO: block threshold is static across expiry/moneyness. A weekly OTM print and a
        # liquid near-ATM print at the same premium may not deserve the same severity.
        if trade.premium < cfg.min_premium_usd:
            return None

        # Determine severity (premium-only ladder; floor is MEDIUM for blocks)
        if trade.premium >= cfg.extreme_premium_usd:
            severity = Severity.EXTREME
        elif trade.premium >= cfg.min_premium_usd * 5:
            severity = Severity.HIGH
        else:
            severity = Severity.MEDIUM

        # Rolling premium-ADV conviction: a print worth >=5x the symbol's rolling
        # session-premium baseline bumps severity one tier (single clamp).
        if self._adv_fetcher is not None:
            premium_adv = self._adv_fetcher._rolling_premium_adv(trade.symbol)
            if premium_adv and premium_adv > 0 and trade.premium / premium_adv >= 5:
                severity = _bump_severity(severity)

        state = self._symbol_states.get(trade.symbol)
        dte = self._calculate_dte(trade.expiry)
        effective_delta = self._effective_delta(
            trade.symbol, trade.delta if trade.delta is not None else (state.delta if state else None)
        )
        moneyness = self._classify_moneyness(
            effective_delta,
            trade.strike,
            trade.underlying_price,
            trade.option_type == OptionSide.CALL,
        )

        vol_oi_ratio: float | None = None
        volume_vs_adv = 0.0
        if state:
            if state.open_interest > 0:
                vol_oi_ratio = state.session_volume / state.open_interest
            if state.adv > 0:
                volume_vs_adv = state.session_volume / state.adv

        return UOAEvent(
            timestamp=trade.timestamp,
            symbol=trade.symbol,
            underlying=trade.underlying,
            strike=trade.strike,
            expiry=trade.expiry,
            option_type=trade.option_type,
            signal_type=UOASignalType.BLOCK_TRADE,
            volume=trade.size,
            session_volume=state.session_volume if state else None,
            open_interest=state.open_interest if state else 0,
            volume_oi_ratio=vol_oi_ratio,
            volume_vs_adv=volume_vs_adv,
            delta=abs(effective_delta) if effective_delta is not None else 0.0,
            premium=trade.premium,
            trade_side=trade.trade_side,
            dte=dte,
            moneyness=moneyness,
            severity=severity,
        )

    def check_short_dated_otm(self, trade: OptionTrade) -> UOAEvent | None:
        """Check for short-dated OTM activity.

        Args:
            trade: Trade to check

        Returns:
            UOAEvent if short-dated OTM detected, None otherwise
        """
        cfg = self._config.short_dated
        dte = self._calculate_dte(trade.expiry)

        if dte > cfg.max_dte:
            return None

        # OTM gate. When delta is known (from the trade or the pushed engine map),
        # use it directly. When no delta is available anywhere, fall back to
        # strike-vs-spot using the trade's underlying price (same +/-3% bands as the
        # snapshot adapter). Without either, OTM cannot be confirmed -- emit nothing.
        effective_delta = self._effective_delta(trade.symbol, trade.delta)
        if effective_delta is not None:
            if abs(effective_delta) > cfg.max_delta:
                return None
        elif trade.underlying_price is not None and trade.underlying_price > 0:
            ratio = trade.strike / trade.underlying_price
            if trade.option_type == OptionSide.CALL:
                is_otm = ratio > 1.03
            else:
                is_otm = ratio < 0.97
            if not is_otm:
                return None
        else:
            return None

        # Must be meaningful size
        if trade.size < cfg.min_contracts:
            return None

        state = self._symbol_states.get(trade.symbol)

        vol_oi_ratio: float | None = None
        volume_vs_adv = 0.0
        if state:
            if state.open_interest > 0:
                vol_oi_ratio = state.session_volume / state.open_interest
            if state.adv > 0:
                volume_vs_adv = state.session_volume / state.adv

        # Four levels on the product's own premium scale, the way VOLUME_SPIKE
        # spreads over four (D-B5a). Absolute USD, not the rolling baseline, which
        # is warm for under a third of short-dated symbol-days (D-B5b).
        if trade.premium >= cfg.extreme_premium_usd:
            severity = Severity.EXTREME
        elif trade.premium >= cfg.high_premium_usd:
            severity = Severity.HIGH
        elif trade.premium >= cfg.medium_premium_usd:
            severity = Severity.MEDIUM
        else:
            severity = Severity.LOW

        # Rolling premium-ADV conviction, the single clamp block trades apply.
        if self._adv_fetcher is not None:
            premium_adv = self._adv_fetcher._rolling_premium_adv(trade.symbol)
            if premium_adv and premium_adv > 0 and trade.premium / premium_adv >= 5:
                severity = _bump_severity(severity)

        return UOAEvent(
            timestamp=trade.timestamp,
            symbol=trade.symbol,
            underlying=trade.underlying,
            strike=trade.strike,
            expiry=trade.expiry,
            option_type=trade.option_type,
            signal_type=UOASignalType.SHORT_DATED_OTM,
            volume=trade.size,
            session_volume=state.session_volume if state else None,
            open_interest=state.open_interest if state else 0,
            volume_oi_ratio=vol_oi_ratio,
            volume_vs_adv=volume_vs_adv,
            delta=abs(effective_delta) if effective_delta is not None else 0.0,
            premium=trade.premium,
            trade_side=trade.trade_side,
            dte=dte,
            moneyness=Moneyness.OTM,
            severity=severity,
        )

    def get_session_summary(self) -> UOASummary:
        """Generate session summary of UOA events.

        Returns:
            UOASummary with aggregated statistics
        """
        now = datetime.now(timezone.utc)

        # Count by type and severity
        by_type: dict[UOASignalType, int] = defaultdict(int)
        by_severity: dict[Severity, int] = defaultdict(int)

        net_call_premium = 0.0
        net_put_premium = 0.0
        call_volume = 0
        put_volume = 0
        largest_block: UOAEvent | None = None

        for event in self._events:
            by_type[event.signal_type] += 1
            by_severity[event.severity] += 1

            # Track premium by side
            premium_sign = 1.0 if event.trade_side == TradeSide.BUY else -1.0
            if event.trade_side == TradeSide.UNKNOWN:
                premium_sign = 0.0

            if event.option_type == OptionSide.CALL:
                net_call_premium += event.premium * premium_sign
                call_volume += event.volume
            else:
                net_put_premium += event.premium * premium_sign
                put_volume += event.volume

            # Track largest block
            if event.signal_type == UOASignalType.BLOCK_TRADE:
                if largest_block is None or event.premium > largest_block.premium:
                    largest_block = event

        # Sort events by severity then premium for top events
        severity_order = {
            Severity.EXTREME: 0,
            Severity.HIGH: 1,
            Severity.MEDIUM: 2,
            Severity.LOW: 3,
        }
        sorted_events = sorted(
            self._events,
            key=lambda e: (severity_order[e.severity], -e.premium),
        )
        top_events = sorted_events[: self._config.top_events_limit]

        # Calculate call/put ratio
        call_put_ratio = call_volume / put_volume if put_volume > 0 else float("inf")

        # Get underlying from first event or empty
        underlying = self._events[0].underlying if self._events else ""

        return UOASummary(
            timestamp=now,
            underlying=underlying,
            total_events=len(self._events),
            events_by_type=dict(by_type),
            events_by_severity=dict(by_severity),
            top_events=top_events,
            net_call_premium=net_call_premium,
            net_put_premium=net_put_premium,
            call_put_ratio=call_put_ratio,
            largest_block=largest_block,
        )

    def _classify_volume_severity(self, volume_ratio: float) -> Severity:
        """Classify severity based on volume vs ADV ratio."""
        cfg = self._config.volume

        if volume_ratio >= cfg.extreme_multiplier:
            return Severity.EXTREME
        if volume_ratio >= cfg.high_multiplier:
            return Severity.HIGH
        if volume_ratio >= cfg.medium_multiplier:
            return Severity.MEDIUM
        return Severity.LOW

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
        """Calendar days to expiration (delegates to the shared helper)."""
        return trading_dte(expiry)
