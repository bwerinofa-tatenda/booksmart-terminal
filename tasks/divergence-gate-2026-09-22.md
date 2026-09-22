# Un-blind the delta divergence gate

Work-order items 2 and 4, planned as one piece of work by operator ruling 2026-09-22. Item 2 is
"test a continuation call against price before it is sent". Item 4's delta and SVI halves are the
same defect seen from the other side, so they are here; item 4's `volume_profile` half stays with
the peer session's sprint.

Sources: `docs/signal-review/2026-09-20/past-week-diagnosis.md:109-126` for the work order,
`tasks/signal-diagnosis-2026-09-20.md` for the diagnosis, `tasks/operator-rulings.md` under
2026-09-22 for the five decisions, and `tasks/signal-diagnosis-2026-09-20/divergence-replay.md`
for the measurement that gates all of it.

## CONTRACT

**Deliverables**

1. `classify_cumulative_delta` stops reading its verdicts out of a rendered prompt line. It calls
   `axis_r_verdict` directly, the way `_has_below_floor_timeframe` next to it already does.
2. A timeframe below its delta floor may contribute a divergence and nothing else. It may not
   produce `TRENDING`, `REWARDED` or `UNREWARDED`, and it may not carry a bias.
3. The divergence read covers 5m, 10m, 15m, 30m, and 1h. 4h and 8h are excluded.
4. The below-floor divergence is published as its own input, not as the leg's `state`. The `state`
   enum, `_COUNTER_STATES` and the B1 collapse keep exactly the behaviour they have today.
5. A continuation that trips the new divergence still emits. It drops one conviction step and
   widens its plan. It is never blocked and its side is never flipped.
6. The SVI residual is measured before it is changed: why `ESZ6:CME` still reports `stale_clock` on
   38% of panels after the repoint, when NQ is at 13% and GC at 10%.

**Checks that decide done**

- `PYTHONPATH=src python -m pytest tests -q` passes and `python -m ruff check --no-cache src
  scripts tests` is clean, both shown.
- Every behaviour change has its failing test committed first, on its own, then the code that turns
  it green. Each new guard is mutated, the mutant is killed, and the mutation is applied at the seam
  the caller observes rather than at the line the test names.
- A prefactor that moves code touches no test file. If it forces an edit to an assertion, that is a
  change detector and it is reported.
- Re-running `tasks/signal-diagnosis-2026-09-20/divergence_replay.sql` after the change, over the
  same window, the continuation panels that report a divergence move from 2 of 31 toward the 16 the
  replay predicts.
- **The continuation count does not fall.** This is the standing instruction and it is the single
  number that decides whether the item shipped or misfired. Measured as `CONTINUATION_UP` plus
  `CONTINUATION_DOWN` panels per day, over a full week after the change, against the 31 of the week
  to 09-22.

**Anti-goals**

- Do not change `REWARD_DELTA_FLOOR`, `REWARD_RETURNS_FLOOR_POINTS` or
  `PromptBuilder._format_reward_check`. The floor is correct for the prompt, which has a budget.
  The defect is that a budget filter became a truth filter, not that the budget is wrong.
- Do not block a continuation on a divergence, and do not flip its side. Flipping is ruled against
  in `docs/mech-dimension-feasibility.md` section 3.
- Do not widen `_COUNTER_STATES` or change what `DIVERGENT` means as a state.
- Do not touch `volume_profile`. It belongs to the peer session's sprint.
- Do not add a timeframe weight. None exists, and inventing one is the deviation
  `_majority_delta_bias` already documents at `ai/mech_dimensions.py:278-290`.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| The mech delta classifier reads its verdicts by parsing `PromptBuilder._format_reward_check`'s rendered output | mechanism | `ai/mech_dimensions.py:246-256` | 2026-09-22 |
| That renderer drops every timeframe whose `abs(delta)` is below its floor | mechanism | `ai/prompt_builder.py:2016-2045`, the `v.below_floor` continue | 2026-09-22 |
| `below_floor` is explicitly not a reason to withhold a verdict | mechanism | `indicators/delta/reward.py:78-83` docstring | 2026-09-22 |
| Over the 31 continuation panels, 47 of 217 timeframe verdicts clear the delta floor and 170 do not | measured | `tasks/signal-diagnosis-2026-09-20/divergence_replay.sql` | 2026-09-22 |
| All 217 timeframe rows were evaluable; none was lost to missing delta, anchor, coverage, staleness, or span | measured | same script, third result set, all zero | 2026-09-22 |
| With the floor off and the set at 5m to 1h, 16 of 31 continuation panels report a divergence, against 2 today | measured | same script, first result set | 2026-09-22 |
| 1h flags two panels that no shorter timeframe flags | measured | same script: 14 at 5m to 30m, 16 at 5m to 1h | 2026-09-22 |
| The replay disagrees with the control on 2 of 31 panels, so its counts carry about 6.5% error | measured | same script, fourth result set | 2026-09-22 |
| `window_fill_pct` is persisted nowhere, so the replay assumes it passes and its counts are upper bounds | observed | column absent from `public.delta_metrics`; `axis_r_verdict` gates on it at `reward.py:104-106` | 2026-09-22 |
| Zero of the window's 18 DIVERGENT panels reached `flow_agreement = COHERENT` | measured | `staging_mech_directives`, delta state crossed with `flow_agreement`, 426 panels | 2026-09-22 |
| `CONTINUATION_UP` requires `flow_agreement == "COHERENT"`, so a DIVERGENT leg removes the panel from that branch before R3 is read | mechanism | `ai/mech_directive.py:885-893`; `fusion.py:76-78` and `:107-111` | 2026-09-22 |
| Therefore relaxing R3 alone would still lose 14 to 21 of the 31 continuations | mechanism | the two rows above taken together; not separately measured | 2026-09-22 |
| A conviction downgrade already exists as a rule modifier and R3 can copy its shape | mechanism | the R5 and R7 maps at `ai/mech_directive.py:741-754` | 2026-09-22 |
| SVI is degraded on 212 of 426 panels: `stale_clock` 198, `warmup` 14 | measured | `staging_mech_directives`, `findings.svi.failure_class` | 2026-09-22 |
| The repoint cut `stale_clock` from 76% and 79% on the U6 contracts to 38% on ES, 13% on NQ, 10% on GC | measured | same query split by instrument and by 2026-09-21 | 2026-09-22 |
| ABSORBING fired on 1 of 426 panels | measured | same query | 2026-09-22 |

Two claims deliberately absent, because neither is measurable before the change ships. Whether the
divergence read improves the win rate, and whether the emission count holds. Both are in the
checks above as forward tests, and the second one is the go or no-go.

## STATUS

**STATUS:** PLANNED. Nothing is implemented and no agent is running. The contract is not frozen and
does not freeze until the operator gives the go, because the scope is still theirs to change.
**LAST UPDATED:** 2026-09-22, after the replay.
**DONE:**
- Ruling recorded, `tasks/operator-rulings.md`, commit `c2ea7f57`.
- Replay written and run: `tasks/signal-diagnosis-2026-09-20/divergence_replay.sql`, report at
  `tasks/signal-diagnosis-2026-09-20/divergence-replay.md`.
- Open question 3 from the ruling is settled by that replay: **1h is in.** It contributes two
  panels no shorter window flags, and unlike 4h and 8h it is not covered by the prohibition at
  `skills/specialists/cumulative_delta.md:85`, which is about delta surviving a session boundary.
  This was a coding decision and it was mine to take. It is the item most worth revisiting once a
  week of forward data exists.
- The fusion collapse was found while checking the premise, and it changes the shape of the fix.
  Deliverable 4 exists because of it.
**NEXT:** await the operator's go. On the go: freeze the contract with today's date, then step 1
below. Nothing is dispatched and no worktree is cut.
**DECIDED:**
- The five decisions of 2026-09-22, recorded in full in `tasks/operator-rulings.md`. In short: a
  below-floor timeframe may say DIVERGENT and nothing else; a fired divergence keeps the emission
  at lower conviction rather than blocking it; the read covers the short end; the SVI leg joins
  this item; items 2 and 4 are one piece of work.
- 1h is in, see DONE.
- The new divergence gets its own input rather than a new state, so B1's calibration is untouched.
  `SynthInputs.svi_pressure_price_divergence` is the existing precedent for exactly this shape.
**OPEN:**
- Whether 80% is reachable at the current ladder at all. Unchanged, and it belongs to the work
  order rather than to this plan.
- The SVI residual's cause. Step 6 measures it; nothing is assumed about it here.

## Steps

Each step names its verification. No command handed to an implementer runs longer than 30 seconds,
because Cline kills one that does. The whole-suite run and the lint belong to the dispatching
session.

1. **Prefactor.** Move the divergence predicate into `indicators/delta/reward.py` as
   `divergent_timeframes(timeframes, windows)`, returning the sorted names whose `axis_r_verdict`
   is DIVERGENT over `windows`. `reward.py` is where a doctrine classifier over the delta payload
   belongs, by its own module docstring, and it is already outside the AI layer so `mech_inputs`
   can import it without reaching into the dimension classifier. Behaviour preserving: the function
   is new and nothing calls it yet. Touch no test file.
   Verify: `PYTHONPATH=src python -m pytest tests/test_reward.py -q`, and `git diff --stat` shows
   no file under `tests/` changed.
2. **Red.** A test that a below-floor timeframe with opposing delta and returns is reported by
   `divergent_timeframes`, and that a below-floor timeframe is never reported as REWARDED or
   TRENDING by `classify_cumulative_delta`. Commit the failing test alone, with its output showing
   why it fails.
3. **Green.** `classify_cumulative_delta` calls `axis_r_verdict` directly instead of
   `_reward_verdicts`. Above-floor verdicts drive `state` and `bias` exactly as they do now.
   Below-floor verdicts are read for divergence only. `_reward_verdicts` and `_REWARD_VERDICT_RE`
   are deleted in this commit, since nothing else uses them: replace, do not accumulate.
   Verify: `PYTHONPATH=src python -m pytest tests/test_mech_dimensions.py -q`.
4. **Red, then green, for the new input.** `SynthInputs` gains `delta_price_divergence: bool`,
   built in `ai/mech_inputs.py` from `ctx['delta']['timeframes']` over the five short windows, in
   the same place `svi_pressure_price_divergence` is built at `:529`. The leg's `state` does not
   change, so `_COUNTER_STATES` sees exactly what it sees today.
   Verify: `PYTHONPATH=src python -m pytest tests/test_mech_inputs.py -q`.
5. **Red, then green, for the conviction modifier.** `mech_directive` reads the new input. It does
   **not** join `r3_raw`, because `r3_raw` blocks the continuation and the ruling forbids that.
   It is a conviction modifier shaped on R5 at `:741-747`: STRONG to MODERATE, MODERATE to WEAK,
   WEAK and WAIT unchanged, and the plan widens by the same rule R5 widens it. The directive's text
   says which timeframes disagreed.
   Verify: `PYTHONPATH=src python -m pytest tests/test_mech_directive.py -q`, including an arm that
   a continuation with the new divergence set still returns `CONTINUATION_UP`.
6. **The SVI residual, measurement first.** Why `ESZ6:CME` still reports `stale_clock` on 15 of 39
   panels after the repoint. `diagnose` binds: phase 0 is a grep for `stale_clock` across `tasks/`
   and `docs/`, phase 1 is one command with its output pasted, and the control is why NQ at 13% and
   GC at 10% do not have the same cause. No change is made until that returns. If the residual is
   a property of ES's volume rather than a defect, that is the finding and it is recorded rather
   than fixed.
7. **Close.** Full suite, lint, both shown. Re-run the replay SQL and record the new counts beside
   the old ones in `tasks/signal-diagnosis-2026-09-20/divergence-replay.md`. Open a
   `docs/work-inventory.md` row for the forward test of the emission count, with its trigger set at
   one week after the deploy.
