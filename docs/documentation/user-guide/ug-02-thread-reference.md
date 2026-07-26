# Section 2 — Thread Reference

This section walks each of the fourteen Telegram threads in turn: what it carries, how often it posts, and how to interpret the messages you see. Threads are listed in approximate priority order for a trader.

---

## 2.1 Signals (thread `4`)

### What it is

AI-generated trade signals for GC. Each message is a structured signal card with direction (LONG / SHORT), entry, stop loss, target(s), confidence, and the AI's reasoning narrative.

### How it fires

A 60-second polling loop runs while a killzone is active. Inside any killzone the loop asks the AI orchestrator (Claude Opus for macro context + DeepSeek for micro confirmation) to produce a signal. Outside killzones, the loop is dormant.

The orchestrator can return `NO_SIGNAL` — when it does, nothing posts to the thread. The next poll runs 60 seconds later.

### How to read a signal

A typical message looks like (the exact format is determined by `format_signal` in `src/booksmart/telegram/formatters.py`):

```
SIGNAL #3 [NY2 — multiplier 1.5×]
LONG GCM6 @ 2312.40
SL  2308.20  (4.2pts / -$420)
TP1 2316.80  (4.4pts / +$440)
TP2 2321.00  (8.6pts / +$860)

Macro brief (Claude): ...
Micro confirmation (DeepSeek): ...
```

Every signal includes the **killzone name** and the killzone's **multiplier** (see Developer Manual §20.5). Signal #N is the slot number for that killzone today — `#1` is the first signal that fired in that window, `#2` the second, etc.

A `SignalUpdated` follow-up posts to the same thread when the signal hits TP, hits SL, or is invalidated by post-generation context (e.g., calendar event, regime shift).

### Pro Tip

Read the **macro brief** before you read the entry/SL/TP. The macro brief is what justifies the trade direction; entry levels are operational details. If the macro reasoning doesn't match what the rest of the threads are showing, the signal is suspect regardless of how clean the levels look.

---

## 2.2 Briefs (thread `3`)

### What it is

AI-generated narrative briefs that contextualise the upcoming or current trading window.

### How it fires

Three ways:

1. **Pre-killzone briefs** — fire automatically 300 seconds (5 minutes) before each killzone starts. Twelve killzones per day means up to twelve briefs per day; in practice 4–6 fire during operator-watched hours.
2. **Weekly recap brief** — fires Friday late afternoon UTC (18:45 DST / 19:45 standard) summarising the week's daily briefs and key macro events.
3. **Manual trigger** — see Section 4. The operator can force a brief at any moment by writing a one-line reason to a runtime trigger file.

Every brief is prefixed `GOLD MARKET BRIEF` followed by the structured narrative.

### How to read a brief

Briefs are intentionally narrative rather than tabular. Skim for:

- **Positioning**: what dealer/option positioning implies for the upcoming window.
- **Macro events**: any high-impact data scheduled during the killzone.
- **Key levels**: support/resistance the AI is anchoring on.
- **Bias**: a directional lean (or "neutral" if regime is unclear).

### Pro Tip

A brief that ends with explicit hedges ("but if X happens…") is more useful than one that makes confident calls. Use the contingency clauses to plan your what-ifs before the killzone opens. If the brief is missing a contingency clause for an obvious risk (e.g., FOMC release in the window), be more cautious.

---

## 2.3 UOA (thread `2`)

### What it is

Unusual options activity detected on GC options. Block trades, volume spikes (relative to ADV), short-dated OTM speculation, and IV skew shifts.

### How it fires

Real-time on detection. The detector inspects every option trade (when streaming data is available) or every options-chain snapshot (when only periodic snapshots are available — "degraded mode"). It compares per-strike volume to a 5-day rolling ADV baseline and emits an alert when the activity exceeds the threshold.

In degraded mode, only volume-spike alerts can be produced — block trades, short-dated OTM, and skew shifts require trade-level data.

### How to read a UOA alert

A typical alert:

```
UOA ALERT - GC
Volume spike on 2330 calls — 4.2× ADV
2,800 contracts traded vs 670 5d ADV
Bias: BULLISH | Conviction: 75%
```

`Bias` is `BULLISH`, `BEARISH`, or `NEUTRAL` based on aggressor side (when known) and option type. `Conviction` is the detector's confidence weight, not a probability — treat it as a relative signal-strength indicator.

### Pro Tip

UOA is most useful as a *forward-looking* read. A volume spike on calls with strike well above spot suggests informed buyers expect a move toward that strike before expiration. Combine with the **Hedging** snapshot — if dealers are short gamma at that strike level, the move is more likely to accelerate.

---

## 2.4 Buy/Sell (thread `1033`)

### What it is

Buy or sell program detections — sustained directional aggressor flow that suggests a single institution is working a large order.

### How it fires

Real-time on detection, **filtered to confidence ≥ 0.8**. Lower-confidence detections do not post.

### How to read

The message includes the program direction (BUY or SELL), confidence, OFI z-score, and detection method. A typical alert:

```
BUY PROGRAM DETECTED
Confidence: 0.87 | Method: OFI z-score
GCM6 @ 2312.50 over the last 4 minutes
```

### Pro Tip

A buy program at a key support level is a high-conviction long setup. A buy program in the middle of a range is noise. Always cross-reference with the most recent **Liquidity** snapshot to know whether the program is trading at a level that matters.

---

## 2.5 VPIN (thread `1035`)

### What it is

Volume-Synchronized Probability of Informed Trading. A rolling estimate of how much of the current flow is informed (toxic) versus random.

### How it fires

Two message types:

1. **Periodic snapshots** every 10 minutes inside a killzone, every 30 minutes outside. Plain text showing current VPIN value, direction (rising/falling/stable), and the bucket completion ratio.
2. **VPIN alerts** in real time when VPIN crosses a threshold (INFO ≥ 0.60, WARNING ≥ 0.75, CRITICAL ≥ 0.85).

### How to read

```
VPIN: 0.72 (WARNING)
Direction: RISING | Buckets: 142
Last update: 14:35 UTC
```

`WARNING` and `CRITICAL` levels suggest informed flow is dominating. The **direction** matters at least as much as the absolute value — VPIN at 0.85 falling for 30 minutes is a different setup than VPIN at 0.85 rising for 30 minutes (the former suggests the move is exhausting, the latter that it has further to run).

### Pro Tip

VPIN below 0.60 is *not* a "no trade" signal — many of the best mean-reversion setups happen in low-VPIN regimes. VPIN at INFO/WARNING **adds conviction** to a directional signal; it is rarely the sole reason to trade.

---

## 2.6 Liquidity (thread `1037`) and Key Levels (thread `2350`)

### What they are

Two views of the same underlying state: the order-book heatmap.

- **Liquidity** thread shows a wide bucketed snapshot of resting liquidity around current price.
- **Key Levels** thread shows the top-N most persistent / most contested price levels with role labels (support, resistance, contested).

### How they fire

Both threads receive a snapshot from the same `liquidity_snapshot_loop`:

- every 5 minutes inside a killzone
- every 30 minutes outside

### How to read

Liquidity buckets are shown with bid (left) / ask (right) sizes around current price. Bucket width is configurable at runtime — see Section 3.

Key Levels show: price, total resting size, the role (S = support, R = resistance, C = contested), and a persistence score:

```
KEY LEVELS (top 5)
  $2316.50  R  size 1280  persistence 0.84
  $2314.00  R  size  920  persistence 0.71
  $2312.00  C  size  860  persistence 0.66
  $2308.50  S  size 1140  persistence 0.79
  $2304.00  S  size  680  persistence 0.62
```

### Pro Tip

A `Contested` level is one where the role keeps flipping between support and resistance. These are the hottest battleground prices and often where the day's range gets defined. If a contested level breaks decisively (large aggressor flow + a buy/sell program in the same direction), the move usually extends.

---

## 2.7 Delta (thread `1041`)

### What it is

Multi-timeframe Cumulative Volume Delta — net buy minus sell aggressor volume across rolling timeframes.

### How it fires

`delta_snapshot_loop` fires every 5 minutes in a killzone, every 30 minutes outside.

### How to read

A typical snapshot shows session CVD plus per-timeframe deltas (5m, 15m, 30m, 60m, etc.) and an alignment label (`ALIGNED_BULLISH`, `ALIGNED_BEARISH`, `MIXED`).

When timeframes align, you have meaningful directional flow. When they conflict (e.g., 5m strongly negative but 60m strongly positive), you're in a pullback or distribution, not a fresh trend.

### Pro Tip

Read CVD direction in the same window as the price move. Price up + CVD up = healthy. Price up + CVD flat or down = the move is being absorbed by sellers (potential reversal).

---

## 2.8 Hedging (thread `1046`)

### What it is

Options hedging-pressure direction — derived from dealer gamma exposure (GEX). Tells you which way dealer hedging flow leans, which can either support or fight the prevailing trend.

### How it fires

`hedging_snapshot_loop` fires every 10 minutes in a killzone, every 60 minutes outside. The underlying state updates whenever the options chain refreshes (every 30 minutes typical), so the snapshot may show the same data twice in a row outside busy hours.

### How to read

```
HEDGING PRESSURE: BULLISH
Score: +0.42
Dealers net long gamma above $2315 → hedging flow stabilises moves
```

`BULLISH` / `BEARISH` / `NEUTRAL` is the regime. Pay attention to where the gamma flip is — that's the price level above which dealer hedging behaviour reverses.

### Pro Tip

Use Hedging as a **regime filter**. In a bullish hedging regime, mean-reversion shorts are higher-risk because dealer flow is buying every dip. In a bearish hedging regime, breakouts to the upside often fail because dealers are forced to sell into rallies. Match your trade style to the regime.

---

## 2.9 Spoofing (thread `1043`)

### What it is

Order-book manipulation events — SPOOF (place + pull), STACKING (multi-level fake walls), PULLING (sudden withdrawal of resting liquidity).

### How it fires

Real-time on detection. Detector lives in `LiquidityHeatmap.on_mbo_event` and fires per-order microstructure events.

### How to read

Each event includes type, side, price, size, and a brief description. SPOOFs are the most actionable single events; STACKING/PULLING events are corroborating signals.

### Pro Tip

A single SPOOF in isolation is noise. Three SPOOFs at the same price within five minutes, in the same direction (e.g., spoofing the bid down) is a strong signal that someone is gaming that level. The next price move is often **opposite** the spoof direction.

---

## 2.10 Large Trades (thread `1039`)

### What it is

Aggressor trades whose size exceeds the runtime-mutable filter `large_trade_min_size` (default 10 contracts).

### How it fires

Real-time on every qualifying trade.

### How to read

Each post is a single trade row: timestamp, price, size, aggressor side. Useful for tape-reading without watching a full chart.

### Runtime control

You can change the size filter from your phone — see Section 3.

### Pro Tip

Cluster the trades you see. Five 15-contract LIFTS in 30 seconds at the same price is not five small trades, it's one larger order being worked. The rate of large trades matters more than any single one.

---

## 2.11 Absorption (thread `1050`)

### What it is

Bid or ask absorption — a price level where aggressor flow is being soaked up by passive resting orders without price moving.

### How it fires

Real-time on detection.

### How to read

```
ABSORPTION (ask) @ $2316.50
1,840 contracts hit the ask in 90s; price held within 1 tick
```

Bid absorption (buyers being absorbed → bearish) and ask absorption (sellers being absorbed → bullish) are the two forms.

### Pro Tip

Absorption at a key level is one of the highest-conviction confluence signals. Combined with a buy/sell program in the absorption direction, it often marks a session high or low.

---

## 2.12 News (thread `2353`)

### What it is

Macro releases and breaking news that affect gold:
- A weekly macro release schedule posted Mondays at 00:10 UTC (next 7 days of high-impact USD, EUR, GBP and JPY events). Each card names the country — Forex Factory titles like "Monetary Policy Statement" are identical across the Fed, ECB, BoE and BoJ, so the country line is what tells them apart.
- Breaking-news headlines posted after CME futures close (21:00 UTC during DST, 22:00 UTC otherwise).

### How to read

The weekly schedule is a list of events with date/time and impact. The breaking-news digest is a flat list of headlines from the operator-configured news sources.

### Pro Tip

Read the weekly schedule on Sunday evening or Monday morning. Mark in your calendar any high-impact release (CPI, FOMC, NFP, retail sales, and the ECB/BoE/BoJ policy decisions) that overlaps a killzone — these are the windows where signal generation is most volatile.

---

## 2.13 Monitoring (thread `1`)

### What it is

System health and infrastructure heartbeats. Not for trading — for the operator.

### How it fires

`MonitoringService` posts a heartbeat each minute (or longer interval, depending on configuration) and ad-hoc CRITICAL/WARNING messages on threshold breaches (bridge disconnect, options feed failure, AI provider failures).

### How to read

A heartbeat looks like:

```
BookSmart Heartbeat
Feed: connected | Bridge: STREAMING | HB RTT: 12ms
Trades: 4,821 | Signals: 3 | Killzone: NY2
Memory: 312MB | Uptime: 6h 24m
```

If the **Bridge** field shows anything other than `STREAMING` (when feed mode is NATS), the data pipeline is degraded. If you see consecutive heartbeats missing entirely, the watchdog process will eventually post an alert from a separate Docker container — that means the main BookSmart process has died.

### Pro Tip

If you don't operate the system, you can mute this thread. If you do, keep notifications on for **CRITICAL** mentions only (Telegram supports keyword-based notification filters).
