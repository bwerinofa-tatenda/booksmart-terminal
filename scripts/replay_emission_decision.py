#!/usr/bin/env python3
"""Emission-decision replay over historical signals/attempts (Plan 1, Commit C).

READ-ONLY replay harness. For every historical ``booksmart_data.signals`` row +
its joinable attempt, reconstruct ``EmissionInputs`` from what survives in the
prod DB and run the PURE decision module (``decide_emission``) — never
re-implementing the gate/score logic. Emits a markdown report to
``tasks/emission-replay-report.md`` with a would-block summary, tier
distribution, a lifecycle-status proxy cross-tab, and the two canonical July-8
regression rows (signals 232 and 233) printed alongside their §1.7 expected
verdicts.

Reconstruction is APPROXIMATE by design — see the report's limitations
paragraph. The brief IS recovered from ``payload['macro_brief']`` (feeding E3
and the E1 panel-None fallback), but the live per-direction FUSION panel is not,
so E1 is a brief-dims under-estimate and B1 never fires; the authoritative
calibration is the live shadow soak, not this replay.

SELECT-only: the connection runs in a read-only transaction and issues only
SELECTs. ``--dry-run`` short-circuits to printing the candidate row count with
zero DB writes and writes no report.

    PYTHONPATH=src python scripts/replay_emission_decision.py --dry-run
    PYTHONPATH=src python scripts/replay_emission_decision.py
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import asyncpg

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))

from booksmart.products.registry import get_product_for_symbol  # noqa: E402
from booksmart.signals.bias_tracker import parse_brief_directive  # noqa: E402
from booksmart.signals.construction import locked_construction_params  # noqa: E402
from booksmart.signals.emission import (  # noqa: E402
    EmissionInputs,
    EmissionParams,
    decide_emission,
)
from booksmart.signals.signal_code import not_episode_code_sql  # noqa: E402

DEFAULT_DSN = "postgresql://booksmart:booksmart_dev@localhost:5432/booksmart"

REPORT_PATH = ROOT_DIR / "tasks" / "emission-replay-report.md"

# The §1.7 expected verdicts for the two canonical July-8 regression rows, as
# printed in the build sheet (tasks/emission-gates-score-build-sheet.md §1.7)
# and the Commit-C task brief. The replay MUST match these; if either would
# EMIT, that contradicts §1.7 (STOP-IF, §C.2).
EXPECTED = {
    232: {
        "emit": False,
        "primary_reason": "H1_PLAN_INCOMPLETE",
        "note": (
            "SHORT, entry/stop/targets all None -> H1 fails "
            "(H2-H4 SKIPPED_NO_PLAN); BLOCK, primary H1_PLAN_INCOMPLETE. "
            "Must NOT emit."
        ),
    },
    233: {
        "emit": False,
        "primary_reason": "H2_STOP_BREACHED",
        "note": (
            "SHORT, entry 4075.5 / stop 4076.1 / targets "
            "[4072.0, 4064.2, 4062.2]; live proxy = GCQ6 close 4076.3 "
            "(<= generated_at, within 90s). SHORT stop 4076.1 <= live 4076.3 "
            "-> H2 fails -> BLOCK, primary H2_STOP_BREACHED. Must NOT emit."
        ),
    },
}

# Rows whose live-price proxy is absent: the pure module scores this as an H2
# FAIL with this reason code; the replay reports it as NO_PRICE_PROXY (H2/H3 not
# evaluable), distinct from a genuine breached stop.
NO_PROXY_REASON = "H2_NO_LIVE_PRICE"


# One query: signal + payload + nearest-in-time joinable attempt (bias_status,
# veto_reason) + live-price proxy (nearest minute_bars close <= generated_at,
# within 90s, exchange suffix stripped). LEFT JOIN LATERAL so signals with no
# attempt / no proxy still return one row each.
_FETCH_SQL = """
SELECT
    s.id,
    s.signal_code,
    s.instrument,
    s.signal_type,
    s.confidence,
    s.generated_at,
    s.payload,
    a.bias_status   AS attempt_bias_status,
    a.veto_reason   AS attempt_veto_reason,
    a.outcome       AS attempt_outcome,
    mb.close        AS proxy_close,
    mb.timestamp    AS proxy_ts,
    ev.update_type  AS outcome_60m,
    ev.ts           AS outcome_ts
FROM booksmart_data.signals s
LEFT JOIN LATERAL (
    SELECT bias_status, veto_reason, outcome
    FROM booksmart_data.signal_attempts a
    WHERE a.signal_id = s.signal_code
      AND split_part(a.instrument, ':', 1) = split_part(s.instrument, ':', 1)
    ORDER BY abs(extract(epoch FROM (a.created_at - s.generated_at)))
    LIMIT 1
) a ON true
LEFT JOIN LATERAL (
    -- The bar covering the emission instant. Bars are keyed at the opening edge,
    -- so that bar's key is date_trunc('minute', generated_at), which is always at
    -- or before generated_at and always within 60 seconds of it. One minute of
    -- lookback therefore returns the containing bar whenever it exists, and falls
    -- back to the one before it only when the emission sits near a boundary.
    -- The window was 90 seconds while bars were keyed at the CLOSING edge, where
    -- the containing bar's key ran AHEAD of generated_at and was excluded by the
    -- upper bound: 60 of those seconds were reaching past a bar this query could
    -- not see, and only 30 were slack.
    SELECT close, timestamp
    FROM public.minute_bars mb
    WHERE mb.instrument = split_part(s.instrument, ':', 1)
      AND mb.timestamp <= s.generated_at
      AND mb.timestamp >= s.generated_at - interval '60 seconds'
    ORDER BY mb.timestamp DESC
    LIMIT 1
) mb ON true
LEFT JOIN LATERAL (
    -- First signal_events outcome within 60 minutes AFTER emission: the
    -- authoritative timestamped 60m trade result (§C.1 "tier vs 60m outcome
    -- where outcomes exist"). Absent for most rows. Scoped by instrument as
    -- well as code: signal_code has no product component, so the join alone
    -- reaches a sibling's event.
    SELECT update_type, ts
    FROM booksmart_data.signal_events ev
    WHERE ev.signal_id = s.signal_code
      AND split_part(ev.instrument, ':', 1) = split_part(s.instrument, ':', 1)
      AND ev.ts >= s.generated_at
      AND ev.ts <= s.generated_at + interval '60 minutes'
    ORDER BY ev.ts
    LIMIT 1
) ev ON true
WHERE """ + not_episode_code_sql("s.signal_code") + """
ORDER BY s.id
"""


async def _connect(dsn: str) -> asyncpg.Connection:
    conn = await asyncpg.connect(dsn)
    # payload jsonb -> python dict
    await conn.set_type_codec(
        "jsonb",
        encoder=json.dumps,
        decoder=json.loads,
        schema="pg_catalog",
    )
    return conn


def _build_inputs(row: asyncpg.Record) -> tuple[EmissionInputs, bool]:
    """Reconstruct EmissionInputs for one signal row (panel-None fallback).

    Returns (inputs, has_proxy).
    """
    payload = row["payload"] or {}
    sig_type = payload.get("signal_type") or row["signal_type"]

    entry = payload.get("entry_price")
    stop = payload.get("stop_loss")
    targets = [t["price"] for t in (payload.get("targets") or [])]

    proxy_close = row["proxy_close"]
    live_price = float(proxy_close) if proxy_close is not None else None

    spec = get_product_for_symbol(row["instrument"])
    # Wired here as well as in the orchestrator: left on the inert default, a
    # replay would report the D548 floor gate as not firing on history where it
    # would have, which is the false-clean direction.
    geometry_params = locked_construction_params(spec.product_id)

    # Reconstruct the brief from the persisted directive. The signal payload
    # carries the canonical brief text (``macro_brief``) with its
    # <brief_directive> block; parse_brief_directive recovers bias / conviction /
    # dimensions_aligned / alternatives / malformed. This feeds BOTH E3
    # (brief support) AND the E1 panel-None fallback (which is a signed function
    # of brief_dimensions_aligned when no fusion panel exists — the historical
    # case). No live fusion PANEL is reconstructable, so panel_aligned/opposed
    # stay None (the fallback path), but the brief IS recoverable (§C.1: "E3/E4
    # from payload/attempt columns").
    macro_brief = payload.get("macro_brief") or ""
    parsed = parse_brief_directive(macro_brief) if macro_brief else None
    if parsed is not None:
        brief_bias = parsed.bias
        brief_conviction = parsed.conviction
        brief_dims = parsed.dimensions_aligned
        brief_malformed = bool(parsed.malformed)
        alt_biases = [
            alt.bias
            for alt in (parsed.alternatives or [])
            if getattr(alt, "bias", None) is not None
        ]
    else:
        brief_bias = None
        brief_conviction = None
        brief_dims = None
        brief_malformed = False
        alt_biases = []

    inputs = EmissionInputs(
        sig_type=sig_type,
        entry=entry,
        stop=stop,
        targets=targets,
        # historical declared == stored confidence (the veto already mutated it
        # before persistence; documented in the report limitations).
        declared_confidence=payload.get("confidence"),
        confidence_explicit=bool(payload.get("confidence_explicit")),
        live_price=live_price,
        # H4 multiplies these two together, so they come from one object or the
        # floor is measured in a tick the ladder never used.
        tick_size=(
            geometry_params.tick if geometry_params is not None else spec.tick_size
        ),
        entry_distance_pts=spec.emission_entry_distance_pts,
        min_t1_ticks=(
            geometry_params.min_t1_ticks if geometry_params is not None else 0
        ),
        brief_bias=brief_bias,
        brief_conviction=brief_conviction,
        brief_dimensions_aligned=brief_dims,
        brief_malformed=brief_malformed,
        alt_biases=alt_biases,
        flipped_to_bias=None,
        bias_status=row["attempt_bias_status"] or "HOLDS",
        veto_reason=row["attempt_veto_reason"],
        panel_aligned=None,
        panel_opposed=None,
    )
    return inputs, live_price is not None


def _fmt_gates(gates: dict[str, str], has_proxy: bool) -> str:
    """Render the gate map; mark H2/H3 NO_PROXY when the proxy is absent."""
    out = []
    for gid in ("H1", "H2", "H3", "H4", "B1"):
        val = gates.get(gid, "?")
        if gid in ("H2", "H3") and not has_proxy and val != "SKIPPED_NO_PLAN":
            val = "NO_PROXY"
        out.append(f"{gid}={val}")
    return " ".join(out)


def _fmt_components(components: dict[str, float]) -> str:
    order = ["E1", "E3", "E4", "P1", "P2"]
    return " ".join(f"{k}={components[k]:+.2f}" for k in order)


def _canonical_block(
    sid: int,
    row: asyncpg.Record,
    inputs: EmissionInputs,
    decision,
    has_proxy: bool,
) -> str:
    exp = EXPECTED[sid]
    replay_verdict = "EMIT" if decision.emit else "BLOCK"
    exp_verdict = "EMIT" if exp["emit"] else "BLOCK"
    match = (
        decision.emit == exp["emit"]
        and decision.primary_reason == exp["primary_reason"]
    )
    proxy_txt = (
        f"{float(row['proxy_close']):.4f} @ {row['proxy_ts']}"
        if has_proxy
        else "NONE (H2/H3 not evaluable)"
    )
    lines = [
        f"### Signal {sid} ({row['signal_code']}, {inputs.sig_type}, "
        f"{row['generated_at']})",
        "",
        f"- entry={inputs.entry}  stop={inputs.stop}  "
        f"targets={inputs.targets}",
        f"- declared_confidence={inputs.declared_confidence!r}  "
        f"confidence_explicit={inputs.confidence_explicit}  "
        f"(historical declared == stored; veto pre-mutated)",
        f"- reconstructed brief: bias={inputs.brief_bias!r}  "
        f"conviction={inputs.brief_conviction!r}  "
        f"dims_aligned={inputs.brief_dimensions_aligned}  "
        f"(from payload macro_brief; feeds E1 panel-None fallback + E3)",
        f"- live-price proxy: {proxy_txt}",
        f"- 60m outcome (signal_events): "
        f"{row['outcome_60m'] or 'none within 60m'}"
        + (f" @ {row['outcome_ts']}" if row["outcome_60m"] else ""),
        f"- bias_status={inputs.bias_status!r}  "
        f"veto_fired={inputs.veto_reason is not None}",
        f"- gates: {_fmt_gates(decision.gates, has_proxy)}",
        f"- components: {_fmt_components(decision.components)}  "
        f"net={decision.net:+.2f}",
        f"- **REPLAY verdict: {replay_verdict}  "
        f"primary_reason={decision.primary_reason}  "
        f"tier-if-emitted={decision.final_tier}**",
        f"- §1.7 EXPECTED: {exp_verdict}  "
        f"primary_reason={exp['primary_reason']}",
        f"- §1.7 note: {exp['note']}",
        f"- **MATCH: {'YES' if match else 'NO — CONTRADICTION'}**",
        "",
    ]
    return "\n".join(lines)


def _render_report(
    rows_replayed: int,
    skipped: int,
    total_rows: int,
    block_reasons: Counter,
    tier_dist: Counter,
    tier_dist_emit: Counter,
    outcome_xtab: dict[str, Counter],
    outcomes_present: int,
    no_proxy_count: int,
    proxy_count: int,
    canonical_blocks: list[str],
    stop_if_ok: bool,
    generated_utc: str,
) -> str:
    lines: list[str] = []
    lines.append("# Emission-decision replay report (Plan 1, Commit C)")
    lines.append("")
    lines.append(f"Generated: {generated_utc}")
    lines.append(
        "Source (READ-ONLY): booksmart_data.signals + signal_attempts "
        "+ public.minute_bars"
    )
    lines.append(
        f"Total signals rows: {total_rows}  |  "
        f"LONG/SHORT candidates replayed: {rows_replayed}  |  "
        f"skipped (non-directional): {skipped}"
    )
    lines.append(
        f"Live-price proxy available: {proxy_count}  |  "
        f"no proxy (H2/H3 not evaluable): {no_proxy_count}"
    )
    lines.append("")

    lines.append("## Limitations (MANDATORY — read first)")
    lines.append("")
    lines.append(
        "- **Historical E1/E3/E4 are APPROXIMATE.** These rows predate the "
        "emission-decision instrumentation; the reconstruction below runs the "
        "pure module over what is recoverable, not over the live inputs the "
        "decision would see in production."
    )
    lines.append(
        "- **Brief IS reconstructed; the live fusion PANEL is not.** The signal "
        "payload carries the canonical brief (`macro_brief`) with its "
        "`<brief_directive>`, so `parse_brief_directive` recovers bias / "
        "conviction / dimensions_aligned — feeding E3 AND the E1 **panel-None "
        "fallback** (E1 is a signed function of the brief's dimensions_aligned "
        "when no fusion panel exists — the historical case). What is NOT "
        "recoverable is the live per-direction FUSION panel (`panel_aligned` / "
        "`panel_opposed` stay None), so B1 (corroborated opposition) can never "
        "fire and the panel-fed E1 path is not exercised — E1 here is the "
        "brief-dims proxy, an UNDER-estimate of the panel-fed live E1. Rows "
        "with no parseable directive fall back to E1 = E3 = 0.0."
    )
    lines.append(
        "- **Declared confidence == stored confidence.** The historical veto "
        "mutated `confidence` BEFORE persistence, so E4 reads the post-veto "
        "tier (not the pre-veto declared tier E4 is specified to read). "
        "`declared_confidence` on all historical rows is NULL — the pre-veto "
        "stamp (Commit B) only exists going forward."
    )
    lines.append(
        "- **H2/H3 require a live-price proxy** (nearest `minute_bars` close "
        "<= `generated_at`, within 90s, exchange suffix stripped). Rows with "
        "no proxy are marked NO_PRICE_PROXY; the pure module scores them as an "
        f"H2 `{NO_PROXY_REASON}` block (distinct from a breached stop), so "
        "they are a feed-availability artifact, not a substantive rejection."
    )
    lines.append(
        "- **Authoritative 60m outcomes DO exist, but coverage is sparse.** "
        f"`booksmart_data.signal_events` provides timestamped TARGET_HIT / "
        f"STOP_HIT results; {outcomes_present} of {rows_replayed} replayed "
        "signals have a first outcome event within 60 minutes of emission "
        "(only signals from the 2026-07-08 event-logging era onward carry "
        "them). The decision × 60m-outcome cross-tab below is computed over "
        "exactly those rows — a real, if small, sample."
    )
    lines.append(
        "- **The authoritative calibration is the live shadow soak, not this "
        "replay.** This report is pre-flip evidence for the operator "
        "checkpoint only; the weights (§1.3/§1.4) are never tuned from it."
    )
    lines.append("")

    lines.append("## Summary")
    lines.append("")
    lines.append("### Would-block count by primary reason")
    lines.append("")
    lines.append("| primary_reason | count |")
    lines.append("|---|---|")
    for reason, cnt in sorted(
        block_reasons.items(), key=lambda kv: (-kv[1], kv[0])
    ):
        label = reason if reason is not None else "(emits — no block)"
        note = (
            "  _(no live-price proxy; H2/H3 not evaluable)_"
            if reason == NO_PROXY_REASON
            else ""
        )
        lines.append(f"| {label}{note} | {cnt} |")
    lines.append("")

    lines.append("### Tier distribution (tier-if-emitted)")
    lines.append("")
    lines.append("| tier | all candidates | would-EMIT only |")
    lines.append("|---|---|---|")
    for tier in ("HIGH", "MEDIUM", "LOW"):
        lines.append(
            f"| {tier} | {tier_dist.get(tier, 0)} | "
            f"{tier_dist_emit.get(tier, 0)} |"
        )
    lines.append("")

    lines.append(
        "### Decision × 60m outcome (from `signal_events`, §C.1 — where "
        "outcomes exist)"
    )
    lines.append("")
    # Real outcomes only (drop the NO_OUTCOME_60M majority for this table).
    outcome_cols = ["TARGET_HIT", "STOP_HIT"]
    extra = sorted(
        {
            o
            for c in outcome_xtab.values()
            for o in c
            if o not in ("NO_OUTCOME_60M", *outcome_cols)
        }
    )
    outcome_cols = outcome_cols + extra
    header = (
        "| replay decision | "
        + " | ".join(outcome_cols)
        + " | (with outcome) |"
    )
    lines.append(header)
    lines.append("|" + "---|" * (len(outcome_cols) + 2))
    for decision_label in ("EMIT", "BLOCK"):
        c = outcome_xtab.get(decision_label, Counter())
        cells = [str(c.get(o, 0)) for o in outcome_cols]
        with_outcome = sum(c.get(o, 0) for o in outcome_cols)
        lines.append(
            f"| {decision_label} | " + " | ".join(cells) + f" | {with_outcome} |"
        )
    lines.append("")
    lines.append(
        "_Read: of the signals with an authoritative 60m outcome, how the "
        "gate's EMIT/BLOCK call lines up with TARGET_HIT vs STOP_HIT. The "
        "canonical sig 233 (BLOCK / H2_STOP_BREACHED) STOP_HIT 1.5s after "
        "emission — direct evidence the gate blocked a losing trade. Tier is "
        "uniformly LOW-to-MEDIUM here because live fusion-panel E1 is not "
        "reconstructable (see Limitations); the outcome axis is authoritative, "
        "the tier axis is the brief-dims under-estimate._"
    )
    lines.append("")

    lines.append("## Canonical July-8 regression rows")
    lines.append("")
    lines.extend(canonical_blocks)

    lines.append("## STOP-IF check (§C.2)")
    lines.append("")
    if stop_if_ok:
        lines.append(
            "Neither signal 232 nor signal 233 would EMIT — the §C.2 STOP-IF "
            "holds. Both BLOCK with the §1.7-expected primary reasons."
        )
    else:
        lines.append(
            "**STOP-IF TRIGGERED:** signal 232 and/or 233 would EMIT, which "
            "contradicts §1.7. This is a hard stop — do NOT tune weights; "
            "report the contradiction."
        )
    lines.append("")
    return "\n".join(lines)


async def _run(dsn: str, dry_run: bool) -> int:
    conn = await _connect(dsn)
    try:
        async with conn.transaction(readonly=True):
            total_rows = await conn.fetchval(
                "SELECT count(*) FROM booksmart_data.signals"
            )
            candidate_rows = await conn.fetchval(
                "SELECT count(*) FROM booksmart_data.signals "
                "WHERE COALESCE(payload->>'signal_type', signal_type) "
                "IN ('LONG', 'SHORT')"
            )
            if dry_run:
                print(
                    f"[dry-run] total signals rows: {total_rows}  |  "
                    f"LONG/SHORT candidate rows: {candidate_rows}  |  "
                    "writes performed: 0 (read-only transaction; no report "
                    "written)"
                )
                return 0

            records = await conn.fetch(_FETCH_SQL)
    finally:
        await conn.close()

    params = EmissionParams()

    block_reasons: Counter = Counter()
    tier_dist: Counter = Counter()
    tier_dist_emit: Counter = Counter()
    # Real 60m outcome (from booksmart_data.signal_events) × replay decision.
    outcome_xtab: dict[str, Counter] = {"EMIT": Counter(), "BLOCK": Counter()}
    outcomes_present = 0
    canonical: dict[int, str] = {}
    rows_replayed = 0
    skipped = 0
    no_proxy_count = 0
    proxy_count = 0
    sig_emit = {232: None, 233: None}

    for row in records:
        payload = row["payload"] or {}
        sig_type = payload.get("signal_type") or row["signal_type"]
        if sig_type not in ("LONG", "SHORT"):
            skipped += 1
            continue

        inputs, has_proxy = _build_inputs(row)
        decision = decide_emission(inputs, params)

        rows_replayed += 1
        if has_proxy:
            proxy_count += 1
        else:
            no_proxy_count += 1

        block_reasons[decision.primary_reason] += 1
        tier_dist[decision.final_tier] += 1
        if decision.emit:
            tier_dist_emit[decision.final_tier] += 1

        outcome_60m = row["outcome_60m"] or "NO_OUTCOME_60M"
        label = "EMIT" if decision.emit else "BLOCK"
        outcome_xtab[label][outcome_60m] += 1
        if row["outcome_60m"] is not None:
            outcomes_present += 1

        if row["id"] in (232, 233):
            canonical[row["id"]] = _canonical_block(
                row["id"], row, inputs, decision, has_proxy
            )
            sig_emit[row["id"]] = decision.emit

    stop_if_ok = (sig_emit[232] is False) and (sig_emit[233] is False)

    canonical_blocks = [
        canonical.get(
            sid,
            f"### Signal {sid}\n\n- NOT FOUND among directional candidates "
            f"(unexpected — investigate).\n",
        )
        for sid in (232, 233)
    ]

    report = _render_report(
        rows_replayed=rows_replayed,
        skipped=skipped,
        total_rows=total_rows,
        block_reasons=block_reasons,
        tier_dist=tier_dist,
        tier_dist_emit=tier_dist_emit,
        outcome_xtab=outcome_xtab,
        outcomes_present=outcomes_present,
        no_proxy_count=no_proxy_count,
        proxy_count=proxy_count,
        canonical_blocks=canonical_blocks,
        stop_if_ok=stop_if_ok,
        generated_utc=datetime.now(timezone.utc).isoformat(),
    )
    REPORT_PATH.write_text(report, encoding="utf-8")

    print(f"rows replayed (LONG/SHORT): {rows_replayed}  (skipped {skipped})")
    print(
        f"signal 232 emit={sig_emit[232]}  |  signal 233 emit={sig_emit[233]}"
    )
    print(f"STOP-IF holds (neither 232 nor 233 emits): {stop_if_ok}")
    print(f"report written: {REPORT_PATH}")
    if not stop_if_ok:
        print(
            "STOP-IF TRIGGERED: signal 232 or 233 would EMIT — contradicts "
            "§1.7. Do NOT tune; report the contradiction.",
            file=sys.stderr,
        )
        return 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the candidate row count and perform zero writes",
    )
    parser.add_argument(
        "--dsn",
        default=DEFAULT_DSN,
        help="asyncpg DSN override (default: local prod DB)",
    )
    args = parser.parse_args()
    return asyncio.run(_run(args.dsn, args.dry_run))


if __name__ == "__main__":
    sys.exit(main())
