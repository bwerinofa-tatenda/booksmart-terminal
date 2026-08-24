# Axis R: one predicate, one floor table, the floor as intensity not visibility

## STATUS

- **STATUS:** CLOSED. Six steps done, reviewed APPROVE-WITH-NITS, nits acted on, pushed.
- **LAST UPDATED:** 2026-08-24, at the close
- **DONE:**
  - `3c6a85b7` the measurement, in `docs/market-dynamics-ledger.md` section 8.12.
  - `b5dfa4be` this spec.
  - `07a9bb41` step 1, the red: `tests/indicators/test_delta_reward.py`, failing on
    `ModuleNotFoundError`.
  - steps 2 and 3, green: `indicators/delta/reward.py` holds the floors and `axis_r_verdict`;
    `prompt_builder._format_reward_check`, `products.templates.configure_reward_floors` and
    `ai.mech_dimensions._has_below_floor_timeframe` all delegate to it. Four test files repointed
    from `prompt_builder.REWARD_*` to the new module, no assertion changed, which is the proof of
    D-A4.
  - `0c776dbe` step 4 red, `2ce9bf77` step 4 green: `serialize_delta` attaches `axis_r` per
    timeframe onto the copy it already makes. Three mutations killed.
  - `e26fb966` step 5 red, `9f258625` step 5 green: `axis_r` on the wire type and in
    `parseDeltaRow`; `axisR.ts` is a render map with no floors and no predicate; `DeltaTable`,
    `FlowPage`, the mock fixture, and three test files follow. Three render mutations killed.
    `grep -rn "AXIS_R_FLOORS\|RETURNS_FLOOR\|axisRVerdict" frontend/src` returns 0.
  - `4353cb1b` step 6, the `D381` row in `docs/work-inventory.md` for D-A2 and D-A3.
  - `c98a39b7` step 6, the Vale gate. `python scripts/vale_changed.py --base 3c6a85b7~1` is down to
    two alerts and both are deliberate: `## STATUS` is the fixed block identifier this repo uses in
    13 files, and the second Oxford comma is inside a verbatim operator quote.
- **REVIEW:** returned APPROVE-WITH-NITS. Report at `docs/axis-r-alignment-review.md`, tracked, read
  against `c98a39b7` over `3c6a85b7~1..c98a39b7`. One `opus-reviewer` leg, Fable 5 at max effort, no
  Codex leg, so this change has no cross-model check. Zero blockers, zero majors, zero minors: 18
  checks became 12 candidates and 8 of those were refuted.
  - The two clearances that carried the risk are proven rather than argued. **D-A4** was checked
    analytically and by an 80,100-case fuzz of the new predicate against the pre-change one
    extracted from `3c6a85b7~1`, over four floor configs, zero mismatches, with its one equivalence
    bound (floor <= 0) named and unreachable. **`configure_reward_floors`** reaches all three
    readers with no frozen `from X import DICT` copies, and ES and NQ reach is confirmed through
    `main.py` to `templates.py` per product process.
  - Two of the three nits were comments this task's own move made stale, so they were fixed in
    `10e62cee` rather than reported: `gc-default.yaml` cited `ai/prompt_builder.py:117-120` and a
    guard-test comment said REWARDED carries no side when FLAT is the null-side case. The template
    is on the `config/` live bind mount, so the ordering check ran first: parsed values identical,
    golden snapshot green, 84 tests pass. It now cites the identifier, not a line number.
  - The third nit stands deliberately. `mockAxisR` in `services/mock/fixtures/events.ts` is a
    second verdict-shaped computation, but it is demo-only and disclaimed. **Do not later "align"
    it to the real floors**, which would recreate this task's own defect in the mock layer.
- **NEXT:** nothing. Task closed at `10e62cee` and pushed.
- **DECIDED:** see "Decisions" below. Do not re-litigate D-A1 through D-A5 on resume. Review is a
  single Fable 5 leg at max effort, not the two-model council (operator, 2026-08-24).
- **OPEN:** one item, handed over rather than done, because it is a decision whose product is what a
  trader reads on screen. `frontend/src/features/flow/modules/DeltaModule.tsx:19-20` gates the
  CUMULATIVE DELTA header badge on a hardcoded product-blind `+/-300`, which is the same defect
  class this task just closed one column over on the same panel: gold's number applied to ES and NQ.
  The size of the mismatch is already measured next door, in the calibrated 5m delta floors D262
  seeded from p95: GC 200, ES 684, NQ 324. The fix is mechanical once the threshold is chosen, and
  choosing it is not mine.
  **And the recorded decision it cites does not exist.** The docstring at `:3` says "D15 floor
  +/-300", but `D15` in `docs/work-inventory.md:190` is the `.gitignore` widening to `.env.prod*`
  and no other document carries a delta-badge `D15`. So the AGENTS.md rule that a decision-log entry
  must be changed before removing what it deliberately put there does **not** bind here, because
  there is no entry. That unblocks the item rather than blocking it.
- **NOT MINE, and now GREEN:** `tests/test_core_postgres_migration.py::test_0005_covers_all_core_model_tables_not_already_migrated`
  was red on `pattern_episodes` from the other session's `1b760c48` while this task ran. That
  session fixed it in `0e48b831`, which lands inside this task's review range without being part of
  it. The full suite is now clean end to end. Nothing here to chase.

## The request

Operator, 2026-08-24, on seeing the GC flow panel render `·` on six of seven AXIS R rows: "I thought
this was always meant to show, rewarded, unrewarded or neutral. Why is it mostly quiet, do we need to
re-evaluate our thresholds here? this applies to all 3 products." Then: "implement the fixes."

## What the diagnosis found

Measured and recorded in `docs/market-dynamics-ledger.md` section 8.12, committed `3c6a85b7`. The
thresholds are not the defect. `docs/es-calibration-plan.md:238` sets the delta floor at the p95 of
`|net delta|` per timeframe, so the gate is cleared about one sample in twenty by design. GC carries a
verdict on 1.21 of 7 rows on average and the whole column is dots 44.4% of the time.

Three real defects sit underneath.

1. **Two implementations of one verdict.** `frontend/src/features/flow/axisR.ts` owns its own floor
   table `{150, 200, 250, 300, 400, 800, 800}` and a flat `RETURNS_FLOOR = 2.0`, product-blind, never
   calibrated. The backend reads per-product floors from `config/templates/*.yaml`, re-seeded on
   measured p95 for ES and NQ on 2026-08-17 (D262). The UI never got that re-seed. In the operator's
   screenshot the UI says `REWARDED` on the 8h row while the backend's `reward_check` drops that row
   and every other row, so the terminal and the signal prompt disagree on screen.
2. **A missing state.** The backend has REWARDED / UNREWARDED(side) / DIVERGENT(side). The UI has two
   labels, and its `UNREW` is the backend's DIVERGENT. The backend's real UNREWARDED, meaning the
   aggressors were right but price has not paid yet, has no rendering at all.
3. **The glyph is ambiguous.** `·` means "no data" in RET PTS and "gate not cleared" in AXIS R, and
   `—` means a third thing, so a legitimate verdict is unreadable as one.

## Prior art, and the deviation from it

`tasks/regime-and-axis-r-diagnosis-2026-08-06.md:160` reached the same root cause 18 days earlier and
recommended "make `AXIS_R_FLOORS` and `RETURNS_FLOOR` product-scoped", with p90 tables as the input.
Nothing was done because the project rule at the time was "no autonomous bug fixes"; that rule was
reversed by operator ruling on 2026-08-15.

**This plan deviates from that recommendation and the deviation is deliberate.** Making the frontend's
own table product-scoped fixes the symptom and keeps the cause: there would still be two calibrated
floor tables, they would still drift apart on the next re-seed, and the p90 input proposed there would
have re-created the divergence at a different number, since the backend rule is p95. The fix here is
to delete the frontend table.

## Decisions

- **D-A1. The backend computes the verdict; the frontend renders it.** Not "the backend ships the
  floors and the frontend recomputes", which would leave the predicate duplicated in TypeScript even
  with the numbers shared. This follows the pattern `ai/mech_dimensions.py:301-311` already
  establishes, whose docstring says going through the production renderer "rather than
  re-implementing its predicate is what keeps the classifier on the product-scoped floors and immune
  to a floor-table change".
- **D-A2. The predicate and the floors move to `src/booksmart/indicators/delta/reward.py`.** They sit
  in `ai/prompt_builder.py` today by accident of history. The websocket serializer must not import
  `ai.prompt_builder`, which is a 2,000-line module pulling in the whole AI layer. The new home sits
  beside `price_regime.py` and `vol_regime.py`, which are the same shape: small doctrine classifiers
  over the delta payload with module-level threshold dicts that `products/templates.py` rewrites in
  place. `VOL_REGIME_THRESHOLDS` already lives there and is configured exactly this way, so the move
  makes the layout more consistent, not less.
- **D-A3. Below-floor stops being a visibility gate and becomes an intensity marker.** The verdict
  renders on every evaluable row; rows that cleared the p95 floor render in the verdict colour at
  weight 700, rows below it render in `--ink-low`. Colour says whether it cleared the bar, the word
  says what happened. Sign agreement is true whether or not the flow was big; the floor answers
  whether it is tradeable, not whether it is real. Operator went with this after I recommended it.
- **D-A4. The prompt line stays byte-identical.** `_format_reward_check` keeps skipping below-floor
  timeframes. The floor's meaning changes for the UI only. Nothing about what the LLM sees moves in
  this change, so the signal path carries no behaviour delta.
- **D-A5. Zero net delta is its own state, rendered `·`.** There is no aggressor side when the window
  nets exactly zero, so "UNREWARDED (SELL)" is the wrong label for it; the current code would emit
  exactly that, because `side = "BUY" if delta > 0 else "SELL"`. Measured at 0.15% to 0.33% of samples
  over 14 days, so the dot survives as a rare and now unambiguous state: `·` means flat, `—` means the
  axis cannot be evaluated, and nothing else renders either glyph in this column.

## Render map

`cls = below_floor ? 'low' : '<base> vd'`, one rule, using only classes that already exist in
`theme/base.css:33-34`.

| verdict | base class | long form | chip form |
| --- | --- | --- | --- |
| REWARDED | `up` | `✓ REWARDED` | `✓R` |
| UNREWARDED(side) | `muted` | `~ UNREWARDED (BUY\|SELL)` | `~U` |
| DIVERGENT(side) | `dn` | `✗ DIVERGENT (BUY\|SELL)` | `✗D` |
| FLAT | `low` | `·` | `·` |
| not evaluable | `low` | `—` | `—` |

Glyphs render to a user, so they are product output and the no-emoji-in-code rule does not reach them,
same carve-out as `telegram/formatters.py`.

## Steps

Red before green: each behaviour step commits its failing test on its own first.

1. **Red.** `tests/indicators/test_delta_reward.py` for the predicate: the three verdicts, the
   `below_floor` flag both ways, FLAT on zero delta, `None` for unfilled window / missing returns /
   unknown timeframe, and the per-product floors after `configure_reward_floors`. Verify: fails on
   `ModuleNotFoundError`.
2. **Green.** Write `indicators/delta/reward.py`. Verify: step 1 passes.
3. **Green, no behaviour change.** `prompt_builder` imports floors and predicate from the new module
   and `_format_reward_check` delegates; `products/templates.py` and `ai/mech_dimensions.py` follow.
   Verify: the existing prompt and mech suites pass untouched, which is the point of D-A4.
4. **Red then green.** `serialize_delta` attaches `axis_r` per timeframe and does not mutate
   `event.timeframes`. Verify: `tests/test_serializers.py`.
5. **Red then green.** Frontend: `axis_r` on the wire type and in `parseDeltaTimeframes`; `axisR.ts`
   loses `AXIS_R_FLOORS`, `RETURNS_FLOOR` and the predicate and becomes a render map; `DeltaTable.tsx`
   and `FlowPage.tsx` follow. Verify: `npx vitest run`, `npx tsc -b --noEmit`.
6. **Close.** Full `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check src scripts tests`,
   `npx vitest run`, `npx tsc -b --noEmit`, `python scripts/vale_changed.py`. Then a `Dnnn` row in
   `docs/work-inventory.md` for D-A2 and D-A3, then the max-effort council review the operator asked
   for.

## Completion criteria, stated before starting

- One floor table in the repo, reachable by grep: `AXIS_R_FLOORS` and `RETURNS_FLOOR` return no hits
  in `frontend/src`.
- The terminal and the prompt agree: given one payload, the UI's verdict for a timeframe matches
  `_format_reward_check`'s word for that timeframe whenever the prompt emits one.
- All three backend verdict words render in the UI.
- Every suite green and both linters clean, output shown.

## Never do

Do not lower the p95 floors to make the column busier. They are calibrated
(`docs/es-calibration-plan.md:238`, D262) and aligning the UI to them makes it quieter, not busier:
ES's real 5m floor is 684 against the UI's current 150.
