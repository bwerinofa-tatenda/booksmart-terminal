# The feed queue keeps room that quotes can't use

## STATUS

- **STATUS:** red and green are committed on the branch and the six mutants are killed. The full
  suite and the review are running. Not merged, not deployed.
- **LAST UPDATED:** 2026-10-06T09:26:31Z
- **DONE:**
  - `838b9c93` on `main`: this spec, the ruling, and the pointer in the track C plan.
  - `261793e9` on `queue-reserve`: the red tests. 3 failed, each for its stated reason (test 1
    read `evicted {'trade': 1, 'bbo': 1000}`).
  - `3d6837c4` on `queue-reserve`: the change. 408 passed over `tests/feeds`, the three
    `tests/integration` feed files, two `tests/heatmap` files and `tests/test_core_logging.py`,
    with no existing test edited.
  - Mutants M1 to M6, each applied to `3d6837c4` and reverted: all killed. M1 by all three new
    tests, M2, M4 and M5 by test 2, M3 by tests 2 and 3, M6 by three tests of
    `test_book_eviction_unseed.py`. The script is scratchpad `mutants_2a305b44.py`.
- **NEXT:** two things are running, started 2026-10-06T09:26Z.
  1. The full suite and ruff in the worktree `D:\bs-worktrees\bs-queue-reserve` at `3d6837c4`,
     as a background job of this session. Its output is scratchpad `suite-queue-reserve.txt`;
     the last lines hold `pytest exit=` and `ruff exit=`. If the file has no `pytest exit=` line
     and no python process runs, the job died: run it again, outside 13:25Z to 20:00Z.
  2. A review by `opus-code-reviewer` of `ac0b2bc1..3d6837c4` on `queue-reserve`, against this
     spec. Scope: `_enqueue_event` in `src/booksmart/feeds/nats_feed.py`, its callers, the
     readers of the two counters, and `tests/feeds/test_queue_reserve.py`. Its report goes to
     `docs/queue-surge-reserve-code-review-2026-10-06.md`; `ls` of that path shows whether it
     left anything. Its line citations resolve with `git show 3d6837c4:<path>`.

  Then: fix what the review finds in one batch, allocate the `Dnnn` row, and merge
  `queue-reserve` into `main` if both are clean.
- **DECIDED:** see the section below.
- **OPEN:** nothing blocks the work. The deploy is not this session's.

## CONTRACT

**FROZEN:** 2026-10-06

Deliverables:

1. `NatsFeed`'s event queue has a bound of 200,000 events, and a quote is admitted only while
   fewer than 50,000 are queued. A trade or a book update is admitted up to the bound.
2. At the bound, the behaviour is today's: an arriving trade or book update evicts the head.
3. The counters keep their meaning: a shed quote counts in `queue_overflow_drops` and in
   `queue_overflow_drops_by_type["bbo"]`; `dropped_from_queue_by_type` counts evictions only.
4. A `Dnnn` row in `docs/work-inventory.md`.

Checks that decide done:

1. `tests/feeds/test_queue_reserve.py` fails before the change for the reasons the Red section
   states, and passes after it.
2. The existing queue tests pass with no edit: `tests/feeds`, `tests/integration/test_nats_feed.py`,
   `tests/integration/test_nats_feed_status.py`, `tests/heatmap/test_divergence.py`.
3. Each mutant in the Mutants section is killed by a test in the new file.
4. `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`
   pass in the worktree.
5. A review by `opus-code-reviewer` of the branch range, with no open blocker, before the merge.

Anti-goals:

- No change to `BaseFeed`, to `stream()` or `stream_batched()`, to the consumer, or to the options
  feed's own queue.
- No scan of the queue and no second queue: admission stays O(1), on a thread that is already
  the bottleneck.
- No change to what a full queue does to the book's seed state.
- No config key. The two numbers are constants.
- The NQ headroom fix (host load in cash hours) is not here.
- No deploy.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | At the ES cash close of 2026-10-05, 14,778 trades and 45,812 book updates were evicted from the queue head, and 16,532 queued quotes with them. | measured | `docker logs --tail 6000 booksmart-booksmart-es-1`, the `dropped_from_queue_by_type` field of the 20:01:09Z `pipeline_observability` line; the 19:59:09Z line holds `{}` | 2026-10-06 |
| P2 | In the same burst 61,972 book updates, 36,903 quotes and 15,150 trades arrived at a full queue: 77,122 events that aren't quotes. | measured | the same line, `queue_overflow_drops_by_type` | 2026-10-06 |
| P3 | A quote arriving at a full queue is shed. Any other arrival evicts the head, whatever the head is. | mechanism | `src/booksmart/feeds/nats_feed.py`, `_enqueue_event` | 2026-10-06 |
| P4 | The queue's bound is 50,000 and it is set in one place. | measured | `Grep` for `_event_queue` under `src/booksmart`: one construction, `nats_feed.py:336` | 2026-10-06 |
| P5 | Nothing outside the feed compares the queue depth with 50,000. The book repair reads the depth against its own `_REPAIR_MAX_DEPTH`. | measured | `Grep` for `event_queue_depth` and `50_000` under `src`, `config`, `scripts`, `frontend/src` | 2026-10-06 |
| P6 | A queued trade holds about 206 bytes, a one-level book update 313, and a ten-level-a-side image 2,079. | measured | `tracemalloc` over 50,000 of each, scratchpad `evsize_2a305b44.py` | 2026-10-06 |
| P7 | The existing queue tests arrange a queue of size 1 and send it quotes, trades and book updates. | measured | `Grep` for `asyncio.Queue(` under `tests`: three files, `maxsize=1` each | 2026-10-06 |
| P8 | With 150,000 events of room above the quote limit, Monday's ES close loses no trade and no book update. | mechanism | P2: 77,122 arrivals fit even if the consumer took nothing in those 17 s | 2026-10-06 |
| P9 | The same room covers NQ's in-session burst of 46,829 arrivals at a full queue. | mechanism | `docs/queue-bursts-diagnosis-2026-10-06.md`, the 14:34:52Z row; the count includes quotes, so the events that aren't quotes are fewer | 2026-10-06 |

Not measured, and it matters: the consumer's rate during the surge (the diagnosis says so too).
P8 doesn't depend on it.

## The change

One file, `src/booksmart/feeds/nats_feed.py`.

- Two module constants: the queue's bound, 200,000, and the part of it that quotes can't use,
  150,000. The feed holds the second as an attribute so a test can arrange a small one.
- `_enqueue_event` computes the limit for the arriving event: the bound for a trade or a book
  update, the bound less the reserve for a quote. Below the limit the event is queued. At or above
  it the event counts as an overflow, and then a quote is shed and anything else evicts the head,
  as today.
- The overflow warning prints the depth beside the bound, because a quote is now shed below it.

With a queue of size 1 the quote limit is below zero, so a quote is always shed there. Every
existing test that sends a quote sends it to a full queue, so they don't move (P7).

## Red

`tests/feeds/test_queue_reserve.py`, small, on the real feed with its real constants. Events are
read from `stream_with_idle_ticks(feed)` and counters from `get_status()`.

1. **A queue at the quote limit still takes trades and book updates.** Queue one trade, then
   49,999 quotes. Send 1,000 book updates and one trade. Assert `dropped_from_queue_by_type` is
   empty, the book still reads seeded, and the first event out of the stream is the first trade.
   Today it fails: the first book update evicts the trade at the head.
2. **Quotes are shed while the reserve is in use.** Queue 50,000 quotes, send one more, then 10
   trades, then one more quote. Assert the depth is 50,010 and `queue_overflow_drops_by_type` is
   `{"bbo": 2}`. Today it fails: the depth stays 50,000 and the trades evict quotes.
3. **The reserve holds Monday's ES close.** Queue 50,000 quotes, then send 61,972 book updates and
   15,150 trades. Assert no eviction and a depth of 127,122. Today it fails on 77,122 evictions.

## Mutants

Applied to the green code one at a time, each reverted, the whole new file re-run each time, and
`tests/feeds/test_book_eviction_unseed.py` with it.

| # | Mutant | Killed by |
|---|---|---|
| M1 | the reserve is taken from every event's limit | test 1 |
| M2 | the reserve is taken from no event's limit | test 2 |
| M3 | the bound is 100,000 | test 3 |
| M4 | a quote is admitted at exactly the limit (`<=`) | test 2 |
| M5 | a shed quote isn't counted | test 2 |
| M6 | the eviction no longer unseeds the book (the old guard, re-run) | `test_book_eviction_unseed.py` |

## DECIDED

- **Room, not a smarter eviction.** Evicting the oldest quote in place of the head needs a scan of
  the queue or a second structure, on the thread that is already the bottleneck. Room that quotes
  can't use is one comparison per event.
- **Book updates share the room with trades.** The operator's words name trades. Leaving book
  updates out would mean shedding the arriving update between the two limits, which changes what
  the heatmap's divergence monitor counts and when the book loses its seed. Sharing the room keeps
  every counter's meaning and also keeps the book seeded through the close (P1: 45,812 evictions).
- **150,000 of room.** About twice P2's 77,122. Worst case in memory, by P6: 47 MB if every
  reserved slot holds a one-level update. The cost is lag: a consumer that is behind by more
  events delivers them later, complete. Today it delivers them holed.
- **The quote limit stays 50,000**, so quote behaviour doesn't change.
- **No prefactor commit.** No code moves between functions or files; the change is inside one
  function.
- **Review need check: needed.** The change reaches the running feed on all three products and
  guards data integrity. Scope: `nats_feed.py`'s `_enqueue_event`, its callers, and the readers of
  the two counters. It runs before the merge.
- **Worktree and branch.** The code is on `queue-reserve`, so `main` doesn't carry it until the
  review has passed. The records are committed on `main`.

## OPEN

- Whether the merge lands before the deploy of 2026-10-06, 21:00Z to 22:00Z, which another session
  owns. If the review has passed and the suite is green by then, it merges and ships with it.
