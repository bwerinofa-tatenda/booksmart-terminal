# Code review: batched feed consumer (`e75700ce..d72b0042`)

```
STATUS: complete
LAST UPDATED: 2026-10-04T09:30:01Z
TOOLS: PowerShell live throughout (first command printed 198ab919e529b15b3aea180a299914e9178abdb5). Bash not used. Docker used only for `docker run --rm --network none` throwaway containers from the existing image `booksmart-booksmart:latest`, worktree mounted read-only; no live container, no compose, no database touched.
RANGE: e75700ce..d72b0042 (53ad7a9e prefactor, 848bf31d red, d72b0042 green). Lines cited against d72b0042.
DONE: plan read (CONTRACT, Premises, D-1 to D-12, Steps, caller's work, Risks); the three source files, the test file and the probe read; 8 reviewer mutants applied in the worktree bs-queue-batch and reverted (tree clean, HEAD f02e192f); the eleven tests, the plan's probe and three reviewer probes run on Python 3.11.15 and 3.12.10.
NEXT: nothing. The caller adjudicates.
```

**Verdict: 0 blockers, 1 major, 7 minors. I would deploy this range as it stands.** The major is about how much the fix can deliver on a slow loop, not about a defect in what it does.

Every claim below is labelled **applied** (a command was run and its output is pasted or summarised) or **analytic** (reasoned from the source, not executed). The dispatching session moved each label from its heading to the line under it, put the identifier in the major's heading in code style, and added one comma, all for the prose linter; nothing else in this report was edited.

## What was run

| instrument | where | result |
|---|---|---|
| `pytest tests/feeds/test_idle_ticks.py -q -p no:cacheprovider` | worktree, host 3.12.10 | `11 passed in 0.83s` |
| same | throwaway container, 3.11.15 | `11 passed in 1.49s` |
| `turns_probe.py` | throwaway container, 3.11.15 | `backlog 1024: turns=3`, `backlog 5000: turns=19`, `worst of 50 = 1` |
| reviewer mutants RA to RH | worktree, host 3.12.10 | table in "Mutants" |
| reviewer probes E1, E2, E3 | host 3.12.10 and container 3.11.15 | pasted under the findings that use them |

The 3.11 container is a new one made from the deployed image with `--network none`; it is not one of the three product containers, and the code it ran is the worktree's, mounted read-only at `/wt` (`booksmart.__file__` printed `/wt/src/booksmart/__init__.py`). So C3's two figures are already confirmed on 3.11 against this code before the deploy.

## Major

### `MAJ-1`. The count bound caps the consumer at 256 events per loop turn, so on a slow loop it uses about a tenth of the time D-3 allows it

Evidence: **applied**.

`src/booksmart/feeds/nats_feed.py:35` and `:573`. A batch ends at 256 events **or** 10 ms. By the plan's own P16 an MBP body costs 2.2 to 4.7 µs, so 256 of them take about 1 ms: on MBP traffic the count bound always fires first and the 10 ms bound never engages. After the `sleep(0)` the consumer waits a whole loop turn. When a turn is slow, which is the condition the diagnosis describes, throughput is 256 times the turn rate and nothing more.

E2, a 49,000-event backlog with a second task that burns a fixed time on every loop turn (Python 3.11.15 in the container):

```
E2 other work per loop turn =   1 ms: batched    182529 ev/s (256/turn predicts   256000) | pre-fix path     128 ev/s
E2 other work per loop turn =  10 ms: batched     20321 ev/s (256/turn predicts    25600) | pre-fix path      17 ev/s
E2 other work per loop turn =  50 ms: batched      5089 ev/s (256/turn predicts     5120) | pre-fix path       3 ev/s
E2 other work per loop turn = 200 ms: batched      1278 ev/s (256/turn predicts     1280) | pre-fix path       1 ev/s
```

The host (3.12.10) gives the same shape: 193,559 / 24,778 / 5,073 / 1,277.

Two readings, both true:

- It is a very large improvement over today at every turn cost (three orders of magnitude here). This is not a regression and not a reason to hold the deploy.
- It is a ceiling the plan does not name. P19 (every batching consumer still dropped from a pinned queue at s=9) and OPEN 1 are what this ceiling predicts. If the cash session still pins at 50,000, the cheapest lever is not D-4: it is the count bound. With the time bound alone, a batch would take about 2,000 to 4,500 MBP events per turn inside the same 10 ms sampler budget D-3 already accepted.

I think the plan is what is wrong here, not the code: D-3 keeps 256 because "it is the only batch size with measurements behind it", which is a reason about the harness, and then justifies the sampler delay by the 10 ms figure, which the count bound never lets the consumer reach. The change would be one constant, but `test_never_runs_past_256_events_without_a_loop_turn` (`tests/feeds/test_idle_ticks.py:159`) and mutant M2 pin 256, so it is a contract amendment and belongs to the caller. E2's "other work" is synthetic; the live cost of a loop turn during the cash session is not measured by anything in this range.

## Minor

### MIN-1. Cancellation is not pinned: a stream that swallows the cancel passes all eleven tests

Evidence: **applied**.

Mutant RA adds `except asyncio.CancelledError: return` beside the `except TimeoutError` in `stream_batched` (`nats_feed.py:582`). Result: 11 passed. D-5 states that a cancel "raises `CancelledError` out of `queue.get()`, through both generators, and out of `process_feed`", and step 3 tells the implementer not to add that handler, but no test would notice if someone did. The temptation is real: the sibling `stream()` ten lines above has exactly that handler (`nats_feed.py:547`). With it, `feed_task.cancel()` at `main.py:6852` would be absorbed, the stream would end normally, and `process_feed` would sleep a second and loop.

The shipped code is correct: E1 cancels a consumer parked on an empty queue and gets `cancel_result=CancelledError` on both Pythons. `test_an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn` (`:200`) already cancels its consumer and then throws the result away with `gather(..., return_exceptions=True)`; asserting `consumer.cancelled()` there would kill RA.

### MIN-2. "No timer per event" (CONTRACT deliverable 2) is not pinned; the tests count turns only

Evidence: **applied**.

Mutant RB removes the `get_nowait()` fast path (`nats_feed.py:577`), so every event goes through `asyncio.timeout` plus `queue.get()`: one timer handle armed and cancelled per event. Result: 11 passed, because `Queue.get()` does not suspend when the queue has items and so costs no turn. The turn meter cannot see a per-event cost that is CPU and heap rather than a turn. Low cost if it ever regressed (the consumer would be slower per event, not starved), which is why it is minor.

### MIN-3. D-8's target reads as unconditional; it holds only for events whose body never suspends

Evidence: **applied**.

D-8 and the status block say "6.000 loop turns per queued event today, at most 16 per 1,024 after". The two instruments (`test_of_1024_events_costs_the_loop_at_most_16_turns`, `turns_probe.py`) consume bare items with an empty body. E3 puts a share of the events through the real `EventBus.publish` with one coroutine subscriber, which is what `process_feed` does for every trade and quote (`main.py:6670`, `:6718`), on 3.11.15:

```
E3  0% of 1,024 events published to a coroutine subscriber: batched turns=    3 (0.003/event) | pre-fix turns= 6144 (6.000/event)
E3  5% of 1,024 events published to a coroutine subscriber: batched turns=  110 (0.107/event) | pre-fix turns= 6144 (6.000/event)
E3 20% of 1,024 events published to a coroutine subscriber: batched turns=  440 (0.430/event) | pre-fix turns= 6144 (6.000/event)
E3 50% of 1,024 events published to a coroutine subscriber: batched turns= 1048 (1.023/event) | pre-fix turns= 6146 (6.002/event)
```

So the cost after the fix is about two turns per published event, and a batch restarts at each one. The plan knows the mechanism (D-4, OPEN 3) but states the target without it. C3 passing in the container proves the code is deployed; it says nothing about the live turn cost, which depends on the trade and quote share nobody has measured. Still at least a six-fold gain at a 50% share. The real trade body has more awaits than `publish` (`absorption`, `delta`, `svi`, `check_signal_levels`); whether those suspend was not measured here.

### MIN-4. The 10 ms bound is asserted off its boundary

Evidence: **applied**.

`test_hands_the_loop_back_once_a_batch_has_run_10_ms` asserts `longest <= 16` (`test_idle_ticks.py:178`) where the code yields 10. Mutant RD (`>=` to `>` at `nats_feed.py:573`) survives; RC (`0.010` to `0.016`) is killed, so the unpinned band is roughly 10 to 15 ms. The slack is there for float accumulation in the 1 ms fake clock; an integer-tick clock would let the assertion sit on the boundary. Matter of taste as to whether a few milliseconds of drift matters.

### MIN-5. The fallback path's idle tick has no test

Evidence: **applied**.

Mutant RE deletes `yield None` from the pending-Task path (`idle_ticks.py:33`). Result: 11 passed. The only test on that path is the replay test, with `speed=0`, which never idles. This path is now `SyntheticFeed` and `ReplayFeed` only, so production does not run it, and it had no test before the range either; the prefactor moved it without adding one.

### MIN-6. Tasks spawned from an MBP body now start at the end of the batch, not after the event

Evidence: **analytic**.

Before, the loop turned six times between two events, so anything an MBP body scheduled with `publish_sync` ran before the next event was applied. Now it runs after up to 255 more events (or 10 ms). `level_reaction_monitor.on_book` reaches `self.event_bus.publish_sync(event)` at `src/booksmart/indicators/liquidity/level_reaction.py:1111`. Order among those tasks is kept (FIFO), and each event object carries its own data, but a subscriber that reads the live `order_book` when it runs now sees a book up to a batch newer than the one that fired the event. I did not census every `publish_sync` and `create_task` reachable from the MBP body, and did not trace what the `LevelReactionEvent` subscribers read. D-6 ("batching changes when the loop gets a turn, not what runs per item") is right about the consumer and silent about this.

### MIN-7. What the untested call site leaves open

Evidence: **analytic**.

`main.py:6643`. What nothing in the range would catch:

- The dispatch is by `getattr`, so any `feed` object that answers `stream_batched` takes the batched path. Production is a bare `NatsFeed` (`main.py:2565`; a grep for `stream_batched` over `src/` returns only its definition and the `getattr`), so this is correct today and unguarded tomorrow.
- A stopped consumer is silent, as P13 says, and that is unchanged by the range: `feed_task` (`main.py:6760`) is referenced until shutdown, so asyncio never logs "exception was never retrieved", and the watchdog's `watch` loop simply ends when the task is done (`consumer_stall.py:144`). After this range the stream adds no raise site I can find that the old one lacked.
- The import sits at the top of `process_feed` (`main.py:6579`), so a missing module would kill the task at process start, not at 22:00Z, and equally silently. C7's positive sign (a `large_trade.pipeline_observability` line after 22:00Z) does cover this, and so does `callsite_check.py`. C7 is the only guard, and it needs trades to be printing.
- `test_defaults_to_one_second` reads the function's signature, which pins the default and not that `process_feed` uses it.

## Mutants applied (worktree `bs-queue-batch`, host 3.12.10, each reverted; `git status --porcelain -- src tests` empty after each)

| # | edit | result | reading |
|---|---|---|---|
| RA | `except asyncio.CancelledError: return` added in `stream_batched` | survived, 11 passed | MIN-1 |
| RB | `get_nowait()` fast path replaced by `raise asyncio.QueueEmpty` | survived, 11 passed | MIN-2 |
| RC | `_MAX_BATCH_SECONDS = 0.016` | killed by `test_hands_the_loop_back_once_a_batch_has_run_10_ms` | bound is pinned to within about 5 ms |
| RD | `>= _MAX_BATCH_SECONDS` to `>` | survived | MIN-4 |
| RE | `yield None` removed from the fallback path in `idle_ticks.py` | survived | MIN-5 |
| RF | `taken` reset only once it reached 256 | survived | near-equivalent: costs at most one extra turn per 256 events for a consumer that suspends on every event; not a finding |
| RG | `aclosing` removed from `idle_ticks.py:23` | survived | equivalent for every caller in the range, which all close or exhaust the outer generator; not a finding |
| RH | extra early return after an idle tick when disconnected | survived | my mutant was a no-op addition, not a removal of a guard; discard it |

## The eleven tests, one production edit each

| test | edit that fails it | note |
|---|---|---|
| `test_arrives_whole_and_in_order` | plan's M4 | sound |
| `test_of_1024_events_costs_the_loop_at_most_16_turns` | plan's M5 | sound for a body that never suspends; see MIN-3 |
| `test_never_runs_past_256_events_without_a_loop_turn` | `taken >= 256` to `> 256` gives 257 (analytic); M2 applied by the caller | on the boundary |
| `test_hands_the_loop_back_once_a_batch_has_run_10_ms` | M3, M10, RC | off the boundary, MIN-4 |
| `test_does_not_add_a_turn_for_a_consumer_that_yields_on_every_event` | M11 | uses 200 events, so only the time half of "from the loop's last turn" is pinned; the count half is RF, which is harmless |
| `test_an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn` | M5 | discards the cancel result, MIN-1 |
| `test_stops_at_a_disconnect_and_leaves_the_rest_queued` | M7 | stronger than it looks: no loop turn happens between the ten takes and the disconnect, so it pins the per-event check, not a per-batch one (analytic) |
| `test_a_silent_feed_yields_idle_ticks_and_then_the_late_event` | M6, M12 | under M12 it passes or fails by spinning for two real seconds; fine as a kill, slow as a failure |
| `test_idle_ticks_resume_after_a_backlog_and_nothing_is_repeated` | M6 | sound |
| `test_defaults_to_one_second` | M9 | reads a signature; pins the constant, not the call site |
| `test_a_replay_feed_runs_through_the_same_stream` | M8 | never idles, MIN-5 |

No test asserts on private state; `_connected`, `_enqueue_event` and `_on_disconnected` arrange only. The probe reads `_event_queue` to arrange, which is fine for a probe.

## Python 3.11 against 3.12

- **Measured the same on both:** the eleven tests, the probe's three figures, E1 (no event lost, cancel propagates), E2, and E3 for the batched path.
- **Differs, by design:** the fallback path costs 6 turns per event on 3.11 and 3 on 3.12 (`pre-fix turns=6144` above against the plan's 3,072 on the host). After this range only non-NATS feeds run it.
- **Differs, and the host cannot see it:** `asyncio.wait_for` makes a Task on 3.11 and not on 3.12, so a later swap of `asyncio.timeout` for `wait_for` would stay green on the host. The plan says this; RB shows the general form (a per-event cost that is not a turn is invisible to these tests on either version).
- **Host-only artefact, not a product concern:** `time.monotonic` on Windows 3.12 ticks at about 15.6 ms, so the real 10 ms bound is quantised on the host. The one test of the time bound injects its clock, and the containers are Linux. (analytic)
- Nothing in the new source or the test file uses a 3.12-only construct; the 3.11 run is the evidence.

## Refuted suspicions

- **The idle timeout racing a `put` loses or repeats an event.** E1 aims 2,000 puts at the timeout deadline: `sent=2000 got=2000 in_order=True left_in_queue=0` on 3.11.15 (2,022 idle ticks interleaved) and on 3.12.10. The mechanism agrees: `Queue.get()` takes the item only after the wait returns, and the `yield` is outside the `async with`. I can't show how many of the 2,000 landed in the same loop iteration as the timeout.
- **`sleep(0)` could return before the `call_soon` marker ran, and spin.** The marker is queued before the task's own wake-up, and a spin would only cost another `sleep(0)`. The probe's 5,000 events in 19 turns shows it does not happen. Mechanism plus measurement.
- **The gate-close `break` leaves an orphan generator that still reads the queue.** The outer generator is dropped at the `break`, the loop's finaliser closes it, `aclosing` closes the inner one, and the new path holds no event taken ahead (the old one could hold one, P29). Analytic.
- **A reconnect swaps the queue under a live stream.** `_event_queue` is assigned once, at `nats_feed.py:336`; `disconnect()` drains it in place and `_on_reconnected` only sets the flag. Grep.
- **A disconnect on a silent feed hangs the stream.** It waits out the idle interval, yields one `None`, and ends; the old path ended within the same second without the `None`. The body does nothing with a `None` but tick. Analytic; no test covers it.
- **The watchdog could call a deep backlog a stall.** It ticks once per item, and the stream never goes longer than a batch without yielding. Analytic.
- **The stream could raise into `process_feed` where the old one could not.** I found no new raise site; the body is still wholly inside `try/except Exception` (`main.py:6648` to `:6741`). Analytic.

## Would I deploy it

Yes. The code does what the plan says, loses nothing, cancels cleanly, behaves the same on 3.11 and 3.12, and is a large gain at every loop speed I measured. Go in knowing three things: the overflow may persist on a slow loop because of the 256 cap (MAJ-1), the live gain depends on a trade and quote share nobody has measured (MIN-3), and C7 is the only thing between a wrong call site and a silent stop (MIN-7).
