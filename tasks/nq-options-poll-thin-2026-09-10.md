# NQ options snapshots run about a fifth of their intended rate: handoff

Symptom, observed by the `ee` session and handed over undiagnosed: NQ writes 4 to 5 rows per UTC day
to `booksmart_data.options_snapshots` where a 20-minute RTH poll should give roughly 21. They framed
it as a step change starting 2026-09-04. **The step-change framing does not survive a longer
window, and that matters, because it points every search at a 09-04 cause that does not exist.**

```
STATUS: NARROWED, NOT DIAGNOSED. Handed over rather than finished, because the next step reads
        src/booksmart/options/, which the ee session holds through their step 7. This is bin 2:
        the expensive half is paid and the file says exactly what the cheap half is.
LAST UPDATED: 2026-09-10, on establishing the scheduler is healthy and the fetch is not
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

## Ranked hypotheses, none tested

1. **H1, the CBOE fetch fails intermittently and the failure is swallowed.** NQ is the `_NDX` CBOE
   path, delayed and polled, where GC is Rithmic push. Fits NQ-only, fits mid-window loss, fits the
   cadence-multiple gaps. Predicts an error or a warning at the fetch site on a depressed day.
2. **H2, an upstream availability difference between `_NDX` and `_SPX`.** ES is the same CBOE
   provider and is healthy, which weakens H2 but does not kill it, since the two chains are
   different products at the vendor.
3. **H3, restarts.** Real, visible in 09-09's two grids, but restarts shift the grid rather than
   thin it, so H3 explains at most a few missing rows and not a fifth-rate.
4. **H4, `is_poll_window_open` narrowing.** Weakest. Refuted in the direction that matters by the
   first and last rows of every depressed day sitting at the window edges.

## Next: one command, written for a cold reader

Read an in-window fire on a depressed day and see what the fetch itself said, rather than what the
scheduler said about it:

```powershell
docker compose -p booksmart logs --since 2026-09-09T13:00:00Z --until 2026-09-09T20:30:00Z booksmart-nq 2>&1 |
  Select-String -Pattern 'cboe|options.fetch|options.poll|error|warning' | Select-Object -First 60
```

⚠️ Read `docker logs` carefully here: asking for more lines than the current file holds returns the
rotated file with no warning, so print the newest timestamp and confirm it is near the window before
trusting the capture. `--since` with a naked timestamp is read as LOCAL time; the `Z` above is
explicit for that reason.

⛔ **Do not open `src/booksmart/options/` to chase this while ee holds it through step 7.** The log
route above needs none of that tree.
