# Section 6 — The CVD Chart

## 6.1 Cumulative Volume Delta (CVD) — What It Measures

### What it is
The **CVD Chart** (Cumulative Volume Delta) sits directly below the price chart in the bottom-left of the central view. CVD tracks the running sum of buyer-initiated volume minus seller-initiated volume across every trade in the session.

A rising CVD means buy flow is dominant. A falling CVD means sell flow is dominant. CVD is direction-agnostic — it does not predict price, it measures what is actually happening at the tape level.

### How to use it
The CVD line updates on every trade, in sync with the price chart. Because the time axis is shared, you can visually align CVD movements with price movements:
- **CVD and price rising together** → confirmed buying; sustainable upward move
- **CVD rising but price flat/falling** → buying absorption; sellers defending
- **CVD falling but price flat/rising** → selling absorption; buyers defending
- **CVD and price falling together** → confirmed selling

### Pro Tip
The CVD chart is most valuable for spotting divergences *before* a reversal. If price has made a new session high but CVD has not — the move is not confirmed by volume. That is your warning that the move is exhausted.

---

## 6.2 CVD Divergences — Reading the Signal

### What it is
A **CVD divergence** is when price and CVD move in opposite directions. This is a classic microstructure signal that precedes many short-term reversals. Positive divergence (price makes new low, CVD does not) suggests the sell-off is losing momentum. Negative divergence (price makes new high, CVD does not) suggests the up-move is weakening.

### How to use it
Watch the relationship between the two charts simultaneously:
1. **Negative divergence at resistance** — price testing a key level while CVD diverges downward. Add this as a confirmation factor for a short.
2. **Positive divergence at support** — price testing a key level while CVD diverges upward. Add as confirmation for a long.
3. **Confirmed break** — price breaks a level while CVD confirms by making a new extreme. This is a genuine move, not a fake-out.

### Pro Tip
Combine CVD divergence with an absorption marker at the same level. If price is at a key level, CVD is diverging, *and* there is absorption — that's three-factor confluence. These setups have significantly higher probability than any single signal alone.

---

## 6.3 CVD vs Delta vs CVD Chart — Understanding the Difference

### What it is
BookSmart has both a **CVD Chart** (bottom of central view) and a **Delta Panel** (used internally by the AI). Here is the distinction:

- **CVD** — running cumulative sum of delta since session start. Shows trend and divergence over the whole session.
- **Delta** — the volume delta within a specific time window (e.g. 1-minute delta bar). Shows momentum in short bursts.

The CVD Chart visualises the cumulative measure. The Delta data feeds into the AI context engine's multi-timeframe alignment analysis (used for signal generation, not displayed as a separate panel).

### How to use it
Use the CVD chart visually during live trading. The delta analysis is handled automatically by the AI — you do not need to manually calculate delta alignment.

### Pro Tip
After a strong directional move, watch whether CVD re-tests its prior extreme or pulls back. A CVD that holds its new extreme as price consolidates is a sign of genuine repositioning — a second leg is likely.
