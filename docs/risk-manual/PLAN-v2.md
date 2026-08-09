# Risk manual v2: structure, contract and rule

**Opened 2026-08-08** on the operator's review of v1. This document supersedes `PLAN.md`, which
stays in place as the v1 design record. The twelve v1 chapters now sit in `chapters/archive-v1/`
so that the two versions can be read side by side.

---

## 1. Why v2 exists

The operator read v1 and gave four findings. Each one drives part of the structure below.

**The tone over-simplifies and ends up confusing.** The trader manual's tone is the target. The risk
manual needs more definitions and more explanation than the trader manual, not less, because its
subject is unfamiliar to a trader who has only ever traded his own money.

**The concepts are not clearly explained.** v1 stated rules and moved on. It rarely built the idea
that made a rule necessary before it gave the rule.

**The prop firm material must become its own section**, because it is the part that changes every
time a firm is added or a firm changes its terms.

**The sizing rule was wrong.** A fraction that puts about a twentieth of a lot on a $25,000 account
cannot reach a profit target in a working number of trades. The operator set the size himself.

A fifth finding came out of the work that followed. **v1's central objection to a large size was an
artefact of its own model.** Section 6 gives the measurement.

**The cause of the tone was found and it was mechanical.** v1 was written to ASD-STE100 with a hard
25-word sentence cap and the full grammar whitelist. Measured against the trader manual, which the
operator approves, v1 broke the active-voice rule at one seventy-third the rate and the tense
whitelist at one thirty-seventh. The cap did not shorten the average sentence, which differs by only
three words. It removed the tail, so every thought that needed a qualifier became two assertions and
the reasoning that joined them was lost. The standard was amended on 2026-08-08 into two registers,
and retired outright on 2026-08-09. v2 is written to no standard at all, and it carries no sentence
limit.

---

## 2. What v2 keeps

**The evidence labels.** *Measured*, *convention*, *mechanism*, *not measured and it matters*, and
the risk manual's own fifth label, *simulated*. These are fixed vocabulary and no rewrite touches
them.

**The rule that a reasoned claim never carries a number.** If an argument in this manual has a
figure attached and no measurement behind it, somebody invented the figure.

**The ratchet rule, restated.** v1 wrote it as "a simulated number may never justify a larger size
than you already take". v2 restates it as follows, on the operator's ruling of 2026-08-08:

> **The size comes from the account terms. The simulation holds a veto and nothing else.** It can
> tell you a size will not survive. It can never be the reason a size grows.

The restatement is needed because v2's size is six times v1's and it comes from the operator, not
from a table. Under the old wording the sizing chapter could not cite its own simulation at all.

**The findings folder and the claims register.** Both are shared with v1 rather than duplicated. A
v1 chapter and a v2 chapter that cite the same measurement cite the same document.

**Everything already measured.** The adverse excursion study, the barriers arithmetic and the
contract identities all carry forward unchanged.

---

## 3. The structure

Three parts. The split exists so that a firm change or a vehicle change touches one file.

### Part A. The method

**No firm numbers, no money, no lot sizes.** Part A is written entirely in comparative values:
fractions, percentages, decimals and multiples. This is not a style choice. The trading vehicle
changes and the firm changes, and every rule below survives both only because it never names either.

**Section 1. What you are up against.**

| chapter | title | new |
|---|---|---|
| 0 | How to read this manual | rewritten |
| 1 | The words this manual uses | **new** |
| 2 | The two barriers | from v1 chapter 1 |
| 3 | One unit, every vehicle | from v1 chapter 2 |
| 4 | The stop is a measurement | from v1 chapter 3 |
| 5 | What the account actually watches | **new** |

**Section 2. The rule.**

| chapter | title | new |
|---|---|---|
| 6 | The size of one position | rebuilt on the new rule |
| 7 | The size of one day | from v1 chapter 5 |
| 8 | Two positions at once | **new** |
| 9 | Getting out before the stop | **new** |

**Section 3. Living with it.**

| chapter | title | new |
|---|---|---|
| 10 | Losing runs and what is normal | from v1 chapter 6 |
| 11 | The risk ramp | from v1 chapter 7 |
| 12 | The three stages of an account | method half of v1 chapter 11 |
| 13 | Emotional risk | from v1 chapter 8 |
| 14 | Operational risk | from v1 chapter 9 |
| 15 | The desk protocol | from v1 chapter 10 |

**Chapter 1 exists because of the operator's second finding.** Ten or twelve words carry the whole
manual and v1 assumed them. Defining them once, properly, is what lets every later chapter stop
apologising for its vocabulary.

**Chapter 5 exists because it is the foundation of everything after it.** The firm reads equity,
including floating profit and loss, on touch, at any instant. v1 buried that inside the sizing
chapter, which is why the sizing chapter was hard to follow. Chapter 5 also builds the idea the rest
of the manual runs on, which is **stops of absorption**.

**Chapter 8 exists because v1 declared concurrency out of scope** and the operator trades that way
when a second opportunity appears. It is the single most expensive choice in the whole rule and it
had no chapter.

**Chapter 9 exists at the operator's request.** A position that has clearly failed does not have to
be carried to the stop.

**Chapter 15 is the one chapter that only instructs.** Short and imperative, because a reader
follows it under pressure. There is no word cap on it any more; that came from the retired standard.
Everything else in Part A argues.

### Part B. The vehicles and the firms

**Every number lives here.** Adding a firm adds a chapter and touches nothing in Part A.

- **B1. The vehicles you trade.** XAUUSD, NAS100 and US500 as contracts for difference. Gold,
  Nasdaq and S&P futures, full size and micro, for the futures firms that come later. Contract
  size, minimum lot, tick value and spread. This chapter turns a fraction of the daily limit into a
  position size on the instrument in front of the reader, which is the one thing Part A refuses to
  do.
- **B2. How to read a firm's rule sheet.** Vehicle-neutral and firm-neutral. Which questions decide
  the sizing, and the traps. This is what makes adding firm number three cheap.
- **B3. FundingPips 2-Step Pro.** The plan the operator starts on. Part A's fractions become
  percentages, dollars and lots. One worked day and one worked evaluation, in real money.
- **B4 onward.** One chapter per firm.

### Part C. Reference

The glossary, the claims register and the findings folder.

---

## 4. The writing contract

**Register.** There is no standard and there are no counters. ASD-STE100 was retired on 2026-08-09.
The test is that a sentence sounds natural to a fluent reader and lands in one pass for a
third-language one. Chapter 15 and the checklists inside other chapters are still short and
imperative, because a reader follows those under pressure; that is a matter of judgement now rather
than a word count.

**Build the idea before the rule.** Every chapter that gives an instruction first builds the thing
that makes the instruction necessary. This is the direct fix for the second finding.

**Define on first use, and define properly.** A term of art gets a sentence of definition and an
example the first time it appears, even when chapter 1 already defined it. A reader who opens the
manual at chapter 8 is not sent backwards.

**No firm numbers in Part A.** No dollar amount, no lot size, no firm constant. Market measurements
stay, because they describe the market rather than the account: excursion in units of the stop,
noise floors as multiples, run lengths as counts.

**Cross-references name the chapter.** Write "Chapter 5 (What the account actually watches)". Never
a bare number and never a code. Claim identifiers such as RM-027 stay inside the "what is
established" block at the foot of a chapter and never appear in the body.

**Never refer to anything findable only in the code.** No file path, no function name, no
environment variable. This rule is stricter than the technical standard and outranks it.

**All three products, every time.** The research covers ES, NQ and gold. A table that reports one of
them reports all three. Gold carries 751 losing trades and the two index products carry 215 and 219,
so gold is the figure and the other two are direction.

**A reasoned claim never carries a number.** Unchanged from v1.

**Simplify the sentence, never the claim.** A hedge that reports real uncertainty is content.

---

## 5. The rule

**Stated in fractions, which is how Part A carries it.**

> **The first position of the day risks two fifths of the daily loss limit.**
>
> **Every position after that risks 70 percent of the headroom left today.**
>
> **No position ever risks more than one fifth of the distance to the floor.**
>
> **Headroom left today is the daily loss limit, minus every closed loss at its real size, minus
> every open position at its stop.**
>
> **Three trades a day. Taken, not lost.**

**Why the divisor is a divisor and not a fraction of money.** The number under the daily limit is
how many stop distances the position can travel against you before the day is gone. That is the
concept chapter 5 builds and chapter 6 spends.

**CORRECTED 2026-08-08. A different clause binds on each of the three trades**, and the first
version of this plan described only two of them. On a plan where the maximum loss limit is twice the
daily one, a fifth of the distance to the floor and two fifths of the daily limit are the **same
number** at the starting balance. So the floor term does not wait for a drawdown. It binds from the
second trade of day one and it decides the size there.

| trade | size, times the daily limit | stops of absorption | what binds |
|---|---|---|---|
| 1 | 0.400 | 2.50 | the opener and the floor, tied |
| 2 | 0.320 | 1.88 | **the floor** |
| 3 | 0.196 | 1.43 | 70 percent of what is left |

**What a three-loss day costs.** 91.60 percent of the daily limit at a fresh account. Without the
floor term the same day costs 94.60 percent, which is the figure this plan first carried. The decay
is what keeps it inside the line, and the floor term is what makes the size shrink as the account
approaches the floor.

**The table above is the regime at and below the starting balance.** The floor term stops deciding
trade two at **1.0162 times the initial balance**. Above that, trade two is 0.420 of the limit at
1.43 stops rather than 0.320 at 1.88, and a three-loss day costs 94.60 percent. The phase target is
6 percent, so the reader crosses the threshold early. **Chapter 6 must print both regimes**, and
chapter 2 now scopes its preview of the floor term the same way.

**The operator's own reasoning on the reserve, recorded because it was contested.** An open position
is reserved at its stop rather than at its measured trough, because the operator treats an open
position as a full loss already accepted. The counter-argument is that the account breaches on the
trough and not on the loss, so the reserve understates what the position can cost. The operator
heard the measurement and kept the reserve at the stop. Chapter 8 prints the price.

---

## 6. The evidence position, and what changed

**v1's headline objection to a large size does not survive.** v1's simulation ran a **constant**
fraction and listed that as its own largest limit, in these words: no table in it scores the rule the
reader is given. Running the actual decaying rule changes the answer. On gold, at a 60 percent win
rate and a 2R payoff:

| what is modelled | pass, both phases | breach, one phase |
|---|---|---|
| a flat fraction, no decay | 77.5% | 11.7% |
| the rule above | **95.2%** | **2.4%** |

The decay is worth eighteen points of pass probability and it divides the breach rate by five. v1
scored the rule it did not give.

**What is genuinely new evidence in v2.**

- The **stops of absorption** table: what fraction of losing trades on each product travels far
  enough to end the day at a given divisor.
- The **win rate by payoff grid**, run on the real rule, on all three products.
- The **concurrency pricing**: what a second open position costs, independent and correlated.

Both new findings need writing up before chapters 6 and 8 can be written. That is the first work
item, not the chapters.

**What stays uncertain, and the manual says so.** Nobody measured the win rate or the payoff on this
system. The 60 percent and the 2R are the operator's targets from experience, not measurements. Every
grid keeps a 40 percent and a 50 percent column for that reason, so the reader can price being
wrong. The advantage the operator trades on carries no number, here or anywhere.

---

## 7. Decision log

Every entry is an operator ruling made during the v2 conversation on 2026-08-08.

| # | decision | note |
|---|---|---|
| D1 | Size is set by the operator, not by the simulation | The ratchet rule is restated in section 2 |
| D2 | The opener risks two fifths of the daily limit | Gives 1.20 percent on the 2-Step Pro plan |
| D3 | Keep a floor term in the rule | One fifth of the distance to the floor |
| D4 | One fraction, 70 percent, for closed and open alike | The earlier 50 percent form is withdrawn |
| D5 | An open position reserves at its stop, not at its trough | Operator's reasoning in section 5 |
| D6 | Close a position before opening another, where possible | Concurrency is a named exception with a printed price |
| D7 | Target payoff is 2R, and the grid sweeps around it | 1.5R and 2.5R either side |
| D8 | Target win rate is 60 to 70 percent | 40 and 50 stay in as the cost-of-being-wrong columns |
| D9 | Part A carries no firm numbers and no money | Market measurements stay |
| D10 | The prop firm material becomes Part B | One chapter per firm |
| D11 | Cross-references name the chapter, never a code | "Chapter 5 (What the account actually watches)" |
| D12 | v1 is archived rather than replaced | `chapters/archive-v1/`, shared findings and register |
| D13 | Early exits and the move to breakeven get a chapter | Chapter 9 |
| D14 | Every table reports all three products | Gold is the figure, ES and NQ are direction |
| D15 | The trading vehicle is contracts for difference first | Futures later, and Part B carries both |
| D16 | Headroom left today includes closed wins | Taken by the author on 2026-08-08, and owed to the operator |

**D16 is the one entry here that the operator did not rule, and it is flagged rather than buried.**
His fourth sentence lists what takes headroom away and says nothing about a win. The manual reads
headroom as the distance from current equity down to the level that closes the day, so a closed win
widens it. The reason is that this is what the firm enforces: the daily line is a level, and the
room above it is equity minus that level. **The harness already used this reading and the alternative
was never scored.** The alternative, which is that a win adds nothing, gives a third winning trade of
0.700 of the limit rather than 0.784 and a winning day worth 1.66 phase targets rather than 1.744.
**It is the smaller of the two and therefore the safer of the two.**

**Reversing D16 costs more than the first version of this note claimed.** It changes section 6.8 of
chapter 6 and section 7.6 of chapter 7, and it also moves the pass grid in section 6.7 and the decay
controls in section 6.3, because a day with a win followed by another trade is the normal case at a
60 percent win rate. Measured on the reference cell the movement is under a quarter of a point and
inside the resolution of the model, which is why it was first read as nothing. **In the harness it is
not one line either**, because equity and headroom stop being the same quantity and the day needs a
separate closed-loss accumulator.

**One condition sits under D16 and nobody has verified it.** The crediting reading works because the
daily limit is measured from the balance the day opened on. If a firm measures it from the highest
equity of the day, a closed win widens nothing and section 6.8 collapses. Chapter 2 lists both shapes
and says nobody has checked which one the operator's plan uses.

**One consequence of D4 that the operator should see in print, and it has two regimes.** Because 70
percent of the headroom left after a full first loss is slightly more than two fifths of the daily
limit, the second trade of a losing day is slightly **larger** than the first on the first two
clauses alone. This follows from the operator's own worked example, where a $1,200 opener against a
$3,000 limit is followed by a $1,260 second position.

**D3's floor term reverses that below a threshold, and the threshold has a portable form.** The
balance form, 1.0162 times the initial balance, is a function of the size of the daily limit and not
of the ratio between the two limits, so it is a firm constant and D9 forbids it in Part A. **The
portable form is the distance to the floor counted in daily limits.** On that scale the handover is
exactly 2.5, a plan whose total limit is twice its daily one starts a fresh account at exactly 2.0,
and no firm constant appears anywhere.

- **At a distance of 2.0** the second trade is 0.320 of the limit rather than 0.420, smaller than the
  opener. The day runs 0.400, 0.320, 0.196.
- **Above a distance of 2.5** the worked example stands. The day runs 0.400, 0.420, 0.126.
- **Below a distance of 2.0** the floor term caps the opener as well, so all three trades shrink
  together and each is four fifths of the one before. The opener is the distance divided by five. The
  day runs 0.300, 0.240, 0.192 at a distance of 1.5, and 0.100, 0.080, 0.064 at 0.5.

**Chapter 6 prints all three regimes in one table on the distance scale**, because a reader in
drawdown who takes the fresh-account figure would take many times what the rule permits him.

---

## 8. Build order

1. Archive v1 and write this plan. **Done.**
2. Fold the rule into the sizing harness. Run all three products, the win rate by payoff grid, and
   the decay controls. Add the concurrency script. **Done.**
3. Write the two findings documents and add the new claims to the register. **Done.**
4. Part A section 1, chapters 0 to 5. **Done.**
5. Part A section 2, chapters 6 to 9. Blocked on step 3. **Done.**
6. Part A section 3, chapters 10 to 15. **Done.** The ramp control was added to the harness during
   this step, because chapter 11 needed the floor clause priced across a campaign and only the
   within-day decay had been priced. Section 3b of the sizing findings document holds it.
7. Part B, Part C and the front page. **The front page is still the v1 one** and it still carries v1
   chapter numbers and the v1 rule, so it is wrong for a reader until this step runs.

**The review gate is unchanged.** Doctrine-bearing chapters get an adversarial review in fresh
context, and the whole manual gets a final pass before it is called finished.
