# O4: is the re-emission split real, or was it one week of noise?

**Verdict: UNDETERMINED.** All three pre-registered clauses pass, and pass comfortably. The
verdict is held back by the confound clause, which the task placed above (a) to (c), and by one
measured fact that the confound analysis turned up: the counterfactual behind the rule cannot be
evaluated from the data, because 273 of the 308 `MECH_POSITION_OPEN` gate hits in this window land
inside exactly the interval the rule would change. Section 8 sets out what has to be settled and
how; it is one question about one code path, not another measurement sprint.

The headline result is not the one the option was written to look for, and the correction is worth
stating first. The repeats are **not good**. Against the coin that a 1:1 race pays, repeats return
p = 0.36, which is no signal at all. It is the **firsts that are bad**: 32.5% on a race that pays
50%, p = 0.0028. So the split does not find an edge to harvest by waiting. It finds a cohort that
loses to a random walk, and the cohort is defined by being emitted at the directive flip.

The survivorship confound the task named is **refuted in direction, not merely unsupported**. Its
prediction was that firsts which later drew a repeat should look better, because the repeat's
existence proves the thesis survived. They look worse, 26.4% against 45.8%, and the mechanism
behind that is measured: a signal that draws a repeat is one that reached its stop in a median of
7.0 minutes, against 19.0 for the population. The repeat set is selected for predecessors that had
already **failed**, not for theses that were working. That inverts the confound rather than
clearing it, and section 5 gives the consequence.

---

## 1. Population, and how the producer was identified

| claim | label | evidence |
| --- | --- | --- |
| The mech producer is `payload->>'ai_provider' = 'mech'`, model `mech-directive-v1` | **measured** | `select payload->>'ai_provider', payload->>'ai_model', min(generated_at)::date, max(generated_at)::date, count(*) from booksmart_data.signals where generated_at >= '2026-07-08' and payload ? 'entry_price' group by 1,2` returns five producers: `deepseek/deepseek-v4-pro` 28 (07-08 to 07-30), `deepseek/deepseek-v4-flash` 1 (07-20), `openrouter/nvidia nemotron-3-super-120b` 4 and `nemotron-3-ultra-550b` 7 (both 07-27 to 08-04), and `mech/mech-directive-v1` 175 (08-14 to 09-04) |
| The mech population on or after 2026-08-14 is **175** constructed signals, GC 71, NQ 67, ES 37 | **measured** | same query; `select instrument, count(*) from booksmart_data.signals where payload->>'ai_provider'='mech' and payload ? 'entry_price' group by 1` |
| The producer restriction and the date restriction are **exactly co-extensive** here, so neither is doing work the other does not | **measured** | `select count(*) from booksmart_data.signals where generated_at >= '2026-08-14' and payload ? 'entry_price' and coalesce(payload->>'ai_provider','') <> 'mech'` returns **0**; `... where payload->>'ai_provider'='mech' and generated_at < '2026-08-14'` returns **0** |
| The retired LLM paths total **40** rows, not 36 | **measured** | 28 + 1 + 4 + 7 from the producer census above |
| The council's estimate of "about 130 rows" matches the **out-of-sample** half, not the population | **observed** | 130 rows sit before the 09-01T21:15:03Z deploy, 45 after; the full mech population is 175 |
| Constructed rows are separated from `EP` emissions by the presence of `entry_price`; `EP` rows carry a level and a side and no geometry, so no T1-against-stop race exists for them | **mechanism** | `score_week_signals.py:134-135`, `SignalRow.is_emission`; the payload-key census returns `entry_price` on 215 of 258 rows since 07-08 and `episode_type` on the other 43 |

Two premises behind the scoring, both checked rather than assumed:

| claim | label | evidence |
| --- | --- | --- |
| `public.minute_bars` covers the whole window for all three roots, one contract each, and the roots match the signal instruments exactly, so there is no roll contamination and no missing-tape cohort | **measured** | `select instrument, count(*), min(timestamp), max(timestamp) from public.minute_bars where timestamp between '2026-08-13' and '2026-09-06' group by 1` returns `GCZ6` 23,335, `NQU6` 23,115, `ESU6` 23,098, all spanning 08-13 00:00 to 09-04 20:59 |
| No row was dropped for want of tape | **measured** | the verdict census below carries no `UNSCORABLE` |

**Verdict census over the 175:** `HIT_BEFORE_STOP` 78, `STOP_FIRST` 95, `AMBIGUOUS` 2, `UNSCORABLE`
0. Rates are taken over the 173 DECIDED rows, which is the convention
`scripts/score_week_signals.py` already applies: AMBIGUOUS never enters a denominator.

**Nothing here re-scores anything.** The verdicts are read from
`scripts/score_week_signals.py --since 2026-08-13T23:59:59+00:00 --json`, the instrument that
produced the numbers this option is extending. The split is
`scripts/reemission_split.py`, which reads that JSON and adds no scoring of its own.

---

## 2. The base rate

**78 of 173 decided rows reached T1 before the stop: 45.1%.** **measured**,
`scripts/reemission_split.py` §1.

This is the number the split has to be read against. T1 sits one R from the entry and the stop one
R the other way (`diagnosis.md` class G), so a driftless walk pays 50%. The population as a whole
is 45.1%, which is **not** distinguishable from that coin (binomial two-sided p = 0.2237). The
system emits at a coin's rate overall; the question is whether the split finds structure inside
that.

---

## 3. The pre-registered decision rule, applied

Split, verbatim from `docs/signal-review/2026-09-05/diagnosis.md:168-172`: a signal is a REPEAT
when a same-side constructed signal on the same instrument exists in the previous 60 minutes,
otherwise a FIRST. Outcome, from `:174-176`: did the signal reach T1 before its stop.

| cohort | n | decided | T1 first | rate |
| --- | --- | --- | --- | --- |
| FIRST | 77 | 77 | 25 | **32.5%** |
| REPEAT | 98 | 96 | 53 | **55.2%** |
| ALL | 175 | 173 | 78 | 45.1% |

**measured**, `scripts/reemission_split.py` §2.

### Clause (a): pooled gap at least 15 points

**+22.7 percentage points. PASSES.** **measured**, same table.

### Clause (b): the sign holds per instrument, on every instrument with 20 or more resolved rows

| product | n | decided | qualifies | firsts | rate | repeats | rate | gap | sign |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ES | 37 | 36 | yes | 5/18 | 27.8% | 10/18 | 55.6% | +27.8 pp | repeats higher |
| GC | 71 | 71 | yes | 13/33 | 39.4% | 22/38 | 57.9% | +18.5 pp | repeats higher |
| NQ | 67 | 66 | yes | 7/26 | 26.9% | 21/40 | 52.5% | +25.6 pp | repeats higher |

All three qualify and no instrument reverses. **PASSES.** **measured**,
`scripts/reemission_split.py` §3.

### Clause (c): two-proportion test under p < 0.05

Two-proportion z = 2.99, two-sided p = **0.0028**. Fisher exact two-sided p = **0.0035**.
**PASSES.** **measured**, `scripts/reemission_split.py` §2.

That test assumes the 173 rows are independent draws, and they are not; section 6 replaces it with
two tests that do not assume it, and the conclusion survives both.

### Out of sample

Class E was found on the 09-01 to 09-04 week. Everything before that deploy is a hold-out for it.

| period | n | firsts | rate | repeats | rate | gap | Fisher p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| out of sample, 08-14 to 09-01 | 130 | 18/55 | 32.7% | 37/73 | 50.7% | +18.0 pp | 0.0487 |
| discovery week, 09-01 to 09-04 | 45 | 7/22 | 31.8% | 16/23 | 69.6% | +37.7 pp | 0.0174 |

**measured**, `scripts/reemission_split.py` §2b.

The discovery week reproduces class E **exactly**: 7 of 22 and 16 of 23, the figures the task gave
as this week's. That is the control on the implementation, and it passes, so the split below is
class E's split and not a near neighbour of it.

Out of sample the gap is +18.0 points at p = 0.0487, so it clears clause (a) and sits just inside
clause (c) on its own. The effect is roughly half the size it appeared at on the week it was found,
which is the ordinary shape of a result that was discovered rather than predicted.

### What the split looks like against a coin

| cohort | against 0.5 |
| --- | --- |
| FIRST | 25/77 = 32.5%, **p = 0.0028** |
| REPEAT | 53/96 = 55.2%, p = 0.3584 |
| ALL | 78/173 = 45.1%, p = 0.2237 |

**measured**, `scripts/reemission_split.py` §2.

🔑 **This is the finding, and it is not the one the option was written to find.** Repeats are
indistinguishable from a coin. Firsts lose to one, significantly. The split is not the discovery of
a good cohort; it is the discovery of a **bad** one, and its definition is "emitted at the
directive flip". Read that against class G's own conclusion, that a 51% T1-first rate on a 1:1 race
at that distance is the expected value of a coin: the repeats have not beaten class G's null. Only
the firsts have moved, and downward.

---

## 4. What the null case looks like

Stated so a reader can tell a result from the shape of the data. If there were no effect:

| quantity | what a null returns | what was measured |
| --- | --- | --- |
| FIRST and REPEAT rates | both near the 45.1% base rate | 32.5% and 55.2% |
| pooled gap | near 0, and inside about ±15 pp on these cohort sizes; the cluster bootstrap's own 95% width is 29 points, so a null gap of ±14 pp is unremarkable | +22.7 pp |
| per-instrument signs | roughly a coin each, so all three agreeing has probability 2 x 0.5³ = **0.25** under a null; clause (b) alone is weak evidence | all three agree |
| Fisher p | uniform on [0, 1], so p < 0.05 once in twenty | 0.0035 |
| within-cluster permutation p | uniform on [0, 1] | 0.0001 |
| McNemar discordant pairs | split evenly, about 13 each way of 26 | 5 against 21 |
| each cohort against a coin | both near p = 1 | firsts p = 0.0028, repeats p = 0.36 |
| out-of-sample gap | near 0, independently of the discovery week | +18.0 pp |

Two of those rows deserve to be read before the p-values. **Clause (b) is much weaker than it
looks**: three independent coins agree in sign a quarter of the time, so the per-instrument
concordance is worth about p = 0.25 on its own and is not a second confirmation of clause (c). And
the **cluster bootstrap's interval is 29 points wide**, so "at least 15 points" is a floor this
sample can clear while still being consistent with a true gap of 8 points.

---

## 5. The survivorship confound

The alternative the task named: a repeat only exists if the thesis survived long enough to be
re-emitted, so the repeat set is selected for theses that were already working. It predicts the
same observation as "later entries are better entries", and the two have opposite consequences.

### 5.1 The discriminator the task named, run

A first that later drew a repeat carries the same survival selection as the repeat it produced, and
none of the delay. Under the survivorship story it should outperform a first that never drew one.

| cohort | n | decided | T1 first | rate |
| --- | --- | --- | --- | --- |
| FIRST, never repeated | 24 | 24 | 11 | **45.8%** |
| FIRST, later repeated | 53 | 53 | 14 | **26.4%** |
| REPEAT | 98 | 96 | 53 | 55.2% |

**measured**, `scripts/reemission_split.py` §4. Un-repeated against repeated firsts: z = -1.69,
two-sided p = 0.0919, Fisher p = 0.1174.

It underperformed, by 19.4 points. **The survivorship hypothesis predicted the opposite sign.** The
difference is not itself significant at 0.05, so this refutes the story's direction rather than
excluding a weak version of it.

### 5.2 Why, mechanically: the repeat set is selected for predecessors that had already failed

| claim | label | evidence |
| --- | --- | --- |
| Of the 98 repeats, the immediately prior same-side signal had **already been stopped on the tape** on **77**, was still live on 17, and never reached its stop at all on 4 | **measured** | `scripts/reemission_split.py` §4, recomputed independently from the scores JSON with the same answer |
| Median gap from a repeat to its prior is **20.0 minutes**; among the already-dead priors the median time from generation to the stop touch is **6.0 minutes**, and 52 of the 77 were stopped inside 10 minutes | **measured** | same |
| A signal that goes on to be a prior is stopped in a median of **7.0 minutes**, against **19.0** for all 163 rows that touch a stop | **measured** | same |
| Firsts that drew a repeat ran a median **2.34 R** against them at 60 minutes; firsts that never drew one ran **0.72 R** | **measured** | `scripts/reemission_split.py` §6, off the scorer's own excursions |
| One row hand-checked against the tape: 337 is NQ SHORT generated 08-26 01:30 with stop 29111; the 01:31 bar high is 29111.25, so the stop is touched on the first bar of the forward window | **measured** | `select timestamp, high, low, close from public.minute_bars where instrument='NQU6' and timestamp between '2026-08-26 01:29' and '2026-08-26 01:35'` |

**Inference, separate claim, label: mechanism.** Re-emission is not conditioned on the thesis
surviving. It is associated with the predecessor having been stopped, quickly. What draws a repeat
is an adverse move fast enough to kill the first signal inside the loop cadence, after which the
next loop re-anchors a fresh 1:1 race to the price that adverse move reached.

That is a **different** confound from the one the task anticipated, and it is not a milder one. It
says the repeat's 55.2% is not free: on 77 of 98 occasions it was bought with a predecessor that
had already paid its stop. A trader taking every signal in a cluster does not collect the repeat
rate; they collect the cluster.

### 5.3 The consequence for the rule, and the part that does survive

The rule's counterfactual does account for this, because it deletes the firsts rather than keeping
them:

| policy | sent | suppressed | decided | T1 first | rate | wins minus losses |
| --- | --- | --- | --- | --- | --- | --- |
| today, everything sent | 175 | 0 | 173 | 78 | 45.1% | **-17** |
| suppress every cluster head | 98 | 77 | 96 | 53 | 55.2% | **+10** |
| suppress the first loop after a flip | 105 | 70 | 103 | 55 | 53.4% | **+7** |

**measured**, `scripts/reemission_split.py` §7, on the emitted set only, at a 1:1 payoff and before
costs.

So on this window the rule looks good even after paying for the 24 unrepeated firsts it deletes,
which were the best-performing first cohort at 45.8%. **But this table is the counterfactual, and
section 8 is why it cannot be relied on.**

### 5.4 Alternatives tested and ruled out

| alternative | label | result |
| --- | --- | --- |
| The gap is stop distance, not timing: a structure stop landing a tick from the entry is decided by noise | **measured** | Ruled out, and it runs the wrong way. Median R is **55.0 ticks** for firsts against **41.5** for repeats, so firsts carry the *wider* stop. Banded, the split survives inside every band: under 10 ticks 1/7 against 4/7, 10 to 25 ticks 4/9 against 14/29, 25 ticks and over **20/61 (32.8%) against 35/60 (58.3%)**, that last band holding 121 of the 175 rows. `scripts/reemission_split.py` §5b |
| The gap is fills: firsts are quoted away from the market and never traded through, repeats are quoted at it | **measured** | Ruled out on size. The forward window never reached the printed entry on 7 of 77 firsts (9.1%) and 7 of 98 repeats (7.1%). Too few, and in the wrong direction to explain 22.7 points. `scripts/reemission_split.py` §6 |
| The split is one week of noise | **measured** | Ruled out. The out-of-sample 130 rows return +18.0 pp at Fisher p = 0.0487 with the discovery week excluded |
| The gap is cluster quality: a few large clusters in a good hour supply most of the repeats | **measured** | Ruled out; section 6 |

---

## 6. The independence that clause (c) assumes, and does not have

| claim | label | evidence |
| --- | --- | --- |
| The 60-minute chain groups the 175 signals into **77 clusters**, 53 with more than one member. Sizes: 24 singletons, 29 pairs, 13 triples, 5 of four, 4 of five, one of six, one of eight | **measured** | `scripts/reemission_split.py` §5 |
| Of the 53 multi-member clusters with two or more decided rows, **19 (35.8%)** carry one verdict for every member | **measured** | same |

**Inference, separate claim, label: mechanism.** Members of a cluster share an instrument, a side
and an hour of tape, so they are not independent draws. The pooled two-proportion test in section 3
is therefore computed on an effective sample well below 173 and its p = 0.0028 is optimistic.

Three tests that do not assume independence:

| test | what it holds fixed | result |
| --- | --- | --- |
| **Within-cluster permutation**, 20,000 draws, seed 20260906 | Each cluster's own win count. A cluster that simply ran in a good hour contributes the same wins however they are ordered, so only "being the head predicts losing, given the cluster" survives | observed gap 0.227, one-sided **p = 0.0001**, over the 34 clusters that can move the statistic at all |
| **Cluster bootstrap**, 20,000 resamples of the 77 clusters | Correlated members travel together | 95% interval **[+8.4, +37.7] pp**, two-sided **p = 0.0013** |
| **McNemar**, head against the single next member | The cluster; and it fixes the "any later member won" bias, which gives a cluster of six five chances against the head's one | both won 8, neither 17, head only **5**, next only **21**, of 51 pairs; exact two-sided **p = 0.0025** |

**measured**, `scripts/reemission_split.py` §5.

All three survive. The cluster-quality confound is ruled out: the position effect is present
*inside* clusters, not only between them. Note the bootstrap interval's lower bound, +8.4 points,
sits **below** clause (a)'s 15-point floor, so the practical floor is cleared by the point estimate
and not by the interval.

### Position inside the cluster

| index | n | decided | T1 first | rate | median minutes after head |
| --- | --- | --- | --- | --- | --- |
| 0 | 77 | 77 | 25 | 32.5% | 0.0 |
| 1 | 53 | 51 | 29 | 56.9% | 20.0 |
| 2 | 24 | 24 | 17 | 70.8% | 35.0 |
| 3 | 11 | 11 | 4 | 36.4% | 50.0 |
| 4+ | 10 | 10 | 3 | 30.0% | 85.0 |

**measured**, `scripts/reemission_split.py` §5.

**The effect is not monotone in delay.** It rises to index 2 and then returns to the head's level by
index 3. A "later entries are better entries" story predicts monotonicity and does not get it. What
the shape is consistent with is a step at the boundary between the flip loop and everything after
it, and the tail's reversal is on 21 rows, so it is weak either way.

---

## 7. Does this split evaluate the rule it is meant to decide?

The split partitions on class E's predicate, a same-side signal in the previous 60 minutes. The
rule partitions on a different one, the first loop after a directive flip. These are not the same
predicate and the split only tests the rule where they agree, so the overlap was measured:

| claim | label | evidence |
| --- | --- | --- |
| Cluster heads at or inside the first 10-minute loop after their directive flip: **70 of 77 (90.9%)**. Median minutes from flip to head **10.0**, to repeat **40.0** | **measured** | `scripts/sql/signal_directive_lag.sql` against `booksmart_data.staging_mech_directives`, joined in `scripts/reemission_split.py` §7 |
| **No** repeat is at the first loop after a flip | **measured** | same |
| Mech directives run at a mean 76-minute cadence per instrument, 1,241 rows over the window, bias in {LONG, SHORT, NEUTRAL} | **measured** | `select instrument, count(*), round(avg(gap))::int from (select instrument, extract(epoch from (generated_at - lag(generated_at) over (partition by instrument order by generated_at)))/60 as gap from booksmart_data.staging_mech_directives where generated_at >= '2026-08-14') t where gap is not null group by 1` |

| split says | rule says | n | decided | T1 first | rate |
| --- | --- | --- | --- | --- | --- |
| cluster head | first loop after flip | 70 | 70 | 23 | 32.9% |
| cluster head | later loop | 7 | 7 | 2 | 28.6% |
| repeat | first loop after flip | 0 | 0 | 0 | n/a |
| repeat | later loop | 98 | 96 | 53 | 55.2% |

The two predicates agree on **168 of 175** rows, so the split does substantially test the rule.
This concern is raised and closed.

---

## 8. Why the verdict is UNDETERMINED and not ADOPT

The three clauses pass; the confound is refuted in the direction the task feared and replaced by a
different one that the rule's own counterfactual already prices in; the independence problem is
handled by three tests that do not assume it; and the split does test the rule. What blocks
adoption is one measured fact about the counterfactual itself.

| claim | label | evidence |
| --- | --- | --- |
| `MECH_POSITION_OPEN` fired **308** times since 2026-08-14, against 175 emitted signals | **measured** | `select failed_gate, count(*) from booksmart_data.signal_attempts where created_at >= '2026-08-14' and failed_gate is not null group by 1` returns `MECH_WAIT` 5262, `MECH_POSITION_OPEN` **308**, `MECH_BIAS_INVALID` 148, `SCORE_BELOW_FLOOR` 112 |
| **273 of those 308 (89%)** land inside a 60-minute window that starts at a mech signal on the same instrument, which is precisely the interval the rule changes: ES 76 of 79, GC 104 of 110, NQ 93 of 119 | **measured** | `scripts/sql/position_open_in_cluster.sql` |

**Inference, separate claim, label: mechanism.** The counterfactual in section 5.3 assumes the rows
the rule keeps are unchanged by suppressing the flip-loop signal. That assumption fails if a
first that is *recorded and not sent* stops counting as an open position, because the gate blocking
those 273 candidates would then stop firing and the emitted population under the rule would be the
98 repeats **plus an unmeasured subset of 273 candidates whose outcomes are not in any of the
tables above**. The rule's arithmetic is +7 to +10 on wins minus losses over 98 to 105 signals; a
few dozen unscored admissions is the same order of magnitude as the entire claimed benefit, and its
sign is unknown.

**This is not resolvable by measurement**, because those candidates produced no signal row and so
no geometry and no race. It is one question about one code path: whether `MECH_POSITION_OPEN` reads
the recorded directive or the sent signal. `orchestrator.py` and `signals/attempts.py` are held by
another agent this session, so this report does not open them.

**What would close it, in order:**

1. Read the `MECH_POSITION_OPEN` predicate in `src/booksmart/ai/orchestrator.py`. If it keys on a
   persisted signal row, then a recorded-not-sent first keeps the gate closed, the section 5.3
   counterfactual holds as written, and the verdict moves to **ADOPT** on the numbers already here.
2. If it keys on a *sent* signal, the rule admits some of those 273 and the counterfactual has to be
   rebuilt before any decision. The cheapest instrument is a shadow arm: record the flip-loop signal
   without sending it, keep emitting as today, and count for two weeks how many additional
   candidates clear the gate and how they score. That answers it directly rather than by inference.
3. Either way, size the expectation off the **out-of-sample** +18.0 points and the bootstrap's lower
   bound of +8.4, not off the discovery week's +37.7.

**One thing to carry regardless of how that resolves**, because it does not depend on the
counterfactual and it is the strongest result in this report: **a signal emitted on the first loop
after a directive flip reaches T1 before its stop 32.9% of the time on a race that pays 50%, over
70 rows, p = 0.0028.** That is a measured defect in the flip-loop entry itself, and it is worth
diagnosing on its own terms. Section 5.2's mechanism points at where to look, which is the entry's
*location* rather than its timing: the flip-loop signal is anchored to a price the market leaves at
a median of 7 minutes on the rows that go on to be re-emitted.

---

## 9. Reproducing this

```powershell
$env:PYTHONPATH="src"
python scripts/score_week_signals.py --since 2026-08-13T23:59:59+00:00 --json scores.json
Get-Content scripts\sql\signal_directive_lag.sql -Raw | docker compose --env-file .env.prod `
    -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -f - | Set-Content dirlag.csv
python scripts/reemission_split.py --scores scores.json --directive-lag dirlag.csv
Get-Content scripts\sql\position_open_in_cluster.sql -Raw | docker compose --env-file .env.prod `
    -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -f -
```

The permutation and bootstrap are seeded at 20260906, so their p-values reproduce exactly. Nothing
in this report changed any production code.

### What was not measured, and matters

- **The repeats' 55.2% is a per-signal rate at a 1:1 payoff, and it is not a P&L.** A cluster of
  four whose first two are stopped and last two reach T1 is flat before costs, and this report
  counts it as two wins and two losses at the signal level. The `wins minus losses` column in
  section 5.3 is the closest thing here to a P&L and it still assumes every signal is taken at one
  unit with no slippage and no partial fills.
- **The T1-first race says nothing about what happens past T1.** `capture.md` and class G are the
  documents for that.
- **The 2 AMBIGUOUS rows** are excluded from every denominator, per the scorer's convention. Both
  are cases where one minute bar holds the target and the stop, and minute bars cannot order them.

## 9. The gate predicate, read after the report was filed

The leg could not read `src/booksmart/ai/orchestrator.py`; I had fenced it off because another
agent was planning against it. Reading it is what the verdict was waiting on, so it is done here
rather than carried as an open item.

**The gate keys on a tracked signal row, not on a sent signal.** Measured 2026-09-06:

| claim | label | evidence |
|---|---|---|
| `MECH_POSITION_OPEN` fires off `_select_active_position(instrument)` | mechanism | `orchestrator.py:3545-3549` |
| That selector filters on status, instrument, side and at least one unhit target, and reads nothing about delivery | mechanism | `orchestrator.py:1123-1145` |
| A signal enters `_active_signals` before the event that drives delivery | mechanism | `orchestrator.py:1757` insert, `:1760` `SignalGenerated` publish, `:1782` attempt recorded as emitted |
| The dict is rehydrated from persisted payloads, which carry no send status | mechanism | `orchestrator.py:4157-4161` |

So the counterfactual in section 8 holds as written, and the verdict moves to **ADOPT on the
numbers**, with one constraint the implementation must carry.

**The constraint.** "Records and does not send" has to keep the `:1757` insertion and suppress only
the delivery leg. If it is implemented by skipping `:1757`, the gate stops seeing the suppressed
head, the 273 clustered `MECH_POSITION_OPEN` candidates become reachable, and the counterfactual
breaks in a direction nobody has measured. The existing ordering makes this cheap rather than
awkward: the insertion already precedes the publish, so the suppression point is the delivery
subscriber or a flag on the event, never the dict write.

**What is still the operator's call.** Adoption changes what the system sends to a trader, so the
decision is theirs even though the blocker is closed. Section 8's sizing advice stands: size the
expectation off the out-of-sample +18.0 pp and the bootstrap's +8.4 lower bound, not the discovery
week's +37.7.
