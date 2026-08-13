"""T20 - the options dimension must survive a process restart.

``OptionsEngine._latest_hedging_pressure`` is a per-process sticky field: cold at
every start, assigned only by a pipeline run, never restored. NQ carries
``rth_only=True`` and so cannot repoll until the next NDX RTH window, which is
what makes a restart cost it 86 of 120 specialist cycles rather than one or two.

Everything here resolves through the PRODUCTION chain rather than a hand-built
dict, because a control built by hand is the one that agrees with the bug:

* the hedging payload comes from ``OptionsEngine._compute_hedging_pressure``,
* the persisted row comes from the real ``HedgingPressureUpdate`` construction in
  ``engine.py:1270-1285`` fed through ``hedging_pressure_update_to_row_dict``,
* the row is then round-tripped through ``Decimal`` because the table's columns
  are ``Numeric`` and that is what SQLAlchemy hands back. Skipping that step is
  how a hydrate ships looking applied and DEFERs anyway: ``mech_dimensions``
  tests ``isinstance(x, (int, float))`` at three separate guards and ``Decimal``
  is neither,
* the ctx is assembled through ``get_latest_snapshot`` / ``get_latest_hedging``
  exactly as ``context_engine.py:215-216`` does it.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from booksmart.ai.mech_dimensions import classify_panel_findings
from booksmart.core.models import (
    HedgingPressureModel,
    hedging_pressure_update_to_row_dict,
)
from booksmart.core.types import (
    HedgingDirection,
    HedgingPressureUpdate,
    HedgingRegime,
)
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine

NOW = datetime(2026, 8, 13, 12, 0, 0, tzinfo=timezone.utc)

# ``_compute_hedging_pressure`` touches only ``self._oi_shift_score`` (a
# staticmethod), so an uninitialised instance runs the REAL computation.
_PRODUCER = object.__new__(OptionsEngine)

# The columns the table declares as ``Numeric``; everything else is Text.
_NUMERIC_COLUMNS = (
    "score",
    "regime_intensity",
    "gex_regime_score",
    "wall_gravity",
    "zero_gamma_score",
    "pc_trend_score",
    "oi_shift_score",
    "call_wall_strike",
    "put_wall_strike",
)


def _engine() -> OptionsEngine:
    return OptionsEngine(config=OptionsEngineConfig(symbol="GC"))


def _hedging(**over) -> dict:
    """The real hedging payload, from the real producer."""
    snapshot = {
        "spot_price": 3400.0,
        "total_gex": -1_000_000.0,
        "gross_gex": 4_000_000.0,
        "call_wall_strike": 3450.0,
        "put_wall_strike": 3350.0,
        "zero_gamma": None,
        "pc_ratio": 1.0,
        "oi_coverage": 0.9,
        "gex_basis": "oi",
    }
    snapshot.update(over)
    return _PRODUCER._compute_hedging_pressure(snapshot)


def _persisted_row(hedging: dict, *, ts: datetime, symbol: str = "GC") -> dict:
    """A row as ``public.hedging_pressure`` hands it back after a round trip.

    The event construction is copied from ``engine.py:1270-1285`` so the row can
    never carry a field the engine would not have published, and the ``Decimal``
    coercion models the ``Numeric`` columns.
    """
    event = HedgingPressureUpdate(
        symbol=symbol,
        timestamp=ts,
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
    row = hedging_pressure_update_to_row_dict(event)
    for column in _NUMERIC_COLUMNS:
        if row.get(column) is not None:
            row[column] = Decimal(str(row[column]))
    return row


async def _ctx_from(engine: OptionsEngine) -> dict:
    """Assemble ctx the way ``context_engine.py:215-216`` does."""
    return {
        "instrument": "GCZ6",
        "options": await engine.get_latest_snapshot(),
        "hedging_pressure": await engine.get_latest_hedging_pressure(),
    }


# ── Control: the fixture reaches the real defect ─────────────────────────────


async def test_cold_engine_reports_no_own_input():
    """The baseline this fix exists to move, asserted through the panel contract.

    This must keep passing after the fix. It is the control that proves the ctx
    assembled above actually reaches ``classify_options``: if this ever goes
    green for the wrong reason, every assertion below it is worthless.
    """
    engine = _engine()
    findings = classify_panel_findings(await _ctx_from(engine), now=NOW)

    assert findings["options"].degraded is True
    assert findings["options"].failure_class == "no_own_input"


# ── The fix ──────────────────────────────────────────────────────────────────


async def test_hydrate_restores_the_options_dimension():
    """A persisted row makes the dimension answer instead of deferring."""
    engine = _engine()
    row = _persisted_row(_hedging(), ts=NOW - timedelta(minutes=30))

    assert await engine.hydrate_latest(row, now=NOW) is True

    findings = classify_panel_findings(await _ctx_from(engine), now=NOW)
    assert findings["options"].degraded is False
    assert findings["options"].failure_class is None
    assert findings["options"].bias is not None


async def test_hydrate_survives_the_decimal_round_trip():
    """The ``Numeric`` columns are the trap, and this is the test that pins it.

    Without coercion the three ``isinstance(x, (int, float))`` guards in
    ``mech_dimensions`` reject a ``Decimal`` and the dimension DEFERs on
    ``wall_geometry_unavailable`` - a fix that ships, changes the failure class,
    and leaves the outage exactly where it was.
    """
    engine = _engine()
    row = _persisted_row(_hedging(), ts=NOW - timedelta(minutes=30))
    assert isinstance(row["wall_gravity"], Decimal)  # the row really is Decimal

    await engine.hydrate_latest(row, now=NOW)

    restored = await engine.get_latest_hedging_pressure()
    for column in ("call_wall_strike", "put_wall_strike", "wall_gravity", "score"):
        assert isinstance(restored[column], float), column
        assert not isinstance(restored[column], Decimal), column


async def test_hydrate_does_not_invent_a_snapshot():
    """``_latest_snapshot`` stays None, and that is deliberate.

    ``gex_ladder`` is persisted nowhere, so a rebuilt snapshot is a fiction; and
    ``_wall_geometry_measured`` PASSES on an absent snapshot while FAILING on a
    present one whose ``spot_price`` is wrong, so the snapshot arm can only lose.
    """
    engine = _engine()
    await engine.hydrate_latest(_persisted_row(_hedging(), ts=NOW), now=NOW)

    assert await engine.get_latest_snapshot() is None


# ── The guards ───────────────────────────────────────────────────────────────


async def test_hydrate_refuses_a_stale_row():
    engine = _engine()
    row = _persisted_row(_hedging(), ts=NOW - timedelta(hours=25))

    assert await engine.hydrate_latest(row, now=NOW) is False
    assert await engine.get_latest_hedging_pressure() is None


async def test_hydrate_accepts_a_row_inside_the_bound():
    """The other side of the same guard, so the bound is pinned, not the refusal."""
    engine = _engine()
    row = _persisted_row(_hedging(), ts=NOW - timedelta(hours=23))

    assert await engine.hydrate_latest(row, now=NOW) is True
    assert await engine.get_latest_hedging_pressure() is not None


async def test_hydrate_never_overwrites_a_live_value():
    """A pipeline run that beat the hydrate wins; restored data never displaces it."""
    engine = _engine()
    live = _hedging(call_wall_strike=3500.0)
    engine._latest_hedging_pressure = live

    assert await engine.hydrate_latest(_persisted_row(_hedging(), ts=NOW), now=NOW) is False
    assert await engine.get_latest_hedging_pressure() is live


@pytest.mark.parametrize("missing", ["regime", "direction", "wall_gravity"])
async def test_hydrate_refuses_a_row_missing_a_required_key(missing):
    """A partial row is refused outright rather than restored into a DEFER."""
    engine = _engine()
    row = _persisted_row(_hedging(), ts=NOW)
    row[missing] = None

    assert await engine.hydrate_latest(row, now=NOW) is False
    assert await engine.get_latest_hedging_pressure() is None


async def test_hydrate_drops_the_columns_that_are_not_payload():
    """A real ``SELECT *`` carries ``id`` and ``created_at``; neither is payload.

    ``hedging_pressure_update_to_row_dict`` builds its dict from the event, so
    it never shows these two - but the table declares both
    (``core/models.py:222``, ``:237``) and the boot read takes the whole row.
    ``created_at`` is a ``datetime``, and the hedging payload is JSON-serialised
    on the way to the dashboard, so leaking it is a TypeError at broadcast.
    """
    engine = _engine()
    row = _persisted_row(_hedging(), ts=NOW - timedelta(minutes=30))
    row["id"] = 4211
    row["created_at"] = NOW

    assert await engine.hydrate_latest(row, now=NOW) is True

    restored = await engine.get_latest_hedging_pressure()
    assert "id" not in restored
    assert "created_at" not in restored
    json.dumps(restored)  # the concrete failure this guards


def test_every_table_column_is_classified():
    """The boot read is ``SELECT *``, so the drop-list is a contract with the table.

    Adding a column to ``hedging_pressure`` and not deciding whether it is
    payload is how a ``datetime`` or an internal id reaches the AI prompt. This
    fails on the next such column and names it, which a ``SELECT`` of explicit
    columns could not do - that would silently omit it instead.
    """
    columns = set(HedgingPressureModel.__table__.columns.keys())

    assert OptionsEngine.HYDRATE_NON_PAYLOAD_COLUMNS <= columns  # no phantom names
    assert set(OptionsEngine.HYDRATE_REQUIRED_KEYS) <= columns
    assert "symbol" in columns and "timestamp" in columns  # the query's filter + order

    row = _persisted_row(_hedging(), ts=NOW)
    row["id"] = 1
    row["created_at"] = NOW
    unclassified = columns - set(row) - OptionsEngine.HYDRATE_NON_PAYLOAD_COLUMNS
    assert not unclassified, f"new column(s), decide payload or not: {sorted(unclassified)}"


async def test_hydrate_handles_a_missing_row():
    engine = _engine()
    assert await engine.hydrate_latest(None, now=NOW) is False
    assert await engine.get_latest_hedging_pressure() is None


async def test_hydrate_reads_a_naive_timestamp_as_utc():
    """A naive datetime is UTC, not host-local.

    ``datetime.astimezone()`` on a naive value assumes the HOST's timezone, so
    on any container not set to UTC it would shift the row's age by the offset
    and quietly mis-grade its freshness. Asserting the restored instant is what
    catches that; asserting only that the hydrate returned True does not,
    because the shifted row is still inside the 24 h bound.
    """
    engine = _engine()
    ts = NOW - timedelta(minutes=30)
    row = _persisted_row(_hedging(), ts=ts)
    row["timestamp"] = row["timestamp"].replace(tzinfo=None)

    assert await engine.hydrate_latest(row, now=NOW) is True

    restored = await engine.get_latest_hedging_pressure()
    assert restored["timestamp"] == ts.isoformat()


async def test_hydrate_refuses_a_non_datetime_timestamp():
    """The row is taken from a driver, not built here; a string is refused.

    Without the type guard this is an ``AttributeError`` inside the boot path
    rather than a decision, which reaches the operator as a stack trace instead
    of a named skip reason.
    """
    engine = _engine()
    row = _persisted_row(_hedging(), ts=NOW)
    row["timestamp"] = NOW.isoformat()

    assert await engine.hydrate_latest(row, now=NOW) is False
    assert await engine.get_latest_hedging_pressure() is None


async def test_hydrate_refuses_a_row_with_no_walls():
    """A real, reachable row: the producer emits 0.0 walls when the chain had none.

    ``_compute_hedging_pressure`` defaults both wall strikes to 0, and that row
    persists. Restoring it would DEFER on ``wall_geometry_unavailable`` instead
    of ``no_own_input`` - a changed failure class, not a restored dimension.
    """
    engine = _engine()
    row = _persisted_row(
        _hedging(call_wall_strike=0.0, put_wall_strike=0.0), ts=NOW
    )

    assert await engine.hydrate_latest(row, now=NOW) is False
    assert await engine.get_latest_hedging_pressure() is None


# ── Provenance: a restored read must not read as live ────────────────────────


async def test_restored_payload_carries_its_own_age_and_source():
    """The freshness block inherits from ``options``, which hydration leaves absent.

    ``context_engine.py:696-701`` falls back to ``freshness="live"`` when there is
    no options meta, so without a timestamp of its own a 16-hour-old restored read
    would be labelled live. That is the manufacture-a-read defect A3 was killed
    for, reappearing one layer down.
    """
    engine = _engine()
    ts = NOW - timedelta(hours=16)
    await engine.hydrate_latest(_persisted_row(_hedging(), ts=ts), now=NOW)

    restored = await engine.get_latest_hedging_pressure()
    assert restored["source"] == "persistence"
    assert restored["timestamp"] == ts.isoformat()


async def test_live_payload_is_not_tagged_as_restored():
    """The control on the assertion above: a pipeline value carries no source tag."""
    live = _hedging()
    assert "source" not in live
