"""The dossier script's panel lookup, with the store query stubbed.

Loaded by path, following ``tests/scripts/test_failed_auction_census.py``.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "signal_review_dossiers.py"
_spec = importlib.util.spec_from_file_location("signal_review_dossiers", _SCRIPT)
assert _spec and _spec.loader
D = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = D
_spec.loader.exec_module(D)

INSTRUMENT = "GCZ6:COMEX"
SINCE = "2026-10-02T00:00:00+00:00"


def _panel(row_id: int, panel_id: str, cycle_mode: str, hhmmss: str) -> dict[str, str]:
    return {
        "id": str(row_id),
        "panel_id": panel_id,
        "cycle_mode": cycle_mode,
        "generated_at": f"2026-10-02T{hhmmss}+00:00",
        "instrument": INSTRUMENT,
    }


def _at(hour: int, minute: int) -> datetime:
    return datetime(2026, 10, 2, hour, minute, tzinfo=timezone.utc)


def _load(monkeypatch, rows: list[dict[str, str]]):
    monkeypatch.setattr(D, "query", lambda sql: rows)
    return D.load_panels(SINCE)


def test_the_fallback_never_returns_a_half_hour_panel(monkeypatch) -> None:
    by_id, find = _load(
        monkeypatch,
        [
            _panel(1, "p-hour", "live_bias", "14:00:05"),
            _panel(2, "p-half", "half_hour", "14:30:05"),
        ],
    )

    found = find(INSTRUMENT, _at(14, 45))["panel_id"]
    assert found == "p-hour", f"the fallback at 14:45 returned panel {found}"
    assert set(by_id) == {"p-hour"}, f"panels in the id lookup: {sorted(by_id)}"


def test_the_fallback_returns_the_latest_hourly_panel(monkeypatch) -> None:
    _, find = _load(
        monkeypatch,
        [
            _panel(1, "p-1", "live_bias", "14:00:05"),
            _panel(2, "p-2", "live_bias", "15:00:05"),
        ],
    )

    found = (find(INSTRUMENT, _at(15, 10))["panel_id"], find(INSTRUMENT, _at(14, 45))["panel_id"])
    assert found == ("p-2", "p-1"), f"panels returned at 15:10 and 14:45: {found}"
