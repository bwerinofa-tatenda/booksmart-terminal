# Section 7 — Large Trade Tracker Panel

## 7.1 What the Panel Shows

### What it is
The **Large Trade Tracker** panel is in the bottom-centre of the central view. It displays a real-time feed of trades that exceed the volume threshold set in **Chart Settings → Trade Size Filter**. These are the prints that matter — institutional-sized lots that reveal which direction smart money is executing.

Each row shows:
- **Side** — BUY (green) or SELL (red)
- **Volume** — number of contracts in the trade
- **Price** — execution price
- **Time** — UTC timestamp

### How to use it
Set the **Trade Size Filter** threshold in **Chart Settings** to a level appropriate for the current session. During normal GC hours, 20 contracts is a reasonable starting point. During NY2 (the most active session), raise it to 30 to filter out noise.

Watch the panel in real time. A cluster of large BUY prints at a specific price level, while price is not rising, is a textbook accumulation pattern. A cluster of large SELL prints at a level while price is holding is distribution.

### Pro Tip
The Large Trade Tracker and the price chart show the same data from two different angles. Use the tracker for the real-time tape read — you see the individual prints as they happen. Use the chart markers for the structural view — where do those prints cluster on price?

---

## 7.2 Volume Threshold Filter

### What it is
The **Trade Size Filter** slider in **Chart Settings** controls the minimum contract volume for a trade to appear in the panel and on the chart as a marker. Trades below the threshold are still processed by all indicators — they just do not appear visually.

### How to use it
1. Open **Chart Settings** (⚙ gear icon on the price chart).
2. Adjust the **Trade Size Filter** slider.
3. The panel and chart markers update immediately.

The threshold defaults to 20 contracts. This shows roughly the top 5–10% of trade volume by size for GC.

### Pro Tip
Lower the threshold to 10 during quiet overnight sessions when large trades are genuinely rarer and smaller — you do not want to miss the only significant print of the hour. Raise it to 30–40 during the NY2 session when activity is highest and you need signal from noise.

---

## 7.3 Reading Clusters vs. Single Prints

### What it is
A single large trade is context. A *cluster* of large trades at the same price level is a signal. The difference is whether a single participant is building a position (a cluster on one side) or two participants are crossing at a level (single prints alternating sides).

### How to use it
Watch the panel over 2–5 minutes during a killzone. If you see 4–5 large BUY prints within $1.00 of the same price, that is a participant building a long. If you see alternating buy/sell large prints, that is two-sided flow — no directional edge.

### Pro Tip
Pair the large trade cluster observation with the **VPIN Monitor**. A rising VPIN combined with a cluster of same-direction large trades means informed traders are driving the flow — the probability of a sustained move in that direction is elevated.
