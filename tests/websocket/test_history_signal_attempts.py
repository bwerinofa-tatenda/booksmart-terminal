"""P13-0 emission-decision history domain + signal-payload passthrough (plan §5W2 P13-0).

(a) A new additive ``get_history`` domain ``signal_attempts`` over
``booksmart_data.signal_attempts``, keyed on ``created_at`` (wire cursor). Every attempt
is product-stamped (instrument Text NOT NULL) so it keys like signal_events /
mech_directives — ``keying="optional"`` (filter on ``instrument`` only when named), plus an
optional ``params.outcome`` exact-match filter. ``decision_json`` (the serialized
``EmissionDecision.to_json()`` string) is passed through VERBATIM (no server-side parse).

(b) ``normalize_signal_full`` passes through the emission-decision telemetry keys
(``emission_decision`` / ``declared_confidence`` / ``placement_path``) VERBATIM when present
on the signal payload; ABSENT keys are omitted so a pre-Plan-1 signal is byte-identical.

Covers the standard paging contract, the outcome filter, the optional instrument scoping,
the raw decision_json/null passthrough, the 256 KiB page-size guard, and the serializer
passthrough (present/absent).
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import (
    SignalAttemptModel,
    UserSettingModel,  # noqa: F401 — ensure model registered for create_all
)
from booksmart.websocket.history_api import DOMAINS, HistoryApi
from booksmart.websocket.serializers import normalize_signal_full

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


def _decision_json(*, emit: bool, primary: str | None) -> str:
    """A REAL-shape ``EmissionDecision.to_json()`` string (signals/emission.py)."""
    return json.dumps(
        {
            "emit": emit,
            "final_tier": "HIGH" if emit else "LOW",
            "net": 6.5 if emit else 1.0,
            "gates": {
                "H1": "PASS",
                "H2": "PASS",
                "H3": "FAIL" if primary == "H3_ENTRY_FAR" else "PASS",
                "H4": "PASS",
                "B1": "PASS",
            },
            "components": {
                "E1": 4.0,
                "E3": 1.5,
                "E4": 1.0,
                "P1": 0.0,
                "P2": 0.0,
                "TRANSITION_ALIGN": 0.0,
                "FRESH_FLOW": 0.0,
                "UOA_CONFIRM": 0.0,
            },
            "primary_reason": primary,
            "mode": "enforce",
        }
    )


def _attempt(created_at, outcome, **overrides) -> SignalAttemptModel:
    base = {
        "created_at": created_at,
        "instrument": "GC",
        "outcome": outcome,
        "signal_id": f"sig-{int(created_at.timestamp())}",
        "signal_type": "LONG",
        "confidence": "HIGH",  # Text TIER label — NOT numeric
        "failed_gate": None,
        "bias_status": "HOLDS",
        "veto_reason": None,
        "suppressed_duplicate": False,
        "decision_json": None,
    }
    base.update(overrides)
    return SignalAttemptModel(**base)


# ── registry / keying ─────────────────────────────────────────────────────────


async def test_domain_registered_optional_keying() -> None:
    assert "signal_attempts" in DOMAINS
    spec = DOMAINS["signal_attempts"]
    assert spec.ts_attr == "created_at"
    assert spec.store == "bd"
    assert spec.keying == "optional"
    assert spec.key_attr == "instrument"
    # product_stamped: no-explicit requests scope to the process root (prefix), not bleed.
    assert spec.product_stamped is True


# ── fields, ascending, contract match ─────────────────────────────────────────


async def test_fields_and_ascending(store) -> None:
    bd, api = store
    await _add(
        bd,
        _attempt(BASE, "EMITTED", decision_json=_decision_json(emit=True, primary=None)),
        _attempt(BASE + timedelta(minutes=15), "GATED", failed_gate="SCORE_BELOW_FLOOR",
                 confidence="LOW", decision_json=_decision_json(emit=False, primary="SCORE_BELOW_FLOOR")),
    )
    out = await api.get_history(
        {"domain": "signal_attempts", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    rows = out["rows"]
    assert len(rows) == 2
    # ascending by created_at
    assert [r["created_at"] for r in rows] == sorted(r["created_at"] for r in rows)
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["signal_attempts"])
    # LEAN subset — EXACTLY the 10 contract fields, none of the heavy audit columns.
    assert set(rows[0].keys()) == fields
    assert "context_payload" not in rows[0]
    assert "latency_ms" not in rows[0]
    # confidence is the Text TIER label, passed through as-is (NOT a 0..1 float).
    assert rows[0]["confidence"] == "HIGH"


# ── params.outcome exact-match filter ─────────────────────────────────────────


async def test_outcome_filter(store) -> None:
    bd, api = store
    await _add(
        bd,
        _attempt(BASE, "EMITTED"),
        _attempt(BASE + timedelta(minutes=5), "GATED", failed_gate="H3_ENTRY_FAR"),
        _attempt(BASE + timedelta(minutes=10), "NO_SIGNAL"),
        _attempt(BASE + timedelta(minutes=15), "GATED", failed_gate="H4_GEOMETRY"),
    )
    before = int((BASE + timedelta(hours=1)).timestamp())
    out = await api.get_history(
        {"domain": "signal_attempts", "before": before, "params": {"outcome": "GATED"}}
    )
    rows = out["rows"]
    assert len(rows) == 2
    assert {r["outcome"] for r in rows} == {"GATED"}
    assert {r["failed_gate"] for r in rows} == {"H3_ENTRY_FAR", "H4_GEOMETRY"}
    # No filter → every outcome comes back.
    unfiltered = await api.get_history({"domain": "signal_attempts", "before": before})
    assert len(unfiltered["rows"]) == 4


# ── product-root prefix scoping + contract-roll match (product_stamped) ────────


async def test_product_root_prefix_scoping_and_rolls(store, monkeypatch) -> None:
    """Rows are stamped with the RESOLVED CONTRACT (orchestrator ``generate_signal``
    stamps ``active_instrument`` — e.g. ``GCQ6:COMEX`` — ai/orchestrator.py:1440). With no
    explicit instrument the domain scopes to THIS process's own root as a PREFIX, so ALL of
    a root's contracts match across a roll (GCQ6 + GCZ6) while sibling products (ES...) are
    excluded — no cross-product bleed on the shared bd DB. An explicit instrument wins."""
    from booksmart.websocket.history_api import HistoryApi

    bd, api = store
    await _add(
        bd,
        _attempt(BASE, "GATED", instrument="GCQ6:COMEX", signal_id="gcq6"),
        _attempt(BASE, "GATED", instrument="GCZ6:COMEX", signal_id="gcz6"),  # prior contract
        _attempt(BASE, "GATED", instrument="ESU6:CME", signal_id="esu6"),  # sibling product
    )
    before = int((BASE + timedelta(hours=1)).timestamp())
    # No explicit instrument → scope to the process root "GC" (prefix); both GC contracts
    # match across the roll, ES excluded.
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))
    default_scoped = await api.get_history({"domain": "signal_attempts", "before": before})
    assert default_scoped["instrument"] == "GC"
    assert {r["signal_id"] for r in default_scoped["rows"]} == {"gcq6", "gcz6"}
    # An explicit root prefix-matches identically (cross-roll safe).
    scoped_gc = await api.get_history(
        {"domain": "signal_attempts", "before": before, "instrument": "GC"}
    )
    assert {r["signal_id"] for r in scoped_gc["rows"]} == {"gcq6", "gcz6"}
    # An explicit sibling product scopes to it only.
    scoped_es = await api.get_history(
        {"domain": "signal_attempts", "before": before, "instrument": "ES"}
    )
    assert scoped_es["instrument"] == "ES"
    assert {r["signal_id"] for r in scoped_es["rows"]} == {"esu6"}


# ── decision_json / null passthrough (no server-side parse) ────────────────────


async def test_decision_json_passthrough_and_null(store) -> None:
    bd, api = store
    dj = _decision_json(emit=False, primary="H3_ENTRY_FAR")
    await _add(
        bd,
        _attempt(BASE, "GATED", failed_gate="H3_ENTRY_FAR", decision_json=dj),
        # A pre-shadow-mode attempt: decision ran in legacy mode → decision_json NULL.
        _attempt(BASE + timedelta(minutes=5), "NO_SIGNAL", decision_json=None),
    )
    out = await api.get_history(
        {"domain": "signal_attempts", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    rows = out["rows"]
    gated = next(r for r in rows if r["outcome"] == "GATED")
    no_signal = next(r for r in rows if r["outcome"] == "NO_SIGNAL")
    # Passed through VERBATIM (byte-identical string; the client parses it).
    assert gated["decision_json"] == dj
    assert json.loads(gated["decision_json"])["primary_reason"] == "H3_ENTRY_FAR"
    assert no_signal["decision_json"] is None


# ── multipage before walk + empty page terminal ───────────────────────────────


async def test_multipage_before_walk(store) -> None:
    bd, api = store
    await _add(bd, *[_attempt(BASE + timedelta(minutes=i), "GATED") for i in range(3)])
    before = int((BASE + timedelta(hours=1)).timestamp())
    page1 = await api.get_history({"domain": "signal_attempts", "before": before, "limit": 1})
    assert len(page1["rows"]) == 1
    oldest = min(
        datetime.fromisoformat(r["created_at"]).replace(tzinfo=timezone.utc).timestamp()
        for r in page1["rows"]
    )
    page2 = await api.get_history(
        {"domain": "signal_attempts", "before": int(oldest), "limit": 1}
    )
    assert len(page2["rows"]) == 1
    assert page1["rows"][0]["created_at"] != page2["rows"][0]["created_at"]
    empty = await api.get_history(
        {"domain": "signal_attempts", "before": int(BASE.timestamp())}
    )
    assert empty["rows"] == []


# ── page-size guard (D27) ─────────────────────────────────────────────────────


async def test_page_under_256kib(store) -> None:
    bd, api = store
    dj = _decision_json(emit=False, primary="SCORE_BELOW_FLOOR")
    rows = [
        _attempt(BASE + timedelta(minutes=i), "GATED", failed_gate="SCORE_BELOW_FLOOR",
                 decision_json=dj)
        for i in range(600)
    ]
    await _add(bd, *rows)
    out = await api.get_history(
        {
            "domain": "signal_attempts",
            "before": int((BASE + timedelta(days=1)).timestamp()),
            "limit": 1000,
        }
    )
    assert 0 < len(out["rows"]) <= 1000
    assert len(json.dumps(out).encode("utf-8")) < 256 * 1024


# ── normalize_signal_full passthrough (present / absent byte-identity) ─────────


def _signal_row(**payload_extra) -> dict:
    payload = {
        "id": "SIG-1",
        "instrument": "GC",
        "signal_type": "LONG",
        "confidence": "HIGH",
        "timestamp": "2026-06-20T12:00:00",
        "entry_price": 2650.0,
        "targets": [{"label": "T1", "price": 2660.0}],
        "stop_loss": 2645.0,
        "status": "ACTIVE",
        "bias_reasoning": "long",
        "ai_provider": "anthropic",
        "ai_model": "claude",
    }
    payload.update(payload_extra)
    return {"payload": payload}


def test_normalize_signal_full_absent_keys_byte_identical() -> None:
    # A pre-Plan-1 signal (no emission keys) is byte-identical: none of the three
    # passthrough keys appear on the wire.
    out = normalize_signal_full(_signal_row())
    for key in ("emission_decision", "declared_confidence", "placement_path"):
        assert key not in out
    # exactly the historical 12-key shape
    assert set(out.keys()) == {
        "signal_id", "instrument", "signal_type", "confidence", "timestamp",
        "entry_price", "targets", "stop_loss", "status", "bias_reasoning",
        "ai_provider", "ai_model",
    }


def test_normalize_signal_full_passthrough_verbatim() -> None:
    decision = json.loads(_decision_json(emit=True, primary=None))
    placement = {"state": "ACTIVE", "mfe_points": 3.0}
    out = normalize_signal_full(
        _signal_row(
            emission_decision=decision,
            declared_confidence="MEDIUM",
            placement_path=placement,
        )
    )
    # VERBATIM — same object contents, no server-side reshape.
    assert out["emission_decision"] == decision
    assert out["declared_confidence"] == "MEDIUM"
    assert out["placement_path"] == placement


def test_normalize_signal_full_partial_passthrough() -> None:
    # Only the two Plan-1 keys present (placement_path not landed) → only those two ride.
    decision = json.loads(_decision_json(emit=False, primary="SCORE_BELOW_FLOOR"))
    out = normalize_signal_full(
        _signal_row(emission_decision=decision, declared_confidence="LOW")
    )
    assert out["emission_decision"] == decision
    assert out["declared_confidence"] == "LOW"
    assert "placement_path" not in out


# ── live/history passthrough PARITY (serialize_signal_generated ↔ normalize_signal_full) ─
# The LIVE full-branch serializer and the HISTORY normalizer must forward the three
# emission-decision keys IDENTICALLY (present → verbatim, absent → omitted) so a signal
# renders the same Decision section whether it arrives live or via history — the live path
# has no refetch fallback.


def _passthrough_keys(d: dict) -> dict:
    return {k: d[k] for k in ("emission_decision", "declared_confidence", "placement_path") if k in d}


def test_live_history_passthrough_parity_present() -> None:
    from datetime import datetime, timezone

    from booksmart.core.types import SignalGenerated
    from booksmart.websocket.serializers import serialize_signal_generated

    decision = json.loads(_decision_json(emit=True, primary=None))
    payload = _signal_row(
        emission_decision=decision, declared_confidence="MEDIUM"
    )["payload"]  # carries id "SIG-1"
    live = serialize_signal_generated(
        SignalGenerated(
            signal_id="SIG-1",
            instrument="GC",
            signal_type="LONG",
            timestamp=datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc),
            full_signal=payload,
        )
    )
    history = normalize_signal_full({"payload": payload})
    # Both forward the same passthrough keys with the same values.
    assert _passthrough_keys(live) == _passthrough_keys(history)
    assert live["emission_decision"] == decision
    assert live["declared_confidence"] == "MEDIUM"
    assert "placement_path" not in live


def test_live_history_passthrough_parity_absent_byte_identical() -> None:
    from datetime import datetime, timezone

    from booksmart.core.types import SignalGenerated
    from booksmart.websocket.serializers import serialize_signal_generated

    payload = _signal_row()["payload"]  # no emission keys
    live = serialize_signal_generated(
        SignalGenerated(
            signal_id="SIG-1",
            instrument="GC",
            signal_type="LONG",
            timestamp=datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc),
            full_signal=payload,
        )
    )
    history = normalize_signal_full({"payload": payload})
    # Absent on both → omitted identically (pre-Plan-1 signals stay byte-identical).
    assert _passthrough_keys(live) == {}
    assert _passthrough_keys(history) == {}
    for key in ("emission_decision", "declared_confidence", "placement_path"):
        assert key not in live
