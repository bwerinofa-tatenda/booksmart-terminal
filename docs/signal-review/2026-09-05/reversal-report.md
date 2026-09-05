# Reversal leg report, 2026-09-05

The reversal leg of the weekly signal review, section 2.1 of
`tasks/signal-council-2026-09-05.md`. It answers one question: for the signals
whose stop was touched, what would the opposite trade have done, and what would
a re-entry at the original entry have done.

Deliverable: `docs/signal-review/2026-09-05/reversal.md`, built by
`scripts/score_week_reversal.py` off `src/booksmart/research/signal_reversal.py`.
Every race is run by `score_constructed` through `ladder_score`, the same two
functions the scoring leg and the capture leg use, so the three pages resolve a
minute identically rather than merely similarly.

## STATUS

**STATUS:** IN PROGRESS. The measuring module is written and green. Nothing is
measured against the tape yet.
**LAST UPDATED:** 2026-09-05, after `656a23ea`.
**TOOLS:** PowerShell runs and returns output. Bash runs and returns output;
both were probed with a side effect, not with a bare `echo`. Postgres answers
`pg_isready` with `accepting connections`, so the recovery after the Docker
restart is finished.
**DONE:** five commits, listed in section 1. `473 passed` on
`tests/research tests/scripts`, ruff clean on both files touched. HEAD at
dispatch was `eae53b02`, already past the `052bceab` the dispatcher named,
because a second session is committing on this tree.
**NEXT:** write `tests/scripts/test_score_week_reversal.py` as the failing
driver test, commit it alone, then write `scripts/score_week_reversal.py`
around `load_rows`, `load_bars`, `measure` and `render`, the shape
`scripts/score_week_capture.py` already uses.
**DECIDED:** the two stop rules the council file asks for name one price on
every well-formed row, so both variants are measured and both are reported;
section 4 carries the arithmetic. The reversal ladder is plain 1R, 2R, and 3R
with no minimum-distance floor. The bar the stop was touched on is excluded
from both hypothetical windows.
**OPEN:** nothing.

## 1. Commits

| Sha | Subject |
| --- | --- |
| `df556069` | docs(review): open the reversal leg report |
| `b7568b32` | refactor(research): publish the return-through-a-level guard |
| `0b2cb921` | test(research): pin the reversal measurement red |
| `cfd6b1fd` | test(research): fix the arm that used a malformed row |
| `656a23ea` | feat(research): score the trades that follow a stop |

`b7568b32` is the prefactor. It renames `_target_touched` to `target_touched`
in `signal_outcomes.py` and updates the two call sites in that same file, so
the new module can import the boundary rather than write a second copy of it.
It touched no test file, and the suite read `447 passed` on both sides of it,
so it produced no change-detector evidence.

`0b2cb921` is the red. It fails at collection with `ImportError: cannot import
name 'signal_reversal' from 'booksmart.research'`, which is readable back out
of git history rather than asserted in prose here.

## 2. Gates

Run at the close.

## 3. Mutation pass

Run at the close.

## 4. Conventions decided

**The two stop rules name one price, and that is arithmetic rather than a
choice.** The council file asks for the opposite trade twice: once with risk
equal to the original risk distance, and once with the stop at the original
entry price. Take an original LONG with entry `E` and stop `S`, so its risk is
`E - S`. The opposite trade is a SHORT entered at `S`, and a short's stop sits
above its fill, so mirroring the risk puts it at `S + (E - S)`, which is `E`.
The mirror holds for an original SHORT. So on every row whose stop sits on the
correct side of its entry, and all 45 rows are such rows, the two variants are
one trade with one ladder. Both are still measured and both are reported,
because the file asks for both and because reporting one would hide the
identity rather than state it.

They are kept as two code paths, and the divergence is pinned: on a malformed
row, a LONG whose stop sits above its entry, mirroring the risk puts the stop
at `4360.6` while the original entry is `4339.8`. Without that arm the two
rules are the same function and a mutant swapping them cannot be killed.

**The reversal ladder is plain 1R, 2R, and 3R.** The shipped `_target_prices`
floors T1 at the product's minimum distance, which is a live-emission concern.
A hypothetical trade has no reason to inherit a floor that would move its rungs
off the multiples the question is asked in.

**The stop bar is excluded from both hypothetical windows.** The opposite trade
is entered at the stop price on the stop bar, and the re-entry is armed after
it. Including that bar would let the minute that ended the original trade also
score the trade that replaces it, which is the same double-count
`forward_window` already excludes at the original entry.

**Prices are rounded to four decimal places.** The subtraction that builds them
carries floating error near 1e-12 points, a thousand times finer than any tick
here, and it prints as noise in a table.

**A re-entry that never fills is NOT ENTERED, counted, and never scored.** It is
not a loss, and folding it into a rate would report a number the tape does not
support.

## 5. What I did not do

Written at the close.
