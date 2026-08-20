# The wedge is not a leak: correcting the 2026-08-14 root cause

STATUS: DIAGNOSIS COMPLETE. No fix applied - the fix is a product-behaviour decision, see section 7.
LAST UPDATED: 2026-08-20, written from a live investigation following `diagnose`.
SUPERSEDES: the "unbounded heap growth" reading in `docs/docker-wedge-root-cause-2026-08-14.md`,
and the "no leak behind the growth" reading in the `.wslconfig` comment of 2026-08-15. Both are
half right and neither is usable as written.

---

## 1. The finding, in one paragraph

There is no leak. The three product processes hold a working set that is legitimately larger than
the WSL VM, and it is dominated by one structure: `LiquidityHeatmap._frames`, a deque of 36,000
full-depth order-book snapshots per product, which is one hour of book at 10 frames per second.
The buffer fills in about two hours of live tape, holds flat for the rest of the session, and is
cleared at the daily break. It accounts for **72% of NQ's live Python objects**. The wedge happens
because three of these plus the fixed stack do not fit, and because the allocator never returns the
high-water mark to the OS once the buffer has been full.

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

Read the last three rows first. The session break at 21:00Z clears `_frames`, and 3.11 million
objects go with it, out of 4.35 million held. **After the clear the process is flat**: about 4,800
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

The only place `_frames` is iterated in full is `heatmap.py:363`, rebuilding the clusterer when
`cluster_ticks` changes - which happens when an operator types a bucket width into the Telegram
key-levels thread. Every other use is `len(self._frames)` or `self._frames[-1]`. The clusterer
maintains its own statistics incrementally through `add_frame` / `remove_frame`, so the live
analytics never read the history.

So the system retains one hour of full-depth book per product, at 10 fps, in RAM, to support a rare
manual replay. **This is a decision about what the liquidity analytics are allowed to see, so it is
the operator's, not mine.** The options, cheapest first:

1. **Cut `frame_interval_ms` from 100 to 250 or 500.** Retains the same hour at 2 to 4 fps. Costs
   `_frames` 60 to 75% of its footprint and changes the clusterer's sample density, which moves
   persistence percentages. Reversible in a template.
2. **Cut `buffer_minutes` from 60.** Straight linear reduction, and the honest question is what the
   hour was chosen for; nothing reads more than the last frame except the rebuild.
3. **Drop `bid_order_counts` / `ask_order_counts` from the retained frame.** Half the dicts per
   frame. They are read by the marker at capture time; check whether the rebuild path needs them.
4. **Keep the buffer and stop retaining raw frames for the rebuild** - snapshot what the clusterer
   would need instead. Largest change, best end state.
5. **Do nothing and raise the VM again.** The plateau is 11.6 GB on a 16 GB host, so this takes the
   last of the host's headroom and the original `.wslconfig` rationale is what it spends.

NQ dominates because its `distance_clip_dollars` is 1,250 against GC's 200 and ES's 175
(`config/templates/nq-draft.yaml:57`), so its frames carry the widest band. That number was set from
ATR and is defensible; it is also why NQ is 5.5 GB and the other two are 3 GB.

## 8. What is NOT established

- **The per-frame byte cost is arithmetic, not a measurement.** The object counts are measured, the
  clear is measured, the cgroup totals are measured. The step from "3.11M objects" to "several GB"
  is inference from dict sizing. A `tracemalloc` snapshot around the 21:00Z clear would close it,
  and the 08-14 report's objection to `tracemalloc` - that it allocates in proportion to the heap -
  applies less now that the plateau is known and the sample can be taken just after a clear.
- **Whether GC and ES have a second consumer.** Their `_frames` is the same 36,000, but their
  allocated_blocks profile was not walked sample by sample here, only NQ's.
- **The 11:58 anomaly from the 08-14 report** is still unexplained and this document does not touch
  it.
