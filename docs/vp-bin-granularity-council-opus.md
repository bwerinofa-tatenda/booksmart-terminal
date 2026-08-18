# VP bin granularity: council review, OPUS leg

```
STATUS: complete
LAST UPDATED: attack area 4 (test quality) closed; O9, O10, O11 appended; R6 appended;
              cull recounted to 17 raw -> 11 verified, 6 refuted
LEGS: opus: blind review WRITTEN AND COMPLETE / fable: dispatched by the caller in parallel,
      not mine to read (this file is the OPUS leg only; the Fable leg writes
      docs/vp-bin-granularity-council-fable.md)
CONFIRMED: O1, O2, O3, O4, O5, O6, O7, O8, O9, O10, O11
REFUTED:   R1, R2, R3, R4, R5, R6
OUTSTANDING: nothing this leg can reach without a shell. Four items are in "open questions"
             with the exact command each one needs: Q1 (does the deployed image carry D267),
             Q2 (the sparse-tail distribution of occupied bins per ES session), Q3 (pytest
             and ruff, never run), Q4 (measured LVN fill rate).
```

## Shape of this leg

I am the **Opus leg** of a two-model council on D267 plus D268, running **blind**: a Fable leg is
reviewing the same diff in parallel and I have not read and will not read its output. Consolidation
is the caller's third step, not mine.

**Environment limitation, stated up front because it bounds everything below.** The `Bash` tool in
this session executes nothing. Verified across six shapes (`git log`, `pwd; echo`, `pwd && echo`
with the sandbox override, `echo test`, `ls`, `true`, `git status`) plus a side-effect test: a
redirect into the scratchpad left no file on disk, so the failure is execution and not output
capture. That means I could **not** run `git diff 0ef1234...d21e931`, `python -m pytest`, `ruff`,
`docker inspect`, or any mutation. Every finding below is derived from `Read` and `Grep` over the
working tree and from arithmetic I can carry out by hand. Where a claim needed a command I could
not run, it is in **open questions** rather than in findings, and the exact command is given.

`Edit` is also disabled for this session, so `.gitignore` was updated by reading it whole (193
lines) and rewriting it with `Write`, appending exactly one line. This report is written the same
way, by rewriting the file whole, which is why the status block flips to `complete` in the same
write that appends the last finding rather than in a separate one.

Subject: `04e30dd`, `c4a6c11`, `2fc8d25`, `d21e931`.

## Verdict

**NEEDS-FIXES.** Four majors and no blocker. The change is well reasoned and the two docstrings it
rewrote are more honest than most of this repo, but the headline claim recorded in D267/D268 -
*"no threshold moves, no gate loosens and the emission rate is untouched"* - is **false in four
independent ways**, and two of them (O1, O10) live in files the diff never touches, which is why
neither the implementer nor the per-phase review found them.

The majors are **O1** (the magnet catalogue now carries every VP structure twice and the two copies
no longer dedupe), **O2** (two analytics thresholds are expressed in bin widths and moved by 2x to
4x), **O3** (the `min_occupied_bins` invariant is off by one bin and only holds for a dense
profile), and **O10** (nine live prompt surfaces still assert that the volume profile and the
order book share one grid, which is precisely the identity D267 dissolved).

Cull: **17 raw candidate findings -> 11 verified, 6 refuted.**

---

## The finding that matters most

### O1 [blocker-adjacent MAJOR] The canonical magnet catalogue now carries every volume-profile structure TWICE, at two prices that no longer dedupe

`src/booksmart/signals/construction.py:1002-1068`, with the mechanism in
`src/booksmart/indicators/liquidity/clustering.py:417-418`, `:704`, `:712`, `:758`.

This is the answer to attack area 2, and it is a consumer that assumed the profile bin equals the
heatmap cluster grid without ever saying so.

**The mechanism, in four steps, each verified.**

1. `LiquidityClusterer._round_to_bin` snaps a price to the **heatmap** grid:

   ```python
   # clustering.py:417-418
   def _round_to_bin(self, price: float) -> float:
       return round(round(price / self._bin_size) * self._bin_size, 6)
   ```

   and `self._bin_size = config.cluster_ticks * config.tick_size` (`clustering.py:92`), where
   `config` is the `HeatmapConfig`. D268 deliberately left the heatmap's `cluster_ticks` alone, so
   this is **ES 4.00, GC 2.00, NQ 15.00**, exactly as before.

2. `_fuse_volume_profile` pushes every VP structure price through that snap
   (`clustering.py:704` for the raw top-10, `:712` for the POC, `:758` for every tagged
   candidate: poc, vah, val, each HVN, the five prior-day levels, each naked prior POC). Bins with
   no matching resting level become structure-only rows via `_structure_dict` (`:803-840`), whose
   `price_zone` is the **coarse** bin.

3. Those rows reach `ctx["heatmap_targets_ranked"]` (`ai/context_engine.py:182-193`) and are tiered
   by `indicators/liquidity/tiering.py`. A structure-only row is not `resting_like`
   (`tiering.py:104`) and carries no resting volume, so it falls through to **tier C**
   (`tiering.py:125`). `_build_catalogue` then takes a tier-C row's canonical price as
   `price_zone` - the coarse grid:

   ```python
   # construction.py:1014-1017
   elif tier == "C":
       if zone is None:
           continue
       price = zone
   ```

4. `_build_catalogue` step 2 (`construction.py:1034-1068`) then adds the **same structures again**,
   straight off `ctx["volume_profile"]`, at the **fine** grid: poc, developing_poc, vah, val,
   developing_vah, developing_val, session_high, session_low, every HVN, the five prior-day
   levels, every naked prior POC.

**Why they used to collapse and no longer do.** `_usable_magnets` dedupes at

```python
# construction.py:1151-1156
tol = params.target_match_ticks * params.tick
kept: list[CanonicalMagnet] = []
for m in ordered:
    if any(abs(m.price - k.price) <= tol + 1e-9 for k in kept):
        continue
    kept.append(m)
```

`target_match_ticks: int = 1` (`construction.py:167`) is a **common** field with no per-product
override in `LOCKED_PRODUCT_PARAMS` (`:80-123`), so `tol` is ES 0.25, GC 0.10, NQ 0.25.

Before D267/D268 the VP grid **was** the heatmap grid, so the ranked tier-C row's `price_zone` was
bit-identical to the VP magnet's price. `abs(diff) == 0 <= tol`, always. The pair collapsed to one
magnet, ranked winning on `_ORIGIN_RANK`. That collapse was load-bearing and invisible, which is
exactly why it was not looked for.

After D268 the displacement is up to half a heatmap bin:

| product | heatmap bin | VP bin | max displacement | dedupe tol | collapses? |
|---|---|---|---|---|---|
| ES | 4.00 (16 t) | 1.00 (4 t)  | 2.00 (8 ticks)  | 0.25 | **no** |
| GC | 2.00 (20 t) | 1.00 (10 t) | 1.00 (10 ticks) | 0.10 | **no** |
| NQ | 15.00 (60 t)| 5.00 (20 t) | 7.50 (30 ticks) | 0.25 | **no** |

Every displacement above one tick survives the dedupe, and the minimum non-zero displacement is one
**VP** bin (ES 1.00 = 4 ticks, GC 1.00 = 10 ticks, NQ 5.00 = 20 ticks), all far above `tol`. So the
pair collapses **only** in the measure-zero case where the VP price happens to land exactly on a
coarse grid point.

**Failure scenario, ES, concrete.** Session POC settles at 5003.00. `_fuse_volume_profile` tags the
heatmap bin `round(5003.00/4.00)*4.00 = 5004.00` with `poc`. `_build_catalogue` emits a tier-C
`ranked` magnet at 5004.00 **and** a tier-C `vp` magnet at 5003.00. `_usable_magnets` keeps both.

**Four consequences, and they are on the live path, not the shadow path.** The emission gates
H5-H11 are shadow on all three products (`config/profiles/{gc,es-draft,nq-draft}.yaml`,
`archetype_construction: shadow`; `signals/emission.py:532-533,576` folds P3/P4 into the behavioural
net only under `enforce`). But the **menu** is not shadow:

- `ai/orchestrator.py:4215-4236` `_recipe_stops` calls `build_construction_menu` and reads
  `required_stop` off every offered candidate, and `:4292` feeds that into
  `plan_trade_geometry` inside `_apply_mechanical_geometry`. There is **no construction-mode gate**
  on that path.
- The menu is injected into the production prompt (`orchestrator.py:2255-2256`, "injects the menu
  into the prompt (it was built above)").

So:

  (a) `_menu_suggestions` (`construction.py:1226-1258`) can render both, so the trader and the LLM
      see **two independent structures where one exists**, 1.00 apart on ES and 5.00 apart on NQ.
  (b) `_assess_targets` (`:1421-1502`) gets two chances to source a proposed target within one tick
      instead of one, so `H9_TARGET_UNSOURCED` fires strictly **less** often. **"No gate loosens"
      is false.** Behaviourally shadow, but `construction_would_block` and
      `construction_primary_reason` (`emission.py:595-608`) are computed from it, and that
      counterfactual is the entire evidence base the mech sprint reads.
  (c) `H9_DUPLICATE_MAGNET` is an **object-identity** check:
      `if any(magnet is used for used in used_magnets)` (`construction.py:1489`). Two distinct
      `CanonicalMagnet` objects at 5003.00 and 5004.00 - the same POC via its two representations -
      are **not** flagged. A signal proposing T1 and T2 on the same structure passes.
  (d) `_mandatory_story_magnet` for `RECIPE_VP_EDGE` scans nearest-first for the first POC magnet
      that satisfies the T1 floor (`:1196-1210`). The nearest is now often the coarse duplicate, so
      **which** magnet is mandated changes, and with it the rendered suggestions.

**Smallest fix.** Do not widen the global dedupe tolerance; that would collapse genuinely distinct
structures. Instead, drop the re-representation at its source: in `_build_catalogue` step 1, skip a
tier-C ranked row whose `sources` are **entirely** VP tags and whose `resting_volume` is 0 - that
is precisely a `_structure_dict` row, which exists only to carry the VP structure onto the heatmap
grid, and D267 made the VP its own authority for that price. Roughly:

```python
elif tier == "C":
    if zone is None:
        continue
    if not (set(tags or ()) - _VP_ONLY_TAGS) and not row.get("resting_volume"):
        continue        # re-representation of a VP magnet added in step 2
    price = zone
```

with `_VP_ONLY_TAGS = {"poc","vah","val","hvn","naked_poc","prior_poc","prior_vah","prior_val",
"prior_high","prior_low","session_high","session_low"}`. Pin it with a test that builds a ctx whose
ranked rows and `volume_profile` disagree by one VP bin and asserts `_usable_magnets` returns one
magnet per structure.

---

## Verified findings

### O2 [MAJOR] "No threshold moves" is false: two thresholds are expressed IN BIN WIDTHS and moved by 2x to 4x

`src/booksmart/indicators/volume_profile/tracker.py:268-279`.

```python
hvns = analytics.compute_hvns(
    self._bins,
    self._config.max_hvns,
    min_separation=self._bin_size,          # :271
    prominence_pct=self._config.hvn_prominence_pct,
)
lvns = analytics.compute_lvns(
    self._bins,
    hvns,
    lvn_max_pct=self._config.lvn_max_pct,
    grid_step=self._bin_size,               # :278
)
```

Both arguments are `self._bin_size`, which D268 changed. So:

- **HVN de-clustering separation**: ES 4.00 -> 1.00, GC 2.00 -> 1.00, NQ 15.00 -> 5.00. The
  rejection test is `abs(cand["price"] - anchor) <= min_separation + 1e-9`
  (`analytics.py:115-118`).
- **LVN scan step**: the same three moves, used as the walk step in `compute_lvns`
  (`analytics.py:159-163`).

**HVN consequence.** `max_hvns` stays 9. The nine slots are now allowed to sit one fine bin apart,
so on ES they can pack inside 9.00 points of the POC where they previously had to span at least
36.00. Every HVN becomes a tier-C magnet (`construction.py:1049-1052`), gets an `hvn` tag in the
heatmap fusion, and is rendered to the LLM and the trader. The published HVN **set** is materially
different - denser and narrower - and neither D267 nor D268 mentions it.

**LVN consequence, and this one is sharper.** `compute_lvns` walks the interior of each adjacent
peak pair and takes the minimum-volume interior bin, emitting it when
`valley_volume <= lvn_max_pct * min(left_volume, right_volume)` (`analytics.py:167`). Two things
change together:

1. `if not valley_bins: continue` (`:164`). On the coarse grid, two adjacent peaks one bin apart
   have **no** interior price and are skipped. On the fine grid, the same two peaks are r bins apart
   (r = 4 ES, 2 GC, 3 NQ), so the pair now yields interior bins.
2. `acc = bins.get(price)` and `acc.total_volume if acc is not None else 0` (`:161-162`). A fine
   interior bin is far more likely to be **unoccupied**, so `valley_volume` is **0**, and
   `0 <= lvn_max_pct * anything` is trivially true.

So the `lvn_max_pct = 0.40` prominence test, which was a real filter on the coarse grid (an interior
coarse bin aggregated four fine prices and usually had real volume), is now almost always satisfied
by a hole. `max_lvns: int = 4` (`analytics.py:128`, not overridden by the tracker) caps the count,
so this cannot explode - but the fill rate goes from "sometimes zero to two" to "usually four", and
the emitted prices are holes rather than measured valleys.

LVNs feed `_void_geometry` -> `_bounded_void` -> `_assess_void`
(`construction.py:1260-1339`), so `SKIPPED_NO_VOID_GEOMETRY` fires less and `H7_STOP_INSIDE_VOID`
fires more. Shadow behaviourally, live in the prompt and in the counterfactual.

**Smallest fix.** Two options, and this is a design call rather than a coding one, so it should go
back to the operator with the numbers: either keep `min_separation` and `grid_step` on the **key-level**
grid (pass `self._key_level_grid` = heatmap `cluster_ticks * tick_size`, preserving the pre-D267
behaviour of both) while the bins themselves get finer, or scale `max_hvns` and `lvn_max_pct` with
r. The first is the one that matches D267's stated intent, which was a finer **display** grid rather
than a finer analytics grid. Whatever is chosen, `lvn_max_pct` needs a companion guard that an
**unoccupied** interior bin is not automatically a low-volume node.

### O3 [MAJOR] The `min_occupied_bins` invariant is off by one bin, and it only holds for a dense profile

`src/booksmart/indicators/volume_profile/config.py:24-35` and the three templates.

The claimed invariant is that `cluster_ticks * min_occupied_bins` is unchanged in ticks
(80 / 160 / 360), so the floor binds at the same **range**. Two things are wrong with that.

**First, the arithmetic is off by one bin.** n contiguous bins of width w span `(n-1)*w`, not
`n*w`. The preserved product is `n*w`. So the contiguous-range requirement actually moved:

| product | old (n, w) | old span (n-1)w | new (n, w) | new span (n-1)w | change |
|---|---|---|---|---|---|
| ES | 5 x 4.00 | 16.00 pts | 20 x 1.00 | 19.00 pts | **+18.8%** |
| GC | 8 x 2.00 | 14.00 pts | 16 x 1.00 | 15.00 pts | **+7.1%** |
| NQ | 6 x 15.00 | 75.00 pts | 18 x 5.00 | 85.00 pts | **+13.3%** |

Strictly tighter on all three, never looser.

**Second, and much larger: the floor counts DISTINCT OCCUPIED bins, not range.**
`if len(self._bins) < self._config.min_occupied_bins` (`tracker.py:290`) is a set cardinality. A
tape that touches k distinct price levels spread far apart yields k occupied bins on **any** grid,
because each level lands in its own bin either way. For such a tape the floor went from k >= 5 to
k >= 20 on ES - a **4x tightening**, 2x on GC, 3x on NQ. The `cluster_ticks * min_occupied_bins`
identity holds only in the fully dense case where every bin between the extremes is occupied.

This is the direct answer to attack area 3: the invariant does **not** imply the same behaviour,
and the reason is the same one the `construction.py:794-797` docstring already identifies for the
value area - `compute_value_area` and the occupied-bin count both work over the sorted **occupied**
list rather than over contiguous prices.

**Consequence.** `get_state` withholds `poc`, `vah`, `val`, `hvns` and `lvns` for longer and in more
sessions. That removes the VP magnets from the catalogue, removes the `RECIPE_VP_EDGE` candidate
entirely, and therefore removes `required_stop` values from `_recipe_stops`, which changes the
`stop_loss` `plan_trade_geometry` selects on a **live** signal. **"The emission rate is untouched"
is false**, in the tightening direction, on all three products.

The templates record a measured median cost (ES 26 bars, GC 22, NQ 17), so the median was sized.
What was not sized is the sparse tail, which is where the 4x lives.

**Smallest fix.** If the intent really is "same range", the floor should be a range test, not a
count: `session_high - session_low >= min_range_ticks * tick`, or a count derived as
`min_range_ticks / cluster_ticks + 1`. If the intent is a participation count (which the
`construction.py:799-808` docstring argues for, and which I think is right), then say so and delete
the "same range in ticks" claim from `config.py:32-34`, `docs/work-inventory.md` D268 and
`tasks/vp-bin-granularity.md`, because it is the sentence a future reader will reason from.

### O4 [MINOR] The value-area WIDTH floor did not stay neutral, and the systematic narrowing is the part nobody measured

`src/booksmart/signals/construction.py:868`.

```python
if vah - val < params.entry_anchor_max_ticks * params.tick - 1e-9:
    return
```

The operator asked me to falsify the claim that this floor did not loosen. **It did not loosen. It
tightened, and the docstring at `:777-786` is correct as far as it goes.** I verified the direction
it states:

- **A band that failed before still fails.** A failing ES band was a single old 4.00 bin, which
  spans `[c-2, c+2)`. The same prints on the 1.00 grid occupy at most the four bins
  `c-2, c-1, c, c+1`, so `vah - val <= 3.00 < 4.00`. Still fails. Same argument on GC and NQ.

What the docstring does **not** state, and what is false, is the converse:

- **A band that PASSED before can now fail.** An old ES band of exactly two adjacent 4.00 bins had
  width exactly 4.00 and passed. The same prints on the 1.00 grid can give a width of 1.00, 2.00 or
  3.00, all below 4.00. In old-bin terms the floor went from "any two distinct bins" to "a span of
  4 new bins on ES, 2 on GC, 3 on NQ", which is what the docstring says - and that is strictly more
  demanding than "any two bins".

**The mechanism that makes this systematic rather than occasional, and it is not in any docstring.**
`compute_value_area` (`analytics.py:69-82`) expands one **list index** at a time and stops the first
time `va_vol >= target`. The final step therefore overshoots by up to one whole bin of price. On the
coarse grid that overshoot is up to 4.00 on ES and up to **15.00 on NQ**; on the fine grid it is up
to 1.00 and 5.00. So the published value area is **systematically narrower** on the new grid, by an
expected half-bin-difference of roughly 1.5 points on ES, 0.5 on GC and **5.0 on NQ**, against
floors of 4.00, 2.00 and 15.00.

Two knock-ons:

- On NQ, a value area that was 20.00 wide on the coarse grid can be 10.00 on the fine grid, and
  10.00 < 15.00, so the fade is declined where it used to be offered. That is a real reduction in
  offered candidates, not a hypothetical.
- `confidence = 1.0 if width <= 0 else min(depth / width, 1.0)` (`construction.py:912`). A narrower
  `width` **inflates** the fade's confidence for the same excursion depth. Around 6% on a typical
  80-point NQ value area, around 25% on a 20-point one. The confidence rides into the menu and into
  the prompt, so the LLM sees a systematically more confident fade.

I rate this **minor** rather than major only because `min_occupied_bins` (O3) usually binds first
and dominates it; a profile that has cleared 20 occupied ES bins normally has a value area well
past 4.00. It is not zero, though: 20 occupied bins with 70% of the volume in two of them gives a
1.00-wide value area, which the width floor then correctly declines.

**Smallest fix.** None to the code. Add the narrowing to the recorded claim, and state the
confidence inflation, because "the emission rate is untouched" is the sentence that will be quoted
back later.

### O5 [MINOR] The WebSocket payload sizing comment is now stale by the same factor as the grid

`src/booksmart/websocket/serializers.py:724-728`.

```python
# The per-bin distribution, passed through in the shape snapshot() and
# history_api already ship, so the frontend needs one parser rather than
# two (VD8). Widest profile ever recorded on any product is 84 buckets
# at 6,207 bytes, against a 240 KB page budget.
"price_buckets": state.get("price_buckets") or [],
```

That measurement was taken on the old grid. Bin count multiplies by r, so the same session is up to
**336 buckets on ES** (~25 KB), 252 on NQ, 168 on GC. Still comfortably under 240 KB, so this is
not a fault - but it is a load-bearing sizing claim that this change invalidated by 4x and did not
update, and the next person to size a frame will read it.

**Smallest fix.** Restate as "84 buckets measured at the pre-D268 grid; D268 multiplies the count by
4 on ES, 3 on NQ, 2 on GC", or re-measure.

### O6 [MINOR] The D267 write-back guard closes a clearing bug and opens a re-quantisation one

`src/booksmart/indicators/liquidity/heatmap.py:350-361`.

```python
if self._volume_profile is not None and not self._volume_profile.owns_bin_size:
    self._volume_profile.set_bin_size(new_ticks * self.config.tick_size)
```

This is correct and it does close the live defect it was written for: a bucket width typed into the
Telegram key-levels thread no longer clears the session's bins, high, low and coverage window.

The consequence nobody wrote down is that the two grids can now **diverge at runtime**. After a
Telegram-typed width, `heatmap.py:362` rebuilds `LiquidityClusterer(self.config)`, so
`clustering._bin_size` picks up the new count while the VP keeps its own. Every VP tag is then
snapped onto a **different** coarse grid mid-session, so the coarse duplicate magnets of O1 move by
an arbitrary amount, and the key levels the trader sees re-label. Before D267 the two moved together
(at the cost of clearing the profile, which was the bug).

Bounded and rare, hence minor. Worth one sentence in the D267 row so it is not rediscovered as a
mystery.

### O7 [MINOR] `snapshot()` is not gated by the participation floor, so persistence and `get_state` now disagree at a different point

`src/booksmart/indicators/volume_profile/tracker.py:290-294` versus `:324-345`.

`get_state` nulls `poc`, `val`, `vah`, `hvns` and `lvns` below `min_occupied_bins`. `snapshot()`
does not carry that gate. This is pre-existing, but D268 **moved where the two disagree**: the
window in which a session is persisted with a POC that was never published live is now up to 4x
wider on ES. `compute_naked_pocs` (`analytics.py:174-219`) reads persisted rows, so a POC that the
live system judged too sparse to publish can still become a **naked prior POC** magnet the next day,
via `_build_catalogue:1065-1068` and `_POC_SOURCES`.

Not introduced here and not a regression on its own, but D268 makes it bite more often, and it is
the kind of asymmetry that reads as a bug six months later.

**Smallest fix.** None required; record it. If it is to be fixed, the honest form is to persist the
occupied-bin count alongside the POC so `compute_naked_pocs` can apply the same floor.

### O8 [MINOR] `_structure_dict` reports `zone_width_ticks` from the heatmap config while the traded volume comes from the VP grid

`src/booksmart/indicators/liquidity/clustering.py:812-824`.

```python
half = self._bin_size / 2.0
traded_volume = (
    volume_profile.get_volume_at_bin(bin_p) if volume_profile is not None else 0
)
return {
    "price_zone": round(bin_p, 4),
    "bucket_start": round(bin_p - half, 4),
    "bucket_end": round(bin_p + half, 4),
    "zone_width_ticks": self.config.cluster_ticks,
    ...
    "traded_volume": traded_volume,
```

`bin_p` is a **heatmap** bin price. `get_volume_at_bin(bin_p)` asks the **volume profile** for the
volume at that exact price. Before D268 that was a well-defined lookup, because the two grids shared
their points. After D268, on ES a heatmap bin at 5004.00 is also a VP bin (4.00 is a multiple of
1.00), so the lookup returns the volume of the **single 1.00-wide VP bin** at 5004.00 rather than
the volume of the 4.00-wide zone the row claims to describe. The row therefore advertises
`zone_width_ticks: 16` and `bucket_start/bucket_end` spanning 4.00, while `traded_volume` covers
1.00 of that span - **a quarter of the zone, reported as the zone's volume**, and one quarter on NQ
and one half on GC.

Worse on NQ: the heatmap grid is 15.00 and the VP grid 5.00, and 15.00 is a multiple of 5.00, so the
lookup still resolves - to one third of the zone.

I could not find a consumer that treats `traded_volume` as a gate, which is why this is minor rather
than major; it is rendered as evidence. But it is now systematically understated by exactly r.

**Smallest fix.** Sum the VP bins that fall inside `[bucket_start, bucket_end)` instead of a point
lookup, or drop `traded_volume` from the structure row.

### O9 [MINOR] The new `cluster_ticks` field has no validation, and `0` produces the exact contradictory state its own docstring says it exists to prevent

`src/booksmart/indicators/volume_profile/tracker.py:88-100`, `products/templates.py:143`,
`indicators/volume_profile/config.py:51`.

```python
# tracker.py:88-91
if vp_config is None:
    vp_config = VolumeProfileConfig(cluster_ticks=None)
ticks = vp_config.cluster_ticks or config.cluster_ticks
```

```python
# tracker.py:100
return self._config.cluster_ticks is not None
```

The two lines disagree about what counts as "named". `:90` uses `or`, so **`0` is falsy and borrows
the heatmap width**. `:100` uses `is not None`, so **`0` reports `owns_bin_size = True`**. A
template carrying `cluster_ticks: 0` therefore lands in exactly the state the `from_heatmap_config`
docstring at `:82-86` says the explicit `None` was written to prevent: *"owns_bin_size would then
report a choice nobody made while the width in force was in fact the heatmap's"*. It is worse than
the case the docstring describes, because `owns_bin_size = True` also makes
`heatmap.set_cluster_ticks` (`heatmap.py:356-360`) refuse to follow, so the profile is pinned to
whatever the heatmap width happened to be at construction and silently desyncs for the rest of the
process's life.

A **negative** count is not caught either. `bin_size` goes negative, `_round_to_bin` still rounds
correctly by symmetry, but `min_separation` is then negative and
`abs(cand["price"] - anchor) <= min_separation + 1e-9` (`analytics.py:115-118`) can never be true,
so **HVN de-clustering is silently disabled** and up to 9 HVNs can stack on adjacent bins.
`compute_lvns` is guarded against this (`analytics.py:139`, `step = grid_step if grid_step > 0 else
_grid_step(bins, 0.0)`), which makes the asymmetry plainer rather than better.

The comparison that makes this a finding rather than a hypothetical is that the **same concept is
already clamped one module away**: `heatmap.py:351` is `new_ticks = max(1, int(cluster_ticks))`.
D267 introduced a second copy of the same quantity and did not carry the guard across, and
`VolumeProfileTemplate.cluster_ticks: int | None = None` (`products/templates.py:143`) accepts any
integer from a live bind-mounted YAML file.

No shipped template carries 0 or a negative, which is why this is minor.

**Smallest fix.** One line in `VolumeProfileConfig.__post_init__`, or make `:90` agree with `:100`:
`ticks = vp_config.cluster_ticks if vp_config.cluster_ticks is not None else config.cluster_ticks`,
plus a `ValueError` when it is not `None` and not `>= 1`.

### O10 [MAJOR] Nine live prompt surfaces still tell the model that the volume profile and the order book share one grid, and print the heatmap's width as the profile's

`src/booksmart/ai/prompt_builder.py:173`, `:188`, `:204`;
`skills/{gc,es,nq}/market_macro.md:40`; `skills/{gc,es,nq}/trader_expert.md:49`;
`skills/specialists/volume_profile.md:15`.

This is the other half of attack area 2, and it is the one consumer of the shared-grid identity that
states the identity **in words, with the number**, so it cannot be argued as incidental.

The specialist prompt is tokenised:

```
skills/specialists/volume_profile.md:15
same traded volume as Book-Liquidity on the SAME shared {{vp_grid}} grid, so one of
your levels sitting on a book level is one piece of evidence wearing two hats
```

and the token is a code constant:

```python
# prompt_builder.py:173,188,204
"vp_grid": "$2.0 / 20-tick",        # GC
"vp_grid": "4.0-point / 16-tick",   # ES
"vp_grid": "15-point / 60-tick",    # NQ
```

Those three values are, exactly, the **heatmap** `cluster_ticks` of GC 20, ES 16, NQ 60. After D268
the volume profile's grid is GC 10 ticks ($1.00), ES 4 ticks (1.00 point), NQ 20 ticks (5.00
points), verified in `config/templates/gc-default.yaml:72`, `es-draft.yaml:85`, `nq-draft.yaml:85`.
So the number the model is given for its own indicator's resolution is wrong by **2x on GC, 4x on
ES and 3x on NQ**, and the sentence around it asserts an identity that D267 dissolved on purpose.

The same claim is hardcoded twice more per product, in prose, in files that are **on the live
`./skills:/app/skills` bind mount** and therefore already inside the running containers:

```
skills/es/market_macro.md:40
It partly derives from the same traded volume as book-liquidity on the shared
4.0-point / 16-tick grid, so a level that looks strong *only* because one volume
series feeds two surfaces is one piece of evidence wearing two hats.
```

```
skills/es/trader_expert.md:49
VP and book-liquidity partly derive from the same traded volume on the same
4.0-point / 16-tick grid, so a level that looks strong *only* because that one
series feeds both surfaces is one piece of evidence wearing two hats
```

with `$2.0 / 20-tick` in the GC copies and `15-point / 60-tick` in the NQ copies. Three files times
three products is nine renderings, all live.

**Why this is a major and not a documentation nit.** The instruction built on the false premise is
an active one: the model is told to **discount** a VP level that coincides with a book level,
because the two are supposedly one series on one grid. After D268 that is no longer true. A VP POC
at 5003.00 and a book level at 5004.00 are now computed on different grids from partly different
inputs, so a genuine coincidence between them carries **more** information than it did before, and
the prompt instructs the model to treat it as less. `market_macro.md` and `trader_expert.md` are the
prompts that produce the trading narrative and the key-level list, and `skills/specialists/
volume_profile.md` produces the VP specialist finding that `_fstate` feeds to the mechanical
directive. This is a live-path behaviour change on the LLM side that D267/D268 did not account for,
and it directly falsifies the completeness of "no threshold moves, no gate loosens".

**Deploy ordering for the fix, which is not symmetric.** The six `skills/*.md` edits are prose only,
introduce no new `{{token}}`, and land inside the running containers the moment the edit returns, so
they are safe against the deployed image. The three `prompt_builder.py` values are code and need a
rebuild, but `{{vp_grid}}` already exists in the deployed image's substitution dict, so changing the
**value** carries no unresolved-token risk in either order. Do not add a new token here; that is the
2026-08-14 `{{svi_gate}}` incident shape.

**Smallest fix.** Set `vp_grid` to the profile's own width (`$1.0 / 10-tick`, `1.0-point / 4-tick`,
`5-point / 20-tick`), and rewrite the shared-grid clause in all nine places to say what is now true:
the two surfaces derive from the same traded volume but are quantised differently, so a coincidence
is evidence of the level and not an artefact of a shared bucket. `docs/prompt-pack.md:131` carries
the same stale token table and will need the same values, but that file belongs to the other
session's working set and I have not touched it.

### O11 [MINOR] `test_the_floor_binds_at_the_range_it_bound_at_before_the_refinement` does not test the range, and its name will be read as proof that it did

`tests/indicators/test_volume_profile_tracker.py:971-986`.

```python
assert {
    n: c.cluster_ticks * c.min_occupied_bins for n, c in resolved.items()
} == {"es-draft": 80, "gc-default": 160, "nq-draft": 360}
```

The assertion is a **pairing** guard and a good one: it fails if someone moves `cluster_ticks`
without moving `min_occupied_bins`, which is the realistic future regression. That part is
load-bearing and should stay.

What it does not do is anything its name and docstring claim. The docstring says *"the bin count
moves with the width so the RANGE stays put"* and *"the invariant is stated in TICKS"*. The product
`n * w` is not a range; n bins of width w span `(n - 1) * w`, which is O3's first half, so the
quantity actually preserved is not the one the test is named after. And the floor it is describing
is a **set cardinality** over occupied bins, not a span at all, which is O3's second and larger
half. A test cannot prove an invariant by restating the arithmetic the two config values were chosen
to satisfy; the behavioural claim needs a tracker fed a sparse tape.

This is minor as code risk and worth recording as test-quality risk, because it is the shape this
repo has been bitten by before: a green, reviewed test that encodes the claim rather than the
behaviour, which then reads to the next maintainer as evidence the behaviour was checked.

**Smallest fix.** Rename it to what it is (`test_the_width_and_the_floor_move_as_a_pair`), and if the
range claim is to be kept at all, add a second test that builds a tracker with occupied bins spread
sparsely across a known range and asserts `get_state()["poc"]` is `None` at the old range and not
`None` past it. That test would currently fail, which is the point.

---

## Attack area 4: the test-quality pass

Read, not run. The suite could not be executed (no shell), so this is a review of what the tests
measure, not evidence that they pass.

**The five mutants that were applied and killed are not re-verifiable here**, so I take the record
at face value and looked instead at the two failure shapes the operator named: a positive control
built by loosening rather than by adding input, and a bumped constant that quietly changes what a
test measures.

**1. The bumped bin counts (13 -> 25, 9 -> 17, 10 -> 17): sound.** Each is a rebuild of the same
scenario to clear the new floor, and the positive control at
`tests/indicators/test_volume_profile_tracker.py` builds its 16 occupied bins by **adding real
trades**, not by relaxing `min_occupied_bins`. That is the correct construction and it is the
opposite of the anti-pattern. The negative case (3 bins at step 2.0) still sits far below the floor
on either grid, so it remains a valid negative; it is now half-density relative to the new grid,
which costs it nothing because 3 is below 16 either way.

**2. `minute % 11` -> `minute % 21` in `tests/ai/test_mech_dimensions_volume_profile.py:47-70`:
sound.** The walk now visits 21 distinct prices instead of 11, which is what clears the floor of 16.
The assertions in that file are over mech-dimension fields, not over bin counts or value-area
geometry, so nothing the test measures moved. The docstring states the reason, which is the right
place for it.

**3. Arm 3 of `test_the_value_area_rebuilt_after_a_session_reset_proposes_nothing`, dominant lot
2000 -> 5000: sound, and I checked the arithmetic rather than the intent.**
`tests/ai/test_context_engine_excursion_onset.py:672-754`, with
`_fade_after_a_reset(rebuild_poc_lots: int = 50)`. The arm needs the rebuilt value area to close on
a **single** bin so the width floor is what declines the fade. The floor moving from 8 to 16 bins
means the rebuild now lays down more filler bins, so the dominant bin's share of total volume falls
and 2000 no longer closes the band: 2000 / (2000 + 24 x 50) = 62.5%, below the 70% target, so
`compute_value_area` would expand to a second bin and the arm would start testing bin geometry
instead of the width floor. At 5000 the share is 5000 / (5000 + 24 x 50) = 80.6%, the band closes on
one bin, width is 0, and the width floor is the only thing that can decline it. The raise
**preserves** what the arm isolates. Correct, and for the stated reason.

**4. `_production_bin` and `_production_floor` in the same file** were updated to
`{"ES": 4 x 0.25, "GC": 10 x 0.10, "NQ": 20 x 0.25}` and `{"ES": 20, "GC": 16, "NQ": 18}`, which
match the three templates. No drift.

**5. The gap: the width floor's MAGNITUDE is pinned, but the two invariants D268 actually claims are
not.** `cluster_ticks * min_occupied_bins == {80,160,360}` is asserted (O11, and it is not the range
claim), and no test asserts that a sparse tape behaves the same before and after, which is where O3
lives. Nothing pins the HVN separation or the LVN step against the key-level grid, which is where O2
lives. Both are new degrees of freedom introduced by this change and neither has a guard.

---

## Refuted (raw findings that did not survive)

- **R1. "The heatmap `cluster_ticks` moved, so `construction_params_for_product` will raise at
  startup."** Refuted. `construction_params_for_product:207` raises unless
  `level_grid_ticks == entry_anchor_max_ticks`, `main.py:3006` passes
  `level_grid_ticks=heatmap_config.cluster_ticks`, and the three templates keep the heatmap
  `cluster_ticks` at GC 20, ES 16, NQ 60, matching `LOCKED_PRODUCT_PARAMS`
  (`construction.py:83,97,111`). No raise. D268 changed only the `volume_profile` section.

- **R2. "Finer bins degrade `seed_bar`, so the backfill seeds a worse profile."** Refuted for the
  backend: `tracker.seed_bar` (`:113`) has **no production caller**. It survives only as the model
  the frontend mirror follows, so the effect is confined to the client's own recomputation.

- **R3. "More VP structures now collapse onto one heatmap bin, so `level_type` is promoted to
  `confluence` more often, which promotes tier and fires more level events."** Refuted, and the
  direction is the opposite of my first reading. Collapsing **reduces** the number of distinct
  tagged bins. Promotion needs only one tag in both the rescue path
  (`clustering.py:793-799`, unconditional `level_type = "confluence"`) and the selected-level path
  (`:777-778`, `len(sources) > 1`), so collapsing two tags onto one bin promotes **one** bin where
  it used to promote two. Net effect on confluence count: neutral to slightly down, not up.

- **R4. "`deriveBinWidth` in the frontend breaks on the finer grid."**
  `frontend/src/features/chart/overlays/vpProfile.ts` infers the width as the minimum positive gap
  between consecutive bucket prices. A finer grid makes the profile **denser**, so the inference is
  strictly more reliable, not less. No finding. (The frontend is outside my review scope in any
  case; I checked it only because attack area 2 named it.)

- **R5. "`RECIPE_VP_EDGE` is dead code because `AI_VALUE_REJECT_ENABLED` is off, so none of this
  reaches the live path."** Refuted, and this is worth stating loudly because it is a stale belief
  recorded in project memory. Two separate producers reach `RECIPE_VP_EDGE`:
  the old reaction path via `_reaction_recipe:565-569`, which does depend on the `_VALUE_REJECT`
  scenario, and the **new** `_collect_value_edge_candidates` (`construction.py:709`), which is
  called **unconditionally** from `_collect_candidates:703-705`. Its input,
  `vp["excursion_started_at"]` / `excursion_extreme` / `excursion_side`, is stamped
  unconditionally by `ContextEngine._update_excursion_onset` (`context_engine.py:388-466`) with no
  flag in front of it. `_VALUE_EXCURSION_FADE` is deliberately "a NEW literal, never
  `_VALUE_REJECT`" (`construction.py:44-46`). So the fade **is** live, its `required_stop` **is**
  read by `_recipe_stops` with no construction-mode gate, and everything above lands on the live
  geometry path.

- **R6. "The width floor's MAGNITUDE is unpinned: the mutant `if vah - val < 0` would survive every
  arm of the reset test, so nothing proves the floor is `entry_anchor_max_ticks * tick` rather than
  any positive number."** Refuted. I went looking for the guard and it exists:
  `tests/signals/test_value_area_fade_candidates.py:1073-1118`,
  `test_a_value_area_narrower_than_one_anchor_reach_proposes_nothing`, parametrized over
  `[(_es, "ES", 4.00), (_gc, "GC", 2.00), (_nq, "NQ", 15.00)]`. It asserts both sides of the
  boundary on all three products: `val = VAH - reach + params.tick` declines, and `val = VAH -
  reach` is offered as `_VALUE_EXCURSION_FADE`. A mutant that weakens the constant is killed by the
  first arm and a mutant that strengthens it by the second. The magnitude is pinned to one tick on
  every product. My original suspicion was wrong because I had only looked at the reset test, which
  is not where this guard lives.

---

## Open questions (neither confirmed nor refuted)

- **Q1. Does the deployed image carry D267?** This is attack area 5 and I cannot answer it: `Bash`
  executes nothing here, so no `docker inspect`, no `git log`, no `git merge-base --is-ancestor`.
  What I can confirm from the tree is the hazard shape: `products/templates.py:142-143` defines
  `min_occupied_bins` and `cluster_ticks` on `VolumeProfileTemplate`, and `_section`
  (`:249-267`) raises `TemplateError` on an unknown key. `config/` is a live bind mount, so the
  three edited templates are already inside the running containers, and a pre-D267 image would
  crash-loop **every product** on its next restart, with the watchdog restarting it. The command
  the operator should run, from PowerShell, not the Bash tool:

  ```
  git merge-base --is-ancestor <D267-sha> c1b174b; echo $LASTEXITCODE
  docker compose exec -T booksmart python -c "from booksmart.products.templates import VolumeProfileTemplate; print('cluster_ticks' in VolumeProfileTemplate.__dataclass_fields__)"
  ```

  Do **not** use bare `docker compose config` for this: all three product services declare
  `env_file: .env.prod` and it inlines every value.

- **Q2. Does `min_occupied_bins` at 20 leave ES dark in a quiet session?** The templates record a
  measured median cost of 26 bars, so the median was sized, but the sparse tail was not (O3). The
  measurement that answers it is the distribution of **distinct occupied 1.00-point bins per
  session**, not bars of tape - those are different quantities precisely because the floor is a set
  cardinality. I could not run it.

- **Q3. Do the tests still pass, and does `ruff` still pass?** Not run - no shell. The test-quality
  pass above is a reading of what the tests measure, which is a different question from whether they
  are green.

- **Q4. What is the LVN fill-rate change in practice?** O2 argues it goes from "sometimes zero to
  two" to "usually four" and that the emitted prices become holes rather than measured valleys. The
  cap at `max_lvns = 4` bounds it, but I could not measure the rate against real bins.

---

## What I verified

Read in full or in the cited range, on the working tree at the reviewed revision:

- `src/booksmart/indicators/volume_profile/{tracker,config,analytics,repository}.py`
- `src/booksmart/indicators/liquidity/{heatmap,clustering,tiering,level_reaction}.py`
- `src/booksmart/signals/{construction,emission}.py`
- `src/booksmart/ai/{orchestrator,context_engine,mech_inputs,prompt_builder}.py`
- `src/booksmart/telegram/formatters.py` (the LVN rendering at `:412-428`)
- `src/booksmart/websocket/serializers.py`
- `src/booksmart/{config,main}.py` and `src/booksmart/products/templates.py`
- `config/templates/{gc-default,es-draft,nq-draft}.yaml`, `config/profiles/{gc,es-draft,nq-draft}.yaml`
- `skills/specialists/volume_profile.md`, `skills/{gc,es,nq}/{market_macro,trader_expert}.md`
  (the shared-grid clauses only)
- `frontend/src/features/chart/overlays/vpProfile.ts`
- `tasks/vp-bin-granularity.md`, the D267/D268 rows in `docs/work-inventory.md`,
  `tests/test_config_golden_snapshot.py:71-109`, `tests/indicators/test_volume_profile_tracker.py`,
  `tests/ai/test_context_engine_excursion_onset.py`,
  `tests/ai/test_mech_dimensions_volume_profile.py`,
  `tests/signals/test_value_area_fade_candidates.py:1073-1118`

Confirmed unchanged by this diff: heatmap `cluster_ticks` at GC 20 / ES 16 / NQ 60 in all three
templates; `LOCKED_PRODUCT_PARAMS`; `target_match_ticks = 1`; `max_hvns = 9`; `max_lvns = 4`;
`archetype_construction: shadow` on all three profiles; the specialist co-location grid
(`ai/specialists/runtime.py:194-208`, which reads `heatmap.cluster_ticks` and is therefore
untouched); the Telegram LVN rendering, which prints prices and carries no width threshold.

**Could not check** (no shell): `git diff 0ef1234...d21e931` and therefore the exact before-state -
everything above is reconstructed from `tasks/vp-bin-granularity.md`, the D267/D268 rows, the
AUTHORIZED MOVES entries and the rewritten docstrings that quote the old values;
`python -m pytest tests -q`; `python -m ruff check src scripts tests`; any mutation; any
`docker inspect`; any production DB query.
