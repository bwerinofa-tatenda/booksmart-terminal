# Delete the retired iceberg suite

Spec for an implementor session. Written 2026-08-22 by the D358 build session; every
claim below is grep- or file-confirmed against the tree at `3d81ca58`, and the exact
commands are quoted so a drifted tree re-verifies in one pass.

## STATUS

STATUS: NOT STARTED. Plan complete, awaiting the implementor
LAST UPDATED: 2026-08-22, plan written
DONE:
- (nothing; the sections below are the work)
NEXT: Step 1, the pre-flight re-verification block, then the single deletion commit
DECIDED: See "Authorization" and "Decisions already taken" - do not re-argue them
OPEN: none

## Authorization

Deleting substantial implemented logic that is not yours is a standing STOP condition
in `AGENTS.md`. It does not fire here because the operator ordered this deletion
explicitly, ratifying a desk recommendation (per D298 the call stays the desk's):

> "should we delete the retired iceberg suite or should we keep the wiring and write
> a new one over it? ... or should we delete it and replace it with nothing"
> -- operator, 2026-08-22, followed by: "ok write the plan for the deletion, tell me
> when you're done so I arm the implementor to action the work"

The ruling: **delete it and replace it with nothing**, because the replacement
already exists and is live. The D358 refill sensor (`indicators/liquidity/refill.py`)
is composed inside `LiquidityMarker`, publishes `LiquidityRefillEvent`, and persists
to `refill_episodes`. The suite, by contrast, has no wiring at all: nothing in `src/`
outside its own directory imports it (measured below). This closes D353's
"retired and undeleted" state and is the `replace, don't accumulate` principle
applied one commit late.

## Decisions already taken (do not re-open)

1. **No extraction first.** D358 measured the suite's simplest file
   (`detector/synthetic/price_level_monitor.py`, 83 lines) and found even the
   synthetic path keys state on `(instrument, order_id)`; the refill sensor was
   written fresh and shares no code with the suite.
2. **If refill later proves insufficient, extend `refill.py`** - do not resurrect
   the suite. It needs per-order MBO identity and was never calibrated either.
3. **The DB table is already gone.** Migration 0017 (AG-9) dropped
   `public.iceberg_evaluation_reports`. No data decision remains.
4. **One commit, not a red/green pair.** Red-before-green binds behaviour changes;
   deleting dead code has no behaviour to pin (the exemption is explicit in
   `AGENTS.md`). The deletion and the test/fixture edits MUST land in the same
   commit, because `tests/test_config_golden_snapshot.py` imports `IcebergConfig`
   from the package: splitting them leaves an intermediate commit with a red suite.

## Scope: what is deleted or edited

| # | Path | Action |
|---|---|---|
| 1 | `src/booksmart/indicators/iceberg/` | `git rm -r` - 34 `.py` files, 3,472 lines |
| 2 | `tests/test_iceberg.py` | `git rm` - 326 lines, the suite's only test file |
| 3 | `tests/test_config_golden_snapshot.py` | Three edits: drop the `from booksmart.indicators.iceberg.config import IcebergConfig` import (line ~230); drop the `"iceberg_config": _normalize(IcebergConfig())` entry (line ~286); drop the `IcebergConfig` bullet from the module docstring's scope list (line ~119) |
| 4 | `tests/fixtures/golden_config_gc.json` | Remove the `"iceberg_config"` block (lines ~191-198, keys `dt_ns` through `synthetic_max_chains`), keeping the JSON valid - mind the comma on the preceding block |
| 5 | `src/booksmart/indicators/volume_profile/repository.py` | One docstring line (line 3) reads "Mirrors the iceberg evaluation repository"; the deletion orphans that comparison, so reword the line to describe the module on its own terms. This is the only source edit outside the suite |

Line numbers are hints; anchor on the identifiers (`IcebergConfig`,
`"iceberg_config"`, `Mirrors the iceberg`).

## Non-scope: mentions that STAY, and why

Every remaining `iceberg` hit in the repo is the *word*, borrowed for the
REFILL/repetition doctrine or for history, not the code. Touching these is a defect:

- `src/booksmart/ai/mech_dimensions.py` (~:551) - the absorption-wall repetition
  doctrine; it borrowed the word, never the code.
- `src/booksmart/ai/output_quality.py` (~:33) - a keyword list scanning LLM output.
- `src/booksmart/ai/prompt_builder.py`, `src/booksmart/signals/trigger.py` - prose.
- `src/booksmart/core/types.py`, `indicators/concentration/metrics.py`,
  `indicators/liquidity/refill.py`, `tests/test_refill_tracker.py` - D358's own
  docstrings; "the iceberg question" is the concept the refill sensor answers.
- `tests/ai/test_mech_dimensions_liquidity.py`, `tests/ai/test_signal_post_processing.py`
  - doctrine tests using the word.
- `skills/es|gc|nq/trader_expert.md`, `skills/specialists/*.md` - **live bind mount;
  an Edit is a deploy the moment it returns.** All word-only doctrine. Do not touch.
- `alembic/versions/0003_add_iceberg_evaluation_reports.py` and
  `0017_approved_disposals.py` - the migration chain accumulates by design
  (`AGENTS.md` design principles); 0003 creates the table, 0017 drops it, both stay.
- `scripts/phase11_predrop_dumps.ps1`, `scripts/test_migrations_timescale.ps1` -
  reference the *table name* in migration tooling for 0017; they stay with it.
- `docs/` - the standing ruling: the documentation tree stays as written.

## Hazards: measured, and none is live

- **No runtime effect.** Zero imports of the package from `src/` outside its own
  directory, zero mentions in `main.py` or the context engine. The next image
  rebuild simply stops carrying dead code.
- **No bind mount touched** (scope table has no `config/`, `skills/`, or
  `frontend/dist` path; the `skills/` mentions are explicitly non-scope).
- **No DB effect** - the table went with 0017.
- **No `.env` effect.**
- Two sessions share this tree: commit path-scoped (`git commit -- <paths>` after
  the `git rm`s), never `git add -A`.

## Step order

1. **Pre-flight re-verification** (the tree may have moved since `3d81ca58`):
   ```
   grep -rln "indicators.iceberg\|IcebergEngine\|IcebergConfig" src tests --include=*.py
   ```
   Expected: exactly `tests/test_config_golden_snapshot.py` and files under
   `src/booksmart/indicators/iceberg/` plus `tests/test_iceberg.py`. Any OTHER file
   is new coupling grown since this plan was written: STOP and re-scope.
   Also confirm the suite is still dark: no `iceberg` hit in `src/booksmart/main.py`.
2. Apply scope items 1-5. Suggested subject: `refactor(iceberg): delete the retired
   suite` (prefix and lowercase per the commit-msg gate; body says what replaced it
   and cites D353/D358 - no em dash, subject <= 72, body wrapped at 72).
3. Verify (gates below), then commit all five paths in ONE commit and push.
4. Allocate the next free `Dnnn` in `docs/work-inventory.md` (highest was D363 at
   plan time; the other session allocates too, so grep again immediately before the
   Edit). The row records: operator ordered the deletion ratifying a desk
   recommendation (D298 attribution); replacement is the D358 refill sensor, live
   in the liquidity suite; D353's "undeleted" clause is closed by this row; the
   ruled-out alternatives (keep as fallback, extract, rewrite in place) and why.
   Commit path-scoped, push.
5. Append the ruling row to `tasks/operator-rulings.md` pointing at the Dnnn row and
   this file. Commit, push.
6. `graphify update .` (AST-only, free) so the graph stops indexing 34 dead files.
7. Update this STATUS block after every step that changes disk state, per the
   progress-log ruling; commit it with the step it describes.

## Verification gates (state them before starting, close against them)

| Gate | Command | Expected |
|---|---|---|
| Suite | `PYTHONPATH=src python -m pytest tests -q` | green; baseline at plan time was 6324 passed / 27 skipped, and this deletion removes `test_iceberg.py`'s tests from the count |
| Lint | `python -m ruff check src scripts tests` | `All checks passed!` |
| Golden config | `PYTHONPATH=src python -m pytest tests/test_config_golden_snapshot.py -q` | green with the fixture edit |
| No code refs | the step-1 grep, re-run | zero files |
| Word allowlist intact | `grep -rli "iceberg" src tests --include=*.py` | exactly the eight non-scope code files listed above, minus nothing new |
| Prose | `python scripts/vale_changed.py` | no alerts on changed lines in files this task touched (run from PowerShell; bare `vale` is the wrong gate) |

## Completion criteria

All six gates green, one deletion commit plus the log/register commits pushed, the
`Dnnn` row and the ruling row written, this STATUS block reading DONE with shas.
