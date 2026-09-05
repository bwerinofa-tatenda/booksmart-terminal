# Scorer leg report, 2026-09-05

The tape-scoring leg of the weekly signal review. HEAD at dispatch was
`2aa86bea`. Everything below is measured; where a number is an assumption it
says so.

Deliverable: `docs/signal-review/2026-09-05/scores.md`, built by
`scripts/score_week_signals.py` off `src/booksmart/research/signal_outcomes.py`.

## 1. Commits

| sha | subject | paths |
| --- | --- | --- |
| `b1a427ff` | test(research): pin the signal outcome races red | `tests/research/test_signal_outcomes.py` |
| `065de57e` | feat(research): score a signal against the tape | `src/booksmart/research/signal_outcomes.py` |
| `3e4d7eb1` | feat(research): score the week's signals off the tape | `scripts/score_week_signals.py` |
| `c29f3528` | fix(research): use sentence case in the emission headings | `scripts/score_week_signals.py` |

Red before green: `b1a427ff` is the failing test alone. It fails at collection
with `ModuleNotFoundError`, because the module it imports does not exist at that
commit, so the red state is readable back out of git history rather than
asserted in prose.

## 2. Gates

`PYTHONPATH=src python -m pytest tests/research tests/scripts -q`:

```
........................................................................ [ 18%]
........................................................................ [ 36%]
........................................................................ [ 55%]
........................................................................ [ 73%]
........................................................................ [ 92%]
...............................                                          [100%]
391 passed in 16.85s
```

`python -m ruff check --no-cache src scripts tests`:

```
All checks passed!
```

`python scripts/vale_changed.py`:

```
vale_changed: 0 on changed lines, 0 suppressed as pre-existing, across 2 file(s)
```

The two files are `scores.md` and this report. Three earlier runs were not
clean, and all seven alerts were mine. Three were `Google.Headings` on a bare
`EP` read as a capitalized word out of first position, fixed in `c29f3528` by
renaming the two headings and moving the identity into a sentence under the
first one. Four were `Google.Ranges` and `Google.OxfordComma` in this report,
fixed in the prose. One of those runs also returned 34 alerts on
`docs/signal-review/2026-09-05/pipeline-reference.md`, which belongs to another
leg, which I did not touch, and which has since been committed out of the
changed set.

## 3. Mutation pass

Ten mutants, each applied to `signal_outcomes.py`, run, and reverted, with the
restore verified byte for byte. All ten killed. The mutants are aimed at the
seam a caller observes, which is the verdict and the R numbers, not at the line
a test happens to name.

| mutant | verdict | suite |
| --- | --- | --- |
| M1 stop comparator read on the wrong side | KILLED | 10 failed, 22 passed |
| M2 target comparator read on the wrong side | KILLED | 13 failed, 19 passed |
| M3 same-minute pair resolves to the target | KILLED | 2 failed, 30 passed |
| M4 untouched open horizon becomes NEITHER | KILLED | 2 failed, 30 passed |
| M5 absent tape becomes NEITHER | KILLED | 1 failed, 31 passed |
| M6 the target boundary stops counting as touched | KILLED | 2 failed, 30 passed |
| M7 SHORT excursions swapped | KILLED | 1 failed, 31 passed |
| M8 the race reads list order rather than time | KILLED | 1 failed, 31 passed |
| M9 a zero R is admitted | KILLED | 1 failed, 31 passed |
| M10 the stop stamp ignores the stop level | KILLED | 3 failed, 29 passed |

Restored tree: exit 0, 32 passed.

Two of the 32 tests are control arms, written from the 2026-09-04 lesson that a
wrong join hid inside a legitimate verdict. `TestSideControl` pins two SHORT bar
sets whose LONG reading gives a different verdict, so a comparator applied on
the wrong side changes the answer instead of landing quietly on a right one;
that pair is what kills M1 and M2 ten and thirteen times over.
`TestAbsentTapeControl` puts a resolved arm beside the empty-bars arm, because
UNSCORABLE is the correct answer for absent tape and would otherwise be free to
a scorer that scores nothing at all.

## 4. What `signal_events.signal_id` keys on

**It holds `signals.signal_code`, not `signals.id`, and the code alone is not a
key.** Measured on the review window: the 76 signal rows carry only 48 distinct
codes, and `020926LON1` exists simultaneously for `GCZ6:COMEX`, `ESU6:CME` and
`NQU6:CME`. `signal_events` carries its own `instrument` column, 85 events over
32 distinct ids with zero nulls.

**The join is `(signal_code, instrument)`.** A join on the code alone attributes
one product's stop to another product's signal, and it does so silently, because
both sides return a row.

## 5. Coverage

| quantity | count |
| --- | --- |
| constructed rows scored | 45 of 45 |
| emission rows scored | 31 of 31 |
| target races (45 x 3) | 135 |
| races HIT_BEFORE_STOP | 56 |
| races STOP_FIRST | 79 |
| races NEITHER | 0 |
| races AMBIGUOUS | 0 |
| races UNSCORABLE | 0 |

Nothing was dropped and nothing was excluded from a denominator. Every race was
decided by a touch, which is why the incomplete 1440-minute windows change no
verdict: a touch stands whatever the missing tail holds.

Per target, the ladder decays the way it should: T1 is reached first on 23 of
45, T2 on 19, T3 on 14.

**Window completeness: 42 of 45 at 60 minutes, 39 at 240, and 0 at 1440.** The
zero is structural rather than an artifact of the tape running out. Measured
with a `lag()` query over `GCZ6`, `minute_bars` carries a 61-minute hole opening
at 2026-09-02 20:59 UTC and a 60-minute hole opening at 2026-09-03 21:00, both
closing at 22:00. That is the CME maintenance break, so no 24-hour window here
can be contiguous and `_window_complete` can never return true at that horizon.

## 6. Top-line cohorts

Rates are over decided rows. Medians are at 1440 minutes.

| cohort | n | T1 first | T3 first | stop first | median MFE_R | median MAE_R |
| --- | --- | --- | --- | --- | --- | --- |
| ALL | 45 | 51% | 31% | 49% | 6.73 | 6.20 |
| side LONG | 27 | 56% | 37% | 44% | 9.65 | 2.87 |
| side SHORT | 18 | 44% | 22% | 56% | 2.50 | 9.21 |
| tier LOW | 30 | 50% | 30% | 50% | 8.21 | 5.41 |
| tier MEDIUM | 15 | 53% | 33% | 47% | 3.81 | 11.44 |
| product ES | 7 | 43% | 14% | 57% | 1.00 | 8.00 |
| product GC | 18 | 50% | 33% | 50% | 4.62 | 8.67 |
| product NQ | 20 | 55% | 35% | 45% | 8.21 | 5.94 |

Emissions, racing the level both ways at the product T3 distance:

| horizon | n | decided | named side first | NEITHER |
| --- | --- | --- | --- | --- |
| 60 min | 31 | 26 | 73% | 5 |
| 240 min | 31 | 29 | 66% | 2 |

**Read the tier split as no signal.** LOW and MEDIUM are 50% and 53% on a T1
race over 30 rows and 15 rows. One row moves MEDIUM by seven points, so the gap is
smaller than the resolution of the sample.

## 7. Tape against the live record

19 disagreements over the 45 constructed signals, in three classes:

| class | rows |
| --- | --- |
| unexplained | 10 |
| live tracking ended first | 7 |
| generation minute | 2 |

**The 10 unexplained all run one way, and that is the finding to carry out of
this leg.** In every one, the minute bars reach a target while the live signal
is still open and no `TARGET_HIT` was written. Worked example: signal 480, GC,
`040926NY3`. The bars reach T1, T2 and T3 at 14:31 and 14:32 on 09-04, and the
live record has one event, a `STOP_HIT` at 14:33:12. The tracker was alive
through all three touches and recorded none of them.

Signal 478 is the same shape at 14:15 against a stop at 14:18:52, and 426, 479
and 488 repeat it on ES, GC, and NQ. So it is not one product, one session, or
one restart.

**Four signals were resolved live inside their own generation minute**: 482
`TARGET_HIT` at +31 s, 485 `TARGET_HIT` at +55 s, 486 `STOP_HIT` at +26 s, 487
`STOP_HIT` at +6 s. That minute is outside the forward window by construction,
so the tape can neither confirm nor refute those four. What it does show is that
486 and 487 were stopped out by the live tracker within half a minute of being
written, on a price the following minute bar does not carry: the bars do not
reach 486's stop until 16:49, 99 minutes later.

Both of those are live-tracker behaviour rather than scoring defects, and I have
left them alone. They belong to whichever leg owns the emission path.

## 8. Decisions the spec did not settle

Each of these is a coding call I took, applied, and recorded here rather than
handing back.

1. **The disagreement comparison races, it does not read the stamp.** The first
   run compared `target_hit_at[n] is not None`, the plain first touch, against
   the live record, and returned 57 rows of pure noise: a level reached hours
   after the stop is not a clash, because the live tracker correctly stops
   tracking at the stop. Signal 414 is the example, stopped at 09-02 02:20 with
   the tape reaching T1 at 03:35. The comparison is now against
   `HIT_BEFORE_STOP`, and the table went from 57 rows to 19 real ones.
2. **MFE and MAE are signed, not floored at zero.** `episode_outcomes`
   `favourable_excursion` floors. Flooring erases the fact that the printed
   entry was never traded through, which is a fact about the fill and is true of
   two rows here: 464 and 473 both have a negative MFE at 60 minutes.
3. **Each target races the stop on its own**, rather than one verdict per
   signal, so a row can carry HIT_BEFORE_STOP on T1 and STOP_FIRST on T3. Nine
   of the 45 rows do exactly that (422, 426, 440, 442, 459, 461, 478, 488, 489),
   and a shared verdict cannot express any of them.
4. **The first-touch stamps are independent of the race.** A target reached
   after the stop still carries its stamp, because that is precisely what a live
   `TARGET_HIT` following a `STOP_HIT` looks like and the cross-check needs to
   see both.
5. **The reason taxonomy grew past the four the dispatch named.** Partial
   window, restart amnesia, same-minute ambiguity and unexplained are all still
   there. Three more are computed from the stamps either side rather than
   assumed: `generation minute`, `live tracking ended first` and
   `minute resolution`. Reporting a measurable cause as "unexplained" would have
   thrown away the evidence that produced it.
6. **Tier comes from the `confidence` column.** `payload->>'tier'` and
   `payload->>'conviction'` are empty on every constructed row in the window, so
   a payload read would have returned 45 nulls and no cohort at all.
7. **The emission race runs at 60 and 240 minutes only**, per section 3.1 of the
   spec. The 1440-minute horizon is constructed-only.

## 9. What I did not do

- `scores.json` is written and deliberately not committed: `.gitignore:425`
  ignores `docs/signal-review/**/*.json`.
- I did not modify `tasks/signal-review-2026-09-05.md`.
- I did not touch `episode_outcomes.py` or `score_directives.py`. The two
  convention departures in item 8 live in the new module, so neither existing
  caller moves.
