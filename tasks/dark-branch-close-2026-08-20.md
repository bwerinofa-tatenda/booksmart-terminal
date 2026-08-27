# Dark-branch close: UOA interpretation + construction gate rows

**STATUS:** COMPLETE
**LAST UPDATED:** 2026-08-20

## DONE

- `c13743d` red test pinning the BOM read in the complexity pair.
- `c0448ee` fix: both tools read source as `utf-8-sig`. Recorded as **D304**.
- Full-suite coverage measurement (6,090 tests, 11m28s) over `ai/prompt_builder.py`,
  `ai/mech_directive.py` and `signals/emission.py`. This is the baseline every dark
  count below is measured against, and it means "dark" is *no test in the repo*
  rather than *none of the tests I happened to name*.

| Module | Coverage | Branches | Dark |
|---|---:|---:|---:|
| `ai/prompt_builder.py` | 86.9% | 384 | 71 |
| `ai/mech_directive.py` | 96.1% | 206 | 13 |
| `signals/emission.py` | 94.0% | 128 | 11 |

- `tests/ai/test_uoa_interpretation.py`, 14 tests, covering
  `PromptBuilder._extract_uoa_interpretation` (was 18 dark of 18 arms - the only
  zero-coverage function on a live prompt path).
- `tests/signals/test_construction_gate_rows.py`, 19 tests, covering
  `_construction_gate_rows` (was 9 dark of 24 arms).
- `tests/signals/test_emission_decision.py`, 2 tests appended to the house file, closing
  the last two dark arms the re-measurement exposed elsewhere in `emission.py`:
  `_geometry_fails`'s SHORT non-monotone arm (the LONG mirror at
  `test_h4_targets_not_monotone` was the only one ever written) and `decide_emission`'s
  counterfactual floor check. That second one is the case the counterfactual exists to
  record and the hardest to read off the gate table, because the table is all PASS: a
  marginal signal emits on its behavioral net of 4.0 while the same signal scored with
  P3/P4 folded in lands at 2.0, under the 2.5 floor, and would not have.
- Mutation pass, **25 of 25 killed, no survivors**. `git status --porcelain src/` clean
  afterwards, so every mutant was reverted. Driver and the full table are below.
- `python -m ruff check src scripts tests` returned `All checks passed!`
- Final full suite: **6,099 passed, 27 skipped, 0 failed** in 9m35s. The
  `test_book_reseed` failure the baseline run carried did not recur, in either of the two
  full runs since. Left as a flake belonging to the other session, per OPEN below.

### Dark-branch delta

Both columns are full-suite measurements, so "dark" means no test in the repo takes the
arm, not none of the tests I happened to name.

| Module | Before | After | Dark before | Dark after | Delta |
|---|---:|---:|---:|---:|---:|
| `ai/prompt_builder.py` | 86.9% | **90.0%** | 71 | **54** | -17 |
| `signals/emission.py` | 94.0% | **100%** | 11 | **0** | -11 |
| `ai/mech_directive.py` | 96.1% | 96.1% | 13 | 13 | untouched |

| Function | Dark before | Dark after |
|---|---:|---:|
| `_construction_gate_rows` | 9 of 24 | **0** |
| `_extract_uoa_interpretation` | 18 of 18 | **1 of 18** (unreachable, see OPEN) |
| `_geometry_fails` | 1 of 12 | **0** |
| `decide_emission` | 1 of 72 | **0** |

### Mutation pass, 2026-08-20

| # | Mutation | Verdict |
|---|---|---|
| M1 | H6 FAIL cell to SKIPPED | KILLED |
| M2 | H6 reason not recorded | KILLED |
| M3 | H6 skip cell to PASS | KILLED |
| M4 | H6 skip row gains a reason | KILLED |
| M5 | H7 FAIL cell to PASS | KILLED |
| M6 | H7 drops `NO_VOID` from the clear set | KILLED |
| M7 | H7 skip token not preserved | KILLED |
| M8 | H8 FAIL cell to SKIPPED | KILLED |
| M9 | H8 skip cell to PASS | KILLED |
| M10 | H9 `SKIPPED` treated as a failure | KILLED |
| M11 | H9 reason hardcoded to one code | KILLED |
| M12 | H10 FAIL cell to SKIPPED | KILLED |
| M13 | H10 skip cell to PASS | KILLED |
| M14 | H5 row dropped from the mapping | KILLED |
| M15 | fallback floor disabled (`len(lines) < 0`) | KILLED |
| M16 | section closes on `### ` instead of `## ` | KILLED |
| M17 | every integration block separated, not just later ones | KILLED |
| M18 | integration blocks never separated | KILLED |
| M19 | blank lines inside a section dropped | KILLED |
| M20 | bullish anchor heading renamed | KILLED |
| M21 | principles anchor heading renamed | KILLED |
| M22 | SHORT monotone arm removed | KILLED |
| M23 | SHORT monotone comparison inverted | KILLED |
| M24 | counterfactual floor check removed | KILLED |
| M25 | counterfactual floor compares the behavioral net | KILLED |

⚠️ **M17 would have SURVIVED the test as first written**, and the reason is worth keeping.
`test_a_repeated_integration_anchor_is_separated` originally asserted
`out.split(label)[0].endswith("\n\n") is False`, which is true both when the first block
carries no separator and when it carries exactly one newline. So the assertion held under a
mutant that separates *every* block, including the first. It was replaced with
`assert out.startswith(_INTEGRATION)`, which pins the no-separator case directly. This is
`positive-control-can-be-the-defect` in a different dress: the arm asserting the *good*
path was the weak one, and only mutating it exposed that.

## NEXT

Nothing. The scope is closed and verified. What is left sits under OPEN and is either
unreachable by construction, out of this task's scope, or the operator's call.

`signals/emission.py` measured **100.0% covered, 128 branches, 0 dark** against the final
full-suite JSON, confirmed by running the reporter with `--min-dark 1`, which returned no
function at all.

Verification command for a cold reader:

```
PYTHONPATH=src python -m pytest tests/ai/test_uoa_interpretation.py \
    tests/signals/test_construction_gate_rows.py \
    tests/signals/test_emission_decision.py -q
```

To reproduce the measurement rather than the tests, run the suite under `--cov-branch` for
the module and hand the JSON to the reporter with `--reuse`:

```
PYTHONPATH=src python -m pytest tests -q --cov=booksmart.signals.emission --cov-branch \
    --cov-report=json:cov.json --cov-report=
python scripts/report_dark_branches.py src/booksmart/signals/emission.py --reuse cov.json \
    --min-dark 1 --context
```

## DECIDED

- **Assertions come from the spec, not the implementation.** For the gate rows that is
  `tasks/archetype-construction-build-sheet.md` lines 267 and 276-281. For the UOA
  extractor it is the shipped `skills/{gc,es,nq}/options_flow.md`, which is the actual
  production input, plus the function's own contract in its docstring.
  The `D — dark branches` row in `docs/work-inventory.md` records why: on the 2026-07-26
  run a test written from the code would have asserted the bug. That argument lived in
  `report_dark_branches.py`'s docstring until 2026-08-27, when D429 moved it to the row.
- **Red-before-green does not apply here.** Both targets are pure coverage of existing,
  unchanged behaviour, which AGENTS.md exempts ("changes with no behaviour to pin").
  `pin-the-defect` still binds in full, so every guard gets a mutation.
- **The iceberg package is NOT removed.** D62 already adjudicated exactly this during a
  dead-code sweep: *"Also left alone as product decisions, not cleanup: the dormant
  iceberg subsystem (built AND tested, never wired into main.py)"*. Removing it is a STOP
  condition (substantial implemented logic that is not mine) and would require a new
  `Dnnn` superseding D62. Measured cost if the operator ever rules for removal: 34 files /
  3,472 lines, plus `tests/test_iceberg.py` (9 tests, green), and it breaks
  `tests/fixtures/golden_config_gc.json`, which carries an `iceberg_config` block of 6
  fields built by `tests/test_config_golden_snapshot.py:230,286`.

## OPEN

- **One arm of `_extract_uoa_interpretation` is structurally unreachable and will stay dark
  forever.** `if line.strip() or lines:` (`prompt_builder.py:2442`) can never be False: every
  anchor branch appends its label to `lines` *before* setting `in_relevant_section = True`, so
  `lines` is non-empty by the time the capture branch can run. `or lines` is therefore always
  truthy and the guard is a no-op. Behaviour is correct either way, so this is not a defect and
  the code is not mine (AGENTS.md "mention it, do not delete it"). It is recorded here and in
  the test file's docstring so the next reader of the branch report does not spend the hour I
  would have. Removing the condition is a one-line simplification on a live prompt path and
  belongs to whoever next opens that function, not to this task.
- `_format_context_sections` (20 dark of 150) and the rest of `prompt_builder.py`'s 71 dark
  arms are NOT in this task's scope. Too large for one sitting; the UOA extractor is the
  entry point into that module.
- **Vale flags the progress-log field names, and it will flag every future one.**
  `python scripts/vale_changed.py` returns three `Google.Headings` alerts on this file, for
  `## DONE`, `## NEXT` and `## OPEN`, wanting sentence case. Those are not prose headings;
  they are the field names the operator's 2026-08-15 progress-log ruling specifies, and at
  least eight files under `tasks/` plus the gate reports under `docs/` already use them, so
  the collision is systemic rather than local to this file. Left as the ruling states them.
  Closing it means a tier C exception in `.vale.ini` **and** the matching sentence in
  `docs/style-guide.md`, which AGENTS.md requires be changed together and which is prose a
  human reads, so it is the operator's call, not mine. Until then, three permanent alerts
  ride on every progress log, which is exactly the kind of standing noise that teaches
  people to stop reading the gate.
- `ai/orchestrator.py` has never been dark-audited. `generate_signal` grew CC 61 -> 72
  since 2026-07-26 and two new functions there now score above 40.
- `tests/feeds/test_book_reseed.py::test_wait_starts_only_after_drain_goes_live` failed once
  inside the full-suite run and passes 6/6 in isolation. It belongs to the other session's
  in-flight book-persistence work (`ce3a441`), file clean in the tree. Flagged, not touched.
