# `live-stop-run-reclaim`. The `STOP_RUN_RECLAIM` episode signal

**Status:** live. **Track:** review. **Prior:** none; the index gives a live row no prior.
**Products:** ES, GC, and NQ. **Data, from:** episodes, since 08-25 (index section 1).
**Timeframes:** one-minute bars, about eight minutes at most.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

A tracked level gives way, and the break runs far enough to take the stops behind it. Then a minute
bar closes back on the original side, and a bid or an offer stands at the level. The stop run
failed, and the trade is the reclaim: long when a support was reclaimed, short when a resistance
was. The promoted episode adds its weight to that side's case, and a signal named STOP_RUN_RECLAIM
goes out when the case is strong enough and this episode is its freshest support. The signal
carries a side and a level, and no entry, stop, or target (*mechanism*, `stop_run_reclaim.py`,
`episode_emission.py`).

## Why it should work

- "The pattern is a stop run that failed": the break takes the stops behind the level, price closes
  back on the original side, and a bid or an offer stands there (*mechanism*, the detector's
  docstring).
- The catalog supports B3, the same shape after loading, on theory: Brunnermeier and Pedersen 2005
  (grade A) and the SEC's 2010 account of momentum ignition (catalog verdict).
- The high-volume detectors fire on consequences of activity and can't lead it; "a leading marker
  has to fire on something that precedes activity, which is what a stop run and a passive campaign
  are and a break is not" (*mechanism*, ledger 8.61).

## Definition

Every item is *mechanism*, read from the code at the commit above.

- **Open:** a sweep reported BROKEN through a tracked level that goes at least the penetration
  floor past it opens the episode at the break. The floor is 5% of the product's `near_max_ticks`:
  GC 5.0 ticks, ES 1.6, NQ 12.5, and never under one tick. It is checked once, at the open. Phase
  BROKEN, or BROKEN_VACUUM when an unfilled pull was seen within the prior 120 seconds.
- **Side:** support is LONG and resistance is SHORT, from the level's role; the sweep's own side
  isn't consulted.
- **Reclaim:** a completed one-minute bar closing back through the level, within 3 bars counted
  from the sweep bar and within 600 seconds; both bounds apply. The sweep bar itself can be the
  reclaim.
- **Confirmation:** a confirming marker (`DEFENDED_LEVEL` or `ABSORPTION`) or an absorption on the
  defending side (a buyer for a long) within the level's zone width. Its window opens at the break,
  not the reclaim.
- **Verdict:** a reclaim with a confirmation is PROMOTED; no reclaim within the window is
  INVALIDATED; a reclaim with no confirmation within 300 seconds is EXPIRED.
- **Level identity:** two breaks within 4 ticks are one level.

The docstring names four rules that "came out of the tape rather than out of the pattern's
description". Two of them: every one of seven candidates probed had a trade back through its level
within 20 ms to 15 s, so a tick rule "would invalidate every candidate almost at once" and the
reclaim is a bar close; and one candidate per tracked level per session "would be almost entirely
expiries", so the candidate opens at the break (*measured* and *mechanism*, the detector's
docstring).

**How an episode becomes a signal.** The weight is 0.10: PROMOTED files +0.10 on the episode's
side, INVALIDATED takes 0.05 off it, EXPIRED files nothing. The case decays with a half-life of
3,600 seconds. A signal needs emission enabled (on in all three templates), the case reaching the
threshold (GC 0.36, ES 0.40, NQ 0.32), and a positive contribution under 900 seconds old with no
newer negative one, not yet spent. At most three go out per product per killzone. Its confidence is
LOW, and it stays out of the target and stop lifecycle.

### Parameters a screen must still fix

- The penetration floor: 5% of `near_max_ticks` "ships as a stated guess" that DE-2 fits from the
  episode log.
- The reclaim window (3 bars, 600 seconds) and the confirmation deadline (300 seconds), with no fit
  in the sources read.
- Whether a screen needs the sweep channel at all: Tower's replay finds the reclaim from minute bars
  as part of BOOK-1.

## How it would be measured

- **Track, review:** the weekly signal review judges live signals (D506; index section 1).
- **Control:** none named for the live family. Ledger 8.60 and 8.61 scored the episode against a
  local control on the T3 target, range, and excursion.
- **Data:** episodes since 08-25: ES 7, GC 46, NQ 2 rows (Tower); the family's signals since 09-01
  are ES 1, GC 0, NQ 0 (index section 3).
- **Test count:** no source places the live family in a screen's family (catalog X3). Under BOOK-1
  it would be scored in the Tower replay, where the 16-row cell is its prior.

## Evidence so far

- Promoted rows: 60-minute T3 hit rate 64.3%, 9.6 points over its control, and 21.3 over at 15
  minutes (n 14) (*measured*, ledger 8.60).
- At 15 minutes: range +0.50 T3, MFE +0.39, MAE +0.11 on 16 rows (z +2.2), the only with-side cell
  in the episode log. At 60 minutes its MAE is -0.71 against a range of -0.50, "so the adverse side
  is capped after the reclaim while the neighbourhood keeps moving" (*measured*, ledger 8.61).
- The pattern first failed in its fifth week: by 2026-09-01, 17 rows gave 5 promoted, 5
  invalidated, and 7 expired, 15 of them on GC. Ledger 8.29 says to take the shape and not a rate,
  and that 17 rows are "consistent with anything from a real edge to a coin" (*measured*, ledger
  8.29).
- The sweep channel it opens on has failed its soak criterion on all three products since the 08-25
  fix: over 08-26 through 09-23, `sweep_events` holds ES 7, NQ 3, and GC 64 rows (*measured*,
  Tower).
- The 16 rows need a trades replay to reach a sample that can carry a decision (*not measured and it
  matters*, ledger 8.61).

## Related entries

- **B3:** loaded, swept, reclaimed; the catalog's verdict is supported.
- **B1 and BOOK-1** (rank 1): the failed break at a named reference; the register calls this
  detector "the nearest relative" in the code.
- **Tower "Sweeps":** part of BOOK-1; the 16-row cell is its prior.

## What would move it

- The Tower replay's failed breaks, scored from minute bars against the 16-row cell, on sessions the
  cell didn't see.
- A sweep channel that passes its soak criterion, so the live episode count grows.

## Sources

- `src/booksmart/episodes/detectors/stop_run_reclaim.py:1-41`, `:51-58`, `:84-138`, `:142-287`.
- `src/booksmart/episodes/ledger.py:7-18`, `:60-85`, `:428-510`, `:543-558`;
  `src/booksmart/episodes/episode_emission.py:50-126`.
- `config/templates/gc-default.yaml:152-155`, `es-draft.yaml:184-187`, `nq-draft.yaml:192-195`.
- `docs/strategy-library.md:48`, `:162`, `:383`.
- `tasks/tower-autodesk-2026-09-23.md:179-186`, `:222`, `:306`, `:354`.
- `tasks/combination-ideas-2026-09-24.md:427-435` (B3), `:773`.
- `docs/trader-corpus-specialist-flags-2026-09.md:979-996`.
- `docs/market-dynamics-ledger.md`: 8.29 at `:6065`, 8.60 at `:7667`, 8.61 at `:7726`.
