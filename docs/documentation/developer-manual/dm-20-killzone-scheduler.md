# Section 20 — Killzone Scheduler

The Killzone Scheduler is the time-awareness backbone of BookSmart. It answers two questions the rest of the system constantly asks: *are we inside a high-probability trading window right now?* and *how much weight should a signal carry given the session we are in?* Everything downstream — the AI orchestrator, the brief scheduler, the UOA signal provider, and the Telegram snapshot loops — depends on this module being correct.

**Source files:**
- `src/booksmart/killzones/scheduler.py` — `KILLZONES`, `KZ_MULTIPLIERS`, `KillzoneScheduler`, `_is_dst_active`, `_parse_time`, `_killzone_datetime_utc`, `get_pre_killzone_brief_runs`
- `src/booksmart/briefs/scheduling.py` — `rebuild_pre_killzone_brief_jobs`, `PRE_KILLZONE_BRIEF_REBUILD_JOB_ID`
- `src/booksmart/core/types.py` — `Killzone` enum, `KillzoneActivated` / `KillzoneDeactivated` events
- `src/booksmart/main.py` — `killzone_monitor` task, `generate_pre_killzone_brief`, `schedule_pre_killzone_briefs`

---

## 20.1 Killzone Definitions — UTC+2 Source Times, Converted to UTC at Lookup

Killzones are named time windows that correspond to periods of historically elevated liquidity and directional activity in the futures market. They are defined in **UTC+2 source time** (effectively Central European / South African Standard Time without DST applied at definition) and converted to UTC at lookup, with an additional one-hour shift when US Eastern Daylight Time is active. The source-time encoding lives at the top of `scheduler.py`:

```python
KILLZONE_SOURCE_TZ = timezone(timedelta(hours=2))

KILLZONES: dict[str, tuple[str, str]] = {
    "ASIA1": ("00:00", "00:40"),
    "ASIA2": ("01:30", "02:50"),
    "LON1":  ("06:30", "07:25"),
    "LON2":  ("07:40", "08:30"),
    "LON3":  ("09:40", "10:25"),
    "LON4":  ("11:00", "11:30"),
    "NY1":   ("13:00", "13:30"),
    "NY2":   ("13:40", "14:30"),
    "NY3":   ("14:40", "15:30"),
    "NY4":   ("15:50", "16:20"),
    "NY5":   ("18:40", "19:30"),
    "NY6":   ("21:20", "21:40"),
}
```

A matching `Killzone` string enum in `core/types.py` enumerates all twelve names (`ASIA1`, `ASIA2`, `LON1`–`LON4`, `NY1`–`NY6`). The enum is used for type safety when constructing `KillzoneActivated` and `KillzoneDeactivated` events; the scheduler dict itself uses raw strings to keep the lookup fast.

The scheduler also defines a coarser `get_current_session()` method that maps wall-clock UTC time into four buckets — `ASIA`, `LONDON`, `NEW_YORK`, or `OFF_HOURS` — using fixed (non-DST-adjusted) boundaries. This session label is used to tag persisted briefs.

### Effective UTC times by DST state

The conversion rule (see §20.2) is: subtract 2 hours to get UTC standard time, and additionally subtract 1 hour when US Eastern DST is active.

| Killzone | Source (UTC+2) | UTC standard | UTC during US-Eastern DST |
|---|---|---|---|
| ASIA1 | 00:00–00:40 | 22:00–22:40 (prev day) | 21:00–21:40 (prev day) |
| ASIA2 | 01:30–02:50 | 23:30–00:50 | 22:30–23:50 (prev day) |
| LON1 | 06:30–07:25 | 04:30–05:25 | 03:30–04:25 |
| LON2 | 07:40–08:30 | 05:40–06:30 | 04:40–05:30 |
| LON3 | 09:40–10:25 | 07:40–08:25 | 06:40–07:25 |
| LON4 | 11:00–11:30 | 09:00–09:30 | 08:00–08:30 |
| NY1 | 13:00–13:30 | 11:00–11:30 | 10:00–10:30 |
| NY2 | 13:40–14:30 | 11:40–12:30 | 10:40–11:30 |
| NY3 | 14:40–15:30 | 12:40–13:30 | 11:40–12:30 |
| NY4 | 15:50–16:20 | 13:50–14:20 | 12:50–13:20 |
| NY5 | 18:40–19:30 | 16:40–17:30 | 15:40–16:30 |
| NY6 | 21:20–21:40 | 19:20–19:40 | 18:20–18:40 |

**Design Decision:** Twelve granular killzones rather than three broad sessions give the multiplier system (§20.5) meaningful differentiation. LON1 and NY4 can have the same broad session label but very different significance. Defining them in UTC+2 source time matches the operator's local clock during the European trading day; the DST adjustment via `_is_dst_active` ensures the killzones track the US institutional schedule rather than drifting twice a year.

**Assumptions:** Killzone boundaries are domain constants, not config values. They do not auto-update when market microstructure shifts. The `KZ_MULTIPLIERS` dict (§20.5) must be kept in lock-step with `KILLZONES` — a name in one but not the other will silently default to a multiplier of 1.0.

**Warnings & Constraints:** Updates to `KILLZONES` must also update the `Killzone` enum in `core/types.py`. Forgetting one will produce `ValueError` at event construction time when `Killzone(kz_name)` is called in `main.py:killzone_monitor`.

---

## 20.2 DST-Aware Time Resolution (`_is_dst_active`, `_parse_time`, `_killzone_datetime_utc`)

`_is_dst_active(dt)` returns `True` if US Eastern Daylight Time is currently in effect at the given UTC-aware `datetime`. The algorithm is hand-rolled (no `pytz`, no `zoneinfo`):

1. Compute the **second Sunday in March**; DST starts at 07:00 UTC (= 02:00 AM EST).
2. Compute the **first Sunday in November**; DST ends at 06:00 UTC (= 02:00 AM EDT).
3. Return `True` if `dst_start <= dt < dst_end`.

`_parse_time(t, dst_offset=0)` parses a `"HH:MM"` UTC+2 source string and returns the equivalent UTC `time` object, applying `dst_offset` (in hours) before the conversion. The DST shift is intentionally applied as a negative offset when DST is active so the same source killzone fires one hour earlier in UTC than it would under standard time.

`_killzone_datetime_utc(source_date, time_str)` is the helper used everywhere in `main.py` and `briefs/scheduling.py`. It takes a calendar date (in source TZ) and a `"HH:MM"` source-time string, and returns a fully-qualified UTC datetime with the DST adjustment baked in.

```python
def _killzone_datetime_utc(source_date, time_str) -> datetime:
    source_dt = datetime(..., tzinfo=KILLZONE_SOURCE_TZ)
    standard_utc = source_dt.astimezone(timezone.utc)
    dst_offset = -1 if _is_dst_active(standard_utc) else 0
    return standard_utc + timedelta(hours=dst_offset)
```

`_is_dst_active` is also imported directly into `main.py` for the breaking-news, weekly-brief, UOA EOD, and indicator-reset cron jobs (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:225`):

```python
from .killzones.scheduler import KILLZONES, KZ_MULTIPLIERS, KillzoneScheduler, _is_dst_active
```

**Design Decision:** Manually computing DST avoids a dependency on `pytz` or the `zoneinfo` stdlib module, both of which require a timezone database that can be absent or stale in minimal container images. US Eastern DST transition rules have not changed since 2007 (Energy Policy Act).

**Warnings & Constraints:** If US DST rules change again, this function will silently produce wrong offsets until manually patched. There is no automated test asserting that the computed transition dates match a reference timezone library. The function operates purely on the year embedded in `dt`; calling it with a `tzinfo=None` datetime can produce wrong results because `astimezone` will assume local time.

---

## 20.3 `KillzoneScheduler` — Active Killzone Detection

`KillzoneScheduler` is a stateless utility class. It holds no instance variables; all state is derived from the wall clock on each call. Public methods:

| Method | Returns | Purpose |
|---|---|---|
| `get_current_killzone(calendar=None)` | `dict \| None` | Full metadata for the active killzone, or `None`. Optional `EconomicCalendar` argument adds `low_liquidity` + `low_liquidity_reason` fields when trading is restricted (holiday, FOMC blackout). |
| `get_next_killzone()` | `tuple[dict, int] \| None` | Next killzone dict + seconds until it starts |
| `is_in_killzone()` | `bool` | Convenience wrapper |
| `get_current_session()` | `str` | `ASIA`, `LONDON`, `NEW_YORK`, or `OFF_HOURS` |

`get_current_killzone()` iterates `KILLZONES`, computes each window's UTC start/end via `_killzone_datetime_utc(source_date, ...)`, and returns the first window that contains `now`. The returned dict carries `name`, `start` (raw source string), `end` (raw source string), `multiplier`, `low_liquidity`, and `low_liquidity_reason`.

### The monitor loop

The polling actually happens in `main.py:killzone_monitor`, an asyncio task that wakes every 10 seconds:

```python
kz_monitor_task = asyncio.create_task(killzone_monitor())
# ...
while True:
    current = killzones.get_current_killzone()
    now = datetime.now(timezone.utc)
    # session-change detection
    # killzone activation / deactivation event publish
    await asyncio.sleep(10)
```

The loop tracks two pieces of local state — `active_kz` (the currently-activated killzone name) and `tracked_session` (the current broad session) — and publishes events on transitions. The session-change branch additionally calls `context_engine.on_session_change(current_session, active_instrument)` so the AI context can refresh with a clean session boundary.

**Design Decision:** Ten-second polling was chosen as a deliberate trade-off between responsiveness and CPU overhead. Killzones are defined with five-minute granularity at the finest, so a 10-second tick means at worst a 10-second activation delay — acceptable for downstream consumers. An alternative scheduler-driven approach would require recomputing all future killzone boundaries on every DST transition.

**Warnings & Constraints:** `get_next_killzone()` searches the next 48 hours of source-date slots and returns the first window that starts after `now`. Wraparound to the next day is handled correctly by the `_killzone_datetime_utc` helper; there is no longer an "approximate 86400 seconds" branch as in earlier revisions. Any logic that depends on an exact countdown after NY6 ends will get a precise number for ASIA1 the following UTC day.

---

## 20.4 `KillzoneActivated` / `KillzoneDeactivated` Events — Downstream Consumers

Both events are frozen dataclasses defined in `core/types.py`:

```python
@dataclass
class KillzoneActivated:
    killzone: Killzone       # The Killzone enum member
    timestamp: datetime
    start: str               # "HH:mm" source time (UTC+2)
    end: str                 # "HH:mm" source time
    multiplier: float = 1.0

@dataclass
class KillzoneDeactivated:
    killzone: Killzone
    timestamp: datetime
```

`KillzoneActivated` carries the raw `start`/`end` strings (pulled directly from the `KILLZONES` dict) and the pre-looked-up multiplier so subscribers don't have to query `KZ_MULTIPLIERS`.

### Who receives these events

In `main.py`, `killzone_monitor()` publishes to the `EventBus`. Current subscribers:

- **`UOASignalProvider`** — `set_killzone_active(True, kz_name)` on activation, `set_killzone_active(False)` on deactivation. Gates whether UOA alerts are broadcast during high-probability windows.
- **`ContextEngine`** — receives `on_session_change(current_session, active_instrument)` on broader session boundaries (called from the same monitor loop, not via `EventBus`).
- Any logger subscribed to `KillzoneActivated` / `KillzoneDeactivated` (notably the structured logger at `INFO`).

The legacy WebSocket forwarding path (`KillzoneActivated` events serialised to dashboard clients) is **dormant** — see Section 22's banner. The Telegram delivery layer does not subscribe directly to killzone events; instead it consumes the gating side-effects (snapshot-loop cadences, UOA alert gating, signal-loop policy decisions).

**Design Decision:** Splitting activation and deactivation into two distinct event types (rather than a single `KillzoneChanged` event with a nullable payload) makes subscriber code cleaner — consumers that only care about starts don't need to null-check a payload field.

**Warnings & Constraints:** If the process restarts mid-killzone, `active_kz` is initialized to `None`. The first iteration of `killzone_monitor()` sees an active killzone and emits `KillzoneActivated` correctly. However, any subscriber that was tracking state from the previous process run (e.g., a downstream service) will miss the deactivation event from the prior instance. This is an inherent limitation of in-process, ephemeral event state.

---

## 20.5 KZ Multipliers — How Active Sessions Adjust Indicator Sensitivity

`KZ_MULTIPLIERS` is a module-level dict mapping each killzone name to a float:

```python
KZ_MULTIPLIERS: dict[str, float] = {
    "ASIA1": 0.8,
    "ASIA2": 0.8,
    "LON1":  1.0,
    "LON2":  1.2,
    "LON3":  0.9,
    "LON4":  0.8,
    "NY1":   1.0,
    "NY2":   1.5,   # Most significant
    "NY3":   1.3,
    "NY4":   1.0,
    "NY5":   0.7,
    "NY6":   0.6,
}
```

NY2 (source-time 13:40–14:30) carries the highest multiplier at `1.5`. This corresponds to the first 50 minutes after the US cash equity open — the period of maximum futures participation and directional commitment. ASIA sessions and the tail-end NY sessions (NY5/NY6) are weighted down to reflect thinner order books and higher noise-to-signal ratios.

The multiplier is embedded in the dict returned by `get_current_killzone()` and in the `KillzoneActivated` event. Indicator subsystems consume it from those sources rather than importing `KZ_MULTIPLIERS` directly.

**Design Decision:** Hardcoded floats rather than a configurable lookup. These numbers encode market-structure knowledge, not operational parameters. If a future operator wants to tune them, a code change with a test is the right change-control mechanism.

**Warnings & Constraints:** `KZ_MULTIPLIERS.get(name, 1.0)` means a killzone name absent from the dict will silently default to neutral sensitivity. Add new killzones to both `KILLZONES` and `KZ_MULTIPLIERS` together.

---

## 20.6 Pre-Killzone Brief Generation — APScheduler Date Jobs (300s Lead)

**Files:** `src/booksmart/briefs/scheduling.py`, `src/booksmart/killzones/scheduler.py:get_pre_killzone_brief_runs`, `src/booksmart/main.py:519-570, 736-741, 1142`

Pre-killzone briefs are **not** driven by a polling loop. They are scheduled as APScheduler date jobs by `rebuild_pre_killzone_brief_jobs(scheduler, brief_job_func, lead_seconds=300, horizon_hours=24)`:

```python
def rebuild_pre_killzone_brief_jobs(scheduler, brief_job_func, *, now=None, lead_seconds=300, horizon_hours=24):
    # 1. Wipe stale future jobs under the prefix
    removed = scheduler.remove_jobs_with_prefix(PRE_KILLZONE_BRIEF_JOB_PREFIX)
    # 2. Compute every (killzone, run_at) within the horizon
    runs = get_pre_killzone_brief_runs(now, lead_seconds=lead_seconds, horizon_hours=horizon_hours)
    # 3. Register one date job per run
    for run in runs:
        scheduler.add_date_job(
            brief_job_func,
            run_date=run.run_at,
            job_id=build_pre_killzone_brief_job_id(run.killzone, run.run_at),
            args=[run.killzone, run.killzone_start.isoformat()],
        )
    return removed, len(runs)
```

`get_pre_killzone_brief_runs(now, lead_seconds=300, horizon_hours=24)` walks each source-date day-slot in the horizon, computes `_killzone_datetime_utc` for each killzone start, subtracts the lead seconds, and yields a `PreKillzoneBriefRun(killzone, run_at, killzone_start)` for every run that falls strictly between `now` and `now + horizon_hours`.

The rebuild is invoked from two places in `main.py`:

1. **At startup**, just after `scheduler.start()` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:1142`). This populates the next 24 hours of jobs immediately.
2. **Daily at 00:01 UTC** via the cron job `pre_killzone_brief_rebuild` (registered at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:736-741`). This rolls the horizon forward one day at a time and refreshes any DST-affected start times that may have shifted.

The job target `generate_pre_killzone_brief(killzone_name, killzone_start_iso)` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:519-537`) is a thin wrapper that calls `generate_market_brief(killzone_name=killzone_name, trigger_source=f"pre_killzone:{killzone_start_iso}")`. The latter is the same code path used by the manual-trigger and weekly-recap flows, so all brief generations share a single `asyncio.Lock` (`brief_generation_lock`) and a single broadcast surface (`bot.broadcast_brief`).

### Why the move from polling to date jobs

The previous design used `pre_killzone_brief_loop()` polling every 30 seconds with an in-memory `_generated_briefs` deduplication set. The date-job design is cleaner:

- Each job is a discrete APScheduler entry; failures are logged per-job and isolate cleanly.
- A process restart mid-day rebuilds the next 24 hours from `schedule_pre_killzone_briefs()` on startup, so no killzone is missed.
- The 300-second lead is a single parameter (`lead_seconds`) rather than scattered across loop sleep intervals.
- DST transitions are handled correctly: the next 00:01 UTC rebuild recomputes every start time with the current DST state.

**Design Decision:** A 300-second (5 minute) lead allows AI provider latency (5–15 seconds typical, up to ~60s in degraded conditions) plus the two-pass critique/revise cycle plus Telegram delivery (~1 second) to complete before the killzone opens. An alternative of scheduling at the killzone start itself was rejected — a brief that lands after price discovery has already begun is operationally less useful.

**Warnings & Constraints:** Date jobs do not survive process restart by themselves — APScheduler is configured with the in-memory job store. The startup `schedule_pre_killzone_briefs()` call exists specifically to repopulate them. If the scheduler is ever migrated to a persistent job store (Redis, SQLAlchemy), remove the startup call to avoid double-registration.

If `orchestrator.generate_brief` returns `None` (AI provider failure), the date job logs a warning and the brief is **lost** — there is no automatic retry. The next pre-killzone date job will fire at its scheduled time. To force a manual brief on demand, drop a file at `{DATA_ROOT}/runtime_triggers/brief_now.txt`; the manual trigger loop will pick it up and run a fresh generation through the same lock-protected path.

**Scalability:** The horizon is bounded at 24 hours × 12 killzones = 12 jobs maximum. The rebuild itself is O(days × killzones) per invocation. Both are negligible.
