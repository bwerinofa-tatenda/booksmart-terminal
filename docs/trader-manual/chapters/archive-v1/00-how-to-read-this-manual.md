> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 0 — How to read this manual

This is a manual for trading a specific market with a specific tool. It is not a course in
trading, and it does not try to be complete. It tries to be **honest about what is known**, which
is a different and rarer thing.

---

## 0.1 What this manual is for

You are going live. The question this manual answers is: *given what BookSmart shows you, what
should you actually do, and how confident should you be?*

> ### Read this before anything else
>
> **This manual holds no established directional edge.** Not a weak one — none.
>
> It was written around one, the value-area edge fade, and an adversarial review on 2026-08-04
> took it apart: the effect had been double-counted (the "fade" and "break" numbers are the same
> firings scored from opposite sides, so they sum to 100), two of the three products fail the
> manual's own significance test outright, and the third fails once the source's own
> effective-sample caveat is applied. The source document said so in bold — *"~53% is not by
> itself a tradeable edge … it is not a licence to trade the raw condition"* — and the manual had
> not carried the sentence. The delta-thrust result that the manual treated as the interesting
> counterweight fails in exactly the same way, and slightly harder.
>
> **What survives measurement is real and it is worth the manual:**
> - **Timing** (Part 2) — a forty-to-one spread in participation across the day, measured over
>   143 days, per product, robust under two normalisations.
> - **Risk geometry** (Part 8, C-023) — 115 of 115 invalidated signals closed by ordinary
>   oscillation because the stop sat inside the noise band.
> - **A set of killed claims** — things you would otherwise still believe, with the measurement
>   that killed each one.
>
> Everything else in these pages is *recognition*: how to see a thing, argued from how auctions
> and participants behave. That is a real contribution and it is not evidence. **Size accordingly,
> and do not let a well-argued chapter feel like a measured one.** Part 6's coverage note and the
> claims register both state the ratio; neither is buried.

Everything is organised around trades that **last from about thirty minutes to several hours.**
That is the horizon you trade, and it is the horizon every recommendation here is aimed at. You
will still find one-minute and five-minute material in these pages, because the shape of a
thirty-minute move is built out of one-minute events. But it appears as *description*, never as a
decision surface.

That distinction is the governing rule of the whole document:

> **Describe at the timeframe where the phenomenon lives. Decide at the timeframe where the trade
> lives.**

A five-minute absorption event is real and worth naming at five minutes. Acting on it means asking
whether it changes a thesis that runs for hours. Most of the time it does not, and the trader who
treats every five-minute event as a decision point will trade himself out of a position he was
right about. Every scenario card in Part 6 therefore carries three declared timeframes —
expected duration, thesis timeframe, entry-timing timeframe — precisely so you can tell which
clock a given observation belongs to.

---

## 0.2 Evidence classes — the thing that makes this manual different

Every substantive statement here has been traced to a source and classified. Where a statement is
not measured, **the manual says so in the text**, next to the statement, not in a footnote.

| Class | What it means | How to treat it |
|---|---|---|
| **TESTED** | Measured against data, with a pointer to the measurement | Act on it. This is the only class printed without a marker. |
| **MEASURED — NOT ESTABLISHED** | A measurement exists and does **not** support the claim at the strength it was being used at | **This is not a weak TESTED.** Read the failure, then treat the claim as unmeasured. Two of this manual's headline claims live here. |
| **OBSERVED** | You saw it over screen-time. Real evidence, not measurement. | Use it, knowing it has not been checked. Screen-time is how good traders find things; it is also how they fool themselves. |
| **ASSERTED** | Stated somewhere with no stated basis. **Includes anything a model wrote.** | Treat as a hypothesis. Do not size on it. |
| **WRONG** | Measured and failed, or contradicted by the code or the calendar | Kept on the record, never quietly deleted. Some of these need correcting in your habits. |

There is a second, independent axis — **who said it**. `OPERATOR` + `ASSERTED` is your own
compressed screen-time waiting to be measured, and it deserves respect. `MODEL` + `ASSERTED` is a
plausible-sounding sentence with nobody behind it, and it deserves none.

**Why this is here at all.** Your own assessment of the source notes was that "the principles and
thinking is robust but the documents themselves are incomplete and in some instances the
information is inaccurate or outright wrong." That diagnosis was correct, and the mechanism was
specific: in those documents, a number somebody measured and a number a model invented looked
exactly the same on the page. Three claims died on contact with data during the writing of this
manual, and one of them — a session-share table stating that London does 40–45% of the day's
volume — had already propagated into system documentation as advice. It came from foreign
exchange, where it is roughly true, and had been applied unmodified to US index futures, where
London does about 9.7%.

If you cannot see the difference between the two kinds of number, you will eventually trade the
wrong one.

### The register

Behind this manual sits `claims-register.md` — every claim, its class, its provenance, its source
file and line, and whether it is testable and at what cost. **Nothing enters the manual unless it
is in the register.** If you want to know why the manual says something, that is where to look.

---

## 0.3 What the manual will not do

**It will not give you a direction where none has been measured.** The clearest example is the
cash open. We know it is the most extreme minute of the ES and NQ day — 6.55× normal volume, 3.01×
normal range. We tested your own intuition that the first move is a trap that reverses, and it
came back at 58.4% on ES against a margin of error that includes 50%. The manual tells you the
open is violent, because that is measured, and refuses to tell you which way it goes, because
that is not.

Leaning on a 58% result that could easily be a 50% result is how a plausible idea becomes an
expensive habit.

**It will not invent numbers to fill gaps.** There is no optimal stop distance in this manual,
because the study that looked for one failed: one cell survived out of 180, against 2.81 expected
to survive by chance. Where a number does not exist, Part 8 gives you a rule about the market
instead.

**It will not tell you where to take profit.** Every "first target" in Part 6 is *structural
reasoning* — the POC is the fairest price, so price should return to it — and **no target in this
manual has ever been measured** (C-052). That is a separate research sprint and it has not
reported. Targets are marked `ASSERTED` throughout, and the two target statements that were
outright contradicted by their own cited source have been corrected rather than softened.

**It will not describe surfaces that are not producing** — nor claim a surface is off when it is
running. Part 9 was wrong about the largest of these in its first draft. See Part 9.

---

## 0.4 How the manual is arranged

The spine is your own framework — **Context, Positioning, Confirmation** — because you already
think in it, and because BookSmart is substantially an implementation of it. Nearly every
Positioning and Confirmation pillar names something the system computes.

| Part | What it answers |
|---|---|
| 1 — The market you are trading | Why price returns to value, and why most indicators are the same indicator |
| 2 — **Timing** | When to be at the screen, per product. Measured. |
| 3 — **Context** | What kind of day is this |
| 4 — **Positioning** | Where is price relative to value |
| 5 — **Confirmation** | Is it happening now |
| 6 — **Scenarios** | The cards: signature → direction → ladder → invalidation |
| 7 — **Checklists** | The compressed form, for use during the session |
| 8 — **Risk** | Stops, size, and the one measurement that matters most |
| 9 — What the system is doing today | Which surfaces are actually live |

**Read Parts 2, 8 and 9 before you trade.** They are the three that will cost you money if you
skip them: when to be there, how to not get stopped out by noise, and which parts of the tool are
currently dark.

Parts 3 to 5 are the framework. Part 6 is where it becomes trades. Part 7 is what you keep open
during the session.

---

## 0.5 The manual has a shelf life

BookSmart is mid-transition. The specialists are dark, `VALUE_REJECT` cannot fire, and the trade
geometry attached to a signal is being rewritten as this sentence is written. Part 9 lists all of
it, with the exact commands to re-check each item yourself.

**One correction belongs here rather than only in Part 9**, because the first draft of this manual
got it backwards in three places and it is the kind of error that changes how you read a signal
card: **the LLM is IN the signal path.** `brief_mode="mech"` gates the *brief and the directive*,
not signal generation — the model call at `orchestrator.py:1581` is unconditional, its raw output
becomes the card's reasoning prose, and there is a model veto on by default (C-049). The card text
in front of you is written by a model, not composed from rules.

Re-check before you rely on it. A manual that describes a system accurately in August may be
describing a system that no longer exists by October, and **the failure mode runs both ways**:
surfaces do not announce that they have gone dark, and they do not announce that they came back.

---

## 0.6 Where this manual is weakest

Stated up front so it cannot be mistaken for a complete account.

- **Positioning and Confirmation are thin at the source.** Eleven of your CPC pages are under 200
  bytes — a heading and a sentence. The thinking behind them is yours and it is good; it has never
  been written down. Those chapters are built from what exists plus what the system computes, and
  they are marked where they extrapolate.
- **No claim carries an outcome measure. There is no exception.** Almost everything here is about
  *recognition* — how to see a thing. Nothing says what happened next, because we have not
  measured it. The value-area fade (Part 4) was written up as the exception and it is not one; it
  is `MEASURED — NOT ESTABLISHED`, and the reasons are set out in full in its register entry and
  in §4.4.
- **The framework chapters describe a model, not a track record.** Part 1's auction model, its
  excursion/migration distinction, its obligation taxonomy and its trapped-trader mechanism
  (C-042 – C-045) are all `ASSERTED`. They are the load-bearing structure of nine of the twelve
  cards, and a framework that produces a plausible story for any chart is not evidence that it
  produced the right one.
- **Everything measured comes from five to six months and one contract per product.** No seasonal
  effects, no roll effects, nothing about quarterly expiry.
- **The material is gold-heavy.** Your notes were written for XAU. The one hard volume threshold
  in them — 1000+ contracts on a 5-minute candle — has no ES or NQ equivalent, and this manual
  does not invent one.
