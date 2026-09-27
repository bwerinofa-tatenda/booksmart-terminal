# Edge process, revision 1: minimum edge, pooled tests, and a ranking of strategies (plan)

```
STATUS: planning. The inputs below are decided; the plan below them is being written.
LAST UPDATED: 2026-09-27, `opus-planner-xhigh` dispatched on this file
DONE: the ruling, `8b6b6e6c`; the answer, the library's edge track, the lesson and this seed,
  `8f05d332`.
NEXT: wait for `opus-planner-xhigh`, dispatched 2026-09-27 (phase count unknown). Report path:
  this file, edited in place. It reads `main` at `8f05d332` plus the commit that logs this
  dispatch (which changes only this block). Scope: plan only, no code, no scratch build, nothing
  under `src/`, `scripts/`, `tests/`, `config/` or `skills/`, and no edit to the walk-forward
  tuner's or the confirmation round's files. Check it left something:
  `Select-String -Path tasks/edge-process-2026-09-27.md -Pattern '^STATUS:'` reads `complete`,
  and `git status --short tasks/` shows no other file changed. When it returns: write out its
  answer, report, and stop; implementation waits for a go in words (2026-09-22).
DECIDED: see "Decided inputs".
OPEN: none yet.
```

## Request

The operator, 2026-09-27, after the first screen found no edge and I showed that it could only have
seen an edge of about 0.18 R (F4 on gold) to 0.87 R (A5 on gold):

> i see, ok makes sense. I can get behind that. we can do that minimum edge size adjustment you
> mentioned before

> and any other effective adjustments to our process

> Remember our goal is to find how well a strategy would work given all the best conditions for it
> to work - and deciding which ones are the most viable or profitable

Register: `tasks/operator-rulings.md`, "2026-09-27, an edge screen states its minimum edge first".

## Decided inputs

Each is my recommendation taken by the operator (D298), except where marked the operator's own.

1. **Minimum edge.** A screen names the smallest net edge per trade worth finding before it runs:
   **+0.1 R net a trade** (my reading of the figure discussed; the operator didn't state a number),
   at **80% power**. A power gate runs before any outcome is scored: count the setup's firings
   (outcome-free), and compute the smallest edge the sample can see; a setup that can't see +0.1 R
   isn't screened on its own.
2. **Pool the three products** into one test per setup, in R, with standard errors clustered by
   session date; each product's numbers are reported, not tested.
3. **A smaller test family.** Only the timing buckets eligible on outcome-free counts, fixed before
   scoring, count in the multiple-comparison bar. **This amends the 2026-09-24 timing ruling's
   "every bucket counts in the comparisons the chance expectation and the edge bar are computed
   from"** (`AGENTS.md`, "Edge measurements carry a timing component"). The rest of that ruling
   stands: buckets named before any number, exchange-clock slots, the slot permutation as one
   question first, a minimum rows per slot, clustering by session date, no re-slicing a frozen
   confirmation.
4. **Forward accrual with looks.** A setup short of its sample keeps collecting sessions, scored at
   pre-registered looks with the error rate spent across them, as the confirmation round does at 16
   and 32 sessions.
5. **Stop slippage is measured and charged.** Net R today is gross minus a two-tick round trip
   (first-screen P8); a stop exits at market. The slippage is measured from the stored tape and
   charged in net R, not invented.
6. **One reusable harness.** New setups plug into `scripts/first_screen.py` (or its successor) as a
   detector plus a one-page pre-registration card, not a new plan of thousands of lines each.
7. **The output is a ranking** (the operator's own words, the third quote). Every screened strategy
   gets its estimated edge under the conditions that suit it best, with an interval, and the
   strategies are ranked by how viable and profitable they are. My reading: the best conditions are
   searched on one stretch of sessions and scored on sessions the search never saw (round two had 15
   discovery passes and 0 in its holdout, `tasks/state-expectancy-results.md`); profitability ranks
   by **net R a session** (edge per trade times trades a session); **viable** means the unseen-data
   edge clears +0.1 R. The significance bar decides what is confirmed; it doesn't replace the ranking.

## What exists to build on

- `scripts/first_screen.py` and its plan `tasks/first-screen-2026-09-25.md` (P8 to P15 are the
  scoring, control, cell, permutation and holdout rules), results `tasks/first-screen-results.md`,
  ledger 8.72.
- The walk-forward tuner, **another session's work**: `tasks/walk-forward-tuner-2026-09-26.md`,
  branch `tuner`, row 15 of `tasks/priority-order-2026-09-25.md`. It searches the four arms'
  parameters walk-forward on gold's discovery sessions. It is the nearest existing "best conditions"
  machinery; read it, build on it, and don't edit its files.
- The confirmation round, `tasks/edge-confirmation-2026-09-23.md`: frozen, waiting on its first
  Cline leg. Its looks at 16 and 32 sessions are the model for decision 4. Don't edit it.
- The strategy library, `docs/strategy-library.md` and `docs/strategy-library/<id>.md`: every
  strategy's definition, data tier and start date, and the parameters a screen must still fix.
