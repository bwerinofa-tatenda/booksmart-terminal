# Take the `volume_profile` specialist out of the backend roster

```
STATUS: phase 1 is merged into `main` as `b5e58861` and is in no image yet. Phase 2 is ON ICE by the operator's ruling of 2026-10-06 (`tasks/operator-rulings.md`), and it waits for the operator's word.
LAST UPDATED: 2026-10-06T09:09:06Z (the merge is pushed). Before that, 2026-10-05T12:58:52Z (the plan review is folded in; see "After the plan review" below the Working notes heading)
DONE: the plan (`6b482a51`); the operator's go, recorded (`09f881f2`); the plan review, `docs/vp-roster-removal-plan-review-2026-10-05.md` (`6c2d0870`); D635 (`2a9011e4`); phase 1, eight commits `e83c4682` to `3ffe87d8`, report `tasks/vp-roster-removal-legs/phase1-report.md`; the code review, `docs/vp-roster-removal-code-review-2026-10-05.md` (`a2d4b1e1`); its fixes, tests only, `61e8aebb` to `48b5ae5a`, report `tasks/vp-roster-removal-legs/fix1-report.md`; the full suite on `48b5ae5a`, `9296 passed, 1 skipped`; the merge, `b5e58861` (pushed). The progress log is `tasks/vp-go-live-2026-10-04.md`, rows 55 to 60.
NEXT: nothing until the operator says to resume. Phase 2's steps 1 to 6 run with the deploy that first carries `b5e58861`, which session dd owns, and step 3's baseline is read before that deploy. Step 7, the skill file's deletion, follows steps 5 and 6 on all three products and the operator's word. Mutants T1 and T2 (the ES and the NQ template with the flag off) were refused by the permission gate and never run; the worktree `D:\bs-worktrees\bs-vp-roster` is kept for them.
DECIDED: D-1 to D-14 in Decisions, with D-4 and D-6 in, because the go covers the list as written. Two phases: code (seven commits: test support, then red and green for the shared level, the directive, the roster), then deploy with the skill-file deletion last. No frontend change, no alembic, no source prefactor. A code review is needed before the merge (D-13). After the review (mine): the parser-to-fusion test keeps its liquidity leg, which moves every predicted count up by one; the full-suite number left the contract's C5 and is a carried number in gate 1 (P33).
OPEN: (1) The operator's word for phase 2. (2) Between that deploy and the Intel redesign, the live page shows the VOLUME-PROFILE card as `no reading` in place of NOT BUILT (D-10); the operator has been told and has not asked for the two to ship together. (3) Not run by this plan: no mutant was applied (the planner edits no source), so the mutation killers are predictions from measured vectors, and the counts after C3, C5 and C7 are arithmetic (P31).
```

## CONTRACT

**FROZEN:** 2026-10-05

Request record: `tasks/operator-rulings.md:10215-10253` (S1 is B: no volume profile card and no directional state on the panel; the operator went with a recommendation the dispatching session made), `:10917-10953` (this plan is ordered; the removal needs its own go because it deletes implemented logic), and the entry headed "2026-10-05, the roster removal gets its go" (the operator's "1. go" on the deletion list; it names no deploy).

**Deliverables**

1. The backend has no `volume_profile` specialist. `SPECIALISTS` and `CLASSIFIERS` hold six keys (`svi`, `cumulative_delta`, `liquidity`, `large_trades`, `options`, `candles`), and no contract enum, registry map, classifier, evidence table, directive rule or fusion function reads a `volume_profile` finding.
2. The mechanical directive, the fusion counts and the emitted signals are the same as before for every input the live system can produce. R6 and R8 keep reading the raw profile numbers (`vah`, `val`, `poc`) and keep their WAIT.
3. No finding state can lift R8's WAIT any more. (Today a non-degraded `volume_profile` CONTINUATION would; the classifier never produces one.)
4. `skills/specialists/volume_profile.md` is deleted, after the new image runs in all three products.
5. D635 in `docs/work-inventory.md` records the removal and the four monitoring-side changes listed under Decisions D-9.
6. The code only that specialist used is gone: `fuse_shared_level`, `_SHARED_LEVEL_GRID` and `fuse_panel`'s `level_grid` parameter (D-2); the five-line evidence cap (D-4); `PriceChainAdapter`, `HedgingRegimeAdapter` and the `volume_profile` consumer branch (D-5); the `vp_grid` prose token (D-6). `FusionPanel.shared_level_weight` stays and reads 1.0.

**Checks that decide done** (each is pass or fail)

- C1. `git grep -n "volume_profile" -- src/booksmart/ai/specialists/registry.py src/booksmart/ai/specialists/contract.py src/booksmart/ai/specialists/runtime.py src/booksmart/ai/mech_dimensions.py src/booksmart/ai/mech_directive.py` prints nothing. (The `VP` cross-input source that `cumulative_delta` and `options` keep is spelled `"VP"`, not `volume_profile`, in `registry.py`.)
- C2. `git grep -n -E "fuse_shared_level|_SHARED_LEVEL_GRID|classify_volume_profile|_DEVELOPING_VA_FIELDS|PriceChainAdapter|HedgingRegimeAdapter|developing_va_(disabled|unimplemented)|vp_grid" -- src tests ':!src/booksmart/indicators'` prints nothing.
- C3. `git diff --stat <branch point> -- tests/fixtures src/booksmart/indicators config skills frontend alembic src/booksmart/core src/booksmart/websocket src/booksmart/signals src/booksmart/telegram` prints nothing at the end of phase 1, where the branch point is the `main` commit the worktree was made from.
- C4. `PYTHONPATH=src python -m pytest tests/ai/test_mech_directive.py -q -k "golden"` passes 23 cases against an unchanged `tests/fixtures/mech_directive_golden_df7beb31.json`.
- C5. `PYTHONPATH=src python -m pytest tests -q` passes with no failure (caller's gate).
- C6. `python -m ruff check --no-cache src scripts tests` prints `All checks passed!` (caller's gate).
- C7. Each mutation in the Steps section was applied, killed by the named test, and reverted, and the implementer's report lists all of them.
- C8. After the deploy, in each of the three product containers, `SPECIALISTS` has six keys, `assert_matrix_consistency()` returns, and the cycles written after the deploy stamp carry six finding rows, none of them `volume_profile`.
- C9. After the deploy, `skills/specialists/` holds six files and each product container still imports `booksmart.ai.specialists`.
- C10. `git grep -n "test_dimension_lines_stay_capped_at_five" -- tests` prints nothing, and `git grep -n "len(evidence_lines) >= 5" -- src/booksmart/ai/mech_directive.py` prints nothing.
- C11. `git grep -c "^| \*\*D635\*\*" -- docs/work-inventory.md` prints `docs/work-inventory.md:1`.

**Anti-goals**

- No change to `src/booksmart/indicators/volume_profile/`, `VolumeProfileConfig`, the Structure page module, the chart overlay, key levels, BREAK_ACCEPT episodes, or their ledger filing.
- No change to what any prompt says about the profile: `_COLLINEARITY_LEGEND` (`fusion.py:51-62`), the `<volume_profile>` section `prompt_builder.py` renders, and `skills/{gc,es,nq}/*.md` keep their text. The one `prompt_builder.py` edit is the `vp_grid` token, whose only reader is the deleted skill file.
- No change to R6, to R8's raw-profile condition, or to R8's trend escape (`r8_trend_carries`).
- No frontend change. The Intel redesign owns the card and the timeline row.
- No alembic revision, no column dropped, and no stored row deleted or rewritten. Old `volume_profile` rows stay in `staging_specialist_findings`.
- No edit to `tests/fixtures/mech_directive_golden_df7beb31.json` and no re-capture of it. No edit to the `GRID` inputs in `tests/ai/test_mech_directive.py`.
- No edit under `config/` at all, and none under `skills/` before the deploy.
- No change to `scripts/specialist_scenarios.py`, `scripts/eval_specialists.py` or `tests/test_specialist_scenarios.py`.
- Nothing that makes the system more active, and no `BaseFeed`, `BaseOptionsFeed` or `.env` change.

## Premises

Every `file:line` is at `91e011f3`. All checks ran on 2026-10-05; the "when" column gives the UTC time for the ones whose truth depends on the running system. "Script" means a read-only `PYTHONPATH=src python -` run whose inputs and output are recorded in the Working notes pass named.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | The live panel on all three products is the mechanical one, built by `_build_mech_panel`. | measured | `docker inspect` of the three product containers, names filtered: `AI_SPECIALIST_ENABLED=false`, `AI_MECH_DIMENSIONS_ENABLED=true`, `AI_BRIEF_MODE=mech`, `AI_MECH_CANDIDATE_ENABLED=true` on each | 11:21Z, expires at the next recreate |
| P2 | The mechanical panel's key set is `CLASSIFIERS`. | mechanism | `mech_dimensions.py:1116-1142` fills every key of `CLASSIFIERS` with a finding or a DEFER; `orchestrator.py:2584-2612` | |
| P3 | `classify_volume_profile` never returns a non-degraded finding. | mechanism | `mech_dimensions.py:950-980`: three exits, `None`, `_defer(..., "developing_va_disabled")`, `_defer(..., "developing_va_unimplemented")` | |
| P4 | The directive reads an absent finding and a degraded finding the same way. | mechanism | `mech_directive.py:430-439`: `_fstate` and `_flevel` return `None` for both | |
| P5 | Dropping the degraded `volume_profile` finding leaves every `MechDirective` field equal on the four profile vectors tried (rules fired: R8, R8, R6, none). | measured | script, Working notes fourth pass: `classify_panel_findings -> fuse_panel -> build_synth_inputs -> synthesize_directive` with and without the key | |
| P6 | Dropping it leaves every `FusionPanel` field and the `render_panel_block` text equal on the two fusion vectors tried. | measured | same script, fourth pass | |
| P7 | Fusion never counts `volume_profile` as a vote. | mechanism | `fusion.py:36-41`: `_DIM_OF_KEY` has four keys, none of them `volume_profile`; `:376-398` iterate `_DIM_OF_KEY` and the flow vote only | |
| P8 | `fuse_shared_level` is the only code in `fusion.py` that reads the `volume_profile` finding, and its result goes only to `FusionPanel.shared_level_weight`. | mechanism | `fusion.py:372-374`, `:412`; grep of the file for `volume_profile` returns comments, the legend and `:373` | |
| P9 | `fuse_shared_level` returns 1.0 for an absent or degraded `volume_profile` finding, so the live value is already 1.0. | mechanism | `fusion.py:329-330`, with P3 | |
| P10 | `fuse_panel`'s `level_grid` parameter and `_SHARED_LEVEL_GRID` feed nothing but `fuse_shared_level`. | mechanism | `fusion.py:46`, `:315`, `:347`, `:373`; callers `orchestrator.py:2736`, `:3066`, `tests/test_wp10_fix_c_esnq.py:130-131` (grep of `src tests scripts` for `level_grid=` and `_SHARED_LEVEL_GRID`) | |
| P11 | A non-degraded `volume_profile` CONTINUATION finding lifts R8's WAIT to conviction STRONG on the `wait_r8()` inputs. | measured | script, fifth pass, vector v1 (15 fields differ) | |
| P12 | A `volume_profile` finding with a level moves the reversal invalidation (`SVI_REGIME:TRENDING_LONG` becomes `PRICE_CLOSE:ABOVE@2370.00`). | measured | script, fifth pass, vector v2 | |
| P13 | A non-degraded `volume_profile` finding changes `digest_text` and no other field on `continuation_up()`. | measured | script, fifth pass, vector v3 | |
| P14 | With the liquidity level alone, the reversal invalidation is `PRICE_CLOSE:ABOVE@2364.00` on `reversal_top()` and `PRICE_CLOSE:BELOW@2324.00` on `reversal_bottom()`. | measured | script, fifth pass | |
| P15 | No test under `tests/` pins a reversal-regime `PRICE_CLOSE:` invalidation today. | measured | Grep of `tests` for `PRICE_CLOSE:ABOVE@` and `PRICE_CLOSE:BELOW@`: the matches are the golden's BALANCE cases (`BELOW@2341.00`, three times), bias-tracker and formatter fixtures; none is `_select_invalidation` in `REVERSAL_TOP` or `REVERSAL_BOTTOM`. Healthy case for the same grep: a line in `tests/ai/test_mech_directive.py`, which has none | |
| P16 | The directive golden compares every field except `digest_text`, over 23 cases, and two of its inputs carry a non-degraded `volume_profile` REVERSAL finding. | mechanism | `tests/ai/test_mech_directive.py:1544-1549`, `:149`, `:234`; 23 counted by script in the fifth pass | |
| P17 | The five-line evidence cap can't trigger once `_EVIDENCE_ORDER` has five keys. | mechanism | `mech_directive.py:1132-1141`: the loop appends at most one line per key of `_EVIDENCE_ORDER` (`:30-37`, six keys today) and breaks at five | |
| P18 | Skill prompt files are read only on the LLM path, and a key outside `SPECIALISTS` raises before any file is opened. | mechanism | `runtime.py:426`, `:599`, `:617`; `registry.py:83`; no `glob`, `iterdir` or `listdir` under `src/booksmart/ai` (grep, fourth pass) | |
| P19 | `config/` and `skills/` are bind-mounted from this tree into each product container. | measured | `docker inspect <c> --format '{{range .Mounts}}...'` on the three containers | 11:21Z |
| P20 | No file under `config/` lists the specialists. | measured | `git grep -n -i -E` over `config` at `91e011f3` for the four alternatives `specialist`, `mech_`, `brief_mode`, `findings` returns one line, a comment at `config/templates/gc-default.yaml:80`. Healthy case: a roster-bearing config would match `specialist` | |
| P21 | No database constraint depends on the key or on the row count per cycle. | measured | catalog read of `pg_constraint` for `booksmart_data.staging_specialist_findings` and `staging_fusion_panels`: a primary key on `id` each, nothing else; `specialist_key` is `text`; `shared_level_weight` and `findings_agree` are nullable | 11:21Z |
| P22 | `assert_matrix_consistency` fails if `CROSS_INPUT_SPEC` keeps a key that left `SPECIALISTS`, or if `OWN_PAYLOAD_KEYS` and `SPECIALISTS` differ. | mechanism | `registry.py:333`, `:358-360` | |
| P23 | `PriceChainAdapter` and `HedgingRegimeAdapter` are named only by the `volume_profile` cross-input spec. | measured | `git grep -n` over `src tests scripts` for either name: `adapters.py:575`, `:601`, `:628`, `:629`, `registry.py:184`, `:191` | |
| P24 | The `vp_grid` prose token is read only by `skills/specialists/volume_profile.md`. | measured | `git grep -n "vp_grid" -- src skills tests scripts config`: `prompt_builder.py:162,169,185,202`, the skill file's line 16, and `tests/ai/test_skill_vp_grid_prose.py` | |
| P25 | Two tests read `skills/specialists/volume_profile.md` directly from disk. | mechanism | `tests/ai/test_skill_vp_grid_prose.py:83`, `:117` | |
| P26 | The `specialist.degraded` gauge has no reader besides its setter. | measured | `git grep -l` at `91e011f3`, outside `tasks` and `docs`, for `specialist.degraded` or `specialist_degraded` returns `src/booksmart/ai/orchestrator.py` only (the exact command is in the fourth pass) | |
| P27 | The live Intel page keeps rendering when a cycle has no `volume_profile` row: the card reads `no reading` and the timeline cell is absent. | mechanism | `frontend/src/features/intel/specialists/PanelNow.tsx:57-85`, `CycleTimeline.tsx:44-46`, `specialistCycle.ts:350-379` | |
| P28 | The evaluation harness doesn't read the roster. | mechanism | `scripts/eval_specialists.py:199`, `scripts/specialist_scenarios.py:437-439` (three `absorption` scenarios for a key that already left), `tests/ai/test_specialist_scenarios_coverage.py:42-44` | |
| P29 | Each test example this plan moves off `volume_profile` behaves the same on its new key today. | measured | scripts, fourth and fifth pass and the 11:40Z run: `large_trades` in the panel, assembler and contract tests; `options` with `{"hedging_pressure": {}}` in the wiring tests (`parity 0/7`, the text carries the `options` entry with BALANCE on both sides and the degraded star, swap gives a degraded BALANCE, fusion `NONE` and 0); a raising `options` classifier gives `classifier_error` with `large_trades` at `no_own_input`; `candles` in the history test (21 passed with the key patched); the lineage file passes with the stray entry dropped (17 passed) | |
| P30 | The 36-file regression set passes today. | measured | the command in Steps, "Regression set": `1425 passed in 44.03s` at HEAD `4f1ecd02`, whose `src tests config skills scripts` content equals `91e011f3` | 11:42Z |
| P31 | The expected counts after C3, C5 and C7 (1418, 1419, 1374). | mechanism | arithmetic from the per-file collected counts and the parametrize lines (a grep of `tests` for `parametrize` over `SPECIALISTS`, `ALL_STATES` and `_GOLDEN`, listed in the sixth pass); nobody ran the edited tree, so these are predictions and the Steps say what to do if one is off. Each is one higher than the planner's number, because the parser-to-fusion test is kept (see "After the plan review") | |
| P33 | The full suite's last recorded count is `9223 passed, 1 skipped`. | observed | `tasks/vp-go-live-2026-10-04.md:261`: a trial merge of `vp-upgrade` with `main` at `7d8a159e`, before the merge `91e011f3`. Nobody re-ran the full suite on today's `main` for this plan, so gate 1 treats the number as carried and the gate itself is "no failure" | 2026-10-04 |
| P32 | The two plans don't order each other: the Intel redesign drops `volume_profile` from the page and leaves the roster alone. | mechanism | `tasks/intel-redesign-part2-plan-2026-10-05.md:90`, `:570`, `:1605`, read this run, with P27 | |

**Inference rows** (each drawn from the rows named, not measured on its own):

| # | claim | label | from |
|---|---|---|---|
| I1 | Removing the specialist changes no live directive, fusion count, or emitted signal. | mechanism | P1, P2, P3, P4, P7, P9. P5 and P6 are measurements that agree on six vectors; they don't prove the general case, the mechanism rows do |
| I2 | The removal can't make the live system more active, and it closes the one dormant path that could (P11). | mechanism | P3, P4, P11 |
| I3 | The old image never opens the skill file, so deleting the file is safe in either order on the mechanical path; the LLM path on the old image would raise. | mechanism | P1, P18 |
| I4 | No alembic revision is needed. | mechanism | P21 |

## Decisions

Local identifiers; the one `Dnnn` is allocated by the dispatching session (see D-9).

- **D-1. Remove the key everywhere it is a specialist: roster, contract enums, registry maps, the runtime freshness map, the classifier, and its DEFER lines.** A half removal fails by construction: `assert_matrix_consistency` (P22) and `tests/ai/test_mech_one_line.py:100-102` each reject a leftover. *Rejected:* keeping the classifier as a permanent DEFER and hiding the row in the frontend, because it keeps a seventh finding row per cycle, a degraded count and a parity denominator that describe nothing.
- **D-2. Delete `fuse_shared_level`, `_SHARED_LEVEL_GRID` and `fuse_panel`'s `level_grid` parameter; keep the `FusionPanel.shared_level_weight` field at its default 1.0, with its column, its history field, and the frontend badge.** With no `volume_profile` finding the function can only return 1.0 (P9), so it would be dead code this change created. *Rejected:* leaving it, a read of a retired key that the next reader has to prove dead again. *Rejected:* dropping the field and the column, which needs an alembic revision, a history-API change and a frontend change for no behaviour, against the request's boundary on alembic. The stored column keeps reading 1.0, which is what it reads live today.
- **D-3. Delete the R8 finding clause (`mech_directive.py:687`), the `vp` local (`:483`) and the `vp_level` parameter of `_select_invalidation` (`:828`, `:978`, `:1009`, `:1019`).** R8 keeps its raw-profile condition and its trend escape. The deleted clause is the one way a profile state could lift a WAIT (P11); with it gone the rule is strictly no more permissive on any input. *Rejected:* leaving the reads because they are dead on the live path, since "dead on the live path" depends on a classifier that this change deletes, and a later hand-built or LLM-authored finding under that key would silently make the system more active.
- **D-4. Delete the five-line evidence cap (`mech_directive.py:1140-1141`) and its test (`tests/ai/test_mech_evidence.py:192-197`).** With five keys in `_EVIDENCE_ORDER` the cap can't trigger (P17), and the test would assert a bound the loop can't exceed. *Rejected:* keeping it as a guard for a future sixth key; the next key's plan decides its own bound. This item is separable: the operator can strike it and nothing else changes.
- **D-5. Delete `PriceChainAdapter`, `HedgingRegimeAdapter` and the `consumer == "volume_profile"` branch of `_consumer_target_levels`.** Their only caller is the cross-input spec being deleted (P23). `VolumeProfileLevelAdapter` and `_vp_levels` stay: `cumulative_delta`, `large_trades` targets, `_hvn_nearby` and `WallCoincidenceAdapter` use them.
- **D-6. Delete the `vp_grid` prose token and the two tests that render it, in the roster commit.** Its only reader is the skill file being deleted (P24). Doing it in the code phase means the later skill-file deletion breaks no test (P25). *Rejected:* leaving the token, three strings per image that no prompt can reach. Separable, like D-4.
- **D-7. No source prefactor commit.** Nothing has to move before the new behaviour fits; every source change is a deletion or a narrowing. The first commit is test support only: it moves test examples off `volume_profile` onto keys that behave the same today (P29), so that the later red commits change asserts and nothing else. It touches no source file and measures no resilience.
- **D-8. Three red and green pairs, in this order: shared level, directive, roster.** The directive goes before the roster because `tests/ai/test_mech_evidence.py:26` builds `ALL_STATES` from `_EVIDENCE_ORDER` and `STATE_ENUMS`, and would raise `KeyError` at import if the enum left first. The shared level goes first because it is independent and the smallest.
- **D-9. One `Dnnn` row, allocated by the dispatching session in `docs/work-inventory.md` before it writes the implementer's brief.** It is D635, committed as `2a9011e4`. The row records the removal, the dormant R8 path it closes, the ruled-out alternatives above, and four monitoring-side changes that are not signal changes: one finding row fewer per cycle in `staging_specialist_findings`; the `specialist.degraded` gauge down by one (no reader, P26); the digest's `well_formed_rate` up, because an always-degraded row leaves the denominator, and the digest stops counting old `volume_profile` rows (`repository.py:1101-1150` filters on the roster); and the `findings_agree` denominator going from 7 to 6 on the LLM path, which isn't live (P1).
- **D-10. No frontend change and no ordering between this and the Intel redesign** (P27, P32). Between this deploy and the redesign, a new cycle's VOLUME-PROFILE card reads `no reading` in place of NOT BUILT. That is text the trader sees for a while; it's listed in OPEN so the operator knows before the go.
- **D-11. Leave two comments that name `classify_volume_profile`**: `config/templates/gc-default.yaml:73-74` (on the live `config/` mount) and `src/booksmart/indicators/volume_profile/config.py:44-45` (inside the package the request fences off). They explain why the developing value area is off, which stays true. D635 carries them as a gate (trigger: the next edit of either file for another reason).
- **D-12. Leave the evaluation harness** (`scripts/specialist_scenarios.py`, `scripts/eval_specialists.py`, `tests/test_specialist_scenarios.py`). It doesn't read the roster (P28) and already keeps scenarios for a retired key.
- **D-13. Review need check: a review is needed**, by `opus-code-reviewer` over the phase 1 range before the merge into `main`. The change reaches the running system on the directive path and deletes logic. Scope: the ten source files and their direct callers.
- **D-14. No timing component.** The 2026-09-24 ruling binds edge measurements; this plan measures no edge.

## What is deleted, and what is kept

Line numbers and counts are at `91e011f3`. "Edit" means the line stays with fewer words.

### Source: 10 files, about 195 lines deleted

Per file: `registry.py` 21, `contract.py` 2, `runtime.py` 1, `mech_dimensions.py` 46, `mech_directive.py` 18, `fusion.py` 44, `specialists/__init__.py` 2, `orchestrator.py` 2, `adapters.py` 49, `prompt_builder.py` 9.

| file | symbol or site | lines | count |
|---|---|---|---|
| `src/booksmart/ai/specialists/registry.py` | `SPECIALISTS` entry | `:33` | 1 |
| | `CROSS_INPUT_SPEC["volume_profile"]` (six cross-input specs) | `:180-195` | 16 |
| | `OWN_INPUT` entry | `:247` | 1 |
| | `OWN_PAYLOAD_KEYS` entry | `:281` | 1 |
| | `_MATRIX_ALLOWED_SOURCES` entry and its comment | `:301-302` | 2 |
| | comments: "7-key roster" `:1`, "the roster is 7 keys" `:9`, "The 7 specialist keys" `:26`, "for all 7" `:41` | | edit |
| `src/booksmart/ai/specialists/contract.py` | `STATE_ENUMS` entry `:103`, `DEFER_STATE` entry `:130` | | 2 |
| | comment `:199-201` (names another overlapping pair, or none) | | edit |
| `src/booksmart/ai/specialists/runtime.py` | `_FRESHNESS_META_KEY` entry | `:98` | 1 |
| `src/booksmart/ai/mech_dimensions.py` | `__all__` entry | `:41` | 1 |
| | `_DEFER_LINE` entries `developing_va_disabled`, `developing_va_unimplemented` | `:66-67` | 2 |
| | section banner, `_DEVELOPING_VA_FIELDS`, `classify_volume_profile` | `:941-982` | 42 |
| | `CLASSIFIERS` entry | `:1068` | 1 |
| `src/booksmart/ai/mech_directive.py` | `_EVIDENCE_ORDER` entry `:36`, `_EVIDENCE_LABEL` entry `:47` | | 2 |
| | three `_EVIDENCE_SENTENCE` rows | `:104-113` | 10 |
| | `vp = findings.get("volume_profile")` | `:483` | 1 |
| | R8 clause `and _fstate(vp) != "CONTINUATION"` | `:687` | 1 |
| | `vp_level=_flevel(vp)` argument `:828`, `vp_level` parameter `:978` | | 2 |
| | the two `(liq_level, vp_level)` tuples in `_select_invalidation` | `:1009`, `:1019` | edit |
| | five-line cap | `:1140-1141` | 2 |
| | comments `:29` ("six"), `:130-132`, `:143-144` ("capped dimension loop", "five slots"), `:479` ("the six dimensions"), `:691-693` | | edit |
| `src/booksmart/ai/specialists/fusion.py` | `fuse_shared_level` | `:311-340` | 30 |
| | its call in `fuse_panel` and the comment above it | `:369-374` | 6 |
| | `level_grid` parameter `:347`, `shared_level_weight=shared_weight` `:412` | | 2 |
| | `_SHARED_LEVEL_GRID` and its comment | `:43-46` | 4 |
| | docstring lines for `fuse_shared_level` `:8-9` | | 2 |
| | comments `:3` ("the 7 specialist findings"), `:34-35`, `:358-360` | | edit |
| `src/booksmart/ai/specialists/__init__.py` | `fuse_shared_level` import and `__all__` entry | `:32`, `:73` | 2 |
| `src/booksmart/ai/orchestrator.py` | `level_grid=` argument to `fuse_panel` | `:2736`, `:3066` | 2 |
| `src/booksmart/ai/specialists/adapters.py` | `HedgingRegimeAdapter` | `:575-600` | 26 |
| | `PriceChainAdapter` | `:601-618` | 18 |
| | `ADAPTERS` entries | `:628-629` | 2 |
| | `_consumer_target_levels` branch `:193-194`, docstring bullet `:182` | | 3 |
| `src/booksmart/ai/prompt_builder.py` | `vp_grid` token for GC, ES, NQ | `:169-170`, `:185-186`, `:202-203` | 6 |
| | the comment about `vp_grid` | `:162-164` | 3 |

### Skill file: 1 file, 113 lines (phase 2, after the deploy)

`skills/specialists/volume_profile.md`.

### Tests

| file | what goes | count |
|---|---|---|
| `tests/ai/test_mech_dimensions_volume_profile.py` | the whole file | 460 lines, 25 tests |
| `tests/ai/test_fusion_alignment.py` | `test_shared_level_weight_15_when_colocated`, `..._10_when_apart`, `..._10_when_level_missing_or_degraded`, `..._10_when_colocated_but_opposite_direction`, `test_colocation_is_observable_only_and_never_reaches_the_score`, `test_volume_profile_apart_is_also_not_counted` (`:63-112`); the assert at `:253`; in `test_realistic_text_parses_then_fuses_end_to_end` (`:291-319`) the `volume_profile` leg and the asserts at `:311`, `:316`, `:317` (the test and `_emission` stay) | 6 tests |
| `tests/test_wp10_fix_c_esnq.py` | `test_fuse_shared_level_honors_per_product_grid` (`:106-116`), `test_fuse_panel_threads_level_grid` (`:119-135`) | 2 tests |
| `tests/ai/test_mech_evidence.py` | `test_dimension_lines_stay_capped_at_five` (`:192-197`) | 1 test, and 3 parametrized cases leave on their own |
| `tests/ai/test_mech_one_line.py` | `test_volume_profile_defer_carries_its_line` (`:121-131`), import `:21` | 1 test |
| `tests/ai/test_wp4_prompt_byte_identity.py` | the `volume_profile` `Golden` entry (`:55-57`); the docstring at `:9` says five files | 1 case |
| `tests/ai/test_specialist_contract.py` | `_SAMPLE` entry `:26`; `volume_profile` from the lists at `:97`, `:112` | 2 cases, and 3 leave on their own |
| `tests/ai/test_skill_vp_grid_prose.py` | `test_the_rendered_specialist_prose_carries_both_grids` (`:77-86`), `test_the_specialist_prose_does_not_claim_one_shared_grid` (`:112-120`), the `PromptBuilder` import | 6 cases |

### Kept, and why

| what | why |
|---|---|
| `src/booksmart/indicators/volume_profile/`, `VolumeProfileConfig`, the Structure page module, the chart overlay, key levels, BREAK_ACCEPT episodes, and ledger filing | outside the request; none reads the finding |
| R6, R8's raw-profile condition and `r8_trend_carries` (`mech_directive.py:680-696`) | they read `vah`, `val` and price from `SynthInputs`, and the request says they stay |
| `_COLLINEARITY_LEGEND` (`fusion.py:51-62`), the `<volume_profile>` prompt section, `skills/{gc,es,nq}/*.md` | prompt text about the profile as context; changing it is a prompt change nobody asked for |
| `FusionPanel.shared_level_weight`, `staging_fusion_panels.shared_level_weight`, `history_api.py:742-761`, `FusionStrip.tsx:100` | D-2 |
| `VolumeProfileLevelAdapter`, `_vp_levels`, the `VP` source in `cumulative_delta` and `options` cross-inputs (`registry.py:166`, `:221`), `{{vp_product}}` | the profile as an input to other specialists |
| `runtime._level_grid`, `SynthParams.level_grid` | read by cross-input assembly (`runtime.py:372`) and the directive (`mech_directive.py:489`) |
| stored `volume_profile` rows in `staging_specialist_findings` | history; no purge was asked for |
| `tests/fixtures/mech_directive_golden_df7beb31.json` and the `GRID` inputs, including the two that carry a `volume_profile` finding | they are the oracle that the directive's decision fields don't move |
| `tests/ai/test_fusion_alignment.py::_all_long` with its stray `volume_profile` entry, `test_volume_profile_is_not_a_counted_dimension`, the legend test; `tests/ai/test_directive_validation.py:41` | they pin that a stray finding under the key can't vote |
| `tests/ai/test_fusion_alignment.py::test_realistic_text_parses_then_fuses_end_to_end`, with its liquidity leg alone, and `_emission` | it is the one test that threads real parser output into fusion; only its `volume_profile` leg depended on the specialist |
| the two comments of D-11, the evaluation harness of D-12, the frontend | D-10, D-11, D-12 |

## Steps

Two phases. Phase 1 is code, seven commits by `sonnet-implementer-high` in the task's own worktree, branched from `main`. Phase 2 is the deploy and the skill-file deletion, run by the dispatching session. Neither starts before the operator's go in words.

### Rules for the implementer, all steps

- One commit per step, in order. A red commit holds tests only. A green commit holds the source change and the test deletions named for it. No commit touches `tests/fixtures/`, `config/`, `skills/`, `frontend/`, `alembic/`, or the `GRID` list in `tests/ai/test_mech_directive.py`.
- Read with `Read`, search with `Grep`. Line numbers here are at `91e011f3` and drift as you edit; anchor on the symbol.
- Where a step says "edit" for a comment, write one or two lines that are true after the change and cite the decision number from the brief. No history in comments.
- After each commit run the regression set and `python -m ruff check --no-cache` on the files you changed. Report the summary line of each run.
- An expected count below is a prediction (P31). If your count differs, or a test fails that the step doesn't name, **stop and report** the failing test ids and the per-file collected counts. Don't adjust a test to make a number match.
- A mutation is applied only after its green commit exists. Apply it, run the named test file, confirm the named test fails, then restore with `git checkout -- <file>` in your worktree and confirm `git status --short` is empty. Report each mutation as: what was changed, the failing test id, the first line of its failure message, and the restore check.

### Regression set (36 files; baseline `1425 passed`, measured 11:42Z)

Run from the worktree root. The file list, one group per line:

```
tests/ai/test_mech_dimensions_volume_profile.py tests/ai/test_fusion_alignment.py tests/test_wp10_fix_c_esnq.py
tests/ai/test_mech_directive.py tests/ai/test_mech_directive_wiring.py tests/ai/test_mech_bias_cycle.py
tests/ai/test_mech_one_line.py tests/ai/test_mech_evidence.py tests/ai/test_wp4_prompt_byte_identity.py
tests/ai/test_specialist_registry.py tests/ai/test_specialist_scenarios_coverage.py tests/ai/test_specialist_digest.py
tests/ai/test_specialist_panel.py tests/ai/test_specialist_contract.py tests/ai/test_specialist_assembler.py
tests/websocket/test_history_specialists.py tests/ai/test_specialist_shadow_lineage.py tests/ai/test_directive_validation.py
tests/ai/test_specialist_degrade.py tests/ai/test_mech_candidate.py tests/ai/test_skill_dimension_ledger.py
tests/test_specialist_scenarios.py tests/ai/test_mech_candles.py tests/ai/test_mech_candles_evidence.py
tests/ai/test_mech_dimensions_cumulative_delta.py tests/ai/test_mech_dimensions_large_trades.py
tests/ai/test_mech_dimensions_liquidity.py tests/ai/test_mech_dimensions_options.py tests/ai/test_mech_dimensions_svi.py
tests/ai/test_mech_directive_cutover.py tests/ai/test_mech_inputs.py tests/ai/test_specialist_runtime_guard.py
tests/options/test_hedging_hydrate.py tests/test_liquidity_indicator.py tests/ai/test_specialist_prompts.py
tests/ai/test_skill_vp_grid_prose.py
```

Command: `PYTHONPATH=src python -m pytest <the 36 paths> -q`. It takes about 45 s. After C7 the first path no longer exists; drop it from the list.

**Four more `fuse_panel` callers sit outside that set.** Before C1, run `PYTHONPATH=src python -m pytest tests/ai/test_candles_vote.py tests/ai/test_fusion_emerging_logging.py tests/ai/test_mech_directive_flow_seam.py tests/ai/test_prompt_dimensions_directive.py -q` and record its passed count. Nobody precomputed that count. Run the same command after C3 and after C7; each time it prints the count you recorded, with no failure. A different count or a failure is a stop.

### Phase 1

**C1 (test support; no source file, no assert weakened).** Move test examples off `volume_profile` onto keys that behave the same today (P29). Each line is a file and the exact move.

- `tests/ai/test_mech_directive_wiring.py`: rename `_VP_ONLY_CTX` to `_OPTIONS_ONLY_CTX` with the value `{"hedging_pressure": {}}`, at every use. In the tests at `:629-653`, `:916-926` read `findings["options"]` in place of `findings["volume_profile"]` (the local name `vp` becomes `opt`). In `test_a_raising_classifier_degrades_that_key_and_keeps_the_cycle` (`:734-757`) patch `CLASSIFIERS["options"]` and assert on `findings["options"]`. In `test_parity_scores_state_and_degraded_as_a_pair` (`:760-780`) compare the `options` states and assert the line contains `options=BALANCE|BALANCE* X`; `parity 0/7` stays as is in this commit. At `:989` assert `options=BALANCE|BALANCE* X`; at `:1010` assert `"options=" in row.findings_parity`. Rewrite the comment block at `:590-594` for `options`.
- `tests/ai/test_mech_bias_cycle.py`: in `test_a_crashed_classifier_is_not_recorded_as_a_missing_input` (`:247-271`) patch `CLASSIFIERS["options"]` and read `findings["options"]`; the `large_trades` control stays. At `:283` assert `"options" not in ...`.
- `tests/ai/test_specialist_panel.py`: in the two freshness tests (`:420-472`) use the key `large_trades`: the own slice is a `large_trades` dict (the shape at `:134-135`), `_freshness_meta` is keyed `large_trades`, and `_cache_key`, `_state_digest` and `calls_by_key` take `"large_trades"`. In the two evolution-buffer tests (`:508-546`) put the marker in `large_trades.recent_alerts[0].price` (1111.0, 2222.0, 3333.0, 4444.0) and read `provider.user_by_key["large_trades"]`. Reword the docstring sentence at `:427-428` so it names `large_trades`.
- `tests/ai/test_specialist_assembler.py`: `consumer="large_trades"` at `:364`, `:372`, `:496`, `:501`; reword the docstring at `:353`.
- `tests/ai/test_specialist_contract.py`: in the label-mismatch test (`:189-200`) build the response with `key="large_trades"` (state CONTINUATION), assert CONTINUATION is in `STATE_ENUMS["large_trades"]`, that parsing it as `options` is None and as `large_trades` is a finding. Rename the local and reword the comments.
- `tests/websocket/test_history_specialists.py:37`: `"candles"` in place of `"volume_profile"`.
- `tests/ai/test_specialist_shadow_lineage.py:110`: delete the `volume_profile` entry of `_conflict_panel`.

-> verify: `git diff --stat HEAD~1 -- src` prints nothing; the regression set prints `1425 passed`.

**C2 (red: shared level).** In `tests/ai/test_fusion_alignment.py` add `test_a_stray_volume_profile_finding_reports_no_shared_level`: fuse `_panel(_all_long())` and assert `shared_level_weight == 1.0`, with a message that gives the value found and says the co-located pair is `volume_profile` at 2350.5 and `liquidity` at 2350.0.

-> verify: `PYTHONPATH=src python -m pytest tests/ai/test_fusion_alignment.py -q` prints `1 failed, 22 passed`; the failure is the new test, reporting 1.5. Regression set: `1 failed, 1425 passed`.

**C3 (green: shared level).** Source, per the deletion table: in `fusion.py` delete `fuse_shared_level`, its call and comment in `fuse_panel`, the `level_grid` parameter, the `shared_level_weight=shared_weight` argument (the field keeps its default), `_SHARED_LEVEL_GRID` with its comment, and the two docstring lines; edit the `fuse_panel` docstring sentence at `:358-360` so it doesn't describe a computed pair. In `specialists/__init__.py` drop the import and the `__all__` entry. In `orchestrator.py` drop the `level_grid=` argument from both `fuse_panel` calls (`:2736`, `:3066`); the `level_grid` local at `:2510-2512` stays. Tests: delete the six tests named in the deletion table, delete the assert at `:253`, drop `fuse_shared_level` from the import at `:23` and any import the deletions orphan, and rewrite the module docstring bullets at `:6-9` to say the weight is a stored field that reads 1.0. In `tests/test_wp10_fix_c_esnq.py` delete the two tests named and any import they orphan.

`test_realistic_text_parses_then_fuses_end_to_end` stays, with its liquidity leg alone, and `_emission` stays with it. Delete the `vp = parse_finding("volume_profile", ...)` call, the `vp` half of the assert at `:309`, and the asserts at `:311`, `:316` and `:317`. Fuse `_panel({"liquidity": liq})`. The asserts that stay are the three on `liq`, then `alignment_score == 1.0`, then `dimensions_aligned == 1`. Reword the docstring and the comment at `:313-314` so they describe one parsed liquidity emission and name no second finding.

-> verify: `PYTHONPATH=src python -m pytest tests/ai/test_fusion_alignment.py tests/test_wp10_fix_c_esnq.py -q` prints `32 passed` (17 and 15). Regression set: `1418 passed`. The four-file command from "Regression set" prints the count recorded before C1. `git grep -n -E "fuse_shared_level|_SHARED_LEVEL_GRID" -- src tests` prints nothing.

Mutations after C3 (fusion decides `dimensions_aligned`, which gates conviction):

| id | change in `fusion.py` | test that must fail (`tests/ai/test_fusion_alignment.py`) |
|---|---|---|
| M1 | in `fuse_panel`, pass `shared_level_weight=1.5` to `FusionPanel` | `test_a_stray_volume_profile_finding_reports_no_shared_level` |
| M2 | add `"volume_profile": "VOLUME-PROFILE"` to `_DIM_OF_KEY` | `test_volume_profile_is_not_a_counted_dimension` |

**C4 (red: directive).** Append to `tests/ai/test_mech_directive.py`, below the existing tests and without touching `GRID` or the case constructors:

1. `test_a_volume_profile_finding_changes_no_field_of_the_directive`, parametrized over three named vectors. For each, build two `SynthInputs` that differ only in `findings["volume_profile"]`: one without the key, one with the finding given. Run `synth` on both and assert the two `MechDirective` objects are equal field by field; on failure the message lists the names of the fields that differ and both values of each.
   - `lifts_r8`: start from `wait_r8()`; "without" removes its `volume_profile` entry; "with" sets it to `mkf("volume_profile", bias="LONG", state="CONTINUATION")`.
   - `moves_reversal_invalidation`: start from `reversal_top()`; "with" adds `mkf("volume_profile", bias="NEUTRAL", state="REVERSAL", level=2370.0)`.
   - `adds_an_evidence_line`: start from `continuation_up()`; "with" adds `mkf("volume_profile", bias="NEUTRAL", state="BALANCE")`.
2. `test_reversal_top_invalidates_above_the_liquidity_level`: `reversal_top()` plus `mkf("liquidity", bias="SHORT", state="ABSORPTION_WALL", level=2364.0, role="RESISTANCE")`; assert `invalidation == "PRICE_CLOSE:ABOVE@2364.00"`.
3. `test_reversal_bottom_invalidates_below_the_liquidity_level`: `reversal_bottom()` plus `mkf("liquidity", bias="LONG", state="ABSORPTION_WALL", level=2324.0, role="SUPPORT")`; assert `invalidation == "PRICE_CLOSE:BELOW@2324.00"`.

The bias, state, level and role in 2 and 3 are fixed as written. Test 2 also asserts the regime is `REVERSAL_TOP` and test 3 asserts `REVERSAL_BOTTOM`, so a drift is visible. If either invalidation string doesn't come out with these values, stop and report; don't change a value to make it come out. Tests 2 and 3 pass on arrival: they pin behaviour that C5 edits and nothing pins today (P15).

-> verify: `PYTHONPATH=src python -m pytest tests/ai/test_mech_directive.py -q` prints `3 failed, 164 passed`. The three failures are the three vectors: `lifts_r8` lists `conviction` among the differing fields (WAIT against STRONG), `moves_reversal_invalidation` lists `invalidation`, `adds_an_evidence_line` lists `digest_text` only. Regression set: `3 failed, 1420 passed`.

**C5 (green: directive).** In `mech_directive.py`, per the deletion table: remove the key from `_EVIDENCE_ORDER` and `_EVIDENCE_LABEL`, delete the three `_EVIDENCE_SENTENCE` rows, the `vp` local, the R8 clause, the `vp_level` argument and parameter, and the cap. In `_select_invalidation`, `REVERSAL_TOP` and `REVERSAL_BOTTOM` keep their shape and consider the liquidity level alone: the `PRICE_CLOSE` row when that level exists on the right side of price, else the `SVI_REGIME` fallback. Edit the comments at `:29` (five keys, plus `candles` appended separately), `:130-132` (don't name `volume_profile`), `:143-144` (`candles` is rendered once after the dimension loop; no cap and no slots), `:479` ("alone among the five dimensions", to match `:29`), and `:691-693` (R8 has no finding escape; the trend supplies it, D332). `r8_raw`'s other four conditions and `r8_trend_carries` are not touched. Tests: delete `test_dimension_lines_stay_capped_at_five` in `tests/ai/test_mech_evidence.py`; edit the docstring of `test_r8_stands_down_when_the_trend_carries_the_excursion` (`tests/ai/test_mech_directive.py:784-791`) so it doesn't describe a clause or a classifier that no longer exists.

-> verify: `PYTHONPATH=src python -m pytest tests/ai/test_mech_directive.py tests/ai/test_mech_evidence.py -q` prints `201 passed` (167 and 34). `PYTHONPATH=src python -m pytest tests/ai/test_mech_directive.py -q -k golden` prints `23 passed`. `git diff --stat HEAD~1 -- tests/fixtures` prints nothing. Regression set: `1419 passed`. Contract check C10: both of its greps print nothing.

Mutations after C5 (the directive is the emission path; all in `mech_directive.py`):

| id | change | test that must fail (`tests/ai/test_mech_directive.py`) |
|---|---|---|
| M3 | replace `r8_raw = True` (`:689` at `91e011f3`) with `r8_raw = False` | `test_r8_fires_and_absent_when_inside_value` |
| M4 | add back to the R8 condition a term that is false when `findings.get("volume_profile")` is a non-degraded CONTINUATION | `test_a_volume_profile_finding_changes_no_field_of_the_directive[lifts_r8]` |
| M5 | in `REVERSAL_TOP`, ignore the liquidity level (always return the `SVI_REGIME` fallback) | `test_reversal_top_invalidates_above_the_liquidity_level` |
| M6 | in `REVERSAL_BOTTOM`, the same | `test_reversal_bottom_invalidates_below_the_liquidity_level` |
| M7 | in `REVERSAL_TOP`, also consider `_flevel(findings.get("volume_profile"))` (thread it through as before) | `test_a_volume_profile_finding_changes_no_field_of_the_directive[moves_reversal_invalidation]` |
| M8 | add `"volume_profile"` back to `_EVIDENCE_ORDER` and `_EVIDENCE_LABEL`, and add one `_EVIDENCE_SENTENCE` row for `("volume_profile", "BALANCE")` with any sentence | `test_a_volume_profile_finding_changes_no_field_of_the_directive[adds_an_evidence_line]`, listing `digest_text` as the only differing field |
| M9 | invert the direction pairing in `r8_trend_carries` (swap `_TREND_UP` and `_TREND_DOWN`) | `test_r8_still_vetoes_an_excursion_the_trend_opposes` |

**A mutant that dies on an exception hasn't been killed by the assert.** M8 without the sentence row raises `KeyError: ('volume_profile', 'BALANCE')` at the `_EVIDENCE_SENTENCE` lookup, and that failure doesn't show the test would catch a quiet extra evidence line. For every mutation, the failure must come from the named test's own assert; if a mutant fails on an exception instead, report it as not yet killed and say what the mutant would need.

M3 and M9 touch code C5 leaves alone. They are here because a deletion next to a guard can unpin the guard, so the whole R8 set is re-run after the edit. The killers of M4 to M8 follow from the measured vectors (P11 to P14); the killers of M3 and M9 are read off the test bodies (`tests/ai/test_mech_directive.py:751-754`, `:807-819`) and nobody ran those two mutants, so for them "at least the named test fails" is the bar, and a different R8 test failing instead is reported, not fixed. If a mutant survives, stop and report it; don't write a new test without the dispatching session.

**C6 (red: roster).** Edit asserts only, in six files, so that each states the roster of six. No source change.

- `tests/ai/test_specialist_registry.py`: the expected roster list (the entry at `:29`) loses `volume_profile`; `7` becomes `6` at `:37`, `:39`, `:60`; rename `test_exactly_seven_keys`; edit the module docstring `:1-4`.
- `tests/ai/test_specialist_scenarios_coverage.py:33-34`: `6`, and rename the test.
- `tests/ai/test_mech_bias_cycle.py`: the expected set at `:100-108` loses `volume_profile` and the test is renamed to `..._all_six_keys_...`; `7` becomes `6` at `:125`, `:140`, `:197`, `:243`; "seven" becomes "six" in the docstring at `:229-232` and the message at `:262`.
- `tests/ai/test_mech_directive_wiring.py`: `parity 0/6` at `:779`; `total == 6` at `:911` and `:988`; "all six" in the message at `:670`; the comment at `:777-778`.
- `tests/ai/test_specialist_digest.py`: `83.3%` at `:84`, `:189`, `:244`; the comment at `:83` (one degraded of six).
- `tests/ai/test_specialist_contract.py`: delete the `_SAMPLE` entry at `:26`.

-> verify: the regression set reports failures in those six files and in no other. Each failure message shows the old roster: a length of 7, `85.7%`, `parity 0/7`, a set that still holds `volume_profile`, or (contract file) `test_sample_covers_every_key` and the `volume_profile` cases of the two `SPECIALISTS`-parametrized tests. Collected stays at 1419. Report the failing test ids; the count of failures was not precomputed.

**C7 (green: roster).** Source, per the deletion table: `registry.py` (five sites and four comment edits: the module docstring's "7-key roster" at `:1` and "the roster is 7 keys" at `:9` both say six, as do `:26` and `:41`), `contract.py` (two entries and the comment), `runtime.py` (one entry), `mech_dimensions.py` (the classifier, its constant and banner, the `CLASSIFIERS` and `__all__` entries, the two `_DEFER_LINE` entries), `adapters.py` (two adapters, two `ADAPTERS` entries, the consumer branch and its docstring bullet), `prompt_builder.py` (the `vp_grid` token for the three products and its comment), and the comment edits in `fusion.py` (`:3` "the 6 specialist findings"; `:34-35` one line saying the profile has no specialist and reaches the prompt as context). Remove any import these deletions orphan. Tests:

- delete `tests/ai/test_mech_dimensions_volume_profile.py`;
- `tests/ai/test_mech_one_line.py`: delete `test_volume_profile_defer_carries_its_line` and the import at `:21`;
- `tests/ai/test_wp4_prompt_byte_identity.py`: delete the `volume_profile` `Golden` entry, and change "the six token-substituted specialist files" in the module docstring (`:9`) to five, which is what `_GOLDEN_SPECIALIST` then holds (`candles` was never in it);
- `tests/ai/test_specialist_contract.py`: drop `volume_profile` from the lists at `:97` and `:112`, and reword the two docstrings so they speak of the liquidity prompt;
- `tests/ai/test_skill_vp_grid_prose.py`: delete the two tests named in the deletion table and the `PromptBuilder` import; reword the module docstring's first paragraph to six renderings, the hand-written number in each product fork;
- `tests/ai/test_mech_directive.py:788`: the docstring line naming `classify_volume_profile`, if C5 left it;
- names and comments that still say seven: `tests/ai/test_specialist_panel.py:3`, `:120`, `:149`, `:155`; `tests/ai/test_specialist_assembler.py:3`, `:25`.

-> verify: the regression set (35 files) prints `1374 passed`. The four-file command from "Regression set" prints the count recorded before C1. Then, each printing nothing:
`git grep -n "volume_profile" -- src/booksmart/ai/specialists/registry.py src/booksmart/ai/specialists/contract.py src/booksmart/ai/specialists/runtime.py src/booksmart/ai/mech_dimensions.py src/booksmart/ai/mech_directive.py`
`git grep -n -E "fuse_shared_level|_SHARED_LEVEL_GRID|classify_volume_profile|_DEVELOPING_VA_FIELDS|PriceChainAdapter|HedgingRegimeAdapter|developing_va_(disabled|unimplemented)|vp_grid" -- src tests ':!src/booksmart/indicators'`
And `PYTHONPATH=src python -c "from booksmart.ai.specialists.registry import SPECIALISTS, assert_matrix_consistency; from booksmart.ai.mech_dimensions import CLASSIFIERS; assert_matrix_consistency(); print(len(SPECIALISTS), len(CLASSIFIERS), sorted(SPECIALISTS) == sorted(CLASSIFIERS))"` prints `6 6 True`.

Mutations after C7 (the roster is the set of rows persisted per cycle, and the panel the directive reads):

| id | change | test that must fail |
|---|---|---|
| M10 | add `"volume_profile"` back to `SPECIALISTS` in `registry.py` | `tests/ai/test_specialist_registry.py`, the six-key test |
| M11 | add a `"volume_profile"` entry to `CLASSIFIERS` in `mech_dimensions.py`, pointing at `classify_options`, and put the `STATE_ENUMS` and `DEFER_STATE` entries for the key back in `contract.py` (without them the mutant dies on `KeyError: 'volume_profile'` inside `_defer`, not on the assert) | `tests/ai/test_mech_bias_cycle.py::test_the_mech_panel_carries_all_six_keys_on_an_empty_ctx`, failing on its six-key set assert. Restore both files |
| M12 | re-run M1 to M9 on the final tree | the same tests as before |

M12 is not optional: C7 deletes code beside the guards C3 and C5 pinned.

### Gates for the dispatching session, before the merge

1. `PYTHONPATH=src python -m pytest tests -q`: no failure. That is the gate. The count is expected near `9172 passed, 1 skipped`: the carried 9223 (P33) minus 8, plus 5, minus 4, minus 45, plus 1 for C2. The 9223 is older than today's `main`, so a different number with no failure is reported with the per-file difference, not fixed.
2. `python -m ruff check --no-cache src scripts tests`: `All checks passed!`.
3. `python scripts/vale_changed.py` on this plan and the work-inventory row.
4. The contract checks C1 to C4, C7, C10, and C11.
5. `opus-code-reviewer` over the phase 1 range (D-13), its report written to a tracked file before the merge.
6. D635 is committed (`2a9011e4`) and carries the D-11 follow-up as a gate. After the merge its status cell gains the merge sha, committed path-scoped.

### Phase 2: deploy and the skill file (dispatching session)

The order is fixed. Nothing under `config/` or `skills/` changes before step 5.

1. **Mounts.** From PowerShell, for the containers `booksmart-booksmart-1`, `booksmart-booksmart-es-1`, and `booksmart-booksmart-nq-1` (`docker inspect` takes the container name; the compose service names `booksmart`, `booksmart-es`, `booksmart-nq` are for `docker compose exec` in the later steps): `docker inspect <container> --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{println}}{{end}}'`. Expect `...\config -> /app/config` and `...\skills -> /app/skills` on each. The deployed image works against the unchanged mounts by construction, because phase 1 changes neither.
2. **Staged environment.** Compare `(Get-Item .env.prod).LastWriteTimeUtc` with each container's `{{.Created}}`. If the file is newer on any of the five services that read it, stop and run the names-only comparison from `AGENTS.md` before any recreate.
   **What else the rebuild ships.** Run the derivation in `AGENTS.md` ("What a deploy ships, and what is already live"): the image's `Created` stamp, the path list derived from the `Dockerfile`, then `git log --oneline --since="$img" -- $paths`. Every commit in that list is one of this plan's seven or is named in the deploy's task file with its own go. **Stop if the list holds any other commit under `src/booksmart/ai` or `src/booksmart/signals`**: the profile repair also has a go, and a deploy that carries both needs both verified, with step 6 able to tell their effects apart.
3. **Baseline, before the deploy.** Read-only queries, from PowerShell, through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -t -c "..."`. Every `docker compose exec` below takes the same `--env-file .env.prod -p booksmart` prefix.
   - findings per cycle over the last two hours: `select instrument, cycle_id, count(*) as n, bool_or(specialist_key = 'volume_profile') as has_vp from booksmart_data.staging_specialist_findings where generated_at > now() - interval '2 hours' group by 1, 2 order by max(generated_at) desc limit 12;` Healthy today: `n = 7`, `has_vp = t`.
   - `select count(*), bool_and(degraded) from booksmart_data.staging_specialist_findings where specialist_key = 'volume_profile' and generated_at > now() - interval '24 hours';` Healthy today: a positive count, `t`. **If `bool_and` is `f`, stop**: a non-degraded finding exists, P3 is wrong for the deployed image, and the removal would change a live input.
   - directives over the same two hours: `select instrument, count(*), count(*) filter (where rules_fired::text like '%R8%') as r8, count(*) filter (where rules_fired::text like '%R6%') as r6, count(*) filter (where conviction = 'WAIT') as waits from booksmart_data.staging_mech_directives where generated_at > now() - interval '2 hours' group by 1;` Record the numbers.
   - `select instrument, count(*), max(shared_level_weight) from booksmart_data.staging_fusion_panels where generated_at > now() - interval '24 hours' group by 1;` Healthy today: max 1.
   If a query errors on a column type, read the type from `information_schema.columns` and adapt the cast; don't skip the check.
4. **Deploy** with `scripts/deploy.ps1`, as it stands. Paste the UTC stamp at the end.
5. **Verify the image**, per service: `docker compose exec <service> python -c "from booksmart.ai.specialists.registry import SPECIALISTS, assert_matrix_consistency; from booksmart.ai.mech_dimensions import CLASSIFIERS; assert_matrix_consistency(); print(len(SPECIALISTS), len(CLASSIFIERS))"` prints `6 6`. Then `docker compose logs --tail 200 <service>`: confirm the newest timestamp is after the deploy stamp, and that no line holds `Specialist cross-input matrix is inconsistent`.
6. **Verify the first cycles** (wait for at least two per product; outside market hours say so and re-run at the next session rather than reading a zero as a pass). Re-run the step 3 queries with `generated_at > '<deploy stamp>'`:
   - findings: `n = 6`, `has_vp = f` on every cycle. A cycle with 7, or with no row at all, is a stop.
   - fusion: rows arrive; `max(shared_level_weight)` is 1.
   - directives: rows arrive for each product that had them in the baseline. R6 and R8 appear at a rate in line with the baseline for the same hours of the session. A drop to zero R8 across a session that had them before is a stop and a rollback question; a small difference is market, not code, and the mechanism rows are what the claim rests on.
   - open the Intel page: it renders; the VOLUME-PROFILE card reads `no reading` on a new cycle.
7. **Delete the skill file**, only after 5 and 6 pass on all three products: `git rm skills/specialists/volume_profile.md` on `main`, committed alone. It is a live-mount change: it takes effect at once, and no process on the new image can ask for the file (P18).
8. **Verify the mount change**, per service: `docker compose exec <service> python -c "import booksmart.ai.specialists as s; from booksmart.ai.specialists.registry import SPECIALISTS, load_specialist_prompt; print(len([load_specialist_prompt(k) for k in SPECIALISTS]))"` prints `6`. Then `PYTHONPATH=src python -m pytest tests/ai/test_specialist_prompts.py tests/ai/test_skill_vp_grid_prose.py tests/ai/test_wp4_prompt_byte_identity.py tests/ai/test_specialist_assembler.py tests/ai/test_skill_dimension_ledger.py -q` on the host passes, and `ls skills/specialists` shows six files. The deletion takes two more cases out of the suite, because `tests/ai/test_skill_dimension_ledger.py:131` globs `skills/specialists/*.md` and two parametrized tests (`:153`, `:166`) run once per file: the regression set reads `1372 passed` from here on, and the full suite two fewer than gate 1 recorded.
9. **Rollback.** Before step 7, `scripts/deploy.ps1 -Rollback` returns the old image, which finds every file it expects. After step 7, restore the file first (`git revert` of the step 7 commit), then roll back. A second deploy moves the `:rollback` tag, so don't deploy anything else between 4 and the end of 6.

## Risks and escalation

**High-risk surface: the live signal and emission path.** C3 (fusion), C5 (the directive, R8 and the invalidation) and C7 (the panel's key set) all sit on it. That is why those steps carry twelve mutations, why the golden fixture is frozen, and why the review of D-13 is before the merge. The claim "no signal changes" rests on mechanism rows P3, P4, P7 and P9; the six measured vectors agree with it and don't prove it.

**Deleting implemented logic that isn't ours is a STOP condition.** The deletion list above is what the operator's go covers. If the implementer finds it has to delete or change anything not in that list to get a step green, it stops and reports.

Hard stops during implementation:

- A test fails before C1's edits, or the baseline isn't `1425 passed`. (A pre-existing failure is a STOP condition.)
- The golden test fails at any step, or any step would need an edit under `tests/fixtures/` or to `GRID`.
- A test outside the files a step names fails.
- A mutant survives.
- `assert_matrix_consistency()` raises after C7.
- Any need to touch `config/`, `skills/`, `frontend/`, `alembic/`, `src/booksmart/indicators/`, `BaseFeed` or `BaseOptionsFeed`.

Risks that stay after the merge:

- **`skills/` is a live mount.** The only edit there is step 7 of phase 2, after the image is verified. Deleting the file while the old image runs is harmless on the mechanical path (I3) and breaks the LLM panel path, which is off (P1) but is one environment flag away; hence the order.
- **P1 expires at any recreate.** If `AI_SPECIALIST_ENABLED` is ever turned on, the LLM path runs with six prompts on the new image; nothing in this plan blocks that, and the six remaining skill files are untouched.
- **The directive's `digest_text` and the `findings_parity` text are stored and read by `scripts/signal_review_dossiers.py` and `scripts/replay_mech_directive.py`.** Rows before and after the deploy differ in shape by the missing key. `replay_mech_directive.py` replaying a stored panel that holds a `volume_profile` finding gives the same directive, because the finding was always degraded (P3) and the new code doesn't read the key.
- **Two sessions share the main tree.** The implementer works in its worktree; the dispatching session commits path-scoped with `git commit --only --`.
- **Predicted counts** (P31) may be off by a parametrized case the grep missed. The rule is stop and report.

## Working notes

- HEAD is `89760e0e`. `git diff --stat 91e011f3 HEAD` lists three files, all under `tasks/`, so every `src/`, `tests/`, `config/`, `skills/`, `frontend/` and `scripts/` line cited here is the same at both revisions. `git status --short -- src tests config skills frontend scripts` printed nothing: those paths are clean.
- The request record: `tasks/operator-rulings.md:10215-10253` (S1, no card, no directional state; "the backend specialist leaves the roster in step with the Intel redesign, through a small plan of its own") and `:10917-10953` (this plan is ordered; the removal needs its own go).
- `tasks/lessons.md` grep for `volume.profile|specialist`: no lesson about removing a specialist. Two that bind here: `:3601` (a `skills/specialists/*.md` edit made the live ES container unable to import `booksmart.ai.specialists`), and `:2469` (`tests/ai/test_wp4_prompt_byte_identity.py` holds `_GOLDEN_SPECIALIST_SHA`, one entry per specialist).

### After the code review (2026-10-05, noted by the dispatching session; the contract is unchanged)

The review is `docs/vp-roster-removal-code-review-2026-10-05.md`, over `decc8d77..3ffe87d8`. It found no blocker, two majors, and one minor, and all three are in tests. The fix brief is `tasks/vp-roster-removal-fix-brief-2026-10-05.md`; it commits tests only.

- **The first row of the Tests table is wrong.** It lists `tests/ai/test_mech_dimensions_volume_profile.py` as "the whole file", 25 tests. Five of them never touched the classifier. They guard the `developing_va_enabled` flag: the config default, the three templates the products run, and the real tracker with the flag off and on. The implementer followed the row, and with the five gone the flag could be turned off in the ES or the NQ template with every test passing. The fix restores them in `tests/indicators/test_developing_window_flag.py`. The row should have come from a census of what each test in the file imports and asserts, not from the file's name.
- **C4's three vectors are narrower than deliverable 3.** Two mutants that read a profile finding again survived them: R8's escape on the upside only, and the bottom-reversal invalidation (M7 covered the top alone). The fix crosses each of the 23 `GRID` cases with five profile findings and adds one upside R8 vector.
- **D-9 rests on a filter no test pinned.** `summarize_staging_specialist_findings` keeps a retired key out of the digest's counts with `specialist_key.in_(SPECIALISTS)`, and the one retired-key row a test seeded had no instrument, so it reached a different filter. The fix seeds a `volume_profile` row with an instrument.
- **Gate 1's count moves.** The fix adds 124 tests, so the full suite is expected at 9,296 passed where the tip gave 9,172. That is arithmetic until it is run.

### After the plan review (2026-10-05, folded by the dispatching session before the freeze)

The review is `docs/vp-roster-removal-plan-review-2026-10-05.md`, one `opus-plan-reviewer` round read at `09f881f2`: one blocker and twelve non-blocking findings. Every decision below is the dispatching session's. No finding changes the source deletion list.

| finding | what changed in this plan |
|---|---|
| B1: four things the steps delete were in no deliverable, and D-4 had no check | deliverable 6; check C10 |
| N1: C3 left `skills/specialists` out | C3 names `skills` |
| N2: the work-inventory row had no check | deliverable 5 names D635; check C11 |
| N3: the 9223 baseline had no Premises row | the number left C5; P33 labels it as carried; gate 1 is "no failure" |
| N4: M8 died on a `KeyError`, not on the assert | M8 adds one `_EVIDENCE_SENTENCE` row; a rule under the C5 mutations says a crash isn't a kill |
| N5: M11 died on a `KeyError` | M11 puts the two `contract.py` entries back |
| N6: M3 as worded was a syntax error | M3 flips the assignment to `False` |
| N7: four comments go false | `registry.py:1`, `:9` and `test_wp4_prompt_byte_identity.py:9` in C7; `mech_directive.py:143-144` and `:479` in C5 |
| N8: a parser-to-fusion test was deleted whole | kept with its liquidity leg; six tests leave `test_fusion_alignment.py`, not seven, and every count after C3 is one higher (P31) |
| N9: the skill-file deletion removes two more cases | phase 2 step 8 says so and runs that file |
| N10: four `fuse_panel` callers were outside the regression set | a second command, with its count recorded before C1 and checked after C3 and C7 |
| N11: C4 left bias and role open | fixed as written, with a stop if the strings don't come out |
| N12: phase 2 named services where `docker inspect` needs containers, and derived no rebuild set | container names in step 1; the rebuild set and its stop in step 2 |

Two more changes came from the same reading and are mine. C3's diff base was `91e011f3`, and `main` has gained 25 frontend files since then (the review's drift check), so that check could never print nothing; its base is now the worktree's branch point. And D635 carries the D-11 follow-up as a gate, so gate 6 names one row.

Source lines the dispatching session opened to check a finding, at `2a9011e4` (same `src` and `tests` content as `91e011f3`): `mech_directive.py:196-198` (the `_EVIDENCE_SENTENCE` lookup and its `DEFER_STATE` fallback), `:682-689` (R8, with `r8_raw = True` at `:689`), `:1132-1141` (the cap), `:143-144` and `:479` (the two comments); `registry.py:1-41`; `tests/ai/test_wp4_prompt_byte_identity.py:9`; `tests/ai/test_fusion_alignment.py:291-319`.

### Sixth pass: the regression set, the `vp_grid` token, the remaining example keys (2026-10-05, 11:37Z to 11:45Z)

- **A reader the earlier passes missed:** `tests/ai/test_skill_vp_grid_prose.py:83` and `:117` read `skills/specialists/volume_profile.md` straight from disk (two tests, three products each, six cases). Deleting the skill file with these in place breaks the suite. The token they substitute, `vp_grid` (`prompt_builder.py:162-164` comment, `:169-170`, `:185-186`, `:202-203`), has no other reader: `git grep -n "vp_grid" -- src skills tests scripts config` returns only those lines, the skill file's line 16 and this test file. `vp_product` is shared with `svi.md` and `liquidity.md` and stays.
- **Tests that read the roster without naming the key:** `git grep -l` over `tests scripts` for `SPECIALISTS`, `CLASSIFIERS`, `STATE_ENUMS`, `DEFER_STATE`, `CROSS_INPUT_SPEC`, `OWN_INPUT`, `OWN_PAYLOAD_KEYS`, `ADAPTERS`, `_EVIDENCE_ORDER`, `fuse_shared_level`, `classify_all`, `classify_panel_findings`, `_build_mech_panel` returns 28 test files and no script. Twelve of them weren't in the 22-file list: `test_mech_candles.py`, `test_mech_candles_evidence.py`, `test_mech_dimensions_{cumulative_delta,large_trades,liquidity,options,svi}.py`, `test_mech_directive_cutover.py`, `test_mech_inputs.py`, `test_specialist_prompts.py`, `test_specialist_runtime_guard.py` (all `tests/ai/`), `tests/options/test_hedging_hydrate.py`, `tests/test_liquidity_indicator.py`. A grep of those for `volume_profile` as a specialist key, `seven`, a bare 7 or `len(SPECIALISTS)` found no pin (the hits are raw ctx, dates, prices and one comment about the seven SVI states).
- **Regression set: 36 files** (the 22, those 13 with `test_specialist_prompts.py`, and `test_skill_vp_grid_prose.py`): `1425 passed in 44.03s` at 11:42Z. The 22 alone: `723 passed in 38.50s` at 11:37Z. Collected: `test_skill_vp_grid_prose.py` 21, `test_specialist_prompts.py` 27, `test_mech_evidence.py` 38, `test_mech_one_line.py` 8, `test_specialist_contract.py` 37, `test_specialist_assembler.py` 37, `test_specialist_panel.py` 26, `test_wp4_prompt_byte_identity.py` 13, `test_specialist_scenarios_coverage.py` 9.
- **Parametrize lines that shrink with the roster:** over `SPECIALISTS`: `test_specialist_scenarios_coverage.py:47`, `test_specialist_prompts.py:20,27,32`, `test_specialist_panel.py:262`, `test_specialist_contract.py:63,81,175`, `test_specialist_assembler.py:24,578` (ten tests, one case each). Over `ALL_STATES`: `test_mech_evidence.py:115` (three cases). Over `sorted(_GOLDEN_SPECIALIST)`: `test_wp4_prompt_byte_identity.py:61` (one case). Explicit lists: `test_specialist_contract.py:97`, `:112` (`["liquidity", "volume_profile"]`, one case each).
- **`options` as the example key in the wiring and bias-cycle tests (script, 11:44Z):** `_fixed_panel()` has seven keys and its `options` finding is BALANCE, not degraded. `classify_all({"hedging_pressure": {}})` returns `options` only, BALANCE, degraded. `compare_findings` gives agree 0, total 7, and the text carries the entry `options=BALANCE|BALANCE* X`. The swap gives a degraded BALANCE `options` that is a new object, same key set as the panel; with the switch off the panel is returned as is; the mechanical fusion is `NONE`, 0 aligned; `_build_mech_panel` on that ctx has no invoked keys and `_apply_mech_dimensions` returns `(panel, None)`. A raising `options` classifier: the wiring swap keeps the full key set with `options` degraded; `classify_panel_findings(_answering_ctx())` gives `options` `classifier_error` and `large_trades` `no_own_input`. `classify_all({})` is empty.
- **`candles` in the history test:** with `SPECIALIST_KEYS` patched to hold `candles` in place of `volume_profile`, `tests/websocket/test_history_specialists.py` gives `21 passed`. The file's own comment (`:30`) already describes the six keys as the flow legs plus `_DIM_OF_KEY`, which is `candles`, not `volume_profile`.
- **The stray lineage entry:** with `"volume_profile"` popped from `_conflict_panel()` (`tests/ai/test_specialist_shadow_lineage.py:110`), the file gives `17 passed`.
- **The digest tests** (`tests/ai/test_specialist_digest.py:61-70`) seed one finding per key of `sorted(STATE_ENUMS)`, so `85.7%` (`:84`, `:189`, `:244`) is one degraded of seven and becomes `83.3%` with six.
- **The matrix check:** `registry.py:333` asserts every `CROSS_INPUT_SPEC` key is in `SPECIALISTS`; `:358-360` asserts `OWN_PAYLOAD_KEYS` covers exactly the roster. `_MATRIX_ALLOWED_SOURCES` (`:294-307`) is indexed by consumer at `:334`, so a leftover `volume_profile` row is dead but harmless; it goes anyway.
- **Stray references after the removal, by file** (`git grep` outside `tasks`, `docs`, `graphify-out` for the deleted symbols): `frontend/src/features/intel/specialists/` (`PanelNow.test.tsx` 5, `CycleTimeline.test.tsx` 1, `specialistCycle.ts` 1) keep `developing_va_*` strings as fixtures for stored rows; `config/templates/gc-default.yaml` 1 and `src/booksmart/indicators/volume_profile/config.py` 1 are the two comments naming `classify_volume_profile`.

### Fifth pass: the red vectors and the replacement example keys (2026-10-05, 11:31Z to 11:33Z)

All run read-only with `PYTHONPATH=src python -c ...` against the tree at `91e011f3` content (`git status --short -- src tests config skills scripts` was empty at 11:35:08Z, HEAD `4f1ecd02`, whose later commits touch `tasks/` and `docs/` only).

- **Directive vectors, built with the helpers in `tests/ai/test_mech_directive.py`** (`mkf`, `synth`, `wait_r8()` at `:225`, `continuation_up()` at `:104`, `reversal_top()` at `:160`, `reversal_bottom()` at `:136`).
  - v1: `wait_r8()` already carries a `volume_profile` REVERSAL finding. Replacing it with a non-degraded `volume_profile` CONTINUATION finding moves the directive from `WAIT` with R8 fired to conviction `STRONG` with no rule fired (15 fields differ). So the clause at `mech_directive.py:687` is the one path by which a `volume_profile` state makes the system more active. The live classifier can't produce that state (`mech_dimensions.py:950-980` returns None or a degraded DEFER).
  - v2: `reversal_top()` (price 2360.0, invalidation `SVI_REGIME:TRENDING_LONG`) plus a `volume_profile` REVERSAL finding with `level=2370.0` gives invalidation `PRICE_CLOSE:ABOVE@2370.00`; the fields `invalidation`, `alt1_activation`, `digest_text` and `directive_block` differ.
  - v3: `continuation_up()` plus a non-degraded `volume_profile` BALANCE finding changes `digest_text` only.
  - So one parametrized test, "a `volume_profile` finding in `SynthInputs` changes no field of the directive", is red today on all three vectors and green once the directive stops reading the key.
- **Invalidation pins that pass today.** `reversal_top()` plus a `liquidity` `ABSORPTION_WALL` finding with `level=2364.0` gives `PRICE_CLOSE:ABOVE@2364.00`. `reversal_bottom()` (price 2328.0) plus `liquidity` with `level=2324.0` gives `PRICE_CLOSE:BELOW@2324.00`. No existing test pins the `PRICE_CLOSE:` output of `_select_invalidation` for the reversal regimes (grep of `tests/` for `PRICE_CLOSE:ABOVE@` and `PRICE_CLOSE:BELOW@` inside a reversal case found none), so the tuple edit at `mech_directive.py:1009` and `:1019` has no guard until these two are added.
- `GRID` has 23 cases and the golden JSON has 23.
- `tests/ai/test_specialist_assembler.py:349-372` and `:483-501` use `consumer="volume_profile"`. Both give the same seven booleans with `consumer="large_trades"` (`False False True True True True False` for each), because that ctx has no `heatmap_key_levels`.
- `tests/ai/test_specialist_contract.py` label-mismatch test works with `large_trades`: an output labelled `large_trades` with state CONTINUATION parsed as `options` is None, and parsed as `large_trades` is a finding.
- Startup: `main.py:3514-3520` logs `Specialist cross-input matrix is inconsistent at startup: %s` and continues. Compose services are `booksmart`, `booksmart-es`, `booksmart-nq`.
- Columns, from `information_schema.columns`: `staging_specialist_findings(cycle_id, degraded, failure_class, generated_at, instrument, panel_id, specialist_key)`, `staging_fusion_panels(cycle_id, dimensions_aligned, generated_at, instrument, panel_id, shared_level_weight)`, `staging_mech_directives(conviction, created_at, cycle_id, dimensions_aligned, generated_at, instrument, panel_id, rules_fired)` are the ones the post-deploy queries use.
- Comments that name the classifier and sit on untouched surfaces: `config/templates/gc-default.yaml:73-74` and `src/booksmart/indicators/volume_profile/config.py:44-45`.
- Comments with a roster size inside blocks the removal touches: `registry.py:25` ("The 7 specialist keys"), `:40` ("all 7"), `contract.py:196-204`, `mech_directive.py:29` ("six specialist keys"), `:131`, `:691-693`, `fusion.py:1-13` and `:44-46`.

### Fourth pass: measurements and the test reading (2026-10-05, about 11:21Z to 11:31Z)

- **Which panel is live (measured):** all three product containers carry `AI_SPECIALIST_ENABLED=false`, `AI_MECH_DIMENSIONS_ENABLED=true`, `AI_BRIEF_MODE=mech`, `AI_MECH_CANDIDATE_ENABLED=true` (`docker inspect`, names filtered, 11:21Z). So the live panel is `_build_mech_panel`, whose key set is `CLASSIFIERS`. The LLM fan-out (`SpecialistRuntime.generate_panel`) doesn't run in production.
- **Skill file reads are lazy (mechanism):** `load_specialist_prompt` is called only at `runtime.py:426` (inside `generate_panel`) and `:617` (`_prompt_version`, called at `:599` inside the cache key). `registry.py:83` raises `KeyError` for a key outside `SPECIALISTS` before any file is touched. No `glob`, `iterdir` or `listdir` under `src/booksmart/ai`. So the mech path never opens `skills/specialists/volume_profile.md`. That holds for the old image and for the new one.
- **Mounts (measured):** each product container mounts `...\booksmart-terminal\config -> /app/config` and `...\skills -> /app/skills`. Containers created 2026-10-05T06:06:57Z, image created 00:46:58Z, the skill file's mtime is 2026-09-28T07:02:48Z.
- **No database constraint (measured, catalog read):** `booksmart_data.staging_specialist_findings` and `booksmart_data.staging_fusion_panels` carry a primary key on `id` and nothing else; `specialist_key` is `text`, `shared_level_weight` and `findings_agree` are nullable. No alembic revision is needed.
- **The gauge has no reader (measured):** `git grep -l -E "specialist\.degraded|specialist_degraded" 91e011f3 -- . ':!tasks' ':!docs'` returns `src/booksmart/ai/orchestrator.py` only, the setter.
- **Dropping the degraded finding changes nothing (measured on 6 vectors):** a read-only script ran `classify_panel_findings -> fuse_panel -> build_synth_inputs -> synthesize_directive` with and without the `volume_profile` key. Four profile vectors (price 2365.0, 2325.0, 2345.5, 2352.0 against VAH 2350, VAL 2340, POC 2345): every `MechDirective` field equal, `digest_text` included; rules fired were R8, R8, R6, none. Two fusion vectors: every `FusionPanel` field equal and `render_panel_block` text equal.
- **Minimal contexts (measured):** `classify_all({"volume_profile": {}})` gives `volume_profile` BALANCE degraded `developing_va_disabled`; `classify_all({"hedging_pressure": {}})` gives `options` BALANCE degraded `hedging_regime_unavailable`; `classify_all({})` gives nothing. `sorted(STATE_ENUMS["options"])[0]` is `BALANCE`, so `options` with `{"hedging_pressure": {}}` reproduces the "same STATE, different degraded" trap that `tests/ai/test_mech_directive_wiring.py:590-601` builds on `volume_profile`.
- **`large_trades` can replace the example key in the LLM-path tests (measured):** through `tests/ai/test_specialist_panel.py`'s own helpers, a `recent_alerts` price marker appears in the `large_trades` prompt, doesn't leak across sessions, does carry within a session, and a `_freshness_meta["large_trades"]` flip changes the cache key.
- **Baseline for the affected files (measured at HEAD `e032ddef`, whose product paths equal `91e011f3`):** the 22 files of the third-pass list run together give `723 passed in 28.12s`. Collected per file: `test_mech_dimensions_volume_profile.py` 25, `test_fusion_alignment.py` 22, `test_wp10_fix_c_esnq.py` 17, `test_mech_directive.py` 162, `test_mech_directive_wiring.py` 48, `test_mech_bias_cycle.py` 8.
- **Wrong in the third pass:** `tests/test_key_levels_fusion.py` (43 matches) is about `compute_key_levels(volume_profile=...)`, the indicator's key levels. It doesn't touch the specialist and isn't affected. `tests/test_specialist_live_runtime.py:172` counts discarded slot boundaries, not specialists; not affected.
- **The directive golden:** `tests/ai/test_mech_directive.py:1549` `test_grid_matches_the_captured_golden` compares every `MechDirective` field except `digest_text` against `tests/fixtures/mech_directive_golden_df7beb31.json` (414 lines, no `volume_profile` string in it). Two GRID inputs (`reversal_bottom` `:149`, and `:234`) carry a non-degraded `volume_profile` REVERSAL finding, so this test is the existing oracle that the directive's decision fields don't move when the directive stops reading the finding.
- **`tests/ai/test_mech_one_line.py:100-102`** fails on a `_DEFER_LINE` entry no `_defer` call can reach, so the two `developing_va_*` lines must leave with the classifier.
- **The eval harness doesn't read the roster:** `scripts/eval_specialists.py:199` takes `INDICATOR_OF[scenario]` as a label and sends its own `SYSTEM` prompt; `scripts/specialist_scenarios.py:437-439` still carries three `absorption` scenarios for a key that left the roster. `tests/ai/test_specialist_scenarios_coverage.py:42-44` checks roster keys are covered, never the reverse.
- **`fuse_shared_level` ripple:** `fuse_panel`'s `level_grid` parameter (`fusion.py:347`) is forwarded only to `fuse_shared_level` (`:372-374`); `_SHARED_LEVEL_GRID` (`:46`) is the default of both and nothing else. Callers passing it: `orchestrator.py:2736`, `:3066`, and `tests/test_wp10_fix_c_esnq.py:130-131`. `runtime._level_grid` stays: `runtime.py:372` (cross-input assembly) and `orchestrator.py:2510-2512` (`SynthParams`) read it.
- **Earlier retirements:** `buysell_program` left the flow legs and `absorption` merged into `liquidity`; neither has a plan under `tasks/` to copy (grep for `retir.*specialist`, `remov.*specialist.*roster` returned nothing on point). `tests/ai/test_skill_dimension_ledger.py:138-150` is the anchor test left by the first.
- **The Intel redesign plan** (`tasks/intel-redesign-part2-plan-2026-10-05.md:90`, `:570`, `:1605`) leaves the roster alone and drops `volume_profile` from the page everywhere. Neither plan depends on the other landing first.

### Third pass: outputs, persistence, frontend, tests (all at `91e011f3`)

- Panel selection flags: `config.py:242` `specialist_enabled` (env `AI_SPECIALIST_ENABLED`, default False), `:303` `mech_dimensions_enabled` (env `AI_MECH_DIMENSIONS_ENABLED`, default False), `:328` `brief_mode` (env `AI_BRIEF_MODE`, default `mech`). `docker-compose.yml:18`, `:109`, `:173` pin `AI_SPECIALIST_ENABLED: "false"` for the three products. The running value is still to be measured.
- `orchestrator.py:2760-2764`: a per-key gauge `specialist.confidence.{key}` for findings whose confidence isn't None. `:2771` `render_panel_block(fusion, effective_panel)`: `fusion.render_panel_block` (`fusion.py:416-490`) renders the flow legs and the `_DIM_OF_KEY` dimensions only, never `volume_profile`, so the panel block text doesn't change. `_COLLINEARITY_LEGEND` (`fusion.py:51-62`) names Volume Profile as context that doesn't vote; it is prompt text and stays.
- `orchestrator._build_mech_panel` `:2584-2612` sets `no_call_keys=tuple(findings)`. `:2717` aborts the cycle when `findings_written` is 0; six rows still pass it.
- `repository.load_specialist_lineage` `:1411-1462` returns every findings row of a cycle, plus `shared_level_weight`.
- `src/booksmart/ai/specialists/__init__.py` re-exports `fuse_shared_level` (`:32`, `:73`).
- `core/booksmart_data_models.py:246` `shared_level_weight = Column(Float, nullable=True)`. `websocket/history_api.py:715-739` `normalize_specialist_finding_history`, `:742-761` `normalize_fusion_panel_history` (carries `shared_level_weight`). No live WebSocket event carries a finding; the frontend reads stored rows through `get_history`.
- Telegram: `formatters.py:376-430` reads the raw `volume_profile` state dict for footer lines, not the finding. `monitoring/specialist_findings_digest.py:35` uses the repository summary; `tests/ai/test_specialist_digest.py:83` says one degraded of seven is 85.7% well formed, under the 90% floor. The always-degraded row depresses `well_formed_rate` today, so the removal raises it. A monitoring-output change, not a signal change.
- Raw-profile readers that stay: `prompt_builder.py:410` and `:1622-1735` (the `<volume_profile>` section), `context_engine.py`, `mech_inputs.py:447-450`, `bias_tracker.py:612`, `construction.py`. All read `ctx["volume_profile"]`, never the finding.
- Frontend: `frontend/src/features/intel/specialists/specialistCycle.ts:32` (`DIMENSION_CARDS` entry), `:41` (`TIMELINE_DIMENSION_ROWS` entry), `:49` `NOT_BUILT_CLASS`. `aggregateHealth` `:350-379` lists only keys present in fetched rows. `PanelNow.tsx:57-85`: a card whose finding is `undefined` renders its head, a dash badge and `no reading` (`:78-82`); nothing throws. `CycleTimeline.tsx:44-46`: an absent finding is an `spc-absent` cell. `FusionStrip.tsx:100` shows the shared-level badge only when the weight is over 1. `candles` is already a backend key with no card. So the live page keeps working: new cycles show a VOLUME-PROFILE card reading `no reading` in place of `NOT BUILT`, and an absent VP timeline cell.
- Backend test files naming the specialist or pinning seven (match counts from `git grep -c`): `tests/ai/test_mech_dimensions_volume_profile.py` 41, `tests/test_key_levels_fusion.py` 43, `tests/ai/test_fusion_alignment.py` 28, `tests/ai/test_specialist_panel.py` 22 (`:120`, `:149`, `:155`), `tests/ai/test_specialist_assembler.py` 17 (`:25`), `tests/ai/test_mech_directive_wiring.py` 16 (`:670`, `:777-779`, `:911`, `:988`), `tests/ai/test_specialist_contract.py` 10, `tests/test_specialist_scenarios.py` 5, `tests/ai/test_mech_bias_cycle.py` 4 (`:90`, `:125`, `:140`, `:197`, `:240-243`, `:262`), `tests/ai/test_specialist_registry.py` (`:36-39`, `:60`), `tests/ai/test_specialist_scenarios_coverage.py:33-34`, `tests/ai/test_specialist_digest.py:83`, `tests/test_specialist_live_runtime.py:172`, and by name only `test_mech_one_line.py`, `test_mech_directive.py`, `test_directive_validation.py`, `test_mech_candidate.py`, `test_specialist_shadow_lineage.py`, `test_specialist_degrade.py`, `test_wp4_prompt_byte_identity.py`, `test_skill_dimension_ledger.py`, `tests/websocket/test_history_specialists.py`, `tests/ai/test_mech_evidence.py`. None opened yet.

### Second pass: wider readers (all at `91e011f3`)

- TWO panel builders. `orchestrator._build_mech_panel` `:2584-2612` calls `classify_panel_findings` (key set = `CLASSIFIERS`). `SpecialistRuntime.generate_panel` (LLM, key set = `SPECIALISTS`) runs when `load_ai_config().specialist_enabled` is true (`orchestrator.py:2692-2702`). Which one is live is a fact about the running containers: to measure.
- `_apply_mech_dimensions` `orchestrator.py:2614-2648`: on an LLM-authored panel it classifies mechanically and scores `compare_findings` (`mech_inputs.py:367-396`), whose loop and `total` are over `CLASSIFIERS`. `agree` lands in `staging_fusion_panels.findings_agree` (`repository.py:739`). **A denominator that counts the slot**: 7 becomes 6. Not reached when the panel is mechanical (`invoked_keys` empty, `:2632`).
- `degraded_count = sum(... f.degraded)` over `panel.findings` (`orchestrator.py:2704`, `:3026`) feeds the `specialist.degraded` gauge (`:2757`, `:3088`) and a dict at `:3311`. **A degraded count that includes the slot**: it drops by one. Readers of the gauge: to check.
- `save_staging_specialist_findings` (`repository.py:613-673`) writes one row per key of `panel.findings`: one row fewer per cycle. `summarize_staging_specialist_findings` (`repository.py:1101-1150`) filters `specialist_key.in_(SPECIALISTS)`, so after the removal the digest stops counting old `volume_profile` rows ("the roster is also what keeps RETIRED keys out of the per-key counts", `:1100`).
- Adapters only this specialist's `CROSS_INPUT_SPEC` names: `PriceChainAdapter` (`adapters.py:601-616`, spec `registry.py:184`) and `HedgingRegimeAdapter` (`adapters.py:575-598`, spec `registry.py:191`). `VolumeProfileLevelAdapter` is `cumulative_delta`'s (`registry.py:166`) and stays; `_vp_levels` (`adapters.py:122-157`) is also read by `large_trades` targets (`:198`), `_hvn_nearby` (`:482`) and `WallCoincidenceAdapter` (`:705`) and stays. `_consumer_target_levels` has a `consumer == "volume_profile"` branch at `:193-194`.
- `main.py:3514-3520` runs `assert_matrix_consistency()` at startup; `:3635` probes the specialist model.
- Mounts: `skills/specialists/volume_profile.md` exists (7 files in `skills/specialists/` at `91e011f3`, one per roster key, `candles.md` included). No file under `config/` names a specialist list: `git grep -n -i -E "specialist|mech_|brief_mode|findings" 91e011f3 -- config` returned one line, a comment at `config/templates/gc-default.yaml:80`. `config/templates/gc-default.yaml:73-75` is a comment naming `classify_volume_profile`. The product skills (`skills/{gc,es,nq}/*.md`) describe the profile as context that doesn't vote; they don't name the specialist's finding.
- Consumers of stored rows under `scripts/`: `signal_review_dossiers.py:35,36,179-191` (selects `shared_level_weight`, `findings_agree`, and finding rows), `replay_mech_directive.py:76-196`, `score_dimension_states.py:43`, `score_state_expectancy.py`, `failed_auction_census.py:547` (liquidity only), `etl_options_db.py:109`.

### Backend sites read at `91e011f3` (first pass)

- `registry.py`: `SPECIALISTS` `:29-37` (7 keys, `volume_profile` at `:33`); `CROSS_INPUT_SPEC["volume_profile"]` `:180-195`; `OWN_INPUT` `:247`; `OWN_PAYLOAD_KEYS` `:281`; `_MATRIX_ALLOWED_SOURCES` `:301-302`. `assert_matrix_consistency` `:358` requires `set(OWN_PAYLOAD_KEYS) == set(SPECIALISTS)`. Other consumers keep a `VP` SOURCE (`cumulative_delta` `:166`, `options` `:221`): that is the profile as a cross-input to other specialists, not this specialist, and it stays.
- `contract.py`: `STATE_ENUMS["volume_profile"]` `:103`, `DEFER_STATE["volume_profile"]` `:130`, a comment at `:200`.
- `runtime.py`: `_FRESHNESS_META_KEY["volume_profile"]` `:98`; `generate_panel` loops `for key in SPECIALISTS` `:367` and builds `findings = {key: ... for key in SPECIALISTS}` `:477`. This is the LLM panel path.
- `mech_dimensions.py`: `_DEVELOPING_VA_FIELDS` `:943-947`, `classify_volume_profile` `:950-980`, `CLASSIFIERS["volume_profile"]` `:1068`, `__all__` entry `:41`. `classify_panel_findings` `:1116-1142` fills every key of `CLASSIFIERS` with a DEFER, so the mechanical panel's key set IS `CLASSIFIERS`.
- `fusion.py`: `_DIM_OF_KEY` `:36-41` has no `volume_profile`; the only code reader is `fuse_shared_level(findings.get("volume_profile"), findings.get("liquidity"), ...)` `:372-374`, whose result goes to `FusionPanel.shared_level_weight` only (`:412`). `fuse_shared_level` `:329-330` returns 1.0 for a `None` or degraded VP finding.
- `mech_directive.py`: `_EVIDENCE_ORDER` `:30-37`, `_EVIDENCE_LABEL` `:47`, three `_EVIDENCE_SENTENCE` rows `:104-113`, `vp = findings.get("volume_profile")` `:483`, R8 `_fstate(vp) != "CONTINUATION"` `:687`, `vp_level=_flevel(vp)` `:828` into `_select_invalidation` `:969-1024` (REVERSAL_TOP and REVERSAL_BOTTOM read it). `_fstate` and `_flevel` `:430-439` return `None` for an absent finding and for a degraded one alike.
