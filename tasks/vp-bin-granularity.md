# VP bin granularity: the volume profile gets its own grid

VP/DP Phase B OPEN item B, opened as its own item on 2026-08-18 because it is backend work with no
overlap with the band redraw and it has to run first: judging a new bar composition on seventeen fat
bars is judging the wrong picture.

The operator's ask, 2026-08-17: **at least three times finer on NQ, ES to match, GC to be checked.**

---

## STATUS

**STATUS:** mechanism deployed. Red tests for the three widths committed. No template has moved yet.
**LAST UPDATED:** 2026-08-18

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

**NEXT**
1. Red tests for the three widths are committed. Now edit the three templates: GC `cluster_ticks: 10`
   / `min_occupied_bins: 16` in `gc-default.yaml`, ES 4 / 20 in `es-draft.yaml`, NQ 20 / 18 in
   `nq-draft.yaml`, all inside the `volume_profile` block and NOT the heatmap one. Rewrite the
   `min_occupied_bins` pairing comment in `gc-default.yaml`, which says the value must stay equal to
   the dataclass default and stops being true here. `config/` is a live bind mount, so the edit is
   inside the containers the moment it returns; the restart only decides when each process notices.
2. Then `tests/ai/test_context_engine_excursion_onset.py`, which carries the production grid twice:
   `_production_bin` must stop deriving from `_PRODUCT_ROWS` (that stays, it is the CONSTRUCTION
   grid) and carry the VP's own ticks; `_production_floor` becomes 20 / 16 / 18; the three
   `rebuild_bins=13` arms are below every new floor and must rise; and
   `test_two_occupied_bins_no_longer_reach_the_live_stop_seam` asserts the step equals
   `entry_anchor_max_ticks * tick`, which is exactly the identity D267 breaks.
3. Correct `signals/construction.py:769-776`, which states the value-area width floor is EXACTLY ONE
   volume-profile bin. After this it is 4 bins on ES, 2 on GC, 3 on NQ. The floor's ABSOLUTE value
   does not move, so nothing loosens; only the docstring's claim goes stale.
4. Restart the three product services.

**DECIDED**
- **The chosen widths, and the reasoning is a target BAR COUNT rather than a target width.**
  GC 20 to 10 ticks ($1.00), ES 16 to 4 ticks (1.00 point), NQ 60 to 20 ticks (5.00 points). That
  is NQ exactly three times finer as asked, and it lands the three products within 20% of each
  other on bars drawn, which is what "ES to match" has to mean once the measurement below is read.
- **`min_occupied_bins` scales with the refinement**, GC 8 to 16, ES 5 to 20, NQ 6 to 18, so the
  participation floor keeps binding at the same amount of RANGE it binds at today. Leaving the
  counts alone would publish the profile two to four times earlier in the session, which is a
  behaviour change nobody asked for.
- **The dataclass defaults stay at `cluster_ticks = None` / `min_occupied_bins = 8`, and GC's owned
  values live only in `gc-default.yaml`.** The default cannot be GC's 10: `from_heatmap_config(hm)`
  with no vp config falls through to `VolumeProfileConfig()`, so a non-None default would make
  `owns_bin_size` report True while the width was in fact borrowed. The defaults therefore describe
  the BORROW mode, and 8 is right for it, because a borrowing GC profile is on the heatmap's 20 and
  20 x 8 is the same 160 ticks of range GC's own 10 x 16 binds at. Consequence: **there is no golden
  fixture change for D268 at all**, because both fixture keys hold dataclass defaults; and
  `gc-default.yaml`'s "must stay equal to the dataclass default" comment is now false and is
  rewritten rather than deleted.
- **One grid, not two.** The display does not get a separate coarser grid from the one the POC,
  the value area and the naked-POC magnets are computed on. Two profiles is complexity nobody
  asked for and it would let the picture and the signal disagree.

**OPEN**
- Nothing blocking. The live-geometry consequence in the last section is recorded rather than open:
  it is the operator's own ask carried through, not a call left hanging.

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
