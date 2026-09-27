# Deploy batch 3 review (2026-09-27)

```
STATUS: complete
LAST UPDATED: 2026-09-27T17:31:21Z
TOOLS: Bash tool dead (returned empty on `git rev-parse HEAD`); PowerShell live and used for
  every command (`git rev-parse HEAD` in bs-batch3 printed db67d85d6968519d8ac7d5bd6f19dbac345eae8f).
  Mutants were applied in a scratch copy of the tree (`git archive db67d85d` of src, tests, config,
  skills, scripts, alembic), never in a shared worktree. Frontend was not extracted, so no vitest
  mutant was applied; every frontend claim below is labelled analytic where it was not executed.
RANGE: batch-0927c at db67d85d (bs-batch3 worktree); rows 8 592bb0c4..d3c3eae5,
  9 ad6fca2a..a132126d, 10 65cf4bda..974e9868, 11 4aadebb3..a1a309e7;
  merges 727adb9f fab29e8c 4f70039b db67d85d; batch base bb08f13e
DONE: rows 8, 9, 10, 11 read against their plans; merges checked; mutants applied for rows 8, 9, 11;
  hygiene and comment-budget gates run over bb08f13e..db67d85d; report written
NEXT: none (caller adjudicates)
```

**Revision read:** `db67d85d` (branch `batch-0927c`). Every `file:line` below resolves with
`git show db67d85d:<path>`.

**Verdict: ship after fixes.** No blocker and no crash-loop risk found. Two should-fix items: one
is a change a trader sees that row 11's plan doesn't state (finding 1). The other is an unpinned
arm on the signal-emission path in row 8 (finding 2), which is exactly the arm the plan measured as
changing an emission.

## Findings

### 1. Should-fix, row 11: the whole book now reaches two "block nearby" flags that have no size floor

- **Where:** `frontend/src/features/structure/keyLevels.ts:113` (Structure page BLK column),
  `frontend/src/features/chart/overlays/keyLevels.ts:134-146` (chart key-level `+RESTING` suffix),
  fed by `useStructureLive.ts:253` and `useOverlayData.ts:592` from `COB_SNAPSHOT.blocks`. Defaults
  at `frontend/src/store/overlaySettings.ts:181-182`: `labelResting: true`, and
  `cobGear: { minBlockSize: 0, dedupEpsilonTicks: 3 }`.
- **Defect:** both flags mark a key level when *any* COB block sits within 3 ticks of it. Neither
  one reads `minBlockSize` or any other size floor. Before row 11, the display path sent the 120
  largest blocks within the window of ±$100 (GC). After row 11 it sends the whole book, up to 6000
  levels (`cob.py:56-74`). The plan says "Zero frontend changes" and "Off-screen blocks cost bytes
  and nothing else" (`tasks/resting-column-window-and-cap-plan.md:125-127, :157`). It only
  considered the chart's resting column, where the gear filters by size. These two consumers are
  not in the plan.
- **Size of the change (analytic, not executed):** the plan's own measurement is about 716 GC
  levels inside ±$51, which is about 70% of the 0.1-tick prices in that band. Assuming the levels
  are independent, the chance that a 7-tick window (±3 ticks) is empty is about 0.3^7 ≈ 2e-4. So
  BLK ✓ and `+RESTING` go on for essentially every key level inside the book. Before the change,
  120 blocks spread over about 2000 ticks put roughly 0.4 blocks in a 7-tick window, so about a
  third of levels were flagged. The flag stops telling the trader anything.
- **Failure scenario:** after the deploy, a GC trader on the Structure page sees BLK ✓ on every
  key level near price, and on the chart sees `POC · … +RESTING`, `VAH +RESTING` and so on for
  every level. They read it as "a resting block defends this level" when a 1-lot is the only
  thing there.
- **Fix:** gate both cross-references on a size floor. Two candidates: the chart's
  `cobGear.minBlockSize`, which is 0 by default, so this alone doesn't fix the default view; or the
  product's signal floor (GC 20, ES 300, NQ 50), which is no longer on the wire because
  `block_min_size` now publishes 1. Which floor to use is a UI decision, so it goes to the
  operator. The alternative is to hold row 11 until that decision is made.
- **Test that would pin it:** a vitest on `buildKeyLevels` and on the chart `keyLevels` composer.
  Give them a dense book of size-1 blocks around a level plus one large block elsewhere, and
  assert that the level with only small blocks near it gets `blk === false` and no `+RESTING`.

### 2. Should-fix, row 8: R3b's MODERATE→WEAK arm is unpinned. The mutant survived the whole ai, signals and indicators suites (applied)

- **Where:** `src/booksmart/ai/mech_directive.py:759-764`. The only R3b downgrade test is
  `tests/ai/test_mech_directive.py:975-983`, which starts from STRONG (`case(3)`).
- **Evidence (applied in the scratch tree, then reverted):** mutant M1 changed
  `"MODERATE": "WEAK"` to `"MODERATE": "MODERATE"`.
  - Against the three row 8 test files: 250 passed.
  - Against `tests/ai tests/signals tests/indicators`: `2520 passed, 1 skipped`, rc 0.
- **Why it matters:** this arm is on the signal-emission path. Per the plan's OPEN item
  (`tasks/divergence-gate-2026-09-22.md:200-205`), it is the one step the replay found changing an
  emission: attempt 23520, a GC LONG at MODERATE, drops to WEAK, and the emission score falls
  below the 2.5 floor. The plan's step 8.2 reports "downgrade map deleted 2" as killed. Deleting
  the whole map is killed by the STRONG arm alone, so the MODERATE entry was never tested on its
  own.
- **Failure scenario:** a later edit to the map (a copy of R5's map, or a "only downgrade strong
  signals" simplification) silently lets MODERATE divergent continuations emit again. That undoes
  the one measured effect of D610, and the tests stay green.
- **Fix:** add a MODERATE arm to the parametrised test. A continuation at MODERATE plus
  `delta_divergent_timeframes=("5m",)` must come out WEAK, with the same regime and bias and an
  `R3b ` rule fired. Re-run M1 to confirm the kill.

### 3. Note, row 8: "stays out of `p -= 0.05`" is a DECIDED item with no pin (applied)

- **Where:** `mech_directive.py:757` (the comment) and `:775-776`.
- **Evidence (applied):** mutant M2 changed the condition to
  `if r5 or r7 or inputs.delta_divergent_timeframes: p -= 0.05`.
  - Against the three row 8 files: 250 passed.
  - Against the wider three directories: `2520 passed, 1 skipped`.
- **Why it matters:** the plan (`:172-177`) calls primary_p "a calibrated number" and moving it
  "a third effect nobody asked for". Nothing stops that from happening.
- **Fix:** in `test_r3b_drops_a_continuation_one_tier_and_keeps_its_side`, assert that
  `flagged.primary_p` equals what an unflagged MODERATE with the same inputs produces. That is
  0.55 plus the COHERENT 0.05, if the fixture is COHERENT; read it off the fixture rather than
  hard-coding it.

### 4. Note, row 10: on the evening of a Monday holiday, presets clamp to Friday's close (analytic, not executed)

- **Where:** `frontend/src/products/tradingCalendar.ts:39-49` and `:100`.
- **Defect:** `isOpenIgnoringBreaks` rejects the calendar date if it is a holiday. On 2026-09-07
  (Labor Day), Globex reopens at 18:00 ET for Tuesday's trade date. From 18:00 to 24:00 ET the
  date is still 09-07, so `presetRange` sets `end` to Friday 09-04 at 17:00 ET, and a trader who
  opens 1D that evening sees Thursday and Friday instead of the live session. This mirrors
  `MarketHoursSpec.is_open` clause for clause, as the plan intends, so the server has the same
  reading. It affects a few hours a year, so it is a note. It is also a question for whoever owns
  `MarketHoursSpec`.

### 5. Note, row 10: two calendar boundaries have no test arm (analytic, not executed)

- **Where:** `tradingCalendar.test.ts` has no instant on a Sunday before 18:00 ET. Its Friday case
  is an hour after the close (`:31-34`), not at 17:00 exactly.
- **What would survive (analytic):** deleting the Sunday-before-open clause (`tradingCalendar.ts:47`),
  and changing `>=` to `>` on the Friday close (`:46`).
- **Why it's only a note:** this is display code, outside the paths where the full mutation
  routine binds. The committed red and green tests are the bar there, and they exist.
- **Fix:** add a case at `2026-09-20T16:00:00Z` (Sunday, 12:00 ET) that expects `end` at the
  Friday close, and one at exactly `2026-09-18T21:00:00Z`.

### 6. Note, row 10: presets are disabled until the new image serves `market_hours` (analytic)

`RangePicker.tsx` disables every preset when `cal === null`. If the frontend `dist` is swapped
before the product containers serve the new HELLO, the presets go grey for every product until
the recreate. `scripts/deploy.ps1` builds, migrates, then recreates and swaps in one run, so this
only happens if the steps are split. It is a disabled control, not a crash. Mention it in the
deploy note.

## Rows with nothing further

- **Row 9 (placement path): no finding.**
  - M9a, the `status != "ACTIVE"` gate moved back above the sampler, was killed by the three
    off-grid F1 tests in `tests/ai/test_orchestrator_lifecycle.py` (3 failed, applied).
  - M9b, the point-zone fallback replaced by `return`, was killed by the two mech-candidate tests
    in `tests/ai/test_mech_candidate.py` (2 failed, applied).
  - The merge `727adb9f..fab29e8c` on `orchestrator.py` equals row 9's own diff. Batch 2's only
    orchestrator hunk is a comment (`:3968-3972`).
- **Row 11 apart from finding 1: no finding.** The plan's four mutants were all applied, and each
  was killed by its named test in `tests/test_liquidity_cob.py`:
  - M1, window dropped from `replace`: `test_display_snapshot_keeps_a_level_outside_the_signal_window`.
  - M2, cap back to 120: `test_display_snapshot_is_not_truncated_to_120`.
  - M3, `float('inf')` window: `test_display_snapshot_window_converts_to_an_integer`.
  - M4, `get_cob_context` built through `display_cob_config`: both context tests.
  - The `test_new_events.py` failures in that run are a harness artefact: the scratch tree has no
    `frontend/contract`, and they fail identically under every mutant.
- **Gates run over `bb08f13e..db67d85d`, both rc 0:** `scripts/test_hygiene.py --range` and
  `scripts/comment_budget.py --range`. Each pass prints nothing, so the rc was printed alongside
  it to show the shell was alive.

## Suspicions checked and refuted

| Suspicion | What I checked | Result |
|---|---|---|
| Row 8 prefactor changes which verdicts reach `classify_cumulative_delta` | The comprehension at `mech_dimensions.py:321-328` against the renderer at `prompt_builder.py:2036-2049`: same conditions, same order | Equivalent |
| Row 8 R3b fires on reversals | M3 (fire on any non-BALANCE regime), applied | Killed by `test_r3b_leaves_a_reversal_alone` |
| Row 8: an unknown rule id `R3b` breaks the digest or the repository | `repository.py:1315` and `_build_digest` `[CONFLICT rid]` at `:1104` | Both handle an unknown id |
| Row 9: a mech signal with `entry_price` None crashes the sampler after the point-zone fallback | `path_metrics.py:148-151`: `initialize` returns None when a bound is None | No observer is attached; safe |
| Row 9: sampling non-ACTIVE signals persists a stale status | `_sample_placement_path` (`orchestrator.py:4307-4335`) persists the same in-memory dict that every status flip mutates (`:1234`, `:3614`, `:4189`, `:4231`) | No second writer found (analytic) |
| Row 9: the sampler runs forever on terminal signals | `observe` returns early on TERMINAL (`path_metrics.py:224`) | Bounded |
| Row 10 HELLO crash-loops ES or NQ | All three products use `America/New_York`, `18:00`/`17:00` and `CME_HOLIDAYS_2026` (`cme_holidays.py:12-22`) | Safe |
| `974e9868` touched an assert | Diff of the three test files | ARRANGE only; no `expect` line changed |
| Batch 2 and row 10 conflict in `events.ts`, `guards.ts`, `guards.test.ts` | Merged diffs against row 10's own diffs | Hunks are disjoint (batch 2: UOA, `pc_ratio`) |
| Row 11: the `1e6` window marks every block `far_unverified` | `far_unverified` is not serialised (`serializers.py:819-822`), and the Telegram COB post builds on a bare `CobConfig()` at `main.py:359` | No reader sees it |
| Row 11: 6000 blocks overflow the wire cap | `_COB_MAX_BINS = 120` caps `bins` only (`serializers.py:793, :817`); `blocks` is uncapped by design | As planned; about 165 KB per frame, which the plan accepts |

## Scope notes (taste; discount accordingly)

- Row 11 edits a docstring in `heatmap.py:509-513`, though the plan says "no other file". The old
  docstring had gone stale because of the change, so the edit is justified.
