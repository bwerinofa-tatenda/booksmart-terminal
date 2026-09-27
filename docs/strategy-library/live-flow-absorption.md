# `live-flow-absorption`. The `FLOW_ABSORPTION` episode signal

**Status:** live. **Track:** review. **Prior:** none; the index gives a live row no prior.
**Products:** ES, GC, and NQ. **Data, from:** episodes, since 08-25 (index section 1).
**Timeframes:** a 5 or 10-minute delta window, then five minutes of one-minute closes.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

One side hits hard, the window's delta is heavy, and price barely moves: somebody passive is taking
the other side. The episode then watches the next five minutes. If price moves against the
aggressor, the absorption held and the episode is promoted. The weight goes into the bias ledger,
and a signal named FLOW_ABSORPTION goes out when the case is strong enough and this episode is its
freshest support. The signal carries a side and a level, and no entry, stop, or target
(*mechanism*, `flow_absorption.py`, `episode_emission.py`).

## Why it should work

- Effort without result: heavy delta that doesn't move price means passive size took it
  (*mechanism*, Tower: "effort without result, which is absorption"; the producer's docstring).
  Catalog 2.2 groups FLOW_ABSORPTION as defence.
- Against it: unconditioned absorption is null. HELD and REJECTED sit inside 24 cells whose largest
  z is 2.31 against a Bonferroni bar of 2.87, and `absorbing_side` is right 0.512 of the time on 207
  rows (*measured*, Tower, the absorption row).
- The episode precedes a quieter hour, not a move (*measured*, ledger 8.61; below).

## Definition

Every item is *mechanism*, read from the code at the commit above.

- **Producer, two routes.** `FLOW_DELTA`: the window's delta is beyond its threshold while the
  window's directional return stays under a floor; it flags once, latches, and waits one window
  before it can fire again. `LARGE_TRADE_FT`: a large-trade alert's 5-minute follow-through resolves
  against the 5-minute return under a floor.
- **Template values:**

| Template | 5m delta / return floor | 10m delta / return floor | Follow-through floor |
|---|---|---|---|
| GC | 200 / 5.0 | 400 / 10.0 | 5.0 |
| ES | 1,750 / 4.0 | 3,500 / 8.0 | 4.0 |
| NQ | 600 / 30.0 | 1,250 / 60.0 | 30.0 |

  GC also sets a minimum window fill of 0.5, a follow-through grace of 60 seconds, and a 5-minute
  cooldown of 300 seconds.
- **Open:** at the last print's price. The side is the aggressor's: absorbed buying is LONG.
- **Early phase:** at 60 seconds, EARLY_WITH or EARLY_AGAINST; a flat move counts as against.
- **Verdict** at 300 seconds, on one-minute closes: a move of at least the floor against the
  aggressor is PROMOTED; at least the floor with the aggressor is INVALIDATED; anything smaller is
  EXPIRED ("239 of the 302 stored events land there", the detector's docstring). A contract roll is
  INVALIDATED.

**How an episode becomes a signal.** The weight is 0.08: PROMOTED files +0.08 on the episode's
side, INVALIDATED takes 0.04 off it, EXPIRED files nothing. The case decays with a half-life of
3,600 seconds. A signal needs emission enabled (on in all three templates), the case reaching the
threshold (GC 0.36, ES 0.40, NQ 0.32), and a positive contribution under 900 seconds old with no
newer negative one, not yet spent. At most three go out per product per killzone. Its confidence is
LOW, and it stays out of the target and stop lifecycle.

**The filing runs the wrong way.** The episode's side is the aggressor's, and PROMOTED means price
moved against the aggressor. So a confirmed absorption adds 0.08 to the case of the side that was
absorbed, and INVALIDATED, where the aggressor was paid after all, takes 0.04 off that same case
(*mechanism*, Tower 2.2). Since 09-01 that is 46 promoted and 25 invalidated rows (*measured*,
Tower, 2026-09-23). The tests pin the arithmetic on a generic LONG and not the direction. The fix,
filing every verdict of this type on the opposite case, is phase P3 of
`tasks/ledger-filing-2026-09-26.md`, which runs only if its replay scores the pair at or above
option (a) alone; it is not applied at `bba31395`. So a FLOW_ABSORPTION signal's side, as shipped,
is the absorbed aggressor's side.

### Parameters a screen must still fix

- Which side the type files for: P3's replay decides whether the fix ships.
- The delta thresholds and return floors per product: the sources give the template values and no
  fit.
- Whether absorption needs a level and a regime, which is what FLOW-1 adds.

## How it would be measured

- **Track, review:** the weekly signal review judges live signals (D506; index section 1).
- **Control:** none named for the live family. Ledger 8.60 and 8.61 scored the episode against a
  local control on the T3 target and range.
- **Data:** episodes since 08-25; the family's signals since 09-01 are ES 1, GC 0, NQ 1 (index
  section 3).
- **Test count:** no source places the live family in a screen's family (catalog X3). FLOW-1 carries
  the conditioned arm.

## Evidence so far

- Promoted rows: 60-minute T3 hit rate 54.5%, 1.7 points under its control, and 0.7 under at 15
  minutes (n 22) (*measured*, ledger 8.60).
- Range -0.61 T3 at 60 minutes (z -2.3, n 23, 26% beat their control), MFE -0.54: the hour after a
  confirmed absorption is quieter than its neighbourhood (*measured*, ledger 8.61).
- 320 of 396 episodes expire (*measured*, Tower).
- Every EP emit and D581's replay were measured with the filing defect in place; its effect on
  emits isn't measured (*not measured and it matters*, Tower).

## Related entries

- **A2:** absorption then initiation; the index maps the Tower absorption trigger to it.
- **FLOW-1** (rank 5): absorption scored with and without the other side's initiation after it, at
  a level and in a regime; untested conditioned (ledger 8.19, via Tower).
- **LOADING_PASSIVE:** the same detector family's second held absorption at one level.
- **Tower "Absorption":** with and without the other side's initiation (A2, FLOW-1).

## What would move it

- P3's replay: the pair of fixes scoring at or above option (a) alone decides the filing side.
- A conditioned FLOW-1 arm that beats unconditioned absorption on sessions it wasn't chosen on.

## Sources

- `src/booksmart/episodes/detectors/flow_absorption.py:16-33`, `:48`, `:63-64`, `:102`,
  `:200-215`.
- `src/booksmart/indicators/absorption/flow_absorption.py:1-15`.
- `config/templates/gc-default.yaml:15-23`, `:152-155`; `es-draft.yaml:17-24`, `:184-187`;
  `nq-draft.yaml:17-24`, `:192-195`.
- `src/booksmart/episodes/ledger.py:7-18`, `:60-85`, `:346-354`, `:428-510`, `:543-558`;
  `src/booksmart/episodes/episode_emission.py:50-126`.
- `tasks/ledger-filing-2026-09-26.md:4-10`, `:33-37`.
- `docs/strategy-library.md:48`, `:160`, `:382`.
- `tasks/tower-autodesk-2026-09-23.md:192-199`, `:275-292`, `:304-305`.
- `tasks/combination-ideas-2026-09-24.md:101-107`.
- `docs/trader-corpus-specialist-flags-2026-09.md:979-996`.
- `docs/market-dynamics-ledger.md`: 8.60 at `:7667`, 8.61 at `:7726`.
