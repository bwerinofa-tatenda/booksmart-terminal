> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 1 — The market you are trading

This chapter is the model everything else rests on. It is short on purpose. If you disagree with
what is here, you will disagree with most of the manual, and it is better to find that out now.

> **Everything in §§1.1–1.4 is `ASSERTED`.** These four sections are a *model* — auction theory
> plus a taxonomy of participants — and they are registered as C-042 to C-045. Not one of them has
> been measured, and they are the load-bearing structure under nine of the twelve scenario cards.
>
> That matters more than it looks. A framework this general produces a coherent explanation for
> **any** chart, including charts where it was wrong, and the feeling of understanding it gives you
> is not evidence that it is working. Read this chapter as the reason the manual is organised the
> way it is, and never as the reason a trade should work.

---

## 1.1 The market is an auction, not a chart

`ASSERTED` (C-042) — third-party doctrine, argued rather than measured.

Price is not going somewhere. Price is **searching**, and what it is searching for is the level at
which two-sided business can be done.

An auction that finds that level slows down and does volume there. An auction that does not find
it keeps moving until it does. That is the entire mechanism, and almost every observation in this
manual is a consequence of it:

- **Where volume built up** is where the market agreed on price. That agreement is a fact about
  what already happened, and it is the most reliable thing on your screen.
- **Where volume did not build up** is where the market passed through without agreeing. Price
  moves fast through those areas, in both directions, because there is nobody there.
- **Price leaving an area of agreement** is a question, not an answer. The question is whether
  business follows it.

Everything in Part 4 — value area, POC, high and low volume nodes, acceptance and rejection — is a
way of reading that one process. It is not a set of indicators. It is one indicator, looked at
from a few angles.

### The consequence the manual is built around — and what happened to it

If price leaves the area where business was being done and **business does not follow**, price has
no reason to stay. The buyers who pushed it up are not selling to anyone at the new level; they
are simply the last buyers, and they have to get out.

That reasoning is why Card 1 exists, and this manual's first draft presented it as measured. **It
is not.** `MEASURED — NOT ESTABLISHED` (C-021):

- The headline "+15.0 / +8.2 / +3.4" was **double-counted**. The fade and the break are the same
  firings scored from opposite sides — their two numbers sum to 100 — so each "edge" is a number
  minus its own complement. Against a coin flip the effect is **half of each: +7.5 / +3.9 / +1.7.**
- On ES and NQ the confidence interval **includes 50%**, which is the exact ground on which this
  manual kills other claims.
- On GC it excludes 50 only until the source's own effective-sample caveat is applied — the firings
  overlap ~24× and cluster into a few dozen episodes, so the effective n is "in the tens, not the
  hundreds," and at that n GC's interval includes 50 as well.
- It was measured **with no stop**, over a **4-hour** window. Part 8 wraps it in a mandatory stop
  rule and your trade horizon is 30 minutes to 3 hours. Neither is the thing that was measured.

**The auction logic is not thereby refuted — it is unmeasured, which is where it started.** §4.4
carries the full account. What this chapter loses is the right to say the model has been confirmed
by a result. It has not.

---

## 1.2 Excursion and migration are the same shape

`ASSERTED` (C-043). Here is the distinction that decides whether you are on the right side of that
trade.

- **Excursion:** price leaves the value area, does not attract business, and rotates back.
- **Migration:** price leaves the value area, **starts building volume and time at the new
  level**, and value moves to meet it. That is a trend.

At the moment they begin they look identical. What separates them is what happens next: does a
shelf start forming out there, or not?

This is why the manual insists on the distinction between the **stop** and **invalidation**
(Part 8 §8.2). Fading a migration is being on the wrong side of a trend, and the observation that
tells you so — volume building at the new level — usually arrives **before** the price that would
stop you out. If you wait for the stop you have thrown away the warning.

> **That last claim is the load-bearing one and it is unmeasured.** "The shelf forms before the
> price gets to your stop" is the entire justification for §8.2's procedure, and nobody has checked
> the ordering even once. If it is false — if the shelf is usually only visible after price has
> already run past your stop — then acting on it means exiting early on evidence that had not
> arrived yet. Treat it as a reason to *watch* for the shelf, not as a promise about when it shows.

> **Excursion is a fade. Migration is a stand-aside, or a trade in the other direction.** They are
> the same picture five minutes apart.

---

## 1.3 Demand and supply are about obligation, not opinion

`ASSERTED` (C-044), and with one specific limitation stated before the table rather than after it:
**nothing in BookSmart tags a print by the participant's obligation.** This taxonomy cannot be
applied to a live print. It is here to explain a *measured* fact — enormous 16:00 volume at low
range — and it must not become a licence to dismiss any flow you dislike by declaring it obligated.

The useful question about any large print is not "is someone bullish?" It is **"did that
participant have a choice?"**

Flow divides roughly into three kinds, and only one of them is information:

| Kind | Example | Does it predict? |
|---|---|---|
| **Discretionary** | A trader taking a view | Yes, if you can identify it |
| **Obligated** | Index rebalancing, market-on-close, hedging a delta, fund inflows | **No.** They trade regardless of price. |
| **Forced** | Stopped-out positions, margin liquidation | **Yes, briefly** — but as exhaustion, not direction |

This is why the **ES** closing auction produces the day's largest volume at **roughly a quarter of
a normal bar's movement per unit of volume** — 1.55× range on 5.90× volume (Part 2 §2.3, §2.7).
*(The manual previously said "half". Half is the comparison against the **open**, not against a
normal bar. And this is an ES fact: NQ's 16:00 is 3.34× volume against a 09:30 of 3.67×, so 16:00
is not even NQ's largest volume bar.)* It is obligated flow. Enormous size crossing at a benchmark
price by design, with no view attached. Reading a delta print from that window as bullish or
bearish is reading a fund's mandate as an opinion.

It is also why the calendar hazards in Part 2 §2.7 matter — on expiry and rebalance days, a larger
share of what your Confirmation pillar sees is obligated flow, and your confirmation tools cannot
tell the difference.

**Forced flow is the one worth learning to see.** A move that runs because stops are being hit is
a move with a known, finite fuel supply. It is powerful and it ends abruptly. That is the shape
behind both the liquidity grab and the exhaustion reads in Part 5.

---

## 1.4 Trapped traders

The three words are the operator's and `OBSERVED`; **the mechanism drawn from them is the manual's
own and is `ASSERTED`** (C-045). It is the sole evidence basis for Card 12 and it is invoked again
inside Cards 2, 4 and 6 as the reason a loser's exit is "fuel" — the most widely leveraged
unmeasured claim in the manual. Four cards lean on it and nobody has measured it once.

The single most useful idea in the operator's own Positioning notes is three words:
*"are there trapped traders."*

Someone is trapped when price moves against a position they entered recently, in size, at a level
you can identify. Two things follow, and both are tradeable:

1. **They must eventually exit**, and exiting means trading in the direction that is already
   hurting them. That is fuel.
2. **The level they entered at becomes meaningful**, because it is where they will try to get out
   flat if price returns.

This is what a wick on a daily candle is telling you, and it is why Part 3's candle taxonomy reads
wicks as records of who lost control rather than as patterns. The operator's own note on a strong
bearish day with buying at the lows says exactly this: *the bulls "became entry liquidity for the
bears."*

---

## 1.5 Most of your indicators are the same indicator

This is the most important structural point in the manual, and it is the one that most commonly
costs money. **The first draft of this section got the membership wrong in three ways**, each of
which inflated the count it exists to deflate. Corrected against the code (C-048,
`fusion.py:41–84`).

**SVI and cumulative delta are two transforms of one signed volume series.** They will agree with
each other almost all the time, because they are computing the same thing. When both light up
green, you have **one** piece of evidence, not two.

The house doctrine calls treating collinear flow as independent "the single most dangerous error,"
and the reason is arithmetic: agreeing indicators feel like strong confluence, so they get sized
like strong confluence, when what actually happened is that one measurement was displayed twice.

The system's own model is built around avoiding this. It reads **five** dimensions:

| Dimension | What it measures | Independent of the others? |
|---|---|---|
| 1 — **Flow** | signed volume: SVI + cumulative delta | these two are **one vote** |
| 2 — Book liquidity | resting passive intent — **and absorption-at-levels, already folded in** | partly shares a grid with 5 |
| 3 — Options / gamma | dealer hedging pressure | yes |
| 4 — Large prints | who is trading in size | yes |
| 5 — Volume profile | where value is | partly shares a grid with 2 |

### Three corrections, because each one costs money in a different direction

**Absorption is not a sixth dimension.** It is the liquidity specialist's decisive sub-stream and
its HELD / BROKEN verdicts are **already inside the book-liquidity vote**. The code's own comment
is explicit: presenting it as a sixth votable row "would invite the brain to double-count a
dimension the code cannot represent." The previous version of this table printed it as an
independent row and §5.7's checklist told you to add it as a fresh vote — so the one section
written to stop double-counting was itself double-counting.

**The buy/sell program indicator is not in the flow collapse, and it is not a signed-volume
transform.** It measures **order-flow imbalance** — signed change in price and size at the top of
book — which is *book pressure*, not executed aggression. Its own specification says so in as many
words: *"You are NOT the Cumulative Delta specialist; you do not read CVD."* A pause in one-sided
selling can spike it positive with no buyer present.

**So do not run the obvious test.** The previous version of this section offered a cheap
falsification — "correlate the three flow series and you will confirm or kill this in an
afternoon." Run it on three series and the OFI leg will show a **low** correlation, and you will
read that as the rule being killed. It is not: the rule is correct for the two legs that are
genuinely collinear, and the third leg was never one of them. **Test the duo. Adding the program
indicator is adding a dimension, not inflating one.**

Two practical rules survive all of this, and they are the point of the section:

> **Count dimensions, not indicators.** Two greens from dimension 1 is one confirmation.
> One green from dimension 1 plus one from dimension 4 is two.

> **Volume profile and book liquidity are not fully independent either.** Both derive from the
> same price grid, so a value level sitting on a book level is worth about one and a half
> confirmations, not two.

`ASSERTED` where it concerns the market (C-025 — collinearity as a trading danger is argued, not
measured); `TESTED` where it concerns the code (C-048 — the five-dimension ledger and the duo are
read straight out of `fusion.py`). Treat the collinearity rule as the safe assumption, because the
failure mode it prevents — over-sizing on fake confluence — is far more expensive than the one it
causes.

---

## 1.6 What this model does not include

- **News, as a causal input.** This manual treats scheduled releases as *timing* events — moments
  when volume and volatility change (Part 2) — and not as things whose content you should trade.
  Reading the number faster than the market is not an edge available to you.
- **Anything about why the market "should" go somewhere.** No fundamentals, no macro view. The
  auction does not know what gold is worth; it knows where business is getting done.
- **Chart patterns.** One source document in the corpus is retail chart-pattern material scraped
  from a third-party website. It is recorded in the register for completeness and it drives
  nothing in this manual.
