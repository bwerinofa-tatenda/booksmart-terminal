> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 2 — Timing

Everything in this chapter was measured against our own minute bars: 143 trading days of ES,
141 of NQ, 127 of GC, spanning February to August 2026. Where a number appears without a
qualifier, it is measured. Where something is not established, this chapter says so and does not
round it up into advice.

That distinction matters more here than anywhere else in the manual, because the timing material
you already have — the killzone boxes on your chart, the window table in your Confirmation notes,
the significance multipliers in the developer manual — was **eyeballed, never measured**, and
most of it does not survive contact with the data.

---

## 2.1 Why timing comes before everything else

Your own Confirmation notes open with: *"This is the most important pillar of confirmation
everything else is secondary."* The data supports that ordering, though not for the reason you
might expect.

The single most extreme minute of the ES day carries **6.55× normal volume and 3.01× normal
range.** The quietest windows run **0.17×**. That is a spread of roughly forty to one in
participation across the same instrument on the same day. No other single variable in this manual
changes the character of the market by that much. A setup that works at 09:30 ET and the
identical setup at 01:00 ET are not the same trade — the second one has a fifth of the
participation, wider spreads, and nobody on the other side to take you out at a sensible price.

Timing is not one input among six. It decides whether the other five mean anything.

---

## 2.2 The measured shape of the day

Concentration below is a ratio to each instrument's own all-day average, measured per bar. `1.00`
is an average window. Range is the bar's high minus its low — the movement actually available.

All times are **Eastern (exchange local)**, with CAT in parentheses.

> **A warning about the CAT column.** CAT does not observe daylight saving; Eastern time does.
> The CAT translation therefore **shifts by a full hour twice a year**. The first figure is US
> summer (EDT, roughly March to November — the regime we are in now), the second is winter (EST).
> Anchor your habits to the Eastern time. Every clock error in this system's history came from
> writing windows down in local time and forgetting that the events they described were on a
> different clock.

### ES and NQ

| ET | CAT (summer / winter) | ES vol | ES range | NQ vol | What it is |
|---|---|---|---|---|---|
| 08:30 | 14:30 / 15:30 | 0.64 | 1.22 | 0.78 | US macro release — matters little for ES |
| 09:15 | 15:15 / 16:15 | 0.79 | 0.89 | 0.98 | pre-open drift |
| **09:30** | **15:30 / 16:30** | **3.72** | **1.99** | **3.67** | **cash equity open — highest range of the day** |
| 09:45 | 15:45 / 16:45 | 2.92 | 1.87 | 2.84 | |
| 10:00 | 16:00 / 17:00 | 2.97 | 1.76 | 2.69 | |
| 10:30 | 16:30 / 17:30 | 2.54 | 1.69 | 2.15 | |
| 11:00 | 17:00 / 18:00 | 2.12 | 1.37 | 1.87 | morning winding down |
| 12:00–13:30 | 18:00–19:30 / 19:00–20:30 | ~1.4 | ~1.15 | ~1.25 | lunch trough |
| 15:45 | 21:45 / 22:45 | 3.22 | 1.33 | 2.29 | into the close |
| **16:00** | **22:00 / 23:00** | **5.90** | **1.55** | **3.34** | **closing auction — highest volume, modest range** |
| 16:15 | 22:15 / 23:15 | 0.63 | 0.84 | 0.71 | it stops, abruptly |

### GC

Gold does **not** share this clock, and this is measured rather than assumed.

| ET | CAT (summer / winter) | GC vol | GC range | What it is |
|---|---|---|---|---|
| 08:30 | 14:30 / 15:30 | **1.94** | 1.42 | **US macro release — GC reacts strongly, ES does not** |
| 09:00 | 15:00 / 16:00 | 2.13 | 1.69 | |
| 09:30 | 15:30 / 16:30 | 2.38 | 1.81 | |
| **10:00** | **16:00 / 17:00** | **2.64** | **1.87** | **GC's peak — an hour later than ES/NQ** |
| 11:00 | 17:00 / 18:00 | 1.44 | 1.28 | |
| 13:30 | 19:30 / 20:30 | 1.69 | 1.08 | COMEX floor close |
| 16:00 | 22:00 / 23:00 | 0.72 | 0.65 | **GC is already done when ES peaks** |
| 21:00 | 03:00 / 04:00 | ~1.4 | ~1.0 | Asian bump — ES and NQ have nothing here |

Three differences that change what you do (C-034):

- **GC peaks an hour after ES and NQ.** If you trade both, you get two separate windows, not one.
- **GC reacts to the 08:30 ET release; ES barely does** (1.94× against 0.64×). A gold trader
  needs the economic calendar in a way an ES trader mostly does not.
- **GC's whole profile is flatter** — its best window is 2.64× where ES reaches 5.90×. Gold
  spreads its business across the day. There is less penalty for trading it outside the peak, and
  less reward for waiting.

---

## 2.3 Volume and opportunity are not the same thing

This is the least obvious finding in the chapter and the most useful (C-033).

**ES at 16:00 ET has the highest volume of the entire day — 5.90× — and only 1.55× range.**
**ES at 09:30 has 3.72× volume and 1.99× range.**

Per unit of volume, the open delivers roughly **twice the movement** of the close.

Two things to keep straight about that ratio, because the manual previously blurred both:

- **Against a normal bar, the close delivers about a quarter** — 1.55 / 5.90 = **0.26×**, where
  the open is 1.99 / 3.72 = **0.53×**. "Half" is the close *measured against the open*, not against
  a normal bar. Both are true and they are not the same statement.
- **All three numbers are ES.** NQ's 16:00 runs 3.34× volume against a 09:30 of 3.67×, so 16:00 is
  **not** NQ's largest volume bar and this section's headline does not describe NQ.

The reason is structural. The 16:00 peak is the closing auction: index funds, ETF rebalancing and
market-on-close orders crossing enormous size at a price that is being deliberately held still.
Volume there is the sound of positions being transferred, not of a market discovering where value
is. You cannot make money from size changing hands. You make money from price travelling.

The practical consequence is a rule that runs against the obvious instinct:

> **Trade where range concentrates, not where volume concentrates.** They peak at different times
> and only one of them pays you.

Any heuristic of the form "trade where the volume is" points you directly at 16:00 ET, which is
the worst value on the board — maximum participation, minimum movement, and a hard stop fifteen
minutes later when the whole thing evaporates to 0.63×.

---

## 2.4 The cash open

The bar covering **09:30:00–09:30:59 ET** is the most extreme minute of the ES and NQ day, on
both measures at once (C-032):

| | ES | NQ |
|---|---|---|
| volume | **6.55×** | **7.16×** |
| range | **3.01×** | **3.59×** |

Nothing else is close. The minute before it runs 1.94× and 2.47×; by 09:35 it has settled to
around 3.6× volume and 1.9× range.

**What this means for execution.** Volatility in this minute is three to three-and-a-half times
normal. A stop sized for a typical bar is not a stop here — it is a donation, and it will be
taken out by the noise inside the first bar without the market ever disagreeing with you. If you
are going to trade the open, the opening range has to establish first, and the stop has to sit
outside it.

**What this does not mean.** You may have heard — and you have said yourself — that the first
minutes of the open are a trap: the initial move runs, traps people, then reverses into the real
move. That was tested directly, on a single pre-registered window pair so that the result could
not be fished out of many attempts. The first five minutes reversed over 09:35–10:30 on
**58.4% of ES days (N=89)** and **55.7% of NQ days (N=88)**, with a two-standard-error band of
±10.4 points. **Both of those intervals include 50%.**

Both instruments lean toward reversal, which is enough to justify re-testing on roughly four
times the data. It is not enough to trade. This manual will tell you that the open is the most
violent minute of the day, because that is measured — and it will not tell you which way it goes,
because that is not (C-036).

**The tool will not help you here.** The killzone grid has a twenty-minute hole over the open.
**Right now (EDT) it is NY3 → NY4: NY3 ends 09:30 and NY4 begins 09:50.** In winter the same fixed
boxes put the hole at NY4 → NY5, 09:20–09:40 EST. Which pair brackets the open changes twice a
year because the boxes are pinned to a fixed UTC+2 and the market is not; **that the open falls in
a hole does not change.** If you rely on the boxes to tell you when to pay attention, they will not
mention the most extreme minute of the day in either regime.

---

## 2.5 Overnight: thin is not the same as quiet

Overnight ES runs about **0.22× volume at roughly 1.00× range** (C-035). Read that pairing
carefully, because it is a trap that looks like an opportunity.

Price still moves overnight — near its normal amount. What is missing is the participation: a
fifth of the volume, and correspondingly less depth in the book. The same price travel, far
fewer people to trade against.

That is the worst possible combination for a stop-based strategy. Your stop gets hit by the same
size of move as it would during the day, but you are filled worse getting in, worse getting out,
and a single moderately sized participant can move price further than their conviction warrants.

> **Treat overnight levels as information, not as trades.** Where price went and what it rejected
> overnight is genuine context for the session. Acting on it, in ES or NQ, means paying a
> liquidity premium for the privilege of trading against nobody.

GC is the partial exception — its overnight range ratio is similar but its volume holds up much
better, and it carries a real Asian bump around 21:00 ET that the index futures do not have.

---

## 2.6 Stop using the killzone boxes

Direct, because the tool is currently misleading you.

The fourteen killzone windows were graded against six months of bars. **Only three or four of
the fourteen select volume at all**, and the ranking is close to inverted (C-031):

> ### Erratum — every ET label in the first draft was an hour early
>
> The killzone source times are **CAT (UTC+2)** and the Pine script pins itself to a fixed
> `Etc/GMT-2` with **no daylight-saving handling** (`killzones.pine:58`). The first draft converted
> them at the **winter** offset (CAT − 7) and printed the result as though it were current. It is
> summer. The correct conversion today is **CAT − 6**, and every window below moves an hour later.
>
> This was not cosmetic. The old table sent you to **08:50–09:20 ET** for "the genuinely good
> one" — a window whose constituent buckets measure **0.64× and 0.79×**. The 2.95× belongs to
> **09:50–10:20 EDT**, whose buckets are **2.92× and 2.97×** (mean 2.945, against the graded 2.95).
> The grades were right; the labels pointed at a dead zone four hours' worth of chapter away from
> where the volume is.
>
> The same correction applies to the ET column in `findings/timing-study-2026-08-04.md` §1, which
> is where these grades come from.

| Zone | **ET (EDT, current)** | ET (EST, winter) | ES vol | NQ vol | GC vol | Verdict |
|---|---|---|---|---|---|---|
| **NY2** | **07:40–08:30** | 06:40–07:30 | **0.37** | **0.48** | 1.16 | **weighted 1.5× — the system's highest — and it is dead** |
| NY3 | **08:40–09:30** | 07:40–08:30 | 0.64 | 0.76 | 1.77 | usable for GC only |
| **NY4** | **09:50–10:20** | 08:50–09:20 | **2.95** | **2.74** | **2.43** | the genuinely good one — and it is a **post**-open window, not a pre-open one |
| NY5 | **10:40–11:30** | 09:40–10:30 | 2.23 | 1.93 | 1.52 | good |
| NY6 | **12:40–13:30** | 11:40–12:30 | 1.41 | 1.24 | 0.95 | marginal |
| NY7 | **15:20–15:40** | 14:20–14:40 | 1.94 | 1.61 | 0.97 | usable for ES |
| all LON zones | +1h on the winter labels | — | 0.17–0.32 | 0.33–0.42 | 0.54–0.85 | **dead for ES and NQ** |
| all ASIA zones | +1h on the winter labels | — | 0.19–0.23 | 0.40–0.52 | 0.63–0.78 | **dead for ES and NQ** |

**A caution about the grades themselves.** The boxes are fixed to a clock the market does not
observe, so a killzone sits over a *different part of the trading day* in summer and in winter. The
sample runs February to August — mostly summer — so these grades describe the **summer** positions.
They do not transfer to the winter positions, and nobody has measured those separately. This is a
further reason not to use the boxes at all rather than a reason to re-anchor them.

**Every London and Asia killzone is dead time for ES and NQ**, running between 0.17× and 0.52×.
For gold they are merely unremarkable rather than empty, which makes sense — gold is a genuinely
global market and the index futures are not.

> **What "dead time" does and does not mean.** Those figures are **absolute participation** —
> measured against the instrument's own all-day average. They do not say there is no structure
> *inside* London or Asia. There is: on ES the best London killzone runs about twice the worst
> (0.32× against 0.17×), and on GC about 1.6× (0.85× against 0.54×). Moves inside a session are
> still arranged around the busy pockets of that session.
>
> The two readings answer different questions, and for ES and NQ they point opposite ways:
> **describe within the session, decide on absolute liquidity.** London's best half-hour on ES is
> still a third of a normal book, and the stop, the spread and the fill are all paid in absolute
> terms. For **GC** the two readings agree — gold does roughly half its business outside New York
> — so within-session structure is genuinely tradeable there in a way it is not on the index
> futures.
>
> Killzones do not tile the sessions, so those spreads are between *sampled* windows, not true
> session peaks. The full within-session measurement is designed and pending
> (`findings/within-session-and-event-timing-STUDY-PENDING.md`).

The window carrying the system's highest significance multiplier, NY2 at 1.5×, measures **0.37×
on ES**. The developer manual justifies that weight by describing NY2 as "the first 50 minutes
after the US cash equity open." NY2 is **07:40–08:30 EDT** (06:40–07:30 in winter). The open is
09:30 ET. The justification is wrong by **about two hours right now and three in winter** — wrong
in both, which is the point — and it has already propagated into the user guide as advice to "plan
your highest-conviction trades around NY2."

Two further cautions on the boxes themselves, both of which the first draft overstated:

**The fixed-UTC+2 pinning is a labelling problem, not a mis-drawing problem.** The first draft said
the boxes "sit an hour away from the events they were drawn for." That recommendation was
**retracted by this manual's own forensics** (`findings/timing-provenance.md:170–176`, headed
*"CORRECTED — do not re-anchor it"*): grading both readings showed the ET-anchored reading puts
ASIA1 at 0.01× concentration, **entirely inside the CME maintenance halt**, which is strong
evidence the schedule was designed in CAT and that the backend's US-DST re-anchoring was itself the
bug. The boxes draw where they were designed to draw. **What was an hour out was this manual's ET
labels for them**, corrected above.

**The per-zone slot machinery is gone from the backend, but the module is not.**
`src/booksmart/killzones/scheduler.py` still exists — it keeps `KILLZONE_SOURCE_TZ` and the
`KillzoneScheduler` class name, and its own docstring records that "the killzone-slot machinery
(slot table, activation/next-slot lookups, pre-brief run planning) **has been removed**." What
survives there is a four-session clock, not fourteen windows. The `KILLZONES` symbol the Pine
header cites is genuinely gone; the file it points at is not. See Part 9 §9.2 for the grep, and
for why the grep does **not** return nothing.

Use the tables in §2.2. They are measured, they are per-product, they are labelled in the
exchange's own clock, and they do not move.

---

## 2.7 It is events, not sessions

The tables above are laid out by clock time, and it is worth naming what is actually producing
those peaks — because it is not "the London session" or "the New York session." **Every one of the
largest concentrations in this chapter is a scheduled event.**

| Window | Measured | What it actually is |
|---|---|---|
| ES/NQ 09:30 ET | 6.55× / 7.16× volume | cash equity open |
| ES 16:00 ET | 5.90× volume, 1.55× range | **closing auction — market-on-close and index rebalancing** |
| GC 08:30 ET | 1.94× (ES only 0.64×) | US macro release |
| GC 13:30 ET | 1.69× | COMEX floor close and settlement |

This explains the anomaly in §2.3. The 16:00 peak delivers **ES's** largest volume at about a
quarter of a normal bar's movement per unit of volume (half the open's) because it is a
**rebalancing event** — funds and ETFs crossing enormous size against each other at a benchmark
price, by design, with no view. Size transferring is not price discovering. Once you see it as an
event rather than as "the end of the session," the low range stops being a puzzle.

**Sessions tell you who is awake. Events tell you why size is crossing right now.** Trade the
second.

### The CME halt is an event too, and it is the one that can hold you

`ASSERTED` — sourced from the exchange calendar, not measured here, and absent from the first
draft entirely.

**The daily maintenance break runs 17:00–18:00 ET.** That is measured, not assumed: it is one of
the three controls the timing study ran, and hour 17 holds **0.5% of expected bars and 0.03–0.04%
of volume** on all three instruments. Two consequences for things this manual actively recommends:

- **A trade with a 1–4 hour horizon entered from roughly 13:00 ET onward can run into it.** Card
  2's stated horizon is exactly that. You cannot manage a position through a halt, a stop cannot
  fill inside one, and the reopen can gap straight past it.
- **The cash close and the futures halt are an hour apart, and the gap between them is the
  thinnest part of the ES afternoon.** 16:00 ET is 5.90× (Card 9); by 16:15 it is **0.63×**. Card 9
  puts you at 16:00 by name — an hour of near-empty tape then follows, and *then* the halt.

> **Know where the halt is relative to your horizon before you enter, not after.** If the thesis
> needs more hours than the session has left, it is a trade for tomorrow. A stop that has not been
> touched at 17:00 ET has not survived the day; it has not been tested yet.

### Calendar hazards — `ASSERTED`, not measured

Three recurring events are almost certainly significant and this manual **cannot measure them**,
because five to six months of history contains about six monthly expiries and two quarter-ends.
Six observations produce a confident-looking number that means nothing, and the manual will not
manufacture one.

- **Monthly options expiry** — the third Friday.
- **Quarterly expiry / "triple witching"** — March, June, September, December.
- **Month-end and quarter-end rebalancing** — into the 16:00 ET close.
- **Contract roll.** Also `ASSERTED`, and the one with a live precedent: on **2026-08-03** a manual
  contract override had to be repointed on gold after the previous front month's tape died. **ES
  and NQ hit the same exposure in September.** Around a roll, liquidity migrates between contracts
  over days, the front month's tape thins before the calendar says it should, and your levels,
  your profile and your volume comparisons are all computed on a contract the business is leaving.
  **Check which contract you are looking at, and check that the system agrees with you.** Every
  measurement in this manual is one contract per product, so none of it describes a roll.

Take these from the exchange calendar, not from this document. Treat them as **days to be aware
of and, if in doubt, to stand aside for**: order flow on those dates is mechanical and
index-driven, which means it is exactly the flow that your Confirmation pillar is least equipped
to read. A large delta print from a fund that must trade regardless of price is not information
about direction.

---

## 2.8 When to be at the screen

The short version, if you read nothing else.

**ES and NQ.** One window that matters: **09:30–11:00 ET** (15:30–17:00 CAT summer, 16:30–18:00
winter). That is where range concentrates. Add **15:45–16:00 ET** only if you specifically want
the close, understanding that it is volume without movement. Everything from 16:15 ET to the next
morning is thin, and London and Asia are not worth sitting up for.

**GC.** **09:00–11:00 ET** (15:00–17:00 CAT summer), peaking at 10:00 — an hour after ES. Add
**08:30 ET** whenever there is a scheduled release, because gold actually responds to them.
Gold's flatter profile means the penalty for trading it outside these hours is real but not
severe.

**Both.** The 09:30 ET minute itself is the most volatile of the day. Let the opening range
establish before acting, and size the stop for a market moving three times its normal amount.

---

## What this chapter does not tell you

Stated so the coverage is not mistaken for completeness.

- **No directional edge by window has been measured.** This chapter says where volume and
  movement concentrate — a large, robust, descriptive effect. Whether a given window is
  *profitable to trade long or short* is a different question requiring far more data, and with
  143 days, searching for one would reliably produce a winner that was noise. The one directional
  test attempted here was pre-registered and returned a null.
- **History coverage is 24–45% of clock minutes** and rises with activity. The ordering of every
  table above is robust — it holds under two independent normalisations — but the absolute
  magnitudes carry more uncertainty than the two decimal places suggest.
- **Within-session structure is not measured.** Every ratio here is against the instrument's
  all-day average. Where the busy pockets sit *inside* London, Asia or Sydney — normalised against
  those sessions' own means — is a separate question, and the sampled evidence says the structure
  is there (roughly 2:1 across London killzones on ES). The full measurement is designed and
  pending. This matters most for GC.
- **One contract per product, five to six months.** No seasonal effects, no roll effects, and
  nothing about how these windows behave around quarterly expiry. This is also why §2.7's calendar
  hazards are marked `ASSERTED` — there are about six monthly expiries in the sample, which is not
  enough to measure anything.
