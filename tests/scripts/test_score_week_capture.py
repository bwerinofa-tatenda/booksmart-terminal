"""The capture driver's forward window and page title (D567, D568).

Loaded by path, following ``tests/scripts/test_score_week_reversal.py``.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from booksmart.research.episode_outcomes import Bar

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "score_week_capture.py"
_spec = importlib.util.spec_from_file_location("score_week_capture", _SCRIPT)
assert _spec and _spec.loader
C = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = C
_spec.loader.exec_module(C)

AT = datetime(2026, 9, 9, 20, 0, 30, tzinfo=timezone.utc)
OPEN_MINUTES = [*range(15), *range(30, 60)]


def _halt_tape() -> list[Bar]:
    base = AT.replace(second=0)
    return [
        Bar(at=base + timedelta(minutes=m), high=5001.0, low=4999.0, close=5000.0)
        for m in OPEN_MINUTES
    ]


def _row() -> object:
    return C.CaptureRow(
        id=9201,
        instrument="ESZ6:CME",
        side="LONG",
        signal_code="090926LON1",
        tier="LOW",
        generated_at=AT,
        entry=5000.0,
        stop=4990.0,
        targets=(5010.0, 5020.0, 5030.0),
        clamps=(),
        atr_points=None,
        macro_brief="",
        trigger="",
    )


def test_a_window_across_the_halt_is_complete():
    series = _halt_tape()
    capture = C.measure(_row(), series, [b.at for b in series], 60)
    assert capture.complete is True, (
        "ES held a bar on every open minute of the hour across the 16:15 ET halt, "
        "but the capture window read incomplete"
    )


def test_the_title_carries_the_run_date():
    page = C.render([], "2026-09-07T06:28:59Z", 60, run_date="2026-09-19")
    assert page.splitlines()[0].endswith(", 2026-09-19"), page.splitlines()[0]
