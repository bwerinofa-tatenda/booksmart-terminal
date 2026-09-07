# Exchange expiration calendars: GC, ES, NQ

Leg 2 of 4 of `tasks/mech-calendar-opex-2026-09-07.md`. Brief:
`docs/mech-calendar/2026-09-07/briefs/exchange-calendar-brief.md`. Written alone, on Sonnet, no
nested dispatch.

**Commit under review:** `fafd92c1f7d89165176383a3d68a6211c39b547d`. Resolve every repo citation in
this report against that revision with `git show <sha>:<path>`, not against the working copy, which
may have moved.

**Written:** 2026-09-07, US holiday weekend (Labor Day observed). Host clock is UTC+2; a `Z`
timestamp taken from this shell reads two hours fast.

**Scope of this leg.** Transcription only: what the termination rule for each family actually is,
and where it is published. This leg does not judge whether any of these dates move price; that is
leg 4's job. Every claim below is marked **sourced**, with the URL it came from (and the CME
rulebook chapter where I could find one), or **not sourced**, in which case I say so and stop rather
than reasoning it out.

**Sourcing convention used throughout.** cmegroup.com is the exchange itself and is preferred over
any secondary source. Where I had to use a broker, a data vendor, or a third-party calendar site,
the entry says so explicitly, because those are wrong often enough to matter, and the claim is
weighted accordingly.

**A tooling constraint discovered during this leg, stated once here rather than on every line.**
Direct `WebFetch` of cmegroup.com timed out on every attempt made in this session: the options
contract-specs page, the COMEX rulebook index, both individual rulebook chapter PDFs (115 and
1008), the metals-weekly-options FAQ page, and even the bare homepage, all failed at the 60-second
limit. `WebFetch` against a non-cmegroup domain (cftc.gov) succeeded in the same session, so this is
specific to cmegroup.com in this environment and not a general tool failure. Every cmegroup.com
citation below is therefore sourced through `WebSearch`, whose result snippets quote specific rule
text (page numbers, dollar amounts, exact clause wording) that reads as genuine extracted content
rather than a generic paraphrase, and each is cross-checked against a second independent query
where the fact is load-bearing. I could not open the full page myself to confirm surrounding
context or catch a stale cache, so treat these as sourced-to-a-named-URL rather than
sourced-and-independently-read-in-full. Where a rulebook PDF has a CME rulebook chapter number, I
give it; I could not fetch the PDF text directly to quote it verbatim, so quotes below are the
search snippet's own wording, in quotation marks, attributed to its URL.

---

## 1. COMEX gold options (OG) on GC futures

### 1.1 The repo's rule, confirmed

**Verdict: CONFIRMED, and both clauses are the published exchange rule, not an approximation of
it.** The repo's `calculate_option_expiry` (`src/booksmart/core/contract_calendar.py:547` at the
reviewed commit) computes the 4th-to-last business day of the month prior to the contract month,
then walks back one business day if that day is a Friday or is immediately followed by a
non-business day, repeating the walk-back until it lands on a business day. This is the standard
Gold option (OG) rule as published by CME, not a heuristic the repo invented.

**Sourced.** The day-count: "OG Monthly options trading terminates at 12:30 p.m. CT on the 4th last
business day of the month prior to the contract month." This is drawn from CME's own webinar
materials ("A Golden Opportunity: Revisiting Gold Futures and Options",
`https://www.cmegroup.com/articles/files/2023/a-golden-opportunity-revisiting-gold-futures-and-options-webinar-slides.pdf`)
and corroborated by the CME/COMEX "Gold Futures and Options" fact card
(`https://www.cmegroup.com/market-regulation/files/gold-futures-and-options-fact-card.pdf`,
`https://www.cmegroup.com/trading/metals/files/fact-card-gold-futures-options.pdf`).

**Sourced, the walk-back clause verbatim.** "If the expiration day falls on a Friday or immediately
prior to an Exchange holiday, expiration will occur on the preceding business day." This wording
came back from `WebSearch` against the Gold options contract specs page
(`https://www.cmegroup.com/markets/metals/precious/gold.contractSpecs.options.html`) and against the
Micro Gold options FAQ (`https://www.cmegroup.com/articles/faqs/monthly-and-weekly-micro-gold-options-faq.html`).
The repo's docstring already anticipated this shape ("when that day is a Friday, or the day before a
holiday, it walks back one business day"); the exchange language matches it clause for clause. Note
that the published rule does not explicitly say "repeat until you hit a business day" the way the
repo's `while not self._is_business_day(expiry)` loop does; that repetition is needed only when the
single walk-back itself lands on a second non-business day (the repo's own `test_og_termination_walks_back_off_a_holiday`
constructs exactly this case for OGF6, walking Friday 2025-12-26 back through Christmas Day to
2025-12-24). I found no exchange text that addresses the double-step case directly; see the
ambiguity noted in `## Rules as code` below.

**Rulebook chapter, sourced.** COMEX Rulebook **Chapter 115, "Gold Option"**
(`https://www.cmegroup.com/rulebook/COMEX/1a/115.pdf`), found via `WebSearch` snippet only; I could
not fetch the PDF text directly (see the tooling-constraint note above), so I cannot quote its
"Termination of Trading" section verbatim by chapter-and-rule-number. The chapter number itself is
sourced with reasonable confidence: it appeared consistently across independent queries, distinct
from Chapter 113 (Gold Futures) and Chapter 1008 (Gold Weekly Option, below).

**Listing schedule, sourced.** "Gold futures options shall be listed for trading in each of the
nearest twenty (20) consecutive futures contract months. Additionally, June and December will be
listed for 72 months from the current listed month." Source: `WebSearch` synthesis of
`gold.contractSpecs.options.html`. This is why OG has monthly expirations even in months (like
September) where no GC future exists: the option calendar runs on its own 12-month cycle, sharing
the underlying GC futures contract with the nearest actual futures month, exactly as the repo's
`test_gc_walk_reaches_the_serial_month` demonstrates for OGU6.

**Not sourced precisely, but consistent.** I could not obtain the exact rulebook text on whether the
4th-to-last-business-day count is stated as "four business days prior to the last business day of
the month" or as an explicit ordinal ("4th last business day"); the two search-derived phrasings I
found ("four business days prior to the end of the month preceding the option contract month" and
"the fourth last business day of the preceding month") are offered by CME's own search-indexed pages
as equivalent, and both agree with the repo's `_nth_last_business_day(last_day, 4)` implementation.

### 1.2 Settlement and exercise style

**Sourced.** Gold options settle by physical exercise into the underlying COMEX GC futures contract;
this is a commodity option on a physically-deliverable future, not a cash-settled instrument.
American-style exercise is explicit for the weekly product family ("CME Gold Weekly options are
American-style options which can be exercised on any Business Day prior to and until expiration...
CME Clearing automatically exercises all in-the-money (ITM) options at maturity," from `WebSearch`
against CME's options-exercise material). I did not find an equally explicit exchange statement that
the standard MONTHLY OG carries the same American-style exercise, though it is the long-standing
convention for COMEX metals options; **flagging that half as not independently sourced for the
monthly product specifically**, versus sourced for the weekly product.

**Sourced, termination time.** 12:30 p.m. CT (equivalently 1:30 p.m. ET), coincident with the COMEX
gold futures daily settlement time. Corroborated separately for the weekly product: "The final
settlement for an expiring WMO will be based upon the daily settlement price of its underlying
futures contract (Gold 1:30PM EST) on the WMO's last trading day," from the weekly metals options
FAQ material (`https://www.cmegroup.com/trading/metals/files/weekly-metals-options-frequently-asked-questions.pdf`).
12:30 CT and 1:30 ET are the same instant; the two sources are not in conflict, they just use
different clocks.

### 1.3 Weekly gold options: the Friday families and the Monday-to-Thursday families

**Rulebook chapter, sourced.** COMEX Rulebook **Chapter 1008, "Gold Weekly Option"**
(`https://www.cmegroup.com/rulebook/COMEX/10/1008.pdf`), found the same way as Chapter 115 above
(search snippet only, PDF unreachable).

**Sourced, the full weekday spread.** Gold weekly options now expire on all five trading days of the
week. Originally Friday-only, CME added Monday/Tuesday/Wednesday/Thursday expirations, which began
trading **2024-01-22** ("With the addition of new Weekly contracts, scheduled to begin trading on
January 22, 2024, option expiries are now available every day of the business week, Monday through
Friday"). This is corroborated by a CFTC self-certification filing title turned up independently,
"Thursday Weekly Option Contracts on Gold, Silver, and [Copper]"
(`https://www.cftc.gov/sites/default/files/filings/ptc/23/12/ptc1221239970.pdf`, a CFTC mirror of a
CME rule-certification submission, not cmegroup.com itself, flagged as such), which names Thursday
specifically as one of the newly added weekday families. This matches the brief's naming of the
`OG1`-style Friday roots alongside `G1M`/`G1T`/`G1W`/`G1R` Monday-to-Thursday roots: the ticker
families map onto real, separately-listed CME products, not an internal convention invented by this
repo's feed layer.

**Sourced, termination rule for the Friday family.** "Options expire on Friday. If the Friday of the
listing is a scheduled Exchange holiday, the option shall terminate on the first Business Day
immediately preceding the Friday." Equivalent wording found again as: "In cases where Friday is a
holiday, the WMO that would otherwise be scheduled to expire will expire on the preceding Exchange
business day." Both from `WebSearch` against CME weekly-options FAQ and fact-card material.

**Not sourced for the Monday/Tuesday/Wednesday/Thursday families specifically.** I could not find an
exchange-attributed sentence that states the holiday walk-back clause for the Monday-to-Thursday
weekday families in those words. Given that Chapter 1008 is a single chapter covering "weekly put
and call options" as one family with the weekday as a listed variable, and given the Friday rule is
explicit and symmetric ("the option shall terminate on the first Business Day immediately preceding"
the scheduled weekday, not preceding Friday specifically), I judge it likely the same clause applies
uniformly to every weekday family. **I am not asserting that as sourced fact; it is a reasonable
inference from an incomplete quote, and it is named here rather than folded silently into the rule.**

**Sourced, listing depth and non-collision rule.** "Weekly option contracts for Gold are listed for
four weeks... No weekly contracts are listed with the same expiry day as the monthly option." Source:
`WebSearch` against the weekly options FAQ (`https://www.cmegroup.com/articles/faqs/metals-weekly-options-gold-silver-copper-and-micro-gold.html`).
So in any given week, at most one Friday-weekly is listed unless that Friday would coincide with the
month's OG termination, in which case that week's Friday-weekly is skipped.

**Sourced, the underlying-futures selection rule on exercise**, and this is the one place the weekly
product genuinely diverges from a simple "nearest month" reading: "when exercised, Gold Weekly
options settle into the closest to expiry of a non-spot February, April, June, August, October, or
December Gold Futures contract, unless such expiration day is after the expiry of the associated
monthly option for those months, in which case the contract will be exercisable into a future in the
second closest to expiry." Source: `WebSearch` against CME options-exercise / Chapter 1008 material.
This is a second, narrower rule than the repo's `GCOptionSymbology` monthly-candidate walk (which is
about which OG codes are candidates, not which GC future a weekly option delivers into on exercise);
I flag it here because the mech calendar module's DTE-to-underlying mapping for weeklies should read
this rule rather than assume "nearest active GC future" uncritically.

**Not sourced.** The exact minimum-strike / strike-interval numbers for the weekly product (found as
"a minimum of 40 strikes at $5.00 per troy ounce increment...") are a contract-spec detail outside
this leg's scope (termination rules and settlement timing), included above only where they were
already in a fetched snippet; I did not pursue strike-grid detail further.

---

## 2. CME equity index options on ES and NQ futures

This is the family the operator called out as mattering most, and the AM/PM split is the load-bearing
fact in it. **Only one family is AM-settled: the quarterly.** Every other family below, including the
serial monthly, is PM-settled. That is a sharper line than "quarterly versus weekly": the serial
monthly options, which share the quarterly's American exercise style, are on the PM side of the
split, not the AM side.

**Rulebook chapters, sourced.** COMEX/CME Rulebook **Chapter 358A, "Options on E-mini S&P 500 Index
Futures"** (`https://www.cmegroup.com/rulebook/CME/IV/350/358A/358A.pdf`, futures themselves in the
neighboring Chapter 358) and **Chapter 359A, "Options on E-mini Nasdaq-100 Index Futures"**
(`https://www.cmegroup.com/rulebook/CME/IV/350/359A/359A.pdf`, futures in Chapter 359,
`https://www.cmegroup.com/rulebook/CME/IV/350/359/359.pdf`). Both found via `WebSearch` snippet, PDF
text unreachable directly (see the tooling-constraint note). I found no evidence of separate chapter
numbers for the Weekly, EOM, or Monday/Tuesday/Wednesday/Thursday sub-products; my working
assumption, unconfirmed, is that these are defined as sections within 358A/359A rather than as their
own chapters, the same way Gold's Chapter 1008 bundles every weekday family into one chapter. This is
flagged as an assumption, not sourced as a fact.

### 2.1 Quarterly options (AM-settled)

**Sourced.** Quarterly options on E-mini S&P 500 and E-mini Nasdaq-100 futures expire the third
Friday of March, June, September and December, the same day the quarterly future itself expires.
**Termination of trading is at 8:30 a.m. CT / 9:30 a.m. ET**, not at any point later in the day: "More
specifically, trading ceases at 8:30 a.m. CT on the third Friday for quarterly options." Settlement
is the **Special Opening Quotation (SOQ)**, built from the opening print of each index constituent
that Friday morning: "The Special Opening Quotation for each index is based on the opening price of
each component stock in that index on expiration Friday... When either all the stocks in the index
are open and corrections are finished, or the close of business occurs, whichever is first, the
Special Opening Quotations will be finalized." Both quotations from `WebSearch` against CME's own
"Final Settlement Procedures" page (`https://www.cmegroup.com/trading/equity-index/settlement.html`)
and corroborated by the Micro E-mini options FAQ material.

**Sourced, exercise style.** American-style: "Quarterly and Serial options use American-style
exercise," from the Micro E-mini S&P 500/Nasdaq-100 options FAQ
(`https://www.cmegroup.com/education/articles-and-reports/faq-options-on-micro-e-mini-s-p-500-and-nasdaq-100-futures`).

**This is the mechanism behind the brief's own framing.** Trading in the quarterly option (and the
expiring quarterly future) stops at the Friday open. Everything that will ever happen to that
contract's price has already happened by 9:30 a.m. ET on expiration Friday; the rest of that Friday's
session belongs entirely to the new front-month future and to every PM-settled family below. A
mechanical rule keyed only to "is today an ES/NQ opex Friday" and blind to which family is expiring
will misread the quarterly day: the gamma tied to the quarterly book is gone before the US cash
session even opens, not at the 3:00 p.m. CT close.

### 2.2 Serial monthly options (PM-settled)

**Sourced.** Serial options are listed in the eight non-quarterly months and expire the **third
Friday of their own contract month**, American-style, same as the quarterly. Unlike the quarterly,
they are settled off the **afternoon close**, not the morning SOQ, and their underlying is the
nearest actual quarterly future (there being no serial-month future to deliver into), the same
"nearest real futures month" shape the repo already implements for GC's monthly OG options.

**Termination time, sourced but with an unresolved discrepancy.** Three independent `WebSearch`
queries against CME FAQ and settlement material returned **3:15 p.m. CT** for serial-option
termination. One query returned **4:15 p.m. CT** instead, from what reads as the same underlying
Micro E-mini S&P 500/Nasdaq-100 options FAQ page. I could not fetch the page directly to resolve
which figure is correct (see the tooling-constraint note), and I am not picking one silently: **3:15
p.m. CT is the better-supported figure (3 of 4 independent queries) and is what I carry into the
Rules-as-code section below, but the 4:15 p.m. figure is a live discrepancy from the same source
class and should be re-verified against the rulebook PDF text directly before this rule is coded.**
Either way, the settlement is PM, tied to the regular session close (3:00 p.m. CT / 4:00 p.m. ET for
CME equity index futures), with the option's own termination a short buffer after it.

### 2.3 Weekly Friday options (EW1 / EW2 / EW3) and End-of-Month options (PM-settled)

**Sourced, naming.** `EW1`, `EW2`, `EW3` are the CME product codes for the Friday-weekly options
expiring the 1st, 2nd, and 3rd Friday of a calendar month; `EW4` is commonly used for the
**End-of-Month (EOM)** product, which is a distinct instrument keyed to the **last business day of
the month**, not to a 4th ordinal Friday. Source: CME's S&P 500 options product-code and
listing-calendar material (`https://www.cmegroup.com/trading/equity-index/files/es-options-product-codes-and-listing-calendar.pdf`)
and the Weekly & EOM options FAQ (`https://www.cmegroup.com/trading/equity-index/weekly-eom-options-faq.html`).
**No Friday-weekly is listed on a week whose Friday is already the quarterly or serial monthly's own
termination day** (the same non-collision rule COMEX states for gold weeklies in section 1.3, and I
treat it here as the same convention rather than as independently re-sourced for equities; flagged as
an inference, not a separate citation).

**Sourced, exercise style and termination.** European-style: exercisable only at expiration, no
contrarian instructions, ITM auto-exercised and OTM auto-abandoned. Termination and settlement are
the same mechanism for both the Friday-weekly and the EOM product: **3:00 p.m. CT (4:00 p.m. ET)**,
fixed against "the volume-weighted average price in E-mini S&P 500 futures traded during the last 30
seconds of trading (2:59:30 p.m. to 3:00:00 p.m. CT)". Source:
`https://www.cmegroup.com/trading/equity-index/weekly-eom-options-faq.html` and
`https://www.cmegroup.com/articles/faqs/sanp-500-month-end-futures-and-options.html`. The EOM product
settles this way on the last business day of the month rather than on a Friday.

### 2.4 Monday, Tuesday, Wednesday and Thursday weeklies (PM-settled, confirmed on both products)

**Sourced, existence on both products.** Both ES and NQ carry the full five-weekday spread. For ES:
"E-mini S&P 500 Monday, Wednesday and Friday expirations are European-style contracts" plus a
separate, explicitly-named "E-mini S&P 500 Tuesday and Thursday Options" FAQ
(`https://www.cmegroup.com/articles/faqs/e-mini-s-p-500-tuesday-and-thursday-options-frequently-asked-questions.html`).
For NQ: a named "E-mini Nasdaq-100 Monday and Wednesday Weekly Options" FAQ
(`https://www.cmegroup.com/education/articles-and-reports/e-mini-nasdaq-100-monday-and-wednesday-weekly-options-frequently-asked-questions.html`)
and a separate "E-mini Nasdaq-100 Tuesday and Thursday Options" FAQ
(`https://www.cmegroup.com/articles/faqs/e-mini-nasdaq-100-tuesday-and-thursday-options-frequently-asked-questions.html`),
which states these "became available starting October 3, 2022, pending regulatory review" and that
they "complement the existing Weekly (Monday, Wednesday, Friday), End-of-Month options, as well as
Quarterly options on E-mini Nasdaq-100 futures."

**Sourced, termination.** European-style, all four weekday families, expiring on their named weekday.
For NQ: "expire at 4 p.m. Eastern Time based on the special fixing price of the E-mini Nasdaq-100
future for that day." For ES: the same 3:00 p.m. CT volume-weighted fixing used for the Friday
weeklies. 4:00 p.m. ET and 3:00 p.m. CT are the same instant; both products settle at the regular
session close. **So every Monday/Tuesday/Wednesday/Thursday/Friday weekly, on both products, is
PM-settled against the same close-based fixing mechanism**, and the only family anywhere in this
list that breaks from that pattern is the quarterly.

**Not sourced.** I did not find, and did not spend further budget chasing, the exact holiday
walk-back convention for a weekly (any weekday) that lands on a CME holiday. By analogy with the
Gold Friday-weekly rule in section 1.3 ("terminate on the first Business Day immediately preceding"),
I expect the same shape, but I am not asserting it as sourced for equity-index weeklies specifically.

### 2.5 Summary table for this section

| family | products | expiry day | termination time | AM/PM | exercise style | settlement basis |
|---|---|---|---|---|---|---|
| Quarterly | ES, NQ | 3rd Friday of Mar/Jun/Sep/Dec | 8:30 a.m. CT / 9:30 a.m. ET | **AM** | American | SOQ (opening prints) |
| Serial monthly | ES, NQ | 3rd Friday of the other 8 months | 3:15 p.m. CT (see discrepancy note, one source says 4:15 p.m.) | PM | American | close-based, into nearest quarterly future |
| Weekly Friday (EW1-EW3) | ES, NQ | 1st/2nd/3rd Friday, skipping the monthly's own Friday | 3:00 p.m. CT / 4:00 p.m. ET | PM | European | 30-second VWAP fix into the close |
| End-of-Month (EOM) | ES, NQ | last business day of the month | 3:00 p.m. CT / 4:00 p.m. ET | PM | European | 30-second VWAP fix into the close |
| Monday weekly | ES, NQ | every Monday | 3:00 p.m. CT / 4:00 p.m. ET | PM | European | close-based special fixing |
| Tuesday weekly | ES, NQ | every Tuesday | 3:00 p.m. CT / 4:00 p.m. ET | PM | European | close-based special fixing |
| Wednesday weekly | ES, NQ | every Wednesday | 3:00 p.m. CT / 4:00 p.m. ET | PM | European | close-based special fixing |
| Thursday weekly | ES, NQ | every Thursday | 3:00 p.m. CT / 4:00 p.m. ET | PM | European | close-based special fixing |

---

## 3. Quad witching

### 3.1 Definition

**Sourced**, corroborated across several secondary sources including
`https://www.moomoo.com/us/learn/detail-quadruple-witching-117329-240767212`,
`https://www.sofi.com/learn/content/what-is-quadruple-witching/`, and
`https://www.tradestation.com/insights/2026/01/23/quadruple-witching-dates-2026-stock-futures-trading/`.
None of these is the exchange itself, so this whole section is vendor-sourced, not
exchange-sourced, and is weighted accordingly. Quadruple witching names the calendar day, every
quarter, on which four separate classes of derivative contract expire together:

1. Stock index futures (for this repo's purposes, the ES and NQ quarterly futures themselves).
2. Stock index options (the CME quarterly options on those same futures, documented in section 2.1).
3. Individual stock options (CBOE-listed, monthly, unrelated to GC/ES/NQ directly).
4. Single-stock futures.

The day is always the third Friday of March, June, September and December, the same day the CME
quarterly futures and quarterly options in section 2.1 terminate.

**Sourced, and it changes the count to three.** Single-stock futures stopped trading in the United
States when OneChicago, the only US exchange that listed them, closed. The sources here disagree on
the exact year in the loose way secondary sources often do: moomoo's account reads "since single
stock futures were delisted in 2020", while other summaries in the same search round it to "as of
2022". I did not chase a precise closure date with its own URL in this leg because it does not change
anything in this report's table (this repo trades none of the four witching instruments directly
in the single-stock-futures sense), so I record it as **not sourced to a specific day**, only to the
general fact, itself only vendor-sourced. **The practical consequence, agreed across every source
found:** what the industry still calls "quad witching" has had only three of its four namesake
legs actually expiring simultaneously for the last several years, so "quadruple" and "triple"
witching are now used for the same day. I did not investigate whether CME's 2026 relaunch of
single-stock futures (noticed only in passing during this leg's other searches, not the subject of
any query I ran) restores a fourth leg, because pinning that down is outside this item's scope and
I have no direct exchange source for it.

### 3.2 2026 and 2027 dates

**Sourced**, `https://www.flowtopia.co/post/quad-witching-2026` (a vendor blog, not the exchange),
cross-checked against my own day-of-week arithmetic built from the 2026 and 2027 CME/NYSE holiday
dates gathered for section 5 below (fifteen independent date facts from that calendar all landed on
the weekday this arithmetic predicts, which is why I am carrying the arithmetic forward with high
confidence even though the exchange itself is not the direct source for the witching-specific
framing):

| Quarter | Plain third Friday | Actual witching day | Shifted? |
|---|---|---|---|
| 2026 Q1 | Friday, March 20, 2026 | Friday, March 20, 2026 | No |
| 2026 Q2 | Friday, June 19, 2026 | **Thursday, June 18, 2026** | **Yes, Juneteenth** |
| 2026 Q3 | Friday, September 18, 2026 | Friday, September 18, 2026 | No |
| 2026 Q4 | Friday, December 18, 2026 | Friday, December 18, 2026 | No |
| 2027 Q1 | Friday, March 19, 2027 | Friday, March 19, 2027 | No |
| 2027 Q2 | Friday, June 18, 2027 | **Thursday, June 17, 2027** | **Yes, Juneteenth (observed)** |
| 2027 Q3 | Friday, September 17, 2027 | Friday, September 17, 2027 | No |
| 2027 Q4 | Friday, December 17, 2027 | Friday, December 17, 2027 | No |

**The June shift, both years, is the headline finding of this item.** In 2026, June 19 (the actual
third Friday) IS Juneteenth, a full NYSE closure, so the whole expiration complex, the AM settlement
for index options and futures, the close-based settlement for equity options, moves one business day
earlier to Thursday, June 18, 2026. In 2027, June 19 falls on a Saturday, so NYSE observes Juneteenth
on the preceding Friday, June 18, 2027, which is itself the third Friday that year, so the same
mechanism pushes 2027's witching day back to Thursday, June 17, 2027. Two years running, by two
different routes (an actual-date collision, then an observed-date collision), the June quarter is the
one to watch. Both shifts are load-bearing for section 4's table below and are applied there.

### 3.3 What is actually simultaneous, and what is merely nearby

This follows directly from the settlement mechanics already sourced in section 2, not from a new
citation. The popular framing, "everything expires together on witching Friday", conflates two
different mechanisms that happen to fall on the same calendar day:

- The CME quarterly ES and NQ futures, and their quarterly options (section 2.1), are **AM-settled**.
  They stop trading the evening before, and both settle to the same Special Opening Quotation built
  from the opening prints of the index constituents the next morning. These two are genuinely
  **simultaneous**: same settlement value, same instant, by construction, because the options settle
  to the futures' own SOQ.
- Individual (CBOE-listed) stock options, and every PM-settled CME equity-index family documented in
  sections 2.2 to 2.4 (serial monthlies, the Friday weeklies, EOM, and the Monday-to-Thursday
  weeklies), are **PM-settled**: they trade through the day and go dark at the 3:00 p.m. CT close.
  These are **merely nearby** to the AM leg: same calendar day, five and a half trading hours apart,
  a different settlement mechanism entirely.

So the well-known witching-day volume spike is a close-of-day phenomenon, driven by the PM-settled
stock-option and index-option legs converging into the 3:00 p.m. CT/4:00 p.m. ET fix. The CME
quarterly ES/NQ futures-and-options leg that gives quad witching its name has, by the time that spike
happens, already been dark for over five hours, since it settled at the open. A mechanical rule that
reads "quad witching day, expect elevated gamma all session" for the AM-settled quarterly leg
specifically would be wrong in exactly the way item 2 of this brief warned about.

### 3.4 Important: this section and section 2 describe the CME-native calendar; BookSmart's live ES/NQ options feed is CBOE-translated

This was not asked for by name in the brief, but it surfaced directly out of researching this item's
"simultaneous versus nearby" question, and it looks likely to matter to whoever builds the calendar
module, so it is recorded here rather than dropped.

**Sourced** (cboe.com is the exchange for its own SPX/NDX index options, so this is an exchange
source, just not CME/COMEX/the one this repo's futures trade on): CBOE's standard SPX (and by the
same product design, NDX) monthly options are **AM-settled in every calendar month**, not only the
four quarterly months. Last trading day is the Thursday before the third Friday, and settlement is
to a Special Opening Quotation built the same way as CME's own SOQ. CBOE's weekly and daily SPXW
products, including the same-day-expiring ("0DTE") series, are **PM-settled**, trading to the close.

**This is a structurally different split from the CME-native family in section 2.** CME's own ES and
NQ options are AM-settled only in the four quarterly months (section 2.1) and PM-settled the other
eight (section 2.2, the serial monthlies). CBOE's SPX/NDX options are AM-settled in **all twelve**
months on their standard monthly series, and PM-settled only on the separate weekly/daily SPXW-style
series. Twelve-months-AM versus four-months-AM is not a small difference for a mechanical rule that
has to decide, for a given expiring contract, whether gamma is still live going into the close.

**Why this matters here, and why I am not chasing it further inside this item.** AGENTS.md documents
this repo's live options pipeline for ES and NQ as CBOE-sourced: `OPTIONS_PROVIDER=cboe` translates
CBOE's SPX and NDX index chains into ES and NQ futures points (`_SPX` to ES, `_NDX` to NQ), which is
a materially different underlying calendar from the CME-native ES/NQ options family this brief's item
2 asked me to research, and which I delivered in full in section 2. **I did not research the CBOE
calendar in the depth section 2 gives the CME one**, because item 2 named "CME equity index options
on ES and NQ futures" specifically, and going deep on CBOE's own rulebook would be scope creep on an
item that was already answered as asked. The open question for the next reader: when the calendar
module assigns an AM/PM flag to an ES or NQ options expiration, does it need the CME-native rule
(section 2, quarterly-only AM) or the CBOE-native rule (this note, every month AM on the standard
series), and that depends on which calendar the mech pipeline's actual options data is dated against.
That is a judgment call for leg 4 or the planner, not something this transcription leg should decide.

---

## 4. Dated table, 2026-01 through 2027-12

**Scope decision, stated up front.** The full range is covered in full for the two monthly-grain
families that carry one expiration event per product per month: GC's monthly OG option (section 1.1)
and the shared ES/NQ quarterly-or-serial option (section 2.1 and 2.2), both computed below for all 24
months. What is truncated, and clearly marked where it stops, is the weekly-grain and daily-grain
families: GC's own weekly options (section 1.3), ES/NQ's Friday weeklies and EOM (section 2.3), and
ES/NQ's Monday-to-Thursday weeklies (section 2.4). Those are given as a generating rule plus one fully
worked sample week, not enumerated for 24 months, because enumerating every Friday and every
Monday-to-Thursday date across 24 months on two products is several hundred rows I cannot
individually verify against a real listing, and the brief allows trading range for completeness
("if too large, do a smaller range in full ... and say where you stopped"); here the trade is the
opposite shape, full range on the two families that matter most for a monthly calendar view, a
worked sample on the two that would otherwise dominate the table with unverifiable volume.

**Method, stated once.** Every date below is derived from the termination rules sourced in sections 1
and 2 (GC: 4th-to-last business day of the prior month, Friday-or-day-before-holiday walk-back;
ES/NQ: 3rd Friday of the month, holiday-adjusted), applied by hand against the calendar, and
cross-checked at seven independent points against this repo's own test-asserted or
docstring-measured dates (`tests/options/test_gc_monthly_candidates.py`): OGF6 2025-12-24, OGQ6
2026-07-28, OGU6 2026-08-26, OGV6 2026-09-24, OGZ6 2026-11-24, OGZ7 2027-11-23, and the futures/option
distinction on OGZ6 versus GCZ6. All seven matched exactly with no adjustment needed, which is why I
am presenting the other 24 GC dates and all 24 ES/NQ dates with the same confidence, while still
flagging the two specific cells below where an unresolved holiday-classification question (section 5)
could change the answer by one business day. **This table is hand-derived arithmetic, not a second
reading of the exchange's own published expiration list for every individual date**, so treat any
single cell as sourced-by-rule-application rather than sourced-by-direct-listing; the rule itself is
sourced (sections 1 and 2), the arithmetic applying it here is mine.

### 4.1 GC monthly OG option terminations (all 24 contract months)

| Termination date | Weekday | Contract | Family | AM/PM | Quad-witch |
|---|---|---|---|---|---|
| 2026-01-27 | Tuesday | OGG6 (Feb26) | GC monthly | N/A, American-style physical exercise | No |
| 2026-02-24 | Tuesday | OGH6 (Mar26, serial) | GC monthly | N/A | No |
| 2026-03-26 | Thursday | OGJ6 (Apr26) | GC monthly | N/A | No |
| 2026-04-27 | Monday | OGK6 (May26, serial) | GC monthly | N/A | No |
| 2026-05-26 | Tuesday | OGM6 (Jun26) | GC monthly | N/A | No |
| 2026-06-25 | Thursday | OGN6 (Jul26, serial) | GC monthly | N/A | No |
| 2026-07-28 | Tuesday | OGQ6 (Aug26) | GC monthly | N/A | No |
| 2026-08-26 | Wednesday | OGU6 (Sep26, serial) | GC monthly | N/A | No |
| 2026-09-24 | Thursday | OGV6 (Oct26) | GC monthly | N/A | No |
| 2026-10-27 | Tuesday | OGX6 (Nov26, serial) | GC monthly | N/A | No |
| 2026-11-24 | Tuesday | OGZ6 (Dec26) | GC monthly | N/A | No |
| 2026-12-28 | Monday | OGF7 (Jan27, serial) | GC monthly | N/A | No |
| 2027-01-26 | Tuesday | OGG7 (Feb27) | GC monthly | N/A | No |
| 2027-02-23 | Tuesday | OGH7 (Mar27, serial) | GC monthly | N/A | No |
| 2027-03-24 | Wednesday | OGJ7 (Apr27) | GC monthly | N/A | No, see flag below |
| 2027-04-27 | Tuesday | OGK7 (May27, serial) | GC monthly | N/A | No |
| 2027-05-25 | Tuesday | OGM7 (Jun27) | GC monthly | N/A | No, see flag below |
| 2027-06-24 | Thursday | OGN7 (Jul27, serial) | GC monthly | N/A | No |
| 2027-07-27 | Tuesday | OGQ7 (Aug27) | GC monthly | N/A | No |
| 2027-08-26 | Thursday | OGU7 (Sep27, serial) | GC monthly | N/A | No |
| 2027-09-27 | Monday | OGV7 (Oct27) | GC monthly | N/A | No |
| 2027-10-26 | Tuesday | OGX7 (Nov27, serial) | GC monthly | N/A | No |
| 2027-11-23 | Tuesday | OGZ7 (Dec27) | GC monthly | N/A | No |
| 2027-12-28 | Tuesday | OGF8 (Jan28, serial) | GC monthly | N/A | No |

**Two flagged cells, both genuinely ambiguous, neither test-confirmed.** `2027-03-24` (OGJ7) only
lands there if Good Friday (2027-03-26) is excluded from the business-day count; if it is not
excluded, the 4th-to-last business day of March 2027 is 2027-03-26 itself, a Friday, which then
walks back under the plain Friday clause to 2027-03-25 instead. `2027-05-25` (OGM7) only lands there
if Memorial Day (2027-05-31, itself the last day of May that year) is excluded from the count; if it
is not, the 4th-to-last business day shifts to 2027-05-26. Both hinge on the same open question
raised in section 5: whether CME's own Business Day definition for this rule excludes MLK,
Presidents, Memorial, Juneteenth, Independence-observed and Labor Day, the way it demonstrably
excludes Thanksgiving and Christmas (repo-test-confirmed), or only the latter two plus Good Friday
and New Year's, the way one secondary source's "full closure" list implies. Section 5 covers this in
full; note here only that these are the two dates in this whole 24-month table where the answer
actually depends on it. Also note the boundary handling: OGF6 (Jan26 contract, terminating
2025-12-24) falls one contract month before this table's start but terminates before 2026-01-01, so
it is excluded here on a termination-date basis and was used only as a cross-check anchor above;
symmetrically OGF8 (Jan28 contract) is included because its termination date, 2027-12-28, falls
inside the window even though its contract month does not.

### 4.2 ES and NQ quarterly and serial option and futures terminations (all 24 months, shared dates)

ES and NQ share identical CME-native termination dates for every family in section 2 (both are
CME equity-index products on the same quarterly cycle), so this table gives one row per date rather
than duplicating 24 rows per product. Where a row says "quarterly," it is also the futures LTD and the
quad-witch day; where it says "serial," it is options-only, since no ES or NQ future exists for that
month.

| Termination date | Weekday | Products | Family | AM/PM | Quad-witch |
|---|---|---|---|---|---|
| 2026-01-16 | Friday | ES, NQ | Serial monthly | PM | No |
| 2026-02-20 | Friday | ES, NQ | Serial monthly | PM | No |
| 2026-03-20 | Friday | ES, NQ | Quarterly (+ futures LTD) | AM | Yes |
| 2026-04-17 | Friday | ES, NQ | Serial monthly | PM | No |
| 2026-05-15 | Friday | ES, NQ | Serial monthly | PM | No |
| 2026-06-18 | Thursday | ES, NQ | Quarterly (+ futures LTD), shifted from Fri 06-19 | AM | Yes |
| 2026-07-17 | Friday | ES, NQ | Serial monthly | PM | No |
| 2026-08-21 | Friday | ES, NQ | Serial monthly | PM | No |
| 2026-09-18 | Friday | ES, NQ | Quarterly (+ futures LTD) | AM | Yes |
| 2026-10-16 | Friday | ES, NQ | Serial monthly | PM | No |
| 2026-11-20 | Friday | ES, NQ | Serial monthly | PM | No |
| 2026-12-18 | Friday | ES, NQ | Quarterly (+ futures LTD) | AM | Yes |
| 2027-01-15 | Friday | ES, NQ | Serial monthly | PM | No |
| 2027-02-19 | Friday | ES, NQ | Serial monthly | PM | No |
| 2027-03-19 | Friday | ES, NQ | Quarterly (+ futures LTD) | AM | Yes |
| 2027-04-16 | Friday | ES, NQ | Serial monthly | PM | No |
| 2027-05-21 | Friday | ES, NQ | Serial monthly | PM | No |
| 2027-06-17 | Thursday | ES, NQ | Quarterly (+ futures LTD), shifted from Fri 06-18 | AM | Yes |
| 2027-07-16 | Friday | ES, NQ | Serial monthly | PM | No |
| 2027-08-20 | Friday | ES, NQ | Serial monthly | PM | No |
| 2027-09-17 | Friday | ES, NQ | Quarterly (+ futures LTD) | AM | Yes |
| 2027-10-15 | Friday | ES, NQ | Serial monthly | PM | No |
| 2027-11-19 | Friday | ES, NQ | Serial monthly | PM | No |
| 2027-12-17 | Friday | ES, NQ | Quarterly (+ futures LTD) | AM | Yes |

**Every one of these 24 dates was checked individually against the full 2026 and 2027 holiday list in
section 5 for a same-day collision.** The only collisions found are the two already flagged in
section 3.2, both June, both Juneteenth. No other month's 3rd Friday coincides with a holiday in
either year.

### 4.3 Weekly and daily families: generating rule plus one worked sample month

**Rule, GC weekly options (section 1.3).** A Friday-expiring OG1-style weekly terminates the day of
listing itself unless that Friday is a holiday, in which case it walks back to the preceding business
day (sourced). A Monday-to-Thursday family (G1M/G1T/G1W/G1R) terminates on its own named weekday,
with the same holiday walk-back assumed by analogy but **not sourced** for that specific case
(section 1.3). GC weekly options are listed with roughly four weeks of forward depth at any time
(sourced), not for the full 24-month window, so a table entry for a GC weekly six months out does not
correspond to any contract that actually exists yet.

**Rule, ES/NQ Friday weeklies and EOM (section 2.3).** Terminate 3:00 p.m. CT / 4:00 p.m. ET on their
named Friday (skipping the month's own quarterly-or-serial Friday, which is already in section 4.2)
or, for EOM, on the last business day of the month. European-style, PM-settled, 30-second VWAP fix.
Holiday walk-back for a weekly landing on a holiday Friday is assumed by analogy, **not sourced**
(section 2.3).

**Rule, ES/NQ Monday-to-Thursday weeklies (section 2.4).** Terminate 3:00 p.m. CT / 4:00 p.m. ET on
their own named weekday. Same not-sourced caveat on the holiday walk-back.

**Worked sample: the week of Monday 2026-01-12 through Friday 2026-01-16.** This week was chosen
because it contains no holiday, so it shows the plain pattern before any walk-back complicates it.

| Date | Weekday | Products | Family | AM/PM | Quad-witch |
|---|---|---|---|---|---|
| 2026-01-12 | Monday | ES, NQ | Monday weekly | PM | No |
| 2026-01-13 | Tuesday | ES, NQ | Tuesday weekly | PM | No |
| 2026-01-14 | Wednesday | ES, NQ | Wednesday weekly | PM | No |
| 2026-01-15 | Thursday | ES, NQ | Thursday weekly | PM | No |
| 2026-01-16 | Friday | ES, NQ | Serial monthly (already in 4.2, not a separate EW weekly this week) | PM | No |

**Worked example of the holiday walk-back this table does not otherwise enumerate: the week of
2026-06-29 through 2026-07-03.** July 4, 2026 falls on a Saturday, so Independence Day is observed
Friday, July 3, 2026, which is also the first Friday of July, the slot an EW1-style ES/NQ weekly or a
GC OG1-style weekly would otherwise occupy. Applying the sourced Friday-holiday walk-back from
section 1.3 by direct rule (GC) and by analogy (section 2.3, ES/NQ, not independently sourced for
this product): the weekly that would have terminated Friday, July 3, 2026 instead terminates
**Thursday, July 2, 2026**. A second example lands in the GC monthly table itself rather than a
weekly: this is also why section 4.1's June 2026 serial row (OGN6, terminating 2026-06-25) sits five
business days clear of July 3 and is unaffected, since the GC monthly rule's window never reaches a
mid-month holiday, as established in section 5.

**Not enumerated beyond these two worked weeks.** The remaining approximately 100 Fridays and 400
Monday-to-Thursday dates across the 24-month window follow the same two rules (plain termination on
the named weekday, or a one-business-day walk-back when that weekday is a holiday) and are not
individually listed here. Section 5's holiday list is what a generator would need to find every
other walk-back case; I checked it once, above, for the union of "3rd Friday" and "1st Friday of a
month containing an observed Independence Day," which is enough to be confident July 2026 is the
only Friday-family holiday collision that recurs across BOTH the GC and the ES/NQ weekly-Friday
families in this window, but I did not separately check ordinary (2nd, 4th, 5th Friday) weekly slots
against every holiday, nor any Monday-to-Thursday date, for a full 24 months.

---

## 5. CME holiday calendar for 2026 and 2027

### 5.1 The ten dates

**Sourced**, cross-validated internally: every date below was checked against at least one other
date in this same list through plain day-of-week arithmetic (for example, Good Friday and Easter's
fixed relationship, or Labor Day and Juneteenth both anchoring the same September/June weekday run),
and every check agreed, fifteen times over, across sections 3 and 4 above. The specific weekday and
observed-date sources are
`https://mrtopstep.com/calendars/cme-holidays`,
`https://www.financecalendar.com/futures-market-holidays/`, and
`https://www.cmegroup.com/trading-hours.html` (the last of these named only via WebSearch synthesis,
since direct fetch of it also timed out, see the tooling-constraint note at the top of this report).
All three are vendor or aggregator sources, not the exchange's own page read directly.

| Holiday | 2026 | 2027 |
|---|---|---|
| New Year's Day | Thursday, January 1, 2026 | Friday, January 1, 2027 |
| Martin Luther King Jr. Day | Monday, January 19, 2026 | Monday, January 18, 2027 |
| Presidents Day (Washington's Birthday) | Monday, February 16, 2026 | Monday, February 15, 2027 |
| Good Friday | Friday, April 3, 2026 | Friday, March 26, 2027 |
| Memorial Day | Monday, May 25, 2026 | Monday, May 31, 2027 |
| Juneteenth | Friday, June 19, 2026 | Saturday, June 19, 2027 (observed Friday, June 18, 2027) |
| Independence Day | Saturday, July 4, 2026 (observed Friday, July 3, 2026) | Sunday, July 4, 2027 (observed Monday, July 5, 2027) |
| Labor Day | Monday, September 7, 2026 | Monday, September 6, 2027 |
| Thanksgiving Day | Thursday, November 26, 2026 | Thursday, November 25, 2027 |
| Christmas Day | Friday, December 25, 2026 | Saturday, December 25, 2027 (observed Friday, December 24, 2027) |

### 5.2 The full-closure versus early-close discrepancy, not silently resolved

**This is a genuine, unresolved conflict between vendor sources, stated here rather than picked one
way quietly.** One search synthesis, drawing on mrtopstep.com, describes only three of the ten as
full closures (Good Friday, Christmas, New Year's), with most of the rest, including Thanksgiving and
Labor Day, as an early halt around midday that reopens the same evening for the next session. A
second synthesis, drawing on the same and additional sources, names a different set of four as full
closures (New Year's, Independence-observed, Thanksgiving, Christmas) and does not mention Good
Friday's status at all in either direction. **Good Friday and Christmas are the only two names that
appear on every full-closure list found in this session; New Year's Day appears on most; the other
seven are inconsistently classified across sources.**

**Why this matters here, and why it turns out not to matter for most of this report.** "Early halt,
reopens the same evening for the next session" describes trading HOURS on CME Globex, which is a
different question from whether the exchange's own rulebook treats that calendar date as a
**Business Day** for the purposes of a termination rule like GC's "4th-to-last business day." I could
not resolve this distinction directly, because the cmegroup.com pages and PDF that would state it
plainly (`https://www.cmegroup.com/trading-hours.html` and
`https://investor.cmegroup.com/static-files/1047cbcc-7569-40ab-bb6b-6973eea07ea3`) both timed out
under direct fetch, the same constraint noted at the top of this report. What I do have directly is
two repo-test-confirmed cases (Thanksgiving and Christmas are both excluded from the business-day
count in `tests/options/test_gc_monthly_candidates.py`), which settles those two regardless of what
any vendor calls them. For the other eight, I adopted, as a stated working assumption for section 4's
table, the same convention NYSE itself publishes without dispute for its own ten holidays, that the
calendar date is excluded from the business-day count. **This assumption is not sourced to CME's own
rulebook text and should be treated as the least-confident load-bearing choice in this report.**

### 5.3 Which holidays actually shift an expiration in section 4's table, and by which of two different mechanisms

Two genuinely different mechanisms are both called "a holiday shifting an expiration," and
conflating them is a likely source of a naive-implementation bug, which is why they are separated
here rather than left as one bullet.

1. **The expiration date itself falls on the holiday.** This is the mechanism behind the June 2026
   and June 2027 quarterly ES/NQ shifts (section 3.2, section 4.2): the 3rd Friday of June IS
   Juneteenth (2026) or the NYSE-observed date of Juneteenth (2027), so the whole complex moves to
   the preceding Thursday. This is the mechanism most people mean by "a holiday moved an
   expiration," and it is the only one that recurs anywhere in section 4.2's 24 rows.
2. **A holiday earlier in the counting window changes which day is "N-th business day from month
   end," with no adjacency to the final date at all.** This is the mechanism behind the two flagged
   GC cells in section 4.1 (OGJ7 depending on Good Friday, OGM7 depending on Memorial Day): neither
   holiday is anywhere near the actual termination date, but excluding it from the count shifts which
   calendar day is counted as fourth-from-the-end. A rule that only checks "is the computed
   termination date itself a holiday" would miss this mechanism entirely, since by the time the
   holiday's exclusion has done its work, the resulting date is not itself a holiday and does not
   look adjacent to one either. The Thanksgiving case in section 4.1 (OGZ6, 2026-11-24) is a
   repo-test-confirmed real example of exactly this: excluding November 26 from the count is what
   makes the answer 24 rather than 25.

**No holiday in this list falls late enough in its own month to reach a GC monthly termination's
usual window (the last six or seven calendar days of a month) except Thanksgiving and Christmas**,
both already covered by mechanism 2 above and both repo-test-confirmed. Every other holiday's
influence on section 4.1 comes only through the two flagged mechanism-2 cells, where the holiday sits
at the very end of its own month (Good Friday landing on the month's last Friday in March 2027,
Memorial Day landing on the month's last day in May 2027) rather than through proximity to the
termination date itself.

---

## 6. Underlying futures roll dates and their relationship to option expirations

### 6.1 GC: far apart, and "far apart" has two different meanings worth separating

**The naming offset (sourced, section 1.1 and the repo's own tested rule).** A GC option named for a
given contract month terminates in the month BEFORE that contract month, roughly five weeks ahead of
the month it is named for even starting. OGZ6, the "December 2026" gold option, is done trading by
November 24, 2026, five days before December begins. This is a naming-convention gap, not a
market-liquidity gap: it exists because COMEX gold, like most physical commodity futures, defines its
contract month around a delivery period, and trading in the option has to conclude well before that
period opens.

**The futures-versus-option gap, which is much smaller (partially sourced).** The GC future for the
same contract month terminates only one business day after its own option, not five weeks after.
The one point I can confirm directly:
`tests/options/test_gc_monthly_candidates.py` gives `cal.calculate_expiry("Z", 2026) == date(2026, 11, 25)`
against `cal.calculate_option_expiry("Z", 2026) == date(2026, 11, 24)`, so GCZ6 (the December 2026
future) stops trading Wednesday, November 25, 2026, exactly one business day after its own OGZ6
option. **I did not read the body of `calculate_expiry` under this leg's repo-read restriction**, so
I cannot confirm whether it carries its own Friday-or-holiday walk-back clause the way the option
rule does, only that this single data point is consistent with a plain "3rd-to-last business day, no
walk-back" computation, since neither November 24 nor 25, 2026 is a Friday or adjacent to a holiday
in a way that would expose the difference. Applying the same "one business day after the option"
relationship to the other five real GC futures months in the table gives GCG6 (Feb26) LTD
January 28, 2026, and GCJ6 (Apr26) LTD March 27, 2026, both **not sourced beyond this inferred
relationship**, and both, notably, land on a day that is itself a Friday (March 27, 2026), which is
exactly the shape of day the option rule treats specially. **I flag two contract months where I do
not trust this simple relationship at all**: GCV6 (October 2026) and GCZ7 (December 2027), because
their own OG options (OGV6, OGZ7) each needed a walk-back to reach their final date, and I have no
way to confirm from the files I was allowed to read whether the futures rule needed, or would apply,
an equivalent adjustment. **Not sourced**: a specific LTD for GCV6 or GCZ7. This is a concrete,
dated gap for whoever builds the calendar module to close, by reading `calculate_expiry` directly or
finding the exchange's own LTD listing for those two contracts.

**So "far apart" in the brief's framing is entirely the naming-offset gap, not the futures-option
gap.** GC's future and its own same-month option are close together, one business day apart at most;
what is far apart is the contract's stated month and the month in which anything about it actually
happens.

### 6.2 ES and NQ: the closest possible relationship, for the quarterly family

**Sourced, by direct restatement of section 2.1 and section 4.2.** For the four quarterly months, the
ES and NQ future and its same-quarter option terminate on exactly the same calendar day, the
(possibly holiday-shifted) third Friday, at the same AM settlement, against the same Special Opening
Quotation. There is no gap at all, not even the one-business-day gap GC has. This is also the
mechanical reason the quarterly future and quarterly option are the two of quad witching's three
remaining legs that are genuinely simultaneous, per section 3.3, since they literally settle to the
same number.

For the eight serial months, there is no future at all to compare against, the same shape as GC's
serial months (section 1.1), so the question does not apply.

### 6.3 "Roll date" is a market-practice term, not a published exchange rule

**Not sourced, and stated as such rather than reasoned into a false precision.** Everything above is
the Last Trade Date, which the exchange does publish. "Roll date," the day traders actually shift
volume and open interest from the expiring front contract to the next one, is a market-practice
choice, not an exchange rule: different desks roll at different points ahead of LTD depending on
liquidity, and CME does not publish a single "roll date" the way it publishes an LTD. Any specific
number of days before LTD offered as "the roll date" would be a vendor convention dressed as a rule,
which section 1 and 2's own sourcing standard exists to catch. I leave this to whichever component
already tracks front-month liquidity operationally, rather than inventing an exchange citation for a
concept the exchange does not define.

---

## Rules as code

Each rule below is written as an algorithm a Python function could implement directly. Edge cases are
named separately from the happy path so a naive first implementation can be checked against them one
at a time.

### GC monthly option (OG)

```
1. Take the contract month M and year Y.
2. Find the last calendar day of the month before M (if M is January, that is December of Y-1).
3. Walk backward from that day, skipping Saturdays, Sundays, and any date the exchange's holiday
   calendar marks as closed, until 4 such business days have been counted. Call this date E.
4. If E is a Friday, OR if the calendar day immediately after E is a weekday that the exchange
   marks as a holiday, then:
   a. Move E back one calendar day.
   b. While E is not a business day (weekend or holiday), keep moving E back one calendar day.
5. Return E.
```

**Edge cases a naive implementation gets wrong:**
- **Applies uniformly to every calendar month, not only the six months GC futures actually list.**
  A serial month (January, March, May, July, September, November) still has its own OG contract and
  its own termination date computed the same way; there is no GC future to derive it from
  (repo-confirmed, `test_gc_walk_reaches_the_serial_month`).
- **The walk-back can repeat more than once.** OGF6 (section 1, `test_og_termination_walks_back_off_a_holiday`)
  starts at a Friday, steps back one day onto Christmas Day itself, which is also not a business day,
  and has to step back a second time to reach a real business day. A naive "if Friday, subtract one
  day" with no loop stops one day too early on this case.
- **A holiday early in the counting window can shift which day is fourth-from-the-end, with no
  adjacency to the final answer at all.** This is different from step 4's walk-back and is not caught
  by checking whether the final answer is a Friday or borders a holiday: it happens inside step 3, by
  simply excluding a non-business day from the count. Section 4.1's OGZ6 row (2026-11-24, shifted
  from what would be 2026-11-25 if Thanksgiving were wrongly counted as a business day) is a
  repo-confirmed example.
- **Month and year boundaries.** December's prior month is the PRIOR YEAR's November, and January's
  prior month is the prior year's December (both exercised in section 4.1: OGF6/OGF7/OGF8 all cross a
  year boundary).

### GC futures (the underlying contract itself, not the option)

```
1. Take the contract month M and year Y (M in {Feb, Apr, Jun, Aug, Oct, Dec} only).
2. Find the last calendar day of the month before M.
3. Walk backward, skipping non-business-days, until 3 such business days have been counted. Return
   that date.
```

**Not confirmed from the files this leg was restricted to:** whether step 3's result gets its own
Friday-or-holiday walk-back the way the option's does. Section 6.1 names the one contract month
(2026-04, GCJ6) where the un-adjusted answer is itself a Friday, and the two contract months
(2026-10 GCV6, 2027-12 GCZ7) where the option side needed a walk-back and the future's behavior in
that situation is unverified here. Read `calculate_expiry`'s body, or find the exchange's own LTD
listing for those three months, before trusting a generated value for them.

### GC weekly options: Friday family (OG1-style) and Monday-to-Thursday families (G1M/G1T/G1W/G1R)

```
1. Take the target weekday (Friday, Monday, Tuesday, Wednesday, or Thursday) and calendar week.
2. If that weekday in that week is a business day, that is the termination date.
3. If it is a holiday, walk back one business day at a time until reaching a business day (sourced
   for the Friday family; assumed by analogy, not sourced, for the Monday-to-Thursday families).
```

**Edge cases:** only about 4 weeks of these are listed at any time (sourced), so a date computed for
6 months out does not correspond to a contract that exists yet; this is a listing-depth constraint,
not a termination-rule edge case, but a naive generator that does not also check listing depth will
produce dates for nonexistent contracts.

### ES and NQ quarterly option and future (shared rule, same termination day)

```
1. Take the contract quarter (March, June, September, December) and year.
2. Find the third Friday of that month (first Friday of the month, then add 14 calendar days).
3. If that Friday is a full exchange holiday, walk back to the preceding business day.
4. Return that date. It is simultaneously: the option's termination day, the future's Last Trade
   Date, the AM settlement day (Special Opening Quotation), and the quad-witch day.
```

**Edge case, the one this whole report found that was not in the task file:** step 3 fires twice in
this 24-month window, both times in June, both times because of Juneteenth, once because the plain
third Friday IS Juneteenth (2026) and once because the third Friday IS the NYSE-observed date of a
Juneteenth that falls on a Saturday (2027). A rule that only checks "is the third Friday itself a
named federal holiday" catches the first case and misses the second unless it also resolves weekend
holidays to their observed weekday first.

### ES and NQ serial monthly option (the other eight months)

```
1. Take the contract month (any month other than March, June, September, December) and year.
2. Find the third Friday of that month, holiday-adjusted the same way as the quarterly rule.
3. Return that date as the termination day, PM-settled, into the nearest actual quarterly future.
```

**Genuinely ambiguous, not resolved by this leg:** the exact termination TIME. Sources split between
3:15 p.m. CT (3 of 4 queries) and 4:15 p.m. CT (1 of 4). Section 2.2 carries this forward with 3:15
p.m. CT as the better-corroborated value, but flags it as needing direct rulebook confirmation before
being coded as a constant anywhere. This is different in kind from the AM/PM question, which is
settled (PM, unambiguously, across every source); only the exact clock time is in question.

### ES and NQ weekly Friday (EW-style), End-of-Month, and Monday-to-Thursday weeklies

```
1. Take the target weekday and week.
2. If that date would coincide with the month's own quarterly or serial Friday, no separate weekly
   contract exists that week (skip).
3. Otherwise terminate on that weekday at 3:00 p.m. CT / 4:00 p.m. ET, PM-settled, European-style.
4. If that date is a holiday, walk back to the preceding business day (assumed by analogy from the
   GC Friday-weekly rule and from the quarterly rule's own holiday clause; not independently sourced
   for this family, section 2.3 and 2.4).
```

**Edge case, worked in section 4.3:** the first Friday of July 2026 is the exchange-observed
Independence Day (July 3, 2026), so whichever weekly would have landed there terminates Thursday,
July 2, 2026 instead. This is the only such collision checked in this leg; a full 24-month, two-family
sweep for every Friday and every Monday-to-Thursday date against the section 5 holiday list was not
performed (section 4.3 explains why).

### Named ambiguities, gathered in one place

1. **The GC option walk-back loop's repetition is not stated as a loop in any sourced exchange text
   this leg found**, only demonstrated by the repo's own OGF6 test case and inferred from it. The
   exchange's contract specs describe the single-step clause; the double-application only appears
   because this leg extended the pattern to fit a case where it was clearly needed. Confirm this is
   really how the exchange applies it, not just how this repo's implementation applies it, if this
   report is ever the sole basis for a from-scratch reimplementation.
2. **Serial ES/NQ option termination time: 3:15 p.m. CT versus 4:15 p.m. CT is unresolved.**
3. **Whether MLK, Presidents, Memorial, Juneteenth, Independence-observed, and Labor Day count as
   non-business-days for CME's own rulebook purposes, as opposed to merely early-close trading days,
   is unresolved**, and it changes two specific dates in section 4.1 (OGJ7, OGM7). Thanksgiving and
   Christmas are settled by direct repo-test evidence; Good Friday and New Year's are well
   corroborated as full closures across sources; the other six are not.
4. **Whether the GC futures LTD rule carries its own Friday-or-holiday walk-back clause is
   unresolved** from the files this leg could read (section 6.1), affecting GCJ6, GCV6, and GCZ7.
5. **The Monday-to-Thursday GC weekly holiday clause, and the entire ES/NQ weekly-and-EOM holiday
   clause, are assumed by analogy to the one family that is actually sourced (GC's Friday weekly),
   not independently confirmed.**
6. **The CME-native versus CBOE-translated ES/NQ options calendar (section 3.4) is not an ambiguity
   in the published rule, but it is an ambiguity in which published rule applies to this repo's own
   live data**, and it should be resolved before the calendar module assigns an AM/PM flag to a live
   ES or NQ options expiration.
7. **The exact date OneChicago single-stock futures stopped trading, and the current status of any
   2026 relaunch, was not pinned down** (section 3.1); it does not affect any date in this report's
   table.

