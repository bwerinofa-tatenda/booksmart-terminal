# Section 5 — Chart Overlays

## 5.1 Absorption Markers

### What it is
**Absorption** events appear as coloured markers directly on the price chart. An absorption event is detected when a large volume of orders appears at a specific price level and the market fails to move significantly — meaning the volume is being absorbed by a counter-party willing to take the other side at that price. This is one of the most direct signs of institutional defence of a price level.

Green (upward) markers indicate absorption of sell pressure (buyers defending). Red (downward) markers indicate absorption of buy pressure (sellers defending).

### How to use it
Absorption markers are on by default. When you see a cluster of same-direction markers at a single price:
1. Note the price level — this is a defended zone.
2. Check the **CVD chart** for confirmation (CVD should be trending *against* the absorption direction if a reversal is setting up).
3. Check if the level aligns with a **Key Level** line — defended zones at high-OI options strikes carry extra weight.

Toggle absorption markers in **Chart Settings → Absorption**.

### Pro Tip
A single absorption marker is noise. Three or more at the same level within a single killzone is signal. The absorption cluster tells you where smart money wants to be positioned.

---

## 5.2 Liquidity Dynamics Overlay (Spoof / Pull / Stack)

### What it is
The **Liquidity Dynamics** overlay shows three types of order book manipulation detected in real-time:

- **Spoof (◆)** — a large order placed on the book that is quickly cancelled; used to create a false impression of supply or demand
- **Pull (▽)** — existing large orders removed from the book, often ahead of a move in that direction
- **Stack (△)** — multiple large orders placed on the same side at the same level, reinforcing a potential support/resistance

These are small coloured dots plotted at the price and time of detection.

### How to use it
Toggle in **Chart Settings → Dynamics**. Use dot sizes slider to adjust visibility (**Spoof/Pull/Stack Size**).

When you see pulling activity on the bid side followed by a price drop, that is a lead indicator: the sellers removed their protection before pushing. Watch for stacks on the offer being pulled right before a sharp upward move.

### Pro Tip
Spoofs and pulls in isolation are common. The powerful pattern is: spoof placed → spoof pulled → large trade in the opposite direction within 30–60 seconds. When this three-step sequence appears, it indicates a deliberate trap that has been executed.

---

## 5.3 Key Level Lines

### What it is
**Key Level** horizontal lines mark price levels where significant resting volume has accumulated in the order book over time. Unlike single-tick events, key levels are persistent — they represent where the market has shown repeated interest. These are the structural support and resistance zones on the chart.

Lines are colour-coded by type:
- **Blue** — neutral high-volume zone
- **Green** — support (buy-side defence observed)
- **Red** — resistance (sell-side defence observed)

### How to use it
Key level lines appear automatically on the chart as the system processes order book data. Filter them with the **Key Level Min Size** and **Key Level Min Persist** sliders in **Chart Settings** — raise these values to show only the most significant levels.

Hover over any key level line to see its tooltip: total resting volume and persistence score (how many times the level has been refreshed).

### Pro Tip
The highest-conviction key levels are those with both high resting volume AND high persistence score. A level that formed two days ago and has been refreshed multiple times is far more relevant than one that appeared this morning.

---

## 5.4 Economic Calendar Overlay

### What it is
**Economic Calendar** vertical lines mark the time of upcoming and past high-impact economic events (CPI, NFP, FOMC, PPI, etc.) directly on the price chart. This lets you visually correlate price moves with economic releases without leaving the dashboard.

### How to use it
Calendar lines appear as thin vertical dashes at the event's release time. Hover over a line to see the event name, impact level, forecast, and (if already released) the actual value.

Toggle in **Chart Settings → Calendar**.

### Pro Tip
Watch the 30-minute window before a high-impact event. Institutional pre-positioning often appears as absorption events and large trades at key levels before the release. The direction of pre-positioning frequently aligns with the post-release move — and sometimes the move happens even before the data drops.

---

## 5.5 Holiday Lines

### What it is
**Holiday Lines** mark CME market closures and early close days on the chart with a distinct vertical marker. This prevents confusion when price action stops or becomes anomalous due to a holiday.

### How to use it
Toggle in **Chart Settings → Holidays**. On days near a holiday (e.g. Christmas Eve early close at 13:00 ET), the line helps you identify when liquidity drops off.

### Pro Tip
On early-close days, reduce your trade size. The BookSmart AI applies an automatic 0.7× confidence multiplier to signals on these days — be equally cautious manually.
