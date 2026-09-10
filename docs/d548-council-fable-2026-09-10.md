# D548 council, leg 2 (Fable), 2026-09-10

```
STATUS: COMPLETE
TOOLS: Bash alive both halves (probe-fable-d548-7c3e91 written and read back by content; git rev-parse HEAD and wc -l returned). PowerShell used for container-side paths. No dead-tool period observed.
RANGE: 14 named shas 4db1a4e6, a7225054, 75633a46, f0f24a5a, c6b9eef3, 046272ed, 94eec315, 85a4719f, 4863d763, caf7cc52, ca2d043d, 4437fc3f, eccf763f, 10e613a3, each read with git show. HEAD at dispatch ff018f18; the D548-touched files are byte-identical between 10e613a3 and HEAD (git diff --stat empty), so working-tree runs measure the package.
PLAN: git show 046272ed:tasks/d548-floor-rejection-2026-09-10.md. Working copy of the plan, docs/d548-council-opus-2026-09-10.md and the D548 row in docs/work-inventory.md were NOT opened.
DONE: plan read; 14 commits read; SQL run against production as documented; 12 mutants applied, run and restored (restore verified per file); formatter hostile-input probe; P2 delta measured; DB probes for decision_json coverage, instrument forms, duplicate keys, payload persistence.
NEXT: nothing. Report is final.
```

Citations are `file:line` against **10e613a3** unless another sha is named. Resolve with `git show 10e613a3:<path>`.

## Verdict

**SOUND-WITH-FIXES.** 0 blocker, 4 major, 4 minor, plus 2 process notes. The gate itself (H4 floor rejection, the achieved-multiple label, the snapshot) is correct and its guards are load-bearing: every mutant I applied at those seams died. The defects are in the forward-gate instrument, in one unpinned line of the re-tier fix, and in a premise the re-tier fix rests on.

## Baseline gates, executed

- `PYTHONPATH=src python -m pytest tests/signals/test_emission_decision.py tests/signals/test_emission_wiring.py tests/ai/test_mechanical_geometry.py tests/ai/test_orchestrator_clamp.py tests/test_telegram_formatters.py -q` returned `203 passed in 4.74s`.
- `python -m ruff check --no-cache src scripts tests` returned `Found 2 errors`, both `F401` in `src/booksmart/options/engine.py:24,26`. That file is the other session's uncommitted options work (`git status --porcelain -- src` lists `options/engine.py`, `options/expiration_ledger.py`, `options/repository.py`; none is a D548 file). Not a finding against this package.
- `scripts/sql/d548_forward_gates.sql` copied into the container and run with `-f` exactly as its header says. Runs clean and reproduces the plan's shape on a sample that has moved again: 77 post-sprint non-EP signals, 23 floored (GC 4, ES 1, NQ 18). Gate 0 reads `0 | 0 | 19037`.

## Findings

### F1 (major). Gate 3 in `d548_forward_gates.sql` cannot fire on a working system after the deploy, because the population it watches for is exactly the population H4 now removes from the table it reads. By reading, plus one executed test that shows the mechanism.

`scripts/sql/d548_forward_gates.sql:145-176` (Gate 3) reads `booksmart_data.signals`, which holds EMITTED signals only, filters `p.sym = 'GC'`, and declares its trigger as "Non-zero in `within_low_cap` or `under_min_t1_floor` on the LOW row". On GC, `emission_decision` is `enforce` (plan P1), so post-deploy any GC signal with `risk < 30 ticks` fails H4 with `H4_RISK_UNDER_MIN_T1` and is GATED: no `signals` row is written. `within_low_cap` (5 ticks or fewer) is a subset of `under_min_t1_floor` (under 30 ticks). So on GC after the deploy both trigger columns are zero for as long as the gate works, and non-zero only if the gate is broken. The healthy system and the "conflict has started biting" system return the same zero.

Executed evidence for the mechanism: `tests/signals/test_emission_wiring.py::test_enforce_gates_a_floored_ladder_through_the_real_adapter` (c6b9eef3) asserts a floored GC ladder in enforce yields `signal is None`, `published == []`, and one GATED attempt. That is the row Gate 3 would need and the table it does not read.

Cost if it ships: the operator runs Gate 3 before closing D552, reads zero, and concludes the LOW-cap conflict is not biting, which is the false-clean direction. The plan's own NEXT item 4 sends D552 to this query.

Fix in one line: union the GATED attempts in, reading `decision_json::json->'inputs'->>'entry'` / `'stop'` and the row's `confidence` (which on a gated row is the tier the rejected geometry was planned against; see R2 below), or point Gate 3 at `signal_attempts` outright for GC. D548's own snapshot change (`emission.py:63-66`) exists so this population is readable; Gate 3 does not read it.

Today's Gate 3 output, for the record: LOW row `n=5, within_low_cap=0, under_min_t1_floor=0, ticks 38.0..115.0`; MEDIUM row `n=15, within_low_cap=1, under_min_t1_floor=4, ticks 3.0..127.0`. A MEDIUM at 3.0 ticks is inside the LOW cap, which the LOW-row trigger does not see either; that is a second reason to widen the population rather than a separate finding.

### F2 (major). The payload stamp after the re-decision, `orchestrator.py:1660`, is pinned by nothing. Executed: mutant survived 100/100.

ca2d043d's message names F2 as fixed: "The re-planned decision is stamped back onto the payload, so `signal["emission_decision"]` and the attempt's `decision_json` describe the geometry that shipped rather than the one that was superseded." The attempt half is pinned (`test_enforce_re_decides_the_geometry_the_re_tier_re_planned` reads `rows[0].decision_json`, which is built from the local variable at `:1683`). The payload half is not.

Mutant M-C: delete `signal["emission_decision"] = emission_decision.to_json()` at `orchestrator.py:1660`. Run over `tests/signals/test_emission_wiring.py tests/signals/test_emission_decision.py tests/ai/test_mechanical_geometry.py`: **100 passed**, survived. Restored, `git diff --quiet` clean.

Cost: the stamp is what persists. Measured on production: `select count(*) filter (where payload ? 'emission_decision') ... from booksmart_data.signals where generated_at >= '2026-09-01'` returned **77 of 120** rows carrying it, 24 with `inputs`. With the stamp regressed, every re-planned signal that still emits stores a `payload.emission_decision` whose `inputs.stop`, `inputs.targets` and H4 verdict belong to a ladder that was never published. That is precisely the record D545 says must be reviewable.

Fix: in `test_enforce_re_tier_re_plans_the_stop_and_gates_when_it_cannot` (or a new arm on the same fixture), assert `retiered["emission_decision"]["inputs"]["stop"] == retiered["stop_loss"]`. The existing arm already has a re-planned, emitted signal in hand; the seam is one key away.

### F3 (major, contingent). ca2d043d's premise that "the second net [is] equal to the first" is false whenever a Tier-A/B block clamped T1, and the package leaves `signal["confidence"]` unreconciled with the recorded second decision. Measured at the pure seam; not reproduced end to end.

Ordering at 10e613a3: `_clamp_targets_to_blocks` runs at `orchestrator.py:1440`, before the first decision at `:1528`. The first decision therefore reads CLAMPED target prices (`:1996`). P2 at `emission.py:456-466` is `|entry - T1| / |entry - stop|` against `rr_ok_threshold = 1.0` (`:111`). A clamp only ever moves T1 toward entry, so a clean 1R ladder whose T1 sat at a wall reads `r < 1.0` on the first decision and takes `rr_soft = -0.5` or `rr_bad = -1.5`. The re-planned ladder (`:1618`, `_apply_mechanical_geometry`) is never re-clamped, so the second decision at `:1647` reads `r >= 1.0` and P2 = 0.

Measured with `decide_emission` on identical inputs except T1: unclamped `[3376.0, ...]` gave `net=7.00 tier=HIGH P2=0.0`; T1 clamped to 0.8R `[3375.3, ...]` gave `net=6.50 tier=HIGH P2=-0.5`. The delta is 0.5 (1.5 under `rr_bad`) against tier thresholds of 4.0 and 6.5 (`emission.py:116-117`), so it crosses a boundary for any net within 0.5 of one.

What then happens in the code: `signal["confidence"]` is set from the FIRST decision at `:1613` and never updated; `emission_decision = redecided` at `:1659` replaces the recorded decision, whose `final_tier` may now differ. The card, the row's `confidence` column and the geometry all carry tier X; `payload.emission_decision.final_tier` and `decision_json.final_tier` carry tier Y. ca2d043d says the tier is "decided once by design", which is a defensible rule, but the reason given for it ("the second net being equal to the first") does not hold, and no test has a heatmap row on the re-tier fixture, so nothing measures the disagreement.

Preconditions, all required: enforce mode (GC today), a re-tier that moves the cap, T1 clamped by a block, net within 0.5 of a tier boundary. Narrow, hence "contingent"; major because the product is a stored record that lies about its own tier, and D545 is in this package because a record nobody can review is the failure it names.

Fix, smallest: after adopting `redecided`, also write `signal["confidence"] = redecided.final_tier` when `redecided.emit` (with a comment that the geometry was planned at the first tier, or re-guard the cap and re-plan once more; either is a design call). Alternatively keep "decided once" and correct the commit's stated reason in the record, plus one test with a clamping row on the re-tier fixture so the divergence is at least visible.

### F4 (major, conservative direction). Gate 2 reads emitted signals only, while the plan's step 6 says the GC quarter of the floored cohort is trackable post-deploy "only because step 3 records them". The instrument does not read what step 3 records. By reading.

`scripts/sql/d548_forward_gates.sql:108-133` (Gate 2) selects from `booksmart_data.signals`. Post-deploy, GC floored signals are gated and write no `signals` row (same mechanism as F1), so Gate 2's GC line goes to zero on a working system and the "about 60 floored signals spanning more than 15 days" threshold can only accrue from ES and NQ. Plan at 046272ed, step 6: "which is now possible for the GC quarter of them only because step 3 records them". The SQL does not implement that sentence.

Direction is conservative: the reopen threshold is reached later, not sooner, and it delays reopening rather than reopening on bad numbers. Reported as major rather than minor because it is the plan's own reopen criterion and the plan claims a coverage the script does not have; the adjudicator may reasonably discount to minor.

### F5 (minor). F6's "one object" rule is applied to the orchestrator adapter and not to the replay script. By reading.

ca2d043d moves the adapter's `tick_size` to `geometry_params.tick` (`orchestrator.py:2002-2006`) on the rationale that H4 multiplies `min_t1_ticks` by a tick and "they come from one object or the floor is measured in a tick the ladder never used". `scripts/replay_emission_decision.py:226` still passes `tick_size=spec.tick_size` beside `min_t1_ticks` from `geometry_params` (`:228-229`). On the shipped table the two agree on all three products (plan P8), and caf7cc52's arrange had to force a params object "the startup validator would refuse" to make them differ, so the live exposure is nil. It is an inconsistency inside the package: the same principle, two of three callers.

### F6 (minor). The formatter's type guard at `formatters.py:520` is pinned by nothing. Executed: mutant survived 85/85.

Mutant M-F: `isinstance(achieved, (int, float))` changed to `achieved is not None`. `tests/test_telegram_formatters.py`: **85 passed**, survived. Restored clean. What the guard does today, measured by calling `format_signal` with hostile values: a string `"10.2"` and a list render bare (`T1    | $4,455.10`); `True` renders `T1 (1R)`; NaN renders `T1 (nanR)`; inf `T1 (infR)`; `-6.0` `T1 (-6R)`; `1e16` `T1 (1e+16R)`. Nothing raises. With the mutant, a string would reach `f"{achieved:g}"` and raise `ValueError`, taking the whole card down. The writer only ever produces a rounded float or `None`, so this is a robustness guard with no test; one arm with `"achieved_r": "10.2"` asserting the bare rung would pin it. Taste-adjacent; the adjudicator may discount.

### F7 (minor, process). The Level-column rendering in eccf763f is product text the plan at 046272ed does not decide. By reading.

The plan's DECIDED reads "The achieved multiple is written as a new `achieved_r` key on each target dict", and "What this does NOT do" is silent on the card. eccf763f puts `T1 (10.2R)` on the trader's phone and chooses the column, the format and the always-render rule in the commit message. AGENTS.md routes "text a human reads as the product" to the operator. If a later plan revision or an operator message ruled this in, discount to nothing; I could not read those without breaking blindness. Flagged so the adjudicator can check, not as a defect in the rendering itself, which is clean.

### F8 (minor, pre-existing, not counted against the package). A re-planned ladder is never re-clamped. By reading.

`_clamp_targets_to_blocks` runs once at `orchestrator.py:1440`. Both re-plan sites, the veto downgrade at `:1486` and the enforce re-tier at `:1618`, call `_apply_mechanical_geometry`, which rebuilds `targets` with fresh prices and a consistent `achieved_r` but no front-run placement (spec 1.4). This predates D548 (the old code at f0f24a5a re-planned the same way) and D548 did not introduce it; it is the ordering that makes F3 possible, so it is recorded here rather than left implicit. The invariant the brief asked about, "the multiple matches the price beside it or is absent", holds on every path I traced: the geometry writes both together (`:3833-3844`), the clamp rewrites both together or neither (`:3989-3998`), a second clamp call is a no-op on the never-move-away rule (`:3982-3986`), SHORT uses `abs()` (`:3995`), and a target the clamp declines to move is untouched on both keys.

## Process notes

- **N1.** The brief says a survived-and-equivalent mutant carries "a four-step derivation in the plan at 046272ed". It does not. That revision says "Seven mutants applied, killed and reverted. No survivors." (`git show 046272ed:tasks/... | grep -n surviv` returns lines 59, 63, 75, 77, 175, 309, none an equivalence claim), and the 20/19 count is not there either. `git log --oneline -- tasks/d548-floor-rejection-2026-09-10.md` shows nine plan commits after 046272ed (4fbda348 .. 9d567cf0), which carry the other leg's findings and are outside my 14 shas. I did not open them. My own candidate for the equivalent survivor is R4 below, derived independently.
- **N2.** Coordinator mid-task note about the D548 row in `docs/work-inventory.md`: not opened at any point. The label fact is confirmed from my own read: `orchestrator.py:3836` at 10e613a3 is `"label": f"T{idx}"`, so a mechanical target carries a label and the arrange blocks in the new tests are production shape.

## Mutation record

Harness `<scratchpad>/d548_fable_mutate.py`: refuses a target present other than exactly once, CRLF-aware, restores from the original bytes in `finally`, then checks `git diff --quiet -- <file>`. All 12 restores reported OK; final `git status --porcelain -- src` shows only the other session's three `options/` files.

| id | mutant | tests | result | killed by |
|---|---|---|---|---|
| M-C | drop payload stamp after re-decision, `orchestrator.py:1660` | wiring + decision + geometry | **SURVIVED** 100/100 | nothing (F2) |
| M-Q | never adopt the re-decision (`if False:` at `:1658`) | wiring | killed | `test_enforce_re_decides_the_geometry_the_re_tier_re_planned` |
| M-A | `_retier_moves_the_cap` compares labels not caps (`:3745`) | wiring | killed | `test_enforce_leaves_the_plan_alone_when_the_re_tier_moves_no_cap` |
| M-U | params-None fallback returns `False` (`:3744`) | wiring + geometry | **SURVIVED** 34/34 | equivalent, see R4 |
| M-E | adapter tick from ProductSpec (revert F6, `:2002-2006`) | wiring | killed | `test_h4_measures_the_floor_in_the_tick_the_ladder_was_built_with` |
| M-K | clamp recomputes `achieved_r` for every target (`:3959-3962`) | clamp file at 10e613a3 | killed | `test_unclamped_target_keeps_its_achieved_r` |
| M-K2 | same mutant vs the clamp test file as it stood at eccf763f | old file, from git | **SURVIVED** 18/18 | confirms 10e613a3's claim in both directions |
| M-R | `achieved_r` drops `abs` in geometry (`:3841`) | geometry | killed | `test_a_short_ladder_records_a_positive_achieved_multiple` |
| M-D | floor `<` to `<=` (`emission.py:225`) | decision | killed | `test_h4_passes_when_risk_is_exactly_the_floor` |
| M-W | `"targets"` dropped from `_SNAPSHOT_FIELDS` | decision | killed | `test_the_snapshot_carries_the_geometry_a_gated_attempt_would_lose` |
| M-F | formatter guard `isinstance` to `is not None` (`formatters.py:520`) | formatters | **SURVIVED** 85/85 | nothing (F6) |
| M-S | formatter `:g` to `:.1f` (`:523`) | formatters | killed | `test_format_signal_renders_the_achieved_multiple_beside_each_rung` |

On 10e613a3 specifically: the replaced arm discriminates. With entry and stop absent, a recompute can only yield `None`, so the stored 20.0 surviving means the clamp left the target alone. M-K dies on the new arm and M-K2 shows the same mutant surviving the old arm, which is the claim the commit makes, confirmed by execution.

## Refuted suspicions

- **R1. Holiday adjustment mutates `signal["confidence"]` between the parse-time plan and `prior_tier`.** No. `orchestrator.py:1497-1505` writes `holiday_adjustment` and `holiday_reason` only. `prior_tier` at `:1612` reads the tier the geometry was planned against.
- **R2. A gated row records the wrong tier.** No, and the property is better than the commit message claims. On a first-decision gate, `signal["confidence"]` is the LLM tier and `_parse_signal_response` planned geometry against it (`:3817` reads `signal.get("confidence")`). On a re-decision gate, `signal["confidence"]` was set to `final_tier` at `:1613` before the re-plan at `:1618`, so it is again the tier the rejected geometry was planned against. `_record_attempt_safely` writes `confidence=signal.get("confidence")` (`:2070`). Both paths record the tier that produced the rejected geometry. Production probe: GATED rows since 2026-09-01 carry `confidence` on 2 of 2.
- **R3. The exact-floor boundary is a float trap.** No. Measured: `4462.1 - 4459.1` is exactly `3.0`, `30 * 0.10` is exactly `3.0`, `risk < floor` is `False`, and `r = 1.0` so P2 is 0. The plan's DECIDED entry on this is right.
- **R4. `_retier_moves_the_cap`'s params-None fallback is a hole.** It is equivalent, by this derivation: (1) the fallback needs `_geometry_params()` to return `None`; (2) that function is deterministic within a process, an injected `_construction_params` or a table lookup keyed on `get_active_product()`, which is fixed at startup; (3) the same call ran inside `_apply_mechanical_geometry` at parse time, and `None` there returns `False` at `:3795-3799`, which makes the signal `NO_SIGNAL` and returns at `:1507-1521` before 4c; (4) so a directional signal reaching `:1617` has already observed a non-None params and will observe it again. The only crack is a `get_active_product()` that raises between the two calls, which nothing in this package or its callers does. M-U survived because the branch is unreachable, not because it is untested.
- **R5. `distinct on (signal_code, instrument)` without `order by` in Gate 1 picks an arbitrary row.** It would, but the key is unique today: `group by signal_code, instrument having count(*) > 1` over post-sprint rows returns 0. Harmless until the sequence ever repeats; worth an `order by` for free, not a finding.
- **R6. The SQL's root parsing misreads an instrument.** `signals.instrument` has 114 suffixed and 6 bare rows since 2026-09-01; `signal_attempts.instrument` is all suffixed. `left(split_part(instrument, ':', 1), 2)` handles both forms, and the inner join on `params` silently drops any other root, which is correct for the three products and would be wrong only for a micro contract nobody runs.
- **R7. The formatter crashes on a hostile target dict.** It does not; see F6 for what each value renders as.
- **R8. The prefactors are change detectors.** `git show --stat` for 4db1a4e6 and a7225054 names no path under `tests/`, and the resilience claim in the plan is what the diff shows.
- **R9. Gate 0's `decided_any_product` counts something it cannot see.** EMITTED attempts carry `decision_json` on 86 of 86 rows since 2026-09-01, so a shadow product's H4 FAIL reaches that column. The 5.5x ratio is a today's-mix expectation and is labelled as one.

## What was checked and is fine, briefly

The H4 predicate is the same expression `_target_prices` takes its `max` against (`geometry.py:449` and `emission.py:225`, both `min_t1_ticks * tick` against `abs(entry - stop)` on 2dp-rounded prices), and after ca2d043d the tick comes from the same object, so the gate and the ladder cannot disagree. The reason code is distinct from `H4_GEOMETRY` and countable. The three fixture widenings in f0f24a5a are behaviour-driven edits on a green step, as the plan says. The adapter wiring test reaches the real `_decide_emission_safely` and pins the inert default. The SHORT arms exist and kill what they say. `10e613a3` is the correct repair of a control that could not fail.
