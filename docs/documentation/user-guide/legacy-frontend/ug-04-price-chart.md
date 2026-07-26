# Section 4 — The Price Chart

## 4.1 Live Price Line

### What it is
The **Price Chart** is the central visual element of BookSmart. It renders every trade that passes through the system as a real-time line chart showing last-traded price. This is the GC futures continuous contract, updated tick-by-tick.

The chart uses Lightweight Charts v5 — a high-performance canvas renderer built for financial data. It handles 50+ updates per second without affecting page performance.

### How to use it
- The price line updates on every trade event.
- **Scroll** left/right with your mouse wheel or trackpad to pan through time.
- **Pinch** or **scroll while holding Ctrl** to zoom in/out on the time axis.
- **Double-click** to reset to the default view (current price, full session visible).

### Pro Tip
The price chart is most useful when you watch it in context with the CVD chart directly below it. A rising price line with a *falling* CVD (cumulative delta) is a divergence — sellers are absorbing the up-move. That divergence often precedes a reversal.

---

## 4.2 Chart Settings

### What it is
The **Chart Settings** popover lets you tune every overlay's visibility and marker sizes. It is accessible via the **gear icon (⚙)** in the top-right corner of the price chart.

### How to use it
Click the **⚙ gear icon** to open the popover. Settings are organised in groups:

**Visibility toggles:**
- **Absorption** — show/hide absorption event markers on the chart
- **Dynamics** — show/hide spoof/pull/stack overlay dots
- **Large Trades** — show/hide large trade circles
- **Calendar** — show/hide economic event vertical lines
- **Key Levels** — show/hide horizontal support/resistance lines
- **Holidays** — show/hide market holiday lines
- **Legend** — show/hide the overlay legend

**Threshold sliders:**
- **Trade Size Filter** — minimum volume for a trade to appear as a large trade marker
- **LTM Min/Max Size** — visual size range of large trade markers
- **Spoof/Pull/Stack Size** — dot size for liquidity dynamics markers
- **Key Level Min Size** — minimum resting volume for a key level to be displayed
- **Key Level Min Persist** — minimum persistence score for key levels

All settings persist to `localStorage` automatically.

### Pro Tip
Start with all overlays on. After a few sessions, identify which overlays you actually reference during a trade. Turn off the rest to reduce visual clutter. Most traders end up with absorption, large trades, and key levels permanently on — and dynamics toggled only during analysis mode.

---

## 4.3 Crosshair and Tooltip

### What it is
Hover over the chart to see the **crosshair** — a pair of lines showing your cursor's exact price and time position. When your crosshair lands on an overlay marker (absorption event, large trade dot, key level line), a **tooltip** appears with details.

### How to use it
Move your mouse over the chart. The crosshair snaps to the nearest data point. Hover directly over a coloured marker to see its tooltip:
- **Absorption marker** tooltip: absorbed volume, direction (bid/ask), price level
- **Large trade dot** tooltip: trade size, side (buy/sell), timestamp
- **Key level line** tooltip: total resting volume, persistence score, level type
- **Economic calendar line** tooltip: event name, impact, forecast vs actual

### Pro Tip
When reviewing a past session on the chart, hover slowly over each absorption cluster. If you see three or more absorption events at the same price level, that level was actively defended — it's a high-probability support or resistance for future sessions.
