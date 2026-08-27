Verdict: the P7 emission path is not safe to arm tonight at `46b434da`. It needs a fix first.

Raw candidates considered: 21. Verified: 8, comprising 4 production defects and 4 surviving test mutants. Open questions: 0.

The worktree changed concurrently during this review. Every citation below is pinned with `git show 46b434da:<path>`. I made no edits.

## Production findings

### 1. Blocker: concurrent arms can persist and deliver the same code

Problem: `publish_sync` creates independent publish tasks, and each asynchronous subscriber becomes another task. There is no serialization between separate publishes. The synchronous runner can loop over several resolved episodes and schedule several `EpisodeArmed` events before yielding. Each emission then counts, yields, and saves separately. Citations: `46b434da:src/booksmart/core/event_bus.py:60-86`, `46b434da:src/booksmart/core/event_bus.py:88-96`, `46b434da:src/booksmart/episodes/runner.py:581-617`, `46b434da:src/booksmart/episodes/runner.py:703-718`, `46b434da:src/booksmart/signals/episode_emission.py:193-212`.

Why wrong: two handlers can both read zero, both construct `EP...1`, then both insert and deliver it. The index is not unique, so the collision is silent. Citation: `46b434da:src/booksmart/core/booksmart_data_models.py:67-74`.

The narrow in-memory probe against the real bus and service produced:

```text
count_readers=2
saved_codes=['EP270826NY1', 'EP270826NY1']
delivered_codes=['EP270826NY1', 'EP270826NY1']
```

The race-free statement transfers only to the orchestrator’s single signal-loop path. It does not transfer to this `publish_sync` caller. Citations: `46b434da:src/booksmart/signals/signal_code.py:3-8`, `46b434da:src/booksmart/ai/orchestrator.py:1672-1684`.

Suggested fix: allocate the sequence and insert the row in one serialized operation. At minimum, hold one service-owned `asyncio.Lock` from before the count through the completed save, and add a concurrent two-arm test. A database-level lock is safer if a product can ever have two processes.

Grade: blocker.

### 2. Major: the allegedly product-wide count is narrowed to one contract

Problem: `on_armed` passes `event.instrument` into `count_signals_for_session`. `product_scope` treats an explicit contract as a narrowing prefix. Its own documentation says the session counter must use the product root so it does not reset on contract roll. Citations: `46b434da:src/booksmart/signals/episode_emission.py:200-205`, `46b434da:src/booksmart/signals/product_scope.py:20-23`, `46b434da:src/booksmart/signals/product_scope.py:32-55`.

Why wrong: the process follows sequential contracts through `EpisodeRunner.reset`. After a roll, rows from the retired GC contract are excluded, the budget refills, and `EP...1` can be issued again for the same product and killzone. Citations: `46b434da:src/booksmart/episodes/runner.py:174-195`, `46b434da:src/booksmart/main.py:2603-2627`.

The existing test actively codifies the wrong scope: it calls GCZ6 and GCZ7 separate “products,” although both are GC contracts. Citation: `46b434da:tests/signals/test_episode_emission.py:204-229`.

Suggested fix: resolve `event.instrument` to its product root before counting, then replace the contract-isolation test with a roll test asserting one shared budget and monotonically increasing codes.

Grade: major.

### 3. Major: a count query error can still produce and deliver code 1

Problem: `count_signals_for_session` converts every query exception into zero. `save_signal` then uses a separate session and transaction. `bd_ready` confirms only that a session factory exists, not that the count query succeeded. Citations: `46b434da:src/booksmart/signals/repository.py:196-231`, `46b434da:src/booksmart/signals/repository.py:40-66`, `46b434da:src/booksmart/core/booksmart_data.py:146-167`.

Why wrong: a count timeout, transient read failure, or selective permission failure can be followed by a successful insert. The guard then sees a positive row id and sends a duplicate `EP...1`. A missing table would also break the insert and remain closed, but that control does not prove every count failure also prevents the insert.

Suggested fix: use a strict count for this path that propagates query errors, preferably inside the same atomic allocation-and-insert operation as finding 1.

Grade: major.

### 4. Major: one Sydney killzone has two persistence prefixes

Problem: the scheduler calls 21:00Z through midnight one Sydney session, while `source_date_for` advances its date at 22:00Z because it uses UTC+2. `session_prefix` combines those independently. Citations: `46b434da:src/booksmart/killzones/scheduler.py:125-162`, `46b434da:src/booksmart/signals/signal_code.py:39-41`, `46b434da:src/booksmart/signals/episode_emission.py:114-117`.

Observed prefixes:

```text
2026-08-27T21:30:00+00:00 EP270826SYD
2026-08-27T22:30:00+00:00 EP280826SYD
```

Why wrong: the code claims every emission in one killzone shares a prefix, but the budget and sequence reset one hour into Sydney. Tonight’s 21:00Z to 22:00Z maintenance closure greatly reduces the immediate exposure, but the invariant remains false and can matter in other seasonal maintenance windows or replayed timestamps.

Suggested fix: derive one canonical date for the logical session occurrence, including the session’s wrap behavior, and test both sides of 22:00Z.

Grade: major.

## Mutants that would survive

These were not applied because the review was read-only. Static tracing shows the current tests would not kill them.

1. `46b434da:src/booksmart/signals/episode_emission.py:212`

   Exact edit:

   ```python
   if not await save_signal(payload) or not await save_signal(payload):
   ```

   Every successful emission writes two identical rows but delivers once. The restart test still reaches a count of two after its first publish and passes. Code lookups return one matching row. Suggested fix: assert exactly one stored row after one successful publish.

   Grade: major.

2. `46b434da:src/booksmart/signals/repository.py:223`

   Exact edit:

   ```python
   SignalModel.signal_code.like(f"{prefix[:8]}%")
   ```

   Ordinary prefixes are already eight characters, while an episode prefix loses its session suffix. Current persistence tests contain only one episode session per database fixture, so they still pass. Production would count all episode sessions on that source date together. Suggested fix: seed two `EP` sessions on the same date and assert independent counts.

   Grade: major.

3. `46b434da:src/booksmart/signals/episode_emission.py:167`

   Exact edit:

   ```python
   confirming_at=fresh.at.replace(microsecond=0),
   ```

   All stamp fixtures use whole-second timestamps, so the exact-row join can lose production precision without a failure. Suggested fix: use a nonzero-microsecond confirming timestamp and assert byte-exact ISO preservation.

   Grade: major.

4. `46b434da:src/booksmart/signals/episode_emission.py:84`

   Exact edit:

   ```python
   "episode_type": self.side,
   ```

   Production emission tests do not assert this field, and formatter tests construct their payload manually with the correct value. Suggested fix: pass a real `EpisodeEmitter.build(...).to_signal()` payload into the formatter and assert the structured episode type.

   Grade: major.

## Fail-closed assessment

No additional defect was verified in the truthiness guard itself.

- The only explicit falsy failure return is zero when `bd_ready()` is false. Successful persistence returns the generated positive row id after the context manager commits. Citations: `46b434da:src/booksmart/signals/repository.py:40-66`, `46b434da:src/booksmart/core/booksmart_data.py:146-160`.
- Session creation, flush, serialization, and commit errors raise. `EventBus` logs the asynchronous handler error, and control never reaches delivery. Citations: `46b434da:src/booksmart/core/event_bus.py:81-86`, `46b434da:src/booksmart/signals/episode_emission.py:212-233`.
- No normal path writes a row and returns falsy, or skips the write and returns truthy.
- The delivery exception branch begins only after successful save. It cannot mask persistence exceptions and did not acquire any new masking scope. Citation: `46b434da:src/booksmart/signals/episode_emission.py:221-242`.

## Three new tests

| Test | Assessment |
|---|---|
| Restart, `46b434da:tests/signals/test_episode_emission.py:320-339` | Not tautological, but incomplete. Count two proves no third row after the modeled restart. It can still pass with two duplicate codes, including the demonstrated concurrency race. The test title overclaims that it pins code reissue. |
| Cannot persist, `46b434da:tests/signals/test_episode_emission.py:342-366` | Sound for the explicit degraded return. Patching `repository.bd_ready` affects both count and save, but count returns zero and therefore does not stop construction. The real save guard is reached. It does not cover a count exception followed by a successful insert. |
| Confirming stamp, `46b434da:tests/signals/test_episode_emission.py:369-411` | Sound and comfortably off the boundary. The arithmetic is `0.8 × 2^(-300/1800) = 0.712718`, versus a 0.60 threshold. Age is 300 seconds versus a 900-second freshness window. Its remaining gap is timestamp subsecond precision. |

## Edge refutations

- A wall-clock session boundary crossed between count and save does not change one emission’s prefix. Both prefix and code use the immutable `decision.at`.
- No other production writer at this commit creates signal codes beginning with `EP`; the prefix isolates the episode family.
- The 730-day retention job cannot partially remove rows from tonight’s current session. Manual or corrupt partial deletion could still make count differ from the highest sequence, but that was not confirmed as a normal path.
- A process has one active contract subscription at a time, but it handles successive contracts after roll and can retain outstanding tasks from the retired contract.

## P7-8

I agree this is only a trader-facing wording and information-priority decision, not a hidden correctness defect.

The formatter test deliberately supplies `episode_type="STOP_RUN_RECLAIM"` and still asserts the generic `EPISODE` header. This is deliberate omission, not an absent field or failed extraction. Citations: `46b434da:tests/test_telegram_formatters.py:236-260`, `46b434da:src/booksmart/telegram/formatters.py:532-576`.

Missing `episode_type` does not break formatting because the formatter never reads it. Missing confidence defaults to LOW, missing level is skipped, and missing id uses the legacy header branch. The plan divergence remains real, but it is the wording call already identified as P7-8.

## Explicit verdict

The P7 emission path is not safe to arm tonight as it stands at `46b434da`. It needs a fix first.

The single smallest coherent change is to replace the separate count and save calls with one strict atomic repository operation. It must serialize by canonical product plus logical killzone, allocate the next sequence, insert the row, and fail without delivery on any read or write error. This closes the blocker and the three sequence-edge defects in one persistence boundary.
