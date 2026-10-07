"""The numbers a specialist card draws, built from the context its run read."""

from __future__ import annotations

import logging

from ..indicators.candles.model import TIMEFRAMES as CANDLE_TIMEFRAMES
from ..indicators.candles.model import lean_of
from ..indicators.delta.reward import axis_r_verdict
from ..indicators.delta.tracker import TIMEFRAMES as DELTA_TIMEFRAMES
from ..indicators.large_trades.study import read_study

logger = logging.getLogger(__name__)


def _delta_cells(state: dict, session_points: float | None) -> dict:
    rows = state.get("timeframes") or {}
    timeframes = []
    for name in DELTA_TIMEFRAMES:
        row = rows.get(name)
        if row is None:
            continue
        axis = axis_r_verdict(name, row)
        timeframes.append(
            {
                "tf": name,
                "delta": row.get("delta"),
                "points": row.get("returns_points"),
                "verdict": axis.verdict if axis else None,
                "below_floor": axis.below_floor if axis else None,
            }
        )
    return {
        "timeframes": timeframes,
        "session_delta": state.get("full_session_cvd"),
        "session_points": session_points,
    }


def _candle_cells(payload: dict) -> list[dict]:
    entries = payload.get("timeframes") or {}
    cells = []
    for name in CANDLE_TIMEFRAMES:
        entry = entries.get(name)
        if entry is None:
            continue
        state = entry.get("state")
        cells.append(
            {"tf": name, "state": state, "flow": entry.get("flow"), "lean": lean_of(state)}
        )
    return cells


def _large_trade_cells(study: dict) -> dict:
    deciding = read_study(study).window
    return {
        "windows": [dict(window) for window in study["windows"]],
        "deciding": deciding["name"] if deciding else None,
        "floor": study["floor"],
        "last_price": study["last_price"],
    }


def build_cells(ctx: dict, *, session_points: float | None = None) -> dict[str, dict]:
    """Cells keyed by specialist key. Never raises: a fault gives no cells."""
    try:
        cells: dict[str, dict] = {}
        delta = ctx.get("delta")
        if delta is not None:
            cells["cumulative_delta"] = _delta_cells(delta, session_points)
        candles = ctx.get("candles")
        if candles is not None:
            timeframes = _candle_cells(candles)
            if timeframes:
                cells["candles"] = {"timeframes": timeframes}
        study = (ctx.get("large_trades") or {}).get("study")
        if isinstance(study, dict) and isinstance(study.get("windows"), list):
            cells["large_trades"] = _large_trade_cells(study)
        return cells
    except Exception:
        logger.exception("specialist.cells_failed")
        return {}
