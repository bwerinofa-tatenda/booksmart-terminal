# CVD header badge: per-product calibration (D386)

## STATUS

- **STATUS:** IN PROGRESS, both halves green and mutated, closing
- **LAST UPDATED:** 2026-08-24, after the frontend mutation pass
- **DONE:**
  - `2c144f2d` spec + STATUS block
  - `4b2a5b07` red: 14 failures naming `reward.delta_state`,
    `reward.DIRECTIONAL_DELTA_FLOOR_30M` and the wire field
  - `29e90e46` green: `reward.py`, `templates.py`, `serializers.py`. Eight
    mutants applied and all killed; null control green. Full suite 6564
    passed / 27 skipped, ruff clean.
  - `3cfb26e7` STATUS after the backend half
  - `efb6ffb6` frontend red: `guards.test.ts`, `FlowModules.test.tsx`
  - `ce06c232` frontend green: `events.ts`, `guards.ts`, `DeltaModule.tsx`,
    the mock fixture, and `FlowPage.test.tsx`'s two DELTA payloads, which had
    to gain the field because a frame without it now reads WARMING UP rather
    than comparing the number client side. 145 files / 1607 tests pass.
  - `d11d30a6` the mutation pass found one unheld guard and closed it. Six
    mutants killed (word-set check, guard never reads the field, sellers
    branch inverted, BALANCED collapsed into the default, no-row collapsed
    into WARMING UP, null state collapsed into the dash), then a seventh
    survived: swapping the SELLERS_PAYING variant to `bull` while leaving
    the wording alone, because all three assertions read `textContent` and
    none read the class. The paying-side arm now asserts text and variant
    together and carries a BALANCED case. Re-mutated and killed; null
    control green, tree clean between arms.
- **NEXT:** the step 6 close, in one pass from the repo root unless noted.
  `PYTHONPATH=src python -m pytest tests -q`;
  `python -m ruff check src scripts tests`; from `frontend/`,
  `npx vitest run`, `npx tsc -b --noEmit`, `npm run check:no-legacy-client`;
  then `python scripts/vale_changed.py --base 2c144f2d~1`. Allocate the next
  free `Dnnn` in `docs/work-inventory.md` and write the row: it must be
  **D386**, because `DeltaModule.tsx`'s docstring already cites that number
  and the citation does not resolve until the row exists. Then push.
- **DECIDED:** D-B1 to D-B6 below. Do not re-argue them on a resume.
- **OPEN:**
  - The three `config/templates/*.yaml` edits are STAGED and must not land
    before the image carries `RewardFloorsTemplate.directional_30m`. See
    "Deploy ordering". Verbatim edit at the foot of this file.
  - When that edit lands, `tests/indicators/test_delta_reward.py`'s autouse
    `_gc_floors` fixture starts rebinding the scalar through
    `configure_reward_floors` and must save and restore it, the way
    `test_analysis_template.py`'s `_restore_module_state` already does. Today
    gc-default carries no key, so the fixture cannot move it and the line
    would be dead.

## Request

Operator, 2026-08-24: *"continue with the recommendations"*, against section 5 of
`docs/cvd-badge-calibration-2026-08-24.md`. **Operator went with a decision I
recommended**; the recommendation and its blast radius stay mine (ruling
2026-08-20).

The recommendation had two halves:

1. Adopt **GC 200 / ES 480 / NQ 290**, defined as the two-thirds quantile of
   absolute 30-minute net delta on the product's own front month.
2. The number lives backend-side, not in the frontend. A per-product scalar
   beside the existing floors in `indicators/delta/reward.py`, seeded from the
   templates, computed in `serialize_delta`, rendered by `DeltaModule`.

## What is being replaced

`frontend/src/features/flow/modules/DeltaModule.tsx:19-20` compares the 30m
row's signed delta against a hardcoded, product-blind `±300`. The `D15` its
docstring cites does not resolve: `D15` in `docs/work-inventory.md:190` is the
`.gitignore` widening to `.env.prod*`. No decision has ever stood behind the
300. D386 is that decision.

This is the same defect shape as D381 one commit earlier, where the frontend
owned its own uncalibrated Axis-R floor table. The fix is the same shape too.

## Decisions

**D-B1. The scalar lives in `reward.py` and nothing outside that module names
it.** `configure_*` mutates dicts in place because `from X import DICT` takes a
reference; a scalar cannot be mutated in place, only rebound, and a rebind does
not reach an importer that took a copy. That is the R3 binding trap
`configure_bias_tracker` documents. So the only reader of
`DIRECTIONAL_DELTA_FLOOR_30M` is a function *inside* `reward.py`, which reads
the module global at call time. `serializers.py` imports the function, never the
value. This makes the trap structurally unreachable rather than merely
documented, and a mutation test pins it.

**D-B2. It goes in the existing `reward_floors` section, not a new one.** A new
section costs a dataclass, an `AnalysisTemplate` field, a `_section` call, a
`configure_*` function and a call site, for one number read by the same
mechanism into the same module. The key is named `directional_30m` so it cannot
be mistaken for a p95 reward floor, and it carries the statistic in an inline
comment. `configure_reward_floors` gains two lines and its docstring says the
section holds two different kinds of floor.

**D-B3. The wire ships a doctrine word, not UI copy.** `delta_state` is
`BUYERS_PAYING | SELLERS_PAYING | BALANCED`, or `null` when the row cannot be
judged. Same shape as `axis_r`: the browser maps the word to display text and
never recomputes the comparison.

**D-B4. The field is on the 30m row only.** The floor is calibrated on 30m and
the badge reads 30m. Emitting it on all seven rows with six nulls would make
"null" mean both "not this timeframe" and "cannot judge". On the row the badge
reads, null is unambiguous. The frontend guard parses an absent key to null, so
the type stays uniform.

**D-B5. The under-filled gate moves to the backend.** `axis_r` already returns
null for `window_fill_pct < 0.5`; `delta_state` does the same, so 0.5 is stated
once. The badge renders `WARMING UP` for a present row with a null state and
`—` for no row at all, which is the distinction the frontend already owns.

**D-B6. Boundaries stay inclusive.** `delta >= floor` and `delta <= -floor`,
matching the code being replaced. `delta == 0` falls through to BALANCED.

## Deploy ordering (the hazard, read before editing any YAML)

`products/templates.py:259-264` rejects an unknown key with `TemplateError`
("spine stop-on-contradiction"). `config/` is a live bind mount on all three
product services, so a YAML edit is inside the running containers the instant
the `Edit` returns.

Therefore:

| image | YAML | result |
|---|---|---|
| new | key absent | falls back to the in-code default. Safe. |
| new | key present | uses the value. Safe. |
| **old** | **key present** | **`TemplateError` on next template load. Crash loop.** |

That third row is the 2026-08-14 incident exactly, and the autoheal task
restarts containers every five minutes. **So code ships first and the YAML edit
follows the rebuild.** Not the other way round.

**I am not running the deploy, and the reason is scope rather than a rule.**
Nothing blocks it: the 2026-08-16 ruling makes `deploy.ps1` mine to run, the
working tree is clean as of `a3a2e9a8`, and the database is already at `0041`
so no migration is pending. What stops it is what the build would carry.
`deploy.ps1` builds from the tree, so a deploy fired for a badge threshold also
ships the other session's in-flight signal-redesign P2 work (`ai/orchestrator.py`,
`core/models.py`, `episodes/store.py`, `recorder/batch_writer.py`,
`signals/attempts.py`) whose own plan is still open, plus my undeployed D381
axis-R change. Choosing when that reaches production is not a call this task
gets to make.

Two facts corrected in passing, because both were load-bearing when I drafted
this section an hour ago and both had gone stale: the tree is no longer dirty,
and D382's "migrations 0039 and 0040 are still unapplied" no longer holds.
`select version_num from alembic_version` returns `0041`.

Until the YAML lands, all three products read the in-code default of 200, which
is gold's calibrated value. ES and NQ therefore inherit gold's number for that
window, the same way they inherit every other default in this module. That is a
lateral move from today's product-blind 300, not a regression, and the badge is
cosmetic.

## Steps

1. Spec + STATUS block. -> verify: file committed.
2. **RED** backend: `delta_state` behaviour, the template field, the wire field.
   -> verify: three test files fail for the stated reason, committed alone.
3. **GREEN** backend: `reward.py`, `templates.py`, `serializers.py`.
   -> verify: `PYTHONPATH=src python -m pytest tests -q` green; mutate each new
   guard and confirm the new test is what fails.
4. **RED** frontend: guard parses `delta_state`; the badge reads the wire field
   and not a client-side comparison. -> verify: `npx vitest run` fails.
5. **GREEN** frontend: `events.ts`, `guards.ts`, `DeltaModule.tsx`.
   -> verify: vitest green, `npx tsc -b --noEmit` clean, mutations killed.
6. Close: full pytest, ruff, vitest, tsc, `check:no-legacy-client`,
   `python scripts/vale_changed.py`, the D386 row, the docstring citation fixed.
   -> verify: all six green, output shown.
7. **STAGED, gated on the rebuild:** the three YAML edits plus
   `tests/fixtures/golden_config_gc.json`.

## Completion criteria

- The `±300` comparison exists nowhere in `frontend/src`.
- `DeltaModule.tsx` cites D386, and D386 resolves.
- Every new guard has a killed mutant.
- The staged YAML edit is written out verbatim below, so applying it after the
  rebuild is a paste rather than a re-derivation.

## Staged YAML edit (apply only after the image carries `directional_30m`)

```yaml
# config/templates/gc-default.yaml:133
reward_floors:                     # indicators/delta/reward.py REWARD_*_FLOOR* + DIRECTIONAL_DELTA_FLOOR_30M
  delta:          { 5m: 200, 10m: 400, 15m: 500, 30m: 600, 1h: 800, 4h: 1600, 8h: 1600 }
  returns_points: { 5m: 5.0, 10m: 10.0, 15m: 12.5, 30m: 15.0, 1h: 20.0, 4h: 40.0, 8h: 40.0 }
  directional_30m: 200             # q2/3 of |30m net delta|, D386

# config/templates/es-draft.yaml:152   -> directional_30m: 480
# config/templates/nq-draft.yaml:160   -> directional_30m: 290
```

`tests/fixtures/golden_config_gc.json` gains `"reward_directional_30m": 200`,
and `test_analysis_template.py` asserts it alongside the other two floors.
