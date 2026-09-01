"""The ``signal_events`` history domain scopes to one product (EI-5 council A-V2).

``signal_events`` was the one ``bd``-store domain declaring ``keying="optional"``
without ``product_stamped``, and the two are not independent: ``_resolve_key``
returns ``None`` for an optional domain that is not product-stamped and no
explicit instrument was named, and a ``None`` key SKIPS the filter entirely. So
the default-scoped read returned every product's lifecycle events to whichever
dashboard asked. Measured in production 2026-09-01: 304 rows, 125 GC, 91 ES, 88
NQ, so 59% of a GC page was foreign.

The stamp is exchange-qualified and spans a roll (``GCZ6:COMEX`` 95, ``GCQ6:COMEX``
30), which is what makes the product ROOT prefix the right key rather than the
contract: ``GC%`` matches both sides of the roll and neither sibling.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import (
    SignalEventModel,
    UserSettingModel,  # noqa: F401 — ensure model registered for create_all
)
from booksmart.websocket.history_api import DOMAINS, HistoryApi

BASE = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
async def store():
    """In-memory schema-translated store with ALL tables + a HistoryApi (both the pg and
    bd factories point at the one engine — the schema translate map folds
    ``booksmart_data`` to the default schema)."""
    from booksmart.core import booksmart_data as bd
    from booksmart.core import (
        booksmart_data_models,  # noqa: F401
        models,  # noqa: F401
    )
    from booksmart.core.database import Base

    await bd.init_booksmart_data("sqlite+aiosqlite://")
    engine = bd.get_bd_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    api = HistoryApi(pg_session_factory=bd.get_bd_session, bd_session_factory=bd.get_bd_session)
    try:
        yield bd, api
    finally:
        await bd.close_booksmart_data()


async def _add(bd, *rows) -> None:
    async with bd.get_bd_session() as session:
        for row in rows:
            session.add(row)


def _row(ts, instrument, **overrides) -> SignalEventModel:
    base = {
        "ts": ts,
        "signal_id": f"200626NY1-{instrument}",
        "update_type": "TARGET_HIT",
        "target_index": 0,
        "instrument": instrument,
        "signal_type": "LONG",
        "confidence": "HIGH",
    }
    base.update(overrides)
    return SignalEventModel(**base)


async def test_domain_registered_bd_optional_product_stamped() -> None:
    assert "signal_events" in DOMAINS
    spec = DOMAINS["signal_events"]
    assert spec.ts_attr == "ts"
    assert spec.store == "bd"
    assert spec.keying == "optional"
    assert spec.key_attr == "instrument"
    assert spec.product_stamped is True


async def test_default_scope_is_this_product_and_spans_a_roll(store, monkeypatch) -> None:
    """Without ``product_stamped`` this returned all four rows to every product."""
    bd, api = store
    await _add(
        bd,
        _row(BASE, "GCZ6:COMEX"),
        _row(BASE, "GCQ6:COMEX"),  # prior contract, same root
        _row(BASE, "ESU6:CME"),
        _row(BASE, "NQU6:CME"),
    )
    before = int((BASE + timedelta(hours=1)).timestamp())
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))

    default_scoped = await api.get_history({"domain": "signal_events", "before": before})
    assert default_scoped["instrument"] == "GC"
    assert {r["instrument"] for r in default_scoped["rows"]} == {"GCZ6:COMEX", "GCQ6:COMEX"}

    scoped_es = await api.get_history(
        {"domain": "signal_events", "before": before, "instrument": "ES"}
    )
    assert scoped_es["instrument"] == "ES"
    assert [r["instrument"] for r in scoped_es["rows"]] == ["ESU6:CME"]
