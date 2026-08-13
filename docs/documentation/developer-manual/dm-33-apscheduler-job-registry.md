# Section 33 — APScheduler Job Registry

> **Scope:** All scheduled jobs in the runtime, the `Scheduler` wrapper, the date-job pattern used for pre-killzone briefs, the DST-aware twin-cron pattern, and how each job handles failure.

---

## 33.1 Scheduler Configuration

**File:** `src/booksmart/core/scheduler.py` (`Scheduler` wrapper), `src/booksmart/main.py` (job registration)

BookSmart uses APScheduler 3.x with `AsyncIOScheduler` so jobs execute as asyncio coroutines on the same event loop as the rest of the system. The `Scheduler` wrapper in `core/scheduler.py` exposes three registration methods:

- `add_cron_job(func, *, hour, minute, day_of_week=None, job_id, **kwargs)`
- `add_interval_job(func, *, minutes|seconds, job_id, **kwargs)`
- `add_date_job(func, *, run_date, job_id, args=None, **kwargs)`

The wrapper also provides `remove_jobs_with_prefix(prefix)`, used by the pre-killzone brief rebuild logic to clear stale future jobs before re-registering.

`scheduler.start()` runs at `main.py` stage 14 (after every job has been registered). `scheduler.shutdown()` runs in the graceful shutdown path. All cron times are **UTC** unless documented otherwise.

---

## 33.2 Registered Jobs

The full job table as wired in `src/booksmart/main.py`:

### 33.2.1 Daily / weekly cron jobs

| Job ID | Trigger | Function | Notes |
|---|---|---|---|
| `calendar_daily` | Cron `00:05 UTC` daily | `EconomicCalendar.daily_refresh` | Re-fetches Forex Factory XML; populates events for the day |
| `weekly_macro_schedule` | Cron Mon `00:10 UTC` | `publish_weekly_macro_schedule` | Posts the next 7 days of high-impact USD/EUR/GBP/JPY events to the News thread (capped at 10, with a "+N more" line when truncated) |
| `pre_killzone_brief_rebuild` | Cron `00:01 UTC` daily | `schedule_pre_killzone_briefs` | Recomputes the date-job set for the next 24 hours of killzones — see §33.3 |
| `weekly_brief_dst` | Cron Fri `18:45 UTC` | `generate_weekly_brief_scheduled` | Self-gates on `_is_dst_active(now)` |
| `weekly_brief_std` | Cron Fri `19:45 UTC` | `generate_weekly_brief_scheduled` | Twin job for non-DST half of the year |

### 33.2.2 Session-boundary cron pairs (DST + standard)

Each pair is registered with both 21:00/21:05 UTC and 22:00/22:05 UTC variants. The job function inspects `_is_dst_active(now)` and short-circuits if the current time does not match the expected DST/standard hour. This is cleaner than re-registering jobs on each DST transition.

| Pair | Trigger | Function | Purpose |
|---|---|---|---|
| `breaking_news_dst` / `breaking_news_std` | `21:00` / `22:00` UTC | `fetch_breaking_news_scheduled` | Fetches breaking news after CME futures close; posts headlines to News thread |
| `vpin_reset_dst` / `vpin_reset_std` | `21:00` / `22:00` UTC | `reset_vpin_session` | Calls `vpin.reset_session()` at session boundary |
| `delta_reset_dst` / `delta_reset_std` | `21:00` / `22:00` UTC | `reset_delta_session` | Calls `delta.reset_session()` (resets session CVD) |
| `uoa_eod_dst` / `uoa_eod_std` | `21:05` / `22:05` UTC | `record_uoa_daily_volumes` | Records UOA session volumes into `ADVFetcher` for the rolling 5-day baseline; resets the detector |

### 33.2.3 Pre-killzone brief date jobs (dynamic)

| Job ID pattern | Trigger | Function | Notes |
|---|---|---|---|
| `pre_killzone_brief_<KZ>_<YYYYMMDDHHMM>` | One-shot date job at `killzone_start - 300s` | `generate_pre_killzone_brief(killzone_name, killzone_start_iso)` | Registered dynamically; see §33.3 |

### 33.2.4 Options polling (conditional)

| Job ID | Trigger | Function | Condition |
|---|---|---|---|
| `options_fetch` | Interval, every `OptionsEngineConfig.fetch_interval_min` minutes: `OPTIONS_FETCH_INTERVAL_MIN` beats the analysis template's `options_engine.fetch_interval_min`, which beats the field default of 20 (the ES and NQ templates pin 10) | `OptionsEngine.run` | Only registered when `options_feed.is_streaming() == False`, which is the CBOE polling path. Streaming feeds (NATS) are driven by `options.run_stream()` instead, an asyncio task created at startup, **not** an APScheduler job. |

---

## 33.3 Pre-Killzone Brief Date-Job Pattern

**Files:** `src/booksmart/briefs/scheduling.py`, `src/booksmart/killzones/scheduler.py:get_pre_killzone_brief_runs`

Pre-killzone briefs are not driven by a polling loop. Instead, `rebuild_pre_killzone_brief_jobs()` computes every killzone start within the next 24 hours, subtracts a `lead_seconds=300` offset, and registers an APScheduler **date job** for each one. Job IDs follow the pattern `pre_killzone_brief_<KZ>_<YYYYMMDDHHMM>` and are namespaced under the prefix `pre_killzone_brief_`.

The rebuild runs in two places:
1. **At startup**, immediately after `scheduler.start()` (`main.py:1142`).
2. **Daily** at 00:01 UTC via the `pre_killzone_brief_rebuild` cron job (`main.py:736-741`).

Each rebuild begins with `scheduler.remove_jobs_with_prefix(PRE_KILLZONE_BRIEF_JOB_PREFIX)` so previously scheduled jobs (which may have been computed against stale DST state) are wiped before fresh ones are registered.

**Why date jobs instead of a polling loop?** The previous design used `pre_killzone_brief_loop()` polling every 30 seconds with a `_generated_briefs` deduplication set. The date-job design is cleaner because:
- APScheduler tracks each future job individually; failures are logged per-job and do not affect the next.
- Process restarts that happen mid-day rebuild on startup, so no killzone is missed.
- The `lead_seconds` parameter is centralised, not scattered across loop sleep intervals.

**Warning:** Date jobs do not survive process restart by themselves \u2014 APScheduler is configured with the in-memory job store. The startup `schedule_pre_killzone_briefs()` call exists specifically to repopulate them. If you change the scheduler to a persistent job store (Redis, SQLAlchemy), you must also remove the startup call to avoid double-registration.

---

## 33.4 What Drives Signal and Snapshot Cadences (Not APScheduler)

Several cadenced behaviours are **not** APScheduler jobs even though they run on a schedule. Watch this when reading `main.py`:

| Behaviour | Driver | Location |
|---|---|---|
| AI signal generation | `signal_generation_loop()` polls every 60s, dispatches via `SignalLoopPolicy.evaluate()` | `main.py:960-1033`, `signals/policy.py` |
| Liquidity snapshots | `liquidity_snapshot_loop()` (5/30 min cadence) | `main.py:849-884` |
| VPIN snapshots | `vpin_snapshot_loop()` (10/30 min cadence) | `main.py:886-904` |
| Delta snapshots | `delta_snapshot_loop()` (5/30 min cadence) | `main.py:906-929` |
| Hedging snapshots | `hedging_snapshot_loop()` (10/60 min cadence) | `main.py:931-954` |
| Killzone activation events | `killzone_monitor()` polls every 10s | `main.py:1036-1089` |
| Manual brief trigger | `manual_brief_trigger_loop()` polls a file every 2s | `main.py:539-556` |
| Monitoring heartbeat | `MonitoringService.run_loop()` runs on its own cadence | `monitoring/service.py` |

These are long-running asyncio tasks, not scheduler jobs. They co-exist with APScheduler on the same event loop.

---

## 33.5 Failure Isolation

Every cron / interval / date job runs the work inside a `try / except Exception` block within the job function itself. Exceptions are logged with full stack trace; the scheduler continues to fire subsequent jobs. There is no automatic retry, no exponential backoff, and no circuit breaker \u2014 a persistently failing job will continue to fire on its scheduled cadence and continue to log the same exception.

APScheduler's `coalesce=True` (the default in our `Scheduler` wrapper) prevents multiple instances of the same job from queuing up if previous runs are slow \u2014 a brief generation taking 45 seconds will not trigger a second generation attempt at the 60-second mark.

`misfire_grace_time` defaults to APScheduler's library default (`None` \u2014 unlimited within the next firing). For most BookSmart jobs this is acceptable because the work is idempotent (`calendar.daily_refresh`, `vpin.reset_session`) or self-gating on the wall clock (`record_uoa_daily_volumes` checks `now.hour` before doing work). If you add a job that is **not** idempotent, consider passing an explicit `misfire_grace_time` so a paused-and-resumed scheduler does not double-execute.
