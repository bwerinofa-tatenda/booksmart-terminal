"""Decoded feed adapter and dormant match-event assembler for iceberg processing."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_EVEN, Decimal

from ....core.types import Side
from ..types import (
    AggressorSide,
    MatchEvent,
    OrderAction,
    OrderActionType,
    SequenceGapReason,
    SequenceGapSignal,
)


@dataclass(frozen=True)
class RawBookUpdate:
    instrument: str
    timestamp_ns: int
    order_id: int
    side: Side | None
    price: Decimal
    volume: int
    rpt_seq: int
    update_type: str | int
    match_event_indicator: int | None = None
    event_id: int | None = None


@dataclass(frozen=True)
class RawTradeUpdate:
    instrument: str
    timestamp_ns: int
    order_id: int
    affected_order_id: int | None
    side: Side | None
    aggressor_side: AggressorSide
    price: Decimal
    volume: int
    rpt_seq: int
    md_trade_entry_id: int | None = None
    match_event_indicator: int | None = None
    event_id: int | None = None


class DecodedFeedAdapter:
    """Normalises mapping-like or object-like decoded payloads into raw update dataclasses."""

    def __init__(self, *, tick_size: float | Decimal | None = None) -> None:
        self._tick_size = Decimal(str(tick_size)) if tick_size is not None else None

    def decode(self, payload: object) -> tuple[str, RawBookUpdate | RawTradeUpdate]:
        if self._has(payload, "update_type", "order_update_action", "action"):
            return "book", self.decode_book_update(payload)
        if self._has(payload, "transaction_type", "aggressor_side", "last_qty"):
            return "trade", self.decode_trade_update(payload)
        raise ValueError("Unable to classify decoded payload as book or trade update.")

    def decode_book_update(self, payload: object) -> RawBookUpdate:
        return RawBookUpdate(
            instrument=self._read_str(payload, "instrument", "symbol", "security_id", "contract"),
            timestamp_ns=self._extract_timestamp_ns(payload),
            order_id=self._read_int(payload, "exchange_order_id", "order_id"),
            side=self._extract_side(payload),
            price=self._extract_price(payload),
            volume=self._extract_volume(payload),
            rpt_seq=self._read_int(payload, "rpt_seq", "sequence_number", default=0),
            update_type=self._read(payload, "update_type", "order_update_action", "action"),
            match_event_indicator=self._read_int(
                payload,
                "match_event_indicator",
                "event_indicator",
                "matchEventIndicator",
                default=None,
            ),
            event_id=self._read_int(payload, "event_id", default=None),
        )

    def decode_trade_update(self, payload: object) -> RawTradeUpdate:
        return RawTradeUpdate(
            instrument=self._read_str(payload, "instrument", "symbol", "security_id", "contract"),
            timestamp_ns=self._extract_timestamp_ns(payload),
            order_id=self._read_int(payload, "order_id", "aggressor_order_id"),
            affected_order_id=self._read_int(
                payload,
                "affected_order_id",
                "passive_order_id",
                "target_order_id",
                default=None,
            ),
            side=self._extract_trade_side(payload),
            aggressor_side=self._extract_aggressor_side(payload),
            price=self._extract_price(payload),
            volume=self._read_int(payload, "last_qty", "trade_qty", "volume"),
            rpt_seq=self._read_int(payload, "rpt_seq", "sequence_number", default=0),
            md_trade_entry_id=self._read_int(payload, "md_trade_entry_id", "trade_entry_id", default=None),
            match_event_indicator=self._read_int(
                payload,
                "match_event_indicator",
                "event_indicator",
                "matchEventIndicator",
                default=None,
            ),
            event_id=self._read_int(payload, "event_id", default=None),
        )

    def _extract_timestamp_ns(self, payload: object) -> int:
        direct = self._read_int(payload, "timestamp_ns", default=None)
        if direct is not None:
            if direct < 0:
                raise ValueError("timestamp_ns must be non-negative")
            return direct

        ssboe = self._read_int(payload, "ssboe", "source_ssboe", default=None)
        if ssboe is None:
            raise ValueError("Missing timestamp fields: timestamp_ns or ssboe/source_ssboe required")

        nsecs = self._read_int(payload, "nsecs", "source_nsecs", default=None)
        if nsecs is not None:
            return (int(ssboe) * 1_000_000_000) + int(nsecs)

        usecs = self._read_int(payload, "usecs", "source_usecs", default=None)
        if usecs is not None:
            return (int(ssboe) * 1_000_000_000) + (int(usecs) * 1_000)

        raise ValueError("Missing sub-second timestamp fields: nsecs/source_nsecs or usecs/source_usecs")

    def _extract_price(self, payload: object) -> Decimal:
        raw_price = self._read(payload, "price", "md_entry_px", "last_price")
        price = Decimal(str(raw_price))
        if self._tick_size is None:
            return price
        return price.quantize(self._tick_size, rounding=ROUND_HALF_EVEN)

    def _extract_volume(self, payload: object) -> int:
        volume = self._read_int(payload, "volume", "size", "display_qty", "md_display_qty")
        if volume < 0:
            raise ValueError("Volume must be non-negative")
        return volume

    def _extract_side(self, payload: object) -> Side | None:
        value = self._read(payload, "side", "transaction_type", "md_entry_type", default=None)
        if value is None:
            return None
        return _parse_side(value)

    def _extract_trade_side(self, payload: object) -> Side | None:
        value = self._read(payload, "transaction_type", "side", default=None)
        if value is None:
            return None
        return _parse_side(value)

    def _extract_aggressor_side(self, payload: object) -> AggressorSide:
        value = self._read(payload, "aggressor_side", "aggressor", default=None)
        if value is None:
            return AggressorSide.NONE
        text = str(value).strip().upper()
        if text in {"NONE", "0"}:
            return AggressorSide.NONE
        if text in {"BID", "BUY", "B", "1"}:
            return AggressorSide.BID
        if text in {"ASK", "SELL", "S", "2"}:
            return AggressorSide.ASK
        return AggressorSide.NONE

    def _read(self, payload: object, *keys: str, default=None):
        if isinstance(payload, Mapping):
            for key in keys:
                if key in payload:
                    return payload[key]
            return default

        for key in keys:
            if hasattr(payload, key):
                return getattr(payload, key)
        return default

    def _read_str(self, payload: object, *keys: str) -> str:
        value = self._read(payload, *keys, default=None)
        if value is None:
            raise ValueError(f"Missing required string field in any of {keys!r}")
        return str(value)

    def _read_int(self, payload: object, *keys: str, default=None) -> int | None:
        value = self._read(payload, *keys, default=default)
        if value is None:
            return default
        return int(value)

    def _has(self, payload: object, *keys: str) -> bool:
        if isinstance(payload, Mapping):
            return any(key in payload for key in keys)
        return any(hasattr(payload, key) for key in keys)


class SequenceGapDetector:
    """Tracks forward sequence gaps by instrument."""

    def __init__(self) -> None:
        self._last_rpt_seq_by_instrument: dict[str, int] = {}

    def reset(self) -> None:
        self._last_rpt_seq_by_instrument.clear()

    def detect(self, instrument: str, rpt_seq: int, timestamp_ns: int) -> SequenceGapSignal | None:
        last = self._last_rpt_seq_by_instrument.get(instrument)
        if last is None:
            self._last_rpt_seq_by_instrument[instrument] = rpt_seq
            return None

        expected = last + 1
        if rpt_seq == expected:
            self._last_rpt_seq_by_instrument[instrument] = rpt_seq
            return None

        if rpt_seq > expected:
            self._last_rpt_seq_by_instrument[instrument] = rpt_seq
            return SequenceGapSignal(
                instrument=instrument,
                start_rpt_seq=expected,
                end_rpt_seq=rpt_seq - 1,
                observed_rpt_seq=rpt_seq,
                timestamp_ns=timestamp_ns,
                reason=SequenceGapReason.FORWARD_GAP,
            )

        return SequenceGapSignal(
            instrument=instrument,
            start_rpt_seq=expected,
            end_rpt_seq=expected,
            observed_rpt_seq=rpt_seq,
            timestamp_ns=timestamp_ns,
            reason=SequenceGapReason.DUPLICATE_OR_OUT_OF_ORDER,
        )


class OrderIDSideMap:
    """Tracks the latest known side for each resting order id."""

    def __init__(self) -> None:
        self._sides: dict[int, Side] = {}

    def reset(self) -> None:
        self._sides.clear()

    def remember(self, order_id: int, side: Side | None) -> None:
        if side is None:
            return
        self._sides[order_id] = side

    def remove(self, order_id: int) -> None:
        self._sides.pop(order_id, None)

    def resolve(self, order_id: int | None) -> Side | None:
        if order_id is None:
            return None
        return self._sides.get(order_id)


class AggressorPassivePairer:
    """Builds trade `OrderAction` rows with optional passive attribution."""

    def pair(
        self,
        trade: RawTradeUpdate,
        *,
        event_id: int,
        fallback_side: Side | None = None,
    ) -> tuple[OrderAction, ...]:
        side = trade.side or fallback_side
        if side is None and trade.aggressor_side == AggressorSide.BID:
            side = Side.BUY
        if side is None and trade.aggressor_side == AggressorSide.ASK:
            side = Side.SELL

        action = OrderAction(
            timestamp_ns=trade.timestamp_ns,
            order_id=trade.order_id,
            side=side,
            action=OrderActionType.TRADE,
            price=trade.price,
            volume=trade.volume,
            affected_order_id=trade.affected_order_id,
            aggressor_side=trade.aggressor_side,
            md_trade_entry_id=trade.md_trade_entry_id,
            rpt_seq=trade.rpt_seq,
            event_id=event_id,
        )
        return (action,)


class TradeSummaryAccumulator:
    """Placeholder trade accumulator for degraded mode without CME packet boundaries."""

    def accumulate(self, trade: RawTradeUpdate) -> tuple[RawTradeUpdate, ...]:
        return (trade,)


class MatchEventFlushController:
    """Buffers `OrderAction` rows until an event boundary is observed."""

    def __init__(
        self,
        *,
        is_last_indicator: Callable[[int], bool] | None = None,
    ) -> None:
        self._pending: dict[str, list[OrderAction]] = {}
        self._last_indicator = is_last_indicator or self._default_is_last_indicator

    def ingest(
        self,
        instrument: str,
        action: OrderAction,
        *,
        match_event_indicator: int | None,
    ) -> list[tuple[str, tuple[OrderAction, ...], int]]:
        pending = self._pending.setdefault(instrument, [])
        pending.append(action)

        if match_event_indicator is None:
            actions = tuple(pending)
            pending.clear()
            return [(instrument, actions, 0)]

        if self._last_indicator(int(match_event_indicator)):
            actions = tuple(pending)
            pending.clear()
            return [(instrument, actions, int(match_event_indicator))]

        return []

    def flush(self) -> list[tuple[str, tuple[OrderAction, ...], int]]:
        ready: list[tuple[str, tuple[OrderAction, ...], int]] = []
        for instrument, actions in list(self._pending.items()):
            if not actions:
                continue
            ready.append((instrument, tuple(actions), 0))
            actions.clear()
        return ready

    def reset(self) -> None:
        self._pending.clear()

    def drop(self, instrument: str) -> None:
        # Discard buffered in-flight actions for an instrument without emitting a
        # partial MatchEvent (used on sequence-gap invalidation).
        self._pending.pop(instrument, None)

    @staticmethod
    def _default_is_last_indicator(indicator: int) -> bool:
        return bool(indicator & 0b1000_0000) or indicator in {1, 255, -1}


class MatchEventAssembler:
    """Transforms decoded book/trade payloads into dormant `MatchEvent` objects."""

    def __init__(
        self,
        *,
        adapter: DecodedFeedAdapter | None = None,
        sequence_gap_detector: SequenceGapDetector | None = None,
        side_map: OrderIDSideMap | None = None,
        pairer: AggressorPassivePairer | None = None,
        trade_accumulator: TradeSummaryAccumulator | None = None,
        flush_controller: MatchEventFlushController | None = None,
    ) -> None:
        self._adapter = adapter or DecodedFeedAdapter()
        self._sequence_gap_detector = sequence_gap_detector or SequenceGapDetector()
        self._side_map = side_map or OrderIDSideMap()
        self._pairer = pairer or AggressorPassivePairer()
        self._trade_accumulator = trade_accumulator or TradeSummaryAccumulator()
        self._flush_controller = flush_controller or MatchEventFlushController()

        self._next_action_id = 1
        self._next_match_event_id = 1
        self._sequence_gaps: list[SequenceGapSignal] = []

    def ingest_book_update(self, raw: object) -> list[MatchEvent]:
        update = self._adapter.decode_book_update(raw)
        self._record_sequence_gap(update.instrument, update.rpt_seq, update.timestamp_ns)

        action_type = _parse_action_type(update.update_type)
        side = update.side or self._side_map.resolve(update.order_id)
        action = OrderAction(
            timestamp_ns=update.timestamp_ns,
            order_id=update.order_id,
            side=side,
            action=action_type,
            price=update.price,
            volume=update.volume,
            rpt_seq=update.rpt_seq,
            event_id=update.event_id if update.event_id is not None else self._take_action_id(),
        )

        if action_type in {OrderActionType.NEW, OrderActionType.MODIFY}:
            self._side_map.remember(update.order_id, side)
        elif action_type == OrderActionType.DELETE:
            self._side_map.remove(update.order_id)

        packets = self._flush_controller.ingest(
            update.instrument,
            action,
            match_event_indicator=update.match_event_indicator,
        )
        return [self._build_match_event(inst, actions, indicator) for inst, actions, indicator in packets]

    def ingest_trade_update(self, raw: object) -> list[MatchEvent]:
        trade = self._adapter.decode_trade_update(raw)
        packets: list[tuple[str, tuple[OrderAction, ...], int]] = []

        for item in self._trade_accumulator.accumulate(trade):
            self._record_sequence_gap(item.instrument, item.rpt_seq, item.timestamp_ns)
            fallback_side = self._side_map.resolve(item.order_id)
            actions = self._pairer.pair(
                item,
                event_id=item.event_id if item.event_id is not None else self._take_action_id(),
                fallback_side=fallback_side,
            )
            for action in actions:
                packets.extend(
                    self._flush_controller.ingest(
                        item.instrument,
                        action,
                        match_event_indicator=item.match_event_indicator,
                    )
                )

        return [self._build_match_event(inst, actions, indicator) for inst, actions, indicator in packets]

    def ingest(self, raw: object) -> list[MatchEvent]:
        kind, _ = self._adapter.decode(raw)
        if kind == "book":
            return self.ingest_book_update(raw)
        return self.ingest_trade_update(raw)

    def flush(self) -> list[MatchEvent]:
        packets = self._flush_controller.flush()
        return [self._build_match_event(inst, actions, indicator) for inst, actions, indicator in packets]

    def reset(self) -> None:
        self._next_action_id = 1
        self._next_match_event_id = 1
        self._sequence_gaps.clear()
        self._sequence_gap_detector.reset()
        self._side_map.reset()
        self._flush_controller.reset()

    def drain_sequence_gaps(self) -> tuple[SequenceGapSignal, ...]:
        gaps = tuple(self._sequence_gaps)
        self._sequence_gaps.clear()
        return gaps

    def _record_sequence_gap(self, instrument: str, rpt_seq: int, timestamp_ns: int) -> None:
        if rpt_seq <= 0:
            return
        gap = self._sequence_gap_detector.detect(instrument, rpt_seq, timestamp_ns)
        if gap is not None:
            # In-flight buffer is corrupt across a gap; drop it before the post-gap
            # action is buffered so pre- and post-gap actions are not fused.
            self._flush_controller.drop(instrument)
            self._sequence_gaps.append(gap)

    def _build_match_event(
        self,
        instrument: str,
        actions: tuple[OrderAction, ...],
        match_event_indicator: int,
    ) -> MatchEvent:
        sorted_actions = tuple(sorted(actions, key=_order_action_sort_key))
        event_id = self._take_match_event_id()
        remapped = tuple(replace(action, event_id=event_id) for action in sorted_actions)

        start_timestamp_ns = min(action.timestamp_ns for action in remapped)
        end_timestamp_ns = max(action.timestamp_ns for action in remapped)
        rpt_min = min(action.rpt_seq for action in remapped)
        rpt_max = max(action.rpt_seq for action in remapped)

        return MatchEvent(
            event_id=event_id,
            instrument=instrument,
            start_timestamp_ns=start_timestamp_ns,
            end_timestamp_ns=end_timestamp_ns,
            actions=remapped,
            match_event_indicator=match_event_indicator,
            rpt_seq_range=(rpt_min, rpt_max),
        )

    def _take_action_id(self) -> int:
        value = self._next_action_id
        self._next_action_id += 1
        return value

    def _take_match_event_id(self) -> int:
        value = self._next_match_event_id
        self._next_match_event_id += 1
        return value


def _parse_side(value: object) -> Side:
    text = str(value).strip().upper()
    if text in {"BUY", "B", "BID", "1"}:
        return Side.BUY
    if text in {"SELL", "S", "ASK", "OFFER", "2"}:
        return Side.SELL
    raise ValueError(f"Unrecognised side value: {value!r}")


def _parse_action_type(value: object) -> OrderActionType:
    if isinstance(value, int):
        if value in {0, 1}:
            return OrderActionType.NEW
        if value == 2:
            return OrderActionType.MODIFY
        if value == 3:
            return OrderActionType.DELETE

    text = str(value).strip().upper()
    if text in {"NEW", "ADD", "LIMIT"}:
        return OrderActionType.NEW
    if text in {"MODIFY", "CHANGE", "UPDATE"}:
        return OrderActionType.MODIFY
    if text in {"DELETE", "REMOVE", "CANCEL"}:
        return OrderActionType.DELETE
    raise ValueError(f"Unrecognised book update type: {value!r}")


def _order_action_sort_key(action: OrderAction) -> tuple[int, int, int, int]:
    priority = {
        OrderActionType.TRADE: 0,
        OrderActionType.DELETE: 1,
        OrderActionType.MODIFY: 2,
        OrderActionType.NEW: 3,
    }[action.action]
    return (action.timestamp_ns, action.rpt_seq, action.event_id, priority)
