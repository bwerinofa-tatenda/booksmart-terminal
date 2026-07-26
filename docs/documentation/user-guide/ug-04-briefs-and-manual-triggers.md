# Section 4 — Briefs and Manual Triggers

Briefs are AI-generated narratives that contextualise the upcoming or current trading window. This section explains the three ways briefs are produced and how to force one on demand.

---

## 4.1 Pre-Killzone Briefs (Automatic)

### What they are

A market brief generated 300 seconds (5 minutes) before each killzone starts. The intent is to land the brief in the **Briefs** thread before price discovery begins, so by the time the killzone opens you've already read the AI's framing.

### How they fire

APScheduler date jobs registered per-killzone, with `lead_seconds=300`. The schedule is rebuilt:
- At BookSmart startup (next 24 hours of killzones).
- Daily at 00:01 UTC (rolls the 24-hour window forward, refreshing for any DST transition).

There are 12 killzones per UTC day. In practice 4–6 fire during operator-watched hours; the rest land overnight.

### How to read

Each brief is prefixed `GOLD MARKET BRIEF` and follows a narrative structure: macro framing, positioning, key levels, calendar context, directional bias. Read for the *reasoning*, not the conclusion — a brief that explains its logic well even with a wrong final call is more useful than a confidently-wrong brief.

### Pro Tip

If a brief is missing for a killzone you expected, three possibilities: (a) the AI provider failed and the brief was lost (no automatic retry) — drop a manual trigger (§4.3); (b) the killzone schedule was rebuilt mid-cycle and the date job was wiped before re-registration; (c) the operator disabled brief generation entirely. Check the **Monitoring** thread for AI provider errors first.

---

## 4.2 Weekly Recap Brief (Automatic)

### What it is

A summary of the week's daily briefs and the week's macro trajectory. Posted Friday late afternoon UTC.

### How it fires

Cron jobs `weekly_brief_dst` (Friday 18:45 UTC during US-Eastern DST) and `weekly_brief_std` (Friday 19:45 UTC otherwise). The job self-gates on DST state, so only one of the two pair fires per week.

The function reads the week's daily briefs from SQLite (`get_briefs_for_week(monday, friday)`), excludes any prior weekly brief, and asks the AI orchestrator's `generate_weekly_brief` path to produce a recap.

### Pro Tip

Read the weekly recap on Friday evening or Saturday morning before you plan the next week's trading. It's the closest BookSmart comes to a "review" — it'll often surface patterns across the week that you missed in real time (a recurring failure mode at a specific level, an indicator that consistently led directional moves).

---

## 4.3 Manual Trigger (On Demand)

### What it is

A way to force a brief at any time, without waiting for the next scheduled killzone. The mechanism is **file-based**, not Telegram-based — it's deliberately crude so any shell, cron job, or operator script can trigger it without authenticating to a bot.

### How to fire one

Create a file at:

```
{DATA_ROOT}/runtime_triggers/brief_now.txt
```

The default `DATA_ROOT` is `D:/booksmart-data` on bare-metal and `/app/data` inside the booksmart Docker container. The trigger directory is auto-created at startup if it doesn't exist.

Optionally write a one-line reason into the file (used as the trigger reason in logs and the brief's metadata, max 160 chars after whitespace normalisation):

```
Investigating sudden VPIN spike at 14:22
```

The `manual_brief_trigger_loop` task polls the file every 2 seconds (configurable via `MANUAL_BRIEF_TRIGGER_POLL_SECONDS`). When the file is detected:

1. Contents are read into a `trigger_reason` string.
2. The file is **deleted** immediately.
3. `generate_market_brief(killzone_name="MANUAL", trigger_source=f"manual_file:{reason}")` runs.
4. On success, the brief broadcasts to the **Briefs** thread.

A single `asyncio.Lock` (`brief_generation_lock`) serialises all brief generation, so a manual trigger that arrives during a pre-killzone brief simply waits its turn.

### How the operator typically wires it

A few common patterns:

- **From the host shell** (PowerShell):
  ```powershell
  "Investigating sudden VPIN spike" | Set-Content "D:/booksmart-data/runtime_triggers/brief_now.txt"
  ```

- **Inside the booksmart container**:
  ```bash
  docker compose exec booksmart sh -c 'echo "test brief" > /app/data/runtime_triggers/brief_now.txt'
  ```

- **From a phone** (Telegram bot extension): currently no Telegram input handler triggers a brief. If this becomes a frequent need, ask the operator to add an input handler to the Briefs thread.

### Disabling

Set `MANUAL_BRIEF_TRIGGER_ENABLED=false` (or `0`, `off`, `no`) in `.env` to stop the polling loop entirely.

### Pro Tip

If your manual trigger doesn't produce a brief within ~30 seconds:

1. Check the file was deleted (yes → the loop consumed it; no → polling is disabled or the path is wrong).
2. Check the **Monitoring** thread for AI provider errors.
3. Check the BookSmart logs for `"Market brief generation returned None"` — that means the AI returned no content. Re-create the trigger file to retry.

---

## 4.4 What Briefs Don't Do

Briefs are **not** signals. They don't include entry, stop loss, or target levels. They are macro / regime / positioning narratives that explain the *backdrop* against which signals will be generated.

If you're looking for "what to trade right now", read the **Signals** thread (§2.1). If you're looking for "what's the market actually doing and why", read the **Briefs** thread.

A brief that produces a strong directional bias does not guarantee a signal in that direction will fire — the AI signal stage runs through a separate micro confirmation against live order flow, and can return `NO_SIGNAL` even when the macro context is strongly directional.

### Pro Tip

When the brief direction and the next signal direction disagree, the disagreement is itself a signal. Either: (a) the macro picture has changed in the few minutes since the brief was generated, or (b) live microstructure is contradicting the macro thesis. Both are useful information — read the macro brief embedded in the signal card to see which the AI thinks it is.
