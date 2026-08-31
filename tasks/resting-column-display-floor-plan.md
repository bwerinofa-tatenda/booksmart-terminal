# Resting column: decouple the display floor from the locked signal floor

```
STATUS: IMPLEMENTED, verified, NOT deployed
LAST UPDATED: 2026-08-31 (implementation session, Opus 5 high)
DONE:
  - Plan written and committed              dc902095
  - Red: four arms, three failing           aebc31f1
  - D483 row allocated and committed        39501753
  - Green: the three edits                  95e23ff1
  - Mutations M1-M4, all four killed, tree restored byte-identical
  - Gates: full suite 7,177 passed / 27 skipped; ruff --no-cache clean
NEXT: nothing in this tree. It ships on the next `scripts/deploy.ps1` run,
  which is the operator's to start, alongside the undeployed frontend fixes
  D459 / D461 / D463 for the same symptom. Post-deploy check: one
  COB_SNAPSHOT frame per product carrying `block_min_size == 1` and more
  than five blocks on an active book.
DECIDED: see "Locked decisions". All held on contact with the code; nothing
  in the plan was refuted during implementation.
OPEN: none.
```

## Request (trace-to-request)

Operator, 2026-08-31, verbatim intent: the resting-orders column should show
**all resting orders in the book**; it must **not be affected by the feed floor
(minimum block size)**; the floor stays **editable in the overlay** (already
wired client-side). Fold into the next deployment — nothing has been deployed
since 2026-08-27T22:24Z, so this rides along with D459/D461/D463.

## Mechanism today (verified 2026-08-31 against HEAD `459c6b05`)

The column (`frontend/src/features/chart/engine/restingBand.ts`) renders
`COB_SNAPSHOT.blocks`. The producer chain:

- `OrderBook.get_resting_levels()` (`src/booksmart/feeds/rithmic/order_book.py:380`)
  returns every level, unfiltered. Empty levels are deleted on write
  (`order_book.py:174`, `:358-361`), so **every level has `total_size >= 1`**.
- `build_cob_snapshot(order_book, config)` (`indicators/liquidity/cob.py:82`)
  keeps a block only if `size >= config.block_min_size` and
  `|price-mid| <= config.block_window_dollars` (`cob.py:108`), then sorts by
  size descending and truncates to `config.max_blocks`, default **5**
  (`cob.py:131-132`).
- `LiquidityHeatmap.get_cob_snapshot()` (`heatmap.py:501-515`) builds with
  `self._cob_config` (template `cob:` section for ES/NQ; GC has no `cob:`
  section, so a heatmap-derived `CobConfig` at `heatmap.py:126-132`). Its
  docstring says it exists **only for the frontend COB_SNAPSHOT loop**, and
  that is true: the sole caller is `cob_ws_loop` at `main.py:5608`.
- `serialize_cob_snapshot` (`websocket/serializers.py:791`) forwards all
  `snapshot.blocks` uncapped and publishes `snapshot.block_min_size` so the
  overlay gear can hint that values under the feed floor are inert
  (`serializers.py:818-823`, #144).

Effective floors: GC 20 / ES 300 (D455) / NQ 50. Combined with the top-5-by-size
truncation and the client's visible-range clip (`restingBand.ts:98`, `:143`),
the column shows at most the 5 largest in-window blocks — and nothing when
those 5 sit off-screen. That, plus the still-undeployed `cob: false` default
(D459/D461), is the emptiness the operator reported.

**The coupling that shapes this plan.** `build_cob_snapshot`'s output feeds
three OTHER consumers that must keep the locked floor:

- `get_cob_context` (`heatmap.py:492`) → AI specialist context via
  `cob_blocks_as_dicts` (`cob.py:146`).
- Signal construction's stop-hunt scan reads those blocks and re-filters at
  `params.block_min_size` (`signals/construction.py:1316`), where
  `block_min_size` is a **LOCKED product parameter** — the startup guard at
  `construction.py:209-215` raises on any template/image disagreement.
- The Telegram liquidity post, `main.py:359` (see "Mention, not fix").

So the floor is removed **only at the display call site**, never in
`build_cob_snapshot` itself and never in the template or the locked table.

## Locked decisions

1. **`build_cob_snapshot` is not modified.** Every existing consumer and every
   existing test of it (`tests/test_liquidity_cob.py`) keeps its semantics.
2. **New pure helper in `cob.py`:**

   ```python
   _DISPLAY_MAX_BLOCKS = 120

   def display_cob_config(config: CobConfig) -> CobConfig:
       return replace(config, block_min_size=1, max_blocks=_DISPLAY_MAX_BLOCKS)
   ```

   (`from dataclasses import replace` — `dataclass`/`field` are already
   imported at `cob.py:10`.) One short docstring line: the display path shows
   the whole in-window book; the client overlay gear is the only floor.
3. **Floor is 1, not 0.** Levels always have size >= 1 (see above), so 1 means
   "no filtering" while keeping `snapshot.block_min_size` an honest published
   value. The frontend floor hint (`overlayFloors.ts`) marks values in
   `(0, floor)` inert — with floor 1 and an integer field it never fires,
   which is the intended end state. No frontend change needed for this.
4. **`_DISPLAY_MAX_BLOCKS = 120`**, mirroring `_COB_MAX_BINS = 120`
   (`serializers.py:788`): a pathology guard, not a selection. The
   `block_window_dollars` filter (GC 100 / ES 80 / NQ 600 price units) stays
   and bounds the wire alongside it.
   ⚠️ **The reason given here for keeping the size-descending sort was
   "at 120 the truncation should never bind on an MBP book, so redesigning
   the selection order for it is speculative". That was asserted from no
   measurement and is REFUTED, 2026-08-31, before deployment.**
   `public.heatmap_columns.level_count` over three days reads p90 716 to 946
   and max 1,372 across all three products, on a `depth_levels` of 3000, so
   this is a full MBO book and the cap binds hard on every product. The
   truncation is real, it keeps the largest blocks anywhere in the window,
   and the client then clips to the visible range, so the structural
   emptiness is reduced 24-fold rather than removed. **Selection order is
   now an open UI design question for the operator** (nearest-to-mid, or a
   cap above the observed max). It does not affect the floor removal, which
   is the dominant half of this change. Recorded in D483.
5. **`heatmap.get_cob_snapshot()` builds with
   `display_cob_config(self._cob_config)`.** One-line change at
   `heatmap.py:512` plus a docstring sentence. `get_cob_context`
   (`heatmap.py:492`) is untouched.
6. **No template change, no `LOCKED_PRODUCT_PARAMS` change, no WS contract
   change** (COB_SNAPSHOT field shape is identical; only values move), **zero
   frontend changes**. The overlay "Min block size" gear
   (`OverlayPopover.tsx`, `overlays/cob.ts:34`, default 0) already is the
   editable client floor the operator asked for.
7. **The wire cost is accepted**: worst case 120 blocks x ~60 bytes every 10s
   on one topic. No batching work.

## Edits

- **E1** `src/booksmart/indicators/liquidity/cob.py`: add `_DISPLAY_MAX_BLOCKS`
  and `display_cob_config()` as in decision 2. Comment budget: one-line
  docstring, no history.
- **E2** `src/booksmart/indicators/liquidity/heatmap.py:512`: build with
  `display_cob_config(self._cob_config)`; import it beside the existing
  `cob` imports at `heatmap.py:22`. Add one docstring sentence to
  `get_cob_snapshot` saying the display path floors at 1 by design.
- **E3** `src/booksmart/websocket/serializers.py:818-822`: trim the #144
  comment (it currently explains the floor-hint rationale at length) to <= 3
  lines reflecting the new state: the display path floors at 1, the client
  gear is the only working floor, value stays snapshot-sourced. Do not touch
  the field itself.

Nothing else. Every changed line must trace to the request.

## Tests — red first, committed alone

New file `tests/test_cob_display_path.py` (or extend
`tests/test_liquidity_cob.py`; follow its fixture style — it builds `OrderBook`
instances directly and passes explicit `CobConfig`s). The heatmap receives its
book via `on_book_update(order_book)` (`heatmap.py:198-199`); construct the
heatmap the way existing heatmap tests do.

Red commit (all four written together; a-c fail, d passes as the control):

- **T1a** — heatmap configured with `CobConfig(block_min_size=300, ...)`, book
  holding an in-window level of size 40: `get_cob_snapshot().blocks` contains
  it. *Fails today* (floored out).
- **T1b** — book holding 12 in-window levels: all 12 come back. *Fails today*
  (truncated to 5).
- **T1c** — `get_cob_snapshot().block_min_size == 1`. *Fails today* (returns
  300).
- **T1d (control, green today and after)** — same heatmap, same book:
  `get_cob_context()["blocks"]` still excludes the size-40 level and carries
  at most 5. This is the decoupling pin: the AI/signal path keeps the locked
  floor.

Then the fix commit turns a-c green with d still green.

## Mutations (pin-the-defect, after green)

Apply each to the fix, run the new tests, confirm the named kill, revert:

- **M1** `display_cob_config` keeps `config.block_min_size` → T1a fails.
- **M2** `_DISPLAY_MAX_BLOCKS = 5` → T1b fails.
- **M3** `get_cob_snapshot` reverts to bare `self._cob_config` → T1a and T1c
  fail.
- **M4** `get_cob_context` also builds through `display_cob_config` → T1d
  fails.

Report all four kills.

## Verification

```bash
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Must stay green untouched: `tests/test_liquidity_cob.py` (build semantics
unchanged), `tests/signals/test_signal_construction.py`,
`tests/websocket/test_new_events.py` (serializer pins `block_min_size` as
snapshot-sourced — unchanged), `tests/test_config_golden_snapshot.py`.
No frontend build: nothing under `frontend/` changes, and a bare
`npm run build` is forbidden on this tree regardless.

## Records

- Allocate the next `Dnnn` in `docs/work-inventory.md` immediately before the
  edit (grep for the highest `**Dnnn**`). Row: display floor decoupled from
  the locked signal floor at the `get_cob_snapshot` seam; operator-directed
  2026-08-31; cites this plan and D455 (the ES 2000 -> 300 floor move) as the
  prior art it supersedes for the display surface only.
- Update this file's STATUS block after each commit, with shas.

## Deploy

`src/` change → needs the image rebuild; **folds into the pending deploy**
that also ships the undeployed frontend column fixes (`0d1e628d` D459,
`11db83d0` D461, `eef53702` D463 — `frontend/dist` and the image both date
2026-08-27T22:24Z). No `config/`, `skills/`, or `.env.prod` edit anywhere in
this plan, so none of the live-mount or staged-deploy hazards apply.

Post-deploy check (one command): capture one COB_SNAPSHOT frame per product
and confirm `block_min_size == 1` and `len(blocks) > 5` on an active book.

## Mention, not fix (pre-existing, outside scope)

- `main.py:359`: the Telegram liquidity post builds with a bare
  `build_cob_snapshot(order_book)` — default `CobConfig()` (floor 20, GC-shaped
  windows) for **every** product, ignoring the product `cob:` section. It
  predates this task and keeps the locked-floor semantics, so it is
  deliberately untouched; flagged for the operator.
- `restingBand.ts:28-35` records the per-bar anchor overlap between blocks a
  few ticks apart. A full book makes the column denser; the overlay Min block
  size gear is the intended declutter control. No code change.
- `docs/es-calibration-plan.md:173`, `:275` and `docs/prompt-pack.md:91` still
  document ES `block_min_size` as 2000, stale against D455's 300. `docs/` is
  forward-only; mention only.

## Note to the implementer

This plan is decision-complete: no design choices remain. If any cited anchor
has drifted, re-find it by identifier (`display_cob_config` does not exist yet;
`get_cob_snapshot`, `build_cob_snapshot`, `_COB_MAX_BINS` do) — never by line
number — and proceed. If a cited fact is actually false (not merely moved),
STOP and report rather than redesigning around it.
