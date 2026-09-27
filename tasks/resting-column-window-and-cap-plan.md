# Resting column: retire the display cap and window as selectors

Follow-on to `tasks/resting-column-display-floor-plan.md` (D483), which opened the
size floor at the `get_cob_snapshot` seam and left the cap as a recorded open
question. This plan closes that question and adds the window, which the operator
raised on 2026-08-31.

```
STATUS: complete on branch `resting-cob` (priority row 11); not in main
  and not deployed
LAST UPDATED: 2026-09-27T17:00Z, after this session's re-verification.
  Before that: 16:55Z at the implementer's dispatch; 2026-09-25, the gear
  default decided with my recommendation (D298)
  and NEXT moved to the current route; 2026-08-31 (planning session,
  Fable 5 max)
DONE:
  - D483 shipped in-tree (floor 1, cap 120), verified, NOT deployed
  - Book depth and daily range measured; see "Measurements"
  - Recommendation re-evaluated; nearest-to-mid REFUTED, see "Re-evaluation"
  - 2026-09-27: D612 allocated and written (`9ffa36bc`), carrying the
    tables, the rejected options and the pre-verification. Book depth
    re-measured (ESZ6 max 1,373, GCZ6 1,896, NQZ6 2,016), so 6,000 still
    never binds. E1 and the four tests pre-verified in scratch against
    `4aadebb3`: red is 2 of 4 (T2a, T2b), not the three-of-four written
    under "Tests"; T2c and T2d are green guards. M1 kills T2a only, M2
    T2b only, M3 T2d only, M4 T2c and the D483 control
  - Branch `resting-cob` in worktree
    `C:\Users\Tatenda Bwerinofa\Projects\booksmart-cob`: `39a76ff0` red
    (2 failed, 29 passed), `26bee813` E1 (31 passed), `a1a309e7` this
    session's `get_cob_snapshot` docstring fix (it still said in-window).
    Re-verified by this session at `a1a309e7`: red as stated, M1 to M4
    each kill exactly their tests, ruff clean, pytest 8,632 passed with
    only D348's intermittent failing under concurrent load (5 of 5 alone;
    D438 reads that as green). Shas recorded in D612
NEXT: the batched review at the merge into main (`opus-code-reviewer`,
  range `4aadebb3..a1a309e7` with this plan and D612), then the merge, then
  the deploy on the operator's go in words (image rebuild), then D612's
  post-deploy check
DECIDED: see "Locked decisions". Two numbers are fixed there and both are
  derived from a measurement in this file, not chosen. The overlay gear
  default is (a), shipping at 0 (2026-09-25; the operator went with my
  recommendation, D298, tasks/operator-rulings.md). 2026-09-27, mine: the
  go is my reading of "continue down the list"; the plan was re-checked
  for a weaker implementer and the brief carries the exact text, the red
  count and file-scoped commands. Review need check: needed, because the
  change reaches the running system; one review at the merge into main,
  batched with the other rows.
OPEN: none. Until 2026-09-25 this held the gear default.
```

## Request (trace-to-request)

Operator, 2026-08-31, on top of the standing "show **all** resting orders in the
book, not gated by the feed floor":

> is the 120 cap the most optimal (I assume this is for GC?) there are days when
> that range will be insufficient, or is it a moving cap based on current price?

Three questions, answered in "Measurements" below: the cap is not optimal, it is
not GC-specific, and it does not move. The window does move, and it is
occasionally insufficient exactly as the operator suspected.

## Mechanism today (verified 2026-08-31 against HEAD `5c0eb448`)

`build_cob_snapshot` (`indicators/liquidity/cob.py:95`) keeps a block when

```python
if size >= config.block_min_size and distance <= config.block_window_dollars:
```

where `distance = abs(price - mid)`, then sorts **size-descending** and truncates
to `config.max_blocks`. `display_cob_config` (`cob.py:59`, D483) already rewrites
two of those three inputs for the chart path only; `get_cob_context` (the AI and
signal path) keeps the locked values. The seam works and is not in question.

The three knobs, and which are per-product:

| knob | GC | ES | NQ | set where |
|---|---|---|---|---|
| `block_min_size` | 20 | 300 | 50 | template `cob:` / heatmap-derived — **overridden to 1 on display** (D483) |
| `block_window_dollars` | 100.0 | 80.0 | 600.0 | `config/templates/{es,nq}-draft.yaml`; GC falls to the `CobConfig` default |
| `max_blocks` → `_DISPLAY_MAX_BLOCKS` | 120 | 120 | 120 | `cob.py:56`, one flat constant for all three |

So the cap is **product-independent** and the window is the per-product knob.
Neither is GC-specific; the 120 was mirrored off `_COB_MAX_BINS`
(`serializers.py:788`), which caps the *ladder*, and was carried over as a guess.

## Measurements (2026-08-31, production Timescale)

**Book depth.** `public.heatmap_columns`, 7 days, `level_count + dropped` — the
whole book, since `dropped` counts levels outside the ±512-tick band rather than
discarding them silently (`heatmap/column.py:118-127`). The heatmap reads
`get_depth(n_levels=3000)` (`heatmap.py:210`), so this is not a truncated view.

| instrument | columns | avg book | p99 | max |
|---|---|---|---|---|
| ESU6 | 383,083 | 1,247 | 1,306 | 1,543 |
| GCZ6 | 545,914 | 1,317 | 1,421 | 2,142 |
| NQU6 | 382,727 | 2,165 | 2,698 | **3,368** |

**The cap binds by 10 to 28x on every product, on every column.** It is not a
pathology guard today, it is the dominant selector — and because the sort is
size-descending, what survives is the 120 largest anywhere in the window, which
the client then clips to the visible price range (`restingBand.ts:143`). That is
the structural emptiness the operator reported, and D483's floor fix does not
touch it.

**Daily range vs the window.** `public.minute_bars`, 30 days, per-day high−low.
The window is a **half**-width around mid, so the comparison is `2 × window`:

| instrument | avg range | p90 | max | window ± | full width | verdict |
|---|---|---|---|---|---|---|
| ESU6 | 55.65 | 86.25 | 156.75 | 80 | 160 | max is 98% of the window |
| GCZ6 | 90.97 | 193.00 | 214.80 | 100 | 200 | **max exceeds the window** |
| NQU6 | 390.67 | 607.25 | 1124.75 | 600 | 1200 | max is 94% of the window |

The operator is right. On an average day the window comfortably covers the day's
range from any position within it. On roughly the top decile of days it does not:
a trader sitting at the low of a 215-point GC day has 100 of the 115 they need to
see the high. The window **is** mid-anchored and recomputed every snapshot, so it
tracks price and never goes stale as the market trends — what is fixed, and
occasionally short, is its *width*.

## Re-evaluation of the standing recommendation

D483 left this open: *"selection order is now an open UI design question
(nearest-to-mid, or a cap above the observed max)"*.

**Nearest-to-mid is refuted, by the density the measurement implies.** GC carries
~716 levels inside ±$51 (p90 in-band count), so the 120 nearest to mid span
roughly ±$8. That is a tight clump at the mid with the rest of any normal chart
blank — it swaps "scattered and mostly off-screen" for "clumped and mostly
off-screen", and it still does not show all resting orders. Discard it.

**The remaining branch is the right one, and it generalises to the window.** Stop
treating either bound as a selector on the display path: let the book itself be
the bound, and keep a cap purely as a guard against a frame with no ceiling.

Two facts make removing the window safe rather than reckless:

- **The book does not accumulate stale far levels.** If it did, the totals above
  would drift upward within a session; instead ES reads avg 1,247 against p99
  1,306, and all three are tight. Levels are removed on write
  (`order_book.py:174`, `:358-361`).
- **Off-screen blocks cost bytes and nothing else.** The client clips to the
  visible range before drawing, so a level the trader cannot see draws nothing
  and sets no scale (`restingBand.ts:98`, `:143`).

## Locked decisions

1. **`build_cob_snapshot` is still not modified**, and neither is
   `get_cob_context`, any template, or `LOCKED_PRODUCT_PARAMS`. The whole change
   is inside `display_cob_config`. The size-descending sort **stays**: with the
   new cap it never binds, and if a pathological book ever reaches it, largest
   first is the right thing to keep.
2. **`_DISPLAY_MAX_BLOCKS = 120` → `6000`.** Derived, not chosen: 1.78x NQ's
   measured 7-day maximum of 3,368. It bounds a worst-case frame at roughly
   450 KB and never binds in observed operation.
3. **The display window is opened to a large FINITE sentinel**, not `float("inf")`:

   ```python
   _DISPLAY_BLOCK_WINDOW = 1_000_000.0
   ```

   ⚠️ **`inf` is a live trap and this is the reason the constant exists.**
   `telegram/formatters.py:212` does `str(int(snapshot.block_window_dollars))`,
   and `int(float("inf"))` raises `OverflowError`. That formatter is fed by
   `main.py:359`, which builds its own snapshot on the default `CobConfig`, so it
   is **not** reached today — but the two are one refactor apart, and a finite
   sentinel costs nothing and closes it. T2d below pins this so a later
   "simplification" to `inf` fails a test rather than a Telegram post.
4. **No wire-contract change.** `block_window_dollars` is not serialized
   (`serializers.py:805-833` emits `mid`, `bins`, `blocks`, `block_min_size`,
   `balance`, `regime`), so nothing on the frame changes shape. `_COB_MAX_BINS`
   still caps `bins` at 120 and is untouched — it governs the ladder, not the
   column.
5. **Zero frontend changes in this plan.** The gear default is a separate
   operator decision, below.
6. **The wire cost is accepted and measured**: NQ's average book of 2,165 blocks
   at roughly 76 bytes each is ~165 KB per COB_SNAPSHOT frame, at the 10 s
   `cob_ws_loop` cadence — about 16.5 KB/s per client per product. See "Mention,
   not fix" for the 54% saving that is available and deliberately not taken here.

## Edits

**E1**, and it is the only one. `src/booksmart/indicators/liquidity/cob.py`:

```python
_DISPLAY_MAX_BLOCKS = 6000
_DISPLAY_BLOCK_WINDOW = 1_000_000.0


def display_cob_config(config: CobConfig) -> CobConfig:
    """Return ``config`` with the block floor, cap and window opened for display.

    The chart's resting column shows the whole book and filters it client-side,
    so none of the three gates here may decide what is drawn: the floor is the
    product's signal floor, and the cap and window were both selectors rather
    than guards (Dnnn). The window sentinel is finite because
    ``formatters.py:212`` calls ``int()`` on it.
    """
    return replace(
        config,
        block_min_size=1,
        max_blocks=_DISPLAY_MAX_BLOCKS,
        block_window_dollars=_DISPLAY_BLOCK_WINDOW,
    )
```

Docstring is 7 lines, inside the 15-line budget. Nothing else in the file, and no
other file. Every changed line traces to the request.

## Tests — red first, committed alone

Extend `tests/test_liquidity_cob.py`, in the section D483 added at `:364`
(`── Display path vs locked signal floor ──`). Reuse `_heatmap_with_floor_300()`
where it fits; add a second fixture for the wide/dense book.

⚠️ **Comment budget:** the section separator plus prose counts as ONE block and
only a line of *code* ends it. Keep any new comment run to 3 lines including the
separator — D483's red commit was refused here first.

- **T2a — window.** A heatmap on `CobConfig(block_window_dollars=100.0)` with a
  book carrying a level 400 price units from mid: `get_cob_snapshot().blocks`
  contains it. *Fails today* (windowed out).
- **T2b — cap.** A book with more than 120 in-window levels: all of them come
  back. *Fails today* (truncated to 120). Build the levels in a loop; 130 is
  enough and keeps the test fast.
- **T2c — control, green today and after.** Same heatmap, same book:
  `get_cob_context()["blocks"]` still excludes the 400-away level and still
  carries at most 5. This is the decoupling pin.
- **T2d — the `inf` trap.** `int(get_cob_snapshot().block_window_dollars)`
  returns an int and does not raise. *Fails today only under mutation M3*; it is
  green before and after the fix, so it is a guard rather than a red arm. State
  that in the commit body so the red commit's three-of-four is not read as a
  miscount.

## Mutations (pin-the-defect, after green)

Apply to the fix, run the new tests, confirm the named kill, revert. Re-run the
**whole** set after each, not just the named arm — a new guard in front of an old
one can revive its mutant.

- **M1** drop `block_window_dollars` from the `replace` → **T2a** fails.
- **M2** `_DISPLAY_MAX_BLOCKS = 120` → **T2b** fails.
- **M3** `_DISPLAY_BLOCK_WINDOW = float("inf")` → **T2d** fails.
- **M4** `get_cob_context` also builds through `display_cob_config` → **T2c**
  fails, and only T2c. If it kills anything else, the control is not isolating
  what it claims to.

Report all four kills and confirm the tree is byte-identical afterwards.

## Verification

```bash
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

`--no-cache` is load-bearing; the cache is mtime-keyed and returns a stale clean.

Must stay green untouched: `tests/test_liquidity_cob.py` (build semantics
unchanged), `tests/test_wp10_fix_b_esnq.py` (asserts the per-product
`_cob_config.block_window_dollars` of 80 / 600 / 100 — this change must not move
them), `tests/signals/test_signal_construction.py`,
`tests/websocket/test_new_events.py`, `tests/test_config_golden_snapshot.py`
(`golden_config_gc.json:94`, `:102` pin 100.0).

No frontend build. Nothing under `frontend/` changes, and a bare `npm run build`
writes straight into the live `frontend/dist` mount and is forbidden regardless.

## Records

- Allocate the next `Dnnn` in `docs/work-inventory.md` immediately before the
  edit — grep that file alone for the highest `**Dnnn**`, and commit the append
  path-scoped straight away. Two sessions share this tree.
- The row supersedes D483's cap clause: it records that 120 was a selector rather
  than a guard, carries the depth and daily-range tables above as the evidence,
  and records nearest-to-mid as **considered and rejected** with the density
  reason.
- Update this file's STATUS block after each commit, with shas.

## Deploy

`src/` only, so it needs the image rebuild and folds into the same pending deploy
as D483 and the undeployed frontend fixes D459 / D461 / D463. No `config/`,
`skills/`, `frontend/dist` or `.env.prod` edit, so none of the live-mount or
staged-deploy hazards apply.

Post-deploy check, one frame per product: `block_min_size == 1`, and
`len(blocks)` in the high hundreds to low thousands rather than exactly 120.
A frame still returning exactly 120 means the image did not move.

## Operator decision pending (not a blocker for E1)

**The overlay gear default.** `frontend/src/store/overlaySettings.ts:164` is
`cobGear: { minBlockSize: 0, dedupEpsilonTicks: 3 }`, set per product via
`setGear(product, 'cobGear', …)`. With the floor at 1 and the window open, a
default of 0 means the first load after deploy draws the entire book: at a
one-day GC zoom that is roughly 600 levels over ~650 px, so the 5 px bars tile
solidly and the printed sizes overprint into mush. The bars are honest; the
labels are what break.

This is a UI design call, so it is the operator's rather than mine. Two options:

- **(a) Ship as planned, default 0.** The column is complete out of the box and
  the trader dials the gear up once; `overlaySettings` persists it per product.
  Matches the operator's stated model exactly ("editable in the overlay").
- **(b) Seed the default at the product's signal floor** (GC 20 / ES 300 /
  NQ 50), so the first load resembles today and the trader dials *down* to see
  everything. Costs a `minBlockSize` default change plus an
  `OVERLAY_DEFAULTS_REV` bump so persisted settings migrate, and the default is
  currently one global literal, so per-product seeding is new plumbing.
  ⚠️ It also cannot read the floor off the wire any more: `block_min_size` now
  publishes 1 by design, so the product floor would have to be hardcoded
  client-side or added as a new field.

**Recommended: (a).** It is what the operator asked for, it needs no code, and
(b) can be added later without undoing it. Recorded as a recommendation of mine
so that if it is taken it stays mine.

**Decided 2026-09-25: (a).** The operator went with my recommendation (D298).

## Mention, not fix

- **A free 54% cut in the payload, deliberately not taken.** The wire block is
  `{"price", "size", "side", "age_s"}` (`serializers.py:815`) and the client
  parses **only** `price` and `size` (`useOverlayData.ts:989-1000`); `age_s`
  appears nowhere in `frontend/src` outside mock fixtures. Dropping the two dead
  fields takes a block from ~76 to ~35 bytes. It is excluded here because it is a
  published-event shape change with a parity gate that pins the key set exactly
  (`frontend/src/services/mock/cobParity.test.ts:92`), so it costs that test plus
  two mock fixtures plus `useOverlayData.hydrate.test.tsx:1202` — real blast
  radius on a surface the request did not name. Worth its own task if the frame
  size ever matters.
- `cobGear.dedupEpsilonTicks` (default 3) is threaded to `compose.ts:55` as
  `epsilonTicks`, but `composeCob` (`overlays/cob.ts:28`) takes no epsilon and
  dedups at exactly one tick. A 3-tick dedup would thin a full column ~3x, so if
  this knob is meant to reach COB it is a second declutter control that is not
  wired. Pre-existing; flagged, not touched.
- `main.py:359` still builds the Telegram liquidity post on a bare
  `build_cob_snapshot(order_book)` — default `CobConfig()` for every product,
  ignoring the product `cob:` section. Carried over from D483's plan, unchanged.
- `docs/es-calibration-plan.md:173`, `:275` and `docs/prompt-pack.md:91` still
  document ES `block_min_size` as 2000, stale against D455's 300. `docs/` is
  forward-only; mention only.

## Note to the implementer

Decision-complete: no design choices remain in E1. Both constants are derived
from the tables above — do not re-tune them without re-running the query. Anchor
on identifiers, not line numbers (`display_cob_config`, `build_cob_snapshot`,
`get_cob_context`, `_DISPLAY_MAX_BLOCKS` exist; `_DISPLAY_BLOCK_WINDOW` does
not yet). If a cited fact is false rather than merely moved, STOP and report
instead of redesigning around it.
