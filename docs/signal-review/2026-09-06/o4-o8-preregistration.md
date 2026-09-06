# O4 and O8: decision rules, fixed before the queries ran

Written 2026-09-06, at the moment the two measurement legs were dispatched and before either
returned anything. This file exists so the verdicts can be read against a rule that was fixed in
advance rather than against one written after the numbers were known. If a returning report
proposes a different rule, this file is the one that binds, and the difference is itself a finding.

Both legs were dispatched with these rules copied into their prompts and with an instruction not to
alter them. Neither leg may adopt a rule this file does not contain.

## Why pre-register at all

The council put both options in the **MEASURE FIRST** bin rather than the take-now bin. A
measurement whose success criterion is chosen after the result is not a measurement, it is a
rationalisation with a query attached. This project has already paid for that lesson twice in one
week, in the other direction: two correct queries whose true output was read as a fault because
nobody had stated what the healthy case returns. The same discipline fixes both.

## O4, the re-emission split

**Question.** Should the first emission after a directive flip record and not send?

**Population.** Mech-produced signals on or after 2026-08-14. About 130 rows. The diagnosis
originally proposed "157 resolved pairs since 07-08" and that is wrong for this purpose: it mixes
in 36 rows from two retired LLM paths, which are a different producer. Fable supplied the
correction and Codex reached it independently.

**Split**, verbatim from class E (`docs/signal-review/2026-09-05/diagnosis.md:168-172`). A signal
is a REPEAT if a same-side constructed signal on the same instrument exists in the previous 60
minutes; otherwise it is a FIRST.

**Outcome**, verbatim from class E (`:174-176`). Binary: did the signal reach T1 before it reached
its stop. The week under review gave firsts 7 of 22 (32%) and repeats 16 of 23 (70%).

**Rule.** ADOPT only if all three hold:

| | Clause | Why this one |
|---|---|---|
| a | Repeats beat firsts by at least **15 percentage points** pooled | Half the observed weekly effect. A practical floor, so a significant but tiny gap cannot trigger a behaviour change |
| b | The **sign** of the gap holds per instrument, on every instrument with at least 20 resolved rows | A pooled gap driven by one product is Simpson's paradox, not a rule |
| c | Two-proportion test on the pooled counts returns **p < 0.05** | This is the clause that enforces significance; (a) does not |

REJECT, and record the week as noise, if the pooled gap is under 15 points or any qualifying
instrument reverses the sign. Report UNDETERMINED if (a) holds but (b) or (c) fails. Undetermined
is a real outcome and is not a licence to adopt.

**The confound that outranks the headline number.** A repeat only exists if the thesis survived
long enough to be re-emitted, so the repeat set is selected for theses that were already working.
That explanation predicts exactly the same observation as "later entries are better entries", and
the two have opposite consequences: if the edge is conditional on survival rather than on delay,
making the first emission wait captures nothing, because the wait does not create the survival.
The leg must say what separates them, for instance whether a first emission that later got a
repeat outperformed one that never did. If nothing in the data separates them, the verdict is
UNDETERMINED whatever (a) to (c) return.

**Also required in the report:** the base rate over the whole population ignoring the split, and a
statement of what these queries return when there is no effect.

## O8, the episode dedup replay

**Question.** Would a level-and-side dedup, or a side-must-hold delay, improve the shape of `EP`
emissions?

**The instrument, and it is the reason this is not a filter.** The session budget is three
emissions. Suppressing a duplicate frees budget, which changes which later emissions exist, and
those emissions are in no table because they never happened. The replay runs over the ledger's
evaluations. A filter over the 31 emitted rows cannot see the freed-budget effect, and a filter
reporting a gain is measuring nothing. If the replay turns out not to be achievable, the leg says
so and stops rather than silently downgrading.

**The control that gates every other arm.** Run the replay with dedup disabled first; its output
must reproduce the 31 actual emissions. If the null arm does not reproduce what happened, the
harness is wrong and no other arm is readable.

**Candidate rules**, both from class I (`:217-224`), with the hold duration named before the run
and justified from the observed flip intervals rather than chosen by trying several:

1. At most one emission per hour, keyed on the level within the product's T3 distance, per side.
2. Require the side to hold for a stated number of minutes before emitting.

**Metric.** Total R realised across the session's emissions, same window and same ledger, under
null, (1) and (2).

**Rule.** ADOPT a rule if total R is greater than or equal to the null arm AND every observed
burst - two or more emissions within 5 minutes on levels within the product's T3 distance - is
reduced to at most one emission. REJECT if total R falls, which means the freed budget was spent
worse than the duplicates it suppressed.

**Required in the report, and a verdict without it is unfinished:** the enumerated list of
emissions the freed budget newly admits, with their individual outcomes. That set is the whole
thing this task exists to see.

**Required guard against a one-row result.** Report the per-burst breakdown and what the result
does when the single largest contributing row is dropped. Option O10 already showed this shape in
this same review: an apparent 11.35 R gain became a 0.87 R loss once one row was removed.

## What is deliberately not decided here

Neither rule decides what ships. A verdict of ADOPT means the change is worth planning, not that it
is planned. Both options remain in the council's MEASURE FIRST bin until a plan exists, and O8's
adoption additionally has to survive the fact that it touches the emission path.
