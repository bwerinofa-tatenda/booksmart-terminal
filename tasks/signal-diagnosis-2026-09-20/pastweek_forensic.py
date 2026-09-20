"""Per-signal forensic for the 30 constructed signals after the 09-14 deploy.

Reuses ``decompose.py`` for the tape, sigma60, forward slices and the shipped
race, and ``signal-features.json`` for the decision-time state. Writes
``pastweek-rows.json`` and prints the markdown tables on stdout.

Run from the repo root:
    $env:PYTHONPATH="src"
    python tasks/signal-diagnosis-2026-09-20/pastweek_forensic.py --bars <cache.json>
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import io
import json
import statistics
import subprocess
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, "src")

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("dec", HERE / "decompose.py")
dec = importlib.util.module_from_spec(_spec)
sys.modules["dec"] = dec
_spec.loader.exec_module(dec)

from booksmart.products.registry import get_product_for_symbol  # noqa: E402
from booksmart.research.signal_outcomes import (  # noqa: E402
    TargetVerdict,
    stop_touched,
    target_touched,
)

UTC = timezone.utc
DEPLOY = datetime(2026, 9, 14, 16, 35, tzinfo=UTC)
MINUTE = timedelta(minutes=1)
HIT = TargetVerdict.HIT_BEFORE_STOP
PSQL = [
    "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
    "exec", "-T", "timescaledb", "psql", "-U", "booksmart", "-d", "booksmart",
]
FEATURES = HERE / "signal-features.json"
OUT = HERE / "pastweek-rows.json"


def query(sql: str) -> list[dict[str, str]]:
    r = subprocess.run(
        [*PSQL, "-c", f"COPY ({sql}) TO STDOUT WITH CSV HEADER"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )
    if r.returncode != 0:
        raise SystemExit(f"psql failed ({r.returncode}):\n{r.stderr}")
    return list(csv.DictReader(io.StringIO(r.stdout)))


def pct(k: int, n: int) -> str:
    return "n/a" if n <= 0 else f"{k}/{n}"


def num(v, places: int = 2) -> str:
    return "n/a" if v is None else f"{v:.{places}f}"


def vote_letter(entry: dict) -> str:
    """One character per dimension: L, S, N, or d when degraded."""
    if entry.get("degraded"):
        return "d"
    return {"LONG": "L", "SHORT": "S"}.get(entry.get("bias") or "", "N")


def run_positions(rows: list[dict]) -> dict[int, tuple[int, int]]:
    """Position in, and length of, each same-product same-side 120-minute run."""
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["product"], r["side"])].append(r)
    out: dict[int, tuple[int, int]] = {}
    for members in groups.values():
        members.sort(key=lambda r: r["gen"])
        current = [members[0]]
        runs = []
        for prev, item in zip(members, members[1:], strict=False):
            if item["gen"] - prev["gen"] <= timedelta(minutes=120):
                current.append(item)
            else:
                runs.append(current)
                current = [item]
        runs.append(current)
        for run in runs:
            for i, member in enumerate(run):
                out[member["id"]] = (i + 1, len(run))
    return out


def slice_after(row: dict, lo: datetime, minutes: int) -> list:
    tp = row["tape"]
    hi = lo + timedelta(minutes=minutes)
    return tp["series"][bisect_right(tp["stamps"], lo) : bisect_right(tp["stamps"], hi)]


def excursion(row: dict, lo: datetime, hi: datetime) -> tuple[float, float]:
    """Max favourable and max adverse move in R over [lo, hi], from the entry."""
    tp, sign, entry, r_pts = row["tape"], row["sign"], row["entry"], row["r_pts"]
    win = tp["series"][bisect_right(tp["stamps"], lo) - 1 : bisect_right(tp["stamps"], hi)]
    if not win:
        return 0.0, 0.0
    best = max(sign * ((b.high if sign > 0 else b.low) - entry) for b in win)
    worst = min(sign * ((b.low if sign > 0 else b.high) - entry) for b in win)
    return best / r_pts, worst / r_pts


def mins(a: datetime | None, b: datetime | None) -> int | None:
    return None if (a is None or b is None) else int(round((b - a).total_seconds() / 60))


def build(args) -> tuple[list[dict], dict]:
    with open(args.scores, encoding="utf-8") as fh:
        scores = json.load(fh)
    stamps = [datetime.fromisoformat(s["generated_at"]) for s in scores["constructed"]]
    tape = dec.load_bars(
        args.bars, min(stamps) - timedelta(hours=8), datetime.now(UTC) + timedelta(minutes=1)
    )
    allrows, dropped = dec.build(scores, tape)
    positions = run_positions(allrows)
    by_id = {int(s["id"]): s for s in scores["constructed"]}
    feats = {r["id"]: r for r in json.loads(FEATURES.read_text(encoding="utf-8"))}

    panels = query(
        "select s.id::text as sid, p.long_alignment_score as la, "
        "p.short_alignment_score as sa, p.dominant_side "
        "from booksmart_data.signals s join booksmart_data.staging_fusion_panels p "
        "on p.panel_id = s.payload->>'specialist_panel_id' "
        "where s.generated_at >= '2026-09-14T16:35:00Z'"
    )
    panel_by_id = {int(p["sid"]): p for p in panels}

    rows = []
    for r in allrows:
        if r["gen"] < DEPLOY:
            continue
        sid = r["id"]
        sc, ft = by_id[sid], feats.get(sid, {})
        pn = panel_by_id.get(sid, {})
        hit_at = [
            datetime.fromisoformat(t) if t else None for t in sc["target_hit_at"]
        ]
        stop_at = r["stop_hit_at"]
        t1_then_stop = (
            r["verdicts"][0] is HIT
            and r["verdicts"][1] is TargetVerdict.STOP_FIRST
            and stop_at is not None
        )
        post_stop = {}
        if stop_at is not None:
            for h in (240,):
                win = slice_after(r, stop_at, h)
                away = r["stop"] - r["sign"] * abs(r["targets"][0] - r["stop"])
                post_stop[h] = {
                    "t1": any(target_touched(r["side"], b, r["targets"][0]) for b in win),
                    "mirror": any(stop_touched(r["side"], b, away) for b in win),
                    "bars": len(win),
                }
        spec = ft.get("spec") or {}
        rows.append({
            "id": sid,
            "at": r["gen"].strftime("%m-%d %H:%M"),
            "gen": r["gen"].isoformat(),
            "product": r["product"],
            "side": r["side"],
            "tier": r["tier"],
            "la": float(pn["la"]) if pn.get("la") else None,
            "sa": float(pn["sa"]) if pn.get("sa") else None,
            "votes": "".join(
                vote_letter(spec.get(k, {}))
                for k in ("svi", "cumulative_delta", "liquidity", "options",
                          "large_trades", "volume_profile")
            ),
            "n_live": sum(
                1 for k, v in spec.items() if not v.get("degraded") and v.get("bias")
            ),
            "n_agree": ft.get("n_agree"), "n_oppose": ft.get("n_oppose"),
            "regime": ft.get("d_regime"), "conviction": ft.get("d_conviction"),
            "rules": ",".join(ft.get("d_rules") or []) or "-",
            "setup": ft.get("stop_source"), "trigger": ft.get("trigger_head"),
            "net": ft.get("net"), "primary_reason": ft.get("primary_reason"),
            "close": r["ref"], "entry": r["entry"], "stop": r["stop"],
            "t1": r["targets"][0], "t2": r["targets"][1], "t3": r["targets"][2],
            "r_pts": r["r_pts"], "born": r["born_decided"],
            "stop_sig": r["stop_sig"], "sigma60": r["sigma60"],
            "prior60_sig": r["prior60_sig"],
            "run_pos": positions[sid][0], "run_len": positions[sid][1],
            "verdicts": [v.value for v in r["verdicts"]],
            "stop_min": mins(r["gen"], stop_at),
            "t_min": [mins(r["gen"], h) for h in hit_at],
            "fwd60_sig": r["fwd60_sig"], "fwd240_sig": r["fwd240_sig"],
            "t1_then_stop": t1_then_stop,
            "post_stop": post_stop,
            "_row": r,
        })
    facts = {"dropped": dropped, "n_all": len(allrows), "tape": tape, "scores": scores}
    return rows, facts


def forensic_table(rows: list[dict]) -> str:
    head = [
        "id", "UTC", "P", "side", "tier", "L/S align", "votes", "live",
        "regime", "rules", "conv", "setup", "net",
    ]
    body = []
    for r in rows:
        body.append([
            r["id"], r["at"], r["product"], r["side"][0], r["tier"],
            f"{num(r['la'], 1)}/{num(r['sa'], 1)}", r["votes"], r["n_live"],
            (r["regime"] or "-").replace("CONTINUATION", "CONT").replace("REVERSAL", "REV"),
            r["rules"], (r["conviction"] or "-")[:4], r["setup"] or "-", num(r["net"], 2),
        ])
    return dec.table(head, body)


def geometry_table(rows: list[dict]) -> str:
    head = [
        "id", "close", "entry", "stop", "T1", "born", "stop/sig60",
        "prior60 sig", "run", "path (min)", "fwd60", "fwd240",
    ]
    body = []
    for r in rows:
        path = []
        if r["stop_min"] is not None:
            path.append(f"stop@{r['stop_min']}")
        for i, m in enumerate(r["t_min"]):
            if m is not None:
                path.append(f"T{i + 1}@{m}")
        body.append([
            r["id"], f"{r['close']:g}", f"{r['entry']:g}", f"{r['stop']:g}",
            f"{r['t1']:g}", "Y" if r["born"] else "-", num(r["stop_sig"]),
            num(r["prior60_sig"]), f"{r['run_pos']}/{r['run_len']}",
            ", ".join(sorted(path, key=lambda s: int(s.split("@")[1]))) or "-",
            num(r["fwd60_sig"]), num(r["fwd240_sig"]),
        ])
    return dec.table(head, body)


MECHS = {
    "against prior 60-min move": lambda r: r["prior60_sig"] is not None and r["prior60_sig"] < 0,
    "later in a run of 2+": lambda r: r["run_pos"] > 1,
    "born decided": lambda r: r["born"],
    "stop < 0.5 sigma60": lambda r: r["stop_sig"] is not None and r["stop_sig"] < 0.5,
    "WEAK conviction": lambda r: r["conviction"] == "WEAK",
    "panel <= 2 live dimensions": lambda r: r["n_live"] <= 2,
    "<= 1 directional vote": lambda r: sum(r["votes"].count(c) for c in "LS") <= 1,
    "n_agree <= 1": lambda r: (r["n_agree"] or 0) <= 1,
    "a dimension opposes the side": lambda r: (r["n_oppose"] or 0) >= 1,
}


def mechanism_table(rows: list[dict]) -> str:
    losers = [r for r in rows if r["verdicts"][0] == "STOP_FIRST"]
    givers = [r for r in rows if r["t1_then_stop"]]
    winners = [r for r in rows if r["verdicts"][0] == "HIT_BEFORE_STOP"]
    body = []
    for name, pred in MECHS.items():
        cells = []
        for group in (losers, givers, winners):
            ids = [r["id"] for r in group if pred(r)]
            cells.append(f"{len(ids)}/{len(group)}" + (f" ({', '.join(map(str, ids))})" if ids else ""))
        body.append([name, *cells])
    return dec.table(
        [
            "mechanism",
            f"stop first (n={len(losers)})",
            f"T1 then stop (n={len(givers)})",
            f"T1 first (n={len(winners)})",
        ],
        body,
    )


def givers_table(rows: list[dict]) -> str:
    body = []
    for r in rows:
        if not r["t1_then_stop"]:
            continue
        raw = r["_row"]
        t1_at = raw["gen"] + timedelta(minutes=r["t_min"][0])
        stop_at = raw["stop_hit_at"]
        mfe, _ = excursion(raw, raw["gen"], stop_at)
        t2_dist = abs(raw["targets"][1] - raw["entry"]) / raw["r_pts"]
        body.append([
            r["id"], r["at"], r["product"], r["side"],
            num(mfe), f"{r['t_min'][0]}", mins(t1_at, stop_at),
            num(mfe / t2_dist) if t2_dist else "n/a",
            "Y" if r["verdicts"][1] == "HIT_BEFORE_STOP" else "-",
        ])
    return dec.table(
        ["id", "UTC", "P", "side", "MFE (R)", "T1 at (min)", "T1 to stop (min)",
         "MFE / T2 distance", "T2 first"],
        body,
    )


def breakeven_table(rows: list[dict]) -> str:
    """What the T1-first rows would have done with the stop at entry on the T1 touch."""
    body = []
    scratched = t2 = t3 = 0
    for r in rows:
        if r["verdicts"][0] != "HIT_BEFORE_STOP":
            continue
        raw = r["_row"]
        t1_at = raw["gen"] + timedelta(minutes=r["t_min"][0])
        win = slice_after(raw, t1_at, 1440)
        hit_be = None
        for b in win:
            if stop_touched(raw["side"], b, raw["entry"]):
                hit_be = b.at
                break
        t2_at = raw["gen"] + timedelta(minutes=r["t_min"][1]) if r["t_min"][1] else None
        scratch = hit_be is not None and (t2_at is None or hit_be < t2_at)
        scratched += scratch
        t2 += r["verdicts"][1] == "HIT_BEFORE_STOP"
        t3 += r["verdicts"][2] == "HIT_BEFORE_STOP"
        body.append([
            r["id"], r["product"], r["side"],
            r["verdicts"][1] == "HIT_BEFORE_STOP" and "Y" or "-",
            r["verdicts"][2] == "HIT_BEFORE_STOP" and "Y" or "-",
            mins(t1_at, hit_be) if hit_be else "never",
            mins(t1_at, t2_at) if t2_at else "-",
            "SCRATCH" if scratch else "runs",
        ])
    tail = (
        f"\n\nOf the {len(body)} T1-first rows, {scratched} would have been scratched at "
        f"breakeven before T2, and {t2} of them actually reached T2 and {t3} reached T3 "
        f"before their stop."
    )
    return dec.table(
        ["id", "P", "side", "T2 first", "T3 first", "back to entry after T1 (min)",
         "T1 to T2 (min)", "breakeven verdict"],
        body,
    ) + tail


def after_stop_table(rows: list[dict]) -> str:
    stopped = [r for r in rows if r["stop_min"] is not None]
    t1 = sum(1 for r in stopped if r["post_stop"].get(240, {}).get("t1"))
    mirror = sum(1 for r in stopped if r["post_stop"].get(240, {}).get("mirror"))
    body = [[
        "all stopped rows", len(stopped), pct(t1, len(stopped)), pct(mirror, len(stopped)),
    ]]
    for name in ("GC", "ES", "NQ"):
        members = [r for r in stopped if r["product"] == name]
        if not members:
            continue
        body.append([
            name, len(members),
            pct(sum(1 for r in members if r["post_stop"][240]["t1"]), len(members)),
            pct(sum(1 for r in members if r["post_stop"][240]["mirror"]), len(members)),
        ])
    return dec.table(
        ["cohort", "n", "T1 within 240 min of the stop", "adverse mirror within 240 min"],
        body,
    )


def ep_table(scores: dict, tape: dict) -> str:
    body, agg = [], defaultdict(lambda: [0, 0, []])
    for e in scores["emissions"]:
        gen = datetime.fromisoformat(e["generated_at"])
        if gen < DEPLOY:
            continue
        tp = tape.get(dec.sws.bar_key(e["instrument"]))
        if tp is None:
            continue
        em = gen.replace(second=0, microsecond=0)
        hours = get_product_for_symbol(e["instrument"]).market_hours
        sg, _ = dec.sigma60(tp, em)
        sign = 1.0 if e["side"] == "LONG" else -1.0
        cells = []
        for h in (60, 240):
            raw = dec.fwd_return(tp, gen, em, h, hours)
            v = None if raw is None else sign * raw
            cells.append(None if (v is None or not sg) else v / sg)
            for key in ("ALL", e["side"]):
                if v is not None and v != 0:
                    agg[(key, h)][1] += 1
                    agg[(key, h)][0] += 1 if v > 0 else 0
                if v is not None and sg:
                    agg[(key, h)][2].append(v / sg)
        body.append([
            e["id"], gen.strftime("%m-%d %H:%M"), e["product"], e["side"],
            e["signal_code"], num(cells[0]), num(cells[1]),
        ])
    summary = []
    for key in ("ALL", "LONG", "SHORT"):
        row = [key]
        for h in (60, 240):
            k, n, sig = agg[(key, h)]
            row.append(
                f"{pct(k, n)} right, mean {statistics.fmean(sig):+.2f} sig60" if sig else "n/a"
            )
        summary.append(row)
    return (
        dec.table(["id", "UTC", "P", "side", "code", "fwd60 sig", "fwd240 sig"], body)
        + "\n\n"
        + dec.table(["EP cohort", "60 min", "240 min"], summary)
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", default="docs/signal-review/2026-09-20/scores.json")
    ap.add_argument("--bars", required=True)
    args = ap.parse_args()
    rows, facts = build(args)

    print(f"population n = {len(rows)}", file=sys.stderr)
    split = defaultdict(int)
    for r in rows:
        split[r["product"]] += 1
    print(f"product split {dict(split)}", file=sys.stderr)
    print(f"ids {[r['id'] for r in rows]}", file=sys.stderr)

    census = defaultdict(int)
    for r in rows:
        census[r["verdicts"][0]] += 1
    print(f"T1 census {dict(census)}", file=sys.stderr)

    out = [{k: v for k, v in r.items() if k != "_row"} for r in rows]
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")

    print("### decision\n")
    print(forensic_table(rows))
    print("\n### geometry, path and outcome\n")
    print(geometry_table(rows))
    print("\n### mechanisms\n")
    print(mechanism_table(rows))
    print("\n### the five T1-then-stop rows\n")
    print(givers_table(rows))
    print("\n### breakeven counterfactual on the T1-first rows\n")
    print(breakeven_table(rows))
    print("\n### after the stop\n")
    print(after_stop_table(rows))
    print("\n### EP emissions\n")
    print(ep_table(facts["scores"], facts["tape"]))
    n_math = sum(1 for r in rows if r["verdicts"][1] == "HIT_BEFORE_STOP")
    n3 = sum(1 for r in rows if r["verdicts"][2] == "HIT_BEFORE_STOP")
    print(f"\nT2 first {n_math}/{len(rows)}, T3 first {n3}/{len(rows)}", file=sys.stderr)
    print(f"dropped {facts['dropped']}", file=sys.stderr)


if __name__ == "__main__":
    main()
