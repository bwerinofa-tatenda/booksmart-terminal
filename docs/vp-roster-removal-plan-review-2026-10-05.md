# Plan review: `tasks/vp-roster-removal-2026-10-05.md`

```
STATUS: complete
LAST UPDATED: 2026-10-05 12:50Z, all five axes closed, cull done, report handed back
TOOLS: Bash works (git rev-parse HEAD printed 09f881f2213a9a89544367dd8809287f5024f118, re-checked at 12:43Z and before each later command). PowerShell works (docker inspect answered). One Grep with a brace glob returned a false zero early in the run and was re-run with git grep; no finding rests on a Grep zero alone.
CHECKED: citation drift; premises P1 P2 P3 P4 P7 P8 P9 P10 P11 P12 P13 P14 P16 P17 P18 P19 P20 P22 P23 P24 P25 P28 (all hold); the twelve mutations from source, two of them by simulation; the deletion table against the plan's own greps and against every src and scripts mention of the key; the config/ and skills/ mounts; phase 2 ordering; the count arithmetic; implementer ambiguity.
CONFIRMED: 1 blocker (B1) and 12 non-blocking findings (N1 to N12). 9 raw findings refuted (R1 to R9).
OUTSTANDING: nothing in scope. Not checked, and named below: P5 P6 P15 P21 P26 P29 P30 P32, P27 in part, the 9223 baseline, the phase 2 SQL (no database read was allowed).
```

Reviewed against `09f881f2`. The plan cites `91e011f3`. `git diff --stat 91e011f3 09f881f2 -- src tests config skills scripts frontend` lists 25 frontend chart, heatmap and store files and nothing else, so every backend, test, config, skills and scripts line the plan cites is the same at both revisions.

## Verdict

**Fix-first, and the fix is small.** One blocker, in the CONTRACT block itself: two of the items the operator kept (D-4 and the rest of the "code only the specialist used" set) are done by steps and named by no deliverable, and D-4 has no check at all. Twelve non-blocking findings; three of them sit inside the CONTRACT block and are cheaper to take before the date goes in than as an `AMENDED` afterwards. The deletion list itself is right: nothing on the signal path, the directive, fusion, the prompt builder, the orchestrator or the mounts reaches a deleted symbol.

**Cull: 22 raw, 13 verified (1 blocker, 12 non-blocking), 9 refuted.**

## Blockers

**B1. CONTRACT, Deliverables 1 to 5 (plan `:19-23`) against Decisions D-2, D-4, D-5, D-6 and steps C3, C5, C7.**
Deliverable 1 covers what "reads a `volume_profile` finding". Four things the steps delete read no finding and are named by no deliverable: `fuse_shared_level` with `_SHARED_LEVEL_GRID` and the `level_grid` parameter (D-2), the five-line evidence cap (D-4, `src/booksmart/ai/mech_directive.py:1140-1141`), the two adapters and the consumer branch (D-5), and the `vp_grid` token (D-6). C2 happens to check D-2, D-5 and D-6 by grep. **D-4 has no deliverable and no check anywhere in the block**: a tree that keeps the cap and its test passes C1 to C9. The operator's go kept D-4 and D-6 in by name, so once the block is dated they can't be required without a ruling.
*Change asked for:* add a deliverable, for example "6. The code only that specialist used is gone: `fuse_shared_level`, `_SHARED_LEVEL_GRID` and `fuse_panel`'s `level_grid` parameter (D-2); the five-line evidence cap (D-4); `PriceChainAdapter`, `HedgingRegimeAdapter` and the `volume_profile` consumer branch (D-5); the `vp_grid` prose token (D-6). `FusionPanel.shared_level_weight` stays and reads 1.0." Add a check for D-4, for example "C10. `git grep -n "test_dimension_lines_stay_capped_at_five" -- tests` prints nothing, and `git grep -n -E "len\(dim_lines\) *(>=|==) *5" -- src/booksmart/ai/mech_directive.py` prints nothing" (the implementer adapts the second pattern to the line as it stands at `:1140`; I did not re-open that line in this pass, so the pattern is a sketch, not a tested regex).
This does not change what is deleted. It makes the block say what the operator already approved.

## Non-blocking findings

Inside the CONTRACT block (take before the freeze date goes in):

**N1. Check C3 (plan `:29`) leaves `skills/specialists` out of its path list.** It names `skills/gc skills/es skills/nq`. The anti-goal at `:45` says none under `skills/` before the deploy, and the one file whose early deletion is the mount hazard is `skills/specialists/volume_profile.md`. A phase 1 commit that removed it passes C3.
*Change:* in C3 replace `skills/gc skills/es skills/nq` with `skills`.

**N2. Deliverable 5 (the `Dnnn` row) has no check in the block.** It is gate 6 only (plan `:332`).
*Change:* add "C11. `git grep -n "volume_profile specialist" -- docs/work-inventory.md` (or the row's own number once allocated) prints the row."

**N3. The 9223 baseline in C5 (plan `:31`) and gate 1 (`:327`) has no Premises row.** P30 evidences 1425 for the 36 files only; nothing in the plan gives the command or the time for 9223. The pass condition is "no failure", so the number decides nothing, which is why this isn't a blocker.
*Change:* either add a row "P33, measured, `PYTHONPATH=src python -m pytest tests -q` at `<sha>`, `<time>`", or strike the number from C5 and leave it in gate 1 as a prediction.

Mutations:

**N4. M8 (plan `:284`) kills by a crash, not for the stated reason.** After C5 the three sentence rows are gone, so adding the key back to `_EVIDENCE_ORDER` and `_EVIDENCE_LABEL` alone makes `_evidence_sentence` raise at the fallback, `src/booksmart/ai/mech_directive.py:198`. **Measured:** I removed the three rows in memory and ran the `adds_an_evidence_line` vector: `KeyError: ('volume_profile', 'BALANCE')`. The named test does fail, but as an exception in `synth`, never reaching the field-by-field comparison; it would fail the same way if the test asserted nothing.
*Change:* restate M8 as "add `"volume_profile"` back to `_EVIDENCE_ORDER` and `_EVIDENCE_LABEL`, and add one `_EVIDENCE_SENTENCE` row for `("volume_profile", "BALANCE")`", and state the expected first line: the differing field is `digest_text` only.

**N5. M11 (plan `:320`) kills by a crash too.** With the `DEFER_STATE` entry gone (C7), `classify_panel_findings` on an empty ctx reaches `_defer("volume_profile", "no_own_input")` at `src/booksmart/ai/mech_dimensions.py:1139`, outside the `try`, and `DEFER_STATE[key]` raises at `:125`. **Measured** by the same in-memory simulation: `KeyError: 'volume_profile'`. The six-key assert is never evaluated.
*Change:* restate M11 as "add the `CLASSIFIERS` entry and, in `contract.py`, the `STATE_ENUMS` and `DEFER_STATE` entries for the key", so the panel builds with seven keys and the set assert is what fails. Or keep M11 as written and state `KeyError` as the expected failure, which is a weaker mutant.

**N6. M3 (plan `:279`), read literally, is a syntax error.** "Delete the assignment inside the `if`" leaves the `if` at `src/booksmart/ai/mech_directive.py:682-689` with no body. Every test in the file then fails at import and the mutant proves nothing.
*Change:* "replace `r8_raw = True` at `:689` with `r8_raw = False`". With that reading the killer is right (analytic, traced against `tests/ai/test_mech_directive.py:751-754`; my run of `wait_r8()` with R8 suppressed gave conviction STRONG, so the `== "WAIT"` assert fails).

The other mutants, reasoned from source and not run (analytic): M1 fails the new test with 1.5 (a constant mutant, weak but valid, since nothing in `fuse_panel` computes the value any more); M2 changes the counted dimensions for `_all_long` (`tests/ai/test_fusion_alignment.py:50-60`); M4 is the `lifts_r8` vector, measured today as WAIT against STRONG with 15 fields differing; M5 and M6 return the `SVI_REGIME` fallback against the measured `PRICE_CLOSE` strings; M7 is the measured `moves_reversal_invalidation` vector; M9 makes `short_out_of_value(2365.0)` carried, failing `tests/ai/test_mech_directive.py:818`; M10 fails the length and set asserts at `tests/ai/test_specialist_registry.py:37-38`. M10 mutates the constant its test names; the live seam for the mechanical panel is `CLASSIFIERS`, which is M11, so N5 matters more than it looks.

Deletion list and edits:

**N7. Comments that go false and are in no step's edit list.** C1's grep on `volume_profile` can't find them, because none holds the word.
- `src/booksmart/ai/specialists/registry.py:1` ("the canonical 7-key roster") and `:9` ("so the roster is 7 keys"). The plan names `:26` and `:41` only.
- `src/booksmart/ai/mech_directive.py:143-144` ("after the capped dimension loop, so it never takes one of the five slots"): false once D-4 removes the cap.
- `src/booksmart/ai/mech_directive.py:479` ("alone among the six dimensions").
- `tests/ai/test_wp4_prompt_byte_identity.py:9` ("the six token-substituted specialist files"): five after C7.
*Change:* add the four sites to C7 (and `:143-144` to C5, where the cap goes).

**N8. `test_realistic_text_parses_then_fuses_end_to_end` (`tests/ai/test_fusion_alignment.py:291-319`) is deleted whole, and only its second leg depends on the specialist.** Its docstring says it is the one test that threads real parser output into fusion. With the `volume_profile` leg and the `:316` assert removed, the liquidity leg still pins a parsed level reaching `fuse_panel` and scoring 1.0.
*Change, if wanted:* in C3 keep the test with the liquidity leg alone and keep `_emission`. **This one alters the test deletion list, in the direction of deleting less, so it goes back to the operator.** As written the plan is not wrong; it loses coverage it didn't have to.

Counts and regression set:

**N9. Phase 2 step 7 removes two more test cases, and no count in the plan says so.** `tests/ai/test_skill_dimension_ledger.py:131` globs `skills/specialists/*.md` and parametrizes two tests per file (`:153`, `:166`). After `git rm`, the regression set is 1371 and the full suite 9169 (analytic, from the glob). Nothing breaks; the next task's baseline is off by two.
*Change:* one sentence in step 8, and add that file to step 8's host run.

**N10. Four files that call `fuse_panel` or build a `FusionPanel` are outside the 36-file set**, so only the caller's gate 1 sees them: `tests/ai/test_candles_vote.py`, `tests/ai/test_fusion_emerging_logging.py`, `tests/ai/test_mech_directive_flow_seam.py`, `tests/ai/test_prompt_dimensions_directive.py`. None passes `level_grid`, so none should move (analytic, by grep).
*Change:* add them to the set, or to C3's verify line. The 1425 baseline then needs re-measuring.

The other counts re-derive from the plan's own lists (analytic): C2 23 collected; C3 16 + 15 = 31 and 1417; C4 167 with three failing and 1422 in the set; C5 34 + 167 = 201 and 1418; C7 minus 45 (25 + 1 + 1 + 2 + 6 + 10) gives 1373; full suite 9223 - 9 + 5 - 4 - 45 + 1 = 9171.

Implementer-facing:

**N11. C4 (plan `:267`) leaves the bias and role of tests 2 and 3 to the implementer.** There's no need. **Measured:** the plan's own values give `REVERSAL_TOP` with `PRICE_CLOSE:ABOVE@2364.00` and `REVERSAL_BOTTOM` with `PRICE_CLOSE:BELOW@2324.00`.
*Change:* strike "are the implementer's to set as long as" and state the values as fixed.

Phase 2:

**N12. Two gaps in the deploy steps.**
- Step 1 (plan `:338`) hands `docker inspect` the service names. The containers are `booksmart-booksmart-1`, `booksmart-booksmart-es-1`, `booksmart-booksmart-nq-1` (measured 12:44Z).
- There is no step that derives what else the rebuild ships. Today it is clean: the image dates from 2026-10-05T00:46:58Z and the only image-path file changed since is `scripts/replay_value_area_acceptance.py` (23 commits, one file). The profile repair has a go as well; if it merges first, step 6's before-and-after reading of R6 and R8 rates is no longer about this change alone.
*Change:* name the containers in step 1, and add the `AGENTS.md` derivation (image stamp, Dockerfile paths, `git log --since`) before step 4 with "stop if anything under `src/booksmart/ai` or `src/booksmart/signals` is in the list besides this range".

## Refuted (kept, with the reason)

- **R1. A reader outside the table still reaches the finding.** Refuted. Every `volume_profile` mention in `mech_inputs.py`, `bias_tracker.py`, `telegram/formatters.py`, `websocket/history_api.py`, `serializers.py`, `hello.py` and `dimension_ledger.py` reads the raw profile section of the context or is a comment; `orchestrator.py` and `signals/repository.py` hold none. The plan's C2 grep run on HEAD hits only files in the table.
- **R2. A script calls a deleted symbol (C2 excludes `scripts`).** Refuted: `git grep` over `scripts` and `tasks/*.py` finds only `SynthParams(level_grid=...)` in `scripts/replay_mech_directive.py:313`, which stays.
- **R3. A file on the `config/` or `skills/` mounts names the specialist, so an image and its payload can disagree.** Refuted. The three templates carry only the indicator's `volume_profile:` section and the D-11 comment; no profile, template or `ai.skills` block lists specialists; `{{vp_grid}}` is read only by `skills/specialists/volume_profile.md:16`; `{{vp_product}}` stays in `prompt_builder.py` for `svi.md` and `liquidity.md`.
- **R4. Phase 2's order can crash-loop a product.** Refuted. Phase 1 changes nothing on either mount, so both images work against the payload through step 6. The new image raises `KeyError` at `registry.py:83` before opening any file for a key outside the roster, so it can't ask for the deleted file; the old image never opens it on the mechanical path (P1 re-measured). Step 9 restores the file before a rollback. The prior incident in `tasks/lessons.md:3594-3606` was the opposite order.
- **R5. The deploy's before-and-after is confounded by other commits.** Refuted for today (see N12); kept as a gap in the steps.
- **R6. C6 says "asserts only" but deletes the `_SAMPLE` entry, an arrange edit.** Refuted as a defect: the plan's verify line already names the resulting failures, and "the two `SPECIALISTS`-parametrized tests" is right (`tests/ai/test_specialist_contract.py:63`, `:81` read `_SAMPLE`; `:175` doesn't).
- **R7. C3 orphans `pytest` and `parse_finding` in `test_fusion_alignment.py` without saying so.** Refuted: the step says "any import the deletions orphan", and ruff's F401 catches a miss. (Moot for `parse_finding` and `pytest` if N8 is taken.)
- **R8. The count arithmetic is wrong.** Refuted; it re-derives.
- **R9. The plan's line numbers have drifted.** Refuted by the diff above.

## What the plan gets right

The deletion table is complete against its own checks. The commit order is justified and correct (D-8: the `ALL_STATES` import at `tests/ai/test_mech_evidence.py:26` would raise if the enum left before the evidence key). The phase 2 order is the safe one. The C4 vectors are the right seam for D-3: the test compares whole directives, so it doesn't name the line it guards. Keeping the golden and `GRID` frozen, with two inputs that still carry the stray finding, is the right oracle. Don't rewrite any of these.

## Open questions

- P21 (no constraint on the key or the row count) and the four SQL statements in phase 2 step 3: not run, by the host rule. Table and column names match `src/booksmart/core/booksmart_data_models.py:200-339`; `rules_fired` is `Text` (`:321`), so `rules_fired::text like` works.
- P27: `PanelNow.tsx:81` does hold `no reading` and `specialistCycle.ts:32`, `:41` hold the card and the timeline row, but I did not trace the render path for a cycle with no row.
- Whether the implementer's worktree gets `skills/` as a real directory or shares the mount is not stated; it doesn't matter while N1's rule holds.

## What I verified

| what | how | result |
|---|---|---|
| shell | `git rev-parse HEAD`, repeated | `09f881f2...` each time |
| drift | `git diff --stat 91e011f3 09f881f2 -- src tests config skills scripts frontend` | 25 frontend files only |
| P1, P19 | `docker inspect`, four flag names and the two mounts, 12:44Z | as the plan says, on all three; containers created 06:06:57Z |
| P2, P3, P4, P7 to P10, P16 to P18, P22 to P25 | `Read` of the cited lines at HEAD | hold |
| P11 to P14 | one read-only script through the test module's own `synth` and case builders, 12:41Z | WAIT against STRONG, 15 fields; `SVI_REGIME:TRENDING_LONG` against `PRICE_CLOSE:ABOVE@2370.00`; `digest_text` only; the two liquidity strings; `GRID` has 23 cases, 2 carrying the key |
| P20, P24, mounts | `git grep` over `config skills` | hold |
| P28 | `Grep` of `scripts/eval_specialists.py` | no roster read, no skill file read |
| M8, M11 | in-memory simulation in the same script | both raise `KeyError` |
| rebuild contents | image stamp and `git log --since` on the Dockerfile's paths | one script |

Not checked: P5, P6, P29, P30 (the planner's scripts and the 1425 run were not repeated; no pytest run was made in this review), P15, P21, P26, P32, and the 9223 baseline. The script was a scratch file outside the tree and is deleted; `git status --short -- src tests config skills scripts` is empty.
