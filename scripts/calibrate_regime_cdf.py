#!/usr/bin/env python3
"""Regime-CDF measurement for price/vol regime calibration (read-only, offline).

Companion to scripts/calibrate_price_regime.py, sharing its conventions:
  * front-month bar loading via BarRepository.load_front_month_range (volume-
    resolved single contract over the window, no stitching),
  * matched-anchor displacement sampling: |close[t] - close[t - window]| where a
    bar exists at BOTH epochs (exact-epoch lookup, no interpolation),
  * numpy 'linear' percentile interpolation,
  * window ladder {5m..24h}.

Extensions over calibrate_price_regime.py:
  * per accepted span [t-window, t], also computes the matched-anchor RANGE
    sample max(high) - min(low) across ALL bars in the span INCLUSIVE of both
    endpoint bars (the range-spans-returns-span invariant) — this is the vol
    regime's calibration statistic;
  * reports values at the LOCK ANCHOR PERCENTILES per window (the lock rule:
    lock each rung at the value the target's own CDF takes at that window's
    anchor — see ``_ANCHOR_PCTS``), alongside a fixed grid;
  * for --root GC only: empirical percentile rank of the current deployed
    rungs and implied label frequencies under them (validation mode).

Lock usage once a root has >= 14 days of recorded minute_bars:
    $env:PYTHONPATH='src'; python scripts/calibrate_regime_cdf.py --root ES
Then round the reported anchor values into the product template's
price_regime/vol_regime ladders as a separate reviewed commit. Rounding is to
each product's own granularity — NQ to 5 points, GC/ES to 1 point at or above
10 and 0.5 below — not to a 1/2.5/5 x 10^k grid, which the deployed ladders
have never actually followed.

First run for GC over 60d (2026-05-11..2026-07-10, GCQ6, 56,072 bars) agreed
with calibrate_price_regime.py within ~2% at every shared percentile.

SELECT-only; writes only the results JSON next to this script.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))

from booksmart.indicators.delta.price_regime import (  # noqa: E402
    PRICE_REGIME_THRESHOLDS,
)
from booksmart.indicators.delta.vol_regime import (  # noqa: E402
    VOL_REGIME_THRESHOLDS,
)

# Window name -> seconds (mirrors calibrate_price_regime.py / the delta suite).
_WINDOW_SECONDS: dict[str, int] = {
    "5m": 300,
    "10m": 600,
    "15m": 900,
    "30m": 1800,
    "1h": 3600,
    "4h": 14400,
    "8h": 28800,
    "12h": 43200,
    "24h": 86400,
}

# Per-window lock anchors (drift_anchor, trend_anchor). A target's rung locks at
# the value its OWN CDF takes at the window's anchor percentile (vol rungs matched
# on the range CDF) — this is what makes the ladder cross-asset comparable.
#
# Re-derived 2026-07-28 (#129 / D118). The anchors are now a SCHEDULE, not a
# per-window measurement: linear in log2(window seconds), p85 -> p63 for drift
# and p96 -> p86.5 for trend across 5m..24h. The values this replaces were read
# off GC's 60d CDF one window at a time and were not monotone — 30m sat at p95.5,
# above both 15m (p89.9) and 1h (p89.7) — so a 30m read was less likely to leave
# BALANCED than either neighbour, and the five short rungs labelled BALANCED
# 88-97% of the time. Monotonicity is now structural rather than hoped for.
_ANCHOR_LO, _ANCHOR_HI = 85.0, 63.0        # drift / elevated, 5m -> 24h
_TREND_LO, _TREND_HI = 96.0, 86.5          # trend / expanded, 5m -> 24h


def _anchor_schedule() -> dict[str, tuple[float, float]]:
    lo, hi = np.log2(300.0), np.log2(86400.0)
    out: dict[str, tuple[float, float]] = {}
    for name, seconds in _WINDOW_SECONDS.items():
        frac = (np.log2(seconds) - lo) / (hi - lo)
        out[name] = (
            round(float(_ANCHOR_LO + (_ANCHOR_HI - _ANCHOR_LO) * frac), 1),
            round(float(_TREND_LO + (_TREND_HI - _TREND_LO) * frac), 1),
        )
    return out


_ANCHOR_PCTS: dict[str, tuple[float, float]] = _anchor_schedule()

_GRID_PCTS: tuple[float, ...] = (50, 60, 70, 80, 90, 95, 99)


def _load_env() -> None:
    if not os.environ.get("DATABASE_URL"):
        load_dotenv(ROOT_DIR / ".env")
        load_dotenv(ROOT_DIR / ".env.prod")


async def _load_bars(dsn: str, root: str, start_epoch: int, end_epoch: int):
    """Front-month bars for the root in [start, end] via the repository."""
    from booksmart.core.database import get_pg_session, init_postgres
    from booksmart.feeds.bars.repository import BarRepository

    await init_postgres(dsn)
    repo = BarRepository(session_factory=get_pg_session)
    instrument = await repo.resolve_front_month_instrument(
        root, start_epoch, end_epoch
    )
    bars = await repo.load_front_month_range(root, start_epoch, end_epoch)
    return instrument, bars


async def _max_root_epoch(dsn: str, root: str) -> int:
    """Max minute_bars marker epoch across the root's contracts (read-only)."""
    from sqlalchemy import func, select

    from booksmart.core.database import get_pg_session, init_postgres
    from booksmart.feeds.bars.repository import MinuteBarModel

    await init_postgres(dsn)
    stmt = select(func.max(MinuteBarModel.timestamp)).where(
        MinuteBarModel.instrument.like(f"{root}%")
    )
    async with get_pg_session() as session:
        result = await session.execute(stmt)
        ts = result.scalar_one_or_none()
    if ts is None:
        raise SystemExit(f"ERROR: no {root} rows in minute_bars")
    return int(ts.timestamp())


def _dedup_sorted(bars) -> list[tuple[int, float, float, float]]:
    """Dedup by epoch (last wins), ascending: (epoch, high, low, close)."""
    by_epoch: dict[int, tuple[float, float, float]] = {}
    for bar in bars:
        by_epoch[int(bar.epoch)] = (
            float(bar.high),
            float(bar.low),
            float(bar.close),
        )
    return [(e, hi, lo, c) for e, (hi, lo, c) in sorted(by_epoch.items())]


def _sparse_tables(highs: np.ndarray, lows: np.ndarray):
    """Sparse-table RMQ levels for windowed max(high) / min(low) queries."""
    st_high = [highs]
    st_low = [lows]
    j = 1
    while (1 << j) <= len(highs):
        half = 1 << (j - 1)
        ph, pl = st_high[-1], st_low[-1]
        st_high.append(np.maximum(ph[: len(ph) - half], ph[half:]))
        st_low.append(np.minimum(pl[: len(pl) - half], pl[half:]))
        j += 1
    return st_high, st_low


def _span_ranges(
    l_idx: np.ndarray, r_idx: np.ndarray, st_high, st_low
) -> np.ndarray:
    """max(high) - min(low) over inclusive index spans [l_idx, r_idx]."""
    length = r_idx - l_idx + 1
    k = np.floor(np.log2(length)).astype(np.int64)
    span_max = np.empty(len(l_idx))
    span_min = np.empty(len(l_idx))
    for kk in np.unique(k):
        mask = k == kk
        a = l_idx[mask]
        b = r_idx[mask] - (1 << int(kk)) + 1
        span_max[mask] = np.maximum(st_high[kk][a], st_high[kk][b])
        span_min[mask] = np.minimum(st_low[kk][a], st_low[kk][b])
    return span_max - span_min


def _pct_rank(sorted_vals: np.ndarray, value: float) -> float:
    """Empirical percentile rank: share of samples <= value, in percent."""
    return float(
        np.searchsorted(sorted_vals, value, side="right") / len(sorted_vals) * 100.0
    )


def _share_below(sorted_vals: np.ndarray, value: float) -> float:
    """Share of samples strictly < value (classifier '<' convention)."""
    return float(np.searchsorted(sorted_vals, value, side="left") / len(sorted_vals))


def analyze(rows: list[tuple[int, float, float, float]], root: str) -> dict:
    epochs = np.array([r[0] for r in rows], dtype=np.int64)
    highs = np.array([r[1] for r in rows])
    lows = np.array([r[2] for r in rows])
    closes = np.array([r[3] for r in rows])
    st_high, st_low = _sparse_tables(highs, lows)
    # Rung validation only applies to GC: the imported threshold modules hold
    # the GC-calibrated defaults; ES/NQ seeds live in their product templates.
    validate_rungs = root == "GC"

    windows: dict[str, dict] = {}
    anomalies: list[str] = []
    for name, seconds in _WINDOW_SECONDS.items():
        anchor_epochs = epochs - seconds
        pos = np.searchsorted(epochs, anchor_epochs)
        valid = (pos < len(epochs)) & (
            epochs[np.minimum(pos, len(epochs) - 1)] == anchor_epochs
        )
        r_idx = np.nonzero(valid)[0]
        l_idx = pos[valid]
        disp = np.abs(closes[r_idx] - closes[l_idx])
        rng = _span_ranges(l_idx, r_idx, st_high, st_low)
        n = len(disp)
        if n == 0:
            windows[name] = {"seconds": seconds, "n_samples": 0}
            anomalies.append(f"{name}: zero matched-anchor samples")
            continue

        disp_sorted = np.sort(disp)
        rng_sorted = np.sort(rng)
        d_anchor, t_anchor = _ANCHOR_PCTS[name]
        pcts = sorted(set(_GRID_PCTS) | {d_anchor, t_anchor})

        disp_at = {
            f"p{p:g}": round(float(np.percentile(disp_sorted, p, method="linear")), 4)
            for p in pcts
        }
        rng_at = {
            f"p{p:g}": round(float(np.percentile(rng_sorted, p, method="linear")), 4)
            for p in pcts
        }

        # Sanity: monotone in percentile; range >= displacement at same pct.
        d_vals = [disp_at[f"p{p:g}"] for p in pcts]
        r_vals = [rng_at[f"p{p:g}"] for p in pcts]
        if any(b < a for a, b in zip(d_vals, d_vals[1:], strict=False)):
            anomalies.append(f"{name}: displacement percentiles not monotone")
        if any(b < a for a, b in zip(r_vals, r_vals[1:], strict=False)):
            anomalies.append(f"{name}: range percentiles not monotone")
        if any(rv < dv for dv, rv in zip(d_vals, r_vals, strict=True)):
            anomalies.append(f"{name}: range < displacement at same percentile")

        entry: dict = {
            "seconds": seconds,
            "n_samples": n,
            "displacement": {
                "anchor_percentiles": {
                    f"p{d_anchor:g}": disp_at[f"p{d_anchor:g}"],
                    f"p{t_anchor:g}": disp_at[f"p{t_anchor:g}"],
                },
                "grid": {f"p{p:g}": disp_at[f"p{p:g}"] for p in _GRID_PCTS},
            },
            "range": {
                "anchor_percentiles": {
                    f"p{d_anchor:g}": rng_at[f"p{d_anchor:g}"],
                    f"p{t_anchor:g}": rng_at[f"p{t_anchor:g}"],
                },
                "grid": {f"p{p:g}": rng_at[f"p{p:g}"] for p in _GRID_PCTS},
            },
        }

        if validate_rungs:
            drift = PRICE_REGIME_THRESHOLDS[name]["drift"]
            trend = PRICE_REGIME_THRESHOLDS[name]["trend"]
            elevated = VOL_REGIME_THRESHOLDS[name]["elevated"]
            expanded = VOL_REGIME_THRESHOLDS[name]["expanded"]

            # Implied label shares under classifier conventions:
            # |ret| < drift = BALANCED; drift <= |ret| < trend = DRIFT;
            # >= trend = TRENDING. range < elevated = QUIET; elevated <=
            # range < expanded = ELEVATED; >= expanded = EXPANDED.
            bal = _share_below(disp_sorted, drift)
            bal_or_drift = _share_below(disp_sorted, trend)
            quiet = _share_below(rng_sorted, elevated)
            quiet_or_elev = _share_below(rng_sorted, expanded)

            entry["current_price_rungs"] = {"drift": drift, "trend": trend}
            entry["price_rung_pct_rank"] = {
                "drift": round(_pct_rank(disp_sorted, drift), 2),
                "trend": round(_pct_rank(disp_sorted, trend), 2),
            }
            entry["current_vol_rungs"] = {
                "elevated": elevated,
                "expanded": expanded,
            }
            entry["vol_rung_pct_rank"] = {
                "elevated": round(_pct_rank(rng_sorted, elevated), 2),
                "expanded": round(_pct_rank(rng_sorted, expanded), 2),
            }
            entry["implied_label_freq"] = {
                "price": {
                    "BALANCED": round(bal, 4),
                    "DRIFT": round(bal_or_drift - bal, 4),
                    "TRENDING": round(1.0 - bal_or_drift, 4),
                },
                "vol": {
                    "QUIET": round(quiet, 4),
                    "ELEVATED": round(quiet_or_elev - quiet, 4),
                    "EXPANDED": round(1.0 - quiet_or_elev, 4),
                },
            }

        windows[name] = entry
    return {"windows": windows, "anomalies": anomalies}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="GC", help="instrument root (GC/ES/NQ)")
    parser.add_argument(
        "--lookback-days", type=int, default=60, help="CDF window length"
    )
    args = parser.parse_args()
    root = args.root.upper()

    _load_env()
    dsn = os.environ.get("DATABASE_URL")
    if not dsn or not dsn.startswith("postgresql+asyncpg://"):
        print("ERROR: DATABASE_URL missing or not postgresql+asyncpg://")
        return 1

    end_epoch = asyncio.run(_max_root_epoch(dsn, root))
    start_epoch = end_epoch - args.lookback_days * 86400
    instrument, bars = asyncio.run(_load_bars(dsn, root, start_epoch, end_epoch))
    rows = _dedup_sorted(bars)
    if not rows:
        print("ERROR: no front-month bars loaded")
        return 1

    analysis = analyze(rows, root)
    out_path = Path(__file__).with_name(f"{root.lower()}_regime_cdf.json")
    result = {
        "meta": {
            # Dated by construction. These files are not read at runtime — they are
            # the recorded provenance for ladder rungs and for the H3 entry-distance
            # gates in products/{gc,es,nq}.py, which cite them by filename. A run
            # that produced no date left the next reader unable to tell a current
            # calibration from a superseded one.
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "instrument_root": root,
            "front_month_contract": instrument,
            "roll_handling": (
                "single volume-resolved contract over the whole window "
                "(BarRepository.load_front_month_range); no stitching"
            ),
            "window_start_utc": datetime.fromtimestamp(
                start_epoch, tz=timezone.utc
            ).isoformat(),
            "window_end_utc": datetime.fromtimestamp(
                end_epoch, tz=timezone.utc
            ).isoformat(),
            "first_bar_utc": datetime.fromtimestamp(
                rows[0][0], tz=timezone.utc
            ).isoformat(),
            "last_bar_utc": datetime.fromtimestamp(
                rows[-1][0], tz=timezone.utc
            ).isoformat(),
            "lookback_days": args.lookback_days,
            "bar_count": len(rows),
        },
        **analysis,
    }
    out_path.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
