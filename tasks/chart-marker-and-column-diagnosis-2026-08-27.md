# Chart markers and the two slow columns - diagnosis, 2026-08-27

## STATUS

- **STATUS:** diagnosis complete on all four items. One fix planned and unstarted (VP1-VP5).
- **LAST UPDATED:** 2026-08-27, the session that measured it.
- **DONE:**
  - Marker anchoring measured across all three products (items 1 and 3 below). No commit; this file is the artifact.
  - Resting-order column measured across all three products (item 2). No commit.
  - Volume-profile column root-caused to a client-side defect (item 4). No commit.
  - `f1f05fbc` themed the pointer-mode cursor, unrelated to the above, pushed.
- **NEXT:** the operator has not yet called item 3's presentation option or ratified item 2's
  recalibration. Item 4's fix (VP1-VP5) is a coding call and needs no ruling, but it changes a core
  type contract, so it is written as a spec here first. Start at **VP1**.
- **DECIDED:**
  - The VP `min_occupied_bins` floor STAYS. It is correctly scoped on the backend and the defect is
    entirely client-side. Do not re-litigate the floor.
  - Reaction flags are anchored correctly. `lvl.price_zone` is the right price for an event about a
    level. The defect is which TRANSITIONS draw, not where they draw.
  - Absorption `price_level` is always a real print. Only the x position is in question, and the
    current convention is defensible, so it is the operator's call rather than a bug.
- **OPEN:**
  - Item 3: which of the three presentation options (below). Operator's, because the product is a
    visual convention a human reads.
  - Item 1: whether to draw absorption at `last_trade_time` instead of the adjudication time.
    Operator's, same reason.

## The question this started from

Operator, verbatim: *"absorption squares, levels reactions flags sometimes happen where price never
touched, this doesnt make sense to me. isnt absorption and reactions happenning at the current
price?"* and, separately, that the resting-order column *"isn't showing much"* and the volume-profile
column *"is taking long to display"*.

The operator corrected the framing once and the correction is recorded here because it changed the
work: *"I was asking you to investigate not saying that the positioning was wrong"*. Everything below
is a measurement or a file read, labelled as such. Where I formed an opinion it is marked as one.

---

## Item 1: absorption squares

**The price was never wrong.** `detector.py:163-166` enters on `on_trade` and rounds `trade.price` to
the tick grid, so `candidate.price` - which becomes `price_level` at `:504` - is always a price that
actually printed.

**The x position is the adjudication time, not the absorption window.** The event is stamped
`timestamp=ts` at `:503`, where `ts` is the timestamp of whichever trade resolved the candidate.
`_scan_impact`'s own docstring at `:303` states the rule: *"IMPACT/REJECTED check across ALL pending
candidates (any trade price)."* So a candidate at price P is resolved by a trade at some other price,
at a later time, and the square is drawn at that later time.

`first_trade_time` and `last_trade_time` are on the Python event (`:509-510`) and are **not on the
wire**: `frontend/src/types/events.ts:151-165` declares `price_level`, `timestamp` and
`time_window_ms` and neither trade time.

**Verdict.** Mechanism, read from the tree. The square sits at a real traded price and at the moment
the absorption was *adjudicated*. Whether that is the right moment to draw is a product convention,
not a defect, so it is the operator's call. The plumbing to change it is two wire fields.

## Item 2: the resting-order column

**A real defect, and ES only.** Measured over 24h against each product's own `block_min_size`:

| product | `block_min_size` | levels seen | p50 | p90 | max | pass the filter |
|---|---|---|---|---|---|---|
| **ES** | **2000** | 5,911 | 344 | 713 | 2,758 | **19 (0.3%)** |
| GC | 20 | 11,442 | 33 | 139 | 303 | 6,790 (59%) |
| NQ | 50 | 8,254 | 39 | 227 | 533 | 3,683 (45%) |

GC and NQ threshold just under their own medians, which is what a size filter is for. ES's threshold
sits **above its own p90 and near its 24h maximum**, so it admits almost nothing. The
scale-equivalent value for ES is near 300.

**Caveat, stated because it bounds the claim.** `avg_volume` on `liquidity_key_levels` is a proxy for
the COB block that `cob.py:108` actually filters, not literally the same object. The ratio between
products is the finding; the absolute number to set wants one confirming read against the COB path.

**Verdict.** Coding call, mine to take under the autonomous-bug-fix rule. Not yet applied.

## Item 3: level-reaction flags

**The state machine is driven by the ORDER BOOK, not by trades.** `_book_step` (`level_reaction.py:412`)
is reached from `on_book`, and every transition is evaluated against the book's `mid`. A flag can
therefore fire with no trade at that level at all. The operator's *"price never touched"* is literal
rather than approximate.

**Every transition emits.** `_enter` (`:1024-1066`) is the sole state mutator and publishes a
`LevelReactionEvent` at all fourteen of its call sites, with `price=lvl.price_zone` (`:1050`),
`timestamp=datetime.now(timezone.utc)` (`:1049`), and `distance_ticks` computed at `:1044` and set at
`:1059`.

**Four of those transitions are not interactions:**

| site | transition | what it means |
|---|---|---|
| `:429` | TRACKING to APPROACH | mid came within `approach` ticks. Never touched |
| `:456` | APPROACH to TRACKING | mid left again without ever testing |
| `:468` | TEST to TRACKING | the test fizzled, price walked away |
| `:481` | REVERSAL_WATCH to TRACKING | the watch fizzled |

The last two are the housekeeping exits the operator asked about. The code comments at `:463-466` and
`:475-479` say why they exist: without them a level *"sticks in TEST forever and never clears"*. They
are deliberate and correct. **I earlier called them uninformative and that was wrong** - a transition
existing for a housekeeping reason is not evidence it carries no information.

**The frontend discards the field that would separate these.** `useOverlayData.ts:467-478` reads
`level_price`, `ts` and `naked`, and never reads `ev.state` or `ev.prev_state`, both of which are
already on the wire (`types/events.ts:414-425`). So all fourteen transitions draw an identical pin.

**Partial mitigation already in place.** `sameReaction` (`overlays/data.ts:318-327`) collapses pins on
rounded price plus `|dts| <= 5s`. The residual case is a slow sequence: approach at T, test at T+30s,
abandon at T+90s is three pins, none deduped.

**Recommendation, and it is an opinion.** Option (c), shaped as a **whitelist**: draw only TEST entry
(`_begin_test`, `:836`), REVERSAL_WATCH entry, BREAK_TEST entry, and any terminal carrying a
`scenario` (S1-S6). A whitelist rather than a blacklist so a state added later defaults to silent.
Cost is one filter in `useOverlayData.ts`; no wire change, no Python, no rebuild, no deploy.

Rejected: (a) drawing at `mid` relocates the mark to a price where nothing happened either, and needs
`mid` on the wire. (b) dimming by `distance_ticks` still draws a mark for a non-event, and needs a
wire field.

**Implementation trap.** The `naked` map is written at `:471`, BEFORE the ring push at `:476`.
Suppressing the whole handler stops naked-level shading updating. The filter goes on the ring push
only.

## Item 4: the volume-profile column

**Root cause found, and it is client-side.** The two layers are working against each other:

| layer | bars (`price_buckets`) | value area (`poc`/`vah`/`val`) |
|---|---|---|
| tracker | ungated, *"a sum per bin is honest at any bin count"* (`tracker.py:304-306`) | withheld below `min_occupied_bins` (`:359-363`) |
| serializer | on the wire (`serializers.py:749`) | null |
| **frontend** | **discarded together with the band** (`useOverlayData.ts:402-412`) | - |

`useOverlayData.ts:402-412` sets `data.vp = null` and returns whenever any of `poc`, `vah`, `val`,
`session_high` or `session_low` is null. `bins` is only assigned at `:421`, inside the branch that
runs when all five are present. So the bars are invisible for exactly as long as the value area is
withheld, which on GC is the first ~22 bars of tape.

**The clearing is not gratuitous and the comment says why** (`:403-408`): an early `return` left the
PREVIOUS session's band drawn across the gap, which was a genuine wrong-session bug. The fix was
right about the band and took the bars with it.

**Things ruled out, each by a read rather than by reasoning:**

- Not the 30s cadence. `main.py:5601-5611` has `await asyncio.sleep(30)` at the END of the loop, so
  the first publish is immediate.
- Not a missing replay on connect. `server.py:384` keeps a `_latest_events` cache, `:700` sends it on
  connect, and `:1107` names VOLUME_PROFILE explicitly.
- Not the backend floor. See the table above.

**Two stale details in that same comment**, worth correcting when the code is touched and not worth a
commit on their own: it cites `tracker.py:267` for the floor, which is now `:359`; and it describes GC
as *"eight $2 bins"* where GC is `min_occupied_bins: 16` at `cluster_ticks: 10` = $1.00/bin. Both give
$16 of range, so the conclusion stands and only the decomposition is wrong.

### Fix plan, not yet started

The band and the bins have different availability, so the type should say so. `composeVpBand`
(`compose.ts:103-118`) currently folds both into one `VpBandSpec`, which is why this is a type change
and not a one-line edit.

- **VP1.** Failing test first, committed alone. In `useOverlayData.hydrate.test.tsx`, emit a
  VOLUME_PROFILE frame with `poc`/`vah`/`val` null, `session_high`/`session_low` numeric and
  `price_buckets` populated, then assert `probe()?.vpBins.length` is non-zero. The probe seam already
  exists at `useOverlayData.ts:726`. This must go red on the current code.
- **VP2.** Widen `VpLive.poc`/`vah`/`val` to `number | null` (`overlays/data.ts:41-43`).
- **VP3.** Widen `VpBandSpec` the same way and stop `composeVpBand` returning null for a
  band-less-but-binned profile. Keep the `vp.bins.length === 0` guard; that one is correct.
- **VP4.** `profileBand.ts` skips the three level lines when their price is null, and draws the bars
  regardless.
- **VP5.** `useOverlayData.ts:402-412` clears the BAND and keeps the bins, instead of clearing the
  frame. The wrong-session symptom the original fix closed must stay closed: assert it.

`hydrate.ts` is the second producer of the same field and needs checking in VP2, not a separate step.

**Blast radius.** Frontend only. No Python, no wire change, no migration, nothing under `config/`,
`skills/` or `.env.prod`, no container, no image rebuild. It reaches production only through
`scripts/deploy.ps1`; a bare `npm run build` publishes to the live TLS edge and must not be run.

**Collision warning.** The other session's marker-hover sprint (MH1-MH9, D453) claims
`overlays/data.ts` among its files. VP2 edits that file. Coordinate before starting, or sequence
after MH lands.

---

## What is NOT claimed here

- No runtime measurement was taken of the VP column's actual first-paint time on any product. The
  root cause is read from the tree; the ~22 bars figure is GC's measured median cost to reach the
  occupied-bin floor, which is the floor's cost and not a measured paint latency.
- ES and NQ were not separately measured for the time-to-floor. Their spans are computed from their
  own config and are labelled inference in the item 4 table.
- The candle stream and the trade stream are two independent paths and can disagree. Measured over
  24h on `source='live'`, joined per minute: ES 97 minutes with no bar of 757,418 trades, GC 78 of
  106,777 with 489 prints outside the bar hi/lo, NQ 65 of 414,977 with 0 outside. Real, GC-only for
  the hi/lo case, and far too small to explain what the screenshots show.
