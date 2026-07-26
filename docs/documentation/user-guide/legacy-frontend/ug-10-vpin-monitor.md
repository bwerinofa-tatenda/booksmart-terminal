# Section 10 — VPIN Monitor

## 10.1 What VPIN Measures

### What it is
The **VPIN Monitor** is the second panel in the right sidebar. VPIN (Volume-Synchronized Probability of Informed Trading) is a real-time measure of how informed the current order flow is. A high VPIN means the market is being driven by participants who know something — either they have better information, better algorithms, or both. A low VPIN means flow is random noise.

VPIN ranges from 0 to 1. The panel shows:
- A **progress bar** filling from left to right as VPIN rises
- The **current value** as a percentage
- The **alert level** — normal, INFO, WARNING, or CRITICAL — shown as a coloured indicator
- The **trend direction** — RISING, STABLE, or FALLING arrow

### How to use it
Read VPIN as a backdrop filter. Before taking any trade, check VPIN:
- **Below 0.60** — normal flow; trade with standard sizing
- **0.60–0.75 (INFO)** — elevated toxicity; flow is becoming directional; reduce size slightly
- **0.75–0.85 (WARNING)** — high informed flow; move is probably institutional; only trade *with* the flow
- **Above 0.85 (CRITICAL)** — extreme toxicity; major move likely; either sit out or trade aggressively in the informed direction

### Pro Tip
VPIN above 0.85 during a killzone is a rare event. It happens perhaps 3–5 times per week in GC. When it does, the move that follows is usually the cleanest, fastest trade of the day. Keep your eyes on the dashboard during every killzone so you don't miss these windows.

---

## 10.2 Alert Levels — INFO / WARNING / CRITICAL

### What it is
VPIN threshold crossings trigger visual alerts on the panel:

| Level | Threshold | Colour | Meaning |
|---|---|---|---|
| INFO | 0.60 | Yellow | Flow toxicity elevated |
| WARNING | 0.75 | Orange | High informed probability |
| CRITICAL | 0.85 | Red | Extreme informed flow — volatility event likely |

Alert transitions are also delivered via Telegram to the monitoring thread.

### How to use it
The coloured alert badge on the VPIN panel changes automatically as VPIN crosses thresholds. You do not need to watch the exact number — the colour tells you what action to consider.

- **Yellow** — pay attention; start tracking direction
- **Orange** — directional bias is clear; consider entry in the informed direction
- **Red** — maximum conviction; largest sizing only if risk management supports it

### Pro Tip
VPIN alerts use a 2-minute cooldown between alerts at the same level. If you see a WARNING alert fire, then VPIN pulls back slightly before rising again, you may not get a second WARNING notification — but you should treat the VPIN level itself as still elevated.

---

## 10.3 Direction Arrow — RISING / STABLE / FALLING

### What it is
The **direction arrow** next to the VPIN value shows whether informed flow is increasing or decreasing. RISING means each new bucket is adding more imbalance. FALLING means the flow is normalising.

### How to use it
- **RISING + above 0.75** — the peak of informed activity may not have been reached yet; stay long/short in the flow direction
- **FALLING + above 0.60** — the informed episode is ending; consider taking profits or tightening stops
- **STABLE** — flow imbalance is consistent; the current regime will likely continue

### Pro Tip
A RISING VPIN into a WARNING or CRITICAL level during NY2 is the highest-conviction trade setup BookSmart can identify. This combination means: prime session, informed flow actively increasing, institutional directional activity confirmed. If the Program Gauge and hedging pressure also align, this is a full-conviction entry scenario.

---

## 10.4 Bucket Statistics

### What it is
The VPIN panel also shows **bucket statistics** — how many volume buckets have been completed this session and how long each bucket is taking to fill. Bucket duration reflects market activity: fast-filling buckets mean high trade volume; slow-filling buckets mean thin conditions.

### How to use it
Check bucket duration when VPIN is elevated. If VPIN is 0.80 and buckets are filling in 30 seconds each (fast), that imbalance represents a genuine rush of informed flow. If buckets are filling in 15 minutes each (slow, overnight), a 0.80 VPIN may represent a handful of trades — less meaningful.

### Pro Tip
Bucket duration is an implicit liquidity filter. Treat VPIN readings during thin periods (buckets > 10 minutes) with more caution than the same reading during active sessions (buckets < 2 minutes).
