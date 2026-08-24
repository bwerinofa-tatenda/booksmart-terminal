# AXIS R alignment review—single-leg gate on `3c6a85b7~1..c98a39b7`

```
STATUS: complete
LAST UPDATED: full report written, all verification run, verdict issued
LEGS: fable-5 single leg at max effort, per operator ruling 2026-08-24. NOT the two-model council:
      no Codex leg ran, by explicit ruling, so this review is the only pair of eyes.
CONFIRMED: F1-F3 (nits), A1 (adjacent observation); everything else on the attack list refuted or clean
OUTSTANDING: nothing
```

Reviewer: Fable 5, max effort, sole leg. Head under review: `c98a39b7`; every scope file verified
byte-identical between that revision and the working tree at review time
(`git diff c98a39b7 --stat -- <scope>` empty), so working-copy line numbers cite `c98a39b7` cleanly.
Mid-review the other session added episodes work (`main.py`, `episodes/runner.py`) outside this
change's scope; the one citation touching `main.py` was re-pinned with `git show c98a39b7:` and holds.

## Verdict

**APPROVE-WITH-NITS.** No blocker, no major, no minor. Three nits and one adjacent observation, none
of which needs to gate the close. The load-bearing claim (D-A4, prompt line byte-identical) is proven
empirically over 80,100 input cases across four floor configurations with zero mismatches, and the
three mutation classes the task named were re-run against a shadow copy and each died in the test
built to kill it.

## Cull

18 checks run on the attack list → 12 raised as candidate findings during the review → **4 survive
(3 NIT + 1 adjacent), 8 refuted**. A review that refutes nothing has not looked; the refutations are
listed in full under "Checked and found clean" so the next session does not re-open them.

## Findings

- **[F1] NIT—`config/templates/gc-default.yaml:133`: the section comment cites
  `ai/prompt_builder.py:117-120`, which is now the wrong FILE, not merely the wrong line.** The
  floors and predicate live in `src/booksmart/indicators/delta/reward.py` since `329af8aa`. The
  pointer was already line-stale before this change (the old dicts sat at `prompt_builder.py:232-235`
  at `3c6a85b7~1`), so the change made a stale pointer wrong-file rather than breaking a correct one;
  but the change MOVED the thing the comment points at, and pointers to things you move are yours.
  Breaks nothing at runtime (YAML comment, loader-inert). Smallest fix: change the comment to
  `# indicators/delta/reward.py`—and because `config/` is a live bind mount, ride it on the next
  deliberate config change with the AGENTS.md ordering check, not a cleanup commit of its own.
- **[F2] NIT—`frontend/src/types/guards.test.ts:135`: the comment "REWARDED carries no side, and
  null is a legal side" names the wrong verdict.** On the WIRE, REWARDED always carries `BUY`/`SELL`
  (`reward.py:110`); it is the PROMPT RENDERING that omits REWARDED's side
  (`prompt_builder.py:2113-2114`), and the null-side case the test actually exercises is FLAT. The
  test is right; the comment imports a fact from the wrong layer. Smallest fix: "FLAT carries no
  side; null is a legal side."
- **[F3] NIT—`frontend/src/services/mock/fixtures/events.ts:146-153` (`mockAxisR`): the demo
  stream now carries a second verdict-shaped computation with its own literals (floor 400, returns
  cut 4).** This is the pattern the change exists to delete, surviving in the mock, and the
  completion criterion ("`AXIS_R_FLOORS` and `RETURNS_FLOOR` return no hits in `frontend/src`")
  passes by the letter while this passes logic. Judged acceptable, deliberately: the demo fabricates
  every OTHER field in the row too (`randInt` deltas, volumes), it feeds only mock mode, its
  docstring explicitly disclaims being the implementation, and without it the showcase would render
  `—` down the whole column. Its semantics were checked against the backend's and agree on every
  branch (FLAT on zero, DIVERGENT needs `rp !== 0`, `rp === 0` → UNREWARDED, fill < 0.5 → null). No
  fix needed; do not later "align" it to real floors a browser cannot know.
- **[A1] Adjacent, pre-existing, out of this change's scope —
  `frontend/src/features/flow/modules/DeltaModule.tsx:19-20`: the CUMULATIVE DELTA header badge is
  gated on a product-blind hardcoded `±300`** ("D15 floor" per its own docstring). Same defect class
  the operator's "this applies to all 3 products" was about, on the same panel: 300 is between NQ's
  30m median (182) and ES's (324), so the badge saturates differently per product. It is a recorded
  decision (D15), untouched by this change, and correctly so per minimal-blast-radius; listed only
  because it is the natural next candidate if the operator wants the rest of the panel on calibrated
  per-product numbers.

## Checked and found CLEAN (the ruled-out list)

1. **D-A4, the load-bearing claim: `_format_reward_check` is byte-identical old vs new.** Proven two
   ways. Analytically: the delegation at `prompt_builder.py:2106-2119` skips exactly the rows the old
   ladder skipped (None-causes map 1:1 onto the old skip ladder; `below_floor` is the same
   `abs(delta) < floor` expression; FLAT-skip equals the old floor-skip for every positive floor),
   REWARDED still carries no side, the other two carry `({side})`, same iteration order, same join,
   same `""` on empty. Empirically: the pre-change implementation was EXTRACTED from
   `git show 3c6a85b7~1` by line number (not transcribed) and fuzz-compared over **80,100 cases—0
   mismatches**—covering every edge the task named (zero delta, missing `returns_points`, missing
   `delta`, absent `window_fill_pct`, unknown timeframe, non-dict timeframe values, returns exactly
   AT the floor) plus NaN, bools, `-0.0`, fill exactly 0.5/0.49, and 4,000 random multi-row dicts for
   ordering, under four floor sets: as-shipped defaults, GC, ES, NQ templates through the real
   `configure_reward_floors`.
   **The one semantic bound on the equivalence, stated so a future reader knows where it ends:** with
   a delta floor ≤ 0 for some timeframe, a zero-delta row would OLD-emit `UNREWARDED(SELL)` and
   NEW-skip as FLAT. Unreachable: all 21 shipped floors across the three templates are strictly
   positive (`gc-default.yaml:134`, `es-draft.yaml:153`, `nq-draft.yaml:161`), and nothing else
   writes the dicts. Not a defect; a boundary of the proof.
2. **The in-place rewrite reaches every reader.** All three consumers import the FUNCTION
   (`prompt_builder.py:15`, `mech_dimensions.py:88`, `serializers.py:37`), which reads the dicts
   through its own module globals at call time; `configure_reward_floors`
   (`templates.py:469-481`) does `.clear()` + `.update()` through the module attribute, the same
   pattern as `VOL_REGIME_THRESHOLDS` beside it. `rg` over `src/` finds NO copy taken at import and
   NO rebind. (Note the task prompt's framing was stricter than Python here: a `from X import DICT`
   would NOT freeze anything under in-place mutation—the test files that from-import the dicts
   still see every rewrite. The real hazards are rebind and copy; neither exists.)
3. **Per-product floors actually reach ES and NQ (trace-to-request).** `apply_template` →
   `configure_reward_floors` runs in every product process at `main.py:2231` (verified against
   `c98a39b7`) on the profile-resolved template, before the WS server starts (`main.py:6359` region);
   `es-draft.yaml:152-154` and `nq-draft.yaml:160-162` both carry `reward_floors` (D262 re-seed);
   `tests/indicators/test_delta_reward.py:144-157` pins GC-200 vs ES-684 through the REAL loader; the
   serializer/prompt/mech all sit in the same process as the configured dicts. The frontend is
   product-agnostic (renders whatever its product's socket sends). The operator's threshold question
   is answered in the negative with the measurement recorded (`docs/market-dynamics-ledger.md`
   §8.12, properly labelled *measured*, with the roll and dead-tape controls run) and the
   "Never do" section forbids the tempting wrong fix.
4. **`serialize_delta` does not mutate `event.timeframes`.** The per-row copy comprehension
   (`serializers.py:146-149`) is byte-identical to the pre-change code (it existed to strip
   `signal_horizon`); the only addition is the loop writing `axis_r` onto that copy (`:150-152`).
   Pinned by `tests/test_serializers.py:176-195` (deepcopy equality + explicit key-absence) and
   re-verified in the harness including identity (`event.timeframes is rows`). Non-dict `tf` values
   crash identically before and after (`tf.items()`), so no regression; the tracker emits dicts.
   Nothing else consumes `serialize()` output for DELTA except the WS broadcast and the replay ring.
5. **`_has_below_floor_timeframe` is equivalent old vs new**—same 80,100-case fuzz, 0 mismatches;
   the classifier body around it (`mech_dimensions.py:414-430`) is untouched by the diff, and
   `_reward_verdicts` parses a line proven identical, so every mech classification is unchanged.
6. **The frontend guard.** `parseAxisR` (`guards.ts:116-124`) nulls the FIELD and keeps the ROW on
   every unusable shape and cannot throw: `isObject` excludes arrays (`lib/guard.ts:8-10`), unknown
   verdict WORDS are rejected (`:120`)—which is what protects the no-default exhaustive switches in
   `axisR.ts` from a runtime fall-through—wrong side words and non-boolean `below_floor` are
   rejected, and a missing `axis_r` key parses to null. Eight unusable shapes are pinned with both
   halves asserted (`guards.test.ts:143-157`). The missing-field path is a REAL production path, not
   defensive fiction: DELTA is a `_LATEST_ONLY` replay type persisted to disk
   (`server.py:248-251`), so the first frame after a deploy can be an old-build frame without
   `axis_r`; it renders `—` per D381's deploy note, which the code confirms in both deploy orders.
7. **The render map.** `axisRLong`/`axisRShort` match the D-A3 table exactly; the class rule is one
   expression (`axisR.ts:34-37`); all four classes plus `vd` exist at `theme/base.css:33-34`; `·` is
   produced by exactly one condition (FLAT) and `—` by exactly one (null field; the absent-ROW dash
   at `DeltaTable.tsx:31` is the pre-existing whole-row-absent rendering every column shares). A row
   showing RET PTS `·` (null returns) always shows AXIS R `—` (returns-missing → verdict None), so
   the two glyphs cannot carry conflicting meanings on one row.
8. **Mutation checks—run for real, against a shadow copy** (`src/booksmart` copied to the session
   scratchpad, `PYTHONPATH` override, import source verified by `booksmart.__file__`; the working
   tree was never touched, per the two-sessions rule; control run green, 70 passed):
   - fixed-timeframe serializer (`axis_r_verdict("5m", row)`): **killed**, exactly by
     `test_every_timeframe_carries_the_axis_r_verdict`—the 30m arm (300/8.0) does what it claims,
     and the 5m arm (500/8.0, REWARDED, unflagged) kills every OTHER fixed-TF choice, so the SET
     covers all fixed-TF mutants including fixed-`1h`, which the 30m arm alone would miss;
   - `below_floor` inverted (`<` → `>=`): **killed**, 7 failures;
   - returns floor `>=` → `>`: **killed**, exactly by `test_the_returns_floor_boundary_is_inclusive`.
   The frontend's three claimed render mutations are pinned by literal-equality arms
   (`axisR.test.ts:41-49, 51-63, 65-70, 90-92`), not truthiness, so they cannot survive.
   One deliberate non-run: dropping the FLAT arm from the prompt filter
   (`prompt_builder.py:2111`) is an EQUIVALENT mutant while every floor is positive (FLAT implies
   below-floor), so no test can kill it and its survival would prove nothing.
9. **Red-first held and the red was not weakened.** `07a9bb41` → `329af8aa`, `0c776dbe` → `2ce9bf77`,
   `e26fb966` → `9f258625`; the only test edit inside a green commit ADDED the 30m killer arm
   (matching D381's own account of the survived-then-killed third mutation), removed nothing.
10. **The four repointed test files** (`test_mech_bias_cycle`, `test_mech_dimensions_cumulative_delta`,
    `test_analysis_template`, `test_config_golden_snapshot`): every changed line is a module-path
    repoint; zero assertion values changed—which is itself evidence for D-A4, as the spec claims.
11. **`ws_contract.json` needs no `axis_r` entry** (candidate finding, REFUTED): the contract's field
    lists are top-level REQUIRED names only, extras permitted by design (`restored_from`, the P13-0
    passthrough), and DELTA's row-level fields were never enumerated. The contract test passes.
12. **Completion criteria all hold**: `AXIS_R_FLOORS|RETURNS_FLOOR|axisRVerdict` → 0 hits in
    `frontend/src`; predicate↔prompt agreement pinned by
    `test_the_predicate_and_the_prompt_renderer_never_disagree` (35-case grid, under the autouse GC
    fixture that restores module state); all three verdict words render; suites green (below).
13. **Type-level completeness**: `DeltaTimeframeRow.axis_r` is required, `tsc -b` green proves every
    construction site was updated; parsed rows are rebuilt as literals in the guard, so no extra wire
    key leaks downstream. Old deployed clients ignore the new key the same way (their guard also
    builds literals)—both deploy orders degrade, neither faults, exactly as D381's deploy cell says.
14. **No import cycle, right home**: `reward.py` imports nothing from `booksmart`; `templates.py`
    imports it lazily inside the configure function (the `vol_regime` pattern); the serializer's
    top-level import pulls no AI-layer module, which was D-A2's point. `DeltaUpdate.timeframes`
    defaults to `{}` (`core/types.py:324`), so the bare-constructor case at
    `test_serializers.py:906` serializes clean. 12h/24h context rows, if ever present on a
    DeltaUpdate, get `axis_r: null` (no floor entry) and the frontend only parses the seven keys.
15. **Rules hygiene**: the ✓/✗/~/·/— glyphs in `axisR.ts` render to the user, so they sit inside the
    no-emoji rule's product-output carve-out (same as `telegram/formatters.py`, and the tests
    asserting them mirror `test_telegram_formatters.py`); no `config/` or `skills/` file is touched
    anywhere in the ten commits, so neither live bind mount carries any of this; D381 was allocated
    in `docs/work-inventory.md` (the only allocator); commit subjects pass the seven-rules gate shape.

## Disagreements

Not applicable—single leg by operator ruling. Flagged per the council contract: this review had no
cross-model check, so its blind spots are one model's blind spots.

## Open questions

None blocking. Not re-run by me: `python scripts/vale_changed.py --base 3c6a85b7~1` (the Vale shim on
this host is PowerShell-only; the spec records two deliberate alerts and prose gates are not
correctness). Not measurable yet: live behaviour—nothing is deployed (D381), so the first live DELTA
frame after the next deploy is the real-world smoke, with the restored-frame `—` degradation expected
until it arrives.

## What I verified (commands and results)

- `PYTHONPATH=src python -m pytest tests -q`—**6459 passed, 1 skipped** (375s). Note for the next
  session: the migration test the dispatch warned about
  (`test_0005_covers_all_core_model_tables_not_already_migrated`) is GREEN—the other session's
  `0e48b831`, inside this range, fixed it. Do not go looking for the red.
- `python -m ruff check src scripts tests`—all checks passed.
- `cd frontend && npx vitest run`—**145 files, 1603 tests, all passed** (99s).
- `cd frontend && npx tsc -b --noEmit`—clean.
- D-A4 fuzz harness (scratchpad, old implementation extracted from `git show 3c6a85b7~1`): 80,100
  comparisons over 4 floor sets, **0 mismatches**, for both `_format_reward_check` and
  `_has_below_floor_timeframe`; plumbing proof GC→ES flips the same 5m row between emitted and
  dropped; serializer non-mutation + shape asserts all pass.
- Three shadow-copy mutations: each killed by the named test; shadow restored after each; working
  tree residue check clean (the `main.py`/`episodes/` entries in `git status` are the other
  session's, not this review's).

Effort: max. Single leg; the task's STATUS block records the same.
