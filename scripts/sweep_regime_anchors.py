#!/usr/bin/env python3
"""Sweep the regime ladder's anchor schedule and replay the transition detector.

This is the control that ruled D118 (#129 — the tapered re-seed) and D140 (R3 —
the short end stays at p85). Both rulings were produced by scratchpad scripts
plus a 10 MB bars.csv that lived nowhere, which is the same reproducibility gap
scripts/{gc,es,nq}_regime_cdf.json closed for the CDF seeds. Bars now come from
the repository, so there is no CSV and no hardcoded contract.

Two questions, one pass over the same bars:

  1. DISPLAY  — what share of minutes does each of the nine rungs label
     BALANCED / QUIET? (the operator's original complaint)
  2. DETECTOR — how many CONFIRMED and PUBLISHED transitions does
     regime_transitions.py produce under each candidate ladder? 15m/30m/1h price
     and 30m/1h vol are exactly the pairs it fires on, so an anchor move changes
     emission volume, not only the card.

CONTROL FIRST. The shipped short end is re-derived and diffed against the
product's own template. If the two disagree, no other row is about the deployed
system and the run says so rather than reporting numbers.

Conventions are IMPORTED from scripts/calibrate_regime_cdf.py rather than
restated — front-month resolution, matched-anchor sampling, the sparse-table
RMQ, the log2 anchor schedule. The scratchpad version claimed to copy them
verbatim; importing is how that claim stays true.

The detector replay reproduces RegimeTransitionDetector minute for minute: K=3
streak confirm, reseed at >= 2K consecutive NO-READs, and the 600 s cooldown
keyed (axis, window, prev, new) with PRICE ESCALATION and the two vol escalation
edges exempt. Every minute in the span is evaluated, including minutes with no
bar — that is what production does, and skipping them would under-count NO-READ
and therefore the reseeds.

Read-only. Prints a report; writes a JSON only when --json is given.

    $env:PYTHONPATH='src'; python scripts/sweep_regime_anchors.py
    $env:PYTHONPATH='src'; python scripts/sweep_regime_anchors.py --root GC --anchors 85 70
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT_DIR = Path(__file__).resolve().parents[1]
# src/ for booksmart, and the repo root itself for the `scripts.` package below:
# run as `python scripts/sweep_regime_anchors.py`, sys.path[0] is scripts/, not
# its parent, so the sibling import fails without this. Under pytest the root is
# already there, which is why the tests cannot catch its absence.
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from scripts.calibrate_regime_cdf import (  # noqa: E402
    _ANCHOR_HI,
    _ANCHOR_LO,
    _TREND_HI,
    _TREND_LO,
    _WINDOW_SECONDS,
    _dedup_sorted,
    _load_bars,
    _load_env,
    _max_root_epoch,
    _span_ranges,
    _sparse_tables,
)

W = list(_WINDOW_SECONDS)

MONITORED = ("15m", "30m", "1h")          # the windows the detector tracks
MONITORED_VOL = ("30m", "1h")             # ...and the subset with a vol axis
CONFIRM_MINUTES = 3                       # K
COOLDOWN_SECONDS = 600
VOL_ESCALATION_EDGES = {("QUIET", "ELEVATED"), ("ELEVATED", "EXPANDED")}

# D132: the runtime resolves the -draft template for ES and NQ, not -default.
TEMPLATE = {
    "GC": "config/templates/gc-default.yaml",
    "ES": "config/templates/es-draft.yaml",
    "NQ": "config/templates/nq-draft.yaml",
}


# ── ladder derivation ──────────────────────────────────────────────────────


def taper(lo_5m: float, hi_24h: float) -> dict[str, float]:
    """Anchor percentile per window, linear in log2(window seconds).

    Monotone by construction, which is the property the pre-#129 ladder lacked:
    its 30m rung sat ABOVE both neighbours, so a 30m read was LESS likely to
    leave BALANCED than either side.
    """
    lo, hi = np.log2(300.0), np.log2(86400.0)
    return {
        name: lo_5m + (hi_24h - lo_5m) * (np.log2(sec) - lo) / (hi - lo)
        for name, sec in _WINDOW_SECONDS.items()
    }


def anchors_for(short_end: float) -> dict[str, tuple[float, float]]:
    """Hold everything D118 ruled and move ONLY the drift/elevated short end."""
    drift, trend = taper(short_end, _ANCHOR_HI), taper(_TREND_LO, _TREND_HI)
    return {w: (drift[w], trend[w]) for w in W}


def snap(value: float, root: str) -> float:
    """Round to the deployed ladders' granularity.

    NQ to 5 points; GC/ES to 1 point at or above 10 and to 0.5 below, which is
    where GC's 5m rungs live.
    """
    if root == "NQ":
        return round(value / 5.0) * 5.0
    if value >= 10.0:
        return float(round(value))
    return round(value * 2.0) / 2.0


def derive(data: RootData, root: str, anchors: dict[str, tuple[float, float]]) -> dict:
    """Ladder implied by reading each window's own CDF at its anchor."""
    price, vol = {}, {}
    for name in W:
        drift_pct, trend_pct = anchors[name]
        valid = data.valid[name]
        disp = np.abs(data.disp[name][valid])
        rng = data.rng[name][valid]
        price[name] = (
            snap(float(np.percentile(disp, drift_pct)), root),
            snap(float(np.percentile(disp, trend_pct)), root),
        )
        vol[name] = (
            snap(float(np.percentile(rng, drift_pct)), root),
            snap(float(np.percentile(rng, trend_pct)), root),
        )
    return {"price": price, "vol": vol}


def shape_violations(ladder: dict) -> list[str]:
    """The invariants tests/indicators/test_regime_ladder_shape.py pins."""
    bad = []
    pairs = (("price", ("drift", "trend")), ("vol", ("elevated", "expanded")))
    for axis, names in pairs:
        for i in (0, 1):
            vals = [ladder[axis][w][i] for w in W]
            # sliding window: the operands differ by one BY CONSTRUCTION (D66)
            if any(b <= a for a, b in zip(vals, vals[1:], strict=False)):
                bad.append(f"{axis}.{names[i]} not strictly increasing: {vals}")
        for w in W:
            if ladder[axis][w][0] >= ladder[axis][w][1]:
                bad.append(f"{axis} {w}: {names[0]} >= {names[1]}")
    for w in W:
        if ladder["vol"][w][0] <= ladder["price"][w][0]:
            bad.append(f"{w}: elevated <= drift")
        if ladder["vol"][w][1] <= ladder["price"][w][1]:
            bad.append(f"{w}: expanded <= trend")
    return bad


def shipped_ladder(root: str) -> dict | None:
    """The ladder in the template the runtime actually resolves for this root."""
    path = ROOT_DIR / TEMPLATE[root]
    if not path.exists():
        return None
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    price, vol = doc.get("price_regime"), doc.get("vol_regime")
    if not price or not vol:
        return None
    return {
        "price": {w: (float(price[w]["drift"]), float(price[w]["trend"])) for w in price},
        "vol": {
            w: (float(vol[w]["elevated"]), float(vol[w]["expanded"])) for w in vol
        },
    }


# ── per-minute windowed statistics ─────────────────────────────────────────


class RootData:
    """Signed displacement and range for every window, on a MINUTE grid.

    calibrate_regime_cdf.analyze samples matched anchors; the detector replay
    needs the same statistics indexed by minute including the minutes with no
    bar, because those are the NO-READs that drive reseeds.
    """

    def __init__(self, rows: list[tuple[int, float, float, float]]) -> None:
        epochs = np.array([r[0] for r in rows], dtype=np.int64)
        highs = np.array([r[1] for r in rows])
        lows = np.array([r[2] for r in rows])
        closes = np.array([r[3] for r in rows])
        st_high, st_low = _sparse_tables(highs, lows)

        self.t0 = int(epochs[0])
        self.n_minutes = int((epochs[-1] - epochs[0]) // 60) + 1
        # minute index -> bar index, -1 where the minute has no bar
        self.bar_at = np.full(self.n_minutes, -1, dtype=np.int64)
        self.bar_at[(epochs - self.t0) // 60] = np.arange(len(epochs))

        self.disp: dict[str, np.ndarray] = {}
        self.rng: dict[str, np.ndarray] = {}
        self.valid: dict[str, np.ndarray] = {}
        for name, seconds in _WINDOW_SECONDS.items():
            back = seconds // 60
            valid = np.zeros(self.n_minutes, dtype=bool)
            disp = np.zeros(self.n_minutes)
            rng = np.zeros(self.n_minutes)
            minutes = np.arange(back, self.n_minutes)
            r_bar = self.bar_at[minutes]
            l_bar = self.bar_at[minutes - back]
            ok = (r_bar >= 0) & (l_bar >= 0)
            m_ok, r_ok, l_ok = minutes[ok], r_bar[ok], l_bar[ok]
            valid[m_ok] = True
            disp[m_ok] = closes[r_ok] - closes[l_ok]
            rng[m_ok] = _span_ranges(l_ok, r_ok, st_high, st_low)
            self.disp[name], self.rng[name], self.valid[name] = disp, rng, valid


# ── classifiers (mirror indicators/delta/{price,vol}_regime.py) ────────────


def price_label(ret: float, drift: float, trend: float) -> str:
    magnitude = abs(ret)
    if magnitude < drift:
        return "BALANCED"
    direction = "UP" if ret > 0 else "DOWN"
    return f"{'DRIFT' if magnitude < trend else 'TRENDING'}_{direction}"


def vol_label(rng: float, elevated: float, expanded: float) -> str:
    if rng < elevated:
        return "QUIET"
    return "ELEVATED" if rng < expanded else "EXPANDED"


def _intensity(label: str) -> int:
    if label == "BALANCED":
        return 0
    return 1 if label.startswith("DRIFT") else 2


def _direction(label: str) -> str | None:
    if label.endswith("_UP"):
        return "UP"
    if label.endswith("_DOWN"):
        return "DOWN"
    return None


def price_kind(prev: str, new: str) -> str:
    if new == "BALANCED":
        return "FLAP_RESOLVE" if prev.startswith("DRIFT") else "FADE"
    if prev == "BALANCED":
        return "ONSET"
    if _direction(prev) != _direction(new):
        return "REVERSAL"
    return "ESCALATION" if _intensity(prev) < _intensity(new) else "FADE"


# ── display shares ─────────────────────────────────────────────────────────


def label_shares(data: RootData, ladder: dict) -> dict:
    out = {}
    for name in W:
        valid = data.valid[name]
        n = int(valid.sum())
        if n == 0:
            out[name] = {"n": 0}
            continue
        disp = np.abs(data.disp[name][valid])
        rng = data.rng[name][valid]
        drift, trend = ladder["price"][name]
        elevated, expanded = ladder["vol"][name]
        balanced = float((disp < drift).mean())
        below_trend = float((disp < trend).mean())
        quiet = float((rng < elevated).mean())
        below_expanded = float((rng < expanded).mean())
        out[name] = {
            "n": n,
            "read_pct": round(100.0 * n / data.n_minutes, 1),
            "price": {
                "BALANCED": round(balanced, 4),
                "DRIFT": round(below_trend - balanced, 4),
                "TRENDING": round(1.0 - below_trend, 4),
            },
            "vol": {
                "QUIET": round(quiet, 4),
                "ELEVATED": round(below_expanded - quiet, 4),
                "EXPANDED": round(1.0 - below_expanded, 4),
            },
        }
    return out


# ── detector replay ────────────────────────────────────────────────────────


def replay(data: RootData, ladder: dict) -> dict:
    confirmed: dict[tuple[str, str], str] = {}
    started: dict[tuple[str, str], int | None] = {}
    pending: dict[tuple[str, str], list] = {}          # key -> [label, streak]
    no_read = dict.fromkeys(MONITORED, 0)
    last_published: dict[tuple[str, str, str, str], int] = {}

    n_confirmed: dict[tuple[str, str], int] = {}
    n_published: dict[tuple[str, str], int] = {}
    n_no_read = dict.fromkeys(MONITORED, 0)
    n_reseed = dict.fromkeys(MONITORED, 0)
    holds: dict[tuple[str, str], list[int]] = {}
    kinds: dict[str, int] = {}

    # ONSET/REVERSAL is the only kind that reaches the orchestrator, and only at
    # grade ALIGNED (C1 and C3 and C4). C3/C4 need SVI and a parsed brief and
    # cannot be replayed; C1 can — it is the same-window INSTANTANEOUS vol label
    # in {ELEVATED, EXPANDED}, read for every window including 15m, whose vol
    # axis the detector does not otherwise track. C1-passing ONSET/REVERSAL is
    # therefore a hard UPPER BOUND on the emission-path feed, which is ungated
    # by any rate limit and is the number D118 named as the one to watch.
    n_directional = 0
    n_directional_c1 = 0

    for window in MONITORED:
        for axis in ("PRICE", "VOL"):
            if axis == "VOL" and window not in MONITORED_VOL:
                continue
            n_confirmed[(axis, window)] = 0
            n_published[(axis, window)] = 0
            holds[(axis, window)] = []

    for minute in range(data.n_minutes):
        now = data.t0 + minute * 60
        for window in MONITORED:
            if not data.valid[window][minute]:
                no_read[window] += 1
                n_no_read[window] += 1
                continue
            reseed = no_read[window] >= 2 * CONFIRM_MINUTES
            if reseed:
                n_reseed[window] += 1
            no_read[window] = 0

            drift, trend = ladder["price"][window]
            elevated, expanded = ladder["vol"][window]
            reads = [("PRICE", price_label(data.disp[window][minute], drift, trend))]
            if window in MONITORED_VOL:
                reads.append(
                    ("VOL", vol_label(data.rng[window][minute], elevated, expanded))
                )

            for axis, fresh in reads:
                key = (axis, window)
                current = confirmed.get(key)
                if current is None or reseed:
                    confirmed[key] = fresh
                    started[key] = None
                    pending.pop(key, None)
                    continue
                if fresh == current:
                    pending.pop(key, None)
                    continue
                streak = pending.get(key)
                if streak is None or streak[0] != fresh:
                    streak = [fresh, 1]
                    pending[key] = streak
                else:
                    streak[1] += 1
                if streak[1] < CONFIRM_MINUTES:
                    continue

                pending.pop(key, None)
                if started.get(key) is not None:
                    holds[key].append((now - started[key]) // 60)
                confirmed[key] = fresh
                started[key] = now
                n_confirmed[key] += 1

                kind = price_kind(current, fresh) if axis == "PRICE" else "VOL_SHIFT"
                kinds[kind] = kinds.get(kind, 0) + 1
                if kind == "ESCALATION":
                    allowed = True
                elif axis == "VOL" and (current, fresh) in VOL_ESCALATION_EDGES:
                    allowed = True
                else:
                    last = last_published.get((axis, window, current, fresh))
                    allowed = last is None or (now - last) >= COOLDOWN_SECONDS
                if not allowed:
                    continue

                last_published[(axis, window, current, fresh)] = now
                n_published[key] += 1
                # note_regime_transition sees PUBLISHED events only.
                if axis == "PRICE" and kind in ("ONSET", "REVERSAL"):
                    n_directional += 1
                    if vol_label(data.rng[window][minute], elevated, expanded) != "QUIET":
                        n_directional_c1 += 1

    days = data.n_minutes / 1440.0
    pairs = {}
    for key in sorted(n_confirmed):
        held = sorted(holds[key])
        pairs[f"{key[0]} {key[1]}"] = {
            "confirmed": n_confirmed[key],
            "published": n_published[key],
            "published_per_day": round(n_published[key] / days, 2),
            "median_hold_min": (held[len(held) // 2] if held else None),
        }
    return {
        "days": round(days, 1),
        "pairs": pairs,
        "kinds": dict(sorted(kinds.items())),
        "no_read_pct": {
            w: round(100.0 * n_no_read[w] / data.n_minutes, 1) for w in MONITORED
        },
        "reseeds": dict(n_reseed),
        "total_published": sum(n_published.values()),
        "total_published_per_day": round(sum(n_published.values()) / days, 2),
        "onset_reversal": n_directional,
        "onset_reversal_c1": n_directional_c1,
        "onset_reversal_c1_per_day": round(n_directional_c1 / days, 2),
    }


# ── report ─────────────────────────────────────────────────────────────────


def _print_control(root: str, derived: dict) -> bool:
    """Diff the re-derived shipped anchor against the template. True == matches."""
    shipped = shipped_ladder(root)
    if shipped is None:
        print(f"  CONTROL INCONCLUSIVE — no ladder in {TEMPLATE[root]}")
        return False
    diverged = 0
    for axis in ("price", "vol"):
        for w in W:
            want = shipped[axis].get(w)
            if want is None:
                print(f"  {axis} {w}: absent from the template")
                diverged += 1
                continue
            got = tuple(float(x) for x in derived[axis][w])
            if got != want:
                print(f"  *** DIVERGES {axis} {w}: re-derived {got} vs shipped {want}")
                diverged += 1
    if diverged:
        print(f"  CONTROL FAILED for {root} — {diverged} rung(s) differ. The rows "
              f"below are NOT about the deployed system.")
        return False
    print(f"  CONTROL OK — all {2 * len(W)} {root} rungs re-derive to {TEMPLATE[root]}")
    return True


def _print_root(root: str, results: dict, anchors: list[float], shipped_at: float) -> None:
    print(f"\n########## {root}")
    for short_end in anchors:
        entry = results[f"p{short_end:g}"]
        rp, shares = entry["replay"], entry["shares"]
        balanced = [shares[w]["price"]["BALANCED"] * 100 for w in W]
        # sliding window, as above
        monotone = all(b <= a + 1e-9 for a, b in zip(balanced, balanced[1:], strict=False))
        tag = "  <-- SHIPPED" if short_end == shipped_at else ""
        print(
            f"-- short end p{short_end:g}{tag}\n"
            f"   published {rp['total_published_per_day']:>7}/day"
            f"   EMISSION-PATH FEED {rp['onset_reversal_c1_per_day']:>6}/day"
            f"   ({rp['onset_reversal_c1']} of {rp['onset_reversal']} ONSET/REVERSAL)"
        )
        print("   BALANCED% " + " ".join(f"{w}:{b:.0f}" for w, b in zip(W, balanced, strict=True))
              + ("  monotone" if monotone else "  *** NOT MONOTONE ***"))
        print("   med hold  " + " ".join(
            f"{k}:{v['median_hold_min']}m" for k, v in rp["pairs"].items()))
        for violation in entry["shape_violations"]:
            print(f"   *** SHAPE: {violation}")
        price = entry["ladder"]["price"]
        print("   price     " + " ".join(
            f"{w}:{price[w][0]:g}/{price[w][1]:g}" for w in ("5m", "10m", "15m", "30m")))


async def _gather(root: str, days: int) -> tuple[str, list]:
    import os

    dsn = os.environ["DATABASE_URL"]
    end_epoch = await _max_root_epoch(dsn, root)
    start_epoch = end_epoch - days * 86400
    instrument, bars = await _load_bars(dsn, root, start_epoch, end_epoch)
    return instrument, _dedup_sorted(bars)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", dest="roots",
                        help="instrument root; repeatable (default GC ES NQ)")
    parser.add_argument("--days", type=int, default=120,
                        help="lookback in days (default 120, what D118/D140 used)")
    parser.add_argument("--anchors", type=float, nargs="+", default=[85.0, 80.0, 75.0, 70.0],
                        help="drift/elevated short ends to sweep (default 85 80 75 70)")
    parser.add_argument("--json", type=Path, default=None,
                        help="also write the full results to this path")
    args = parser.parse_args()

    roots = args.roots or ["GC", "ES", "NQ"]
    _load_env()

    out: dict = {}
    for root in roots:
        instrument, rows = asyncio.run(_gather(root, args.days))
        if not rows:
            print(f"{root}: no bars in the window — skipped")
            continue
        data = RootData(rows)
        print(f"\n===== {root} ({instrument}) — {len(rows)} bars over "
              f"{data.n_minutes} minutes ({data.n_minutes / 1440.0:.1f}d)")
        results = {}
        for short_end in args.anchors:
            ladder = derive(data, root, anchors_for(short_end))
            results[f"p{short_end:g}"] = {
                "ladder": {
                    axis: {w: list(v) for w, v in ladder[axis].items()}
                    for axis in ("price", "vol")
                },
                "shape_violations": shape_violations(ladder),
                "shares": label_shares(data, ladder),
                "replay": replay(data, ladder),
            }
        if _ANCHOR_LO in args.anchors:
            print(f"  control: re-derived p{_ANCHOR_LO:g} vs the shipped template")
            _print_control(root, {
                axis: {w: tuple(v) for w, v in
                       results[f"p{_ANCHOR_LO:g}"]["ladder"][axis].items()}
                for axis in ("price", "vol")
            })
        else:
            print(f"  NO CONTROL — p{_ANCHOR_LO:g} (the shipped anchor) is not in "
                  f"--anchors, so nothing here is tied to the deployed ladder")
        _print_root(root, results, args.anchors, _ANCHOR_LO)
        out[root] = {"instrument": instrument, "bars": len(rows), "candidates": results}

    if args.json:
        args.json.write_text(json.dumps(out, indent=2), encoding="utf-8")
        print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
