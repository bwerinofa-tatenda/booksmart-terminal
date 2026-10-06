"""Extract per-signal dossiers for the 2026-09-05 weekly signal review.

Reads the signal, attempt, directive, fusion-panel, specialist-finding,
episode, ledger-gate and event rows for the review window, joins each
signal to its surrounding context by measured key, and writes one JSON
file per signal. Mechanical extraction only: no scoring, no judgement.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import subprocess
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

PSQL = [
    "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
    "exec", "-T", "timescaledb", "psql", "-U", "booksmart", "-d", "booksmart",
]

DEFAULT_SINCE = "2026-09-01T21:15:03Z"
DEFAULT_OUT = "docs/signal-review/2026-09-05/dossiers"
REPORT_TRUNCATE = 600

COLS = {
    "signals": "id, instrument, signal_type, confidence, trigger, signal_code, payload::text as payload, generated_at",
    "attempts": "id, created_at, instrument, outcome, signal_id, signal_type, confidence, failed_gate, bias_status, bias_fired_trigger, veto_reason, error_class, macro_provider, macro_model, micro_provider, micro_model, latency_ms, context_payload_size_bytes, trigger, macro_brief_failed, macro_brief_failure_reason, suppressed_duplicate, decision_json, error_message, atr_points, atr_reason",
    "directives": "id, created_at, cycle_id, panel_id, instrument, brief_mode, regime, bias, conviction, primary_p, dimensions_aligned, invalidation, squeeze_watch, alt1_bias, alt1_p, alt1_activation, alt2_bias, alt2_p, alt2_activation, rules_fired, digest_text, brain_regime, brain_bias, brain_conviction, brain_primary_p, brain_malformed, brain_text, match_bias, match_regime, match_conviction, generated_at, inputs_json",
    "panels": "id, panel_id, cycle_id, alignment_score, dimensions_aligned, long_alignment_score, short_alignment_score, dominant_side, shared_level_weight, flow_vote, cycle_mode, cycle_complete, generated_at, instrument, findings_agree, findings_parity, findings_in_force",
    "findings": "id, panel_id, cycle_id, specialist_key, bias, state, trajectory, confidence, one_line, report, primary_level, primary_level_role, degraded, failure_class, retry_count, missing_cross_inputs, latency_ms, provider, model, generated_at, instrument",
    "episodes": "id, episode_type, instrument, side, level_price::text as level_price, verdict, opened_at, resolved_at, duration_seconds::text as duration_seconds, session_bucket, instant_regime, confirmed_regime, transitions::text as transitions, priors::text as priors, created_at, observed::text as observed",
    "gates": "id, at, instrument, side, emit, enabled, conviction, raw_conviction, threshold, conviction_met, confirmation_is_new, fresh_type, fresh_age_s, decay_half_life_s, freshness_window_s, reason, created_at",
    "events": "id, ts, signal_id, update_type, target_index, instrument, signal_type, confidence, created_at",
}


def query(sql: str) -> list[dict[str, str]]:
    """Run one COPY-wrapped SELECT through the container, parsed as CSV."""
    result = subprocess.run(
        [*PSQL, "-c", f"COPY ({sql}) TO STDOUT WITH CSV HEADER"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}):\n{result.stderr}")
    return list(csv.DictReader(io.StringIO(result.stdout)))


def _bool(v: str) -> bool | None:
    return {"t": True, "f": False}.get(v)


def _int(v: str) -> int | None:
    return int(v) if v else None


def _float(v: str) -> float | None:
    return float(v) if v else None


def _json(v: str) -> object | None:
    return json.loads(v) if v else None


def _dt(v: str) -> datetime | None:
    return datetime.fromisoformat(v) if v else None


_CAST = {"bool": _bool, "int": _int, "float": _float, "json": _json}


def convert(row: dict, **groups: tuple[str, ...]) -> dict:
    """Type-convert the named keys of a raw CSV row dict, then null the rest.

    Args:
        groups: casters by name (``bool``, ``int``, ``float``, ``json``),
            each mapped to the keys of ``row`` it applies to. psql's CSV
            output makes NULL and '' indistinguishable, so every remaining
            blank text field is normalised to None rather than kept as ''.
    """
    for kind, keys in groups.items():
        for k in keys:
            row[k] = _CAST[kind](row.get(k, ""))
    for k, v in row.items():
        if v == "":
            row[k] = None
    return row


def bare(instrument: str) -> str:
    """``GCZ6:COMEX`` to ``GCZ6``, the form episodes and ledger gates use."""
    return instrument.split(":", 1)[0]


def truncate_report(text: str | None) -> str | None:
    if text is None or len(text) <= REPORT_TRUNCATE:
        return text
    return text[:REPORT_TRUNCATE] + f"...[truncated {len(text) - REPORT_TRUNCATE} chars]"


def index_latest_before(rows: list[dict], group_key: str, time_key: str):
    """Build a ``(group, at) -> latest row at or before at`` lookup."""
    grouped: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        grouped[r[group_key]].append(r)
    for lst in grouped.values():
        lst.sort(key=lambda x: x[time_key])
    stamps = {k: [x[time_key] for x in v] for k, v in grouped.items()}

    def find(group: str, at: datetime) -> dict | None:
        marks = stamps.get(group, [])
        i = bisect_right(marks, at) - 1
        return grouped[group][i] if i >= 0 else None

    return find


def load_signals(since: str) -> list[dict]:
    rows = query(
        f"select {COLS['signals']} from booksmart_data.signals "
        f"where generated_at > '{since}' order by generated_at"
    )
    for r in rows:
        r["id"] = int(r["id"])
        r["_payload"] = json.loads(r["payload"]) if r["payload"] else {}
        r["_at"] = _dt(r["generated_at"])
        convert(r)
    return rows


def load_attempts(since: str) -> dict[tuple[str, str], list[dict]]:
    rows = query(
        f"select {COLS['attempts']} from booksmart_data.signal_attempts "
        f"where outcome = 'EMITTED' and created_at > '{since}' order by created_at"
    )
    by_key: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        r["id"] = int(r["id"])
        convert(
            r, bool=("macro_brief_failed", "suppressed_duplicate"),
            int=("latency_ms", "context_payload_size_bytes"),
            float=("atr_points",), json=("decision_json",),
        )
        by_key[(r["signal_id"], r["instrument"])].append(r)
    return by_key


def load_directives(lo: str):
    rows = query(
        f"select {COLS['directives']} from booksmart_data.staging_mech_directives "
        f"where created_at > '{lo}' order by created_at"
    )
    for r in rows:
        r["id"] = int(r["id"])
        convert(
            r, bool=("brain_malformed", "match_bias", "match_regime", "match_conviction"),
            int=("dimensions_aligned",),
            float=("primary_p", "alt1_p", "alt2_p", "brain_primary_p"),
            json=("rules_fired", "inputs_json"),
        )
        r["_created_at"] = _dt(r["created_at"])
    return index_latest_before(rows, "instrument", "_created_at")


def load_panels(since: str) -> tuple[dict[str, dict], object]:
    """A panel_id lookup, plus a (instrument, at) -> latest-before fallback."""
    rows = query(
        f"select {COLS['panels']} from booksmart_data.staging_fusion_panels "
        f"where generated_at > '{since}' order by generated_at"
    )
    # A half-hour panel is never the one a signal was built on.
    rows = [r for r in rows if r["cycle_mode"] != "half_hour"]
    for r in rows:
        r["id"] = int(r["id"])
        convert(
            r, bool=("cycle_complete", "findings_in_force"),
            int=("dimensions_aligned", "findings_agree"),
            float=("alignment_score", "long_alignment_score",
                    "short_alignment_score", "shared_level_weight"),
        )
        r["_at"] = _dt(r["generated_at"])
    by_id = {r["panel_id"]: r for r in rows}
    return by_id, index_latest_before(rows, "instrument", "_at")


def load_findings(since: str) -> dict[str, list[dict]]:
    rows = query(
        f"select {COLS['findings']} from booksmart_data.staging_specialist_findings "
        f"where generated_at > '{since}' order by generated_at"
    )
    by_panel: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        r["id"] = int(r["id"])
        convert(r, bool=("degraded",), int=("retry_count", "latency_ms"),
                float=("confidence", "primary_level"))
        r["report"] = truncate_report(r["report"])
        by_panel[r["panel_id"]].append(r)
    return by_panel


def load_episodes(lo: str, hi: str) -> list[dict]:
    rows = query(
        f"select {COLS['episodes']} from public.pattern_episodes "
        f"where (opened_at > '{lo}' and opened_at < '{hi}') "
        f"or (resolved_at > '{lo}' and resolved_at < '{hi}')"
    )
    for r in rows:
        r["id"] = int(r["id"])
        convert(r, float=("level_price", "duration_seconds"),
                json=("transitions", "priors", "observed"))
        r["_opened_at"] = _dt(r["opened_at"])
        r["_resolved_at"] = _dt(r["resolved_at"])
    return rows


def load_gates(lo: str, hi: str) -> list[dict]:
    rows = query(
        f"select {COLS['gates']} from public.ledger_gate_decisions "
        f"where at > '{lo}' and at < '{hi}'"
    )
    for r in rows:
        r["id"] = int(r["id"])
        convert(
            r, bool=("emit", "enabled", "conviction_met", "confirmation_is_new"),
            float=("conviction", "raw_conviction", "threshold", "fresh_age_s",
                    "decay_half_life_s", "freshness_window_s"),
        )
        r["_at"] = _dt(r["at"])
    return rows


def load_events(since: str) -> dict[tuple[str, str], list[dict]]:
    rows = query(
        f"select {COLS['events']} from booksmart_data.signal_events "
        f"where ts > '{since}' order by ts"
    )
    by_key: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        r["id"] = int(r["id"])
        r["target_index"] = _int(r["target_index"])
        convert(r)
        by_key[(r["signal_id"], r["instrument"])].append(r)
    return by_key


def _resolve_panel(inst: str, at: datetime, payload: dict, directive: dict | None, ctx: dict):
    for key, label in (
        ("specialist_panel_id", "payload.specialist_panel_id"),
        ("specialist_cycle_id", "payload.specialist_cycle_id"),
    ):
        pid = payload.get(key)
        if pid and pid in ctx["panels_by_id"]:
            return ctx["panels_by_id"][pid], label
    if directive and directive.get("panel_id") in ctx["panels_by_id"]:
        return ctx["panels_by_id"][directive["panel_id"]], "directive.panel_id"
    panel = ctx["latest_panel"](inst, at)
    return panel, ("latest panel before generated_at" if panel else "none")


def build_dossier(signal: dict, ctx: dict) -> dict:
    inst, at, payload = signal["instrument"], signal["_at"], signal["_payload"]
    notes = []

    attempt = ctx["attempts"].get((signal["signal_code"], inst))
    notes.append(
        f"attempt: {len(attempt)} EMITTED row(s) via (signal_code, instrument)"
        if attempt else "attempt: none (EP emissions carry no attempt row)"
    )

    directive = ctx["find_directive"](inst, at)
    notes.append(
        f"directive: latest at or before generated_at, created_at={directive['created_at']}"
        if directive else "directive: none found at or before generated_at"
    )

    panel, route = _resolve_panel(inst, at, payload, directive, ctx)
    notes.append(f"fusion_panel: route={route}")

    findings = ctx["findings"].get(panel["panel_id"]) if panel else None
    notes.append(
        f"findings: {len(findings)} row(s) for panel_id={panel['panel_id']}"
        if panel else "findings: no panel resolved"
    )

    lo, hi = at - timedelta(minutes=60), at + timedelta(minutes=5)
    episodes = [
        e for e in ctx["episodes"] if bare(inst) == e["instrument"]
        and ((e["_opened_at"] and lo <= e["_opened_at"] <= hi)
             or (e["_resolved_at"] and lo <= e["_resolved_at"] <= hi))
    ]
    notes.append(f"episodes: {len(episodes)} row(s) in [-60m, +5m] on {bare(inst)}")

    glo, ghi = at - timedelta(minutes=10), at + timedelta(minutes=1)
    gates = [
        g for g in ctx["gates"]
        if bare(inst) == g["instrument"] and glo <= g["_at"] <= ghi
    ]
    notes.append(f"ledger_gates: {len(gates)} row(s) in [-10m, +1m] on {bare(inst)}")

    events = ctx["events"].get((signal["signal_code"], inst), [])
    notes.append(f"events: {len(events)} row(s) via (signal_code, instrument)")

    def clean(d: dict) -> dict:
        drop = {"_payload", "_at", "_created_at", "_opened_at", "_resolved_at"}
        return {k: v for k, v in d.items() if k not in drop}

    return {
        "signal": clean(signal) | {"payload": payload},
        "attempt": attempt,
        "directive": clean(directive) if directive else None,
        "fusion_panel": clean(panel) if panel else None,
        "findings": findings,
        "episodes": [clean(e) for e in episodes],
        "ledger_gates": [clean(g) for g in gates],
        "events": events,
        "join_notes": notes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", default=DEFAULT_SINCE)
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()

    signals = load_signals(args.since)
    if not signals:
        raise SystemExit(f"no signals after {args.since}")
    lo = (min(s["_at"] for s in signals) - timedelta(hours=1)).isoformat()
    hi = (max(s["_at"] for s in signals) + timedelta(hours=1)).isoformat()
    directive_lo = (min(s["_at"] for s in signals) - timedelta(days=1)).isoformat()
    panels_by_id, latest_panel = load_panels(args.since)

    ctx = {
        "attempts": load_attempts(args.since),
        "find_directive": load_directives(directive_lo),
        "panels_by_id": panels_by_id,
        "latest_panel": latest_panel,
        "findings": load_findings(args.since),
        "episodes": load_episodes(lo, hi),
        "gates": load_gates(lo, hi),
        "events": load_events(args.since),
    }

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    tally = defaultdict(int)
    for signal in signals:
        dossier = build_dossier(signal, ctx)
        (out_dir / f"{signal['id']}.json").write_text(
            json.dumps(dossier, indent=2), encoding="utf-8"
        )
        for key in ("attempt", "directive", "fusion_panel", "findings"):
            tally[f"null_{key}"] += dossier[key] is None
        for key in ("episodes", "ledger_gates", "events"):
            tally[f"empty_{key}"] += not dossier[key]

    print(f"wrote {len(signals)} dossiers to {out_dir}", file=sys.stderr)
    print(dict(tally), file=sys.stderr)


if __name__ == "__main__":
    main()
