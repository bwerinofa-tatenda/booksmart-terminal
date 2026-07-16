"""Plan 3 Commit C.1 — ``summarize_mech_directive_diff`` cell-scoping tests.

Seeds ``staging_mech_directives`` rows across ``shadow`` / ``mech_shadow`` / ``mech``
modes (via the real ``save_staging_mech_directive`` writer, so match flags are
computed exactly as in prod) and pins:

  * match-rate / Δp / WAIT-agreement cells compute over EVERY row whose paired
    ``brain_*`` field is populated, REGARDLESS of ``brief_mode`` (shadow +
    mech_shadow), and exclude ``mech``-mode rows + failed mech_shadow references;
  * WAIT-agreement counts (both / brain-only / mech-only);
  * reference-health (NULL brain = failure; brain_malformed) over ``mech_shadow``
    rows ONLY — scoped on the STORED ``brief_mode`` column, never inferred;
  * the rule-fire histogram includes ``mech``-mode rows (histogram is the ONLY
    cell they feed).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.mech_directive import MechDirective
from booksmart.signals import repository as r


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


def _mech(
    *, regime: str, bias: str, conviction: str, primary_p: float, rules: list[str]
) -> MechDirective:
    """A MechDirective with the diff-relevant fields set; the rest are inert
    placeholders (the writer persists them but the diff never reads them)."""
    return MechDirective(
        regime=regime,
        bias=bias,
        conviction=conviction,
        primary_p=primary_p,
        dimensions_aligned=0,
        invalidation="SVI_REGIME:CHOPPY",
        squeeze_watch="NONE",
        alt1_bias="SHORT",
        alt1_p=0.30,
        alt1_activation="SVI_REGIME:CHOPPY",
        alt2_bias="NEUTRAL",
        alt2_p=0.20,
        alt2_activation="SVI_REGIME:CHOPPY",
        rules_fired=list(rules),
        digest_text="digest",
        directive_block="<brief_directive>",
    )


async def _seed(instrument: str = "GCM6") -> None:
    """Seed the six pinned rows (see module docstring for the expected metrics)."""
    # 1. shadow, all match, both non-WAIT.
    await r.save_staging_mech_directive(
        _mech(regime="CONTINUATION_UP", bias="LONG", conviction="STRONG", primary_p=0.70, rules=[]),
        brief_mode="shadow",
        cycle_id="c1",
        instrument=instrument,
        brain_regime="CONTINUATION_UP",
        brain_bias="LONG",
        brain_conviction="STRONG",
        brain_primary_p=0.70,
        brain_malformed=False,
    )
    # 2. shadow, all mismatch + mech-only-WAIT (mech WAIT, brain MODERATE).
    await r.save_staging_mech_directive(
        _mech(regime="BALANCE", bias="NEUTRAL", conviction="WAIT", primary_p=0.30, rules=["R3 x", "R6 y"]),
        brief_mode="shadow",
        cycle_id="c2",
        instrument=instrument,
        brain_regime="CONTINUATION_DOWN",
        brain_bias="SHORT",
        brain_conviction="MODERATE",
        brain_primary_p=0.55,
        brain_malformed=False,
    )
    # 3. mech_shadow, all mismatch + brain-only-WAIT (brain WAIT, mech MODERATE); brain populated.
    await r.save_staging_mech_directive(
        _mech(regime="CONTINUATION_DOWN", bias="SHORT", conviction="MODERATE", primary_p=0.55, rules=["R5 z"]),
        brief_mode="mech_shadow",
        cycle_id="c3",
        instrument=instrument,
        brain_regime="BALANCE",
        brain_bias="NEUTRAL",
        brain_conviction="WAIT",
        brain_primary_p=0.30,
        brain_malformed=False,
    )
    # 4. mech_shadow REFERENCE FAILURE (brain_* all None) — ref-health failure, excluded from match cells.
    await r.save_staging_mech_directive(
        _mech(regime="CONTINUATION_UP", bias="LONG", conviction="WEAK", primary_p=0.40, rules=["R7 q"]),
        brief_mode="mech_shadow",
        cycle_id="c4",
        instrument=instrument,
        brain_regime=None,
        brain_bias=None,
        brain_conviction=None,
        brain_primary_p=None,
        brain_malformed=None,
    )
    # 5. mech_shadow, brain MALFORMED (flag True, brain fields present) — counts in match cells + brain_malformed.
    await r.save_staging_mech_directive(
        _mech(regime="CONTINUATION_UP", bias="LONG", conviction="STRONG", primary_p=0.65, rules=[]),
        brief_mode="mech_shadow",
        cycle_id="c5",
        instrument=instrument,
        brain_regime="CONTINUATION_UP",
        brain_bias="LONG",
        brain_conviction="STRONG",
        brain_primary_p=0.65,
        brain_malformed=True,
    )
    # 6. mech mode (brain_* NULL by design) — histogram ONLY; excluded from match + ref-health.
    await r.save_staging_mech_directive(
        _mech(regime="CONTINUATION_DOWN", bias="SHORT", conviction="STRONG", primary_p=0.65, rules=["R1 a", "R3 b"]),
        brief_mode="mech",
        cycle_id="c6",
        instrument=instrument,
        brain_regime=None,
        brain_bias=None,
        brain_conviction=None,
        brain_primary_p=None,
        brain_malformed=None,
    )


async def test_summarize_mech_directive_diff_cell_scoping(_init_bd):
    since = datetime.now(timezone.utc) - timedelta(minutes=5)
    await _seed()
    out = await r.summarize_mech_directive_diff(since)

    assert out["rows"] == 6

    # Match cells: rows 1,2,3,5 (brain populated) — rows 4 (failed ref) + 6 (mech) excluded.
    assert out["bias_compared"] == 4
    assert out["bias_match_rate"] == pytest.approx(0.5)  # rows 1,5 match
    assert out["regime_compared"] == 4
    assert out["regime_match_rate"] == pytest.approx(0.5)  # rows 1,5 match
    assert out["conviction_compared"] == 4
    assert out["conviction_exact_rate"] == pytest.approx(0.5)  # rows 1,5 exact
    # ±1-tier (inclusive of exact): rows 1,5 exact (dist 0); rows 2,3 dist 2 → NOT within one.
    assert out["conviction_within_one_rate"] == pytest.approx(0.5)

    # Δp cells: rows 1(0.0) 2(0.25) 3(0.25) 5(0.0) → mean 0.125 over 4.
    assert out["dp_compared"] == 4
    assert out["mean_abs_dp"] == pytest.approx(0.125)

    # WAIT-agreement (over conviction-comparable rows): row2 mech-only, row3 brain-only.
    assert out["wait_both"] == 0
    assert out["wait_brain_only"] == 1
    assert out["wait_mech_only"] == 1

    # Reference-health — mech_shadow rows ONLY (rows 3,4,5).
    assert out["mech_shadow_rows"] == 3
    assert out["reference_failures"] == 1  # row 4 (NULL brain_regime)
    assert out["brain_malformed"] == 1  # row 5 (flag True), independent of failures

    # Histogram — EVERY row, INCLUDING the mech-mode row 6 (R1 + R3).
    assert out["rule_fire_histogram"] == {"R1": 1, "R3": 2, "R5": 1, "R6": 1, "R7": 1}


async def test_summarize_mech_directive_diff_empty(_init_bd):
    """No rows → zeroed summary, no raise (best-effort contract)."""
    out = await r.summarize_mech_directive_diff(datetime.now(timezone.utc) - timedelta(hours=1))
    assert out["rows"] == 0
    assert out["bias_compared"] == 0
    assert out["bias_match_rate"] == 0.0
    assert out["mech_shadow_rows"] == 0
    assert out["rule_fire_histogram"] == {}


async def test_summarize_mech_directive_diff_mech_only_excluded_from_cells(_init_bd):
    """A store of ONLY mech-mode rows → all match/ref-health cells empty, histogram populated
    (pins that mech rows feed the histogram and nothing else)."""
    since = datetime.now(timezone.utc) - timedelta(minutes=5)
    await r.save_staging_mech_directive(
        _mech(regime="CONTINUATION_UP", bias="LONG", conviction="STRONG", primary_p=0.70, rules=["R3 x"]),
        brief_mode="mech",
        cycle_id="m1",
        instrument="GCM6",
        brain_regime=None,
        brain_bias=None,
        brain_conviction=None,
        brain_primary_p=None,
        brain_malformed=None,
    )
    out = await r.summarize_mech_directive_diff(since)
    assert out["rows"] == 1
    assert out["bias_compared"] == 0
    assert out["conviction_compared"] == 0
    assert out["dp_compared"] == 0
    assert out["mech_shadow_rows"] == 0
    assert out["reference_failures"] == 0
    assert out["rule_fire_histogram"] == {"R3": 1}
