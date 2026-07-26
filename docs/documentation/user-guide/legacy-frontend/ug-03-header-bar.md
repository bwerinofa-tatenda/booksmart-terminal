# Section 3 — Header Bar

## 3.1 Date, Time, and Session Clock

### What it is
The header displays the current date and UTC time in real time. This is the reference clock for all BookSmart events — economic calendar times, killzone windows, and signal timestamps are all in UTC. Knowing the UTC time at a glance eliminates the mental conversion from your local timezone during fast-moving sessions.

### How to use it
The **DateTimeKillzone** widget is on the left side of the header. It shows:
- Current UTC time (updates every second)
- Current date
- Active killzone name (e.g. **NY2**) — displayed as a coloured badge when a killzone is active

When no killzone is active, the badge is absent. When a killzone is active, the badge colour reflects the session (Asia = blue, London = green, New York = orange).

### Pro Tip
The first thing to check when you open the dashboard is whether a killzone is active. If it is, price action has structure — absorption events and large trades during a killzone are more significant than the same events during off-hours.

---

## 3.2 Killzone Status Badge

### What it is
The **killzone badge** in the header shows which named session window is currently active. Killzones are the specific time windows when institutional order flow is most concentrated. There are 12 killzones across the 24-hour GC session, named ASIA1, ASIA2, LON1–LON4, NY1–NY6.

### How to use it
- **Active killzone** — badge shows the zone name (e.g. **NY2**) and the significance multiplier is reflected in indicator weighting.
- **Upcoming killzone** — shown as a countdown timer. Use this to prepare before the session opens.
- **No badge** — off-hours; institutional participation is lower and signals have lower conviction.

### Pro Tip
NY2 (13:40–14:30 UTC) has the highest significance multiplier (1.5×) of all killzones. It overlaps with US afternoon session open and is the most reliable window for clean directional moves. Plan your highest-conviction trades around NY2.

---

## 3.3 Hedging Pressure Widget

### What it is
The **Hedging Pressure** widget in the header shows the current options-derived hedging bias: **BULLISH**, **BEARISH**, or **NEUTRAL**, along with a numerical score (-100 to +100). This is derived from GEX (Gamma Exposure) — it tells you which direction market makers need to hedge their options book, which creates structural price pressure.

### How to use it
The widget displays:
- A directional label (**BULLISH** / **BEARISH** / **NEUTRAL**)
- A score badge — positive is bullish pressure, negative is bearish
- An arrow indicator showing the trend direction (improving / deteriorating)

A **BULLISH** hedging pressure means market makers are net long gamma and must buy futures as price rises (positive feedback). **BEARISH** means they must sell as price falls. Both create momentum extensions. **NEUTRAL** means gamma is balanced — price is near zero gamma, transitions here are volatile.

### Pro Tip
The most powerful trade setups occur when hedging pressure *aligns with* the active program direction (from the **Program Gauge**). A buy program with BULLISH hedging pressure is structurally supported. A buy program with BEARISH hedging pressure is fighting the options market — expect shallower moves and faster reversals.
