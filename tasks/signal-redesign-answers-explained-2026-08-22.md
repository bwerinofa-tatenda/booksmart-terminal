# The 25 answers, explained

**Companion to `docs/work-inventory.md` D372 and to the "The Regime Cascade" artifact.** Those two
record *what* was ruled. This records *why*, one entry per question, including the option that was
rejected and what would reopen the answer.

**Written 2026-08-22.** All 25 questions were posed in parts four and five of the artifact and
answered the same day.

---

## Before the entries: who decided what

⚠️ **Twenty-four of the 25 are desk recommendations that the operator ratified, which leaves the
reasoning with me and not with the operator.** D298 is explicit that ratifying is not authoring, and
it is not review either: agreeing to a recommendation is agreeing to the reasoning I claimed to have
already done. So every "Why" below is mine to defend, and every one that turns out wrong is mine.

**One answer is the operator's own: Q-SVI.3**, and it was a third option neither side had listed.
That entry says what my two options got wrong.

**Two answers have since been superseded**, Q-LGT.1 and Q-LOAD.2, and both are marked in place rather
than rewritten. In each case what failed is worth more than the replacement, and the two failed in
different ways: Q-LGT.1's *reasoning* was refuted by a measurement, and Q-LOAD.2's *premise* was
withdrawn while its reasoning stood. Collapsing those two into "it was wrong" loses the only part
worth carrying.

### The index

| Question | Kind | Deferred as | One line |
|---|---|---|---|
| Q-LIQ.1 | ratified | none | ABSORPTION heaviest, far states carry location only |
| Q-LIQ.2 | ratified | DE-6 | Holding time is the normalizer; episodes take a tighter near cut |
| Q-LIQ.3 | ratified | none | Far stacks join `heatmap_targets_ranked` |
| Q-LIQ.4 | ratified | none | Generalize the S1-S6 machine, do not build a parallel one |
| Q-ABS.1 | ratified | DE-2 | Reclaim boundary ships as a stated prior, fitted from replay |
| Q-ABS.2 | ratified | none | REJECTED is worth roughly double a HELD |
| Q-ABS.3 | ratified | none | Fizzle counts reach the context as a base rate |
| Q-ABS.4 | ratified | DE-3 | Fold the flow-absorption detector in log-only, then judge it |
| Q-SVI.1 | ratified | none | An event resolves it, so no timeout constant enters the design |
| Q-SVI.2 | ratified | none | Instant regime for episode timestamps, confirmed for bias |
| Q-SVI.3 | **operator's own** | DE-1, closed | Measure per session; the measurement said change nothing |
| Q-DLT.1 | ratified | DE-9 | Divergence floors become measured percentiles per session |
| Q-DLT.2 | ratified | none | Session CVD gets a seat, day-anchored not killzone-reset |
| Q-DLT.3 | ratified | none | Firmness on the card, on the divergence window |
| Q-LGT.1 | **superseded** | DE-4, closed | The percentile arm never binds; the static 20 stays |
| Q-LGT.2 | ratified | none | High-HHI burst outranks a single large print |
| Q-LGT.3 | ratified | DE-5 | Clocks scale with the session; log 60 s and 300 s now |
| Q-VP.1 | ratified | DE-7 | Acceptance is closes outside plus volume built |
| Q-VP.2 | ratified | none | Session-anchored profile wins once the session is mature |
| Q-VP.3 | ratified | none | Value stays voteless, a map by design |
| Q-OPT.1 | ratified | none | Keep the fade asymmetry, build no mirror |
| Q-OPT.2 | ratified | none | The gamma walls join the shared level grid |
| Q-OPT.3 | ratified | none | Weight the options dimension per product |
| Q-LOAD.1 | ratified | DE-8 | Arming requires two or more same-side bursts |
| Q-LOAD.2 | **superseded** | DE-14/15/16 | Premise withdrawn: emission arms inside the sprint |

---

## The five shapes that recur

Reading the 25 together, most of them are instances of five patterns. Naming the patterns is more
useful than the individual answers, because the next question in each family will land on one.

**1. State the prior, ship it, log both definitions, fit it later.** Q-ABS.1, Q-LIQ.2, Q-LGT.3,
Q-VP.1 and Q-LOAD.1 all take this shape, and Q-DLT.1 is its close cousin. It comes straight from the
F16 register's own design rule, *persist the primitives, derive the classifications*: the event rows
carry `distance_ticks`, the raw volume delta, the traded volume and the window, so a boundary stays
fittable by query instead of asserted forever. The point of the pattern is that it converts an
argument into a measurement without blocking the build on the measurement.

**2. Computed and discarded.** Q-LIQ.3, Q-ABS.3 and Q-DLT.2 are wiring, not design. In each case the
system already computes the fact and throws it away: `MAGNET_TARGET` names a target at its own price
and feeds no target list; fizzles are detected and explicitly never emitted; the session CVD is
computed, persisted, and read by nothing in the decision path. These are the cheapest three answers
in the set and probably the highest value per line changed.

**3. Reuse the working machine.** Q-LIQ.4 and the second half of Q-VP.1 both refuse an attractive
rebuild or unification. The design principle is *grow in layers*: never trade a working product for
unfinished complexity. A parallel episode engine would disagree with S1-S6 on some tape, and then we
own two answers to one question with no arbiter.

**4. Asymmetric trust.** Q-OPT.1 states it outright and Q-LOAD.1 relies on it: what an input is
allowed to do should depend on how far it can be trusted, and **subtracting conviction fails safe
while adding it fails open**. A crude input may veto. The same input may not promote.

**5. Against what?** Q-LIQ.2, Q-ABS.1, Q-LGT.3 and Q-DLT.1 are all the same question in different
clothing: a threshold is meaningless until you say what it is measured against. The answer is
consistently a measured percentile or a fraction of measured travel, never a bare constant. Q-LGT.1
is the counter-example that proves the rule has limits, and it is the one that got superseded.

---

## 4.1 · Liquidity and its dynamics

### `Q-LIQ.1` Weights for the five marker states

> Weights for the five states as episode evidence. My lean: ABSORPTION heaviest (rarest,
> prints-confirmed), DEFENDED_LEVEL and PULL_UNFILLED mid, the two far states carrying location only.

**Answer.** As leaned.

**Why.** The ordering falls out of two facts that are already measured, not out of taste.

*Rarity plus confirmation.* ABSORPTION is the rarest of the five, 883 of 8,306 classified markers at
10.6%, and it is the only one whose direction is confirmed by prints rather than inferred from the
book alone. It is also the one that **inverts** the naive depth read: a bid vanishing near price
looks bearish on any ladder, and when it was eaten rather than cancelled it is bullish. A state that
carries information a depth display actively hides is worth more than one that agrees with it.

*The distance test.* MAGNET_TARGET and INTEREST_FADING are far by construction, and ledger 1.2 rules
that a far level publishes no direction at all. That is not modesty about our opinion, it is a claim
that the opinion is untestable: price will not go near enough to ask whether the stack was real. So
the far states carry **location**, which is genuinely useful and is what Q-LIQ.3 goes on to wire up,
and no directional evidence.

DEFENDED_LEVEL and PULL_UNFILLED sit in the middle because both are near, therefore testable, and
both are single-sided book facts without print confirmation. The F16 asymmetry argues for putting
DEFENDED_LEVEL slightly above PULL_UNFILLED, since a stack commits capital at a price while a pull
withdraws one for free, and in liquid futures most resting orders die by cancellation, so the stack
is the rarer act. That is a real argument and it is not strong enough to split the tier before the
episodes measure it.

**Rejected.** A flat weighting, which throws away the rarity and confirmation distinctions the
detector already draws. And weighting by frequency, which is the intuitive move and is exactly
backwards: it would put DEFENDED_LEVEL top at 35.1%, when frequency is the denominator, not the
evidence.

**The honest caveat.** Ledger 1.3 says it plainly. None of the five is validated against outcomes,
because BookSmart records no trades and there is no outcome column to join against. Every weight here
is mechanism reasoning, and replacing it with measurement is the bias ledger's job.

---

### `Q-LIQ.2` Is holding time the right normalizer, and should episodes cut tighter?

**Answer.** Holding time is the right normalizer, and the episode layer takes a tighter near cut than
the marker does, fit by query. **DE-6.**

**Why holding time.** "Is this level near enough to matter" is only answerable relative to how long
you intend to be in the trade. A level one half-hour's normal travel away is reachable; one several
times that is scenery. The measurement backs it: all three near cuts (ES 32, NQ 250, GC 100 ticks)
land within 4% of that product's median half-hour high-low travel.

**And the hedge that comes with it.** Ledger 1.4 records that nobody wrote down whether the three
cuts were chosen that way on purpose, so the agreement across three products may be a coincidence of
three separate judgement calls rather than a designed rule. The measurement stands either way. The
intent behind it does not, and it would be dishonest to cite the agreement as evidence of a
principle when it may be evidence of luck.

**Why the episode layer cuts tighter.** The two layers are doing different jobs. The marker layer
classifies all book activity, so its near cut is a relevance filter over everything. An episode is a
claim that a tactical sequence is resolving **now**, and a level at the outer edge of half-hour reach
cannot participate in a sequence that resolves in minutes. Same normalizer, shorter horizon,
therefore tighter cut.

**Why deferred rather than picked.** The primitives are persisted, so the boundary is a query. DE-6's
gate is almost nothing: the F16 rows already exist and it becomes runnable the moment the episode
layer logs.

---

### `Q-LIQ.3` Should far stacks join `heatmap_targets_ranked`?

**Answer.** Yes.

**Why.** This is a wiring defect rather than a design choice, and it is worth being blunt about that.
MAGNET_TARGET's definition **is** "its own price is a target", which is the entire content of the
state, and today it feeds no target list, because targets come from the clustering path instead. The
system computes the fact and drops it on the floor.

It is also nearly free. `heatmap_targets_ranked` already qualifies a level as a target when it is
medium or far away, so a far stack is already the right shape for that list, plus a reason.

**Rejected.** Leaving it alone on the grounds that the clustering path already finds targets. It
finds them by a different route. A far stack is independent evidence about the same price, and
publishing it is what the state exists to do.

⚠️ **The caution that has to travel with this one.** Targets, tiers and COB blocks skip the vote and
act later in construction, where they place stops and targets, and `_recipe_stops` reads
`required_stop` off every offered candidate with no construction gate. So adding a target source
**moves live geometry**. That is the same property that made F8a the operator's call rather than a
coding one, and this change is owed the same care.

---

### `Q-LIQ.4` Generalize the S1-S6 machine, or grow a parallel one?

**Answer.** Generalize it. Same shape, more patterns.

**Why.** The level-reaction machine is the one place in the running system where a named tactical
sequence, rather than a snapshot, is already the output. It walks TRACKING to APPROACH to TEST, then
REVERSAL_WATCH or BREAK_TEST, then one of ten terminal states. That is exactly the shape the episode
layer needs, and it is running in production with its acceptance semantics already worked out.

Two independent reasons to reuse rather than rebuild:

*Two answers, no arbiter.* A parallel machine reading the same events would disagree with S1-S6 on
some tape. At that point the system holds two verdicts about one level with nothing to adjudicate
them, and every downstream consumer has to pick. That is a worse problem than any awkwardness in
generalizing an existing machine.

*The overlap is already visible.* The worked example says it directly: S3, the trap, is
STOP_RUN_RECLAIM's cousin seen from the book's side. Building a second machine means shipping two
implementations of the same pattern on day one.

**Rejected.** A clean-sheet episode engine, which is the more attractive design on paper and is
precisely the trade the design principles forbid: a working product for unfinished complexity.

---

## 4.2 · Absorption

### `Q-ABS.1` Define the reclaim for the stop-run episode

**Answer.** Ship a stated prior: penetration depth as a fraction of median half-hour travel, plus a
close-back deadline. Log it, then fit it from replay. **DE-2.**

**Why a prior rather than an answer.** The two open parameters are the entire difference between "a
run on stops" and "a breakout that pulled back", and there is no way to derive that boundary from
mechanism. It is an empirical question about this tape, and answering it from the armchair would be
inventing a number and then defending it.

**Why the prior's shape matters.** Penetration depth is expressed as a fraction of median half-hour
travel rather than in ticks, so it carries across products for free, the same normalizer Q-LIQ.2
just ratified. A tick constant would need three values and three future arguments.

**Why a prior is safe here.** Both failure directions are loud. Too shallow, and every pullback from
a breakout is labelled a stop run, which shows up immediately as a flood of episodes. Too deep, and
the real ones are missed, which shows up as a detector that never fires. Neither error is silent,
which is what makes shipping a guess acceptable. Contrast Q-LOAD.1, where a wrong prior corrupts a
base rate quietly.

**Gate.** Replayed absorption episodes carrying both primitives.

---

### `Q-ABS.2` How to weigh `REJECTED` against `HELD`

**Answer.** REJECTED is worth roughly double a HELD as reversal evidence.

**Why.** The two events prove different things about the defender's remaining capacity, and remaining
capacity is exactly what the next test asks about.

HELD proves **sufficiency**: the defender had enough to stop the aggression. Final displacement
inside 3 ticks, never broke 5, and refilled at least half of what was taken. REJECTED proves
**surplus**: the aggressor was not merely stopped but pushed back through their own price. Surplus is
a strictly stronger claim, and it is a claim about what is left rather than about what was spent.

**Why roughly double and not more.** It is a prior, and the honest state of knowledge is "clearly
more, not clearly much more". Naming 5x would assert a precision nothing here supports.

**Rejected.** Equal weighting, which discards a distinction the detector already draws at no cost.
And a large multiple, which is unearned.

**The caveat this creates.** Both are events, so both are conditioned on having fired. Q-ABS.3 is what
supplies the denominator, and without it this weighting is a ratio between two conditional
quantities with no base.

---

### `Q-ABS.3` Should fizzle counts reach the context as a base rate?

**Answer.** Yes.

**Why.** This is the highest value per line in the absorption family. Today fizzles (bursts that
qualified and then resolved into nothing) never emit and never reach the context. So the stream the
model sees is **all drama and no denominator**, and any probability attached to "absorption at this
level" is conditioned on an event having fired rather than on how often firing means anything.

"Six bursts died at this level before this one held" changes the read of the seventh completely, and
it can move it in either direction. It can mean the level is genuinely contested and was finally paid
for, or it can mean the level is a magnet for failed pushes and this one will fail too. Both readings
are useful and neither is available today.

**Cost.** One field. The fizzles are already detected; they are explicitly discarded.

**Rejected.** Nothing substantial. The only argument against is prompt volume, and the payload is one
integer.

---

### `Q-ABS.4` Fold the flow-absorption detector in, or retire it?

**Answer.** Fold it in, log-only at first, then evaluate whether it adds anything the book-based
detector does not, and retire it if not. **DE-3.**

**Why not retire it now.** It is a genuinely independent instrument: delta against returns on 5- and
10-minute windows, with no book input at all. The book-based detector could be blind in exactly the
conditions the flow one sees, and nobody has compared them. Retiring an independent second opinion
because it is currently unwired is throwing away the answer along with the question.

**Why not fold it in and trust it.** A second absorption source that mostly agrees is a double count,
which is the same error the FLOW dimension collapse exists to prevent: `svi` and `cumulative_delta`
are one vote because they are two transforms of one signed-volume series. Adding a correlated
absorption signal would manufacture confluence out of one observation.

**So the answer is the measurement, not either verdict.** Fold in, log-only, measure the marginal
contribution, act on the result.

⚠️ **This is the row the operator named when making the D373 rule**, and that is the point of it. "We
will evaluate this later" is the most reliably forgotten sentence in the repository, and it decays
into "never evaluated" unless it has a home that gets swept on its own.

**Gate.** Detector folded in, log-only, over enough sessions to separate the two.

---

## 4.3 · Svi

### `Q-SVI.1` Duration, magnitude, or event?

**Answer.** A level breaking or holding is what resolves it. Not a duration and not a magnitude.

**Why.** The question was where a read flips from "continuation loading" to "trap being set" when
one-sided pressure runs for many buckets with no price progress.

A duration answer requires a timeout constant, and a timeout constant is a claim that the market has
a clock. It does not. A magnitude answer has the same defect one level up: it claims there is an
amount of pressure past which the meaning changes, independent of what the pressure met.

An **event** answer is falsifiable at the moment it happens, and the verdict is already computed. A
level breaks or holds. HELD and BROKEN are recomputed against the live book; the S1-S6 terminal
states name the resolution; the reclaim is observable.

**The consequence worth stating on its own: no timeout constant enters the design.** Every constant
we do not introduce is a future DE row we do not owe, and this family would otherwise have needed one
per product.

It is also consistent in two directions. It matches the loading family's shape, where LOADING never
emits and exists only to change what the next event means. And it matches SVI's own character:
ABSORBING is defined as pressure and price return moving against each other, which is a standing
condition rather than a countdown.

---

### `Q-SVI.2` Instant regime or confirmed regime?

**Answer.** Instant for episode timestamps, confirmed for bias updates.

**Why the split rather than one choice.** The two consumers want opposite properties, so any single
answer is wrong for one of them.

An **episode timestamp** is a claim about when something happened. The confirmed regime needs three
consecutive bucket closes to publish, two when escalating toward ABSORBING or TRENDING, so it is late
by construction. Stamping episodes with it would place them minutes after the fact and corrupt every
sequencing question the ledger asks, and sequencing is the whole point of the ledger.

A **bias update** is a claim about a standing state. There the hysteresis is the feature, not the
cost: it is what stops the ledger flip-flopping, which §5.4 names as one of the two real design costs
of the redesign.

Fast clock for *when*, slow clock for *what is true*.

**Rejected.** One regime for both. Instant everywhere makes the bias noisy and reintroduces the
flip-flop problem the decay constants exist to solve. Confirmed everywhere makes every episode late.

---

### `Q-SVI.3` The operator's own call

> Is a 400-contract bucket the right clock for GC, or should the episode layer read a faster
> sub-clock during killzones?

**Answer, and it is the operator's, not mine.** A third option neither side listed: session specific,
measure and decide the most optimal bucket size for each session for each product.

**What my two options got wrong.** Both of them (keep 400, or add a faster sub-clock in killzones)
assumed the bucket size has to be chosen once, by argument, and shipped. Both would have produced a
change. The third option refused the framing and asked for a measurement instead.

**What the measurement found, and it refuted the premise underneath the question.** A 400-contract
bucket carries a near-constant **340 to 370 prints in every session** on GC and NQ. So the volume
clock is already doing the job a per-session size would have done: it delivers constant information
per bucket by construction, which is the entire reason to run on a volume clock rather than a wall
clock. What stretches overnight is only wall-clock duration, GC 6.2 minutes in Asia against 3.9 to
4.0 elsewhere, ES 4.1 against 0.3.

**Outcome.** No per-session bucket sizes. The 400 bucket stays. The slower overnight clock is the
volume clock doing its job and is accepted rather than corrected. **DE-1 closed the same day it
opened.**

**Reopen only** if the operator's latency preference changes, and then explicitly as a noise-for-speed
trade, not as a fairness fix. The fairness framing is the one the measurement killed.

🔑 **Why this entry is worth more than its own answer.** Two well-argued options both pointed at a
change; one query said change nothing. The cost of the query was minutes. This is the cleanest
example in the set of the difference between reasoning about a mechanism and measuring it.

---

## 4.4 · Cumulative delta

### `Q-DLT.1` Which timeframes to trust for divergence

**Answer.** Re-express the 5m/200 through 1h/800 floors as measured percentiles per session bucket
rather than as constants, and confirm which horizons are worth acting on. **DE-9.**

**Why.** The floors are constants doing a statistical job. "Heavy" is a statement about a
distribution, and the distribution moves with the session: an 800-lot hour in Asia is not an 800-lot
hour in New York. As constants they encode a single prior, in practice a New York one, and apply it
everywhere.

**Why this bites rather than being a tidiness point.** The floor is a **gate**. `|delta|` must clear
it before the reward check runs at all. So a floor too high for a quiet session means the classifier
is silent exactly when a modest delta is genuinely informative, and a floor too low for a busy
session means everything reads as heavy and the state stops discriminating. Both failures are silent,
because a classifier that did not run looks identical to one that ran and found nothing.

**The second half of the question is separate and also real.** Seven timeframes are computed, and
DIVERGENT on any single one wins outright without needing a majority. That makes the horizon set a
live decision rather than a display choice: each additional horizon is another chance for one
divergence to carry the whole verdict.

⚡ **DE-9's gate is nothing. It is runnable today** against stored delta history, and it is the one
deferred evaluation in this set with no precondition at all.

---

### `Q-DLT.2` Should the session CVD get a seat, and is the killzone reset right?

**Answer.** Yes, as a running session-conviction input, and day-anchored rather than killzone-reset.

**Why a seat.** The classifier reads only the rolling windows. So "buyers have been net long all day"
is invisible to the vote even though the tracker computes it, persists it, and nothing in the
decision path reads it. That is the same computed-and-discarded shape as Q-LIQ.3, and it is the
longest-memory flow fact the system holds.

**Why day-anchored.** A killzone reset erases exactly the accumulation the input exists to carry. The
input's entire value is that it is long-memory; resetting it four times a day turns it into a fourth
instrument measuring roughly what the rolling windows already measure, which is a double count rather
than a new dimension.

**Cheap, because both already exist.** The tracker keeps a killzone CVD resetting at each of the four
boundaries and a full-session CVD resetting once a day at the Sydney open. This is a choice between
two accumulations that are already computed, not new machinery.

**Rejected.** Killzone anchoring, which is defensible as "each session has its own story" and loses
on the mechanism above. If a per-killzone view is wanted later it should be an additional column, not
a reset of the day-anchored one.

---

### `Q-DLT.3` Firmness on the card, and over which window?

**Answer.** Yes, over the same window the divergence read already uses.

**Why the number.** Delta only means something against what it bought. The reward check already
encodes that qualitatively as REWARDED, DIVERGENT, and UNREWARDED. Firmness is the same idea as a
continuous quantity: the same 800-lot hour that moves gold four points in Asia moves it one point into
a New York wall. That difference is the trade, and today it is invisible because the classifier
reports only which side of the floor the pair landed on.

**Why the same window.** A new window means a new set of floors, a new set of percentiles, and a new
DE row; it drags Q-DLT.1's whole calibration problem along behind it. Reusing the divergence window
makes firmness **a second column on an existing row rather than a new clock**, and it makes the two
directly comparable, which is most of the value.

**Rejected.** A dedicated firmness window tuned on its own. More precise in principle; buys an entire
calibration problem for a number whose job is comparison.

---

## 4.5 · Large trades

### `Q-LGT.1` Static threshold or percentile of session? (Superseded)

**Answered as** `max(static floor, session percentile)`.

**The reasoning at the time.** A static 20 on GC means a quiet Asian session surfaces nothing, and
intent expressed in a quiet session is arguably more informative rather than less, because it is a
larger share of what is trading.

**Then the check ran the same day, on the operator's "lets run it", and killed it.** p99 of print size
is 3 to 7 lots on every product and every session, against a floor of 20 which itself sits at about
p99.95. So `max(20, p99)` is 20 always: **the hybrid is a constant in costume.** And a percentile set
high enough to ever bind would be estimated from a session's top handful of prints, which is noise
rather than a threshold.

**What was actually wrong with my reasoning, stated precisely.** I assumed sessions differ in print
**size**. They barely differ in size at all. What differs overnight is print **rate**, and a
percentile of size cannot see a rate difference. The whole recommendation rested on a property of the
distribution that I had not looked at.

**Outcome.** The static 20 stays, the hybrid is not built, and DE-4 was struck the day it opened.
Finding recorded in `docs/market-dynamics-ledger.md` 7.11.

🔑 **This is the entry D298 was written about.** The property the recommendation depended on, whether the percentile arm
ever binds, was one query away, and I offered the recommendation without running
it. That the operator ratified it does not move any part of that to them.

---

### `Q-LGT.2` One 100-lot print, or five 20-lots in the same burst?

**Answer.** A high-HHI burst outranks a single large print, which outranks a low-HHI crowd burst of
the same volume.

**Why.** The ordering is a claim about intent, not about size, and HHI is the instrument that
separates them. A Herfindahl index near 1.0 over same-side burst volumes in a rolling 300-second
window says **one actor is working a meta-order**: persistent intent, which tends to continue, and
which is the only one of the three a signal can be positioned ahead of. A low HHI on the same volume
is a crowd arriving at once, usually news, and usually mean-reverting once the crowd is done.

The single large print sits in the middle because it is unambiguous size carrying no information
about repetition. One print is one decision. A high-HHI burst is a decision being executed over time,
which is a stronger statement about intent and a weaker one about urgency.

**This also sets up Q-LOAD.1.** A campaign is repetition, and HHI is the repetition measure that is
already live.

⚠️ **Note what this answer actually requires.** The meta-order fields (concentration, prints,
duration) reach the prompt today and **play no part in the classification**. So this is a wiring
instruction as much as a weighting.

---

### `Q-LGT.3` Are 60 s and 300 s the right follow-through clocks?

**Answer.** The clocks scale with the session; log both 60 s and 300 s now and fit later. **DE-5.**

**Why scale.** Both are wall-clock windows on a market whose activity rate varies by session. The same
window contains different amounts of tape at different hours, so "follow-through inside 60 seconds"
is a materially different test overnight than at the New York open.

**The sharper risk I named was emptiness, not optimality.** Overnight on GC a 60-second window can
contain zero subsequent prints, and **no data then pools into the same bucket as no follow-through**.
Those are opposite facts wearing one label, and it is the same error shape ledger 1.2 names: a
neutral tag can mean "no opinion" or "an opinion of a kind this column cannot hold", and a reader who
cannot tell them apart is losing information without knowing it.

✅ **That half ran and was refuted.** Of 487 GC prints at or past 20 lots over 21 days, zero were
followed by an empty 60-second window, or even an empty 10-second window, in any session. The
clocks are never data-starved at this threshold. So the sharper risk was not real, and what remains
is the plain optimality question.

⚖️ **A third 600 s clock was proposed by the operator the same day and declined on my recommendation,
ratified.** The starvation case is refuted, and GC's Asia is only about 1.5x slower than its New
York, so any session stretch the fit finds is about 1.5x, which the existing 60/300 pair already
brackets. A third clock would add a column and no discrimination.

**The fit half stays open**, gated on logged episodes.

---

## 4.6 · Volume profile

### `Q-VP.1` Define acceptance for the break-accept episode

**Answer.** Consecutive closes outside the edge plus volume built. Ship the prior and fit it from
replay. The reaction machine's existing 120 s / 150 contracts stays for the S-patterns. **DE-7.**

**Why closes rather than elapsed time.** Acceptance is a claim that the market changed its mind about
fair. A close outside the edge is the market's own periodic verdict on that question. Elapsed time
outside the edge is a claim about a price path that could be a single wick, and it counts the same
whether price sat there or passed through.

**Why volume built is the second half.** A close with no business behind it is a probe, not
acceptance. Value is defined by where business got done, so a definition of leaving value that does
not mention volume is measuring the wrong thing.

**Why not unify with the reaction machine's 120 s / 150 contracts.** The S-patterns work, are tested
against production tape, and their gate is tuned for a different question: did this level's test
resolve, not has value moved. Unifying would be refactoring a working component to satisfy a symmetry
nobody asked for. *Replace, do not accumulate* applies to a path you have superseded, and this is not
one.

So two acceptance definitions coexist deliberately, each owned by the machine that needs it. That is
a real cost in comprehension, and it is smaller than the cost of destabilizing S1-S6.

**Gate.** Replayed value-edge episodes.

---

### `Q-VP.2` Rolling 120 minutes, or session-anchored?

**Answer.** The session-anchored profile matters more once the session is mature.

**Why.** A rolling window forgets the morning, and the morning is the memory that value exists to
hold. Value's job in this stack is to be the **slowest** instrument, the market's record of where
business actually got done. A two-hour rolling window is not much slower than the 1h delta window, so
as the session matures it stops being a distinct instrument and starts duplicating one we already
have.

**"Once mature" is load-bearing, not hedging.** Early in a session there is no session profile worth
reading, and the system already says so: below `min_occupied_bins` (GC 16, ES 20, NQ 18) the settled
value-area boundaries publish as `None` rather than as an estimate someone might read as provisional.
So the developing window is right early and wrong late, which makes the answer a **handover** rather
than a replacement.

**Rejected.** Dropping the developing profile. It is the only value read available before the
participation floor is cleared, and it persists across the daily session reset, which is exactly what
makes it useful in the first hour.

---

### `Q-VP.3` Should the `F8b` classifier vote?

**Answer.** Voteless. A map by design.

**Why, in one line.** Value answers where you are, not what to do, and every other stream describes
behaviour relative to the agreement that value records. A stream that is the frame should not also be
a vote inside the frame.

**And there is a hard mechanical reason, which is why VP was removed from the vote originally.**
Value edges and book liquidity concentrate at the same prices. A VP vote beside the BOOK-LIQUIDITY
vote would frequently be one observation counted twice, the identical defect that the FLOW collapse
prevents for `svi` and `cumulative_delta`. Four is the live ceiling on the dimension count and the
conviction ladder is scaled against it, so a fifth correlated vote would inflate confluence without
adding independence.

**It costs nothing, because the map already acts twice.** The directive reads VAH, VAL, and POC
directly for its spatial tests, the mid-value veto among them, and the value-reject detector feeds the
candidate menu where a rejection at the edge becomes tradeable geometry. "No voice and two hands" is
the accurate description.

⚠️ **What this answer does not say: it does not say F8b is unnecessary.** The classifier today has no
undegraded return path on any branch, so the VP slot is always a degraded abstention, and R8 reads
the finding's **state**. That is what made F7 necessary: R8's own escape clause was dead code
because the state is never CONTINUATION. So VP needs a real classifier for its state and does not
need a vote, and those are separate things.

---

## 4.7 · Options and hedging pressure

### `Q-OPT.1` Build the mirror, or keep the fade asymmetric?

**Answer.** Keep the asymmetry. No mirror.

**Why.** The regime call is, in full:

```
if total_gex >= 0: MEAN_REVERSION
else:              MOMENTUM
```

That is the sign of one number and nothing else. It is a climate reading with wide error bars, not a
signal.

**A blunt instrument may be trusted to subtract conviction and may not be trusted to add it, because
the two failure modes are not symmetric.** Subtracting fails safe: the worst case is a signal we did
not take. Adding fails open: the worst case is a signal we took, at a size we would not otherwise
have taken, on the strength of one sign bit.

**This generalizes and is worth carrying beyond options.** An input's required precision depends on
the direction it pushes. Vetoes and fades can be cruder than promotions.

**Rejected.** The mirror, which is the symmetric and intellectually tidier answer. Symmetry is not a
reason.

**What would reopen it.** If the GEX computation ever gains error bars (a magnitude, a distance from
zero-gamma, a confidence), the mirror becomes arguable. Today it is one bit.

---

### `Q-OPT.2` Should the gamma walls join the shared level grid?

**Answer.** Yes.

**Why.** The walls are already spatial inputs sitting beside the value area, so the grid is where they
belong. Keeping them separate means a defended level **at** the put wall and a defended level in open
space score identically, which is plainly wrong: the biggest gamma strikes act like gravity, so a
defence there has a mechanical reason to hold that a defence in open space does not.

It is a grid membership change rather than new computation.

⚠️ **Same caution as Q-LIQ.3.** The level grid feeds construction, which places stops and targets.
Adding members moves live geometry.

⚠️ **And a second caution specific to gold.** GC's chains carry monthly expiries only through the bridge, so its
walls move slowly. A slow-moving wall is both more stable and more stale, and those are not the same
property. That is Q-OPT.3's subject.

---

### `Q-OPT.3` Weight the options dimension per product?

**Answer.** Per product.

**Why.** The two paths are not the same instrument wearing different symbols. GC arrives through the
Rithmic bridge, carries monthly expiries only, and is thin. ES and NQ arrive through CBOE with a
dealer-flow enrichment (zero delta, net vanna, net charm) that gold never gets at all. So ES and NQ
see a **strictly richer field**, and a uniform weight would treat a thin chain of monthly expiries as equal
evidence to an enriched one.

**Rejected.** Uniform weighting on grounds of simplicity. It is simpler and it is wrong in a knowable
direction, which is the worst kind of simple: the error is not random, it systematically overweights
the weakest chain.

**Consequence for the rollout, and this is one of the reasons DE-16 exists.** ES and NQ are not GC
with a different symbol, so a good GC arming result does not transfer automatically. NQ carries a
second asymmetry on top: `nq.py` sets `rth_only=True`, so its options dimension is dark overnight and
all weekend after any restart, while ES runs near-24x5.

---

## 5.7 · The loading family

### `Q-LOAD.1` What counts as a campaign?

**Answer.** Arming requires two or more same-side bursts within a window. **DE-8.**

**Why.** A campaign is repeated by definition. One qualifying burst is an event; two same-side bursts
inside a window is a pattern of behaviour, and the loading family's entire claim is about behaviour
over time rather than about any single print.

**And single-burst arming poisons the base rate.** §5.7 names the honest risk directly: a string of
large same-side prints in a quiet tape is also a losing whale exiting, a spread leg, or roll flow.
One-burst arming admits every one of those.

**The cost in each direction, because it is not symmetric.** Two-burst arming is later and rarer:
fewer arms, each better founded. One-burst arming is earlier and noisier. Since loading never emits
on its own and only changes what the next event means, a false arm is **not** a false signal, but it
is a corrupted prior, and that is worse than a false signal precisely because it is silent. Nothing
downstream will report it.

**Why it is still deferred.** The log measures both definitions, so the prior is falsifiable rather
than permanent.

**The measure is already live; the memory is not.** The meta-order clusterer groups same-side prints
within a time gap and a price tolerance into bursts, reports the open burst's volume, prints and
duration, and stamps a concentration score onto every large-trade alert. What is missing is not
detection. It is that the burst evidence evaporates with its rolling window and nothing downstream
treats it as a campaign.

**Gate.** 5.7's detectors running log-only.

---

### `Q-LOAD.2` Where should log-only episodes render? (Superseded)

**Answered as** the dashboard tape, not Telegram.

**The reasoning, which I still think is right.** A chart is read when the trader looks. A push arrives
whether or not they look, and is emission in everything but name. Rendering log-only episodes to
Telegram would have been emission wearing a log-only label, and that follows §8.0 rather than
negotiating with it.

**Then the operator withdrew the premise the same day.** The detectors will not run log-only.
Emission arms inside the sprint, Telegram included, so live behaviour feeds the next round of
improvements rather than the improvements waiting on a shadow period.

🔑 **The distinction is why the strike is marked rather than rewritten.** The reasoning was never
refuted. The conditional it was answering, *while the detectors run log-only*, stopped being the
case. A withdrawn premise and a refuted argument are different failures, and only one of them is a
mistake. Q-LGT.1, four entries up, is the other kind, and holding the two side by side is the whole
value of marking both in place.

**What replaces it.** Episodes go to each product's own Signals thread (GC 14, ES 4, NQ 10), read
from `config/profiles/*.yaml`, which is where the thread map lives and **not** the environment.
Episode-sourced messages carry a distinguishing marker in the header, extending `format_signal`'s
existing prefix precedence. The dashboard tape is still built, and becomes a **precondition for
arming** rather than a substitute for it.

**The trade the operator took, stated exactly.** Calibration now runs concurrently with live rather
than as a gate in front of it, and the pre-launch bar goes up to pay for that. The outcome scorer
(P5) and the dashboard tape (P6) become preconditions for arming rather than trailing phases; every
threshold still ships as a logged prior fitted from the session profile rather than as a constant;
the rollout starts on GC alone; and the arming carries a kill switch read once per evaluation
together with a per-product per-session emission budget and persistence through `save_signal`.

**Residue.** DE-14 (retire the "newly live" rider once the record exists), DE-15 (fit the emission
budget, which is fittable from P4 counterfactual counts before P7 arms anything) and DE-16 (extend to
ES and NQ, or do not) all exist because of this ruling. All three were opened one turn late, during
the grooming pass rather than in the turn the decision was taken; the slip is recorded in DE-14's own
notes.

---

## What the 25 commit to, taken together

**Nine of the answers depend on an evaluation that has not run.** Two of those have since run and
closed (DE-1, DE-4), one has had half of it refuted (DE-5), and one is runnable today with no gate at
all (DE-9). The remaining five plus the three arming rows are tracked in `docs/work-inventory.md`'s
deferred-evaluations table, which exists because a decision that depends on a future measurement
reads as settled and therefore never gets revisited.

**Three answers are pure wiring**: Q-LIQ.3, Q-ABS.3 and Q-DLT.2. Each connects a fact the
system already computes to a consumer that already wants it. They are the cheapest work in the set.

**Two answers move live geometry.** Q-LIQ.3 and Q-OPT.2 both add members to structures that feed
construction, where `_recipe_stops` reads `required_stop` off every offered candidate with no
construction gate. Both are owed the care F8a got.

**No answer introduces a timeout constant.** Q-SVI.1 is the reason, and it held across the family.

**One thing the whole set is honest about and should stay honest about:** ledger 1.3's hedge applies
to nearly every weight here. BookSmart records no trades, so there is no outcome column to join
against, and none of the five marker states, neither absorption verdict, and none of the conviction
weights is validated against what price then did. Every weight in these 25 answers is mechanism
reasoning. Replacing it with measurement is what the outcome scorer is for, and until that lands the
evidence label on all of it is *mechanism*, not *measured*.
