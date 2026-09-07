# Adjudication: the two-model council on the Q1/Q2 signal build

Adjudicated 2026-09-07 by the orchestrating session. Both legs read `7f3908ca`, the nine commits
W0 to W1 of `tasks/signal-q1q2-plan-2026-09-06.md`, on one brief, neither seeing the other.

- Codex leg, `gpt-6-astra` at `xhigh`: `build-review-codex.md`. Verdict **FIX-FIRST**, two MAJOR
  blockers and one MINOR.
- Fable leg, `claude-fable-5-1` at `xhigh`: `build-review-fable.md`. Verdict **SHIP**, three MAJOR
  and four MINOR, none of them held to block the deploy. Its first attempt died on a session limit
  after the static pass; that partial is kept at `build-review-fable-partial.md` and its findings
  are folded in below where the second run did not repeat them.

Where the legs agree, the finding is taken as established. Where they disagree, the leg that ran
the scenario beats the leg that reasoned about it, and I measured the disputed population myself
rather than choosing between two arguments.

## The verdict

**FIX-FIRST, then deploy.** The split is not really a disagreement about the code. It is a
disagreement about the question. Fable answered "is the deploy blocked", and its answer is right:
every defect below already exists in the running image, so shipping this build is a strict
improvement on every axis and makes nothing worse. Codex answered "is the work complete", and its
answer is also right: the build set out to end a class of dangling signal and ends only the half it
creates, leaving the half that already exists in the database. The work is not complete, the
remaining fix is small, and the deploy is not urgent, so the fix goes first.

One real deadline sits underneath it. `scripts/signal_review_dossiers.py:33` now selects
`atr_reason`, a column that exists only after migration `0045`. The next weekly signal review is
next weekend, and it will fail on that column unless the migration has been applied. So the deploy
has to land before then, and there is no reason to spend the week without it.

## Ruled item by item

| # | Finding | Legs | Ruling |
|---|---|---|---|
| A | A rehydrated ladder already complete under the old code publishes `STOP_HIT` and persists `INVALIDATED` on a first tick beyond the stop | Codex 1 (reproduced end to end); Fable did not raise it | **ACCEPT.** Fix at the rehydration boundary, not with a second predicate in the tick loop |
| B | The richer ATR seam has no test in which a healthy value survives it | Codex 2 and Fable 3, found independently, same surviving mutant | **ACCEPT.** Fable's framing is the stronger one and is the one to build against |
| C | `atr_reason` cannot distinguish the nightly break from a cold series; the plan and D520 say it can | Fable 1, and the dead leg's F1 before it | **ACCEPT as a record correction.** The code is right, the plan is wrong |
| D | The weekly scorer will emit two unexplained clash rows per completed-then-stopped signal | Fable 2 | **ACCEPT.** One condition in `disagreements()` |
| E | D519 misdescribes both consequences it flags: the Telegram one is moot, the scorer one is understated | Fable, refuting its own suspicion | **ACCEPT as a record correction** |
| F | D519's account of the surviving `isinstance` mutant is wrong | Both legs, by different routes to the same conclusion | **ACCEPT as a record correction** |
| G | The retired "emission is conditional on the ATR" premise survives at `orchestrator.py:2065-2067` | Fable 5, and the dead leg's F3 | **ACCEPT.** One line, inside G3's own diff context |
| H | `signal_review_dossiers.py` fails against production before migration `0045` | Fable 4, PLAUSIBLE, no database | **ACCEPT as an ordering constraint**, not a code change |
| I | Five new `bd_session` tests are classified `small` | Codex 3 says medium; Fable says small is correct | **REJECT**, with Fable's reason |
| J | `len(ATR_REASONS) == 9` is a structure pin | Fable 7, marked taste | **ACCEPT**, cheapest possible fix |
| K | A `CLOSED` signal whose placement path is still `PENDING` is never terminalised | Dead leg's F5, PLAUSIBLE, not executed | **DEFER** to the existing placement-path work, telemetry only |
| L | A malformed `atr_reading()` return declines the whole signal, where the same fault on `atr_points()` only takes the ATR dark | Dead leg's F2, analytic | **DEFER.** No production provider can do it and the second leg did not repeat the finding |

## A, and why the placement moves

Codex ran it: a LONG persisted `ACTIVE` with stop 4447 and both targets already hit, rehydrated,
then given a first tick at 4400, publishes `STOP_HIT` and persists `INVALIDATED`. A tick at 4451
closes correctly. The existing regression test picks the safe price, so nothing sees the other case.
The trader-visible half is an update ping telling them a signal stopped out after it had already
made its full ladder.

Fable did not find this, and its mutation work does not refute it: it mutated the branch position
and the persist, which tests the code the build wrote, not the population the database already
holds. But Fable contributed the fact that bounds the whole finding, which is that
`load_active_signals` filters to 24 hours, so a dangling row older than that never rehydrates and
can never be harmed.

That makes the population measurable rather than arguable, so I measured it against production:

| Dangling `ACTIVE` rows with a complete ladder, last 30 days | Count | Oldest | Newest |
|---|---:|---|---|
| Older than 24 hours, never rehydrate | 7 | 2026-08-18 | 2026-09-03 |
| Within 24 hours, would rehydrate | 0 | | |

So the exposure at this moment is zero, and the arrival rate over the sixteen days the rows span is
about 0.4 a day. The population is not closed, because the old image is still running and still
creating them, so any restart between now and the deploy can find one inside its window. This is
what makes the fix worth doing and also what makes it not urgent.

**The placement decision, and it is mine rather than a re-run of the plan's.** The plan rejected a
second terminal check ahead of the stop check, at `tasks/signal-q1q2-plan-2026-09-06.md:547-550`, on
the ground that the state it would guard "can no longer be created". That reasoning is sound for
ladders the new code completes and silent about ladders the old code already completed, which is
the entire population at issue. Rather than reopen C2, the repair goes where that population enters
the process, in `rehydrate_active_signals`: a loaded payload whose targets are non-empty and all hit
is closed and persisted there, and the tick loop is left exactly as C2 specified. The 24 hour filter
means this touches precisely the rows that can be harmed and no others. It also keeps the tick loop
free of a second predicate on the hot path.

## B, and what the test has to do

Both legs found the same surviving mutant, `return ATRReading(None, reading().reason)` in place of
`return reading()`, and both confirmed it survives. Fable confirmed it against the whole suite, all
7,749 tests. Fable's account of why is the one to build the fix against: production wires
`MinuteBarATR`, which exposes `atr_reading`, so every live read takes the richer branch, while every
healthy-value assertion in the suite runs through the legacy `atr_points` branch that production
never takes. The only orchestrator double exposing the richer method returns an empty reading. A
regression there nulls the ATR on every attempt row and every signal's volatility floor across all
three products with a green suite, which is the exact failure class the plan's N1 was written to
prevent.

## C, and the one option that is not mine to take

The classifier returns `GAP` only when the window holds enough buckets but the newest run is broken,
and `THIN` otherwise. The window spans 17 buckets and needs 15 contiguous, so a hole of three or more
buckets leaves too few buckets and reads `THIN` before contiguity is ever tested. The nightly CME
break is 60 minutes, four buckets. Fable measured the consequence with the shipped code: the break
reads `STALE` while it is open and `THIN` for about three and three quarter hours after the reopen,
and never `GAP`. `GAP` fires only for a dropout of 30 minutes or less inside an otherwise full
window. I confirmed the arithmetic against `geometry.py` independently.

The code is internally consistent and meets what was actually asked, which was that the staleness
case be separable. What is wrong is the plan's N9 and the D520 evidence column, both of which say
the break lands in the gap branch and that the split is what separates a cold series from a
scheduled break. Those are the sentences the next weekly review would read to interpret the column,
so they get corrected.

There is a second option, which is to change the classifier so that `GAP` means "the newest run is
broken" regardless of the bucket count. It would need `_trailing_contiguous` to report which branch
returned nothing, which C15 deliberately chose not to do, and it moves a shipped test. I am not
taking it and I do not recommend it: it buys a distinction nothing has asked for. Flagged here
because it is a change to what a number means to a human reader, so the operator may want it.

## I, and why the rejection

Codex reads the declared boundary strictly: the five new tests initialise SQLite, create tables and
run database operations, so they are not `small`. Fable reads the same tests and observes that the
database is in-memory SQLite in the same process, that the file's pre-existing persistence tests are
classified the same way, and that the plan's C29 directed it deliberately.

Fable is right on the substance. The size taxonomy is about what a test may touch, and an in-memory
database in the test's own process touches no socket, no subprocess and no other machine. Codex is
right that this is a plan-level question rather than an implementation error, and it is one the
taxonomy ruling itself already anticipated: `tests/conftest.py` ships `bd_session` as a fixture used
across 49 files, so classifying its users as medium would reclassify a large part of the suite on no
evidence that any of it is slow or flaky. Rejected, and the reason is recorded so it is not
re-argued next time.

## What the council also settled

Both legs reproduced all 20 of the plan's claimed mutant kills, including every "killed by exactly
this arm" claim, so the implementer's mutation table is sound. Fable added four mutants of its own,
all killed, and ran the full suite at 7,749 passed with uncached ruff clean and a single alembic
head at `0045`. Codex could not run the full suite because its sandbox has no writable temporary
directory, so the suite certification rests on Fable's run and the implementer's.

Both legs independently cleared the migration chain, the six writer sites in `attempts.py`, the
`_PASSTHROUGH_KEYS` exclusion, the absence of `atr_reason` from the WebSocket serializers, and the
resilience axis. The prefactor's test diff was empty on both readings.
