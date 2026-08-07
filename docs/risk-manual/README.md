# BookSmart Risk Manual

How to stay in the market long enough to find out whether you can win in it. Written for a trader,
not a developer: **nothing in it requires you to look at code.**

**Written for a prop account.** Gold CFDs on a **FundingPips 2-Step Pro** evaluation now, futures
minis and micros later. The account terms are in chapter 01 and you must check yours against them
before you use any number here.

**Status:** first draft, 2026-08-07. Rebuilt the same day for 2-Step Pro, after the operator
confirmed the plan. An earlier draft priced 2-Step Standard at 5 and 10.

---

> ### Read this before anything else
>
> **The trader manual cannot tell you that any setup in it makes money. This manual does not fix
> that.** It has a different job.
>
> Your account has two barriers. One resets every day and one never moves. Cross either and there is
> no next trade, whatever your analysis was worth. **This manual is about the distance between you
> and those two lines.** It is also about one fact the firm does not advertise. Its own daily limit
> stops protecting you after a single bad day.
>
> What it can give you that the trader manual could not: **a number.** Part 9 of the trader manual
> twice refuses to say what fraction to risk, because that depends on circumstances it does not
> know. A prop account supplies exactly those circumstances. Once the two limits and the target are
> known, the fraction stops being a matter of taste and becomes arithmetic.
>
> **The answer is one thirtieth of the distance between you and the line that never moves, and never
> more than one five-hundredth of your equity.** On a fresh account both halves give **0.200
> percent**, which is $50 on a $25,000 account. The cap divisor is thirty divided by your maximum
> loss fraction, so it reads your own plan rather than a number somebody picked. Chapter 04 derives
> it and tests it two other ways.
>
> **Your fraction never rises above that.** It falls as you lose, on its own, with no decision from
> you. Chapter 07 shows why the ramp only ramps downward.
>
> Three trades a day is your day. Below your starting balance it costs **a tenth of your headroom**,
> and at or above it **0.60 percent of equity**. The firm will let you lose three.

---

## The manual

| Ch | Title | What it answers |
|---|---|---|
| 00 | How to read this manual | The nine labels, including the one that is a stop sign |
| 01 | The two barriers | What the account really is. Why the daily limit is not a survival limit |
| 02 | One unit for every vehicle | R. Why a gold CFD lot and a gold futures contract are the same thing |
| 03 | The stop is a measurement, not a preference | Where the stop goes, and why a fixed pip stop drifts |
| 04 | **Position size** | The fraction, computed three ways. **The most important chapter here** |
| 05 | The daily stop that actually binds | Three trades, and when you commit them |
| 06 | Losing runs, and what is normal | How long a bad run gets before it means anything |
| 07 | The risk ramp | A static floor makes profit a permanent cushion. What it does and does not buy |
| 08 | Emotional risk | The desk rules, and the arithmetic that closes a day |
| 09 | Operational risk | What breaks, and what it costs on an equity-triggered account |
| 10 | The desk protocol | Before, during, after. The log |
| 11 | Evaluation, funded, paid | The campaign, and honest base rates |

## If you read nothing else

| | Why |
|---|---|
| **Chapter 04** | Headroom over thirty, 0.200 percent at the start. And the reason a rule anchored on the daily limit bets more at a more generous firm |
| **Chapter 01** | Your account is checked on **equity, on touch**. A trade that wins can still end the account |
| **Chapter 05** | Below 3.09 percent down, obeying the firm's daily limit exactly can still lose you the account |

---

## What this manual establishes

**Measured here, new:**

- **A winning trade barely touches its stop, until it does.** Median adverse excursion 0.28 of the
  stop, but p90 is 0.72 and p95 is 0.87. A stop tightened by a quarter converts about one winner in
  ten into a loser (RM-001).
- **A losing trade costs more than one stop.** Price trades past the stop by a median of 0.08 of the
  stop distance and a p95 of 0.45 to 0.70. Gold's worst was **3.05 stops beyond** (RM-002). This is
  the correct number for an equity-triggered limit, and an upper bound on slippage, which C-057
  records as permanently unmeasurable from fills.
- **The short side reproduces both**, which matters because the sample period fell 22.6 percent and
  flatters short results everywhere else (RM-003).

**Arithmetic, so you can check it:**

- **The firm's daily limit stops protecting you 3.09 percent down.** On any account where the
  maximum loss is twice the daily loss, that is always about one maximally bad day (RM-007).
- **On such an account the two crossovers are one point.** The balance where the firm's limit turns
  lethal is the balance where the rule halves your size, by identity. Both FundingPips plans have
  that shape. Chapter 01 gives the proof and a counter-example.
- **"Risk half the daily limit" bets more at a more generous firm**: 1.5 percent at a 3 percent
  limit, 2.5 percent at 5 percent, 4 percent at 8 percent (RM-008).
- **A day is mathematically unrecoverable after about the second loss** under the step-down ladder in
  the operator's original rule: 3.6 winning trades to reach flat, then 8.4, then 18.0 (RM-009). This
  manual does not carry that ladder forward. Chapter 05 says what replaces it.
- **At 0.20 percent, 31 consecutive losses reach the floor**, and an ordinary bad run of six costs
  1.19 percent (RM-024). The account does not die by attrition at this size. **That count of 31 did
  not change when the plan did**, because the rule and the floor shrink together.
- **The ramp and the step down are the same formula, and the ramp only runs downward.** Headroom
  over thirty caps at one five-hundredth of equity, and that cap binds at **exactly the starting
  balance**, by identity rather than by choice. Run the same formula downward and R halves to 0.100
  percent at the 3.09 percent crossover, which is the step down the manual prescribes (RM-027).
- **Under the rule the account cannot reach the floor by losing.** Each full-loss day costs a tenth
  of remaining headroom, so the drawdown decays and never arrives. Fourteen maximally bad days in a
  row leave 4.63 percent down. **One trade needs a 15-stop draw to spend the firm's whole day**, at
  every balance, against a measured p95 of 1.49.
- **A fixed pip stop is a floating risk decision.** The same 120-pip gold stop was 47 percent of a
  typical bar in March and 119 percent in July (RM-011).

**Simulated, which is a stop sign and not support:**

- **The simulation raises no objection to 0.200 percent and it does not choose it** (RM-004). The
  arithmetic chooses the number. The simulation holds a veto and does not use it. On Pro terms
  0.200 scores 57.5 in the worst 200-day column and 84.3 over 1000 days.
- **One honest exception.** Over 200 days, 0.25 percent scores seven points better than the rule.
  The plan sets no deadline, so that column models a pressure you do not have. Chapter 00's ratchet
  rule bars the move in any case. Chapter 04 section 4.6 prints the table rather than hiding it.
- **A check on equity rather than on closed trades costs 0.5 points at 0.20 percent risk and 27.6
  points at 1.00 percent** (RM-005). Small size is nearly immune to it. Large size is not, and
  **halving the distance to the floor multiplied that penalty by about ten**.
- Too small fails by running out of days, too large fails by breach, and the two failures do not
  cost the same (RM-006).
- **The deadline never argues for a larger size on a plan that has one** (RM-019). Given unlimited
  time the model prefers 0.10 percent, which the broker's minimum lot makes unreachable anyway.

---

## What this manual does not do

- **It does not give you an edge, and it cannot.** Applied to a method that loses money, risk
  management only makes it lose more slowly. Applied to one that wins, it is what keeps you here
  until the winning shows up. **That is the whole of what it does, and it is the part that decides
  everything.** The register holds the operator's own advantage as RM-018, without a number, and
  chapter 00 says why it may never acquire one.
- **It does not know your firm's prohibited-strategy list.** A firm can close an account for how you
  traded rather than for how much you lost. Chapter 11 section 11.9 turns that into a question to
  ask. It also records the operator's ruling that no item on the generic list touches a method of
  this type.
- **It does not settle the consistency cap.** Three sources give three answers for 2-Step Pro.
  Chapter 11 section 11.6 prints all three and tells you which one your own dashboard decides.
- **It does not measure overnight.** Every excursion figure is regular hours. C-060 measured a much
  thinner book overnight on ES, so gold overshoot is very likely worse. Nobody measured that.
- **It does not measure slippage.** Nothing can, here. See C-057.
- **It cannot tell you your win rate.** That is why chapter 04 sweeps it instead of assuming it.
- **It is not investment advice**, and nobody involved is licensed to give any.

---

## Behind the manual

| | |
|---|---|
| [`claims-register.md`](claims-register.md) | **The gate.** Every claim, its evidence class, its source and its limits |
| [`findings/`](findings/) | The three measurements and the queries that produced them |
| [`findings/harness/`](findings/harness/) | `mae.sql` and `sizing_sim.py`, both re-runnable |
| [`sources/`](sources/) | Outside material, and how far each can be trusted |
| [`PLAN.md`](PLAN.md) | Why the manual is shaped this way |

**This manual sits next to the trader manual and does not repeat it.**

Part 9 owns per-trade risk. It covers where the stop goes, why it does not move, and the four
questions before the order. Part 11 owns psychology. It covers run lengths, tilt, and what to do
after a loss. **This manual owns the account.** Where it needs a fact from either, it links to that
fact rather than restating it.
