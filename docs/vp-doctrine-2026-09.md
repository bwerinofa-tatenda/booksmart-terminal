# Volume profile doctrine, draft 1 (2026-09-21)

Deliverable 3 of `tasks/vp-specialist-upgrade-2026-09-21.md`. It is written from the concept
register, `tasks/vp-concept-register-2026-09-21.md`, and it changes no code, prompt, or config.

## How to read this

- The register states each concept once. This document does not restate them. It puts them in the
  order a trader uses them, says what each one needs before a machine can observe it, and says
  what changes between GC, ES, and NQ.
- A rule is cited as `id (posts, example date)`. The id points at the register row, the count is
  the number of posts out of 1,271 that use the concept, and the date is a post under
  `docs/volumeprofiledocs/text/` that explains it well.
- **Every rule here is *convention*.** It is what one practitioner does on ES. Nothing in it is
  *measured* on our tape. Where a rule is only useful if a number holds on our products, the text
  says *not measured and it matters*.
- No price from the corpus is carried. The corpus supplies the method, and our own tape supplies
  the levels.
- Draft 1 is built on register v1 plus the provisional calls in its last section. The residual
  harvest stood at 3 of 15 batches when it was written. Section 10 says what the rest of it can
  still change.
- ⚠️ **The harvest has since closed at 15 of 15, and register v2 is written**, 2026-09-22. Every
  provisional call this draft leans on survived: C10, G10, H6, H7, and family `I` are all rows in
  v2, and family `I` is larger than the draft's 12 rows suggested. Eleven further rows arrived that
  this draft does not carry, of which **G11** (a level's first job is to say where a scenario is
  wrong, 116 posts) and **D15** (resting book liquidity does not by itself make a level, though it
  can confirm one) are the two a reader should know are missing here. Nothing in this draft is
  contradicted by v2. It is incomplete rather than wrong, and the synthesis reserved for Fable by
  the ruling of 2026-09-22 is what folds the eleven in.

## 1. The method on one page

The practitioner does not read a profile and vote a direction. He runs the same procedure every
day and every week:

1. **State each timeframe.** Daily, weekly, and monthly bars are each either one-time framing in
   one direction or in an N-bar balance, and each state has one price that ends it.
2. **List and rank the references that earlier sessions left behind.** Distributions and the low
   volume between them, single prints, poor and excess extremes, gaps, spike bases, untested
   overnight extremes, prior value, composite value.
3. **Choose one pivot from those references, and ladder targets either side.** Above the pivot
   favours strength and below it favours weakness. Each target is reached by accepting beyond the
   one before it.
4. **At each level, test acceptance against rejection.** Time and volume beyond the level, 30-minute
   closes, value that follows price. Read the test through effort against result and through what
   each side allowed.
5. **Apply the conditional rules.** Balance rules, gap rules, spike rules, the afternoon
   correction, liquidation breaks, no chasing beyond the last target.

Two facts about the corpus set the weight of each step. The daily frame (pivot, ladder, no
chasing, cross-market confirmation) is 45% of all sentences. And when the pivot is given a type,
the static profile levels supply only 10.1% of 734 typed pivots; the prior session's extremes,
spike base, distribution and balance edges, and afternoon correction supply most of the rest
(register, G1 census). **The method's weight is in structure left by prior sessions and in the
acceptance test. The point of control and the value area are one input to step 2.**

## 2. Step 1: the state of each timeframe

| rule | source | needs |
|---|---|---|
| One-time framing up is a run of bars with higher lows, and down is a run with lower highs. It is tracked on daily, weekly, and monthly bars. It ends at the prior bar's low (or high) | B1 (624, 2022-11-13) | Daily, weekly, and monthly bars for the traded contract |
| When the run ends, the timeframe is in balance. The balance is counted in bars and has a stated high and a stated low. Those two prices become references | B2 (796, 2022-11-17) | The same bars, plus the bar count since the run ended |
| An inside bar does not end the run, but it is traded with the balance rules and its own extremes are the edges | B3 (220, 2022-11-16) | The same bars |
| An outside bar that closes toward one side marks a failed move one way and initiative the other | B4 (78, 2022-12-18) | The same bars |
| The same direction on all three timeframes is strength until a lower timeframe breaks first. A daily break is read for whether it also ends the weekly run | B5 (204, 2022-11-19) | The three states side by side |
| A shorter balance inside a longer one gives the immediate trade. The longer one gives the target and the meaning of a break | B6 (55, 2023-06-04) | Nested balance ranges |
| A month that closes against the run puts the monthly bar back in balance until the range breaks (second-read nuance; the author notes that others count it differently) | B1, B2 | Monthly close |
| Across a contract roll the unadjusted chart shows a roll gap, so the counts are skewed for a while. The old contract's settlement is marked | B7 (150, 2023-03-12) | Roll dates and a stated rule for the join |

**Why this step matters to a machine.** The state is cheap to compute, it is unambiguous, and it
supplies the one thing the later steps lack: a default direction with a price that cancels it
(A6, 74 posts). Every later rule is read against it.

## 3. Step 2: the references, and how they rank

### References inside a session's profile

| rule | source | needs |
|---|---|---|
| The point of control is the fairest price of the period. With no initiative in the market it attracts price, and price tends to consolidate once it is tagged | D1 (493, 2022-11-13) | Session profile |
| A high volume node attracts price and marks balance. A low volume node separates two distributions, acts as support or resistance, and defines who is in control. A low volume area tends to fill to the next high volume area | D4 (463, 2022-11-13) | Nodes of the session and of the prior sessions |
| Directional moves often start from a high volume node, most of all where short-term and medium-term value coincide. Regaining or losing that node is each side's first objective | C9 (72, 2022-12-27) | Nodes plus the multi-day points of control |
| A trend day builds two or more distributions split by single prints. Holding the newest distribution is strength, and acceptance back into the older one is weakness. A quiet day after a trend day is digestion | D6 (710, 2022-11-20) | Distribution detection: separate volume clusters in one session with thin prices between them |
| Single prints mark the period where initiative entered. A strong market does not fill them. The period that made them is where change took place | D5 (456, 2022-11-17) | A time-at-price profile in 30-minute periods. A volume profile alone cannot show a single print |
| Fast, emotional moves leave poor structure. The stronger the trend, the less likely it is revisited soon, so it matters once weakness shows. A failure to fill it is strength, and a partial fill measures how weak the pullback was | D7 (497, 2022-11-14) | The same period profile, which shows thin or anomalous structure |
| The profile's shape names the participants. A P-shape is short covering, or an unfinished auction when it sits in an uptrend with no excess. A b-shape is long liquidation. The question after either is whether stronger hands replaced the ones flushed out | D11 (286, 2022-11-29) | Where the bulk of the session's volume sits relative to its range |

### References at a session's extremes

| rule | source | needs |
|---|---|---|
| An extreme with no excess is unfinished and likely to be revisited. Repeated poor lows in an uptrend say the sellers are weak. Several daily lows close together mark resting liquidity below, which makes the area weak and not supportive | D8 (287, 2022-11-13) | Period highs and lows at the extreme, and daily extremes across days |
| A tail of fast rejection at an extreme ends one auction and may start another. It stands until price is accepted back through it. Its midpoint is a reference | D9 (395, 2022-10-16) | The same period profile: a run of single prints at the extreme |
| An extreme without excess, or an overnight extreme never tested in the regular session, is carried forward until it is cleaned up | D10 (272, 2022-11-14) | A store of open references with a tested flag |
| A late move away from the day's value is a spike. The next session accepts it by holding beyond the spike base, or rejects it by trading back through the base | D12 (314, 2022-11-13) | The last periods of the session against that session's value area |

### References from earlier periods

| rule | source | needs |
|---|---|---|
| The prior day's and prior week's value area and point of control are standing references. Opening and building value inside or outside them frames the day | D14 (257, 2023-01-17) | Persisted daily and weekly profiles |
| A prior point of control that was never revisited stays a target. Several weekly ones stacked at one price are stronger than one | D3 (116, 2022-11-13) | Persisted daily and weekly points of control, each with a revisited flag |
| The 5-day, 20-day, and 90-day points of control stand for short-term, medium-term, and long-term value. A shift of the 5-day one toward a move confirms it. A price far from both is overextended and is not chased | D2 (373, 2023-04-02) | Rolling multi-day composites |
| Profiles are composed over the current balance, N days or weeks, the year to date, or from a major high. Their edges and nodes are pivots and targets | D13 (178, 2022-11-20) | Composites over an arbitrary date range |
| Model-derived weekly, monthly, and yearly extremes bound the expected range. Reached early they argue against chasing. A change in the bigger picture needs acceptance beyond one, preferably a close of that period beyond it | G4 (548, 2022-11-13) | The author's model is not published. An expected-range model of our own is the substitute, and its calibration is *not measured and it matters* |

### Gaps, the open, and the overnight session

| rule | source | needs |
|---|---|---|
| A true gap is a regular-session open completely outside the prior day's range. An open outside value but inside range is not one | E1 (409, 2022-11-15) | A regular-session definition per product (section 8) |
| A strong side does not let its gap fill. A prompt fill is the first sign of weakness, failure to regain the open is the second, and acceptance back inside the prior range is the worst outcome for the gap's side | E2 (377, 2022-11-22) | Gap edges, the open, the prior range |
| An unfilled gap stays a target and a reference. Consecutive gaps one way raise the odds of a correction | E3 (365, 2022-11-13) | A store of open gaps |
| One-sided overnight positioning tends to correct early in the regular session. The correction is not a reversal unless price is accepted back inside the prior day's range | E4 (178, 2022-11-17) | Overnight range against the prior settlement and the open |
| The open is read against the prior day's range and value, the week's range, the balance, and the nearest distribution. The same level means different things depending on the side the market opens on | E5 (389, 2022-11-14) | The open's location against each reference |
| The overnight high and low are references for the regular session. A holiday session is treated as overnight | E6 (748, 2022-11-17) | Overnight range per product, plus the exchange calendar |
| The first hour's range is the initial balance. A narrow one, a failure to gain traction outside it, or an extension beyond it, characterises the day. Its edges are pivots | E7 (386, 2022-11-28) | The first hour of the regular session per product |

### How the references rank

The corpus does not give a formula for ranking. It gives three things that together do the work:

- **Confluence.** A level gains weight when independent references coincide (G6, 556 posts). The
  author adds that no single input decides: a level, or a correlation, is one piece of information.
- **Freshness and completion.** An untested reference outranks a tested one (D3, D10, E3), and a
  level weakens each time it is tested (F11, 143 posts).
- **What the author picks.** The pivot census is a revealed ranking: prior extremes 21.3%, spike
  base 13.4%, distribution edge 10.2%, balance edge 9.1%, afternoon pullback level 7.1%, value
  area edge 6.4%, low volume node 5.6%, initial balance edge 5.4%, and high volume node 3.7%. The last two
  rows include a single period's extreme and the point of control. Whether the same order earns its place on GC, ES, and NQ is *not
  measured and it matters*.

## 4. Step 3: the pivot and the ladder

| rule | source | needs |
|---|---|---|
| Each day and each week has one pivot, taken from a structural reference. Above it favours strength, below it favours weakness | G1 (1,167, 2022-11-13) | The ranked references of step 2 |
| From the pivot there are two or three targets each way. Each is reached by breaking the one before it and holding beyond it. The last is reached only under sustained pressure | G2 (1,160, 2022-11-15) | The same references, ordered by price |
| Beyond the final target the move is not chased and profits are booked, even if the move continues | G3 (956, 2022-11-15) | The ladder's last rung |
| Support and resistance are zones and not lines, usually ending at an extreme. Each is crucial for one side to defend | G5 (636, 2022-11-13) | A width per level |
| Each plan states what buyers need and what sellers need around one line, so either outcome is prepared for | H3 (448, 2022-11-13) | The pivot, stated two-sidedly |
| The target expectation is set by context. A slow grind or a counter-trend trade gets modest targets, and a favourable context is the case for leaving runners (provisional G10) | 3 harvest rows | Step 1 state plus the day type |
| After a clean break of a balance the targets are 50% and 100% of its range, projected from the broken edge | C4 (87, 2023-01-04) | The balance range |

**The pivot is a conditional, not a forecast.** The plan never says the market goes up. It says
which side has the easier trade above the line and which below it, and what each side must do
next. A signal or a brief built on this doctrine states the line and both branches.

## 5. Step 4: the acceptance test

| rule | source | needs |
|---|---|---|
| A price is accepted when time and volume build there, and rejected when price leaves it quickly. Every break is watched for continuation or the lack of it | A3 (1,003, 2022-11-13) | Time and volume beyond a level |
| A level is broken by 30-minute closes and by value building beyond it, not by tails through it | G7 (174, 2023-01-02) | 30-minute closes, and the developing value area |
| A break is negated when the broken level is reclaimed and held | A10 (844, 2022-11-13) | The same test, run in reverse |
| After a directional move, the test is whether the value area and the point of control migrate with price. Value left behind says the move is likely to retrace | A4 (373, 2022-11-27) | Developing value against the prior session's value |
| Aggressive effort that fails to move price is information for the other side | A9 (315, 2022-11-15) | Signed aggression against price progress |
| Aggressive orders absorbed again and again by passive orders at a level that already matters precede a move the other way. Resting liquidity is not support on its own: the reaction decides, and the pullback after the first bounce is where it shows | F3 (258, 2022-11-24) | Absorption events located at step 2 references |
| Delta and the footprint are weighed by their result. Heavy aggression that goes nowhere becomes fuel for the other side | H4 (424, 2022-11-06) | Delta at a level, and the move that followed |
| Footprint imbalance levels are intraday references, read by how price reacts on the return (provisional H7) | 19 posts | Per-price buy and sell volume |
| A side's strength is inferred from what it failed to prevent: a gap filled, a level lost, structure left unfilled | H2 (658, 2022-11-17) | The event log of step 2 references: filled, lost, held |
| For one event, the reactions open to one side are ranked from strongest to weakest, and the one that happens measures that side (provisional H6) | 60 posts | The same event log, with an ordering per event type |
| A level weakens each time it is tested. When it gives way, a jump in pace shows stops being run, and a move without pace shows no initiative | F11 (143, 2022-11-16) | A test count per level, and trade pace |

**Outside the daily frame, this is the step the corpus returns to most.** A3 is used in 1,003 of
1,271 posts, A10 in 844, and H2 in 658. It is also where BookSmart's existing
inputs are strongest, because delta, absorption, and book liquidity are already measured. The
doctrine's demand is that those inputs are read **at a reference from step 2**, not on their own.

## 6. Step 5: the conditional rules

### Balance rules

| rule | source |
|---|---|
| Inside a balance the expectation is two-sided, responsive trade, and the first guideline is to fade the extremes. The default trade out of it is with the break, then monitor for acceptance | C1 (218, 2023-02-12) |
| The edges are support and resistance until proven otherwise. Opening at an edge needs initiative to break it | C3 (597, 2022-11-14) |
| A break that does not continue is a failed breakout. It targets the opposite side, often a full traverse, and traps the inventory that went with the break | C2 (517, 2022-12-09) |
| A breakout after consolidation at the edge is stronger than one that arrives after a long run. A break against the broader tone fails more often. A lacklustre breakout that leaves a poor extreme is suspect | C5 (48, 2024-01-10) |
| The side against the trend wants an immediate continuation that fails. An immediate pullback without a failed break tends to meet reloading trend traders | C6 (95, 2022-12-18) |
| A break leaves everyone who traded inside the balance on the wrong side. The size of that inventory is part of the case for continuation, or for the squeeze if the break fails | C7 (202, 2022-11-24) |
| Acceptance back inside a value area targets the other side of it. This holds for a day's, a week's, a composite's, or the year's | C8 (201, 2022-12-29) |
| A balance that holds without breaking is more likely to fill its poor structure than to break out (provisional C10) | 2 harvest rows |

### Trend, location, and timing rules

| rule | source |
|---|---|
| A consolidation after a breakout keeps the breakout's direction as the default. The default is dropped only on acceptance back inside the prior balance | A6 (74, 2022-11-29) |
| A pullback or a fill of structure is not bearish on its own. The tone shifts only on acceptance back inside the prior balance or the lower distribution | A8 (214, 2022-11-20) |
| Resistance is where longs take profit, not where they start. Do not sell in the hole or buy the high of an emotional move. The faster price reaches a level, the more caution for a late entry. A lack of confirmation warns of a reversal as well | F7 (1,010, 2022-11-13) |
| Fading a trend is allowed only on evidence that the trending side failed, not on price alone | F8 (214, 2022-11-15) |
| When the context favours one side, the easier trade is the pullback with that side | B1 fold, F1 |
| When one side controls the day, the afternoon counter-move is an inventory correction that offers a with-trend entry, best with VWAP confluence. That level is then a reference for the following days | F1 (217, 2022-11-28) |
| Sharp liquidation drops in a bullish context are normally bought, so they are not chased unless they take out support, and profits on them are booked early. A break that stops at an obvious visual reference points at weak longs and not at strong sellers. The mirror holds for short-covering rallies | F2 (375, 2022-11-14) |
| On a trend day, consolidation at the extreme tends to resolve with the trend. A market that moved too far too fast slows down, and fading it is as poor as chasing it | F4 (28, 2023-09-19) |
| The close relative to the day's value and to the final target is information for the next day. A first close beyond a final target after a long run without one is a change in dynamics | F6 (167, 2023-12-07) |
| The full-session VWAP is a pullback reference on a directional day. Weekly, monthly, and anchored VWAPs are swing references | F9 (219, 2022-12-28) |
| Data releases and central bank days raise the odds of moves beyond the targets. The plan stays valid, but size and patience change, and positions are flattened before a major release | F10 (382, 2022-12-11) |
| The regular session is read in lettered 30-minute periods. The period where change took place, and the last period's behaviour, are named references | F5 (732, 2022-11-06) |

## 7. The reading that runs through every step

| rule | source |
|---|---|
| A market is in balance or moving to find value. Fading works in balance and stops working once a move away gains acceptance. The fade that worked for two days fails on the third | A1 (331, 2022-10-16) |
| Buying below value and selling above it is responsive and expected. Buying above value and selling below it is initiating, and it is what breaks a balance. When short-term value sits above price, the absence of initiating sellers is enough to bring in responsive buyers | A2 (994, 2022-11-15) |
| One side holds short-term control relative to a named reference. Control changes only when that reference is lost with acceptance | A5 (217, 2022-11-14) |
| In balance the auction waits for new information. Conflicting reads are stated as conflicts and resolved by where value develops next | A7 (144, 2023-03-26) |
| Moves driven by short covering or weak short-term traders do not shift value and do not last. A flush can strengthen a market by replacing weak holders with strong ones | H1 (311, 2022-11-19) |
| An uneventful day with unchanged context needs no trade and no new analysis. No interest in longs is not a reason to look for shorts | H5 (484, 2022-11-15) |

**Two of these bind the output as well as the analysis.** A7 says a conflict is reported as a
conflict. H5 says that no read is a valid read. A system that must always print a direction
cannot follow either.

## 8. What changes between GC, ES, and NQ

The concepts carry over unchanged. What does not carry over is every term that assumes a cash
equity session. Each needs one definition per product before any rule that uses it can be built.

| term the corpus assumes | rules that depend on it | what must be defined per product |
|---|---|---|
| Regular session and overnight session | E1 to E7, D10, D12, F1, F5, F6 | ES and NQ: the cash index hours. GC has no cash session. The candidates are the COMEX day session or a volume-defined active window. Which one makes gaps, initial balance, and the closing spike behave as the doctrine says is *not measured and it matters* |
| Session for one profile | D1, D4 to D12, D14 | The corpus profiles the regular session and treats overnight separately. A single CME-day profile mixes the two |
| 30-minute lettered periods | D5, D7, D9, F5, G7 | Period boundaries anchored at the regular-session open |
| The close and the settlement | D12, F6, B7 | Settlement time differs by product |
| Bin size | D4, D5, D8 | Already per product in our config. Single prints and poor extremes need a bin that is fine enough to show them |
| Contract roll | B7, D2, D3, D13 | ES and NQ roll quarterly, GC on its own active-month cycle. Every multi-day composite and every bar count crosses rolls |
| Cross-market confirmation | G8 (965 posts), G9 (217 posts) | G8 is the volatility index, deferred by D577. G9 compares related indices at matching references, which ES and NQ can do for each other. Whether GC has a useful counterpart is a gap-analysis question |
| Model-derived extremes | G4 | The author's model is unpublished, so this is a build and not a port |

## 9. What this doctrine asks of any system that follows it

These follow from sections 1 to 7 and are stated here so the gap analysis has something to test.

1. **Structure is remembered across sessions.** Most references in step 2 are made in one session
   and used in later ones, with a flag for tested, filled, or negated.
2. **Levels come with their origin.** A level's meaning depends on what made it (a spike base, a
   poor low, a gap edge), so a list of prices without types loses the doctrine.
3. **Direction is conditional on a line.** The output is a pivot, two branches, and what each side
   needs next.
4. **Order flow is read at a reference.** Delta, absorption, and pace are evidence in the
   acceptance test. Away from a reference they are not part of the method.
5. **Context sets the expectation.** Timeframe state and day type decide whether to fade or follow,
   and how far a target may be set.
6. **No read is a valid output, and a conflict is reported as one.**

## 10. Practice, and what is still open

**Practice (provisional family `I`, 12 harvest rows so far).** Preserve capital first. Adapt,
because conditions change under a working tactic. There is always another session. Review the
mistake and do not dwell on it. These carry no market input, so no rule is built on them. They
belong to the manuals and to the tone of a brief.

**Still open.**

- ✅ **CLOSED 2026-09-22.** The harvest ran to 15 of 15 and register v2 is written. The estimate
  here was 100 rows to adjudicate and it was 201; the prediction that most would restate family `I`
  and the listed folds held. All five provisional rows were confirmed and none dropped. Eleven
  further rows arrived, listed in the note at the head of this file.
- ✅ **CLOSED 2026-09-22, and the second half of what this item said is REFUTED.** The captures
  stand at 628 of 1,643 and are stopped, not running: the harness killed the pass for host memory.
  The saturation curve redone at 628 still says they add almost no vocabulary the text lacks.
  ⚠️ **They do NOT supply the pivot type for the 272 posts, which this item asserted and nobody
  had tested.** The chart labels the pivot with a price rather than with the reference it is taken
  from, and 431 of the 496 captures giving it a legible price carry no second label at that price,
  so the type cannot be matched out of the chart. **So the revealed ranking in section 3 is not
  going to move by a few points; it is final over the 734 posts that state the type, and the 272
  are posts where nothing records it.** Section 18.3 of
  `tasks/vp-specialist-upgrade-2026-09-21.md`.
- Every *not measured and it matters* line above is a study for phase 5 or later, not a claim.
