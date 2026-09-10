# NQ options snapshots run about a fifth of their intended rate: handoff

Symptom, observed by the `ee` session and handed over undiagnosed: NQ writes 4 to 5 rows per UTC day
to `booksmart_data.options_snapshots` where a 20-minute RTH poll should give roughly 21. They framed
it as a step change starting 2026-09-04. **The step-change framing does not survive a longer
window, and that matters, because it points every search at a 09-04 cause that does not exist.**

```
STATUS: ROOT CAUSE NARROWED TO ONE LEG. 78% of in-window NQ polls are skipped by a deliberate
        spot-provenance guard, and the futures leg is measured healthy, so the ATM put-call
        parity is what fails. Which of its three exits is taken cannot be read off the current
        logs, because one string reports four causes. Splitting it is the next step.
LAST UPDATED: 2026-09-10, on measuring the futures leg healthy against a three-instrument control
OWNER: main session (booksmart-terminal-01). Subject area belongs to ee.
DONE: nothing but this file. No code changed and none can, so a cold reader is not
        repeating a committed step by starting from the NEXT command below.
NEXT: the one command under "Next" at the bottom. Nothing is in flight for this symptom,
        no agent is running on it, and no other session has been asked to take it.
NOT DEPLOY-BLOCKING: the low days predate the running image of 2026-09-07T06:28:59Z, so a deploy
        neither caused this nor obviously fixes it. Recorded so nobody reads it as a deploy gate.
```

## Phase 0, before any theory

`Grep "is_poll_window_open|options_fetch|fetch_interval_min|options_snapshots" tasks/` returns 17
files. The nearest prior is `tasks/gc-oi-dark-2026-09-08.md`, which is the same subsystem in the
same fortnight and a **different symptom**: GC `oi_coverage` reading zero, root-caused to a 24-hour
staleness guard and fixed as D543. It carries no prediction about NQ row counts, so there is no
competing hypothesis with a head start here. Its `:70-72` does establish one relevant mechanism:
NQ's first snapshot of the day landing at 13:19Z is not lateness, because `rth_only=True` means
13:19Z is simply the window opening.

## Phase 1: the command and its output

Per-day counts for all three products, 16 days, one query. **This is the control the handover did
not have**, and it does two things at once: it says whether the fault is NQ-specific, and it shows
what a healthy day returns for the same query.

```
  utc_day   | gc | es | nq
------------+----+----+----
 2026-08-25 | 20 | 28 | 17
 2026-08-26 | 47 | 48 |  5
 2026-08-27 | 48 | 46 |  2
 2026-08-28 | 43 | 44 |  4
 2026-08-30 |  5 |  5 |  0
 2026-08-31 | 46 | 65 | 20
 2026-09-01 | 46 | 60 | 12
 2026-09-02 | 46 | 65 | 17
 2026-09-03 | 46 | 56 | 17
 2026-09-04 | 43 | 41 |  4
 2026-09-08 | 36 | 37 |  4
 2026-09-09 | 37 | 27 |  5
 2026-09-10 | 26 | 29 |  0
```

**Absences that are NOT gaps**, stated first, because an absence is not a finding: 08-29, 09-05 and
09-06 are weekends, 09-07 is Labor Day, and NQ's 0 on 09-10 is a measurement taken at 12:56Z against
a window that opens at 13:15Z. The healthy case produces every one of those.

## What the control establishes

1. ⛔ **The step change starting 09-04 is REFUTED.** 08-26, 08-27 and 08-28 read 5, 2 and 4, which
   is the same depressed level as 09-04 onward. The handover's baseline was 08-31 to 09-03, and
   picking those four days is what created the step. The real shape is **intermittent**: healthy on
   08-25 and 08-31 to 09-03, depressed on 08-26 to 08-28 and 09-04 onward. Label: **measured**.
2. ✅ **It is NQ-specific.** GC and ES hold 43 to 48 on every full trading day across the same
   window, including every day NQ is depressed. So this is not the database, not the host, and not
   a shared scheduler. Label: **measured**.
3. ✅ **It does not correlate with the running image.** Depressed days sit on both sides of the
   2026-09-07 build. Label: **measured**.

## What the timing establishes

Poll instants, good days against depressed days:

```
 2026-09-02 | 17 | 13:25 14:05 14:25 14:45 15:05 15:25 15:45 16:05 16:25 16:45 17:05 18:25 18:45 19:05 19:25 19:45 20:05
 2026-09-03 | 17 | 13:25 14:05 15:05 15:25 15:45 16:05 16:25 16:45 17:05 17:25 18:05 18:25 18:45 19:05 19:27 19:45 20:05
 2026-09-04 |  4 | 13:26 16:26 17:06 17:26
 2026-09-08 |  4 | 13:19 14:59 17:39 20:19
 2026-09-09 |  5 | 13:22 14:42 17:05 18:05 19:25
```

- **The window gate is working on depressed days.** The first row lands at 13:19 to 13:26 on every
  day of both regimes, and the last extends to 17:26, 20:19 and 19:25. So polling is not starting
  late, and it is not stopping early. Label: **measured**.
- **Rows are missing from the MIDDLE of an open window**, which is a different fault from the
  window never opening. Label: **measured**.
- **Most depressed-day gaps are clean multiples of 20 minutes** (180, 40, 20, 100, 160, 160, 80),
  which is what a job firing on cadence and mostly producing nothing looks like. Label: **observed**,
  deliberately not **measured**: 09-09's 14:42 to 17:05 gap is 143 minutes and is not a multiple, so
  the pattern is strong and not clean, and it should not be quoted as an invariant.
- 🔑 **09-09 carries TWO grids in one day**, `:22/:42` early and `:05/:25` later. The scheduler is
  anchored to process start, so that is the signature of a restart between 14:42 and 17:05. Label:
  **observed**. It is the most likely reason the grid differs day to day.

## What the container log establishes

From `booksmart-nq-1` today:

```
Running job "main.<locals>._run_options_poll (trigger: interval[0:20:00],
  next run at: 2026-09-10 13:05:43 UTC)" (scheduled at 2026-09-10 12:45:43.168945+00:00)
Job "main.<locals>._run_options_poll ..." executed successfully
```

- **The trigger is a fixed `interval[0:20:00]` anchored to process start, not to the session.**
  Label: **mechanism**, read off the running process rather than the source.
- **That fire took 0.9 ms**, from `12:45:43.170083Z` to `12:45:43.171005Z`, and reported success.
  12:45Z is outside NQ's window, so returning immediately is correct. 🔑 **The trap this closes: an
  out-of-window no-op and a failed fetch both log `executed successfully`**, so the scheduler log
  cannot on its own distinguish a healthy skip from a silent failure. Anyone reading only these
  lines would conclude the poller is fine. Label: **measured**.

## Ranked hypotheses, and what testing them returned

1. ⛔ **H1, the CBOE fetch fails intermittently and the failure is swallowed. REFUTED.** The fetch
   succeeds. What fails is a guard AFTER it, and the guard is deliberate.
2. **H2, an upstream `_NDX` against `_SPX` availability difference.** Still open, and now the
   leading candidate in a narrower form, see the root cause below.
3. **H3, restarts.** Real but small. Restarts shift the poll grid, they do not thin it.
4. ⛔ **H4, `is_poll_window_open` narrowing. REFUTED** by the first and last rows of every depressed
   day sitting at the window edges.

## Root cause, narrowed to one leg

**The poll fires on time, the chain arrives, and the pipeline then refuses to run.** Measured over
`--since 2026-09-09T12:00:00Z`, newest log line `16:16:50Z` against a contemporaneous clock, so this
is the live file and not a rotated capture:

```
poll fires : 83     (the ~56 balance are correct out-of-window no-ops)
skipped    : 21     100% of them "Options pipeline skipped (degraded): spot_source=stale"
completed  :  6
stored     :  6     matches 09-09's five rows plus today's one
```

**So 21 of 27 in-window fires, 78%, are skipped, and every one has the same reason.** Label:
**measured**.

`engine.py:178-189` is the guard, and it is correct: *"Spot provenance guard: never price GEX off a
stale/fallback spot."* It is not the defect. The defect is whatever makes the spot stale.

🔑 **`cboe_feed.py:418-427` needs TWO legs fresh and reports ONE reason.**

```python
futures_fresh = self._futures_is_fresh(futures)
if f0 is None or not futures_fresh:
    return 0.0, "stale", 0.0
```

- **The futures leg is MEASURED HEALTHY, so it is not this.** `_futures_is_fresh` allows a BBO age
  up to `spot_stale_seconds`, default **300 s** (`feeds/config.py:332`, env
  `OPTIONS_SPOT_STALE_SECONDS`). `public.minute_bars` carries **198 rows for `NQU6`** spanning
  13:00 to 16:17 today with the newest write at 16:19, which is full minute coverage across the
  15:45 skip, and identical to `ESU6` and `GCZ6` at 198 each. Label: **measured**.
  ⚠️ **The control is what makes that readable, and it caught a false negative in my own first
  query**: the instrument key is `NQU6`, not `NQ`, and querying `instrument='NQ'` returned zero
  rows. A wrong key and a real absence return the identical empty table.
- ✅ **So the failing leg is `f0`, the ATM put-call parity** (`_compute_f0`, `:378-416`). It returns
  `None` when `current_price <= 0`, when `legs` is empty, or when no ATM strike of the nearest
  0/1-DTE expiry carries BOTH a call and a put with `bid > 0` and `ask > 0` (`:389`). Label:
  **mechanism**, by elimination against a measured control rather than observed directly.

⚠️ **Which of those three sub-causes it is CANNOT be read off the current logs**, because
`_resolve_basis` collapses all of them plus the futures leg into one `"stale"` string. This is the
same trap as the scheduler line one level down, and it is what stopped the diagnosis here rather
than at the cause.

## Next: split the skip reason, because nothing else can proceed

**The next step is a code change, and it is small.** `_resolve_basis` should say WHICH leg failed,
and `_compute_f0` should distinguish its three exits. Four distinct reasons instead of one string:
`futures_stale`, `no_current_price`, `no_legs`, `no_two_sided_atm`. The engine's warning at
`engine.py:184` already interpolates whatever it is given, so the change is confined to the feed.

⚠️ **Red before green, and the red test is the interesting one here**, because the guard's behaviour
must not move: the pipeline still skips on every one of those four, and the only new thing is the
label. So the test asserts on the REASON reaching the log for each of the four constructed inputs,
not on whether the pipeline skipped. Assert at the seam a reader consumes, which is the emitted
warning, not on `_resolve_basis`'s tuple.

After it ships, one poll cycle of NQ logs names the sub-cause and the actual fix follows from it.
Until then any fix is a guess between three exits of one function.

⚠️ **This is `src/booksmart/options/`, which is the ee session's subject area.** ee committed step 7
green at `a6d5cead` and confirmed the tree is free to read, and their mutation pass runs against a
`git archive` copy in their scratchpad rather than in the tree. So the path is clear, but the
courtesy of telling them first is not.

**A second, independent item this turned up.** `docker compose -p booksmart logs` proved far more
useful than the DB for this, and the reason is worth keeping: the row count in
`options_snapshots` shows that NQ is dark and cannot show why, because the skip writes no row at
all. A dimension that goes dark by NOT writing is invisible to any query over what it writes.
