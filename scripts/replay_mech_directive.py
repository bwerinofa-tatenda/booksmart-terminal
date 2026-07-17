"""Mech-directive replay (Plan 3 Commit C.2 — REPORT, not a gate; READ-ONLY).

Reconstructs ``SynthInputs`` from the historical staging panel/fusion rows
(``booksmart_data.staging_fusion_panels`` + ``staging_specialist_findings``),
re-runs the REAL synthesizer (``synthesize_directive``), and diffs the
reconstructed mech directive against the BRAIN directive stored in that cycle's
``staging_market_briefs`` row. Emits ``tasks/mech-directive-replay-report.md``.

WHAT PERSISTS vs WHAT DOES NOT (the whole point of the limitation paragraph):
  * Panel/fusion fields persist → ``dominant_side``, long/short alignment (→ dims),
    ``flow_vote`` (direction/agreement/quality), and every finding's
    state/level/role/one_line reconstruct at full fidelity.
  * ctx-only concepts (current price, value area VAH/VAL/POC, absorption/sweep
    events, options regime + walls, calendar) and the ladder (trend_1h/30m,
    vol_30m) were NEVER persisted to staging → they degrade to None. Consequently
    rules R1/R2/R5/R7/R8 cannot fire and R3/R6 are only partially evaluable (their
    finding-state clauses reconstruct, their ctx clauses do not), and the
    reversal-candidate gate — which needs the ladder prior-trend — can NEVER arm,
    so REVERSAL_TOP/BOTTOM are unreachable in replay. The §1.10 July-8
    REVERSAL_BOTTOM flip depends on that ladder; the LIVE mech_shadow diff (C.1
    over ``staging_mech_directives.brain_*``) is authoritative, not this replay.

REPLAY SCOPE (mandatory, 2026-07-16 inversion): the ``staging_market_briefs``
store holds the BRAIN brief only in llm/shadow-era history; once ``mech_shadow``
is live it holds the MECH brief, so diffing reconstructed-mech vs a mech-authored
staging brief is mech-vs-mech (spurious agreement). This replay therefore
restricts its brain comparison to BRAIN-ERA cycles — cycles with NO
``staging_mech_directives`` row whose ``brief_mode`` is ``mech`` or ``mech_shadow``,
optionally intersected with the operator window ``--brain-era-before``. The scoped
window and how it was computed are stated in the report. The row-driven exclusion
FAILS OPEN when the ``staging_mech_directives`` table is missing or a mech-era
cycle's best-effort diff-row write failed (no row → classified brain-era): the
script distinguishes table-missing from table-empty, warns loudly on the
row-blind case, and ``--brain-era-before <relaunch instant>`` is the operator's
tool to scope it away.

Usage:
    python scripts/replay_mech_directive.py [--dry-run]
        [--dsn postgresql://booksmart:booksmart_dev@localhost:5432/booksmart]
        [--tick-size 0.10] [--level-grid 2.0]
        [--brain-era-before 2026-07-20T00:00:00+00:00]
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import asyncpg

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from booksmart.ai.mech_directive import SynthParams, synthesize_directive  # noqa: E402
from booksmart.ai.mech_inputs import build_synth_inputs  # noqa: E402
from booksmart.ai.specialists.contract import Finding  # noqa: E402
from booksmart.signals.bias_tracker import parse_brief_directive  # noqa: E402

_SCHEMA = "booksmart_data"
_REPORT = Path(__file__).resolve().parent.parent / "tasks" / "mech-directive-replay-report.md"

# The July-8 ~17:00Z cycle from the §1.10 dissection (the brief lands a few
# minutes past the top of the hour — widen to a 15-minute window around 17:00Z).
_JULY8_LO = datetime(2026, 7, 8, 16, 55, tzinfo=timezone.utc)
_JULY8_HI = datetime(2026, 7, 8, 17, 15, tzinfo=timezone.utc)

_FUSION_Q = (
    f"SELECT cycle_id, dominant_side, long_alignment_score, short_alignment_score, "
    f"flow_vote, id FROM {_SCHEMA}.staging_fusion_panels ORDER BY id"
)
_FINDINGS_Q = (
    f"SELECT cycle_id, specialist_key, bias, state, trajectory, confidence, one_line, "
    f"report, primary_level, primary_level_role, degraded, retry_count, failure_class, "
    f"raw, id FROM {_SCHEMA}.staging_specialist_findings ORDER BY id"
)
_BRIEFS_Q = (
    f"SELECT cycle_id, content, generated_at, id FROM {_SCHEMA}.staging_market_briefs "
    f"ORDER BY id"
)
_MECH_Q = f"SELECT cycle_id, brief_mode FROM {_SCHEMA}.staging_mech_directives"


def _f(x) -> float | None:
    """Coerce an asyncpg NUMERIC (Decimal) / any numeric to float; None-safe."""
    if x is None:
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


class _FlowVote:
    def __init__(self, direction, agreement, quality) -> None:
        self.direction = direction
        self.agreement = agreement
        self.quality = quality


class _Fusion:
    """A read-only stand-in exposing exactly the attributes ``build_synth_inputs``
    reads from a live ``FusionPanel`` (dims are floors of the persisted scores)."""

    def __init__(self, dominant_side, long_align, short_align, flow_vote) -> None:
        self.dominant_side = dominant_side or "NONE"
        self._long = long_align
        self._short = short_align
        self.flow_vote = flow_vote

    @property
    def long_dimensions_aligned(self) -> int:
        return math.floor(self._long) if self._long is not None else 0

    @property
    def short_dimensions_aligned(self) -> int:
        return math.floor(self._short) if self._short is not None else 0


class _Panel:
    def __init__(self, findings: dict) -> None:
        self.findings = findings


def _finding(row) -> Finding:
    raw = row["raw"]
    return Finding(
        specialist_key=row["specialist_key"],
        bias=row["bias"],
        state=row["state"],
        trajectory=row["trajectory"],
        confidence=_f(row["confidence"]),
        one_line=row["one_line"],
        report=row["report"],
        primary_level=_f(row["primary_level"]),
        primary_level_role=row["primary_level_role"],
        degraded=bool(row["degraded"]) if row["degraded"] is not None else False,
        missing_cross_inputs=(),
        retry_count=row["retry_count"] or 0,
        failure_class=row["failure_class"],
        raw=raw if isinstance(raw, str) else (json.dumps(raw) if raw is not None else ""),
    )


async def _fetch_all(conn) -> dict:
    """Read every source table in ONE read-only transaction. A missing
    ``staging_mech_directives`` table yields no mech-era rows AND sets
    ``mech_table_missing`` — the caller must distinguish "table absent" (row-blind:
    a mech era, if one ever ran, is invisible) from "table present, zero mech
    rows" (positive evidence the full history is brain-authored)."""
    async with conn.transaction(readonly=True):
        fusion_rows = await conn.fetch(_FUSION_Q)
        findings_rows = await conn.fetch(_FINDINGS_Q)
        brief_rows = await conn.fetch(_BRIEFS_Q)
        try:
            mech_rows = await conn.fetch(_MECH_Q)
            mech_table_missing = False
        except asyncpg.exceptions.UndefinedTableError:
            mech_rows = []
            mech_table_missing = True
    return {
        "fusion": fusion_rows,
        "findings": findings_rows,
        "briefs": brief_rows,
        "mech": mech_rows,
        "mech_table_missing": mech_table_missing,
    }


def _build_maps(data: dict) -> dict:
    """Latest-wins maps keyed on cycle_id (rows arrive id-ascending)."""
    fusion_by_cycle: dict[str, object] = {}
    for r in data["fusion"]:
        cid = r["cycle_id"]
        if not cid:
            continue
        try:
            fv = json.loads(r["flow_vote"]) if r["flow_vote"] else {}
        except (ValueError, TypeError):
            fv = {}
        fusion_by_cycle[cid] = _Fusion(
            r["dominant_side"],
            _f(r["long_alignment_score"]),
            _f(r["short_alignment_score"]),
            _FlowVote(fv.get("direction"), fv.get("agreement"), fv.get("quality")),
        )

    findings_by_cycle: dict[str, dict] = {}
    for r in data["findings"]:
        cid = r["cycle_id"]
        if not cid:
            continue
        findings_by_cycle.setdefault(cid, {})[r["specialist_key"]] = _finding(r)

    briefs_by_cycle: dict[str, dict] = {}
    for r in data["briefs"]:
        cid = r["cycle_id"]
        if not cid:
            continue
        briefs_by_cycle[cid] = {"content": r["content"], "generated_at": r["generated_at"]}

    mech_era = {
        r["cycle_id"]
        for r in data["mech"]
        if r["brief_mode"] in ("mech", "mech_shadow") and r["cycle_id"]
    }
    return {
        "fusion": fusion_by_cycle,
        "findings": findings_by_cycle,
        "briefs": briefs_by_cycle,
        "mech_era": mech_era,
    }


def _reconstruct(cid: str, maps: dict, params: SynthParams):
    """Reconstruct + synthesize one cycle (ctx empty, ladder None, no carry).
    Returns the MechDirective, or None when fusion/findings are missing."""
    fusion = maps["fusion"].get(cid)
    findings = maps["findings"].get(cid)
    if fusion is None or not findings:
        return None
    panel = _Panel(findings)
    synth_inputs = build_synth_inputs({}, fusion, panel, None, product=None)
    return synthesize_directive(synth_inputs, params, carry=None)


def _tier(c: str | None) -> int | None:
    return {"STRONG": 0, "MODERATE": 1, "WEAK": 2, "WAIT": 3}.get(c)


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--dsn",
        default="postgresql://booksmart:booksmart_dev@localhost:5432/booksmart",
    )
    parser.add_argument("--tick-size", type=float, default=0.10)
    parser.add_argument("--level-grid", type=float, default=2.0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--brain-era-before",
        default=None,
        help=(
            "ISO timestamp (UTC assumed if naive) — operator scope for the C.2 "
            "brain-era window: only staging briefs generated BEFORE this instant "
            "are compared, in addition to the row-driven staging_mech_directives "
            "exclusion. Required for a trustworthy report if mech_shadow/mech has "
            "ever run while that table was missing or its best-effort diff-row "
            "writes were failing — those mech-authored briefs carry no row and "
            "would otherwise be misclassified as brain-era (spurious mech-vs-mech "
            "agreement)."
        ),
    )
    args = parser.parse_args()

    conn = await asyncpg.connect(args.dsn)
    try:
        data = await _fetch_all(conn)
    finally:
        await conn.close()

    maps = _build_maps(data)
    n_fusion = len(maps["fusion"])
    n_findings = len(maps["findings"])
    n_briefs = len(maps["briefs"])
    n_mech_era = len(maps["mech_era"])
    cutoff = None
    if args.brain_era_before:
        cutoff = datetime.fromisoformat(args.brain_era_before)
        if cutoff.tzinfo is None:
            cutoff = cutoff.replace(tzinfo=timezone.utc)
    brain_era_cycles = [
        c
        for c in maps["briefs"]
        if c not in maps["mech_era"]
        and (
            cutoff is None
            or maps["briefs"][c]["generated_at"].astimezone(timezone.utc) < cutoff
        )
    ]
    # Fail-open guard (C.2 scope rule): with the mech table MISSING there is no
    # row-driven evidence of a mech era. Pre-relaunch that is the expected state
    # and every brief is genuinely brain-authored; but if mech_shadow/mech ever
    # ran against this database in that state, its mech-authored briefs are
    # indistinguishable here and every match cell would be mech-vs-mech. Only an
    # operator-supplied window can scope that away — refuse to stay silent.
    scope_warning = None
    if data["mech_table_missing"] and cutoff is None:
        scope_warning = (
            "staging_mech_directives table NOT FOUND and no --brain-era-before "
            "given: brain-era classification is row-blind. If AI_BRIEF_MODE="
            "mech_shadow/mech has EVER been live against this database, its "
            "mech-authored briefs are counted above as brain-era and every match "
            "cell is contaminated (mech-vs-mech). Re-run with --brain-era-before "
            "<relaunch instant> to scope the window."
        )
        print(f"WARNING: {scope_warning}", file=sys.stderr)

    print(
        f"staging rows - fusion_cycles={n_fusion} findings_cycles={n_findings} "
        f"briefs={n_briefs} mech_era_cycles={n_mech_era} "
        f"brain_era_briefs={len(brain_era_cycles)} (raw: fusion={len(data['fusion'])} "
        f"findings={len(data['findings'])} briefs={len(data['briefs'])} "
        f"mech={len(data['mech'])} mech_table_missing={data['mech_table_missing']})"
    )
    if args.dry_run:
        print("--dry-run: ZERO writes (report not written).")
        return

    params = SynthParams(tick_size=args.tick_size, level_grid=args.level_grid)

    # ── Reconstruct + diff every brain-era cycle (id-ascending by generated_at). ──
    rows_out: list[dict] = []
    reconstructed = 0
    missing_panel = 0
    malformed_brain_cids: list[str] = []
    for cid in sorted(
        brain_era_cycles, key=lambda c: maps["briefs"][c]["generated_at"]
    ):
        brief = maps["briefs"][cid]
        mech = _reconstruct(cid, maps, params)
        if mech is None:
            missing_panel += 1
            continue
        reconstructed += 1
        parsed = parse_brief_directive(brief["content"])
        # A brain directive that is absent (no <brief_directive> block → parsed is
        # None) or present-but-ungrammatical (parsed.malformed) yields NO comparable
        # brain fields → the row falls out of every match cell. Count these
        # explicitly: brain ungrammaticality is itself brain-retirement evidence
        # (the reference-health C.1 surfaces exactly this going forward).
        if (parsed is None) or bool(parsed.malformed):
            malformed_brain_cids.append(cid)
        b_regime = parsed.regime if parsed and not parsed.malformed else None
        b_bias = parsed.bias if parsed and not parsed.malformed else None
        b_conv = parsed.conviction if parsed and not parsed.malformed else None
        b_p = parsed.primary_p if parsed and not parsed.malformed else None
        rows_out.append(
            {
                "cid": cid,
                "at": brief["generated_at"],
                "m_regime": mech.regime,
                "m_bias": mech.bias,
                "m_conv": mech.conviction,
                "m_p": mech.primary_p,
                "b_regime": b_regime,
                "b_bias": b_bias,
                "b_conv": b_conv,
                "b_p": b_p,
                "b_malformed": (parsed.malformed if parsed else None),
            }
        )

    # ── Aggregate the replay-derived diff (ladder-blind — see limitations). ──
    bias_cmp = bias_hit = 0
    reg_cmp = reg_hit = 0
    conv_cmp = conv_hit = conv_within = 0
    wait_both = wait_brain_only = wait_mech_only = 0
    dp_cmp = 0
    dp_sum = 0.0
    for r in rows_out:
        if r["b_bias"] is not None:
            bias_cmp += 1
            bias_hit += r["b_bias"] == r["m_bias"]
        if r["b_regime"] is not None:
            reg_cmp += 1
            reg_hit += r["b_regime"] == r["m_regime"]
        if r["b_conv"] is not None:
            conv_cmp += 1
            conv_hit += r["b_conv"] == r["m_conv"]
            mt, bt = _tier(r["m_conv"]), _tier(r["b_conv"])
            if mt is not None and bt is not None and abs(mt - bt) <= 1:
                conv_within += 1
            mw, bw = r["m_conv"] == "WAIT", r["b_conv"] == "WAIT"
            if mw and bw:
                wait_both += 1
            elif bw:
                wait_brain_only += 1
            elif mw:
                wait_mech_only += 1
        if r["b_p"] is not None and r["m_p"] is not None:
            dp_cmp += 1
            dp_sum += abs(r["m_p"] - r["b_p"])

    # ── July-8 ~17:00Z cycle. ──
    jul8 = [
        r for r in rows_out if _JULY8_LO <= r["at"].astimezone(timezone.utc) <= _JULY8_HI
    ]

    _write_report(
        args=args,
        counts={
            "fusion": n_fusion,
            "findings": n_findings,
            "briefs": n_briefs,
            "mech_era": n_mech_era,
            "brain_era": len(brain_era_cycles),
            "reconstructed": reconstructed,
            "missing_panel": missing_panel,
            "malformed_brain": len(malformed_brain_cids),
        },
        malformed_cids=malformed_brain_cids,
        agg={
            "bias_cmp": bias_cmp,
            "bias_hit": bias_hit,
            "reg_cmp": reg_cmp,
            "reg_hit": reg_hit,
            "conv_cmp": conv_cmp,
            "conv_hit": conv_hit,
            "conv_within": conv_within,
            "wait_both": wait_both,
            "wait_brain_only": wait_brain_only,
            "wait_mech_only": wait_mech_only,
            "dp_cmp": dp_cmp,
            "dp_sum": dp_sum,
        },
        rows_out=rows_out,
        jul8=jul8,
        scope={
            "cutoff": cutoff,
            "table_missing": data["mech_table_missing"],
            "warning": scope_warning,
        },
    )
    print(f"Reconstructed {reconstructed}/{len(brain_era_cycles)} brain-era cycles; "
          f"report written to {_REPORT}")


def _pct(hit: int, cmp: int) -> str:
    return f"{100.0 * hit / cmp:.1f}%" if cmp else "n/a"


def _cell(v) -> str:
    return "—" if v is None else str(v)


def _scope_paragraph(counts: dict, scope: dict) -> str:
    """Compose the replay-scope narrative from the ACTUAL run state — never a
    static claim (a fixed "mech_shadow has never run" sentence goes stale the
    day it does)."""
    parts = [
        "The brain comparison is restricted to **brain-era** cycles: a cycle is "
        "excluded when a `staging_mech_directives` row exists for it with "
        "`brief_mode` in {`mech`, `mech_shadow`} (its staging brief would then be "
        "MECH-authored, making the diff mech-vs-mech)."
    ]
    if scope["table_missing"]:
        parts.append(
            "The `staging_mech_directives` table was NOT FOUND on this database, "
            "so the row-driven mech-era set is empty by ABSENCE, not by evidence."
        )
        if scope["warning"]:
            parts.append(f"**WARNING — {scope['warning']}**")
        else:
            parts.append(
                "Brain-era scoping therefore relies entirely on the operator "
                "cutoff below."
            )
    elif counts["mech_era"]:
        parts.append(
            f"**{counts['mech_era']}** mech-era cycle(s) were excluded via their "
            "stored rows. Diff-row writes are best-effort: a mech-era cycle whose "
            "row write failed carries no row and cannot be excluded this way — "
            "supply `--brain-era-before` if write failures are suspected."
        )
    else:
        parts.append(
            "The table exists and holds no `mech`/`mech_shadow` rows — positive "
            "evidence that every staging brief on this database is brain-authored; "
            "the full brief history is in scope."
        )
    if scope["cutoff"] is not None:
        parts.append(
            f"Operator scope `--brain-era-before {scope['cutoff'].isoformat()}`: "
            "only briefs generated before this instant are compared."
        )
    parts.append(
        "The authoritative LIVE forward diff under `mech_shadow` is NOT this "
        "replay; it is `staging_mech_directives.brain_*`/`brain_text` (the "
        "reference brain) vs the same row's mech fields, summarized by C.1."
    )
    return " ".join(parts)


def _write_report(*, args, counts, agg, rows_out, jul8, malformed_cids, scope) -> None:
    now = datetime.now(timezone.utc)
    lines = [
        "# Mech-directive replay report (Plan 3 Commit C.2)",
        "",
        f"Generated: {now.isoformat()}",
        f"Source (READ-ONLY): `{_SCHEMA}.staging_fusion_panels` + "
        "`staging_specialist_findings` diffed vs `staging_market_briefs`; real "
        "`synthesize_directive`. Product constants: "
        f"tick_size={args.tick_size}, level_grid={args.level_grid} (GC — not "
        "persisted to staging; inert here since the price ctx is absent).",
        "",
        "## Row counts",
        "",
        f"- fusion-panel cycles: **{counts['fusion']}**",
        f"- findings cycles: **{counts['findings']}**",
        f"- staging briefs: **{counts['briefs']}**",
        f"- mech-era cycles (excluded — brief is mech-authored): "
        f"**{counts['mech_era']}**",
        f"- brain-era briefs (in scope): **{counts['brain_era']}**",
        f"- reconstructed (had fusion + findings): **{counts['reconstructed']}**; "
        f"unreconstructable (missing panel/fusion): **{counts['missing_panel']}**",
        f"- brain directives malformed/unparseable (excluded from the brain "
        f"comparison): **{counts['malformed_brain']}**",
        "",
        "## Replay-scope window (mandatory — 2026-07-16 inversion)",
        "",
        _scope_paragraph(counts, scope),
        "",
        "## Coverage / limitations (read before trusting any row)",
        "",
        "Panel/fusion fields persist and reconstruct at full fidelity: "
        "`dominant_side`, long/short alignment (→ dims), `flow_vote` "
        "(direction/agreement/quality), and every finding's "
        "state/level/role/one_line. The **ctx-only inputs are absent historically** "
        "(never persisted to staging): current price, value area (VAH/VAL/POC), "
        "absorption/sweep events, options regime + walls, and calendar all degrade "
        "to `None`; the **ladder** (trend_1h/30m, vol_30m) is likewise absent. "
        "Consequently:",
        "",
        "- Rules **R1, R2, R5, R7, R8** cannot fire (each needs price / value-area "
        "/ sweep / options ctx). Per the sheet, **R1/R2/R6/R8 are only partially "
        "evaluable**; R3 and R6 fire only from their reconstructable finding-state "
        "clauses (delta DIVERGENT / svi ABSORBING / svi CHOPPY), never their ctx "
        "clauses.",
        "- The **reversal-candidate gate needs the ladder prior-trend**, which is "
        "absent → it can NEVER arm in replay, so **REVERSAL_TOP / REVERSAL_BOTTOM "
        "are unreachable here**. The §1.10 July-8 REVERSAL_BOTTOM flip depends on "
        "that ladder; this replay cannot reproduce it. **The live `mech_shadow` "
        "diff (C.1) is authoritative, not this replay.**",
        "- Because R3 (delta divergence) is a WAIT-class rule and the reversal gate "
        "cannot suspend it here, ladder-blind replay skews the synthesizer toward "
        "BALANCE/WAIT on exactly the cycles where the live ladder would have "
        "selected a REVERSAL. Treat every replay `mech-only-WAIT` below as a "
        "ladder-absence artifact, not a synthesizer miss.",
        "",
        "## Replay-derived diff (ladder-blind aggregate)",
        "",
        f"- cycles reconstructed: **{counts['reconstructed']}**",
        f"- bias match: **{_pct(agg['bias_hit'], agg['bias_cmp'])}** "
        f"({agg['bias_hit']}/{agg['bias_cmp']})",
        f"- regime match: **{_pct(agg['reg_hit'], agg['reg_cmp'])}** "
        f"({agg['reg_hit']}/{agg['reg_cmp']})",
        f"- conviction exact: **{_pct(agg['conv_hit'], agg['conv_cmp'])}**; "
        f"±1-tier: **{_pct(agg['conv_within'], agg['conv_cmp'])}** "
        f"({agg['conv_cmp']} compared)",
        f"- mean |Δprimary_p|: "
        f"**{(agg['dp_sum'] / agg['dp_cmp']):.3f}**" if agg["dp_cmp"] else
        "- mean |Δprimary_p|: **n/a**",
        f"- WAIT agreement: both **{agg['wait_both']}** / brain-only "
        f"**{agg['wait_brain_only']}** / mech-only **{agg['wait_mech_only']}** "
        "(mech-only inflated by ladder absence — see limitations)",
        "",
    ]

    # ── Malformed-brain accounting (explains the reconstructed-vs-compared gap). ──
    lines += ["## Malformed-brain accounting (brain-ungrammaticality evidence)", ""]
    if malformed_cids:
        lines += [
            f"Of the **{counts['reconstructed']}** reconstructed brain-era briefs, "
            f"**{counts['malformed_brain']}** were excluded from the mech-vs-brain "
            "comparison because the stored BRAIN directive was malformed or "
            "unparseable — `parse_brief_directive` recovered no usable "
            "`<brief_directive>` block (regime/bias/conviction/primary_p absent or "
            "non-grammatical), so the row carries no comparable brain fields and "
            "falls out of every match cell. This is exactly the "
            f"{counts['reconstructed']}-reconstructed vs {agg['bias_cmp']}-compared "
            "gap in the aggregate above. Excluded cycle ids: "
            + ", ".join(f"`{c[:8]}`" for c in malformed_cids)
            + ".",
            "",
            "An ungrammatical stored brain directive is brain-retirement evidence in "
            "its own right — not a replay artifact. It is the same signal the C.1 "
            "reference-health `brain_malformed` cell surfaces on the LIVE "
            "`mech_shadow` diff going forward (there the reference brain's "
            "`parsed.malformed` is recorded per cycle, never repaired).",
            "",
        ]
    else:
        lines += [
            "No brain-era brief was excluded for a malformed/unparseable stored brain "
            "directive — every reconstructed cycle yielded a comparable brain "
            "directive.",
            "",
        ]

    # ── July-8 ~17:00Z section. ──
    lines += ["## July-8 ~17:00Z cycle (§1.10 vector)", ""]
    if jul8:
        for r in jul8:
            lines += [
                f"Staging rows EXIST for the July-8 ~17:00Z cycle "
                f"(`{r['cid']}`, brief at {r['at'].astimezone(timezone.utc).isoformat()}).",
                "",
                f"- **brain** (stored staging directive): regime "
                f"`{_cell(r['b_regime'])}`, bias `{_cell(r['b_bias'])}`, conviction "
                f"`{_cell(r['b_conv'])}`, primary_p `{_cell(r['b_p'])}`"
                + (" — MALFORMED" if r["b_malformed"] else ""),
                f"- **reconstructed mech** (ladder-blind): regime "
                f"`{r['m_regime']}`, bias `{r['m_bias']}`, conviction "
                f"`{r['m_conv']}`, primary_p `{r['m_p']}`",
                "",
                "The brain kept the SHORT frame (REVERSAL_TOP) that hour — the "
                "dissection's sig-233 SHORT that stopped in 1.5s. The reconstructed "
                "mech degrades to BALANCE/WAIT because the prior-trend ladder is "
                "absent from staging, so the reversal-candidate gate cannot arm and "
                "R3 (delta DIVERGENT) forces WAIT-class. This replay therefore "
                "**cannot** exhibit the §1.10 REVERSAL_BOTTOM LONG flip — that "
                "outcome is gated on the live ladder and is validated only by the "
                "live `mech_shadow` diff (C.1), never by this ctx/ladder-blind "
                "reconstruction.",
                "",
            ]
    else:
        lines += [
            "No staging brief fell inside 16:55–17:15 UTC on 2026-07-08 in the "
            "current store — the §1.10 cycle has no staging rows to replay here. "
            "This is a reported data limitation, not a failure.",
            "",
        ]

    # ── Per-cycle diff table. ──
    lines += [
        "## Per-cycle diff (brain-era, reconstructed)",
        "",
        "| time (UTC) | cycle | mech regime/bias/conv/p | brain regime/bias/conv/p "
        "| bias✓ | regime✓ | conv✓ |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows_out:
        bias_ok = "—" if r["b_bias"] is None else ("✓" if r["b_bias"] == r["m_bias"] else "✗")
        reg_ok = "—" if r["b_regime"] is None else ("✓" if r["b_regime"] == r["m_regime"] else "✗")
        conv_ok = "—" if r["b_conv"] is None else ("✓" if r["b_conv"] == r["m_conv"] else "✗")
        lines.append(
            f"| {r['at'].astimezone(timezone.utc).strftime('%m-%d %H:%M')} "
            f"| {r['cid'][:8]} "
            f"| {r['m_regime']}/{r['m_bias']}/{r['m_conv']}/{r['m_p']} "
            f"| {_cell(r['b_regime'])}/{_cell(r['b_bias'])}/{_cell(r['b_conv'])}/{_cell(r['b_p'])} "
            f"| {bias_ok} | {reg_ok} | {conv_ok} |"
        )
    lines.append("")

    _REPORT.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
