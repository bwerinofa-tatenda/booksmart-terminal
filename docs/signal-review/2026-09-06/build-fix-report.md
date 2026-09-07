# Build council: the fix leg

Report on the work the two-model blind council asked for against the Q1/Q2 signal build.
Adjudication: `docs/signal-review/2026-09-06/build-council-adjudication.md`, which is binding over
either leg. Legs: `build-review-codex.md` (Codex `gpt-6-astra`, xhigh) and `build-review-fable.md`
(Fable 5.1, xhigh), both reading `7f3908ca`.

Verdict implemented: **FIX-FIRST, then deploy.** Decision row **D525**, `docs/work-inventory.md:553`.
The scorer half is **D526**, written by the second fixer.

## Where each item landed

| Item | Subject | Outcome | Where |
|---|---|---|---|
| A | Already-complete ladders close at the rehydration boundary | Fixed | `cad9b52d` red, `be696087` green |
| B | A healthy value must survive the richer ATR seam | Fixed | `e2222a31` |
| C | Correct what the record says `atr_reason` can distinguish | Corrected | `adf4433d` |
| D | The weekly scorer's clash rows after the terminal `CLOSED` | Fixed | `d3e82ba6` red, `bbca18ed` green, D526 |
| E | D519's Telegram consequence is moot | Corrected | `efe37e36` |
| F | D519's surviving-mutant explanation is wrong | Corrected, guard pinned | `43b96cda`, `efe37e36` |
| G | One stale sentence above the `atr_reason` write | Corrected | `133bf0a3` |
| I | Reclassify five `bd_session` tests as medium | **Rejected**, reason in D525 | n/a |
| J | Drop the `len(ATR_REASONS) == 9` structure pin | Dropped, distinctness kept | `133bf0a3` |

Two items were deferred by the adjudication and remain deferred. They are recorded there, not here.

## Commits, in order

```
cad9b52d test(lifecycle): red, a rehydrated ladder stops out
bbca18ed fix(scorer): exempt a closed winner giving back
be696087 fix(orchestrator): close complete ladders on rehydrate
e2222a31 test(attempts): pin a value through the richer atr seam
133bf0a3 docs(atr): retire two claims the record already refuted
43b96cda test(lifecycle): pin the ladder predicate's non-dict guard
30393e8a docs(inventory): D526, the scorer learns CLOSED
adf4433d tasks(signal): correct what N9 says the break reads as
efe37e36 docs(inventory): D525, the build council's fix leg
```

`d3e82ba6` is the scorer's red and sits ahead of `bbca18ed`.

## Red before green

Item A's red is committed on its own at `cad9b52d`, so the red state is in git history rather than
asserted. It fails on the seam the trader reads:

```
assert captured == [], f"published {[e.update_type for e in captured]} on 050626NY15"
AssertionError: published ['STOP_HIT'] on 050626NY15
```

Item B has no separate red commit and did not need one: it is coverage for an existing correct
path, not a behaviour change, so its evidence is the mutant below, which was applied before the arm
was written and is what the arm exists to kill.

## Mutation pass

Run at `eb467ec0` in a detached worktree, so the shared working tree never carried a mutant. Three
sessions write this tree and `scripts/deploy.ps1` builds from it, so a mutant applied in place is a
defect somebody wrote on purpose sitting in the path of a build.

Each mutant was applied at the byte level with CRLF preserved, its guard run alone, and the file
restored and compared byte-identical afterwards.

| ID | Mutant | Result | The assertion that caught it | Observed |
|---|---|---|---|---|
| A1 | Drop the rehydration closure entirely | KILLED | `assert captured == []` | published `['STOP_HIT']` |
| A2 | Invert the completeness predicate | KILLED | `assert captured == []` | published `['STOP_HIT']` |
| A3 | Drop the persist, keep the in-process close | KILLED | `assert row["payload"]["status"] == "CLOSED"` | `'ACTIVE' == 'CLOSED'` |
| A4 | Count the closed row as restored anyway | KILLED | `assert restored == 0` | `1 == 0` |
| B1 | Null the points on the richer ATR branch, keep the reason | KILLED | `assert signal["stop_loss"] == approx(3354.50, abs=0.005)` | `3372.0` against `3354.5` |
| E1 | Drop the `isinstance` guard in the ladder predicate | KILLED | `assert await orch.rehydrate_active_signals() == 1` | `0 == 1` |

Six applied, six killed, none survived.

**The four A mutants are caught by four different assertions**, which is the property worth having.
A wholesale failure would prove only that the test dislikes the mutant; here each arm of the guard
answers for itself, and A3 and A4 in particular would be invisible to a test that only checked no
`STOP_HIT` was published.

**B1 is the one that shows why this arm was needed.** The mutant does not drop the signal, so a
test asserting only that a signal exists would pass. It moves the stop from 3354.5 to 3372.0, a
17.5 point displacement, and that is exactly the shape of the regression Fable found survivable
against the whole suite: nulled ATR, green tests, every stop in all three products quietly wrong.
The kill lands on the persisted stop price, which is a seam the trader observes, not on a private
attribute.

**E1 confirms the guard is load-bearing and D519's explanation of it was wrong.** D519 said the
`isinstance(t, dict)` check was unreachable from every call site. Dropping it makes
`rehydrate_active_signals` return 0 where it should return 1: one malformed rung costs the whole
signal instead of costing the rung. The survivor D519 recorded was unpinned malformed-input
coverage, not an equivalent mutant, and it is pinned now.

## Verification

Measured at `eb467ec0` in the detached worktree, so the numbers belong to that revision rather than
to whatever the shared tree held while the suite ran.

```
PYTHONPATH=<worktree>/src python -m pytest tests -q
7756 passed, 1 skipped, 26 deselected, 242 warnings in 226.10s (0:03:46)

python -m ruff check --no-cache src scripts tests
All checks passed!
```

The second fixer reported 7754 at `43b96cda`. The difference is not a defect: that count was read
while this leg was still landing test commits, which is the mislabelling this repo has recorded
before. A suite figure belongs to the tree it read, not to the commit that was `HEAD` when its
output was printed.

## Sequencing: the fix shipped before this pass finished

Recorded plainly because it inverts the usual order and should not be repeated silently.

A parallel session deployed on operator instruction at **2026-09-07T06:28:59Z**, image
`a9698f44-dirty`, recorded as D527. That deploy carried `be696087` into production, confirmed
byte-identical in the running image by the deploying session. **The mutation pass above ran after
that**, because this leg died on a session rate limit part-way through it.

So for the interval between the deploy and this report, a live fix was unpinned. It is pinned now
and all six mutants die, so the outcome is sound; the ordering was not. Nothing in the pass changed
any shipped line, and `orchestrator.py` was restored byte-identical, so the running image still
matches the tree.

Two things the deploy settled that were open in the adjudication:

- Alembic moved 0044 to 0045, so `atr_reason` is present on both `booksmart_data.signal_attempts`
  and `booksmart_data.staging_signal_attempts`. `scripts/signal_review_dossiers.py` selects that
  column, so the next weekly review is unblocked. It had been failing before this.
- The `config/` change whitelisting the critical monitoring topic went live at the restart without
  crash-looping any product.

## Left unapplied

- **Item I is rejected, not skipped.** Codex asked for five `bd_session` tests to be reclassified
  `medium`. The reason is in the adjudication and in D525 so it is not re-argued: the fixture is
  in-memory SQLite in one process, which is what `small` means here; `medium` is localhost, and
  nothing in those five tests opens a socket.
- **The two deferred items stay deferred**, per the adjudication.
- **One decision is the operator's and is not mine to take.** Whether `GAP` should be redefined in
  the ATR classifier so that a broken newest run reads `GAP` regardless of window count. Item C
  corrected the record to match the code rather than the code to match the record, because the code
  is right as shipped and the alternative was considered and rejected in the adjudication. My
  recommendation is to leave it. This is flagged, not blocking, and the product of the decision is
  text a human reads, which is why it comes back rather than being taken here.

## Provenance

The design calls in this leg were recommendations of the orchestrating session, adjudicated over
two blind reviews. Where the operator later ratified one, that does not make it theirs.
