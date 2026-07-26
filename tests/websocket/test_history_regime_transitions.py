"""P14-0 regime-transitions history domain + REGIME_TRANSITION live bridge (plan §5W2 P14-0).

(a) A new additive ``get_history`` domain ``regime_transitions`` over
``booksmart_data.regime_transitions``, keyed on ``created_at`` (wire cursor). The detector
stamps each row's ``instrument`` with the active CONTRACT symbol (main.py
``RegimeTransitionDetector(instrument=active_symbol)`` where ``active_symbol =
active_instrument.split(":",1)[0]`` — e.g. ``GCQ6``, the BARE contract, NOT the
``GCQ6:COMEX`` form signal_attempts/mech_directives stamp), so it keys like those
product-stamped domains — ``keying="optional"`` + ``product_stamped=True`` (root-prefix
``GC%`` matches the bare contract across a roll). ``conjunction_json`` is passed through
VERBATIM (no server-side parse). ``direction`` is NOT a column and NOT on the wire (client
derives it from ``new_label``).

(b) An additive live broadcast ``REGIME_TRANSITION`` (serializer + WS subscribe/topic/replay)
mirroring the SAME row subset (+ ``eventType``), bridged from the in-proc RegimeTransition
event exactly as SVI_ALERT is. Dark until the detector enables (no event fires when off).

Covers the standard paging contract, the optional product-root scoping + roll match, the
raw conjunction_json/null passthrough, the direction-absent invariant, the 256 KiB page
guard, the live serializer field set + advisory_sent live-vs-history divergence, and the
history/live shape parity, plus the additive WS server wiring.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import (
    BdRegimeTransitionModel,
    UserSettingModel,  # noqa: F401 — ensure model registered for create_all
)
from booksmart.websocket.history_api import DOMAINS, HistoryApi
from booksmart.websocket.serializers import serialize_regime_transition

BASE = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)

# The REAL conjunction shape (signals/regime_transitions.py _compute_conjunction).
_CONJ = {"C1_VOL": True, "C3_FLOW": False, "C4_BRIEF": True, "grade": "WATCH"}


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


def _row(created_at, **overrides) -> BdRegimeTransitionModel:
    base = {
        "created_at": created_at,
        "instrument": "GCQ6",
        "axis": "PRICE",
        "window": "15m",
        "previous_label": "BALANCED",
        "new_label": "DRIFT_UP",
        "kind": "ONSET",
        "magnitude": 3.5,
        "vol_regime": "ELEVATED",
        "window_fill_pct": 0.9,
        "confirmed_minutes": 3,
        "grade": "WATCH",
        "conjunction_json": json.dumps(_CONJ),
        "advisory_sent": True,
    }
    base.update(overrides)
    return BdRegimeTransitionModel(**base)


# ── registry / keying ─────────────────────────────────────────────────────────


async def test_domain_registered_optional_product_stamped() -> None:
    assert "regime_transitions" in DOMAINS
    spec = DOMAINS["regime_transitions"]
    assert spec.ts_attr == "created_at"
    assert spec.store == "bd"
    assert spec.keying == "optional"
    assert spec.key_attr == "instrument"
    assert spec.product_stamped is True


# ── fields, ascending, contract match, direction-absent ────────────────────────


async def test_fields_and_ascending(store) -> None:
    bd, api = store
    await _add(
        bd,
        _row(BASE),
        _row(BASE + timedelta(minutes=15), new_label="TRENDING_UP", kind="ESCALATION",
             previous_label="DRIFT_UP", grade=None, conjunction_json=None),
    )
    out = await api.get_history(
        {"domain": "regime_transitions", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    rows = out["rows"]
    assert len(rows) == 2
    assert [r["created_at"] for r in rows] == sorted(r["created_at"] for r in rows)
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["regime_transitions"])
    assert set(rows[0].keys()) == fields
    # direction is deliberately NOT a column and NOT on the wire (client derives from
    # new_label); the non-durable ``message`` / ``instrument`` are not row fields either.
    assert "direction" not in rows[0]
    assert "message" not in rows[0]
    assert "instrument" not in rows[0]


# ── product-root prefix scoping + contract-roll match (bare-contract stamp) ─────


async def test_product_root_prefix_scoping_and_rolls(store, monkeypatch) -> None:
    """Rows are stamped with the active CONTRACT symbol WITHOUT the exchange suffix
    (main.py ``active_symbol = active_instrument.split(":",1)[0]`` — ``GCQ6``, not
    ``GCQ6:COMEX``). With no explicit instrument the domain scopes to THIS process's own
    root as a PREFIX, so ALL of a root's contracts match across a roll (GCQ6 + GCZ6) while
    sibling products (ESU6) are excluded. An explicit instrument wins."""
    bd, api = store
    await _add(
        bd,
        _row(BASE, instrument="GCQ6"),
        _row(BASE, instrument="GCZ6", new_label="DRIFT_DOWN"),  # prior contract
        _row(BASE, instrument="ESU6"),  # sibling product
    )
    before = int((BASE + timedelta(hours=1)).timestamp())
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))
    default_scoped = await api.get_history({"domain": "regime_transitions", "before": before})
    assert default_scoped["instrument"] == "GC"
    assert {r["new_label"] for r in default_scoped["rows"]} == {"DRIFT_UP", "DRIFT_DOWN"}
    # An explicit sibling product scopes to it only.
    scoped_es = await api.get_history(
        {"domain": "regime_transitions", "before": before, "instrument": "ES"}
    )
    assert scoped_es["instrument"] == "ES"
    assert len(scoped_es["rows"]) == 1


# ── conjunction_json / null passthrough (no server-side parse) ─────────────────


async def test_conjunction_json_passthrough_and_null(store) -> None:
    bd, api = store
    cj = json.dumps(_CONJ)
    await _add(
        bd,
        _row(BASE, conjunction_json=cj, grade="WATCH"),
        # A non-conjunction kind (FADE / VOL_SHIFT) → no conjunction record, null grade.
        _row(BASE + timedelta(minutes=5), axis="VOL", kind="VOL_SHIFT",
             previous_label="QUIET", new_label="ELEVATED", vol_regime=None,
             grade=None, conjunction_json=None),
    )
    out = await api.get_history(
        {"domain": "regime_transitions", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    rows = out["rows"]
    onset = next(r for r in rows if r["kind"] == "ONSET")
    vol = next(r for r in rows if r["kind"] == "VOL_SHIFT")
    # Passed through VERBATIM (byte-identical string; the client parses it).
    assert onset["conjunction_json"] == cj
    assert json.loads(onset["conjunction_json"])["grade"] == "WATCH"
    assert vol["conjunction_json"] is None
    assert vol["grade"] is None
    assert vol["vol_regime"] is None


# ── multipage before walk + empty page terminal ───────────────────────────────


async def test_multipage_before_walk(store) -> None:
    bd, api = store
    await _add(bd, *[_row(BASE + timedelta(minutes=i)) for i in range(3)])
    before = int((BASE + timedelta(hours=1)).timestamp())
    page1 = await api.get_history({"domain": "regime_transitions", "before": before, "limit": 1})
    assert len(page1["rows"]) == 1
    oldest = min(
        datetime.fromisoformat(r["created_at"]).replace(tzinfo=timezone.utc).timestamp()
        for r in page1["rows"]
    )
    page2 = await api.get_history(
        {"domain": "regime_transitions", "before": int(oldest), "limit": 1}
    )
    assert len(page2["rows"]) == 1
    assert page1["rows"][0]["created_at"] != page2["rows"][0]["created_at"]
    empty = await api.get_history(
        {"domain": "regime_transitions", "before": int(BASE.timestamp())}
    )
    assert empty["rows"] == []


# ── page-size guard (D27) ─────────────────────────────────────────────────────


async def test_page_under_256kib(store) -> None:
    bd, api = store
    rows = [_row(BASE + timedelta(minutes=i)) for i in range(600)]
    await _add(bd, *rows)
    out = await api.get_history(
        {
            "domain": "regime_transitions",
            "before": int((BASE + timedelta(days=1)).timestamp()),
            "limit": 1000,
        }
    )
    assert 0 < len(out["rows"]) <= 1000
    assert len(json.dumps(out).encode("utf-8")) < 256 * 1024


# ── live serializer: field set + grade/conjunction_json derivation ─────────────


def test_live_serializer_fields_and_grade_derivation() -> None:
    from _events import make_regime_transition

    out = serialize_regime_transition(make_regime_transition(conjunction=_CONJ))
    assert out["eventType"] == "REGIME_TRANSITION"
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["events"]["REGIME_TRANSITION"])
    assert set(out.keys()) - {"eventType"} == fields
    # grade lifted out of the conjunction record; conjunction_json is its JSON (mirrors
    # core/models.regime_transition_to_row_dict).
    assert out["grade"] == "WATCH"
    assert json.loads(out["conjunction_json"]) == _CONJ
    # direction is NOT on the wire (client derives from new_label).
    assert "direction" not in out


def test_live_serializer_null_conjunction() -> None:
    from _events import make_regime_transition

    out = serialize_regime_transition(
        make_regime_transition(axis="VOL", kind="VOL_SHIFT", previous_label="QUIET",
                               new_label="ELEVATED", vol_regime=None, conjunction=None)
    )
    assert out["grade"] is None
    assert out["conjunction_json"] is None


def test_live_advisory_sent_false_independent_of_persist() -> None:
    """The advisory decision is made by the combined persist handler downstream of the
    read-only WS bridge, so a LIVE frame always carries advisory_sent=False (the ✉ tick
    surfaces only on history reload). Documented live-vs-history divergence."""
    from _events import make_regime_transition

    out = serialize_regime_transition(make_regime_transition())
    assert out["advisory_sent"] is False


# ── history/live shape parity ─────────────────────────────────────────────────


async def test_history_live_field_parity(store) -> None:
    """The live serializer and the history normalizer emit the SAME field names so a client
    consumes both with ONE model (only ``advisory_sent`` VALUE differs — see above)."""
    from _events import make_regime_transition

    bd, api = store
    await _add(bd, _row(BASE, conjunction_json=json.dumps(_CONJ)))
    out = await api.get_history(
        {"domain": "regime_transitions", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    history_row = out["rows"][0]
    live = serialize_regime_transition(make_regime_transition(conjunction=_CONJ))
    assert set(history_row.keys()) == set(live.keys()) - {"eventType"}


def test_live_serializer_size_cap() -> None:
    from _events import make_regime_transition

    out = serialize_regime_transition(make_regime_transition(conjunction=_CONJ))
    assert len(json.dumps(out).encode("utf-8")) < 256 * 1024


# ── additive WS server wiring (subscribe list + topic + replay ring) ───────────


def test_ws_server_wiring_additive() -> None:
    from booksmart.core.types import RegimeTransition
    from booksmart.websocket.server import EVENT_TYPES, VALID_TOPICS, WebSocketServer

    assert RegimeTransition in EVENT_TYPES
    assert "REGIME_TRANSITION" in VALID_TOPICS
    # Rare confirmed transitions get a short replay ring (mirrors SVI_ALERT).
    assert WebSocketServer._HISTORY_TYPES["REGIME_TRANSITION"] == 50
