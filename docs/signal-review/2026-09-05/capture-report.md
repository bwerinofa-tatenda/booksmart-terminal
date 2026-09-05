# Capture leg report, 2026-09-05

The capture leg of the weekly signal review: how much of the move each signal
took past its last target, and whether a better target was available at the
moment the signal was written. HEAD at dispatch was `87059f3a`. Everything
below is measured off `public.minute_bars`; where a number is an assumption it
says so.

Deliverable: `docs/signal-review/2026-09-05/capture.md`, built by
`scripts/score_week_capture.py` off
`src/booksmart/research/signal_capture.py`. The target races come from
`score_constructed`, the same function the scoring leg uses, so the two pages
resolve a minute identically rather than merely similarly.

## 1. Commits

| sha | subject | paths |
| --- | --- | --- |
| `00712e68` | test(research): pin the capture measurement red | `tests/research/test_signal_capture.py` |
| `1b986ea5` | refactor(research): publish the three guards a second scorer needs | `src/booksmart/research/signal_outcomes.py` |
| `6a509bfd` | feat(research): measure capture past the last target | `src/booksmart/research/signal_capture.py` |
| `14a924c2` | test(research): make the arms discriminate what they name | `tests/research/test_signal_capture.py` |
| `d70a02be` | feat(scripts): drive the capture measurement over the week | `scripts/score_week_capture.py` |
| `34de061e` | fix(scripts): write the page instead of relying on the redirect | `scripts/score_week_capture.py` |
| `1f799fdc` | docs(review): record what the week's signals left on the table | `docs/signal-review/2026-09-05/capture.md` |
| `865e47c1` | feat(capture): measure the rungs the pipeline clamped onto blocks | script, module, page |

Red before green: `00712e68` is the failing test alone. It fails at collection
with `ModuleNotFoundError`, because the module it imports does not exist at that
commit, so the red state is readable back out of git history rather than
asserted in prose.

`1b986ea5` is a prefactor, committed alone, touching no test file. It renames
`_check_side`, `_risk`, and `_stop_touched` to `check_side`, `risk_points`, and
`stop_touched`, so the new module imports the touch convention instead of
reimplementing it. No test file moved with it, so it produced no evidence of a
change detector. Its behaviour preservation is not argued from a census of
names, which cannot see a signature: the three functions kept their parameters
and return types, the seven call sites are all inside the one file, and the
suite was green either side.

## 2. Gates

`PYTHONPATH=src python -m pytest tests -q`:

```
7629 passed, 1 skipped, 26 deselected, 242 warnings in 202.59s (0:03:22)
```

`python -m ruff check --no-cache src scripts tests`:

```
All checks passed!
```

`python scripts/vale_changed.py`:

```
vale_changed: 0 on changed lines, 6 suppressed as pre-existing, across 4 file(s)
```

An earlier run of the same gate returned 70 alerts, and none of them was mine:
every one named `docs/signal-review/2026-09-05/per-signal-gc.md` or
`per-signal-nq.md`, which belong to another leg and which I did not touch. That
run is worth recording because it is what the gate looks like on a shared tree,
where another session's uncommitted file is inside the changed set.

Four earlier runs were not clean and every alert in those was mine, all
`Google.OxfordComma` on the distribution cells in `capture.md`. Renaming the
last bucket from `3 and over` to `3 or more` did not fix it, because the rule
fires on the comma list rather than on the conjunction. The join is now `; ` and
each cell reads `3 in 12`, which removes the list.

## 3. Mutation pass

Nineteen mutants, each applied to `signal_capture.py`, run, and reverted, with
the restore verified by SHA-256 against the pre-mutation bytes. All nineteen
killed. They are aimed at the seam a caller observes, which is the returned R,
the returned verdict, and the returned candidate set, not at the line a test
happens to name.

Module SHA-256 at the pass: `f8abb812bede974148af813c6b2b591d2c6c6b97f80f4dfb21dce6e722c5a0b6`.
Baseline: 56 passed.

| mutant | verdict | suite |
| --- | --- | --- |
| M1 the excursion never stops at the stop | KILLED | 7 failed, 49 passed |
| M2 the stop bar is counted before the break | KILLED | 7 failed, 49 passed |
| M3 SHORT reads the high like a LONG | KILLED | 1 failed, 55 passed |
| M4 a candidate on the entry is admitted | KILLED | 6 failed, 50 passed |
| M5 beyond is read off the first rung reached | KILLED | 3 failed, 53 passed |
| M6 the rung R comes from its index, not its price | KILLED | 1 failed, 55 passed |
| M7 the SHORT ladder is ordered like a LONG one | KILLED | 1 failed, 55 passed |
| M8 the prior day includes the generation day | KILLED | 4 failed, 52 passed |
| M9 the prior day looks past the generation stamp | KILLED | 2 failed, 54 passed |
| M10 an open cash session counts as the prior one | KILLED | 5 failed, 51 passed |
| M11 the cash window includes the close minute | KILLED | 1 failed, 55 passed |
| M12 an unparsed level line is dropped silently | KILLED | 1 failed, 55 passed |
| M13 the level block runs past its own heading | KILLED | 1 failed, 55 passed |
| M14 a missing ATR falls back to a default | KILLED | 1 failed, 55 passed |
| M15 the ATR ladder ignores the side | KILLED | 1 failed, 55 passed |
| M16 an undecided ladder scores as a loss | KILLED | 1 failed, 55 passed |
| M17 the extremes come from the whole history | KILLED | 3 failed, 53 passed |
| M18 the trigger keeps only the first level it finds | KILLED | 1 failed, 55 passed |
| M19 the cash window skips the open minute | KILLED | 1 failed, 55 passed |

**M11 survived its first pass and that is the finding of this section.** The
cash-session filter is `CASH_OPEN <= t < CASH_CLOSE`, and widening it to `<=`
left the whole suite green, because no arm sat on 16:00 New York. It is not an
equivalent mutant: a bar at the close minute changes the prior-session extremes.
Only an arm on a boundary pins where the boundary is, so `14a924c2` added one on
each side, at 09:30 and at 16:00, both carrying a range wide enough that
admitting or dropping the bar changes the answer. M11 and M19 are the pair, and
both now die.

The same commit repaired `test_bars_after_the_generation_are_ignored`, which did
not test what it named: its extra bar shared the generation's New York date, so
the date filter already excluded it and the stamp filter was never exercised.
M9 killed one test before that edit and kills two after it.

## 4. Where the levels come from, and whether the target builder can see them

The brief asks for one grep each, named as `file.py:line`, plus whether the
printed level set is machine-readable at the point the targets are built. Line
numbers here and in section 7 are against `6f00112c`; resolve one with
`git show 6f00112c:<path>` rather than by opening the working copy, which two
sessions are moving.

**The printed block: `src/booksmart/ai/mech_directive.py:1045`.** `_build_digest`
at `:977` accumulates the lines and joins them at `:1056` under the literal
heading `## KEY LEVELS & TRIGGERS`. Each line is
`f"- {f.primary_level:.1f} ({key}, {role})"`, so the level is a `float | None`
right up to the formatting call. **The set is machine-readable there.** It is
prose only after that line runs.

**The mechanical targets: `src/booksmart/signals/geometry.py:375`.**
`_target_prices` walks `TARGET_R_MULTIPLES = (1.0, 2.0, 3.0)` at `:49` and
multiplies each by the risk distance, floored at `params.min_t1_ticks * params.tick`
for T1 and at the previous rung plus one R afterwards. It is called at `:471`
from `plan_trade_geometry` with `abs(entry_price - stop)`.

**`_target_prices` receives no levels at all.** That is the answer to the
operator's second question, and it is not a data-availability problem.
`orchestrator.py:3760` passes `structural_levels=structural_levels(ctx, params)`
(`construction.py:1529`) into the same `plan_trade_geometry` call, so the
structural set is present, typed, and in scope at the moment the targets are
built. It reaches stop selection and it does not reach target selection.

## 5. What the week left on the table

Over the 45 constructed signals, and over the 14 whose mechanical T3 was
`HIT_BEFORE_STOP`.

| cohort | n measured | sum `beyond_r` | median `beyond_r` |
| --- | --- | --- | --- |
| all constructed | 43 of 45 | 149.30 | 1.32 |
| reached T3 | 14 of 14 | 118.23 | 5.80 |

The unconditional whole-day figure, which is **not** conditional on the stop and
should be read as a ceiling rather than as a result:

| cohort | n measured | sum `beyond_day_r` | median `beyond_day_r` |
| --- | --- | --- | --- |
| all constructed | 45 of 45 | 338.85 | 5.57 |
| reached T3 | 14 of 14 | 132.80 | 7.99 |

Two rows, 482 and 485, have no capped excursion at all: the first bar after
generation touches the stop, so there is no bar strictly inside the window and
before the stop to measure. They are excluded from the conditional figure and
counted, never folded into a rate.

## 6. Ladders

Each ladder is scored exactly as the mechanical one is: every rung races the
stop on its own, and the R credited is that of the furthest rung reached first.
A ladder with no candidate on a row inherits the mechanical score there and is
counted as `fell back`, so no ladder is rewarded for having nothing to offer.

| ladder | total R over 45 | fell back | LONG | SHORT |
| --- | --- | --- | --- | --- |
| mechanical 1R, 2R, 3R | 39.32 | 0 | 26.38 | 12.95 |
| nearest three key levels | 38.30 | 15 | 21.93 | 16.37 |
| mechanical plus a key level past T3 | 50.67 | 0 | 37.43 | 13.24 |
| ATR at 1, 2, and 3 | 47.76 | 8 | 39.57 | 8.19 |

**The best is the mechanical ladder with a fourth rung at the nearest key level
beyond T3, at 50.67R against the mechanical 39.32R.** That is 11.35R over the
week for one extra rung, and it falls back on nothing, so the gain is not an
artifact of scoring a row twice.

**Read the side split before reading the total.** The whole of the gain is LONG:
26.38R to 37.43R there, against 12.95R to 13.24R on SHORT. The ATR ladder is the
sharper version of the same asymmetry, best of all on LONG at 39.57R and worst
of all on SHORT at 8.19R, and it falls back on the 8 rows carrying no
`atr_points`. Eighteen SHORT signals is a small denominator, so treat the SHORT
column as a warning against a symmetric rule rather than as a measured
preference for one ladder.

**Ten of the 45 signals offered a candidate past mechanical T3 that the tape
reached before the stop, and 5 of those 10 were a named key level.** That is the
count the fourth rung is built on.

## 7. The pipeline already moves targets onto levels

This is the substantive finding, and it changes the shape of the answer to the
operator's second question.

`_clamp_targets_to_blocks` at `src/booksmart/ai/orchestrator.py:3822` takes the
mechanical rungs written at `:3771` and pulls any rung landing on or inside a
Tier-A or Tier-B heatmap block onto that block's front-run price, recording
`raw_price` and `clamped: true` in the payload. **It is one-directional by rule
at `:3897`: a rung is never moved away from the entry.**

Measured over the window: **9 of the 45 rows carry a clamp, 11 rungs in all**,
one on T1, five on T2, and five on T3. Racing each discarded raw price against
the stop, **5 of the 11 raw prices were reached before the stop**, so those are
R the clamp gave up rather than R it protected.

So a level-aware target placer exists, is wired, and reads the structural set at
the right moment. The gap the ladder table measures is not that the pipeline
cannot see levels. It is that the one place it does see them may only shorten a
target, which is exactly what forbids the fourth rung worth 11.35R above.

**I have not changed any of this.** It is the emission path, the decision it
turns on is a product decision rather than a coding one, and it belongs to
whichever leg owns target placement.

## 8. Decisions the brief did not settle

Each of these is a coding call I took, applied, and recorded here rather than
handing back.

1. **A rung's R is read off its price, not off its index.** Eighteen of the 45
   rows carry at least one rung at a distance that is not its nominal multiple
   of the printed stop. Two mechanisms produce that and both are measured: the
   `min_t1_ticks` floor in `_target_prices`, which moves T1 on 11 rows, and the
   clamp in section 7, which moves a rung on 9. Scoring off the index would
   credit those rows with R the printed plan never offered.
2. **An undecided ladder scores `None`, not `-1`.** A ladder whose rungs all
   returned AMBIGUOUS or UNSCORABLE has not lost; it has not been measured. Only
   a ladder carrying an actual `STOP_FIRST` scores `-1`. One race of 349 is
   undecided, so this changes almost nothing and would silently invent a loss if
   the tape ever thinned.
3. **Duplicate-priced candidates are kept, not deduplicated.** A call wall and a
   put wall printed at one level are two sources offering that price, and the
   family table answers which source offered a reachable target. Deduplicating
   would credit one family and erase the other. The count is in the conventions.
4. **A candidate at or exactly on the entry is dropped rather than raced**, and
   `beyond T3` is strict, so a level sitting exactly on T3 is not past it. Racing
   a price the signal started on credits the plan for standing still.
5. **The stop bar is excluded from the capped excursion whatever it holds.** A
   minute reaching both the stop and the high of the move cannot be ordered
   inside itself, and a plan with a resting stop does not get the better half.
6. **`--out` writes the page from Python rather than by shell redirect.**
   PowerShell's `>` adds a UTF-8 BOM on this host and the `check_encoding`
   pre-commit hook refuses the file. The flag writes with an explicit
   `encoding="utf-8", newline="\n"`, which also stops the line endings flipping.
7. **The bar window is widened backwards by five days**, not just forwards by the
   horizon. The prior-day and prior-cash-session candidates sit behind the
   signal, so a forward-only load would have returned no prior extremes at all.

## 9. What I did not do

- `capture.json` is written and deliberately not committed: `.gitignore:425`
  ignores `docs/signal-review/**/*.json`.
- I changed nothing in the pipeline. `mech_directive.py`, `geometry.py`, and
  `orchestrator.py` were read and cited, never edited.
- I did not touch `signal_outcomes.py` beyond the prefactor at `1b986ea5`, which
  moves three helpers and changes no behaviour.
- I did not re-race any target. Every verdict on this page comes from
  `score_constructed`, so a disagreement between `capture.md` and `scores.md` on
  a target verdict would be a defect rather than a difference of method.
- Live tracker behaviour, including the ten unexplained disagreements the scorer
  leg found, is out of scope here and I have left it where that leg put it.
