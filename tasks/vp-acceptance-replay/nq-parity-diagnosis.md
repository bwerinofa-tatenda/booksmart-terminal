# NQ parity diagnosis: why NQ fails the acceptance-replay parity bar

- **Written:** 2026-09-28T07:36Z (stamp pasted from the host), by the diagnosis leg the main session
  dispatched. Uncommitted, by instruction.
- **Question:** why the parity phase (`05924dde`, `tasks/vp-acceptance-replay/parity.md` on
  `vp-upgrade`) gives NQ recall 0.847 and precision 0.809 while GC (0.926/0.926) and ES
  (0.946/0.925) pass the 0.90 bar, and what change fixes it.
- **Code read:** `d390e13e`, detached in `bs-vp-verify` (`git status --short` count 0, so the
  worktree is clean). Citations resolve with `git show d390e13e:<path>`.
- **Window:** the parity phase's own, loaded from 2026-09-01T21:00Z to 2026-09-26T21:00Z and fixed
  in every probe so each one measures what `05924dde` measured.
- **Nothing written anywhere but here.** Database reads only, each inside `begin; ... rollback;`.
  `parity.md` wasn't regenerated. Probe scripts and logs are in the session scratchpad with the
  `nqdiag_` prefix (path at the end of section 6).

## Answer

| | Finding | Label |
| --- | --- | --- |
| Cause | NQ's live `NatsFeed` event queue (cap 50,000) overflowed during 41.0% of NQ's live minutes in the window, against 5.7% for GC and 11.5% for ES, usually from the 13:30Z cash open. On overflow an incoming trade evicts the oldest queued event, which can itself be a trade, so the live `VolumeProfileTracker` misses prints that `CaptureRecorder` (its own NATS subscription) still stored. The live value area then drifts from the full-tape replay until the next process start or the 21:00Z reset. | measured (spans, shares, volumes) and mechanism (code path) |
| Fix | In `scripts/replay_value_area_acceptance.py`, exclude from BOTH sides of parity every stored and replayed key whose minute lies in an overflow span: from the first `feed.queue_overflow_drops` rise to the next process start or the CME day end. The rule is the same for every product and is chosen by a live-side counter, never by whether a key matched. | recommendation |
| Predicted | NQ 0.991 recall, 0.961 precision on 225 of 385 stored episodes (58.4% kept). GC 0.953/0.939 (95.9% kept), ES 0.960/0.940 (88.3% kept). All computed in memory over the fixed window with the phase's own functions. | measured in memory |

## 1. Phase 0: the record, searched before any hypothesis

**Symptom's own identifiers**, over `tasks/` and `docs/` Markdown (Grep tool, re-run at write time):

| Pattern | Hits | What they hold |
| --- | --- | --- |
| `0\.847\|PARITY: FAIL\|NQ fails parity` | 4 files | The plan's own STATUS (`tasks/vp-upgrade-implementation-2026-09-22.md:125`), `tasks/priority-order-2026-09-25.md:35` (the failure restated), `tasks/ledger-filing-2026-09-26.md:608` (an unrelated `PARITY:` print in another script), `docs/mech-calendar/2026-09-07/tape-calendar-effects.md:599,1189` (a coincidental 0.847 in a table written 20 days before the parity run). **No prior diagnosis of this failure.** |
| `queue_overflow_drops\|queue overflow` | 77 in 27 files | A prior record of the mechanism, below. |

**Prior records of the mechanism, with their shelf life:**

- `tasks/feed-lag-2026-09-22.md` §2 and §3, **measured on 2026-09-22**: *"`feed.event_queue_depth` is
  pinned at its 50,000 cap and `feed.queue_overflow_drops` reached 3,965,529. Ticks are being
  dropped, not merely delayed."* NQ was the worst product: event-loop lag average 545 ms and p99
  8,917 ms (ES 237/2,446, GC 246/2,345), 101% CPU, 1,191 futures msg/s of which 803 MBP. §5: host
  CPU starved (processor queue 35.7 on 4 cores). That is a running-system measurement a week old;
  D594 has shipped since (below), so it describes the parity window, not today.
- `docs/work-inventory.md` **D146** (2026-07-29): the eviction policy. A full queue sheds an incoming
  quote; a trade, MBP or MBO still evicts the oldest queued event. D146 names the cost: *"a trade
  accumulates into CVD, delta, the volume profile and the SVI volume buckets, so a lost one is wrong
  forever"*. **D167** measured it on ES (507 trades evicted in 3 hours, about 0.13% of trades) and
  recorded that only the scalar counter reaches `system_metrics`; the by-type split lives in the
  `large_trade.pipeline_observability` log line (`tasks/lessons.md:1992-1996`). D167 ends *"Still an
  operator ruling; nothing applied."*
- `docs/work-inventory.md` **D594**: size-only BBO sampling in the recorder, the load-cutting
  remedy `feed-lag-2026-09-22.md` led to. Live from the Sunday open 2026-09-27 22:00Z, **after** the
  parity window, so no parity number here reflects it.

What Phase 0 changed: it supplied the mechanism (trade eviction) as a ranked hypothesis with a head
start. It did not supply its effect on the volume profile or on parity; nothing in the record
measured that.

## 2. Phase 1: the probe

**Command** (PowerShell; `$sp` is the scratchpad):

```powershell
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify"
$env:PYTHONPATH = "src"; $env:PYTHONIOENCODING = "utf-8"
cmd /c "python $sp\nqdiag_probe.py > $sp\nqdiag_probe.log 2>&1"
```

`nqdiag_probe.py` imports `booksmart` from the worktree (asserted), routes the script's `query` through
`psql` inside a rolled-back transaction, and calls the phase's own functions (`replay`,
`cross_check`, `parity_universe`, `match_parity`, `_parity_precision`) on the fixed window.

**Prediction, stated before the run:** GC 0.926/0.926, ES 0.946/0.925, NQ 0.847/0.809, the parity
report's own numbers. Any other number means the harness isn't the parity phase.

**Output** (measured; the three product lines and NQ's per-day table, verbatim):

```text
GC: recall 0.926 precision 0.926 inside 487 outside 30 replayed 535 eligible 487 matched 451 un_r 84
ES: recall 0.946 precision 0.925 inside 367 outside 27 replayed 442 eligible 375 matched 347 un_r 95
NQ: recall 0.847 precision 0.809 inside 385 outside 15 replayed 454 eligible 403 matched 326 un_r 128
  day        stored replayed un_stored un_replayed un_repl_eligible
  2026-09-02      37       34         5           2                2
  2026-09-03      36       35         1           0                0
  2026-09-04      23       26        10          13               10
  2026-09-07       0        8         0           8                0
  2026-09-08      20       29         4          13                8
  2026-09-09      10       17         2           9                1
  2026-09-10      21       25         2           6                6
  2026-09-11      20       24         2           6                4
  2026-09-14      35       45         1          11                8
  2026-09-15       9       10         1           2                2
  2026-09-16      17       19         1           3                2
  2026-09-17      33       33         0           0                0
  2026-09-18       0       16         0          16                0
  2026-09-21      36       37         1           2                1
  2026-09-22      16       29         4          17               13
  2026-09-23      20       16         5           1                1
  2026-09-24      22       22         5           5                5
  2026-09-25      30       29        15          14               14
```

The harness reproduces the parity report exactly, so every later probe runs on the same arithmetic.
NQ misses 59 stored keys and produces 77 unmatched eligible replayed keys; five days (09-04, 09-22,
09-23, 09-24, 09-25) carry 39 and 43 of them.

## 3. Hypotheses, ranked before testing, with the control

| Rank | Hypothesis | Prediction if true | Test (scratchpad script) | Result | Verdict |
| --- | --- | --- | --- | --- | --- |
| H1 | **Live feed-queue overflow drops trades**, so live's profile and run volumes fall short of the full-tape replay while the recorder stays complete. | NQ's unmatched keys sit in overflow spans at a far higher share than NQ's universe does; excluding the spans from both sides lifts NQ to 0.90 or more; GC and ES move by under 0.02. If NQ's unmatched keys are spread like its universe, drops aren't the cause. | `nqdiag_drops.py` | 96.6% of NQ's unmatched stored keys and 88.3% of its unmatched replayed keys fall in spans holding 41.6% of the universe. Excluded: NQ 0.991/0.961. GC moved +0.027/+0.013, so the "under 0.02" half missed on GC recall; ES +0.014/+0.015. | **Confirmed** (measured) |
| H2 | **Restart and reseed holes, and late-filled tape**: a process start seeds from `public.trades` as it stood then, and later backfill changes what the replay reads. | Residual misses cluster on restart days for every product alike, and don't separate NQ. | `nqdiag_snap.py`, the residual lines of `nqdiag_reconnect.py` | End-of-day live/replay volume deficits hit all three products on the same days (09-08, 09-10, 09-11, 09-24; GC 1.380/1.444/1.465/1.108, ES 1.980/2.117/1.826/1.381, NQ 1.701/1.959/1.779/1.366). After H1's exclusion the residual misses sit on those days for all three (NQ 09-14 0/7 around its 15:56Z and 16:36Z restarts; GC 09-25 8/8; ES 09-22 2/7). | **Shared residual, not NQ's cause** (observed) |
| H3 | **`backfill_vp` synthetic rows double-count** prints in the replay's tape. | Tape volume runs above exchange bar volume in the affected minutes. | `nqdiag_tapebar.py` | NQ tape/bar 0.9941 untainted, 1.0057 tainted. ES runs about 1.5% above its bars in both halves alike, and ES passes. | **Ruled out** (measured) |
| H4 | **Replay driver timing or close ordering** differs from live (aggregation per minute, close stamping, the new `count_rule`). | Matched episodes' volumes differ between live and replay outside the overflow spans too. | `nqdiag_vol.py`, `nqdiag_volspan.py`; `git diff main d390e13e` | Outside the spans NQ's matched run volumes are exact in 222 of 223 (the other at 0.989); GC 443 of 445, ES 309 of 311. `count_rule` defaults to `"minute"`, the shipped behaviour. | **Ruled out** (measured) |
| H5 | **NQ's 5-point bins** (`cluster_ticks` 20, `owns_bin_size`) turn small tape differences into edge flips, so NQ is fragile where GC and ES aren't. | NQ fails parity even outside the overflow spans. | `nqdiag_edge.py`, `nqdiag_drops.py` | NQ's stored edges differ from the replay's in 17.3% of episodes (GC 9.0%, ES 6.8%), by one bin mostly, two at most. But NQ **outside** the spans scores 0.991/0.961, above GC and ES. The wide bin amplifies H1's damage; it doesn't fail parity on its own. | **Secondary amplifier** (measured) |

**The control: does the healthy case also have the alleged cause?** Yes, at a lower dose, and it
pushes the healthy products the same way:

| Product | Live minutes in overflow spans | Universe in spans | Unmatched stored in spans | Unmatched replayed in spans |
| --- | --- | --- | --- | --- |
| GC | 1,192 of 20,785 (5.7%), 4 spans | 20/487 (4.1%) | 14/36 (38.9%) | 7/36 (19.4%) |
| ES | 2,207 of 19,208 (11.5%), 14 spans | 43/367 (11.7%) | 7/20 (35.0%) | 8/28 (28.6%) |
| NQ | 7,841 of 19,141 (41.0%), 23 spans | 160/385 (41.6%) | 57/59 (96.6%) | 68/77 (88.3%) |

The cause isn't unique to NQ; its dose is. The inverse control also holds: NQ with the cause removed
passes with the widest margin of the three, so nothing else NQ-specific fails parity.

**Absence control.** A span needs a rise in a series that exists when healthy. D146 exports the
counter at zero too, and since 2026-09-27T21:00Z GC and ES have rows with a maximum of 0 (query in
section 5a), so "no rise" is a reading, not a missing series.

**Two sensitivity checks** (`nqdiag_reconnect.py`, `nqdiag_resetlag.py`):

- **Reconnects as a second loss path** (D147: a disconnect purges the queue, uncounted). Adding
  `feed.reconnects` rises to the taint rule leaves NQ at 0.991/0.961; reconnects alone give NQ
  0.899/0.832. Not a separate NQ cause.
- **Queue lag leaking the old session past the 21:00Z reset** (`VolumeProfileTracker.on_trade` has
  no timestamp guard). NQ's `event_queue_depth` was 0 at 21:00Z on 09-22 to 09-25, and the 09-24
  tail prices lie inside the new session's bins. Ruled out.

## 4. The cause and its evidence

**Mechanism** (code at `d390e13e`):

1. `src/booksmart/feeds/nats_feed.py:327` sizes `_event_queue` at 50,000.
2. `nats_feed.py:1146-1182`, `_enqueue_event`: on `QueueFull` a `BBOEvent` is shed (1162-1164);
   any other event takes `self._event_queue.get_nowait()` (1167), evicting the oldest queued event
   whatever its type, and is then put.
3. `src/booksmart/main.py:6496-6567`: the consumer passes each dequeued trade to
   `volume_profile.on_trade(event)`. An evicted trade never reaches the profile or the acceptance
   run's volume.
4. `CaptureRecorder` holds its own NATS subscription, so `public.trades` keeps the evicted prints,
   and the replay reads them (`scripts/replay_value_area_acceptance.py:104-109`, `PRINTS_SQL`).
5. The live profile heals only at a process start (the seeder rebuilds it from `public.trades`,
   `src/booksmart/backfill/seeder.py:264-346`) or at the daily reset (`main.py:4620-4661`). So a
   span stays tainted after the counter stops rising, until one of those.

**Evidence** (measured unless marked):

| Claim | Number | Source |
| --- | --- | --- |
| NQ overflowed far longer than GC or ES | 41.0% of live minutes, against 5.7% and 11.5%; 16 NQ CME days with drops, 10.46M on 09-25 alone | `nqdiag_drops.log` |
| NQ's overflow starts at the cash open | 8 of 23 NQ spans open between 13:29Z and 13:36Z (09-03, 09-14, 09-15, 09-16, 09-21, 09-22, 09-23, 09-24); one runs from 09-24 22:01Z to the 09-25 16:37Z restart | `nqdiag_drops.log` |
| NQ's misses sit in the spans | 57 of 59 unmatched stored, 68 of 77 unmatched replayed | `nqdiag_drops.log` |
| The recorder's tape is complete there | NQ tape/bar volume 1.0057 in the spans, 0.9941 outside | `nqdiag_tapebar.log` |
| Live lost trades there | Of NQ's matched runs, 9 of 103 in the spans have live volume below the replay's (lowest 0.316, 0.483, 0.612), against 1 of 223 outside (0.989); no ratio is ever above 1 | `nqdiag_volspan.log` |
| Removing the spans restores parity | NQ 0.847/0.809 to 0.991/0.961 | `nqdiag_drops.log` |

Pasted from `nqdiag_drops.log` (NQ block and summary):

```text
NQ: 23 tainted spans, 7841/19141 live minutes tainted (41.0%); counter restarts seen 13
  drops per CME day: 09-01:400k  09-02:186k  09-03:2882k  09-04:2995k  09-08:23k  09-09:1088k  09-10:867k  09-11:156k  09-14:519k  09-15:695k  09-16:19k  09-21:192k  09-22:5314k  09-23:1744k  09-24:3257k  09-25:10458k
  stored universe in taint 160/385 (41.6%); unmatched stored in taint 57/59 (96.6%); unmatched eligible replayed in taint 68/77 (88.3%)
  BASE     recall 0.847 precision 0.809 inside 385 eligible 403
  EXCLUDED recall 0.991 precision 0.961 inside 225 eligible 232 (universe kept 58.4%)

product base_recall base_precision excl_recall excl_precision universe_kept live_minutes_tainted
  GC 0.926 0.926 0.953 0.939 95.9% 5.7%
  ES 0.946 0.925 0.960 0.940 88.3% 11.5%
  NQ 0.847 0.809 0.991 0.961 58.4% 41.0%
```

**Why NQ overflows most** is upstream of this diagnosis and comes from the prior record
(`tasks/feed-lag-2026-09-22.md`, measured 09-22): NQ's event loop was CPU-bound at the open with the
heaviest MBP load on a CPU-starved host. Two NQ-only compose settings could add to that load, the
20 Hz live heatmap (`HEATMAP_LIVE_ENABLED "true"`, `HEATMAP_SAMPLE_INTERVAL_MS "50"`) and
`BOOK_RESEED_ENABLED "true"` (`docker-compose.yml:165-270`); their share isn't measured (section 6).

**Ruled out, and why** (each a row in section 3): H3, because tape volume doesn't exceed bar
volume; H4, because matched volumes are exact outside the spans and `d390e13e`'s acceptance code
defaults to the shipped rule; H5 as a cause on its own, because NQ passes outside the spans;
reconnects as a separate path, because they add nothing beyond the overflow spans; and the reset-lag
leak, because the queue was empty at 21:00Z. H2 is real and shared by all three products, and it's
what's left after the exclusion.

## 5. The recommended fix

**Why exclusion, and not a replay change:** the replay can't reproduce live's loss, because which
trades were evicted isn't recorded anywhere (D167: only the scalar counter is persisted). In a
tainted span the live tracker and the replay were fed different tape, so the stored episodes there
are not a reference for the replay. The rule is chosen by a live-side counter, independently of
whether a key matched, so it doesn't select on the outcome. It applies to every product with the
same arithmetic. Stored episodes feed only the parity phase (`_stored_keys` has one caller,
`scripts/replay_value_area_acceptance.py:694`), so the fit, holdout, R8 and bar phases are
unaffected.

**Where** (`scripts/replay_value_area_acceptance.py`):

1. A new `OVERFLOW_SQL`, in the style of `PRINTS_SQL` (104-109), returning the counter's changes for
   one product. `system_metrics.instrument` holds the product id (`GC`, `ES`, `NQ`; measured in
   section 5a's query):

   ```sql
   COPY (SELECT prev_time, time, prev, value FROM (
           SELECT time, value,
                  lag(value) OVER (ORDER BY time) AS prev,
                  lag(time) OVER (ORDER BY time) AS prev_time
           FROM public.system_metrics
           WHERE component = 'feed' AND metric_name = 'queue_overflow_drops'
             AND instrument = '{product}' AND time >= '{start}' AND time < '{end}') AS s
         WHERE prev IS NOT NULL AND value <> prev ORDER BY time) TO STDOUT WITH CSV HEADER
   ```

2. A pure `overflow_spans(rows) -> list[tuple[datetime, datetime]]` beside `parity_universe`
   (274-288). A rise opens a span at the minute of `prev_time`. A fall is a process start: it closes
   any open span at the fall's `time`, and a fall to a nonzero value opens a new span at the minute
   of `prev_time`. No span crosses its CME day end (17:00 New York, the boundary `_day_start` at
   310-313 already computes). Spans are half-open, `[start, end)`.
3. A pure `outside_spans(keys, spans) -> list[EpisodeKey]` keeping keys whose `minute` lies in no
   span.
4. In `_parity_product` (628-687): query the spans for the product over `window`, then apply
   `outside_spans` to `mine` (634) and to `replayed` (633) before `parity_universe` and
   `_parity_precision`. Add to the product's report the span count, the live minutes excluded, the
   stored and replayed keys excluded, the kept share of the universe, and the unexcluded recall and
   precision beside the judged ones, so the size of the exclusion is on the page.

**Behaviour change:** parity is judged only on minutes where the live tracker saw the whole tape.
The `PARITY_MARK` of 0.90 is unchanged and no product is special-cased.

**Red tests** (in `tests/scripts/test_replay_value_area_acceptance.py`, committed first against
stubs that raise `NotImplementedError`, the plan's layer 2 pattern):

```python
def test_overflow_spans_run_from_a_rise_to_a_process_start_or_the_cme_day_end():
    rows = [  # prev_time, time, prev, value
        _drop_row("2026-09-22T14:02:31Z", "2026-09-22T14:03:10Z", 0, 812),     # rise
        _drop_row("2026-09-22T14:03:10Z", "2026-09-22T14:03:52Z", 812, 900),   # still rising
        _drop_row("2026-09-22T16:00:02Z", "2026-09-22T16:00:40Z", 900, 0),     # process start
        _drop_row("2026-09-22T19:10:05Z", "2026-09-22T19:10:44Z", 0, 40),      # rise, no restart
        _drop_row("2026-09-23T13:30:05Z", "2026-09-23T13:30:47Z", 5000, 120),  # start with drops
    ]

    assert overflow_spans(rows) == [
        (_utc(2026, 9, 22, 14, 2), _utc(2026, 9, 22, 16, 0, 40)),
        (_utc(2026, 9, 22, 19, 10), _utc(2026, 9, 22, 21, 0)),
        (_utc(2026, 9, 23, 13, 30), _utc(2026, 9, 23, 21, 0)),
    ]


def test_parity_keys_inside_an_overflow_span_leave_both_sides():
    span = (_utc(2026, 9, 22, 14, 2), _utc(2026, 9, 22, 16, 0, 40))
    inside = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 15, 0))
    last_minute = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 16, 0))
    after = EpisodeKey("NQZ6", "SHORT", "INVALIDATED", _utc(2026, 9, 22, 16, 1))

    assert outside_spans([inside, last_minute, after], [span]) == [after]
```

Both fail at red with `NotImplementedError`. The first pins all four span rules (rise, restart
close, day-end close, reopen after a restart with drops); dropping any one of them changes the list.
The second pins the half-open end and that the filter removes rather than keeps. This is research
tooling, not the signal, sizing or data-integrity path, so the committed red-then-green pair is the
bar, not the full mutation routine.

**Verification after green:** `python scripts/replay_value_area_acceptance.py --phase parity` from
the worktree with `PYTHONPATH=src`. Predicted, computed in memory with the phase's own functions
over the fixed window (`nqdiag_drops.py`):

| Product | Now | Predicted | Stored kept | Eligible replayed |
| --- | --- | --- | --- | --- |
| GC | 0.926 / 0.926 | 0.953 / 0.939 | 467 of 487 (95.9%) | 474 |
| ES | 0.946 / 0.925 | 0.960 / 0.940 | 324 of 367 (88.3%) | 331 |
| NQ | 0.847 / 0.809 | **0.991 / 0.961** | 225 of 385 (58.4%) | 232 |

**Yes, it moves GC and ES**, both upward and both still passing, because both products overflowed
too. A rerun before 2026-09-28T21:00Z has the same window end in effect (`current_cme_day_start`
gives 2026-09-27T21:00Z and nothing trades over the weekend); a rerun after that adds the 09-28 CME
day, so its numbers will differ slightly.

**One thing for the operator to see, not a blocker:** the exclusion removes 41.6% of NQ's universe.
The plan's parity definition (`tasks/vp-upgrade-implementation-2026-09-22.md:1103-1109`) sits below
the frozen CONTRACT, and check 7's words don't change, so no `AMENDED` line is needed; the plan body
gains one sentence describing the exclusion, and the report prints the kept share.

## 5a. Separate finding, outside the request

The live product loses trades on NQ during these spans, and every trade-driven indicator on NQ
(volume profile, CVD, delta, SVI buckets, large trades) is short there, not only the stored
BREAK_ACCEPT episodes. This is D146's recorded policy and D167's open operator ruling, not a new
defect; this diagnosis adds its size on NQ (41.0% of live minutes over 09-02 to 09-25). Not applied:
it's product code, outside this brief, and the policy choice is already an operator ruling.

**Whether D594 has ended it isn't shown yet** (measured 2026-09-28T07:31Z): since the 09-27 21:00Z
reopen, with D594 live, GC and ES show 0 drops and NQ 743, all at 06:58Z today, with NQ's queue depth
reaching 38,273 in the 06:00Z hour. The image for the 07:05Z recreate was created at 07:04:52Z, so a
build was loading the host then (the timing is observed; its effect on NQ isn't measured). No RTH
session has run under D594 yet.

## 6. What couldn't be measured, and the command that would

| Gap | Why | Command |
| --- | --- | --- |
| How many of NQ's evicted events in the window were trades | The by-type split is log-only (D167) and the containers were recreated at 07:05Z | At the next overflow: `cmd /c "docker compose -p booksmart logs --tail 200 booksmart-nq > nq.log 2>&1"`, then Grep `nq.log` for `large_trade.pipeline_observability` and read `dropped_from_queue_by_type` |
| Whether NQ still overflows at the cash open under D594 | No RTH session since D594 went live | After 16:00Z today, from the main tree: `("begin;`n" + "select instrument, max(value) from public.system_metrics where component = 'feed' and metric_name = 'queue_overflow_drops' and time >= '2026-09-28T13:00Z' group by 1;" + "`nrollback;") \| docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -v ON_ERROR_STOP=1 -q` |
| The NQ-only live heatmap and book reseed's share of NQ's loop load | Needs a per-task CPU breakdown or an A/B, and the A/B is a config change (operator) | Read side: the same query shape on `metric_name = 'lag_ms'` for component `event_loop`, 13:25Z to 14:00Z by product. A `py-spy dump` inside `booksmart-nq` at the open would attribute it, but that's a container exec for the operator to approve |
| The 09-24 23:44Z NQ case: live had a value area (18 or more occupied bins) when the exchange's range to that minute spans only 13 five-point bins (`nqdiag_preopen2.log`: tape bins 13, bar-range bins 13). Dropped trades can't add bins, so H1 doesn't explain this one episode; the v1 rule excludes it anyway | No intraday live bin count is persisted | Only forward: persist `occupied_bins` with the acceptance event, or capture the `VOLUME_PROFILE` frame. Both are product changes |
| GC's 09-24 end-of-day volume deficit of 1.108 with zero overflow drops (ES 1.381, NQ 1.366 the same day; H2) | The seed gauge shows no NQ restart after 09-24 12:00Z, and the cause of the shared 09-24 deficit wasn't pursued, because it doesn't touch NQ's gap | `select instrument, time, value from public.system_metrics where metric_name = 'replay_rows' and time between '2026-09-23T21:00Z' and '2026-09-24T21:00Z' order by 1, 2;`, then compare each seed's `public.trades` count at seed time with today's count for the same span |

**Scratchpad:**
`C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\`,
files `nqdiag_*.py` and `nqdiag_*.log`, with the query cache in `nqdiag_cache/`. Each script runs
like the Phase 1 command, from `bs-vp-verify`, with `PYTHONPATH=src`.
