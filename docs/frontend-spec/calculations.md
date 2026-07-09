# BookSmart — Calculations & Formulas (Spec Transcription)

These are the exact calculations defined in the spec.
How you implement them in code is YOUR decision.

---

## CVD Delta Bar — Direction and Height

Input fields: `buy_volume`, `sell_volume` from each timeframe bucket.

```
total_volume = buy_volume + sell_volume
buy_pct  = (buy_volume / total_volume) × 100    → range 0–100
sell_pct = (sell_volume / total_volume) × 100   → range 0–100
```

- If `buy_volume > sell_volume`: bar extends **upward**, height proportional to `buy_pct`
- If `sell_volume > buy_volume`: bar extends **downward**, height proportional to `sell_pct`

The delta y-axis is a fixed range: **−100% (bottom) to +100% (top)**, zero at vertical center.
Gridlines at ±25%, ±50%, ±75%. This axis never auto-scales.

---

## CVD Returns Bar — Direction and Height

Input field: `returns_pct` from each timeframe bucket (e.g. `0.0012` = 0.12%).

- If `returns_pct > 0`: bar extends **upward**
- If `returns_pct < 0`: bar extends **downward**
- Height proportional to `returns_pct` mapped to the returns y-axis scale

The returns y-axis **auto-scales** based on the maximum absolute `returns_pct` across all visible timeframes.
Minimum range: **±0.05%** (i.e. if all values are small, the axis still spans at least ±0.0005).

---

## CVD Delta Bar — Percent Label Placement

- Each delta bar displays the `dominant_pct` value (e.g. "68%") in 10px monospace
- If the bar is tall enough to fit the label inside: label inside bar, `--text-primary`
- If the bar is too short: label just outside the bar's outer end, colored to match the bar

---

## CVD Returns Bar — Percent Label Placement

- Each returns bar displays `returns_pct` (e.g. "+0.12%") in 10px monospace
- Same inside/outside rule as delta bar above

---

## Buy/Sell Program Gauge Fill

The gauge bar has two halves from the center:
- BUY_PROGRAM: fill extends **right** from center, proportional to `confidence` (0–1)
  - A confidence of 0.72 fills 72% of the right half
- SELL_PROGRAM: fill extends **left** from center, proportional to `confidence`
- NEUTRAL: no fill, pin at center

The pin/needle sits at the fill edge (or center if neutral).

---

## SVI Signed Pressure Color

Signed pressure colors are directional:
- Positive signed pressure: `--bullish`
- Negative signed pressure: `--bearish`
- Near zero: `--text-tertiary`

ABSORBING and CHOPPY regimes use `--warning`.

---

## SVI Regime Direction

Derived from `flow_regime`:
- LONG direction: `TRENDING_LONG`, `DRIFT_LONG`
- SHORT direction: `TRENDING_SHORT`, `DRIFT_SHORT`
- Warning / non-directional: `ABSORBING`, `CHOPPY`
- Neutral: `NEUTRAL`, `WARMING_UP`

---

## Hedging Pressure Bar Color Threshold

Same solid-color pattern:
- 0.0–0.4: `--text-tertiary`
- 0.4–0.7: `--warning`
- 0.7–1.0: `--critical`

---

## Absorption Bubble Sizing

- Minimum diameter: **12px**
- Maximum diameter: **40px**
- Scale: **square root** (to prevent extreme volume outliers from dominating)
- Normalize against the maximum volume seen across all currently visible bubbles

---

## Heatmap Band Clustering

Adjacent price levels are clustered into a single band for rendering.
A single cluster band's height = **6px × number of price levels in the cluster**.
The cluster's anchor price = average of the clustered price levels.

---

## Economic Calendar — Future Event Countdown

For events that have not yet occurred, display a live countdown: `HH:MM:SS` remaining.
The countdown derives from: `event_datetime (UTC) - current_time (UTC)`.
Once the event time passes, the countdown disappears and the line/icon becomes 50% opacity.

---

## Large Trade Threshold — Exceptional Size

A trade is "exceptionally large" (displayed bold at 15px instead of 13px) when:
`volume > 3 × current_threshold`

This applies in both the Large Trade Tracker rows and, for visual emphasis, is the same
threshold used to filter which trades appear as Large Trade Markers on the chart.
