"""Write the past-week forensic report from the measured rows and the funnel SQL.

Loads ``pastweek_forensic.py`` for the per-signal tables, runs the emission-funnel
queries against Postgres, and writes the markdown report. Read-only on the
product source; the only file written is the report.

Run from the repo root:
    $env:PYTHONPATH="src"
    python tasks/signal-diagnosis-2026-09-20/pastweek_report.py --bars <cache.json>
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, "src")

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("pwf", HERE / "pastweek_forensic.py")
pwf = importlib.util.module_from_spec(_spec)
sys.modules["pwf"] = pwf
_spec.loader.exec_module(pwf)

dec = pwf.dec
table = dec.table
num = pwf.num
SINCE = "2026-09-14T16:35:00Z"
REPORT = HERE.parent.parent / "docs" / "signal-review" / "2026-09-20" / "past-week.md"

DEPLOY_ROWS = [
    ["7770a8fc", "D565/D566", "`BiasLedger.filing_side()` flips a PROMOTED BREAK_ACCEPT to "
     "the opposite case, so an episode files its evidence for the other side"],
    ["637f37e2, 45cd5cb8, c3e067f2, 9a3332ad", "-", "expiration-ledger settle: a stale ledger "
     "also withholds its largest block, SETTLED is re-decided at read time rather than from a "
     "poll ratio, a stampless front settles at the cash close, and a settle overrides a lower "
     "gamma reason. All four change what the options dimension sees"],
    ["add100a9 + a688dd2e", "-", "narrative shadow envelope recorded on the mech row; "
     "recording only, no emission arm reads it"],
]


def combined_table(rows: list[dict]) -> str:
    head = [
        "id", "UTC", "P", "sd", "tier", "L/S", "votes", "regime", "rules", "conv", "net",
        "close", "entry", "stop", "T1", "born", "stop/s60", "prior60", "run", "path (min)",
        "f60", "f240", "T1 post", "mirror post",
    ]
    body = []
    for r in rows:
        path = []
        if r["stop_min"] is not None:
            path.append(f"stop@{r['stop_min']}")
        for i, m in enumerate(r["t_min"]):
            if m is not None:
                path.append(f"T{i + 1}@{m}")
        post = r["post_stop"].get(240) or r["post_stop"].get("240") or {}
        body.append([
            r["id"], r["at"], r["product"], r["side"][0], r["tier"][:3],
            f"{num(r['la'], 1)}/{num(r['sa'], 1)}", r["votes"],
            (r["regime"] or "-").replace("CONTINUATION", "CONT").replace("REVERSAL", "REV"),
            (r["rules"] or "-").replace("~SUSPENDED", "s"), (r["conviction"] or "-")[:4],
            num(r["net"], 2), f"{r['close']:g}", f"{r['entry']:g}", f"{r['stop']:g}",
            f"{r['t1']:g}", "Y" if r["born"] else "-", num(r["stop_sig"]),
            num(r["prior60_sig"]), f"{r['run_pos']}/{r['run_len']}",
            ", ".join(sorted(path, key=lambda s: int(s.split("@")[1]))) or "-",
            num(r["fwd60_sig"]), num(r["fwd240_sig"]),
            "" if not post else ("Y" if post["t1"] else "-"),
            "" if not post else ("Y" if post["mirror"] else "-"),
        ])
    return table(head, body)


def ep_split(raw: str) -> tuple[str, str]:
    """Return the per-row EP table and its summary rows folded into one prose line."""
    rows_tbl, summary = raw.split("\n\n")
    parts = []
    for line in summary.splitlines()[2:]:
        cohort, h60, h240 = [c.strip() for c in line.strip("|").split("|")]
        parts.append(f"{cohort} {h60} at 60 minutes and {h240} at 240")
    return rows_tbl, "; ".join(parts).replace("sig60", "sigma60") + "."


def mech_table(rows: list[dict]) -> str:
    skip = ("panel <= 2 live dimensions", "<= 1 directional vote",
            "a dimension opposes the side")
    keep = {k: v for k, v in pwf.MECHS.items() if k not in skip}
    saved = dict(pwf.MECHS)
    pwf.MECHS.clear()
    pwf.MECHS.update(keep)
    out = pwf.mechanism_table(rows)
    pwf.MECHS.clear()
    pwf.MECHS.update(saved)
    return out


def breakeven_summary(rows: list[dict]) -> str:
    winners = [r for r in rows if r["verdicts"][0] == "HIT_BEFORE_STOP"]
    scratch, runs = [], []
    for r in winners:
        raw = r["_row"]
        t1_at = raw["gen"] + pwf.timedelta(minutes=r["t_min"][0])
        back = next(
            (b.at for b in pwf.slice_after(raw, t1_at, 1440)
             if pwf.stop_touched(raw["side"], b, raw["entry"])),
            None,
        )
        t2_at = raw["gen"] + pwf.timedelta(minutes=r["t_min"][1]) if r["t_min"][1] else None
        (scratch if back is not None and (t2_at is None or back < t2_at) else runs).append(r["id"])
    t2 = [r["id"] for r in winners if r["verdicts"][1] == "HIT_BEFORE_STOP"]
    t3 = [r["id"] for r in winners if r["verdicts"][2] == "HIT_BEFORE_STOP"]
    return table(
        ["outcome with the stop moved to entry at the T1 touch", f"n (of {len(winners)})", "ids"],
        [
            ["scratched at breakeven before T2", len(scratch), ", ".join(map(str, scratch))],
            ["still running to T2 or beyond", len(runs), ", ".join(map(str, runs))],
            [f"as shipped: reached T2 ({len(t3)} of them reached T3) before the stop",
             len(t2), ", ".join(map(str, t2))],
        ],
    )


def funnel_tables() -> tuple[str, str, str, dict]:
    att = pwf.query(
        "select date(created_at)::text d, split_part(instrument,':',1) p, outcome, "
        f"count(*) n from booksmart_data.signal_attempts where created_at >= '{SINCE}' "
        "group by 1,2,3"
    )
    grid: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    outc: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in att:
        grid[r["d"]][f"{r['p'][:2]}:{r['outcome']}"] += int(r["n"])
        outc[r["p"][:2]][r["outcome"]] += int(r["n"])
    days = [d for d in sorted(grid) if d <= "2026-09-18"]
    per_day = table(
        ["day (UTC)", "ES emitted", "ES no-signal", "NQ emitted", "NQ no-signal",
         "GC emitted", "GC gated", "GC no-signal"],
        [[d] + [grid[d][k] for k in (
            "ES:EMITTED", "ES:NO_SIGNAL", "NQ:EMITTED", "NQ:NO_SIGNAL",
            "GC:EMITTED", "GC:GATED", "GC:NO_SIGNAL")] for d in days],
    )

    gates = pwf.query(
        "select split_part(instrument,':',1) p, coalesce(failed_gate,'-') g, count(*) n "
        f"from booksmart_data.signal_attempts where created_at >= '{SINCE}' "
        "and outcome in ('NO_SIGNAL','GATED') group by 1,2"
    )
    gg: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in gates:
        gg[r["p"][:2]][r["g"]] += int(r["n"])
    dirs = pwf.query(
        "select split_part(instrument,':',1) p, count(*) n, "
        "count(*) filter (where bias in ('LONG','SHORT')) directional, "
        "round(avg(dimensions_aligned),2) avg_dims "
        f"from booksmart_data.staging_mech_directives where created_at >= '{SINCE}' group by 1"
    )
    pans = pwf.query(
        "select split_part(instrument,':',1) p, count(*) n, "
        "count(*) filter (where dominant_side in ('LONG','SHORT')) dominant, "
        "round(avg(dimensions_aligned),2) avg_dims "
        f"from booksmart_data.staging_fusion_panels where generated_at >= '{SINCE}' group by 1"
    )
    dmap = {r["p"][:2]: r for r in dirs}
    pmap = {r["p"][:2]: r for r in pans}
    synth = table(
        ["product", "panel names a side", "directive names a side", "MECH_WAIT",
         "MECH_POSITION_OPEN", "MECH_BIAS_INVALID", "SCORE_BELOW_FLOOR",
         "H4_RISK_UNDER_MIN_T1"],
        [[p, f"{pmap[p]['dominant']}/{pmap[p]['n']}",
          f"{dmap[p]['directional']}/{dmap[p]['n']}"]
         + [gg[p][k] or 0 for k in (
             "MECH_WAIT", "MECH_POSITION_OPEN", "MECH_BIAS_INVALID",
             "SCORE_BELOW_FLOOR", "H4_RISK_UNDER_MIN_T1")]
         for p in ("GC", "ES", "NQ")],
    )

    deg = pwf.query(
        "select split_part(instrument,':',1) p, specialist_key k, count(*) n, "
        "count(*) filter (where degraded) deg "
        f"from booksmart_data.staging_specialist_findings where generated_at >= '{SINCE}' "
        "group by 1,2"
    )
    dg: dict[str, dict[str, str]] = defaultdict(dict)
    totals: dict[str, int] = {}
    for r in deg:
        dg[r["k"]][r["p"][:2]] = r["deg"]
        totals[r["p"][:2]] = int(r["n"])
    reasons = pwf.query(
        "select specialist_key k, failure_class f, count(*) n "
        f"from booksmart_data.staging_specialist_findings where generated_at >= '{SINCE}' "
        "and degraded group by 1,2"
    )
    top: dict[str, tuple[int, str]] = {}
    for r in reasons:
        if int(r["n"]) > top.get(r["k"], (0, ""))[0]:
            top[r["k"]] = (int(r["n"]), r["f"])
    deg_tbl = table(
        [f"dimension (of {totals['GC']} GC, {totals['ES']} ES, {totals['NQ']} NQ findings)",
         "GC degraded", "ES degraded", "NQ degraded", "commonest reason"],
        [[k, dg[k]["GC"], dg[k]["ES"], dg[k]["NQ"], top[k][1]]
         for k in ("volume_profile", "svi", "options", "large_trades")],
    )

    rules = pwf.query(
        "select split_part(d.instrument,':',1) p, split_part(r,' ',1) rid, count(*) n "
        "from booksmart_data.staging_mech_directives d, "
        "lateral jsonb_array_elements_text(d.rules_fired::jsonb) r "
        f"where d.created_at >= '{SINCE}' group by 1,2"
    )
    rr: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in rules:
        rr[r["rid"]][r["p"][:2]] += int(r["n"])

    stale = pwf.query(
        "select split_part(instrument,':',1) p, "
        "count(*) filter (where specialist_key='svi' and failure_class='stale_clock') svi, "
        "count(*) filter (where specialist_key='options' "
        "and failure_class='hedging_data_stale') opts "
        f"from booksmart_data.staging_specialist_findings where generated_at >= '{SINCE}' "
        "and degraded group by 1"
    )
    cdliq = [int(dg[k][p]) for k in ("cumulative_delta", "liquidity")
             for p in ("GC", "ES", "NQ")]
    ctx = {
        "panel": {r["p"][:2]: r for r in pans},
        "dirs": {r["p"][:2]: r for r in dirs},
        "stale": {r["p"][:2]: r for r in stale},
        "rules": rr,
        "cycles": totals,
        "gates": gg,
        "outcomes": outc,
        "cdliq": (min(cdliq), max(cdliq)),
    }
    return per_day, synth, deg_tbl, ctx


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", default="docs/signal-review/2026-09-20/scores.json")
    ap.add_argument("--bars", required=True)
    args = ap.parse_args()
    rows, facts = pwf.build(args)
    per_day, synth, deg_tbl, ctx = funnel_tables()
    pan, dirs, stale, cyc = ctx["panel"], ctx["dirs"], ctx["stale"], ctx["cycles"]
    gg, outc, cdlo, cdhi = ctx["gates"], ctx["outcomes"], *ctx["cdliq"]
    conv = ", ".join(
        f"{dirs[p]['directional']} of {pan[p]['dominant']} on {p}" for p in ("ES", "NQ", "GC")
    )
    svi_stale = " and ".join(f"{stale[p]['svi']}/{cyc[p]}" for p in ("ES", "NQ"))
    waits = sum(int(gg[p]["MECH_WAIT"]) for p in ("ES", "NQ"))
    gated_en = sum(int(outc[p]["GATED"]) for p in ("ES", "NQ"))

    n = len(rows)
    split: dict[str, int] = defaultdict(int)
    for r in rows:
        split[r["product"]] += 1
    stopped = sum(1 for r in rows if r["verdicts"][0] == "STOP_FIRST")
    deploy_table = table(["commit", "decision", "what it changes"], DEPLOY_ROWS)
    forensic = combined_table(rows)
    mech = mech_table(rows)
    givers = pwf.givers_table(rows)
    breakeven = breakeven_summary(rows)
    ep, ep_line = ep_split(pwf.ep_table(facts["scores"], facts["tape"]))
    post = [r for r in rows if r["post_stop"].get(240)]
    post_t1 = sum(1 for r in post if r["post_stop"][240]["t1"])
    post_mir = sum(1 for r in post if r["post_stop"][240]["mirror"])
    r6 = ctx["rules"]["R6"]

    doc = f"""# Past-week signal forensic, the {n} constructed signals since the 09-14 deploy

Population: every constructed signal with `generated_at >= 2026-09-14T16:35:00Z`, the deploy
boundary. n = {n}: GC {split['GC']}, NQ {split['NQ']}, ES {split['ES']}, ids 549 to 590. {n - stopped} reached T1 before the stop and {stopped} were
stopped first. All {split['NQ'] + split['ES']} ES and NQ rows were emitted on the Monday evening, so this is not a weekly
sample of three products. Every figure is printed as a count over its n.

## What the deploy changed

The image was built 2026-09-14T16:34:44Z from `af81482a`, containers created 16:34:57Z. The
image before it was built 2026-09-13T19:19:38Z from `4063a247`, with a 40-minute intermediate
image at 15:54Z from `434905ec`. `4063a247..af81482a` is 154 commits; these touch emission.

{deploy_table}

`config/` and `skills/` ship without a rebuild and both are unchanged: `git log 4063a247..af81482a -- config skills` and `git log af81482a..HEAD -- config skills` each return 0.

## Per-signal forensic (n = {n})

{forensic}

Votes are svi, cumulative_delta, liquidity, options, large_trades, volume_profile: `L` long, `S` short,
`N` neutral, `d` degraded. `L/S` is the panel's long and short alignment score, `born` an emission-minute
close already outside the printed stop-to-T1 span, `s` a suspended rule. The four sigma60 columns use the
60-minute deviation of the prior 240 one-minute closes, signed so positive is the signal's own way. The
last two columns are blank unless the row stopped: within 240 minutes of a stop, price reached T1 on {post_t1}/{len(post)}
and the stop's mirror through the entry on {post_mir}/{len(post)}.

## Loss mechanisms

{mech}

The T1-then-stop column is a subset of the T1-first column. No mechanism separates the two outcomes:
the widest gap is WEAK conviction at 8/17 against 3/13, 11 rows in all, and born-decided is the only
one-sided one at 3/17 against 0/13, which is 3 rows. Two further candidates are flat: no row had two
or fewer live dimensions (0/{n}), and a dimension opposed the side on 5/17 against 8/13.

## The five T1-then-stop GC shorts

{givers}

All five are GC shorts, and they are exactly the T1-first rows that never reached T2. Maximum favourable
excursion runs 1.11R to 1.67R, or 0.55 to 0.83 of the distance to T2, so none approached T2 before
reversing; the T1 touch to the stop runs 13 to 133 minutes. The scorer's paths show 10 of the 13 T1-first
rows touching the stop eventually, but the other five (559, 568, 570, 589, 590) reached T2 first.

## The breakeven counterfactual on the 13 T1-first rows

{breakeven}

Moving the stop to entry at the T1 touch scratches 10 of the 13, including 7 of the 8 that reached T2 and 6 of the 7 that reached T3, so on this window the rule costs more than it saves.

## Emission funnel since the deploy

{per_day}

{synth}

{deg_tbl}

ES and NQ emitted on 09-14 only and then nothing for four days, and they are not refused at the emission
scorer: every ES and NQ refusal is `MECH_WAIT` and neither has a single `GATED` row, so the directive
never names a side and the emission arms are never reached. The directive is the choke point rather than
the score floor: of the panels that do name a side it converts {conv}. R6, chop or rotation inside value,
is the commonest rule on all three (GC {r6['GC']}, ES {r6['ES']}, NQ {r6['NQ']}). The inputs that most often go missing are svi on
ES and NQ (`stale_clock`, {svi_stale} against {stale['GC']['svi']}/{cyc['GC']} on GC) and options on NQ
(`hedging_data_stale`, {stale['NQ']['opts']}/{cyc['NQ']}); `cumulative_delta` and `liquidity` are degraded on {cdlo} to {cdhi} cycles
per product. GC's losses are a different shape: {gg['GC']['MECH_POSITION_OPEN']} `MECH_POSITION_OPEN` refusals and {outc['GC']['GATED']} `GATED`
rows. Directives are sampled at a lower cadence than attempts, so these tables are not one funnel.

## Episode emissions in the same window (n = 13)

{ep}

Signed against each emission's own side: {ep_line}

## What I could not measure

- **High-impact release membership.** Not measured in this leg, and the reason first written here
  was a false negative: the calendar is `src/booksmart/news/calendar.py` over
  `booksmart_data.news_items`, which a table-name regex of `calend|econ|event|release|macro` does
  not match. `past-week-diagnosis.md` carries the measurement.
- **ES and NQ past 09-18T13:29Z**, where the U6 contracts expired and the tape ends. No row here is
  truncated by it, since all 10 ES and NQ rows are dated 09-14.
- **Three 240-minute forward windows** print `n/a`: 550, 551, and 552. Row 561 is the same at 60.

## What this window shows and what it cannot

The {n} rows split {n - stopped} to {stopped} on T1 against the stop, which is where a 1R stop and a 1R first target put a
coin. No mechanism in the table separates the winners from the losers: every candidate the brief named
appears on both sides at similar counts, and signed forward returns at 60 and 240 minutes are scattered
either side of zero in both cohorts. The five named GC shorts did give back 1.1R to 1.7R and a breakeven
stop would have caught all five, but the same rule scratches 10 of the 13 winners.

What it cannot show is whether the deploy changed anything. n = {n} over four trading days, {split['GC']} of them one
product and {split['NQ'] + split['ES']} of them one evening; a {n - stopped}/{n} T1 count has a standard error near 0.09, so it is consistent
with anything from roughly 0.25 to 0.62, which spans both the null and any effect worth deploying for.
The funnel is the part that is not sample-limited: ES and NQ produced {waits} `MECH_WAIT` refusals and
{gated_en} `GATED` rows in four days, read at n = {waits} rather than at n = {n}.
"""
    with open(REPORT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(doc)
    print(f"wrote {REPORT} ({doc.count(chr(10)) + 1} lines)", file=sys.stderr)


if __name__ == "__main__":
    main()


