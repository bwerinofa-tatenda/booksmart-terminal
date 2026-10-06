# Fix leg 1 report: the review fixes for the volume_profile roster removal

## STATUS

- STATUS: three test commits done; 7 of 9 mutants killed; T1 and T2 NOT RUN (the host's permission gate refused the edit under `config/templates/`)
- LAST UPDATED: 2026-10-05 23:13 UTC (host)
- DONE:
  - `61e8aebb` test(indicators): restore the developing window tests
  - `36e77fcf` test(directive): pin the unread profile finding by grid
  - `a3a8d338` test(digest): pin the roster filter for a retired key
  - this report, commit 4 (its sha is the tip of `vp-roster-removal`)
- NEXT: the caller (or the operator) runs mutants T1 and T2, see OPEN
- OPEN: T1 and T2, below

Brief: `tasks/vp-roster-removal-fix-brief-2026-10-05.md` in the main tree. Tip at start: `3ffe87d82e8b20d6b8774093585d362165c27c80`. Base for the diff gate: `decc8d77`.

## Counts

| command | brief, before | brief, after | measured |
| --- | --- | --- | --- |
| `pytest tests/ai/test_mech_directive.py -q` | 167 | 283 | `283 passed` |
| `pytest tests/ai/test_mech_directive.py -q -k golden` | 23 | 23 | `23 passed, 260 deselected` |
| `pytest tests/ai/test_specialist_digest.py -q` | 10 | 11 | `11 passed` |
| `pytest tests/indicators/test_developing_window_flag.py -q` | none | 7 | `7 passed` |
| `pytest tests/indicators/test_volume_profile_tracker.py -q` | 60 | 60 | `60 passed` |
| regression set, 35 paths, before the first edit (23:07) | 1374 | n/a | `1374 passed` |
| regression set, 35 paths, after commit 3 (23:10) | n/a | 1491 | `1491 passed` |

`python -m ruff check --no-cache` on each commit's file: `All checks passed!` for all three.
`git diff --stat decc8d77 -- tests/fixtures src/booksmart/indicators config skills frontend alembic src/booksmart/core src/booksmart/websocket src/booksmart/signals src/booksmart/telegram` printed nothing (23:10).

## Fix 1: the developing window tests

New file `tests/indicators/test_developing_window_flag.py`: five tests, seven cases (`gc-default`, `es-draft`, `nq-draft` for the template test). Asserts unchanged; messages added where an assert had none; docstrings rewritten.

## Fix 2: the unread profile finding by grid

`tests/ai/test_mech_directive.py`: a fourth param `lifts_r8_on_the_upside` (builder `wait_r8_upside`, `wait_r8()` at price 2365.0) and `test_no_grid_case_reads_a_volume_profile_finding` (23 cases times 5 findings). No existing param, `GRID` entry or constructor was edited. Every new case passed on arrival.

## Fix 3: the digest roster filter

`tests/ai/test_specialist_digest.py`: `test_a_retired_specialist_key_stays_out_of_the_findings_counts`. One roster panel for `GCQ6:COMEX`, one `volume_profile` row with the same instrument and `degraded` true; asserts `findings_total` equals the panel size and `degraded_by_key` has no `volume_profile`, for the scoped (`instrument="GC"`) and the unscoped call.

## Mutation table

Each mutant was applied in the worktree only, the diff confirmed with `git diff --stat`, the named test file run, then restored with `git checkout -- <file>`. After each restore `git status --short --untracked-files=no` printed nothing.

| id | change | killed by (failing test id) | first line of its failure message | restore check |
| --- | --- | --- | --- | --- |
| T1 | `config/templates/es-draft.yaml` `developing_va_enabled: false` | NOT RUN | the permission gate refused the `Edit` ("Modify Shared Resources"); not worked around | n/a, file never changed |
| T2 | `config/templates/nq-draft.yaml` the same | NOT RUN | same refusal, same reason | n/a, file never changed |
| T3 | `volume_profile/config.py` default `developing_va_enabled: bool = False` | `test_the_shipped_default_enables_the_developing_window` (only test failing: `1 failed, 6 passed`) | `AssertionError: expected the default developing_va_enabled True, found False` | clean |
| T4 | `tracker.py` line 440 gate becomes `if volume <= 0:` and line 527 gate becomes `if False:` | `test_the_real_tracker_returns_an_all_none_developing_window` (`1 failed, 6 passed`) | `AssertionError: developing_value_area_low` / `assert 3390.0 is None` | clean |
| T5 | `tracker.py` line 527 gate becomes `if True:` (never computed) | `test_the_developing_window_is_reachable_when_the_flag_is_on` (`1 failed, 6 passed`) | `AssertionError: expected developing_value_area_low populated, found None` | clean |
| X1 | `_select_invalidation` REVERSAL_BOTTOM takes the lower of the liquidity level and a `volume_profile` level below price (new `vp_level` param, passed at the call site) | `test_no_grid_case_reads_a_volume_profile_finding[reversal_bottom-reversal_level_below]` (4 failed: that, `reversal_bottom-continuation_long_support_below`, and the same two on `r7_cap`) | `AssertionError: case reversal_bottom with finding reversal_level_below: a volume_profile finding changed the directive; differing fields ...` (invalidation `SVI_REGIME:TRENDING_SHORT` becomes `PRICE_CLOSE:BELOW@2300.00`) | clean |
| X2 | `r8_trend_carries` also true when `price > vah` and the `volume_profile` finding's state is CONTINUATION | `test_a_volume_profile_finding_changes_no_field_of_the_directive[lifts_r8_on_the_upside]` (`1 failed, 282 passed`; the only failure) | `AssertionError: a volume_profile finding changed the directive; differing fields [...]` | clean |
| X4 | `_select_invalidation` CONTINUATION_UP returns `ABSORPTION_BROKEN@<level>#support` for a `volume_profile` level with role SUPPORT below price (new `vp_level`, `vp_role` params) | `test_no_grid_case_reads_a_volume_profile_finding[continuation_up_n3-continuation_long_support_below]` (and the `n2`, `n1`, `n4`, `r5_long`, `vr_active`, `with_calendar` cases, each with two findings) | `AssertionError: case continuation_up_n3 with finding continuation_long_support_below: a volume_profile finding changed the directive; differing fields ...` (invalidation `DELTA_FLIP:SHORT` becomes `ABSORPTION_BROKEN@2300.00#support`) | clean |
| R2 | dropped `specialist_key.in_(SPECIALISTS)` from the findings scan in `summarize_staging_specialist_findings` | `test_a_retired_specialist_key_stays_out_of_the_findings_counts` (`1 failed, 10 passed`) | `AssertionError: scoped: expected findings_total 6, found 7` | clean |

Every kill is on the named test's own assert, none on an exception. No mutant survived. For X1, X2 and X4 I wrote the mutant as the brief describes it; the failing output shows the changed field in each, so the mutant ran.

## OPEN

1. **T1 and T2 were not run.** The host's permission gate refused the `Edit` of `config/templates/es-draft.yaml` (reason given: "Modify Shared Resources", because `config/` is a live mount in the main tree). The brief names the worktree copy, and I confirmed the path was `D:\bs-worktrees\bs-vp-roster\config\templates\es-draft.yaml`, but I didn't retry through another tool, as the refusal says. I stopped on those two and did the other seven. To close them: in the worktree, set line 83 of `config/templates/es-draft.yaml` and then of `config/templates/nq-draft.yaml` (one at a time) to `developing_va_enabled: false`, run `PYTHONPATH=src python -m pytest tests/indicators/test_developing_window_flag.py -q`, expect `test_every_shipped_product_template_enables_it[es-draft]` (then `[nq-draft]`) to fail on its assert with `AssertionError: es-draft.yaml`, and restore with `git checkout -- config/templates/<file>`. By reading, the assert is `section["developing_va_enabled"] is True, template.name` over each runtime template, so each mutant must fail its own case; that is an expectation, not a result.
2. The brief says to end each commit message body with no attribution line, and the repo's commit-msg hook refuses one. The session's attribution reminder asks for a `Co-Authored-By` line; I followed the brief and the repo rule and left it out.
