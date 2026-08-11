# Pre-registration: do absorption and sweeps beat the random baseline?

**Written before the query was run.** Recorded so the result cannot be reinterpreted after the fact.

> ## Outcome: NULL. Result in `marker-and-exit-studies-2026-08-04.md`
>
> All three of the null conditions declared at the bottom of this document occurred.
>
> **And this pre-registration was itself wrong in one important way, which is recorded rather than
> quietly fixed.** The power table below computes its error bands from the **raw event count.** It
> carries a warning that clustering would widen them, and that warning was correct in direction and
> **too small by a factor of two.** Gold's 347 absorption events came from **23 trading days**, with
> 311 of 346 consecutive pairs falling inside a single three-hour window. The honest band is ±10.7,
> not the ±4.6 stated below.
>
> **The lesson for the next pre-registration: do not warn about clustering in prose. Compute the
> power from the number of independent episodes: days, sessions, whatever the natural unit is -
> before the study runs, not from the row count.**

## Hypothesis

Absorption and sweep events, traded as **fades of the aggressor**, beat the random-entry baseline.

Direction is fixed in advance, not chosen from the data. Absorption with `side = BUY` means buyers
were aggressing and a seller absorbed them, so the expectation is price **down**: go short. A sweep
with `side = BUY` is expected to reverse: go short. In both cases the trade is the opposite of the
aggressor. This is what chapter 6.2 and 6.3 and chapter 8 scenarios 2 and 3 already claim, so it is a test
of the manual as written, not a search for a direction that works.

## Baseline to beat

Random entry, resolved by first touch, stop and target at the measured noise floor, three-hour limit:
**ES 42.0%, GC 43.1%, NQ 39.9%.**

## Method

Entry is the close of the first minute bar **after** the event, so the entry is not available before
the event is known. Stop and target are both the measured noise floor for that product and session.
Resolved by which barrier price touched first over 180 minutes. Only anchors with essentially
complete forward windows are used.

The opposite-direction result is the exact mirror (this trade's target is that trade's stop), so it
is not a second test and is not counted as one.

## Cells and chance expectation

**Six cells:** two markers by three products. At a 5% threshold, **0.3 false positives are expected
by chance.**

Therefore **a single cell crossing the threshold is not evidence.** To count as a finding I require
either gold, the only well-powered cell, to show a clear effect, or consistency across products in
the same direction.

## Power, computed before the result

| cell | n | 2SE | detectable |
|---|---|---|---|
| absorption ES | 91 | ±10.4pp | only a very large effect |
| absorption GC | 470 | ±4.6pp | moderate effect |
| absorption NQ | 91 | ±10.4pp | only a very large effect |
| sweep ES | 178 | ±7.4pp | large effect |
| sweep GC | 483 | ±4.5pp | moderate effect |
| sweep NQ | 121 | ±9.0pp | very large effect |

These are before any correction for clustering. Events cluster in time, so the effective sample is
**smaller than n** and the true bands are wider than shown.

**Consequence, stated in advance: on ES and NQ this study can only detect a shift of roughly ten
percentage points or more.** If a marker is worth five points, this data will not show it. **A null
result on those two products means unmeasured, not absent.** Only gold can support a moderate
finding, and even there the honest floor is about five points.

## What would make me report a null

Any of: no cell beating baseline by more than its own 2SE; only one cell crossing while the others do
not; or gold flat while a small-sample product looks strong.
