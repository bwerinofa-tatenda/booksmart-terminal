# `live-loading-aggressive`. The `LOADING_AGGRESSIVE` episode signal

**Status:** live. **Track:** review. **Prior:** none; the index gives a live row no prior.
**Products:** ES, GC, and NQ. **Data, from:** episodes, since 08-25 (index section 1).
**Timeframes:** a 5-second burst clock inside a window of up to an hour.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

In a quiet market, a large print starts a burst of same-side aggression. If the next burst to start
is on the same side, somebody is building a position, and the episode is promoted for that side.
The platform doesn't trade that alone: the promotion adds weight to the product's long or short
case, and a signal is emitted when the case is strong enough and this episode is its freshest
support. The signal carries the name LOADING_AGGRESSIVE, a side, and a level, and no entry, stop,
or target (*mechanism*, `loading.py`, `episode_emission.py`).

## Why it should work

- The detector's premise is a campaign: an informed trader loads in pieces, so two bursts on one
  side in an hour mark a position being built (*mechanism*, `loading.py` docstring; the hour is "a
  stated prior").
- Against it on ES: the "campaign" is one flurry split in two by the 5-second burst timeout. The
  median promoted episode lasts 36.5 seconds on ES (p25 13 s), 444 s on GC, and 190 s on NQ
  (*measured*, ledger 8.60).
- A flurry under 60 seconds on ES leads range with no side (*measured*, ledger 8.61). The catalog
  groups loading as aggression (catalog 2.2).

## Definition

Every item is *mechanism*, read from the code at the commit above.

- **Setup:** the confirmed flow regime is quiet (`NEUTRAL` or `CHOPPY`), checked when the episode
  opens and not after.
- **Open:** a print of at least 20 contracts that starts a burst in the meta-order clusterer (a
  5-second burst timeout, a 2-tick price tolerance) opens the episode at the print's price. The side
  is the aggressor's: a buy is LONG.
- **Verdict:** the next burst to start decides it. The same side is PROMOTED; the opposite side is
  INVALIDATED; no second start within 3,600 seconds is EXPIRED; a contract roll is INVALIDATED.
- **Level:** the print's price.

**How an episode becomes a signal.** A PROMOTED episode adds 0.08 to its side's case, an
INVALIDATED one takes off 0.04, and an EXPIRED one files nothing. The case decays with a half-life
of 3,600 seconds on all three templates. A signal is emitted when emission is enabled (it is on all
three), the case is at or above the product's threshold (GC 0.36, ES 0.40, NQ 0.32), and its newest
positive contribution is under 900 seconds old, has no newer negative one, and hasn't been spent.
At most three signals go out per product per killzone. One episode's 0.08 is far under any
threshold, so the conviction comes from every episode on that side; the signal is named after the
one that confirmed it.

- **Side:** the case's side. **Entry, stop, target, time limit:** none. The signal carries a LOW
  confidence and stays out of the target and stop lifecycle.

**The passive mode.** The same detector's LOADING_PASSIVE promotes a second held absorption on the
same side within 4 ticks inside the hour, with weight 0.05. It is not in the index's live table.

### Parameters a screen must still fix

- The campaign window: 3,600 seconds is "a stated prior" in the code.
- One burst or two: whether the second start must come after a gap longer than the burst timeout.
  The detector's docstring names this as the open question (DE-8).
- The 20-contract floor per product, and the weight of 0.08, both unfitted priors.

## How it would be measured

- **Track, review:** the weekly signal review judges live signals (D506; index section 1).
- **Control:** none named for the live family. Ledger 8.60 scored each type against a local control
  on the T3 target; B2 names the faded break without the second family as its control.
- **Data:** episodes since 08-25; the family's signals since 09-01 are ES 36, GC 6, NQ 9 (index
  section 3).
- **Test count:** no source places the live family in a screen's family (catalog X3). As B2's
  confirmation it runs once, in the Tower replay (index section 2, revision 5).

## Evidence so far

- As an episode, promoted rows: 60-minute T3 hit rate 52.1%, 0.1 points under its control, on 949
  rows; +2.6 points at 15 minutes (*measured*, ledger 8.60). Range at 60 minutes is flat on 977
  rows, and episodes lasting 900 seconds or more are flat too (93 rows) (*measured*, ledger 8.61).
- The ES flurry under 60 seconds: range +0.14 T3 at 15 minutes (z +5.0, n 561), with no side
  (+0.05 against +0.09) (*measured*, ledger 8.61).
- Volume by product since 09-01: ES 945, NQ 212, GC 125 rows. ES made 126 of the ledger's
  emissions, and 106 of them were confirmed by this type (*measured*, ledger 8.60).
- As a confirmation, in replays before the per-session cap: with BREAK_ACCEPT filed for its own
  side, emits confirmed by this type ran d_mfe -0.24 and d_mae +0.11 T3 at 60 minutes (n 332,
  08-25 to 09-12, ledger 8.62). With the break faded, the 127 emits confirmed by this type that
  only the break-filing arm produces scored +0.20 T3 with-side (z +1.5, ledger 8.68). Ledger 8.68
  calls the faded break a "conviction multiplier" that lifts this type's confirmation over the
  line. One window, no holdout (*measured*).
- Whether any of this holds forward is untested (*not measured and it matters*, catalog B2).

## Related entries

- **B2:** the faded break with a second family; this type is its aggression half.
- **D2:** large trades `NEUTRAL` context with this type; the catalog's verdict is supported.
- **B3:** loaded, swept, reclaimed.
- **Tower "Loading or aggressive orders":** dropped as a standalone trigger because it has no side;
  kept as the confirmation inside the faded break.

## What would move it

- The forward confirmation of B2 on sessions after 09-22: the faded-break emits confirmed by this
  type scoring with their side, above the faded break without it.
- A replay with a longer minimum gap between the two bursts, showing a with-side cell on ES.

## Sources

- `src/booksmart/episodes/detectors/loading.py:32-45`, `:58`, `:66`, `:73`, `:79`, `:142-155`,
  `:168-269`, `:272-362`.
- `src/booksmart/episodes/runner.py:551-581`, `:611-621`, `:726-784`.
- `src/booksmart/episodes/ledger.py:7-18`, `:60-85`, `:428-510`, `:543-558`;
  `src/booksmart/episodes/episode_emission.py:50-126`, `:176-185`.
- `config/templates/gc-default.yaml:152-155`, `es-draft.yaml:184-187`, `nq-draft.yaml:192-195`.
- `docs/strategy-library.md:48`, `:123-125`, `:158`, `:378`.
- `tasks/tower-autodesk-2026-09-23.md:222-223`, `:301`, `:354`.
- `tasks/combination-ideas-2026-09-24.md:101-107`, `:416-425` (B2), `:427-435` (B3), `:518-525`
  (D2), `:772`, `:782`.
- `docs/market-dynamics-ledger.md`: 8.60 at `:7667`, 8.61 at `:7726`, 8.62 at `:7774`, 8.68 at
  `:8049`.
