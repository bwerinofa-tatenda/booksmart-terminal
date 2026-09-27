# `DIR-3`. Stand aside and caution

**Status:** blocked: as CAL-1 (release times are late, D575). **Track:** flag. **Prior:** none
given; rank 10, with CAL-1, in Flags section 10.
**Products:** the author trades ES; GC and NQ need their own sessions measured (Flags bound 1).
**Data, from:** a release calendar with correct times, plus the D597 baseline's rows.
**Timeframes:** the windows around a release; none named for "lacking clarity".
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Standing aside is a position. Around FOMC, and whenever the read is unclear, the author steps back
or sizes down. DIR-3 isn't a trade: it is a rule for when not to take one, which would enter the
system as a context arm on other strategies, never as a signal of its own.

## Why it should work

- The practice is the author's (*convention*, Flags DIR-3). The volume profile doctrine carries it
  as H5: an uneventful day needs no trade, stepping back in emotional conditions is a position, and
  thin liquidity is a reason to stand aside (*convention*, doctrine H5, 484 posts, 2022-11-15).
- H5 is one of three rules the doctrine says bind the output: "no read is a valid read", so a
  system that must always print a direction can't follow it (*convention*, doctrine section 7).
- The release windows are where the research names effects of their own: G11, a post-announcement
  FOMC reversal in ES and NQ (R-C E20, grade A-minus), which the catalog holds as a calendar
  exclusion for now; and N11, the pre-FOMC drift, which the catalog lists as a no-trade cell (R-C R6).
  Neither measures the author's stand-aside itself (*not measured and it matters*).

## Definition

- **Stand aside around releases:** "The market showed its typical volatility during the FOMC
  meeting, where I prefer to take a step back" (*observed*, 2026-07-29). The CAL-1 card quotes the
  author closing "all positions 30 minutes in advance" of FOMC (*observed*, capture 2023-05-03).
- **Stand aside without clarity:** "you either size down or step aside and let the market
  stabilize" (*observed*, 2025-03-04). "Always remember, not trading is also a position."
  (*observed*, 2023-01-24).
- **In the code:** WAIT exists and the directive's rules produce it (*mechanism*, Flags DIR-3). The
  directive's CAUTION line fires when the next event is 60 minutes or less away
  (`mech_directive.py:1115-1128`), from a calendar that keeps USD, EUR, GBP, and JPY events of
  impact 3 and above (*mechanism*, Flags P22 and P23).
- **The block:** `news_items.event_time` runs late by the New York offset, so the CAUTION line
  appears four hours after a release and never before it (*observed*: D575 recorded it, and the
  register didn't re-measure it, Flags P29). `calendar_next` is read only by the directive text
  and the narrative, so no emission moved (D575).

### Parameters a screen must still fix

- **The windows:** how long before and after each release the author stands aside. The one number
  in the sources is "30 minutes in advance" of FOMC, a single post.
- **Which events:** FOMC is named; whether CPI, NFP and the other impact-3 events count the same is
  open.
- **"Lacking clarity":** the sources give no test for it. The directive's WAIT is the nearest
  machine form (below).
- **Stand aside or size down:** the author uses both, and the sources don't say which applies when.
- **Timing buckets:** named in the plan before any number exists (Flags section 2).

## How it would be measured

- **Track, flag:** the three checks of the 2026-09-24 ruling; an outcome sets the windows, never a
  verdict on the concept (library section 1).
- **The register's screen, read as a census:** after D575 is fixed, compare the D597 baseline's
  expectancy inside and outside the windows the author stands aside in (Flags DIR-3). The baseline,
  all rows on the MOMENTUM side, earned +0.148 R in discovery and -0.038 R in the holdout (*measured*,
  D597, ledger 8.70, recorded by the edge-screen session).
- **The Tower desk** puts "when to stand aside (DIR-3, the calendar)" in its context layer, as a
  screen arm, not a rule, because whether it helps is untested (Tower plan).
- **Test count:** none added to an edge family. A timing result narrows hours; a standout slot needs
  its own holdout (Flags section 2).

## Evidence so far

- **The corpus** (*measured*, Flags census): D-ASIDE in 3 captures and 31 posts, 33 in the union,
  with a hand-read precision of 8 of 9 (*observed*). D-CAUTION in 36 captures (35 posts) and 248
  posts, plus 1,090 posts carrying a standing caution sentence; 269 in the union.
- The doctrine counts H5 in 484 posts. It counts a wider rule on its own register, so the numbers
  differ by instrument.
- **On our tape:** the BOOK-1 census found GC's 08:30 to 09:00 ET slot, "the US data-release half
  hour", at -1.79 T3 over 21 events, a candidate that needs its own holdout and sets nothing
  (*measured*, census verdict). It's the nearest measurement to a release window, and it isn't
  DIR-3's screen.
- **The existing WAIT:** the WAIT of the directive's overextension rule, R8, fired on 15 of 1,045
  stored directive cycles since 2026-09-01 (*measured*, gap analysis section 10). The sources count
  no other WAIT, so how often the directive stands aside in all is *not measured* here.

## Related entries

- **CAL-1** (B6, G9): release-anchored levels, blocked on the same D575 fix.
- **G11 and N11:** the research's FOMC effects, an exclusion and a no-trade cell.
- **G10:** FOMC in gold, low power.
- **DIR-1:** its chase limit sits beside DIR-3's stand-aside in the Tower pre-trade list.
- **OPS-3:** the process material the same sentences belong to.
- **CAL-3, CAL-5 and CAL-6:** the other calendar flags, holidays, earnings, and headlines.

## What would move it

- D575 fixed, so the CAUTION line leads a release instead of trailing it. D575's own trigger is
  "before any work putting the calendar on the signal path".
- Then the baseline's expectancy inside and outside the windows, which sets the windows.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:51-54` (bound 1), `:87-93`, `:104-113` (D597),
  `:143-145` (D575), `:584-606` (CAL-1), `:776-791` (DIR-3), `:990` (rank), `:1051-1052` (P22,
  P23), `:1058` (P29), `:1174-1175` (census rows).
- `docs/work-inventory.md:626` (D575).
- `docs/vp-doctrine-2026-09.md:329` (H5), `:338-340`.
- `docs/vp-gap-analysis-2026-09.md:39`, `:314-317`.
- `tasks/combination-ideas-2026-09-24.md:833-834` (G10, G11), `:847` (N11).
- `tasks/tower-autodesk-2026-09-23.md:264`, `:553-556`.
- `tasks/book1-screen-2026-09-24.md:476-480`.
- `docs/strategy-library.md:42-55`, `:349-350`.
