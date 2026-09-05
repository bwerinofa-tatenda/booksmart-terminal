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

**STATUS:** IN PROGRESS, nothing measured yet.
**LAST UPDATED:** 2026-09-05, at dispatch, before the first commit.
**TOOLS:** PowerShell runs and returns output. Bash runs and returns output;
both were probed with a side effect, not with a bare `echo`. Postgres answers
`pg_isready` with `accepting connections`, so the recovery after the Docker
restart is finished.
**DONE:** nothing committed yet. HEAD at dispatch was `eae53b02`, which is
already past the `052bceab` the dispatcher named, because a second session is
committing on this tree.
**NEXT:** commit this file, then the prefactor that publishes `_target_touched`
from `signal_outcomes.py`, then the failing test, then the module.

## 1. Commits

Written as they land.

## 2. Gates

Run at the close.

## 3. Mutation pass

Run at the close.

## 4. Conventions decided

Written as they are taken.

## 5. What I did not do

Written at the close.
