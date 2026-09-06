**1. MAJOR — A completed ladder can still publish `STOP_HIT` after rehydration.**

**Location:** `src/booksmart/ai/orchestrator.py:4029` at `7f3908ca`; introduced by `4af71ce2`. The missing test case is at `tests/ai/test_orchestrator_lifecycle.py:610`.

**Failure scenario:** Persist a recent `GCM6` LONG signal with `status="ACTIVE"`, stop `4447`, and targets `4453` and `4456` both already hit. Restart, rehydrate it, then receive a first tick at `4400`.

The stop branch executes before the new closure branch. It publishes `STOP_HIT`, persists `INVALIDATED`, and continues without reaching the closure. This preserves the original defect for the legacy population the plan explicitly promises to repair.

**Evidence run:** A Python stdin harness exercised the real repository and orchestrator against in-memory SQLite: `save_signal → rehydrate_active_signals → check_signal_levels → get_latest_signal`, with a real `EventBus`.

| Targets already complete | First tick | Published events | Persisted status |
|---|---:|---|---|
| Yes | 4451 | None | `CLOSED` |
| Yes | 4400 | `STOP_HIT` | `INVALIDATED` |
| No | 4400 | `STOP_HIT` | `INVALIDATED` |

The existing regression test deliberately chooses the first, safe-price case. The second case is untested.

The implementation follows C2’s prescribed placement. The plan’s rejection of an earlier terminal check, at `tasks/signal-q1q2-plan-2026-09-06.md:547`, overlooks already-persisted complete ladders.

**Required correction:** Terminalize already-complete rehydrated ladders before stop evaluation, while retaining stop-first behavior for unfinished ladders. Add the beyond-stop restart case. This requires revisiting the locked placement decision.

---

**2. MAJOR — The richer ATR seam has no positive-value integration guard.**

**Location:** `tests/ai/test_orchestrator_attempts.py:894` and `:980` at `7f3908ca`, added by `f9920705`; production seam at `src/booksmart/ai/orchestrator.py:3836`.

**Failure scenario:** The only richer-provider double returns `ATRReading(None, "STALE")`. Positive-value orchestrator tests use providers exposing only `atr_points()`. Consequently, the tests do not establish that the new richer branch preserves a usable ATR.

**Evidence run:** I applied this mutation in memory:

```python
# Original
return reading()

# Mutant
return ATRReading(None, reading().reason)
```

All **113 focused tests passed**.

A separate control used a real `MinuteBarATR`, a populated live series, and a pinned provider clock:

| Observation | Original | Mutant |
|---|---|---|
| Provider reading | `7.050000000000003`, no reason | Same |
| Persisted attempt | ATR `7.050000000000003`, no reason | ATR null, reason null |
| Parsed signal without structural levels | `LONG` | `NO_SIGNAL` |
| Signal stop | `1989.42` | Null |
| Recorded volatility floor | `35.25` ticks | Null |

This is a verified **test-coverage defect**. The original implementation preserved the value in the control; I am not asserting that it currently drops healthy ATR readings.

**Required correction:** Exercise a positive richer reading through both signal construction and attempt persistence, preferably using `MinuteBarATR` with a fixed clock. Assert the numeric value and observable geometry. The mutation above must fail those tests.

---

**3. MINOR — Five new database tests are classified as `small`.**

**Location:** At `7f3908ca`:

- `tests/ai/test_orchestrator_lifecycle.py:577`
- `tests/ai/test_orchestrator_lifecycle.py:596`
- `tests/ai/test_orchestrator_attempts.py:980`
- `tests/ai/test_orchestrator_attempts.py:1005`
- `tests/test_signal_attempts_repo.py:247`

**Failure scenario:** Selecting `-m small` includes these tests, which initialize SQLite, create tables, and perform database operations. That violates the repository’s declared small-test boundary even though the database is in memory. The lifecycle and persistence paths also read the wall clock.

**Evidence run:** A pytest collection plugin printed the effective size marker for all five: each was `["small"]`. Their executed fixtures use `bd_session` from `tests/conftest.py`.

C29 explicitly directed this classification, so this is a plan-level taxonomy conflict, not an implementation misreading. Classify the new database tests as `medium`; no existing-suite sweep is needed.

---

**Mutation verification**

All mutations were applied to Python objects or compiled ASTs **in memory**, without modifying source files. Originals were restored afterward, or the isolated process exited.

The **20 claimed kills reproduced**, including their reported failure counts in the relevant test files:

| Group | Mutant | Failing tests |
|---|---|---:|
| G1 | Remove nonempty-ladder condition | 1 |
| G1 | Remove `not` | 7 |
| G1 | Remove closure’s `mutated = True` | 1 |
| G1 | Write `ACTIVE` instead of `CLOSED` | 4 |
| G1 | Close after persistence | 2 |
| G2 | Swap `GAP` and `THIN` | 2 |
| G2 | Change bucket-count `>=` to `>` | 1 |
| G2 | Remove staleness branch | 3 |
| G2 | Return `NO_BARS` for empty series | 1 |
| G2 | Invert usable-ATR condition | 9 |
| G2 | Delegate `atr_points()` to `.reason` | 6 |
| G2 | Remove exception reason | 1 |
| G3 | Ignore provider’s richer method | 1 |
| G3 | Remove no-provider branch | 2 |
| G3 | Remove `UNATTRIBUTED` reason | 1 |
| G3 | Replace `ERROR` with `UNATTRIBUTED` | 1 |
| G3 | Drop reason from attempt call | 4 |
| G3 | Drop reason from row mapper | 5 |
| G3 | Remove staging model column | 2 |
| G3 | Drop signal-payload reason | 2 |

Both explicit “only arm” claims reproduced:

- Removing closure’s `mutated = True` failed only `test_a_rehydrated_complete_ladder_is_closed_and_persisted`.
- Ignoring the richer provider failed only `test_a_providers_own_reason_reaches_the_attempt_row`.

The `isinstance(t, dict)` mutant survived **73 tests** covering the lifecycle, mechanical-candidate, and reversal call sites. Profiling recorded **33 executions of the mutated helper**, so this was not an unexecuted mutation. I could not independently reproduce its *whole-suite* survival because of the full-suite limitation below.

Its “unreachable from every call site” explanation is incorrect. With targets `[None, {"price": 4453, "hit": False}]`, the original `_select_active_position()` returned the signal; the mutant raised:

```text
AttributeError: 'NoneType' object has no attribute 'get'
```

The malformed-target branch is unreachable through the lifecycle loop because that loop fails earlier. It is reachable through selection.

**Resilience**

P1’s two original predicate expressions and the extracted expression matched by AST inspection; its test diff was empty. I also inlined the predicate at all three consumers in memory: **73 tests passed without test edits**.

No new assertion reads private state or checks rendered prose formatting. No function-level `wait_for` or timeout call appears in the reviewed test files. Existing private-state assertions remain—for example, `test_rehydrate_restores_active_signals` at lifecycle lines 357–360 and `test_same_direction_repeat_is_suppressed_before_publish` at attempts line 225. Those assertions would move if the internal active-signal representation changed; this range did not introduce them.

**Other correctness checks**

The ATR boundary classification, staleness precedence, legacy `atr_points()` compatibility, six repository sites, independent paired readings, nullable models, and WebSocket exclusion matched the locked design. Original-code probes preserved a healthy richer ATR value.

Migration execution was inspected without a database connection. Revision `0045` chains from `0044`; upgrade emits nullable `TEXT` additions for both attempts tables, and downgrade drops the same columns. Both models report `nullable=True`, with no default. Alembic reported:

```text
0045 (head)
```

Normal newly-completed ladders persist `CLOSED`, publish only their target events, and are excluded from restart loading. Telegram renders the literal status; the weekly scorer compares against literal `INVALIDATED`; the frontend derives `HIT` for completed ladders unless invalidation overrides it.

**Trace to request**

Missing: the complete restart guarantee and positive richer-ATR integration protection described in findings 1 and 2. Otherwise, the behavioral changes match the locked decisions; no unasked runtime change was found. `scripts/signal_review_dossiers.py:33`, omitted from the brief’s build-file list but changed in G3, is explicitly required by C26 and was reviewed.

**Unapplied items**

- **Existing guard:** Correct to retain its behavior and avoid unrelated production edits. Its survival reflects missing malformed-input coverage, not universal unreachability.
- **Stale prose:** Does not block this correctness review. The explicitly retained `_atr_points` docstring and superseded comments have no runtime effect; prose expansion was excluded.
- **S10 deploy:** Correctly left separate. No deploy or production probe was attempted. Docker/PostgreSQL migration application remains unverified.
- The journal timestamp issue was excluded as instructed.

**Verification and workspace limits**

With `PYTHONPATH=src`, the import resolved to this repository. The focused command used:

```powershell
$env:PYTHONPATH="src"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"

python -m pytest tests/ai/test_orchestrator_lifecycle.py tests/ai/test_orchestrator_attempts.py tests/ai/test_mechanical_geometry.py tests/signals/test_minute_bar_atr_sources.py tests/signals/test_geometry_atr.py tests/test_signal_attempts_repo.py -q -p no:cacheprovider -p pytest_asyncio.plugin -p pytest_timeout --capture=sys
```

Result:

```text
113 passed in 11.87s
```

Uncached Ruff:

```text
All checks passed!
```

The full-suite attempt had a 600-second subprocess timeout but failed **before collection**, when the automatically loaded Dash/dill plugin requested a writable temporary directory:

```text
FileNotFoundError: [Errno 2] No usable temporary directory found
PYTEST_EXIT 1
```

Therefore, this leg does **not** independently certify the full-suite pass count. Output was captured in memory because the dispatcher prohibits file writes.

After mutation checks, hashes were unchanged, all 13 reviewed code/test files matched `7f3908ca`, and scoped status was empty. A subsequent final status check observed a concurrent change:

```text
 M src/booksmart/ai/orchestrator.py
```

Its diff removed `not` from the closure predicate. This leg made no filesystem edits and left that shared-tree change untouched. Findings and test evidence above remain anchored to `7f3908ca`.

**Verdict: FIX-FIRST.** Release blockers: **finding 1**, the completed-ladder restart defect, and **finding 2**, the missing positive-value guard at the new ATR seam.