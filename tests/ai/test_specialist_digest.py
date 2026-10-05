"""Phase 7 — the specialist GO/NO-GO digest reads the seeded staging tables.

``build_digest_text`` summarises ``staging_specialist_findings`` (G1 well-formed)
and ``staging_market_briefs`` (G2 directive-match); ``publish_specialist_digest``
is guarded by a thread-id-0 check (mirroring the flow-analyst post guard) so it
posts only when a staging thread is configured.
"""

from __future__ import annotations

import pytest

from booksmart.ai.specialists.contract import STATE_ENUMS, Finding
from booksmart.ai.specialists.runtime import SpecialistPanel
from booksmart.monitoring.specialist_findings_digest import (
    build_digest_text,
    publish_specialist_digest,
)
from booksmart.signals import repository as signal_repository


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


@pytest.fixture(autouse=True)
def _pin_active_root(monkeypatch):
    """Pin the product root the digest scopes itself to (S12).

    Pins the ActiveInstrumentProvider SINGLETON rather than the digest's own import of
    it: the singleton is process-global and any earlier test in the session may have
    rebound it, and pinning at the source keeps these assertions about the scoping and
    not about how the digest happens to reach the root."""
    from types import SimpleNamespace

    from booksmart.core import active_instrument

    monkeypatch.setattr(active_instrument, "_provider", SimpleNamespace(root_symbol="GC"))


def _finding(key: str, *, degraded: bool, failure_class: str = "empty") -> Finding:
    return Finding(
        specialist_key=key,
        bias="NEUTRAL" if degraded else "LONG",
        state=sorted(STATE_ENUMS[key])[0],
        trajectory="STABLE",
        confidence=0.0 if degraded else 0.7,
        one_line="x",
        report=None,
        primary_level=None,
        primary_level_role=None,
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=failure_class if degraded else None,
        raw="",
    )


def _seed_panel(*, degraded_keys=(), failure_class: str = "empty") -> SpecialistPanel:
    keys = sorted(STATE_ENUMS)
    findings = {
        k: _finding(k, degraded=k in degraded_keys, failure_class=failure_class) for k in keys
    }
    invoked = tuple(k for k in keys if k not in degraded_keys)
    return SpecialistPanel(
        findings=findings, generated_at=0.0, cycle_id="c-digest", panel_id="p-digest",
        invoked_keys=invoked, latency_by_key=dict.fromkeys(invoked, 10.0),
    )


async def test_digest_text_summarises_seeded_findings(_init_bd):
    panel = _seed_panel(degraded_keys={"options"})
    await signal_repository.save_staging_specialist_findings(
        panel, latency_ms=20, instrument="GCQ6:COMEX"
    )

    text = await build_digest_text()
    assert "Specialist runtime digest" in text
    assert f"findings: {len(panel.findings)}" in text
    assert "degraded 1" in text
    # one degraded of six ⇒ 83.3% well-formed ⇒ below the 90% NO-GO floor.
    assert "G1 well-formed: 83.3%" in text
    assert "[NO-GO]" in text
    assert "options:1" in text


async def test_digest_counts_degraded_findings_by_failure_class(_init_bd):
    for failure_class in ("stale_clock", "warmup"):
        await signal_repository.save_staging_specialist_findings(
            _seed_panel(degraded_keys={"svi"}, failure_class=failure_class),
            latency_ms=20,
            instrument="GCQ6:COMEX",
        )

    text = await build_digest_text()
    assert "stale_clock:1" in text, f"digest has no stale_clock cause count:\n{text}"
    assert "warmup:1" in text, f"digest has no warmup cause count:\n{text}"


async def test_digest_includes_mech_directive_section(_init_bd):
    """The digest carries a MECH DIRECTIVE section (Plan 3 C.1) with the diff cells
    from ``summarize_mech_directive_diff`` — a shadow row (brain populated) drives
    the match/WAIT cells; a mech-mode row feeds only the rule-fire histogram."""
    from booksmart.ai.mech_directive import MechDirective

    def _md(regime, bias, conv, p, rules):
        return MechDirective(
            regime=regime, bias=bias, conviction=conv, primary_p=p,
            dimensions_aligned=0, invalidation="SVI_REGIME:CHOPPY", squeeze_watch="NONE",
            alt1_bias="SHORT", alt1_p=0.30, alt1_activation="SVI_REGIME:CHOPPY",
            alt2_bias="NEUTRAL", alt2_p=0.20, alt2_activation="SVI_REGIME:CHOPPY",
            rules_fired=list(rules), digest_text="d", directive_block="<brief_directive>",
        )

    # shadow row — brain populated, all match, both non-WAIT.
    await signal_repository.save_staging_mech_directive(
        _md("CONTINUATION_UP", "LONG", "STRONG", 0.70, ["R3 x"]),
        brief_mode="shadow", cycle_id="d1", instrument="GCM6",
        brain_regime="CONTINUATION_UP", brain_bias="LONG",
        brain_conviction="STRONG", brain_primary_p=0.70, brain_malformed=False,
    )
    # mech row — histogram only.
    await signal_repository.save_staging_mech_directive(
        _md("BALANCE", "NEUTRAL", "WAIT", 0.30, ["R6 y"]),
        brief_mode="mech", cycle_id="d2", instrument="GCM6",
    )

    text = await build_digest_text()
    # The section is labelled ALL products: staging_mech_directives is outside the S12
    # three-table scope, so this block still blends GC/ES/NQ under a product-scoped
    # digest and says so rather than borrowing the header's root.
    assert "MECH DIRECTIVE diff (last 24h, ALL products)" in text
    assert "rows: 2" in text
    assert "bias match: 100.0%" in text  # the one brain-compared row matched
    assert "WAIT agreement: both 0 / brain-only 0 / mech-only 0" in text
    # Histogram counts BOTH rows (incl. the mech-mode row's R6).
    assert "rules fired: R3:1, R6:1" in text


async def test_digest_counts_only_its_own_product(_init_bd):
    """S12: the digest reports THIS process's product, not all three blended.

    GC, ES and NQ each run this job against the ONE shared booksmart_data DB. Unscoped,
    every container printed the same numbers and the G1 rate averaged three products
    whose degradation spread is enormous — a blended rate names the wrong specialists,
    which is the entire reason the instrument column exists. Here the sibling panel is
    fully degraded: if its rows leaked in, the well-formed rate would move.
    """
    from booksmart.core.booksmart_data_models import StagingMarketBriefModel

    await signal_repository.save_staging_specialist_findings(
        _seed_panel(degraded_keys={"options"}), latency_ms=20, instrument="GCQ6:COMEX"
    )
    await signal_repository.save_staging_specialist_findings(
        _seed_panel(degraded_keys=set(STATE_ENUMS)), latency_ms=20, instrument="ESU6:CME"
    )
    # G2 reads staging_market_briefs — scope it on the same axis: the sibling's brief
    # has directive_ok False, so a leak drags the 100% match rate down.
    await signal_repository.save_staging_market_brief(
        "gc brief", cycle_id="c-gc", directive_ok=True, instrument="GCQ6:COMEX"
    )
    await signal_repository.save_staging_market_brief(
        "es brief", cycle_id="c-es", directive_ok=False, instrument="ESU6:CME"
    )

    # `panels` and `complete_cycles` are the OTHER two scoped queries in
    # summarize_staging_specialist_findings. Review caught that the assertions below
    # left both unguarded — unscoping either one individually kept the whole suite
    # green, because save_staging_specialist_findings writes no fusion row (so both
    # counts were 0 either way) and complete_cycles is never rendered in the digest
    # text at all. Seed a real sibling panel on each axis so all four queries are
    # pinned, not two.
    from booksmart.ai.specialists.fusion import fuse_panel

    for cycle_id, instrument in (("fp-gc", "GCQ6:COMEX"), ("fp-es", "ESU6:CME")):
        await signal_repository.save_staging_fusion_panel(
            fuse_panel(_seed_panel()), cycle_id=cycle_id, instrument=instrument
        )
        # Only a fully-persisted cycle counts toward complete_cycles (Phase 6).
        await signal_repository.mark_specialist_cycle_complete(cycle_id)

    text = await build_digest_text()
    # The header names the product the counts describe.
    assert "Specialist runtime digest — GC (last 24h)" in text
    panel_size = len(_seed_panel().findings)
    assert f"findings: {panel_size} (degraded 1)" in text
    assert "G1 well-formed: 83.3%" in text
    assert f"briefs: {1}" in text
    assert "G2 directive-match: 100.0%" in text
    # One GC panel, not the two that exist — this kills the "unscope panels only" mutant.
    assert "panels: 1" in text

    # complete_cycles never reaches the rendered text, so assert it at the source.
    from datetime import datetime, timedelta, timezone

    since = datetime.now(timezone.utc) - timedelta(hours=24)
    scoped = await signal_repository.summarize_staging_specialist_findings(
        since, instrument="GC"
    )
    assert scoped["complete_cycles"] == 1
    blended = await signal_repository.summarize_staging_specialist_findings(since)
    assert blended["complete_cycles"] == 2  # both products, when unscoped

    # The sibling's rows are still THERE — they are excluded by scope, not missing.
    async with _init_bd.get_bd_session() as db:
        from sqlalchemy import func, select

        total = (
            await db.execute(
                select(func.count()).select_from(
                    signal_repository.StagingSpecialistFindingModel
                )
            )
        ).scalar_one()
        briefs = (
            await db.execute(select(func.count()).select_from(StagingMarketBriefModel))
        ).scalar_one()
    assert total == 2 * panel_size
    assert briefs == 2


async def test_digest_excludes_unattributable_rows(_init_bd):
    """Rows the S12 backfills could not label count toward NO product.

    ~9% of the historical rows are NULL-instrument, all inside the post-relaunch window
    where the three products ran together, and nothing else in the database resolves
    them. They drop out of every scoped read (SQL NULL never matches LIKE). Deliberate:
    counting an unresolvable row toward whichever product asks would put it in all three
    denominators at once — the wrong label 0025 ruled is worse than an absent one.
    """
    await signal_repository.save_staging_specialist_findings(
        _seed_panel(degraded_keys={"options"}), latency_ms=20, instrument="GCQ6:COMEX"
    )
    # A legacy pre-S12 write: no instrument, and fully degraded so a leak is visible.
    await signal_repository.save_staging_specialist_findings(
        _seed_panel(degraded_keys=set(STATE_ENUMS)), latency_ms=20
    )

    text = await build_digest_text()
    panel_size = len(_seed_panel().findings)
    assert f"findings: {panel_size} (degraded 1)" in text
    assert "G1 well-formed: 83.3%" in text

    # The unscoped view (instrument=None) still reaches them, so the rows are excluded
    # from the per-product digest rather than unreachable.
    from datetime import datetime, timedelta, timezone

    since = datetime.now(timezone.utc) - timedelta(hours=24)
    unscoped = await signal_repository.summarize_staging_specialist_findings(since)
    assert unscoped["findings_total"] == 2 * panel_size


async def test_digest_reports_the_excluded_unattributable_count(_init_bd):
    """The NULL-instrument hole is SAID, not just documented.

    Excluded rows previously just stopped appearing: the shortfall was visible to a
    code reviewer reading the docstring and to nobody reading the digest. The counts
    sit next to the three denominators they shorten, and the line renders only when
    something was actually excluded — the set is frozen (the deployed write path stamps
    every new row), so a non-zero count in a 24h window means the stamp regressed.
    """
    from booksmart.ai.specialists.fusion import fuse_panel

    await signal_repository.save_staging_specialist_findings(
        _seed_panel(degraded_keys={"options"}), latency_ms=20, instrument="GCQ6:COMEX"
    )
    await signal_repository.save_staging_market_brief(
        "gc brief", cycle_id="c-gc", directive_ok=True, instrument="GCQ6:COMEX"
    )
    await signal_repository.save_staging_fusion_panel(
        fuse_panel(_seed_panel()), cycle_id="fp-gc", instrument="GCQ6:COMEX"
    )
    # Legacy pre-S12 writes on all three tables: no instrument ⇒ excluded from every
    # product (SQL NULL never matches LIKE).
    await signal_repository.save_staging_specialist_findings(
        _seed_panel(), latency_ms=20
    )
    await signal_repository.save_staging_market_brief(
        "orphan brief", cycle_id="c-orphan", directive_ok=False
    )
    await signal_repository.save_staging_fusion_panel(
        fuse_panel(_seed_panel()), cycle_id="fp-orphan"
    )

    # Two unattributable rows the count must NOT reach, because neither is inside the
    # denominators it qualifies: one outside the 24h window, one on a RETIRED
    # specialist key (the roster filter the findings query itself applies). Without
    # both, the line reports a whole-table tally that never drops to zero.
    from datetime import datetime, timedelta, timezone

    from booksmart.core.booksmart_data import get_bd_session
    from booksmart.core.booksmart_data_models import StagingMarketBriefModel

    now = datetime.now(timezone.utc)
    async with get_bd_session() as db:
        db.add(
            StagingMarketBriefModel(
                panel_id="p-old", cycle_id="c-old", content="old brief",
                directive_ok=False, generated_at=now - timedelta(hours=48),
            )
        )
        db.add(
            signal_repository.StagingSpecialistFindingModel(
                panel_id="p-retired", cycle_id="c-retired",
                specialist_key="flow_analyst", generated_at=now,
            )
        )

    panel_size = len(_seed_panel().findings)
    text = await build_digest_text()
    assert (
        f"excluded (no instrument): findings {panel_size}, panels 1, briefs 1" in text
    )
    # The counts are separate from the scoped denominators, which stay short.
    assert f"findings: {panel_size} (degraded 1)" in text
    assert "panels: 1  briefs: 1" in text

    since = now - timedelta(hours=24)
    scoped = await signal_repository.summarize_staging_specialist_findings(
        since, instrument="GC"
    )
    assert scoped["excluded_findings"] == panel_size
    assert scoped["excluded_panels"] == 1
    assert scoped["excluded_briefs"] == 1
    # The unscoped view excludes nothing, so it has nothing to report.
    blended = await signal_repository.summarize_staging_specialist_findings(since)
    assert blended["excluded_findings"] == 0
    assert blended["excluded_panels"] == 0
    assert blended["excluded_briefs"] == 0


async def test_a_retired_specialist_key_stays_out_of_the_findings_counts(_init_bd):
    from datetime import datetime, timedelta, timezone

    from booksmart.core.booksmart_data import get_bd_session

    await signal_repository.save_staging_specialist_findings(
        _seed_panel(), latency_ms=20, instrument="GCQ6:COMEX"
    )
    now = datetime.now(timezone.utc)
    async with get_bd_session() as db:
        db.add(
            signal_repository.StagingSpecialistFindingModel(
                panel_id="p-retired", cycle_id="c-retired", instrument="GCQ6:COMEX",
                specialist_key="volume_profile", degraded=True, generated_at=now,
            )
        )

    panel_size = len(_seed_panel().findings)
    since = now - timedelta(hours=24)
    scoped = await signal_repository.summarize_staging_specialist_findings(
        since, instrument="GC"
    )
    unscoped = await signal_repository.summarize_staging_specialist_findings(since)
    for view, summary in (("scoped", scoped), ("unscoped", unscoped)):
        assert summary["findings_total"] == panel_size, (
            f"{view}: expected findings_total {panel_size}, "
            f"found {summary['findings_total']}"
        )
        assert "volume_profile" not in summary["degraded_by_key"], (
            f"{view}: expected no volume_profile key in degraded_by_key, "
            f"found {summary['degraded_by_key']}"
        )


async def test_digest_excluded_line_appears_only_when_something_is_excluded(_init_bd):
    # Every row stamped ⇒ no hole ⇒ no line. A "0 excluded" line every day is noise the
    # operator learns to skip past, which is how the hole stayed invisible.
    from booksmart.ai.specialists.fusion import fuse_panel

    await signal_repository.save_staging_specialist_findings(
        _seed_panel(), latency_ms=20, instrument="GCQ6:COMEX"
    )
    assert "excluded (no instrument)" not in await build_digest_text()

    # ANY of the three tables raises it on its own — a panels-only hole must not stay
    # silent just because the findings table is clean.
    await signal_repository.save_staging_fusion_panel(
        fuse_panel(_seed_panel()), cycle_id="fp-orphan"
    )
    assert (
        "excluded (no instrument): findings 0, panels 1, briefs 0"
        in await build_digest_text()
    )


async def test_digest_per_call_latency_persisted_not_shared(_init_bd):
    # The per-key latency the runtime measured is persisted per row (not one shared
    # panel latency stamped on every finding). Cache-hit/no-call keys carry None.
    panel = _seed_panel(degraded_keys={"options"})  # options DEFER (no call)
    await signal_repository.save_staging_specialist_findings(
        panel, latency_ms=999, instrument="GCQ6:COMEX"
    )

    from sqlalchemy import select

    async with _init_bd.get_bd_session() as db:
        rows = {
            r.specialist_key: r.latency_ms
            for r in (
                await db.execute(select(signal_repository.StagingSpecialistFindingModel))
            ).scalars().all()
        }
    # An invoked key carries its real per-call latency (10ms), NOT the 999 panel ms.
    assert rows["svi"] == 10
    # The degraded (no-call) options key made no call ⇒ no per-call latency.
    assert rows["options"] is None


async def test_publish_guarded_by_thread_id_zero(_init_bd):
    panel = _seed_panel()
    await signal_repository.save_staging_specialist_findings(
        panel, latency_ms=20, instrument="GCQ6:COMEX"
    )

    posted: list[str] = []

    class _Bot:
        async def broadcast_signal_staging_text(self, text):
            posted.append(text)

    # thread id 0 ⇒ not configured ⇒ no post.
    assert await publish_specialist_digest(_Bot(), staging_thread_id=0) is False
    assert posted == []

    # configured thread ⇒ posts the digest text.
    assert await publish_specialist_digest(_Bot(), staging_thread_id=123) is True
    assert posted and "Specialist runtime digest" in posted[0]


async def test_publish_through_real_bot_staging_method(_init_bd):
    # The real TelegramBot now carries ``broadcast_signal_staging_text`` so the
    # poster no longer hits its ``no_poster`` branch; it routes to the staging
    # Signals thread.
    from unittest.mock import AsyncMock

    from booksmart.telegram.bot import BookSmartBot

    panel = _seed_panel()
    await signal_repository.save_staging_specialist_findings(
        panel, latency_ms=20, instrument="GCQ6:COMEX"
    )

    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        signals_thread_id=4,
        signals_staging_thread_id=77,
    )
    bot._send_to_topic = AsyncMock()

    assert await publish_specialist_digest(bot, staging_thread_id=77) is True
    bot._send_to_topic.assert_awaited_once()
    thread_id, text = bot._send_to_topic.call_args.args
    assert thread_id == 77
    assert "Specialist runtime digest" in text
