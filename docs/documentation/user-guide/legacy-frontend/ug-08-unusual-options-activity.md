# Section 8 — Unusual Options Activity (UOA) Panel

## 8.1 What UOA Means and Why It Matters

### What it is
The **Unusual Options Activity (UOA) Panel** is in the bottom-right of the central view. It surfaces options trades where volume significantly exceeds open interest — a statistical signature of informed positioning. When a large institution expects a move, they often express it through options before the move happens in futures. The UOA panel is your window into that positioning.

Each UOA event shows:
- **Symbol** — the specific option contract (e.g. OGJ6C3300 = April 2026 GC 3300 Call)
- **Type** — CALL or PUT
- **Strike** — the options strike price
- **Volume** — number of contracts traded
- **UOA Score** — how unusual the activity is (higher = more anomalous)
- **Magnitude** — NORMAL, HIGH, or EXTREME

### How to use it
Read UOA events in the context of current price. If price is at $3,250 and you see a large CALL block at the $3,300 strike flagged as EXTREME, that is an institutional bet that price reaches $3,300 before the option expires. This is a directional signal — not a guarantee, but a data point about where smart money is positioned.

### Pro Tip
The most powerful UOA signals are EXTREME magnitude events at out-of-the-money strikes near a round number. These represent conviction bets, not hedges. A standard hedge would be closer to the current price. An OTM EXTREME call block says "we expect a significant move upward."

---

## 8.2 Filter Tabs — ALL / CALLS / PUTS

### What it is
The **filter tabs** at the top of the UOA panel let you view all unusual activity, or focus on just calls or puts. This is useful when you want to assess directional bias — are institutions buying more calls or puts right now?

### How to use it
Click **ALL**, **CALLS**, or **PUTS** to filter the event list. The filter persists in `localStorage` across sessions — your last-used filter is restored on reload.

To assess current positioning bias:
1. Click **CALLS** — note the magnitude and recency of call activity
2. Click **PUTS** — compare
3. If calls are significantly more active and higher magnitude, the market is positioned for upside

### Pro Tip
The **Market Brief** panel's AI analysis includes a UOA summary that does this comparison automatically. Use the filter tabs for real-time monitoring and the brief for a synthesised read at session open.

---

## 8.3 UOA Severity Levels (NORMAL / HIGH / EXTREME)

### What it is
UOA events are classified by severity:

- **NORMAL** — volume exceeds OI by a moderate amount; worth noting
- **HIGH** — statistically significant; institutions taking a meaningful position
- **EXTREME** — rare; very large position relative to existing open interest; highest conviction signal

The severity appears as a coloured badge on each event row.

### How to use it
In practice, only **HIGH** and **EXTREME** events warrant active attention during a live session. NORMAL events are background noise. If you see multiple EXTREME events in the same direction within an hour, that is a strong directional signal that should inform your trade bias.

### Pro Tip
Keep an eye on the UOA panel at the start of the London session (06:30–07:25 UTC). European institutions establish positions at session open, and UOA events in that window tend to be predictive of intraday direction. EXTREME calls during the LON1 killzone frequently front-run a New York session breakout.
