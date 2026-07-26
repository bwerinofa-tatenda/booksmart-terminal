"""Regime ladder empirical study — GC / ES / NQ.

Tests: does a BALANCED->DRIFT transition predict continuation in the drift
direction?  Plus trend-onset comparison, vol split (the load-bearing vol-gating
check), an RTH/overnight split (equity-index session structure), and — only when
a flow CSV is present — the flow-regime agreement split.

Data: per-root minute-bar CSVs exported from TimescaleDB
(ts,open,high,low,close,volume).  GC keeps its two physical contracts split at
the 2026-05-27 volume roll; ES/NQ use a single continuous front-month CSV
(expired prior contracts are not served by Rithmic HISTORY_PLANT, so there is no
second physical era to split on).  All returns in index points (per-symbol
rungs, so points are comparable within a root).

Usage:  python regime_onset_study.py [GC|ES|NQ]
"""
import os
import sys

import numpy as np
import pandas as pd

SCRATCH = os.path.dirname(os.path.abspath(__file__))
ROLL = pd.Timestamp("2026-05-27 00:00:00+00:00")
FFILL_LIMIT = 10  # max minutes a close may be carried forward; beyond -> invalid

# US cash session 09:30-16:00 ET; the study window is entirely EDT (UTC-4),
# so RTH is a fixed 13:30-20:00 UTC band (no DST transition inside the window).
RTH_START_H, RTH_END_H = 13.5, 20.0

# Per-root ladders: (W minutes, drift rung, trend rung, vol elevated rung,
# vol expanded rung, label).  GC = deployed gc-default.yaml; ES/NQ = 30d
# empirical seeds (es-draft/nq-draft.yaml, commit da10c4f).
WINDOWS_BY_ROOT = {
    "GC": [(5,   10,  20,  15,  28,  "5m"),
           (15,  10,  20,  15,  28,  "15m"),
           (30,  20,  30,  30,  45,  "30m"),
           (60,  20,  30,  30,  45,  "1h"),
           (240, 30,  45,  55,  70,  "4h")],
    "ES": [(5,   10,  20,  17,  31,  "5m"),
           (15,  10,  20,  17,  31,  "15m"),
           (30,  20,  30,  31,  48,  "30m"),
           (60,  20,  30,  31,  48,  "1h"),
           (240, 25,  38,  49,  72,  "4h")],
    "NQ": [(5,   70,  135, 120, 205, "5m"),
           (15,  70,  135, 120, 205, "15m"),
           (30,  135, 200, 220, 305, "30m"),
           (60,  135, 200, 220, 305, "1h"),
           (240, 185, 290, 335, 475, "4h")],
}

# (era_name, csv, lo_bound, hi_bound) — bounds filter the CSV before gridding.
ERAS_BY_ROOT = {
    "GC": [("GCM6", "gcm6_bars.csv", None, ROLL),
           ("GCQ6", "gcq6_bars.csv", ROLL, None)],
    "ES": [("ESU6", "esu6_bars.csv", None, None)],
    "NQ": [("NQU6", "nqu6_bars.csv", None, None)],
}

FLOW_UP = {"DRIFT_LONG", "TRENDING_LONG"}
FLOW_DN = {"DRIFT_SHORT", "TRENDING_SHORT"}

# Flow (SVI regime) history is per-root and only GC has any (from 2026-06-11).
# ES/NQ never ran live, so no flow CSV exists -> the flow split is skipped.
FLOW_CSV_BY_ROOT = {"GC": "svi_flow.csv"}


def load_bars(name):
    df = pd.read_csv(os.path.join(SCRATCH, name))
    df["ts"] = pd.to_datetime(df["ts"], utc=True)
    return df.set_index("ts").sort_index()


def build_grid(df):
    """Reindex bars onto a continuous 1-min UTC grid; ffill close/high/low up to
    FFILL_LIMIT minutes.  Minutes with no close within the limit are invalid."""
    idx = pd.date_range(df.index.min().floor("min"), df.index.max().floor("min"),
                        freq="1min", tz="UTC")
    g = df[~df.index.duplicated(keep="last")].reindex(idx)
    out = pd.DataFrame(index=idx)
    out["close"] = g["close"].ffill(limit=FFILL_LIMIT)
    out["high"] = g["high"].ffill(limit=FFILL_LIMIT)
    out["low"] = g["low"].ffill(limit=FFILL_LIMIT)
    return out


def next_after(sorted_idx, pos):
    """First element of sorted_idx strictly after each pos; sentinel = big."""
    BIG = np.int64(1 << 60)
    p = np.searchsorted(sorted_idx, pos + 1)
    out = np.full(len(pos), BIG, dtype=np.int64)
    m = p < len(sorted_idx)
    out[m] = sorted_idx[p[m]]
    return out


def analyze_era(era_name, grid, flow, windows):
    """Return dict: per window -> per-onset DataFrames + baselines."""
    c = grid["close"].to_numpy(dtype=float)
    n = len(c)
    ts = grid.index
    results = {}
    for W, drift, trend, vq, ve, wlab in windows:
        disp = np.full(n, np.nan)
        disp[W:] = c[W:] - c[:-W]
        ok = ~np.isnan(disp)
        a = np.abs(disp)
        # state codes: 0 invalid, 1 BAL, 2 DRIFT_UP, 3 DRIFT_DN, 4 TREND_UP, 5 TREND_DN
        st = np.zeros(n, dtype=np.int8)
        st[ok & (a < drift)] = 1
        st[ok & (a >= drift) & (a < trend) & (disp > 0)] = 2
        st[ok & (a >= drift) & (a < trend) & (disp < 0)] = 3
        st[ok & (a >= trend) & (disp > 0)] = 4
        st[ok & (a >= trend) & (disp < 0)] = 5

        prev = np.empty_like(st)
        prev[0] = 0
        prev[1:] = st[:-1]

        # freshness: BALANCED held continuously for >= K minutes before the cross
        K = max(15, W // 2)
        bal = (st == 1).astype(np.int64)
        cs = np.concatenate([[0], np.cumsum(bal)])
        fresh_ok = np.zeros(n, dtype=bool)
        # cs[i] - cs[i-K] = sum of bal[i-K..i-1]; require all K balanced
        fresh_ok[K:] = (cs[K:n] - cs[0:n - K]) == K

        idx_bal = np.flatnonzero(st == 1)
        idx_inv = np.flatnonzero(st == 0)
        idx_tr_up = np.flatnonzero(ok & (disp >= trend))
        idx_tr_dn = np.flatnonzero(ok & (disp <= -trend))

        horizons = {"h1": max(1, W // 2), "h2": W, "h3": 2 * W}

        # trailing W-min range for vol split (strict: full ffilled window)
        hi = pd.Series(grid["high"].to_numpy()).rolling(W, min_periods=W).max()
        lo = pd.Series(grid["low"].to_numpy()).rolling(W, min_periods=W).min()
        rng = (hi - lo).to_numpy()

        def onset_frame(oi, dsign):
            rec = pd.DataFrame({"i": oi})
            rec["ts"] = ts[oi]
            rec["dir"] = "UP" if dsign > 0 else "DOWN"
            rec["fresh"] = fresh_ok[oi]
            # RTH = US cash session (see RTH_START_H/END_H).
            hh = ts[oi].hour + ts[oi].minute / 60.0
            rec["rth"] = (hh >= RTH_START_H) & (hh < RTH_END_H)
            nb = next_after(idx_bal, oi)
            ni = next_after(idx_inv, oi)
            nt = next_after(idx_tr_up if dsign > 0 else idx_tr_dn, oi)
            term = np.minimum(nb, ni)
            rec["escalated"] = nt < term
            clean = nb < ni  # episode ended by BALANCED, not by a data gap
            rec["rev3"] = clean & ((nb - oi) <= 3)
            rec["rev10"] = clean & ((nb - oi) <= 10)
            for hname, h in horizons.items():
                fwd = np.full(len(oi), np.nan)
                m = oi + h < n
                fwd[m] = c[oi[m] + h] - c[oi[m]]
                rec[hname] = dsign * fwd  # signed: + = continuation
            r = rng[oi]
            vol = np.where(np.isnan(r), "NA",
                           np.where(r < vq, "QUIET",
                                    np.where(r < ve, "ELEVATED", "EXPANDED")))
            rec["vol"] = vol
            return rec

        d_up = onset_frame(np.flatnonzero((prev == 1) & (st == 2)), +1)
        d_dn = onset_frame(np.flatnonzero((prev == 1) & (st == 3)), -1)
        t_up = onset_frame(np.flatnonzero((prev == 2) & (st == 4)), +1)
        t_dn = onset_frame(np.flatnonzero((prev == 3) & (st == 5)), -1)
        drift_on = pd.concat([d_up, d_dn], ignore_index=True)
        trend_on = pd.concat([t_up, t_dn], ignore_index=True)
        for df_ in (drift_on, trend_on):
            df_["era"] = era_name
            df_["W"] = wlab

        # flow lookup at onset time (only when a flow CSV was supplied)
        drift_on["flow_cls"] = "UNCLASSIFIED"
        if flow is not None and len(drift_on):
            drift_on = drift_on.sort_values("ts")
            drift_on = pd.merge_asof(drift_on, flow.rename(columns={"ts": "flow_ts"}),
                                     left_on="ts", right_on="flow_ts",
                                     direction="backward",
                                     tolerance=pd.Timedelta("10min"))
            fr = drift_on["flow_regime"]
            up_sup = fr.isin(FLOW_UP)
            dn_sup = fr.isin(FLOW_DN)
            is_up = drift_on["dir"] == "UP"
            cls = np.where(fr.isna(), "UNCLASSIFIED",
                  np.where((up_sup & is_up) | (dn_sup & ~is_up), "AGREE",
                  np.where((up_sup & ~is_up) | (dn_sup & is_up), "OPPOSE",
                           "NEUTRAL/OTHER")))
            drift_on["flow_cls"] = cls

        # unconditional baseline: raw (signed-UP) fwd returns over all valid minutes
        base = {}
        for hname, h in horizons.items():
            fwd = np.full(n, np.nan)
            fwd[:-h] = c[h:] - c[:-h]
            m = ~np.isnan(fwd)
            r = fwd[m]
            base[hname] = {"N": int(m.sum()), "mean": float(np.mean(r)),
                               "med": float(np.median(r)),
                               "pup": float(np.mean(r > 0))}
        results[wlab] = {"drift": drift_on, "trend": trend_on, "base": base,
                             "horizons": horizons}
    return results


def pct(x):
    return "-" if (x is None or (isinstance(x, float) and np.isnan(x))) else f"{100*x:.1f}"


def num(x, d=2):
    return "-" if (x is None or (isinstance(x, float) and np.isnan(x))) else f"{x:+.{d}f}"


def stats_row(df):
    """hit/mean/median at h1,h2,h3 over non-NaN forward returns."""
    out = {}
    for h in ("h1", "h2", "h3"):
        v = df[h].dropna()
        out[f"hit_{h}"] = np.mean(v > 0) if len(v) else np.nan
        out[f"mu_{h}"] = v.mean() if len(v) else np.nan
        out[f"md_{h}"] = v.median() if len(v) else np.nan
    return out


def main():
    root = (sys.argv[1] if len(sys.argv) > 1 else "GC").upper()
    if root not in WINDOWS_BY_ROOT:
        raise SystemExit(f"unknown root {root!r}; expected one of {list(WINDOWS_BY_ROOT)}")
    windows = WINDOWS_BY_ROOT[root]
    eras_cfg = ERAS_BY_ROOT[root]

    flow = None
    flow_name = FLOW_CSV_BY_ROOT.get(root)
    flow_path = os.path.join(SCRATCH, flow_name) if flow_name else None
    if flow_path and os.path.exists(flow_path):
        flow = pd.read_csv(flow_path)
        flow["ts"] = pd.to_datetime(flow["ts"], utc=True, format="ISO8601")
        flow = flow.sort_values("ts").reset_index(drop=True)

    eras = {}
    for (name, csv, lo, hi) in eras_cfg:
        df = load_bars(csv)
        if lo is not None:
            df = df[df.index >= lo]
        if hi is not None:
            df = df[df.index < hi]
        print("LOAD %-5s %-14s %s -> %s (%d bars)" % (
            name, csv, df.index.min(), df.index.max(), len(df)))
        eras[name] = build_grid(df)
    era_names = list(eras.keys())

    for k, g in eras.items():
        print("ERA %s grid: %s -> %s (%d grid minutes, %.1f%% valid)" % (
            k, g.index.min(), g.index.max(), len(g),
            100 * g["close"].notna().mean()))

    res = {k: analyze_era(k, g, flow, windows) for k, g in eras.items()}

    lines = []
    A = lines.append
    A(f"\n# REGIME-ONSET STUDY — {root}  (flow: {'yes' if flow is not None else 'none'})")

    # ---- baselines ----
    A("\n## Baselines: unconditional fwd returns (signed UP, points)")
    A("")
    A("| W | Era | horizon | N | mean | median | P(up) |")
    A("|---|-----|---------|---|------|--------|-------|")
    # Underscored: the baseline table keys on `wlab` alone. The same tuple is
    # unpacked under its real names in the per-window loop below.
    for _W, _drift, _trend, _vq, _ve, wlab in windows:
        for era in era_names:
            b = res[era][wlab]["base"]
            hz = res[era][wlab]["horizons"]
            for hname in ("h2", "h3"):
                d = b[hname]
                A(f"| {wlab} | {era} | +{hz[hname]}m | {d['N']} | {num(d['mean'])} | "
                  f"{num(d['med'])} | {pct(d['pup'])}% |")

    # ---- per-window drift/trend onset tables ----
    for _W, drift, trend, vq, ve, wlab in windows:
        hz = res[era_names[0]][wlab]["horizons"]
        h1, h2, h3 = hz["h1"], hz["h2"], hz["h3"]
        A(f"\n## Window {wlab} (drift {drift}, trend {trend}, vol {vq}/{ve}; "
          f"horizons +{h1}m/+{h2}m/+{h3}m)")

        all_d = pd.concat([res[e][wlab]["drift"] for e in era_names],
                          ignore_index=True)
        all_t = pd.concat([res[e][wlab]["trend"] for e in era_names],
                          ignore_index=True)
        row_eras = era_names + (["POOLED"] if len(era_names) > 1 else [])

        A("\n### FRESH drift onsets (BALANCED->DRIFT)")
        A("")
        A(f"| Era | Dir | N_all | N_fresh | Esc% | Rev<=3m% | Rev<=10m% | "
          f"Hit+{h1}m | Hit+{h2}m | Hit+{h3}m | mu+{h1}m | mu+{h2}m | mu+{h3}m | "
          f"med+{h2}m | med+{h3}m |")
        A("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for era in row_eras:
            d = all_d if era == "POOLED" else all_d[all_d["era"] == era]
            for dr in ("UP", "DOWN"):
                dd = d[d["dir"] == dr]
                f = dd[dd["fresh"]]
                if not len(f):
                    A(f"| {era} | {dr} | {len(dd)} | 0 | - | - | - | - | - | - | - | - | - | - | - |")
                    continue
                s = stats_row(f)
                A(f"| {era} | {dr} | {len(dd)} | {len(f)} | {pct(f['escalated'].mean())} | "
                  f"{pct(f['rev3'].mean())} | {pct(f['rev10'].mean())} | "
                  f"{pct(s['hit_h1'])} | {pct(s['hit_h2'])} | {pct(s['hit_h3'])} | "
                  f"{num(s['mu_h1'])} | {num(s['mu_h2'])} | {num(s['mu_h3'])} | "
                  f"{num(s['md_h2'])} | {num(s['md_h3'])} |")

        A("\n### Trend onsets (DRIFT->TREND, all crossings)")
        A("")
        A(f"| Era | Dir | N | Hit+{h1}m | Hit+{h2}m | Hit+{h3}m | "
          f"mu+{h1}m | mu+{h2}m | mu+{h3}m | med+{h2}m | med+{h3}m |")
        A("|---|---|---|---|---|---|---|---|---|---|")
        for era in row_eras:
            d = all_t if era == "POOLED" else all_t[all_t["era"] == era]
            for dr in ("UP", "DOWN"):
                dd = d[d["dir"] == dr]
                if not len(dd):
                    A(f"| {era} | {dr} | 0 | - | - | - | - | - | - | - | - |")
                    continue
                s = stats_row(dd)
                A(f"| {era} | {dr} | {len(dd)} | {pct(s['hit_h1'])} | {pct(s['hit_h2'])} | "
                  f"{pct(s['hit_h3'])} | {num(s['mu_h1'])} | {num(s['mu_h2'])} | "
                  f"{num(s['mu_h3'])} | {num(s['md_h2'])} | {num(s['md_h3'])} |")

        fdf = all_d[all_d["fresh"]]

        A(f"\n### Vol split (fresh drift onsets, pooled; trailing {wlab} range, rungs {vq}/{ve})")
        A("")
        A(f"| Vol | N | Esc% | Hit+{h2}m | mu+{h2}m | Hit+{h3}m | mu+{h3}m |")
        A("|---|---|---|---|---|---|---|")
        for vc in ("QUIET", "ELEVATED", "EXPANDED", "NA"):
            dd = fdf[fdf["vol"] == vc]
            if not len(dd):
                A(f"| {vc} | 0 | - | - | - | - | - |")
                continue
            s = stats_row(dd)
            A(f"| {vc} | {len(dd)} | {pct(dd['escalated'].mean())} | "
              f"{pct(s['hit_h2'])} | {num(s['mu_h2'])} | {pct(s['hit_h3'])} | {num(s['mu_h3'])} |")

        A("\n### RTH vs overnight (fresh drift onsets, pooled; RTH = 13:30-20:00 UTC = 09:30-16:00 ET)")
        A("")
        A(f"| Sess | N | Esc% | Rev<=3m% | Hit+{h2}m | mu+{h2}m | Hit+{h3}m | mu+{h3}m |")
        A("|---|---|---|---|---|---|---|---|")
        for sess, mask in (("RTH", fdf["rth"]), ("OVERNIGHT", ~fdf["rth"])):
            dd = fdf[mask]
            if not len(dd):
                A(f"| {sess} | 0 | - | - | - | - | - | - |")
                continue
            s = stats_row(dd)
            A(f"| {sess} | {len(dd)} | {pct(dd['escalated'].mean())} | "
              f"{pct(dd['rev3'].mean())} | {pct(s['hit_h2'])} | {num(s['mu_h2'])} | "
              f"{pct(s['hit_h3'])} | {num(s['mu_h3'])} |")

        if flow is not None:
            A("\n### Flow-agreement split (fresh drift onsets)")
            A("")
            A(f"| Class | N | N_up/N_dn | Hit+{h2}m | mu+{h2}m | Hit+{h3}m | mu+{h3}m |")
            A("|---|---|---|---|---|---|---|")
            for cls in ("AGREE", "OPPOSE", "NEUTRAL/OTHER", "UNCLASSIFIED"):
                dd = fdf[fdf["flow_cls"] == cls]
                if not len(dd):
                    A(f"| {cls} | 0 | 0/0 | - | - | - | - |")
                    continue
                nu = int((dd["dir"] == "UP").sum())
                nd = len(dd) - nu
                s = stats_row(dd)
                A(f"| {cls} | {len(dd)} | {nu}/{nd} | {pct(s['hit_h2'])} | {num(s['mu_h2'])} | "
                  f"{pct(s['hit_h3'])} | {num(s['mu_h3'])} |")

    report = "\n".join(lines)
    print(report)
    with open(os.path.join(SCRATCH, f"results_{root.lower()}.txt"), "w", encoding="utf-8") as fh:
        fh.write(report)


if __name__ == "__main__":
    main()
