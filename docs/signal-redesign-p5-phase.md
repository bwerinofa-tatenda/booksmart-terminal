# P5 phase review - episode outcome scorer

```
STATUS: complete
LAST UPDATED: all findings written, both axes, refuted list written, verdict set.
CHECKED: src/booksmart/research/episode_outcomes.py (whole file),
         src/booksmart/research/__init__.py (clean),
         scripts/score_episode_outcomes.py (whole file),
         tests/research/test_episode_outcome_scorer.py (whole file, 26 arms),
         tests/scripts/test_score_episode_outcomes.py (whole file, 14 arms),
         docs/p5-episode-outcome-scores-2026-08-26.md (whole file),
         signals/construction.py LOCKED_PRODUCT_PARAMS,
         signals/geometry.py _target_prices + TARGET_R_MULTIPLES,
         feeds/bars/repository.py MinuteBarModel (PK and stamp convention),
         pyproject.toml ruff select + requires-python,
         workspace plan 5.5, implementation plan 3576-3805 and 3927-3976.
         CLEAN and re-verified as holding: the F1 closure (verdict split), the
         F3 closure (both window ends on bisect_right, on-stamp arm is
         load-bearing), the T3 arithmetic for all three products, the hit
         boundary at exactly T3, the UNSCORABLE/MISS split inside score_episode,
         the reference-price / window overlap (no double count), and the
         research package boundary.
CONFIRMED: 1 blocker, 6 major, 7 minor. See the findings below.
OUTSTANDING: nothing unreviewed in scope. NOT verified by execution: no test,
             ruff or git command could be run this session (Bash tool dead).
```

**Reviewed commit:** `f316e82f` (HEAD on `main` at dispatch)

**Scope:**

- `src/booksmart/research/episode_outcomes.py`
- `src/booksmart/research/__init__.py`
- `tests/research/test_episode_outcome_scorer.py`
- `scripts/score_episode_outcomes.py`
- `docs/p5-episode-outcome-scores-2026-08-26.md`

**Verdict: NEEDS-FIXES.**

One blocker, and it is not in the code: `docs/p5-episode-outcome-scores-2026-08-26.md`
states as measured a set of numbers produced by the driver **before** F1 to F4
were fixed, and carries no notice saying so. Two of its sentences are now known
to be artifacts of the F2 defect. That document is what P7 precondition 1 rests
on.

**None of this blocks tonight's deploy.** Nothing under `src/` imports
`booksmart.research` (grep for `from booksmart.research`, `from ..research` and
`episode_outcomes` across `src/` returns exactly one hit, and it is the module's
own docstring). The scorer ships in the image and is never invoked by it.

**Findings by severity:** 1 blocker, 6 major, 7 minor.

**Cull: 24 raw candidates -> 14 verified -> 10 refuted.** The refuted list is
section 4 and is deliberately detailed, because four of the ten are hypotheses a
next session would otherwise re-open.

## 0. Tooling constraint (recorded up front, it bounds everything below)

The `Bash` tool in this review session returns empty output for every command,
including a bare `echo hello` and `ls`. Verified four times, with and without
the sandbox disabled, and by redirecting output to a scratchpad file which was
then not created. So in this run I could **not**:

- run `PYTHONPATH=src python -m pytest tests/research -q`
- run `python -m ruff check --no-cache src/booksmart/research scripts/score_episode_outcomes.py`
- run any `git` command, including confirming the working tree equals `f316e82f`

Everything below is static reading through `Read`/`Grep`. Mutation claims are
described precisely rather than executed; each names the exact edit and the
exact arm, so they can be run in one pass. This is the same constraint both
earlier legs recorded at `d66b12ec` (implementation plan `:3577-3582`). Treat
each finding as a hypothesis with a citation. Line numbers are against the
working tree as read; anchor on the identifier named in each finding.

---

## 1. Axis 1 - defects

### [BLOCKER] P5-5. `docs/p5-episode-outcome-scores-2026-08-26.md:4` - every published number was produced by the driver before F1 to F4 were fixed, and the document says nothing about it

The document's own provenance line reads:

> **Instrument:** `scripts/score_episode_outcomes.py` at `f27f7e52`

`f27f7e52` is the commit that switched the driver onto `local_rate`. The fix
batch that closed F1 (verdict pooling, a blocker), F2 (`_window_complete`),
F3 (control measured under a different interval rule) and F4 (unpadded
neighbourhood) is `b42eb1ca` red then `3d7b9d98` green, and lands **after**
`5116cc5b`, the commit that wrote this document. Nothing has amended the
document since. I read all 225 lines: there is no banner, no strikethrough, no
"superseded", no reference to F1 to F4 anywhere in it.

So the tables in sections 5 and 6, and the headline in section 1, are the output
of code carrying a known blocker and three known majors. The correction exists
only in `tasks/signal-redesign-implementation-plan-2026-08-22.md:3603-3608`
("P7 must not treat precondition 1 as answered on that table"), which is a plan
file, not the artifact anyone reads for the numbers.

**Two sentences in the document are now specifically known to be false**, and
they are false in a way the document presents as measured fact:

1. `:37`, the method table - "Zero episodes in this run were affected: the tape
   runs an hour past the last one."
2. `:105` - "All 104 episodes scored; none unscorable."

Both are consequences of the pre-fix completeness rule, which tested the last
stamp of the whole series rather than the window. The project's own test file
says so in as many words at
`tests/scripts/test_score_episode_outcomes.py:164-166`: *"The completeness check
the phase added tests the last stamp of the whole series, so on this data it
never fired once on either side and the mechanism is inert against the only gaps
the tape has."* A mechanism that never fired cannot be evidence that nothing
needed it. Under the fixed rule, every episode whose forward hour straddles an
interior hole becomes UNSCORABLE, and `_window_complete`'s own docstring
(`scripts/score_episode_outcomes.py:165-170`) says interior holes are "the tape
the published run scored".

**Direction, which is what makes this a blocker rather than a caveat.** The F1
pooling defect merges PROMOTED, INVALIDATED and EXPIRED rows into one bucket.
An INVALIDATED row is a candidate a rule refused, scored on the side it opened
on, so its expected contribution is *below* baseline. Pooling therefore drags
measured lift **down**, which is the direction that makes the headline "no
episode type in this sample beats the tape it was standing in" easier to reach.
The headline is favoured by the defect. That is the failure mode this review was
dispatched to look for.

**Fix.** Three parts, and the third is not mine to take:

1. Put a dated notice at the top of the results document naming `f27f7e52`, the
   four findings, and the direction of each bias. One paragraph. This is the
   cheap part and it closes the "artifact exists only in a plan file" exposure.
2. Re-run at `f316e82f` and publish the new tables as a second dated document,
   keeping this one as the record of what was published.
3. Whether the headline and D418's magnitude survive is a published
   measurement's interpretation, which is text a human reads. The plan already
   routes that to the operator at `:3751-3754`. Read P5-6 below before doing so:
   the arithmetic says the conclusion survives, for a different reason than the
   document gives.

Note the plan's own caveat at `:3755-3758`: `public.pattern_episodes` has kept
growing, so a re-run scores a different population and cannot reproduce these
numbers. That is an argument for the notice in step 1, not against it.

---

### [major] P5-1. `scripts/score_episode_outcomes.py:180` - the control's completeness rule is exactly one bar laxer than the episodes', and every control minute sits on the boundary where the two differ. F2's closure is partial

`_window_complete`'s third clause is

```python
reaches_horizon = last + BAR >= at + horizon
```

The `+ BAR` slack is there because an episode resolves *between* stamps: with
`at = T+00:30` and a 60 minute horizon, the last stamp the window should hold is
`T+60`, which is 30 seconds short of `at + horizon`, so a bare
`last >= at + horizon` would reject every complete window. Correct for episodes.
Wrong for controls, because **a control minute sits exactly on a stamp**
(`control_samples:280` passes `bar.at`), and at `s = 0` the slack is worth one
whole bar.

**Failure scenario, one bar of tape missing.** Bars present at `T+1 .. T+59`;
the bar stamped `T+60` is missing; bars resume at `T+61`.

- Control minute at `T`: `window = series[index+1 : bisect_right(stamps, T+60)]`
  = bars `T+1..T+59`. `contiguous` True. `starts_immediately` True
  (`T+1 - T == BAR`). `reaches_horizon` = `T+59 + 1min >= T+60` -> **True**.
  Admitted and scored, with a sixtieth of its window absent.
- The identical shape on an episode at `T+00:30`: `reaches_horizon` =
  `T+60 >= T+60:30` -> **False**. Correctly UNSCORABLE.

`bisect_right(stamps, at + horizon)` deliberately includes the stamp equal to
`at + horizon`, so `T+60` is a bar the code intends to be in the window. The
docstring at `:172-173` claims the rule catches the case where "no whole bar is
missing off the end", and here a whole bar is missing off the end.

**Bias direction.** The admitted control minute has one fewer minute in which to
reach T3, so it hits slightly less often than it should. Control rate down, lift
up.

**This is the class F3 was about and it survives F3's fix.** F3 corrected the
*index arithmetic* of the interval (`bisect_left` -> `bisect_right`, both ends);
this is the *completeness predicate* over that interval, and it was never
brought into line.

**No arm covers it.** `test_the_control_skips_a_minute_whose_window_has_an_interior_hole`
(`tests/scripts/test_score_episode_outcomes.py:163`) puts the hole at minutes
40-49, which `contiguous` catches. No arm puts the hole at the **final** stamp
of the window, which is the only position where `reaches_horizon` decides.

**Fix.** Count bars instead of comparing a slack-adjusted stamp:

```python
expected = int((at + horizon - first) / BAR) + 1
return contiguous and starts_immediately and len(window) == expected
```

`at = T` wants 60 and gets 59 -> incomplete. `at = T+00:30` wants
`int(59.5) + 1 = 60` and gets 60 -> complete. The two sides then agree at every
`s` including `s = 0`. Add an arm placing the hole at the last stamp of the
window and asserting the control minute at `T` is dropped; that arm is what the
current suite has no equivalent of.

---

### [major] P5-2. `src/booksmart/research/episode_outcomes.py:145-149` with `scripts/score_episode_outcomes.py:279-281` - truncated-window episodes are selected on their own outcome; truncated control minutes are not

`score_episode` tests the target **before** it tests `window_complete`:

```python
if excursion >= t3:
    return EpisodeScore(excursion, t3, OutcomeVerdict.HIT)
if not window_complete:
    return EpisodeScore(excursion, t3, OutcomeVerdict.UNSCORABLE)
```

so an episode with an incomplete window enters the tables **if and only if it
already hit**. `control_samples` does the opposite - it drops an incomplete
minute before it ever computes the excursion:

```python
window = control_window(series, stamps, index, horizon)
if not _window_complete(window, bar.at, horizon):
    continue
```

so a control minute that hit inside a truncated window is discarded.

The per-episode verdict is defensible on its own terms and the docstring argues
it well: nothing the missing tail could contain takes a touch back. As a **rate**
it is right-censoring. The scored episode population is
`{complete windows} union {incomplete windows that hit early}`, and the second
set has a hit rate of 1.0 by construction. The control population has no such
set. Each such episode adds `1` to `hits` and its own `local_rate` to `expected`,
so it adds `(1 - p)` to the lift numerator where `p` is its own baseline.

**Failure scenario.** Gold, T3 = 9 points, 60 minute horizon. Episode A resolves
at 14:00 and gold falls 9 points by 14:12; the tape then has a hole from 14:20
to 14:55. `_window_complete` is False, the excursion already exceeds T3, so A is
a HIT with `expected` around 0.35. Episode B resolves at 14:05 into the same
hole having moved 4 points: UNSCORABLE, dropped. The bucket reads 1/1 = 100%
against a 35% baseline, +65 points of lift, out of two episodes of which one was
censored out precisely for not having hit yet.

This is not confined to the tape edge. `_window_complete`'s docstring
(`:165-170`) says interior holes are the tape the published run scored, so every
hole-straddling episode in the sample is exposed.

**Fix.** Make the two rules identical, in the direction that keeps data. In
`control_samples`, compute the excursion first and drop the minute only when the
window is incomplete *and* the target was not reached:

```python
excursion = favourable_excursion(side, bar.close, window)
hit = excursion is not None and excursion >= t3
if not hit and not _window_complete(window, bar.at, horizon):
    continue
samples.append((bar.at, hit))
```

(That form also closes P5-7.) Then print the unscorable count as a fraction
beside each rate, so the size of the censored set is visible in the report
rather than inferable.

---

### [major] P5-3. `scripts/score_episode_outcomes.py:394-401` - the branch that decides whether an episode is measured at all is pinned by nothing, and the arm that comes closest is tautological against exactly the mutant that matters

```python
if score is None or expected is None or score.outcome is OutcomeVerdict.UNSCORABLE:
    bucket[2] += 1
    continue
bucket[3] += expected
if score.outcome is OutcomeVerdict.HIT:
    bucket[0] += 1
else:
    bucket[1] += 1
```

Every published rate and every published lift comes out of these eight lines. No
arm in either test file asserts that a scorable episode lands in `hits` or in
`misses`.

**The mutant that survives the whole suite: change line 394 to `if True:`.** Then
every episode is UNSCORABLE, every `rate()` prints `n/a`, every `lift()` prints
`n/a`, and:

| arm | why it still passes |
|---|---|
| `test_the_tally_keys_carry_the_verdict_so_the_three_cannot_pool` (`:206`) | `out[key(episode)]` creates the bucket **before** the branch, so `len(counted) == 3` and the verdict set are unchanged |
| `test_the_expected_rate_uses_the_side_the_row_was_scored_on` (`:243`) | asserts `expected == 0.0`, and `0.0` is also the value of an accumulator never added to. The arm cannot tell "correctly scored against a SHORT baseline of zero" from "never scored at all" |
| `test_the_report_splits_by_verdict_and_reports_expired_apart` (`:262`) | asserts on header text and on `"BREAK_ACCEPT"` appearing in the held-out section, both of which come from the key, not from the counters |
| everything in `tests/research/` | never touches `tally` |

`local_rate` mutated to return `None` unconditionally survives the same way, and
so does swapping `bucket[0]` and `bucket[1]` in the HIT branch... no: that one is
also unkilled, because nothing reads either counter. The whole quadruple is
unobserved.

This is a `pin-the-defect` failure of the specific kind the project's own memory
names: the positive control (`test_a_contiguous_hour_is_complete`) proves the
plumbing runs, and no arm proves the classification is right.

**Fix.** One arm on `tally` over a series carrying a deliberate excursion,
asserting the full quadruple: `(1, 0, 0, approx(p))` for a hit, `(0, 1, 0,
approx(p))` for a miss, `(0, 0, 1, 0.0)` for an episode with an empty
neighbourhood. And strengthen `test_the_expected_rate_uses_the_side...` with
`assert h + m == 1` in the same call, so it stops passing on a dropped row.

---

### [major] P5-4. `scripts/score_episode_outcomes.py:249-288` - F4's closure fixes the artificial bound and leaves the real one, so a one-sided neighbourhood still happens silently

F4 was "one-sided neighbourhood at both ends of the sample", closed by adding
`pad` so control minutes are sampled over `[lo - pad, hi + pad]`. That is
correct and `test_the_control_covers_the_neighbourhood_on_both_sides_of_the_sample`
(`:179`) kills the unpadded mutant.

But a control minute only *survives* if its own forward window is complete, which
needs `horizon` more minutes of tape past it. At the high end the tape ends
shortly after the last episode - the results document says it "runs an hour past
the last one" (`:37`) - so the last usable control minute is around `hi`, not
`hi + 60`. An episode resolving at `hi` therefore gets a neighbourhood of
`[hi - 60, hi]`: one-sided backward, half the intended width, exactly the defect
F4 named, and **nothing in the output says so**. The arm cannot see this because
its fixture runs the series to `+240`, i.e. 120 minutes past `hi + pad`, so the
tape never runs out.

**Failure scenario.** Gold falls through the last hour of the sample. Episodes
resolving in that hour are compared against a neighbourhood drawn entirely from
minutes *before* them. If the fall accelerated, the baseline is too low and the
lift is too high; if it decelerated, the reverse. Either way the reader sees a
lift with no indication it was computed on half a window.

**Fix.** Have `local_rate` return the span it averaged over, or add a companion
that does, and make `tally` record an episode whose neighbourhood covers less
than some fraction of `2 * window` as its own column (not as UNSCORABLE, which
would hide it). At minimum print, per bucket, the min and max neighbourhood
width. The point of F4 was that one-sidedness was happening with nothing saying
so; that property has not changed, only its cause.

---

### [major] P5-6. Effective n across the whole run is bounded by about 10, not 104, so no lift in the document is resolvable - including both sides of the reversal

This is offered under the dispatch's invitation to say something load-bearing
about effective n. It is not a re-report of F5/DE-35 ("no error bars"); it is the
arithmetic, and it changes what P7 precondition 1 means.

**The bound.** Episodes resolved 18:20:40Z to 03:46:59Z (document `:8`), a span
of 566 minutes. The forward horizon is 60 minutes. Overlapping windows drawn
from one tape are not independent samples; the number of non-overlapping
horizon-length blocks the sample can contain is at most
`(566 + 60) / 60 = 10.4`. So **n_eff <= ~10 for all 104 episodes pooled**, and
lower still because the three instruments share one session and one macro
driver.

**Applied to the headline reversal.** The 19 GC short episodes sit inside about
120 minutes (document `:56`, 18 of 19 in the 23:00 and 00:00 hours). Union of
their windows is ~180 minutes, so n_eff ~= 3.

| quantity | value |
|---|---|
| observed rate | 78.9% |
| n_eff | ~3 |
| standard error, sqrt(p(1-p)/n_eff) | sqrt(0.789 x 0.211 / 3) = **23.6 points** |
| session-baseline lift | +37.0 -> **1.57 sigma** |
| time-matched lift | +4.3 -> **0.18 sigma** |

**So the first pass's +37.0 was never significant either.** The document tells
the story as a control correcting a positive result to a null. The arithmetic
says both readings sit inside one standard error of each other and of zero, and
neither was ever distinguishable from noise. That is a materially different
account of what happened, and it is the safer one.

**Applied to the largest effect in the run.** `LOADING_AGGRESSIVE` LONG,
-24.9 points on 29 episodes across three instruments in one session: n_eff
somewhere between 3 and 9. At n_eff = 6 and p = 0.172, SE = 15.4 points, so
-24.9 is -1.6 sigma. The document already labels this "a hypothesis with a
number attached, not a finding" (`:147`), which is the right call; the
arithmetic supports it rather than contradicting it.

**What follows for P7 precondition 1.** "The sample supports replacing nothing"
is **true**, and it is true for a stronger reason than the document gives. The
document argues it from the measured lifts being at or below control
(`:171-172`). Those lifts cannot support any argument at this n_eff, in either
direction. The correct statement is that the sample has essentially no power, so
no cell can move. That reading has a useful consequence: **it makes P5-5's
blocker non-fatal to the conclusion.** Even with the F1 pooling defect, and even
after a corrected re-run, no cell in a 566-minute single-session sample can
displace a prior. The blocker is about the document being wrong on its face, not
about the conclusion flipping.

**And it sizes DE-35.** To resolve a 10-point lift at 2 sigma you need
SE <= 5 points, so `sqrt(0.25 / n_eff) <= 0.05`, so **n_eff >= 100 independent
horizon-length blocks per bucket** - on the order of 100 clustered hours per
cell, not per run. The document's section 8 says "the binding constraint is the
sample, and only wall-clock time fixes it"; this is that sentence with a number
on it, and the number is much larger than "a second and third session".

**Fix.** State the n_eff bound and the two standard errors in the results
document beside the +37.0 / +4.3 pair and beside the -24.9. That is the whole of
the change; no code is needed for the bound, which is arithmetic over the span
already printed by `main()` at `:425`.

---

### [major] P5-9. `scripts/score_episode_outcomes.py:415` - the headline turns on `--control-window-minutes`, the knob was chosen after it was seen to reverse the result, and no sensitivity is reported

`--control-window-minutes` defaults to 60. That single parameter is the whole
difference between the two rows of the document's section 3 table (+37.0 versus
+4.3, +14.0 versus -4.1). The document's section 9 even prints
`--control-window-minutes 120` as a reproduce command, so the author knew the
sweep was one flag away.

No sweep is reported anywhere. A control whose one free parameter was selected
after observing that it flipped the sign of the result, with no sensitivity
shown, has the shape of a post-hoc choice, and it is the shape the dispatch
asked me to attack. The reasoning that the radius should equal the horizon is
principled and I do not dispute it - but "principled" and "the result does not
depend on it" are different claims and only the first is on the page.

**Failure scenario, and it is cheap to check.** If GC short lift reads +4.3 at
+/-60, +18 at +/-30 and -6 at +/-120, then the number reported is a choice, not
a measurement, and the +/-60 row should not be quoted without the other two.
Given P5-6, the most likely outcome of the sweep is that all three sit inside
one standard error, which would be the strongest single sentence the document
could carry.

**Fix.** Run the driver at `--control-window-minutes 30`, `60`, `120` and add a
three-column sensitivity table to section 3. Nothing in the code needs to change.

---

### [minor] P5-7. `scripts/score_episode_outcomes.py:283-285` - the control re-implements `favourable_excursion` by hand, and no arm asserts the two agree

The episode path computes its excursion through
`favourable_excursion` (`episode_outcomes.py:105`, reached via `score_episode`).
The control path computes it inline:

```python
if side == "LONG":
    excursion = max(b.high for b in window) - bar.close
else:
    excursion = bar.close - min(b.low for b in window)
```

The driver does not import `favourable_excursion` at all (`:42-49`). So the one
statistic that decides every published number has two implementations, and the
suite contains no arm comparing them:
`test_the_control_window_is_the_same_length_as_the_episodes` (`:131`) compares
window **lengths**, not excursions.

Today they agree on the hit decision - the inline version omits the `max(0.0,
...)` floor and the side validation, and neither changes `excursion >= t3` for
`t3 > 0`, so I am rating this **minor rather than major: there is no wrong
number in the published run from this.** It is latent, and it is latent in
exactly the direction the phase has already been burned on once: F3 was "control
measured under a different rule than the episodes", and this is a second, larger
opportunity for the same drift. Any future change to `favourable_excursion` -
a tick tolerance, a close-based variant, a different floor - reaches the
episodes and not the control, and every lift silently becomes wrong.

**Fix.** `excursion = favourable_excursion(side, bar.close, window)`. One line,
and it composes with the P5-2 fix above. Add an arm asserting the control's
sample for a minute equals `score_episode`'s verdict for an episode resolving on
that same stamp - which also gives the suite the end-to-end agreement check it
currently lacks.

---

### [minor] P5-8. `src/booksmart/research/episode_outcomes.py:175` - the control population is not disjoint from the treated population, so measured lift is attenuated by exactly `(1 - f)`, and at high cluster density the control manufactures a null by construction

`local_rate` averages every sample in `[at - window, at + window]`, which
includes (a) the minute the episode itself resolved in and (b) the minutes of
every other episode in the same cluster. A control minute's hit value is a
property of the tape, so at an episode's own minute it is that episode's own
outcome.

Let `f` be the fraction of neighbourhood minutes that are episode minutes, `R`
the bucket's observed rate and `B` the true rate on uncontaminated minutes.
Then `expected = f*R + (1-f)*B`, so

```
lift_measured = R - expected = (1 - f) * (R - B) = (1 - f) * lift_true
```

**Measured against the document's own numbers.** GC shorts: 18 episodes inside a
121-minute neighbourhood, so `f ~= 18/121 = 0.149`. Reported lift +4.3, so
`lift_true ~= 4.3 / 0.851 = +5.1`, and `B ~= 73.9%` against the reported
expected of 74.6%. **A 17% attenuation and 0.75 points on a 4.3-point figure:
this does not change any conclusion in the document**, which is why it is minor.

What makes it worth recording is the limit. As `f -> 1` the lift goes to zero
*whatever the detector does*. So the answer to "can the control manufacture a
null the way the first pass manufactured a positive" is **yes, mechanically**,
and the amount is knowable in closed form. The denser the cluster, the more the
control is made of the thing it is controlling for. A future run on a bucket
where episodes fire every few minutes would report a null it had constructed.

**Fix.** Two options, and the first is enough:

1. Print `f` per bucket, so the attenuation is visible and can be divided out.
2. Leave-one-out plus leave-the-cluster-out: exclude from a bucket's
   neighbourhood every minute within `+/- 1` bar of any episode in the same
   `(instrument, side)`. That removes the contamination rather than reporting it,
   at the cost of thinning a neighbourhood that P5-4 already shows can be thin.

---

### [minor] P5-10. `src/booksmart/research/episode_outcomes.py:15-20` - "so T3 is three of those floors" is false against the shipped ladder it cites

The module docstring justifies the target with:

> **T3-scale is the shipped minimum-T1 distance tripled.** `TARGET_R_MULTIPLES`
> is `(1.0, 2.0, 3.0)` and T1 is floored at `min_t1_ticks * tick`
> (`signals/geometry.py`), so T3 is three of those floors.

`signals/geometry.py:445-453` does not produce that. With `floor = min_t1_ticks
* tick` and `risk = R`:

```
d0 = max(R, floor)
d1 = max(2R, d0 + R)
d2 = max(3R, d1 + R)
```

- `R <= floor`: `d0 = floor`, `d1 = floor + R`, `d2 = floor + 2R`
- `R >= floor`: `d0 = R`, `d1 = 2R`, `d2 = 3R`

So the shipped T3 equals `3 * floor` **only when `R == floor` exactly**. For GC,
`floor = 30 * 0.10 = 3.00` points, and a typical stop is well inside that
(`low_risk_cap_ticks` is 5, i.e. 0.5 points), so the shipped T3 for a real GC
signal is `3.00 + 2R`, somewhere between 3 and 9 points - against the scorer's
fixed 9.00.

The *choice* is fine and I am not disputing it: an episode has no stop, so a
fixed per-product yardstick is the right instrument, and the results document
labels it *convention* at `:33`, which is the honest label. What is wrong is the
justification, which asserts the yardstick is what the shipped ladder produces.
A reader checking the claim against `_target_prices` finds it does not hold, and
the module docstring is the authority the results document leans on.

Effect on the numbers: none on **lift**, because episodes and controls use the
same yardstick. It does mean the absolute hit rates in sections 4 and 5 are
measured against a bar up to ~2.25x the shipped T3 for a small-R gold signal, so
they understate what the shipped ladder would reach.

**Fix.** Rewrite the paragraph to say what is true: T3-scale is defined here as
three times the shipped T1 floor, chosen as a fixed per-product yardstick
because an episode has no stop and therefore no R; the shipped ladder's own T3
is `3R` when `R >= floor` and `floor + 2R` otherwise, and neither is available
for an episode.

---

### [minor] P5-11. `scripts/score_episode_outcomes.py:195-200` - the reference price is taken up to 60 seconds after the episode resolved, and the document's justification describes only the window

`MinuteBarModel`'s docstring (`src/booksmart/feeds/bars/repository.py:43-44`)
records that `timestamp` is the minute the bar **opens**, so bar `T` covers
`[T, T+60)`. `forward_window` takes `prior = bisect_right(stamps, at) - 1`, the
bar containing `at`, and uses **its close**. For `at = T+00:20` that close is the
price at `T+60`, i.e. 40 seconds after the episode resolved.

The results document justifies this at `:36` as: *"The forward window starts
strictly after that bar, so an episode cannot be scored on the minute it
resolved inside."* That is true of the **window** and not of the **reference**,
whose value comes from inside that minute, after the resolution instant.

There is no double count - the reference is the price at the first instant of
the window, which is exactly right - so this is not an arithmetic defect. Two
things follow anyway:

1. The scorer measures from a price the episode could not have traded at. For an
   episode resolving into an impulse, the reference has already moved with the
   impulse, which makes the target **harder**, so this is conservative.
2. The hindsight is not equal on the two sides. A control minute sits on a stamp
   and always gets a **full** bar of it; an episode gets `60 - s` seconds,
   averaging half a bar. For a control minute the hindsight is directionless
   noise; for an episode resolving into an impulse it is systematically adverse.
   That biases lift slightly **downward**. I have not quantified it and it is
   sub-minute, so I am not claiming a size - only that the two sides are not
   treated identically and nothing records that they are not.

**Fix.** Correct the document's `:36` justification to describe the reference as
well as the window. Optionally add the previous bar's close as an alternative
reference behind a flag and report both once; if they agree the question is
closed cheaply.

---

### [minor] P5-12. `src/booksmart/research/episode_outcomes.py:63-77` - `CellKey` is a single-use indirection destructured one line after construction, and `EpisodeScore.t3` is written and never read

Verified by grep across every `.py` in the repo:

- `EpisodeScore.t3` is set at `:144`, `:146`, `:148`, `:149` and read **nowhere**.
  No test, no driver line, no other module.
- `CellKey` / `cell_key` have exactly one production caller, `matrix_key`
  (`scripts/score_episode_outcomes.py:488-495`), which builds the dataclass and
  immediately unpacks it back into a tuple on the next line:
  `return (cell.episode_type, cell.regime, cell.session, cell.value_position)`.
  Its only other references are the two arms in `TestCellKey`.
- `OutcomeVerdict` inherits `str` and is never used as a string.

The `or _UNKNOWN` defaulting that `cell_key` performs is load-bearing and should
stay. The dataclass around it is not: this is the "no abstractions for
single-use code" case, and the tests then pin the wrapper rather than the
behaviour. Nothing here is wrong; it is the overcomplication item.

**Fix.** Have `cell_key` return the 4-tuple directly and delete `CellKey` and the
unused `t3` field, or keep `CellKey` and have `matrix_key` use it rather than
unpacking it. Do not do both halves and leave the unpack.

---

## 2. Axis 2 - trace to request

Run separately from section 1. The authority is workspace plan
`tasks/signal-redesign-workspace-plan-2026-08-21.md:1130-1139`, section 5.5,
quoted in full because it is short and every clause matters:

> "The conviction ladder on the card today (0.30 / 0.40 / 0.55 / 0.65) is a
> hand-assigned probability table that has never been checked against outcomes.
> Step zero of a decision matrix with probabilities is an outcome scorer over the
> stored tape - did the move reach T3-scale targets after each episode type, by
> regime, by session, by position in value. Operator priors seed every cell;
> measurement replaces them where the sample allows; and each cell carries the
> manual's evidence label - measured, mechanism, convention, or not measured and
> it matters - so the matrix never hides which kind of number it is showing."

| clause | state |
|---|---|
| outcome scorer over the stored tape | delivered |
| did the move reach T3-scale targets | delivered, with P5-10's caveat on the justification |
| by episode type | delivered |
| by regime | delivered |
| by session | delivered (vocabulary mismatch with DE-9 is registered, not re-reported) |
| by position in value | **not delivered.** DE-33 covers the data half. T2 below is the code half and is separate |
| operator priors seed every cell | **not delivered**, and arguably P7's. See T3 |
| measurement replaces them where the sample allows | delivered - and the answer is "nowhere", correctly |
| each cell carries the evidence label | **not delivered.** T1 |

### [minor] T1. The evidence label is missing from the one place 5.5 names

5.5's final clause is explicit: *each cell* carries the label, *so the matrix
never hides which kind of number it is showing*. The driver's matrix table
(`emit` at `:445-474`, headers `type, regime, session, value, verdict, scored,
hit, unscorable, rate, lift`) has no label column, and the results document's
section 6 table (`:160-164`) has none either. The labels do appear in the
document's method table at `:31-37` and in prose at `:56`, `:144`, `:178`,
`:189` - so the vocabulary is being used correctly, just not where the clause
puts it.

It costs nothing today because no cell moved, and every cell would carry the
same label. It stops being free the moment one cell does move, which is the
situation the clause was written for.

**Fix.** Add a `label` column to the matrix table, derived rather than typed: a
cell with a scored count above some floor and a resolvable lift is *measured*;
everything else is *not measured and it matters*. Deriving it means it cannot go
stale against the counts beside it.

### [minor] T2. `scripts/score_episode_outcomes.py:493` hardcodes `value_position=None`, so closing DE-33 would not populate the fourth axis

DE-33 is registered and I am not re-reporting it: `pattern_episodes.priors`
carries no value position on any of the 104 rows. That is the **data** half.

The **code** half is separate and in scope. `matrix_key` passes the literal
`value_position=None`:

```python
cell = cell_key(
    episode_type=e.episode_type,
    confirmed_regime=e.confirmed_regime,
    session_bucket=e.session_bucket,
    value_position=None,
)
```

There is no read of `priors` anywhere in the driver - `EPISODES_SQL` (`:68-75`)
does not even select the column. So stamping value position into `priors`, which
is what DE-33's fix is (results document `:184-187`), would leave the matrix
reading `UNKNOWN` on every row, and the next run would report the axis as still
missing. Whoever closes DE-33 will reasonably expect the matrix to populate and
will find it does not, with nothing pointing at this line.

**Fix.** Either select `priors` and read the field, or leave the literal and put
a comment on it naming DE-33 as the trigger, so the two halves are visibly
paired. One line either way. This is worth doing *before* DE-33 rather than
after, because it is the half nobody will think to look for.

### T3. Priors are not seeded, and the document's section 6 conclusion is unverifiable from the artifact

5.5 says operator priors seed every cell. Nothing in the driver loads, prints or
compares a prior; the matrix shows measured cells only. The results document
concludes at `:171-172` that "the matrix stays at its priors" and "nothing here
licenses a weight change" - a correct conclusion, but no prior value appears
anywhere in the document, so a reader cannot check what it is the matrix stayed
at.

I am **not** filing this as a defect. The implementation plan scopes P5 as "the
scorer and its table" (`:3972`), and seeding is naturally P7's. It is recorded
here so the trace is complete and so P7 inherits it explicitly rather than
discovering it.

### Nobody asked for it - what I checked and cleared

- **The control / `local_rate` machinery.** Not in 5.5. It is nonetheless
  required by 5.5's own "where the sample allows", since without a baseline any
  hit rate reads as a result; it is DE-9's established method here; and it is
  what produced the phase's actual finding. **Aligned, not drift.**
- **The verdict split (F1's fix), `VerdictKey`, `DIRECTIONAL`, EXPIRED held
  out.** Not in 5.5, and a correctness necessity rather than an addition.
  **Aligned.**
- **`UNSCORABLE` as a third verdict.** Not in 5.5. Load-bearing and correct;
  pooling it with MISS would be a defect. **Aligned.**
- **`favourable_excursion`'s zero floor.** A decision nobody asked for, documented
  at `:108-113`, no effect on any hit decision. Harmless.
- **`research` as a new package.** Justified in `research/__init__.py` against
  the `tests/episodes/test_episode_runner.py` AST guard, and correct: the
  alternative was weakening the guard. **Aligned.**

---

## 3. Claimed-closed findings - verification result

The dispatch asked me to verify rather than trust F1 to F4 and F6 at `f316e82f`.

| finding | claim | verified state |
|---|---|---|
| F1, blocker, verdict pooling | closed by `b42eb1ca`/`3d7b9d98` | **HOLDS.** `VerdictKey`, `keyed`, `is_directional`, `DIRECTIONAL`, `emit(verdicts=)` and the separate EXPIRED section are all present. The consequence is pinned by `test_the_report_splits_by_verdict_and_reports_expired_apart`, which asserts `"EXPIRED" not in section` for each scored table - so the arm is not tautological even though `test_an_expired_episode_is_held_out_of_the_directional_tables` on its own is a restatement of the `DIRECTIONAL` tuple. All four named mutants would die. **But the fix is not in the published numbers - see P5-5.** |
| F2, major, `_window_complete` | closed | **PARTIAL. This is P5-1.** The rewrite is real and the interior-hole and off-the-end cases are pinned. The `reaches_horizon` clause remains one bar too lax for an on-stamp `at`, which is every control minute, and no arm places a hole at the window's final stamp. |
| F3, major, control under a different rule | closed | **HOLDS for what it covered.** Both ends of `forward_window` and `control_window` are `bisect_right`. `test_an_episode_resolving_on_a_stamp_gets_the_control_s_window_exactly` is genuinely load-bearing: off a stamp the `bisect_left` mutant is *equivalent* (no stamp equals `at + horizon`), so only the on-stamp arm can kill it. That is a correct call and the plan's note at `:3741-3743` is accurate. **P5-1 and P5-7 are two further members of the same class that this fix did not reach.** |
| F4, major, one-sided neighbourhood | closed | **PARTIAL. This is P5-4.** The `pad` fix and its arm are correct; the availability constraint reproduces the same one-sidedness at the high end, silently, and the arm's fixture cannot see it. |
| F6, major, no driver tests | closed, "15 arms" | **HOLDS.** `tests/scripts/test_score_episode_outcomes.py` exists and is a good file - the loader comment at `:28-32` about registering the module in `sys.modules` before `exec_module` is a real trap correctly handled. **The count is 14, not 15** (arms at lines 74, 83, 96, 110, 118, 131, 149, 163, 179, 196, 206, 228, 243, 262). Trivial, but the closure record at implementation plan `:3675` says 15. **The gap that matters is P5-3: `tally`'s classification is still uncovered, so F6 closed the window arithmetic and the control bounds and left the counters.** |

---

## 4. Refuted candidates - do not re-open these

Ten hypotheses I formed and then killed against the code. Recorded with the
evidence, because four of them are the obvious next thing to suspect.

1. **Duplicate `(instrument, timestamp)` rows in `minute_bars` would break
   `contiguous` and silently zero every table.** `minute_bars` pools history and
   live tape and `BARS_SQL` does not filter on `source`, so this looked real.
   **Refuted:** `src/booksmart/feeds/bars/repository.py:54-55` makes
   `(timestamp, instrument)` the composite primary key. Duplicates cannot exist.
2. **Timezone mismatch between `pattern_episodes.resolved_at` and
   `minute_bars.timestamp` silently shifting the window.** **Refuted as a silent
   defect:** `MinuteBarModel.timestamp` is `DateTime(timezone=True)`, and a
   naive/aware mismatch raises `TypeError` at `bisect_right` rather than
   mis-scoring. It would be loud, and the run completed.
3. **`datetime.fromisoformat` failing on psql's `+00` offset form.** **Refuted:**
   `pyproject.toml:9` is `requires-python = ">=3.11"`, and 3.11 parses `+00`.
4. **`_product_of` taking `symbol[:2]` breaks on a three-character product.**
   **Refuted:** `LOCKED_PRODUCT_PARAMS` holds exactly `GC`, `ES`, `NQ`, all two
   characters, and anything unrecognised raises `KeyError`, which
   `episode_outcomes.py:83-85` states is the intended behaviour and
   `test_an_unknown_product_raises` pins.
5. **The reference price double-counts the resolution bar into the window.**
   **Refuted:** bars are opening-edge stamped (`repository.py:43-44`), so the
   close of the bar containing `at` is the price at the first instant of the
   window. No overlap. The residual is the sub-minute hindsight point, which
   survives separately as P5-11.
6. **F1's closure is tautological.** **Refuted:**
   `test_an_expired_episode_is_held_out_of_the_directional_tables` alone is a
   restatement of the tuple, but `test_the_report_splits_by_verdict_and_reports_expired_apart`
   pins the printed consequence, which is the property that could silently
   invert.
7. **F3's closure is incomplete on the index arithmetic.** **Refuted:** both ends
   of both window functions are `bisect_right`, and the on-stamp arm kills the
   `bisect_left` mutant that the off-stamp arm cannot. The reasoning recorded in
   the plan is correct as written.
8. **A stray instrument in `minute_bars` crashes `t3_distance` and kills the
   run.** True, at `:427` and `:273`. **Refuted as a defect:** it is a loud crash
   and it is the documented intent (`episode_outcomes.py:83-85`) - returning a
   default would score an unknown product against gold's distance and report it
   as measured.
9. **`sys.path.insert(0, "src")` at `scripts/score_episode_outcomes.py:40` is a
   relative-path fragility that leaks into the pytest session.** **Refuted as
   immaterial:** it prepends a path that either resolves to the repo's own `src`
   or to nothing. No observable effect either way.
10. **The bare string after `OutcomeVerdict.UNSCORABLE`
    (`episode_outcomes.py:60`) is a useless expression that ruff `B` would
    flag.** `B` is selected (`pyproject.toml:76`). **Refuted:** ruff's B018
    exempts string literals, and the same attribute-docstring pattern is used
    twice more in the driver (`BAR` at `:151`, `DIRECTIONAL` at `:340`) in code
    that has passed the gate. Worth noting only that Python attaches no docstring
    to an enum member, so `:60` is prose for a human reader and nothing else -
    which is fine.

---

## 5. What I verified, and what I could not

**Verified by reading, with the file and line recorded in each finding:**

- T3 arithmetic against `LOCKED_PRODUCT_PARAMS` and `TARGET_R_MULTIPLES`:
  GC `3 x 30 x 0.10 = 9.00`, ES `3 x 10 x 0.25 = 7.50`,
  NQ `3 x 75 x 0.25 = 56.25`. All three match
  `TestT3Distance.test_the_three_shipped_products`. **Correct.**
- The hit boundary: `excursion >= t3`, with
  `test_exactly_at_t3_is_a_hit` sitting exactly on it, plus one arm each side.
  A `>` mutant dies on the boundary arm. **Correct and pinned.**
- The UNSCORABLE / MISS split inside `score_episode`, including the deliberate
  asymmetry for a truncated window. **Correct as a per-episode verdict** - the
  problem is what it does to a rate, which is P5-2.
- `local_rate`'s inclusive-both-sides boundary, its `None` on an empty
  neighbourhood, and the three arms that pin them. **Correct and pinned.**
- `cell_key`'s `or _UNKNOWN` defaulting, and that `""` from a CSV NULL is falsy
  so it maps to UNKNOWN too. **Correct.**
- `_window_complete`'s contiguity and start clauses, and both arms. **Correct.**
  Third clause is P5-1.
- The window interval `(at, at + horizon]` on both sides, and the on-stamp
  agreement arm. **Correct.**
- `minute_bars` PK and opening-edge stamp convention. **Correct** and it settles
  refutations 1 and 5.
- Nothing under `src/` imports `booksmart.research`. **Confirmed by grep**, so
  the deploy is unaffected.

**Could not verify - Bash tool dead this session, see section 0:**

- `PYTHONPATH=src python -m pytest tests/research -q` - not run.
- `python -m ruff check --no-cache src/booksmart/research scripts/score_episode_outcomes.py`
  - not run. I read `pyproject.toml`'s `select` list and found nothing in either
  file that I expect to fail it, but that is reading, not the gate.
- No mutant was applied. Every mutation claim above names the exact edit and the
  exact arm; P5-3's `if True:` at `scripts/score_episode_outcomes.py:394` is the
  one to run first, because it is the one I expect to survive the whole suite.
- No `git` command. I could not confirm the working tree equals `f316e82f`, nor
  read `f27f7e52` directly to confirm the pre-fix driver - P5-5 rests on the
  commit ordering as given in the dispatch and recorded in the implementation
  plan, plus the results document's own provenance line, plus the two sentences
  in it that the current test file's docstrings contradict.

---

## 6. Recommended order

1. **P5-5**, the notice on the results document. Cheapest, and it is the one that
   is currently costing something: P7 is reading that table.
2. **P5-3**, the `tally` arm. Do this before any re-run, so the re-run's numbers
   are produced by counters something is watching.
3. **P5-1** and **P5-2**, then **P5-7** in the same edit - all three are inside
   `_window_complete` and `control_samples` and the fixes compose.
4. **P5-4**'s diagnostic, so the re-run reports its own neighbourhood widths.
5. Re-run, with **P5-9**'s sensitivity sweep in the same pass (three flag values,
   one table).
6. **P5-6**'s n_eff arithmetic into the new document, beside the lifts.
7. **P5-10**, **P5-11**, **T1**, **T2**, **P5-12** - documentation and one-line
   items, any time.

Items 1 and 6, and the re-reading of the headline, produce **text a human reads**
and go to the operator rather than being closed autonomously - the same call the
implementation plan already made at `:3751-3754`. Items 2 to 5 and 7 are coding
calls.

**No escalation to `opus-reviewer` at max is required.** This change touches no
irreversible operation, no live trading or emission path, and no whole-plan
close: the module is offline measurement, unimported by `src/`, and the phase is
one phase. The blocker is a documentation-truth blocker on a published
measurement, not a production one.
