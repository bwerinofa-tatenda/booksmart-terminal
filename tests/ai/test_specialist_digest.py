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


def _finding(key: str, *, degraded: bool) -> Finding:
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
        failure_class="empty" if degraded else None,
        raw="",
    )


def _seed_panel(*, degraded_keys=()) -> SpecialistPanel:
    keys = sorted(STATE_ENUMS)
    findings = {k: _finding(k, degraded=k in degraded_keys) for k in keys}
    invoked = tuple(k for k in keys if k not in degraded_keys)
    return SpecialistPanel(
        findings=findings, generated_at=0.0, cycle_id="c-digest", panel_id="p-digest",
        invoked_keys=invoked, latency_by_key={k: 10.0 for k in invoked},
    )


async def test_digest_text_summarises_seeded_findings(_init_bd):
    panel = _seed_panel(degraded_keys={"options"})
    await signal_repository.save_staging_specialist_findings(panel, latency_ms=20)

    text = await build_digest_text()
    assert "Specialist runtime digest" in text
    assert f"findings: {len(panel.findings)}" in text
    assert "degraded 1" in text
    # one degraded of six ⇒ 83.3% well-formed ⇒ below the 90% NO-GO floor.
    assert "G1 well-formed: 83.3%" in text
    assert "[NO-GO]" in text
    assert "options:1" in text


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
    assert "MECH DIRECTIVE diff (last 24h)" in text
    assert "rows: 2" in text
    assert "bias match: 100.0%" in text  # the one brain-compared row matched
    assert "WAIT agreement: both 0 / brain-only 0 / mech-only 0" in text
    # Histogram counts BOTH rows (incl. the mech-mode row's R6).
    assert "rules fired: R3:1, R6:1" in text


async def test_digest_per_call_latency_persisted_not_shared(_init_bd):
    # The per-key latency the runtime measured is persisted per row (not one shared
    # panel latency stamped on every finding). Cache-hit/no-call keys carry None.
    panel = _seed_panel(degraded_keys={"options"})  # options DEFER (no call)
    await signal_repository.save_staging_specialist_findings(panel, latency_ms=999)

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
    await signal_repository.save_staging_specialist_findings(panel, latency_ms=20)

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
    await signal_repository.save_staging_specialist_findings(panel, latency_ms=20)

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
