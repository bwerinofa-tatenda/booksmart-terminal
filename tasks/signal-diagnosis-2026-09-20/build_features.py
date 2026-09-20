"""Join every constructed signal since 2026-09-01 to the state the pipeline had.

Reads the outcome verdicts from the scorer's JSON and the decision-time state
from Postgres, and writes one flat row per constructed signal.

Read-only. Writes signal-features.json next to this file.
"""

from __future__ import annotations

import csv
import io
import json
import subprocess
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

PSQL = [
    "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
    "exec", "-T", "timescaledb", "psql", "-U", "booksmart", "-d", "booksmart",
]

SINCE = "2026-09-01T00:00:00Z"
ERA_BOUNDARY = datetime(2026, 9, 14, 16, 35, 0, tzinfo=timezone.utc)
HERE = Path(__file__).resolve().parent
SCORES = HERE.parent.parent / "docs" / "signal-review" / "2026-09-20" / "scores-b.json"
OUT = HERE / "signal-features.json"

SPECIALISTS = ("svi", "cumulative_delta", "liquidity", "options", "large_trades", "volume_profile")


def query(sql: str) -> list[dict[str, str]]:
    r = subprocess.run(
        [*PSQL, "-c", f"COPY ({sql}) TO STDOUT WITH CSV HEADER"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )
    if r.returncode != 0:
        raise SystemExit(f"psql failed ({r.returncode}):\n{r.stderr}")
    return list(csv.DictReader(io.StringIO(r.stdout)))


def dt(v: str | None) -> datetime | None:
    return datetime.fromisoformat(v) if v else None


def jload(v: str | None):
    if not v:
        return None
    try:
        return json.loads(v)
    except (ValueError, TypeError):
        return None


def latest_before(rows: list[dict], group_key: str, time_key: str):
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


def rule_ids(rules_fired_raw) -> list[str]:
    """`rules_fired` is a JSON list of 'Rn <note>' strings; keep id + fired/suspended."""
    out = []
    for s in (rules_fired_raw or []):
        head = str(s).split(" ", 1)
        rid = head[0]
        note = head[1] if len(head) > 1 else ""
        out.append(f"{rid}~SUSPENDED" if note.startswith("suspended") else rid)
    return out


def session_of(code: str | None) -> str:
    """signal_code is DDMMYY<SESSION><n>, e.g. 010926ASIA1."""
    if not code or len(code) < 7:
        return "UNKNOWN"
    tail = code[6:]
    return "".join(ch for ch in tail if not ch.isdigit()) or "UNKNOWN"


def main() -> None:
    scores = json.loads(SCORES.read_text(encoding="utf-8"))
    by_id = {int(r["id"]): r for r in scores["constructed"]}
    print(f"scorer constructed rows: {len(by_id)}", file=sys.stderr)

    signals = query(
        "select id, instrument, signal_type, confidence, trigger, signal_code, "
        "generated_at, payload::text as payload "
        f"from booksmart_data.signals where generated_at >= '{SINCE}' order by generated_at"
    )
    attempts_rows = query(
        "select created_at, instrument, signal_id, failed_gate, bias_status, "
        "bias_fired_trigger, veto_reason, decision_json, atr_points, atr_reason "
        "from booksmart_data.signal_attempts "
        f"where outcome = 'EMITTED' and created_at >= '{SINCE}' order by created_at"
    )
    attempts = {}
    for r in attempts_rows:
        attempts.setdefault((r["signal_id"], r["instrument"]), r)

    directive_rows = query(
        "select created_at, cycle_id, panel_id, instrument, regime, bias, conviction, "
        "primary_p, dimensions_aligned, invalidation, squeeze_watch, alt1_bias, "
        "rules_fired, brief_mode "
        "from booksmart_data.staging_mech_directives "
        "where created_at >= '2026-08-31' order by created_at"
    )
    for r in directive_rows:
        r["_at"] = dt(r["created_at"])
        r["_rules"] = rule_ids(jload(r["rules_fired"]))
    find_directive = latest_before(directive_rows, "instrument", "_at")

    panel_rows = query(
        "select panel_id, cycle_id, instrument, dominant_side, dimensions_aligned, "
        "alignment_score, long_alignment_score, short_alignment_score, "
        "flow_vote, generated_at, findings_in_force "
        "from booksmart_data.staging_fusion_panels "
        "where generated_at >= '2026-08-31' order by generated_at"
    )
    panels_by_id = {r["panel_id"]: r for r in panel_rows}
    for r in panel_rows:
        r["_at"] = dt(r["generated_at"])
    find_panel = latest_before(panel_rows, "instrument", "_at")

    finding_rows = query(
        "select panel_id, specialist_key, bias, state, degraded, provider, model, "
        "primary_level, primary_level_role, confidence, generated_at, instrument "
        "from booksmart_data.staging_specialist_findings "
        "where generated_at >= '2026-08-31' order by generated_at"
    )
    findings_by_panel: dict[str, dict[str, dict]] = defaultdict(dict)
    for r in finding_rows:
        findings_by_panel[r["panel_id"]][r["specialist_key"]] = r

    rows = []
    join_tally = defaultdict(int)
    for s in signals:
        sid = int(s["id"])
        sc = by_id.get(sid)
        if sc is None:
            continue  # EP emission or outside the scorer's constructed set
        payload = jload(s["payload"]) or {}
        at = dt(s["generated_at"])
        inst = s["instrument"]
        side = sc["side"]

        att = attempts.get((s["signal_code"], inst))
        join_tally["attempt_hit" if att else "attempt_miss"] += 1
        dec = jload(att["decision_json"]) if att else None

        d = find_directive(inst, at)
        join_tally["directive_hit" if d else "directive_miss"] += 1

        pid = payload.get("specialist_panel_id")
        panel, route = None, "none"
        if pid and pid in panels_by_id:
            panel, route = panels_by_id[pid], "payload.specialist_panel_id"
        elif d and d.get("panel_id") in panels_by_id:
            panel, route = panels_by_id[d["panel_id"]], "directive.panel_id"
        else:
            panel = find_panel(inst, at)
            route = "latest_before" if panel else "none"
        join_tally[f"panel_route:{route}"] += 1

        fnd = findings_by_panel.get(panel["panel_id"], {}) if panel else {}
        spec = {}
        agree = oppose = 0
        for k in SPECIALISTS:
            f = fnd.get(k)
            if f is None:
                spec[k] = {"bias": None, "state": None, "degraded": None, "provider": None}
                continue
            deg = f["degraded"] == "t"
            spec[k] = {
                "bias": f["bias"] or None,
                "state": f["state"] or None,
                "degraded": deg,
                "provider": f["provider"] or None,
            }
            if not deg and f["bias"] in ("LONG", "SHORT"):
                if f["bias"] == side:
                    agree += 1
                else:
                    oppose += 1

        fv = jload(panel["flow_vote"]) if panel and panel.get("flow_vote") else None
        comps = (dec or {}).get("components") or {}
        gates = (dec or {}).get("gates") or {}
        verd = sc["verdicts"]

        rows.append({
            "id": sid,
            "product": sc["product"],
            "instrument": inst,
            "generated_at": s["generated_at"],
            "era": "pre" if at < ERA_BOUNDARY else "post",
            "session": session_of(s["signal_code"]),
            "side": side,
            "tier": sc["tier"],
            "declared_confidence": payload.get("declared_confidence"),
            "confidence_explicit": payload.get("confidence_explicit"),
            # directive (mechanical synthesis)
            "d_regime": d["regime"] if d else None,
            "d_bias": d["bias"] if d else None,
            "d_conviction": d["conviction"] if d else None,
            "d_primary_p": float(d["primary_p"]) if d and d["primary_p"] else None,
            "d_dims_aligned": int(d["dimensions_aligned"]) if d and d["dimensions_aligned"] else None,
            "d_rules": d["_rules"] if d else [],
            "d_invalidation": (d["invalidation"] or "").split(":")[0] if d else None,
            "d_squeeze": d["squeeze_watch"] if d else None,
            "d_brief_mode": d["brief_mode"] if d else None,
            "d_age_s": (at - d["_at"]).total_seconds() if d else None,
            # fusion panel
            "f_dominant": panel["dominant_side"] if panel else None,
            "f_dims": int(panel["dimensions_aligned"]) if panel and panel["dimensions_aligned"] else None,
            "f_align": float(panel["alignment_score"]) if panel and panel["alignment_score"] else None,
            "flow_agreement": (fv or {}).get("agreement"),
            "flow_direction": (fv or {}).get("direction"),
            "flow_quality": (fv or {}).get("quality"),
            "panel_route": route,
            # specialists
            "spec": spec,
            "n_agree": agree,
            "n_oppose": oppose,
            # emission decision
            "net": (dec or {}).get("net"),
            "final_tier": (dec or {}).get("final_tier"),
            "primary_reason": (dec or {}).get("primary_reason"),
            "e1": comps.get("E1"), "e3": comps.get("E3"),
            "e4": comps.get("E4"), "p1": comps.get("P1"),
            "p2": comps.get("P2"), "transition": comps.get("TRANSITION_ALIGN"),
            "p3": comps.get("P3"), "p4": comps.get("P4"),
            "cf_net": (dec or {}).get("counterfactual_net"),
            "cf_tier": (dec or {}).get("counterfactual_tier"),
            "constr_block": (dec or {}).get("construction_would_block"),
            "constr_reason": (dec or {}).get("construction_primary_reason"),
            "gates": gates,
            "bias_status": att["bias_status"] if att else None,
            "veto_reason": att["veto_reason"] if att else None,
            # geometry
            "entry": sc["entry"], "stop": sc["stop"], "targets": sc["targets"],
            "r_points": sc["r_points"],
            "stop_source": payload.get("stop_source"),
            "risk_ticks": payload.get("risk_ticks"),
            "atr_points": payload.get("atr_points"),
            "stop_cap_exceeded": payload.get("stop_cap_exceeded"),
            "trigger_head": (s["trigger"] or "").split(":")[0] or None,
            "trigger": s["trigger"] or None,
            # outcome
            "verdicts": verd,
            "t1_first": verd[0] == "HIT_BEFORE_STOP",
            "t2_first": verd[1] == "HIT_BEFORE_STOP",
            "t3_first": verd[2] == "HIT_BEFORE_STOP",
            "stop_first": verd[0] == "STOP_FIRST",
            "mfe_r_60": ((sc.get("excursions") or {}).get("60") or {}).get("mfe_r"),
            "mae_r_60": ((sc.get("excursions") or {}).get("60") or {}).get("mae_r"),
            "window_complete_240": ((sc.get("window_complete") or {}).get("240")),
        })

    OUT.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(f"wrote {len(rows)} rows to {OUT}", file=sys.stderr)
    print(dict(join_tally), file=sys.stderr)
    miss = [r["id"] for r in rows if r["d_regime"] is None]
    print(f"rows with no directive: {len(miss)} {miss[:10]}", file=sys.stderr)


if __name__ == "__main__":
    main()
