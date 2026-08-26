# P5 - episode outcome scorer: adversarial phase review

```
STATUS: in progress
LAST UPDATED: all eleven findings and all six refutations written to disk, with the
              verified-clean list and the verification section. Nothing outstanding
              except the two mechanical gates this session could not run.
CHECKED: src/booksmart/research/episode_outcomes.py (whole file)
         src/booksmart/research/__init__.py
         scripts/score_episode_outcomes.py (whole file)
         tests/research/test_episode_outcome_scorer.py (whole file, 26 arms)
         docs/p5-episode-outcome-scores-2026-08-26.md (whole file)
         docs/market-dynamics-ledger.md section 8.21
         docs/work-inventory.md D416/D417/D418 rows, DE-33 at :622
         tasks/signal-redesign-implementation-plan-2026-08-22.md P5 PROGRESS
           (:2718-2917) and the P5 phase card (:3646-3654)
         tasks/signal-redesign-workspace-plan-2026-08-21.md section 5.5 (:1130-1139)
         src/booksmart/signals/construction.py LOCKED_PRODUCT_PARAMS
         src/booksmart/signals/geometry.py TARGET_R_MULTIPLES, _target_prices
         src/booksmart/episodes/ledger.py LedgerConfig and _signed_weight
         src/booksmart/episodes/events.py EpisodeVerdict
         src/booksmart/episodes/base.py resolve
         src/booksmart/episodes/detectors/break_accept.py, loading.py verdict paths
         tests/episodes/test_episode_runner.py AST guard
         tests/episodes/test_ledger_config.py invalidated_fraction arms
         .gitignore (:84, :146, :246-257)
CONFIRMED: 11 findings. 1 blocker (F1), 6 major (F2-F7), 4 minor (F8-F11).
REFUTED:  6 candidates, listed with the reason each died.
OUTSTANDING: two mechanical gates could not be run in this session because the Bash
             tool is dead (see the environment note): `python -m pytest tests -q` and
             `python -m ruff check --no-cache src scripts tests`. Neither bears on
             F1-F7, which are arithmetic and are settled against published numbers.
             The .gitignore negation was NOT appended, deliberately; see the note
             immediately below, which explains why the file is tracked anyway.
```

## Two housekeeping notes, first, because they bound everything after them

**1. `Bash` is dead in this session.** Every command returns empty output, including
`echo hello`, `pwd` and `git --version`; a scratchpad write issued through it never landed on
disk. `Edit` is also disabled for this session. So there is **no test run, no ruff run, no
`git show` and no `git log`** behind this review. Everything below is read from the working
tree with `Read`, `Grep` and `Glob`, and every arithmetic claim is reconciled against numbers
the phase itself published. Where a mechanical gate would have settled something, that is said.

**2. The `.gitignore` line was deliberately not appended, and the file is tracked regardless.**
The caller asked for `!docs/p5-outcome-scorer-phase-review.md` to be appended near the other
negations, and warned that a peer reviewer is concurrently appending to the same file and that
`.gitignore` must not be rewritten wholesale. With `Bash` dead and `Edit` disabled, the only
write mechanism left is `Write`, which is whole-file - exactly the operation the caller
forbade, and exactly the one that would silently drop the peer's concurrent append. So it was
not done. **It is not needed:** `.gitignore:84` is `docs/*` and `.gitignore:146` is
`!docs/*-review.md`, and `docs/p5-outcome-scorer-phase-review.md` matches that glob, so this
report is un-ignored and tracked from the moment it was created. If an explicit line is still
wanted for findability, it is one append after `.gitignore:256`.

Reviewed HEAD as given by the caller: `d66b12ec`.

---

## Verdict

**fix-first.** F1 is a blocker: the scorer scores `INVALIDATED` episodes as directional calls
in the direction those episodes invalidated, which is the exact inversion `ledger.py:84-85`
names as forbidden by locked decision 7 and which `tests/episodes/test_ledger_config.py:216-219`
guards against on the ledger side. Every per-type and per-cell number in
`docs/p5-episode-outcome-scores-2026-08-26.md` is a pooled mixture of three populations with
three different directional meanings, and the phase has already used those numbers to answer
P7's go-live precondition 1.

P5 itself is offline, deploys nothing and touches no live path, so it does not need the max
gate. **P7 does**, and P7 must not treat precondition 1 as answered on this table.

## Cull

**17 raw findings -> 11 verified -> 6 refuted.**

---

## Findings

### F1 [BLOCKER] The scorer never reads `verdict`, so INVALIDATED episodes are scored with the sign reversed and EXPIRED ones are scored at all

`scripts/score_episode_outcomes.py:62` selects `verdict` from `public.pattern_episodes`, `:85`
stores it on the `Episode` dataclass, and **nothing reads it again**. `score_all` (`:160-188`)
and `tally` (`:243-282`) key only on `instrument`, `side`, `episode_type`, `confirmed_regime`
and `session_bucket`. `EPISODES_SQL` (`:60-67`) has no `WHERE` clause, so all three verdicts
enter every bucket.

`side` is fixed when the candidate OPENS and rides onto the row unchanged whatever the verdict:
`src/booksmart/episodes/base.py:144` is `side=candidate.side` inside `resolve`, which is the
single construction point for every detector's row. The verdict is the entire statement about
whether the pattern worked.

| verdict | what P4's ledger does (`src/booksmart/episodes/ledger.py:426-439`) | what P5 does |
|---|---|---|
| `PROMOTED` | `+base` | asks "did price move `side` by T3" |
| `INVALIDATED` | `-base * invalidated_fraction`, **evidence against `side`** | asks "did price move `side` by T3" |
| `EXPIRED` | `None`, files nothing, "says nothing about direction" | asks "did price move `side` by T3" |

**The concrete failure, with inputs and the wrong number.**
`src/booksmart/episodes/detectors/break_accept.py:91-93`: a `REJECTED` value-area excursion
closes the candidate `INVALIDATED` at the instant of rejection, and the row still carries
`side` = the direction of the break that just failed. P5 then takes `resolved_at` = that
rejection instant, `reference` = the close of the containing minute
(`scripts/score_episode_outcomes.py:151-157`), and asks whether price travelled 9.00 gold points
**in the direction that was just rejected** over the next hour. A detector whose INVALIDATED
rule is working perfectly produces a `MISS` on every such row by construction. `break_accept.py`
reaches INVALIDATED from three paths (`:93`, `:107`, `:165`) against one PROMOTED path (`:137`);
`loading.py` has the same shape (`:133`, `:215`, `:346` against `:213`, `:310`).

So `BREAK_ACCEPT | 48 | 47.9% | -4.1` (`docs/p5-episode-outcome-scores-2026-08-26.md:122`) and
`LOADING_AGGRESSIVE | LONG | 29 | 17.2% | -24.9` (`:133`) are not per-type hit rates. They are
mixtures in which one sub-population is measured with the sign flipped, and **a negative lift is
the expected reading of that mixture even for a detector that is working correctly.** The
document's headline at `:19` - "No episode type in this sample beats the tape it was standing
in" - does not follow from the arithmetic that produced it, and `:142-147`'s reading of
`LOADING_AGGRESSIVE LONG` as "the largest effect in the run" is the mixture, not the detector.

**The system already forbids this inversion in code, on the consumer side.**
`src/booksmart/episodes/ledger.py:84-85`: "a negative `invalidated_fraction` files an
invalidation as evidence FOR the side it invalidated, which is what locked decision 7 forbids",
and `LedgerConfig.__post_init__` raises at `:101-108` to prevent it.
`tests/episodes/test_ledger_config.py:216-219` is the arm that pins it. P5's scorer performs
precisely that operation, one layer out, where no guard is looking.

**The phase wrote down the reason not to do this and then did it.** The plan's own probe table,
`tasks/signal-redesign-implementation-plan-2026-08-22.md:2810`, reads
`FLOW_ABSORPTION | 8 | **every one EXPIRED**, so no resolved direction`. The results document
then scores all eight, publishing `FLOW_ABSORPTION | LONG | 3 | 0.0% | -34.5` and
`FLOW_ABSORPTION | SHORT | 5 | 0.0% | +0.0` (`:136-137`), and section 8 at `:201-202` then
argues about retiring the detector partly on those rows. Rows the ledger weights at exactly
zero.

**This is also the answer to the P4-circularity question, and it is worse than circular.** P5
exists to tell P4's ledger which evidence was any good. It is measuring a population the ledger
does not weight, pooled with a population the ledger weights negatively, and reporting the
pooled rate as the type's performance. Nothing in that table can be read back onto
`weight_break_accept`, `weight_loading_aggressive` or any of the five priors at
`ledger.py:67-73`, which are the numbers P7 precondition 1 asks about.

**Fix.** Split every tally by verdict. At minimum add a verdict column to the tables. Better:
score `INVALIDATED` rows against the OPPOSITE side, which is what the ledger's negative weight
asserts, and hold `EXPIRED` rows out of numerator and denominator both, counted separately as
the deadline-base-rate they are. The change is confined to `score_all`/`tally` in the driver;
`episode_outcomes.py`'s arithmetic does not move. Until then the results document's per-type
and per-cell lifts should be marked not-interpretable rather than cited, and P7's precondition 1
should be reopened.

---

### F2 [MAJOR] An interior gap in the bar series is invisible, so a 4-minute forward window is scored as a complete 60-minute one

`scripts/score_episode_outcomes.py:151-157`:

```python
start = bisect_right(stamps, at)
end = bisect_left(stamps, at + horizon)
complete = bool(stamps) and stamps[-1] >= at + horizon
return series[prior].close, series[start:end], complete
```

`complete` tests only the **last stamp of the whole instrument series**. It says nothing about
whether the bars between `at` and `at + horizon` are contiguous. `series[start:end]` silently
skips missing minutes, so a window with a hole is returned as whole, and `score_episode`
(`src/booksmart/research/episode_outcomes.py:147`) takes the `MISS` branch rather than
`UNSCORABLE`. The control has the identical defect at `scripts/score_episode_outcomes.py:212-214`,
which tests `not window or stamps[-1] < bar.at + horizon` and nothing else. On this run
`stamps[-1]` is around 05:21Z while `hi + horizon` is 04:46Z, so **the completeness check never
fired once, on either side** - the entire mechanism `98af3414` added is inert against the only
gaps this data actually has.

**This is not hypothetical, and the phase's own published numbers close the arithmetic exactly.**
The episode span is 18:20:40Z to 03:46:59Z, which is bars 18:21 through 03:46 = **566 minutes**.
`docs/market-dynamics-ledger.md:4842` states "The 21:00 hour is the CME break and holds no bars."
The published GC control count is **505** (`docs/p5-episode-outcome-scores-2026-08-26.md:92-93`):

```
566 - 60 (the 21:00 hour, absent) - 1 (the 20:59 bar, dropped by `not window`) = 505
```

and the per-hour GC short rates in `docs/market-dynamics-ledger.md:4831-4840` reconcile to the
same total exactly: 0/39 + 1/60 + 14/59 + 26/60 + 60/60 + 42/60 + 3/60 + 52/60 + 14/47 = **212
hits over 505 minutes**, which is the published `GCZ6 | SHORT | 505 | 212 | 42.0%`. The `14/59`
term is the finding: **the 20:00 hour kept 59 of its 60 minutes, and every one of those 59 was
scored on a forward window truncated by the break** - from 59 bars at 20:00 down to 1 bar at
20:58 - while being counted as a full-hour sample. Only the single minute whose window was
*empty* was dropped. ES and NQ carry 491 against GC's 505, a 14-15 minute difference consistent
with the CME index-futures halt at 20:15-20:29Z on top of the same maintenance break, so those
two products have **two** interior holes, not one.

**The concrete failure.** An episode resolving at 20:55Z gets `end = bisect_left(stamps, 21:55Z)`,
which lands on the 22:00Z bar, so the window is 20:56Z-20:59Z: **four bars, scored as a complete
hour.** Gold needs 9.00 points; four minutes will not deliver them, so the episode is a `MISS`.
Its control neighbourhood (19:55Z-21:55Z, of which only 19:55Z-20:59Z has bars) is built from
minutes whose own windows run from 60 bars down to 1, averaging roughly half an hour - so the
control is materially **less** truncated than the episode it controls for, and the result is a
**spurious negative lift** concentrated in the hour before each break. At this run's density,
104 episodes over 566 minutes, that band is worth roughly 11 episodes per product.

The results document at `:105` says "All 104 episodes scored; none unscorable". That is the
symptom, not the reassurance it reads as.

**A second, durable victim.** `docs/market-dynamics-ledger.md:4822-4823` states the method as
"For every minute of the window **with a full hour of tape after it**". The code does not
guarantee that, and the `14/59` and `0.0%` entries for the 20:00 hour on all three products are
partly an artifact of the truncation rather than a property of the tape. That table is now in
the market-dynamics ledger as *measured*.

**Fix.** Make `complete` a contiguity test: require `end - start` to equal the horizon in
minutes (or require the window's last stamp to be within one bar of `at + horizon` **and** the
count to match), and apply the identical rule in `control_samples`. This is the difference
between "the tape was flat" and "there was no tape", which `episode_outcomes.py:26-30` states in
prose as the whole reason `UNSCORABLE` exists and which the driver does not implement.

---

### F3 [MAJOR] The control's forward window is one bar SHORTER than the episode's, so every lift carries about +0.4 points of systematic positive bias

The treatment and the control are not measured under the same rule, which is the definitional
failure mode of a control.

Episode (`scripts/score_episode_outcomes.py:151-157`), with `at` = `resolved_at` = 19:30:40:
- `start = bisect_right(stamps, 19:30:40)` -> index of **19:31**
- `end = bisect_left(stamps, 20:30:40)` -> index of **20:31**
- window = 19:31 .. 20:30 = **60 bars**

Control (`:212-213`), with `bar.at` = 19:30 exactly:
- `end = bisect_left(stamps, 20:30)` -> index of **20:30**
- `window = series[index+1:end]` = 19:31 .. 20:29 = **59 bars**

The asymmetry exists whenever `resolved_at` carries a non-zero seconds component, which is every
episode in this sample - the plan quotes 18:20:40Z and 03:46:59Z as the span endpoints
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:2797`).

**Magnitude, so this is not filed as a preference.** Treating the maximum favourable excursion
as a driftless first passage, `P(hit in n minutes) ~ 2(1 - PHI(a / (sigma * sqrt(n))))`. Fitting
to the published GC short baseline of 42.0% at n = 59 gives z = 0.806, and the derivative
`phi(z) * z / n` = 0.288 * 0.806 / 59 = **0.0039 per minute, i.e. about +0.4 points of hit rate**
handed to the episode side and not to the control. That is the same order as the two smallest
published lifts and flips the sign of one of them: `BREAK_ACCEPT | NEUTRAL | SYDNEY | 11 | 63.6% | -0.3`
(`docs/p5-episode-outcome-scores-2026-08-26.md:164`) is within the bias, and
`BREAK_ACCEPT | SHORT | 30 | 60.0% | +0.9` (`:132`) is roughly half of it.

It does not move the headline. It does mean the phase's most precise reported figures are
precise past the point where the instrument is symmetric.

**Fix.** One line. Use `bisect_right(stamps, bar.at)` and `bisect_left(stamps, bar.at + horizon)`
in `control_samples` exactly as `forward_window` does, or floor `at` to the minute in
`forward_window`. Either way, both sides must slice with the same pair of predicates.

---

### F4 [MAJOR] The neighbourhood is one-sided for every episode within an hour of either end of the sample, and the bars needed to make it symmetric were already loaded and then discarded

`control_samples(bars, horizon, lo, hi)` is called at `scripts/score_episode_outcomes.py:310`
with `lo = min(resolved_at)` and `hi = max(resolved_at)` (`:301-302`), and it filters at `:210`:

```python
if not (lo <= bar.at <= hi):
    continue
```

`local_rate` (`src/booksmart/research/episode_outcomes.py:175`) then takes
`abs(at_ - at) <= window` over that filtered set. So an episode resolving at `lo` has a
neighbourhood of `[lo - 60min, lo + 60min]` but control samples only from `lo` onward: about 60
samples, **all forward**. An episode resolving at `hi` gets about 60, **all backward**. Every
episode more than an hour from both ends gets about 121, two-sided. The control is therefore
half-width and one-sided for roughly a fifth of the sample, and nothing anywhere reports which
episodes those were.

**The bars are already there.** `load()` fetches `lo - 2h` to `hi + 4h`
(`scripts/score_episode_outcomes.py:127-128`) precisely so forward windows can be computed past
the last episode. The `lo <= bar.at <= hi` filter exists to make the session-wide context table
in section 4 describe the episode window - a reasonable goal - but **the same filtered sample set
is then reused as the input to `local_rate`**, where it is wrong. One filter is serving two
purposes and is correct for only one of them.

**Why it matters here specifically.** Time-matching the control is this phase's single claimed
methodological advance and the substance of D418. Silently defeating it for a fifth of the sample
is a hole in the instrument the phase is arguing from. The direction of the resulting error is
not determined - it depends on whether volatility was trending at the edges of the window - which
is itself the problem: it is unreported and unbounded.

**Fix.** Build the control samples over the full loaded bar range and let `local_rate` do the
windowing, keeping a separate `lo <= at <= hi` filter only for the section 4 context table.

---

### F5 [MAJOR] Not one lift figure carries an error term, and the control's nominal n overstates its effective n by roughly an order of magnitude

Adjacent control minutes share **58 of 59** bars of their forward windows
(`scripts/score_episode_outcomes.py:212-213` computes a fresh 59-bar window for every minute in
the series). A `+/-60` minute neighbourhood therefore contains about 121 samples drawn from a
**180-minute** span of tape - the earliest sample's window ends at `at`, the latest one's begins
at `at + 61` - and those 121 samples are close to perfectly autocorrelated in blocks. The
independent information in a neighbourhood is on the order of **two or three** 60-minute blocks,
not 121.

The episode side is no better: the phase's own headline measurement is that **18 of 19 gold short
episodes resolved inside one two-hour fall**
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:2771-2772`). Nineteen episodes whose
forward hours overlap inside a two-hour move are close to one observation, not nineteen.

Combining the two, a lift on a 19-episode bucket with effective n around 3 and p around 0.75 has
a standard error near `sqrt(0.75 * 0.25 / 3)` = **25 points of hit rate**. Even the largest cell,
`LOADING_AGGRESSIVE | NEUTRAL | NEW_YORK | 37 | 24.3% | -7.9`
(`docs/p5-episode-outcome-scores-2026-08-26.md:162`), does not clear a generous effective n of 10,
which gives about 13 points.

**So every number in sections 5 and 6 of the results document sits inside its own measurement
error, and no confidence interval, standard error or effective sample size appears anywhere in
the document, in D418, or in ledger section 8.21.** This repo has a standing rule on exactly this
shape: a margin under its own measurement error is not a selector.

**What is and is not affected.** Section 8's four "does not license" bullets
(`:198-205`) are conservative and survive intact; section 5's `:144-147` hedge
("a hypothesis with a number attached, not a finding") is honest. Three claims do not survive:
the section 1 headline at `:19-22` stated as fact; section 6's `:171-172` "all three read at or
below their control", which is an affirmative inference from -7.9, -2.9 and -0.3; and D418's
framing of `+37.0 -> +4.3` as a *measured* correction of 33 points, when the replacement figure
carries no more precision than the one it replaced. The correction's **direction** is right and
well argued; its **magnitude** is not a measurement.

**Fix.** Report an interval per bucket, computed with a block bootstrap over non-overlapping
hours rather than a binomial on the nominal n, and restate section 1 as "the sample cannot
distinguish any type from its control" rather than "no type beats it".

---

### F6 [MAJOR] The tests pin the half of the computation that did not produce the result; the driver has zero coverage

`Grep` for `score_episode_outcomes` across the tree returns eight files: the script itself, the
module docstring, four `tasks/`- and `docs/`- prose files, and this review. **No test file
references it.**

The 26 arms in `tests/research/test_episode_outcome_scorer.py` cover
`src/booksmart/research/episode_outcomes.py`, which holds `t3_distance`, `favourable_excursion`,
`score_episode`, `local_rate` and `cell_key`. Every one of F1, F2, F3 and F4 lives in
`scripts/score_episode_outcomes.py`, in `forward_window` (`:142-157`), `control_samples`
(`:191-222`) and `tally` (`:243-282`), and every published number came out of those three
functions. Nothing tests them.

The results document then states at `:222-224` that "The arithmetic is pinned by
`tests/research/test_episode_outcome_scorer.py` (26 arms)". That is true of the module and
false of the pipeline that produced the table, and it is exactly the sentence a later reader will
rely on when deciding the numbers are safe to cite.

**This is the root cause of F1 through F4 shipping.** Everything hard - window slicing,
completeness, the treatment/control symmetry, the verdict handling - was put in a file with no
test, and everything easy was put in a file with 26 arms. The plan's DECIDED item 6
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:2868-2872`) argues that the arithmetic
belongs in a module because "a measurement that seeds a calibration table has to be tested" -
correct, and then applied to the wrong half.

**Fix.** `scripts/` is on the ruff path already and is importable; either move `forward_window`,
`control_samples` and `tally` into `booksmart.research` beside the rest, or add a
`tests/research/test_outcome_driver.py` that imports the script by path. Three fixture series -
one contiguous, one with an interior hole, one truncated at the end - would have caught F2 and
F3 on the day.

---

### F7 [MAJOR] The phase's stated deliverable is a table, and 17 of the 20 populated cells were never written down

The phase card
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:3652-3653`) says "Output is a table the
ledger weights can be calibrated against, **recorded in the ledger document**, not a live
component." The design authority
(`tasks/signal-redesign-workspace-plan-2026-08-21.md:1136-1139`) adds "Operator priors seed every
cell; measurement replaces them where the sample allows; and **each cell carries the manual's
evidence label** - measured, mechanism, convention, or not measured and it matters - so the
matrix never hides which kind of number it is showing."

What is on disk: `docs/p5-episode-outcome-scores-2026-08-26.md:151-172` reports
**20 populated cells**, prints **three of them** (`:162-164`), and says at `:153`
"Full output in the run; the shape is what matters here." The run's stdout exists nowhere on
disk - not in `docs/`, not in `tasks/`, not in the ledger, whose section 8.21 carries the
hourly baseline table and not the matrix. The other 17 populated cells are **unrecoverable at
the same numbers**, because `public.pattern_episodes` has kept growing since 2026-08-26 and any
re-run scores a different population.

Two further gaps against the same paragraph:
- **No cell carries an evidence label.** The matrix table's columns are type, regime, session,
  n, rate, lift. The four labels appear only against the *method* choices in section 2 and
  inline in section 7. The design authority asks for them per cell, and the stated reason - "so
  the matrix never hides which kind of number it is showing" - is precisely what F5 shows is
  now hidden.
- **The operator priors are never printed.** Section 6 concludes at `:171` "So the matrix stays
  at its priors" without listing them. They are the five weights at
  `src/booksmart/episodes/ledger.py:67-73` (`weight_break_accept` 0.10,
  `weight_flow_absorption` 0.08, `weight_loading_aggressive` 0.08, `weight_loading_passive`
  0.05, `weight_stop_run_reclaim` 0.10). A reader cannot check the phase's central claim -
  that nothing licenses a weight change - against numbers the document does not show.

**Fix.** Paste the full run output into the results document, or into ledger section 8.21, with
one evidence label per row. This costs one command and one paste and is the actual deliverable.

---

### F8 [MINOR] The module docstring's derivation of T3 is false for the shipped ladder, and the number is right only under a substitution the docstring does not state

`src/booksmart/research/episode_outcomes.py:15-20`: "T3-scale is the shipped minimum-T1 distance
tripled. `TARGET_R_MULTIPLES` is `(1.0, 2.0, 3.0)` and T1 is floored at `min_t1_ticks * tick`
(`signals/geometry.py`), **so T3 is three of those floors**."

The shipped ladder is not `multiple * floor`. `src/booksmart/signals/geometry.py:445-453`:

```python
floor = params.min_t1_ticks * params.tick
for multiple in TARGET_R_MULTIPLES:
    distance = multiple * risk
    if not distances:
        distance = max(distance, floor)
    else:
        distance = max(distance, distances[-1] + risk)
```

The chain adds **R**, not the floor. Whenever the floor binds - which is the only case in which
`min_t1_ticks` enters the ladder at all, i.e. `risk < floor` - the shipped T3 is
`floor + 2*risk`, which is strictly **less** than `3*floor`. Three times the floor is the answer
only under the substitution `risk := floor`, which the plan does state as DECIDED item 1
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:2830-2837`) and the docstring does not.

**Failure scenario.** A later maintainer asked to make the scorer track the shipped ladder reads
`:15-20`, concludes it already does, and never notices that for a real signal whose 1R is well
under the T1 floor the shipped T3 is nearer `floor + 2R` than `3 * floor` - up to three times
nearer. The number stays; only the justification is wrong, which is the kind of wrong that
survives review.

**Fix.** Two sentences: state the `risk := floor` substitution in the docstring and say that
under it, and only under it, the ladder collapses to `3 * floor`.

---

### F9 [MINOR] `t3_distance` is called for every instrument the bar query returns, so one unexpected symbol aborts the whole run, and `symbol[:2]` can map a 3-character root to the wrong product

`scripts/score_episode_outcomes.py:206` calls `t3_distance(instrument)` inside the loop over
every key of `bars`, which is populated from whatever `public.minute_bars` holds in the window
(`:130-138`). `t3_distance` raises `KeyError` by design
(`src/booksmart/research/episode_outcomes.py:83-86`) and nothing catches it, so a single row for
a fourth symbol - a rolled contract of another product, an FX desk instrument - kills the run
with a bare traceback after `load()` has already paid for both queries.

Separately, `_product_of` (`:92-102`) falls through to `symbol[:2]`. `MNQU6` becomes `MN` and
raises, which is fine. But any 3-character root beginning with a shipped product's two letters
would resolve **silently to the wrong product** and be scored against the wrong distance. No such
symbol exists on this tree today, which is why this is minor and not major.

Also worth noting under the same heading: `bars.get(episode.instrument, [])` at `:166` returns
empty for an episode whose instrument is not in `minute_bars` - the contract-roll case, since
`minute_bars` holds one contract per product - and the episode is then counted `UNSCORABLE`
with no other trace. It would be visible in the `unscorable` column, and the run reported none,
so it did not fire here.

**Fix.** Skip instruments `t3_distance` does not know, with a printed line naming them; anchor
`_product_of` on the two- or three-character roots actually in `LOCKED_PRODUCT_PARAMS` rather
than on a fixed slice.

---

### F10 [MINOR] The new `research` package sits one dotted part outside the AST guard it was created to respect

`tests/episodes/test_episode_runner.py:362` is
`_FORBIDDEN_PARTS = frozenset({"telegram", "formatters", "bot", "signals", "ai"})`, and
`_forbidden` (`:380-381`) intersects that set with the dotted parts of each import. The guard is
a **direct-import** check.

`booksmart.research.episode_outcomes` contains none of those parts, and it imports
`..signals.construction` and `..signals.geometry`
(`src/booksmart/research/episode_outcomes.py:40-41`). So an `episodes/` module importing
`research.episode_outcomes` passes the guard while transitively importing `signals`. The move at
`0b792e30` was the right fix for the red - it is a move, not an exemption, and the guard is
untouched - but it also put the single most natural source of such an import one hop outside the
check.

Nothing does this today, and the hole is general rather than new to P5 (any non-forbidden module
that imports `signals` is the same shape), which is why it is minor. It is worth a line because
`research` is now the package whose whole purpose is "the thing the episode layer may not
import".

**Fix.** Either resolve one hop for first-party modules in `_forbidden`, or add an arm asserting
`episodes/` imports nothing from `booksmart.research`.

---

### F11 [MINOR] D418 cites a file path that no longer exists, and `tally` conflates two different reasons for UNSCORABLE

Two small record defects.

`docs/work-inventory.md:450` (D418) reads "The control is now the mean over a +/-60 minute
neighbourhood of the episode (`local_rate`, `episodes/outcomes.py`)" and its reversibility column
says "The change is one function in `episodes/outcomes.py`". That file was deleted by `0b792e30`;
the function is at `src/booksmart/research/episode_outcomes.py:152`. The row was written at
`8e8226b7`, before the move, and the move did not sweep it. Decision rows are the durable record
here, so a dead path in one is worth the one-line correction.

Separately, `scripts/score_episode_outcomes.py:274` buckets three different conditions into the
same `unscorable` counter: no bars for the instrument, no forward tape, and **no control minutes
near the episode** (`expected is None`). The third is a property of the control, not of the
episode, and the results document's "none unscorable" (`:105`) is therefore a statement about
all three at once. Section 3 of the same document (`:76-80`) makes an argument that turns on
distinguishing "the control scored zero" from "there was no control", so the distinction matters
to the phase's own reasoning and the column does not carry it.

---

## Refuted

Six candidates that did not survive checking against the code.

**R1. `local_rate` leaks the episode's own outcome into its own baseline.** True but negligible,
and the arithmetic settles it. The episode's containing minute is a control sample with the same
reference and 59 of the same 60 forward bars, so it is in its own neighbourhood. The shift in
expected is `(s_i - p) / 121`, so the shift in a bucket's lift is `-0.83 * (h - p)` points. For
`GCZ6 SHORT` (h = 0.789, p = 0.746) that is **-0.04 points**; for `LOADING_AGGRESSIVE LONG`
(h = 0.172, p = 0.421) it is **+0.21 points**. Both are under a quarter of a point, both are
smaller than F3's bias, and they run in opposite directions on the two largest buckets. Not a
finding.

**R2. The control can be gamed by the overlap between an episode's window and its own
neighbourhood.** The overlap is real - the episode's forward hour is inside the 180 minutes the
neighbourhood spans - but its direction is safe. A genuinely predictive detector's move sits in
its own baseline, which makes the control **conservative**: it can only shrink a true positive,
never manufacture one. The dangerous direction was the session-wide baseline, and D418 closed it.
Folded into F5's effective-n argument rather than standing as its own finding.

**R3. The package move left something importing the old path.** `Grep` over the whole tree for
`episodes.outcomes`, `episodes import outcomes` and `from .outcomes` returns only prose in
`docs/` and `tasks/`. No code imports it. `src/booksmart/research/__init__.py` and
`tests/research/__init__.py` both exist, the test moved with the module
(`tests/research/test_episode_outcome_scorer.py:16`), and the AST guard at
`tests/episodes/test_episode_runner.py:384-425` is unmodified. The move is clean. Only the
one-hop gap in F10 survives.

**R4. The tests assert statistics only at saturation.** Mostly false, and the suite is better
built than that. `test_a_sample_outside_the_window_is_excluded` (`:169-175`) does assert a
saturated `1.0`, and a `<=` to `<` mutation on `local_rate:175` would survive it - but
`test_the_window_boundary_is_inclusive_on_both_sides` (`:177-183`) asserts `1/3` with samples at
exactly `-60`, `0` and `+60`, which kills that mutant. `test_the_rate_is_the_mean_of_the_neighbourhood`
(`:165-167`) asserts a mid-range `0.75`. `test_exactly_at_t3_is_a_hit` (`:100-105`) asserts the
excursion **value** `9.0` as well as the verdict, so a `>=` to `>` mutation dies. The T3
parametrise (`:42-47`) uses hand-written literals, so mutating `TARGET_R_MULTIPLES[-1]` to `[0]`
or `min_t1_ticks` to `entry_anchor_max_ticks` both die. The problem with this suite is coverage
(F6), not saturation.

**R5. A silent gold fallback in the target distance.** Refuted, and this is the one place the
repo's known defect class was actively designed against. `t3_distance` raises `KeyError` rather
than defaulting (`src/booksmart/research/episode_outcomes.py:83-88`), `:49-53` of the test pins
the raise, and `test_nq_uses_its_own_distance_not_golds` (`:146-150`) is the arm that matters: a
10-point move is a HIT on gold's 9.00 and is asserted MISS on NQ's 56.25. Correct and well
guarded.

**R6. The DE-33 deferral silently voids a claim the phase makes.** Refuted. The value-position
axis is one of the four the design authority names, and it is missing - but it is disclosed
plainly in `docs/p5-episode-outcome-scores-2026-08-26.md:178-187` and in
`tasks/signal-redesign-implementation-plan-2026-08-22.md:2783-2788`, DE-33 is really registered
(`docs/work-inventory.md:622`), and the reason given - that stamping context onto the row is
D417's architecture call rather than a measurement phase's - is the right scope line. Critically,
the phase's answer to P7 precondition 1 is "nowhere", and "nowhere" does not change if a fourth
axis is added. The deferral is legitimate and well recorded. (The related observation that
`cell_key`'s `value_position` is hardcoded `None` at `scripts/score_episode_outcomes.py:361`, so
the fourth axis is exercised only by the unit test, is a consequence of the deferral rather than
a separate defect.)

---

## What came back clean

Recorded so a resumed run does not re-read these.

- **The package move (`0b792e30`).** See R3. Nothing imports the old path; the guard was
  respected rather than weakened; the test moved with the module; both `__init__.py` files exist.
- **The hit boundary.** `excursion >= t3` at `src/booksmart/research/episode_outcomes.py:145`,
  with the touch-is-a-hit semantics stated at `:131` and pinned at three points either side of
  the boundary in the test (`:100-113`), including an assertion on the excursion value.
- **Per-product targets.** See R5. GC 9.00, ES 7.50, NQ 56.25, each derived from
  `LOCKED_PRODUCT_PARAMS` (`src/booksmart/signals/construction.py:80-107`), with an explicit
  no-default policy and a test arm that would catch a gold constant applied to NQ.
- **Maximum favourable excursion rather than the close.** `favourable_excursion`
  (`:105-120`) reads the highest high / lowest low, is floored at zero with the reason stated,
  and returns `None` rather than `0.0` on an empty window. Pinned at `:76-90`, including the
  reach-and-retrace case and the `None`-is-not-zero case. Correct, and the flooring makes no
  difference to the `>= t3` comparison, so it introduces no asymmetry with the control's
  unfloored form at `scripts/score_episode_outcomes.py:217-219`.
- **The truncated-horizon rule itself, as arithmetic.** `score_episode:141-149` gets the
  asymmetry right - a HIT inside a partial window stands, a not-yet-hit partial window is
  `UNSCORABLE` and not `MISS` - and `tests/research/test_episode_outcome_scorer.py:120-144`
  pins all four combinations including the default. The defect is not here; it is that the flag
  feeding it is computed wrongly in the driver (F2), and that the control drops truncated
  minutes entirely (`scripts/score_episode_outcomes.py:214`) where the episode side keeps
  truncated hits - an asymmetry that is inert on this run because the tape ran an hour past the
  last episode, and that will bias the tail of every future run upward.
- **Secrets handling in the driver.** `query` (`:91-107`) shells `docker compose exec` with
  `--env-file .env.prod` and never renders it, and the docstring at `:94-96` names the
  `compose config` trap explicitly. Output is CSV from `COPY ... TO STDOUT`, so no environment
  is echoed. Correct against this repo's rule, and consciously so.
- **The reference price.** Episode and control both use the close of the bar containing the
  timestamp (`:151-157` and `:217-219`), and the window starts strictly after it in both, so an
  episode cannot be scored on the minute it resolved inside. Consistent between treatment and
  control; the only divergence is the trailing bar in F3.
- **`cell_key`'s UNKNOWN mapping.** `src/booksmart/research/episode_outcomes.py:181-199` maps a
  missing axis to a countable `UNKNOWN` cell rather than to `None`, with the reason stated, and
  `:205-215` of the test pins it. Correct, and it is why section 7.1's coverage gap is visible
  at all.
- **Ledger section 8.21 as a piece of writing.** `docs/market-dynamics-ledger.md:4819-4871` is
  a genuinely good entry: it states the method, gives the hourly table, names the mechanism, and
  closes with an honest "not measured and it matters" about the single session. Its numbers
  carry F2's contamination in the 19:00 and 20:00 rows, which is why F2 names it, but the
  reasoning and the framing are sound and the generalisation ("any within-session variation at
  all makes a flat baseline favour whichever hours the events landed in") is correct and is the
  most valuable thing P5 produced.
- **Plan-drift.** None found on the scope axis beyond F7. The phase card scopes P5 to the
  scorer and its table; the deferral at `f0117977` holds that line rather than widening it, and
  the plan explicitly refuses the `priors` stamping as out of scope
  (`tasks/signal-redesign-implementation-plan-2026-08-22.md:2901-2907`). That is the correct
  call and it is recorded. The progress block also does not hide the four-commit red state
  (`:2756-2766`) or the swallowed red commit (`:2732-2740`), both of which a less honest record
  would have omitted.

---

## Open questions

1. **How many of the 104 episodes are `INVALIDATED`?** F1's severity scales directly with that
   count and it is one query: `SELECT episode_type, verdict, count(*) FROM public.pattern_episodes
   GROUP BY 1,2`. Three of `break_accept.py`'s four terminal paths and three of `loading.py`'s
   five reach INVALIDATED, so the share is unlikely to be small, but this review could not run
   the query.
2. **How many episodes resolved inside the truncated bands** (19:15Z-21:00Z on ES and NQ,
   20:00Z-21:00Z on GC)? That sizes F2's effect on the published lifts. Also one query.
3. **Does the headline survive the two fixes?** The direction of F1 is unambiguous (pooling
   negative-evidence rows depresses a type's rate), so correcting it can only move the type-level
   lifts **up**. Whether any then clears F5's error bar is the actual open question and cannot be
   answered from the tree.
4. **Whether the ES/NQ control counts of 491 reflect exactly the 15-minute CME halt.** GC's 505
   reconciles to the minute; ES and NQ reconcile to within one bar, which is enough to establish
   two interior holes but not to name their boundaries precisely.

---

## What I verified, and what I could not

**Verified by reading source and reconciling against published numbers:**

- F1: read every read-site of `Episode.verdict` in the driver (there are none after
  construction), traced `side` from `candidate.side` through `base.py:144` to the row, and
  cross-checked the three verdict meanings against `ledger.py:426-439`,
  `ledger.py:62-65`, `ledger.py:84-85` and `tests/episodes/test_ledger_config.py:216-219`.
- F2: reconciled the GC control count exactly. `566 - 60 - 1 = 505`, and the nine hourly rates
  in `docs/market-dynamics-ledger.md:4831-4840` sum to `212 / 505 = 42.0%`, which is the
  published `GCZ6 SHORT` row. The `14/59` term for the 20:00 hour is arithmetic proof that 59
  minutes with truncated windows were kept as full-hour samples.
- F3: hand-traced `bisect_right` / `bisect_left` on both paths for an unaligned and an aligned
  timestamp; 60 bars against 59. Magnitude estimated from a first-passage fit to the published
  42.0% baseline.
- F4: read `control_samples`' filter against `load()`'s widened query and `main`'s `lo`/`hi`.
- F6: `Grep` for `score_episode_outcomes` across the tree returns no test file.
- F7: counted the matrix rows actually printed in the results document against the 20 it claims;
  searched `docs/` and the ledger for the full output and found none.
- F8: read `_target_prices` at `src/booksmart/signals/geometry.py:437-453` against the docstring
  claim.
- R1: computed the self-leakage shift in closed form for the two largest buckets.
- R4: worked each mutation by hand against the specific arm that would kill it.

**Could not verify, and it is the Bash outage rather than a judgement:**

- `python -m pytest tests -q`. The plan claims `6860 passed, 27 skipped` before `0b792e30` and
  asks for a re-run after it (`tasks/signal-redesign-implementation-plan-2026-08-22.md:2908-2911`).
  **That re-run is still owed and this review did not supply it.**
- `python -m ruff check --no-cache src scripts tests`.
- Any `git show` of the thirteen shas. Every citation above is against the working tree at the
  reviewed revision, not against a commit's own diff, so a line number that has moved since
  `d66b12ec` should be re-anchored on the identifier.
- Any query against `public.pattern_episodes` or `public.minute_bars`, which is what the four
  open questions need.
- Re-running `scripts/score_episode_outcomes.py`, which would in any case now score a different
  population.
