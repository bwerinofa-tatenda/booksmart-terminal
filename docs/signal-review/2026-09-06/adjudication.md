# Design council adjudication, 2026-09-06

Two blind legs on `tasks/signal-design-brief-2026-09-06.md`, both against `38b34f53`.
Reports: `design-opus.md`, `design-fable.md`. This file is the caller's adjudication and
every number in it was re-run by the caller, not inherited from a leg.

## 0. The legs were not symmetric, and that is my defect

`opus-planner`'s tool list is `Glob, Grep, Read, Write, Edit, WebFetch, WebSearch`. **It has no
shell.** I dispatched a leg to answer measurement-dependent design questions with no ability to
measure, and the brief's own toolset-probe instruction could not be followed because there was
nothing to probe with. The Opus leg said so first and labelled every claim `mechanism`,
`measured (Grep)` or `analytic` accordingly, which is the correct behaviour under a dead toolset,
but it means the two legs are **not** equal-weight on any claim about the running system.

What that cost, and what it accidentally bought: the Opus leg could not measure a population, so it
reasoned from code and found four things by reading that the measuring leg did not. The
decorrelation was real. It was not a design I chose, and next weekend both legs get a shell.

`fable-designer` **did** resolve without a session restart, which contradicts what AGENTS.md warns
for `.claude/agents/` and what I told the operator. The watcher does pick up a new file in an
already-watched directory. Use `fable-designer` directly next time; the reframing prompt is not
needed.

## 1. What I verified myself

| claim | leg | verdict | evidence |
|---|---|---|---|
| ES and NQ are `emission_decision: shadow`, GC `enforce` | Opus | **confirmed** | `config/profiles/{es-draft,nq-draft}.yaml:25`, `gc.yaml:22` |
| `atr_points()` collapses several distinct `None` causes | Opus | **confirmed, and understated** | `geometry.py:260-292` returns `None` from **five** paths: no series `:265`, no bars of the asked source `:276`, stale `:281`, thin/non-contiguous `:283`, swallowed exception `:290` |
| The ATR reads the live tape only | Fable | **confirmed** | `main.py:2451-2453`, `sources=(SOURCE_LIVE,)` |
| `SignalStatus.CLOSED` is declared and never written | Opus | **confirmed** | `core/types.py:46-50`; every other `"CLOSED"` in `src` is `HolidayType` or market-closed text |
| `SignalStatus` has a `HIT` member | Fable, implied | **refuted** | `core/types.py:46-50` is `ACTIVE, CONFIRMED, INVALIDATED, CLOSED`. `HIT` is a frontend-derived display value and a `research.episode_outcomes` member, not a signal status |
| 22 of 126 `INVALIDATED`, plus 7 dangling `ACTIVE`, 29 repairable | Fable | **confirmed exactly** | query below |
| "Only 5 of the 9 invalidated T3 winners have clean events" | 09-05 council | **refuted** | there are **22**, not 9, and all 22 carry a clean `TARGET_HIT` at index 2 |
| The dashboard shows a completed winner as `INVALIDATED` | Opus | **confirmed, mechanism corrected** | `signals.ts:117` returns `INVALIDATED` before `:118` can consult `allTargetsHit()`. Not an accident: `:112` says "INVALIDATED wins" by design |
| `minute_bars` has no `source='live'` row after 2026-08-19 | Fable | **confirmed, and it is an incident** | §4 |

Query behind the population, 134 signals since 2026-08-25 carrying a status, `target_index`
0-based over 3 targets:

| status | max target hit | stopped | count |
|---|---|---|---|
| INVALIDATED | T3 | yes | 22 |
| INVALIDATED | T2 | yes | 6 |
| INVALIDATED | T1 | yes | 20 |
| INVALIDATED | none | yes | 78 |
| ACTIVE | T3 | no | 7 |
| ACTIVE | T1 | no | 1 |

## 2. Q1, the volatility read: both legs say repair and not gate, and that is now measured

The convergence is the finding, because the two legs reached it from independent evidence and
neither could see the other.

- **Fable, measured:** the 1,203 nulls are about 97% cold-series rather than staleness. Roughly
  half is the CME break's rebuild, about 38% is process restarts, about 9% is two bar-stream holes,
  about 2.5% is the ES/NQ 20:15-20:30 halt.
- **Opus, mechanism:** staleness is not observable at the point of decision at all. It is one of
  five causes of `None` and the distinction is discarded three lines later.

So the option as originally written, *fail closed on a stale tape*, was never implementable, and
gating on the nullness gates on five things at once of which staleness is the smallest. Add the
caller's own measurement that 64 of 151 emitted signals came from a null-ATR attempt, and a gate
deletes about two fifths of signal volume to act on a condition that is mostly a cold series.

**And an emission-level gate would not fire on two of three products anyway**, because ES and NQ
are `emission_decision: shadow`. Any gate belongs at the geometry, which is Opus's placement.

### The genuine disagreement, and it goes to the operator

The legs differ on **which repair**, and the difference is not cosmetic because they fix different
populations.

| | Fable | Opus |
|---|---|---|
| shape | read **both** tapes, treat a scheduled closure as a permitted gap, heal the warm series on any hole | keep **live-only**, skip gaps per true range, widen the span by exactly one break, expose a **reason** column, then gate on `STALE` alone |
| fixes the CME break | yes, via the permitted gap | yes, via the widened span |
| fixes the restart population, about 38% | **yes**, because heals write `history` and pooling admits them | **no**, it is not addressed |
| risk | a healed bar can manufacture an ATR the live tape cannot support. `geometry.py:230-235` records exactly this: NQ read 41.77 pooled where live alone gave none | leaves the largest single repairable population untouched |

Neither leg is complete. The CME break and the restarts are different causes and each design fixes
one of them. **My recommendation: take Opus's reason column first and take it on its own**, because
it is the instrument that makes the rest decidable, it is additive, and it cannot fabricate a
number. Then the pooling question stops being an argument: the reason column says how much of the
residual is `NO_LIVE_BARS` after a restart, and that is the exact quantity pooling would buy.

The pooling risk is real and the docstring already measured it once. Trading a null for a possibly
wrong number is worse than trading it for a wider stop, and stop width is what a null costs today.

## 3. Q2, the terminal status: the legs agree on the predicate and split on the value

The predicate is effectively the same in both: **a non-empty ladder with no unhit target**, not
keyed on the index 3. Take that wording; it survives a ladder of a different length.

On the value **Opus is right**: write `SignalStatus.CLOSED`, which is declared at `core/types.py:50`
and written nowhere. Fable's `HIT` is not a `SignalStatus` member, so that route needs an enum
addition and a wire-contract change for no gain.

On the population **Fable is right**, exactly: 22 of 126 `INVALIDATED` plus 7 dangling `ACTIVE`.
The 09-05 council's "5 of 9" is refuted.

**It is not record-only, and the sharpest evidence is one the brief got wrong.** The brief told both
legs that a terminal status frees no position, which is true, and both legs confirmed it. Opus then
found the consequence anyway: `frontend/src/store/signals.ts:116-119` already computes this exact
predicate as a workaround, and `:117` returns `INVALIDATED` first, so the workaround only ever
rescues the 7 signals still sitting at `ACTIVE`. The 22 that hit all three targets and later hit a
stop display to the operator as `INVALIDATED`. That is 17.5% of every invalidated signal in the
window shown as a loss when the full ladder completed.

So Q2 repairs a live, user-visible defect on the dashboard, not only a column. That raises it above
where the council put it.

## 4. Not a design question: the bar `source` label, and my own false alarm

⚠️ **This section read "an incident: live bar persistence stopped 17 days ago" until the diagnosis
ran. That was WRONG and it is corrected here rather than quietly, because it reached the operator.**
The diagnosis is `diagnosis-bar-source.md`; the short form follows.

The query behind the alarm was correct:

| source | rows | first bar | last bar |
|---|---|---|---|
| history | 361,708 | 2026-02-12 19:58Z | 2026-09-04 20:59Z |
| live | 59,325 | 2026-07-08 12:42Z | **2026-08-19 20:30Z** |

The conclusion drawn from it was not. **48,551 of the 48,979 `history` rows since 08-20, 99.1%,
were written within three minutes of the minute they cover**, continuously to Friday's 20:59Z
close. A backfill cannot write a bar 60 seconds after its own minute, so those bars were recorded
in real time and **relabelled**. `feeds/bars/feed.py:322` writes every healed bar as
`SOURCE_HISTORY` and the upsert replaces the held bar's provenance, which D377 had already recorded
in `tasks/fix-plan-2026-08-20.md:28-29`: "`minute_bars.source` records the last writer and a heal
relabels a live bar".

**So nothing stopped writing. The tape is complete and current. Only the label is wrong.**

**What survives, and it is still the finding this section was worth having for.** The ATR reads
live-only (`main.py:2453`) and a restarted process reseeds from the store, where every bar now
carries `history`. It accepts none of them and stays null until 3.75 hours of fresh in-memory live
frames accumulate. That is the mechanism under Fable's roughly 38% restart population, and neither
leg connected the two halves. The consequence is unchanged; the cause is a label, not an outage.

**What does not survive is the urgency.** I told the operator this should run before anything else
shipped, because a 17-day outage would contaminate every tape measurement in the window. It would
have. It did not happen, so O4, O6 and O10 are not blocked on it.

The precedent I cited, the 30-hour tape-persistence outage with a readiness probe that failed open,
is a real event and a different one. Citing it made a false alarm sound corroborated.

## 5. Q3, `trend_1h`. Both legs say no, which contradicts the option as taken

Neither leg would put `trend_1h` into the emission score now, and they give the same two reasons
independently:

1. **Double counting.** The directive synthesizer already consumes it, at four places by Fable's
   count and seven by Opus's. An additive term in the score counts the same fact again.
2. **No derivable weight.** There is no join anywhere today between the label and an outcome, and
   the out-of-sample record is 12 rows over two labels. Fable adds that the held-out check behind
   DE-52 showed negative skill, and that a one-hour displacement does not measure the "up week"
   the failing class was about, which is a horizon mismatch rather than a tuning problem.

Both would instead record it on the emission snapshot at zero weight, and activate only once a
tape-scored split beats binomial resolution. That is a real answer, not a deferral, and the two
legs reached it blind.

**This contradicts the operator's take of O7 and my own §2.2 framing**, both of which said the
remaining work was to thread the trend into the emission score. The legs say the threading is the
part that should not happen yet, and that only the recording should. The operator decides.

## 6. Order

Opus argues O2, then the recording halves, then O1, on the ground that instruments come before the
change they are used to judge. That is the better argument than the council's O1-first, and the
verification above strengthens it: Q2 repairs a live dashboard defect and needs no new mechanism,
while Q1's correct first step is itself an instrument, the reason column.

## 7. What goes back to the operator

1. Q1 is repair, not gate, and that is settled by both legs plus my own checks. **Open: which
   repair**, and my recommendation is the reason column alone first.
2. Q3's score half should not be done. That contradicts O7 as taken.
3. ~~Live bar persistence has been dead for 17 days.~~ **Withdrawn, it was my error.** The tape is
   complete; the `source` label is wrong. `diagnosis-bar-source.md`, and §4 above.
4. The order should be O2 first.
