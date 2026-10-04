# Repair the order book after a queue overflow evicts book updates

```
STATUS: DEPLOYED 2026-09-30T07:49Z and seen working in the logs on all three products. The heatmap flag check is left. D621.
LAST UPDATED: 2026-10-04T05:25Z, after the log check. Before that, 2026-09-30T08:00Z after the ES recreate.
LIVE CHECK (2026-10-04, full `docker logs` of each product, 2026-09-30T07:49Z to 2026-10-03T07:46Z): `book.repair_requested` NQ 19 (09-30 8, 10-01 6, 10-02 5), ES 13, GC 5. Each was followed by `book.reseed_seeded` except 6 on NQ that ended `book.reseed_timeout` (09-30 4, 10-01 2). No `book.repair_failed` and no `book.repair_cap_reached` on any product. NOT measured: whether the heatmap columns return to normal flags after a repair, because the whole stack, the database included, has been stopped since 2026-10-03T07:46Z (every container exited cleanly; not by this session, and no record of it under `tasks/`).
ES ON: `fa940e61` sets `BOOK_RESEED_ENABLED: "true"` on `booksmart-es` (operator ruling 2026-09-30, "turn it on"). ES alone recreated (`up -d --no-deps --force-recreate booksmart-es`, rc 0; `.env.prod` unchanged since 09-23): created 07:58:51Z, started 07:58:54Z, restart count 0, env `BOOK_RESEED_ENABLED=true`. Its startup reseed ran (`book.reseed_skipped_seeded: ESZ6:CME level_count=1168`, 07:59:51Z).
DEPLOYED: `deploy.ps1 -Force` from `8073c540`, `deploy-exit=0 end 2026-09-30T07:51:58Z`, health gate PASSED on five containers. Image `booksmart-booksmart` created 07:49:14Z (old 2026-09-28T08:52:45Z). The three products created 07:49:30Z and started 07:49:46Z, restart count 0; caddy recreated 07:49:47Z; `frontend/dist` swapped 07:48:56Z with `dist.rollback` from 09-28. NQ's startup reseed ran as before (`book.reseed_skipped_seeded: NQZ6:CME level_count=2033`, 07:50:36Z); no error in the NQ tail.
DONE: `docs/nq-rth-divergence-2026-09-30.md` (`a34b4fe9`, `30f63037`), the diagnosis. The plan `1a97ffbe`. Implementation fast-forwarded onto main: `ca71e1b7` prefactor, `c365be10` red, `23f60ef4` green, `bc1c81da` red, `7f536b80` green. Mutation routine 26 of 26 killed (below); I re-ran E1 and R3 myself on main, both killed, tree clean. Gates at `7f536b80`: `ruff check --no-cache src scripts tests` All checks passed; C4 set 111 passed; full suite 9049 passed, 1 skipped, 26 deselected (baseline at `1a97ffbe` 9025 passed, 1 skipped; the delta is the 24 new tests). `.env.prod` (09-23) predates every product container (09-28), so nothing is staged; the rebuild ships only `ca71e1b7`, `23f60ef4`, `7f536b80`, and the frontend build carries D620's three commits.
NEXT: once the stack is up again (the operator's call; it was stopped on 2026-10-03), query the heatmap column store for NQ's flag mix around the repair times of 2026-10-02 and confirm the columns return to normal flags within a few minutes of each `book.reseed_seeded`. Then look at NQ's 6 reseed timeouts: whether the book stayed unseeded until the next request.
DECIDED: operator go in words 2026-09-30 (`tasks/operator-rulings.md`), my recommendation (D298). Plan on `opus-planner`; implement on Sonnet at high for this task only; no review step, by the operator's ruling. The deploy carries D620 (the drop-dim renderer change, green on main) as well. ES kept `BOOK_RESEED_ENABLED=false` (the C3 control) through the deploy (Risks b); the operator then ruled it on, my recommendation (D298), and ES is no longer the control.
OPEN: none. The five work-inventory candidates in Risks are filed with the Dnnn at Step 7.
```

<!-- Planner progress (the STATUS block above belongs to the dispatching session):
PLANNER: complete. TOOLS: Bash returned empty on `git rev-parse HEAD` 06:55Z; PowerShell answered bcd327caaa36833aedf9c7af86e9f0db1ed84531 at 2026-09-30T06:55:11Z and again at 07:28:15Z.
SECTIONS ON DISK: CONTRACT (no FROZEN line, by the operator's instruction); Premises (P1-P42); Decisions (DC1-DC13); Steps (1-7, with the Step 6 mutant tables); Risks and escalation; Working notes (N1-N20). LAST WRITE 2026-09-30T07:28:15Z.
Steps' find texts, constructors and gate behaviour were re-checked against bcd327ca at 07:28Z (P40-P42). Phases: 3. STOP conditions hit: none. Not committed, by the operator's instruction.
-->

## CONTRACT

**FROZEN:** 2026-09-30

Scope: Part 1 of `docs/nq-rth-divergence-2026-09-30.md` "Proposed fix". Part 2 (stopping the overflow, D592/D594) and the frontend render treatment are out.

**Deliverables**

1. `NatsFeed._enqueue_event` marks the order book unseeded when the event it evicts from the queue head is an `OrderBookSnapshot` and the book is currently seeded. One call on the seeded-to-unseeded transition, never on every eviction.
2. A behaviour-preserving prefactor in `src/booksmart/feeds/book_reseed.py`: the publish-and-wait half of `ensure_book_seeded` moves into `_request_reseed(...) -> bool`, with injectable `sleep` and `clock`. Log strings byte-identical.
3. A new coroutine `repair_book_seed` in the same module that re-issues the existing `{"action":"reseed",...}` command mid-session when all hold: the book was seen seeded on this connection and is now unseeded; it has been unseeded for `SEED_WAIT_SECONDS` (30 s); the MBP eviction counter has been flat for 10 s; the event queue depth is at most 1,000; the spacing since the last request has elapsed (300 s after a success, doubling from 600 s to at most 1,800 s after a timeout or a failed publish). At most 20 requests per connection, then it logs `book.repair_cap_reached` and returns.
4. `_start_book_repair` in `src/booksmart/main.py` (module level, beside `_start_book_reseed`), started from `connect_market_feeds`, held in `book_repair_task`, cancelled in `disconnect_market_feeds` and in `main()`'s shutdown `finally`.
5. Docstrings: `ensure_book_seeded` and the `book_reseed.py` module docstring say where the re-armed lever lives and what bounds it (exact text in Steps).
6. Three new test files, red commits first: `tests/feeds/test_book_eviction_unseed.py`, `tests/feeds/test_book_repair.py`, `tests/feeds/test_book_repair_wiring.py`. The mutation routine in Step 6 is run and its table is pasted into this file under `## Mutation results`.

**Checks that decide done** (each is yes or no)

- C1. `git log --oneline --reverse bcd327ca..HEAD -- src tests` lists exactly five commits in this order: prefactor, red (eviction), green (eviction), red (repair), green (repair). Each red commit's `git show --name-only` lists only files under `tests/`; the prefactor and each green commit list no file under `tests/`.
- C2. At the eviction red commit, `PYTHONPATH=src python -m pytest tests/feeds/test_book_eviction_unseed.py -q` reports `3 failed, 2 passed`, and each of the three failures is an `AssertionError` from an assertion on `is_seeded()` or `seed_state(...)`.
- C3. At the repair red commit, `PYTHONPATH=src python -m pytest tests/feeds/test_book_repair.py tests/feeds/test_book_repair_wiring.py -q` fails every test in both files: `test_book_repair.py` with a collection `ImportError` naming `repair_book_seed`, and every test in the wiring file failing, not erroring on a fixture.
- C4. At HEAD, `PYTHONPATH=src python -m pytest tests/feeds/test_book_eviction_unseed.py tests/feeds/test_book_repair.py tests/feeds/test_book_repair_wiring.py tests/feeds/test_book_reseed.py tests/feeds/test_book_reseed_wiring.py tests/integration/test_nats_feed_status.py tests/integration/test_nats_feed_seed_triggers.py tests/heatmap/test_divergence.py -q` reports `111 passed` and nothing else (5 + 11 + 8 = 24 new; 6 + 8 + 41 + 7 + 25 = 87 existing, unchanged).
- C5. At the prefactor commit, `PYTHONPATH=src python -m pytest tests/feeds/test_book_reseed.py tests/feeds/test_book_reseed_wiring.py -q` reports `14 passed` with no test file changed.
- C6. The caller's gates at HEAD: `PYTHONPATH=src python -m pytest tests -q` shows no failure that the same command did not show at `bcd327ca`; `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`; every commit went through `scripts/hooks/pre-commit` with no `--no-verify`.
- C7. `## Mutation results` in this file lists every mutant of Step 6 (E1-E5, R1-R13, W1-W8) with the test that killed it and the failing line, and `git status --porcelain -- src tests` is empty after the routine. The implementer returns the table in its report; the caller pastes it here.
- C8. `git diff --name-only bcd327ca..HEAD` lists nothing outside: `src/booksmart/feeds/nats_feed.py`, `src/booksmart/feeds/book_reseed.py`, `src/booksmart/main.py`, the three new test files, `tasks/book-repair-2026-09-30.md`, `docs/work-inventory.md`.
- C9. `Grep` over `src/booksmart/feeds/book_reseed.py` finds each of these format strings exactly once: `"book.reseed_requested: %s:%s delay_ms=%s level_count=%s drops=%s"`, `"book.reseed_timeout: %s:%s timeout_s=%s level_count=%s"`, `"book.reseed_skipped_seeded: %s:%s level_count=%s"`, and `"book.reseed_seeded: %s:%s elapsed_s=%.3f bid_levels=%s "`.
- C10. `Grep` for `book_repair_task.cancel()` in `src/booksmart/main.py` returns exactly 2 lines, one inside `disconnect_market_feeds` and one inside `main()`'s shutdown `finally`.
- C11. A `Dnnn` row for this behaviour change is in `docs/work-inventory.md`, allocated by the caller at implementation, carrying the ruled-out options from Decisions.

**Anti-goals**

- No change under `services/` (the bridge), `config/`, `skills/`, `frontend/`, `alembic/`, and no edit to `.env*`, `.env.example` or `Settings` in `config.py`. No new setting: the repair reuses `book_reseed_enabled`, `book_reseed_timeout_seconds`, `book_reseed_delay_ms`.
- No change to `BaseFeed` or `BaseOptionsFeed`, and no Python Rithmic path.
- No change to what `ensure_book_seeded` does, and no edit to any existing test file.
- Nothing that changes the overflow itself: queue size, drain speed, shedding policy (Part 2).
- No change to the sampler, the flags or the frontend render treatment.
- No crossed-book backstop and no futures snapshot-print filter (both are work-inventory candidates, Risks).
- Never `order_book.clear()` on an eviction: mark only (D11, `order_book.py:232-241`).
- No real sleep, socket, subprocess or wall clock in the new tests; no `assert` on another object's `_private` attribute.

## Premises

All checks run 2026-09-30 against main at `bcd327ca`. "Grep" means the Grep tool; SQL ran through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | Every MBP message, image or delta, enters the queue as an `OrderBookSnapshot` carrying `update_type`. | mechanism | `nats_feed.py:1321-1366` | 2026-09-30 |
| P2 | `NatsFeed` never subscribes MBO, so no `OrderBookEvent` reaches the queue on this feed. | mechanism | `nats_feed.py:476-479`; `_event_type_name` maps `OrderBookEvent` to `"mbo"`, `OrderBookSnapshot` to `"mbp"` (`:1207-1210`) | 2026-09-30 |
| P3 | A full queue evicts the HEAD (oldest) event to admit any non-BBO event; an incoming BBO is shed instead. | mechanism | `nats_feed.py:1165-1175` | 2026-09-30 |
| P4 | Only a type-3 MBP image sets the book seeded; types 1 and 2 unseed. | mechanism | `order_book.py:261-293` | 2026-09-30 |
| P5 | `mark_unseeded()` restamps `_unseeded_since` on every call. | mechanism | `order_book.py:240-241` | 2026-09-30 |
| P6 | `seed_state()` is UNSEEDED for 30 s after the stamp, then UNCONFIRMED. | mechanism | `order_book.py:46`, `:221-230` | 2026-09-30 |
| P7 | UNSEEDED renders as an empty (blank) column; UNCONFIRMED renders dimmed. | mechanism | `sampler.py:185-188`; `renderState.ts:46`, `:53`, `:64-67` | 2026-09-30 |
| P8 | The only `is_seeded()` readers in `src/` are `book_reseed.py:79` and `:108`; the only `seed_state()` reader is `sampler.py:179`; `divergence.py` reads neither. | measured | Grep `is_seeded\(\)` and `seed_state\(` over `src/`; Grep `seed` in `heatmap/divergence.py`: no match | 2026-09-30 |
| P9 | The disconnect drain at `nats_feed.py:451-455` runs only inside `disconnect()`, and every path through `disconnect_market_feeds` then runs `order_book.clear()`, which unseeds. | mechanism | `nats_feed.py:451-455`; `main.py:6232`, `:6242`, `:6113`; `order_book.py:204` | 2026-09-30 |
| P10 | The bridge's `reseed` is awaited inline in its single command loop. | mechanism | `CommandListener.cs:92-105`, `:153-178` | 2026-09-30 |
| P11 | `ReseedMarketData` unsubscribes and resubscribes template 100 with `LastTrade \| Bbo \| OrderBook`, with `Task.Delay(delayMs)` between. | mechanism | `SubscriptionManager.cs:39-42`, `:248-275`, `:281-289` | 2026-09-30 |
| P12 | On a symbol the bridge does not hold, `ReseedMarketData` degenerates to a plain subscribe. | mechanism | `SubscriptionManager.cs:239-240`, `:264-271` | 2026-09-30 |
| P13 | The existing reseed command frame is enough; no bridge change is needed. | mechanism | `book_reseed.py:88-94` publishes the frame `CommandListener.cs:153-178` handles | 2026-09-30 |
| P14 | The NQ reseed at 2026-09-25 16:36:57.448Z seeded in 6.792 s. | measured | `D:\booksmart-data\nq\logs\booksmart.log.2` lines 20739, 20741 | 2026-09-30 |
| P15 | `public.trades` NQZ6 has a 0.619 s hole at that reseed (16:36:57.380756 to 16:36:58.000000). | measured | SQL over `public.trades`, N6 | 2026-09-30 |
| P16 | The print at 16:36:58.000000 is the only whole-second NQZ6 timestamp in 387,805 cash-session prints on 09-25. | measured | SQL, N6 | 2026-09-30 |
| P17 | Inference from P15 and P16: a reseed costs about 0.62 s of trades and adds one LastTrade image print. | observed | held on the 1 measured mid-session reseed | 2026-09-30 |
| P18 | `public.trades` is written by the recorder's own NATS subscription, so queue evictions cost it nothing and a bridge-side reseed does. | mechanism | `recorder/capture.py:318-325` | 2026-09-30 |
| P19 | Neither the recorder nor `NatsFeed` filters a futures snapshot print. | mechanism | `capture.py:494-502` (options only); `nats_feed.py:97` `_K_IS_SNAPSHOT` defined, never read | 2026-09-30 |
| P20 | NQ 2026-09-29 cash (13:30-20:00Z): 399,397 prints, mean 17.1/s, per-second p99 108; 201 prints of volume >= 15 (30.9 per hour). | measured | SQL over `public.trades`, N8 | 2026-09-30 |
| P21 | NQ 2026-09-29 overflow is bursty: 6,705 overflow lines 13:30:09 to 20:06:07, with lulls of 2,743 s (15:02:04-15:47:47) and 13,568 s (16:02:45-19:48:53). | measured | Select-String over `nq\logs\booksmart.log.1`, N9 | 2026-09-30 |
| P22 | NQ event-queue depth read at or under 1,000 on 09-29 at 14:44:39, 14:45:18, 15:04:07, 15:08:16, from 15:13:03, 15:51:34, 15:52:17, 15:59:17, 16:07:58, and from 20:08:00 (40 s samples). | measured | SQL over `public.system_metrics` (`feed`, `event_queue_depth`, `NQ`), N9 | 2026-09-30 |
| P23 | ES and GC overflowed on 09-29 cash too: `queue_overflow_drops` reached 263,989 (ES) and 45,443 (GC), against NQ 9,714,840. How many of those evicted an MBP head is not measured (no per-type metric is stored). | measured | SQL `max(value)` of `feed`/`queue_overflow_drops` by instrument, 13:30-20:00Z; distinct `metric_name` list has no per-type drop key | 2026-09-30 |
| P24 | `BOOK_RESEED_ENABLED` is `"true"` for `booksmart` (GC) and `booksmart-nq`, `"false"` for `booksmart-es` (the C3 control). | mechanism | `docker-compose.yml:66`, `:144`, `:251`; services at `:2`, `:102`, `:165` | 2026-09-30 |
| P25 | No reseed setting beyond `book_reseed_{enabled,wait_seconds,timeout_seconds,delay_ms}` exists in `src/`, `config/`, `.env.example` or the compose files. | measured | Grep `(?i)book_reseed\|book_repair` over those paths: `config.py:511-514` and the three compose lines only | 2026-09-30 |
| P26 | Across all 18 product logs there are 0 "NATS slow consumer" warnings, against 34,038 "NATS event queue overflow" warnings in the same files (the control: the logs do carry warnings). | measured | `Select-String -SimpleMatch` over `D:\booksmart-data\**\booksmart.log*` | 2026-09-30 |
| P27 | Every `book.reseed_requested` line on record shows `deserialize_mbp: 0` (4 of 4). | measured | Grep `book\.reseed_` over the product logs, N15 | 2026-09-30 |
| P28 | Reason not to build the crossed-book backstop now: no cause of a crossed book other than eviction is evidenced (P26, P27). The report's own crossed-book percentages are a document, not evidence here. | observed | held on the 2 checks P26 and P27; nothing else was measured for it | 2026-09-30 |
| P29 | The startup lever timed out 4 times on record; 2 of them had `level_count=0` before and after (a market sending no book). | measured | Grep `book\.reseed_` over the product logs, N15 | 2026-09-30 |
| P30 | `book_reseed_task` is never cancelled, on disconnect or at shutdown. | measured | Grep `book_reseed_task` in `main.py`: lines 6091, 6145, 6158 only | 2026-09-30 |
| P31 | The shutdown `finally` cancels background tasks by name and is in `main()`'s scope, where `book_reseed_task` is declared. | mechanism | `main.py:6091`, `:6804-6834` | 2026-09-30 |
| P32 | A roll rebinds `active_symbol` inside the connection, with no reconnect; `lambda: active_symbol` in `connect_market_feeds` reads the current value. | mechanism | `main.py:2578`, `:2809`, `:2876` | 2026-09-30 |
| P33 | `get_status()` is a dict built from cached fields, `qsize()` and small helpers; calling it at 1 Hz is cheap. | mechanism | `nats_feed.py:595-672` (`:612`, `:614`) | 2026-09-30 |
| P34 | Baseline: `test_book_reseed.py` 6, `test_book_reseed_wiring.py` 8, `test_nats_feed_status.py` 41, `test_nats_feed_seed_triggers.py` 7, `test_divergence.py` 25, all passing. | measured | `PYTHONPATH=src python -m pytest <file> -q` per file; the reseed pair plus seed triggers ran together as `21 passed` | 2026-09-30 |
| P35 | Reason not to fold the repair into `ensure_book_seeded`: its tests await it and assert exactly one publish, and the wiring tests await the started task. | mechanism | `test_book_reseed.py:111`, `:150`, `:169`; `test_book_reseed_wiring.py:126`, `:166`, `:225` | 2026-09-30 |
| P36 | `scripts/test_hygiene.py` passes a fake clock's `scenario.sleep(...)` and a SCREAMING_CASE constant in an assert. | mechanism | `test_hygiene.py:95-116`, `:119-125` | 2026-09-30 |
| P37 | `test_the_call_site_passes_the_bare_symbol` counts call sites of `_start_book_reseed` only, so a second starter with another name leaves it passing. | mechanism | `test_book_reseed_wiring.py:292-299` | 2026-09-30 |
| P38 | Nothing under `src/booksmart/feeds/rithmic/` imports `book_reseed`, so `book_reseed.py` can import `SEED_WAIT_SECONDS` from `rithmic.order_book` without a cycle. | measured | Grep `book_reseed` over `src/booksmart`: `main.py` and `config.py` only; `order_book.py` imports only stdlib and `core.types` (`:8-16`) | 2026-09-30 |
| P39 | Ruff selects no blind-except rule (`BLE` absent), so `except Exception` in the repair loop passes the lint gate; `asyncio.CancelledError` is a `BaseException` on the py311 target, so it is not swallowed. | mechanism | `pyproject.toml:86`, `:93-104` | 2026-09-30 |
| P40 | The comment budget counts only ADDED lines per region, so Step 5's 8 added lines on the 33-line `book_reseed.py` module docstring pass the cap of 15, and Step 3's 3-line comment block meets the block cap of 3. | mechanism | `comment_budget.py:39-40`, `:133-149` | 2026-09-30 |
| P42 | The live reseed delay is the 500 ms default on all three products: `config.py` defaults it to 500, the compose file sets only `BOOK_RESEED_ENABLED`, and `.env.prod` carries no `BOOK_RESEED*` key. | measured | `config.py:511-514`; Grep `BOOK_RESEED` in `docker-compose.yml`: `:66`, `:144`, `:251` only; `Select-String -Pattern "BOOK_RESEED\|BOOK_REPAIR"` on `.env.prod`, names only: `matches=0` (the file read without error, so a key would have shown) | 2026-09-30 |
| P41 | The shutdown `try` opens at `main.py:6804`, after `book_reseed_task`'s declaration at `:6091`, so a `book_repair_task` declared beside it is bound before the `finally` can run. | mechanism | `main.py:6091`, `:6804-6834` | 2026-09-30 |

## Decisions

Each is locked for the implementer. "Rejected" names what was considered and why, so it is not re-proposed.

- **DC1. Unseed on the evicted head, when it is an `OrderBookSnapshot`, only on the seeded-to-unseeded transition.** Guarded `if isinstance(dropped_event, OrderBookSnapshot) and self.order_book is not None and self.order_book.is_seeded(): self.order_book.mark_unseeded()`, inside the eviction `try` after the counter increment. Rationale: the evicted MBP message is a level change the book never sees (P1, P3), and the transition stamp gives 30 s blank then dimmed (P5-P7). Rejected: unseeding on every eviction, which restamps the clock and holds the column blank for the whole overflow plus 30 s (P5, P6); an `OrderBookEvent` check, dead on this feed (P2); separate handling for an evicted image, since a newer queued image re-seeds on its own and an evicted image leaves the book unseeded exactly like an evicted delta (P3, P4, N2); `order_book.clear()`, which D11 forbids (`order_book.py:232-239`).
- **DC2. The disconnect drain at `nats_feed.py:451-455` is left alone.** Every path through it is followed by `order_book.clear()` (P9). Rejected: an unseed there, which would be a second stamp on a book about to be cleared.
- **DC3. A separate coroutine `repair_book_seed` plus a prefactor `_request_reseed`, in `book_reseed.py`.** `ensure_book_seeded` stays the startup one-shot and its tests stay untouched. Rejected: turning `ensure_book_seeded` into the loop (P35); gating on `order_book.seed_state()` instead of an injected clock (N13: the tests could not drive the book's own monotonic stamp without patching it).
- **DC4. The repair trigger.** Poll every `_REPAIR_POLL_S = 1.0` s. Arm on the first poll that sees `is_seeded()` True on this connection. When armed and unseeded, record `lost_at` at the first such poll. Fire when all hold: `now - lost_at >= SEED_WAIT_SECONDS` (30 s, imported); `now - evictions_moved_at >= _REPAIR_SETTLE_S = 10.0`; `depth <= _REPAIR_MAX_DEPTH = 1_000`; `now >= next_allowed_at`. Rationale per value:
  - Grace equals `SEED_WAIT_SECONDS`, so a request fires only on a book the display already shows as distrusted, and a newer image still in the queue gets 30 s to land on its own (N2); the one measured image took 6.8 s (P14).
  - Arming only after a seeded read keeps the loop off the startup lever's window and off a market that sends no book at all (2 of the 4 startup timeouts, P29).
  - Settle and depth are the operator's two drain conditions. 1,000 is 2% of the 50,000-slot queue, so the image queues behind at most 1,000 events; P22 shows 09-29 reached it at least ten times.
  - The symbol is read when the request fires, because a roll changes it inside a connection (P32) and a stale symbol re-subscribes the retired contract (P12).
- **DC5. Spacing and cap.** Spacing is publish to publish. After a success the next request waits `_REPAIR_MIN_INTERVAL_S = 300.0` s. After a timeout or a failed publish the wait doubles, starting from 600 s, up to `_REPAIR_MAX_INTERVAL_S = 1_800.0` s; a success resets it to 300 s. `_REPAIR_MAX_ATTEMPTS = 20` per connection, then `book.repair_cap_reached` at WARNING and the coroutine returns. Rationale: these bound the tape cost and the command-loop blocking (Risks a and c). Rejected: an unbounded retry, which the `ensure_book_seeded` docstring already rules out for head-of-line reasons (P10); a new setting for any of these numbers (DC6).
- **DC6. No new setting.** The starter returns `None` when `settings.book_reseed_enabled` is false, and the loop takes `book_reseed_timeout_seconds` and `book_reseed_delay_ms`. The starter resolves the flag itself because the loop has no early return to own. Rejected: a `BOOK_REPAIR_ENABLED` setting (a config, compose and env surface for no present need, P25); a repair that ignores the flag (the operator's off switch would stop only half the reseeds). Consequence: ES, whose flag is `"false"` as the C3 control (P24), gets DC1 but no repair (Risks b).
- **DC7. A failed publish is caught, logged as `book.repair_failed` with `exc_info`, and counted as a timeout.** Rationale: the loop lives for the whole connection, and an unhandled exception would end the repair until the next connect. `except Exception` does not catch cancellation (P39).
- **DC8. Starter and lifetime.** `_start_book_repair` is module level beside `_start_book_reseed`, for the reason that helper's docstring gives (`main.py:2239-2246`). It is held in `book_repair_task`, cancelled at the top of `disconnect_market_feeds` (before `_disconnect_feed_stack`) and in the shutdown `finally` (P12, P30, P31). Rejected: fire-and-forget without a cancel, which lets a reseed after an unsubscribe re-open the stream (P12).
- **DC9. Logging.** The loop logs `book.repair_requested: attempt=%s depth=%s mbp_evictions=%s unseeded_s=%.1f` before each request and passes `drop_counts=lambda: {"queue_mbp": pressure()[1]}` so the existing `book.reseed_requested` line carries the eviction count. The existing four format strings stay byte-identical (C9).
- **DC10. The crossed-book backstop is out.** No cause other than eviction is evidenced (P28). It becomes a work-inventory candidate (Risks).
- **DC11. Tests.** All small: a scenario clock injected through `sleep` and `clock`, a real `OrderBook`, a recording NATS fake, and a real `NatsFeed` for the eviction tests. The eviction tests patch `order_book`'s `time` module attribute to control the stamp: an ARRANGE, read back only through `seed_state(now_mono=...)`. Full mutation routine (Step 6), because this is the live feed path and data integrity.
- **DC12. Three phases:** the prefactor; the eviction pair; the repair pair. This is the high tier's range.
- **DC13. Record.** The caller allocates a `Dnnn` in `docs/work-inventory.md` at implementation (a behaviour change), carrying DC1-DC10's rejected options. The planner allocates none.

## Steps

Rules for every step:

- Work in your own worktree, branched from `main` at or after `bcd327ca`. Read each file with the Read tool before editing it, and edit with Edit. Never `sed -i`.
- Every test command below needs `PYTHONPATH=src` (in PowerShell: `$env:PYTHONPATH="src"` first). Without it you test the sibling repo.
- Commit each step on its own, path-scoped, through the normal hook: never `--no-verify`. The hook runs ruff on staged files, `scripts/comment_budget.py` and `scripts/test_hygiene.py`; if it refuses, fix the code, not the hook.
- Commit messages: the subject given, a blank line, a short body saying why. No em dash, no AI attribution line, body wrapped at 72.
- The line numbers below are against `bcd327ca`. Anchor on the quoted text, not the number.
- Baselines (P34): `tests/feeds/test_book_reseed.py` 6 passed; `tests/feeds/test_book_reseed_wiring.py` 8; `tests/integration/test_nats_feed_status.py` 41; `tests/integration/test_nats_feed_seed_triggers.py` 7; `tests/heatmap/test_divergence.py` 25. If any of these fails before you change anything, STOP and report it.

### Step 1 (prefactor): extract `_request_reseed` from `ensure_book_seeded`

File: `src/booksmart/feeds/book_reseed.py`. No test file changes in this commit.

1a. Find:

```python
from collections.abc import Callable, Mapping
```

Replace with:

```python
from collections.abc import Awaitable, Callable, Mapping
```

1b. Find (the tail of `ensure_book_seeded`, from `    command = {` to the end of the timeout warning; lines 88-130):

```python
    command = {
        "action": "reseed",
        "symbol": symbol,
        "exchange": exchange,
        "delay_ms": delay_ms,
    }
    await nats_client.publish(_COMMAND_SUBJECT, json.dumps(command).encode())
    requested_at = time.monotonic()
    logger.info(
        "book.reseed_requested: %s:%s delay_ms=%s level_count=%s drops=%s",
        symbol,
        exchange,
        delay_ms,
        order_book.level_count(),
        dict(drop_counts()) if drop_counts is not None else {},
    )

    deadline = requested_at + timeout_s
    while time.monotonic() < deadline:
        await asyncio.sleep(_POLL_SECONDS)
        if order_book.is_seeded():
            geometry = _geometry(order_book, tick_size)
            logger.info(
                "book.reseed_seeded: %s:%s elapsed_s=%.3f bid_levels=%s "
                "ask_levels=%s min_price=%s max_price=%s near_mid_levels=%s",
                symbol,
                exchange,
                time.monotonic() - requested_at,
                geometry["bid_levels"],
                geometry["ask_levels"],
                geometry["min_price"],
                geometry["max_price"],
                geometry["near_mid_levels"],
            )
            return

    logger.warning(
        "book.reseed_timeout: %s:%s timeout_s=%s level_count=%s",
        symbol,
        exchange,
        timeout_s,
        order_book.level_count(),
    )
```

Replace with:

```python
    await _request_reseed(
        nats_client,
        order_book,
        symbol,
        exchange,
        delay_ms=delay_ms,
        timeout_s=timeout_s,
        tick_size=tick_size,
        drop_counts=drop_counts,
    )


async def _request_reseed(
    nats_client,
    order_book,
    symbol: str,
    exchange: str,
    *,
    delay_ms: int,
    timeout_s: float,
    tick_size: float,
    drop_counts: Callable[[], Mapping[str, int]] | None = None,
    sleep: Callable[[float], Awaitable[object]] = asyncio.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> bool:
    """Publish one reseed command and wait for the image. True if the book seeded."""
    command = {
        "action": "reseed",
        "symbol": symbol,
        "exchange": exchange,
        "delay_ms": delay_ms,
    }
    await nats_client.publish(_COMMAND_SUBJECT, json.dumps(command).encode())
    requested_at = clock()
    logger.info(
        "book.reseed_requested: %s:%s delay_ms=%s level_count=%s drops=%s",
        symbol,
        exchange,
        delay_ms,
        order_book.level_count(),
        dict(drop_counts()) if drop_counts is not None else {},
    )

    deadline = requested_at + timeout_s
    while clock() < deadline:
        await sleep(_POLL_SECONDS)
        if order_book.is_seeded():
            geometry = _geometry(order_book, tick_size)
            logger.info(
                "book.reseed_seeded: %s:%s elapsed_s=%.3f bid_levels=%s "
                "ask_levels=%s min_price=%s max_price=%s near_mid_levels=%s",
                symbol,
                exchange,
                clock() - requested_at,
                geometry["bid_levels"],
                geometry["ask_levels"],
                geometry["min_price"],
                geometry["max_price"],
                geometry["near_mid_levels"],
            )
            return True

    logger.warning(
        "book.reseed_timeout: %s:%s timeout_s=%s level_count=%s",
        symbol,
        exchange,
        timeout_s,
        order_book.level_count(),
    )
    return False
```

Why it preserves behaviour: the defaults `asyncio.sleep` and `time.monotonic` are what the moved code called, and no existing test patches either (Grep `monkeypatch` in `test_book_reseed.py` finds none); the publish, the log calls and the return points are the same statements in the same order.

-> verify: `PYTHONPATH=src python -m pytest tests/feeds/test_book_reseed.py tests/feeds/test_book_reseed_wiring.py -q` prints `14 passed`; `python -m ruff check --no-cache src/booksmart/feeds/book_reseed.py` prints `All checks passed!`; `git status --porcelain -- tests` is empty.

Commit: `refactor(reseed): extract the reseed request from the startup lever`.

### Step 2 (red): the eviction tests

Create `tests/feeds/test_book_eviction_unseed.py` with exactly this content:

```python
"""An evicted book update leaves the book unseeded.

`NatsFeed._enqueue_event` evicts the queue head to admit a non-quote event, and
an evicted MBP message is a level change the book never sees. These drive the
real feed and a real book, and read the book through its public seed API.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401

    from booksmart.core.types import BBOEvent, OrderBookSnapshot, Side, TradeEvent
    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig
    from booksmart.feeds.rithmic import order_book as order_book_module
    from booksmart.feeds.rithmic.order_book import OrderBook, SeedState

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

pytestmark = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")

_TS = datetime(2026, 9, 29, 14, 30, tzinfo=timezone.utc)


def _trade():
    return TradeEvent(
        instrument="NQZ6",
        exchange_timestamp=_TS,
        price=21000.0,
        volume=3,
        side=Side.BUY,
        trade_id="NQZ6:1:21000.0",
    )


def _bbo():
    return BBOEvent(
        instrument="NQZ6", timestamp=_TS, bid=20999.75, bid_size=4, ask=21000.0, ask_size=5
    )


def _mbp(update_type: int):
    return OrderBookSnapshot(
        instrument="NQZ6",
        timestamp=_TS,
        bids=[(20999.75, 4)],
        asks=[(21000.0, 5)],
        update_type=update_type,
    )


def _seeded_book() -> OrderBook:
    book = OrderBook()
    book.replace_mbp_levels([(20999.75, 4)], [(21000.0, 5)], update_type=3)
    return book


def _full_feed(book: OrderBook, head) -> NatsFeed:
    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"), order_book=book)
    feed._event_queue = asyncio.Queue(maxsize=1)
    feed._event_queue.put_nowait(head)
    return feed


def test_an_evicted_book_delta_unseeds_the_book() -> None:
    book = _seeded_book()
    feed = _full_feed(book, _mbp(4))

    feed._enqueue_event(_trade())

    assert book.is_seeded() is False, "an MBP delta was evicted and the book still reads seeded"


def test_an_evicted_book_image_unseeds_the_book() -> None:
    book = _seeded_book()
    feed = _full_feed(book, _mbp(3))

    feed._enqueue_event(_trade())

    assert book.is_seeded() is False, "an MBP image was evicted and the book still reads seeded"


def test_an_evicted_trade_leaves_the_book_seeded() -> None:
    book = _seeded_book()
    feed = _full_feed(book, _trade())

    feed._enqueue_event(_mbp(4))

    assert book.is_seeded() is True, "a trade was evicted and the book lost its seed"


def test_an_evicted_quote_leaves_the_book_seeded() -> None:
    book = _seeded_book()
    feed = _full_feed(book, _bbo())

    feed._enqueue_event(_mbp(4))

    assert book.is_seeded() is True, "a quote was evicted and the book lost its seed"


def test_a_second_eviction_does_not_restart_the_seed_clock(monkeypatch) -> None:
    """The clock runs from the first loss; a restamp per eviction keeps it blank."""
    now = [0.0]
    monkeypatch.setattr(order_book_module, "time", SimpleNamespace(monotonic=lambda: now[0]))
    book = _seeded_book()
    feed = _full_feed(book, _mbp(4))

    now[0] = 100.0
    feed._enqueue_event(_mbp(5))
    now[0] = 125.0
    feed._enqueue_event(_mbp(6))

    assert book.is_seeded() is False, "two MBP evictions and the book still reads seeded"
    state = book.seed_state(now_mono=131.0)
    assert state is SeedState.UNCONFIRMED, (
        f"31 s after the first eviction the book reads {state}; the second eviction "
        "restarted the 30 s clock"
    )
```

Notes for this file: `feed._event_queue` is assigned, never asserted, which `scripts/test_hygiene.py` allows (P36). The `_mbp(4)` head is a delta on purpose: types 1 and 2 would unseed the book by themselves if applied (P4), though nothing here applies them.

-> verify: `PYTHONPATH=src python -m pytest tests/feeds/test_book_eviction_unseed.py -q` prints `3 failed, 2 passed`. The three failures are `test_an_evicted_book_delta_unseeds_the_book`, `test_an_evicted_book_image_unseeds_the_book` and `test_a_second_eviction_does_not_restart_the_seed_clock`, each an `AssertionError` on `book.is_seeded() is False`. If the failure is anything else (an ImportError, a TypeError from a constructor), fix the test, not the source. `python -m ruff check --no-cache tests/feeds/test_book_eviction_unseed.py` prints `All checks passed!`.

Commit (this file only): `test(feed): pin the unseed on an evicted book update`.

### Step 3 (green): unseed on eviction

File: `src/booksmart/feeds/nats_feed.py`, in `_enqueue_event`. Find (lines 1169-1175):

```python
        try:
            dropped_event = self._event_queue.get_nowait()
            self._increment_counter(
                self._dropped_from_queue_by_type, self._event_type_name(dropped_event)
            )
        except asyncio.QueueEmpty:
            pass
```

Replace with:

```python
        try:
            dropped_event = self._event_queue.get_nowait()
            self._increment_counter(
                self._dropped_from_queue_by_type, self._event_type_name(dropped_event)
            )
            # An evicted MBP message is a level change the book never sees. Mark only
            # the transition: a restamp per eviction would keep seed_state UNSEEDED,
            # and the column blank, for the whole overflow (tasks/book-repair-2026-09-30.md).
            if (
                isinstance(dropped_event, OrderBookSnapshot)
                and self.order_book is not None
                and self.order_book.is_seeded()
            ):
                self.order_book.mark_unseeded()
        except asyncio.QueueEmpty:
            pass
```

The comment is 3 lines, the block cap. Check each is at most 100 characters.

-> verify: `PYTHONPATH=src python -m pytest tests/feeds/test_book_eviction_unseed.py tests/integration/test_nats_feed_status.py tests/integration/test_nats_feed_seed_triggers.py -q` prints `53 passed`; `python -m ruff check --no-cache src/booksmart/feeds/nats_feed.py` prints `All checks passed!`.

Commit (this file only): `fix(feed): unseed the book when an overflow evicts an update`.

### Step 4 (red): the repair and wiring tests

4a. Create `tests/feeds/test_book_repair.py` with exactly this content:

```python
"""The mid-session reseed that repairs a book a queue overflow unseeded.

A scenario clock drives the loop: its `sleep` advances fake time and plays the
scheduled changes to the book and the queue, so nothing waits on the wall
clock. `_Stop` ends a scenario whose loop is expected to still be running.
"""

from __future__ import annotations

import json
import logging

import pytest

from booksmart.feeds import book_reseed
from booksmart.feeds.book_reseed import repair_book_seed
from booksmart.feeds.rithmic.order_book import OrderBook

SUBJECT = "rithmic.command"
EXCHANGE = "CME"
DELAY_MS = 500
TIMEOUT_S = 30.0
TICK_SIZE = 0.25


class _Stop(Exception):
    """The scenario clock reached its end time."""


class _Scenario:
    def __init__(self, *, end_at: float) -> None:
        self.now = 0.0
        self.end_at = end_at
        self.depth = 0
        self.evictions = 0
        self._actions: list[tuple[float, object]] = []

    def at(self, when: float, action) -> None:
        self._actions.append((when, action))
        self._actions.sort(key=lambda item: item[0])

    def depth_to(self, depth: int):
        def action() -> None:
            self.depth = depth

        return action

    def clock(self) -> float:
        return self.now

    def pressure(self) -> tuple[int, int]:
        return self.depth, self.evictions

    async def sleep(self, seconds: float) -> None:
        self.now = round(self.now + seconds, 6)
        while self._actions and self._actions[0][0] <= self.now:
            _, action = self._actions.pop(0)
            action()
        if self.now >= self.end_at:
            raise _Stop


def _seed(book: OrderBook) -> None:
    book.replace_mbp_levels([(20999.75, 4)], [(21000.0, 5)], update_type=3)


class _Nats:
    """Records each publish at scenario time, and seeds the book `seed_after` s later."""

    def __init__(self, scenario, book, *, seed_after, fail_first=False) -> None:
        self.scenario = scenario
        self.book = book
        self.seed_after = seed_after
        self.fail_first = fail_first
        self.published: list[tuple[str, dict, float]] = []

    async def publish(self, subject: str, payload: bytes) -> None:
        self.published.append((subject, json.loads(payload.decode()), self.scenario.now))
        if self.fail_first and len(self.published) == 1:
            raise ConnectionError("nats publish failed")
        if self.seed_after is not None:
            self.scenario.at(self.scenario.now + self.seed_after, lambda: _seed(self.book))


def _setup(*, end_at: float, seed_after: float | None = 2.0, fail_first: bool = False):
    scenario = _Scenario(end_at=end_at)
    book = OrderBook()
    _seed(book)
    nats = _Nats(scenario, book, seed_after=seed_after, fail_first=fail_first)
    return scenario, book, nats


def _lose(scenario: _Scenario, book: OrderBook, when: float) -> None:
    """At `when` an eviction unseeds the book and moves the MBP eviction counter."""

    def action() -> None:
        book.mark_unseeded()
        scenario.evictions += 1

    scenario.at(when, action)


async def _run(scenario, book, nats, symbol=lambda: "NQZ6") -> None:
    await repair_book_seed(
        nats,
        book,
        symbol,
        EXCHANGE,
        pressure=scenario.pressure,
        timeout_s=TIMEOUT_S,
        delay_ms=DELAY_MS,
        tick_size=TICK_SIZE,
        sleep=scenario.sleep,
        clock=scenario.clock,
    )


def _times(nats: _Nats) -> list[float]:
    return [at for _, _, at in nats.published]


async def test_reseeds_once_the_queue_settles_after_the_grace() -> None:
    scenario, book, nats = _setup(end_at=60.0)
    _lose(scenario, book, 5.0)
    scenario.at(5.0, scenario.depth_to(40_000))
    scenario.at(20.0, scenario.depth_to(500))

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    frame = {"action": "reseed", "symbol": "NQZ6", "exchange": EXCHANGE, "delay_ms": DELAY_MS}
    assert nats.published == [(SUBJECT, frame, 35.0)], (
        f"expected one reseed at t=35 (loss at 5 plus the 30 s grace), got {nats.published}"
    )


async def test_no_reseed_while_book_evictions_continue() -> None:
    scenario, book, nats = _setup(end_at=120.0)
    _lose(scenario, book, 5.0)

    def evict() -> None:
        scenario.evictions += 1

    for when in range(10, 120, 5):
        scenario.at(float(when), evict)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [], f"reseeded while evictions were still moving: {_times(nats)}"


async def test_no_reseed_while_the_queue_is_deep() -> None:
    scenario, book, nats = _setup(end_at=120.0)
    scenario.depth = book_reseed._REPAIR_MAX_DEPTH + 1
    _lose(scenario, book, 5.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [], f"reseeded into a queue past the depth limit: {_times(nats)}"


async def test_reseeds_with_the_queue_exactly_at_the_depth_limit() -> None:
    scenario, book, nats = _setup(end_at=60.0)
    scenario.depth = book_reseed._REPAIR_MAX_DEPTH
    _lose(scenario, book, 5.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [35.0], f"the depth limit is inclusive; got {_times(nats)}"


async def test_no_reseed_for_a_book_never_seeded_on_this_connection() -> None:
    scenario = _Scenario(end_at=200.0)
    book = OrderBook()
    nats = _Nats(scenario, book, seed_after=2.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [], f"reseeded a book never seen seeded: {_times(nats)}"


async def test_no_reseed_when_the_book_reseeds_itself_inside_the_grace() -> None:
    scenario, book, nats = _setup(end_at=100.0)
    _lose(scenario, book, 5.0)
    scenario.at(20.0, lambda: _seed(book))

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [], f"reseeded a book a queued image restored: {_times(nats)}"


async def test_a_timed_out_reseed_doubles_the_wait() -> None:
    scenario, book, nats = _setup(end_at=2_000.0, seed_after=None)
    _lose(scenario, book, 5.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [35.0, 635.0, 1_835.0], (
        f"expected waits of 600 s then 1,200 s after timeouts, got {_times(nats)}"
    )


async def test_the_loop_returns_at_its_attempt_cap(caplog) -> None:
    caplog.set_level(logging.WARNING, logger="booksmart.feeds.book_reseed")
    scenario, book, nats = _setup(end_at=100_000.0, seed_after=None)
    _lose(scenario, book, 5.0)

    await _run(scenario, book, nats)

    assert len(nats.published) == book_reseed._REPAIR_MAX_ATTEMPTS, (
        f"expected {book_reseed._REPAIR_MAX_ATTEMPTS} requests, got {len(nats.published)}"
    )
    assert any(r.getMessage().startswith("book.repair_cap_reached") for r in caplog.records)


async def test_a_success_holds_the_next_reseed_for_the_minimum_interval() -> None:
    scenario, book, nats = _setup(end_at=800.0)
    _lose(scenario, book, 5.0)
    _lose(scenario, book, 100.0)
    _lose(scenario, book, 700.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [35.0, 335.0, 730.0], (
        f"expected 300 s spacing after a success and a fresh grace per loss, got {_times(nats)}"
    )


async def test_the_symbol_is_read_when_the_reseed_fires() -> None:
    scenario, book, nats = _setup(end_at=60.0)
    current = ["NQZ6"]

    def roll() -> None:
        current[0] = "NQH7"

    _lose(scenario, book, 5.0)
    scenario.at(10.0, roll)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats, symbol=lambda: current[0])

    symbols = [frame["symbol"] for _, frame, _ in nats.published]
    assert symbols == ["NQH7"], f"a roll at t=10 must reach the request at t=35, got {symbols}"


async def test_a_failed_publish_backs_off_and_the_loop_survives() -> None:
    scenario, book, nats = _setup(end_at=1_000.0, fail_first=True)
    _lose(scenario, book, 5.0)
    _lose(scenario, book, 700.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [35.0, 635.0, 935.0], (
        f"expected a 600 s wait after the failure and 300 s after the success, got {_times(nats)}"
    )
```

The timeline each test expects, so a failure can be read: the loop polls at t = 1, 2, 3, ...; the book is seen seeded at t=1 and the loop arms; `_lose` at t=5 makes the first unseeded poll t=5, so the grace ends at t=35; `seed_after=2.0` seeds the book 2 s after each publish; `seed_after=None` never seeds, so each request times out 30 s later.

4b. Create `tests/feeds/test_book_repair_wiring.py` with exactly this content:

```python
"""Wiring for the mid-session book repair: `_start_book_repair` and its call sites.

The helper owns `create_task` and the callback attach, so its arguments are
driven. The call site and the two cancels sit inside `main()`, which no test can
construct, so those are read off the AST, as `test_book_reseed_wiring.py` does.
"""

from __future__ import annotations

import ast
import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest

from booksmart.config import FeedMode

SYMBOL = "GCZ6"


def _settings(**overrides) -> SimpleNamespace:
    values = {
        "feed_mode": FeedMode.NATS,
        "book_reseed_enabled": True,
        "book_reseed_timeout_seconds": 45.0,
        "book_reseed_delay_ms": 250,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def _product_spec() -> SimpleNamespace:
    return SimpleNamespace(tick_size=0.1, exchange="COMEX", root_symbol="GC")


def _status() -> dict:
    return {"event_queue_depth": 7, "dropped_from_queue_by_type": {"mbp": 3, "bbo": 11}}


def _feed(*, client: object | None = object()) -> SimpleNamespace:
    return SimpleNamespace(nats_client=client, get_status=_status)


def _start(**overrides):
    from booksmart import main

    kwargs = {
        "feed": _feed(),
        "order_book": object(),
        "settings": _settings(),
        "product_spec": _product_spec(),
        "symbol": lambda: SYMBOL,
    }
    kwargs.update(overrides)
    return main._start_book_repair(**kwargs)


def _main_tree() -> ast.Module:
    from booksmart import main

    return ast.parse(Path(main.__file__).read_text(encoding="utf-8"))


def _is_cancel_of(node: ast.AST, name: str) -> bool:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "cancel"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == name
    )


def test_no_repair_when_the_feed_mode_is_not_nats() -> None:
    assert _start(settings=_settings(feed_mode=FeedMode.SYNTHETIC)) is None


def test_no_repair_when_there_is_no_nats_client() -> None:
    assert _start(feed=_feed(client=None)) is None


async def test_no_repair_when_the_reseed_lever_is_disabled() -> None:
    task = _start(settings=_settings(book_reseed_enabled=False))
    if task is not None:
        task.cancel()
    assert task is None, "book_reseed_enabled=false must stop the repair loop too"


async def test_started_repair_carries_its_live_arguments(monkeypatch) -> None:
    import booksmart.feeds.book_reseed as book_reseed

    seen: dict[str, object] = {}

    async def fake_repair(nats_client, order_book, symbol, exchange, **kwargs):
        seen.update(nats_client=nats_client, order_book=order_book)
        seen.update(symbol=symbol, exchange=exchange, **kwargs)

    monkeypatch.setattr(book_reseed, "repair_book_seed", fake_repair)

    client, book = object(), object()
    task = _start(feed=_feed(client=client), order_book=book)
    assert task is not None
    await task

    assert seen["nats_client"] is client
    assert seen["order_book"] is book
    assert seen["symbol"]() == SYMBOL
    assert seen["exchange"] == "COMEX"
    assert seen["pressure"]() == (7, 3), "pressure must be (queue depth, MBP evictions)"
    assert seen["timeout_s"] == 45.0
    assert seen["delay_ms"] == 250
    assert seen["tick_size"] == 0.1


async def test_started_repair_attaches_the_callback_it_is_given(monkeypatch) -> None:
    import booksmart.feeds.book_reseed as book_reseed

    async def dying(*args, **kwargs):
        raise RuntimeError("repair died at 14:44")

    monkeypatch.setattr(book_reseed, "repair_book_seed", dying)

    seen: list[object] = []
    task = _start(done_callback=seen.append)
    with pytest.raises(RuntimeError):
        await task
    await asyncio.sleep(0)

    assert seen == [task]


def test_disconnect_cancels_the_repair_task() -> None:
    fns = [
        node
        for node in ast.walk(_main_tree())
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "disconnect_market_feeds"
    ]
    assert len(fns) == 1, f"expected one disconnect_market_feeds, found {len(fns)}"
    cancels = [node for node in ast.walk(fns[0]) if _is_cancel_of(node, "book_repair_task")]
    assert len(cancels) == 1, "disconnect_market_feeds does not cancel book_repair_task"


def test_shutdown_cancels_the_repair_task() -> None:
    finals = [
        node.finalbody
        for node in ast.walk(_main_tree())
        if isinstance(node, ast.Try)
        and any(_is_cancel_of(n, "feed_task") for s in node.finalbody for n in ast.walk(s))
    ]
    assert len(finals) == 1, f"expected one shutdown finally, found {len(finals)}"
    cancels = [n for s in finals[0] for n in ast.walk(s) if _is_cancel_of(n, "book_repair_task")]
    assert len(cancels) == 1, "main()'s shutdown finally does not cancel book_repair_task"


def test_the_repair_call_site_holds_the_task_and_reads_the_symbol_late() -> None:
    tree = _main_tree()
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_start_book_repair"
    ]
    assert len(calls) == 1, f"expected one call site, found {len(calls)}"

    held = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign) and node.value is calls[0]
    ]
    targets = [t.id for node in held for t in node.targets if isinstance(t, ast.Name)]
    assert targets == ["book_repair_task"], f"the task is held in {targets}, not book_repair_task"

    symbol = {kw.arg: kw.value for kw in calls[0].keywords}.get("symbol")
    assert isinstance(symbol, ast.Lambda), (
        "symbol must be a lambda read when the request fires; a roll rebinds active_symbol"
    )
    assert not symbol.args.args
    assert isinstance(symbol.body, ast.Name) and symbol.body.id == "active_symbol"
```

Ruff does not enforce E501 in this repo (`pyproject.toml:120`); the files above are written under 100 characters a line anyway, so copy them as they are.

-> verify: `PYTHONPATH=src python -m pytest tests/feeds/test_book_repair.py tests/feeds/test_book_repair_wiring.py -q` fails everything: `test_book_repair.py` reports a collection error, `ImportError: cannot import name 'repair_book_seed' from 'booksmart.feeds.book_reseed'`, and the wiring file reports `8 failed` (the first five on `AttributeError: module 'booksmart.main' has no attribute '_start_book_repair'` or on `monkeypatch.setattr` of a missing `repair_book_seed`, the last three on their `assert len(...) == 1`). `python -m ruff check --no-cache tests/feeds/test_book_repair.py tests/feeds/test_book_repair_wiring.py` prints `All checks passed!`.

Commit (these two files only): `test(reseed): pin the mid-session book repair and its wiring`.

### Step 5 (green): `repair_book_seed`, its starter, the call site and the cancels

5a. `src/booksmart/feeds/book_reseed.py`, the first line of the module docstring. Find:

```python
"""The book re-seed lever: ask the bridge for a fresh image after a restart.
```

Replace with:

```python
"""The book re-seed lever: ask the bridge for a fresh image the book has lost.
```

5b. Same file, the end of the module docstring. Find:

```python
because the stream stays live and looks healthy from every angle a caller can
see.
"""
```

Replace with:

```python
because the stream stays live and looks healthy from every angle a caller can
see.

A book can also lose its image mid-session: a queue overflow evicts MBP
updates, and `NatsFeed` then marks the book unseeded. `repair_book_seed` asks
again once the evictions stop and the queue drains. Each request cycles trades
and quotes as well as the book (0.62 s of tape on the one measured), and holds
the bridge's only command loop for `delay_ms`, so the requests are spaced and
capped per connection (tasks/book-repair-2026-09-30.md).
"""
```

5c. Same file, imports. Find:

```python
from collections.abc import Awaitable, Callable, Mapping

logger = logging.getLogger(__name__)
```

Replace with:

```python
from collections.abc import Awaitable, Callable, Mapping

from .rithmic.order_book import SEED_WAIT_SECONDS

logger = logging.getLogger(__name__)
```

5d. Same file, constants. Find:

```python
# C-D12's window, in ticks either side of the mid.
_GEOMETRY_TICKS = 512
```

Replace with:

```python
# C-D12's window, in ticks either side of the mid.
_GEOMETRY_TICKS = 512
# repair_book_seed's trigger, spacing and cap. The values and their reasons are
# DC4 and DC5 in tasks/book-repair-2026-09-30.md.
_REPAIR_POLL_S = 1.0
_REPAIR_SETTLE_S = 10.0
_REPAIR_MAX_DEPTH = 1_000
_REPAIR_MIN_INTERVAL_S = 300.0
_REPAIR_MAX_INTERVAL_S = 1_800.0
_REPAIR_MAX_ATTEMPTS = 20
```

5e. Same file, the `ensure_book_seeded` docstring. Find:

```python
    """Re-seed the book once, if it has not seeded on its own.

    Held as a fire-and-forget task so startup is not blocked. Publishes at most
    one command: a retry loop would queue frames behind the bridge's own delay,
    which head-of-line blocks every other command on ``rithmic.command``.
    """
```

Replace with:

```python
    """Re-seed the book once, if it has not seeded on its own.

    Held as a fire-and-forget task so startup is not blocked. Publishes at most
    one command: a retry loop would queue frames behind the bridge's own delay,
    which head-of-line blocks every other command on ``rithmic.command``. A book
    that loses its image later is ``repair_book_seed``'s job, and that loop's
    spacing and cap are what bound the same blocking there.
    """
```

5f. Same file. Insert this function between `_request_reseed` and `_geometry` (after the `return False` that ends `_request_reseed`, before `def _geometry`), with two blank lines either side:

```python
async def repair_book_seed(
    nats_client,
    order_book,
    symbol: Callable[[], str],
    exchange: str,
    *,
    pressure: Callable[[], tuple[int, int]],
    timeout_s: float,
    delay_ms: int,
    tick_size: float,
    sleep: Callable[[float], Awaitable[object]] = asyncio.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> None:
    """Re-seed the book each time it loses its image mid-session, once the queue settles.

    Args:
        symbol: read when a request fires, because a roll changes it mid-connection.
        pressure: returns (event queue depth, MBP evictions so far).
    """
    armed = False
    lost_at: float | None = None
    _, last_evictions = pressure()
    evictions_moved_at = clock()
    interval = _REPAIR_MIN_INTERVAL_S
    next_allowed_at = 0.0
    attempts = 0
    while True:
        await sleep(_REPAIR_POLL_S)
        now = clock()
        depth, evictions = pressure()
        if evictions != last_evictions:
            last_evictions = evictions
            evictions_moved_at = now
        if order_book.is_seeded():
            armed = True
            lost_at = None
            continue
        if not armed:
            continue
        if lost_at is None:
            lost_at = now
        if (
            now - lost_at < SEED_WAIT_SECONDS
            or now - evictions_moved_at < _REPAIR_SETTLE_S
            or depth > _REPAIR_MAX_DEPTH
            or now < next_allowed_at
        ):
            continue

        attempts += 1
        logger.info(
            "book.repair_requested: attempt=%s depth=%s mbp_evictions=%s unseeded_s=%.1f",
            attempts,
            depth,
            evictions,
            now - lost_at,
        )
        try:
            seeded = await _request_reseed(
                nats_client,
                order_book,
                symbol(),
                exchange,
                delay_ms=delay_ms,
                timeout_s=timeout_s,
                tick_size=tick_size,
                drop_counts=lambda: {"queue_mbp": pressure()[1]},
                sleep=sleep,
                clock=clock,
            )
        except Exception:
            logger.warning("book.repair_failed: attempt=%s", attempts, exc_info=True)
            seeded = False
        if seeded:
            interval = _REPAIR_MIN_INTERVAL_S
        else:
            interval = min(interval * 2, _REPAIR_MAX_INTERVAL_S)
        next_allowed_at = now + interval
        if attempts >= _REPAIR_MAX_ATTEMPTS:
            logger.warning("book.repair_cap_reached: attempts=%s", attempts)
            return
```

The first docstring line is 91 characters inside the function; keep it on one line.

5g. `src/booksmart/main.py`. Insert this function directly after `_start_book_reseed` (after its `return task`, before `async def main() -> None:`), with two blank lines either side:

```python
def _start_book_repair(
    *,
    feed,
    order_book,
    settings,
    product_spec,
    symbol,
    done_callback=None,
):
    """The mid-session book repair, started once per market connect.

    Module level for the reason ``_start_book_reseed`` gives. Unlike that helper,
    this one resolves ``book_reseed_enabled`` itself: the loop has no early return
    to own, and the flag that stops the startup lever stops this one too.
    ``symbol`` is a callable, read when a request fires.
    """
    from .config import FeedMode
    from .feeds import book_reseed

    if settings.feed_mode != FeedMode.NATS or not settings.book_reseed_enabled:
        return None
    nats_client = getattr(feed, "nats_client", None)
    if not nats_client:
        return None

    def pressure() -> tuple[int, int]:
        status = feed.get_status()
        return (
            int(status.get("event_queue_depth", 0)),
            int(status.get("dropped_from_queue_by_type", {}).get("mbp", 0)),
        )

    task = asyncio.create_task(
        book_reseed.repair_book_seed(
            nats_client,
            order_book,
            symbol,
            product_spec.exchange,
            pressure=pressure,
            timeout_s=settings.book_reseed_timeout_seconds,
            delay_ms=settings.book_reseed_delay_ms,
            tick_size=product_spec.tick_size,
        )
    )
    if done_callback is not None:
        task.add_done_callback(done_callback)
    return task
```

5h. `main.py`, the declaration. Find:

```python
    book_drain_live = asyncio.Event()
    book_reseed_task: asyncio.Task | None = None
```

Replace with:

```python
    book_drain_live = asyncio.Event()
    book_reseed_task: asyncio.Task | None = None
    book_repair_task: asyncio.Task | None = None
```

5i. `main.py`, `connect_market_feeds`. Find:

```python
        nonlocal market_feeds_connected, book_reseed_task
```

Replace with:

```python
        nonlocal market_feeds_connected, book_reseed_task, book_repair_task
```

Then find:

```python
            drop_counts=_book_reseed_drop_counts,
            done_callback=log_background_task_exception("book_reseed"),
        )
```

Replace with:

```python
            drop_counts=_book_reseed_drop_counts,
            done_callback=log_background_task_exception("book_reseed"),
        )
        book_repair_task = _start_book_repair(
            feed=feed,
            order_book=order_book,
            settings=settings,
            product_spec=product_spec,
            symbol=lambda: active_symbol,
            done_callback=log_background_task_exception("book_repair"),
        )
```

5j. `main.py`, `disconnect_market_feeds`. Find:

```python
        nonlocal market_feeds_connected
        await _disconnect_feed_stack(feed, options_feed, uoa_tap_feed, reason=reason)
```

Replace with:

```python
        nonlocal market_feeds_connected, book_repair_task
        # Before the unsubscribe: a reseed after it re-subscribes a closed market.
        if book_repair_task is not None:
            book_repair_task.cancel()
            book_repair_task = None
        await _disconnect_feed_stack(feed, options_feed, uoa_tap_feed, reason=reason)
```

5k. `main.py`, the shutdown `finally`. Find:

```python
        if options_stream_task:
            options_stream_task.cancel()
```

Replace with:

```python
        if options_stream_task:
            options_stream_task.cancel()
        if book_repair_task:
            book_repair_task.cancel()
```

Check first with Grep that `if options_stream_task:\n            options_stream_task.cancel()` occurs once in `main.py`; at `bcd327ca` it is at lines 6833-6834, inside the `finally` that starts at 6808.

-> verify:
- `PYTHONPATH=src python -m pytest tests/feeds/test_book_repair.py tests/feeds/test_book_repair_wiring.py -q` prints `19 passed`.
- The C4 command prints `111 passed`.
- `python -m ruff check --no-cache src/booksmart/feeds/book_reseed.py src/booksmart/main.py tests/feeds` prints `All checks passed!`.
- Grep `book_repair_task.cancel()` in `src/booksmart/main.py` returns 2 lines (C10); the C9 greps each return 1.

Commit (`src/booksmart/feeds/book_reseed.py` and `src/booksmart/main.py` only): `feat(reseed): re-arm the book reseed after a mid-session unseed`.

### Step 6: the mutation routine

Run only after Step 5 is committed, so `git checkout -- <file>` restores the committed fix and cannot delete it. For each mutant: apply the one change, run the named file, confirm the named test FAILS on the named assertion (paste the failing line), then `git checkout -- <file>`. A mutant that survives is a finding: STOP and report it; do not weaken a test or change the mutant to make it die. After the last one, `git status --porcelain -- src tests` must be empty.

Eviction mutants (file `src/booksmart/feeds/nats_feed.py`; run `PYTHONPATH=src python -m pytest tests/feeds/test_book_eviction_unseed.py -q`):

| id | change | must fail |
|---|---|---|
| E1 | delete the `self.order_book.mark_unseeded()` line (leave `pass` in the `if` body) | `test_an_evicted_book_delta_unseeds_the_book`, `test_an_evicted_book_image_unseeds_the_book` |
| E2 | delete the `isinstance(dropped_event, OrderBookSnapshot) and` condition | `test_an_evicted_trade_leaves_the_book_seeded`, `test_an_evicted_quote_leaves_the_book_seeded` |
| E3 | `OrderBookSnapshot` to `OrderBookEvent` in that `isinstance` | the delta and image tests |
| E4 | delete `and self.order_book.is_seeded()` | `test_a_second_eviction_does_not_restart_the_seed_clock` (on the `UNCONFIRMED` assert) |
| E5 | `isinstance(dropped_event, ...)` to `isinstance(event, ...)` | `test_an_evicted_book_delta_unseeds_the_book`, `test_an_evicted_trade_leaves_the_book_seeded` |

Repair mutants (file `src/booksmart/feeds/book_reseed.py`; run `PYTHONPATH=src python -m pytest tests/feeds/test_book_repair.py -q`):

| id | change | must fail |
|---|---|---|
| R1 | delete `if not armed:` and its `continue` | `test_no_reseed_for_a_book_never_seeded_on_this_connection` |
| R2 | delete the `now - lost_at < SEED_WAIT_SECONDS` clause | `test_reseeds_once_the_queue_settles_after_the_grace`, `test_no_reseed_when_the_book_reseeds_itself_inside_the_grace` |
| R3 | delete the `now - evictions_moved_at < _REPAIR_SETTLE_S` clause | `test_no_reseed_while_book_evictions_continue` |
| R4 | `depth > _REPAIR_MAX_DEPTH` to `depth >= _REPAIR_MAX_DEPTH` | `test_reseeds_with_the_queue_exactly_at_the_depth_limit` |
| R5 | delete the `depth > _REPAIR_MAX_DEPTH` clause | `test_no_reseed_while_the_queue_is_deep` |
| R6 | after the `if seeded:` block, `next_allowed_at = now + interval` to `next_allowed_at = now if seeded else now + interval` | `test_a_success_holds_the_next_reseed_for_the_minimum_interval` |
| R7 | `min(interval * 2, _REPAIR_MAX_INTERVAL_S)` to `interval` | `test_a_timed_out_reseed_doubles_the_wait`, `test_a_failed_publish_backs_off_and_the_loop_survives` |
| R8 | delete the `if attempts >= _REPAIR_MAX_ATTEMPTS:` block | `test_the_loop_returns_at_its_attempt_cap` (it ends in `_Stop` instead of returning) |
| R9 | add `fixed_symbol = symbol()` before `while True:` and pass `fixed_symbol` instead of `symbol()` | `test_the_symbol_is_read_when_the_reseed_fires` |
| R10 | remove the `try:`/`except Exception:` and its two lines, keeping the `_request_reseed` call | `test_a_failed_publish_backs_off_and_the_loop_survives` |
| R11 | `interval = _REPAIR_MIN_INTERVAL_S` under `if seeded:` to `interval = interval` | `test_a_failed_publish_backs_off_and_the_loop_survives` |
| R12 | delete `"delay_ms": delay_ms,` from the command frame in `_request_reseed` | `test_reseeds_once_the_queue_settles_after_the_grace` |
| R13 | delete `lost_at = None` in the `if order_book.is_seeded():` branch | `test_a_success_holds_the_next_reseed_for_the_minimum_interval` |

Wiring mutants (file `src/booksmart/main.py`; run `PYTHONPATH=src python -m pytest tests/feeds/test_book_repair_wiring.py -q`):

| id | change | must fail |
|---|---|---|
| W1 | delete `or not settings.book_reseed_enabled` | `test_no_repair_when_the_reseed_lever_is_disabled` |
| W2 | `.get("mbp", 0)` to `.get("bbo", 0)` in `pressure` | `test_started_repair_carries_its_live_arguments` |
| W3 | `delay_ms=settings.book_reseed_delay_ms` to `delay_ms=500` in `_start_book_repair` | `test_started_repair_carries_its_live_arguments` |
| W4 | delete `task.add_done_callback(done_callback)` in `_start_book_repair` (leave `pass`) | `test_started_repair_attaches_the_callback_it_is_given` |
| W5 | delete the `book_repair_task.cancel()` line in `disconnect_market_feeds` (leave `pass`) | `test_disconnect_cancels_the_repair_task` |
| W6 | delete the two `if book_repair_task:` lines in the shutdown `finally` | `test_shutdown_cancels_the_repair_task` |
| W7 | `symbol=lambda: active_symbol` to `symbol=active_symbol` at the call site | `test_the_repair_call_site_holds_the_task_and_reads_the_symbol_late` |
| W8 | `book_repair_task = _start_book_repair(` to `_start_book_repair(` (discard the handle) | `test_the_repair_call_site_holds_the_task_and_reads_the_symbol_late` |

Return the three tables with a `result` column (killed, the failing test and its assert line) in the report. The caller pastes them under `## Mutation results` below.

### Step 7 (caller, not the implementer)

- Full gates at the worktree's HEAD: `PYTHONPATH=src python -m pytest tests -q` (compare failures with the same command at `bcd327ca`; C6), `python -m ruff check --no-cache src scripts tests`, `python scripts/vale_changed.py` for this file's prose.
- Allocate the `Dnnn` row (C11) and paste the mutation tables (C7).
- Deploy: this ships in the product image (`src/` is copied by the Dockerfile), so it needs a rebuild and a recreate of `booksmart`, `booksmart-es` and `booksmart-nq` through `scripts/deploy.ps1`, together with D620 as the task's STATUS already plans. No mount, `.env.prod` or `config/` change is involved.

## Risks and escalation

### High-risk surface: yes

- **The live feed hot path.** Step 3 adds a check inside `NatsFeed._enqueue_event`, which runs for every event while the queue overflows (9,714,840 drops on NQ on 09-29, P23). The check is one `isinstance`, one `None` test and one attribute read, and it calls `mark_unseeded()` only on the seeded-to-unseeded transition, so it adds no allocation or I/O per eviction (DC1).
- **Automatic `rithmic.command` publishes.** Step 5 makes the system more active: it publishes reseed commands without an operator action. Each one cycles the whole market-data subscription for that product (P11). The bounds are in (a) and (c) below. They are constants in code (DC5), and the only off switch is `BOOK_RESEED_ENABLED`, which turns off the startup lever as well (DC6).
- **Data integrity.** Each reseed leaves a hole in `public.trades` and adds one LastTrade image print that nothing filters (P17-P19). See (a).
- **Shared book consumers.** At each image the book is replaced, not merged (`order_book.py:273-293`). Levels the evictions left behind vanish in one step, and `heatmap.on_book_update` and `level_reaction_monitor.on_book` see them leave, the same way they do at every connect today. That's the purpose of the repair, but a reader of the level-reaction output will see a burst of removals at each image.

These are why Step 6 runs the full mutation routine and why C1-C11 are binary.

### (a) What a reseed cycles, its tape cost, and the rate bound

- **Cycles:** an UNSUBSCRIBE and SUBSCRIBE of template 100 with `LastTrade | Bbo | OrderBook`, `delay_ms` apart (P11). Trades and quotes go dark for the gap as well as the book; MBO isn't subscribed by this feed (P2).
- **Cost per reseed, on the one measured:** a 0.62 s hole in `public.trades` plus one extra LastTrade image print (P15-P17, observed on N=1). The product's own trade and quote streams lose the same window, because the bridge stops publishing (P18).
- **Estimate for NQ on 09-29, not measured.** At the cash-session mean of 17.1 prints/s (P20), one reseed costs about 10.6 prints, and at the p99 second about 67. At 30.9 large prints per hour (P20), the expected number of large prints lost per reseed is about 0.005. About 8 reseeds would have fired on 09-29 (the lulls in P21 against the depth samples in P22), for about 85 prints of 399,397, or 0.02%.
- **Hard bound, by construction (DC5):** at least 300 s between requests, so at most 12 per hour, and at most 20 per connection. That is at most about 12.4 s of tape and 20 extra image prints per connection. The bound holds whatever the overflow does.

### (b) How long NQ would read unseeded on 09-29 (a consequence for the operator's render decision)

Estimate only, not measured: the repair isn't running yet, and the MBP eviction counter isn't stored (P23), so the overflow log lines stand in for it. Those lines are rate-limited (`nats_feed.py:1188`, at 1, 10, 100 and every 1,000th drop), so a gap between lines is an upper bound on a gap in evictions.

- **Blank** (UNSEEDED, drawn empty, P7): 30 s from the first eviction of each loss. The mark is set only on the transition (DC1), so a continuing overflow can't hold the column blank. About 8 to 10 losses on 09-29 gives roughly 4 to 5 minutes blank.
- **Dimmed** (UNCONFIRMED, P7): from 30 s after each loss until an image lands. The longest stretch is the first: overflow from 13:30:09 and no depth sample at or under 1,000 until 14:44:39 (P22), so about 13:31 to 14:44. Together with the shorter windows around 14:48-15:08 and 15:50-16:08 (N9), that comes to about 1 h 45 min dimmed.
- **Clean** (SEEDED, drawn normally): roughly 4 h 20 min to 4 h 40 min of the 6.5 h cash session, including 15:08-15:47 and 16:08-19:48, when the lulls let a reseed land.
- **What it replaces:** today, NQ columns read SEEDED all session and draw normally, with the ghost levels the evictions left behind (`docs/nq-rth-divergence-2026-09-30.md`). So the change turns about 1 h 50 min of confidently wrong columns into blank or dimmed ones, and repairs the book in the lulls.
- **Operator decision:** whether blank-then-dimmed is the right rendering for a book that lost updates. That belongs to the frontend treatment, which is out of scope here, and it isn't this plan's call.

**ES consequence, also the operator's.** ES gets the eviction unseed (DC1) but no repair, because `BOOK_RESEED_ENABLED` is `"false"` for `booksmart-es` as the C3 control (P24, DC6). After its first MBP eviction in a connection, ES reads blank for 30 s and then dimmed until the next connect. ES overflowed on 09-29 (263,989 drops, P23); how many of those evicted a book update isn't measured. The choice is to keep the control and accept dimmed ES columns after an overflow, or to flip the compose value. Flipping it is a compose change, applied at a recreate, and it also switches on the ES startup lever.

**GC** gets both the unseed and the repair (flag `"true"`, P24). It overflowed far less (45,443 drops on 09-29, P23), so fewer losses are expected. That's inferred from the drop totals, not measured per type.

### (c) Head-of-line blocking of `rithmic.command`, and the `is_seeded()` readers

- Each reseed holds the bridge's single command loop for `delay_ms` (500 ms live on all three products, P42) plus two sends (P10, P11). The repair has at most one request in flight per product, because it awaits `_request_reseed`. With the spacing and cap in DC5, that is at most 12 requests per hour and 20 per connection, so the loop is held for at most about 10 s per connection per product.
- A command that arrives during a reseed, a roll for example, waits at most about 0.5 s. GC and NQ share the one bridge, so if both fire together the worst case is about 1 s. ES has the lever off (P24).
- **`is_seeded()` and `seed_state()` readers:** only `book_reseed.py` itself and the sampler through `seed_state()` (P8, N4). Nothing in `src/` stops, resets or clears on an unseeded book, so the eviction mark changes the render flag and the repair trigger and nothing else.
- **The startup lever and the repair can't both fire on the same loss.** The repair arms only after a poll that reads the book seeded (DC4). The startup lever fires only on a book that never seeded after connect, and it has returned before that seeded read can happen.

### Hard stops for the implementer

Stop and report, without working around it, if any of these happens:

- A baseline count in the Steps preamble doesn't hold before your first change. This is the "test already failing" STOP condition in `AGENTS.md`.
- A find text in Steps 1, 3 or 5 doesn't match exactly once. Another session may have moved the code, and the plan's line numbers are against `bcd327ca`.
- A red run fails for a reason other than the one named (C2, C3), or a green run's count differs from the one named (C4, C5). Don't adjust the expected number.
- A mutant in Step 6 survives. Report the mutant, the command and the output. Don't strengthen or weaken a test to kill it; that's the caller's call.
- The pre-commit hook refuses a commit and the fix would mean changing anything other than your own new lines.
- The design turns out to need a change under `services/`, to `BaseFeed` or `BaseOptionsFeed`, to `Settings`, or any Python Rithmic path. Planning hit none of these.

### Work-inventory candidates (the caller files these; none is built here)

| candidate | why it isn't built now | trigger to revisit |
|---|---|---|
| Crossed-book backstop | No cause of a crossed book other than eviction is evidenced (P28, DC10). | A crossed book seen at a time with no MBP eviction on the counter. |
| Futures snapshot-print filter | Pre-existing: every subscribe adds one image print (P19); the repair repeats it at most 20 times per connection (a). | Any volume or large-trade study that counts prints at the second of a reseed. |
| Re-arm a failed startup reseed | The repair arms only after a seeded read, so 2 of the 4 recorded startup timeouts (`level_count` 130 and 147, P29, N15) would still go unrepaired. | Another `book.reseed_timeout` on a product that has levels. |
| ES repair | The flag is off as the C3 control (P24). | The operator's ruling on the ES consequence in (b). |
| Cancel `book_reseed_task` on disconnect and at shutdown | Pre-existing (P30). A disconnect within about 35 s of a connect could publish a startup reseed that re-opens the stream (N10). | Any disconnect-then-subscribe seen in the bridge log within 60 s of a connect. |

### STOP conditions hit in planning

None. There is no bridge change, no `BaseFeed` or `BaseOptionsFeed` change, no Python Rithmic path and no `.env` write. The plan has 3 phases (DC12), inside this tier.

## Mutation results

Run by the implementer after `7f536b80`, each mutant restored with `git checkout -- <file>`; `git status --porcelain -- src tests` empty after. 26 of 26 killed. Line numbers are in the test files at `7f536b80`.

| id | result (failing tests, assert line) |
|---|---|
| E1 | killed: delta `:80`, image `:89`, second-eviction `:122` |
| E2 | killed: trade `:98`, quote `:107` |
| E3 | killed: delta `:80`, image `:89`, second-eviction `:122` |
| E4 | killed: second-eviction `:124` (`SeedState.UNCONFIRMED`, got UNSEEDED) |
| E5 | killed: delta `:80`, image `:89`, trade `:98`, quote `:107` |
| R1 | killed: `test_no_reseed_for_a_book_never_seeded_on_this_connection` `:183` (got `[31.0]`) |
| R2 | killed: grace `:132`, reseeds-itself `:194`, depth-limit `:172`, doubles `:204` |
| R3 | killed: `test_no_reseed_while_book_evictions_continue` `:150` |
| R4 | killed: `test_reseeds_with_the_queue_exactly_at_the_depth_limit` `:172` (got `[]`) |
| R5 | killed: `test_no_reseed_while_the_queue_is_deep` `:161` |
| R6 | killed: min-interval `:231`, failed-publish `:261` |
| R7 | killed: doubles `:204`, failed-publish `:261` |
| R8 | killed: `test_the_loop_returns_at_its_attempt_cap` (ends in `_Stop`, `:214`) |
| R9 | killed: `test_the_symbol_is_read_when_the_reseed_fires` `:250` |
| R10 | killed: failed-publish `:259` (`ConnectionError` propagates) |
| R11 | killed: failed-publish `:261` (got `[35.0, 635.0]`) |
| R12 | killed: grace `:132` (frame lacks `delay_ms`) |
| R13 | killed: min-interval `:231` (got `[35.0, 335.0, 710.0]`) |
| W1 | killed: `test_no_repair_when_the_reseed_lever_is_disabled` `:87` |
| W2 | killed: live-arguments `:110` (`(7, 11) == (7, 3)`) |
| W3 | killed: live-arguments `:112` (`500 == 250`) |
| W4 | killed: `test_started_repair_attaches_the_callback_it_is_given` `:130` |
| W5 | killed: `test_disconnect_cancels_the_repair_task` `:141` |
| W6 | killed: `test_shutdown_cancels_the_repair_task` `:153` |
| W7 | killed: call-site `:176` |
| W8 | killed: call-site `:173` (`[] == ['book_repair_task']`) |

## Working notes

Planner's notes, appended as findings land. `file:line` against main at `bcd327ca`.

- N1. Every MBP message, image or delta, reaches the queue as an `OrderBookSnapshot` carrying `update_type` (`nats_feed.py:1321-1366`). `OrderBookEvent` is MBO, and the NATS feed never subscribes MBO (`nats_feed.py:476-479`), so `_event_type_name` maps `OrderBookEvent` to `"mbo"` (`:1207`) and the `"mbp"` eviction counter is exactly `OrderBookSnapshot` (`:1209`). Decision input: the eviction trigger is `isinstance(dropped_event, OrderBookSnapshot)`; an `OrderBookEvent` check would be dead code on this feed.
- N2. Eviction is of the queue HEAD (`nats_feed.py:1170`), so everything still queued is newer than the evicted event. If a type-3 image is still queued behind an evicted delta, the image is applied later and sets `_seeded = True` (`order_book.py:273-293`), which correctly supersedes the unseed. If the evicted event IS the image, the book stays unseeded and the loop retries. So an evicted snapshot needs no handling different from an evicted delta.
- N3. `mark_unseeded()` restamps `_unseeded_since = time.monotonic()` on every call (`order_book.py:240-241`); `seed_state()` returns UNSEEDED for the first `SEED_WAIT_SECONDS = 30.0` after the stamp and UNCONFIRMED after (`order_book.py:46`, `:221-230`). The sampler maps UNSEEDED to `FLAG_UNSEEDED` and UNCONFIRMED to `FLAG_UNCONFIRMED` (`sampler.py:185-188`); the frontend draws `FLAG_UNSEEDED` as `'empty'` and `FLAG_UNCONFIRMED` as `'unconfirmed'` (dimmed) (`renderState.ts:46`, `:53`, `:64-67`). Consequence: an unseed on EVERY eviction would restamp the clock millions of times and hold NQ at UNSEEDED (blank) for the whole overflow plus 30 s; an unseed only on the seeded-to-unseeded transition gives 30 s blank then dimmed.
- N4. `is_seeded()` readers in `src/`: only `book_reseed.py:79` and `:108`. `seed_state()` readers: only `sampler.py:179`. `divergence.py` does not read seed state (grep `seed|Seed` in it: no match). `mark_unseeded()` callers: `nats_feed.py:504` (subscribe), `:993` (bridge restart), `main.py:328` (roll), `order_book.py:204` (clear), `:270` (MBP clear/no-book). Nothing treats unseeded as a reason to stop or reset.
- N5. The bridge's `reseed` is awaited inline in the single command loop (`CommandListener.cs:92-105`, `:153-178`) and runs `ReseedMarketData` (`SubscriptionManager.cs:248-275`): an UNSUBSCRIBE of template 100 with `MarketDataUpdateBits = LastTrade | Bbo | OrderBook` (`SubscriptionManager.cs:39-42`, `:281-289`), `Task.Delay(delayMs)`, then SUBSCRIBE with the same bits. So a reseed cycles trades and BBO as well as the book, not MBP alone. MBO (template 117) is untouched but not subscribed by this feed anyway.
- N6. One real mid-session reseed exists to measure: NQ, 2026-09-25, `book.reseed_requested` 16:36:57.448Z, `book.reseed_seeded elapsed_s=6.792` (`D:\booksmart-data\nq\logs\booksmart.log.2` lines 20739, 20741; the queue was overflowing at the time, lines 20702-20737). `public.trades` NQZ6: last print before the gap 16:36:57.380756, next print 16:36:58.000000, a 0.619 s hole; the next largest holes in 16:36:30-16:37:30 are 0.80, 0.79, 0.77 s at other times, so at that minute's rate (5 to 78 prints per second) the hole is not separable from ordinary gaps by size alone. The 16:36:58.000000 print is the only whole-second NQZ6 timestamp among 387,805 prints in the 09-25 cash session: it is Rithmic's LastTrade image on the resubscribe.
- N7. `public.trades` is written by the recorder's own NATS subscription (`recorder/capture.py:318-325`), not from the product's event queue, so queue evictions never cost `public.trades` rows but a bridge-side reseed does (the bridge stops publishing for the gap). The recorder skips vendor snapshot prints for OPTIONS only (`capture.py:494-502`, B7); for futures neither the recorder nor `NatsFeed` reads `_K_IS_SNAPSHOT` (`nats_feed.py:97` is defined and never read), so each resubscribe's LastTrade image lands as one extra futures print. Pre-existing on every subscribe; a reseed repeats it.
- N8. NQ 2026-09-29 cash (13:30-20:00Z), `public.trades`: 399,397 prints, 17.1/s mean, per-second p50 11, p90 39, p99 108, max 816; prints of volume >= 15 (the NQ large-trade threshold, `threshold_contracts: 15` in the observability line): 201, 30.9 per hour.
- N9. NQ 2026-09-29 overflow is bursty, not continuous: 6,705 overflow log lines 13:30:09 to 20:06:07, with 64 gaps of 10 s or more between consecutive lines, the long ones 13:57:47-14:00:58 (191 s), 14:48:11-14:52:58 (288 s), 14:57:44-15:01:56 (252 s), 15:02:04-15:47:47 (2,743 s), 15:50:41-15:56:32 (350 s), 15:56:55-16:01:19 (264 s), 16:02:45-19:48:53 (13,568 s). The 40 s `system_metrics` samples show depth swinging 0 to 42,415 inside the 15:02-15:47 lull with zero overflow, and depth at or under 1,000 at 14:44:39, 14:45:18, 15:04:07, 15:08:16, 15:13:03 onward, 15:51:34, 15:52:17, 15:59:17, 16:07:58, 20:08:00 onward.
- N10. `book_reseed_task` is never cancelled on disconnect (`main.py:6091`, `:6158`; grep `book_reseed_task` has no `.cancel`). Harmless for a one-shot that ends within `wait_s + timeout_s`; a loop that outlives the session would publish reseeds to a closed market, and on a symbol the bridge no longer holds `ReseedMarketData` degenerates to a plain SUBSCRIBE (`SubscriptionManager.cs:239-240`, `:264-271`), which would re-open the stream. So a repair loop must be cancelled at `disconnect_market_feeds`.
- N11. `active_symbol` changes mid-connection on a roll (`main.py:2876`), with no reconnect. A loop that captured the symbol string at connect would, after a roll, reseed the retired contract, which by N10's mechanism re-subscribes it. So the repair loop must read the symbol when it fires.
- N12. Baseline (2026-09-30, PowerShell, `PYTHONPATH=src`): `tests/feeds/test_book_reseed.py` 6 passed; `tests/feeds/test_book_reseed_wiring.py` 8 passed; `tests/integration/test_nats_feed_status.py` 41 passed; `tests/heatmap/test_divergence.py` 25 passed.
- N13. Ruled out: gating the repair on `seed_state() is UNCONFIRMED`. It would work, but it ties the loop to the book's own monotonic stamp, which the tests cannot drive without patching `time` inside `order_book.py`; the loop keeps its own clock instead (injected, so tests run with no sleep), and uses the same 30 s constant `SEED_WAIT_SECONDS`.
- N14. Ruled out: changing `ensure_book_seeded` into the loop. Its six tests `await` it and assert exactly one publish (`test_book_reseed.py:111`, `:150`, `:169`), and its wiring tests `await` the started task (`test_book_reseed_wiring.py:126`, `:166`, `:225`); a never-returning coroutine would hang all of them, and the startup and mid-session triggers are different conditions. A separate coroutine and starter leave those 14 tests untouched.
- N15. Every `book.reseed_*` line in the product logs (Grep over `D:\booksmart-data\**\booksmart.log*`, 2026-09-30): the startup lever timed out 4 times: NQ 2026-09-20 22:00:16 (`level_count=0` before and after), NQ 2026-09-24 20:30:19 (`queue_mbp` drops 2,730,284, level_count 130 then 239), NQ 2026-09-24 22:00:21 (`level_count=0` before and after), GC 2026-09-24 22:00:32 (147 then 221). One seeded (NQ 2026-09-25 16:36:57, N6). Every other line is `reseed_skipped_seeded`. So two of the four timeouts were a market sending no book at all, which is why the repair arms only after it has seen a seeded book; the other two are a failed startup reseed that the repair, armed that way, does not cover (work-inventory candidate, Risks).
- N16. `main()`'s shutdown `finally` cancels each background task by name (`main.py:6808-6834`); `book_reseed_task` is not among them. A repair loop left running across shutdown could publish a reseed after `_shutdown_market_feeds` unsubscribed (`main.py:2098-2100`, `:6850`), which by N10 re-opens the stream for a dead process. So the repair task is cancelled in that `finally` as well as in `disconnect_market_feeds`. `book_reseed_task` and `book_repair_task` are locals of `main()` at the same level as that `finally` (`main.py:6091`, `:6804`).
- N17. `get_status()` builds `event_queue_depth` from `self._event_queue.qsize()` and `dropped_from_queue_by_type` from a dict copy (`nats_feed.py:612`, `:614`); the rest is cached fields and small helpers (`:595-672`). Cheap at 1 Hz.
- N18. `OrderBook.replace_mbp_levels` with `update_type` 1 or 2 also unseeds (`order_book.py:261-271`), so the eviction tests queue a type-4 delta, not the type-1 message `test_nats_feed_status.py:163-170` uses. Type 3 is the only seeding path (`:273-293`), and a fresh `OrderBook()` reads unseeded with `_unseeded_since is None` (`:221-226`).
- N19. Gates the new tests must pass: `scripts/test_hygiene.py` refuses a nonzero literal `sleep()` only when the call is bare `sleep(...)` or `time.sleep`/`asyncio.sleep` (`test_hygiene.py:95-116`), so a fake clock's `scenario.sleep` passes; it refuses an `assert` reading another object's `_private` attribute but not a SCREAMING_CASE constant (`:119-125`). `scripts/comment_budget.py` scores ADDED lines only: 3 per comment block, 15 per docstring region (whole region, added lines counted), 50% of the diff past a floor (`comment_budget.py:40`, `:133-179`). Ruff line length is 100 (`pyproject.toml:87`).
- N20. `active_symbol` is a local of `main()` rebound by the roll closure through `nonlocal` (`main.py:2578`, `:2809`, `:2876`), so `lambda: active_symbol` written in `connect_market_feeds` reads the current contract at call time.
