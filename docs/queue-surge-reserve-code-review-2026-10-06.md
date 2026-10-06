# Code review: the feed queue's reserve (`queue-reserve`)

## STATUS

- **STATUS:** complete
- **LAST UPDATED:** 2026-10-06T09:33:16Z
- **TOOLS:** PowerShell live throughout (`git rev-parse HEAD` printed `3d6837c491f66596cba0abc5dd4f8daa9b6ea2a0` in the worktree, first and last). Bash not used. Every mutant below was **applied and run**, on a `git archive` export of `3d6837c4` in the scratchpad, never on the worktree (a full suite was running there). Claims I could not execute are marked **analytic** at the claim.
- **RANGE:** `ac0b2bc1..3d6837c4` on `queue-reserve` (red `261793e9`, green `3d6837c4`), worktree `D:\bs-worktrees\bs-queue-reserve`. Spec: `tasks/queue-surge-reserve-2026-10-06.md` at `main`. Every `file:line` is against `3d6837c4`.
- **DONE:** diff and spec read; all depth and counter readers read; nine mutants applied; one admission simulation run; Premises table checked. Worktree `git status --short` empty at the end; scratch export deleted.
- **NEXT:** nothing. The caller adjudicates.

## Verdict

No blocker. Two majors: the change creates a long stretch of events with no quote in it, which the spec says doesn't happen, and the bound of 200,000 is pinned by no test. Five minors. 12 suspicions raised, 7 survived, 5 refuted (listed at the end).

## Findings

| # | Sev | Where (`3d6837c4`) | Finding | Evidence |
|---|---|---|---|---|
| F1 | major | `src/booksmart/feeds/nats_feed.py:1203-1216`; readers `src/booksmart/heatmap/divergence.py:78-110`, `src/booksmart/main.py:6717-6739` | **Quote behaviour does change, against DECIDED ("The quote limit stays 50,000, so quote behaviour doesn't change").** Before, a quote was admitted whenever the consumer had freed a slot, so quotes stayed interleaved through an overflow. Now no quote is admitted from the moment the depth reaches 50,000 until it drains back below it, and trades and book updates keep entering all that time. The consumer then processes one unbroken stretch of trades and book updates against a quote frozen at the start of it. Two consequences. (a) Every reader of `order_book.get_bbo()` (absorption detector, `cob`, the liquidity heatmap, `level_reaction`, the sampler's mid) reads a stale quote for the whole stretch; I did not trace what each does with it. (b) The divergence monitor's M8 suppression only holds while the shed-quote counter is rising. Once the depth is under 50,000 the counter stops, but about 50,000 quote-free events are still queued, so the book moves against a frozen quote with suppression off and `FLAG_DIVERGED` fires on a healthy book (**analytic** for the firing itself; the stretch is simulated). | Simulation, `_enqueue_event` old and new copied into scratchpad `rev_qr_sim.py`, P2's arrival mix, consumer rate **assumed** (it is measured nowhere) at 0.25 and 0.5 of arrivals. Longest run of consumed events with no quote: old 39 to 65, new 115,915 to 174,770. Of that run, consumed after sheds stopped: old 0, new 50,000 to 50,034. Evicted trades: old 11,777 to 12,285, new 0. Fix is a design call: for example admit every k-th quote above the limit with an O(1) counter, or keep the monitor suppressed until the events queued during the shed have been consumed. |
| F2 | major | `tests/feeds/test_queue_reserve.py:115-131`; spec Mutants M3 | **No test pins the bound of 200,000, or deliverable 2 at the real size.** Test 3 needs only 127,122 slots, and M3 (bound 100,000) sits below that, so the test chose its own mutant. No new test reaches the bound, so "at the bound an arriving trade evicts the head" is pinned only by the old size-1 tests. | Applied: **R1** bound 128,000 with reserve 78,000: `3 passed` in the new file and `103 passed` in the existing queue tests. **R8** bound 200,001 with reserve 150,001: same, survives everything. **R5** (at its limit every event is shed, nothing evicts): new file `3 passed`; killed only by 11 existing size-1 tests. Fix: one test that fills to the bound, sends one trade, and asserts depth 200,000 and one eviction. |
| F3 | minor | `src/booksmart/feeds/nats_feed.py:41-42`, `:1192`; `src/booksmart/monitoring/service.py:717-724` | **The lag the spec accepts is not priced and nothing gates on it.** The consumer can now be up to 200,000 events behind instead of 50,000. `_last_tick_time` is stamped before the queue (`:1192`), so `feed.last_tick_age_seconds` reads fresh however deep the queue is, and the depth gauge is "observation only". The spec lists the consumer rate as not measured, and that is the number that turns 150,000 events into seconds. | Read, not run. The simulation's peak depth was 90,151 to 114,742 under the assumed rates. |
| F4 | minor | `scripts/replay_value_area_acceptance.py:119-127`, `:905-907`; `src/booksmart/monitoring/service.py:726-728` | **The total `queue_overflow_drops` now rises with no trade or book update lost**, which is the common case of every surge after this change. D626's parity check opens an exclusion span, to the next process start or the end of the CME day, on any rise of that total, so it will now exclude spans that lost nothing. The comment at `service.py:726` ("how much market data was destroyed") has the same reading. Deliverable 3 holds to the letter; the operational meaning of the total shifts. P5's grep covered the depth and `50_000`, not the readers of the total. | Read. In the simulation the new code shed 55,604 to 83,655 quotes with zero evictions. |
| F5 | minor | `src/booksmart/monitoring/service.py:720`; `src/booksmart/feeds/nats_feed.py:1211`; `src/booksmart/heatmap/divergence.py:12-15` | **Three comments the change made false and didn't update.** "only this one buffers (50k slots)"; "A full queue costs exactly one event" (the branch now also runs for a quote at 50,000 of 200,000); "an MBP evicts the oldest event" under overflow (not between the two limits). | Read. |
| F6 | minor | `src/booksmart/feeds/nats_feed.py:343`, `:1204` | **`_event_queue_reserve` is an instance attribute with no second reader.** The spec says it exists "so a test can arrange a small one", and no test does (`Grep` for `_event_queue_reserve` under `tests`: no match). The existing size-1 tests work because the quote limit goes to -149,999, by accident rather than by arrangement. A related latent edge, **analytic**: `asyncio.Queue()` with no bound has `maxsize == 0`, so every event would count as an overflow and evict the head; no test or product code builds one today. | Grep; `tests/integration/test_nats_feed_status.py:131`, `:186`, `tests/integration/test_nats_feed.py:721`, `tests/feeds/test_book_eviction_unseed.py:69` are all `maxsize=1`. |
| F7 | minor | spec, Premises and CONTRACT | **Three inaccuracies in the spec, none changing the result.** P7's evidence says "three files": `Grep` for `asyncio.Queue(` under `tests` returns five (it also finds `tests/options/test_rithmic_feed.py:418` and `tests/test_replay_seeder.py:857`, the second at `maxsize=50_000`, neither a `NatsFeed` queue); three is right for `_event_queue =`. DECIDED's "worst case in memory, 47 MB" is the one-level case; by P6's own 2,079 bytes, 150,000 ten-level images are 312 MB (**analytic**, arithmetic on P6). CONTRACT check 3 says each mutant is killed "by a test in the new file" and M6 is killed by `test_book_eviction_unseed.py`. | Grep output; arithmetic. |

## Mutants I applied

All on the export of `3d6837c4`; module path confirmed as the export's; baseline `106 passed`. "Existing" is `tests/feeds/test_book_eviction_unseed.py`, `tests/integration/test_nats_feed_status.py` and `tests/integration/test_nats_feed.py`.

| # | Mutant | New file | Existing |
|---|---|---|---|
| R0 | the parent's `nats_feed.py` (red check) | 3 failed | 103 passed |
| R1 | bound 128,000, reserve 78,000 | **survives** | **survives** |
| R2 | an event past its limit doesn't bump the total | survives | killed (3) |
| R3 | book updates stop at the quote limit | killed (tests 1, 3) | killed (1) |
| R4 | trades stop at the quote limit | killed (all 3) | killed (1) |
| R5 | at its limit everything is shed, nothing evicts | survives | killed (11) |
| R6 | reserve 149,999 (quote limit 50,001) | killed (test 2) | survives |
| R7 | reserve 150,001 (quote limit 49,999) | killed (tests 2, 3) | survives |
| R8 | bound 200,001, reserve 150,001 | **survives** | **survives** |

The quote limit of 50,000 is pinned on both sides (R6, R7). The bound is not pinned at all (R1, R8). The spec's six mutants are sound as far as they go; the missing ones are R1 and R8.

## Refuted suspicions

| Suspicion | Check | Result |
|---|---|---|
| A deeper queue backs up into the NATS pending limits (`nats_feed.py:230-231`, 500,000 messages and 128 MiB a subscription). | `_on_tick_message` (`:1164-1197`) only ever calls `put_nowait`, so it never waits on the queue. | Queue depth exerts no back-pressure on the subscription. Unchanged by the diff. |
| P8 undercounts: non-quote events that found a free slot before the change also need room now. | Each such admission was paid for by one consumer pop, so peak depth is at most 50,000 + 77,122 at the same consumer rate. | P8 holds. The simulation agrees: zero evictions, peak 90,151 to 114,742. P1 and P2 are also self-consistent: 14,778 + 45,812 + 16,532 = 77,122 = 61,972 + 15,150. I did not re-read the container log. |
| The book repair's `depth > _REPAIR_MAX_DEPTH` (`book_reseed.py:223`) assumed a 50,000 queue. | Read. It compares with its own 1,000. | Fine. With no eviction the book doesn't lose its seed, so the repair has less to do. |
| Something parses the old overflow warning text. | `Grep` for `event queue overflow` under `src`, `scripts`, `tests`, `config`, `deploy`. | Only the logger call itself. |
| The red commit doesn't fail for the stated reasons, or an existing test was edited to go green. | R0; `git diff --stat ac0b2bc1..3d6837c4` shows two files. | 3 failed on the parent's code, 103 existing pass untouched. |

One matter of taste, for discounting: the new tests act through `feed._enqueue_event` and not through `_on_tick_message`. They assert through `get_status()`, the stream and `book.is_seeded()`, which is the right seam, and the existing queue tests act the same way.
