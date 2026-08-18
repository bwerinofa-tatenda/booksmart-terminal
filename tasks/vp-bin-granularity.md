# VP bin granularity: the volume profile gets its own grid

VP/DP Phase B OPEN item B, opened as its own item on 2026-08-18 because it is backend work with no
overlap with the band redraw and it has to run first: judging a new bar composition on seventeen fat
bars is judging the wrong picture.

The operator's ask, 2026-08-17: **at least three times finer on NQ, ES to match, GC to be checked.**

---

## STATUS

**STATUS:** council reported NEEDS-FIXES, four majors and no blocker. **Major 1 is CLOSED**
(D270, `4559fb3`); majors 2, 3 and 4 are open and are what the deploy waits on. Major 4 is
already established as a deploy gate rather than a live incident, so nothing is wrong on the
running system today.
**LAST UPDATED:** 2026-08-18, at the major-1 close.

**DONE**
- Measured the real granularity per product from production rather than reading it off the bin
  widths. See "What the operator is actually seeing" below; the answer reverses the plan's premise.
- Refuted the second half of Phase B's OPEN item B, which claimed the gutter plan's row ladder was
  never built. It is built, and it is a different ladder.
- Read the deploy hazard end to end: `_section` (`products/templates.py:249-263`) raises
  `TemplateError` on an unknown key, so a template gaining `cluster_ticks` ahead of its image
  crash-loops every product on the next restart. That is the 2026-08-14 incident exactly.
- `04e30dd` the four red tests on their own. Two are red (no `cluster_ticks` field); the two
  fallback tests pass on purpose and are the byte-identity guard rather than the red half.
- `c4a6c11` the code. `VolumeProfileConfig`, `VolumeProfileTemplate` and `VolumeProfileSettings`
  gain `cluster_ticks: int | None = None`; `from_heatmap_config` prefers it; a read-only
  `owns_bin_size` property; the guard at `heatmap.py:356`. Three mutations, three kills, and the
  first mutant exposed a probe price that could not separate a 1.0 grid from a 2.0 one, which is
  now 3303.4 and separates all three grids in play. Full suite 5809 passed, ruff clean. D267 and
  D268 allocated; the golden fixture gains `"cluster_ticks": null` under authorized move 5.
- Deployed at `c1b174b`, `-Force` because a second session holds 8 dirty tracked files (6 markdown
  and 2 frontend test files, none of which reach either artifact; `npx tsc -b` returned 0 first).
  Health gate green on all 5 app containers, infra untouched so no tape was lost. All three product
  containers verify `template True config True owns True`, so a template may now safely name a count.
- `2fc8d25` the four red tests on their own: the three template resolutions and the dataclass pair.
- The three templates, the dataclass defaults, the golden fixture under authorized move 6, and the
  suites that carried the old grid. Five mutations, five kills: dropping the explicit borrow in
  `from_heatmap_config` (1 test), ES's width back on the heatmap grid (2), NQ's floor left unscaled
  (2), NQ's count put in the heatmap section instead of the volume-profile one (2), and the dataclass
  floor drifting from GC's template (3). Full suite 5813 passed, ruff clean.
- **The council reported, both legs, and it is NEEDS-FIXES.** Fable PASS, no blocker and no major,
  three minors, committed at `98c9fd6`. Opus NEEDS-FIXES, four majors and seven minors, committed at
  `6e015f1`. A PASS is no blocker and no major on EITHER leg (D252), so the pair does not pass and
  the four majors are the work. Opus ran with a dead `Bash`, so every one of its findings is a
  `Read`/`Grep` argument and each is re-measured before it is acted on.

- **Major 1 CLOSED, D270.** `fba9940` the two red tests alone, `4559fb3` the fix. A tier-C
  structure row whose tags are all VP tags is the profile restated on the coarser grid and no
  longer enters the catalogue; it is skipped BEFORE the magnet is built, because the two prices
  are now further apart than any tolerance the dedupe can carry without collapsing genuinely
  distinct levels. Three row kinds are deliberately kept, since the skip's failure mode is
  deletion: a `confluence` row carries book evidence, a MIXED row stands partly for a historical
  hi/lo that block 2 never re-emits, and a tagless row names no evidence at all. **Four mutations,
  four kills, and two survived first and drove the fixture rather than the reverse** (the
  `level_type` guard, and `bool(tags)`, whose removal deletes every tagless row because `all([])`
  is vacuously True). Full suite 5815 passed, 27 skipped, ruff clean.
- **Major 4 re-measured and it is a DEPLOY GATE, not a live incident.** All three product
  containers report `StartedAt 2026-08-17T23:23:08Z`, while `gc-default.yaml` was written at
  `23:47:51Z`, `es-draft.yaml` at `00:05:57Z` and `nq-draft.yaml` at `00:07:23Z`. Every template
  landed 25 to 44 minutes AFTER its container started, so the running processes cached the old
  grid and the nine prompt renderings are still accurate today. They become false at the restart,
  which is the deploy this item is holding.

**NEXT**
0. **Work Opus majors 2, 3 and 4. This is what the deploy waits on; major 1 is done.**
   Read `docs/vp-bin-granularity-council-opus.md` for the full argument on each; citations resolve
   against `d21e931`, so use `git show d21e931:<path>` if the working copy has moved.
   1. `signals/construction.py:1002-1068` with `liquidity/clustering.py:417-418,704,712,758`. Every
      VP structure enters the magnet catalogue twice, once per grid, and the 1-tick dedupe in
      `_usable_magnets` no longer collapses the pair. `H9_TARGET_UNSOURCED` gets two chances at one
      target, so a gate LOOSENS, and `H9_DUPLICATE_MAGNET` is an object-identity check (`:1489`) that
      cannot see it. Live through `_recipe_stops` (`orchestrator.py:4215-4236,4292`).
   2. `volume_profile/tracker.py:271,278`. `min_separation` and `grid_step` are `self._bin_size`, so
      HVN de-clustering and the LVN walk step moved with the grid; `lvn_max_pct` can now be satisfied
      by an unoccupied hole rather than a measured valley. A design call, so it is recorded.
   3. `volume_profile/config.py:24-35`. The `cluster_ticks * min_occupied_bins` invariant is wrong
      twice: n bins span `(n-1)w`, and the floor is a SET CARDINALITY, so a sparse tape tightened 4x
      on ES. This is the same qualification the Fable leg raised as its minor (c), from the other end.
   4. Nine live prompt renderings (`ai/prompt_builder.py:173,188,204`, `skills/{gc,es,nq}/market_macro.md:40`,
      `skills/{gc,es,nq}/trader_expert.md:49`, `skills/specialists/volume_profile.md:15`) print the
      heatmap's width as the profile's and instruct the model to discount a coinciding level. Confirm
      first whether the text is false TODAY or only after the restart: the six skills files are on the
      live bind mount, but the processes still hold the old grid, so the assertion may still be true
      until step 2 lands. That answer decides whether this is a deploy gate or a live incident.
   Then the three Fable minors: the stale `hydrate.ts:291-294` comment, the `cluster_ticks < 1`
   rejection at load (which is Opus minor `tracker.py:88-100` from the other side, so one fix), and
   the contiguous-occupancy qualifier this file's own DECIDED block needs.
1. Then deploy: `$env:CADDY_DOMAIN='localhost'; .\scripts\deploy.ps1 -Force`. `-Force` because the other
   session holds dirty tracked files; check first that none of them reach either artifact, and run
   `cd frontend; npx tsc -b` before the build so their edits cannot abort it. `CADDY_DOMAIN` is
   deliberately not in `.env.prod`; read the live value with
   `docker inspect booksmart-caddy-1 --format '{{range .Config.Env}}{{println .}}{{end}}' |
   Select-String '^CADDY_DOMAIN='` rather than rendering the compose file, which prints `.env.prod`
   in full.
2. `config/` is a live bind mount, so the three templates are ALREADY inside the running containers.
   The deployed image reads `cluster_ticks` (D267 shipped at `c1b174b`), so nothing crash-loops; what
   the restart decides is only when each process picks the new grid up.
3. Then the band redraw as its own item, carrying rulings 1, 2, 3, 4, 6, 7 and 8; then the crosshair
   volume and delta readout (D266).

**DECIDED**
- **The chosen widths, and the reasoning is a target BAR COUNT rather than a target width.**
  GC 20 to 10 ticks ($1.00), ES 16 to 4 ticks (1.00 point), NQ 60 to 20 ticks (5.00 points). That
  is NQ exactly three times finer as asked, and it lands the three products within 20% of each
  other on bars drawn, which is what "ES to match" has to mean once the measurement below is read.
- **`min_occupied_bins` scales with the refinement**, GC 8 to 16, ES 5 to 20, NQ 6 to 18, so the
  participation floor keeps binding at the same amount of RANGE it binds at today. Leaving the
  counts alone would publish the profile two to four times earlier in the session, which is a
  behaviour change nobody asked for.
- **The dataclass defaults move with `gc-default.yaml`: `cluster_ticks` `None` to 10 and
  `min_occupied_bins` 8 to 16.** This was decided the other way first and the first answer was
  wrong, so the reasoning is written down. The argument for leaving the defaults alone was that a
  non-None `cluster_ticks` makes `owns_bin_size` report a choice nobody made for a tracker built
  through `from_heatmap_config(hm)` with no config, since `__init__` then fabricates a
  `VolumeProfileConfig()`. What refutes it is `tests/fixtures/golden_config_gc.json`, which renders
  this config TWICE, once clean and once through the resolved GC template, so one key cannot hold
  two answers; authorized move 3 is the precedent, where `svi.ema_enabled` moved on the dataclass
  for exactly this reason. The `owns_bin_size` objection is closed at its source instead:
  `from_heatmap_config` builds `VolumeProfileConfig(cluster_ticks=None)` explicitly when handed no
  config, so the borrow is stated rather than inferred from a field default. Consequence: the
  fixture takes both values under authorized move 6, and `gc-default.yaml`'s "must stay equal to the
  dataclass default" comment is kept and extended rather than removed.
- **One grid, not two.** The display does not get a separate coarser grid from the one the POC,
  the value area and the naked-POC magnets are computed on. Two profiles is complexity nobody
  asked for and it would let the picture and the signal disagree.

**OPEN**
- The four majors above, and only the second is a genuine design question. The other three are
  defects with a stated fix.
- Whether the deployed image really carries D267. Both legs raised it and neither could run a shell;
  the DONE block says `c1b174b` deployed with all three containers verifying
  `template True config True owns True`, which answers it, but that was measured before the council
  and is worth one re-run before the next deploy.
- The live-geometry consequence in the last section is recorded rather than open: it is the
  operator's own ask carried through, not a call left hanging.

---

## What the operator is actually seeing, measured

Phase B's OPEN item B reasons from the bin WIDTH: GC $2.00, ES 4.00 points, NQ 15.00 points, and
concludes *"NQ is by far the coarsest, which is why it is the one that was noticed"*. Widths are not
comparable across instruments at different price levels. What the trader sees is the number of BARS
in the band, which is the number of occupied bins.

Production, `public.volume_profile_snapshots`, 30 days, sessions carrying more than 1,000 contracts:

| instrument | sessions | avg bars drawn | min | max | avg session range |
|---|---|---|---|---|---|
| ESU6 | 20 | **16.8** | 2 | 45 | 66.13 points |
| NQU6 | 19 | **26.9** | 3 | 66 | 411.80 points |
| GCQ6 | 7 | 36.1 | 5 | 59 | $75.97 |
| GCZ6 | 9 | **38.4** | 3 | 77 | $81.16 |

**ES is the coarsest product, not NQ, and by a wide margin.** The three widths are within 10% of
each other as a fraction of price (GC 0.045%, ES 0.051%, NQ 0.050%), so the width table was never
going to show this; what separates the products is how much range each one covers in a session
relative to its own price.

That does not contradict the operator, who reported what they saw on the product they were looking
at. It changes what "ES to match" can mean: matching ES's REFINEMENT FACTOR to NQ's leaves ES at
half NQ's bar count, and matching its bar count is what makes the three bands look like one product.

## The chosen numbers

Target about 80 bars on an average session, which is a fine histogram rather than a bar chart and
is what a volume profile is read as on every other platform.

| product | ticks now | width now | bars now | ticks after | width after | bars after | factor |
|---|---|---|---|---|---|---|---|
| GC | 20 | $2.00 | 38 | **10** | **$1.00** | ~74 | 2x |
| ES | 16 | 4.00 pts | 17 | **4** | **1.00 pt** | ~67 | 4x |
| NQ | 60 | 15.00 pts | 27 | **20** | **5.00 pts** | ~81 | 3x |

Every one of the three is a round unit in its own product's quote convention, which matters because
these prices are read aloud: a dollar on gold, a point on ES, five points on NQ.

Row height at those counts: at a plot height near 700 px covering one session's range, 80 bars is
about 8.7 px per row, and the drawn bar is `ROW_FILL` 0.74 of that, so about 6.4 px. No text is
drawn per row, so no legibility floor applies. **D266 is what makes that safe**: it ruled out the
per-row delta number, and a 9 px number would not have fitted in a 6.4 px bar.

## The mechanism

`bin_size = config.cluster_ticks * config.tick_size` at `indicators/volume_profile/tracker.py:77`,
and the tracker is built `from_heatmap_config`, so the volume profile has no bin width of its own;
it borrows the liquidity heatmap's clustering grid. The frontend does not re-bin, it reads the step
back off the payload (`deriveBinWidth`), so there is exactly one lever and it is the backend's.

**The lever is shared four ways**, which is what turns a config nudge into a design change:
the liquidity heatmap's clustering, the specialist co-location grid (pinned by
`tests/test_wp10_fix_c_esnq.py:87`), the Telegram key-level bucket width, and the volume profile.

**And one of the four writes back at RUNTIME.** A bucket width typed into the Telegram key-levels
thread updates `bot.key_level_bucket_ticks` and propagates into `LiquidityHeatmap` through
`on_key_level_bucket_ticks_update` (`main.py:3309`), wired to `heatmap.set_cluster_ticks`, which
calls `self._volume_profile.set_bin_size(...)` at `indicators/liquidity/heatmap.py:357`. So today a
trader typing a bucket width into a Telegram thread silently re-bins the chart's volume profile,
with nothing on the chart saying why. That is true before any of this work, and giving the profile
its own width closes it as a side effect rather than as a separate fix.

## What the row-ladder finding claimed, and why it is withdrawn

Phase B's OPEN item B carries *"a second finding underneath it, larger than the first"*: that the
row ladder ruled in `docs/chart-gutter-redesign-plan.md` section 6 **was never implemented**, on the
evidence that `rowStep` appears only in a test fixture.

**Both halves are wrong, measured 2026-08-18.**

- It IS implemented, in full and with its review fix applied:
  `frontend/src/features/chart/engine/axes.ts:90` holds `LADDER`, `:99` the float-safe
  whole-multiple test from GD11, `:113` `rowStep` with the doubling fallback of section 6.6 and the
  degenerate-pane guard from F2 of the G1-G4 review, `:161` `priceRows` anchored in absolute price.
  `ChartEngine.ts:385` calls it and `:988` draws from it.
- It is a DIFFERENT ladder. Section 6 is the PRICE AXIS row step: which prices get a number in the
  axis gutter, which of them are majors, and where the grid lines draw. The profile band's rows are
  the backend's bins, and they have to be, because a client cannot re-bin a profile finer than the
  buckets it was sent. There is no floor to hold and nothing to reconcile.

So OPEN item B is one item, not two, and finer bins need no ladder work in front of them.

## The consequence to state plainly

**Changing the bin width moves live signal geometry, and it is not only a picture change.** The
profile's POC feeds `naked_prior_pocs`, which `signals/construction.py` turns into magnets through
`_POC_SOURCES`, and a candidate's `required_stop` is read off every offered candidate. Halving a
bin width moves a POC by up to half a bin, which is $1 on GC, 2 points on ES and 7.5 points on NQ.

That is the operator's own ask carried through rather than a side effect discovered afterwards, and
it does not make the system more active: no threshold moves, no gate loosens, and the emission rate
is untouched. It makes the anchors more precise. It is written down here because a reader of the
band redraw would otherwise meet it as a surprise.
