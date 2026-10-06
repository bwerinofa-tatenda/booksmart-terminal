# Phase 1 report: volume_profile roster removal

```
STATUS: phase 1 complete; C1 to C7 committed, all 12 mutations killed on an assert, report is commit 8
LAST UPDATED: 2026-10-05 22:41 UTC
DONE: C1 e83c4682 test(ai): move examples off the volume_profile key
      C2 1be72146 test(fusion): pin the shared level weight at 1.0
      C3 9028a0da fix(fusion): drop the shared level computation
      C4 6eadba36 test(directive): pin that a profile finding is unread
      C5 001bcec0 fix(directive): stop reading the profile finding
      C6 a18f5338 test(ai): state the specialist roster as six keys
      C7 5e5bdefb fix(ai): remove the volume_profile specialist
NEXT: the dispatching session runs the gates (full pytest, ruff over src scripts tests), then merges; phase 2 (deploy, delete skills/specialists/volume_profile.md) waits for the operator's go
      Final tree check: `git status --short -- src tests` prints nothing; regression set (35 files) `1374 passed in 20.83s`.
OPEN: (1) C3 also touched tests/ai/test_mech_dimensions_volume_profile.py (see below).
      (2) C5 also touched the same file, deleting one more test (see below).
      (3) A comment at src/booksmart/indicators/volume_profile/config.py:45 names classify_volume_profile; not touched.
      (4) M8 on the final tree needs all three _EVIDENCE_SENTENCE rows (see the M8 and M12 rows); not a defect.
```

## Baselines (base decc8d77, 2026-10-05 22:16 UTC, deploy-process count 0)

- Regression set (36 files): `1425 passed in 26.29s`
- Four-file `fuse_panel` command: `28 passed in 3.25s` (the recorded baseline; checked after C3 and C7)

## Per step

### C1 e83c4682
- Regression set: `1425 passed in 22.80s` (expected 1425)
- `git diff --stat HEAD~1 -- src`: printed nothing
- ruff on the 7 changed files: `All checks passed!`

### C2 1be72146 (red)
- `tests/ai/test_fusion_alignment.py`: `1 failed, 22 passed` (expected 1 failed, 22 passed)
- Failure message: `AssertionError: shared_level_weight was 1.5, expected 1.0: the volume_profile specialist is removed, so the co-located pair (volume_profile at 2350.5, liquidity at 2350.0) must not raise the weight`
- Regression set: `1 failed, 1425 passed` (expected the same)

### C3 9028a0da (green)
- `tests/ai/test_fusion_alignment.py tests/test_wp10_fix_c_esnq.py`: `32 passed` (expected 32)
- Regression set: `1417 passed in 22.58s` (plan said 1418; see OPEN 1)
- Four-file command: `28 passed` (equals the baseline)
- `git grep -n -E "fuse_shared_level|_SHARED_LEVEL_GRID" -- src tests`: printed nothing
- ruff on the 6 changed files: `All checks passed!`

OPEN 1. `tests/ai/test_mech_dimensions_volume_profile.py` imports `fuse_shared_level` at line 34 and calls it in
`test_the_co_location_weight_is_unchanged_by_deferring`. The plan's C3 list doesn't name this file (C7 deletes it
whole), so without an edit the whole 25-test file fails at import in C3 and C5. I dropped the import and deleted
that one test in C3. Effect: the C3 count is 1417, one below the plan's 1418, and every count up to C7 reads one
below the plan's; the C7 count should still come out at 1374 because that file then holds 24 tests, not 25.

### C4 6eadba36 (red)
- `tests/ai/test_mech_directive.py`: `3 failed, 164 passed` (expected the same)
- Failing ids and what each lists (UTC 2026-10-05 22:23):
  - `[lifts_r8]`: differing fields include `conviction` ('WAIT', 'STRONG'), `regime`, `rules_fired` (R8 in the without run), and the rest of the directive
  - `[moves_reversal_invalidation]`: `['alt1_activation', 'digest_text', 'directive_block', 'invalidation']`; invalidation ('SVI_REGIME:TRENDING_LONG', 'PRICE_CLOSE:ABOVE@2370.00')
  - `[adds_an_evidence_line]`: `['digest_text']` only
- Both liquidity-level tests pass on arrival with the fixed values; no value was changed
- Regression set: `3 failed, 1419 passed` (plan 1420; the one-below offset of OPEN 1)

### C5 001bcec0 (green)
- `tests/ai/test_mech_directive.py tests/ai/test_mech_evidence.py`: `201 passed` (expected 201)
- `-k golden` on `test_mech_directive.py`: 23 passed; `tests/fixtures` untouched
- Regression set: `1417 passed` (plan 1419; one-below offset of OPEN 1, and one more from OPEN 2)
- Four-file command: `28 passed` (equals the baseline)
- Both C10 greps print nothing
- ruff on the changed files: `All checks passed!`

OPEN 2. `tests/ai/test_mech_dimensions_volume_profile.py::test_r8_is_the_only_rule_that_reads_the_volume_profile_state`
counted the source for `_fstate(vp)`, which C5 removes, and failed with `assert 0 == 1`. The plan doesn't name it in
C5 (C7 deletes the file whole), so I deleted that one test in C5. The C7 count should still come out at 1374 only
if the plan counted the file as already reduced; I will report the measured C7 count against the plan's.

### C6 a18f5338 (red)
- Regression set: `18 failed, 1399 passed` (1417 collected; the plan's 1419 less the two tests deleted under OPEN 1 and 2). No failure outside the six files.
- Failing ids and the old roster each shows:
  - `test_specialist_registry.py::test_exactly_six_keys` (`assert 7 == 6`), `::test_each_prompt_emits_its_own_label_uniquely` (`assert 7 == 6`)
  - `test_specialist_scenarios_coverage.py::test_roster_has_six_keys_with_enum_and_defer_state` (`expected 6 specialist keys, got 7`)
  - `test_mech_bias_cycle.py::test_the_mech_panel_carries_all_six_keys_on_an_empty_ctx` (set still holds volume_profile), `::test_the_mech_panel_reports_zero_paid_calls`, `::test_a_raising_ladder_read_degrades_to_an_empty_ladder`, `::test_specialists_off_but_mech_on_builds_a_panel_without_the_llm` (each `assert 7 == 6`), `::test_every_key_is_no_call_even_the_ones_that_answered` (`calls + cache hits + no-calls must account for every key`)
  - `test_mech_directive_wiring.py::test_parity_scores_state_and_degraded_as_a_pair` (`parity 0/7`), `::test_the_dark_modes_measure_without_swapping[llm]` and `[shadow]` (`total=7`), `::test_the_measurement_survives_a_quiet_log_level` (`7 == 6`)
  - `test_specialist_digest.py::test_digest_text_summarises_seeded_findings`, `::test_digest_counts_only_its_own_product`, `::test_digest_excludes_unattributable_rows` (`findings: 7 ... G1 well-formed: 85.7%`)
  - `test_specialist_contract.py::test_sample_covers_every_key` (set still holds volume_profile), `::test_well_formed_parse_per_key[volume_profile]` and `::test_state_in_enum[volume_profile]` (`KeyError: 'volume_profile'` on the removed `_SAMPLE` entry; this is the plan's own named failure)
- ruff on the six files: `All checks passed!`

### C7 5e5bdefb (green)
- Regression set, 35 files (without the deleted volume_profile file): `1374 passed in 21.32s` (plan 1374; the two earlier one-below offsets cancel because the plan's deleted 25-test file here is already 23 tests)
- Four-file command: `28 passed in 2.59s` (equals the baseline)
- `git grep -n "volume_profile"` over registry, contract, runtime, mech_dimensions, mech_directive: printed nothing
- `git grep -n -E "fuse_shared_level|_SHARED_LEVEL_GRID|classify_volume_profile|_DEVELOPING_VA_FIELDS|PriceChainAdapter|HedgingRegimeAdapter|developing_va_(disabled|unimplemented)|vp_grid" -- src tests ':!src/booksmart/indicators'`: printed nothing
- `python -c` roster check: `6 6 True`
- ruff on the 13 changed files: `All checks passed!`
- Not touched, because the brief forbids `src/booksmart/indicators/`: a comment at `indicators/volume_profile/config.py:45` still names `classify_volume_profile`. The plan's second grep excludes that path. See OPEN 3.

## Mutations

| id | what changed | failing test id | first line of failure | restore check |
|---|---|---|---|---|
| M1 | `fuse_panel` passes `shared_level_weight=1.5` to `FusionPanel` (fusion.py, diff 1 insertion) | `tests/ai/test_fusion_alignment.py::test_a_stray_volume_profile_finding_reports_no_shared_level` | `AssertionError: shared_level_weight was 1.5, expected 1.0: the volume_profile specialist is removed, ...` | `git status --short -- src tests` printed nothing; `1 failed, 16 passed` while mutated |
| M2 | `"volume_profile": "VOLUME-PROFILE"` added to `_DIM_OF_KEY` (fusion.py, diff 1 insertion) | `tests/ai/test_fusion_alignment.py::test_volume_profile_is_not_a_counted_dimension` (5 others in the file also fail) | `AssertionError: assert 'VOLUME-PROFILE' not in {'BOOK-LIQUIDITY': DimVote(...` | `git status --short -- src tests` printed nothing; `6 failed, 11 passed` while mutated |
| M3 | `r8_raw = False` in `synthesize_directive` (mech_directive.py, 1 line) | `tests/ai/test_mech_directive.py::test_r8_fires_and_absent_when_inside_value` (8 others fail, incl. `test_july8_reversal_bottom_vector` and golden `reversal_bottom`, `wait_r8`) | `AssertionError: assert 'STRONG' == 'WAIT'` at `test_mech_directive.py:752` | `git status --short -- src tests` printed nothing; `9 failed` while mutated |
| M4 | R8 condition regains `and _fstate(findings.get("volume_profile")) != "CONTINUATION"` | `tests/ai/test_mech_directive.py::test_a_volume_profile_finding_changes_no_field_of_the_directive[lifts_r8]` | `AssertionError: a volume_profile finding changed the directive; differing fields [...conviction...]` | printed nothing; `1 failed, 166 passed` while mutated |
| M5 | REVERSAL_TOP branch of `_select_invalidation` made `if False and ...` | `tests/ai/test_mech_directive.py::test_reversal_top_invalidates_above_the_liquidity_level` | `AssertionError: ... SVI_REGIME:TRENDING_LONG` | printed nothing |
| M6 | REVERSAL_BOTTOM branch made `if False and ...` | `tests/ai/test_mech_directive.py::test_reversal_bottom_invalidates_below_the_liquidity_level` | `AssertionError: ... SVI_REGIME:TRENDING_SHORT` | printed nothing (first attempt had an empty diff, `167 passed`; the Edit was refused after a checkout, so I re-Read, re-applied and re-ran) |
| M7 | `vp_level=_flevel(findings.get("volume_profile"))` re-threaded into `_select_invalidation` | `tests/ai/test_mech_directive.py::test_a_volume_profile_finding_changes_no_field_of_the_directive[moves_reversal_invalidation]` | `differing fields ['alt1_activation','digest_text','directive_block','invalidation']` | printed nothing |
| M8 | `volume_profile` back in `_EVIDENCE_ORDER` and `_EVIDENCE_LABEL`, plus one `_EVIDENCE_SENTENCE` row (3 insertions) | `tests/ai/test_mech_directive.py::test_a_volume_profile_finding_changes_no_field_of_the_directive[adds_an_evidence_line]` (the other two params also fail on `digest_text`) | `AssertionError: a volume_profile finding changed the directive; differing fields ['digest_text']` at `test_mech_directive.py:1809` | printed nothing; `3 failed, 164 passed` while mutated |
| M9 | `_TREND_UP` and `_TREND_DOWN` swapped in `r8_trend_carries` (1 line) | `tests/ai/test_mech_directive.py::test_r8_still_vetoes_an_excursion_the_trend_opposes` (2 others also fail) | `AssertionError: assert 'STRONG' == 'WAIT'` at `test_mech_directive.py:815` | printed nothing; `3 failed, 164 passed` while mutated |
| M10 | `"volume_profile"` added back to `SPECIALISTS` (registry.py, 1 insertion) | `tests/ai/test_specialist_registry.py::test_exactly_six_keys` (`test_each_prompt_emits_its_own_label_uniquely` also fails, on a `ValueError: unresolved skill token(s) ['vp_grid']` from loading the still-present skill file, which is not counted) | `AssertionError: assert 7 == 6` at `test_specialist_registry.py:36` | printed nothing; `2 failed, 6 passed` while mutated |
| M11 | `"volume_profile": classify_options` added to `CLASSIFIERS`, plus the `STATE_ENUMS` and `DEFER_STATE` entries (mech_dimensions.py 1 insertion, contract.py 2) | `tests/ai/test_mech_bias_cycle.py::test_the_mech_panel_carries_all_six_keys_on_an_empty_ctx` (4 others in the file also fail on a `7 == 6` count) | `AssertionError: assert {'candles', '...', 'svi', ...} == {'candles', '...tions', 'svi'}` at `test_mech_bias_cycle.py:100`, the six-key set assert | printed nothing for both files; `5 failed, 3 passed` while mutated |

### M12: M1 to M9 re-run on the final tree (after C7, HEAD 5e5bdefb)

Each one was applied, the diff stat named the file, the named test was run, and the restore check printed nothing.

| id | named test | first line of its failure, on the final tree | result |
|---|---|---|---|
| M1 | `test_fusion_alignment.py::test_a_stray_volume_profile_finding_reports_no_shared_level` | `AssertionError: shared_level_weight was 1.5, expected 1.0: ...` at `:65` | killed; `1 failed, 16 passed` |
| M2 | `test_fusion_alignment.py::test_volume_profile_is_not_a_counted_dimension` | `AssertionError: assert 'VOLUME-PROFILE' not in {...` at `:89` | killed; `6 failed, 11 passed` |
| M3 | `test_mech_directive.py::test_r8_fires_and_absent_when_inside_value` | `AssertionError: assert 'STRONG' == 'WAIT'` at `:752` | killed; `9 failed, 158 passed` |
| M4 | `test_mech_directive.py::test_a_volume_profile_finding_changes_no_field_of_the_directive[lifts_r8]` | `AssertionError: a volume_profile finding changed the directive; differing fields ['alt1_activation', ..., 'conviction', ...]` at `:1809` | killed; `1 failed, 166 passed` |
| M5 | `test_mech_directive.py::test_reversal_top_invalidates_above_the_liquidity_level` | `AssertionError: SVI_REGIME:TRENDING_LONG` at `:1830` | killed; `1 failed, 166 passed` |
| M6 | `test_mech_directive.py::test_reversal_bottom_invalidates_below_the_liquidity_level` | `AssertionError: SVI_REGIME:TRENDING_SHORT` at `:1848` | killed; `1 failed, 166 passed` |
| M7 | `test_mech_directive.py::test_a_volume_profile_finding_changes_no_field_of_the_directive[moves_reversal_invalidation]` | `differing fields ['alt1_activation', 'digest_text', 'directive_block', 'invalidation']` at `:1809` | killed; `1 failed, 166 passed` |
| M8 | `test_mech_directive.py::test_a_volume_profile_finding_changes_no_field_of_the_directive[adds_an_evidence_line]` | `differing fields ['digest_text']` at `:1809` | killed; `3 failed, 164 passed` |
| M9 | `test_mech_directive.py::test_r8_still_vetoes_an_excursion_the_trend_opposes` | `AssertionError: assert 'STRONG' == 'WAIT'` at `:815` | killed; `3 failed, 164 passed` |

M8 on the final tree. My first try added one `_EVIDENCE_SENTENCE` row (`volume_profile`, `BALANCE`). On this tree C7 has removed `DEFER_STATE["volume_profile"]`, so the evidence lookup's fallback raised `KeyError: 'volume_profile'` in 15 other tests, and the named test still failed on its own assert (`['digest_text']`). I re-ran it with all three rows (`CONTINUATION`, `REVERSAL`, `BALANCE`), as the plan's deletion table lists them, and the run above has no exception: exactly the three parametrized cases of the named test fail, each on `digest_text`. The sentence texts in the mutant are throwaway.

Mutation totals: 12 rows (M1 to M11, plus M12 as nine re-runs). No mutant survived and none was killed only by an exception.

Not run by me, because they belong to the dispatching session: the full test suite, `python -m ruff check --no-cache src scripts tests`, `npx tsc -b`, any docker command.
