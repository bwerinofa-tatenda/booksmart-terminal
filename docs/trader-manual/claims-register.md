# Claims register

Every factual assertion the trader manual might rest on, with where it came from and
what we actually know about it. **A claim may not appear in the manual unless it is in
this register**, and any claim that is not `TESTED` carries its class visibly in the text.

This is the mechanism that makes the manual different from the documents it replaces.

**Status: PARTIAL.** Seeded 2026-08-04 from the CPC Notion sources (all 15 leaf pages read).
The docs-corpus sweep is in progress; its sources are not yet harvested.

> **Note on chapter references.** The manual was restructured on 2026-08-04 and the chapters were
> renumbered, so eight `Source:` lines written against the first draft **still resolved, but to a
> different chapter than the one meant**: `chapters/06` was Scenarios and is now Building a trade
> idea. They have been **repointed to `chapters/archive-v1/`**, which is where that text now lives.
> Claims C-053 onward cite the current chapters by full filename. The claims themselves are
> unaffected: only the location where they were first used.

**Revised 2026-08-04 by the adversarial doctrine review** (`reviews/doctrine-review-2026-08-04.md`,
five reviewers, fresh context). C-021 and C-022 were demoted out of `TESTED`; C-027, C-029, C-033
and C-037 carry corrected facts; C-042 – C-052 register eleven claims that had been driving
chapters without ever entering the register: which is the failure this file exists to prevent, so
it is recorded rather than quietly fixed.

**Revised again 2026-08-05 by the eleven-chapter review** (seven reviewers plus a two-model council,
each on a chapter it had not written). C-062 to C-080 register **three whole layers the manual was
resting on and the register had never seen**: the borrowed frameworks and their named sources
(C-063 to C-071), the operator's own journal and the practices taken from it (C-062, C-072 to
C-074), and the doctrine the v2 rewrite itself invented (C-075 to C-080). That last group is the
uncomfortable one. **The register's own rule is that a claim may not appear in the manual unless it
is here, and nineteen claims had appeared anyway**, several of them written by the same process that
maintains this file. The corrections they carry are recorded in each entry rather than applied
silently, because the pattern of the errors is more useful than the fixes: an organising label
protecting a sentence that was not organising (C-063), a day-scoped condition driving a
position-blind action (C-076), a stop-placement rule colliding with the chapter that owns stop
placement (C-080), and a sizing device contradicting a `TESTED` null (C-073).

> **The headline, stated once here so no chapter has to soften it.** After the review, this
> register contained no established directional edge at all. What it contained was measured *timing*
> (C-031 to C-035, C-040), one measured *risk geometry* result (C-023), and a set of *killed*
> claims (C-014, C-016, C-027, C-031, C-036).
>
> **Revised 2026-08-05.** Two things changed and neither cancels the sentence above.
>
> First, one measured directional result now exists: **C-086**, gold's drift-adjusted baseline. It is
> a *baseline*, not a setup. It has no trigger, therefore under the new Axis B it has no voiding
> condition, therefore it authorises no trade by itself. What it does is move the bar every gold
> signal must clear. ES and NQ have five to seven independent weeks and intervals eight to seventeen
> points wide, so for them there is still nothing.
>
> Second, and more importantly, **the register's job changed.** It was a gate on provenance: nothing
> enters the manual unless it is measured or labelled. That gate is silent about the failure that
> actually costs money, which is a true statement written down without the condition that makes it
> true. Directional content now enters the manual on `REASONED` grounds as well as measured ones,
> carrying no numbers and carrying its `Condition:` and `Voided by:` fields. **The manual is not
> becoming less careful. The care moved from "is it measured" to "can you tell when it is wrong".**

---

## Format

One block per claim. Fields are fixed so the register can be sorted and audited by script.

```
### C-000
**Claim:** <the assertion, quoted verbatim where short enough, otherwise a precise paraphrase>
**Kind:** claim | definition | practice | fact
**Class:** TESTED | TESTED ELSEWHERE | MEASURED. NOT ESTABLISHED | REASONED | OBSERVED | ASSERTED | WRONG
**Provenance:** OPERATOR | MODEL | THIRD-PARTY | CODE | MEASUREMENT
**Source:** <path[:line]>
**Condition:** <the market state that switches this on>            (required for any lean)
**Voided by:** <the observation that kills it>                     (required for any lean)
**Testable:** YES/NO. <how, in one line>
**Cost:** LOW | MED | HIGH
**Notes:** <anything that changes how it should be used>
```

**Kind**: `claim` asserts market behaviour; `definition` fixes a term; `practice` describes
what the operator does without asserting why it works; `fact` is checkable reference data.

### Two axes, not one

Revised 2026-08-05 by operator ruling. The single ladder mixed up **where a claim came from** with
**how confident we are**, and that is what allowed a conditional truth to be written down without its
condition. The two are now separate and both are required.

**Axis A, provenance. What kind of evidence stands behind it.**

- `TESTED`: measured against data, with a pointer to the measurement. Only this class may
  appear in the manual unmarked.
- `MEASURED. NOT ESTABLISHED`: a measurement exists and does **not** support the claim at the
  strength it was being used at: the interval includes the null, or the effect was double-counted,
  or the measured condition is not the condition the manual applies. **It is not a weak `TESTED`.**
  Added 2026-08-04 when the doctrine review demoted C-021 and C-022 into it. A claim in this class
  may be *described* in the manual, with its failure, and may not be sized on.
- `REASONED`: established practitioner knowledge, or a conclusion that follows from mechanism and
  logic, with the basis named. **Added 2026-08-05.** This is real evidence and the manual may act
  on it. It is not `ASSERTED`, which is the class for something with no basis at all.
  **A `REASONED` claim never carries a number.** No percentage, no hit rate, no expectancy, not
  hedged, not rounded, not "roughly". If a number attaches to it later through measurement it
  becomes a separate `TESTED` or `MEASURED` claim, and the reasoned one is not thereby upgraded.
  The failure this rule exists to prevent is a manual that **reads as measured when it is argued**,
  and a statistic is the cheapest way to sound rigorous without being it.
- `OBSERVED`: the operator saw it over screen-time. Real evidence, not measurement. Also carries no
  number, for the same reason.
- `ASSERTED`: stated somewhere with no stated basis. Includes anything a model wrote.
- `WRONG`: measured and failed, or contradicted by the code or the calendar. Kept, never deleted:
  a killed claim stops us re-deriving it, and some of them need an erratum in the manual.

**Axis B, condition. When it is on and how you know it is off.**

Required for every claim that produces a lean: a direction, an entry, a fade, a hold, a size.
Not required for reference data or definitions.

- **`Condition:`** the market state in which the claim holds.
- **`Voided by:`** the observation that tells you, in real time, that you are not in that state.

**A lean that cannot be voided is not a lean, and it does not enter the register.** The rule is not
"must be locally measured". It is "must be stated so you can tell when it is wrong".

The worked example, which is why this exists. Practitioner knowledge does not say "fade value area
edges". It says fade them **in balance**, and warns that the same action **in trend** is among the
more reliable ways to lose money, because there the excursion outside value is the market repricing
rather than overreaching. Both come from the same picture on the screen. The stripped sentence is
worse than no guidance, because it fires most often in the state where it is wrong: trend days are
when the edge is touched repeatedly and every touch looks like an invitation. `Voided by:` is the
field that stops this, and it must name something **observable at the time of the trade**, not
something known only at the close. A condition you can only check in hindsight is not a condition.

**Provenance**: who authored the assertion. This is orthogonal to class and it matters:
`OPERATOR` + `ASSERTED` is compressed screen-time awaiting measurement, whereas
`MODEL` + `ASSERTED` is a plausible-sounding sentence with no one behind it.

**Class is assigned only at Opus/Fable tier.** Extraction agents leave it blank.

---

## Register

### C-001
**Claim:** For XAU, large volume is 1000+ contracts on a 5-minute candle; big volume is 500+.
**Kind:** claim
**Class:** **TESTED 2026-08-05, and qualified**
**Provenance:** OPERATOR, verified against OWN DATA
**Source:** sources/cpc/24-confirmation-mom-large-vol.md. Test in findings/volume-thresholds-2026-08-05.md.
**Testable:** DONE.
**Cost:** LOW
**Notes:** The only hard numbers the operator wrote himself in the CPC set. **Both are well chosen across the day as a whole**: on 8,393 front-month GC 5m bars, 500 sits at roughly the 75th percentile (25.3% of bars at or above) and 1000 at the 92nd (8.0%). Judged by eye and they land on a coherent pair. **The qualification is the important half.** Split by hour, 500 selects **2.5%** of bars at 00:00 ET and **81.5%** at 10:00 ET, a 33x swing in what the same number means, so as an hour-by-hour test it is either silent or meaningless depending on when you look. The replacement is C-082's multiple. **These figures are the corrected ones**: the first version of this test pooled the back-month period and reported 19.8/6.3/2.2/48.8, see findings/contract-roll-contamination-2026-08-05.md. Note the source says "in numbers bars not large trade indicator": this is bar volume, not the large-trade tracker, and nothing here measures **trade size**, which several markers actually care about.

### C-002
**Claim:** The strongest confirmation is Momentum + Large Volume + Delta together.
**Kind:** claim
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/26-confirmation-best.md
**Testable:** YES. Compare forward excursion for events with all three present vs one or two
**Cost:** MED
**Notes:** The operator's A+ setup, stated as a formula in five words. Should anchor the scenario-card hierarchy. Needs each of the three terms operationalised before it can be tested.

### C-003
**Claim:** Timing is the most important pillar of confirmation; everything else is secondary.
**Kind:** claim
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/21-confirmation-timing.md
**Testable:** PARTIALLY. Can test whether time-of-day conditioning improves outcomes more than other single conditioners; "most important" as stated is not directly falsifiable
**Cost:** MED
**Notes:** Load-bearing for the manual's whole structure. Restate as a testable form before relying on it.

### C-004
**Claim:** Eleven volatility windows in CAT, of which 09:00–09:40, 09:30–10:00, 13:00–14:30 and 14:30–15:00 are rated HIGHEST.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** OPERATOR
**Source:** sources/cpc/21-confirmation-timing.md
**Testable:** YES. Volume and range by time-of-day from our own minute bars
**Cost:** LOW
**Notes:** Conflicts with the killzone set (see cpc-assessment.md §5). Three independent anchors date this table to the US summer regime. The 09:00–09:40 HIGHEST window has no killzone at all. Supersede both with the timing study; do not reconcile by hand.

### C-005
**Claim:** Gold often reverses in the 11:00–11:30 CAT window as traders reposition or fade morning moves.
**Kind:** claim
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/21-confirmation-timing.md
**Testable:** YES. Reversal rate in this window vs base rate, GC only
**Cost:** LOW
**Notes:** The most specific directional claim in the Timing table, and the one window that matches a killzone (LON4) exactly. Good first target.

### C-006
**Claim:** Delta that agrees with momentum (green delta on green momentum, or red on red) is confirmation.
**Kind:** claim
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/22-confirmation-mom-delta.md
**Testable:** YES
**Cost:** MED

### C-007
**Claim:** Momentum against delta (green candles on red delta or vice versa) is absorption.
**Kind:** definition
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/23-confirmation-mom-delta-div.md
**Testable:** NO. This is a definition, not a prediction
**Cost:** -
**Notes:** The *consequences* of absorption are testable; the naming is not. Maps to the absorption specialist, so the manual can cross-reference a live surface here. **RESOLVED against C-026 on 2026-08-06 by the operator's ruling, and this claim is the senior of the two.** The ruling set the order of correctness as: the register's own note on C-026 first, then C-007, then C-026. See **C-108** for the resolution as written into the manual. In short: where there is a level under the disagreement and price is failing to progress, this claim governs and the read is absorption, which is tradable. C-026's prohibition survives only in the case this claim was never about, which is a divergence in open air with no level beneath it.

### C-008
**Claim:** Confirmations that occur at an imbalance level are more powerful than the same confirmation elsewhere.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** OPERATOR
**Source:** sources/cpc/25-confirmation-imbalance.md
**Testable:** YES. Same confirmation event, split by whether an imbalance level is present
**Cost:** MED
**Notes:** A clean conditional claim. One of the easiest in the set to design a test for.

### C-009
**Claim:** Acceptance is where price moved to and was not immediately reversed or rejected; rejection is where price moved and immediately rejected.
**Kind:** definition
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/12-positioning-acceptance.md, sources/cpc/13-positioning-rejection.md
**Testable:** NO. Definitional
**Cost:** -
**Notes:** "Immediately" is unquantified and must be pinned to a number before any checklist can use it. Maps to `VALUE_ACCEPT` / `VALUE_REJECT`: but `VALUE_REJECT` is currently unproducible (enable flag unset in all three containers), which the manual must state.

### C-010
**Claim:** What matters about delta is who was in control at the highs/lows, whether traders are trapped, and whether the action was aggressive or passive.
**Kind:** practice
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/15-positioning-delta.md
**Testable:** NO as stated. It is a set of questions, not an assertion
**Cost:** -
**Notes:** Excellent checklist seed: three binary-ish questions a trader can actually answer from the CVD surface.

### C-011
**Claim:** For large trades, what matters is which session they went off in, and when there are large trades both ways, which direction is more prevalent.
**Kind:** practice
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/14-positioning-large-trades.md
**Testable:** NO as stated
**Cost:** -
**Notes:** Directly answerable from the large-trade tracker. Another checklist seed.

### C-012
**Claim:** To read a 4-hour close, highlight the 4-hour period and drop to the 15-minute chart to see how the candle was constructed.
**Kind:** practice
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/02-context-4h-close.md
**Testable:** NO. Method, not prediction
**Cost:** -
**Notes:** Important for the manual's timeframe doctrine. It is the operator's own statement of describe-low / decide-high, and it names 15m explicitly. Ties directly to the 30m/1h thesis horizon.

### C-013
**Claim:** A daily candle's shape and wick placement predicts the next session's likely pressure. E.g. a small-bodied candle at lows after sustained selling indicates absorption and favours stronger bullish pressure the next day.
**Kind:** claim
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** sources/cpc/01-context-daily-candle.md
**Testable:** YES. But requires the candle taxonomy to be formalised first
**Cost:** HIGH
**Notes:** The richest operator-voice document in the set: sixteen worked examples. Should be mined into a formal taxonomy, which is itself a manual chapter. Also note it operates on the DAILY timeframe, above the 30m/1h decision surface: it is context, not trigger.

### C-014
**Claim:** Friday ATR is typically 60–80% of Wednesday's ATR.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL
**Source:** sources/cpc/04-context-weekly.md
**Testable:** MEASURED 2026-08-04
**Cost:** -
**Notes:** **Not supported.** Daily range indexed to each product's weekly mean gives ES Friday 101 vs Wednesday 110 (= 92%) and GC 89 vs 109 (= 82%). The claimed 60–80% band is missed widely on ES and only touched at the edge on GC. Friday is mildly quieter, not dramatically so. Reclassified from ASSERTED. See findings/timing-study-2026-08-04.md §3.

**Carried in the manual at `chapters/04` §4.3 and listed again in §4.9, from 2026-08-11.** It moved out of chapter 3 with the rest of the week. **The figures are now printed rather than summarised**, which they were not before: chapter 3 said only that the difference "is not supported". §4.3 gives 101 against 110 on ES and 89 against 109 on gold, because the claim's failure is what removes a reason to trade smaller on a Friday, and a reader is entitled to see the size of the miss.

### C-015
**Claim:** Daily volume by weekday runs Mon 80–90%, Tue 110–120%, Wed 100–110%, Thu 90–100%, Fri 70–85% of normal, with Tuesday the highest-volume day.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL
**Source:** sources/cpc/04-context-weekly.md
**Testable:** ATTEMPTED 2026-08-04. **Confounded, no verdict**
**Cost:** HIGH (needs complete bars)
**Notes:** Measured ES volume-per-bar by weekday (Mon 136, Tue 109, Wed 118, Thu 82, Fri 138) contradicts the claim on Monday and Friday. But **the measurement is not trustworthy either.** Backfill coverage itself varies by weekday (ES: Mon 119, Fri 94), and Friday pairs the lowest coverage with the highest volume-per-bar, the exact signature of a selection artefact. Neither the claim nor our contradicting numbers may enter the manual. Settling it needs complete minute bars.

**Carried in the manual at `chapters/04` §4.9 as a refusal, from 2026-08-11**, and it is the only place in either manual where a refusal is given a section of its own. **Neither number is printed and neither may be.** What the chapter prints is the shape of the confound, that coverage itself varies by weekday and that Friday pairs the least complete record with the highest volume per bar, because a reader who is told only "we do not know" will assume nobody looked.

### C-016
**Claim:** Session share of daily volume is Asian 15–20%, London 40–45%, New York 35–40%.
**Kind:** claim
**Class:** WRONG
**Provenance:** MODEL
**Source:** sources/cpc/04-context-weekly.md
**Testable:** MEASURED 2026-08-04
**Cost:** -
**Notes:** **Killed by measurement.** Coverage-corrected session shares are ES 7.3/9.7/80.4, NQ 14.3/12.3/68.0, GC 22.7/24.7/45.2 (Asia/London/NY). London is nowhere near 40–45% on any product; New York owns the day. This is an **FX-market convention** (true for spot currency) imported unmodified and applied to US index futures and COMEX gold. Remove from every chapter. See findings/timing-study-2026-08-04.md §3.

**Recorded once more at `chapters/04` §4.9, from 2026-08-11, and this is not a reversal of "remove from every chapter".** The claim is still nowhere in the manual as guidance. What §4.9 does is name it as the third of three checkable claims that came off the same source page as the weekly pattern, all three of which failed, which is the chapter's stated reason for printing that pattern as a way of organising attention rather than as a finding. The three measured shares are given (ES 9.7, NQ 12.3, GC 24.7) so the size of the error is visible.

### C-017
**Claim:** The weekly pattern is Monday sets up, Tuesday London reverses or continues Friday's trend, Wednesday NY sets the week's high/low, Thursday NY is the last high-liquidity session, Friday is profit-taking and cooldown.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** OPERATOR (transcribed by a model)
**Source:** sources/cpc/04-context-weekly.md
**Testable:** YES. Weekday extreme placement and reversal rates
**Cost:** MED
**Notes:** The document is model-authored, but this pattern is not. **Provenance settled by the operator 2026-08-11**, which the earlier note asked for: the weekly pattern is mostly his own, with research supplying the words for what he was already seeing and could not yet express. It applies to **all three products**, not only gold, and he judges it important. Class stays ASSERTED, because provenance is not evidence: the pattern is still untested and the MED cost above still stands. Note that the source document reasons about gold throughout, so the ES and NQ mechanism has to be supplied rather than generalised from gold's. See sources/staleness-audit-2026-08-11.md §4.

**Carried in the manual at `chapters/04` §4.2, from 2026-08-11**, which is the chapter this row unblocked. **Three things about how it is printed.** It is stated for all three products and no product-specific mechanism is claimed for it, unlike C-041 where the mechanisms genuinely differ. It is given as a prior that changes weight at the sizing stage and never as a trigger. And the chapter prints its own chance baseline against it, which is that one of five days has to hold each of the week's extremes, so chance alone puts Wednesday there about a fifth of the time and counting instances by eye will confirm the pattern whether or not it is true. **That baseline is the thing the MED-cost test has to beat**, and naming it in the chapter is what stops the reader doing the test badly in their head. **This row needs an evidence label the trader manual does not yet have.** Its four labels are *measured*, *convention*, *mechanism* and *not measured and it matters*, and none of them says "ours, from the screen, untested". §4.2 uses the words rather than a label; the vocabulary question belongs to phase 7 of `PLAN-v3.md`.

### C-018
**Claim:** After a major scheduled release the week effectively restarts from that point: the release day becomes "Monday" and the following day behaves like "Tuesday".
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL
**Source:** sources/cpc/04-context-weekly.md
**Testable:** YES but expensive. Needs the news calendar joined to bars
**Cost:** HIGH
**Notes:** Structurally important if true: it means the weekly pattern has a reset rule rather than being a fixed calendar. Also the highest-priority item in the document's own conflict hierarchy.

**Carried in the manual at `chapters/04` §4.5, from 2026-08-11**, its first appearance in any chapter. **The chapter argues for printing an untested claim on the grounds that both answers are useful**: if the reset is right the weekly pattern has a rule inside it, and if it is wrong the weekly pattern is weaker than §4.2 says rather than stronger, so no reading of the evidence turns this into support for anything. **The worked case is the employment report**, because it lands on a Friday, so the calendar reading and the sequence reading recommend opposite things about the same session. **The document's conflict hierarchy is not transcribed.** §4.8 gives an ordering built for this chapter, covering only the calendar items, because the source's version ranks volume confirmation last of seven on a premise the operator has since overturned (sources/staleness-audit-2026-08-11.md §1). This row keeps the top of that ordering, which is that a scheduled release outranks everything.

### C-019
**Claim:** Liquidity grabs are quick (15–30 minutes maximum), aggressive, spike volume then reverse sharply; failed auctions develop over hours with two-sided trade.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL
**Source:** sources/cpc/04-context-weekly.md
**Testable:** YES
**Cost:** MED
**Notes:** Model-authored, but it is the only place in the sources that distinguishes these two, and the distinction is decision-relevant. One is a fade, the other is a stand-down. Needs operator confirmation that the distinction matches his own reading.

**Named but not built on, at `chapters/04`'s closing block, from 2026-08-11.** Phase 4 ran into it exactly as the staleness audit predicted (sources/staleness-audit-2026-08-11.md §3) and the confirmation still has not been given. The chapter states both halves of the distinction and states that it decides an action, then declines to use it. **That is the right handling for an unconfirmed claim that would change what a reader does**, and it is reversible in one edit once the answer arrives: if the distinction holds it belongs in chapter 6 beside the sweep and the failed breakout, not in the week chapter.

**Ruled into `chapters/06` §6.3 on 2026-08-11, and the ruling is not the confirmation this row asked for.** The question put to the operator was whether the distinction matches his own reading of the tape. The answer given was to accept the recommendation, which settles placement and leaves provenance exactly where it was, so **the class stays ASSERTED and the provenance stays MODEL**. §6.3 now carries the slow case as a third outcome sitting between a sweep and a break, with the fifteen to thirty minute boundary printed as the discriminator and the failed breakout in §6.9 named as what it becomes if one side does give way. Chapter 6's closing block flags it as **weaker than the convention around it**, on the grounds that the rest of 6.2 through 6.12 is long-standing desk practice and this one distinction is not. **The `chapters/04` entry is withdrawn** and replaced by a pointer, because the claim is about how a level resolves rather than about the week; the week chapter's source is only where it was found. Testable at medium cost still, and a measurement would retire the ruling rather than support it.

### C-020
**Claim:** Support and resistance become self-fulfilling because traders remember prior reactions; reversal candlestick patterns at those levels signal likely direction change.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** THIRD-PARTY
**Source:** sources/cpc/03-context-sr-analysis.md
**Testable:** YES, but low value
**Cost:** MED
**Notes:** Copied from forexbee.co (see cpc-assessment.md §4). Retail chart-pattern material, a level below the rest of the corpus in sophistication. Recorded for completeness; **should not drive any chapter**.

### C-021
**Claim:** Over a 4-hour forward window, a value-area excursion was followed by favourable-exceeds-adverse excursion in 57.5% of firings on GC (N=294), 53.9% on ES (N=451), 51.7% on NQ (N=408). **This is not an established directional edge.**
**Kind:** claim
**Class:** MEASURED. NOT ESTABLISHED
**Provenance:** MEASUREMENT
**Source:** docs/signal-lab-research-sprint.md:330–361 (raw), :387–390 (the source's own warning), :509–513 (effective-N caveat), docs/value-area-trigger-spec.md:20–31, :70–83
**Testable:** measured; **not established**. Establishing it needs a stop-aware replay at the manual's own 30 min – 3 h horizon and an error bar computed on episodes, not firings.
**Cost:** -
**Notes:** **DEMOTED FROM `TESTED` 2026-08-04 by the doctrine review** (reviewers 2, 3 and 4 converged independently). This was the manual's anchor. It does not hold, for four compounding reasons:
1. **The effect size was double-counted.** `T3_value_fade` and `T3_value_break` are the *same firings* scored from opposite sides; their edges sum to 100.0 / 99.6 / 100.0. So "+15.0 / +8.2 / +3.4" is each number minus its own complement. Against a 50% coin flip the effect is **+7.5 / +3.9 / +1.7**.
2. **Two of three fail this register's own significance test.** Binomial 2SE: GC ±5.83 → [51.7, 63.3]; ES ±4.71 → [49.2, 58.6]; NQ ±4.95 → [46.8, 56.6]. ES and NQ **include 50%**: the exact ground on which C-036 was killed.
3. **The third fails once the source's effective-N caveat is applied.** `:509–513`, `MEASURED`, flagged there as "load-bearing enough to restate the headline": events are ~10 min apart against 4h horizons (~24× overlap) and cluster into a few dozen episodes, so "the *effective* n per product is **in the tens, not the hundreds**", and ES/NQ are near-duplicate tapes, so three products is "closer to **two** independent sign observations." At an effective n in the tens, 2SE ≈ **±18pp** and **GC's interval includes 50 too**. *(That caveat is written about the adjacent WP6-a table; it transfers because both rest on ~10-minute slots with 4h windows on the same tapes. The transfer is an inference: recorded as one.)*
4. **It was measured with no stop.** `edge` is MFE > MAE at any point over 4h: it ignores magnitude and stop placement. chapter 9 then wraps it in a mandatory stop rule. Imposing a stop on this condition is untested and can invert it.

The source says so itself, in bold, and the manual did not carry it: **"~53% is not by itself a tradeable edge … it is not a licence to trade the raw condition."** Coverage is at or below its null on all three (7/18, 8/15, 6/17 vs nulls 7.4, 9.8, 8.0): *"The trigger does not find the operator's marks."*

**One thing this does NOT overturn:** the trigger reads `value_area_high`/`value_area_low`. The **settled session** VA (`value-area-trigger-spec.md:70–83`), with the `developing_*` fields null in the sampled slot. So the measurement was taken on the surface the trader actually sees. See C-037.

### C-022
**Claim:** Over a 4-hour forward window, a 10-minute delta thrust (top quartile, p75) was followed by favourable-exceeds-adverse excursion in 43.9% of firings on NQ (N=187), 45.5% on ES (N=145), 46.9% on GC (N=143). **This is not an established negative edge.**
**Kind:** claim
**Class:** MEASURED. NOT ESTABLISHED
**Provenance:** MEASUREMENT
**Source:** docs/signal-lab-research-sprint.md:326–361, :387–390
**Testable:** measured; not established. Same remedy as C-021.
**Cost:** -
**Notes:** **DEMOTED FROM `TESTED` 2026-08-04.** Every interval includes 50%: NQ ±7.31 → [36.6, 51.2]; ES ±8.31 → [37.2, 53.8]; GC ±8.36 → [38.5, 55.3]. Before the same effective-N correction that finishes C-021.

Two things the manual got structurally wrong about this claim:
- **It is the same paired construction as C-021, and its gap is LARGER on two products**. NQ +12.2 vs +3.4, ES +9.0 vs +8.2. The manual billed C-021 as its strongest edge and C-022 as a contradiction to be explained away. They are the same kind of result at the same strength; neither is established.
- **"Thrust" means p75, not "extreme."** Thresholds were self-calibrated to each product's own p75 (`:326–327`), firing in 19.6 / 15.4 / 17.9% of slots. Roughly one bar in six. A reader told "the tail of the distribution" will supply something like p95 and keep initiating across p75–p95, which is exactly where the negative was measured. The per-product numbers exist and must be printed: `dr_p75` = NQ **15.9**, ES **33.9**, GC **6.3**.

The measured **forward horizon is 4 hours**: not ten minutes. Ten minutes is the *lookback*. The manual's §5.3 reconciliation of C-006 vs C-022 rested on the two claims living at different horizons; they do not, and that resolution does not survive.

**Not reproducible from this repo.** The WP5-c harness is machine-local and deliberately uncommitted (`:235–237`); `git log -S"delta_thrust"` returns nothing. Whether the trigger requires price/delta *agreement* or only large delta cannot be checked, so the identification of the measured condition with C-006's condition is unverifiable.

**Superseded as a trade claim by C-089, 2026-08-05, and left standing as the record of the older measurement.** C-089 rebuilds the thrust as a trade: a stop, a three-hour horizon, first touch, and a comparator that is a random entry on the same product on the same day. It returns a flat null at every firing threshold. It does **not** refute the numbers above, because the trigger here cannot be recovered and the two are not measuring the same thing: this one scores favourable-exceeds-adverse over four hours with no stop, which is a path descriptor. **Use C-089 for anything a trader would act on, and cite this entry only for what was measured in the signal-lab sprint.** Its harness is committed at `findings/harness/delta_thrust.sql`, which resolves the reproducibility objection for the replacement if not for the original.

### C-023
**Claim:** GC's average signal stop distance (4.29 pts) was smaller than the median 5-minute range (4.70 pts), so all 115 invalidated June GCQ6 signals were stopped out by ordinary oscillation, at a median of 12.7 minutes.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** docs/work-inventory.md:1249–1282
**Testable:** already measured
**Cost:** -
**Notes:** **The single most important risk finding in the repo.** Stops were placed inside the noise band, so the invalidation rate measured the stop, not the thesis. Directly relevant to the manual's risk chapter and to the standing gap on stop distance. Also a warning about how to read any historical win-rate computed under those stops.

### C-024
**Claim:** MEDIUM and LOW confidence tiers are statistically indistinguishable on invalidation rate.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** docs/work-inventory.md:1249–1282
**Testable:** already measured
**Cost:** -
**Notes:** The manual must not teach the trader to size on the difference between MEDIUM and LOW, because there is no measured difference. Caveat: measured under the too-tight stops of C-023, so it may be an artefact of that. Flag as measured-but-confounded rather than settled.

**CORRECTED 2026-08-04 by the doctrine review (§4 row 6).** chapter 9 §9.3 said "HIGH is a separate question and was not part of that comparison." **HIGH was in the comparison.** The same source (`work-inventory.md:1268-1270`) gives invalidation rates of **HIGH 31.6% (13/6), MEDIUM 77.9% (23/81), LOW 80.4% (9/37)**. A **~46 percentage-point** gap at roughly 4 SE. The chapter withheld the one tier result that shows a difference.

It is still **not** a licence to size up on HIGH, and the chapter now says so explicitly:
- It carries the **same C-023 confound, more forcefully**: a tier that fires on calmer setups would show a lower invalidation rate for purely geometric reasons.
- **Invalidation rate is not profitability.** No outcome measure was attached to any tier.
- The honest statement is that **HIGH looks different and has not been shown to be better.**

### C-025
**Claim:** SVI, cumulative delta and buy/sell programs are transforms of one signed-volume series and must count as ONE confirmation, never three.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL (house doctrine, independently repeated)
**Source:** docs/specialists/_index.md:56, docs/specialists/_cross_indicator_matrix.md:9, docs/archive/signal_model_quality_report.md:31, docs/archive/signal-pipeline-design-council-2026-06-30.md
**Testable:** YES. But **not by correlating three series.** See the correction below.
**Cost:** LOW
**Notes:** Stated independently in four documents and called "the single most dangerous error." Unusually well-reasoned for an ASSERTED claim. High priority precisely because the manual's whole confluence framework depends on which indicators are independent.

**CORRECTED 2026-08-04 by the doctrine review: the membership of the collapse is wrong. See C-048.** The third member is not a signed-volume transform: the order-flow leg is an **OFI** (order-flow imbalance, Cont–Kukanov–Stoikov) computed from **book-depth changes at the touch**, not from signed trade volume. **Flow is a DUO (SVI and cumulative delta), not a trio.**

Two consequences, both material:
- **The obvious test would produce a false result.** Correlating three series and finding the third weakly correlated with the other two would read as *refuting* the collapse rule, when in fact the rule is right about the two that matter and simply named the wrong third member. **Test the duo, not the trio.**
- The count of independent dimensions is **five, not six**: absorption is not a sixth either (C-048). Every confluence figure computed under the six-dimension framing was inflated.

### C-026
**Claim:** Delta divergence is a risk flag, never an entry.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL (house doctrine)
**Source:** docs/specialists/cumulative-delta.md:333, docs/specialists/svi.md:65
**Testable:** YES. Forward outcomes conditioned on divergence
**Cost:** MED
**Notes:** Called "the #1 trap." Sits in tension with the operator's C-007, which treats momentum-vs-delta as absorption. A tradable read. Not necessarily a contradiction (absorption at a level vs divergence in open air), but the manual must resolve it explicitly rather than print both.

**RESOLVED 2026-08-06 by the operator's ruling, and this claim is the junior of the two.** The ruling set the order of correctness as: **the note above first, then C-007, then this claim.** So the note's own guess turned out to be the answer, and the resolution is written into the manual at chapter 6.6 and registered as **C-108**. The prohibition is now conditional rather than absolute: **in open air, with no level underneath, divergence remains a risk flag and never an entry, exactly as this claim says.** At a price where business was done, with price failing to progress, C-007 governs and the read is absorption. **What was actually wrong here was the word "never"**, which is what made two true statements look like a contradiction. Kept at `ASSERTED` rather than promoted, because narrowing a claim's scope is not evidence for it: nothing about divergence has been measured either way, and the follow-up this entry has always owed (forward outcomes conditioned on divergence, now split by whether a level is present) is still owed and is now a better-specified study than it was.

### C-027
**Claim:** NY2 (13:40–14:30 source-time) "corresponds to the first 50 minutes after the US cash equity open."
**Kind:** claim
**Class:** WRONG
**Provenance:** MODEL
**Source:** docs/documentation/developer-manual/dm-20-killzone-scheduler.md:193
**Testable:** settled by arithmetic
**Cost:** -
**Notes:** NY2's source time is **13:40–14:30 CAT** (`killzones.pine:34`), and `KZ_TZ = "Etc/GMT-2"` is fixed UTC+2 with no DST, so its ET label moves twice a year: **07:40–08:30 EDT** (summer, the regime we are in) and 06:40–07:30 EST (winter). The cash open is 09:30 ET. The justification is wrong by **~2 hours in summer and ~3 in winter**: wrong in both, which is what matters. **CORRECTED 2026-08-04 by the doctrine review (E1): the "~3 hours" figure previously recorded here was the winter conversion presented as if it were current.** This was the stated justification for NY2's 1.5× multiplier, the highest in the system, and it propagated into `ug-03-header-bar.md:32` as "plan your highest-conviction trades around NY2." See findings/timing-provenance.md §6. Kept as WRONG rather than deleted because the manual needs an erratum.

### C-028
**Claim:** The killzone windows are anchored to US Eastern time, not to CAT. The DST column shifts them an hour earlier in UTC, and `_is_dst_active()` computes US Eastern DST.
**Kind:** fact
**Class:** TESTED
**Provenance:** CODE
**Source:** docs/documentation/developer-manual/dm-20-killzone-scheduler.md:49–53, src/booksmart/killzones/scheduler.py:18,22–40
**Testable:** verified
**Cost:** -
**Notes:** The load-bearing fact for the whole timing chapter. Consequence: `killzones.pine` is fixed to UTC+2 with no DST handling, so the boxes on the operator's chart are correct in winter and **one hour late in summer, including today**.

### C-029
**Claim:** No killzone covers the US cash equity open. In the **current (EDT) regime** the gap is NY3 → NY4: NY3 ends **09:30 EDT** and NY4 begins **09:50 EDT**, leaving a 20-minute hole starting at the open. In winter (EST) the same fixed-CAT boxes put the hole at NY4 → NY5, 09:20–09:40 EST.
**Kind:** fact
**Class:** TESTED
**Provenance:** CODE
**Source:** src/booksmart/killzones/killzones.pine (`KZ_TZ = "Etc/GMT-2"`, `:58`; NY3 `14:40–15:30 CAT`, NY4 `15:50–16:20 CAT`, NY5 `16:40–17:30 CAT`), converted per C-028
**Testable:** verified
**Cost:** -
**Notes:** **CORRECTED 2026-08-04 by the doctrine review (E1).** The previously recorded form ("NY4 ends 09:20 ET and NY5 begins 09:40 ET") is the **winter (EST)** conversion, printed as though it were current. The boxes are fixed to UTC+2 and do not move; the *market* moves an hour under them twice a year, so **which pair brackets the open changes with DST**. The underlying fact survives both regimes: **the most extreme minute of the day (C-032) falls in a hole in every regime.** Lands exactly on the operator's own stated concern about the open being a trap. **SETTLED 2026-08-04: the operator confirms the gap is an artefact of eyeballing, not a deliberate avoidance of the open, "much like the rest of the old killzone times."** So it is a defect to fix, not doctrine to preserve: the measured windows replace the eyeballed ones outright. This also removes the last reason to preserve any part of the fourteen-window set: every zone in it shares the same provenance, and every ET label ever printed for it has been a winter conversion.

### C-030
**Claim:** Absorption that HOLDS at a level is a reversal signal; absorption that BREAKS is continuation. Refill ratio separates real absorption from fake.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL (house doctrine)
**Source:** docs/specialists/absorption.md:90, docs/archive/liquidity-heatmap-implementation-plan.md:287
**Testable:** YES
**Cost:** MED
**Notes:** The most operationally specific confirmation rule in the house doctrine, and it maps onto a live surface. Note `docs/archive/absorption-fix-sprint-plan.md:30` adds the necessary discriminator: volume that blows through a level is momentum, not absorption.

### C-031
**Claim:** The killzone significance multipliers are inverted. NY2, weighted highest at 1.5×, measures 0.37× volume concentration on ES and 0.48× on NQ: among the deadest windows on the board. NY4 measures 2.95× on ES.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/timing-study-2026-08-04.md §1
**Testable:** measured over 143 days
**Cost:** -
**Notes:** The measured confirmation of C-027, which was already wrong by arithmetic. Robust: identical ordering under both per-bar and clock-duration normalisation. Consequence: for ES and NQ **every** London and Asia killzone is dead time (0.17–0.52×); only four of fourteen zones exceed 1.0×.

**⚠ MEASURED ON CONTAMINATED BARS, AND DELIBERATELY NOT REBUILT (2026-08-05).** These grades come from the same pooled sample as C-033 and C-034, and contamination is now known to **compress** intraday structure, so the true spread between the good and dead windows is wider than these numbers show. It was not rebuilt because the manual has already ruled the entire fourteen-window set is **replaced rather than repaired**, so re-grading windows nobody will use buys nothing. **The conclusion is unaffected and, if anything, understated.** But if any individual killzone multiple is ever quoted again, re-measure it first.

### C-032
**Claim:** ⚠ **REFUTED AND REPLACED 2026-08-05.** The cash open minute 09:30:00 to 09:30:59 ET is **not** the most extreme minute of the ES and NQ day. It is **NQ's largest range minute (4.74×)** and nothing more: the settlement minute beats it on volume on both products (ES 63.4× against 12.5×, NQ 24.3× against 13.5×) and on range on ES (5.15× against 4.22×). What survives is that the open minute is the most extreme minute **of the cash session's opening hour**, at 12.5× / 13.5× volume and 4.22× / 4.74× range on front-month data, and that no killzone covers it.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/timing-study-2026-08-04.md §2
**Testable:** measured
**Cost:** -
**Notes:** No killzone covers it. NY4 ends 09:20, NY5 begins 09:40. Depends on the end-labelling control (a bar stamped `m` covers clock minute `m−1`), which was verified against the session resume and has since been confirmed twice more, independently, by both settlement windows landing in the bar stamped at the settlement time (C-085). **Do not conflate with the trap claim (C-036), which is unmeasured.**

**Why it was wrong, and this is the part worth keeping (findings/settlement-and-timing-profile-2026-08-05.md §3b).** The published minute-resolution scan **ran only from 09:28 to 09:40 ET**. It could not have reported a peak anywhere else, because it never looked anywhere else, and its superlative covered "the entire day". **A scan restricted to the window you expect the answer in cannot tell you the answer is elsewhere, and a claim must not be scoped more widely than the query that produced it.** Rebuilding it across all 1,440 minutes on front-month bars found the settlement minute immediately. Both the contamination and the scan window pushed in the same direction, understating the open minute (6.55× → 12.5×) while hiding a minute five times larger.

### C-033
**Claim:** Volume and range peak at different times, and on ES in different quarter hours. The volume peak is the quarter hour **ending** 16:00 ET (8.45×, only 1.91× range); the range peak is 09:30 (2.71× range on 5.57× volume). The open delivers roughly **twice** the movement per unit of volume that the close does.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/settlement-and-timing-profile-2026-08-05.md §1, §4 and §6 (supersedes findings/timing-study-2026-08-04.md §2 for the bucket label and the magnitudes)
**Testable:** measured
**Cost:** -
**Notes:** Decision-relevant and non-obvious. Any rule of the form "trade where the volume is" points at the worst-value window of the day. A trader who needs price to move should target **range** concentration.

**REBUILT 2026-08-05 on front-month data, and the bucket label was wrong (findings/settlement-and-timing-profile-2026-08-05.md).** The published table put the volume peak in the bucket labelled **16:00**; it belongs to the bucket labelled **15:45**, the quarter hour that *ends* at 16:00. The published 15-minute table was built on the raw timestamp while the study's own minute table was built with the end-label correction applied, so the two disagreed and only the minute table was right. Front month, corrected: **15:45 is 8.45× volume and 1.91× range, 16:00 is 2.79× and 1.44×.** A trader who acts on "16:00" arrives after the event and lands in a bucket worth a third of the one intended. **The driver is the settlement minute, C-085.**

**The denominator matters, and the manual got it wrong (§4 row 15, doctrine review 2026-08-04).** Movement per unit of volume in the peak volume bucket is 1.91 / 8.45 = **0.23× a normal bar's**; at 09:30 it is 2.71 / 5.57 = **0.49×**. So the close delivers **roughly a quarter** of a normal bar's movement per unit of volume, and *half* only when the comparison is against the **open** (0.23 / 0.49 ≈ 0.47). Every "half the movement per unit of volume" phrasing that does not name the open as its baseline is wrong by a factor of two. **Resolution matters for NQ, and the earlier note stated only half of it:** at 15-minute resolution NQ's volume peak is 09:30 (6.07×) and not the close (4.57×), so the claim is ES-only there; at minute resolution NQ's 16:00 stamp is its single largest minute of the day at 24.3×, so NQ does carry it. Name the resolution whenever this is quoted. "Enormous size at a price that barely travels" also overstated the stillness: the settlement minute travels 5.15× a normal bar on ES. It is poor value per contract, not motionless.

### C-034
**Claim:** The three products do not share a timing profile. On **volume** GC peaks at 10:00 ET (3.06×) against NQ at 09:30 (6.07×) and ES at the settlement quarter ending 16:00 (8.45×). On **range** all three peak at 09:30, but GC reaches only 1.87× against ES 2.71× and NQ 2.99×. GC reacts to the 08:30 ET release (1.93× volume, 1.47× range) where ES barely moves (0.68× volume, 1.23× range), and GC carries a 21:00 ET bump (1.49× volume, 1.78× range) that ES and NQ lack entirely.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/settlement-and-timing-profile-2026-08-05.md §4 and §6 (supersedes findings/timing-study-2026-08-04.md §2 for the magnitudes)
**Testable:** measured
**Cost:** -
**Notes:** Settles a structural question for the manual: **a single killzone set cannot serve all three products.** Per-product windows are required, and this is measured rather than assumed.

**REBUILT 2026-08-05 on front-month data (findings/settlement-and-timing-profile-2026-08-05.md), and every part of the claim survived.** The 08:30 release response was **essentially untouched by the contamination**: 1.93× against 0.68×, where the published figures were 1.94× against 0.64×. The 21:00 gold bump held too. What moved was the *contrast*: GC's profile is flatter than published, peak 3.06× against ES's 8.45×, where the published comparison was 2.64× against 5.90×.

**The contamination mechanism here was different from the one C-083 describes, and the difference is worth carrying.** Back-month bars did not shift the level uniformly, they **selectively flattened the intraday profile**. The untraded contract produced 2.4× more bars in the 09:30 bucket than in the 21:00 bucket, because even a barely-traded contract trades when the market is active, so its near-empty bars diluted the busy hours far harder than the quiet ones. ES's 09:30 goes 3.72× → 5.57× and NQ's 3.64× → 6.07× once they are removed. **General rule: contamination by an inactive contract compresses whatever structure is being measured, so a real effect measured on contaminated bars is understated and a null is weaker evidence than it appears.**

**Quoting caution for `README.md`.** The 1.94× / 0.64× pair is a **volume** multiple, and this manual's own doctrine (C-054) is that volume is not opportunity. On range, which is what a trader is paid from, the same comparison is **1.47× against 1.23×**, much less dramatic. Quote the range figures, or name the volume ones as volume.

### C-035
**Claim:** Overnight ES runs about 0.22× volume at roughly 1.00× range. Near-normal price movement on a fifth of the participation.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/timing-study-2026-08-04.md §2
**Testable:** measured
**Cost:** -
**Notes:** Execution-relevant: the same price travel with far less depth to get filled against. Thin-and-whippy is the worst combination for a stop-based strategy, and it argues for treating overnight ES levels as information rather than as tradeable.

**CONFIRMED 2026-08-05 on front-month bars:** 0.23× volume at 0.92× range, against the published 0.22× and 1.00×. The contamination did essentially nothing here, which is consistent with the mechanism in C-034's note: back-month bars diluted the busy hours far harder than the quiet ones, so a quiet-hour claim was the least exposed of the six sharing that source.

### C-036
**Claim:** The first minutes of the NY equity open act as a trap. The initial move reverses before the real move.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** OPERATOR
**Source:** operator, 2026-08-04 (verbal)
**Testable:** ATTEMPTED. **Not established**
**Cost:** HIGH (needs ~4× the data)
**Notes:** Pre-registered single test, one window pair, to avoid fishing: does the first five minutes of the cash session reverse over 09:35–10:30? ES 58.4% (N=89, 2SE ±10.4), NQ 55.7% (N=88, ±10.4). **Both intervals include 50%.** Both lean toward reversal, which is suggestive enough to re-run on more data and no more than that. The manual may say the open is the most volatile minute of the day (C-032, measured); it may **not** say the open is a trap.

### C-037
**Claim:** The developing value area is disabled on all three products, so every value-area read the trader sees is the **session-to-date** value area, which widens through the day.
**Kind:** fact
**Class:** TESTED
**Provenance:** CODE
**Source:** `config/templates/{es,nq,gc}-default.yaml` + `{es,nq}-draft.yaml` (all five carry `developing_va_enabled: false`), `src/booksmart/indicators/volume_profile/config.py:22` (dataclass default `False`)
**Testable:** **VERIFIED 2026-08-11.** File evidence was always solid: all five templates and the code default say `false`. The container-env override check, which this row previously recorded as NOT verified because it had been run with `2>/dev/null` against an engine returning 500s, has now been re-run with stderr shown. No env var matching `DEVELOPING`, `VALUE_AREA` or `VOLUME_PROFILE` exists on any of the three product containers, against 96, 95 and 95 env vars visible and control keys returned on each, so the empty result is a real absence and not a blind pipeline. The override variable is `VOLUME_PROFILE_DEVELOPING_VA_ENABLED` (`tests/test_config_env_aliases.py:102`), which the pattern covers. `_pick()` in `config.py:781` reads env before template, so an override **would** have won; there is none.
**Cost:** -
**Notes:** House doctrine (`docs/specialists/volume-profile.md` TRAP-2, T3) says the live read must come from the **developing** VA and never the session VA, and states the reason: the session VA widens through the day, so by the afternoon nearly every move falls "inside value," manufacturing false Balance. The doctrine's mandated primary source is off. Consequence for the trader: **"outside value" is not the same event at 10:00 as at 15:00**. It is a stricter test later in the day, and the balance read is systematically biased toward "balanced" as the session ages. The volume-profile specialist's own spec calls the fallback its "NORMAL operating regime" and downgrades it to WEAK evidence.

**Three things this fact does NOT license, added 2026-08-04 by the doctrine review (§4 row 1):**
1. **It is not a reason to distrust C-021.** The measured trigger reads `value_area_high` / `value_area_low`: the **settled session** VA (`value-area-trigger-spec.md:70–83`), with `developing_value_area_*` "null in the sampled slot". C-021 was therefore measured **on the surface the trader actually sees**. Whatever else is wrong with C-021 (and per its own entry, a great deal is), *this* is not one of the reasons.
2. **Switching to the developing VA is the untested change**, not the correction. No measurement of the trigger on the developing VA exists. The spec itself warns that if the design moves to the developing VA it must **fail closed** on a null, "never fall back to the settled value area, or both the fire rate and the meaning of the trigger change silently."
3. **Flipping the flag would not put it on your screen.** The wire event carries no `developing_*` field: `grep -rn "developing_" frontend/src` returns nothing. Enabling the flag changes what the *specialist* votes on, not what you can read.

Directly qualifies how C-021 is applied intraday, and nothing more.

**Reached a chapter 2026-08-11.** The configuration fact stays out of the manual under the platform ruling, which says these two manuals point at the platform and never describe it. What entered `chapters/02 §2.4` is the consequence, and the consequence is arithmetic rather than configuration, so it holds on any platform: a value area built from the session open can only widen, so "outside value" is a stricter test at 15:00 than at 10:00 while "inside value" gets cheaper as the day ages. `chapters/06 §6.10` carries the same warning, because acceptance and rejection outside value is the marker the artefact reaches first.

### C-038
**Claim:** The value-area edge fade (C-021) was measured under a fixed excursion definition, and no test exists of whether the edge survives when the value area is the widening session VA read late in the session.
**Kind:** claim
**Class:** ASSERTED (gap statement)
**Provenance:** MODEL
**Source:** inferred from C-021 + C-037
**Testable:** YES. Split the C-021 result by time-of-session
**Cost:** MED
**Notes:** Not a finding, a flagged hole. Recorded so the manual does not silently assume the measured edge is uniform across the session when C-037 gives a specific reason to doubt it. Until measured, chapter 5 states the caution rather than a correction.

### C-039
**Claim:** The chapter's "dead time" verdict on London and Asia measures **absolute** participation only. Within-session structure exists and is unmeasured: across sampled killzones the best London window runs ~1.9× the worst on ES and ~1.6× on GC.
**Kind:** claim
**Class:** OBSERVED (from sampled windows). Full measurement PENDING
**Provenance:** OPERATOR (challenge) + MEASUREMENT (partial)
**Source:** operator 2026-08-04; findings/within-session-and-event-timing-STUDY-PENDING.md
**Testable:** YES. Normalise 30-min buckets against each session's own mean, per instrument. Query written; blocked on the DB.
**Cost:** LOW
**Notes:** The operator's correction, and it is right that the two questions were conflated. **Resolution adopted: describe within the session, decide on absolute liquidity.** They diverge for ES/NQ (London's best window is still ~0.32× of a normal book, so structure is real and the fill is not) and agree for GC (roughly half its business is outside New York). Killzones do not tile the sessions, so the spreads above understate the true peak-to-trough. **Pre-registered:** if ES's London peak exceeds 1.0× on the all-day scale, the "dead time" verdict is wrong and §2.6 needs rewriting rather than annotating.

### C-040
**Claim:** The largest volume concentrations are **scheduled events**, not sessions: cash open (ES/NQ 09:30 ET), closing auction/rebalance (ES 16:00 ET), macro release (GC 08:30 ET), COMEX floor close and settlement (GC 13:30 ET).
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT (reinterpreted after the operator's challenge)
**Source:** findings/timing-study-2026-08-04.md §2; framing from operator 2026-08-04
**Testable:** measured. The reframing is interpretation of already-measured windows
**Cost:** -
**Notes:** No new measurement; a better model of the same data, and the operator supplied it. **It explains C-033**: the day's highest volume comes at the lowest movement-per-volume because it is size crossing at a benchmark price with no view. Sessions describe who is awake; events describe why size is crossing. The manual is organised on the second.

**CONFIRMED AND STRENGTHENED 2026-08-05 (findings/settlement-and-timing-profile-2026-08-05.md).** All three of the largest volume minutes in the data are settlements, measured rather than asserted: ES 63.4×, NQ 24.3×, GC 13:30 at 9.4×. **One label in the claim needs correcting.** ES's event is the **settlement window**, a thirty-second volume-weighted average ending at 16:00:00 ET, and it lands in clock minute **15:59**. The "closing auction" is a cash equity mechanism at a different moment. Market-on-close and rebalancing flow is part of what crosses there, but the thing that fixes the time is the settlement calculation.

### C-041
**Claim:** Monthly options expiry (3rd Friday), quarterly expiry, and month/quarter-end rebalancing materially change order flow.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** OPERATOR
**Source:** operator 2026-08-04
**Testable:** **NOT with this data.** ~6 monthly expiries and ~2 quarter-ends in the sample.
**Cost:** HIGH (needs years)
**Notes:** Almost certainly true (the mechanism is mechanical, not statistical) and deliberately **not measured**, because six observations would yield a confident-looking multiplier that means nothing (compare the placement grid: 1 survivor of 180 against 2.81 expected by chance). Enters the manual as a **calendar hazard sourced from the exchange calendar**, marked ASSERTED, with the reasoning that index-driven flow is precisely what the Confirmation pillar cannot read: a large delta print from a fund that must trade regardless of price carries no directional information.

**Carried in the manual at `chapters/04` §4.7, from 2026-08-11**, its first appearance in any chapter, and the note above is what the section is built on. **The reading problem is stated before the sizing advice**, because the markers it disables are the two chapter 6 leans on hardest, aggression (§6.6) and large trades (§6.8), and they do not change appearance when they stop meaning anything. **The two mechanisms are printed separately per product, which the source did not do.** On ES and NQ the dominant flow is index-tracking funds and allocation shifts between equities and bonds. On gold the same portfolio rebalancing applies and there is a second source with no index analogue, official-sector buying by central banks on programmes fixed months ahead and often executed in the Asian session. Generalising gold's mechanism to the index products was the specific error sources/staleness-audit-2026-08-11.md §4 flagged before the chapter was written. **The source's dollar magnitudes are not printed**, because they are unsourced and uncheckable, and the chapter says so rather than dropping them silently. **No number of any kind attaches to this row in the manual**, which is the whole point of the NOT TESTABLE line above: about three month ends and one quarter end sit in the record.

### C-042
**Claim:** The market is an auction searching for the level at which two-sided business can be done. Where volume built up is where the market agreed on price; where it did not build up, price traverses fast in both directions; price leaving an area of agreement is a question, not an answer.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** THIRD-PARTY (Dalton / market-profile canon, via `docs/specialists/volume-profile.md`) + MODEL (the manual's phrasing)
**Source:** chapters/archive-v1/01 §1.1; docs/specialists/volume-profile.md T1–T5
**Testable:** PARTIALLY. The HVN-reaction and LVN-traverse components are testable (do retests of HVNs react more than retests of LVNs?); "price is searching" is a model, not a prediction
**Cost:** MED
**Notes:** **Registered 2026-08-04. It had been driving chapter 1 unregistered**, which is exactly the failure the register exists to prevent. This is the manual's spine: chapter 5's whole vocabulary and Cards 1, 2, 6 and 12 are consequences of it. It is a *framework*, and a framework that generates a correct-looking story for any chart is not evidence. Nothing downstream of it may be printed as measured on its strength.

**Carried in the manual at** `chapters/01 §1.4` and `§1.8`, and from 2026-08-11 also at `chapters/02 §2.4`, which restores the vocabulary the v2 rewrite deleted. The HVN and LVN halves of this claim, which had been stated here and nowhere a reader could see, now have rows of their own: C-113 for the definitions and C-114 for the three rules about what each part is worth.

### C-043
**Claim:** Excursion (price leaves value, attracts no business, rotates back) and migration (price leaves value, builds time and volume there, and value follows) are identical at onset and are distinguished only by whether a shelf forms afterwards.
**Kind:** definition
**Class:** ASSERTED
**Provenance:** MODEL (house doctrine; the migration read is `volume-profile.md` T2)
**Source:** chapters/archive-v1/01 §1.2
**Testable:** the *definition* is not; the operational claim that a forming shelf precedes the price move that would stop a fader out **is** testable and has not been tested
**Cost:** MED
**Notes:** **Registered 2026-08-04.** Load-bearing: it is the stated reason invalidation is separated from the stop (§8.2), and it is Card 1's invalidation and Card 2's entire signature. The embedded timing claim: *"the observation that tells you so usually arrives **before** the price that would stop you out"*: is the part a trader acts on and it is **ASSERTED with no measurement at all**. If it is false, §8.2's whole procedure inverts.

**Restored to a chapter 2026-08-11.** The definition had no live chapter after the v2 rewrite kept the findings and dropped the teaching. It is now the closing subsection of `chapters/02 §2.4`, and the timing claim is printed in that chapter's foot block under the manual's *not yet measured and it matters* label, naming what depends on it. **The §8.2 above is v1 numbering.** The argument that the stop goes where the idea is wrong now sits at `chapters/10 §10.2`, and the cards are chapter 8's scenarios.

### C-044
**Claim:** Flow divides into discretionary (predicts), obligated. Index rebalancing, market-on-close, delta hedging, fund inflows (does not predict, because those participants trade regardless of price): and forced, i.e. stop-outs and liquidations (predicts briefly, as exhaustion).
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL
**Source:** chapters/archive-v1/01 §1.3
**Testable:** NOT with the surfaces we have. Nothing in BookSmart tags a print by the participant's obligation, so the taxonomy cannot be applied to live data at all
**Cost:** HIGH
**Notes:** **Registered 2026-08-04.** The *reasoning* is sound and it is the stated basis for Card 9 (the closing auction is not a flow signal) and for the D6 stand-aside on expiry days. But note what it is: **a category the trader cannot observe.** The manual uses it to explain a measured fact (C-033/C-040: enormous 16:00 volume at low range), rather than to generate one, and that is the only use it may be put to. Do not let it become a licence to discount any flow print the trader dislikes by declaring it obligated.

### C-045
**Claim:** A participant who entered recently, in size, at an identifiable level and is now offside must eventually trade in the direction that is hurting them, and the level they entered at becomes meaningful because they will try to exit flat there.
**Kind:** claim
**Class:** OBSERVED
**Provenance:** OPERATOR ("are there trapped traders", sources/cpc/15-positioning-delta.md) + MODEL (the mechanism as stated)
**Source:** chapters/archive-v1/01 §1.4; sources/cpc/01-context-daily-candle.md:10 ("they became entry liquidity for the bears")
**Testable:** YES. Forward reaction at a level identified as a trapped-entry price vs matched control levels
**Cost:** MED
**Notes:** **Registered 2026-08-04.** The operator's three words are `OBSERVED`; the two numbered consequences the manual draws from them are the manual's own and are `ASSERTED`. It is the sole evidence basis for **Card 12**, and it is also invoked inside Cards 4, 6 and 2 as the reason the loser's exit is "fuel". A mechanism relied on in four cards with no measurement behind it is the single most widely leveraged unmeasured claim in the manual.

### C-046
**Claim:** Displacement (signed travel: `BALANCED` / `DRIFT` / `TRENDING`) and range (unsigned travel: `QUIET` / `ELEVATED` / `EXPANDED`) are two axes whose *disagreement* carries the information; `EXPANDED` + `BALANCED` is churn and `EXPANDED` + `TRENDING` is climax risk.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL (house doctrine, stated in the classifier's own docstring)
**Source:** chapters/archive-v1/03 §3.1; src/booksmart/indicators/delta/vol_regime.py:1–18
**Testable:** YES. Forward outcomes by cell, once both classifiers are producing labels
**Cost:** MED
**Notes:** **Registered 2026-08-04.** The two named cells are the code's own comment, not a measurement; the other seven cells of the 3×3 the manual prints are **the manual's own invention and were never sourced from anywhere.** One of them is **structurally unreachable**: `QUIET` range + `TRENDING` displacement cannot occur, because `range >= |displacement|` by construction (`vol_regime.py:11–12`) and the `elevated` range rung sits at or below the `trend` displacement rung at every window ≤ 30m on all three products. The chapter recommended that cell as "the easiest thing to hold." Both classifiers also default to disabled (`config.py:306,312`), so no cell of this grid has ever been labelled by the system on live data.

### C-047
**Claim:** The operator's sixteen worked daily-candle examples reduce to six archetypes (A reversal-after-strong-opposite, B strong directional close, C small body after sustained pressure, D growing wick across days, E move into untested territory, F contested), each with a stated expectation for the next session.
**Kind:** claim
**Class:** ASSERTED (the taxonomy) over OBSERVED (the sixteen examples, C-013)
**Provenance:** MODEL (the taxonomy) transcribing OPERATOR (the examples)
**Source:** chapters/archive-v1/03 §3.2; sources/cpc/01-context-daily-candle.md
**Testable:** YES. But the shapes must be given numeric definitions first (body/range ratio, wick/body ratio, "sustained pressure" as a window)
**Cost:** HIGH
**Notes:** **Registered 2026-08-04.** The *examples* are `OBSERVED`; **the compression of sixteen examples into six named shapes is a modelling step nobody has checked**, and the manual had been printing the output of that step as though it inherited the operator's authority. Archetype **A's stated direction was inverted** in the first draft and is corrected in place: see the chapter. Nothing here has a hit rate: sixteen worked examples is a basis for a hypothesis and none at all for a frequency. This is C-013's formalisation and it carries C-013's evidence, not more.

### C-048
**Claim:** The system's confluence model has **five** votable dimensions, not six: FLOW (SVI + cumulative delta, collapsed to one vote), BOOK-LIQUIDITY (which already contains absorption-at-levels as a sub-stream), OPTIONS/GAMMA, LARGE-PRINTS and VOLUME-PROFILE. Absorption is **not** an independent dimension, and the buy/sell-program indicator is not part of the flow collapse.
**Kind:** fact
**Class:** TESTED
**Provenance:** CODE
**Source:** src/booksmart/ai/specialists/fusion.py:41–84 (`_FLOW_LEGS = ("svi", "cumulative_delta")`, `_DIM_OF_KEY` four keys, `_COLLINEARITY_LEGEND`); docs/specialists/buysell-program.md:22–26
**Testable:** verified by reading the module
**Cost:** -
**Notes:** **Registered 2026-08-04 by the doctrine review (§3).** Corrects the *operational* form of C-025, which remains right about the danger and wrong about the membership. Two specific consequences:
- The code's own comment says presenting absorption as a sixth votable row "would invite the brain to double-count a dimension the code cannot represent." The manual printed it as an independent row, and its checklist told the reader to add it as a fresh vote.
- **The third leg is not a signed-volume transform.** `buysell-program.md:22–26`: OFI is "book pressure … *not* executed aggression. You are NOT the Cumulative Delta specialist; you do not read CVD." So C-025's *stated reason* ("three transforms of one signed-volume series") is false for the third leg, and **C-025's proposed cheap falsification (correlate the three series) would likely return a low correlation and be read as killing a rule that is correct for the two legs that matter.** Test the duo, not the trio.

### C-049
**Claim:** The LLM runs **unconditionally** in the signal-generation path, its raw output becomes the signal's `bias_reasoning` prose, and a model veto is on by default.
**Kind:** fact
**Class:** TESTED
**Provenance:** CODE
**Source:** src/booksmart/ai/orchestrator.py:1581 (`_generate_text_with_fallback(..., generation_type="Signal")`, no `brief_mode` guard), :1601 → `_parse_signal_response` → :3626 (`signal["bias_reasoning"] = text`); src/booksmart/config.py:243 (`signal_veto_enabled: bool = True`)
**Testable:** verified by reading the module; `brief_mode`'s occurrences run 1047 → 2490 with nothing between, while `generate_signal` spans 1401 → 2000
**Cost:** -
**Notes:** **Registered 2026-08-04 by the doctrine review (E2).** `brief_mode="mech"` gates the **brief and the directive**, not signal generation. The manual asserted the opposite in chapter 10, chapter 0 §0.5 and checklist §G: in the one chapter it instructs the trader to trust for live state. Practical consequence: **card prose is raw model output**, and the trader was being told to read it as a rules engine's output. Note this is a claim about the code path, not about whether the path is currently *reaching* a healthy provider: see the memory on provider outages; a model that 403s is still a model in the path.

### C-050
**Claim:** A signal can arrive carrying a **stop the trader did not choose**, filled in mechanically downstream of the LLM parse when the parsed plan left `stop_loss` empty, derived from a **single 15-minute high-low window** rather than an averaged ATR. And carrying **no marker that it is a placeholder**.
**Kind:** fact
**Class:** TESTED
**Provenance:** CODE
**Source:** src/booksmart/ai/orchestrator.py:3707 `_fill_mechanical_trade_plan` ← :3623 `_parse_signal_response` ← :1601; guard `if signal.get("stop_loss") is None` (:3749); `atr = ladder["15m"]["range_points"]` (:3722, one window's true range. The docstring says so)
**Testable:** verified by reading the module. **What is NOT verified is whether it has ever executed on live data**: see Standing gaps.
**Cost:** -
**Notes:** **Registered 2026-08-04 by the doctrine review (E3).** The register records the **shape of the hazard**, deliberately not the constants:
- The multiple, the target multiples and the window length in the code today are **temporary**. The operator confirms the current stop multiple was **eyeballed, with no basis** (that is operator-sourced fact, not inference) and a mechanization sprint is replacing all of them as this is written. **Do not teach a number from this claim; teach that a number may arrive.**
- Whatever the multiples are, the placeholder's **T1 and its stop are set from the same multiple of the same quantity, so R = 1.000 exactly** by construction. Any signal carrying it therefore auto-passes an `R ≥ 1` check, which means passing that check tells the trader **nothing**.
- The targets are visibly a ladder; the stop is a bare price. **The trader cannot tell a placeholder stop from a considered one**, which is what makes this worse than no stop at all. chapter 9's previous instruction ("assume every signal reaches you without a stop") was safe against the wrong hazard.

### C-051
**Claim:** `VALUE_ACCEPT` is not an acceptance detector. It evaluates `price > value_area_high` (ABOVE) or `price < value_area_low` (BELOW) and nothing else (no time, no volume, no shelf) and it exists as a directive **activation token**, described in its own source as a "documentary alias".
**Kind:** fact
**Class:** TESTED
**Provenance:** CODE
**Source:** src/booksmart/signals/bias_tracker.py:606–625 `_eval_value_accept`; src/booksmart/ai/mech_directive.py:909–938; src/booksmart/ai/mech_inputs.py:80–82 ("The synthesizer never emits a VALUE_REJECT token")
**Testable:** verified by reading the module
**Cost:** -
**Notes:** **Registered 2026-08-04 by the doctrine review (E4).** This inverts a card. Card 1's **entry** is a fade of price outside value; Card 1's **invalidation** is acceptance outside value. `VALUE_ACCEPT:ABOVE@VAH` fires on **exactly the entry condition**. The same observable carrying opposite meanings. A trader who reads the token as its name suggests takes the invalidation for the entry. Compounds with C-009's unquantified "immediately": the system has no acceptance test, so acceptance is entirely the trader's judgement call, on both cards where it is the deciding observation.

### C-052
**Claim:** No take-profit target anywhere in this manual has ever been measured.
**Kind:** fact (gap statement)
**Class:** ASSERTED
**Provenance:** MODEL (audit of the manual against the register)
**Source:** chapters/archive-v1/06. The "First target" line on all twelve cards; chapters/archive-v1/08 §8.4
**Testable:** YES. Forward excursion to each named structure, conditioned on the card's signature. Nobody has run it.
**Cost:** MED
**Notes:** **Registered 2026-08-04.** Every "First target" in chapter 7 is **structural reasoning** (*the POC is the fairest price, so price should return to it*) and none of it has an outcome measure. Two of the target statements were not merely unmeasured but **contradicted by their own cited source**, and are corrected in place: the POC-as-magnet form is **culled folklore** outside balance (`volume-profile.md:297–301`, TRAP-1, "the #1 documented failure"), and the LVN is a **target** and not a place to avoid (`:342`, T5). Targets are the subject of a separate research sprint; until it reports, the manual's rule is the honest one: **the geometry test decides whether there is a trade, and no number in it is evidence.**

### C-053
**Claim:** The median RTH 30-minute range is **ES 15.50 / GC 11.60 / NQ 100.25** points, **each known only to roughly ±15%**; the median 15-minute range is **ES 11.00 / GC 8.30 / NQ 74.75**. Outside RTH, ES and NQ bands run roughly **half** their RTH size while GC's are **essentially unchanged** (15m: ES 1.83×, NQ 1.70×, GC 1.06×).
**Kind:** fact (measurement)
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** **REBUILT 2026-08-05** on front-month data only: docs/trader-manual/findings/stop-floors-rebuilt-2026-08-05.md. `Research.fm_bars` (front-month map, all boundaries measured from daily volume crossovers), matched 8-week window from 2026-06-10 for all three products; near-complete buckets only (5m ≥ 5 bars, 15m ≥ 14, 30m ≥ 28); 31–41 trading days per cell. Bands are 95% bootstrap intervals resampling whole sessions. Superseded source: findings/noise-band-by-timeframe-2026-08-04.md.
**Testable:** YES. Re-runnable from the recorded query; **already reproduced**, see notes.
**Cost:** LOW
**Notes:** **Registered 2026-08-04.** This is the number pillar 1 of the trade-management sprint was blocked on, and it is `TESTED` rather than `MEASURED (NOT ESTABLISHED` because it is **descriptive, not a directional claim**) no selection, no comparison, no forward window, so none of the three inflation mechanisms that demoted C-021/C-022 applies here.
- **REBUILT 2026-08-05 on front-month data, and the rebuild's main result is about precision, not about the numbers.** The published floors were ES 17.75 / GC 11.80 / NQ 119.50. **All six published floors sit INSIDE the rebuilt 95% bands** (ES RTH 13.25–18.25, NQ RTH 88.25–122.75), so not one of them is refuted. The point estimates did move, by 13% on ES and 16% on NQ and by 2% or less on gold at every timeframe, but the sample cannot tell 100 from 119. **The defect corrected here is false precision**: the manual printed 119.50 as though 31 trading days could support four significant figures.
- **The old method was reproduced before anything was changed.** Re-running the published C-053 query exactly, on the same pooled data, returns 17.63 / 11.80 / 11.30 / 119.00 / 64.75 against the published 17.75 / 11.80 / 11.30 / 119.50 / 65.00. So every difference is attributable to the front-month restriction and to nothing else.
- **The contamination mechanism was not what C-083 assumed.** 108 buckets from the untraded period passed a gate needing 28 of 30 minutes present, which single-digit daily volume cannot do. They came from two places: a handful of May half-hours squeaking through on sparse prints that jump (ranges of 27.75–33.50 against a clean 15.50), and the 1–12 June roll ramp at full coverage but wildly unstable (9.63–48.00).
- **Independently reproduces C-023.** GC RTH 5m p50 measures **4.60** on front-month data, against the 4.70 originally reported and C-023's own figure. The reproduction survives the rebuild, which validates the method as well as the number.
- **It restates C-023's severity.** C-023's average GC stop of 4.29 was 91% of a 5m bar: but only **50%** of a 15m bar and **36%** of a 30m bar. Against the timeframe the trade lives on, the stop was about a third of a single bar, which is what the 12.7-minute median time-to-stop was reporting.
- **Range scales as √time, and the rebuild made this cleaner.** Front-month figures are 5m→15m: 1.76/1.80/1.74 vs √3=1.732; 15m→30m: 1.41/1.40/1.34 vs √2=1.414. The published 5m→15m row read 1.81/1.83/1.89, i.e. **the "slightly super-diffusive short end" was the contamination, not the market.** So a floor measured at one timeframe can be converted to another without measuring again.
- **The floor is not a constant, and gold proves it.** Gold's median 30m RTH range by month: March 25.60, April 14.70, May 12.05, June 12.55, July 10.10. It has more than halved since late March. Measuring gold over all 18.7 available weeks returns 13.20 rather than 11.60, which is not a better number but an older one. This is why all three products are measured over a matched 8-week window rather than using everything available for gold.
- **Expired contracts cannot be recovered, so the bands cannot be narrowed by analysis.** ESM6, NQM6, GCJ6 and GCG6 all return `rp_code 7, reference data not available` from the provider's history plant, against a live control (ESU6) that returned 9,850 bars in 5.5 seconds through the identical path. **Research depth is capped at the life of the contract currently trading**, about three months on ES and NQ. The next real improvement comes from waiting, not from better analysis.
- **The band is NOT the floor.** At a p50 an ordinary bar exceeds the stop about half the time. Choosing p50/p75/p90 is a risk decision that multiplies into position size and is **not settled by this claim**.
- **Unresolved against C-035**, which records overnight range as ~normal; that does not obviously agree with ES/NQ halving here, and the baselines may differ. Flagged, not adjudicated.

### C-054
**Claim:** Opportunity measured as **range** and participation measured as **volume** peak at different hours, and the gap is large. Median 30-minute range at **21:00 ET is GC's second-best hour of the day (17.80)**. Above its 10:00 ET volume peak (16.30) on roughly half the volume, and roughly double gold's own New York afternoon (8.60–9.95). **ES at 20:00 ET measures 11.75 against 11.00 at 14:00 ET on one-sixth the volume** (6,748 vs 40,400). **NQ at 20:00 ET measures 97.75**, above its own noon, 13:00 and 14:00. Range per 1,000 contracts, overnight against the peak-volume hour: **ES 7.2×, NQ 3.8×, GC 3.2×**.
**Kind:** fact (measurement)
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** docs/trader-manual/findings/opportunity-by-hour-2026-08-04.md, **rebuilt 2026-08-05 on front-month data** (`research.fm_bars`, matched 8-week window, about 50 half-hours per cell), near-complete 30m buckets only, hour in `America/New_York`.
**Rebuild result:** **every relationship in the claim survived and two strengthened.** Gold's 21:00 hour is still its second best and still beats the 10:00 volume peak; ES at 20:00 now slightly *exceeds* its 14:00 hour rather than merely matching it; NQ's 20:00 figure is unchanged at 97.75. The range-per-contract ratios all rose (ES 6.6→7.2, NQ 3.2→3.8, GC 2.0→3.2), because the contaminated pool had been understating front-month volume in the busy hours. The full rebuilt hourly table is in chapters/03-where-you-are-in-the-day.md §3.3.
**Testable:** YES. Re-runnable from the recorded query.
**Cost:** LOW
**Notes:** **Registered 2026-08-04. This claim overturns the v1 manual's "dead time" verdict**, which was reached by measuring volume by hour and reading a quiet hour as an empty one.
- **The failure was not statistical.** The query was correct; the *quantity* was wrong. Volume counts who is present. A trader is paid for movement. Every significance check in the world would have passed on the wrong number. The discipline this adds: **before measuring, write down what the number is a proxy FOR and where the proxy and the target come apart.**
- **Descriptive, so `TESTED`**: no selection, no forward window, no comparison of a strategy against a null.
- **The counterweight is real and is not measured.** Thin books fill worse. **Slippage has never been measured on these products**, so the movement-per-participant advantage is gross and could be materially or entirely consumed. This claim establishes that the movement is there. It does **not** establish that it is capturable.

### C-055
**Claim:** A random entry, stop and first target both at the measured 30-minute noise floor, resolved by **which barrier price touched first** over three hours in regular hours, wins **ES 35.3% / GC 38.7% / NQ 32.3%**, loses 48.7 / 51.0 / 48.7%, and is unresolved at three hours in 16.0 / 10.3 / 19.0% of cases. Among resolved trades the win rate is **42.0 / 43.1 / 39.9%**. Separately, **the median three-hour favourable excursion is smaller than that same stop on all three products** (ES 15.25 vs 17.75, GC 10.80 vs 11.80, NQ 99.00 vs 119.50).
> ⚠ **STALE as of 2026-08-05, second sentence only.** The stops quoted are the pre-rebuild C-053 floors. Against the rebuilt floors the comparison is ES 15.25 vs 15.50, GC 10.80 vs 11.60, NQ 99.00 vs 100.25, i.e. **the excursion and the stop are now nearly equal rather than the excursion being clearly smaller.** The excursions themselves were also computed on pooled data and still need rebuilding, so **this sentence must not be quoted until that is done.** The win-rate figures in the first sentence are a barrier race between two symmetric levels and are far less sensitive to the stop size, but they have not been re-run either.
**Kind:** fact (measurement. The null)
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** docs/trader-manual/findings/forward-paths-baseline-2026-08-04.md. `Research.forward_paths` (214,462 rows, 113,394 with near-complete 3h windows, `n180 >= 170`), first touch resolved against `minute_bars` by earliest timestamp.
**Testable:** YES. The table persists in a dedicated `research` schema and is safe to drop and rebuild.
**Cost:** LOW to re-read, MED to rebuild.
**Notes:** **Registered 2026-08-04. This is the bar every setup in the manual must clear**, and it closes the register's long-standing "no outcome measure exists" gap.
- **Breakeven at 1R is 50%.** A random entry with a correctly-sized stop is meaningfully negative, which is what a null should look like. **A setup that wins 45% has found nothing.**
- **Resolved by first touch, not by excursion size**, because excursion magnitude cannot establish order and 17–19% of cases had touched both barriers.
- **Price travels further down than up on all three products** at three hours in RTH (41 / 45 / 41% larger), and **the control kills the obvious explanation**: ES rose 8.2% and NQ 13.6% over the sample, so the asymmetry runs *against* the drift on two of three.
- **The mirrored short numbers are NOT registered as an edge and must not be traded on.** A barrier race is not a P&L; 10–19% of cases are unresolved and were on average moving against shorts in a rising market; effective sample is roughly **260 independent RTH episodes, not 9,243**, because minute anchors against 3h windows overlap ~24×; ES and NQ are near-duplicate tapes so three products is closer to two observations; and **no costs are modelled.**

### C-056
**Claim:** Expressed in units of the stop that session requires, the typical three-hour favourable excursion **exceeds 1R outside regular hours and falls short of it inside them**, on all three products: ES **0.86R** RTH vs **1.22R** outside, GC **0.92R** vs **1.04R**, NQ **0.83R** vs **1.15R**.
> ⚠ **STALE as of 2026-08-05. Do not quote.** This claim is arithmetic dividing C-055's excursions by C-053's floors, and **both inputs changed.** Substituting only the rebuilt floors moves the RTH figures to roughly ES 0.98R, GC 0.93R, NQ 0.99R, which **very nearly erases the shortfall the claim exists to describe.** The excursions are still on pooled data, so the true figures are not yet known and could land either side of 1R. This is the single largest open measurement item in the register.
**Kind:** hypothesis (comparative)
**Class:** MEASURED. NOT ESTABLISHED
**Provenance:** MEASUREMENT
**Source:** derived by combining C-053 (the session-specific noise floor) with C-055's excursion distribution; docs/trader-manual/chapters/09-getting-in-managing-getting-out.md §9.5.
**Testable:** YES. But the test that matters is a **net** one, and it cannot be run yet.
**Cost:** HIGH (blocked on fill data)
**Notes:** **Registered 2026-08-04. Deliberately NOT `TESTED`, despite being arithmetic on two measured quantities**, and the reason is the one that matters:
- **It is gross.** Fills are worse when fewer people are trading, **slippage has never been measured on these products**, and the overnight advantage is 0.04R to 0.32R. A cost of a few ticks per side plausibly consumes all of it. Until costs are measured this is **not a reason to move trading hours.**
- The mechanism is arithmetic and not mysterious: from day to overnight, **the noise band shrinks faster than three-hour travel does**, so a smaller stop buys about the same distance. That is consistent with C-053 (ES/NQ bands roughly halve overnight, GC's barely move) and with C-054.
- One six-month period, one volatility regime, and the same effective-N deflation as C-055.
- It is the first result in this manual pointing at **where opportunity is and where risk is cheapest being the same place**, and it came from combining two measurements neither of which showed it alone. That is a reason to run the cost study, not a reason to act.

### C-057
**Claim:** Costs are treated as **zero** throughout this manual. That is an operator ruling for the purpose of calculation, **not a measurement**, and **no fill history exists from which slippage could ever be measured retrospectively.**
**Kind:** ruling (scope decision)
**Class:** ASSERTED
**Provenance:** OPERATOR
**Source:** operator ruling 2026-08-04, in response to the register's request for commission and fill data.
**Testable:** **NO, not retrospectively.** Measuring slippage needs paired intended-vs-achieved prices. The operator confirms **no fill history exists**, so the paired record cannot be reconstructed. It would require prospective recording from here on.
**Cost:** -
**Notes:** **Registered 2026-08-04. This ruling closes a question by removing it, and the consequences must be carried visibly rather than forgotten.**
- **What the operator ruled:** no commission number is needed; assume slippage does not exist for calculations; **carry a caution about high-slippage and high-spread times instead.**
- **The operator sends orders through several platforms and uses market orders most of the time**, sometimes limit. That is the worst case for this ruling: **slippage lives almost entirely in market orders**, so the assumption is being made precisely where the cost is largest.
- **Consequence for C-054 and C-056, and it is the important one.** Both are gross-of-cost findings, and the overnight advantage in C-056 is only **0.04R to 0.32R**. Since costs cannot be measured, **neither claim can ever be promoted to `TESTED` on this data.** They are permanently bounded rather than pending. The register should stop listing costs as future work.
- **What replaces measurement:** the **quoted spread by hour**, if bid and ask are recorded. That gives a floor on the cost of a market order and shows how far the book widens overnight, which is exactly where C-056 is exposed. A bound may be enough to kill or survive the finding. It is not slippage (it ignores impact beyond the top of the book) and must not be described as such.
- **Consequence for chapter 9 §9.2**, which currently advises waiting with a patient order overnight. That was reasoning, not measurement, and the operator's actual practice is market orders. The chapter must address what a market-order trader should do, not only describe the better alternative.

### C-058
**Claim:** Absorption and sweep events, traded as a **fade of the aggressor**, do **not** beat a matched random-entry baseline on this data. Gold, the only product with a usable sample, measures **+4.2pp (absorption) and +3.0pp (sweep)** naively: but **347 events span only 23 trading days**, and with the trading day as the unit of observation the lift is **+2.6pp ± 10.7** and **+2.9pp ± 9.5**, positive on **14 and 13 of 23 days.**
**Kind:** hypothesis (tested)
**Class:** **MEASURED. NOT ESTABLISHED** (a null, not a refutation)
**Provenance:** MEASUREMENT
**Source:** docs/trader-manual/findings/marker-and-exit-studies-2026-08-04.md; pre-registration in findings/marker-test-PREREGISTRATION-2026-08-04.md, filed **before** the query ran; `research.marker_trades`, `research.ft_sample`.
**Testable:** YES, but **not on this data**. See notes.
**Cost:** LOW to re-run, HIGH to make conclusive.
**Notes:** **Registered 2026-08-04. This is the first pre-registered test in the register, and it returned a null against all three of its own pre-declared null conditions.**
- **The control was matched on product, hour of day AND direction**, from 22,668 sampled anchors: necessary because C-055's down-excursion asymmetry means a random short beats a random long, so an unmatched comparison would credit the marker for whichever way it pointed.
- **The deciding fact was clustering, not the point estimate.** Median gap between gold events is **8 minutes** and **311 of 346 consecutive pairs fall inside a single 3-hour window**: they watch one move resolve rather than sampling independent moves. **The pre-registered power table was optimistic by a factor of two** because it computed 2SE from raw event counts; the cluster-robust band is ±10.7 where the naive band was ±5.3. **Same error class as the effective-N inflation that demoted C-021/C-022**: recorded because I predicted the direction of the error and still under-sized it.
- **ES and NQ were destroyed by the complete-window filter**, losing 82–89% and 41–56% of events against gold's 26%, leaving 16–71 events. Four of six cells could never have answered anything.
- **This is not evidence the markers fail.** A five-point effect (the size that would matter) is invisible here. It is also **consistent with chapter 6's teaching** that these markers reverse meaning between states: pooling balance and trend should measure near zero. That makes a testable prediction (split by state, the halves separate), which **23 days cannot power.**
- **What would settle it: roughly 200 trading days of events, against 23.** A recording problem, not an analysis problem.
- Exploratory splits looked at and **not** registered as findings (same 688 trades cut four ways, none surviving its band): RTH beat overnight; fading a seller beat fading a buyer.

### C-059
**Claim:** Taking half off at 1R with the stop to entry and a runner to 2R is worth **−0.006R ± 0.004** against taking the whole position off at 1R. And **it increases the variance of outcomes rather than reducing it**, in every product, session and direction measured.
**Kind:** fact (measurement)
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** docs/trader-manual/findings/marker-and-exit-studies-2026-08-04.md; `research.ft_exit`, 22,668 random entries sampled every 5 minutes, complete 3h windows.
**Testable:** YES. Re-runnable.
**Cost:** LOW
**Notes:** **Registered 2026-08-04. Closes §9.7's "what is measured: nothing", and corrects that section's stated rationale.**
- **The variance result is the substantive one and it contradicts the standard justification.** Scaling out **does not touch the losing side**: if price reaches the stop first, the partial never triggered and the full 1R is lost. It only splits the winning side, turning one certain +1R into a spread between +0.5R and +1.5R. Measured, variance rises in every cell (e.g. ES RTH long 0.923 → 0.946; GC outside long 0.962 → 1.007). The smoothing traders expect comes from cutting size *before* the loss, which is a different rule.
- **Corrected 2026-08-05.** This entry previously argued that "splitting wins while leaving losses alone **cannot** reduce variance". That is false as a general statement, and the council supplied the counterexample: cutting wins pulls the winning outcomes towards the mean and can reduce total dispersion. What is true of *this* rule is narrower and is why the measurement came out as it did: **the wins are not cut, they are spread.** A fixed +1R becomes a range, so an outcome that was certain becomes uncertain on the only side the rule touches. **The claim now rests on the measured variances, not on the argument**, which is the correct order and was not the order it was written in.
- **The psychological case survives; the statistical case does not.** chapter 10.4's point about judgement after losses is unaffected.
- **The sign flips by direction** (scaling out helped shorts and hurt longs), which is C-055's asymmetry showing through, not a fact about scaling out.
- **Runner odds once 1R is reached:** reaches 2R 36.9 / 41.4 / 36.0%, returns to entry 39.9 / 39.7 / 38.7%. Near a coin flip, which is why the rules finish level.
- **Magnitude is the point.** 0.006R against an outcome spread of ~1.0R, and **less than half the cost of crossing the ES spread (C-060).** The exit rule is the smallest term in the equation.

### C-060
**Claim:** **ES is a one-tick market at nearly every hour** (1.02 ticks in the NY afternoon, 1.18 overnight; 82–98% of quotes one tick wide). But **the size resting at the best price falls from ~44 contracts to ~9 overnight, a drop of about four fifths.** **NQ is not a one-tick market at any hour** (2.28–2.55 ticks in the afternoon, 5.7–6.5 overnight, only 2–7% of quotes one tick wide), with ~2 contracts at the touch around the clock.
**Kind:** fact (measurement)
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** docs/trader-manual/findings/spread-and-depth-by-hour-2026-08-04.md. `Bbo_quotes`, 3-day window ending 2026-08-04.
**Testable:** YES. Re-runnable in ~10 seconds using a hash aggregate (avoid `percentile_cont`, which does not finish on a 2.5 GB hypertable over the 9p mount).
**Cost:** LOW
**Notes:** **Registered 2026-08-04. This is the replacement for the slippage measurement that C-057 established can never be run**, and it does real work despite being only a floor on cost.
- **It rescues C-056 from its main objection.** Crossing the spread twice costs **0.018R more** overnight on ES, **0.020R** on NQ, **0.004R** on GC, against advantages of 0.36R / 0.32R / 0.12R: about **one twentieth of the edge.** The spread does not consume the overnight advantage. **C-056 stays `MEASURED. NOT ESTABLISHED`**, because a floor on cost is not a measurement of cost, but the objection that would have killed it does not.
- **The surviving objection is size, not spread**, and it is more useful because it tells the trader what to change. At one or two contracts the measured cost is the real cost. At ten or twenty ES the overnight book cannot fill at the touch and the true cost is unmeasured and larger. **Depth behind the best price is not in this data.**
- **The gold figures span a contract roll** and both contracts are unrepresentative: the outgoing one measured 4.5–10 ticks wide, which is itself a warning about trading through a roll.
- Three days, one regime, and no economic-release windows verified to be included.

### C-061
**Claim:** The **direction of the overnight move does not predict the New York session that follows.** Continuation measures **ES 56.1% / GC 39.0% / NQ 52.6%** against a drift-adjusted chance baseline of **51.9 / 49.3 / 51.6%**; correlation between the overnight move and the NY move is **+0.067 / −0.179 / +0.079** against a 2SE of **±0.22**. Every product sits inside its own band. Splitting by the size of the overnight move produces no monotone pattern.
**Kind:** hypothesis (tested)
**Class:** **MEASURED. NOT ESTABLISHED** (a null)
**Provenance:** MEASUREMENT
**Source:** docs/trader-manual/findings/overnight-continuation-2026-08-04.md; `minute_bars`, `source='history'`, 82 days ES/GC and 76 NQ. Overnight = 09:30 ET price minus the prior 18:00 ET session-open price; NY = 16:00 minus 09:30.
**Testable:** YES. Re-runnable; needs more days to resolve a small effect.
**Cost:** LOW
**Notes:** **Registered 2026-08-04. Closes chapter 3.8's stated gap and answers the operator's own observation** that overnight moves sometimes continue and sometimes reverse. Both do happen; **direction alone does not tell you which.**
- **The chance baseline is the methodological point and it is not 50%.** The sample rose on most days, so "overnight up then NY up" is common simply because both were usually up. Measured naively against 50%, ES's 56.1% would read as a real effect; against its true chance rate of 51.9% it is nothing. **Whenever an agreement rate is counted, the accidental agreement rate must be computed first.** This is the same discipline that killed the sign screen in [[research-screen-margin-vs-harness-error]].
- **Correlation is the drift-robust statistic here** (it is invariant to a constant added to either series) and it is ~0 on all three.
- **Gold leans towards reversal** (−10.3pp against chance, correlation −0.179) and does not clear its band. It is the only cell worth re-testing with more data.
- **This tests the crudest version of the question and only that version.** It does not touch the working practice that a move made on thin overnight participation reverses more easily, because that conditions on participation and this measurement did not. chapter 3.8 says so explicitly.

### C-062
**Claim:** The operator's own trade journal is a distinct evidence layer under chapters 7 and 9, and its extent is **gold, five minute bars, thirteen trading days**, plus interview.
**Kind:** fact (provenance)
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** docs/trader-manual/sources/journal/ ; used in chapters/07-building-a-trade-idea.md §7.4, §7.6, §7.8.
**Testable:** NO as stated. The practices it carries are separately testable; the layer itself is a fact about where they came from.
**Cost:** n/a
**Notes:** **Registered 2026-08-05 by the eleven-chapter doctrine review**, which found the manual was carrying operator practice without ever naming the size of the record it came from. That size matters: thirteen days on one product at one bar size is short enough that a single good week dominates it, and every claim sourced to this layer inherits that. Claims C-072 to C-074 all sit on it. **183 journal screenshots remain unread**, so the layer is not yet fully harvested.

### C-063
**Claim:** Essentially every technical trade is one of four things: a trend continues, a trend ends, a level holds, a level fails.
**Kind:** definition (organising)
**Class:** ASSERTED
**Provenance:** THIRD-PARTY (Adam Grimes)
**Source:** docs/trader-manual/sources/cpc/framework-mining.md:166 ; used in chapters/08-worked-scenarios.md.
**Testable:** NO. It is a partition of a space, not a prediction. It can be judged only on whether it is exhaustive.
**Cost:** n/a
**Notes:** Registered 2026-08-05. **It is not exhaustive on our own material**: two of the manual's eight scenarios fit none of the four, and chapter 8 now says so in the table rather than forcing them. The review also caught a claim that had been smuggled in under this label, that trend continuation works best when level trades work worst; that sentence was **not** organising, was supported by nothing, and has been deleted. The lesson is recorded because it is the failure mode of borrowed frameworks generally: **a label saying "organising only" protects the taxonomy, not every sentence written next to it.**

### C-064
**Claim:** Across many trades the entry trigger contributes least to expectancy; context and setup dominate. **This manual disagrees for a leveraged trader**, on the grounds that entry quality decides whether you survive being right slowly.
**Kind:** claim
**Class:** ASSERTED on both sides
**Provenance:** THIRD-PARTY (Grimes) for the first half; MODEL for the disagreement
**Source:** docs/trader-manual/sources/cpc/framework-mining.md:229-238 ; chapters/07-building-a-trade-idea.md §7.4.
**Testable:** YES, and expensively. It needs entry-quality variation held against a fixed idea, which needs a fixed idea that has itself been measured. Nothing in this register qualifies yet.
**Cost:** HIGH
**Notes:** Registered 2026-08-05. Neither side has been measured here. The chapter states it as a reasoned disagreement with a **named** source so the reader can weigh it rather than inherit it. Grimes is now named in the text; he previously appeared as "a well-known source", which hid that the manual's whole three-layer shape is borrowed from the person it is disagreeing with.

### C-065
**Claim:** Effort against result is one question, and it is the question behind **three** markers the manual otherwise teaches separately: absorption, aggression, and the failed breakout.
**Kind:** definition (organising)
**Class:** ASSERTED
**Provenance:** THIRD-PARTY (the Wyckoff tradition, ~100 years old)
**Source:** chapters/06-markers-and-what-they-mean-when.md, opening section; chapters/01-how-price-moves.md §1.10.
**Testable:** Only through the markers it organises.
**Cost:** n/a
**Notes:** Registered 2026-08-05. It was **four** markers until this review; a volume-spike row was cut because no volume threshold for it existed anywhere in this manual, on any product. **C-082 has since supplied the threshold, and the row stays cut on different and better grounds**: a volume spike on its own is not a mismatch between effort and result, it is effort with the result still unknown, and the "effort, no result" row already covers the case where the result fails to arrive. The chapter's warning that a mismatch only counts when the effort was heavy for the time of day now carries C-082's number instead of an admission of a gap. No single test can settle the organising question itself, and the chapter no longer claims one could.

**CORRECTED 2026-08-06. The "one of the three has been tested" line was stale and had propagated into the chapter footer verbatim.** **Two** of the three have now been tested: absorption (C-058, null, and underpowered) and aggression (C-089, null, and adequately powered). The failed breakout has not been tested at all. **The correction that matters is not the count.** Neither test was a test of the effort-against-result reading: C-058 tested absorption as a fade at a level, C-089 tested aggression as a burst used on its own as an entry with no level and no state. So two markers underneath the organising question have now failed in two uses that the question does not make, and the question is **exactly as unmeasured as it was before either ran**. Recorded in this shape because the tempting error is the reverse in both directions: reading two nulls as damaging to the organising claim, or reading "the tests missed the real reading" as a defence of it. It is neither. See C-089's own entry for what its null does and does not cover.

### C-066
**Claim:** The size of the move that leaves a range is proportional to the work done inside it: a long wide range promises a larger move than a short narrow one.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** THIRD-PARTY (~100 years old)
**Source:** chapters/02-reading-the-state-of-the-market.md §2.6.
**Testable:** YES. Range duration and width against subsequent excursion, on `minute_bars`.
**Cost:** MED
**Notes:** Registered 2026-08-05. **Not run.** Chapter 2's evidence section previously said this was "being measured now", which was false and has been corrected to "written down as a study, not run". The chapter permits the idea to set expectations and forbids it from calculating a target.

### C-067
**Claim:** A range is where a large position is being built, so the useful question inside one is who is building rather than which way it breaks.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** THIRD-PARTY (~100 years old)
**Source:** chapters/02-reading-the-state-of-the-market.md §2.6.
**Testable:** NO as stated. Nothing available to this manual identifies a single accumulating participant.
**Cost:** n/a
**Notes:** Registered 2026-08-05. **Three ordinary alternatives produce an identical chart** and are now stated in §2.6: the two sides simply agree, nobody large is present at all, or positions are being passed between participants with no view. A quiet holiday afternoon is the second of those far more often than it is the first. The cost of the wrong reading is specific, which is why it is written into the chapter: an empty range read as accumulation becomes a large expected move that never arrives, and a target sized from a move nobody was building. This is also the one place the manual lets a story about an unseen participant stand, which §1.10 now says openly instead of claiming the manual had left such stories behind.

### C-068
**Claim:** A thin push beyond a range edge that returns quickly inside is the signal ranges produce, and it is believable when the push was quick and thin, the return was quick, and the edge had held before. **But an edge that has held four or five times has had its defence consumed**, and repeated holding is a warning rather than a stronger version of the same condition.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** THIRD-PARTY (spring / upthrust)
**Source:** chapters/02-reading-the-state-of-the-market.md §2.6; chapters/08-worked-scenarios.md scenario 1.
**Testable:** YES, and it is the pre-registered test that has not been run. Add test count as a conditioning variable.
**Cost:** MED
**Notes:** Registered 2026-08-05. The two halves were in **different chapters and contradicted each other**: §2.6 read "held more than once" as pure support while chapter 8 warned off an edge held four or five times. Both are now in both places. The reconciliation is the mechanism, not a compromise: an edge must have been defended to have anything sitting beyond it, and defending is what uses that up, so the condition is non-monotone and there is a middle where it is best. **Where that middle sits is unmeasured.** The manual gives "once or twice useful, five a warning" as convention, not as a measured boundary.

### C-069
**Claim:** Positioning information has three horizons that do different jobs. **Old positioning gives you the where. New flow gives you the when.**
**Kind:** definition (organising)
**Class:** ASSERTED
**Provenance:** THIRD-PARTY
**Source:** chapters/07-building-a-trade-idea.md §7.3.
**Testable:** Partly. Staleness of a large trade is measurable in principle and is not measurable from outside the exchange, which is the point §7.3 makes.
**Cost:** HIGH
**Notes:** Registered 2026-08-05. The specific warning attached to it is the useful part and is not itself a market claim: a large trade seen two hours ago may already have been closed in pieces nobody saw, so it marks **a price that mattered to somebody**, which stays useful, rather than a position still open, which is unknown. A paragraph claiming that repeated same-size orders at one price identify a single participant working a large position **was deleted from §2.5 in this pass**; nothing available to this manual supports that inference.

### C-070
**Claim:** At any moment the population of holders can be badly one-sided, and making the uncomfortable side act is often what the next session does. A strong push shortly before a session opens is therefore frequently a reason to look the other way.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** THIRD-PARTY
**Source:** chapters/07-building-a-trade-idea.md §7.3.
**Testable:** YES for the narrow version: pre-open directional push against the direction of the session that follows.
**Cost:** LOW
**Notes:** Registered 2026-08-05. Related but **not** the same as C-061, which measured overnight direction against the New York session and returned a null on all three products. C-061 conditions on the whole overnight move; this conditions on a push immediately before the open. The chapter states it as a question worth asking every time, explicitly not as a rule. **It must not be read as surviving C-061**, because it was never tested.

### C-071
**Claim:** Form a view from the futures alone before adding the options read, because the options read is a **condition** rather than a direction and because you cannot notice a disagreement if you only ever formed one opinion.
**Kind:** practice
**Class:** ASSERTED
**Provenance:** THIRD-PARTY
**Source:** chapters/07-building-a-trade-idea.md §7.3.
**Testable:** NO. It is a procedure for avoiding a reasoning failure, not a prediction.
**Cost:** n/a
**Notes:** Registered 2026-08-05. Carries real weight given C-075: on ES and NQ the options input is delayed by roughly fifteen minutes, so a view built on it and then confirmed by the futures has been confirmed by data that is fresher than the thing it is confirming.

### C-072
**Claim:** The operator's written confirmation standard is **two five minute bars judged as one ten minute decision**: both closed, both closing in the trade's direction, inside a window chosen in advance, and satisfied by **either** a momentum bar or an absorption bar depending on what the place called for.
**Kind:** practice
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** C-062 (journal, gold, 5m, 13 days); chapters/07-building-a-trade-idea.md §7.4.
**Testable:** YES on gold. The bar definitions are computable from `minute_bars` plus flow.
**Cost:** MED
**Notes:** Registered 2026-08-05. **It has not been tested and it did not pass anything.** Its extent is one product, one bar size, thirteen days. The chapter now says so in the text and again in its evidence section, because written out in full it reads far more authoritative than its source supports. The genuinely transferable part is structural rather than numeric: **two opposite bar types both count, and which one you want is decided by the place before price arrives**, which is the same discipline as writing down what would count before looking.

### C-073
**Claim:** Before acting, write what you like and what you dislike about the trade. **This manual makes an unanswered objection a gate (do not take it), where the recorded practice used it as a size discount (take it smaller).**
**Kind:** practice, with a stated departure
**Class:** OBSERVED for the practice; ASSERTED for the departure
**Provenance:** OPERATOR for the practice; MODEL for the departure
**Source:** C-062; chapters/07-building-a-trade-idea.md §7.6.
**Testable:** YES in principle, and not on this data. It needs the trades not taken, which no record contains.
**Cost:** HIGH
**Notes:** Registered 2026-08-05 as an open disagreement with recorded practice. **SETTLED 2026-08-05 by the operator: the gate wins.** The draft chapter had the two lists setting position size, which collides with chapter 10's fixed fraction, with chapter 9's ordering, and with **C-024**, where the system's own two lower confidence grades could not be told apart. Sizing on how good a trade feels varies risk on a quantity this register has tested and found empty. **The manual's rule is now the gate, and chapter 10 sizes every trade that passes it identically.** The recorded half-size practice stays in this entry and is noted in the chapter's evidence section, so the departure is visible rather than silent. The reasoning for the gate: a half-size doubtful trade still consumes attention, patience and a slot in the day, so the discount lets the doubtful trades through rather than filtering them.

### C-074
**Claim:** Two disciplines from the same record: **sitting out must be justified in writing exactly like trading**, and **before acting, say what has changed in the last hour.**
**Kind:** practice
**Class:** OBSERVED
**Provenance:** OPERATOR
**Source:** C-062; chapters/07-building-a-trade-idea.md §7.7, §7.8.
**Testable:** NO.
**Cost:** n/a
**Notes:** Registered 2026-08-05. Both are guards against a reasoning failure rather than claims about markets. The second targets the case the review found hardest to catch: reasoning done in the correct order, an hour ago, applied to a market that has moved underneath it.

### C-075
**Claim:** There is a price at which aggregate dealer gamma changes sign. Above it dealer hedging dampens moves; below it, it amplifies them. **The condition is a property of where price stands right now, not of the day**, so it can invert inside a session.
**Kind:** claim (market) resting on a fact (code)
**Class:** ASSERTED for the market behaviour; the computation is CODE-verified
**Provenance:** THIRD-PARTY for the mechanism; CODE for the level
**Source:** `src/booksmart/options/engine.py::_zero_gamma_profile` (verified 2026-08-05: nearest sign crossing to spot, on the gflows profile method, computed for all three products; the CBOE path differs only in grid). chapters/05-who-is-in-the-market.md §5.3, §5.4, §5.9.
**Testable:** YES, and it is the highest-value untested claim in chapter 5: behaviour of breaks above versus below the computed level.
**Cost:** MED
**Notes:** Registered 2026-08-05. **Three limits, all in the chapter.** It rests on an assumption about who sold the options. It is computed on ES and NQ from a **delayed** vendor snapshot, roughly fifteen minutes behind, polled every ten minutes, so near the level the answer you are reading may already be the wrong side. And near the level small errors flip the answer, which is exactly where the trader most wants to use it. The dealer-flow extensions (vanna, charm) are CBOE-path only and are **not** computed for gold; the flip itself is. chapter 5.4's table of consequences **inverts** with this condition, so reading the condition once at the open and applying it all day is the specific way this costs money.

### C-076
**Claim:** Close a trade that has not worked within **three hours**, with one narrow exception, and never hold across 17:00 to 18:00 ET.
**Kind:** practice
**Class:** ASSERTED
**Provenance:** MODEL, from the horizon of C-055
**Source:** chapters/09-getting-in-managing-getting-out.md §9.9.
**Testable:** YES. Time-stop horizon against outcome, which is a direct extension of the C-055 harness.
**Cost:** LOW
**Notes:** **Registered 2026-08-05, and the honesty here matters more than the number.** **Operator ruling 2026-08-05: three hours stands as the working rule with its provenance stated in the text, and is replaced when the day-type study returns a measured horizon.** **The day-type study has now run (C-081) and did NOT return a measured horizon, so the replacement trigger has not fired and this claim stands unchanged.** What the study did do is support the rewrite: holding past three hours showed no measurable gain in any cell, and the day-type condition the council cut adds nothing once the position is checked. Three hours is **not a measured optimum**. It is the longest horizon the C-055 study looked at, and it became the rule by being the edge of the data. The chapter says this in those words. The exception was rewritten in this pass after the council found the first version fired on a population **enriched for being on the wrong side of the trend**, because its condition was day-scoped while its action was position-blind; a stricter day classifier could not fix that. It is now scoped to the position: it applies only if the position is **in profit** and moving with the day, it is **not** permission to hold (it swaps the clock for a stop), the stop respects the chapter 9.3 floor, and giving back more than the original risk from the best point ends it. **If the position is flat or losing when the limit expires, close it and do not read the day at all.**

### C-077
**Claim:** **A stop may move when structure moves it. A stop may never move because of where price is relative to your entry, or because of how the position feels.**
**Kind:** practice
**Class:** ASSERTED
**Provenance:** MODEL, from the mechanics in chapter 1
**Source:** chapters/10-risk-and-survival.md §10.2.
**Testable:** Partly, and only per-chain. C-059 tests one adjacent question and returns a null.
**Cost:** MED
**Notes:** Registered 2026-08-05. The rule is stated as a test on the **reason** because every rule stated on the action was found to be either evadable or contradicted by a sanctioned exception. Exactly three tightenings are sanctioned, each named and each cross-referenced (9.7, 9.8, 9.9), and anything else fails the two-part test. The related finding is that a poor entry requires a **reward-to-risk recheck** rather than a stop adjustment: a smaller position in a worse trade is still a worse trade.

### C-078
**Claim:** Cap total open risk across all positions, and **count ES and NQ as one position** for that purpose.
**Kind:** practice
**Class:** **TESTED 2026-08-05**
**Provenance:** MODEL, now confirmed on OWN DATA
**Source:** chapters/10-risk-and-survival.md §10.4; chapters/09-getting-in-managing-getting-out.md §9.11 item 7. Test in findings/es-nq-correlation-2026-08-05.md.
**Testable:** DONE.
**Cost:** LOW
**Notes:** Registered 2026-08-05 as a conservative guess, **tested and confirmed the same day, and the guess was understated**. Figures are front-month only after C-083; the pooled version of this study gave 0.90 to 0.92 and 37.3% against 19.3%, so **the contamination barely moved this result**, unlike the volume and range measurements. Return correlation is 0.87 to 0.91 at every window from 5 minutes to 3 hours (6,989 / 1,122 / 546 / 186 non-overlapping observations), so it does not decay at the horizons traded; NQ moves about 1.6x as far as ES. The decision-relevant measure is the joint trade outcome: on 1,896 paired readings over 33 sessions, with each product's own chapter 9.3 floor as its stop, **both stops are hit 36.2% ±3.9 of the time against 18.4% under independence**, and the two trades end the same way 80.4% ±4.9 of the time. The gap is about nine times its own error band, which makes this one of the few results here where the effect dwarfs the uncertainty. **Gold was measured at the same time and lands between the two**: correlation 0.34 to 0.50 against the indices, both stops hit 24.7% ±4.2 (ES) and 25.5% ±4.4 (NQ) against about 19% under independence, which is a lean rather than a finding. Gold's correlation with the indices is **positive**, not negative, over this window. **One caveat inherited from C-083:** the stops used are the contaminated chapter 9.3 floors, which are too wide on ES and NQ. Both marginals and the independence baseline shift together, so the comparison holds, but the absolute rates would move on corrected floors.

### C-079
**Claim:** Risk a fixed fraction on every trade, and set in advance a second smaller fraction plus the drawdown level that switches you onto it, with a high-water mark governing restoration.
**Kind:** practice
**Class:** ASSERTED, resting on TESTED C-024 for the part that forbids confidence-weighted sizing
**Provenance:** THIRD-PARTY for the fixed fraction; MODEL for the step-down structure
**Source:** chapters/10-risk-and-survival.md §10.3.
**Testable:** NO for the specific fractions, which depend on circumstances the manual has no view on.
**Cost:** n/a
**Notes:** Registered 2026-08-05. The argument for the step-down was **corrected in this pass**: it had been justified by compounding, which is wrong, because a fixed fraction already shrinks the risked amount continuously as the account falls. The real argument is about judgement, and the chapter now says so: the moment you most need to stop digging is the moment the urge to make it back fastest is strongest, so the rule has to exist before it is needed. **C-024 is now cited in the chapter text** rather than left as an unsupported assertion that confidence and accuracy are unrelated; the measured fact is that the system's own two lower confidence grades could not be told apart.

### C-080
**Claim:** An extreme where a move ended abruptly rather than tailing off is a **target**, valid for hours and not for days, and it does **not** relocate the stop.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** THIRD-PARTY
**Source:** chapters/06-markers-and-what-they-mean-when.md §6.12; chapters/09-getting-in-managing-getting-out.md §9.6.
**Testable:** YES. Return rate to an abrupt extreme against a matched baseline, by age.
**Cost:** MED
**Notes:** Registered 2026-08-05. Two defects fixed in this pass. The chapter had called it "a poor place to hide a stop", which reads as a stop-placement rule and collides with §10.2, where the stop goes where the idea fails; the correct and narrower statement is that **§10.2 owns the location and an unfinished extreme decides only how much room beyond it**, which makes it a reason not to shave the stop rather than a reason to move it. And a frequency claim that one of the two ending types is "the more common" was **cut**, because nobody has counted on these products. The staleness limit (today or last night, not a day already closed) is convention and is unmeasured.

### C-081
**Claim:** At the three-hour limit, **whether the trade is in profit** carries the information. The **type of day and the direction of the day add nothing on top of it**, and holding past the limit shows no measurable gain.
**Kind:** claim
**Class:** MEASURED-NOT-ESTABLISHED, and **EXPLORATORY**
**Provenance:** OWN DATA, `research.dt_sample`, 3,050 anchors with a complete six-hour record over 32 to 42 exchange sessions per product, 2026-05-19 to 2026-08-02.
**Source:** findings/day-type-and-time-limit-2026-08-05.md. Supports chapters/09-getting-in-managing-getting-out.md §9.9 and C-076.
**Testable:** YES, and it needs re-running properly. See notes.
**Cost:** MED
**Notes:** Registered 2026-08-05. **This claim may not be quoted as evidence for anything**, for two stated reasons. First, it is **not pre-registered**: cell counts were inspected while sizing the study, which is the exact thing `marker-test-PREREGISTRATION-2026-08-04.md` exists to prevent. Second, it is **underpowered by the same factor that killed C-058**: 32 to 42 sessions per product where roughly 200 are needed, and the cell §9.9's exception turns on has 75 readings over 17 sessions. What it shows: on trades still open at three hours, the with-the-day contrast is +2.5, +1.2, −5.0 and −4.4 points across the four strata against bands of about ±17, leaning both ways; the gain from holding to six hours rather than closing is between −0.23R and +0.25R against bands of about ±0.37, in every cell. The large in-profit gap (76% against 23% on trending days) is reported but is **substantially mechanical**, since a trade in profit is nearer its target. **The rotational-day cells are the internal control** and they return 49.4% and 50.3% against a construction baseline of exactly 50%, confirming the pipeline does not manufacture structure. A defect caught during the build is recorded in the finding: New York noise floors applied to overnight anchors inflated the still-open-at-three-hours rate to 42.5% against C-055's 16-19%, and session-appropriate floors brought it to 6.6-9.0%.

### C-082
**Claim:** Heavy volume is **between one and a half and two times the typical five minute bar for that hour of the day**, on all three products. A fixed contract count is not a threshold, it is a different test at every hour.
**Kind:** claim
**Class:** TESTED
**Provenance:** OWN DATA, 7,026 ES / 8,393 GC / 7,535 NQ complete 5m bars, **front month only**, about seven weeks per product ending 2026-08-05.
**Source:** findings/volume-thresholds-2026-08-05.md. Replaces the gap admitted in chapters/06-markers-and-what-they-mean-when.md §6.1; table at §6.15.
**Testable:** DONE for the threshold. **NOT tested for usefulness**: nobody has shown that a bar at 1.7x its hour predicts anything.
**Cost:** LOW
**Notes:** Registered 2026-08-05, **and corrected the same day before anything was built on it.** The first version pooled the whole bar history and reported 1.94x / 1.97x / 1.93x; that sample was 8% ES, 9% NQ and 38% GC back-month bars from a contract carrying single-digit daily volume, which sat at the bottom of every distribution. Corrected, front month only: the busiest fifth sits at **1.67x** the hour's median on ES, **1.80x** on GC, **1.63x** on NQ. **The multiple is not flat across the day**: about 1.4 between 10:00 and 14:00 ET and about 2.0 overnight, because busy hours cluster tightly around a high level while one participant can double a quiet bar. Gold holds 1.51 to 2.04 across all 24 hours; ES and NQ hold everywhere **except 09:00 and 16:00 ET**, both cash session boundaries and therefore two populations in one hour. The busiest one bar in sixteen is 2.9x (NQ) to 3.8x (ES), unstable hour to hour, a guide and not a cut. **Read the class carefully:** this establishes what heavy *is*, not that heavy *matters*. Every marker resting on heavy volume is still untested against C-055, and C-058 is the warning about what happens when such a test is finally run.

### C-083
**Claim:** For four to five months of its record, each product's contract in this database was **not the contract being traded**. Every study that pooled the full history mixed a traded contract with an untraded one.
**Kind:** data defect
**Class:** TESTED, and it is a fact about our data rather than about the market
**Provenance:** OWN DATA.
**Source:** findings/contract-roll-contamination-2026-08-05.md.
**Testable:** DONE. One query: daily volume by week, per instrument.
**Cost:** n/a
**Notes:** Registered 2026-08-05. **ESU6 and NQU6 traded one to nine contracts per day before 2026-06-15**; GCQ6 was the back month until 2026-05-27 (**boundary corrected 2026-08-05** from the 06-04 first recorded; GCM6 held the front from 2026-03-23 to 05-26, and GCM6's own predecessors are not in the database at all). **The full front-month map, every boundary measured from daily volume crossovers, now lives in `research.front_month` and the `research.fm_bars` view; studies should join it rather than re-deriving a window.** A second correction: GCM6 is a perfectly good front month for nine weeks and every gold study had been discarding it, so gold's usable history is 18.7 weeks, not 8. **Measured consequences so far:** C-082's volume figures were wrong and are fixed; **C-053's stop floors were rebuilt 2026-08-05 and THIS ENTRY'S ORIGINAL DAMAGE ASSESSMENT WAS WRONG.** It recorded ES as 20% too wide and NQ as 23% too wide, citing front-month floors of 14.75 and 97.00. Those figures were computed without the completeness gate the published method uses. The faithful rebuild gives **ES 15.50 and NQ 100.25**, moves of 13% and 16%, and **all six published floors sit inside the rebuilt 95% bands**, so none of them was refuted. Gold moved by 2% or less at every timeframe. The real defect was **false precision**, not a wrong number: 31 trading days cannot support "119.50". See findings/stop-floors-rebuilt-2026-08-05.md. **The lesson this entry now carries is about itself:** a correction filed in the same session as the discovery got its own arithmetic wrong by skipping the gate, and it read as more alarming than the truth. Corrections deserve the scepticism their originals get. **The missing history cannot be recovered, checked 2026-08-05 and now closed.** ESM6, NQM6, GCJ6 and GCG6 all return `rp_code 7, reference data not available` from the provider's history plant, against a live control (ESU6) that returned 9,850 bars in 5.5 seconds through the identical code path. **Expired contracts are deleted.** So ES and NQ are permanently capped at about three months of history, the truncation to front-month data makes those samples smaller rather than better, and **the standing consequence is that a contract must be archived before it expires or its history is gone at any price.** **Rebuilt and closed:** C-082, C-053, chapter 3.3's hourly ranges, and on 2026-08-05 **C-032, C-033, C-034, C-035 and C-040**. **None of those five had appeared on this list, and that is its own lesson: the affected set was written from memory rather than from a search of the register for claims sharing a source.** The search is one command (`awk '/^### C-/{id=$2} /^\*\*Source:\*\*.*timing-study-2026-08-04/{print id}'`) and it returns six claims, not zero. **C-031 is the sixth**, deliberately not rebuilt, see its own entry. The rebuild also turned up a defect that is **not** contamination, a one-bucket label shift at the close, **a refutation of C-032**, and a new claim, C-085. And it established that this contamination **selectively flattens intraday structure** rather than shifting it uniformly, because an untraded contract still trades when the market is active: so any effect measured on contaminated bars is **understated**, and any null is weaker evidence than it looks. **Still un-re-measured and affected:** C-023, C-036, C-055, C-056, C-059, C-081. **C-058 is not on that list because it cannot be rescued** and should be marked permanently unanswerable rather than pending: it needed roughly 200 days, had 23, and front-month truncation shrinks it further. **C-055 and C-056 are now the priority**, because both are arithmetic on the floors this entry moved: substituting only the new floors into C-056 shifts it from ES 0.86R / GC 0.92R / NQ 0.83R to roughly 0.98 / 0.93 / 0.99, which very nearly erases the gap that claim exists to describe. **How it was caught, because the method is the transferable part:** comparing my own output against a photograph of the operator's screen taken while he was trading, not by reviewing the query, which was correct.

### C-084
**Claim:** On gold, the operator watches **single trades of 20 contracts or more**, and the ones he treats as significant are **80 to 190**.
**Kind:** practice
**Class:** OBSERVED
**Provenance:** OPERATOR, read off his own screens in the trade journal screenshots.
**Source:** sources/operator-trade-journal-extract.md; screenshots for 2026-10-01 and 2026-10-13 in the journal export.
**Testable:** YES, and it needs a different data source: this is per-trade size, which minute bars do not carry.
**Cost:** MED
**Notes:** Registered 2026-08-05 from the previously unread screenshots. **This is the quantity C-082 explicitly could not measure.** C-082 answers how much traded in five minutes; this answers whether it arrived as one order or two hundred. The threshold he watches is 20 contracts in a single print, and on the days visible the largest single trades of the session are 84 to 168 with a separate large-trade feed showing 100 to 183. **Read the class:** this records what he looks at, not that it works. Nothing has tested whether a large single trade predicts anything, and his own written note that "large long trades at extremes usually means a reversal is imminent" is a testable claim that has not been tested. Tool names in the source are ignored per the operator's standing rule; what transfers is the quantity and the threshold.

### C-085
**Claim:** Every product has a **settlement minute**, and it is that product's single largest volume minute of the day. ES and NQ settle on trades in 15:59:30 to 16:00:00 ET, gold on 13:29:30 to 13:30:00 ET. Measured against each product's own average bar: **ES 63.4× volume at 5.15× range, NQ 24.3× at 3.10×, GC 9.4× at 1.67×.**
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/settlement-and-timing-profile-2026-08-05.md §3
**Testable:** measured
**Cost:** -
**Notes:** Registered 2026-08-05. **It is a population property, not an average over a few violent days:** mean and median are within 12% on all three, and on ES the *smallest* of the 28 days still carries 37,020 contracts in that one minute. There is no day in the sample without it. **Gold's has never appeared in the manual as a measured quantity**; chapter 3.10 mentioned gold settlement qualitatively and gave no size. **The trading consequence is defensive, not directional.** The minute is enormous in size and poor in value: ES trades 63× normal volume to travel 5.15× a normal bar, about one twelfth of the movement per contract a normal bar delivers. It is a transfer window, so it is a bad minute to enter, a reasonable minute to be already flat or already positioned, and **a resting stop inside its range is far more likely to be taken out by it than the rest of the day would suggest**. Nothing here says which way price goes afterwards, and that has not been tested. **This claim is also the third independent confirmation of end-labelling**, since both settlement spikes land in the bar stamped at the settlement time, covering the minute before it. The ES/NQ figures rest on 28 days against gold's 83, because front-month history is 7.3 weeks on the index products and 18.7 on gold.

### C-086
**Claim:** From a random moment in **gold**, with target and stop both at the C-053 noise floor and a three-hour limit, the long side wins **46.9%** of resolved outcomes after the containing week's drift is removed (95% interval **44.6 to 49.2**, 17 independent weeks). At twice the floor, 45.8% (42.5 to 49.0). **ES and NQ cannot be answered**: five to seven weeks, every interval covering 50%.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** tasks/directional-content-sprint.md, results steps 1 and 2
**Carried in the manual at:** chapters/09 §9.8 (the finding in full, plus its own footer entry), chapters/00 (the opening no-edge section, which it does not cancel), chapters/07 footer (correcting the three-product version of the asymmetry), chapters/09 §9.8 item 4. **Added to the chapters 2026-08-06**; between 2026-08-05 and that date it existed only in this register, which is the reverse of this file's usual failure and worth noting as such.
**Condition:** none. **This is a baseline, not a lean.** It has no trigger.
**Voided by:** not applicable, and that is the point. Because it has no trigger it has no voiding observation, so under Axis B **it may not be traded directly.** Its only legitimate use is to move the bar a gold signal must clear.
**Testable:** measured. Re-run on a forward quarter; the intercept moving above 50 kills it.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **Method:** front-month anchors every 30 clock minutes, complete three-hour forward windows (n180 >= 170), first barrier touched wins, so long + short + tie + unresolved = 1. Two gold contracts: GCQ6, plus GCM6 built independently over a separate nine-week period as an out-of-sample replication. Drift removed by regressing each week's long rate on that week's return and reading the intercept at zero, with the exact t multiplier per cell. Resolution inside three hours is 94% at the floor and 60% at twice it, so only those two widths describe a real trade. **Three of my own controls failed before this survived, all in the same way: a control that was not controlling.** (1) A binary rose/fell drift split reported gold as drift-independent; GCM6 refused to replicate it, and the split turned out too coarse to separate a mild rise from a sharp fall. (2) A barrier scan pooled both gold contracts, and the deferred contract's contango premium tripped the up barrier on almost every anchor, returning an impossible 77.8% long. (3) A predicted crossover, where the tilt should vanish as the barrier widened, appeared to confirm cleanly and was then **refuted**: the confirmation came from conditioning on rising weeks, which biases wide up-barriers upward and biases them more the wider they get. Properly adjusted the rate is flat at 46 to 47 across every width with enough weeks. **The shape behind it, and the reason two measurements disagree.** In weeks that rose, gold's three-hour excursion is further *down* at the median (16.0 against 15.4) and further *up* at p75 and p90 (30.6 against 28.9, 50.8 against 44.6). Gold rises in fewer, larger moves and falls in more numerous, moderate ones, so mean excursion favours longs while first touch at a tight barrier favours shorts. Both are true and they are not in conflict. **Speed is not the mechanism:** among anchors touching both barriers, median time to the up barrier is 48.0 minutes against 49.0 down, and down arrives first 49.8% of the time. **What this does to C-055.** C-055 says what happens after a random entry; this says that random entry is not symmetric in gold. Any gold long setup must beat 46.9%, not 50%, and any gold short setup must beat 53.1%. Several existing directional results were scored against 50% and are correspondingly mis-scored on gold.

### C-087
**Claim:** Fading a departure from the prior day's value area **does not beat a coin-flip entry taken on the same day**. Excess over the same product-day's own random rate, matched on side, is **+5.4 points (95% interval −3.8 to +14.5)** across 62 product-days and 355 trades. Every per-product and per-side cell covers zero, and so does the balance proxy: sessions opening **inside** prior value give +3.1 (−9.1 to +15.4), the weakest of the three opening states.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/value-area-fade-2026-08-05.md
**Carried in the manual at:** chapters/09 §9.8 and chapters/07 footer. **The four-horizon breakdown and the non-excluded fade-LONG cell reached the chapters 2026-08-06**, having been in this entry since 2026-08-05. Both chapters state the cell as owing a pre-registration rather than as a finding, and neither prints it as a number a reader could act on.
**Condition:** none. **This is a null, not a lean.**
**Voided by:** not applicable. A null authorises no trade in either direction; it removes one, and specifically it does **not** license the breakout side, which is its arithmetic mirror and equally unmeasured here.
**Testable:** measured. **The contiguous follow-up ran on 2026-08-08 and is closed. C-110 carries it.** The forward quarter is still owed, and `findings/prereg-fade-long-2h.md` specifies it.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **The structural fact is the reason this entry exists**, more than the null itself. The fade's win rate tracks the day's own random rate almost exactly: on days that favoured the side it won 67.0% against a dart's 69.8%, on neutral days 53.8% against 49.5%, on days that fought the side 29.4% against 25.5%. **The fade reproduces the direction of the day rather than adding to it.** The visual pattern is identical across all three rows, so the pattern cannot tell you which row you are in. That is the operator's balance-versus-trend concern expressed as a measurement. **Approximation, stated:** value areas are the 15th-to-85th-percentile volume band walking price upward, not the classic contiguous band grown from the point of control, because `volume_profile_snapshots` holds 11 to 26 days and cannot carry the study. For a single-peaked session the two agree closely. The point-of-control column was computed and abandoned unused: it fell outside its own value area on 19% of gold days and 36% of NQ days, which is tick-granularity bucketing noise, not a market property. **Anchors are crossings, not bars spent outside**, so a trend day that leaves once contributes one anchor and a rotational day that probes six times contributes six. Crossings run about six per session (ES 6.6, GC 5.8, NQ 6.5, max 19), so "price left value" is not an event. Barriers are the C-053 regular-hours floors, three-hour limit, first touch resolves. Bands cluster by product-day throughout, which matters: gold's fade short is 39.0 trade-weighted against 46.5 day-weighted. The matched baseline pools to ES 44.0, GC 45.5, NQ 44.0 against the independently built ladder's 44.5, 45.7, 43.9. **All four horizons now run**, and the answer does not change: excess +0.6 at 30 minutes, +4.5 at one hour, +5.6 at two, +5.4 at three, every interval covering zero. Resolution runs 57.4 / 72.1 / 84.0 / 91.7 percent, and the four are not the same sample because a shorter limit resolves fewer trades, so day counts run 35 / 54 / 61 / 62. **One thing is not excluded and is recorded once rather than repeated as a finding:** the fade-LONG side, buying below prior value, holds at about +11 points against the day at two and three hours (+11.6, lower bound -0.5; +11.4, lower bound -0.4), which is the most persistent non-zero cell in the sprint. It still covers zero, it is the same cell already reported per product at GC +10.6 / ES +9.1 / NQ +15.2, and it sits on the side that a market falling 22.6 percent over the sample would flatter. It owes a pre-registration, not a write-up. **Update 2026-08-08: the drawing of the value area was tested and that cell changed sign.** Four constructions on the same sessions give a two-hour fade-LONG excess of +11.6, +9.2, +8.0 and minus 6.7 points. The approximation stated above is the first of the four. The most defensible of the four is the last. **The cell therefore follows the construction of the level rather than the market**, which is worse for the hypothesis than a plain null. C-110 carries the measurement, and the pre-registration adopts the construction that reads minus 6.7 rather than the one that produced the hypothesis.

### C-088
**Claim:** Fade a departure from value **in balance**; in trend the same departure is the market repricing rather than overreaching, and fading it is one of the more reliable ways to lose money. **No percentage attaches to this claim.**
**Kind:** claim
**Class:** REASONED
**Provenance:** THIRD-PARTY
**Source:** practitioner literature on volume-profile trading; the operator's ruling of 2026-08-05 recorded in tasks/directional-content-sprint.md
**Condition:** the session is rotating rather than directional, and the departure is a probe that is being rejected rather than a move that is being accepted.
**Voided by:** the day's own behaviour against the side you want, observed as it accumulates. Concretely: price has already left value repeatedly in the same direction and each return has been shallower; or the departure holds beyond the noise floor without a return to the edge; or the side you are fading has been winning all session. **On days running against the fade it wins under a third of the time (C-087), and the value-area edge itself gives no warning of that**, so the voider has to come from the day, not from the level.
**Testable:** YES, and it was tried. C-087 is the attempt. It failed to isolate the condition, so this claim stands on reasoning alone and must not borrow C-087's numbers.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **This is the worked example of the Axis B rule**, so it is written out. The belief is very likely true; the danger was never that it is false. The danger is the stripped version, "fade value-area edges", which fires most often exactly when it is wrong, because trend days generate more departures than balance days do. **What was measured and what was not.** C-087 measured that the fade does not beat the day, which is consistent with this claim and does not establish it: a mixture of a winning balance case and a losing trend case averages to nothing. **The crossing-count proxy is offered and explicitly not measured.** Raw, fade win rate by which crossing of the day it was ran 63.9 / 56.9 / 47.1 / 39.8 / 24.4, monotone across five bins and surviving a time-of-day control. Against each day's own rate it collapses to +16.2 / +5.0 / +0.8 / +0.3, gone by the second bin, and what remains sits in ES and NQ cells of seven and eight days while **gold, with fifteen days on the same cell, gives +19.9 ± 15.0.** Across roughly thirty cells inspected, at ten to fifteen points of standard error each, two large cells is the expected yield of noise. **The chance-survivor expectation should have been computed before the output was read and was not**, which is recorded because the order of operations is the error rather than the conclusion. So: count the crossings, treat a rising count as a reason to stop fading, and do not believe a number about it.

### C-089
**Claim:** Entering **with** a 10-minute delta thrust, target and stop both at the C-053 regular-hours floor and a three-hour limit, does not beat a random entry on the same product on the same day. Excess **−0.9 points (−5.7 to +3.9)** at the p75 firing threshold over 124 product-days and 554 trades; +2.5 (−5.3 to +10.2) at p90; +6.5 (−3.8 to +16.8) at p95. Every per-product cell covers zero. Fading the thrust is the exact mirror at −2.5 (−10.2 to +5.3).
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/directional-results-symmetric-2026-08-05.md part 1; harness/delta_thrust.sql
**Carried in the manual at:** chapters/06 §6.5 and the chapter 6 footer, chapters/07 §7.6 and its footer, chapters/05 §5.4 footer, chapters/09 §9.8, chapters/07 footer.
**Reached the marker's own chapter 2026-08-06, and the reason it took a day is worth recording.** Between 2026-08-05 and that date this null lived only in chapter 8's and chapter 9.4's footers, where it appears as a failed *setup*. **The marker it is about is taught in chapter 6.6, which never mentioned it.** The cause was a search for the word "delta", which this manual deliberately never uses: the marker is taught as **Aggression**, in plain language, under the rule that nothing may be named in a way findable only in the code. A case-sensitive search for a deliberately-absent word returned nothing and the empty result was read as evidence of absence. **That is the register's own recurring failure in a new dress** and it belongs with C-076, C-090 and C-105: a result was recorded correctly and did not reach the place that would have to change because of it.
**Condition:** none. **This is a null, not a lean.**
**Voided by:** not applicable, and note that a null on the thrust does **not** license the fade, which is its arithmetic mirror and equally flat.
**Testable:** measured. **The trailing-window follow-up ran on 2026-08-08 and is closed. C-111 carries it.** The gold-only test is now specified in `findings/prereg-gold-thrust-p95.md`. That document recommends against running it, because its own power table puts an honest run in 2028 or later.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **This replaces the question C-022 asked rather than refuting its answer**, and C-022 stands as the record of the older measurement. Delta is `ask_volume - bid_volume` per minute bar, present on 279,607 of 292,682 history bars; the thrust is that summed over the trailing ten minutes including the anchor; direction is its sign. Anchors on a fifteen-minute grid matching `research.day_base` exactly, front-month only, full ten-minute lookback required. Measured thresholds, in contracts of net delta over ten minutes: **ES p75 978 / p90 1629 / p95 1910; GC 122 / 217 / 297; NQ 438 / 718 / 948.** **Approximation, stated:** the firing threshold is each product's own in-sample quantile, which is in-sample selection. **One pre-registered criterion was met and the criterion was badly written.** A monotone rise from p75 to p95 was registered in advance as counting, and it is there (−0.9, +2.5, +6.5), so it is recorded. But the three quantiles are nested subsets of one another, so monotonicity across them is far weaker evidence than across independent bins, and it is one product: gold runs −1.4 / +6.3 / +8.8 while ES runs −4.8 / −8.1 / +0.3 and NQ runs +4.2 / −0.5 / +4.7, and gold's p95 cell of +8.8 ± 6.9 on 40 days covers zero. **What is not excluded** is that very large delta thrusts on gold specifically carry something; that is a hypothesis owing a pre-registration, not a finding. Recorded rather than dropped, because dropping a criterion once the data meets it is the same error as inventing one after it misses. **The direction split repeats C-087's structural lesson on a different marker:** raw win rates are 42.5% for a buy thrust against 53.0% for a sell thrust, which reads as "delta works better short" and is entirely the products' baseline asymmetry, since the excesses are −1.2 and −1.7. **Update 2026-08-08: the honest threshold halves the gold cell and removes the one criterion this entry recorded.** Gold p95 reads +8.8 as published, +6.7 on the control session set, and +3.6 with a trailing threshold. Gold also stops rising with the threshold, at minus 1.6, +4.7 and +3.6, so the monotone criterion recorded above no longer holds on the product that carried it. C-111 carries the measurement and separates the two causes.

### C-090
**Claim:** chapter 8's evidence footer states the bar every scenario must clear as a random entry winning "about **42%** of the time". **That is the long side only.** The short side of the same race wins 55 to 58%. chapter 8 contains short scenarios, so the footer understates their bar by roughly fifteen points.
**Kind:** claim
**Class:** WRONG
**Provenance:** MEASUREMENT
**Source:** chapters/08-worked-scenarios.md:264–267, against findings/forward-paths-baseline-2026-08-04.md:86
**Condition:** not applicable, this records a defect.
**Voided by:** not applicable.
**Testable:** measured; the source line reads "**Long side**, regular hours, three-hour limit".
**Cost:** LOW
**Notes:** Registered 2026-08-05, **fixed in the chapter 8 rework of the same day.** This is the largest single mis-statement of evidence that was left in the manual: it would let a short setup winning 50% read as an eight-point edge when it is a five-point deficit, and it sat in the paragraph whose entire job is to stop exactly that. The figure was also stale, taken from the 30-minute floors (ES 17.75, GC 11.80, NQ 119.50) before C-053 was rebuilt on front-month data; on the current floors the regular-hours long rate is ES 44.0, GC 45.5, NQ 44.0, cross-checked against an independently built ladder at 44.5, 45.7, 43.9. **The replacement is not a better number but a different comparator**, because a single global figure cannot be right for both sides at once and is wrong again on any day with a direction: see C-087 and C-089, where double-digit raw effects vanished once scored against the day they were taken.

### C-091
**Claim:** Three trend-continuation scenarios added to chapter 8 on 2026-08-05: **9, the open drive** (side set by whether price trades back through the opening price); **10, the failed fade** (long when an attempt to sell an uptrend fails, and its confirmation is the trend taking back the whole counter-move); **11, value moving from one day to the next** (long when today's area of business establishes above yesterday's). **None carries a number.**
**Kind:** claim
**Class:** REASONED
**Provenance:** THIRD-PARTY
**Source:** chapters/08-worked-scenarios.md scenarios 9, 10, 11; practitioner convention on auction and profile trading
**Condition:** trending, per the Section B state test that governs all five trend cards: progress in one direction, each push beyond the last, each pullback stopping short of undoing the previous push, and fade attempts having failed more than once. Scenario 11 additionally requires the middle of the session or later.
**Voided by:** for the section, a pullback going beyond the start of the previous push. For 9, price trading back through the opening price. For 10, the counter-move holding what it took, which converts it into scenario 6 against you. For 11, today's area collapsing back into yesterday's. **Scenario 11's voider is the weak one and is labelled as such in the chapter:** it is slow, and you may be an hour into being wrong before it resolves.
**Testable:** YES, and none has been tested. Each needs its forward outcome scored against a random entry on the same product on the same day, split by the state it requires.
**Cost:** MED
**Notes:** Registered 2026-08-05. **Why they were added.** chapter 8 had eight scenarios, four about levels and one about a trend continuing, and the chapter flagged that lopsidedness against itself as a gap in the writing rather than in the material. These fill it. **Filling a gap creates no evidence**, and the chapter says so in those words. **A register gap is recorded here rather than quietly matched:** scenarios 1 to 8 are not individually registered either, and never were. They are covered only by the chapter's own footer declaring the whole set convention. That is weaker than this register's stated rule requires, and it predates this entry. **Scenario 10 is deliberately paired with scenario 6 in the text** because they are one event with the outcomes swapped, cannot be told apart while happening, and the honest handling is to wait for the resolution rather than pick a side. **Scenario 11 carries an explicit caution pointing at C-087**, because it is built on the previous day's area of business and C-087 measured that surface to be weaker than it appears.

### C-092
**Claim:** **The state of the market decides whether a pattern helps you or hurts you, and the same picture means opposite things in different states.** Price leaving its recent area is usually an overreach in balance and usually a repricing in trend, and it cannot be told apart from the picture. chapter 8 is therefore organised by state, and each of its balance and trend sections opens with a state test that voids every card underneath it.
**Kind:** claim
**Class:** REASONED
**Provenance:** OPERATOR
**Source:** the operator's ruling of 2026-08-05, recorded in tasks/directional-content-sprint.md; implemented in chapters/08-worked-scenarios.md
**Condition:** none. This is a structural rule about how the manual states conditions, not a trade.
**Voided by:** not applicable as a trade. As doctrine it would be voided by a measurement showing a pattern performing the same in balance and in trend, which has not been run.
**Testable:** YES. Score any chapter 8 marker separately by state against the same-day comparator. Not run: the state split is precisely what the existing marker tests could not afford. **Costed on 2026-08-08. C-112 carries the number.**
**Cost:** HIGH, and C-112 prices it: 52 usable gold marker-days for a 20-point separation, against 15 to 23 held. **The binding constraint is the absent pre-entry state classifier, not the calendar.**
**Notes:** Registered 2026-08-05. **This is the sprint's governing idea and it came from the operator, not from a measurement.** Its origin is worth quoting because the register exists to preserve exactly this kind of reasoning: the risk was never importing a false belief, it was that "a true belief gets written down with its condition stripped off, and the stripped version is more dangerous than no guidance, because it fires most often exactly when it is wrong." **The supporting evidence is indirect but real.** C-087 and C-089 both found a pattern whose apparent effect was the day's own direction, which is the same failure at the level of a single day rather than a regime. Neither establishes this claim; both are consistent with it. **The practical consequence in the chapter** is that the section-level state test does more work than any individual card's invalidation, because getting the state wrong means the pattern is real and is telling you the opposite of what you think.

### C-093
**Claim:** **The bar a setup must clear is what a coin flip would have achieved on the same product, on the same day, taking the same side**, not a single global figure. Measured spread of that bar for a random long: gold ran from **17% on its worst tenth of days to 79% on its best**, ES 9 to 82, NQ 13 to 75. Current pooled long win rates among resolved outcomes on the corrected floors: **ES 43.7, GC 45.5, NQ 43.8**, with the short side 56.3, 54.5, 56.2.
**Kind:** definition
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/directional-results-symmetric-2026-08-05.md; harness/day_base.sql; used in chapters/09-getting-in-managing-getting-out.md §9.4
**Condition:** applies to any setup being evaluated for an edge.
**Voided by:** not applicable, this is an evidence standard rather than a lean.
**Testable:** measured. The construction is checkable: the matched baseline pools to ES 44.0, GC 45.5, NQ 44.0 against an independently built ladder's 44.5, 45.7, 43.9.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **This replaces the single-number bar that produced C-090.** Two separate reasons a global figure fails. It differs by side, which is what C-090 records. And the outcome differs enormously from one day to the next: on gold's better days a coin flip won a long about four times in five, on its worse days about one in six. **A setup that wins 60% has proved nothing if it only fires on the kind of session that was going that way anyway**, and most setups do, because the conditions that trigger them are produced by the direction the session took. **Corrected 2026-08-05: that spread is NOT evidence that days differ from one another, see C-106.** The comparator itself is unaffected, because matching on the day removes the shared component whether it is a day effect or luck, and because C-087 and C-089 failed by direct comparison rather than by this argument. Both results scored this way so far have failed: C-087 and C-089. **Method:** anchors on a fifteen-minute grid in regular hours, front month, target and stop both at the C-053 regular-hours floor, three-hour limit, first touch, completeness gate `n180 >= 170`, unresolved excluded from the win rate and reported separately at ES 14.0%, GC 8.7%, NQ 17.3%. Day-level percentiles use days carrying at least eight resolved anchors. **The day counts are the limit here**, 30 for ES and NQ against 85 for gold, so the ES and NQ percentile spreads are indicative rather than settled.

---

### C-094
**Claim:** At a 50% win rate with target and stop equidistant, over 100 trades the chance of seeing at least one run of **4 losses is 97%, 5 losses 81%, 6 losses 55%**, and the same for wins. At gold's measured long base rate of 45.5%, five losses in a row becomes 91% and six becomes 71%. Over 20 trades at 50%, a run of four losses turns up about half the time.
**Kind:** fact
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** chapters/12-trading-psychology.md §12.2; input rates from C-093
**Condition:** not applicable, this is arithmetic over a stated base rate.
**Voided by:** not applicable.
**Testable:** exact. Standard run-length recursion over Bernoulli trials; recomputable from C-093's rates in a few lines.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **The class refers to the input rate, which is measured (C-093). The run probabilities themselves are deterministic arithmetic, not an observation of real sequences.** One simplification is stated in the chapter: trades are treated as independent, and real trades taken on the same day are not, because they share the day's direction (C-087, C-093). That dependence makes real runs **longer** rather than shorter, so the table understates the problem it is used to describe. This claim exists to convert "do not overreact to a losing streak" from advice into a number, which is the one place in this chapter where a number is legitimate.

### C-095
**Claim:** People prefer a certain gain over a risky one of the same expected value, and prefer a risky loss over a certain one. Applied to an open position this produces closing winners early and holding losers past the stop **as a single mechanism rather than as two separate faults**.
**Kind:** claim
**Class:** TESTED ELSEWHERE
**Provenance:** THIRD-PARTY
**Source:** chapters/12-trading-psychology.md §12.1; experimental decision research from the late 1970s, repeated widely since
**Condition:** holds whenever a position is open and the trader is either ahead or behind on it.
**Voided by:** both exits fixed before entry. Not an observation that voids the tendency, an arrangement that removes its opportunity to act.
**Testable:** YES, on the operator's own fills: compare holding time of winners against losers. Not yet done here.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **Measured, but in experiments on general populations, not on futures traders and not on these products.** The chapter states no number for it, deliberately. Its value is organisational: it explains the two most common trade-management errors with one cause, which tells you the cure is procedural (decide while flat) rather than emotional. This is the mechanism C-098's revenge-trading item also rests on.

### C-096
**Claim:** Investors sell winning positions at a higher rate than losing ones. Among professional futures traders on the exchange floor, the pattern was present in all of them, and those who held losers longest earned the least.
**Kind:** claim
**Class:** TESTED ELSEWHERE
**Provenance:** THIRD-PARTY
**Source:** chapters/12-trading-psychology.md §12.1; brokerage-account studies from the mid 1980s and late 1990s, and a 2005 study of CME floor traders
**Condition:** observed across both retail accounts and floor professionals.
**Voided by:** not applicable, this is evidence for C-095 rather than a lean.
**Testable:** YES, same test as C-095.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **The floor-trader result is the closest thing in the published literature to the operator's situation** and it is the reason this group is cited at all: it says the tendency is not a beginner's problem and that its cost is measurable in professional P&L. Cited from the literature and **not re-checked against the sources for this manual**, which is why the chapter states it qualitatively and attaches no figures.

### C-097
**Claim:** Among US retail stock accounts studied over the 1990s, the most active fifth substantially underperformed both the market and the less active majority.
**Kind:** claim
**Class:** TESTED ELSEWHERE
**Provenance:** THIRD-PARTY
**Source:** chapters/12-trading-psychology.md §12.8; a study of tens of thousands of US households, 1991 to 1996
**Condition:** retail stock accounts in that period.
**Voided by:** not applicable as used. It supports a caution about shortening the interval between trades, not a rule.
**Testable:** NO, not on our data. There is no trade-frequency record to test it against here.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **Different market, different instrument, different decade, and buy-and-hold investors rather than day traders.** The chapter says so explicitly and gives it as a direction rather than a number, because the transfer to intraday futures is genuinely unknown. Retained because the alternative was to leave the most common consequence of a winning run unremarked. **An earlier version of this note justified it on the grounds that the direction 'has not been found to reverse anywhere', which is a claim about the whole literature that nobody here has surveyed.** Withdrawn 2026-08-05; the chapter wording was corrected at the same time.

### C-098
**Claim:** Fear and greed each present in four recognisable forms with specific tells (fear: skipping a planned setup, closing winners early, holding past the stop, standing down unplanned; greed: size above plan, moving or removing the stop, chasing after the move, adding beyond plan). The five further traps are overconfidence, fear of missing out, hope, revenge trading and confirmation bias. **The common real-time test across the fear group is: the market did not change and you did.**
**Kind:** practice
**Class:** REASONED
**Provenance:** THIRD-PARTY
**Source:** chapters/12-trading-psychology.md §§12.4, 12.5, 12.6; operator-supplied practitioner text 2026-08-05, plus long-standing trading-coach practice
**Condition:** applies while a position is open or a setup is live.
**Voided by:** each item carries its own counter in the chapter, and every counter is a rule fixed before entry rather than a state of mind to achieve.
**Testable:** YES in principle, against a process record (C-102). Nobody has done it.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **The operator supplied the list and it is treated as direction, not instruction**, per the standing rule for his sources. What the chapter adds to it is the mechanism behind each item and a counter that is an action, plus the reframing of hope as a missing invalidation rather than an emotion, and of revenge trading as C-095 operating in the loss domain rather than as a loss of control. **The confirmation-bias item is localised to this manual**: chapter 6's markers are all conditional, and the conditions are precisely what a position-holder stops checking. Carries no numbers, per the `REASONED` rule.

### C-099
**Claim:** Decision quality and outcome are independent, giving four combinations. **The dangerous one is a bad decision that made money**, because the wrong lesson is absorbed while the trader is pleased and is therefore not looking for a fault.
**Kind:** practice
**Class:** REASONED
**Provenance:** THIRD-PARTY
**Source:** chapters/12-trading-psychology.md §§12.7, 12.8; decision-science and professional-gambling practice
**Condition:** applies after every trade.
**Voided by:** not applicable, this is a grading procedure.
**Testable:** NO as stated. Whether grading decisions separately changes behaviour has not been tested here or, as far as is known, anywhere on traders.
**Cost:** LOW
**Notes:** Registered 2026-08-05. This is the load-bearing device in "what to do after a win", which most writing on the subject leaves empty. It also carries the chapter's central practical claim, in §12.7: **a loss taken inside the plan requires no response at all.** That follows from C-094 rather than from tradition, and it is the instruction traders find hardest to follow because doing nothing feels like ignoring information.

### C-100
**Claim:** Under pressure a trader's decision timeframe shortens, never lengthens. On this manual specifically that collides with the governing rule in chapter 0, which is to decide at the timeframe where the trade lives, thirty minutes to a few hours. The tell is checkable: which chart you are looking at, compared with the one you entered on.
**Kind:** claim
**Class:** REASONED
**Provenance:** MODEL
**Source:** chapters/12-trading-psychology.md §12.9
**Condition:** a position is open and moving against the trader, or the trader is in drawdown.
**Voided by:** the chart you are watching is the one you entered on. That is observable at the time of the trade, which is the requirement.
**Testable:** NO as currently arranged. It would need a record of which timeframe was being watched, which nothing captures.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **The general tendency is practitioner knowledge; the collision with this manual's timeframe rule is an argument written for this chapter and nobody has measured how often it happens here.** Provenance is `MODEL` for that reason and the chapter's footer says so. The consequence is measured, though, and it belongs to another claim: stops placed inside normal movement are hit within minutes (chapter 10.2, the thirteen minute median on gold signals).

### C-101
**Claim:** Boredom opens positions, and it is most expensive in the quiet hours, where chapter 3 shows real activity and chapter 10.6 records that the cost of worse fills has never been measured. Separately, **being flat feels like losing while the market moves, and that discomfort is the same certainty-seeking mechanism as C-095 pointed at the sidelines.**
**Kind:** claim
**Class:** REASONED
**Provenance:** THIRD-PARTY
**Source:** chapters/12-trading-psychology.md §12.9
**Condition:** low-activity periods, and any period in which no planned setup is present.
**Voided by:** a setup that was on your written list before the session. Anything else opened in a quiet period is this.
**Testable:** YES in principle against a process record. Not done.
**Cost:** LOW
**Notes:** Registered 2026-08-05. Kept short deliberately. The reason it earns a place is the specific intersection with two things already in the manual: the quiet hours are where chapter 3 says opportunity exists and where chapter 10.6 says the cost is unmeasured, so a trade taken there out of boredom sits exactly on the manual's largest unmeasured risk.

### C-102
**Claim:** A trade record should capture process, not results: the context written before looking at signals, the invalidation written before entry, which decision box the trade landed in, and anything done outside the plan including the ones that worked. Plus one line per session on what was felt and what was done about it. **Reviewed weekly rather than daily.**
**Kind:** practice
**Class:** REASONED
**Provenance:** THIRD-PARTY
**Source:** chapters/12-trading-psychology.md §12.10
**Condition:** applies to every session.
**Voided by:** not applicable, this is a procedure.
**Testable:** NO directly. The claim underneath it is testable and is C-094: results need dozens of trades to mean anything, process failures show on the first occurrence.
**Cost:** MED, it is a daily habit.
**Notes:** Registered 2026-08-05. The weekly-not-daily instruction is the part that follows from measurement rather than from tradition: **a day's results are the day** (C-093, C-087), so daily results review is reviewing the weather. The emotional line is standard trading-coach practice and is included because patterns invisible day to day are obvious across a month.

### C-103
**Claim:** Three situations in which working on mindset is the wrong response: the position is too large, the method does not suit the person, or the problem originates outside trading. **A rule you can follow at one contract and cannot follow at four is a sizing problem, not a discipline problem.**
**Kind:** practice
**Class:** REASONED
**Provenance:** THIRD-PARTY
**Source:** chapters/12-trading-psychology.md §12.11
**Condition:** applies when the trader is repeatedly failing to follow their own written rules.
**Voided by:** the rules are being followed at the current size. Then the problem is elsewhere.
**Testable:** YES for the size case, by halving and observing. That is a real experiment a trader can run on themselves and it is the only one in this chapter.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **Placed deliberately near the end so it can override the rest of the chapter**, because a great deal of effort gets spent on discipline when the actual fault is size, and chapter 10.1 already establishes that size is the decision that determines survival. The second item is standard trading-coach practice and cuts against the manual's own interest: it says the horizon this manual is written for may not be the right one for a given reader.

### C-104
**Claim:** The operator-supplied source states that these psychological traps "drive ~90% of poor trading decisions". **This figure is not carried into the manual.**
**Kind:** claim
**Class:** ASSERTED
**Provenance:** THIRD-PARTY
**Source:** operator message 2026-08-05; declined in chapters/12-trading-psychology.md §12.6
**Condition:** not applicable.
**Voided by:** not applicable.
**Testable:** NO. There is no measurement design that would produce this number, which is part of why it is rejected.
**Cost:** LOW
**Notes:** Registered 2026-08-05 **as a rejection, so the decision is auditable rather than silent.** The list the figure is attached to is good and is registered as C-098. The figure has no stated basis and the register's rule is that a claim carrying a number must be measured. Recorded here because the operator supplied the source and is entitled to see which parts of it were used and which were not, and because the same standard was applied to his source as to the manual's own material.

### C-105
**Claim:** chapter 10.4 states that the state a trader is in after several losses is "measurably worse" at the judgement the manual requires. **No such measurement exists**, and chapter 10's own closing section correctly files the same point under "convention, not measured here".
**Kind:** claim
**Class:** WRONG
**Provenance:** MODEL
**Source:** chapters/10-risk-and-survival.md §10.4 and chapters/09-getting-in-managing-getting-out.md §9.7, both corrected 2026-08-05; the contradiction is with chapter 10's own closing section
**Condition:** not applicable.
**Voided by:** not applicable.
**Testable:** the underlying claim is testable in principle and has not been tested.
**Cost:** LOW
**Notes:** Registered 2026-08-05, found while writing chapter 12, which leans on the same point and had to state its class. **A chapter contradicting its own evidence footer is the exact failure this register exists to catch, and it survived a full doctrine review.** The word "measurably" has been removed and the basis named. The point itself stands as convention and is repeated in chapter 12 with the correct class. This is the third instance of the same pattern after C-076 and C-090: a true-enough sentence acquiring more authority in the body text than its own footer grants it. **Extended 2026-08-05 after the chapter 12 review found a second instance of the same sentence**, at chapter 9.7, where the psychological case for scaling out rested on "chapter 10.4 is right that judgement degrades after a run of losses". Both are now stated as convention. **Finding one instance of this pattern and not grepping for the others is itself the recurring failure**, and it is why the fix here was a search rather than an edit.

### C-106
**Claim:** The day-to-day spread in the matched baseline (gold long, p10 17% / p50 42% / p90 79%) **is not evidence that days differ from one another.** A driftless random walk carrying no day-to-day structure of any kind, run through the identical geometry, produces a spread of the same width or wider: p10 13% / p50 50% / p90 87%, standard deviation across days 27.2 against the observed figure near 24.
**Kind:** fact
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** control simulation 2026-08-05 against harness/day_base.sql geometry; corrects the reading of C-093 used in chapters/12-trading-psychology.md 11.3 and chapters/09-getting-in-managing-getting-out.md 8.4
**Condition:** not applicable, this is a null result about an inference.
**Voided by:** a day-level test that survives its own control. Splitting days by something observable **before** the session's direction is known, rather than by the outcome, would be the way to look for a real day effect. Nobody has run it.
**Testable:** exact and cheap to reproduce. 19 anchors per day at 15-minute spacing, 180-minute forward window, first touch of a symmetric barrier, day retained at 8 or more resolved anchors, barrier calibrated so the unresolved rate matches gold's measured 8.7%, 85 days by 300 repetitions.
**Cost:** MEDIUM
**Notes:** Registered 2026-08-05, found by the chapter 12 doctrine review and confirmed by running the control rather than by accepting the review. **The mechanism is the overlap.** 19 anchors spaced 15 minutes apart, each followed for 180 minutes, span 450 minutes, which is 2.5 non-overlapping three-hour windows. A day's win rate is therefore roughly two and a half coin flips, not nineteen, and two and a half coin flips scatter from 0% to 100% on their own. **The observed spread is if anything slightly NARROWER than the no-effect control**, so there is not even a weak signal here pointing the other way. Three things survive untouched: the day-matched comparator itself (C-093), because matching removes the shared component regardless of its source; the two failed results scored against it (C-087, C-089), because those were direct comparisons; and the practical lesson in 12.3, which is stronger stated as chance than as a day effect. **What does not survive is the attribution**, and it was load-bearing in the psychology chapter, which is C-107. General lesson for this register: a spread is a measurement, "X causes the spread" is an inference, and this file had been recording the second as though it were the first.

### C-107
**Claim:** chapter 12.3 stated that a trader's short-run results are "mostly the day you traded", and derived its overconfidence antidote from that attribution.
**Kind:** claim
**Class:** WRONG
**Provenance:** MODEL
**Source:** chapters/12-trading-psychology.md 11.3, written and corrected 2026-08-05; refuted by C-106
**Condition:** not applicable, this records a defect.
**Voided by:** not applicable.
**Testable:** the replacement claim, that short-run results are mostly chance, is what C-106 supports.
**Cost:** LOW
**Notes:** Registered 2026-08-05. **The section's practical advice was right and its stated reason was wrong**, which is the more dangerous of the two failures, because the advice survives review on the strength of a reason that has not been checked. The correction is a single word in the argument and a section title: chance rather than the day. It costs the chapter nothing and it removes an unearned claim about market structure from a chapter that has no business making one. **A second defect was fixed in the same section**: the value-area fade table splits rows by how the coin flip itself did, so reading down a column is circular by construction. Only the within-row comparison carries information, and the chapter now says so in bold. That table had been in the manual, read across three reviews, before anyone noticed the rows were defined by the comparator.

### C-108
**Claim:** Aggression disagreeing with price is **absorption, and tradable, only where there is a price beneath it at which business was done and price is failing to progress**. With no level underneath, the same disagreement is a risk flag and never an entry. The level is what converts the observation into a trade, because it supplies the place, the reason for a reaction and somewhere the idea fails.
**Kind:** claim (resolving)
**Class:** REASONED
**Provenance:** OPERATOR (ruling of 2026-08-06)
**Source:** chapters/06-markers-and-what-they-mean-when.md §6.6; resolves C-007 against C-026
**Condition:** a price where a meaningful amount of business was previously done, price failing to make progress there, and the urgent flow running against the direction price has been going. All three, not two.
**Voided by:** price making progress in the direction of the urgent flow, which means the disagreement has ended; or the level failing to produce a reaction within the time a reaction should take, which converts it into the open-air case; or the discovery that little business was actually done at the price you called a level, which means there was never a level and the read was the prohibited one from the start. **The third voider is the one to check before entry rather than after**, because it is the only one that was already true when you acted.
**Testable:** YES, and it is now a better-specified study than C-026 owed on its own: forward outcomes conditioned on divergence, **split by whether a level with real prior volume sits underneath it**. That split is the claim. Neither arm has been run.
**Cost:** MED
**Notes:** Registered 2026-08-06. **This exists because the manual was printing both C-007 and C-026 and they give opposite instructions at the moment of action.** The operator ruled the order of correctness as the note on C-026 first, then C-007, then C-026, which is a ruling that the note's own guess (absorption at a level versus divergence in open air) was right and that both claims are true inside it. **The substantive casualty is C-026's word "never"**, which is what turned two compatible statements into a contradiction. **No number attaches to this and none may**, per the standing rule for `REASONED` claims: it is a condition placed on an existing read, not a measured effect, and C-089 measured only the crude use of this marker and found nothing. **What this does not do is make the read safer than it was.** It removes an ambiguity in the manual; it supplies no evidence that divergence at a level works. The honest summary is that the manual now gives one instruction instead of two, and the one it gives is still convention.

### C-109
**Claim:** BookSmart's data, analytics and algorithms surface information that most traders do not have, and that information is what makes a trade worth taking. **The operator states it from screen time and states, in the same breath, that it is not measurable out of history.**
**Kind:** claim
**Class:** ASSERTED
**Provenance:** OPERATOR
**Source:** operator message 2026-08-07, carried in README.md's opening block and referenced from the risk manual's chapter 00
**Condition:** not applicable. No condition is stated and the operator does not offer one.
**Voided by:** not applicable, because nothing here can void an unmeasured assertion. What would **settle** it is under Testable.
**Testable:** YES in principle and NO with what exists. A forward record of the trades actually taken, scored against the day-matched comparator in C-093, would test it. Nothing in this repository is that record. Every historical test run so far measures a marker in isolation, and C-087 and C-089 are two of them that found nothing. **The operator's own position is that the historical route cannot answer this**, which is a claim about method rather than a claim about the result.
**Cost:** HIGH. It needs a live record over enough trades, and C-106 is the reason the number of trades has to be counted as independent episodes rather than as rows.
**Notes:** Registered 2026-08-07 at the operator's request, and registered rather than simply printed because **the register's rule is that a claim carrying a number must be measured**. This claim therefore carries no number and none may be attached to it, in this manual, in the risk manual, or in any surface either of them feeds. The specific phrasing declined is a high probability of being profitable. A reader three losing days into a bad week would read a number there as permission to size up, and the run lengths in C-094 say that week is ordinary rather than diagnostic. **What the assertion is allowed to do is set the purpose of both manuals**, which is to keep the account alive long enough for an unmeasured advantage to become a measured one. That framing costs nothing and gives up nothing. **`OPERATOR` + `ASSERTED` is the correct pair here** and the register's own definition says what it means: compressed screen time awaiting measurement, which is a different thing from a model sentence with nobody behind it. This replaces the previous front-page framing, which stated the same evidential position and drew a defeatist conclusion from it that the evidence does not support. **The 42% baseline and the 50% breakeven stay exactly as they were.** Nothing here softens them, and C-055 is untouched.

### C-110
**Claim:** The one cell C-087 leaves not excluded **tracks the drawing of the value area, not the market.** Four constructions on the same 127 product-sessions give a two-hour fade-LONG excess of **+11.6, +9.2, +8.0 and minus 6.7 points**. Every interval covers zero. The median band edges of the four differ by less than half a C-053 noise floor, so a change too small to see moves the cell by 18 points.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/value-area-construction-2026-08-08.md. Harness: harness/va_contiguous.py, harness/va_hist_dump.sql, harness/va_contiguous_fade.sql
**Carried in the manual at:** chapters/09 §9.8, updated 2026-08-08. The chapter states the sign change and states that it is worse news than a null.
**Condition:** none. This is a stability result about C-087, not a trade.
**Voided by:** not applicable. It authorises no trade in either direction, and it does not license the short side of the same cell.
**Testable:** measured. `findings/prereg-fade-long-2h.md` fixes one construction for the forward test and reports the other three.
**Cost:** LOW
**Notes:** Registered 2026-08-08. **The four constructions are two choices crossed.** The band is either the 15th-to-85th-percentile walk that C-087 used, or the classic contiguous 70 percent band grown outward from the point of control. The histogram is either one typical price per bar, which is C-087's, or each bar's volume spread evenly across its high-to-low range. **The second choice had to be added, and that was a decision.** Under the typical-price histogram the point of control holds 1.6 to 2.9 percent of a day's volume on 4 to 10 bars out of 388, so a contiguous band grown from it would have tested sparsity rather than construction. Two histograms keep one variable moving per comparison. **The pooled null does not move**: +5.4, +4.9, +8.6 and minus 0.2 at three hours, every interval covering zero. **The bands themselves barely move.** The percentile band on the spread histogram shifts its median edge by 0.02 points and moves **zero** days over a C-053 floor on all three products. The other two shift 0.45 to 0.77 and move 22 to 52 percent of days. **The fade-SHORT side produces a large cell of its own** under the contiguous typical construction, at +10.5 with a lower bound of minus 0.5. It is printed here so that nobody rediscovers it and reads it as new. **No measurement adjudicates which construction is right.** `volume_profile_snapshots` was checked as the candidate: it overlaps the study on 15 gold days, 4 NQ days and 2 ES days, carries 5 to 59 buckets a day, and records session volumes of 37, 191, 3,209 and 14,455 contracts on four consecutive gold days. It is a gapped live capture, not a session profile. The ranking in section 6 of the findings document is an argument and is recorded as one. **One error was made and caught, and it is recorded because it is the easiest way to manufacture an edge here.** The first run scored a two-hour trade against a three-hour comparator and read about three points high. **Shortening the horizon of a trade without shortening the horizon of its comparator manufactures an edge.** The harness now rebuilds the baseline at the matching horizon, and C-087's four published cells reproduce exactly.

### C-111
**Claim:** The in-sample firing threshold in the delta-thrust harness **is worth more than the effect the study was measuring.** On the same 75-session set, the pooled p95 excess reads **+7.8** with the in-sample threshold and **+3.4** with a trailing one. That is 4.4 points from a nuisance parameter, against an effect under study of +6.5. Gold falls from +8.8 to +3.6 and stops rising with the threshold.
**Kind:** claim
**Class:** TESTED
**Provenance:** MEASUREMENT
**Source:** findings/thrust-trailing-threshold-2026-08-08.md. Harness: harness/delta_thrust_trailing.sql, harness/delta_thrust_tw_control.sql
**Condition:** none. This is a stability result about C-089, not a trade.
**Voided by:** not applicable.
**Testable:** measured. The trailing window was fixed before the query ran: at most the 20 most recent prior sessions of the same product, at least 10 for warm-up.
**Cost:** LOW
**Notes:** Registered 2026-08-08. **C-089's null holds at every threshold**: pooled excess minus 1.1 at p75, +2.5 at p90, +3.4 at p95, every interval covering zero. What changes is the size of the one thing C-089 did not exclude. **The control separates the two causes.** The trailing window costs sessions, because each product loses its warm-up, so gold runs 75 sessions instead of 85. Applying the original in-sample threshold to those same 75 sessions gives +6.7. So about 2.1 points of gold's fall come from the lost sessions and about 3.1 from the threshold itself. **The harness's own header called the in-sample quantile "a second-order concern next to the sample-size problem". That guess is refuted.** Pooled, the threshold alone is the larger of the two effects in play. **The firings are mostly the same trades.** At p95 gold fires on 63 sessions under both rules, on 9 under the trailing rule only and on 5 under the in-sample rule only, so about one firing in five differs. A 4.4-point swing out of a one-in-five difference is what a 46.8-point daily standard deviation on 36 days produces. **Gold is no longer monotone**, at minus 1.6, +4.7 and +3.6 across the three thresholds. That was the single criterion C-089 registered in advance and met, and it does not survive. **A pre-registration written against +8.8 would have understated the sample it needs by a factor of about six.** The daily standard deviations measured here, ES 46.9, GC 46.8, NQ 32.2 and 43.5 pooled, are the inputs to both power tables in `findings/prereg-gold-thrust-p95.md`.

### C-112
**Claim:** The state split that C-092 calls unaffordable needs **52 usable gold marker-days** to separate two arms by 20 points at 80 percent power. **15 usable gold days exist** under the strict gate and 23 under the published study's gate. Gold accrues 2.1 to 3.2 a week, so the sample is **two to four months** away. ES has 4 usable days and NQ has 5, and neither reaches a testable sample inside a year.
**Kind:** claim
**Class:** TESTED for the counts and the accrual rate. The requirement is arithmetic on a published interval and on one stated assumption.
**Provenance:** MEASUREMENT
**Source:** findings/state-split-cost-2026-08-08.md. Counts from `absorption_events`, `sweep_events` and `research.marker_trades`. Standard deviation back-solved from C-058
**Condition:** none. This is a costing. No marker is scored and no claim changes.
**Voided by:** not applicable.
**Testable:** the counts and the accrual rate are measured and can be re-measured at any time. The 20-point design effect is an assumption and every number moves with the square of it.
**Cost:** LOW to produce. The test it prices is the expensive one.
**Notes:** Registered 2026-08-08. **The first cost is not days, and it blocks everything else. There is no validated pre-entry state classifier in this project.** chapter 8's state test is a running judgement a reader makes. Three candidates exist and each has a stated defect. Opening location against prior value is a proxy, and C-087 measured it as the weakest of three opening states. The crossing count is C-088's, which refuses to attach a number to itself. Path efficiency is hindsight, known only at the close, so it cannot condition an entry made at 11:00. **A classifier that is itself unvalidated turns a two-arm test into a test of the classifier, and a null then means nothing.** The classifier is work that can start today and that nothing else waits on. **The marker sample cannot be extended backwards.** `absorption_events` starts on 2026-06-08 for gold and 2026-07-20 for ES and NQ, while minute bars reach back to February, because the detectors read the live order-flow stream and the history plant does not carry it. **The standard deviation is back-solved, not re-measured**, from C-058's published cluster-robust 2SE of plus or minus 10.7 on 23 days, which gives 25.7. **Both gates are reported** because the answer differs by a factor of two and neither gate is wrong. **ES and NQ should be dropped from the design**, since including them produces two more cells that cannot answer, which is how C-058 came to report four cells out of six that could never have answered anything. **Reaching 52 days does not make the split a good test. It makes it a powered one.** The pre-registration still has to fix the classifier, the marker, the side, the barrier, the horizon and the single primary criterion before the query runs, and it has to compute its chance-survivor expectation in advance.

### C-113
**Claim:** A volume profile counts the contracts traded at each price over a chosen period rather than in each unit of time. The **point of control** is the price with the most volume in that period. The **value area** is the band around it holding conventionally about **seventy percent** of the period's business, bounded by the **value area high** and the **value area low**. A **high volume node** is a band where volume built up; a **low volume node** is a band price crossed with little trading. **The seventy percent, and the method of drawing the band, are conventions and not measurements.**
**Kind:** definition
**Class:** ASSERTED (convention). The instability of the construction is separately TESTED and is C-110
**Provenance:** THIRD-PARTY (market-profile and volume-profile canon, via `docs/specialists/volume-profile.md`), with the manual's own phrasing
**Source:** docs/specialists/volume-profile.md; chapters/archive-v1/04-positioning.md §4.1 (the deleted vocabulary table); sources/cpc/04-context-weekly.md:471 carries the seventy percent form
**Carried in the manual at:** chapters/02 §2.4, which holds the definitions and the construction warning; chapters/01 §1.4, which introduces the two words only; chapters/06 §6.10 and §6.11, both of which point back to §2.4
**Condition:** none. These are names for things, not predictions.
**Voided by:** not applicable.
**Testable:** NO as definitions. **How much the definition matters is measured, and the answer is that it matters a great deal** (C-110).
**Cost:** -
**Notes:** Registered 2026-08-11, in phase 3 of the v3 restructure. **The vocabulary was taught in the v1 archive, deleted by the v2 rewrite, and never registered**, so live chapters went on using the terms with nothing defining them: `01 §1.8` used "value area" twice with no definition anywhere in the manual, `02` was the chapter on balance and contained the word "value" zero times, and `06 §6.10` took the term for its heading. The restoration puts the definitions in §2.4 and the two words in §1.4. **The seventy percent must never be printed as though it were derived.** It is a convention with at least four reasonable implementations, and C-110 measured what choosing between them does to a result. §2.4 states this and instructs the reader to organise with the profile and never to compute with it.

### C-114
**Claim:** Three rules about what the parts of a profile are worth. **A level's role comes from where price is now, not from the level:** a high volume node is support when price is above it and resistance when price is below it, and nothing in the level itself decides which. **A low volume node is a target and not a fade level:** price traverses it quickly, which makes it a poor place to lean on or to hide a stop and a reasonable thing to aim through. **The point of control pulls only in balance:** in a trend it lags price, so aiming at it means aiming at a level the market is leaving.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** THIRD-PARTY (`docs/specialists/volume-profile.md`, T5 and TRAP-1)
**Source:** docs/specialists/volume-profile.md:298–301 (TRAP-1: the unconditional magnet form is culled folklore, "the #1 documented failure", and the POC "migrates *away*" on a trend day), :342 (T5: the LVN is a fast-traverse gap, "target, not a fade level"), :341 (T4: the HVN is an acceptance shelf); chapters/archive-v1/04-positioning.md §4.1. **All three verified against the source 2026-08-11**
**Carried in the manual at:** chapters/02 §2.4
**Condition:** the point-of-control rule is conditional on the state being balance, and that condition is the whole of it. The other two are unconditional.
**Voided by:** the state read being wrong, which is C-092's subject and which nothing in this project measures.
**Testable:** PARTIALLY, and it is the same partial C-042 carries. Whether retests of high volume nodes react more than retests of low volume nodes can be measured. None of it has been.
**Cost:** MED
**Notes:** Registered 2026-08-11. **Promoted out of C-052's notes, where both corrections had been sitting as annotations on a claim about targets.** They are now printed as rules in a chapter, so they need a row of their own. Both run against the popular form of the doctrine and both are supported by the doctrine's own text: the unconditional "the POC is a magnet" is listed there as the single most documented failure of the method, and the first draft of the v1 chapter had the low-volume-node rule exactly inverted. **The balance condition on the point of control is the load-bearing part, and there is a known bias against it.** It needs a balance read, and §2.4's own widening artefact makes an afternoon balance read more likely to say yes whether or not the market has settled. §2.4 says so at the point where it matters.

### C-115
**Claim:** The weekly pattern is a sequence of stages worked by the people in the market rather than a set of calendar days, so a public holiday does not remove a stage: the surviving days inherit it. With Monday closed, Tuesday does Monday's work against **Friday's** close, Wednesday often carries two stages, and Thursday afternoon behaves like a Friday afternoon. With Friday closed, Thursday does Friday's work. Through the last two weeks of December the pattern is worth nothing, because the participants who set prices are absent.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** MODEL
**Source:** sources/cpc/04-context-weekly.md §5 (:303–379); the stages-not-days principle is stated at :309
**Carried in the manual at:** chapters/04 §4.6, and the stages-not-days principle is the frame for the whole chapter at §4.1
**Condition:** a scheduled United States market holiday inside the week. The December case is a season rather than a condition.
**Voided by:** not applicable as used. It shifts which day carries which reading; it authorises nothing.
**Testable:** **NOT with this data.** Roughly nine United States market holidays fall in a year and the record holds three months. This is C-041's problem in a sharper form.
**Cost:** HIGH (needs years)
**Notes:** Registered 2026-08-11, in phase 4 of the v3 restructure. **This had never been registered at all**, and it is the only substantial body of source material on the week that no register row covered; the only traces in the live chapters were two passing uses of the phrase "holiday week". It enters as a reading rather than a finding, and it inherits every reservation C-017 carries, because it is a rule about what happens to C-017's pattern. **The December advice is the one part supported from elsewhere in the manual**: chapter 2.6 already gives a thin range with nobody large present as one of four readings that look identical on a chart, so the year-end case is a named instance of that rather than a new claim. **The early-close hazard printed alongside it in §4.6 is not part of this claim.** A shortened session moves the settlement, and therefore moves the largest-volume minute that C-085 measures, which is a fact about the exchange calendar and is stated as an instruction to read the published schedule rather than as anything this register vouches for.

### C-116
**Claim:** These contracts close for one hour a day and for about **forty-nine hours** at the end of the week, from 17:00 ET Friday to 18:00 ET Sunday, so a position held over a weekend is exposed to roughly fifty times the closed-market interval of one held overnight. Everyone carrying risk faces that at the same moment, which is why positions get reduced rather than opened late in the week, and why the reduction begins on Thursday afternoon for anyone who cannot execute it in a single hour.
**Kind:** fact, with a reasoned consequence
**Class:** REASONED. The interval itself is arithmetic on the published trading hours.
**Provenance:** MODEL, from the exchange schedule already stated in chapters/03 §3.2
**Source:** chapters/03-where-you-are-in-the-day.md §3.2 for the hours; the consequence is this manual's own argument
**Carried in the manual at:** chapters/04 §4.3
**Condition:** none for the arithmetic. The consequence assumes participants who cannot act while the market is shut, which is all of them.
**Voided by:** not applicable. Nothing here predicts a direction or a size.
**Testable:** the interval is checkable against the exchange calendar in a minute. **Whether end-of-week flow is actually dominated by reduction has not been measured here**, and the obvious measurement, weekday volume, is the one C-015 refuses.
**Cost:** LOW for the arithmetic, HIGH for the consequence.
**Notes:** Registered 2026-08-11. **It is registered because it carries a number and it decides something**, not because the trading hours are in doubt. §4.3 uses it to replace the reason a trader should be careful on a Friday afternoon: the old reason was a range claim that measurement did not support (C-014), and this is the reason that survives, because it needs no pattern behind it. **The arithmetic and the consequence are different strengths and the chapter separates them.** Forty-nine hours is a fact. That the flow is mostly exits is a reading, and it is the same reading that makes a Friday afternoon move less informative than a Wednesday one. **A three-day weekend runs about seventy-three hours**, which §4.6 states and which is the same arithmetic.

### C-117
**Claim:** A level that has held all week is watched by far more traders on Thursday than it was on Monday. The longer it holds, the more crowded the position behind it becomes, which makes it both a better reference for reactions and a worse place to lean on, and which makes the eventual break faster because the accumulated stops are part of what carries it.
**Kind:** claim
**Class:** ASSERTED
**Provenance:** OPERATOR, via the section this replaces
**Source:** chapters/03-where-you-are-in-the-day.md §3.9 as it stood before 2026-08-11, where this was the whole of what survived the weekly measurements
**Carried in the manual at:** chapters/04 §4.4
**Condition:** the level has to have held repeatedly and visibly. A price touched once is not this.
**Voided by:** not applicable as used. It changes what a break is worth; it triggers nothing.
**Testable:** YES in principle, by scoring reaction size and break speed at levels against how many prior sessions they held. Nobody has run it, and C-106 is the reason the episodes would have to be counted rather than the rows.
**Cost:** MED
**Notes:** Registered 2026-08-11. **This text was in the manual and had no row**, which is the failure this file exists to catch; it moved chapters in phase 4 and was registered on the way. **No number attaches to it and none may.** The chapter says how much more likely a Thursday break is than a Monday one is unknown here. **It is the same mechanism chapter 6.9 closes on**, which reads repeated failures in the same direction as pressure building rather than as repeated reversal signals, and this row is that rule at the horizon of a week.

---

### C-118
**Claim:** Chapter 4 rests on much weaker evidence than chapter 3, and it signals that inside the body throughout rather than only in a closing evidence block.
**Kind:** fact
**Class:** REASONED
**Provenance:** MODEL, authored in the phase 5 voice sweep
**Source:** the register rows the two chapters rest on (C-014 *not supported*, C-015 refused, C-016 killed, C-041 *not testable*, C-017 mixed provenance and C-117 ASSERTED for chapter 4, against the measured hourly table behind chapter 3.3), plus a count of the evidence labels in each chapter on 2026-08-11
**Carried in the manual at:** chapters/00 "The order, and why it is that order", the chapter 4 entry
**Condition:** none. It is a statement about these two documents, not about the market.
**Voided by:** any measurement that puts a weekly pattern on the same footing as the hourly table, or a restructure that moves chapter 4's inline labels into a closing block.
**Testable:** not applicable. It is checked by reading the two chapters, not by measuring the market.
**Cost:** n/a
**Notes:** Registered 2026-08-11 at the operator's instruction, after the Part A review found the sentence had been authored inside a voice sweep and carried no row. **Both halves were checked before registering.** The placement half is a count: chapter 4 carries eight evidence labels inline in its body before its closing block, and chapter 3 carries none, all three of its labels sitting in the closing block. The strength half rests on the rows above, where chapter 4's two *measured* labels include one that removes a claim rather than adding one, while chapter 3's central content is the measured hourly table. **This is a claim about the manual, not about the market**, which is why it is *not applicable* rather than YES under Testable. It exists so that a later edit which strengthens chapter 4, or moves its labels to the end, has to come back here.

---

## Open against the operator

**One item, filed 2026-08-05, and it is the largest open question in this register.**

**C-083 shows that most of the measured layer was computed on a window that includes a contract
nobody was trading.** The one claim I published the same day was corrected immediately. Everything
older was recorded and left alone, because re-running it is a decision about scope. The two facts
that should govern the decision: the error direction is **safe** (published stops are too wide, so
the manual has been over-cautious rather than under-cautious), and the re-run is **cheap in
measurement and expensive in re-reading**, since every query already exists but each affected
chapter's text would need re-checking against numbers that moved.

**Until the decision is made, every claim named in C-083 carries the contamination as a stated
limit**, whatever its evidence class says.

---

## Standing gaps

Not claims, but things the register has established are missing and that the manual will need:

- **No stop-distance basis exists, but we now have a measured floor.** The ATR/stop grid in `signal-lab-research-sprint.md` returned no recommendable cell. What C-023 adds is a hard lower bound, and **C-053 moves that bound to the timeframe the trade actually lives on**: a stop inside the median *30-minute* range is not a stop, it is a coin flip on noise. The 5-minute framing was too generous by roughly 2.5×. That is enough to write a rule the trader can use today: *the stop must sit outside the recent noise band, and if that kills the risk:reward, the trade is skipped rather than the stop shrunk*. Even though the optimal distance remains unmeasured.
- **Whether the C-050 placeholder has ever executed is UNKNOWN.** The code path is verified (C-050); its *reachability on live data* is not. This is the one open question, and it cuts both ways: if it never fires, signals arrive with no stop; if it fires, they arrive with a stop nobody chose that passes an `R ≥ 1` check by construction. **The manual must be safe under both**, which is why chapter 9 now tells the trader to place their own stop *and* to distrust one that arrives.
- ~~**No ES/NQ equivalent of C-001.**~~ **CLOSED 2026-08-05 by C-082.** The answer turned out not to be a second table of numbers but a multiple that is the same on all three products: heavy is about twice the typical bar for that hour. The gap as originally written was worse than stated, because no usable threshold existed for *any* product hour by hour, including gold; C-001's fixed numbers select 2.2% of bars in one hour and 48.8% in another. chapter 6.1's admission of the gap and the volume-spike row cut from chapter 6's mismatch table (C-065) can both now be rewritten. **What is still open is whether heavy volume predicts anything**, which is a different claim and belongs with the untested markers, not here.
- ~~**The realised correlation of ES and NQ has never been measured here.**~~ **CLOSED 2026-08-05.** C-078 is now TESTED and the conservative rule was understated: both stops are hit 36.2% of the time against 18.4% under independence. Gold was measured in the same pass and lands between the two, so the successor gap that was going to be opened here closed before it was written.
- **The time limit in §9.9 still has no measured horizon**, and C-081 explains why the study that was meant to supply one could not: history depth gives 32 to 42 sessions per product where roughly 200 are needed. This gap does not close by analysis. It closes when the bar history is deep enough, and the re-run must be **pre-registered**, with the day-type threshold fixed in advance rather than chosen by me as it was this time.
- **The gamma-flip level has a computation and no reliability measurement** (C-075). We know how the number is produced and we do not know how often it is right about behaviour on these three products, which is precisely the question a trader would use it for. It is also the claim with the largest gap between how confident the mechanism sounds and how much has been checked.
- **The operator journal layer is only partly harvested** (C-062). 183 screenshots are unread. Every practice claim sourced to it currently rests on thirteen days of gold on five minute bars.
- **"Immediately" in C-009 is unquantified**, and every acceptance/rejection checklist item depends on it. The system does not help: C-051 shows there is no acceptance test in the code either.
- **An outcome measure now exists, but it is unconditional.** C-055 says what happens after a *random* entry. **No claim in this register has yet been shown to beat it**, and no target has ever been measured against a specific setup (C-052). Everything about recognition is still untested against what happened next. The pre-registration for the first such test is in `findings/marker-test-PREREGISTRATION-2026-08-04.md`; it is **written but not run**: the database was unreachable when it came due.
- **Costs are permanently unmeasurable on this data, and that is now settled rather than pending.** C-057 records the operator ruling: costs are assumed zero, and **no fill history exists**, so slippage cannot be reconstructed retrospectively at any effort. C-054's movement-per-participant advantage, C-056's overnight R advantage and every number in chapter 9 stay **gross forever** unless fills are recorded prospectively. The practical replacement is the **quoted spread by hour**, which bounds the cost of a market order without measuring it. **Stop listing costs as future work; list them as a permanent boundary on what the manual can claim.**
- **Absorption HELD/BROKEN cannot currently be resolved from the system at all.** `level_outcome` is `UNKNOWN` on **100% of rows** (35 GC / 5 ES / 9 NQ), and absorption rows appear in only 34/861 GC, 4/1002 ES and 9/1015 NQ slots (`signal-lab-research-sprint.md:252`). Cards 3 and 4 and §5.5 rest on a distinction the system has never once produced.
- **Four operational hazards are absent from every claim in this register**, and were absent from every chapter until 2026-08-04: **feed outage** (ES/NQ tick-feed uptime measured at 68–74% with 299 reconnects. A ~1-in-3 event, and every card's invalidation is a screen observation needing a live feed), **CME halt and gap** (**17:00–18:00 ET**, inside Card 2's stated horizon and at Card 9's stated time), **slippage** (every R in §8.4 is on quoted prices, in windows separately measured as thin or fast), and **contract roll** (a manual `RITHMIC_CONTRACT_OVERRIDE` was repointed on 2026-08-03 after a tape died; ES/NQ hit the same exposure in September). None of the four is measured. They enter the manual as rules sourced from operations, marked `ASSERTED`.
- **No validated pre-entry state classifier exists, and C-092 is the register's governing idea.** chapter 8 is organised by state, every card underneath a state test, and nothing in this project measures the state. Three candidates exist and each has a stated defect: opening location is a proxy that C-087 measured as the weakest of three, the crossing count is C-088's and carries no number by its own ruling, and path efficiency is only known at the close. **This gap does not close by waiting for sessions.** C-112 prices the split at 52 usable gold marker-days, two to four months away, and states that the classifier is the binding constraint rather than the calendar. Building and validating one is work that can start today and that nothing else waits on.
