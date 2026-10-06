"""P12-0 specialist-runtime history domains (plan §5W2 P12-0).

Three additive ``get_history`` domains over the booksmart_data staging_* tables:
``specialist_findings`` / ``fusion_panels`` / ``staging_market_briefs``. All key on
``generated_at`` (wire cursor), are product-stamped on ``instrument`` since S12, and
pass their JSON/free-text columns through verbatim. Covers the standard paging
contract (multi-page ``before`` walk), the ``params.cycle_id`` filter, the
flow_vote/content pass-through, the 256 KiB page-size guard, and the S12 product
scoping (own-root prefix, no sibling bleed, unattributable rows served to nobody).
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import (
    StagingFusionPanelModel,
    StagingMarketBriefModel,
    StagingMechDirectiveModel,
    StagingSpecialistFindingModel,
    UserSettingModel,  # noqa: F401 — ensure model registered for create_all
)
from booksmart.websocket.history_api import DOMAINS, HistoryApi

BASE = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)

# The six specialist keys per cycle (fusion._FLOW_LEGS + _DIM_OF_KEY).
SPECIALIST_KEYS = (
    "svi",
    "cumulative_delta",
    "liquidity",
    "options",
    "large_trades",
    "volume_profile",
)


@pytest.fixture
async def store():
    """In-memory schema-translated store with ALL tables + a HistoryApi (both the
    pg and bd factories point at the one engine — the schema translate map folds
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


@pytest.fixture(autouse=True)
def _pin_active_root(monkeypatch):
    """Pin the process's own product root the S12 scoping defaults to.

    ``_active_root`` reads the module-level ActiveInstrumentProvider singleton, which
    any earlier test in the session may have rebound; these domains now consult it on
    every no-instrument request, so pin it rather than inherit whatever ran first."""
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))


async def _add(bd, *rows) -> None:
    async with bd.get_bd_session() as session:
        for row in rows:
            session.add(row)


def _finding(generated_at, cycle_id, key, **overrides) -> StagingSpecialistFindingModel:
    base = {
        "generated_at": generated_at,
        "cycle_id": cycle_id,
        "panel_id": f"pan-{cycle_id}",
        # Writers stamp the exchange-qualified contract the orchestrator carries, not
        # the bare root — the scoping has to match through the ":EXCHANGE" suffix.
        "instrument": "GCQ6:COMEX",
        "specialist_key": key,
        "bias": "LONG",
        "state": "TRENDING_LONG",
        "trajectory": "STRENGTHENING",
        "confidence": 0.6,
        "one_line": f"{key} reads long",
        "primary_level": 2350.0,
        "primary_level_role": "support",
        "degraded": False,
        "failure_class": None,
        "retry_count": 0,
        "latency_ms": 1000,
        "provider": "anthropic",
        "model": "claude",
    }
    base.update(overrides)
    return StagingSpecialistFindingModel(**base)


async def _seed_cycles(bd, cycle_epochs) -> None:
    """Seed one full 6-finding panel per (cycle_id, generated_at)."""
    rows = []
    for idx, ts in enumerate(cycle_epochs):
        cycle_id = f"cyc-{idx}"
        for key in SPECIALIST_KEYS:
            rows.append(_finding(ts, cycle_id, key))
    await _add(bd, *rows)


# ── registry / keying ─────────────────────────────────────────────────────────


async def test_three_domains_registered() -> None:
    for domain in ("specialist_findings", "fusion_panels", "staging_market_briefs"):
        assert domain in DOMAINS
        spec = DOMAINS[domain]
        assert spec.ts_attr == "generated_at"
        assert spec.store == "bd"
        # S12: the instrument column exists, so these key like mech_directives —
        # keying="optional" + product_stamped, NOT the old keying="none" that served
        # every terminal all three products' rows off the shared bd DB.
        assert spec.keying == "optional"
        assert spec.key_attr == "instrument"
        assert spec.product_stamped is True


async def test_no_instrument_request_scopes_to_the_process_root(store) -> None:
    bd, api = store
    await _seed_cycles(bd, [BASE])
    out = await api.get_history(
        {"domain": "specialist_findings", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    # No explicit instrument → the reply names the root it scoped to (not ""), and the
    # seeded GC rows still come back through the ":COMEX"-suffixed stamp.
    assert out["instrument"] == "GC"
    assert len(out["rows"]) == len(SPECIALIST_KEYS)


# ── S12 product scoping (every one of the three tables) ───────────────────────
# The three tables share ONE booksmart_data DB with the sibling products, so each
# scoping guarantee has to hold on all three — not just on the findings table that
# happens to carry the richest fixtures.

STAGING_DOMAINS = ("specialist_findings", "fusion_panels", "staging_market_briefs")


def _staging_row(domain, generated_at, cycle_id, instrument):
    """One row of ``domain``'s table stamped with ``instrument`` (None = unattributable)."""
    if domain == "specialist_findings":
        return _finding(generated_at, cycle_id, "svi", instrument=instrument)
    if domain == "fusion_panels":
        return StagingFusionPanelModel(
            generated_at=generated_at, cycle_id=cycle_id, panel_id=f"pan-{cycle_id}",
            instrument=instrument, alignment_score=2.0, dimensions_aligned=2,
            dominant_side="LONG", flow_vote='{"direction": "LONG", "vote": 1}',
            cycle_mode="live_bias", cycle_complete=True,
        )
    return StagingMarketBriefModel(
        generated_at=generated_at, cycle_id=cycle_id, panel_id=f"pan-{cycle_id}",
        instrument=instrument, content="brief body", session="NEW_YORK",
        dimensions_aligned=2, code_dimensions_aligned=2, directive_ok=True,
    )


@pytest.mark.parametrize("domain", STAGING_DOMAINS)
async def test_staging_domain_does_not_bleed_sibling_products(store, domain) -> None:
    """A terminal reads its OWN product's cycles, across a roll, and nothing else.

    Before S12 these were keying="none": one shared bd DB, no filter, so a GC terminal
    was served GC + ES + NQ rows interleaved with nothing on the wire to tell them
    apart. The root PREFIX (not an equality on the resolved contract) is what keeps
    both GC contracts visible across a roll while the siblings stay out.
    """
    bd, api = store
    await _add(
        bd,
        _staging_row(domain, BASE, "cyc-gcq6", "GCQ6:COMEX"),
        _staging_row(domain, BASE, "cyc-gcm6", "GCM6:COMEX"),  # prior contract, same root
        _staging_row(domain, BASE, "cyc-esu6", "ESU6:CME"),
        _staging_row(domain, BASE, "cyc-nqu6", "NQU6:CME"),
    )
    before = int((BASE + timedelta(hours=1)).timestamp())

    own = await api.get_history({"domain": domain, "before": before})
    assert own["instrument"] == "GC"
    assert {r["cycle_id"] for r in own["rows"]} == {"cyc-gcq6", "cyc-gcm6"}

    # An explicit sibling root serves that product only — never the whole table.
    sibling = await api.get_history({"domain": domain, "before": before, "instrument": "ES"})
    assert sibling["instrument"] == "ES"
    assert {r["cycle_id"] for r in sibling["rows"]} == {"cyc-esu6"}


@pytest.mark.parametrize("domain", STAGING_DOMAINS)
async def test_staging_domain_never_serves_unattributable_rows(store, domain) -> None:
    """A NULL-instrument row is served to NO product — the deliberate cost of scoping.

    The 0025/0026 backfills left ~9% of the historical rows unlabelled, all inside the
    post-relaunch window where GC, ES and NQ ran together, and nothing else in the
    database resolves them. SQL NULL never matches LIKE, so they drop out of every
    scoped page. That is the intended ruling, not an oversight: a row that could belong
    to any of the three would otherwise be served under ALL of them at once, which is
    the wrong-label failure 0025 refused to commit. It is a KNOWN, bounded hole in
    pre-fix history, not a silent one.
    """
    bd, api = store
    await _add(
        bd,
        _staging_row(domain, BASE, "cyc-gc", "GCQ6:COMEX"),
        _staging_row(domain, BASE, "cyc-null", None),
    )
    before = int((BASE + timedelta(hours=1)).timestamp())

    for requested in (None, "GC", "ES", "NQ"):
        msg = {"domain": domain, "before": before}
        if requested is not None:
            msg["instrument"] = requested
        rows = (await api.get_history(msg))["rows"]
        assert "cyc-null" not in {r["cycle_id"] for r in rows}, (
            f"{domain}: unattributable row served to {requested or 'the own-root default'}"
        )
    # …and the row that IS attributable is still served, so the guard scopes rather
    # than empties the page.
    own = await api.get_history({"domain": domain, "before": before})
    assert {r["cycle_id"] for r in own["rows"]} == {"cyc-gc"}


# ── specialist_findings: fields, ascending, cycle_id filter, paging ───────────


async def test_specialist_findings_fields_and_ascending(store) -> None:
    bd, api = store
    ts_list = [BASE + timedelta(hours=i) for i in range(2)]
    await _seed_cycles(bd, ts_list)
    out = await api.get_history(
        {"domain": "specialist_findings", "before": int((BASE + timedelta(hours=3)).timestamp())}
    )
    rows = out["rows"]
    assert len(rows) == 2 * len(SPECIALIST_KEYS)
    # ascending by generated_at
    assert [r["generated_at"] for r in rows] == sorted(r["generated_at"] for r in rows)
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["specialist_findings"])
    assert fields <= set(rows[0].keys())
    assert {r["specialist_key"] for r in rows} == set(SPECIALIST_KEYS)


async def test_specialist_findings_cycle_id_filter(store) -> None:
    bd, api = store
    ts_list = [BASE + timedelta(hours=i) for i in range(3)]
    await _seed_cycles(bd, ts_list)
    out = await api.get_history(
        {
            "domain": "specialist_findings",
            "before": int((BASE + timedelta(hours=5)).timestamp()),
            "params": {"cycle_id": "cyc-1"},
        }
    )
    rows = out["rows"]
    assert len(rows) == len(SPECIALIST_KEYS)
    assert {r["cycle_id"] for r in rows} == {"cyc-1"}


async def test_specialist_findings_multipage_before_walk(store) -> None:
    bd, api = store
    # 3 hourly cycles × 6 findings. Page a full cycle at a time via `before`.
    ts_list = [BASE + timedelta(hours=i) for i in range(3)]
    await _seed_cycles(bd, ts_list)

    before = int((BASE + timedelta(hours=5)).timestamp())
    page1 = await api.get_history(
        {"domain": "specialist_findings", "before": before, "limit": len(SPECIALIST_KEYS)}
    )
    # The whole newest generated_at group is returned (never split) — 6 rows, cyc-2.
    assert {r["cycle_id"] for r in page1["rows"]} == {"cyc-2"}

    # The bd store round-trips DateTime(timezone=True) as a NAIVE ISO string under
    # SQLite, so pin UTC before deriving the epoch (house pattern, test_history_api).
    oldest = min(
        datetime.fromisoformat(r["generated_at"]).replace(tzinfo=timezone.utc).timestamp()
        for r in page1["rows"]
    )
    page2 = await api.get_history(
        {"domain": "specialist_findings", "before": int(oldest), "limit": len(SPECIALIST_KEYS)}
    )
    # Strictly before → the previous cycle, disjoint from page1.
    assert {r["cycle_id"] for r in page2["rows"]} == {"cyc-1"}
    assert (
        {r["panel_id"] for r in page1["rows"]} & {r["panel_id"] for r in page2["rows"]} == set()
    )

    # Page to the very start → empty page = end-of-history.
    empty = await api.get_history(
        {"domain": "specialist_findings", "before": int(BASE.timestamp())}
    )
    assert empty["rows"] == []


async def test_specialist_findings_degraded_and_null_cycle_id(store) -> None:
    bd, api = store
    # A degraded row (failure_class) and a null-cycle_id row must serialize cleanly.
    await _add(
        bd,
        _finding(BASE, None, "svi", degraded=True, failure_class="timeout",
                 bias=None, confidence=None, retry_count=2),
    )
    out = await api.get_history(
        {"domain": "specialist_findings", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    row = out["rows"][0]
    assert row["cycle_id"] is None
    assert row["degraded"] is True
    assert row["failure_class"] == "timeout"
    assert row["bias"] is None
    assert row["confidence"] is None


async def test_specialist_findings_carry_cells(store) -> None:
    bd, api = store
    delta_cells = {"timeframes": [], "session_delta": 5.0}
    await _add(
        bd,
        _finding(BASE, "cyc-0", "cumulative_delta", cells=delta_cells),
        _finding(BASE, "cyc-0", "svi"),
    )
    out = await api.get_history(
        {"domain": "specialist_findings", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    by_key = {row["specialist_key"]: row for row in out["rows"]}
    assert by_key["cumulative_delta"]["cells"] == delta_cells
    assert by_key["svi"]["cells"] is None


# ── fusion_panels: flow_vote passthrough (no server-side parse) ────────────────


async def test_fusion_panels_flow_vote_passthrough(store) -> None:
    bd, api = store
    flow_vote = '{"direction": "SHORT", "vote": -1, "agreement": "COHERENT", "quality": "durable"}'
    await _add(
        bd,
        StagingFusionPanelModel(
            generated_at=BASE, cycle_id="cyc-0", panel_id="pan-0", alignment_score=2.5,
            dimensions_aligned=2, long_alignment_score=0.0, short_alignment_score=2.5,
            dominant_side="SHORT", shared_level_weight=1.5, flow_vote=flow_vote,
            cycle_mode="FULL", cycle_complete=True, instrument="GCQ6:COMEX",
        ),
    )
    out = await api.get_history(
        {"domain": "fusion_panels", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    row = out["rows"][0]
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["fusion_panels"])
    assert fields <= set(row.keys())
    # flow_vote is passed through VERBATIM (byte-identical string, no server parse).
    assert row["flow_vote"] == flow_vote
    assert json.loads(row["flow_vote"])["direction"] == "SHORT"
    assert row["dominant_side"] == "SHORT"
    assert row["shared_level_weight"] == 1.5



async def test_staging_market_briefs_fields(store) -> None:
    bd, api = store
    content = "<brief_directive>\nregime: TREND\nbias: SHORT\nconviction: HIGH\nprimary_p: 0.6\n</brief_directive>"
    await _add(
        bd,
        StagingMarketBriefModel(
            generated_at=BASE, cycle_id="cyc-0", panel_id="pan-0", session="NEW_YORK",
            dimensions_aligned=2, code_dimensions_aligned=3, directive_ok=False,
            directive_repaired=True, content=content, instrument="GCQ6:COMEX",
        ),
    )
    out = await api.get_history(
        {"domain": "staging_market_briefs", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    row = out["rows"][0]
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["staging_market_briefs"])
    assert fields <= set(row.keys())
    assert row["content"] == content
    assert row["directive_ok"] is False
    assert row["directive_repaired"] is True
    # LLM/code count divergence is preserved for the fusion-strip badge.
    assert row["dimensions_aligned"] == 2
    assert row["code_dimensions_aligned"] == 3


# ── page-size guard (D27) ─────────────────────────────────────────────────────


async def test_specialist_findings_page_under_256kib(store) -> None:
    bd, api = store
    # Seed many cycles worth of findings (each with a chunky one_line) across
    # distinct generated_at timestamps; the page must stay under 256 KiB.
    rows = []
    for i in range(400):
        ts = BASE + timedelta(minutes=i)
        for key in SPECIALIST_KEYS:
            rows.append(_finding(ts, f"cyc-{i}", key, one_line="x" * 200))
    await _add(bd, *rows)
    out = await api.get_history(
        {
            "domain": "specialist_findings",
            "before": int((BASE + timedelta(days=1)).timestamp()),
            "limit": 1000,
        }
    )
    assert 0 < len(out["rows"]) <= 1000
    assert len(json.dumps(out).encode("utf-8")) < 256 * 1024


# ── mech_directives (P12-1 Plan 3): keying="optional" + product_stamped, LEAN subset ──
# Unlike the P12-0 trio, this domain is product-stamped (instrument column). With no
# explicit instrument it scopes to the process's own product root (prefix), matching all of
# a root's contracts across a roll while excluding sibling products.


def _mech(generated_at, cycle_id, **overrides) -> StagingMechDirectiveModel:
    base = {
        "generated_at": generated_at,
        "created_at": generated_at,
        "cycle_id": cycle_id,
        "panel_id": f"pan-{cycle_id}" if cycle_id else None,
        "instrument": "GC",
        "brief_mode": "shadow",
        "bias": "LONG",
        "brain_bias": "LONG",
        "match_bias": True,
    }
    base.update(overrides)
    return StagingMechDirectiveModel(**base)


async def test_mech_directives_registered_optional_keying() -> None:
    spec = DOMAINS["mech_directives"]
    assert spec.ts_attr == "generated_at"
    assert spec.store == "bd"
    assert spec.keying == "optional"
    assert spec.key_attr == "instrument"
    # product_stamped: no-explicit requests scope to the process root (prefix), not bleed.
    assert spec.product_stamped is True


async def test_mech_directives_fields_and_ascending(store) -> None:
    bd, api = store
    await _add(bd, _mech(BASE, "cyc-0"), _mech(BASE + timedelta(hours=1), "cyc-1"))
    out = await api.get_history(
        {"domain": "mech_directives", "before": int((BASE + timedelta(hours=3)).timestamp())}
    )
    rows = out["rows"]
    assert len(rows) == 2
    assert [r["generated_at"] for r in rows] == sorted(r["generated_at"] for r in rows)
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["mech_directives"])
    # LEAN subset — EXACTLY the 7 contract fields, none of the heavy text columns.
    assert set(rows[0].keys()) == fields
    assert "rules_fired" not in rows[0]
    assert "digest_text" not in rows[0]


async def test_mech_directives_product_root_prefix_scoping_and_rolls(store, monkeypatch) -> None:
    """Rows are stamped with the RESOLVED CONTRACT (the mech row's ``instrument`` is the
    orchestrator's ``active_instrument`` — e.g. ``GCQ6:COMEX``). With no explicit instrument
    the domain scopes to THIS process's own root as a PREFIX, so both GC contracts match
    across a roll while the sibling product is excluded — no cross-product bleed."""
    from booksmart.websocket.history_api import HistoryApi

    bd, api = store
    await _add(
        bd,
        _mech(BASE, "cyc-gcq6", instrument="GCQ6:COMEX"),
        _mech(BASE, "cyc-gcz6", instrument="GCZ6:COMEX"),  # prior contract
        _mech(BASE, "cyc-esu6", instrument="ESU6:CME"),  # sibling product
    )
    before = int((BASE + timedelta(hours=1)).timestamp())
    # No explicit instrument → scope to the process root "GC" (prefix); both GC contracts,
    # ES excluded.
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))
    default_scoped = await api.get_history({"domain": "mech_directives", "before": before})
    assert default_scoped["instrument"] == "GC"
    assert {r["cycle_id"] for r in default_scoped["rows"]} == {"cyc-gcq6", "cyc-gcz6"}
    # An explicit sibling product → product-scoped rows only.
    scoped = await api.get_history(
        {"domain": "mech_directives", "before": before, "instrument": "ES"}
    )
    assert scoped["instrument"] == "ES"
    assert {r["cycle_id"] for r in scoped["rows"]} == {"cyc-esu6"}


async def test_mech_directives_null_match_bias_passthrough(store) -> None:
    bd, api = store
    # A mech-mode row: no brain reference → brain_bias + match_bias NULL by design;
    # the mech bias still renders (brief_mode disambiguates from a shadow reference miss).
    await _add(
        bd, _mech(BASE, "cyc-mech", brief_mode="mech", brain_bias=None, match_bias=None)
    )
    out = await api.get_history(
        {"domain": "mech_directives", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    row = out["rows"][0]
    assert row["brief_mode"] == "mech"
    assert row["brain_bias"] is None
    assert row["match_bias"] is None
    assert row["bias"] == "LONG"


async def test_mech_directives_multipage_before_walk(store) -> None:
    bd, api = store
    await _add(bd, *[_mech(BASE + timedelta(hours=i), f"cyc-{i}") for i in range(3)])
    before = int((BASE + timedelta(hours=5)).timestamp())
    page1 = await api.get_history({"domain": "mech_directives", "before": before, "limit": 1})
    assert {r["cycle_id"] for r in page1["rows"]} == {"cyc-2"}
    oldest = min(
        datetime.fromisoformat(r["generated_at"]).replace(tzinfo=timezone.utc).timestamp()
        for r in page1["rows"]
    )
    page2 = await api.get_history({"domain": "mech_directives", "before": int(oldest), "limit": 1})
    assert {r["cycle_id"] for r in page2["rows"]} == {"cyc-1"}
    empty = await api.get_history(
        {"domain": "mech_directives", "before": int(BASE.timestamp())}
    )
    assert empty["rows"] == []


def test_wire_columns_cover_every_normalized_field():
    """_WIRE_COLUMNS projection drift-guard (ultra-review 2026-07-20): every
    attribute normalize_specialist_finding_history reads must be selected, or
    projected Rows raise AttributeError at runtime."""
    from booksmart.websocket.history_api import (
        _WIRE_COLUMNS,
        normalize_specialist_finding_history,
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

    probe = _Probe(_WIRE_COLUMNS["specialist_findings"])
    normalize_specialist_finding_history(probe)
    # And the projection lists nothing the normalizer never touches.
    unused = set(_WIRE_COLUMNS["specialist_findings"]) - probe.touched
    assert not unused, f"_WIRE_COLUMNS selects unread columns: {sorted(unused)}"
