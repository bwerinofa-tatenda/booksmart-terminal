# VP bin granularity: council review, Fable leg

```
STATUS: complete
LAST UPDATED: full findings written, verdict PASS; this is the final edit of the run
LEGS: fable: blind review complete (this file). Opus leg runs in parallel elsewhere; I have not seen it.
CONFIRMED: F1, F2, F3 (minors). Attack-1 width-floor claim REFUTED in the code's favour, proof below.
OUTSTANDING: nothing. Open questions listed are unverifiable in this leg, not unfinished work.
```

Subject: commits `04e30dd`, `c4a6c11`, `2fc8d25`, `d21e931` on `main` (base `0ef1234`), the D267/D268
volume-profile bin-granularity work.

Shape of this leg: I am the Fable leg of a two-model council, running blind; an Opus leg reviews the
same diff in parallel. This file is my leg only and contains no consolidation.

**Tooling constraint, declared up front:** the Bash tool is non-functional in this session (foreground
commands do not execute at all; background commands report exit 0 with no output and no filesystem
side effects; verified with an `echo`-to-file probe in the repo root that created no file). So this
leg is built entirely on `Read`/`Grep`/`Glob` over the working tree and the plain-text parts of
`.git`. I could not run `git diff`, pytest, ruff, or any docker probe. Everything below states
whether it was verified by reading code or is unverifiable in this leg.

## Commit chain, pinned from `.git/logs/HEAD` (plain text, read directly)

Reflog lines 1373-1396 give the full chain. In scope:

- `04e30dd` test(vp-bins): pin a vp-owned grid against the heatmap's  (red test, D267)
- `c4a6c11` feat(vp-bins): give the volume profile its own bin width  (D267)
- `2fc8d25` test(vp-bins): pin the three per-product bin widths       (red test, D268)
- `d21e931` feat(vp-bins): refine the three product bin widths        (D268)

Not in scope but relevant:

- Between base `0ef1234` and `04e30dd` sit fourteen commits of the D264/D265/D266 chart vp-hydrate
  and band work (`963065b`..`6d58ca2`). My review reads the four scoped commits' surface only,
  reconstructed from the working tree plus the task record, because the shell is dead.
- `c1b174b` "tasks(vp-bins): stamp the code step with its sha" sits between `c4a6c11` and
  `2fc8d25`. The reflog proves `c1b174b` is a descendant of `c4a6c11`, so an image built at
  `c1b174b` carries the D267 `cluster_ticks` code and knows the key. Whether the deployed image
  actually IS `c1b174b` I cannot measure in this leg (no docker); see open questions.
- `main` moved twice DURING this review: `87c426f` -> `c2bb457` (tasks(vp-band), allocates D269) ->
  `09be52b` (test(vp-band), frontend overlay pin). Both subjects are the other session's vp-band
  work under `tasks/` and `frontend/`, no overlap with the VP src/config/tests files I read, so my
  reads were not torn. The scoped files were at the `d21e931` state throughout.

## Verdict: PASS

No blocker, no major. Three minors, none of which should hold a deploy. A PASS here is defined as no
blocker and no major, per the council brief.

## Cull

16 raw candidate findings -> 3 verified minors, 13 refuted. The refuted set includes the brief's
prime attack (the value-area width floor loosening), refuted in the code's favour with the
quantization argument below.

## Findings

### F1 [minor] frontend/src/features/chart/overlays/hydrate.ts:291-294. Stale comment names a removed mechanism

The comment above `applyVolumeProfile` still says a bucket width typed into the Telegram key-levels
thread "re-tunes `cluster_ticks` at runtime" for the profile. Since `c4a6c11` that is false for every
shipped product: all three templates set `volume_profile.cluster_ticks`, so `owns_bin_size` is true
and `heatmap.set_cluster_ticks` (src/booksmart/indicators/liquidity/heatmap.py:350-361) skips the
profile. The runtime re-bin now exists only for a borrowed (cluster_ticks=None) profile, which no
shipped config produces. Failure scenario: a maintainer diagnosing a frontend width change trusts the
comment and hunts a Telegram input that can no longer cause it, or re-introduces the borrow
assumption in new overlay code. Smallest fix: reword the comment to say the profile owns its width
(D267) and the Telegram bucket only moves the heatmap grid.

### F2 [minor] src/booksmart/indicators/volume_profile/tracker.py:90 with config.py. `cluster_ticks=0` borrows the grid but claims ownership

`from_heatmap_config` resolves the width with `ticks = vp_config.cluster_ticks or
config.cluster_ticks`, so `0` falls through to the heatmap grid, while `owns_bin_size` tests
`cluster_ticks is not None`, so the same `0` reads as owned. A config with `cluster_ticks: 0` (no
template value validation exists; `_section` in products/templates.py checks key names only, and the
env path `VOLUME_PROFILE_CLUSTER_TICKS=0` passes `_pick` because 0 is not None) therefore boots on
the heatmap's width but is never re-binned when a Telegram bucket update moves that width: it is
silently stuck on the boot-time grid while believing itself owned. It also contradicts config.py's
own comment that None "is the only way to ask for" the borrow. No shipped template or env does this;
it is latent, hence minor. Smallest fix: reject `cluster_ticks < 1` at load (one guard in
`load_volume_profile_config` or a `__post_init__` on VolumeProfileConfig), which also closes negative
values, for which `_round_to_bin` arithmetic quietly misbehaves.

### F3 [minor] tasks/vp-bin-granularity.md and the template comments. The "floor binds at the same range" invariant is stated unconditionally but holds only under contiguous occupancy

`cluster_ticks * min_occupied_bins` is unchanged in ticks (GC 160, ES 80, NQ 360), and
tests/indicators/test_volume_profile_tracker.py's
`test_the_floor_binds_at_the_range_it_bound_at_before_the_refinement` pins exactly that, but its
fixture (like the claim) builds contiguous occupancy. Occupancy is what `get_state` counts
(tracker.py:290, `len(self._bins) < min_occupied_bins`), and bins occupy only on trades (seeded bars
spread across their range, so seeding fills gaps; live tape does not). A session whose range clears
the old floor but whose tape skipped whole levels (news gaps, holiday tapes) can now count fewer than
the new floor and go dark where it published before: on ES that is a session with 20+ points of range
but only 5-19 distinct traded 1-point levels. The direction is strictly conservative (the profile
withholds; nothing loosens), the measured ES minimum of 2 old bars was already below the old floor of
5, and the average session (16.8 old bars, the linear model's ~67 new) clears 20 with a wide margin,
so this is a record-accuracy finding, not a code defect. Smallest fix: one qualifying sentence where
the invariant is stated ("same range under contiguous occupancy; a gapped tape can newly withhold,
which is the intended direction").

## Refuted claims (the ones worth recording, with the proof)

**R1, the brief's prime attack: "the value-area WIDTH floor loosened." Refuted; if anything it
tightened at the margin.** The floor is `vah - val < entry_anchor_max_ticks * tick - 1e-9` at
src/booksmart/signals/construction.py:868. `entry_anchor_max_ticks` comes from
LOCKED_PRODUCT_PARAMS (GC 20 / ES 16 / NQ 60, construction.py:60-220), which derives from the
heatmap grid, and D268 deliberately left the heatmap counts at 20/16/60 (config templates greped;
tests/test_es_nq_products.py:355,367 pin ES 16 and NQ 60). So the floor is unchanged in price: $2 GC,
$4 ES, $15 NQ. What changed is the quantum the VA boundaries move in: formerly exactly one VP bin
(floor == 1 bin by identity), now 2 GC / 4 ES / 3 NQ bins. Quantization argument: any VA that failed
the floor before was contained within one old bin's width; on the new grid the same trades spread at
most (ratio-1) new steps, and (ratio-1)*bin_new < ratio*bin_new = floor, so every old failure still
fails. Conversely a VA that straddled an old bin boundary could pass before at exactly one old bin of
measured width and can now measure under the floor, so some marginal cases newly fail. The
construction docstring at :762-842 states all of this honestly and matches the code.

**R2: some consumer still assumes profile bin == heatmap grid.** Swept every consumer; none does.
clustering.py:680-730 re-rounds VP prices onto its own (heatmap) grid before confluence;
level_reaction.py:362 and ai/specialists/fusion.py:62-67 read the heatmap's cluster_ticks, which is
unchanged; the Telegram key-level bucket and construction `level_grid_ticks` (main.py:3006, validated
at construction.py:207) read the heatmap count; frontend
`deriveBinWidth` (overlays/vpProfile.ts:81-93) self-derives the step as the minimum positive
consecutive bucket delta, so it adapts (worst case, a fully gapped profile overestimates the drawn
bar width, cosmetic only); naked-POC logic (analytics.py) is range-based; telegram/formatters.py
prints prices, no grid math. `price_buckets` reach only the WS serializer (:728), history API, the
JSONB snapshot column (core/models.py:298) and the repository, never the prompt builder, so prompt
size is untouched and the payload growth is bounded by occupied bins (~67-80 typical).

**R3: ES's floor of 20 unreachable in a quiet session.** Measured production numbers in the task
record: ES averaged 16.8 old bars, so ~67 new under dense occupancy; 20 clears with margin. The
residual sparse-tape case is F3, direction conservative.

**R4: the test bumps changed what the tests measure.** All four checked arithmetically. Arm 3 of
`test_the_value_area_rebuilt_after_a_session_reset_proposes_nothing` (dominant lot 2000 -> 5000): with
25 bins the total is 6200, the 70% target 4340 <= 5000, so the VA closes on ONE bin and the arm
isolates the WIDTH floor exactly as claimed; at the old 2000 the target would be 62.5% covered and
the band would open to ~6 bins, which matches the in-test comment. The arm asserts its own premise
(`flat_rebuilt` width < floor). The 9 -> 17 bump in the D1 byte-identity test is floor clearance with
the measurement unchanged; test_replay_seeder's 10 -> 17 is correct on its own harness, which
constructs `VolumeProfileTracker(bin_size=0.1)` at :571 so 0.1-steps are one bin each and 17 >= 16;
test_mech_dimensions_volume_profile's `minute % 21` walk (21 distinct $1 prices on bin_size=1.0)
clears the floor of 16 while its assertions concern developing-window None-ness and the classifier,
not width. Positive controls in the floor tests are built by ADDING 16 real trades, not by loosening
a threshold, so the positive-control-is-the-defect trap does not apply.

**R5: the golden-config double-render lets template and dataclass drift.** The fixture pins
cluster_ticks 10 and min_occupied_bins 16 in BOTH renders (golden_config_gc.json:314/322 and
:526/534, heatmap 20 at :147/:237 unchanged), the snapshot test's AUTHORIZED MOVES log carries
exactly moves 5 (cluster_ticks ADDED at None, D267) and 6 (None -> 10, 8 -> 16, D268), and
tests/test_analysis_template.py:214 asserts the GC-template-resolved config equals the clean render,
which forces the pairing.

**R6: the Telegram bucket write-back can still wipe an owned profile mid-session.** The D267 guard is
heatmap.py:350-361 (`not self._volume_profile.owns_bin_size` gates `set_bin_size`), and
tests/test_liquidity_indicator.py:1405-1472 proves both arms: the owned profile survives a runtime
bucket change with `total_volume == 40` intact (the 3303.4 probe separates all three candidate grids
1.0/2.0/5.0), and the borrowed arm (explicit cluster_ticks=None) still re-bins as the negative
control.

**R7: deploy crash-loop via unknown template key (the 2026-08-14 incident shape).** The edited
templates add `cluster_ticks` under `volume_profile`; `_section` (products/templates.py:249-263)
raises TemplateError on unknown keys, so an image WITHOUT c4a6c11 reading these templates would
crash-loop on restart. The reflog proves c1b174b (the claimed deployed image) descends from c4a6c11,
so that image knows the key. Restart-before-rebuild is safe in both orders: a c1b174b image reading
the new templates parses them and picks up the new widths (the intent), and the dataclass-default
change matters only to the golden fixture because all three products resolve templates. The
remaining premise, that the deployed image is in fact c1b174b, is an open question below.

Also refuted along the way: session resets keep the owned grid (`reset_session` at main.py:4387 and
the roll path at :2481 clear bins, never the bin size, matching the docstring); hydrated naked POCs
and prior-day snapshots are plain prices, so old-grid history replays cleanly; no migration is needed
(JSONB column); `_gc_tracker` (test_volume_profile_tracker.py:829-843) derives its grid from the two
real configs rather than hardcoding, so the fixtures move with production.

## Open questions (neither confirmed nor refuted in this leg)

- **Deployed image identity.** The claim that production runs c1b174b comes from the task record's
  DONE line ("All three product containers verify template True config True owns True"). I have no
  docker in this leg. If the deployed image predates c4a6c11, the next restart crash-loops on
  TemplateError (R7's mechanism); the task file's own gate ("do not deploy or restart until both
  legs report") keeps this reversible, because running processes cached the old config at import.
- **Suite, lint and mutations.** The task record says 5813 passed and enumerates 3 D267 + 5 D268
  mutation kills. I could not re-run any of it (dead shell). My arithmetic review of the five D268
  mutants maps each to a named test asserting the mutated fact, but a static read is not a kill.
- **Exact red states of `04e30dd` and `2fc8d25`.** Red-first is evidenced by the commit ordering in
  the reflog and the task record's per-test red reasons; without `git show`/checkout I could not
  re-derive which assertion each red test failed on at its own commit.

## What I verified, and how

All by Read/Grep over the working tree at the d21e931 state (shell dead, so no command output
exists to paste; every line number above is from a numbered `Read`):

- The full VP ownership chain: config.py (cluster_ticks field and comments), tracker.py in full
  (`from_heatmap_config`, `owns_bin_size`, `set_bin_size`, the get_state floor gate at :290,
  ungated `_price_buckets`), heatmap.py:350-361, analytics.py in full (VA expansion over occupied
  bins, HVN/LVN separation on the new bin size, range-based naked POCs).
- Both live wiring sites in main.py: the single tracker construction (:2331-2334, loader-built
  config so None can never reach production), `level_grid_ticks` (:3006), the Telegram write-back
  (:3309), both session resets (:2481, :4387).
- All three templates (widths 10/4/20, floors 16/20/18, heatmap 20/16/60 unchanged),
  products/templates.py:120-280 (VolumeProfileTemplate field, `_section` unknown-key raise),
  config.py:618-640 and :800-840 (`_pick` precedence, env name).
- The signal path: construction.py :60-220, :740-920 (the :868 floor and its docstring), :960-1090
  (Tier-C magnets are positions only), :1780-1840 (grid_reach from locked params).
- Every consumer named in R2, plus the frontend overlay chain (vpProfile.ts, useOverlayData.ts:369,
  hydrate.ts:277-320).
- The test surface: test_volume_profile_tracker.py (D267 red tests, `_resolved_vp` through the real
  loader, per-product width pins, the 80/160/360 range test, `_gc_tracker`),
  test_config_golden_snapshot.py in full plus the fixture, test_analysis_template.py:214,
  test_liquidity_indicator.py:1405-1472, test_context_engine_excursion_onset.py (arm 3 and the D1
  byte-identity test), test_replay_seeder.py:485-545 with its :571 harness,
  test_mech_dimensions_volume_profile.py:1-130, test_es_nq_products.py:352-370.
- The chain of custody: `.git/logs/HEAD` (reflog) and `.git/refs/heads/main`, read as plain text.

Not verified: anything requiring a process to run. pytest, ruff, mutation re-runs, `git diff`
against the base, and every docker probe. Those gaps are declared, not papered over.
