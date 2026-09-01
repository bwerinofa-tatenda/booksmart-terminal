# Emission conviction threshold: measurement and recommendation, 2026-09-01

**Status:** recommendation, awaiting the operator. Applying any of it is a live-emission-path change
on all three products, so none of it is mine to apply.

**Asked:** what is the most optimal emission conviction threshold.

**Answered:** there is not one to be had from this tape, and two independent instruments say so. The
conviction score does not order outcomes in the direction it claims. What follows is the
measurement, the controls that killed the first reading, and a recommendation that does not depend
on a threshold being fittable.

---

## 1. What was measured, and how

**Instrument.** The production `BiasLedger` and `emission_check`, driven over all 1,454 resolved rows
of `public.pattern_episodes`, spanning `2026-08-25T18:20:40Z` to `2026-09-01T05:09:58Z`. The
denominator is **103 active tape hours**, meaning distinct clock hours carrying at least one episode,
because the weekend is empty. That produced **1,451 gate evaluations**.

Evaluations are grouped by `(instrument, resolved_at)` and every side touched in the group is scored
once, which mirrors the C1 cycle rule in D454: one inbound event is one ledger evaluation, so
evidence sharing a stamp is complete before it is scored. This is the same instrument as ledger 8.26.
That reading covered 764 rows over 50.5 hours; this one covers 1,454 rows over 103 hours.

**Forward outcome.** Two statistics over `public.minute_bars`, both on a 60-minute horizon with the
reference taken as the last close at or before the anchor:

- **Favourable excursion**, from `research/episode_outcomes.py`, scored against that module's
  T3-scale bar. GC 9.00 points, ES 7.50, NQ 56.25.
- **A first-touch race.** Walking forward minute by minute, which bar is touched first: the T3
  distance with the episode's side, or the same distance against it. This is the decision-relevant
  statistic, because an emission names a side and a both-directions excursion test cannot say
  whether the named side got there first.

**Premise checks that passed.** `pattern_episodes.instrument` and `minute_bars.instrument` carry the
identical three labels (`ESU6`, `GCZ6`, `NQU6`), and the stored price ranges are right for each
product, so the forward join is not crossing products. Scorable coverage is 1,439 of 1,451 anchors.

---

## 2. The conviction distribution has moved since D464 set the thresholds

Pooled by side, per product, at every evaluation instant.

| product | n | p90 | p95 | p99 | max |
|---|---|---|---|---|---|
| ES | 755 | 0.414 | 0.494 | **0.804** | 0.981 |
| GC | 354 | 0.245 | 0.331 | **0.419** | 0.538 |
| NQ | 341 | 0.231 | 0.280 | **0.355** | 0.393 |

D464 set each product's threshold at that product's own p99, measured in ledger 8.27 over 61.8 hours.
Forty-one further active hours moved the statistic the thresholds *are*:

| product | p99 at 61.8h (8.27) | p99 at 103h | shipped threshold | move |
|---|---|---|---|---|
| ES | 0.884 | 0.804 | 0.88 | -9.0% |
| GC | 0.364 | 0.419 | 0.36 | +15.1% |
| NQ | 0.319 | 0.355 | 0.32 | +11.3% |

That is not a criticism of D464, which fixed a real defect: ledger 8.27 showed a single shared
constant is mechanically incapable of meaning the same thing on three products whose scales differ
by a factor of two to four. What it shows is that **a p99 fitted on 200 to 400 samples is not a
stable estimate**. At n=190 the p99 is close to the second-largest value, so it tracks the largest
excursion the window happened to contain.

Per product and side, for anyone re-fitting:

| product-side | n | p50 | p90 | p95 | p99 | max |
|---|---|---|---|---|---|---|
| ES LONG | 354 | 0.156 | 0.462 | 0.620 | 0.887 | 0.981 |
| ES SHORT | 401 | 0.174 | 0.376 | 0.440 | 0.507 | 0.693 |
| GC LONG | 124 | 0.062 | 0.159 | 0.190 | 0.232 | 0.266 |
| GC SHORT | 230 | 0.078 | 0.312 | 0.362 | 0.491 | 0.538 |
| NQ LONG | 173 | 0.065 | 0.202 | 0.253 | 0.321 | 0.375 |
| NQ SHORT | 168 | 0.105 | 0.251 | 0.288 | 0.355 | 0.393 |

---

## 3. The first reading, which the controls killed

Binning every anchor by conviction and taking the mean forward excursion produced what looks like a
strong result on two of the three products:

| product | [0.00,0.10) | [0.10,0.20) | [0.20,0.30) | [0.30,0.40) | [0.40,0.60) | [0.60,1.01) |
|---|---|---|---|---|---|---|
| GC hit rate | 47.6% | 48.2% | 64.3% | 52.9% | **85.7%** | |
| ES hit rate | 48.6% | 47.7% | 49.4% | 50.7% | 60.7% | **71.4%** |
| NQ hit rate | 37.0% | 24.0% | 19.4% | **7.7%** | | |

GC's mean excursion rises monotonically from 10.4 points to 45.1. ES's hit rate rises from 48.6% to
71.4%. Read alone, that says the threshold works and should be tuned rather than questioned.

**It is an artifact, and the control that shows it is one line of extra arithmetic:** score each
anchor's excursion **against** its own side as well as with it. If conviction predicts direction, the
with-side rises and the against-side does not. If both rise together, what is being detected is that
the market is about to move, not which way.

| product | band | with | against | hit with | hit against | edge |
|---|---|---|---|---|---|---|
| GC | [0.40,0.60) | 45.06 | 15.26 | 85.7% | **85.7%** | **0.0%** |
| GC | [0.30,0.40) | 23.50 | 19.34 | 52.9% | **76.5%** | **-23.5%** |
| ES | [0.60,1.01) | 8.81 | 9.20 | 71.4% | **76.2%** | **-4.8%** |
| ES | [0.40,0.60) | 9.23 | 12.53 | 60.7% | 52.5% | +8.2% |
| NQ | [0.30,0.40) | 23.60 | **165.79** | 7.7% | 61.5% | **-53.8%** |

GC's headline 85.7% is matched exactly by the against-side. ES's headline 71.4% is beaten by it. The
mechanism is visible in the clock: high-conviction anchors concentrate in the US cash session, where
both directions travel furthest. GC reaches conviction 0.30 or more in 11 of its 44 anchors at 14Z, 6
of 25 at 13Z, and 5 of 11 at 15Z. High conviction is, before anything else, a statement that it is
two in the afternoon.

---

## 4. The decision-relevant statistic: which bar is touched first

Excluding races that resolved neither way inside the horizon. 50% is the null.

| product | [0.00,0.10) | [0.10,0.20) | [0.20,0.30) | [0.30,0.40) | [0.40,1.01) |
|---|---|---|---|---|---|
| GC | 53% | 54% | 48% | 44% | 43% |
| ES | 56% | 51% | 52% | 46% | 56% |
| NQ | 52% | 34% | 28% | **12%** | |

**Anchors are not independent observations.** Consecutive anchors minutes apart share nearly the same
forward window, which is the trap ledger 8.26 already recorded once: fifteen crossings of 0.60 were
one 73-minute run. Collapsing each run to a single observation, where 30 minutes of silence starts a
new run:

| product | anchors >=0.10 | p | runs >=0.10 | p |
|---|---|---|---|---|
| GC | 58W/57L, 50% | 1.000 | 18W/17L, 51% | 1.000 |
| ES | 233W/222L, 51% | 0.639 | 16W/13L, 55% | 0.711 |
| NQ | 25W/57L, 30% | **0.0005** | 5W/19L, 21% | **0.0066** |

**GC and ES are exactly null.** Not weak, not underpowered in a way that hides a small edge: 51% and
55% at the run level, on 35 and 29 independent runs, with p-values of 1.00 and 0.71.

The clustering correction is worth seeing work. ES LONG at anchor level is 105 of 186, 56%, p=0.091,
which reads as a near-significant edge. At run level it is 14W/15L, p=1.000. The apparent
significance was 186 correlated readings of 29 events.

### The one thing that is not null, and the one pattern across all three

**NQ is inverted, and it survives the independence correction.** Five winning runs against nineteen
losing ones, p=0.0066. The low-conviction control band is clean, which is what argues against this
being an artifact of the week's direction: below 0.10 NQ LONG runs 48% and NQ SHORT 58%, both null,
while above 0.10 LONG runs 17% at anchor level. If NQ had simply trended, the low band would be
skewed too, and it is not. NQ also rose over the window, from 29,017 to 29,811, so a simple trend
artifact would hurt the SHORT side rather than the LONG one, and it is LONG that loses.

**Not measured and it matters:** splitting NQ by side loses the significance. LONG is 3W/10L
(p=0.092) and SHORT 6W/13L (p=0.167) at run level. Twenty-four runs is enough to see the inversion
and not enough to characterise it.

**The pattern across all three products, which is a hypothesis rather than a finding.** Run-level win
rate declines with the threshold on every product:

| product | >=0.10 | >=0.20 | >=0.30 |
|---|---|---|---|
| GC | 51% | 45% | 25% |
| ES | 55% | 48% | 29% |
| NQ | 21% | 10% | 0% |

Individually neither GC's nor ES's decline is significant. Three of three declining monotonically has
a plausible mechanism behind it: high conviction means high arrival density, high arrival density
means the detectors have been firing one way for a while, and a market already extended in that
direction mean-reverts more readily than it continues. That would make the threshold not merely inert
but pointed the wrong way. **It is stated here as the hypothesis to test, not as a result.** Testing
it is what the instrumentation half should be built to do.

---

## 5. Why nothing has emitted since arming, which is not a fault

The three products were armed at `2026-08-31T07:20:54Z` (D465). Since then:

| product | anchors | max conviction reached | its threshold |
|---|---|---|---|
| GC | 58 | 0.263 | 0.36 |
| ES | 154 | 0.499 | 0.88 |
| NQ | 34 | 0.251 | 0.32 |

**21 of the 103 active hours** fall after the arming instant, and not one product came within 0.09 of
its own threshold in them. Every arm the replay finds anywhere in the window falls on 08-25 to 08-28,
before arming. So the zero-emission record is fully explained by the tape and the thresholds
together. Nothing is broken, and no diagnosis is owed here.

What it does mean is that the armed system has seen roughly one active session, not a week, so the
live record carries no information yet either way.

---

## 6. What each threshold would deliver

Arms after the emitter's cap of three per product-killzone, over 103 active hours, scaled to a
115-hour trading week.

| threshold | GC delivered/wk | ES delivered/wk | NQ delivered/wk |
|---|---|---|---|
| 0.20 | 25.7 | 42.4 | 32.4 |
| 0.25 | 14.5 | 32.4 | 23.4 |
| 0.30 | 10.0 | 26.8 | 8.9 |
| 0.35 | 6.7 | 22.3 | 3.3 |
| 0.40 | 4.5 | 19.0 | 0.0 |
| 0.45 | 3.3 | 11.2 | 0.0 |
| 0.50 | 2.2 | 6.7 | 0.0 |
| 0.60 | 0.0 | 5.6 | 0.0 |
| 0.88 | 0.0 | 3.3 | 0.0 |

Shipped today: GC 5.6, ES 3.3, NQ 2.2 per week, or about eleven emissions a week across the platform.

---

## 7. Recommendation

A threshold on a score that does not order outcomes is a volume dial, not a confidence gate. So the
recommendation is not a fitted number, and offering one would claim a precision the measurement
refuses.

### 7.1 Disarm NQ

Set `emission_enabled: false` in `config/templates/nq-draft.yaml`.

Not because the inversion is proven, because it is not: it holds pooled at p=0.0066 and dissolves
when split by side. Because the decision is asymmetric. What is given up is 2.2 messages a week. What
is avoided is naming a direction on the one product whose only significant directional result points
the other way, during exactly the weeks the sample is being gathered. It is one line, and it reverses
in one line.

### 7.2 Leave GC and ES where they are, at 0.36 and 0.88

Do not lower them, and do not raise them.

Not lowering is the half worth explaining, because the sprint has a real reason to want a bigger
sample and lowering is how you get one. GC at 0.30 and ES at 0.45 would deliver 10.0 and 11.2 a week
instead of 5.6 and 3.3, which fills a hundred-emission sample in about five weeks rather than
eighteen. That is genuinely valuable, and section 4 is why it should still wait: it triples the rate
of a message that names a direction, at the moment the measurement says the direction is not
supported. The rate should rise after the message stops claiming what it cannot, not before.

Raising them is worse. It would be fitting to a null, and it would push the delivered rate toward
zero, which is the state that has already blocked DE-2, DE-3, DE-5 and this question.

### 7.3 The lever is the framing, and it is the operator's

The emission stores `signal_type: LONG` or `SHORT` and renders `Conviction 0.45 against a 0.36
threshold`. Both read as a confidence in a direction. The measurement says the number is a confidence
in **activity**: it tracks arrival density, and arrival density tracks the cash session.

The recommendation is to reframe the message as a tape-state line. Lead with the changelog the ledger
already produces, which is true and useful as it stands (`long case 0.34, up from 0.22:
STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10)`), drop the directional headline, and stop printing the
conviction beside its threshold as though the pair were a confidence.

**This is prose a trader reads, so it is the operator's call and not mine.** It is also the gate on
7.2: if the reframing ships, lowering GC to 0.30 and ES to 0.45 becomes right on the same day, and
the sample the whole of P8 is blocked on starts accruing at twice the rate.

### 7.4 Re-measure point and decision rules, fixed in advance

Re-run this measurement at **300 active hours**, about three more trading weeks. The rules are
written now so the next session checks them rather than re-arguing them:

- **NQ's inversion holds** at 40 or more independent runs with p<0.05: it is a real inverted signal,
  and the question stops being whether to disarm and becomes what the detectors are reading
  backwards. Raise it as a finding, not as a config change.
- **NQ's inversion dissolves** to inside 45% to 55% at the run level: re-arm at its own p99 and treat
  7.1 as spent.
- **GC or ES moves off 50% by more than 10 points** at the run level with p<0.05: the score orders
  outcomes after all, the threshold becomes fittable, and this document is superseded.
- **All three stay null:** the ledger score is a session-activity detector that has been named a
  conviction, and the honest response is to say so in the record and stop thresholding it as though
  it were a bias.

---

## 8. Reproducing this

The probes are throwaway and live in the session scratchpad rather than in `scripts/`, because the
session that ran them is at max effort and may not add tracked code. Promoting the replay to a
tracked instrument is the first item the instrumentation-half plan should carry: this measurement
wants to be re-run on a schedule, and 7.4 sets a date for it.

The pieces it is built from are all in the tree already: `BiasLedger` and `emission_check` from
`src/booksmart/episodes/ledger.py`, `favourable_excursion` and `t3_distance` from
`src/booksmart/research/episode_outcomes.py`, and the two tables `public.pattern_episodes` and
`public.minute_bars`. The first-touch race is the only piece with no home yet.

Neighbouring records: ledger 8.31 carries the market fact. Ledger 8.24, 8.26, 8.26a and 8.27 are the
lineage this extends, and 8.23 is why none of it may be turned into a rate claim. D464 set the
thresholds this re-measures and D465 armed them.
