# `live-level-resolution`. The `LEVEL_RESOLUTION` episode signal

**Status:** live. **Track:** review. **Prior:** none; the index gives a live row no prior.
**Products:** ES, GC, and NQ. **Data, from:** episodes, since 08-25 (index section 1).
**Timeframes:** up to 15 minutes after a large print attacks a level.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

In a trend, a large print attacks the next level in the trend's way: a buy at resistance in an
uptrend, a sell at support in a downtrend. The episode asks whether the level breaks or holds. A
sweep through it resolves as a break; two defences of it resolve as a hold. Both answers promote
the episode for the trend's side. Its weight goes into the bias ledger, and a signal named
LEVEL_RESOLUTION goes out when the case is strong enough and this episode is its freshest support.
The detector quotes its plan: this "is not one setup, it is a question, and the answer is the
level's outcome". The signal carries a side and a level, and no entry, stop, or target
(*mechanism*, `level_resolution.py`, `episode_emission.py`).

## Why it should work

- A break with a real sweep is continuation. A level that holds repeatedly while the aggression is
  absorbed means "the trend side is being inventoried against", which is reversal risk
  (*mechanism*, the detector's docstring, quoting its plan's section 8(e)). PROMOTED here means only
  that the question got an answer.
- Against it as a trigger: Tower reads reactions as "a location input for BOOK-1 and FLOW-1, not a
  trigger on its own", and the level-reaction census is 96.1% S5_WATCH over 81 days (*measured*,
  Tower). The catalog groups level resolution as structure (catalog 2.2).

## Definition

Every item is *mechanism*, read from the code at the commit above.

- **Gate:** svi's flow regime is `TRENDING_LONG` with a buy print at resistance, or `TRENDING_SHORT`
  with a sell print at support. The print must be at least 20 contracts and sit within half a
  level's zone width of a grid level. One contest per level band.
- **Side:** the trend's.
- **Break:** a sweep reported BROKEN at the level is PROMOTED, phase RESOLVED_BREAK.
- **Hold:** a held absorption or a confirming marker (`DEFENDED_LEVEL` or `ABSORPTION`) at the level
  is DEFENDED_ONCE the first time; the second is PROMOTED, phase RESOLVED_HOLD.
- **Other verdicts:** no answer within 900 seconds is EXPIRED; a contract roll or a drain is
  INVALIDATED.

The gate is narrow by design. On GCZ6 over 30 days, svi's regime is trending on about 1% of rows,
and exactly one of the thirteen large in-band prints inside those windows passes (*measured*
2026-08-25, the detector's docstring). A level's role flickers: 4620.0 flipped between support and
resistance four times in 90 seconds on 2026-08-21, so which side of a flicker a print lands on can
decide whether a candidate opens (*observed*, the same docstring).

**How an episode becomes a signal.** The weight is 0.08: PROMOTED files +0.08 on the episode's
side, INVALIDATED takes 0.04 off it, EXPIRED files nothing. The case decays with a half-life of
3,600 seconds. A signal needs emission enabled (on in all three templates), the case reaching the
threshold (GC 0.36, ES 0.40, NQ 0.32), and a positive contribution under 900 seconds old with no
newer negative one, not yet spent. At most three go out per product per killzone. Its confidence is
LOW, and it stays out of the target and stop lifecycle.

**A hold is filed for the trend it held against.** RESOLVED_HOLD, which the docstring calls reversal
risk, also resolves PROMOTED on the trend's side, so a hold adds 0.08 to the trend's case.
RESOLVED_BREAK is filed correctly (*mechanism*, Tower 2.2). Since 09-01 there were 8 holds
(*measured*, Tower, 2026-09-23). The fix, filing a hold on the opposite case, is phase P3 of
`tasks/ledger-filing-2026-09-26.md`, conditional on its replay, and is not applied at `bba31395`.
Until then, a LEVEL_RESOLUTION signal confirmed by a hold goes out on the trend's side.

### Parameters a screen must still fix

- Which side a hold files for: P3's replay decides.
- The deadline and the two defences: 900 seconds and `HOLD_SIGNALS_REQUIRED = 2` are the code's
  values, with no fit in the sources read.
- Whether the gate should need svi trending at all, given how rarely it is.

## How it would be measured

- **Track, review:** the weekly signal review judges live signals (D506; index section 1).
- **Control:** none named for the live family. Ledger 8.60 scored the episode against a local control
  on the T3 target.
- **Data:** episodes since 08-25; the family's signals since 09-01 are ES 0, GC 0, NQ 2 (index
  section 3).
- **Test count:** no source places the live family in a screen's family (catalog X3).

## Evidence so far

- Promoted rows: 60-minute T3 hit rate 42.9%, 17.5 points under its control, and 13.8 under at 15
  minutes (n 7) (*measured*, ledger 8.60). Seven rows can't separate a cause from chance (*not
  measured and it matters*).
- Level-reaction terminals are rare: 15 S1 and S3 terminals in four weeks, and 125 of 235 S2 breaks
  never passed the volume test (*measured*, Tower).
- Every EP emit and D581's replay were measured with the hold filed for the trend (*mechanism*,
  Tower).

## Related entries

- **Tower "Reactions":** the index maps this trigger to this live family; Tower reads it as a
  location input for BOOK-1 and FLOW-1, not a trigger.
- **B1 and BOOK-1:** the failed break, where a level's outcome is the trade.
- **FLOW-1:** absorption at a level, where a hold's defence would sit.

## What would move it

- P3's replay: the filing fix scoring at or above option (a) alone.
- Enough episodes for a score to separate from its control; at the present rate, the sources give
  no date.

## Sources

- `src/booksmart/episodes/detectors/level_resolution.py:1-44`, `:57-62`, `:88-90`, `:127-137`,
  `:160-177`, `:207-286`.
- `src/booksmart/episodes/runner.py:551-581`, `:611-621`.
- `src/booksmart/episodes/ledger.py:7-18`, `:60-85`, `:346-354`, `:428-510`, `:543-558`;
  `src/booksmart/episodes/episode_emission.py:50-126`.
- `config/templates/gc-default.yaml:152-155`, `es-draft.yaml:184-187`, `nq-draft.yaml:192-195`.
- `tasks/ledger-filing-2026-09-26.md:4-10`, `:33-37`.
- `docs/strategy-library.md:48`, `:161`, `:384`.
- `tasks/tower-autodesk-2026-09-23.md:192-199`, `:275-292`, `:307`.
- `tasks/combination-ideas-2026-09-24.md:101-107`.
- `docs/market-dynamics-ledger.md`: 8.60 at `:7667`.
