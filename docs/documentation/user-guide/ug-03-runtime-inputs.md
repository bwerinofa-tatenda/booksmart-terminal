# Section 3 — Runtime Inputs (Filter Adjustment from Telegram)

Three threads accept plain-text messages from operators that mutate runtime filters **without restarting BookSmart**. This section explains exactly what to type and what happens.

---

## 3.1 The Idea

The three threads with operator inputs are:

- **Large Trades** (`1039`) — adjust the minimum trade size that posts.
- **Liquidity** (`1037`) — adjust the bucket width for the Liquidity snapshot.
- **Key Levels** (`2350`) — adjust the bucket width and / or the top-N count for the Key Levels snapshot.

Anyone with write permission to those threads can change the filter. There is no per-user authorisation — the supergroup is a privileged operations surface, and access should be tightened at the group-membership level.

When you send a valid message, the bot replies in-thread with a confirmation. When the message is unparseable, the bot replies with a hint and leaves state unchanged.

---

## 3.2 Large Trades — `large_trade_min_size`

### What it is

A positive integer. Trades whose volume is below this threshold are filtered out before being posted to the Large Trades thread.

### How to set it

In the Large Trades thread, post a message containing **only** a positive integer:

```
15
```

Bot replies:

```
Large trade filter set to 15 contracts.
```

If the input is not parseable, the bot replies:

```
Large trade filter unchanged. Send a positive whole number of contracts.
```

The filter applies immediately to subsequent trades. Already-posted trades are not retroactively removed.

### Pro Tip

If the thread is too noisy during a high-volume session, raise the filter. If you are trying to study tape patterns and the filter is too high, lower it. There is no persistence between BookSmart restarts — the value resets to `TELEGRAM_LARGE_TRADE_MIN_SIZE` (default `10`) on next startup.

---

## 3.3 Liquidity Bucket Width

### What it is

The width (in either dollars or ticks) used by the Liquidity snapshot to aggregate resting size into buckets.

### How to set it

In the Liquidity thread, post one of:

| You type | Interpretation |
|---|---|
| `25` | 25 ticks (bare integer = ticks) |
| `25 ticks` or `25t` | 25 ticks (explicit) |
| `2.5` | 2.5 dollars (presence of `.` triggers dollar parsing) |
| `$2.50` | 2.50 dollars (explicit) |

The dollar interpretation converts to ticks via the instrument's tick size (default 0.10 for GC). So `$2.50` converts to 25 ticks.

Bot replies:

```
Liquidity bucket width set to $2.50 (25 ticks).
```

### Pro Tip

Smaller buckets reveal microstructure (where the heavy bids really sit), bigger buckets reveal macro-zone structure (which side of the level is heavier). Switch between the two during a session — start at $2.50 to map zones, drop to $1.00 when you need to time entries.

---

## 3.4 Key Levels Bin Width and Top-N

### What it is

The Key Levels snapshot has two tunables:

- **Bin width** — the price granularity at which adjacent resting orders are clustered into a single "level".
- **Top-N** — how many key levels to render.

### How to set bin width

Same parser as Liquidity (§3.3). Post a width string in the Key Levels thread:

```
$1.50
```

This propagates into `LiquidityHeatmap.set_cluster_ticks()` so the underlying clustering algorithm uses the new bin size for the **next** snapshot.

### How to set top-N

Post a top-N expression. Three forms are accepted:

| You type | Interpretation |
|---|---|
| `top 7` | 7 levels |
| `Top: 5` | 5 levels |
| `7 levels` | 7 levels |

Bot replies:

```
Key-level snapshot depth set to top 7 levels.
```

If the input parses as both a top-N expression and a width string (rare), the top-N path wins. If neither, the bot replies with a hint and leaves state unchanged.

### Pro Tip

Default is top 5. Raise to 7–10 for a wider context view (you'll see lower-conviction levels). Drop to 3 for a clean "where is the battle being fought" view during the most volatile minutes of NY2.

---

## 3.5 What's *Not* Mutable from Telegram

The following are config-time only — they require an `.env` change and a process restart:

- Killzone times and multipliers.
- AI provider selection and model names.
- Snapshot-loop cadences.
- Thread IDs.
- VPIN thresholds (INFO/WARNING/CRITICAL).
- Buy/sell program confidence threshold (currently hard-coded at 0.8).
- Spoofing detection thresholds.

If you find yourself wanting to mutate one of these from a phone, that's a feature request — file it with the operator.

### Pro Tip

A common mistake is to send the new threshold to the *wrong* thread. Telegram has no autocomplete for thread targeting. Re-check the thread name in the title bar before you hit send. If you accidentally type a number into the Spoofing thread expecting it to change a filter, nothing happens — the bot only listens for inputs in the three threads above.
