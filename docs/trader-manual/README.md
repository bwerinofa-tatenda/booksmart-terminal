# BookSmart Trader Manual

How to read the market and trade it with BookSmart. Written for a trader, not a developer: *nothing
in it requires you to look at code.*

*Target horizon: trades lasting 30 minutes to several hours.* Shorter timeframes appear throughout,
because they are where you *see* things. They are not where you decide. The rule the whole manual
follows: **describe at the timeframe where the thing happens, decide at the timeframe where the
trade lives.**

*Status:* third draft, 2026-08-18. All thirteen chapters are written, the voice sweep is complete,
and the chapter openings, the epigraphs, the glossary, the drill sheet and the epigraph notes are
all in place. What remains is everything under *What is missing*.

---

> ### Read this before anything else
>
> **The advantage this project was built for is not written down in this manual, and this manual
> cannot show it to you.**
>
> BookSmart exists because its data, analytics and algorithms put information in front of you that
> most traders do not have. *That is asserted from screen time rather than measured, and the same
> assertion says plainly that it is not the kind of thing you can measure out of history and
> declare.* So no number is attached to it here, and none may be. It is registered as *asserted*,
> awaiting measurement (C-109).
>
> What this manual holds is the part that can be written down and checked. A random entry on the
> long side, with the stop where this manual says it belongs, wins about *42%* of the time, and a
> short in the same race wins *54 to 56%*. Breakeven at a 1R target is *50%*. So the bar this
> manual measures against is what a coin flip would have achieved on the same product, on the same
> day, taking the same side, and every setup in here has to beat its own side's bar by a clear
> margin and by enough to also cover costs. **None of them has yet been shown to.** Saying so is
> what makes everything else in here worth trusting.
>
> The rest is worth having: *measured movement* (when each product actually moves, which reversed
> the first draft's advice), *measured risk geometry* (how small a stop has to be before it is
> only noise, which is smaller than most traders think), markers explained in context rather
> than as definitions, and a list of things that measurement killed: which stops you taking
> trades you would otherwise have taken.
>
> So the job of these two manuals is a narrow one, and it is the job that decides everything.
> Keep you in the market long enough for the advantage to show itself, and stop you spending the
> account on trades that measurement has already ruled out. This manual owns the trade. The
> [risk manual](../risk-manual/README.md) owns the account.
>
> **Where this manual and the market disagree, the market is right.**

---

## The manual

The manual runs in three parts. Part A teaches you to read a market you aren't yet trading. Part B
turns a reading into a position and then out of it again. Part C is about the two things that decide
whether any of it survives contact with a real account: the machine, and you.

### Part A. Reading the market

| Chapter | Title | What it answers |
|---|---|---|
| 0 | [How to read this manual](chapters/00-how-to-read-this-manual.md) | What is measured, what is convention, what is missing |
| 1 | [How price moves](chapters/01-how-price-moves.md) | Demand, supply, equilibrium. Why "more buyers than sellers" is wrong |
| 2 | [Reading the state of the market](chapters/02-reading-the-state-of-the-market.md) | Balance, trend, transition: and the eleven observations that reverse meaning between them |
| 3 | [Where you are in the day](chapters/03-where-you-are-in-the-day.md) | When each product actually moves. **Opportunity is range, not volume** |
| 4 | [Where you are in the week](chapters/04-where-you-are-in-the-week.md) | The shape of the week, weeks with a day missing, month and quarter end. **The weakest evidence in Part A, and it says so** |
| 5 | [Who is in the market and how they are positioned](chapters/05-who-is-in-the-market.md) | Positioning, dealer hedging, and why the same marker flips |
| 6 | [The markers, and what they mean when](chapters/06-markers-and-what-they-mean-when.md) | Eleven markers, five questions each, including when each means nothing |

### Part B. Trading it

| Chapter | Title | What it answers |
|---|---|---|
| 7 | [Building a trade idea](chapters/07-building-a-trade-idea.md) | Context → positioning → confirmation, as one framework among several |
| 8 | [Worked scenarios](chapters/08-worked-scenarios.md) | Eleven complete situations, start to finish |
| 9 | [Getting in, managing, getting out](chapters/09-getting-in-managing-getting-out.md) | Stops, targets, scaling, time exits: the most measured chapter |
| 10 | [Risk and survival](chapters/10-risk-and-survival.md) | Size, loss limits, and what to do when the data fails |

### Part C. Yourself and your tools

| Chapter | Title | What it answers |
|---|---|---|
| 11 | [Working with machine information](chapters/11-working-with-machine-information.md) | Order of use, and when to distrust every screen |
| 12 | [Trading psychology](chapters/12-trading-psychology.md) | One mechanism behind fear and greed, what to do after a loss and after a win, and when the problem is not psychology at all |

### Alongside the chapters

| | |
|---|---|
| [`glossary.md`](glossary.md) | Every word this manual holds to a fixed meaning, alphabetically, each one naming the chapter and section that own it |
| [`practice.md`](practice.md) | The drill sheet. Five markers, the reading log, the drills, the weekly review and five progression ladders, each one naming the section it came from |
| [`epigraph-notes.md`](epigraph-notes.md) | Optional. Why each chapter opens with the quotation it does, pointing forward and giving nothing away |

## If you read nothing else

| | Why |
|---|---|
| **[chapter 9](chapters/09-getting-in-managing-getting-out.md)** | The stop floors, and the measured fact that the typical entry never reaches 1R at all. **A stop may also arrive that you did not choose, carrying no marker that it is a placeholder.** |
| **[chapter 10](chapters/10-risk-and-survival.md)** | Position size is the decision. **Your data will fail, and a failed feed looks exactly like a quiet market.** |
| **[chapter 3](chapters/03-where-you-are-in-the-day.md)** | The killzone boxes on your chart are not measured windows and have been removed. This replaces them, per product. |
| **[The risk manual](../risk-manual/README.md)** | Chapter 10 twice refuses to give you a fraction, because it does not know your account. If you trade a prop account, that manual does know it and answers. |

---

## What measurement settled

*Measured and usable: none of these is a directional edge:*

- *The shape of each product's day, in range rather than volume.* Gold's 21:00 ET hour is the
  second-best of its day. ES moves about as far at 20:00 ET as at 14:00 ET on one-sixth the volume.
  This reversed the first draft's advice to stay away overnight (chapter 3, C-054).
- *The noise floor, at the timeframe the trade lives on.* Median 30-minute range: ES 15.50, GC
  11.60, NQ 100.25, each good to about ±15%. A stop inside that is a coin flip on noise (chapter 9,
  C-053). Rebuilt 2026-08-05 on front-month data. The earlier figures were not refuted, only
  printed to a precision 31 trading days cannot support.
- *What a random entry achieves.* 42% at 1R on the long side, resolved by which barrier price
  touched first. A short in the same race wins 54 to 56%, so there is no single global figure: the
  bar is what a coin flip achieved on the same product, on the same day, taking the same side
  (chapter 9, C-090, C-093).
- *Gold reacts to the 08:30 ET releases and the index products barely do.* On movement, which is
  what you're paid from, gold's 08:30 quarter hour runs 1.47× a normal bar against ES at 1.23×. On
  volume the gap looks far wider, 1.93× against 0.68×, and the earlier version of this line quoted
  only that (chapter 3, C-034). Rebuilt 2026-08-05 on front-month data, which barely moved it.
- *Every product has a settlement minute, and it is the biggest minute of its day.* ES and NQ at
  15:59 to 16:00 ET, gold at 13:29 to 13:30. ES trades 63× a normal minute there and travels only
  5.2×, so it's size without opportunity, and it's where a resting stop is most exposed for reasons
  unrelated to your idea (chapter 3, C-085).

- *What crossing the spread costs, by hour.* ES is one tick nearly always, day or night: but the
  size waiting at the best price falls from about 44 contracts to about 9 overnight. **NQ is never a
  one-tick market.** So the constraint on trading the quiet hours is your position size, not the
  spread (chapter 3, C-060).
- *Two exit rules are worth the same.* Half off at 1R with a runner differs from all out at 1R by
  0.006R: less than half the cost of crossing the ES spread (chapter 9, C-059).

*Measured and not established*: tested, and the result does not support trading on it:

- The value-area edge fade. GC 57.5%, ES 53.9%, NQ 51.7%, *every interval covers 50%*, and the
  placement grid returned 1 survivor against 2.81 expected by chance. Chapter 2.4 says what a value
  area is, and how much of one is a choice about how you draw it.
- The 10-minute delta thrust. NQ 43.9, ES 45.5, GC 46.9%, *below 50 on all three.* Kept as a
  caution.
- *The one encouraging result: outside regular hours, typical three-hour travel exceeds the stop
  that session requires (1.29R / 1.06R / 1.18R). Inside them it roughly matches it (0.98 / 0.93 /
  0.99).* Still not established, and *provisional as of 2026-08-05*: these put the rebuilt stop
  floors underneath excursions that have not themselves been rebuilt. The gap of 0.13R to 0.31R is
  the durable part, and it *survived its first real challenge*, since crossing the spread
  overnight costs at worst about a tenth of the advantage (C-056, C-060).

*Tested and found nothing*: which is different from killed, and the difference matters:

- *Absorption and sweeps, faded, against a matched random entry.* Gold came out about 3 points
  above baseline against an honest error band of about 10. **This is not evidence they fail.** 347
  gold events came from *23 trading days*, arriving in bursts minutes apart, and a five-point
  effect would be invisible. Pre-registered before the query ran (C-058).
- *Whether the overnight move predicts the New York session.* All three products inside their
  bands once the period's drift is accounted for (C-061).

*Killed by measurement:*

- "London does 40 to 45% of daily volume": it's 9.7% on ES. An FX convention applied to index futures.
- "Friday runs 60 to 80% of Wednesday's ATR": it's 92% on ES.
- "Plan your highest-conviction trades around NY2". NY2 measures 0.37× on ES.
- "The overnight hours are dead time": this manual's own first draft, overturned by measuring range
  instead of volume.

*Refused rather than rounded up:*

- The open-as-a-trap hypothesis. ES 58.4%, NQ 55.7%, both intervals include 50%.
- Weekday volume: the contradicting measurement is as confounded as the claim it contradicts.

---

## What is missing, stated plainly

- *Slippage, permanently.* No record of actual fills exists, so what your order costs beyond the
  first contract can't be worked out backwards at any effort. Quoted spread stands in as a floor.
  Every number here is gross of cost (C-057).
- *Whether any setup here beats the baseline.* One candidate has been tested and didn't establish
  anything. **The manual still cannot tell you that any setup in it makes money.**
- *Enough independent days to test the markers properly.* About 200 are needed, and 23 exist.
- *A screen-by-screen tour of the terminal*, which needs the live interface.
- *Whether a take-profit target should be structural or a multiple.* No target in this manual has
  ever been measured against a specific setup.
- *Parts of the process this manual is drawn from* that have not yet been written down.

---

## Behind the manual

| | |
|---|---|
| [`claims-register.md`](claims-register.md) | **The gate.** 119 claims, each with evidence class, source and cost. Nothing enters a chapter without one |
| [`findings/`](findings/) | The measurements, including the queries that produced them |
| [`reviews/`](reviews/) | Adversarial reviews, run in fresh context by reviewers who did not write the chapters |
| [`PLAN-v3.md`](PLAN-v3.md) | **The current design authority.** What the third draft changes, in nine phases, and what stays frozen |
| [`PLAN-v2-restructure.md`](PLAN-v2-restructure.md) | Why the manual is shaped this way. Its writing contract and research strategy are still in force |
| [`STRUCTURE.md`](STRUCTURE.md) | First-draft structural decisions, written in the first draft's numbering. Superseded |
| [`RESUME-STATE.md`](RESUME-STATE.md) | What is done, what is next, what is blocked |
| [`chapters/archive-v1/`](chapters/archive-v1/README.md) | The superseded first draft, and the seven things this draft changed. **Every file in it carries a do-not-trade-from-this banner** |
| [`sources/`](sources/) | Where the source material came from and how far it can be trusted |

*Evidence is labelled in plain words throughout the chapters:* *measured* (we ran it on our own
data), *convention* (widely used, not tested here), *mechanism* (how something works, from a
reliable source), *stated from time at the screen* (and not measured here), and *not measured and it
matters* (a gap, named rather than hidden). Chapter 0 carries the full list, sorted by how much
weight each one will take. The register behind them uses the stricter classes, and *asserted* above
is one of those.