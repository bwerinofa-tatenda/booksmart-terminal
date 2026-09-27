# Volume profile specialist: the upgrade design

**Date:** 2026-09-22. **Status:** final design, synthesis step 3 of 4, returned to the operator.
**Plan:** `tasks/vp-specialist-upgrade-2026-09-21.md`, deliverable 5. This document supersedes
that plan's section 14, which was draft 1. **Read with:** `docs/vp-doctrine-2026-09.md` (what the
practitioner does) and `docs/vp-gap-analysis-2026-09.md` (what BookSmart lacks, and the ranking).

Every recommendation here is mine. Nothing in it is built, and nothing gets built before the
operator's go-ahead in words. Evidence labels are the plan's: *measured* (a command ran and its
output is quoted in the plan's premises), *mechanism* (read in the code), *observed*, and
*convention* (a practitioner rule our tape hasn't tested). Premises 53 to 59 are new with this
design and sit in the plan's Premises table. The final pass of 2026-09-23 follows plan section 23:
it changes how R8 orders pivot types and places the absorption price with `BOOK-2` (sections 6 and
8). The evidence is premise 63 and premises 75 to 75b. The implementation plan's pass of the same
day moves R7's screen to net R after costs (section 5). The operator's ruling of 2026-09-25 applies
the flag rule to R3, so its screen orders the types and no longer decides which are stored, and
hands R7 option 1's situation to the candlestick specialist (sections 5 and 6).

## 1. The design on one page

1. **R6, the acceptance rule, comes first and is built in four steps**: the rule made a function
   of a fixed reference and of the quantity it counts, with defaults that reproduce today exactly;
   a replay that proves it reproduces the stored episodes; a joint fit of both numbers per product,
   scored on a held-out week; and only then the profile dimension's state (F8b), as its own
   decision because it makes the directive more active.
2. **The shipped rule doesn't judge the reference its gate names.** It judges the current CME
   session's own value area, which moves as the session trades. The prior day's value area, which
   D582's screen and draft 1 both assume, is held by the tracker and never passed to the rule
   (premise 56). So R6 adds the prior day's value area edges as a reference, and the replay scores
   both anchors on the same tape.
3. **Nothing that votes changes in place.** D589 reports the shipped rule's promoted filings as the
   one ledger group that beats its control, and recommends keeping them. D581 stopped that filing in
   production at the 2026-09-23 09:48:25Z recreate, carried by an unrelated deploy while D589's C1
   and Q1 were still unanswered, so whether the filing comes back is now the operator's open
   decision. The corrected rule ships as new instances that report state and aren't filed, whatever
   that answer is. The shipped instance is left to it.
4. **R7 option 1**, the repeat-call price test, isn't built on its own. The operator ruled on
   2026-09-25 that the planned candlestick specialist's entry deny covers its situation. How far
   the two overlap isn't measured (section 5).
5. **R3, the reference store, is second**: a persisted table keyed on the product. It opens with
   the types BookSmart already computes, and its lifecycle takes R6's accepted and reclaimed states.
6. **R4, the period profile, is third**, built from minute bars. It also carries the question R2
   left open: where each product's daily profile starts and ends. A screen answers it.
7. **R1 is context only**, **R8 is the ladder once R3 and R4 give it more than three numbers**, and
   the rest keep the gap analysis's one-line treatment.
8. **R2 and R7 option 2 aren't built.** Each failed its screen.

## 2. What changed from draft 1

| Candidate | Draft 1 (plan section 14) | This design | Why |
| --- | --- | --- | --- |
| R6 | Rank 3. Option 2, any reference, fed the prior day first. One volume floor per product, set as a share of time-of-day volume | Rank 1, built in four steps (section 4). Both numbers fitted together. The count corrected first. The shipped instance left alone while it votes | Screen D, plan sections 16 and 17, and premise 56 |
| R7 option 1 | Rank 4, together with option 2 | Not built on its own. The candlestick specialist's deny covers its situation | Screen B failed option 2. The ruling of 2026-09-25 |
| R3 | Rank 5, option 2 | Rank 2, option 2. The lifecycle takes R6's states. Every opening type is stored, and the screen orders them | The flag rule applies (ruling 2026-09-25) |
| R4 | Rank 6, option 1 | Rank 3, option 1, plus the profile boundary | R2's boundary half moved here |
| R1 | Rank 1, a counter-state test after a screen | Rank 4, context only | Screen A failed |
| R2 | Rank 2, option 3 with a GC study | Not built | Screen C failed to justify it |
| R8 | Rank 7 | Rank 5, unchanged options. Pivot types ordered by R3's screen, not by the census | Dependency, not value. The census can't order types (section 8) |

Draft 1's option 1 for R6 described the shipped rule as "today's developing value against the
prior day's value area". That was wrong twice: the rule reads neither the developing window nor the
prior day, only the session's own settled value area (premise 56).

## 3. Rules that hold for every candidate

Draft 1's seven rules stand. Two are sharpened and two are new.

1. **Screen first, then wire.** A new input is computed over stored data and scored against the
   forward tape before it touches a live signal. **Sharpened:** the pass condition is written down
   before the screen runs, as the gap analysis did for R1. There is no shadow period; stored history
   is the test set and the weekly signal review is the forward check.
2. **The profile stays a map and not a vote.** Decision A4 keeps it out of fusion. **Sharpened:** a
   profile state still reaches the directive without a vote, through R8's escape, the reversal
   invalidation, and the KEY EVIDENCE and KEY LEVELS sections (premises 18a to 18f). So a profile
   state that stops deferring is a change that makes the system more active, and it gets its own
   go.
3. **A new concern gets its own module.**
4. **Product-agnostic by construction.** Distances in ticks or in a multiple of the product's own
   range; thresholds as template keys behind dataclass defaults; no price from the corpus.
5. **A reference outlives a contract.** New stores key on the product and record the contract.
6. **Nothing depends on the specialist prompt**, which is off in production (premise 13).
7. **Deploy order.** A template key lands after the image that reads it, or behind a dataclass
   default, because `config/` is a live mount. A new table is a migration and an image rebuild.
   **Corrected 2026-09-23:** this rule said D589 held every deploy because any deploy from `main`
   would carry D581's filing guard. A deploy carried it anyway, at the 09:48:25Z recreate, so the
   hold no longer blocks anything it was written to block. A step here that needs a deploy waits
   for the operator's go and not for D589. Restoring the filing needs no deploy: the
   `file_break_accept` key in each template's `episodes` section takes effect on the next process
   start.
8. **New: the shipped configuration is the control.** Every replay runs the shipped rule as arm 0
   through the same harness, and the harness must reproduce the stored episodes before any other
   arm is read. A fit on a replay that doesn't reproduce production fits the replay.
9. **New: nothing that votes changes in place.** A corrected rule ships beside the input it
   corrects, and the old input goes only once whatever it feeds has been decided.

## 4. R6: the acceptance rule

### 4.1 What ships today

All *mechanism*, read in the code, except where marked.

- `ValueAreaAcceptanceTracker` closes one-minute bars on the trade clock. A minute that closes
  beyond the value area high or low starts or extends a run. The edge is anchored at the run's
  first close, because the value area moves minute to minute.
- **The value area is the current session's own**, computed over the tracker's bins since the
  daily reset at 17:00 New York time, overnight included (`tracker.py:91-92`,
  `_settled_value_area` at `:319-329`; the reset is `main.py:4595` and `:4620`).
  The prior day's value area is held in `_prior_day` (`:261-278`) and reaches `get_state` only.
  There is one construction site in `src/` (premise 56).
- Two gates decide acceptance: 2 closes and 150 contracts, the same on GC, ES, and NQ. Neither is
  a template key, so every product runs the dataclass defaults (premise 54). The 1,250 and 450 in
  the ES and NQ templates belong to the level-reaction monitor, not to this rule (premise 54a).
- The volume gate counts every contract printed in an accepting minute, including those printed
  back inside the value area (W14).
- Each run becomes a `BREAK_ACCEPT` episode. D581 turns the ledger's filing of it off by default,
  and that has been live since the 2026-09-23 09:48:25Z recreate (*measured* at 18:01:41Z:
  `file_break_accept` False in all three products). So its filings no longer vote, and an
  invalidated one no longer vetoes.
- The profile dimension never reads any of it. `classify_volume_profile` defers on every cycle.

The level-reaction monitor already counts the doctrine's quantity: per trade, only volume beyond
the level, inside a band of `acceptance_max_beyond_ticks` (`level_reaction.py:827-828` and
`_within_acceptance_band` at `:944-953`), with its own floor for each product (premise 55). The
profile rule borrowed the number and not the price test.

### 4.2 Decision A: what the volume gate counts

| Option | What it counts | For | Against |
| --- | --- | --- | --- |
| 1 | Volume printed beyond the reference, with no upper bound | The doctrine's quantity, time and volume at the new prices (plan section 17.1). A far excursion is more acceptance, not less | Distributions shift, so no stored number carries over. The fit has to be redone, which it has to be anyway |
| 2 | Volume beyond the reference, inside a band, as the level-reaction monitor does | One definition across two monitors | The band is a third number to fit, and the corpus gives no reason to stop counting past a distance |
| 3 | Every contract in an accepting minute, as today | No change | Counts volume the doctrine excludes. The error runs one way and grows with the minute's range |

**Recommendation: option 1.** The episode payload gains a field naming the count rule, so a query
can split the eras without a date boundary.

### 4.3 Decision B: which reference the rule judges

| Option | Reference | For | Against |
| --- | --- | --- | --- |
| 1 | The current session's value area, as today | No new input. It's what the stored episodes and D589's scores measure | It's not the doctrine's acceptance. A pre-existing level is the doctrine's subject (A3, A10), and this one is built by the move it judges |
| 2 | The prior day's value area edges only | The reference D582's screen names. Fixed during the test, so the edge anchoring isn't needed | One reference pair. The corpus runs the test at every reference |
| 3 | A rule over any fixed reference: the prior day's value area edges first, then the prior day's extremes, then R3's types as they arrive | Written once. R3's lifecycle and R8's branches read it. Each reference kind is screened on its own | Slightly more design up front |

**Recommendation: option 3**, each reference kind its own instance of one class, and each switched
on only after its own screen passes. The current session's instance stays as arm 0 of every replay
and keeps shipping unchanged (rule 9).

Reclaim, the doctrine's negation (A10), is the same test run back across the reference after an
acceptance. The doctrine's own row calls it that, and it needs no new numbers.

### 4.4 Decision C: the numbers

The corpus states no threshold for either gate (plan section 17.2), so both come from our tape,
and they're fitted together because the doctrine states them as one quantity (plan section 17.1).

| Option | Form of the volume floor | For | Against |
| --- | --- | --- | --- |
| 1 | Contracts, one number per product, as a template key | The level-reaction monitor's precedent. One number anyone can read | It doesn't follow the time of day, or a contract that thins before a roll |
| 2 | A share of the product's median volume for that minute of the day | Follows activity. Possibly one share for all three products | Needs a volume-by-time table kept current across rolls. Harder to read. Draft 1 recommended it without the evidence now in hand |

**Recommendation: option 1, with option 2 scored beside it in the same grid.** Option 2 replaces it
only if it wins on the held-out week, because three weeks of exact replay is thin evidence for a
form with a table behind it.

The close count is fitted in the same grid; plan section 16.2 measured it as the more binding
gate. The deadline leaves the fit list, because it decided 2 of 1,510 episodes, and its docstring
stops citing three to five closes. Shortening it is a separate decision with its own evidence
(W15).

### 4.5 The replay

**Data.** Two tiers, because stored trades are complete only recently (premises 53 to 53c).

- **The exact tier, since 2026-09-02.** September's stored trades carry 95 to 96% of the bars'
  volume and cover 98.2% of their minutes. About a quarter of ES and NQ volume and an eighth of
  GC's is synthetic `backfill_vp` rows, one per price per minute per side. That is exact for a
  one-minute rule: volume at each price comes from the trades and each minute's close from the
  bars. Sub-minute order and the aggressor are lost, and the rule reads neither. 2026-09-02 is also
  where the stored episodes begin carrying an observed payload, so the parity control and the fit
  share one window.
- **The bar tier, since 2026-07 for ES and NQ, and earlier for GC.** This is the window D582's screen
  names. Closes are exact. Volume beyond a reference is exact for a minute wholly beyond it and
  approximate for a minute that straddles it, spread over the bar's range. The exact tier measures
  that approximation on September, where both exist.

**Parity control.** Arm 0, the shipped rule, replayed over the exact tier, must reproduce the stored
`BREAK_ACCEPT` episodes in time, side, and verdict before any other arm is read. The pass mark is
fixed in the implementation plan before the run. I'd set it at nine in ten matched. A perfect
match isn't available: the live rule saw every print in order, the stored trades hold synthetic
minutes and miss about 2% of minutes, and after each restart the live profile was rebuilt by
replaying those same stored trades, both sources, from the session's open (premise 57).

**Arms.** The reference kinds of Decision B, crossed with the count rules of Decision A, over a
grid of close counts and floors per product, with both floor forms of Decision C.

**Scoring.** Screen A's barrier: the product's median stop and median first target, which are
equal, so the null is exactly 0.500 (plan section 15.1). After an acceptance, a trade in the
accepted direction; after a rejection or a reclaim, a trade the other way. The comparison is D582's:
continuation after acceptance against continuation after rejection, against the unconditional rate
at the same product and hour.

**Holdout.** A date split, the same for all three products. The fit sees 2026-09-02 to 09-17 and
the holdout is every session on or after 2026-09-18. ES and NQ are fitted on 09-02 to 09-11 only, because
the stored tape followed their September contracts to 09-18 while those contracts traded a
fraction of their normal volume (premise 59). An absolute floor fitted over those four sessions
would be fitted to a thinning contract.

**Pass conditions, written now.**

- A reference kind passes when its acceptances continue more often than its rejections on the
  holdout, and more often than the unconditional rate, with the three products agreeing in sign.
- A fitted pair replaces the defaults for a product only when it beats arm 0's numbers on that
  product's holdout.
- If the prior day's value area kind fails, D582's delete branch is reached. Section 9 item 7 says
  why that isn't automatic.

**Roll.** The stored ES and NQ tape switches to December contracts on 2026-09-17 in the evening
(premise 59). The replay drops any prior-day reference the old contract made for the first session
after a switch, until R3's roll rule exists.

### 4.6 Decision D: the state the profile dimension reports

This is F8b, the finding `classify_volume_profile` defers today.

| Option | What changes | For | Against |
| --- | --- | --- | --- |
| 1 | Nothing yet. The classifier keeps deferring. The acceptance state lives in the episode record and the weekly review | Nothing becomes more active | W1 stays open |
| 2 | The finding stops deferring. CONTINUATION when an acceptance beyond a reference stands, REVERSAL on a reclaim, BALANCE otherwise | Ends W1. Every dormant reader wakes (premises 18a to 18e) | More active: it can lift an R8 WAIT, and it moves a reversal's invalidation, which a trader acts on |
| 3 | Option 2, with R8's escape held shut until measured | Keeps the WAITs | An edit to the directive for a profile change, which is the wrong module |

**Recommendation: option 1 until the replay has run, then option 2 on its own go.** The exposure
is bounded and measured: since 2026-09-01, R8's WAIT fired on 15 of 1,045 stored directive cycles
(ES 2, GC 0, NQ 13), so that is the most a profile CONTINUATION could have lifted in that window
(premise 58). The replay reports how many of those 15 coincide with a live acceptance and what the
signals around them scored.

A rejection doesn't become REVERSAL. A one-minute poke back inside is exactly the object D582
found the stored episodes to be, and a reclaim needs an acceptance first, which is the doctrine's
stronger statement. Value that follows price or is left behind (A4) rides on the finding as a
described field and isn't tested, because it flagged 1 of 8 in the loss-run replay.

### 4.7 What R6 depends on in the break-and-accept work

- **D581**, the filing guard, has been live since the 2026-09-23 09:48:25Z recreate. R6 doesn't
  touch it.
- **D589's C1 and Q1** are unanswered, and the deploy they held has already happened. They now
  decide whether the filing comes back, which a template key does without a rebuild. R6 doesn't
  wait on them. Its first three steps need no deploy, and its fourth waits for the operator's go.
- **D582** gates break-and-accept on the screen in section 4.5. The pointer into the plan's
  sections 14.4 and 15.4 is written with this design.
- **D585** fires only if R6 turns filing back on for a product. This design doesn't, because the
  new instances ship as state and aren't filed.
- **D589's C5** fires when R6 lands, or on the next edit to `scripts/score_ledger_output.py`. If the
  replay reuses that script, the C5 fix lands in the same change.

### 4.8 R6's steps

1. The rule becomes one class over a fixed reference and a count rule, with defaults that
   reproduce today exactly. The current session's instance keeps its moving-edge anchoring. The
   existing tests pass unchanged, which is the resilience check for this prefactor. No deploy.
2. The price test lands behind the count-rule parameter, red test first: a minute that closes
   beyond the edge after printing most of its volume inside counts only what printed beyond.
3. The replay harness, the parity control, and the fit. Research, no deploy.
4. Passing reference kinds switched on as state, per product, through new keys in
   `VolumeProfileTemplate`. The deadline docstring corrected. Deploys on the operator's go.
5. F8b, on its own go.

## 5. R7 option 1: the repeat-call price test

**Not built on its own, by the operator's ruling of 2026-09-25.** The planned candlestick
specialist covers this situation with its gate H12 (deliverable 7 of
`tasks/candlestick-specialist-plan.md`): a LONG isn't emitted when the latest closed 15m candle is
SELLERS_IN_CONTROL, nor a SHORT when it's BUYERS_IN_CONTROL. So the screen below doesn't run. How
far the two overlap is *not measured and it matters*: H12 reads one closed 15m candle and applies
to every signal, while this test read the move since the first call and applied only to repeats,
so a slow drift against the side with no strong candle passes H12. It comes back, with its screen,
if the weekly review (D506) still shows same-side loss runs once H12 is live. The rest of this
section is the design it would come back as.

Before a second signal on the same side, price must not have moved against that side since the
first, over 30 minutes. It flagged 5 of the 8 loss-run signals and never the first of a run, in
sample. It reads no reference, so it's a run breaker and not the doctrine's effort against result.
It only ever withholds a signal.

**The screen, written now.** Over signals outside the in-sample week of plan section 13, with
outcomes from `signal_events`: flagged repeat signals must earn less net R per trade after costs
than unflagged repeat signals, with at least 30 in each group. Otherwise the screen reads
insufficient. The first-target rate is reported beside it. The operator ruled on 2026-09-23 that
a signal set is judged on expectancy per trade after costs, so a filter that removes losers but
also removes the larger winners doesn't pass. With 45 repeats outside the in-sample week, the
first run can't reach 30 in both groups, so it reads insufficient until more calls accrue. The
implementation plan carries the rule as I26.

**Recommendation:** build it only if that screen passes. It's small enough to be its own change,
and whoever takes it checks the signal review's work order first so it's built once (section 9,
item 4).

## 6. R3: the reference store

Draft 1's options stand: an in-memory registry, a persisted table keyed on the product, or more
tags on the existing key levels. **Recommendation: the persisted table.** It survives restarts and
rolls, every later screen reads it, and the lifecycle becomes a record.

- **Opening types:** the prior day's high, low, value area edges, and point of control; untouched
  prior points of control; the week and month extremes; and the session-group extremes.
- **Lifecycle:** untested, tested, accepted, reclaimed. Accepted and reclaimed are R6's states, so
  the store and the rule can't disagree.
- **Roll:** a level made on the old contract is moved by the spread at the last common minute.
- **Cost:** a migration and an image rebuild. It deploys on the operator's go.
- **Screen for each new type:** when price returns to it, does it respond more often than a
  matched random level at the same distance and age? Since the operator's ruling of 2026-09-25 the
  flag rule applies here, so every opening type is stored whatever its result. The response rate is
  the parameter that orders the types for R8 (section 8), and the evidence on whether a type
  carries from one product to another.
- **Not a type here: the absorption price.** 32 of 666 typed pivots are a level named for what
  order flow did there (*measured*, plan premise 63). It belongs to the book-liquidity specialist,
  as flag `BOOK-2` in `docs/trader-corpus-specialist-flags-2026-09.md`, because that's where the
  event that makes it is detected. This work doesn't build it. The table can hold it later without
  a new shape, since a row is a price, a kind, and a lifecycle.

## 7. R4: the period profile, and where a daily profile starts

Draft 1's options stand: bars alone, trades, or both. **Recommendation: bars alone**, one code path
for history and live, because the period structure is exact from bars and only the volume at each
price is approximate. Each structure has a definition in ticks, set from the doctrine's
conventions and then screened with R3's return-response test.

**The boundary question.** Screen C tested opening ranges only, so where each product's daily
profile should start and end is still *not measured and it matters*, most of all for GC (W7).

| Option | Profile boundary | For | Against |
| --- | --- | --- | --- |
| 1 | The CME day, as today | No change | Mixes the overnight into the regular session on ES and NQ |
| 2 | A second profile for the New York regular session | The corpus's own profile | For GC that window holds 42.3% of the volume (premise 17) |
| 3 | Both computed, and the return-response screen decides whose value area edges and points of control R3 stores, per product | The measurement decides | Two profiles for each product until it has |

**Recommendation: option 3.** R4 computes periods from bars, so a second boundary costs a window
and not a tracker.

## 8. The rest

| Rank | Candidate | Design |
| --- | --- | --- |
| 4 | R1 (timeframe state) | Daily, weekly, and monthly state with the price that ends each. It's context for the digest and the brief. Screen A failed, so it's not an input to the directive. Its wording in the brief is the operator's |
| 5 | R8 (the pivot and the ladder) | Draft 1's options stand: the brief only, then signal geometry after its screen, then the conditional side only if a screen shows a spread. The pivot is chosen by rule: the type's response rate from R3's screen, then untested before tested, then distance. The pivot census isn't in the rule (below). A branch is confirmed by R6's acceptance at the pivot, which is where G8's role now rests |
| 6 | R10 (VWAP and the afternoon correction) | Anchored on the shared New York session, which for GC is a default and not a measurement |
| 7 | R9 (gap and open rules) | The same anchor. Whether they carry over to gold isn't measured |
| 8 | R5, composites | 5-day and 20-day only, on the snapshots that exist. It waits for R3's roll rule |
| 9 | R14, chart fields | Waits for the operator's design call |
| 10 | R12, the sibling index | ES and NQ only, once R3 exists on both |
| 11 | R13, the prompt | Last, from the doctrine the operator has read |
| 12 | R11, the range model | Deferred until R8's rungs prove to need a bound |
| Not built | R2, R7 option 2 | Each failed its screen (plan section 15) |

**Why R8 doesn't rank pivots by the census.** Draft 1 took the order from the pivot census. The
read census (plan section 23.1) can't carry that order, pooled or recent:

| Option | Order from | For | Against |
| --- | --- | --- | --- |
| 1 | The pooled census, spike base first | The largest sample, 666 posts | It describes 2024. The spike base is 54 of 212 typed posts in 2024 and 11 of 174 in 2026, a fall no sampling error explains (Fisher p 2.6e-07, *measured*, plan premise 75a) |
| 2 | The 2026 census | Current practice | The seven types that lead 2026 can't be told apart (uniformity p 0.82), and in a bootstrap each one's rank spans six places or more (*measured*, premise 75) |
| 3 | R3's screen: how often price responds at each type, against a matched random level, per product | Measured on our tape and our products, and R3 runs the screen anyway | Waits for R3, which R8 already needs |

**Recommendation: option 3.** The census also can't separate a type the practitioner preferred from
a type that was simply there more often: it records the pivot that was named and not the others on
the chart that day (*mechanism*, premise 75b). The census keeps two jobs. It decides which types R3
screens at all, and it's the evidence the doctrine cites for each one.

## 9. What comes back to the operator

1. **The go-ahead, and how far down the layers it reaches** (section 10).
2. Closed by screen A: R1 is context.
3. Closed by screen C: GC keeps the shared New York session.
4. Closed by the ruling of 2026-09-25: R7 option 1's situation goes to the candlestick
   specialist's H12 deny (section 5).
5. **R8's wording in the brief, and whether the chart shows the ladder (R14).**
6. **The three texts:** the doctrine, the gap analysis, and this design.
7. **New: D582's delete branch.** D582 says to delete break-and-accept if the prior-day screen
   shows no spread. But the shipped instance judges a different reference (premise 56), and D589
   reports its promoted filings as the one ledger group that beats its control. My recommendation
   is that a failed screen retires the reference kind it tested and leaves the shipped instance's
   fate to D589's C1 and Q1, which since 2026-09-23 also decide whether its filing comes back.
   Deleting it would remove substantial logic I didn't write, which is a stop condition, so it's
   the operator's.
8. **New: F8b as its own go**, once the replay has reported the overlap with R8 (section 4.6).
9. **New: whether newer plans join the corpus.** The corpus's uses outside this design are listed
   once, in section 11 of `docs/trader-corpus-specialist-flags-2026-09.md`. The first of them tests
   the author's own ES pivots on our tape, and its 45 same-contract pivots grow only with newer
   posts.

## 10. The order of work, in layers that each work end to end

| Layer | Contents | Touches live signals | Needs |
| --- | --- | --- | --- |
| 1 | R6 steps 1 and 2: one class over a reference and a count rule, defaults unchanged, and the price test behind its parameter | No. Nothing deploys | Nothing |
| 2 | R6 step 3: the replay, the parity control, and the fit | No. Research | Layer 1 |
| 3 | R6 step 4: passing reference kinds on as state. R3's table, its opening types, and its backfill | No | Layer 2. A deploy, on the operator's go. One migration |
| 4 | F8b | Yes, more active, bounded by premise 58 | Layer 3, and its own go |
| 5 | R4 from bars, with the boundary screen. R1 as context | No | R3 |
| 6 | R8 option 1, then option 2 after its screen. R10 and R9 | Option 2 does | R3, R4, and the operator's wording |
| Later | R5, R14, R12, R13, R11 | Varies | Section 8 |

## 11. What this design doesn't claim

- That any of it has an edge. Every rule is *convention* until its screen runs, and the month's
  signal diagnosis found nothing that beats a coin.
- That the stored episodes measure the doctrine's acceptance. They measure excursions from the
  session's own value area, with a count that includes inside volume.
- That three weeks of exact replay is enough. The bar tier widens the window for D582's screen and
  approximates the one quantity the price test corrects; the exact tier measures how much.
- That D589's figures are replicated here. They're that task's, cited as reported.
- Anything about cost in days.
