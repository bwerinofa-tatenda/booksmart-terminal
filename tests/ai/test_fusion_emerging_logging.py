"""Phase 5 / P3 — decision-8 rich logging for the EMERGING advisory lean.

Each EMERGING event is persisted to ``staging_fusion_panels`` with an ``advisory``
marker folded into the existing ``flow_vote`` JSON blob (a ``Text`` column — NO
migration). Together with the row's ``direction`` (in the same blob), ``generated_at``
(the timestamp), and ``cycle_id`` (the join key to any resulting signal), the A/B
analysis can isolate EMERGING events and reconstruct subsequent-COHERENT follow-through
from later same-instrument rows — no synchronous back-reference or new column required.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from time import time as _now

import pytest

from booksmart.ai.specialists.contract import Finding
from booksmart.ai.specialists.fusion import fuse_panel
from booksmart.ai.specialists.runtime import SpecialistPanel


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


def _f(key, bias, state):
    return Finding(
        specialist_key=key, bias=bias, state=state, trajectory="STABLE",
        confidence=0.7, one_line="x", report=None, primary_level=None,
        primary_level_role=None, degraded=False, missing_cross_inputs=(),
        retry_count=0, failure_class=None, raw="",
    )


def _panel(findings):
    return SpecialistPanel(
        findings=findings, generated_at=_now(), cycle_id="c1", panel_id="p-emerging",
    )


async def _read_flow_vote(row_id):
    from sqlalchemy import select

    from booksmart.core.booksmart_data import get_bd_session
    from booksmart.signals.repository import StagingFusionPanelModel

    async with get_bd_session() as db:
        row = (
            await db.execute(
                select(StagingFusionPanelModel).where(StagingFusionPanelModel.id == row_id)
            )
        ).scalars().one()
        return json.loads(row.flow_vote), row.generated_at, row.cycle_id


async def _seed_staging_signal(**kwargs):
    from booksmart.core.booksmart_data import get_bd_session
    from booksmart.signals.repository import StagingSignalModel

    async with get_bd_session() as db:
        db.add(StagingSignalModel(**kwargs))


async def test_emerging_event_persists_advisory_marker(_init_bd):
    from booksmart.signals.repository import save_staging_fusion_panel

    # A single leading directional leg (svi LONG) with the other flow legs NEUTRAL —
    # EXACTLY ONE non-zero sign — is the EMERGING lean per the model-facing contract.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "BALANCED"),
        "buysell_program": _f("buysell_program", "NEUTRAL", "BALANCED"),
    }
    fusion = fuse_panel(_panel(findings), emerging_enabled=True)
    assert fusion.flow_vote.agreement == "EMERGING"

    row_id = await save_staging_fusion_panel(
        fusion, cycle_id="cyc-emg", cycle_mode="shadow_compare"
    )
    assert row_id > 0
    fv_json, generated_at, cycle_id = await _read_flow_vote(row_id)
    # decision-8: the advisory marker + direction ride the flow_vote blob; the
    # timestamp is generated_at; cycle_id is the resulting-signal join key.
    assert fv_json["advisory"] is True
    assert fv_json["agreement"] == "EMERGING"
    assert fv_json["direction"] == "LONG"
    assert fv_json["vote"] == 0
    assert generated_at is not None
    assert cycle_id == "cyc-emg"


async def test_coherent_event_is_not_marked_advisory(_init_bd):
    from booksmart.signals.repository import save_staging_fusion_panel

    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "buysell_program": _f("buysell_program", "LONG", "BUY_PROGRAM"),
    }
    fusion = fuse_panel(_panel(findings), emerging_enabled=True)
    assert fusion.flow_vote.agreement == "COHERENT"

    row_id = await save_staging_fusion_panel(
        fusion, cycle_id="cyc-coh", cycle_mode="shadow_compare"
    )
    fv_json, _, _ = await _read_flow_vote(row_id)
    # A counted (COHERENT) vote is NOT advisory: the marker key is OMITTED entirely
    # (dark-default inert — the blob is byte-identical to the pre-P3 4-key payload), so
    # the A/B filter, which keys off the PRESENCE of "advisory", never picks it up.
    assert "advisory" not in fv_json
    assert fv_json["agreement"] == "COHERENT"
    assert fv_json["vote"] == 1


async def test_reconstruct_ab_resolves_follow_through_and_signal_link(_init_bd):
    # decision-8 A/B artifact: an EMERGING LONG lean followed by a later COHERENT LONG
    # resolves FOLLOWED_THROUGH, and the resulting signal is linked via cycle_id.
    from booksmart.signals.repository import (
        reconstruct_emerging_ab_outcomes,
        save_staging_fusion_panel,
    )

    emerging = fuse_panel(
        _panel({
            "svi": _f("svi", "LONG", "TRENDING_LONG"),
            "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "BALANCED"),
            "buysell_program": _f("buysell_program", "NEUTRAL", "BALANCED"),
        }),
        emerging_enabled=True,
    )
    assert emerging.flow_vote.agreement == "EMERGING"
    await save_staging_fusion_panel(emerging, cycle_id="emg-1", cycle_mode="shadow_compare")

    # A signal persisted under the EMERGING cycle_id itself (its own cycle rarely
    # emits, but if it does it surfaces under emerging_cycle_signal_code, NOT the
    # follow-through resulting_signal_code).
    await _seed_staging_signal(
        instrument="GCM6", signal_type="LONG", payload={}, signal_code="SIG-EMG-1",
        cycle_id="emg-1", generated_at=datetime.now(timezone.utc),
    )

    coherent = fuse_panel(
        _panel({
            "svi": _f("svi", "LONG", "TRENDING_LONG"),
            "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
            "buysell_program": _f("buysell_program", "LONG", "BUY_PROGRAM"),
        }),
        emerging_enabled=True,
    )
    assert coherent.flow_vote.agreement == "COHERENT"
    await save_staging_fusion_panel(coherent, cycle_id="coh-1", cycle_mode="shadow_compare")

    outcomes = await reconstruct_emerging_ab_outcomes()
    assert len(outcomes) == 1
    o = outcomes[0]
    assert o["direction"] == "LONG"
    assert o["follow_through"] == "FOLLOWED_THROUGH"
    assert o["cycle_id"] == "emg-1"
    # The signal sits on the EMERGING cycle, so it surfaces under
    # emerging_cycle_signal_code; resulting_signal_code joins the COHERENT
    # follow-through cycle ("coh-1"), which carries no signal here.
    assert o["resulting_signal_code"] is None
    assert o["emerging_cycle_signal_code"] == "SIG-EMG-1"
    assert o["generated_at"] is not None


async def test_reconstruct_ab_marks_reversed_and_pending(_init_bd):
    # A later COHERENT in the OPPOSITE direction ⇒ REVERSED; an EMERGING lean with no
    # subsequent COHERENT (and no resulting signal) ⇒ PENDING + link None.
    from booksmart.signals.repository import (
        reconstruct_emerging_ab_outcomes,
        save_staging_fusion_panel,
    )

    await save_staging_fusion_panel(
        fuse_panel(_panel({
            "svi": _f("svi", "LONG", "TRENDING_LONG"),
            "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "BALANCED"),
        }), emerging_enabled=True),
        cycle_id="emg-L", cycle_mode="shadow_compare",
    )
    coh_short = fuse_panel(_panel({
        "svi": _f("svi", "SHORT", "TRENDING_SHORT"),
        "cumulative_delta": _f("cumulative_delta", "SHORT", "TRENDING"),
        "buysell_program": _f("buysell_program", "SHORT", "SELL_PROGRAM"),
    }), emerging_enabled=True)
    assert coh_short.flow_vote.agreement == "COHERENT"
    await save_staging_fusion_panel(coh_short, cycle_id="coh-S", cycle_mode="shadow_compare")

    await save_staging_fusion_panel(
        fuse_panel(_panel({
            "svi": _f("svi", "SHORT", "TRENDING_SHORT"),
            "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "BALANCED"),
        }), emerging_enabled=True),
        cycle_id="emg-S", cycle_mode="shadow_compare",
    )

    outcomes = {o["cycle_id"]: o for o in await reconstruct_emerging_ab_outcomes()}
    assert set(outcomes) == {"emg-L", "emg-S"}
    assert outcomes["emg-L"]["follow_through"] == "REVERSED"
    assert outcomes["emg-L"]["resulting_signal_code"] is None
    assert outcomes["emg-S"]["follow_through"] == "PENDING"


async def test_reconstruct_joins_resulting_signal_on_coherent_cycle(_init_bd):
    # F2a: the signal an EMERGING lean PRODUCES rides the COHERENT follow-through
    # cycle (an EMERGING cycle is vote=0 and rarely emits on its own), so the
    # resulting-signal link joins the COHERENT cycle_id, not the EMERGING row's.
    from booksmart.signals.repository import (
        reconstruct_emerging_ab_outcomes,
        save_staging_fusion_panel,
    )

    emerging = fuse_panel(
        _panel({
            "svi": _f("svi", "LONG", "TRENDING_LONG"),
            "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "BALANCED"),
            "buysell_program": _f("buysell_program", "NEUTRAL", "BALANCED"),
        }),
        emerging_enabled=True,
    )
    assert emerging.flow_vote.agreement == "EMERGING"
    await save_staging_fusion_panel(emerging, cycle_id="emg-A", cycle_mode="shadow_compare")

    coherent = fuse_panel(
        _panel({
            "svi": _f("svi", "LONG", "TRENDING_LONG"),
            "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
            "buysell_program": _f("buysell_program", "LONG", "BUY_PROGRAM"),
        }),
        emerging_enabled=True,
    )
    assert coherent.flow_vote.agreement == "COHERENT"
    await save_staging_fusion_panel(coherent, cycle_id="coh-B", cycle_mode="shadow_compare")

    # The resulting signal is stamped with the COHERENT follow-through cycle_id.
    await _seed_staging_signal(
        instrument="GCM6", signal_type="LONG", payload={},
        signal_code="SIG-COH-B", cycle_id="coh-B",
        generated_at=datetime.now(timezone.utc),
    )

    outcomes = await reconstruct_emerging_ab_outcomes()
    assert len(outcomes) == 1
    o = outcomes[0]
    assert o["follow_through"] == "FOLLOWED_THROUGH"
    assert o["coherent_cycle_id"] == "coh-B"
    assert o["resulting_signal_code"] == "SIG-COH-B"
    assert o["emerging_cycle_signal_code"] is None
