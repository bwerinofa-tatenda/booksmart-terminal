# Verdict: PENDING — blockers 1, majors 1, minors 0 (provisional)

Review target: `7738a156` (`fix(cob): publish the regime magnitude every evaluation`)
Red predecessor: `f2b36542`

## Findings

### BLOCKER 1 — The cache-pressure premise is false; C2 can turn a liquidity-specialist cache hit into a paid call

Files: `src/booksmart/ai/specialists/runtime.py:391-417,620-658,686-706`;
`src/booksmart/ai/specialists/registry.py:265-278`;
`src/booksmart/indicators/liquidity/dynamics.py:599-623,790-795`.

Concrete scenario: cycle A has `UPTREND`, confidence `0.7`, book totals
`100/100`, near totals `50/50`, and otherwise unchanged owned/cross inputs.
Cycle B has the same current totals and the same other specialist inputs, while
the regime window's centres of mass move enough to make confidence `0.8` without
changing the label. Equal totals are possible because confidence depends on
price-weighted centres across the two window halves, not only summed current
volume. Before C2 the latched `0.7` leaves the full cache key unchanged, so a
fresh cached finding is reused. After C2 `heatmap_dynamics.regime_confidence`
becomes `0.8`; because `heatmap_dynamics` is in liquidity's
`OWN_PAYLOAD_KEYS`, `_state_digest()` changes and `generate_panel()` schedules a
new model invocation.

Rewriting `_last_imbalance` every frame does not make its values unique. The
digest uses `repr(value)`, not object identity, and deliberately excludes
`ctx["timestamp"]`. The comments at `runtime.py:391-395` state the intended
control directly: stable state reuses across cycles. `_render_evolution_block`
also includes the full `heatmap_dynamics` field, so the changed magnitude is
both prompt-visible and cache-key-visible.

**CONFIRMED by running a Python probe against `PYTHONPATH=src`**, not only
reasoned. It held every owned value fixed across two cycle timestamps, then
changed confidence alone:

```text
timestamp_only_digest_equal=True
confidence_change_digest_equal=False
render_contains_confidence=True
```

This does not show that invalidation is undesirable—the point of C2 is to give
the model the current magnitude, and reusing a finding computed from the old
magnitude would undercut that. It does refute the plan's claim that C2 adds no
cache-invalidation pressure. Per the council brief, the unaccounted live
model-call behaviour is a blocker. The fix is to make the new invalidation an
explicit accepted/budgeted part of C2 and pin it with a cache-key test (or revise
the design with another mechanism that preserves prompt correctness); summed
volume churn cannot be its justification.

### MAJOR 1 — The new test accepts confidence computed from the wrong side

Files: `src/booksmart/indicators/liquidity/dynamics.py:675-677`;
`tests/test_liquidity_indicator.py:1330-1351`.

Concrete scenario: an evaluation has `bid_shift=3.1` and `ask_shift=6.9`.
Both exceed the trend threshold, so the label is `UPTREND`. The implemented
statistic is the two-side average: `avg_shift=5.0`, hence confidence is
`min(1, 5/5)=1.0`. A mutant using `bid_shift` alone publishes `3.1/5=0.62`
with the same label. That wrong magnitude reaches the WebSocket, prompt, and
specialist digest.

**CONFIRMED by mutation run.** I changed only the UPTREND confidence expression
from `avg_shift` to `bid_shift` and ran the whole requested file:

```text
........................................................................ [ 88%]
.........                                                                [100%]
81 passed, 1 warning in 4.39s
```

The mutant survives because both evaluations in
`test_confidence_rewritten_when_label_holds` use equal bid and ask shifts
(`3.5/3.5`, then `5.0/5.0`), for which `bid_shift == avg_shift`. Add an
asymmetric same-label evaluation and assert the recomputed magnitude from the
documented statistic. This is separate from the already-killed write-placement
and zero-clamp mutations: those prove that *a* value is rewritten, not that the
right value is rewritten.

An additional off-by-one mutant also survived the whole file:
`half = (n + 1) // 2` in place of `half = n // 2` returned `81 passed` in
6.31s. The helper at `tests/test_liquidity_indicator.py:568-598` defaults to 20
frames and appends `2 * (n_frames // 2)`, so it cannot exercise an odd-sized
window. This reinforces the same missing-statistic/boundary coverage rather
than changing the severity count.

## Attack-surface record

### 1. Control flow — VERIFIED, no finding

**CONFIRMED by code inspection commands.** `git show 7738a156 -- ...` and
`Select-String` over `dynamics.py` show that `_detect_regime()` returns at
`dynamics.py:631-632` before either `new_regime` or `confidence` exists when the
frame count is below `lookback // 4`. The only paths that clear the deque also
reset the label to `UNKNOWN` and magnitude to `0.0` (`:761-765`), while the only
other deque mutation is append (`:159`). Thus warm-up exposes the explicit
`UNKNOWN`/`0.0` pair; it does not publish a partially computed pair.

Once the early return is passed, all classifier arms assign both `new_regime`
and a magnitude, the magnitude is clamped and rounded, and the hoisted write at
`:699` is followed immediately by the transition comparison at `:701`. If the
branch is skipped, Python's equality condition establishes
`new_regime == self._current_regime`; if it is taken, `:703` installs that same
`new_regime` before any event is published. Initial `UNKNOWN` cannot survive a
completed evaluation because no classifier arm produces `UNKNOWN`. The plan's
pairing invariant is therefore correct.

### 2. Consumers — VERIFIED, no finding

**CONFIRMED by command.** The exact repository search was:

```text
git -c safe.directory="C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal" grep -n -E "regime_confidence|_regime_confidence|regime_conf" -- src
```

It returned only the field lifecycle in `dynamics.py`, the pass-through in
`heatmap.py:707`, the current-state WebSocket serialization at
`serializers.py:834-836`, and the prompt read/render at
`prompt_builder.py:1454-1458`. None labels the value as the magnitude at the
last transition, compares it with a transition timestamp, or branches on its
change. Each presentation pairs it with the current regime label, so replacing
transition-latched magnitude with current magnitude restores rather than breaks
the apparent contract. No consumer depends on transition-scoped semantics.

The similarly named hit at `prompt_builder.py:1950` found by a broader regime
search is `level_reaction.last_confirmation.confidence`, a separate payload and
not a consumer of this field.

### 3. Prompt and cache — REFUTED, BLOCKER 1

**CONFIRMED by code and the probe quoted in BLOCKER 1.** Context assembly puts
`LiquidityMarker.get_summary()` into `ctx["heatmap_dynamics"]`
(`context_engine.py:151-155`; `heatmap.py:520-521,696-704`). That summary splats
`_last_imbalance`, whose raw totals are recomputed on every frame, but equal
numeric values render identically. Liquidity owns `heatmap_dynamics`
(`registry.py:268-278`), `_state_digest()` renders owned values without the
cycle timestamp (`runtime.py:636-658`), and the cache compares the resulting
full key at `:404-417`. Therefore the digest is not already unique per cycle,
while an every-evaluation confidence change is a real new invalidator.

### 4. Orphans and dead code — VERIFIED, no finding

**CONFIRMED by search and targeted tests.** `prev` remains branch-local and is
consumed twice: by the transition log and as
`LiquidityRegimeEvent.previous_regime` (`dynamics.py:702-725`). The transition
log still reports the local magnitude computed for that transition. The hoist
neither bypasses nor duplicates it. `_regime_eval_count` is initialized at
`:132`, incremented after every completed classification at `:694`, consumed by
the every-12 predicate at `:736`, and reset at `:765`; the periodic log uses the
same evaluation's local `new_regime`, `confidence`, and shifts. None became
dead or changed scope because of the move.

Command and output:

```text
PYTHONPATH=src python -m pytest tests/test_liquidity_indicator.py -q -k "regime_transition_log_includes_shift_values or regime_periodic_log_includes_shift_values"
....                                                                     [100%]
4 passed, 77 deselected, 1 warning in 1.24s
```

The warning was only pytest's inability to create `.pytest_cache` in this
workspace; the selected tests ran.

### 5. Test strength — REFUTED, MAJOR 1

Both surviving mutants and their full-file outputs are recorded in MAJOR 1.
Each mutation was applied only to `dynamics.py` and reverted with `apply_patch`;
no `git checkout` was used. A target-scoped post-revert diff over
`dynamics.py` and `test_liquidity_indicator.py` had no content. The broader
required `git diff -- src tests` is tracked in the verification section because
an unrelated concurrent edit appeared in `nats_options_feed.py` after the clean
pre-mutation baseline.

### 6. Persistence — VERIFIED, no finding and no new data boundary

**CONFIRMED by commit diff, persistence trace, and targeted test.** C2 moves
only the assignment to the instance field. The transition event still receives
the same local `confidence` at `dynamics.py:721-733`, and same-label
evaluations still publish no `LiquidityRegimeEvent`. The row mapper copies
`event.confidence` unchanged (`core/models.py:926-938`), while the handler sends
that row to `liquidity_regimes` (`main.py:1530-1536`). Therefore C2 changes the
polled summary/prompt/WebSocket magnitude but does **not** change values or row
frequency in `public.liquidity_regimes.confidence`. There is no deploy boundary
to record for that stored column from this commit.

Command and output:

```text
PYTHONPATH=src python -m pytest tests/test_indicator_persistence.py::test_indicator_event_persistence_uses_single_batch_writer_path -q
.                                                                        [100%]
1 passed, 1 warning in 2.10s
```

The warning was only the denied `.pytest_cache` write; the test ran and pinned
event confidence into the persistence row.

## Verification transcript

Pending.
