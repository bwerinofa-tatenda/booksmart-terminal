# NEEDS-FIXES

Reviewed the scoped change through `9d3315c4`. The scoped files have no later committed or working-tree changes. I agree with the premise: a SWEEP label must require one-sided flow, and displacement bands derived from ordinary sub-minute vibration could make BROKEN true by construction.

## Findings

### MAJOR - The band cooldown neither cancels an existing cluster nor safely isolates independent levels

Files: `src/booksmart/indicators/absorption/detector.py:176`, `src/booksmart/indicators/absorption/detector.py:293`, `src/booksmart/indicators/absorption/detector.py:639`, `tests/test_absorption_detector.py:1186`

Concrete failure scenario: two one-sided candidates are already pending at 3350.0 and 3350.2 with `hold_band_ticks=3`. One mid-price move breaks both. `_scan_impact()` takes a snapshot of every candidate key and continues through it. The first `_emit_sweep()` installs the cooldown, but `_scan_impact()` does not consult that cooldown and `_apply_cooldown()` does not retire the neighboring pending candidate. The same pass therefore publishes a second sweep. A read-only reproduction against the reviewed code produced:

```text
pending_before_break [3350.0, 3350.2]
published_prices [3350.0, 3350.2]
pending_after_break [3345.0]
```

This is the exact cluster shape the new cooldown says it fixes. The new test arms only one candidate, emits it, and then tries to arm a neighbor, so it cannot expose the existing-candidate path.

The inverse path also loses information. Once a level is cooling, `on_trade()` stops accumulating its already-pending candidate, but `_scan_impact()` and deadline finalization continue to evaluate that stale candidate. New candidates are suppressed for 30 seconds across:

- GC: 13 price levels, +/- 0.60, a 1.20 total span.
- ES: 5 price levels, +/- 0.50, a 1.00-point total span.
- NQ: 27 price levels, +/- 3.25, a 6.50-point total span.

`hold_band_ticks` measures final mid-price displacement from a candidate anchor. It is not evidence that every traded level within that radius is the same event. The NQ change therefore mutes up to 27 distinct levels based on a statistic calibrated for a different purpose, while still allowing already-pending duplicates through.

Specific fix: make cluster deduplication one coherent state transition. Establish a separately measured spatial dedupe radius, then on emission retire existing candidates and accumulators inside that radius before the current scan proceeds, and block new promotion there until the maximum cooldown expires. Add a test that pre-arms two candidates inside the radius before one break and proves only one event is published. Also test that a candidate outside the measured radius continues accumulating and can emit. Do not derive the radius from `hold_band_ticks` unless tape measurement establishes that equivalence for each product.

### MINOR - The ES and NQ production band values are not pinned by any test

Files: `config/templates/es-draft.yaml:13`, `config/templates/nq-draft.yaml:13`, `tests/conftest.py:44`

Concrete failure scenario: `break_band_ticks: 95` can drift to `9.5`, or ES `13/2` can be transposed, and all new calibration assertions still pass. The shared fixture pins only GC's `40/6`. A repository search at `9d3315c4` finds no test assertion for ES `13/2` or NQ `95/13`.

Specific fix: add a parameterized test that resolves each product's real profile and template through `load_absorption_config(..., tick_size=product_spec.tick_size)` and asserts `(break_band_ticks, hold_band_ticks)` is GC `(40, 6)`, ES `(13, 2)`, and NQ `(95, 13)`. Assert the resulting price widths too, which pins the ProductSpec tick injection at the same seam.

### MINOR - The accumulator-history test does not exercise the qualifying side of the new guard

Files: `src/booksmart/indicators/absorption/detector.py:656`, `tests/test_absorption_detector.py:1214`

Concrete failure scenario: `_record_accumulator_volume()` can be changed to reject every retired pre-candidate accumulator and `test_tiny_accumulator_does_not_feed_the_adaptive_floor` still passes. Its negative arm proves a two-lot accumulator is excluded. Its supposed positive arm sends 60 lots through promotion and `finalize_overdue()`, which appends through `_finalize()` at `detector.py:403`, not through `_record_accumulator_volume()`.

Specific fix: with `trigger_volume=50`, retire sub-trigger pre-candidate accumulators on both sides of the 10 percent boundary. Assert four lots is absent and five lots is present in `_volume_history`. Mutation-check by making `_record_accumulator_volume()` reject all totals; that new positive assertion must fail.

### MINOR - The promise to preserve a later overlapping cooldown expiry is untested

Files: `src/booksmart/indicators/absorption/detector.py:649`, `tests/test_absorption_detector.py:1186`

Concrete failure scenario: removing the `until > existing` guard lets a later emission with an earlier timestamp shorten an existing cooldown. This is possible with out-of-order exchange timestamps, which this detector explicitly accepts. None of the cooldown tests seeds an overlapping later expiry, so the regression remains green. The band behavior is also asserted only through the IMPACT sweep site, not the REJECTED and HELD emission sites changed in the same commit.

Specific fix: seed a band level with a later expiry, apply an earlier expiry, and assert the later value remains. Parameterize the band-wide wiring assertion across IMPACT, REJECTED, and HELD emissions.

### MINOR - The restructured golden gate does not protect the WP0 values it says it preserves

Files: `tests/conftest.py:44`, `tests/conftest.py:54`

Concrete failure scenario: the two band keys can be removed from, or changed inside, `tests/fixtures/golden_config_gc.json` and both byte-equivalence tests still pass. The helper filters the keys out of both inputs and asserts only that the resolved live config equals the new `40/6` values. It never asserts that the WP0 fixture still records the old `5/3` values.

This does not allow unrelated runtime-config drift through: every other key, including extras and omissions, remains covered by exact dictionary equality. The weakness is confined to the two excluded historical values.

Specific fix: keep the current resolved-config assertion and additionally assert the WP0 input contains exactly `{"break_band_ticks": 5.0, "hold_band_ticks": 3.0}` for those keys.

## Review axes

- **a) Pending-state exits: clean.** A mixed break remains pending, but every candidate has a promotion-relative deadline. `on_trade()` pops due candidates before other work, and `main.py:5637-5649` runs `finalize_overdue()` every 10 seconds even without another trade. `_scan_deadlines()` pops before finalization, so a quiet mixed-break candidate becomes a `mixed-break` fizzle and cannot leak indefinitely. With the loop healthy, retention is bounded to the 45-second window plus scheduler delay.
- **b) Statistic and window: clean.** Dominant share `max(buy, sell) / total >= 0.60` is equivalent to absolute volume-delta ratio `>= 0.20`. It is computed over the full candidate burst, including the pre-promotion accumulation. That whole-life semantic matches the stated behavior: a promotion-time one-sided candidate can become mixed and stop qualifying, while a mixed candidate can later become one-sided and resolve. The stricter RATIO path remains separate at volume-delta ratio `> 0.70`.
- **c) Cooldown band: not clean.** See the MAJOR finding and the overlapping-expiry coverage finding. `int(hold_band_ticks)` is the correct floor for prices constrained to a whole-tick grid; the defect is using the hold displacement as the dedupe radius and applying it inconsistently to existing state.
- **d) HELD/BROKEN mix: clean in downstream code.** I traced the mechanical liquidity predicates, bias tracker, specialist context, session snapshot, episode subscriber, persistence, WebSocket, and Telegram paths. They consume individual outcomes or raw counts. None enforces a HELD:BROKEN ratio or an absolute event-rate threshold. The mix and rate will change, but no coded downstream assumption is violated.
- **e) Neighboring template values: clean apart from cooldown coupling.** Tick-adjusted break/hold widths are GC `4.00/0.60`, ES `3.25/0.50`, and NQ `23.75/3.25`. The 45-second confirmation window matches the calibration scaling. `sweep_min_volume` and `sweep_ratio_threshold` still provide the separate RATIO exit before the much wider IMPACT band. I found no unit or reachability contradiction with trigger volume or the confirmation window. Reusing hold width for cooldown is the inconsistency already reported under c).
- **f) Golden-config restructure: mostly clean.** Only the two named GC keys are excluded; missing, extra, or changed unrelated keys still fail. The shared fixture prevents the two gates from drifting apart. The historical WP0 values themselves are unpinned, as reported above.
- **g) Units: clean.** Detector arithmetic is in ticks and multiplies by ProductSpec tick size only when producing price impact or tick-grid cooldown levels. `main.py:2538-2542` injects GC 0.10 and ES/NQ 0.25 through `load_absorption_config`; templates do not supply tick size.
- **h) Test quality: not clean.** The one-sided detector and bias guards have useful positive, negative, boundary, missing-field, and deadline tests. The cooldown cluster test misses pre-existing candidates; ES/NQ literals are unpinned; the accumulator positive arm takes the wrong path; the max-expiry guard and two emission-site band wirings are unpinned; and the excluded WP0 values are not asserted.

## Verification

- Read-only duplicate-cluster reproduction: two pending candidates two ticks apart published two IMPACT sweeps in one scan.
- `PYTHONPATH=src python -m pytest -p no:cacheprovider tests/test_absorption_detector.py tests/test_bias_tracker.py -q`: **78 passed**.
- The broader four-file scoped run reached **95 passed** but had 25 `tmp_path` setup errors because the sandbox denied both the user temp directory and `C:\tmp`.
- `python -m pytest tests -q`: **6495 passed, 27 skipped, 9 failed, 149 errors**. The full gate is not clean; the errors are dominated by the same sandbox `WinError 5` temp-path failures, and concurrent out-of-scope work is present.
- `python -m ruff check --no-cache` on the seven scoped Python files: **All checks passed**.
- `python -m ruff check --no-cache src scripts tests`: one out-of-scope F401 in `src/booksmart/episodes/detectors/loading.py:52`, the concurrent episode path the prompt excludes.
