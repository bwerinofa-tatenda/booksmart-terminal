# The v2 eleven-chapter adversarial review: 2026-08-05

Seven reviewers on `manual-doctrine-reviewer` (Opus 5, xhigh, read-only, fresh context, none on a
chapter it had written), plus a two-model council (Opus 5 at max, then Codex `gpt-5.6-sol` at xhigh,
then Opus consolidating) on the one change classified as a live-safety change.

This file records what they found, what was applied, and what was deliberately not applied. The
claims it created are C-062 to C-080 in `claims-register.md`.

---

## How the briefs were written, because it changed the output

Each reviewer was given the **strongest form of the objection**, including against material the
review author had personally written in the previous pass, rather than a neutral "review this
chapter" prompt. That is the reason the findings landed on the author rather than confirming him.
**Nine of the twenty-one applied findings are against material added in the 2026-08-04 framework
mining pass**, which was the pass immediately before this one.

The lesson is worth keeping for the next review: a neutral brief gets you a competent proofread, and
a brief that names the suspected failure gets you the failure.

---

## The council finding, which was the most valuable single result

**chapter 9.9, the day-type condition on the three-hour time exit.**

The previous pass added a condition allowing a trade to be held past the three-hour limit when the
day read as trending. The review author's own concern about it was **misclassification risk**: what
if the day-type read is wrong?

The council rejected that framing and supplied a better one. The rule **fails even when the day-type
read is correct**, because the population it fires on is enriched for being on the wrong side of the
trend. A trade that is still unresolved after three hours on a trending day is disproportionately a
trade positioned against that trend. A stricter day classifier therefore does not help, because the
classifier was never the broken part: the condition was **day-scoped** while the action it authorised
was **position-blind**.

The fix follows from their framing and not from the author's. The exception is now scoped to the
position:

- It applies only if the position is **in profit** and moving with the day.
- **If the position is flat or losing when the limit expires, close it and do not read the day at
  all.**
- It is **not** permission to hold. It swaps the ending condition from the clock to a stop.
- That stop respects the chapter 9.3 floor and ends the trade if price gives back more than the original
  risk from its best point.

Registered as **C-076**, which also records the fact the chapter now states in the text: **three hours
is not a measured optimum.** It is the longest horizon the C-055 study looked at, and it became the
rule by being the edge of the data.

---

## Findings against the author's own additions

These are listed first because they are the ones a friendlier review process would have missed.

| Where | What was wrong | Disposition |
|---|---|---|
| chapter 8, four families | "Trend continuation works best on exactly the days when the level trades work worst" was unsupported, and answered a study that has not been run. It had been written under a label reading "No test required. This is organisation, not a claim", which was true of the taxonomy and false of that sentence. | **Deleted.** Recorded in C-063 because the failure mode generalises: an organising label protects the taxonomy, not every sentence written beside it. |
| chapter 3.7 | The chapter contained the exact sentence C-036 forbids ("the first move of a session is usually not the trade"), supported by a counting fallacy the same section refutes two lines earlier. | **Rewritten**, and the measured result (ES 58.4%, NQ 55.7%, both inside ±10.4) now appears in the text. |
| chapter 1.10 | The claim that this manual departs from the old tradition by measuring rather than imagining an operator was falsified by chapter 2.5, added in the same edit, which tells exactly that story. | **Narrowed.** The story now stands openly, with the rule that it is never the evidence. C-067. |
| chapter 7.6 | The two-list device was written to set position size. That contradicts chapter 10's fixed fraction, chapter 9's ordering, the chapter's own closing paragraph, and **C-024**, a `TESTED` null in which the system's two lower confidence grades could not be told apart. | **Changed to a gate, and the disagreement flagged rather than settled.** The operator's journal does record the half-size practice, so this is real practice colliding with the published risk chapter. C-073. It is the operator's call. |
| chapter 9.9 | The council finding above. | **Rewritten.** C-076. |

---

## Findings against pre-existing material

| Where | What was wrong | Disposition |
|---|---|---|
| chapter 9.7 | "It splits your wins and leaves your losses alone, so it cannot smooth anything" is a non-sequitur. Cutting wins can reduce variance. Codex supplied the counterexample. | **Fixed in the chapter, in `findings/marker-and-exit-studies-2026-08-04.md`, and in C-059.** The correct statement is that the wins are not cut, they are **spread**: a fixed +1R becomes a range, which adds dispersion. The claim now rests on the measured variances rather than on the argument. |
| chapter 9.6 | Three figures (48.00, 2.7x, 3.3x) presented as 90th-percentile excursions appear in no finding and no register entry. The source table's title claimed 90th percentiles while printing median-up and median-down. | **Removed from the chapter with a note. The source table title corrected.** Nothing in the forward-paths finding is a tail measurement, which matters because a target is a bet on the tail. |
| chapter 2.3, and everywhere downstream | "Gold moves the same amount around the clock" is correct between **sessions** and wrong between **hours**, and it was feeding a stop floor. Gold's widest hour is more than three times its quietest, the largest spread of the three products. | **Fixed in 2.3 and in every consumer** (9.3, 3.5, chapter 8 scenario 8). The session table now says explicitly that it must never size a stop on its own. |
| chapter 2.5 | "A range is where a large position is being built" was stated as fact. Three ordinary alternatives produce an identical chart. | **Qualified.** C-067. The cost of the wrong reading is now named: an empty range read as accumulation becomes a target sized from a move nobody was building. |
| chapter 2.5 vs chapter 8 | The false break's third condition ("an edge that has held more than once") contradicted scenario 1's warning about an edge that has held four or five times. | **Reconciled in both places.** The condition is non-monotone: an edge must have been defended to have anything sitting beyond it, and defending is what uses that up. Where the middle sits is unmeasured. C-068. |
| chapter 2.5 | A paragraph claiming that repeated same-size orders at one price identify a single participant working a large position. Nothing available to this manual supports that inference. | **Deleted.** C-069. |
| chapter 2 evidence | "Two parts of it are being measured now." Neither study has been run. | **Corrected** to "written down as studies, not run." |
| chapter 2.7 | "The same event pays you either way if you wait for it." It does not. There is a third outcome: the break is real and never pulls back, and you watch the whole move without a position. | **Corrected.** Waiting is still the default, stated as a trade being made rather than a rule with no downside. |
| chapter 6.12 | "A poor place to hide a stop" reads as a stop-placement rule and collides with 10.2, which owns stop placement. A frequency claim ("the more common of the two") had never been counted. | **Both fixed.** 10.2 owns the location; an unfinished extreme decides only how much room beyond it, which makes it a reason not to shave the stop. The frequency claim was cut. C-080. |
| chapter 6, mismatch table | A volume-spike row rested on a threshold that exists nowhere in this manual, for any product. | **Row cut, and 6.1 now admits the gap in the text** instead of implying a number appears later. The organising question drops from four markers to three. C-065. |
| chapter 6 evidence | "Two of them have now been tested" had a broken antecedent, and a false clause claiming the organising question would be settled by the same test. | **Fixed.** One of the three has been tested; two have not; no single test settles the question itself. |
| chapter 7.4 | The trigger-matters argument was attributed to "a well-known source", hiding that the chapter's entire three-layer shape is borrowed from the person it disagrees with. | **Grimes named** in the text and in the evidence section. C-064. |
| chapter 7.7 | Titled "the three ways this goes wrong". Four are listed. | **Retitled.** |
| chapter 10.3 | The step-down after a drawdown was justified by compounding, which is wrong: a fixed fraction already shrinks the risked amount continuously. | **Argument replaced** with the judgement one, which is the real reason. C-079. |
| chapter 10.3 | "Confidence and accuracy are not related in any useful way" was asserted with no support, while a `TESTED` measurement of exactly that sat unused in the register. | **C-024 now cited in the chapter text.** |
| chapter 11.4 | Pointed at 6.6 for absorption. It is 6.2. | **Fixed.** |

---

## The register failure, recorded rather than quietly fixed

Every reviewer independently found the same thing: **the claims register was not touched by the pass
that wrote the material it was supposed to gate.** Nineteen claims had entered the manual without
entering the register, which is the exact failure the register exists to prevent, and it is the
second consecutive pass in which it happened.

C-062 to C-080 close it, in three groups:

- **The borrowed frameworks and their named sources** (C-063 to C-071). Grimes' four families, effort
  against result, cause and effect, accumulation, the spring and upthrust, the three positioning
  horizons, the one-sided crowd, futures before options.
- **The operator's journal as a source layer** (C-062), and the three practices taken from it
  (C-072 to C-074). Its extent is now stated wherever it is used: **gold, five minute bars, thirteen
  trading days.** 183 screenshots remain unread.
- **The doctrine the v2 rewrite invented** (C-075 to C-080). The gamma flip and its three limits, the
  three-hour time stop, the stop-movement rule, the total-open-risk cap, the fixed fraction and its
  step-down, the unfinished extreme.

The pattern in the errors is more useful than the fixes and is recorded in the register header: an
organising label protecting a sentence that was not organising, a day-scoped condition driving a
position-blind action, a stop-placement rule colliding with the chapter that owns stop placement, and
a sizing device contradicting a `TESTED` null.

---

## Verified during this pass, not assumed

`src/booksmart/options/engine.py::_zero_gamma_profile`, read 2026-08-05. The zero-gamma flip is the
sign crossing nearest spot, on the gflows profile method, and it is computed for **all three
products**; the CBOE path differs only in the grid. What is CBOE-only is the dealer-flow extension
(vanna, charm), which is never reached for gold. This corrects a working note that had the flip
itself down as CBOE-only. C-075.

---

## New gaps this review opened

- **The realised correlation of ES and NQ has never been measured here**, and C-078's risk rule
  depends on it. Cheapest open item in the register.
- **The gamma-flip level has a computation and no reliability measurement.** Largest gap between how
  confident a mechanism sounds and how much has been checked.
- **No volume threshold exists for any product** for the "unusually heavy" condition several markers
  need. Previously logged as an ES/NQ gap; it is wider than that.

---

## Not applied, and why

- **The chapter 8 gap in trend-continuation scenarios was left as a gap**, stated in the chapter, rather
  than filled. The source material contains examples that have not been written up. Writing them from
  the taxonomy rather than from the source is what produced the deleted claim above.
- **The 7.6 sizing disagreement was flagged, not decided.** It is a conflict between recorded operator
  practice and the published risk chapter, and the manual states both.
- **No target was added anywhere.** C-052 stands: no target in this manual has been measured against a
  specific setup.
