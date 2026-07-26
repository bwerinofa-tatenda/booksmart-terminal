# Section 1 — Getting Started

## 1.1 What Is BookSmart?

### What it is

BookSmart is a real-time trading intelligence engine built for gold futures (GC on COMEX). It ingests order-flow data from the Rithmic exchange, runs a suite of indicators (absorption, delta, VPIN, liquidity heatmap, buy/sell programs, hedging pressure), watches options activity for unusual flow, and feeds the synthesised picture into a two-stage AI pipeline that produces market briefs and trade signals.

**All output is delivered to a single Telegram supergroup**, partitioned across fourteen topic threads. There is no dashboard you log into. Open Telegram, find the BookSmart supergroup, and you will see live data flowing into the appropriate threads.

### How to use it

1. Make sure you have access to the BookSmart Telegram supergroup. Ask the operator if you don't.
2. In Telegram, expand the BookSmart group's **Topics** view. You will see fourteen threads listed by name (Signals, UOA, Briefs, Liquidity, VPIN, Delta, Buy/Sell, Hedging, Spoofing, Large Trades, Absorption, Key Levels, News, Monitoring).
3. Pick the threads you care about and either subscribe (notifications on) or scan them periodically. Section 2 explains what each thread carries and how often.

### Pro Tip

BookSmart is a **confluence tool**, not a signal machine. The strongest setups are the ones where multiple threads tell the same story: a bullish signal in **Signals**, a buy program in **Buy/Sell** with high conviction, **VPIN** elevated, and **Hedging** showing a bullish dealer-positioning regime. One thread alone is noise; three threads in agreement is a setup.

---

## 1.2 What's Required

### What it is

The runtime runs server-side. As a user, all you need is Telegram on a phone or desktop and an invite to the supergroup.

The operator side requires Docker, Rithmic credentials, AI provider API keys, and a Telegram bot token — see the Developer Manual Sections 34 and 36 for setup. You don't need any of that to receive output.

### How to use it

- **Telegram client.** Any modern version (mobile, desktop, web). Topics view is required to navigate threads cleanly — older mobile clients without topics support will dump everything into one feed.
- **Notifications.** Enable per-thread notification preferences for the threads you care most about (typically Signals, UOA, Briefs, Monitoring) and silence the rest. The thread-level controls live in the long-press menu in mobile or the bell icon on desktop.

### Pro Tip

Don't subscribe to **all** threads with sound on. The snapshot threads (Liquidity, VPIN, Delta, Hedging) post on a schedule (5–60 minute cadence — see §1.3) and will spam your phone if every message pings. Pick **Signals**, **UOA**, **Briefs**, and **Monitoring** for sound; check the snapshot threads on demand when you're working.

---

## 1.3 The Three Cadences You'll See

### What it is

BookSmart's output runs at three different cadences depending on the thread:

1. **Event-driven, immediate.** Signals, UOA alerts, large trades, buy/sell programs, absorption events, spoofing/stacking/pulling events. These post when the event happens; nothing waits.
2. **Scheduled snapshot.** Liquidity, VPIN, Delta, Hedging. These post a periodic snapshot. The cadence speeds up inside an active killzone (the high-probability windows defined in Developer Manual Section 20) and slows down outside.
3. **Briefs and infrastructure.** Pre-killzone briefs (300s before each killzone), weekly briefs (Friday late afternoon UTC), breaking news (after CME close), monitoring heartbeats, weekly macro release schedule (Mondays).

| Thread | Cadence in killzone | Cadence outside killzone |
|---|---|---|
| Signals | Up to once / minute (event-driven, gated by AI policy) | None — disabled outside killzones |
| UOA | Real-time on detection | Real-time on detection |
| Buy/Sell | Real-time on detection (≥ 0.8 confidence) | Real-time on detection |
| Large Trades | Real-time on every trade ≥ size filter | Real-time on every trade ≥ size filter |
| Absorption | Real-time on detection | Real-time on detection |
| Spoofing | Real-time on SPOOF/STACKING/PULLING | Real-time on SPOOF/STACKING/PULLING |
| VPIN alerts | Real-time on threshold cross | Real-time on threshold cross |
| Liquidity + Key Levels | every 5 min | every 30 min |
| VPIN snapshot | every 10 min | every 30 min |
| Delta snapshot | every 5 min | every 30 min |
| Hedging snapshot | every 10 min | every 60 min |
| Briefs | At killzone-start − 3 min, on weekly schedule, on demand | Same |
| News | After CME futures close (DST-aware) | Mondays at 00:10 UTC for the week |
| Monitoring | Heartbeat every minute | Heartbeat every minute |

### How to use it

The cadence model means signal-direction conviction builds across multiple threads over time:

- A morning Liquidity snapshot showing thick bids at $2,310 → mark that level mentally.
- A pre-NY1 Brief calling for a directional setup → load context.
- An NY2 Signal LONG with entry near $2,312 → execute against the level you already mapped.
- A subsequent Hedging snapshot showing dealers short gamma above $2,315 → expect choppy continuation.

This is what "confluence" means in practice — using the slow-cadence threads to build a mental map and the fast-cadence threads to time entries.

### Pro Tip

When you first open Telegram in the morning, scroll the **Briefs** thread first (the most recent pre-killzone or weekly brief). Then look at the **Liquidity** + **Key Levels** snapshots from the last hour, then **Hedging**. That gives you the macro frame in under a minute. Only then start watching live signals.

---

## 1.4 If You're Confused By Anything

- Section 2 — Thread Reference: what every thread shows and how to read it.
- Section 3 — Runtime Inputs: how to change filters from your phone (Large Trades, Liquidity, Key Levels).
- Section 4 — Briefs and Manual Triggers: how briefs are scheduled and how to force one on demand.
- Section 5 — Indicator Interpretation: confluence patterns, conflict resolution, killzone-specific weighting (the dashboard-agnostic content from the legacy guide is preserved at `legacy-frontend/ug-13-indicator-interpretation-guide.md`).
