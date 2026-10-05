# Code review: volume-profile roster removal, round one

- **STATUS:** complete
- **LAST UPDATED:** 2026-10-05 22:57 UTC (pasted from `(Get-Date).ToUniversalTime()`)
- **TOOLS:** `PowerShell` and `Bash` both live. `git rev-parse HEAD` printed a 40-character sha at the start and before the last run. Every mutant below marked *applied* was applied in `D:\bs-worktrees\bs-vp-roster`, run, and reverted; the diff stat while mutated and the empty status after the revert were printed each time.
- **RANGE:** `decc8d77..3ffe87d8` (eight commits, branch `vp-roster-removal`). All `file:line` citations are against `3ffe87d82e8b20d6b8774093585d362165c27c80`, except citations into the deleted test file, which are against `decc8d77`.
- **DONE:** brief, plan lines 12 to 120, implementer report, the full source and test diff of the range, nine applied mutants, the two unplanned deletions, the loader check against the mounts.
- **NEXT:** nothing. The caller adjudicates.
- **Reviewer:** `opus-code-reviewer`, one leg. No fixes applied, nothing committed. Worktree status at the end: empty.

## Verdict

No blocker. The "no signal changes" claim holds on the live path; the mechanism and the unchanged oracle both show it. Two majors, both about tests: the deletion of the whole classifier test file took five tests of surviving behaviour with it, and the new "a profile finding changes nothing" test covers three vectors and lets two re-read mutants through.

## Findings

| # | Rank | Finding | Evidence |
|---|---|---|---|
| F1 | major | The deleted file carried five tests of code that survives, and nothing replaces them. A shipped ES or NQ template can now turn the developing value area off with every test green. | applied (T1, T2) |
| F2 | major | Deliverable 3 ("no rule reads a profile finding") is pinned on three vectors. A re-read on the upside of R8, or on the bottom-reversal invalidation, survives. | applied (X1, X2) |
| F3 | minor | The digest's roster filter on the per-key counts isn't pinned for a retired key. Pre-existing, but D-9 now relies on it. | applied (R2) |

### F1 (major): five tests of surviving behaviour were deleted with the classifier's file

The plan listed `tests/ai/test_mech_dimensions_volume_profile.py` for deletion as "the whole file". At `decc8d77` that file held 25 tests, and five of them never touched the classifier:

| Test at `decc8d77` | What it guards | Still pinned at the tip? |
|---|---|---|
| `test_the_shipped_default_enables_the_developing_window` (:83) | the `VolumeProfileConfig` default | partly: `tests/test_config_env_aliases.py:98` and the GC golden |
| `test_every_shipped_product_template_enables_it` (:96 to :112) | `developing_va_enabled is True` in gc-default, es-draft, nq-draft | GC only, through `tests/fixtures/golden_config_gc.json:316,530`. ES and NQ: no |
| `test_the_runtime_templates_cover_all_three_products` (:115) | the parametrization above can't go vacuous | no |
| `test_the_real_tracker_returns_an_all_none_developing_window` (:122) | real tracker, flag off, public `get_state` fields are None | no; `tests/indicators/test_volume_profile_tracker.py:751` asserts on private `_developing_slices` |
| `test_the_developing_window_is_reachable_when_the_flag_is_on` (:146) | real tracker, flag on, the fields populate | no behavioural equivalent found |

The flag is read at `src/booksmart/indicators/volume_profile/tracker.py:440` and `:527`, and the developing fields feed signal construction, so this is the live geometry path, which the plan's anti-goals fence off from this change.

Mutants, both **applied**: `config/templates/es-draft.yaml:83` and `config/templates/nq-draft.yaml:83` set to `developing_va_enabled: false` in the worktree (not the live mount, which is the main tree).

```
=== T1  config/templates/es-draft.yaml | 2 +-    574 passed, 2 warnings in 6.91s   pytest exit 0
=== T2  config/templates/nq-draft.yaml | 2 +-    574 passed, 2 warnings in 7.05s   pytest exit 0
```

Scope of that result: 19 files, every test file that mentions the flag, a template loader, or the golden config. It isn't the full suite. A grep of `tests` for `developing_va_enabled` at the tip returns only `test_config_env_aliases.py:98`, the GC golden, `test_volume_profile_tracker.py:720,747` and a docstring in `test_specialist_assembler.py:263`, so no other file can see the value. That the deleted test would have killed T1 and T2 is **analytic**: it can't be run at the tip because the file imports the deleted classifier.

I think the plan is the defect here as much as the code: it named the file without noting what else lived in it. The implementer followed it.

Fix in one line: restore those five tests, unchanged apart from imports, in `tests/indicators/` (or a config test file).

### F2 (major): the "changes no field" test lets a partial re-read through

`test_a_volume_profile_finding_changes_no_field_of_the_directive` (`tests/ai/test_mech_directive.py`, about :1766 to :1848) crosses three inputs with one finding each: `wait_r8` with LONG CONTINUATION, `reversal_top` with NEUTRAL REVERSAL at 2370.0, `continuation_up` with NEUTRAL BALANCE. `wait_r8()` has price 2325 under VAL 2340, so R8 is exercised on the downside only, and no vector puts a profile level below price on a bottom reversal.

Both mutants **applied**, over the 39-file set (the 35-file regression set plus the four `fuse_panel` callers), baseline `1402 passed`:

| id | Mutant | Result |
|---|---|---|
| X2 | R8 at `mech_directive.py:668-682` regains the finding escape on the upside only (`price > vah` and a CONTINUATION profile finding) | **survived**, `1402 passed` |
| X1 | `_select_invalidation` REVERSAL_BOTTOM (about `:990-998`) takes the lower of the liquidity level and a profile finding's level; the mirror of the plan's M7, which covered the top only | **survived**, `1402 passed` |
| X3 | R8 regains the full escape, spelled differently from the implementer's M4 | killed by `...changes_no_field_of_the_directive[lifts_r8]`, `1 failed, 1401 passed` |

So the answer to the brief's question is: **"no rule reads a profile finding" is pinned by behaviour on three vectors, and not as a general property.** The deleted `test_r8_is_the_only_rule_that_reads_the_volume_profile_state` was a source-count assertion, a change detector, and deleting it was right; but it was the only thing that caught *any* re-read, and its behavioural replacement is narrower than the claim.

Cost if it ships: nothing today, because no producer emits the finding. It matters on the day someone puts a finding back in the panel dict, which is the case these tests exist for.

Fix in one line: parametrize the test over every `GRID` case constructor crossed with the three states and a level on each side of price, or at least add an upside-excursion R8 vector and a `reversal_bottom` vector carrying a profile level below price.

### F3 (minor): the digest's per-key roster filter is unpinned for a retired key

`src/booksmart/signals/repository.py:1138` filters the findings scan with `specialist_key.in_(SPECIALISTS)`. D-9 relies on it to keep stored `volume_profile` rows out of the digest's 24-hour counts after the deploy. Mutant R2, **applied**, dropped that one line: `1402 passed`. `tests/ai/test_specialist_digest.py:304-309` does seed a retired key, but on a row with no instrument, so it pins the sibling filter at `:1205` (`excluded_findings`) and not this one.

Pre-existing gap, not introduced by the range; the range raised its importance. Fix in one line: seed one retired-key row *with* an instrument in that test and assert `findings_total` doesn't move.

## Mutants that were killed

All **applied**, same 39-file set.

| id | Mutant | Killed by |
|---|---|---|
| F1m | a stray profile finding adds to the side tally in `fuse_panel` without touching `dim_votes` | 10 failures: `test_volume_profile_is_not_a_counted_dimension` (`5.0 == 4.0`, `test_fusion_alignment.py:90`), three more in that file, six in `test_directive_validation.py:45` |
| F2m | a co-located pair raises `shared_level_weight` inline | `test_a_stray_volume_profile_finding_reports_no_shared_level` (`test_fusion_alignment.py:65`) |
| R1 | parity `total=7` at `mech_inputs.py:389-395` | four failures in `test_mech_directive_wiring.py` (:779, :911 twice, :988) |

The kept "stray finding can't vote" tests can fail, and do, on their own assertions.

## Refuted suspicions

| Suspicion | What I checked | Result |
|---|---|---|
| R8 is less permissive after the removal, so a live WAIT appears where there was none | `_fstate` returns None for an absent or degraded finding (`mech_directive.py:419-428`), and the live finding was always degraded | the deleted clause was always true live; **analytic**, plus the unchanged oracle below |
| The oracle moved | `git diff --stat decc8d77..3ffe87d8 -- tests/fixtures src/booksmart/indicators config skills frontend alembic src/booksmart/core src/booksmart/websocket src/booksmart/signals src/booksmart/telegram` | printed nothing; the `test_mech_directive.py` diff is one docstring plus appended tests, so `GRID` is unchanged |
| The invalidation level moved | `_flevel` gave None for the degraded finding and `_defer` sets no level | unchanged live; **analytic** |
| Removing the five-line digest cap changes the brief | `_EVIDENCE_ORDER` (`:31`) has five keys; before, the sixth was always degraded | equivalent live; **analytic** |
| `shared_level_weight` changes in stored rows | the old function returned 1.0 for a degraded finding; the field default is 1.0 (`fusion.py:173`) and is still written at `repository.py:735` | unchanged |
| A reader of the roster's length, an index, or a literal 7 was missed | Grep of `src/booksmart/ai`, `signals`, `websocket` for `\b(7|seven)\b`, the roster names and `.findings` | none found; gauges and persistence iterate the panel dict; `history_api.py:715-757` enumerates no keys |
| The new image breaks on the unchanged mounts | `config/` holds no roster (the `volume_profile:` section is the indicator config); no `glob`, `iterdir` or `listdir` over `skills/`; `load_specialist_prompt` opens only keys in `SPECIALISTS` | `skills/specialists/volume_profile.md` is never opened, so its unresolved `{{vp_grid}}` can't raise. No container was run, by the brief |
| `test_the_co_location_weight_is_unchanged_by_deferring` (deleted in `9028a0da`) guarded something that survives | it tested a function the range deletes | nothing left to pin |
| New tests assert on private state | read every added assert | all go through return values, and the messages name expected and found |

## Not checked

- The full suite; the brief forbade it. Survivor results are scoped to the files named.
- Anything in a container or the database.
- The D635 row's wording against what shipped: the row exists at `docs/work-inventory.md:597`, and I didn't read it line by line.
