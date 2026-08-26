"""P6 step 3: the ``pattern_episodes`` history domain (plan §5.5, P6 step 3).

The dashboard tape needs the episodes that resolved before the socket connected, so
the live EPISODE broadcast built in steps 1 and 2 gets a ranged-history sibling over
``core.models.EpisodeLogModel`` (table ``pattern_episodes``, the P3 episode log).

Three choices here are load-bearing rather than cosmetic, and each has its own arm.

**The stamp ships as ``ts``, carrying ``resolved_at``.** The model attribute the
dispatcher orders and pages on is ``resolved_at``; the WIRE name is ``ts``. Two
reasons. It gives exact field parity with the live EPISODE frame, so one client model
consumes both — which is the contract every domain here keeps. And ``ts`` is one of
the two names ``frontend/src/lib/historyRow.ts`` coerces from ISO to epoch seconds for
free; a stamp shipped under its own column name is coerced only while the domain's
declared ``cursorField`` still matches it, and a mismatch drops every row silently
(``finiteNumber`` reads an un-coerced string as null and the tape skips the row). The
precedent is ``large_trade_fts``, which ships ``"ts": _iso(row.triggered_at)`` against
``ts_attr="triggered_at"``.

**The cursor is ``resolved_at`` and not the indexed ``opened_at``.** The tape is a
stream of RESOLUTIONS, and an episode that ran for an hour would otherwise sort into
the page by when it opened, arriving on the client already stale and out of order
against its neighbours.

**Keying is ``optional`` + ``product_stamped``, never ``futures``.** The runner is
constructed ``EpisodeRunner(instrument=active_symbol)`` where ``active_symbol =
active_instrument.split(":",1)[0]``, so the column holds the BARE contract ``GCQ6``.
``keying="futures"`` resolves the front month to the ``GCQ6:COMEX`` form and would
match zero rows — a domain that returns an empty page forever, which reads as "no
episodes yet" rather than as a bug.

Also covers the standard paging contract, the 256 KiB page guard, the Numeric →
float coercion (JSON cannot serialize a Decimal), the JSONB ``transitions``
passthrough, the ``priors`` absence, and the wire-column projection.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from booksmart.core.booksmart_data_models import (
    UserSettingModel,  # noqa: F401 — ensure model registered for create_all
)
from booksmart.core.models import EpisodeLogModel
from booksmart.websocket.history_api import DOMAINS, HistoryApi
from booksmart.websocket.serializers import serialize_episode

BASE = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)
OPENED = BASE - timedelta(seconds=180)

# The stored phase history: JSONB list-of-pairs, stamps already ISO strings
# (core.models episode_event_to_row_dict — JSONB cannot serialize a datetime).
_TRANSITIONS = [["SWEPT", OPENED.isoformat()], ["RECLAIMED", BASE.isoformat()]]


@pytest.fixture
async def store():
    """In-memory schema-translated store with ALL tables + a HistoryApi (both the pg and
    bd factories point at the one engine — the schema translate map folds
    ``booksmart_data`` to the default schema). ``pattern_episodes`` is a ``core.models``
    table, so this domain reads through the ``pg`` factory."""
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


def _row(resolved_at, **overrides) -> EpisodeLogModel:
    base = {
        "episode_type": "STOP_RUN_RECLAIM",
        "instrument": "GCQ6",
        "side": "LONG",
        "level_price": 2348.0,
        "verdict": "PROMOTED",
        "opened_at": resolved_at - timedelta(seconds=180),
        "resolved_at": resolved_at,
        "duration_seconds": 180.0,
        "session_bucket": "NEW_YORK",
        "instant_regime": "TRENDING_LONG",
        "confirmed_regime": "DRIFT_LONG",
        "transitions": _TRANSITIONS,
        "priors": {"reclaim_window_minutes": 5},
    }
    base.update(overrides)
    return EpisodeLogModel(**base)


# ── registry / keying ─────────────────────────────────────────────────────────


async def test_domain_registered_pg_optional_product_stamped() -> None:
    assert "pattern_episodes" in DOMAINS
    spec = DOMAINS["pattern_episodes"]
    # The cursor is the RESOLUTION, not the indexed opened_at (see module docstring).
    assert spec.ts_attr == "resolved_at"
    assert spec.store == "pg"
    # NOT "futures": the column holds the bare contract, which front-month resolution
    # would never match.
    assert spec.keying == "optional"
    assert spec.key_attr == "instrument"
    assert spec.product_stamped is True


# ── fields, ascending, the ts naming, the priors absence ──────────────────────


async def test_fields_and_ascending(store) -> None:
    bd, api = store
    await _add(
        bd,
        _row(BASE),
        _row(BASE + timedelta(minutes=15), side="SHORT", verdict="INVALIDATED",
             episode_type="FAILED_BREAK", instant_regime=None, confirmed_regime=None),
    )
    out = await api.get_history(
        {"domain": "pattern_episodes", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    rows = out["rows"]
    assert len(rows) == 2
    assert [r["ts"] for r in rows] == sorted(r["ts"] for r in rows)
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["pattern_episodes"])
    assert set(rows[0].keys()) == fields
    # priors is the calibration record, not the tape's business: it is per-episode
    # unbounded and nothing on the dashboard reads it.
    assert "priors" not in rows[0]
    assert "id" not in rows[0]
    assert "created_at" not in rows[0]
    # A resolved episode with no confirmed regime still ships (SVI.2 fields are nullable).
    assert rows[1]["instant_regime"] is None
    assert rows[1]["confirmed_regime"] is None


async def test_stamp_is_resolved_at_carried_under_the_name_ts(store) -> None:
    """The naming trap this domain is most likely to be broken by, and the failure is
    silent on both sides. ``historyRow.ts`` coerces ISO to epoch seconds for ``ts`` and
    ``timestamp`` plus the domain's declared cursor field; a stamp shipped as
    ``resolved_at`` against a client declaring a different cursor is left as a string,
    ``finiteNumber`` reads it as null, and the tape skips the row with no error
    anywhere. So the wire name is pinned here rather than left to the normalizer."""
    bd, api = store
    await _add(bd, _row(BASE))
    out = await api.get_history(
        {"domain": "pattern_episodes", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    row = out["rows"][0]
    assert "resolved_at" not in row
    assert datetime.fromisoformat(row["ts"]).replace(tzinfo=timezone.utc) == BASE
    # opened_at keeps its own name — it is a field, not the cursor.
    assert datetime.fromisoformat(row["opened_at"]).replace(tzinfo=timezone.utc) == OPENED


# ── product-root prefix scoping + contract-roll match (bare-contract stamp) ────


async def test_product_root_prefix_scoping_and_rolls(store, monkeypatch) -> None:
    """Rows carry the active CONTRACT symbol WITHOUT the exchange suffix (main.py
    ``EpisodeRunner(instrument=active_symbol)`` where ``active_symbol =
    active_instrument.split(":",1)[0]`` — ``GCQ6``, not ``GCQ6:COMEX``). With no
    explicit instrument the domain scopes to THIS process's own root as a PREFIX, so
    all of a root's contracts match across a roll while sibling products do not."""
    bd, api = store
    await _add(
        bd,
        _row(BASE, instrument="GCQ6"),
        _row(BASE, instrument="GCZ6", episode_type="FAILED_BREAK"),  # prior contract
        _row(BASE, instrument="ESU6"),  # sibling product
    )
    before = int((BASE + timedelta(hours=1)).timestamp())
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))
    default_scoped = await api.get_history({"domain": "pattern_episodes", "before": before})
    assert default_scoped["instrument"] == "GC"
    assert {r["episode_type"] for r in default_scoped["rows"]} == {
        "STOP_RUN_RECLAIM",
        "FAILED_BREAK",
    }
    scoped_es = await api.get_history(
        {"domain": "pattern_episodes", "before": before, "instrument": "ES"}
    )
    assert scoped_es["instrument"] == "ES"
    assert len(scoped_es["rows"]) == 1


# ── Numeric → float, JSONB transitions passthrough ────────────────────────────


async def test_numeric_columns_ship_as_floats(store) -> None:
    """``level_price`` and ``duration_seconds`` are Numeric columns, so the driver hands
    back ``Decimal``, which ``json.dumps`` refuses. The page would raise inside the
    dispatcher rather than returning a wrong number, but it would raise per REQUEST and
    the tape would simply never load."""
    bd, api = store
    await _add(bd, _row(BASE))
    out = await api.get_history(
        {"domain": "pattern_episodes", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    row = out["rows"][0]
    assert isinstance(row["level_price"], float) and not isinstance(row["level_price"], Decimal)
    assert row["level_price"] == 2348.0
    assert isinstance(row["duration_seconds"], float)
    assert row["duration_seconds"] == 180.0
    json.dumps(out)  # the whole page must survive the encoder


async def test_transitions_pass_through_verbatim_and_null(store) -> None:
    """The phase history is stored as JSONB list-of-pairs with the stamps ALREADY ISO
    (episode_event_to_row_dict), which is the live frame's shape too. No server-side
    re-encoding: the client reads one shape from both routes."""
    bd, api = store
    await _add(
        bd,
        _row(BASE),
        _row(BASE + timedelta(minutes=5), transitions=None, duration_seconds=None),
    )
    out = await api.get_history(
        {"domain": "pattern_episodes", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    rows = out["rows"]
    assert rows[0]["transitions"] == _TRANSITIONS
    assert rows[1]["transitions"] is None
    assert rows[1]["duration_seconds"] is None


# ── multipage before walk + empty page terminal ───────────────────────────────


async def test_multipage_before_walk(store) -> None:
    bd, api = store
    await _add(bd, *[_row(BASE + timedelta(minutes=i)) for i in range(3)])
    before = int((BASE + timedelta(hours=1)).timestamp())
    page1 = await api.get_history({"domain": "pattern_episodes", "before": before, "limit": 1})
    assert len(page1["rows"]) == 1
    oldest = min(
        datetime.fromisoformat(r["ts"]).replace(tzinfo=timezone.utc).timestamp()
        for r in page1["rows"]
    )
    page2 = await api.get_history({"domain": "pattern_episodes", "before": int(oldest), "limit": 1})
    assert len(page2["rows"]) == 1
    assert page1["rows"][0]["ts"] != page2["rows"][0]["ts"]
    empty = await api.get_history(
        {"domain": "pattern_episodes", "before": int(BASE.timestamp())}
    )
    assert empty["rows"] == []


# ── page-size guard (D27) ─────────────────────────────────────────────────────


async def test_page_under_256kib(store) -> None:
    bd, api = store
    await _add(bd, *[_row(BASE + timedelta(minutes=i)) for i in range(600)])
    out = await api.get_history(
        {
            "domain": "pattern_episodes",
            "before": int((BASE + timedelta(days=1)).timestamp()),
            "limit": 1000,
        }
    )
    assert 0 < len(out["rows"]) <= 1000
    assert len(json.dumps(out).encode("utf-8")) < 256 * 1024


# ── history/live shape parity ─────────────────────────────────────────────────


async def test_history_live_field_parity(store) -> None:
    """The live serializer and the history normalizer emit the SAME field names, so the
    tape consumes a replayed episode and a live one through ONE model. This is what the
    ``ts`` naming choice buys and it is the arm that would catch losing it."""
    from _events import make_episode

    bd, api = store
    await _add(bd, _row(BASE))
    out = await api.get_history(
        {"domain": "pattern_episodes", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    history_row = out["rows"][0]
    live = serialize_episode(make_episode())
    assert set(history_row.keys()) == set(live.keys()) - {"eventType"}


# ── wire-column projection ────────────────────────────────────────────────────


def test_wire_columns_cover_every_normalized_field() -> None:
    """Projection drift-guard, the ``specialist_findings`` arm applied to this domain:
    every attribute the normalizer reads must be selected or the projected Row raises
    AttributeError at runtime, and nothing unread may be selected or the projection is
    not doing its job (here: keeping the unbounded ``priors`` JSONB off every page)."""
    from booksmart.websocket.history_api import (
        _WIRE_COLUMNS,
        normalize_pattern_episode_history,
    )

    class _Probe:
        def __init__(self, allowed):
            self._allowed = set(allowed)
            self.touched = set()

        def __getattr__(self, name):
            self.touched.add(name)
            if name not in self._allowed:
                raise AssertionError(
                    f"normalizer reads {name!r} which _WIRE_COLUMNS does not select"
                )
            return

    probe = _Probe(_WIRE_COLUMNS["pattern_episodes"])
    normalize_pattern_episode_history(probe)
    unused = set(_WIRE_COLUMNS["pattern_episodes"]) - probe.touched
    assert not unused, f"_WIRE_COLUMNS selects unread columns: {sorted(unused)}"
