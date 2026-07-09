"""Controller for dormant native iceberg finite-state machines."""

from __future__ import annotations

from ...types import MatchEvent, NativeIceberg, NativeInFlightSnapshot, OrderActionType
from .fsm import NativeIcebergFSM


class NativeIcebergDetectorController:
    """Dispatches `MatchEvent` actions into per-order native FSM instances."""

    def __init__(self) -> None:
        self._fsms: dict[tuple[str, int], NativeIcebergFSM] = {}

    def on_match_event(self, event: MatchEvent) -> tuple[NativeIceberg, ...]:
        emitted: list[NativeIceberg] = []

        for action in event.actions:
            if action.order_id == 0 and action.action != OrderActionType.TRADE:
                continue

            dispatch_order_ids: list[int] = []
            if action.action in {OrderActionType.NEW, OrderActionType.MODIFY, OrderActionType.DELETE}:
                dispatch_order_ids.append(action.order_id)
            else:
                if action.order_id != 0:
                    dispatch_order_ids.append(action.order_id)
                if action.affected_order_id is not None and action.affected_order_id != 0:
                    dispatch_order_ids.append(action.affected_order_id)

            seen: set[int] = set()
            for order_id in dispatch_order_ids:
                if order_id in seen:
                    continue
                seen.add(order_id)

                fsm = self._fsms.get((event.instrument, order_id))
                if fsm is None:
                    fsm = NativeIcebergFSM(order_id=order_id, instrument=event.instrument)
                    self._fsms[(event.instrument, order_id)] = fsm

                terminal = fsm.on_action(action)
                if terminal is not None:
                    emitted.append(terminal)

                if fsm.state.name in {"ORDINARY", "COMPLETE", "CANCELLED"}:
                    self._fsms.pop((event.instrument, order_id), None)

        return tuple(emitted)

    def active_snapshots(self) -> tuple[NativeInFlightSnapshot, ...]:
        snapshots = [
            fsm.active_snapshot()
            for fsm in self._fsms.values()
            if fsm.state.name not in {"ORDINARY", "COMPLETE", "CANCELLED"}
        ]
        snapshots.sort(key=lambda item: (item.instrument, item.order_id))
        return tuple(snapshots)

    def reset(self) -> None:
        self._fsms.clear()

    def drop_instrument(self, instrument: str) -> None:
        # Invalidate all in-flight FSM state for an instrument (e.g. on a sequence gap);
        # in-flight iceberg state is unrecoverable across a gap.
        stale = [key for key in self._fsms if key[0] == instrument]
        for key in stale:
            self._fsms.pop(key, None)

    def flush(self) -> tuple[NativeIceberg, ...]:
        # Native FSMs only emit on terminal actions; flush does not force completion.
        return ()
