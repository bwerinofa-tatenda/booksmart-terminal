# BookSmart Risk Manual - plan

**Status:** approved and built. Written 2026-08-07.

> **Read this plan against the manual, not instead of it.** On 2026-08-07 the operator confirmed the
> account is a FundingPips **2-Step Pro**. He confirmed it after this plan, and after eleven
> chapters. **Every account figure below prices 2-Step Standard, and the manual supersedes all of
> them.** The reasoning stands. The numbers do not. `claims-register.md` and the two findings
> documents carry the rebuilt figures. Only one conclusion changed shape rather than magnitude:
> the three routes in finding 5 no longer agree, and chapter 04 section 4.1 says which one wins.

---

## Context

The operator starts live trading on a FundingPips prop account, on gold CFDs, and moves to futures
prop accounts later. He asked for a risk manual with five goals: prevent ruin, control daily and
cumulative losses, standardise position sizing, protect against emotional and operational mistakes,
and build a realistic path from capital preservation to profitability.

The trader manual already holds Part 9 (risk, 370 lines) and Part 11 (psychology, 533 lines). Both
are good and both stay. The gap they leave is exact and it is the reason this manual exists.

**Part 9 twice refuses to give a number.** "This manual will not give you a percentage, because that
depends on your circumstances." And in its closing section: "It cannot tell you what percentage to
risk or what daily limit to set."

A prop account supplies the circumstance Part 9 said it lacked. Once the maximum loss limit, the
daily loss limit and the profit target are known, the fraction stops being a personal matter and
becomes arithmetic. **This manual does not repeat Part 9. It completes it.**

A search of all twelve trader-manual chapters returns zero matches for prop firm, funded account,
evaluation, maximum loss limit, trailing drawdown or CFD. The account layer is unwritten.

---

## What the research established, before any prose

Five findings. Each one changes the manual, and three of them contradict a starting assumption.

**1. The breach trigger is equity, not balance.** Operator-confirmed. The account fails the moment
equity including floating profit and loss touches a limit, for any length of time. **So the stop
does not protect the account. The worst adverse excursion does.** A trade that runs against you and
then reaches its target still breached the account if the excursion touched the limit. This changes
what position size is derived from, and it is the single largest structural finding.

**2. Anchoring size to the daily loss limit inverts its meaning.** The operator's rule is "exposure
must not exceed 50 percent of the daily loss limit." On a 3 percent limit that is 1.5 percent per
trade. On FundingPips' 5 percent limit **the same rule risks 2.5 percent per trade.** A more
permissive firm makes the rule bet more. The daily limit is a boundary, not an instruction, and a
size derived from it treats the firm's tolerance as a target.

**3. The daily loss limit stops protecting the account before the maximum loss limit is reached.**
The maximum limit is fixed in dollars. The daily limit is a percentage of a falling balance. The two
converge. Below the crossover a trader can obey the daily limit exactly and still fail. On a 3/6
shape the crossover sits 3.09 percent below the starting balance, which is one maximally bad day and
change.

**4. A fixed stop in pips is a floating risk decision.** Gold's median 30-minute regular-hours range
by month: March 25.60, April 14.70, May 12.05, June 12.55, July 10.10 points (C-053). A 120-pip stop
was 47 percent of a typical bar in March and 119 percent in July. Size has to follow the measured
floor, which BookSmart already produces.

**5. 0.50 percent per trade is the choice that needs no win-rate estimate.** Simulated against
FundingPips 2-Step Standard parameters, both phases, 20,000 paths. Worst case across a 40 to 50
percent win-rate range: 0.25 percent gives 64.0, **0.50 percent gives 73.4**, 1.00 percent gives
56.8, 1.50 percent gives 48.4, and the operator's 2.50 percent gives 42.4. The failure mode splits
cleanly: **too small fails by running out of days, too large fails by breach.** An independent toy
model in the operator's own source document peaked at the same 0.50 percent.

> **SUPERSEDED twice, both on 2026-08-07.** The manual first moved the anchor from twenty losses of
> headroom to thirty, which gave 0.33 percent on Standard terms. It then rebuilt on **2-Step Pro**,
> which gives **0.200 percent**. On Pro the simulation no longer picks the number: **the arithmetic
> picks it and the simulation holds a veto.** The 200-day column actually prefers 0.25 percent by
> seven points, and RM-004, RM-006 and RM-019 record why the manual does not take it.

**One consequence for the taxonomy.** Finding 5 is not a measurement of the market and not
arithmetic. It is a simulation whose inputs, win rate and payoff, have never been measured here. The
trader manual's evidence labels have no slot for that, and this is the most persuasive table the
manual will contain. **A new label, SIMULATED, is required, and it reads as a stop sign rather than
as support.**

---

## Vehicle

Gold CFDs at FundingPips now, futures minis and micros later. The translation is close to identity
and it is a specification fact rather than an inference:

**One XAUUSD lot is 100 ounces. One GC contract is 100 ounces. One pip at $0.10 is one GC tick.**

So the whole measured layer of the trader manual carries to CFD trading with no loss, and the futures
chapter later is a note rather than a rewrite. Risk geometry is written in R throughout, with worked
examples in lots and pips.

---

## Structure

`docs/risk-manual/`, twelve chapters, parallel to the trader manual.

| Ch | Title | Owns |
|---|---|---|
| 00 | How to read this manual | The labels, including SIMULATED. What this manual cannot do |
| 01 | The two barriers | What the account is. Equity-on-touch. The crossover |
| 02 | One unit for every vehicle | R. The XAUUSD and GC identity. Costs |
| 03 | The stop is a measurement, not a preference | C-053, the floor's drift, choosing the multiple |
| 04 | **Position size** | The simulation, the minimax choice, adverse excursion. **xhigh** |
| 05 | **The daily stop that actually binds** | The crossover rule, the ladder, recovery arithmetic. **xhigh** |
| 06 | Losing runs, and what is normal | Run lengths. References Part 11.2, does not restate it |
| 07 | The risk ramp | A static limit makes the cushion permanent. Scaling both ways |
| 08 | Emotional risk | Desk level. References Part 11 for mechanism |
| 09 | Operational risk | Equity-trigger hazards, the reset hour, feed failure, gaps, events |
| 10 | The desk protocol | Pre-session, in-session, post-session. The log |
| 11 | Evaluation, funded, paid | The campaign. Base rates. Consistency rules |

Supporting files, matching trader-manual convention: `README.md`, `claims-register.md`,
`findings/`, `findings/harness/`, `sources/` (the Breakout PDF moves there).

---

## Phases

**Phase 0. Scaffold and research.** Folder, README, register seeded from day one. Import the
trader-manual claims this manual leans on (C-053, C-055, C-060, C-086, C-087, C-089, C-093, C-094).
Register the four computations already run. Add the SIMULATED label. Write up the sizing simulation
into `findings/`. **Run the new adverse-excursion study.** Register the operator's edge assertion.

**Phase 1.** Chapters 00 to 02.
**Phase 2.** Chapters 03 to 05, at xhigh. These are the chapters that yield a number the reader
copies rather than judges.
**Phase 3.** Chapters 06 and 07.
**Phase 4.** Chapters 08 to 10.
**Phase 5.** Chapter 11, plus the two trader-manual edits below.
**Phase 6.** Council gate at max.

Review is xhigh per phase throughout. Main-loop drafting is high except Phase 2.

---

## The one new measurement

**Maximum adverse excursion is not measured anywhere.** The register holds favourable excursion
(C-055, C-056) and nothing on the adverse side. Under an equity-triggered account that is the number
position size depends on, so the sizing chapter rests on it.

The study is a modest extension of an existing, well-documented harness. `findings/harness/` already
carries `day_base.sql`, which builds barrier races on a 15-minute front-month grid with a
completeness gate, plus a checked baseline. A new `mae.sql` computes, for each anchor, the deepest
adverse price before resolution, split by outcome. **The interesting cell is trades that reached
their target: how deep did they go first.**

Read access is confirmed working: `docker exec -i booksmart-timescaledb-1 psql -U booksmart -d
booksmart`. A stale note said production reads were refused. That applied to `docker compose exec`.

The harness README records two traps that this study must not repeat. `research.ladder` is sampled
at about nine anchors per product-day and a gate written against it returned empty result sets
rather than an error. And the baseline is checked against known pooled long rates before it is used.

---

## Two edits to the trader manual, both agreed

**Part 0's framing.** Agreed with the operator. The current front page reads as "nothing works",
which overstates the finding in the pessimistic direction as badly as "high probability of profit"
would overstate it in the other. What the tests actually failed was mechanical triggers used alone,
which is not how anyone trades. The replacement says the information advantage is real, says that
whether a human converts it has not been measured and could not have been by those tests, and keeps
the fact that every mechanical shortcut came back empty.

**The operator's assertion gets registered, not softened and not upgraded.** He judges from
experience that the information advantage is real and converts. That is admissible and the taxonomy
already has the slot: ASSERTED, in his name, stated plainly. **It does not acquire a percentage.**
The sentence "a very high probability of being profitable" is not written, because a reader three
losing days in would use it as the reason to size up, and it would be the only sentence in either
manual that let him.

**Small pointers, not rewrites.** Part 9.3 measures drawdown from the highest the account has been,
which is right for a trailing limit and wrong for a static one. Part 9.4 presents a daily limit as a
discipline choice, and on a prop account the firm already set one that stops protecting you below the
crossover. Both get a cross-reference. Neither gets restructured.

---

## Open, and carried rather than blocking

**The daily limit's baseline needs confirming against the live dashboard.** Sources conflict on
whether FundingPips anchors the daily limit to the higher of opening balance or opening equity, or
whether it tracks peak equity through the session. If it tracks the peak, giving back profit can
breach the account, which is a materially different rule. The operator can settle it in one look.
The manual is written so this is a step the reader performs, which is better content anyway and
generalises to the futures firms later.

**Which FundingPips plan. ANSWERED 2026-08-07: it is 2-Step Pro.** Pro is 3 percent daily and 6
percent maximum, static, with a 6 then 6 percent target and no time limit. For contrast, 2-Step
Standard is 5 and 10 with an 8 then 5 percent target. Zero is trailing, which would invert the risk
ramp. **Every number above assumes 2-Step Standard and is therefore superseded.** The consistency
rule this plan recorded for Pro, at 45 percent, did not survive: three sources now give three
answers and RM-015 carries the conflict.

**Prohibited strategies. RULED 2026-08-07.** FundingPips names HFT, arbitrage, tick scalping and
toxic order flow. The operator read the list and judged that none of it touches a method whose
horizon is 30 minutes to several hours. The manual records that as his judgement rather than as a
reading of his contract. See RM-032 and chapter 11 section 11.9.

---

## Verification

- Every number in a chapter traces to an executed calculation, a registered claim, or a labelled
  external source. No number is reasoned.
- ~~`ste_check.py` clean on new chapters. This is open work and STE binds.~~ **Void 2026-08-09.**
  ASD-STE100 was retired and the checker is deleted. Nothing is measured against it.
- No em dash and no en dash. That ban stands, and it is older than the retired standard. **The
  semicolon ban went with the standard on 2026-08-09**, so a semicolon is allowed. Check dashes with
  the byte-escape form, because the literal form silently reports a false pass.
- Cross-references resolve, both directions, including into the trader manual.
- The propagation check the trader manual needed late: when a number changes, every chapter carrying
  it changes in the same commit. The register is the index for that.
