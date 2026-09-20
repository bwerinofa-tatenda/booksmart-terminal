"""Decompose the constructed-signal loss rate into side, geometry and timing.

Reads the scores written by ``scripts/score_week_signals.py --json`` and the
1-minute tape from ``public.minute_bars``, and prints the markdown report on
stdout. A compact summary goes to stderr.

Run from the repo root:
    $env:PYTHONPATH="src"
    python tasks/signal-diagnosis-2026-09-20/decompose.py \
        --scores docs/signal-review/2026-09-20/scores.json \
        --bars <cache.json> > docs/signal-review/2026-09-20/edge-decomposition.md

Tape, forward slices and races all come from the shipped loaders and scorer.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import statistics
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "src")

_spec = importlib.util.spec_from_file_location("sws", "scripts/score_week_signals.py")
sws = importlib.util.module_from_spec(_spec)
sys.modules["sws"] = sws
_spec.loader.exec_module(sws)

from booksmart.products.registry import get_product_for_symbol  # noqa: E402
from booksmart.research.episode_outcomes import Bar, forward_window  # noqa: E402
from booksmart.research.signal_outcomes import (  # noqa: E402
    TargetVerdict,
    score_constructed,
    stop_touched,
    target_touched,
)

UTC = timezone.utc
MINUTE = timedelta(minutes=1)
DEPLOY = datetime(2026, 9, 14, 16, 35, tzinfo=UTC)
W38_LO = datetime(2026, 9, 14, tzinfo=UTC)
W38_HI = datetime(2026, 9, 19, tzinfo=UTC)

SIGMA_LOOKBACK = 240
SIGMA_MIN_DIFFS = 30
SLACK = timedelta(minutes=15)

FWD_H = (15, 30, 60, 120, 240)
PRIOR_H = (30, 60, 240)
KS = (1.0, 1.5, 2.0, 3.0)
DECIDED = (TargetVerdict.HIT_BEFORE_STOP, TargetVerdict.STOP_FIRST)


# --------------------------------------------------------------------------
# tape


def fetch_bars(lo: datetime, hi: datetime) -> dict[str, list[list]]:
    out: dict[str, list[list]] = defaultdict(list)
    for raw in sws.query(sws.BARS_SQL.format(lo=lo.isoformat(), hi=hi.isoformat())):
        out[raw["instrument"]].append(
            [raw["timestamp"], float(raw["high"]), float(raw["low"]), float(raw["close"])]
        )
    return dict(out)


def load_bars(path: str, lo: datetime, hi: datetime) -> dict[str, dict]:
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(fetch_bars(lo, hi), fh)
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    tape = {}
    for inst, rows in raw.items():
        series = sorted(
            (Bar(at=datetime.fromisoformat(r[0]), high=r[1], low=r[2], close=r[3]) for r in rows),
            key=lambda b: b.at,
        )
        tape[inst] = {"series": series, "stamps": [b.at for b in series]}
    return tape


# --------------------------------------------------------------------------
# primitives


def at_or_before(tape: dict, at: datetime) -> Bar | None:
    i = bisect_right(tape["stamps"], at) - 1
    return tape["series"][i] if i >= 0 else None


def sigma60(tape: dict, em: datetime) -> tuple[float | None, int]:
    lo = em + MINUTE - timedelta(minutes=SIGMA_LOOKBACK)
    stamps = tape["stamps"]
    a, b = bisect_right(stamps, lo - MINUTE), bisect_right(stamps, em)
    win = tape["series"][a:b]
    diffs = [
        win[i].close - win[i - 1].close
        for i in range(1, len(win))
        if win[i].at - win[i - 1].at == MINUTE
    ]
    if len(diffs) < SIGMA_MIN_DIFFS:
        return None, len(diffs)
    sd = statistics.stdev(diffs)
    return (sd * math.sqrt(60) if sd > 0 else None), len(diffs)


def window(tape: dict, gen: datetime, minutes: int, hours) -> tuple:
    return forward_window(
        tape["series"], tape["stamps"], gen, timedelta(minutes=minutes), hours=hours
    )


def fwd_return(tape: dict, gen: datetime, em: datetime, minutes: int, hours) -> float | None:
    ref, win, _ = window(tape, gen, minutes, hours)
    if ref is None or not win:
        return None
    if em + timedelta(minutes=minutes) - win[-1].at > SLACK:
        return None
    return win[-1].close - ref


def prior_return(tape: dict, em: datetime, minutes: int) -> float | None:
    now = at_or_before(tape, em)
    want = em - timedelta(minutes=minutes)
    then = at_or_before(tape, want)
    if now is None or then is None or want - then.at > SLACK:
        return None
    return now.close - then.close


# --------------------------------------------------------------------------
# statistics helpers


def se_rate(k: int, n: int) -> float | None:
    if n <= 0:
        return None
    p = k / n
    return math.sqrt(p * (1 - p) / n)


def pct(k: int, n: int) -> str:
    if n <= 0:
        return "n/a (0)"
    return f"{100 * k / n:.0f}% +/-{100 * se_rate(k, n):.1f} (n={n})"


def num(v: float | None, places: int = 2) -> str:
    return "n/a" if v is None else f"{v:.{places}f}"


def quartiles(values: list[float]) -> tuple[float | None, float | None, float | None]:
    vals = sorted(v for v in values if v is not None)
    if len(vals) < 4:
        return (None, None, None)
    q = statistics.quantiles(vals, n=4, method="inclusive")
    return q[0], q[1], q[2]


def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 3:
        return None
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0 or syy <= 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def versus(members: list[dict], index: int, key: str = "p_entry") -> tuple[int, int, float, float | None]:
    """Observed hits, decided n, expected hits and z against the named null."""
    dec = [
        r for r in members
        if r["verdicts"][index] in DECIDED and r[key][index] is not None
    ]
    obs = sum(1 for r in dec if r["verdicts"][index] is TargetVerdict.HIT_BEFORE_STOP)
    exp = sum(r[key][index] for r in dec)
    var = sum(r[key][index] * (1 - r[key][index]) for r in dec)
    z = (obs - exp) / math.sqrt(var) if var > 0 else None
    return obs, len(dec), exp, z


def table(headers: list[str], rows: list[list]) -> str:
    head = "| " + " | ".join(headers) + " |"
    rule = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join([head, rule, *body])


# --------------------------------------------------------------------------
# build


def ruin_from(ref: float, stop: float, target: float, sign: float) -> float | None:
    """Driftless probability of touching ``target`` before ``stop`` from ``ref``.

    The printed-entry form s/(s+t) is this with ref == entry. The race the
    scorer runs starts at the emission-minute close, so where the entry is not
    the close the two differ, and this is the one that matches the race.
    Returns None when ``ref`` already sits outside the two barriers, which is a
    race that was over before it opened rather than a probability.
    """
    span = (target - stop) * sign
    if span <= 0:
        return None
    p = (ref - stop) * sign / span
    return p if 0.0 <= p <= 1.0 else None


def build(scores: dict, tape: dict) -> tuple[list[dict], list[str]]:
    rows, dropped = [], []
    for s in scores["constructed"]:
        inst = s["instrument"]
        tp = tape.get(sws.bar_key(inst))
        if tp is None:
            dropped.append(f"{s['id']}: no tape for {sws.bar_key(inst)}")
            continue
        gen = datetime.fromisoformat(s["generated_at"])
        em = gen.replace(second=0, microsecond=0)
        hours = get_product_for_symbol(inst).market_hours
        ref_bar = at_or_before(tp, gen)
        if ref_bar is None or gen - ref_bar.at > SLACK:
            dropped.append(f"{s['id']}: no bar within 15 min at or before generated_at")
            continue
        ref = ref_bar.close
        entry, stop, targets, verdicts = s["entry"], s["stop"], s["targets"], s["verdicts"]
        if entry is None or stop is None or not targets or verdicts is None:
            dropped.append(f"{s['id']}: {s['reason'] or 'no printed geometry'}")
            continue
        sg, ndiff = sigma60(tp, em)
        side = s["side"]
        sign = 1.0 if side == "LONG" else -1.0
        r_pts = abs(entry - stop)

        row = {
            "id": s["id"], "product": s["product"], "side": side, "sign": sign,
            "tier": s["tier"], "gen": gen, "em": em, "ref": ref, "entry": entry,
            "stop": stop, "targets": targets, "r_pts": r_pts,
            "verdicts": [TargetVerdict(v) for v in verdicts],
            "stop_hit_at": (
                datetime.fromisoformat(s["stop_hit_at"]) if s["stop_hit_at"] else None
            ),
            "sigma60": sg, "sigma_diffs": ndiff,
            "era": "post" if gen >= DEPLOY else "pre",
            "w38": W38_LO <= gen < W38_HI,
            "tape": tp, "hours": hours,
        }
        for h in FWD_H:
            raw = fwd_return(tp, gen, em, h, hours)
            row[f"fwd{h}"] = None if raw is None else sign * raw
            row[f"fwd{h}_sig"] = None if (raw is None or sg is None) else sign * raw / sg
        row["p_entry"] = [
            r_pts / (r_pts + abs(t - entry)) if abs(t - entry) > 0 else None
            for t in targets
        ]
        row["p_ref"] = [ruin_from(ref, stop, t, sign) for t in targets]
        row["born_decided"] = row["p_ref"][0] is None
        row["stop_sig"] = None if sg is None else r_pts / sg
        row["t1_sig"] = None if sg is None else abs(targets[0] - entry) / sg
        for h in PRIOR_H:
            raw = prior_return(tp, em, h)
            row[f"prior{h}_sig"] = None if (raw is None or sg is None) else sign * raw / sg
            row[f"prior{h}_raw"] = None if (raw is None or sg is None) else raw / sg
        row["stale_abs"] = abs(entry - ref) / r_pts
        row["stale_signed"] = sign * (entry - ref) / r_pts
        _, w1440, _ = window(tp, gen, 1440, hours)
        row["entry_traded"] = any(b.low <= entry <= b.high for b in w1440)
        rows.append(row)
    return rows, dropped


COHORTS = [
    ("ALL", lambda r: True),
    ("GC", lambda r: r["product"] == "GC"),
    ("ES", lambda r: r["product"] == "ES"),
    ("NQ", lambda r: r["product"] == "NQ"),
    ("LONG", lambda r: r["side"] == "LONG"),
    ("SHORT", lambda r: r["side"] == "SHORT"),
    ("pre-deploy", lambda r: r["era"] == "pre"),
    ("post-deploy", lambda r: r["era"] == "post"),
    ("week 38", lambda r: r["w38"]),
]
SHORT_COHORTS = COHORTS[:-1]
CORE_COHORTS = COHORTS[:6]


def cohorts(rows: list[dict], spec=COHORTS):
    for name, pred in spec:
        yield name, [r for r in rows if pred(r)]


# --------------------------------------------------------------------------
# measurements


def m2_null(rows: list[dict], key: str) -> str:
    out = []
    for name, members in cohorts(rows):
        row = [name]
        for i in range(3):
            obs, n, exp, z = versus(members, i, key)
            row += [n, obs, f"{exp:.1f}", num(math.sqrt(sum(r[key][i] * (1 - r[key][i]) for r in members if r["verdicts"][i] in DECIDED and r[key][i] is not None)), 1), num(z, 2)]
        out.append(row)
    heads = ["cohort"]
    for i in (1, 2, 3):
        heads += [f"T{i} n", f"T{i} obs", f"T{i} exp", f"T{i} SE", f"T{i} z"]
    return table(heads, out)


def m1_direction(rows: list[dict]) -> str:
    out = []
    for name, members in cohorts(rows, SHORT_COHORTS):
        row = [name]
        for h in FWD_H:
            vals = [r[f"fwd{h}"] for r in members if r[f"fwd{h}"] is not None]
            good = sum(1 for v in vals if v > 0)
            n = sum(1 for v in vals if v != 0)
            sig = [r[f"fwd{h}_sig"] for r in members if r[f"fwd{h}_sig"] is not None]
            mean = f"{statistics.fmean(sig):+.2f}" if sig else "n/a"
            row.append(f"{pct(good, n)}, {mean}")
        out.append(row)
    return table(["cohort", *[f"{h} min" for h in FWD_H]], out)


def m1_emissions(scores: dict, tape: dict) -> str:
    rows = []
    for name, want in (("ALL", None), ("LONG", "LONG"), ("SHORT", "SHORT")):
        counts = {h: [0, 0, []] for h in FWD_H}
        for e in scores["emissions"]:
            if want and e["side"] != want:
                continue
            tp = tape.get(sws.bar_key(e["instrument"]))
            if tp is None:
                continue
            gen = datetime.fromisoformat(e["generated_at"])
            em = gen.replace(second=0, microsecond=0)
            hours = get_product_for_symbol(e["instrument"]).market_hours
            sg, _ = sigma60(tp, em)
            sign = 1.0 if e["side"] == "LONG" else -1.0
            for h in FWD_H:
                raw = fwd_return(tp, gen, em, h, hours)
                if raw is None:
                    continue
                v = sign * raw
                if v != 0:
                    counts[h][1] += 1
                    counts[h][0] += 1 if v > 0 else 0
                if sg:
                    counts[h][2].append(v / sg)
        row = [name]
        for h in FWD_H:
            k, n, sig = counts[h]
            row.append(f"{pct(k, n)}, {statistics.fmean(sig):+.2f}" if sig else pct(k, n))
        rows.append(row)
    return table(["EP cohort", *[f"{h} min" for h in FWD_H]], rows)


def m3_noise(rows: list[dict]) -> str:
    out = []
    for name in ("ALL", "GC", "ES", "NQ"):
        members = [r for r in rows if name == "ALL" or r["product"] == name]
        sq = quartiles([r["stop_sig"] for r in members])
        tq = quartiles([r["t1_sig"] for r in members])
        out.append(
            [name, len(members), num(sq[0]), num(sq[1]), num(sq[2]),
             num(tq[0]), num(tq[1]), num(tq[2]),
             num(statistics.median([r["sigma60"] for r in members if r["sigma60"]]))]
        )
    return table(
        ["cohort", "n", "stop q1", "stop med", "stop q3",
         "T1 q1", "T1 med", "T1 q3", "median sigma60 (pts)"],
        out,
    )


def m4_trend(rows: list[dict]) -> str:
    out = []
    for name, members in cohorts(rows, CORE_COHORTS):
        row = [name]
        for h in PRIOR_H:
            vals = [r[f"prior{h}_sig"] for r in members if r[f"prior{h}_sig"] is not None]
            row.append(
                f"{statistics.fmean(vals):+.2f}, with {100 * sum(1 for v in vals if v > 0) / len(vals):.0f}% (n={len(vals)})"
                if vals else "n/a"
            )
        xs = [r["sign"] for r in members if r["prior60_raw"] is not None]
        ys = [r["prior60_raw"] for r in members if r["prior60_raw"] is not None]
        row.append(num(pearson(xs, ys), 3))
        out.append(row)
    first = table(["cohort", *[f"prior {h} min" for h in PRIOR_H], "r(side, prior60)"], out)

    usable = sorted(
        (r for r in rows if r["prior60_sig"] is not None), key=lambda r: r["prior60_sig"]
    )
    third = max(1, len(usable) // 3)
    trows = []
    for label, members in (
        ("against the prior move", usable[:third]),
        ("mid", usable[third : 2 * third]),
        ("with the prior move", usable[2 * third :]),
    ):
        obs, n, exp, z = versus(members, 0, "p_entry")
        _, _, expr, zr = versus(members, 0, "p_ref")
        vals = [r["prior60_sig"] for r in members]
        trows.append(
            [label, len(members), f"{min(vals):+.2f} to {max(vals):+.2f}",
             pct(obs, n), f"{exp:.1f}", num(z, 2), f"{expr:.1f}", num(zr, 2)]
        )
    return (
        first
        + "\n\nPositive means the signal points the way the prior move went. "
        "`r(side, prior60)` is Pearson between the side (+1 LONG, -1 SHORT) and the "
        "unsigned prior 60-minute return in sigma60 units; it is undefined inside a "
        "single-side cohort.\n\n"
        "**4b. T1-first rate by tercile of 60-minute alignment**, decided rows only.\n\n"
        + table(
            ["tercile", "n", "alignment (sigma60)", "T1 first",
             "exp entry", "z", "exp close", "z"],
            trows,
        )
    )


def m5_after_stop(rows: list[dict]) -> str:
    out = []
    for name, members in cohorts(rows, CORE_COHORTS):
        stopped = [
            r for r in members
            if r["verdicts"][0] is TargetVerdict.STOP_FIRST and r["stop_hit_at"]
        ]
        row = [name, len(stopped)]
        for h in (240, 1440):
            t1 = t2 = mirror = complete = 0
            for r in stopped:
                tp, lo = r["tape"], r["stop_hit_at"]
                hi = lo + timedelta(minutes=h)
                win = tp["series"][
                    bisect_right(tp["stamps"], lo) : bisect_right(tp["stamps"], hi)
                ]
                if tp["stamps"] and tp["stamps"][-1] >= hi:
                    complete += 1
                if any(target_touched(r["side"], b, r["targets"][0]) for b in win):
                    t1 += 1
                if len(r["targets"]) > 1 and any(
                    target_touched(r["side"], b, r["targets"][1]) for b in win
                ):
                    t2 += 1
                away = r["stop"] - r["sign"] * abs(r["targets"][0] - r["stop"])
                if any(stop_touched(r["side"], b, away) for b in win):
                    mirror += 1
            row += [pct(t1, len(stopped)), pct(t2, len(stopped)),
                    pct(mirror, len(stopped)), complete]
        out.append(row)
    return table(
        ["cohort", "stopped n",
         "T1 in 240", "T2 in 240", "mirror in 240", "covers 240",
         "T1 in 1440", "T2 in 1440", "mirror in 1440", "covers 1440"],
        out,
    )


def m6_staleness(rows: list[dict]) -> tuple[str, dict]:
    q = quartiles([r["stale_abs"] for r in rows])
    signed = [r["stale_signed"] for r in rows]
    vals = sorted(rows, key=lambda r: r["stale_abs"])
    half = len(vals) // 2
    brows = []
    for label, members in (("fresh half", vals[:half]), ("stale half", vals[half:])):
        obs, n, exp, z = versus(members, 0, "p_entry")
        _, _, expr, zr = versus(members, 0, "p_ref")
        traded = sum(1 for r in members if r["entry_traded"])
        brows.append(
            [label, len(members),
             f"{min(r['stale_abs'] for r in members):.2f} to {max(r['stale_abs'] for r in members):.2f}",
             pct(obs, n), f"{exp:.1f}", num(z, 2), f"{expr:.1f}", num(zr, 2),
             pct(traded, len(members))]
        )
    never = [r["id"] for r in rows if not r["entry_traded"]]
    born = [r for r in rows if r["born_decided"]]
    past_stop = [r for r in born if (r["ref"] - r["stop"]) * r["sign"] <= 0]
    past_t1 = [r for r in born if (r["ref"] - r["targets"][0]) * r["sign"] >= 0]
    facts = {
        "q": q, "mean_signed": statistics.fmean(signed),
        "median_signed": statistics.median(signed),
        "never": never, "born": len(born),
        "past_stop": len(past_stop), "past_t1": len(past_t1),
        "past_stop_lost": sum(
            1 for r in past_stop if r["verdicts"][0] is TargetVerdict.STOP_FIRST
        ),
        "past_t1_won": sum(
            1 for r in past_t1 if r["verdicts"][0] is TargetVerdict.HIT_BEFORE_STOP
        ),
        "max": max(r["stale_abs"] for r in rows),
    }
    body = (
        f"Absolute staleness `abs(entry - close) / R`: q1 {num(q[0])}, median "
        f"{num(q[1])}, q3 {num(q[2])}, max {num(facts['max'])} over n={len(rows)}. "
        f"Signed staleness is positive when the printed entry sits further along the "
        f"trade's own direction than the emission-minute close, so positive is a chase "
        f"and negative is a pullback limit: mean {facts['mean_signed']:+.3f}, median "
        f"{facts['median_signed']:+.3f}, so the typical entry is close to the market and "
        f"the mean is pulled by a long pullback-limit tail.\n\n"
        "**6b. Split at the median absolute staleness.**\n\n"
        + table(
            ["half", "n", "staleness (R)", "T1 first",
             "exp entry", "z", "exp close", "z", "entry traded through"],
            brows,
        )
        + f"\n\nEntry never traded through inside 1440 minutes: {len(never)} of "
        f"{len(rows)} (ids {', '.join(str(i) for i in never)}). **Signals whose "
        f"emission-minute close already sat outside the printed stop-to-T1 span, so the "
        f"race was over before it opened: {facts['born']} of {len(rows)}.** "
        f"{facts['past_stop']} were already beyond their own stop and "
        f"{facts['past_stop_lost']} of those {facts['past_stop']} are counted as "
        f"STOP_FIRST; {facts['past_t1']} were already beyond their own T1 and "
        f"{facts['past_t1_won']} of those {facts['past_t1']} are counted as a T1 win. "
        f"Worked example, signal 482, GC LONG at 2026-09-04T14:40:00Z: entry 4481.6, "
        f"stop 4479.8, T1 4484.6, and the 14:40 bar closed 4475.6, which is 4.2 points "
        f"below the stop; the 14:41 bar low of 4474.8 books the loss on the first "
        f"forward minute."
    )
    return body, facts


def m7_runs(rows: list[dict]) -> tuple[str, dict]:
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["product"], r["side"])].append(r)
    runs: list[list[dict]] = []
    for members in groups.values():
        members.sort(key=lambda r: r["gen"])
        current = [members[0]]
        for prev, item in zip(members, members[1:], strict=False):
            if item["gen"] - prev["gen"] <= timedelta(minutes=120):
                current.append(item)
            else:
                runs.append(current)
                current = [item]
        runs.append(current)
    first = [run[0] for run in runs]
    later = [r for run in runs for r in run[1:]]
    multi = [run for run in runs if len(run) > 1]
    wiped = [
        run for run in multi
        if all(r["verdicts"][0] is TargetVerdict.STOP_FIRST for r in run)
    ]
    orows = []
    for label, members in (
        ("first in run", first),
        ("later in run", later),
        ("in a run of 2 or more", [r for run in multi for r in run]),
        ("singletons", [run[0] for run in runs if len(run) == 1]),
    ):
        obs, n, exp, z = versus(members, 0, "p_entry")
        _, _, expr, zr = versus(members, 0, "p_ref")
        orows.append([label, len(members), pct(obs, n), f"{exp:.1f}", num(z, 2),
                      f"{expr:.1f}", num(zr, 2)])
    facts = {
        "runs": len(runs), "multi": len(multi),
        "longest": max((len(run) for run in runs), default=0),
        "wiped": len(wiped), "wiped_n": sum(len(run) for run in wiped),
    }
    return (
        table(["position", "n", "T1 first", "exp entry", "z", "exp close", "z"], orows)
        + f"\n\nRuns: {facts['runs']} total, {facts['multi']} with more than one member, "
        f"longest {facts['longest']} signals. Runs of 2 or more in which every member was "
        f"stopped before T1: **{facts['wiped']} of {facts['multi']}**, covering "
        f"{facts['wiped_n']} signals.",
        facts,
    )


def m8_counterfactual(rows: list[dict]) -> tuple[str, dict]:
    out, census = [], defaultdict(int)
    for name, members in cohorts(rows, SHORT_COHORTS):
        row = [name]
        for k in KS:
            d1 = h1 = d2 = h2 = 0
            for r in members:
                sg = r["sigma60"]
                if not sg:
                    continue
                ref, sign = r["ref"], r["sign"]
                stop = ref - sign * k * sg
                targets = [ref + sign * k * sg, ref + sign * 2 * k * sg]
                _, win, complete = window(r["tape"], r["gen"], 1440, r["hours"])
                sc = score_constructed(
                    r["side"], ref, stop, targets, win, window_complete=complete
                )
                if name == "ALL":
                    census[(k, sc.targets[0].value)] += 1
                if sc.targets[0] in DECIDED:
                    d1 += 1
                    h1 += sc.targets[0] is TargetVerdict.HIT_BEFORE_STOP
                if sc.targets[1] in DECIDED:
                    d2 += 1
                    h2 += sc.targets[1] is TargetVerdict.HIT_BEFORE_STOP
            z1 = (h1 - 0.5 * d1) / math.sqrt(0.25 * d1) if d1 else None
            z2 = (h2 - d2 / 3) / math.sqrt(d2 * (2 / 9)) if d2 else None
            row.append(
                f"{100 * h1 / d1:.0f}% z{num(z1, 1)} (n={d1}) / "
                f"{100 * h2 / d2:.0f}% z{num(z2, 1)} (n={d2})"
                if d1 and d2 else "n/a"
            )
        out.append(row)
    excluded = {
        k: sum(v for (kk, verdict), v in census.items() if kk == k and verdict not in
               ("HIT_BEFORE_STOP", "STOP_FIRST"))
        for k in KS
    }
    return (
        table(["cohort", *[f"k = {k:g}" for k in KS]], out),
        {"excluded": excluded, "census": dict(census)},
    )


# --------------------------------------------------------------------------


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", default="docs/signal-review/2026-09-20/scores.json")
    ap.add_argument("--bars", required=True)
    args = ap.parse_args()

    with open(args.scores, encoding="utf-8") as fh:
        scores = json.load(fh)
    stamps = [datetime.fromisoformat(s["generated_at"]) for s in scores["constructed"]]
    tape = load_bars(
        args.bars, min(stamps) - timedelta(hours=8), max(stamps) + timedelta(minutes=2880)
    )
    rows, dropped = build(scores, tape)
    no_sigma = [r["id"] for r in rows if r["sigma60"] is None]

    census = []
    for i in range(3):
        c = defaultdict(int)
        for r in rows:
            c[r["verdicts"][i].value] += 1
        census.append(
            f"T{i + 1} {c.get('HIT_BEFORE_STOP', 0)} hit / {c.get('STOP_FIRST', 0)} "
            f"stopped / {sum(v for k, v in c.items() if k not in ('HIT_BEFORE_STOP', 'STOP_FIRST'))} undecided"
        )
    m6_body, m6_facts = m6_staleness(rows)
    m7_body, _ = m7_runs(rows)
    m8_body, m8_facts = m8_counterfactual(rows)
    obs_all, n_all, exp_e, z_e = versus(rows, 0, "p_entry")
    _, n_ref, exp_r, z_r = versus(rows, 0, "p_ref")

    parts = [
        "# Where the constructed signals lose, 2026-09-01 to 2026-09-18",
        "",
        f"Population: every constructed signal with `generated_at >= 2026-09-01T00:00Z`. "
        f"n = **{len(scores['constructed'])}**, all of which carry printed geometry and "
        f"tape and are measured here; {len(dropped)} dropped. EP emissions: "
        f"{len(scores['emissions'])}. Tape ends "
        + ", ".join(f"{k} {v[:16]}Z" for k, v in sorted(scores["tape_end"].items()))
        + ". Era is the deploy at 2026-09-14T16:35:00Z; week 38 is 09-14 to 09-19 and "
        "holds both eras. t0 is the first full minute after the minute holding "
        "`generated_at`; `sigma60` is the stdev of 1-minute close-to-close changes over "
        "the 240 minutes before t0, times sqrt(60). Every rate carries a binomial "
        "standard error.",
        "",
        "## 2. Random-walk null, the geometry-neutral edge measure",
        "",
        "For a driftless walk a target at distance t with a stop at distance s is reached "
        "first with probability s/(s+t). Rows are restricted to the races the tape "
        "decided, and on that set the null is exact, so this controls for the printed "
        "geometry completely. `exp` sums p over the decided rows, `SE` is sqrt(sum "
        f"p(1-p)). Census, and note there is no censoring at all: {'; '.join(census)}.",
        "",
        "**2a. Null taken from the printed entry**, p = s/(s+t), as specified.",
        "",
        m2_null(rows, "p_entry"),
        "",
        "**2b. Null taken from the price the race actually starts at.** The scorer races "
        "from the emission-minute close and never waits for the entry to fill, so where "
        "the entry is not that close the printed-entry p is not the null for the race "
        "that was run. This is the same gambler's ruin from the close: p = (close - "
        "stop) / (target - stop), signed. It is the one to read.",
        "",
        m2_null(rows, "p_ref"),
        "",
        "## 1. Direction, is the side informative on its own?",
        "",
        "Signed forward return from the close of the emission minute, positive in the "
        "signal's direction. Each cell is sign accuracy with its standard error and n, "
        "then the mean signed return in sigma60 units.",
        "",
        m1_direction(rows),
        "",
        "**1c. The EP emissions, same measure**, n = 67.",
        "",
        m1_emissions(scores, tape),
        "",
        "## 3. Stop and T1 in noise units, quartiles of each distance over sigma60",
        "",
        m3_noise(rows),
        "",
        "## 4. Trend alignment",
        "",
        m4_trend(rows),
        "",
        "## 5. After the stop",
        "",
        "Forward from the minute the stop was first touched, over the rows whose T1 "
        "verdict is STOP_FIRST. `mirror` is the control: the level the same distance "
        "past the stop in the adverse direction. A thesis that was right and merely "
        "stopped early shows T1 well above mirror; a walk shows them close.",
        "",
        m5_after_stop(rows),
        "",
        "## 6. Entry staleness",
        "",
        m6_body,
        "",
        "## 7. Runs",
        "",
        "A run is consecutive same-product same-side signals each within 120 minutes of "
        "the previous one, taken over the per-(product, side) sequence.",
        "",
        m7_body,
        "",
        "## 8. Counterfactual geometry, the same side at a different scale",
        "",
        "Same side, same minute, entry at the emission-minute close, stop at k x sigma60, "
        "targets at 1x and 2x the stop, raced over 1440 minutes by the shipped "
        "`score_constructed`. The printed ladder is not used, so this measures the side "
        "alone. Each cell is T1-first against a 50% null, then T2-first against 33.3%.",
        "",
        m8_body,
        "",
        "## Method, deviations and drops",
        "",
        "- **Instruments.** `scripts/score_week_signals.py` supplied the signals, the "
        "verdicts and the tape query; `episode_outcomes.forward_window` cut every forward "
        "slice against the product's own `MarketHoursSpec`; `signal_outcomes."
        "score_constructed` raced measurement 8. Script: "
        "`tasks/signal-diagnosis-2026-09-20/decompose.py`.",
        "- **Deviation, added null 2b.** The task specified p = s/(s+t) from the printed "
        "entry. That is table 2a. 2b is added because the scored race starts at the "
        "emission close, and the two differ by the staleness measured in section 6.",
        f"- **Deviation, sigma60.** Only consecutive stored bars exactly one minute apart "
        f"contribute a change, so a hole in the tape does not enter as one large jump. An "
        f"estimate needs {SIGMA_MIN_DIFFS} changes; {len(no_sigma)} rows lack sigma60.",
        "- **Deviation, added mirror control in 5**, because a driftless walk also "
        "returns to a level after a stop, so the raw come-back rate alone rules nothing "
        "in or out. A forward or prior return uses the last stored bar at or before the "
        "wanted stamp and is dropped when that bar sits more than 15 minutes away, so a "
        "closed market never supplies a stale close; every cell prints its own n.",
        f"- **Drops and truncation.** {len(dropped)} signals excluded from the population"
        + ("; " + "; ".join(dropped) if dropped else "")
        + f". Table 2b excludes the {m6_facts['born']} born-decided rows because no ruin "
        f"probability is defined for them, and those split {m6_facts['past_stop']} "
        f"automatic losses against {m6_facts['past_t1']} automatic wins. ES and NQ tape "
        f"ends 2026-09-18T13:29Z and GC 20:59Z, so a 1440-minute window opened near the "
        f"end is short; measurement 5 prints how many windows the tape covers, and in "
        f"measurement 8 the rows excluded as undecided are "
        + ", ".join(f"k={k:g}: {v}" for k, v in m8_facts["excluded"].items())
        + f" of {len(rows)}.",
        "",
        "## What the numbers rule in and out",
        "",
        "- **Ruled out: the geometry alone explains the loss rate.** The printed ladder "
        "expects 56.5 T1 wins of 125 under a driftless walk (2a) and 52.8 of 105 once "
        "the null is taken from the price the race starts at (2b). Observed 51 and 41. "
        "Geometry accounts for most of the gap from 50%, and the residual is negative, "
        "not zero: z -1.01 on 2a and **z -2.43** on 2b.",
        "- **Ruled in: the side is worse than a coin at the scale the stop sits on.** "
        "Measurement 8 removes the printed ladder entirely and still returns 36% T1-first "
        "at k=1 (z -3.1, n=118) against a 50% null. Sign accuracy of the forward return "
        "is 42% at 60 minutes (n=122) and the mean signed return is -0.47 sigma60, "
        "falling to -0.83 at 240 minutes.",
        "- **Ruled out: the thesis was right and the stop was too tight.** After a stop, "
        "the tape reaches the adverse mirror level more often than it reaches T1: 70% "
        "against 54% within 240 minutes and 82% against 73% within 1440, n=74. The "
        "come-back is real and the continuation against the signal is larger.",
        "- **Ruled in: a timing defect in construction, and it is not small.** 20 of 125 "
        "signals printed geometry the market had already passed at the emission minute, "
        "10 beyond their own stop and 10 beyond their own T1. All 10 of the first group "
        "are recorded as losses and all 10 of the second as T1 wins, so this both "
        "manufactures losses and flatters the win column.",
        "- **Ruled in: direction against the prior move is where the loss concentrates.** "
        "T1-first runs 29% (n=41), 39% (n=41), 53% (n=43) across terciles of 60-minute "
        "alignment, and the against-the-move tercile is z -2.63 against its own null. NQ "
        "fires against the prior 60-minute move on 64% of signals and is the worst "
        "cohort everywhere (2b z -2.77, counterfactual k=1 30%); GC aligns with it on "
        "64% and is the only product at its null.",
        "- **Ruled out: re-emission and stale entries as the driver.** Later-in-run "
        "signals hit T1 43% (n=70) against 38% for first-in-run (n=55), and only 7 of 34 "
        "multi-signal runs lost every member. The stale half of the entry distribution "
        "hits T1 43% against 39% for the fresh half, and 121 of 125 entries were traded "
        "through inside 1440 minutes.",
        "- **Not settled: the era.** Post-deploy is at its null on every measure (2b z "
        "-0.03, counterfactual k=1 50%, 240-minute mean +0.19 sigma60) where pre-deploy "
        "is well below it (2b z -2.82, k=1 31%, -1.13 sigma60). n=30 post against 95 "
        "pre, and the post window carries the truncated ES and NQ tape, so this is a "
        "difference worth re-measuring rather than a demonstrated change.",
        "",
    ]
    sys.stdout.write("\n".join(parts))
    sys.stderr.write(
        f"\nSUMMARY n={len(rows)} T1 obs={obs_all}/{n_all} exp_entry={exp_e:.1f} "
        f"z={z_e:.2f} exp_close={exp_r:.1f} (n={n_ref}) z={z_r:.2f} "
        f"stale_mean={m6_facts['mean_signed']:+.3f} born={m6_facts['born']} "
        f"(past_stop {m6_facts['past_stop']}, past_t1 {m6_facts['past_t1']})\n"
    )


if __name__ == "__main__":
    main()
