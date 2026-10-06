# The feed queue keeps room that quotes can't use

## STATUS

- **STATUS:** merged to `main` as `0a3de0c9` and pushed. In no image yet, so not live.
- **LAST UPDATED:** 2026-10-06T09:45:50Z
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
  - The full suite at `3d6837c4`: `9299 passed, 1 skipped, 26 deselected`, exit 0; ruff passes.
  - The review of `ac0b2bc1..3d6837c4`, `docs/queue-surge-reserve-code-review-2026-10-06.md`: no
    blocker, two majors, five minors. Its lines resolve with `git show 3d6837c4:<path>`.
  - `99c40c78` on `queue-reserve`: the review's two tests. 1 failed (one quote in 16), 4 passed.
  - `89724216` on `queue-reserve`: the review fix. 530 passed over the feed and heatmap files.
    Twelve mutants on it, all killed (the Mutants section).
  - `506502c9` on `main`: the D637 row.
  - The full suite at `89724216`: `9301 passed, 1 skipped, 26 deselected`, exit 0; ruff passes.
  - `0a3de0c9` on `main`: the merge. 504 passed over `tests/feeds`, `tests/heatmap` and the two
    `tests/integration` feed files on it; ruff passes.
- **NEXT:** nothing runs. The change goes live with the next deploy from `main`, which the intel
  session owns. At the first cash close on the new image, run D637's gate: read the ES
  container's `pipeline_observability` lines for 19:59Z to 20:01Z and compare peak
  `event_queue_depth` and `dropped_from_queue_by_type` with the close of 2026-10-05. No trade
  evicted is the pass. To see whether an image carries the change:
  `git merge-base --is-ancestor 0a3de0c9 <the image's commit>`.
- **DECIDED:** see the section below.
- **OPEN:** the worktree `D:\bs-worktrees\bs-queue-reserve` and the branch `queue-reserve` are
  merged and can be removed on the operator's go. The deploy is not this session's.

## CONTRACT

**FROZEN:** 2026-10-06

**AMENDED:** D637 the code review found that stopping quotes outright at 50,000 leaves the
consumer a whole backlog against one frozen quote, so deliverable 1 lets one quote in 16 enter
past that limit; check 3 names the test files, because the book-unseed mutant is killed by the
existing file.

Deliverables:

1. `NatsFeed`'s event queue has a bound of 200,000 events. A quote is admitted while fewer than
   50,000 are queued, and past that one quote in 16 is admitted, up to the bound. A trade or a
   book update is admitted up to the bound.
2. At the bound, the behaviour is today's: an arriving trade or book update evicts the head.
3. The counters keep their meaning: a shed quote counts in `queue_overflow_drops` and in
   `queue_overflow_drops_by_type["bbo"]`; `dropped_from_queue_by_type` counts evictions only.
4. A `Dnnn` row in `docs/work-inventory.md`.

Checks that decide done:

1. `tests/feeds/test_queue_reserve.py` fails before the change for the reasons the Red section
   states, and passes after it.
2. The existing queue tests pass with no edit: `tests/feeds`, `tests/integration/test_nats_feed.py`,
   `tests/integration/test_nats_feed_status.py`, `tests/heatmap/test_divergence.py`.
3. Each mutant in the Mutants section is killed by a test in the new file or in
   `tests/feeds/test_book_eviction_unseed.py`.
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
| P7 | The existing queue tests arrange a queue of size 1 and send it quotes, trades, and book updates. | measured | `Grep` for `_event_queue =` under `tests`: three files, `maxsize=1` each | 2026-10-06 |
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

After the review the set grew to twelve, applied to `89724216` (scratchpad `mutants2_2a305b44.py`),
all killed. Test 4 is "one quote in 16 still enters" and test 5 is "at the bound".

| # | Mutant | Killed by |
|---|---|---|
| N1 | trades and book updates stop at the quote limit | tests 1, 2, 3, 5 |
| N2 | quotes have the whole bound | tests 2, 4 |
| N3 | bound 128,000 with the same quote limit | test 5 |
| N4 | bound 200,001 with the same quote limit | test 5 |
| N5 | quote limit 50,001 | test 2 |
| N6 | quote limit 49,999 | tests 2, 3, 4, 5 |
| N7 | a quote with no room isn't counted | tests 2, 4, 5 |
| N8 | the eviction no longer unseeds the book | three tests of `test_book_eviction_unseed.py` |
| N9 | one quote in 8 | test 4 |
| N10 | no quote enters past the limit | test 4 |
| N11 | a sampled quote ignores the bound | test 5 |
| N12 | at the bound everything is shed and nothing evicts | test 5 and the unseed tests |

## DECIDED

- **Room, not a smarter eviction.** Evicting the oldest quote in place of the head needs a scan of
  the queue or a second structure, on the thread that is already the bottleneck. Room that quotes
  can't use is one comparison per event.
- **Book updates share the room with trades.** The operator's words name trades. Leaving book
  updates out would mean shedding the arriving update between the two limits, which changes what
  the heatmap's divergence monitor counts and when the book loses its seed. Sharing the room keeps
  every counter's meaning and also keeps the book seeded through the close (P1: 45,812 evictions).
- **One quote in 16 past the quote limit** (after the review's F1). Stopping quotes outright
  left the consumer 100,000 or more events against one frozen quote, and the divergence monitor's
  suppression ended with 50,000 of them still queued. At the close's mix, where quotes were 32%
  of arrivals, one in 16 is a quote about every 50 events, which is what the old code's longest
  run without a quote was in the reviewer's simulation (39 to 65).
- **The review's minors.** F5 (three comments) and F6 (the unused attribute) are fixed in
  `89724216`. F3 (the lag is unpriced) and F4 (the replay script's exclusion spans) are gates on
  D637. F7 is corrected in this file.
- **No second review round.** The fix is 13 lines in the function the review read, each new
  behaviour has a test that failed first or a mutant that it kills, and twelve mutants were
  applied to the fixed code.
- **150,000 of room.** About twice P2's 77,122. In memory, by P6: 47 MB if every reserved slot
  holds a one-level update, and up to 312 MB if every one held a ten-level image. The cost is lag: a consumer that is behind by more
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
