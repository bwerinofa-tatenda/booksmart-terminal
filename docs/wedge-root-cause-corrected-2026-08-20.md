# The wedge is not a leak: correcting the 2026-08-14 root cause

STATUS: DIAGNOSIS COMPLETE. No fix applied - the fix is a product-behaviour decision, see section 7.
LAST UPDATED: 2026-08-20, written from a live investigation following `diagnose`. Section 8 added
the same day after the operator asked for the timeline control.
SUPERSEDES: the "unbounded heap growth" reading in `docs/docker-wedge-root-cause-2026-08-14.md`,
the "no leak behind the growth" reading in the `.wslconfig` comment of 2026-08-15, and - see
section 8 - the "workload is tiny, so outgrows-the-VM is dead" reading of 2026-07-23 that both of
those were built on top of.

WHICH HEATMAP: `src/booksmart/indicators/liquidity/heatmap.py`, the `LiquidityHeatmap` analytics
indicator, which is in the repo's first commit and predates every wedge on record. **Not**
`src/booksmart/heatmap/`, the BKH2 column store, which is still `HEATMAP_STORE_ENABLED=false` and
has never run in production. Two different things carry the name and only the old one is implicated.

---

## 1. The finding, in one paragraph

There is no leak. The three product processes hold a working set that is legitimately larger than
the WSL VM, and it is dominated by one structure: `LiquidityHeatmap._frames`, a deque of 36,000
full-depth order-book snapshots per product, which is one hour of book at 10 frames per second.
The buffer fills in about two hours of live tape, holds flat for the rest of the session, and is
cleared at the daily break along with the rest of the heatmap subtree, which together account for
**72% of NQ's live Python objects**. `_frames` is the only one of the five heatmap buffers that
holds raw book: `_clusterer._trend_frames` holds frames already aggregated to 20-tick bins,
`_trend_older_frames` and `_trend_recent_frames` hold references to those same objects
(`clustering.py:588-589`), and `_marker._regime_frames` holds scalars
(`dynamics.py:146`). The wedge happens
because three of these plus the fixed stack do not fit, and because the allocator never returns the
high-water mark to the OS once the buffer has been full. Section 8 qualifies "three": one product
alone was already carrying 4.4 GB in May, so three is what made it fatal rather than what made it
large.

## 2. The measurement that settles it

NQ, `process.heap_census` from the container log, 140 samples over the 24 hours since the
2026-08-19 01:24Z VM restart. Every fourth sample:

| time (UTC) | allocated_blocks | delta | `_frames` | book levels |
|---|---|---|---|---|
| 08-19T01:25 | 1,080,596 | | 0 | 0 |
| 08-19T02:06 | 3,494,007 | +2,413,411 | 16,785 | 2,163 |
| 08-19T03:29 | 3,934,382 | +87,233 | **36,000** | 2,198 |
| 08-19T13:49 | 4,363,092 | +237,507 | 36,000 | 2,499 |
| 08-19T20:01 | 4,349,423 | -4,685 | 36,000 | 2,488 |
| 08-19T21:35 | **1,114,775** | **-3,112,169** | **0** | 0 |
| 08-20T00:19 | 1,118,062 | +282 | 0 | 0 |
| 08-20T01:00 | 1,119,592 | +1,530 | 0 | 0 |

Read the last three rows first. The session break at 21:00Z clears the heatmap buffers, and 3.11
million objects go with them, out of 4.35 million held. **After the clear the process is flat**: about 4,800
objects gained in four hours, which is not a leak by any reading. The rise between 01:25 and 03:29
is the buffer filling, not memory escaping.

GC and ES have the same shape at smaller amplitude: `allocated_blocks` grew +8,786 and +10,249
respectively across the whole 24 hours, against NQ's +39,463.

## 3. Why the object count and the memory disagree, and what that means

NQ currently holds 1.12 million Python objects and 5,502 MB of committed memory. Those two numbers
cannot both describe live data. Read from the cgroups at 2026-08-20T01:40Z:

| container | anon | swap | anon+swap | `process.memory_mb` reports |
|---|---|---|---|---|
| GC | 2,116 MB | 866 MB | 2,982 MB | 2,149 MB |
| ES | 2,147 MB | 978 MB | 3,126 MB | 2,175 MB |
| NQ | 3,639 MB | 1,863 MB | 5,502 MB | 3,676 MB |
| total | 7,902 MB | 3,708 MB | **11,610 MB** | 8,000 MB |

The VM is 10,954 MB total with 4,096 MB of swap, and the swap is **fully exhausted** (4,095 of
4,096 used, 327 MB available). So the products alone want 11,610 MB from a VM that has 10,954 MB,
and the only reason the stack is up is that 3.7 GB of it is paged out.

The gap between 1.12M objects and 5.5 GB is the high-water mark. When `_frames` was full it held
36,000 frames, each carrying four `dict[float, int]` level maps (`bid_levels`, `ask_levels`,
`bid_order_counts`, `ask_order_counts`) over a book of about 2,488 levels. Freeing them returns the
objects to Python but not the arenas to the OS, because a pymalloc arena is only released when it
is entirely empty and fragmentation prevents that. The process therefore keeps its peak footprint
for the rest of its life.

## 4. Why the 2026-08-14 report read this as unbounded growth

Its observations were all of the rising limb, and that was structurally guaranteed rather than bad
luck. At the 8 GB cap the stack died every 1.4 to 2.7 hours. The buffer needs about two hours of
live tape to reach 36,000 frames. **So the cap killed every process before any of them reached its
plateau**, and the only curve anyone could observe was the one going up. §4's growth-rate table,
15.8 to 33.1 MB/min, is the slope of a curve that flattens at a value nobody had seen.

Everything else in that report survives and is corroborated here. Growth does track market activity,
because the buffer fills at the rate book updates arrive. It does stop at the daily break, because
frames stop being captured. The memory is 96 to 98% anonymous. All true, and all equally consistent
with a bounded buffer filling.

## 5. Why the census could not name it, and this is the instrument defect worth recording

`src/booksmart/monitoring/heap_census.py` records a container and then declines to walk it:

```python
if size > follow_limit or not isinstance(value, _FOLLOWABLE):
    return
```

`DEFAULT_FOLLOW_LIMIT = 50`. Every structure in this system large enough to hold gigabytes has more
than 50 members, so **the census enters exactly the containers that cannot matter and refuses
exactly the ones that can**. It could report that `_frames` holds 36,000 members. It could never
report that each member holds four dicts of 2,488 entries, which is where the bytes are. The module
docstring says so in its own words - "a ranking of member counts, not of bytes" - and the 08-14
report then used it to rule candidates out on their counts.

That is how the first census reading concluded the `delta_tracker` buckets were bounded and
therefore not candidates. Correct about the counts, and the counts were never the question.

## 6. Why the 2026-08-15 ruling did not close it either

The `.wslconfig` comment records: *"Per-product memory curves plateau flat after about 80 minutes,
so there is no leak behind the growth and raising the ceiling is a fix rather than a delay."*

The plateau is real, and this document confirms it. The inference is not safe, for two reasons.
First, `swap=4GB` was added in the same edit, and `process.memory_mb` is RSS, which falls when pages
are evicted. Every reading taken after that edit under-reports by whatever is in swap - today by
3,708 MB. The 20-hour "decline" from 9,616 MB to 8,157 MB in the hourly curve is mostly paging, not
release. Second, a plateau says the growth is bounded; it does not say the bound fits. Here it does
not: the plateau is 11,610 MB against a 10,954 MB VM.

Wedges continued after the cap was raised - 08-17 at 14:52, 17:27, 18:11, 20:41; 08-18 at 06:15,
08:25, 13:34, 16:35; 08-19 at 01:25 - with NQ peaking at 5,047 MB on 08-17, well past the 3,587 MB
that the 08-14 report recorded as its worst. The 24 hours since have been clear only because the
buffer was cleared at 21:35Z and the swap is absorbing the rest.

## 7. What the buffer is actually for, and the options

`_frames` has three readers and they want different things:

- **`self._frames[0]` on eviction** (`heatmap.py:210-212`), which hands the aging-out frame to
  `clusterer.remove_frame` so the rolling window can subtract it. This is load-bearing: the deque
  **is** the clusterer's delay line, so it cannot simply be deleted. It reads `bid_levels` and
  `ask_levels` only.
- **`self._frames[-1]` and `len(self._frames)`**, everywhere else.
- **A full iteration at `heatmap.py:363`**, rebuilding the clusterer when `cluster_ticks` changes,
  which happens when an operator types a bucket width into the Telegram key-levels thread. It also
  reads `bid_levels` and `ask_levels` only.

`clusterer.add_frame` aggregates to bins and keeps running statistics (`clustering.py:135-143`); it
retains no reference to the level dicts. So `_frames` is their sole owner.

**Option 1 is not a tradeoff and should be taken regardless of the rest.** `bid_order_counts` and
`ask_order_counts` are read at exactly one site, `heatmap.py:605-607`, and only off `latest`. No
other reader exists in `src/`. So 35,999 of the 36,000 retained copies are never read, and they are
half the dicts on every frame. Dropping them from everything but the newest frame is about half of
`_frames` at zero behaviour change.

The rest are genuine tradeoffs, and they decide what the liquidity analytics are allowed to see,
which makes them the operator's:

2. **Cut `frame_interval_ms` from 100 to 250.** Same hour at 4 fps. Roughly 60% off what is left.
   Not free: `min_persistence_frames` (300) and `membership_smooth_frames` (10) are counted in
   frames, so both need rescaling or the persistence thresholds move from 30 s to 75 s.
   `_cluster_refresh_every` self-adjusts and needs nothing.
3. **Cut `buffer_minutes` from 60.** Linear. The hour is the clusterer's whole lookback, so this
   shortens what counts as a persistent level. A doctrine change, not a sizing one.
4. **Retain binned frames instead of raw ones.** Store what `_aggregate_to_bins` produces rather
   than the raw level maps, which at `cluster_ticks = 20` is roughly 20x smaller. Best end state.
   It costs the rebuild at `:363`, which re-bins from raw levels at a new width; a bucket-width
   change would restart the window rather than replay it.
5. **Do nothing and raise the VM again.** The plateau is 11.6 GB on a 16 GB host, so this spends
   the last of the headroom the original `.wslconfig` rationale exists to protect.

**Per-container `mem_limit` still does not contain this, and the corrected diagnosis does not
rescue it.** The 08-14 report rejected it because no limit could both protect the VM and let NQ
live. That objection survives the correction for a different reason: the plateau is now known and
is 11,610 MB against a 10,954 MB VM, so limits sized above each product's real working set still do
not fit. Containment becomes available only after the footprint is cut.

NQ dominates because its `distance_clip_dollars` is 1,250 against GC's 200 and ES's 175
(`config/templates/nq-draft.yaml:57`), so its frames carry the widest band. That number was set from
ATR and is defensible; it is also why NQ is 5.5 GB and the other two are 3 GB.

## 8. The timeline control: the buffer never changed, the number of copies did

The operator's challenge was the right one and I had not run it: was the stack wedging before this
buffer existed? Answer: no, and the buffer's sizing has never once been edited.

**The parameters date to the repo's first commit and no commit has moved them.** `git log -S` over
`src/booksmart/indicators/liquidity/config.py` returns `a8bfc43 2026-07-09 Initial commit` for
`max_frames` and `frame_interval_ms`. `depth_levels` returns that plus `bef39ef 2026-07-10`, which
is WP2 transcribing the gold preset into the dataclass defaults at the same value. `heatmap.py`
itself is in `a8bfc43`. Since this repo was seeded from `booksmart_skeleton`, the code is older
than its own history here.

**A single product process has carried this footprint since May.** `public.system_metrics`,
`metric_name='memory_mb'`, daily mean and max for GC alone, months before ES or NQ existed:

| day | GC mean | GC max |
|---|---|---|
| 2026-05-21 | 4,145 MB | 4,460 MB |
| 2026-05-22 | 4,464 MB | 4,474 MB |
| 2026-07-09 | 3,289 MB | 3,301 MB |
| 2026-07-10 | 3,304 MB | 3,313 MB |

So "three products do not fit" is the right shape but understates the history. One product was
already spending half an 8 GB VM.

**What changed on 2026-07-20 is the count.** `a27946b 2026-07-20 deploy: ES/NQ product processes +
slim Telegram topology on the new supergroup` took the stack from one product process to three.
ES and NQ first appear in `system_metrics` on 2026-07-19. The first Docker engine wedge diagnosis
is dated 2026-07-23. Three days.

**And the 2026-07-23 diagnosis rests on a measurement its own day refutes.** That diagnosis
concluded *"Root cause = Windows-side memory pressure, NOT VM/OOM. Workload is tiny (<1GB total) so
'outgrows the VM' is dead"*, from a `docker stats` snapshot reading **~770 MB for all 8 containers,
the 3 app procs ~150 MB each**. The hourly series for the three products on 2026-07-23:

```
00:00  5,459 MB     08:00  3,747 MB     16:00  5,167 MB
01:00  5,458 MB     09:00  4,100 MB     17:00  5,685 MB
02:00  3,016 MB     10:00  4,509 MB     18:00  5,551 MB
03:00  2,453 MB     11:00  4,870 MB     19:00  5,879 MB
04:00  3,770 MB     12:00  4,956 MB     20:00  5,988 MB
05:00  4,297 MB     13:00  5,018 MB     21:00  5,577 MB
06:00  4,741 MB     14:00  5,133 MB     22:00  1,360 MB
07:00  5,173 MB     15:00  3,237 MB     23:00  2,367 MB
```

The lowest hour of that day is 1,360 MB and the day's mean is 4,428 MB, in an 8 GB VM. A 450 MB
reading for the three of them existed only in the minutes after a restart. **So the founding fact
of the July root cause was sampled at the bottom of the sawtooth**, exactly as the 2026-08-14
report was sampled on the rising limb. Same instrument error, one month earlier, opposite end of
the curve. That is most of the answer to why this took so long to find: every diagnosis of the
wedge has sampled a process whose memory curve is a two-hour ramp with a restart at the end, and
the wedge itself is what triggers the restart, so the sampling is not independent of the fault.

**The step at 2026-08-17 confirms section 4's claim by measurement rather than inference.** Sum of
the three products' daily maxima:

| day | sum of per-product maxima |
|---|---|
| 08-10 | 7,919 MB |
| 08-13 | 6,948 MB |
| 08-14 | 7,859 MB |
| 08-17 | **10,307 MB** |
| 08-18 | **11,290 MB** |
| 08-19 | 10,799 MB |

The VM went from 8 GB to 11 GB on 2026-08-15. Nothing grew faster afterwards; the processes were
finally allowed to finish filling a buffer that the old ceiling had been truncating. The peak sat
just under the VM size before the raise and just under the new VM size after it, which is the
signature of a working set clipped by its container rather than of a leak.

## 9. What is NOT established

- ✅ **CLOSED 2026-08-20. The per-frame byte cost was arithmetic; it is now measured.** The caveat
  here said the step from "3.11M objects" to "several GB" was inference from dict sizing, and that a
  `tracemalloc` snapshot would close it. Taken, not around the 21:00Z clear but the better way: both
  frame shapes built from the same synthetic book, at each product's real `cluster_ticks` and
  `tick_size` from `config/templates/*.yaml`, measured with `tracemalloc` and scaled to the full
  36,000-frame buffer. **GC 2,547 to 85 MB, ES 5,079 to 160 MB, NQ 5,079 to 66 MB; three products
  12,706 MB to 310 MB.** The old total lands near the 11,610 MB measured off the cgroups at
  2026-08-20T01:40Z, which is the check that the model is not fantasy, and it settles the section 1
  question of whether the buffer is most of the footprint or only part of it: it is nearly all of it.
  **One thing the measurement corrected: NQ's advantage is its BIN WIDTH, not its clip.** The buffer
  compresses by `cluster_ticks`, and NQ's is 60 against GC's 20, so NQ gains 77x where GC gains 30x
  even though NQ's `distance_clip_dollars` of 1,250 is what makes its raw book the largest. The fix
  is `069242a`, decision D290; the numbers above are what it removes at the next deploy, not what has
  already been removed from the running processes.
- **Whether GC and ES have a second consumer.** Their `_frames` is the same 36,000, but their
  allocated_blocks profile was not walked sample by sample here, only NQ's.
- **The 11:58 anomaly from the 08-14 report** is still unexplained and this document does not touch
  it.
- **The May 2026 GC readings cannot be tied to this repo's git history.** `system_metrics` is the
  same production database throughout, and the `instrument` column says GC, so a single product
  process demonstrably ran at 4.1 to 4.5 GB then. But this repo was seeded from `booksmart_skeleton`
  and its first commit is 2026-07-09, so the configuration that produced those readings lived in
  the sibling repo and is not readable from here. The claim that survives is the measurement, not
  an attribution of it to these parameter values.
