# Iceberg deletion, skills re-apply, frontend five-state

Spec for an implementor session. Written 2026-08-22 by the D358 build session and
extended the same day by operator order to carry three items, not one:

- **Item A** - delete the retired iceberg suite.
- **Item B** - re-apply the F16 five-state doctrine to `skills/` (workspace plan §7.1).
- **Item C** - teach the frontend F16 (workspace plan §7.2).

Every claim is grep- or file-confirmed against the tree at `cd2ef91d`; commands are
quoted so a drifted tree re-verifies in one pass. The items are independent. Do
them in order A, B, C; each gets its own commits and gates.

## STATUS

STATUS: DONE. All three items complete, committed, and pushed
LAST UPDATED: 2026-08-22, at close
DONE:
- **Item A** in `1fe5828a`. Pre-flight grep returned only the two known test
  files plus the suite's own 34; `main.py` had zero mentions. 38 files changed,
  3,814 deletions, one commit. Gates: full suite `6319 passed, 27 skipped`
  (baseline 6324 minus `test_iceberg.py`'s five), ruff `All checks passed!`,
  golden config `4 passed`, post-delete grep zero files.
- **Item B** in `5e88a18d`. Premise checked first against production: all five
  states present over three days (MAGNET_TARGET 685, DEFENDED_LEVEL 660,
  INTEREST_FADING 517, PULL_UNFILLED 335, ABSORPTION 329), no NULLs. The six
  product files auto-merged; the two conflicts were the hash pins, regenerated.
  Post-withdrawal corrections verified intact (no removed line names `mbo`,
  `defender` or `abstain`). Gates: seven files carry `MAGNET_TARGET`, the added
  `{{` grep is empty, `tests/ai` 1454 passed, ruff clean.
- **Item C** in `e2711f69` (red) then `384e3761` (green). Red failed
  `expected 'bear' to be 'bull'` on the absorption case. Two mutants killed.
  Found and fixed a second defect in passing: the mock fixtures emitted the
  four-way `SUPPORT`/`RESISTANCE` vocabulary, which no stored row has carried
  (all 64,050 rows are BULLISH/BEARISH/NEUTRAL). Gates: `npx tsc -b` clean,
  `npx vitest run` 1598 passed across 143 files. No `npm run build` was run.
- **Close**: D368, D369, D370 in `docs/work-inventory.md` (`8107b745`).
NEXT: the deploy, HELD not cancelled. Operator ruling 2026-08-22, "dont deploy
from here", clarified in the same turn: the hold exists because other sessions
have work in flight, and "when that work is done we can deploy". So the release
condition is theirs, the call is the operator's, and a resuming session asks
rather than assuming a quiet tree means the hold lifted. The D358 build and
Item C's frontend change both sit in the tree until then. When it goes,
migration 0038 must land with or ahead of the image and never after, because
`main.py` already subscribes `_persist_liquidity_refill` and a missing table
fails the batch flush silently as a logged `recorder.batch_write_failed`. That
is a fact to hand over, not a reason to run the deploy.
DECIDED: See each item's "Authorization" and "Decisions already taken" - do not
re-argue them
OPEN: none

## Authorization (all three items)

Operator, 2026-08-22, ratifying desk recommendations (per D298 each call stays the
desk's):

> "should we delete it and replace it with nothing, it feels like our new refill
> events are orphaned?" and, on the answer: "ok write the plan for the deletion"

> "S7.1 and S7.2: I'll go with your recommendations on this, 7.2 is quite important.
> Perhaps we can fold these changes into the plan you just wrote so the
> implementation carries everything through"

Item A's deletion of substantial logic and Item B's doctrine text on a live mount
are both operator-ordered, so the STOP conditions they would otherwise trip are
cleared for exactly this scope and nothing wider.

---

# Item A - delete the retired iceberg suite

The ruling: **delete it and replace it with nothing**, because the replacement
already exists and is live. The D358 refill sensor (`indicators/liquidity/refill.py`)
is composed inside `LiquidityMarker`, publishes `LiquidityRefillEvent`, and persists
to `refill_episodes`. The suite has no wiring at all: nothing in `src/` outside its
own directory imports it. This closes D353's "retired and undeleted" state.

## A: decisions already taken (do not re-open)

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

## A: scope

| # | Path | Action |
|---|---|---|
| 1 | `src/booksmart/indicators/iceberg/` | `git rm -r` - 34 `.py` files, 3,472 lines |
| 2 | `tests/test_iceberg.py` | `git rm` - 326 lines, the suite's only test file |
| 3 | `tests/test_config_golden_snapshot.py` | Three edits: drop the `from booksmart.indicators.iceberg.config import IcebergConfig` import (~:230); drop the `"iceberg_config": _normalize(IcebergConfig())` entry (~:286); drop the `IcebergConfig` bullet from the module docstring (~:119) |
| 4 | `tests/fixtures/golden_config_gc.json` | Remove the `"iceberg_config"` block (~:191-198, keys `dt_ns` through `synthetic_max_chains`), keeping the JSON valid - mind the comma on the preceding block |
| 5 | `src/booksmart/indicators/volume_profile/repository.py` | Line 3's docstring reads "Mirrors the iceberg evaluation repository"; reword the line to describe the module on its own terms. The only source edit outside the suite |

Line numbers are hints; anchor on the identifiers.

## A: non-scope - mentions that STAY

Every remaining `iceberg` hit is the *word*, borrowed for the REFILL/repetition
doctrine or for history. Touching these is a defect:

- `src/booksmart/ai/mech_dimensions.py` (~:551), `ai/output_quality.py` (~:33),
  `ai/prompt_builder.py`, `signals/trigger.py` - doctrine prose and a keyword list.
- `core/types.py`, `indicators/concentration/metrics.py`,
  `indicators/liquidity/refill.py`, `tests/test_refill_tracker.py` - D358's own
  docstrings; "the iceberg question" is the concept the refill sensor answers.
- `tests/ai/test_mech_dimensions_liquidity.py`,
  `tests/ai/test_signal_post_processing.py` - doctrine tests using the word.
- `skills/*` - live bind mount, word-only doctrine here; Item B edits these files
  for its own reason, never this one.
- `alembic/versions/0003_*.py` and `0017_*.py` - the migration chain accumulates by
  design; 0003 creates the table, 0017 drops it, both stay.
- `scripts/phase11_predrop_dumps.ps1`, `scripts/test_migrations_timescale.ps1` -
  reference the *table name* in 0017's tooling; they stay with it.
- `docs/` - the standing ruling: the documentation tree stays as written.

## A: hazards - measured, none live

No runtime effect (zero imports outside the directory, zero mentions in `main.py`).
No bind mount touched. No DB effect (table went with 0017). No `.env` effect. Two
sessions share this tree: commit path-scoped, never `git add -A`.

## A: steps

1. Pre-flight (the tree may have moved):
   ```
   grep -rln "indicators.iceberg\|IcebergEngine\|IcebergConfig" src tests --include=*.py
   ```
   Expected: `tests/test_config_golden_snapshot.py`, `tests/test_iceberg.py`, and
   files under `src/booksmart/indicators/iceberg/` only. Any OTHER file is new
   coupling: STOP and re-scope. Confirm `main.py` still has no `iceberg` hit.
2. Apply scope 1-5. One commit. Suggested subject: `refactor(iceberg): delete the
   retired suite` (body cites D353/D358; commit-msg gate: subject <= 72, lowercase
   after prefix, body wrapped 72, no em dash).
3. Gates (below), push.

## A: gates

| Gate | Command | Expected |
|---|---|---|
| Suite | `PYTHONPATH=src python -m pytest tests -q` | green (baseline 6324/27 minus `test_iceberg.py`'s tests) |
| Lint | `python -m ruff check src scripts tests` | `All checks passed!` |
| Golden config | `PYTHONPATH=src python -m pytest tests/test_config_golden_snapshot.py -q` | green with the fixture edit |
| No code refs | the step-1 grep, re-run | zero files |
| Word allowlist | `grep -rli "iceberg" src tests --include=*.py` | exactly the non-scope code files above, nothing new |

---

# Item B - re-apply the five-state doctrine to `skills/` (§7.1)

## B: the situation, measured

1. `d98be626` (2026-08-13) wrote the five-state doctrine into the live prompts.
2. `6c25e41e` + `1ecdc01f` (same day) withdrew it because the DEPLOYED image still
   ran the four-way producer. Both record the trigger: "Re-apply at deploy."
3. The producer HAS since deployed: `public.liquidity_dynamics` carries the F16
   columns with 8,306 rows across the five states. The trigger condition is met.
4. `skills/` today: zero five-state tokens (grep for the five names = 0 files). The
   live prompts teach the four-way model while the producer sends `marker_state`.

What the withdrawal touched (so the re-apply must cover the same set):
`6c25e41e` = `skills/specialists/liquidity.md`; `1ecdc01f` =
`skills/{es,gc,nq}/market_macro.md`, `skills/{es,gc,nq}/trader_expert.md`, plus the
two pin tests `tests/ai/test_prod_orchestrator_unchanged.py` and
`tests/ai/test_wp4_prompt_byte_identity.py`.

## B: hazard - this edit IS a deploy

`skills/` is a live bind mount on all three product services. The Edit is inside the
running containers the instant the tool returns. Skills are read once and cached, so
live processes hold the old text and every NEW process gets the new text. Both
states are coherent here because the deployed producer already stamps the five
states - which is exactly why the re-apply is safe now and was not on 08-13. No
restart is required or wanted.

Two checks BEFORE the edit, per the standing ordering rule:

1. Confirm the deployed emitter still stamps the states (fresh rows, any product):
   ```
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT marker_state, count(*) FROM public.liquidity_dynamics WHERE timestamp > now() - interval '2 days' GROUP BY 1;"
   ```
   Expected: the five state names (NULL rows are pre-F16 history). If this returns
   only NULL or empty, STOP: the premise has moved.
2. After editing, grep the changed files for `{{` - the doctrine text must add NO
   new template token (an unresolved token crash-loops the next restart; that is the
   2026-08-14 incident class). Expected: no new tokens beyond what each file
   already carries.

## B: steps

1. Try `git revert --no-commit 1ecdc01f 6c25e41e`. Eight `skills/` commits have
   landed since (mbo-bullet fixes, defender_type, flow-abstention, vp grid), so
   expect conflicts. On conflict, `git revert --abort` and re-apply manually: read
   `git show d98be626` and merge its doctrine text into the CURRENT files,
   preserving every post-withdrawal edit. The post-withdrawal edits are corrections
   (the mbo counts line was removed because it was untrue on the deployed image;
   defender_type is a permanent proxy) - the doctrine must not resurrect them.
2. Update the two pin tests. `test_wp4_prompt_byte_identity.py` pins sha256 hashes
   of rendered prompts and its own comments demand the reason be stated beside each
   moved hash - follow that convention, one reasoned comment per hash. The skills
   edit is what moves them; same commit.
3. Verify, commit (one commit: the six-seven skills files + the two pin tests),
   push. The commit body says the trigger recorded in the withdrawal commits has
   fired.

## B: gates

| Gate | Command | Expected |
|---|---|---|
| States present | `grep -rl "MAGNET_TARGET" skills/` | ~7 files (the withdrawal-era count) |
| No new tokens | `git diff HEAD~1 -- skills/ \| grep '^+.*{{'` | empty |
| Pins | `PYTHONPATH=src python -m pytest tests/ai/test_wp4_prompt_byte_identity.py tests/ai/test_prod_orchestrator_unchanged.py -q` | green |
| Suite + lint | as Item A | green / clean |

---

# Item C - teach the frontend the five states (§7.2)

## C: the situation, measured - and it is smaller than §7.2 first read

The backend already does its half. `websocket/serializers.py`
(`serialize_liquidity_marker`) already sends `marker_state`, `distance_ticks`, the
three `mbo_*` counts, and `implication`; `websocket/history_api.py` already serves
`marker_state` + `distance_ticks` on `liquidity_markers` rows (NULL = pre-F16 row,
its own comment says so). **No backend change.** The gap is:

1. `frontend/contract/ws_contract.json` - the `LIQUIDITY_MARKER` and
   `liquidity_markers` field lists carry neither `marker_state` nor
   `distance_ticks`, so the contract under-documents what the wire already carries.
2. `frontend/src/types/events.ts` - `LiquidityMarkerEvent` (~:174) has no
   `marker_state`/`distance_ticks` fields.
3. `frontend/src/features/orderflow/tapeEvent.ts:150` - the badge is
   `eventType === 'STACKING' ? 'bull' : eventType === 'PULLING' ? 'bear' : 'neut'`:
   no side, no distance. It predates even the four-way model, so a far spoofable
   stack colours identically to a defended level at the touch.

## C: the change

1. **Colour from `implication`.** The producer's own direction call
   (`BULLISH`/`BEARISH`/`NEUTRAL` from `_classify_marker_state`) is already in the
   contract and on the wire. `normLiquidityMarker` maps it: BULLISH -> `bull`,
   BEARISH -> `bear`, anything else (including absent, for old rows) -> `neut`.
   Delete the STACKING/PULLING ternary in the same change (replace, don't
   accumulate).
2. **Add `marker_state` and `distance_ticks`** to the contract's two field lists,
   the `LiquidityMarkerEvent` interface, and any guard/mock that enumerates marker
   fields (`frontend/src/types/guards.ts`, `frontend/src/services/mock/fixtures/`
   - `contract.test.ts` validates fixtures against the contract, so the fixtures
   move with it). Optional on the wire: history rows may lack them (NULL pre-F16),
   so the types are `string | null` / `number | null` shaped like `bucket_start`.
3. **No new UI surface.** Carrying the state into the row so it renders is in
   scope; designing any new panel around it is not - that is a product decision
   and stays with the operator.

## C: red before green

This IS a behaviour change (the badge flips on real inputs), so two commits: first
the failing test, then the change. The tape tests already pin badge colours
(`tapeEvent.ts`'s header says so - find the pinning spec beside it and extend it).
The red test asserts: a marker with `implication: "BULLISH"` and
`event_type: "PULLING"` renders `bull` (the old code says `bear` - that pair IS the
absorption case F16 exists for); a marker with no `implication` renders `neut`.

## C: hazards

- **Never run a bare `npm run build`** - `frontend/dist` is a live bind mount on
  the public TLS edge and a bare build both deploys instantly and breaks the
  rollback pairing. Verification is `npx tsc -b` and `npx vitest run` only; the
  next `deploy.ps1` ships it.
- **Collision risk with the other session.** At plan time the session-start status
  showed `frontend/contract/ws_contract.json`, `frontend/src/types/events.ts` and
  two frontend test files modified in the working tree. Re-run
  `git status -- frontend/` before starting; if those paths carry uncommitted
  foreign edits, they are the other session's - do not commit their hunks (commit
  path-scoped and hunk-aware, or coordinate with the operator).
- ESLint has 16 pre-existing errors (recorded baseline); do not chase them.

## C: gates

| Gate | Command | Expected |
|---|---|---|
| Types | `cd frontend && npx tsc -b` | exit 0 |
| Tests | `cd frontend && npx vitest run` | green, including the new red-then-green pair |
| Contract | `npx vitest run src/services/mock/fixtures/contract.test.ts` (from `frontend/`) | green with the fixture updates |
| Backend untouched | `git status --porcelain -- src/` | empty for this item |

---

# Close (all items)

1. Allocate `Dnnn` rows in `docs/work-inventory.md`, one per item, each grepped for
   the highest number immediately before its Edit (D363 was highest at plan time;
   the other session allocates too). Each row records the operator order, the desk
   attribution per D298, and the ruled-out alternatives. Item A's row closes D353's
   "undeleted" clause; Item B's row records that the withdrawal commits' re-apply
   trigger fired; Item C's row records colour-by-implication and the no-new-panel
   boundary.
2. Append the ruling rows to `tasks/operator-rulings.md` pointing at the `Dnnn`
   rows and this file (the A row is already there from plan time; add B and C).
3. Update `tasks/signal-redesign-workspace-plan-2026-08-21.md`: its NEXT still
   lists "Operator rules on §7.1 and §7.2" - mark both ruled, pointing here.
4. `graphify update .` (AST-only, free).
5. `python scripts/vale_changed.py` from PowerShell for the prose files touched.
6. Update this STATUS block after every step that changes disk state; commit it
   with the step it describes. Full-suite and ruff output shown at the end.

## Completion criteria

All gates green per item, commits pushed, three `Dnnn` rows and the register rows
written, the workspace plan updated, this STATUS block reading DONE with shas.
