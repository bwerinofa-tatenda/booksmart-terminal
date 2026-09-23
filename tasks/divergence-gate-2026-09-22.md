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

**FROZEN:** 2026-09-22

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
| `CONTINUATION_UP` requires `flow_agreement == "COHERENT"` and reads `not r3_raw` only after it, in the same conjunction | mechanism | `ai/mech_directive.py:885-893` | 2026-09-22 |
| A `cumulative_delta` DIVERGENT finding always carries bias NEUTRAL | mechanism | `ai/mech_dimensions.py:351-358`, the third positional argument | 2026-09-22 |
| `_counter_state_blocks` returns True for a counter-state leg whose bias sign is 0, and DIVERGENT is `cumulative_delta`'s counter-state | mechanism | `ai/specialists/fusion.py:75-78`, `:107-111` | 2026-09-22 |
| Therefore a DIVERGENT delta leg removes the panel from the continuation branch before R3 is read | mechanism | the three rows above taken together; not separately measured | 2026-09-22 |
| Therefore relaxing R3 alone would still lose 14 to 21 of the 31 continuations | mechanism | the row above and the 18-panel row; not separately measured | 2026-09-22 |
| A conviction downgrade already exists as a rule modifier and R3 can copy its shape | mechanism | the R5 and R7 maps at `ai/mech_directive.py:741-754` | 2026-09-22 |
| SVI is degraded on 212 of 426 panels: `stale_clock` 198, `warmup` 14 | measured | `staging_mech_directives`, `findings.svi.failure_class` | 2026-09-22 |
| The repoint cut `stale_clock` from 76% and 79% on the U6 contracts to 38% on ES, 13% on NQ, 10% on GC | measured | same query split by instrument and by 2026-09-21 | 2026-09-22 |
| ABSORBING fired on 1 of 426 panels | measured | same query | 2026-09-22 |
| Calling `axis_r_verdict` directly keeps the product-scoped floors, because it reads `REWARD_DELTA_FLOOR` at call time and `configure_reward_floors` rebinds that dict per product | mechanism | `indicators/delta/reward.py:13-18` and `:100`; the same reasoning at `ai/mech_dimensions.py:238` | 2026-09-22 |
| The four test files the steps verify against are `tests/indicators/test_delta_reward.py`, `tests/ai/test_mech_dimensions_cumulative_delta.py`, `tests/ai/test_mech_inputs.py` and `tests/ai/test_mech_directive.py` | measured | `Get-ChildItem -Recurse tests -Filter *.py` matched against the names the steps used | 2026-09-22 |
| All four are green at HEAD and the slowest takes 16.4 s of wall clock, inside Cline's 30 s kill | measured | each run as `PYTHONPATH=src python -m pytest <file> -q`, timed: 6.4 s, 12.7 s, 15.0 s, 16.4 s | 2026-09-22 |
| R5's shape is three sites: the directive text, the conviction map, and a `p -= 0.05` it shares with R7 | mechanism | `ai/mech_directive.py:684-685`, `:741-747`, `:763-764` | 2026-09-22 |
| A new `SynthInputs` field takes four edits, not one | mechanism | the precedent's four sites: `ai/mech_directive.py:322`; `ai/mech_inputs.py:105`, `:446-448`, `:529` | 2026-09-22 |
| `mech_directive.py` carries no plan-width parameter, so a wider plan is the downstream consequence of a lower conviction tier rather than a value this change sets | observed | every `conviction` hit in the file is the map, `base_p` at `:757`, the label at `:1066` and the guard at `:1070`; no width term among them | 2026-09-22 |

Two claims deliberately absent, because neither is measurable before the change ships. Whether the
divergence read improves the win rate, and whether the emission count holds. Both are in the
checks above as forward tests, and the second one is the go or no-go.

⚠️ **The readiness pass of 2026-09-22 checked every anchor above against the code rather than
accepting it, added the last six rows, and split the old fusion row into the four rows at 74 to 77.
Three of its findings are corrections, and each one would have cost the implementer a step.** The
`fusion.py` anchor named a path that does not exist: the file is `ai/specialists/fusion.py` and the
constant opens at `:75`. All four test files the steps named were absent from the tree, so every
step's verification command would have failed at collection before running anything. And the
`SynthInputs` precedent is four sites rather than the one the step cited, so an implementer
following it literally would have hit a `TypeError` on the constructor.

Everything else held. The anchors at `mech_dimensions.py:246-256` and `:278-290`,
`prompt_builder.py:2016-2045`, `reward.py:78-83` and `:104-106`, `mech_directive.py:885-893` and
`:741-754`, and `mech_inputs.py:529` are all exact.

## STATUS

**STATUS:** READY. The contract is frozen at 2026-09-22 and the plan is implementation-ready.
Nothing is implemented, no worktree is cut and no agent is running. The operator asked for the plan
to be made ready and to pause there, so the go covers readiness only and not implementation.
**LAST UPDATED:** 2026-09-23, NEXT moved to the current implementation route; state unchanged, and
measured on 2026-09-23, `git worktree list` shows no divergence worktree while `reward.py`'s last commit is
`29e90e46`, an ancestor of `bb43882d`.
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
- Readiness pass, 2026-09-22, by the second session on this tree. Every anchor in the Premises
  table and the Steps was checked against the code rather than accepted. Three were wrong and are
  corrected: the `fusion.py` path, all four test-file paths, and the one-site reading of the
  `SynthInputs` precedent. The contract is frozen unchanged; everything learned sits below it.
**NEXT:** await the operator's go **to implement**, which has not been given. On that go, and not
before: cut a worktree, then step 1 below, dispatching under the 2026-09-23 routing ruling:
`opencode run --dir <worktree> -m opencode-go/deepseek-v4.1-flash --variant max "<one-line prompt
pointing at the brief file>"`, with the brief copied into the worktree as an untracked file. Before
reading a silent leg as slow, check `~/.local/share/opencode/log/opencode.log` for `Go usage limit
exceeded`. The review goes to `opus-code-reviewer` at a critical point, not per step. Nothing is
dispatched now, no worktree is cut, and no report path exists yet. Until 2026-09-23 this named
`z-ai/glm-5.3-flash` through Cline, a route retired that day. The one command that shows whether anything was started anyway is
`git worktree list` plus `git log --oneline -3 -- src/booksmart/indicators/delta/reward.py`; both
should show nothing newer than `bb43882d`.
**DECIDED:**
- The five decisions of 2026-09-22, recorded in full in `tasks/operator-rulings.md`. In short: a
  below-floor timeframe may say DIVERGENT and nothing else; a fired divergence keeps the emission
  at lower conviction rather than blocking it; the read covers the short end; the SVI leg joins
  this item; items 2 and 4 are one piece of work.
- 1h is in, see DONE.
- The new divergence gets its own input rather than a new state, so B1's calibration is untouched.
  `SynthInputs.svi_pressure_price_divergence` is the existing precedent for exactly this shape.
- **Deliverable 3's window restriction applies to the NEW below-floor divergence only. The existing
  above-floor DIVERGENT state keeps reading every timeframe it reads today.** Both readings fit the
  contract's words, they produce different shipped behaviour, and an implementer would otherwise
  pick one by coin flip. Narrowing the state path would silently remove DIVERGENT findings that
  4h and 8h raise today, which changes which panels B1 collapses; anti-goal 3 forbids changing what
  DIVERGENT means as a state, and deliverable 4 says the state keeps exactly today's behaviour.
  The `cumulative_delta.md:84-86` prohibition that justifies excluding 4h and 8h is about reading a
  post-boundary gap as a divergence, which is the new read's job and not the state's. Coding
  decision, taken in the readiness pass.
- **The new conviction modifier copies two of R5's three sites and not the third.** It appends its
  own `fired` line and it applies the same one-tier downgrade map, but it does **not** join the
  `p -= 0.05` at `:763-764`. Deliverable 5 names two effects, a conviction step and a wider plan;
  primary_p is a calibrated number and moving it is a third effect nobody asked for. Coding
  decision, taken in the readiness pass, and the cheapest one to reverse if the operator wants R5's
  shape copied whole.
**OPEN:**
- Whether 80% is reachable at the current ladder at all. Unchanged, and it belongs to the work
  order rather than to this plan.
- The SVI residual's cause. Step 6 measures it; nothing is assumed about it here.

## Steps

Each step names its verification. No command handed to an implementer runs longer than 30 seconds.
That bound was set for Cline's 30 s kill; the opencode leg's cap is 120 s, so the bound now leaves
margin rather than being the limit. The whole-suite run and the lint belong to the dispatching
session.

Every path below was checked against the tree on 2026-09-22 and the four test paths are measured,
not guessed. Each verification command is prefixed `PYTHONPATH=src` because the editable install
resolves `booksmart` to the sibling repo; in PowerShell that is `$env:PYTHONPATH="src"` first.
Timings at HEAD: reward 6.4 s, cumulative_delta 12.7 s, mech_inputs 15.0 s, mech_directive 16.4 s.

1. **Prefactor.** Add to `src/booksmart/indicators/delta/reward.py`, below `axis_r_verdict`:

   ```python
   def divergent_timeframes(timeframes: dict, windows: tuple[str, ...]) -> list[str]:
       """Sorted names in ``windows`` whose delta and price disagree.

       Reads the verdict rather than the floor: a below-floor row is a small
       reading, not a false one (see ``AxisR``), so it can carry a divergence.
       """
       out = []
       for name in windows:
           tf = timeframes.get(name)
           if not isinstance(tf, dict):
               continue
           v = axis_r_verdict(name, tf)
           if v is not None and v.verdict == "DIVERGENT":
               out.append(name)
       return sorted(out)
   ```

   It must call `axis_r_verdict`, never import `REWARD_DELTA_FLOOR` itself: `configure_reward_floors`
   rebinds that dict per product, and a copy taken at import time freezes gold's defaults into
   whichever product loads next. `reward.py:13-18` says so in its own words.
   `reward.py` is where a doctrine classifier over the delta payload belongs, by its own module
   docstring, and it is already outside the AI layer, so `mech_inputs` can import it without
   reaching into the dimension classifier. Behaviour preserving: the function is new and nothing
   calls it yet. Touch no test file.
   Verify: `PYTHONPATH=src python -m pytest tests/indicators/test_delta_reward.py -q`, and
   `git diff --stat` shows no file under `tests/` changed.
2. **Red.** In `tests/indicators/test_delta_reward.py`, a test that a timeframe whose `abs(delta)`
   is under `REWARD_DELTA_FLOOR[name]` and whose `returns_points` has the opposite sign is returned
   by `divergent_timeframes`. In `tests/ai/test_mech_dimensions_cumulative_delta.py`, a test that a
   payload whose only above-floor row is below-floor after the change never yields `state ==
   "TRENDING"` and never yields a non-NEUTRAL bias.
   The assertion that must fail before step 3: `assert finding.state != "TRENDING"` on a payload
   built of below-floor rows. Commit the failing tests alone, with the pytest output showing that
   each fails for its stated reason and not on an import or a fixture.
3. **Green.** In `src/booksmart/ai/mech_dimensions.py`, replace the single line

   ```python
       verdicts = _reward_verdicts(timeframes)
   ```

   with a direct read that is exactly equivalent to what the renderer produced:

   ```python
       verdicts = {
           name: v.verdict
           for name, tf in timeframes.items()
           if isinstance(tf, dict)
           and (v := axis_r_verdict(name, tf)) is not None
           and not v.below_floor
           and v.verdict != "FLAT"
       }
   ```

   Those four conditions are the renderer's own, at `ai/prompt_builder.py:2033-2038`, in that
   order. Nothing else in `classify_cumulative_delta` moves: above-floor verdicts drive `state` and
   `bias` exactly as they do now, and the below-floor divergence reaches the directive through step
   4's input rather than through this function. `_reward_verdicts` and `_REWARD_VERDICT_RE` are
   deleted in the same commit, since nothing else uses them; confirm with
   `grep -rn "_reward_verdicts\|_REWARD_VERDICT_RE" src tests` returning only the deletions.
   Verify: `PYTHONPATH=src python -m pytest tests/ai/test_mech_dimensions_cumulative_delta.py -q`.
4. **Red, then green, for the new input.** `SynthInputs` gains `delta_price_divergence: bool =
   False`. The precedent `svi_pressure_price_divergence` is **four** sites and all four are
   needed, or the constructor raises `TypeError`:
   - `src/booksmart/ai/mech_directive.py:322`, the field declaration, next to the precedent.
   - `src/booksmart/ai/mech_inputs.py:105`, the provenance map, as
     `"delta_price_divergence": "ctx['delta']['timeframes']"`.
   - `src/booksmart/ai/mech_inputs.py:446-448`, the computation, next to the `svi_div` block:
     `delta_div = bool(divergent_timeframes(_section(ctx, "delta").get("timeframes") or {},
     ("5m", "10m", "15m", "30m", "1h")))`.
   - `src/booksmart/ai/mech_inputs.py:529`, the kwarg at the construction site.

   The leg's `state` does not change, so `_COUNTER_STATES` sees exactly what it sees today.
   Red first: an arm asserting `inputs.delta_price_divergence is True` on a ctx whose only
   divergent row is below its floor.
   Verify: `PYTHONPATH=src python -m pytest tests/ai/test_mech_inputs.py -q`.
5. **Red, then green, for the conviction modifier.** `mech_directive` reads the new input. It does
   **not** join `r3_raw`, because `r3_raw` blocks the continuation and the ruling forbids that.
   It copies two of R5's three sites and not the third, per DECIDED above: a `fired.append(...)`
   line beside `:684-685` naming which timeframes disagreed, and the same one-tier downgrade map as
   `:741-747`: STRONG to MODERATE and MODERATE to WEAK; WEAK and WAIT unchanged. It does **not** join
   the `p -= 0.05` at `:763-764`. There is no plan-width value to set: a wider plan follows from
   the lower conviction tier, so do not add one.
   The assertion that must fail: a continuation panel with `delta_price_divergence=True` still
   returns `CONTINUATION_UP` **and** its conviction is one tier below the same panel with the flag
   off. Both arms in the same test, because the first alone passes vacuously if the modifier is
   never wired.
   Verify: `PYTHONPATH=src python -m pytest tests/ai/test_mech_directive.py -q`.
6. **The SVI residual, measurement first.** Why `ESZ6:CME` still reports `stale_clock` on 15 of 39
   panels after the repoint. `diagnose` binds: phase 0 is a grep for `stale_clock` across `tasks/`
   and `docs/`, phase 1 is one command with its output pasted, and the control is why NQ at 13% and
   GC at 10% do not have the same cause. No change is made until that returns. If the residual is
   a property of ES's volume rather than a defect, that is the finding and it is recorded rather
   than fixed.
7. **Close.** Mutation first, by the dispatching session, on each guard steps 2 to 5 added, applied
   at the seam the caller observes and not at the line the test names: invert the `not v.below_floor`
   filter of step 3, drop `"1h"` from step 4's window tuple, and delete the downgrade map of step 5.
   Each mutant is applied, confirmed to kill its test, and reverted. Then the full suite
   (`PYTHONPATH=src python -m pytest tests -q`) and the lint
   (`python -m ruff check --no-cache src scripts tests`), both shown. Re-run the replay SQL and
   record the new counts beside the old ones in
   `tasks/signal-diagnosis-2026-09-20/divergence-replay.md`. Allocate the next `Dnnn` from
   `docs/work-inventory.md` for the two coding decisions in DECIDED above, and open a row there for
   the forward test of the emission count, with its trigger set at one week after the deploy.
   `src/` needs a rebuild, so none of this is live until `scripts/deploy.ps1` runs; say so in the
   close rather than reporting the change as shipped.
