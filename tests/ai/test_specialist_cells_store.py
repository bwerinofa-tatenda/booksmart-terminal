"""A finding row stores the cells of its own specialist and no other's."""

from __future__ import annotations

from sqlalchemy import select

from booksmart.ai.specialists.contract import STATE_ENUMS, Finding
from booksmart.ai.specialists.runtime import SpecialistPanel
from booksmart.core.booksmart_data_models import StagingSpecialistFindingModel
from booksmart.signals.repository import save_staging_specialist_findings

_KEYS = ("svi", "cumulative_delta")


def _finding(key: str) -> Finding:
    return Finding(
        specialist_key=key,
        bias="LONG",
        state=sorted(STATE_ENUMS[key])[0],
        trajectory="STRENGTHENING",
        confidence=0.7,
        one_line="ok",
        report="body",
        primary_level=None,
        primary_level_role=None,
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw=f"SPECIALIST: {key}",
    )


def _panel() -> SpecialistPanel:
    return SpecialistPanel(
        findings={key: _finding(key) for key in _KEYS},
        generated_at=0.0,
        cycle_id="cycle-1",
        panel_id="panel-1",
        invoked_keys=_KEYS,
        latency_by_key=dict.fromkeys(_KEYS, 12.0),
    )


async def _cells_by_key(bd) -> dict:
    async with bd.get_bd_session() as db:
        rows = (await db.execute(select(StagingSpecialistFindingModel))).scalars().all()
    return {row.specialist_key: row.cells for row in rows}


async def test_cells_are_stored_on_the_rows_of_their_own_specialist(bd_session):
    delta_cells = {"timeframes": [], "session_delta": 5.0}

    await save_staging_specialist_findings(
        _panel(), cells={"cumulative_delta": delta_cells}
    )

    stored = await _cells_by_key(bd_session)
    assert stored["cumulative_delta"] == delta_cells
    assert stored["svi"] is None


async def test_a_save_without_cells_stores_null_on_every_row(bd_session):
    await save_staging_specialist_findings(_panel())

    stored = await _cells_by_key(bd_session)
    assert set(stored) == set(_KEYS)
    assert all(cells is None for cells in stored.values())
