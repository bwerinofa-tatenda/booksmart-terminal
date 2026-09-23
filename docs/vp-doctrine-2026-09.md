# Volume profile doctrine (2026-09-22)

Deliverable 3 of `tasks/vp-specialist-upgrade-2026-09-21.md`, final version. It is written from
concept register v2, `tasks/vp-concept-register-2026-09-21.md`, and from the measurements in
sections 13, 15 to 18, and 23 of that plan. It changes no code, prompt, or config.

## How to read this

- The register states each concept once. This document doesn't restate the register. It puts the
  concepts in the order a trader uses them, says what each one needs before a machine can observe
  it, and says what changes between GC, ES, and NQ. Each of the register's 88 rows is stated once,
  in sections 2 to 8.
- A rule is cited as `id (posts, example date)`. The id points at the register row, the count is
  the number of posts out of 1,271 that use the concept, and the date is a post under
  `docs/volumeprofiledocs/text/` that explains it well. D15 and I1 have no clearest example in the
  register, so their date is the first post that uses the concept.
- **Every rule in sections 1 to 8 is *convention*.** It is what one practitioner does on ES. Where
  a rule is only useful if a number holds on our products, the text says *not measured and it
  matters*.
- **Section 10 is the only place a *measured* label appears.** It holds what our own tape has said
  about some of these rules so far. A measurement there doesn't relabel the rule it tests: a rule
  that failed a screen is still the practitioner's rule, and what failed is that rule, in the form
  screened, as an edge on our tape.
- No price from the corpus is carried. The corpus supplies the method, and our own tape supplies
  the levels.
- Draft 1 of 2026-09-21 was built on register v1 and a set of provisional calls. This version
  carries all 88 rows of v2, the 26 folds that sharpened existing rows, and the layer 0 results.
  Every provisional call in draft 1 survived as a v2 row, and nothing in draft 1 was contradicted.
- The final pass of 2026-09-23 follows plan section 23: the pivot census read by hand in full
  (section 3), the imbalance labels in the images recounted (H7, A1, D11), and the closed capture
  (section 12).

## 1. The method on one page

The practitioner doesn't read a profile and vote a direction. The same procedure runs every day and
every week:

1. **State each timeframe.** Daily, weekly, and monthly bars are each either one-time framing in
   one direction or in an N-bar balance, and each state has one price that ends it.
2. **List and rank the references that earlier sessions left behind.** Distributions and the low
   volume between them, single prints, poor and excess extremes, gaps, spike bases, untested
   overnight extremes, prior value, composite value, and prices where aggressive orders were
   absorbed.
3. **Choose one pivot from those references, and ladder targets either side.** Above the pivot
   favours strength and below it favours weakness. Each target is reached by accepting beyond the
   one before it. Every level on the ladder also says where a scenario is wrong, and the ladder is
   filtered by the trend before it's traded.
4. **At each level, test acceptance against rejection.** Time and volume at the new prices,
   30-minute closes, value that follows price. Read the test through effort against result and
   through what each side allowed.
5. **Apply the conditional rules.** Balance rules, gap rules, spike rules, the afternoon
   correction, liquidation breaks, no chasing beyond the last target.

Around all five runs a reading that never switches off: whether the market is in balance or
looking for value, whether activity is responsive or initiating, and the standing option of doing
nothing (section 7).

Two facts about the corpus set the weight of each step. The daily frame (pivot, ladder, no
chasing, cross-market confirmation) is 45% of all sentences. And when the pivot is given a type,
the static profile levels supply only 9.9% of 666 typed pivots; spike bases, prior extremes,
distribution edges, the afternoon correction, and the initial balance supply most of the rest
(section 3). **The method's weight is in structure left by prior sessions and in the acceptance
test. The point of control and the value area are one input to step 2.**

## 2. Step 1: the state of each timeframe

| rule | source | needs |
|---|---|---|
| One-time framing up is a run of bars with higher lows, and down is a run with lower highs. It's tracked on daily, weekly, and monthly bars, and it ends at the prior bar's low (or high). When the context favours one side, the easier trade is the pullback with that side | B1 (624, 2022-11-13) | Daily, weekly, and monthly bars for the traded contract |
| When the run ends, the timeframe is in balance. The balance is counted in bars and has a stated high and a stated low. Those two prices become references | B2 (796, 2022-11-17) | The same bars, plus the bar count since the run ended |
| An inside bar doesn't end the run, but it's traded with the balance rules and its own extremes are the edges | B3 (220, 2022-11-16) | The same bars |
| An outside bar takes both prior extremes and closes toward one side. It marks a failed move one way and initiative the other | B4 (78, 2022-12-18) | The same bars |
| The same direction on all three timeframes is strength until a lower timeframe breaks first. A daily break is read for whether it also ends the weekly run | B5 (204, 2022-11-19) | The three states side by side |
| A shorter balance inside a longer one gives the immediate trade. The longer one gives the target and the meaning of a break | B6 (55, 2023-06-04) | Nested balance ranges |
| A month that closes against the run puts the monthly bar back in balance until the range breaks. This is a nuance from the second read, and the practitioner notes that others count it differently | B1, B2 | Monthly close |
| Across a contract roll the unadjusted chart shows a roll gap, so the counts are skewed for a while. The old contract's settlement is marked, because roll gaps tend to fill | B7 (150, 2023-03-12) | Roll dates and a stated rule for the join |

**Why this step matters to a machine.** The state is cheap to compute and unambiguous, and it
supplies what the later steps lack: a default direction with a price that cancels it (A6, section
6). Every later rule is read against it. On our tape the state has shown no directional
information out of sample (section 10.1), so a machine uses it the way the practitioner does, as
the frame the other rules are read in, and not as a vote.

## 3. Step 2: the references, and how they rank

### References inside a session's profile

| rule | source | needs |
|---|---|---|
| The point of control is the fairest price of the period. With no initiative in the market it attracts price, and price tends to consolidate once it's tagged | D1 (493, 2022-11-13) | Session profile |
| A high volume node attracts price and marks balance. A low volume node separates two distributions, acts as support or resistance, and defines who is in control. A low volume area tends to fill to the next high volume area | D4 (463, 2022-11-13) | Nodes of the session and of the prior sessions |
| Directional moves often start from a high volume node, the centre of a balance. Regaining or losing that node is each side's first objective | C9 (72, 2022-12-27) | Nodes plus the multi-day points of control |
| A trend day builds two or more distributions split by single prints. Holding the newest distribution is strength, and acceptance back into the older one is weakness. A quiet day after a trend day is digestion, not failure | D6 (710, 2022-11-20) | Distribution detection: separate volume clusters in one session with thin prices between them |
| Single prints mark the period where initiative entered, and they separate distributions. A strong market doesn't fill them, and filling them is a technical fill. The period that made them is where change took place. A single print functions as a gap does, so the gap rules (E2, E3) apply to it | D5 (456, 2022-11-17) | A time-at-price profile in 30-minute periods. A volume profile alone can't show a single print |
| Fast, emotional moves leave poor structure. The stronger the trend, the less likely it's revisited soon, so it matters only once weakness shows. A failure to fill it is strength, and a partial fill measures how weak the pullback was. Repair generally counts only in the regular session, though an overnight fill carries some weight, and a reference being cleaned up gives opportunity in either session | D7 (497, 2022-11-14) | The same period profile, which shows thin or anomalous structure, plus a session boundary |
| The profile's shape names the participants. A P-shape is short covering, or an unfinished auction when it sits in an uptrend with no excess, and it's read as a bullish imbalance until proven otherwise. A b-shape is long liquidation. The question after either is whether stronger hands replaced the ones flushed out | D11 (286, 2022-11-29) | Where the bulk of the session's volume sits relative to its range |

D7 carries a tension on purpose. Four posts restrict repair to the regular session and one allows
either session. Both are stated, because the corpus holds both.

D11's imbalance clause is one-sided on purpose. A P-shape shares a sentence with "imbalance" in 11
of the 84 posts that name one; a b-shape does in none of its 55, so the b-shape keeps its reading as
long liquidation only (plan section 23.3).

### References at a session's extremes

| rule | source | needs |
|---|---|---|
| An extreme with no excess, several bars or days ending at nearly the same price, is unfinished and likely to be revisited. Repeated poor lows in an uptrend say the sellers are weak. Several daily lows close together mark resting liquidity below, which makes the area weak and not supportive | D8 (287, 2022-11-13) | Period highs and lows at the extreme, and daily extremes across days |
| A tail of fast rejection at an extreme ends one auction and may start another. It stands until price is accepted back through it. Its midpoint is a reference. A change in conditions preferably waits until a well-auctioned extreme has formed | D9 (395, 2022-10-16) | The same period profile: a run of single prints at the extreme |
| An extreme without excess, or an overnight extreme never tested in the regular session, is carried forward until it's cleaned up. In a strong trend an overnight test can be enough | D10 (272, 2022-11-14) | A store of open references with a tested flag |
| A late move away from the day's value is a spike. The next session accepts it by holding beyond the spike base, or rejects it by trading back through the base | D12 (314, 2022-11-13) | The last periods of the session against that session's value area |

### References from earlier periods

| rule | source | needs |
|---|---|---|
| The prior day's and prior week's value area and point of control are standing references. Opening and building value inside or outside them frames the day. Reading the prior day's auction sets the expectation and shows where to adjust when it proves wrong | D14 (257, 2023-01-17) | Persisted daily and weekly profiles |
| A prior point of control that was never revisited stays a target. Several weekly ones stacked at one price are stronger than one | D3 (116, 2022-11-13) | Persisted daily and weekly points of control, each with a revisited flag |
| The 5-day, 20-day, and 90-day points of control stand for short-term, medium-term, and long-term value. A shift of the 5-day one toward a move confirms it. A price far from both is overextended and isn't chased. Value acts as a magnet once a directional move away from it fails | D2 (373, 2023-04-02) | Rolling multi-day composites |
| Profiles are composed over the current balance, N days or weeks, the year to date, or from a major high. Their edges and nodes are pivots and targets | D13 (178, 2022-11-20) | Composites over an arbitrary date range |
| Model-derived weekly, monthly, and yearly extremes bound the expected range. Reached early they argue against chasing. A change in the bigger picture needs acceptance beyond one, preferably a close of that period beyond it. An extreme is where the emotional cost of being wrong is smallest, whatever the timeframe | G4 (548, 2022-11-13) | The practitioner's model isn't published. An expected-range model of our own is the substitute, and its calibration is *not measured and it matters* |

### Gaps, the open, and the overnight session

| rule | source | needs |
|---|---|---|
| A true gap is a regular-session open completely outside the prior day's range. An open outside value but inside range isn't one | E1 (409, 2022-11-15) | A regular-session definition per product (section 9) |
| A strong side doesn't let its gap fill. A prompt fill is the first sign of weakness, failure to regain the open is the second, and acceptance back inside the prior range is the worst outcome for the gap's side. A gap that holds and goes keeps that side in control. A large gap tends to produce slow early trade while the market processes the overnight move | E2 (377, 2022-11-22) | Gap edges, the open, the prior range |
| An unfilled gap stays a target and a reference, named by its direction. Consecutive gaps one way raise the odds of a correction | E3 (365, 2022-11-13) | A store of open gaps |
| One-sided overnight positioning tends to correct early in the regular session. The correction isn't a reversal unless price is accepted back inside the prior day's range. After a notable overnight move, expectations are managed with extra caution | E4 (178, 2022-11-17) | Overnight range against the prior settlement and the open |
| The open is read against the prior day's range and value, the week's range, the balance, and the nearest distribution. The same level means different things depending on the side the market opens on. An open inside the prior value area argues for a choppy session | E5 (389, 2022-11-14) | The open's location against each reference |
| The overnight high and low, and all-time highs printed overnight, are references for the regular session. A holiday session is treated as overnight | E6 (748, 2022-11-17) | Overnight range per product, plus the exchange calendar |
| The first hour's range is the initial balance. A narrow one, a failure to gain traction outside it, or an extension beyond it, characterises the day. Its edges are pivots. A very wide initial balance sets up rotational trade for the rest of the session | E7 (386, 2022-11-28) | The first hour of the regular session per product |
| The overnight session can complete the day's targets before the regular session opens, and a large overnight move often leaves a quiet regular session with little follow-through. Reading only regular hours misses those days | E8 (53, 2023-11-13) | The overnight range against the day's ladder |

### What the book is good for

| rule | source | needs |
|---|---|---|
| Resting size in the book doesn't by itself establish support or resistance, though it can confirm that a level already matters. Thin liquidity is a reason to reduce activity, not a reason to trade | D15 (10, 2023-05-17) | Book depth at a reference from this section |

D15 and D8 read differently and agree. D8 says several daily lows close together mark resting
liquidity, which makes the area weak. D15 says resting liquidity doesn't make a level. Together
they say what the book is for: confirming a level that already matters, never creating one.

### How the references rank

The corpus gives no formula for ranking. It gives three things that together do the work:

- **Confluence.** A level gains weight when independent references coincide: moving averages,
  retracements, percentage correction levels, round numbers, prior all-time highs, VWAPs. No single
  input decides, and a level, or a correlation, is one piece of information (G6, 556 posts,
  2022-11-13).
- **Freshness and completion.** An untested reference outranks a tested one (D3, D10, E3), and each
  test weakens a level (F11, section 5).
- **What the practitioner picks.** The pivot census below is a revealed ranking, taken from the
  first sentence in each post that gives the pivot a type.

| reference type the pivot is taken from | posts | share of 666 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| Spike base | 108 | 16.2% | 54 | 25 | 11 |
| Prior day or week high, low, close, or settlement | 94 | 14.1% | 29 | 39 | 19 |
| Edge of a distribution | 63 | 9.5% | 21 | 20 | 18 |
| Afternoon pullback low or rally high | 58 | 8.7% | 24 | 10 | 17 |
| Value area high or low | 49 | 7.4% | 11 | 16 | 15 |
| Initial balance or a period extreme | 47 | 7.1% | 10 | 12 | 19 |
| Low volume node | 38 | 5.7% | 8 | 6 | 17 |
| Edge of a balance | 37 | 5.6% | 21 | 9 | 4 |
| Where order flow was absorbed | 32 | 4.8% | 4 | 12 | 7 |
| Higher-timeframe or other named level | 29 | 4.4% | 6 | 8 | 10 |
| All-time high | 20 | 3.0% | 5 | 8 | 6 |
| High volume node or point of control | 17 | 2.6% | 2 | 6 | 6 |
| Weekly, monthly, or yearly extreme | 14 | 2.1% | 4 | 2 | 3 |
| Single prints | 13 | 2.0% | 4 | 4 | 4 |
| Opening level | 12 | 1.8% | 4 | 3 | 5 |
| Where change took place, the origin of a break | 12 | 1.8% | 4 | 4 | 0 |
| Gap | 11 | 1.7% | 1 | 4 | 6 |
| Excess or a poor extreme | 11 | 1.7% | 0 | 4 | 7 |
| VWAP | 1 | 0.2% | 0 | 1 | 0 |

Every description was read by hand, and each post counts once, under the first type its
description names (plan section 23.1). The year columns leave out 2023's 87 typed posts, and 2026
runs to September. That read replaced an earlier count of 734 whose classifier took "below" and
"flow" for a prior-day extreme and a period named as a time for the initial balance, which had put
the prior day first at 144.

**The ranking moved over time, so a pooled rank describes 2024 more than 2026.** The spike base
leads the pool on the strength of 2024 (54 of 212 typed posts) and is seventh in 2026 (11 of 174).
Low volume nodes went from 6 posts in 2025 to 17 in 2026, and the initial balance from 12 to 19,
joint first in 2026 with the prior day. Value area edges held level at 16 and 15. The initial
balance's place makes the regular-session definition in section 9 matter for the pivot as well as
for the gap rules.

**A pivot can be a price that order flow made.** 32 posts take the pivot from the price where
aggressive orders were absorbed in an earlier session: "the level at which aggressive buyers were
absorbed and trapped during friday's pm session" (2024-01-28). That is F3's absorption carried
forward as a reference, the way D10 carries an untested extreme. It's executed flow and not
resting size, so it doesn't contradict D15. A profile can't find this level; the platform's
absorption events can (section 11, item 4).

**The census is final.** Of the other posts, 272 have no pivot sentence, 111 give the level with
no description, and 222 only narrate what happened there. 250 of the 272 are from 2022 and 2023,
and only 59 carry an image. The chart images don't fill the gap: where the text and a chart both
give a type they agree 16 times and disagree 17, because a label at the pivot's price marks a level
that coincides with the pivot, not the level it was taken from (plan section 23.2). The pivot's
type is in the text or nowhere. Whether the same order earns its place on GC, ES, and NQ is *not
measured and it matters*.

## 4. Step 3: the pivot and the ladder

| rule | source | needs |
|---|---|---|
| Each day and each week has one pivot, taken from a structural reference. Above it favours strength, below it favours weakness | G1 (1,167, 2022-11-13) | The ranked references of step 2 |
| From the pivot there are two or three targets each way. Each is reached by breaking the one before it and holding beyond it. The last is reached only under sustained pressure. In difficult conditions the ladder is worked level to level rather than held for the far target | G2 (1,160, 2022-11-15) | The same references, ordered by price |
| Beyond the final target the move isn't chased and profits are booked, even if the move continues | G3 (956, 2022-11-15) | The ladder's last rung |
| Support and resistance are zones and not lines, usually ending at an extreme, where responsive activity is expected. Each is crucial for one side to defend | G5 (636, 2022-11-13) | A width per level |
| A level's first job is to say where a scenario is wrong. Levels also gauge the state of the market and where the auction resolves next. They're marked before the session and are the primary frame, though new ones form intraday, and engagement is limited to them | G11 (116, 2022-12-09) | The ladder, marked before the session, with an intraday addition rule |
| In an uptrend the setups worth taking are longs at intraday bearish levels, and in a downtrend shorts at intraday bullish levels. The ladder is filtered by the prevailing direction before it's traded | F12 (35, 2023-06-24) | The ladder plus the step 1 state |
| Each plan states what buyers need and what sellers need around one line, so either outcome is prepared for. When neither side reaches its objective the market chops, and a scenario is abandoned the moment it's invalidated | H3 (448, 2022-11-13) | The pivot, stated two-sidedly |
| The target expectation is set by context. A slow grind or a counter-trend trade gets modest targets, and a favourable context is the case for leaving runners | G10 (22, 2023-02-06) | The step 1 state plus the day type |
| After a clean break of a balance the targets are 50% and 100% of its range, projected from the broken edge. A value area's range is projected the same way from either of its edges | C4 (87, 2023-01-04) | The balance range, or the value area |

**The pivot is a conditional, not a forecast.** The plan never says the market goes up. It says
which side has the easier trade above the line and which below it, what each side must do next,
and where each scenario is wrong. A signal or a brief built on this doctrine states the line, both
branches, and the price that ends each one.

## 5. Step 4: the acceptance test

| rule | source | needs |
|---|---|---|
| A price is accepted when time and volume build there, and rejected when price leaves it quickly. Every break is watched for continuation or the lack of it | A3 (1,003, 2022-11-13) | Time and volume beyond a level |
| A level is broken by 30-minute closes and by value building beyond it, not by tails through it | G7 (174, 2023-01-02) | 30-minute closes, and the developing value area |
| A break is negated when the broken level is reclaimed and held. Gaining traction beyond a level, or failing to, is the running test of every reference in the plan. A gap lower that probes below the prior week's low and then holds above it is continuation, not failure | A10 (844, 2022-11-13) | The same test, run in reverse |
| After a directional move, the test is whether the value area and the point of control migrate with price. Higher or unchanged value confirms an up move, and value left behind says the move is likely to retrace. Value matters more than price | A4 (373, 2022-11-27) | Developing value against the prior session's value |
| Aggressive effort that fails to move price is information for the other side. Selling that can't shift an uptrend implies continuation, and buying that can't lift price is what a counter-trend trade needs | A9 (315, 2022-11-15) | Signed aggression against price progress |
| Aggressive orders absorbed again and again by passive orders precede a move the other way. The tell is effort without result at a level that already matters (D15 says what the book adds), and the pullback after the first bounce is where the reaction shows | F3 (258, 2022-11-24) | Absorption events located at step 2 references |
| Delta and the footprint are weighed by their result. Heavy aggression that goes nowhere becomes fuel for the other side | H4 (424, 2022-11-06) | Delta at a level, and the move that followed |
| Stacked imbalances in the footprint mark intraday references. They're read by how price reacts when it returns to them, not by their size when they printed | H7 (2, 2022-11-15) | Per-price buy and sell volume |
| A side's strength is inferred from what it failed to prevent: a gap filled, a level lost, structure left unfilled. A stronger side wouldn't have allowed it | H2 (658, 2022-11-17) | The event log of step 2 references: filled, lost, held |
| For one event, the reactions open to a side are ranked from strongest to weakest before it happens. Which one occurs is the measurement of that side | H6 (60, 2024-02-23) | The same event log, with an ordering per event type |
| A level weakens each time it's tested. When it gives way, a jump in pace shows stops being run, and a move without pace shows no initiative behind it | F11 (143, 2022-11-16) | A test count per level, and trade pace |

H7's weight is its text, 2 posts. An earlier count gave it 19 captures of footprint imbalance
labels, and no instrument reproduces that. Of the 183 captures that name an imbalance, 180 use the
word in the auction sense (A1, section 7), one prints per-price delta beside a profile, which is
evidence for H4 and F3, and two label one order flow level, in February 2023 (plan section 23.3).
Levels that order flow made carry their weight through the pivot census instead (section 3).

### What acceptance is measured by

The corpus was asked this directly, because it decides what a machine should count (plan section
17). The counts below describe what the practitioner writes, not what the market does.

- **Time and volume together, at the new prices.** Of 8,843 sentences stating an acceptance test,
  1,186 name time (13.4%), 178 name volume (2.0%), and 7,162 name neither (81.0%). That looks like
  time outranking volume, and it's the wrong reading of the count. The practitioner defines
  established value as where the market has spent the most time and volume, one idiom used in 32
  sentences across 29 posts. So acceptance is one quantity with two components, and both are spent
  beyond the level. Volume printed back inside the old value
  isn't acceptance, even when it prints in the same minute.
- **No threshold.** Of 3,022 sentences that a second pattern matches as acceptance, 15 carry a
  number (0.5%). The numbers give the width of the balance being tested, the definition of the
  initial balance, or part of a narration of what happened. The practitioner judges acceptance
  against the particular structure and never states how many closes or how much volume it takes. So the
  corpus can't supply either number, and on our products both numbers have to come from our own
  tape, one pair per product.
- **A scale.** Two of those narrations put the call within roughly 5 to 10 minutes of a break
  (2024-06-03, 2025-03-31). Two sentences are a scale and not a rule.

**Outside the daily frame, this is the step the corpus returns to most.** A3 is used in 1,003 of
1,271 posts, A10 in 844, and H2 in 658. It's also where BookSmart's existing inputs are strongest,
because delta, absorption, and book liquidity are already measured. The doctrine's demand is that
those inputs are read **at a reference from step 2**, not on their own.

## 6. Step 5: the conditional rules

### Balance rules

| rule | source |
|---|---|
| Inside a balance the expectation is two-sided, responsive trade. The default trade out of it is with the break, then monitor for acceptance | C1 (218, 2023-02-12) |
| The edges are support and resistance until proven otherwise. Opening at an edge needs initiative to break it; without initiative the responsive side takes price back | C3 (597, 2022-11-14) |
| A break that doesn't continue is a failed breakout. It targets the opposite side, often a full traverse, and traps the inventory that went with the break. A failed return may stop at the balance midpoint rather than run the full width | C2 (517, 2022-12-09) |
| A breakout after consolidation at the edge is stronger than one that arrives after a long run with shallow pullbacks. A break against the broader tone fails more often. A lacklustre breakout that leaves a poor extreme is suspect | C5 (48, 2024-01-10) |
| The side against the trend wants an immediate continuation that fails, because a failed break gives a strong counter-move. An immediate pullback without a failed break tends to meet reloading trend traders | C6 (95, 2022-12-18) |
| A break leaves everyone who traded inside the balance on the wrong side. The size of that inventory, days or weeks of it, is part of the case for continuation, or for the squeeze if the break fails | C7 (202, 2022-11-24) |
| Acceptance back inside a value area targets the other side of it. This holds for a day's, a week's, a composite's, or the year's | C8 (201, 2022-12-29) |
| A balance that holds without breaking is more likely to fill its poor structure than to break out. Inside it the first guideline stays fading the extremes | C10 (22, 2023-06-28) |
| When the market shows no directional conviction, a position isn't held. Take what the rotation offers and leave, rather than waiting for a move the context doesn't support | C11 (31, 2023-09-05) |

### Trend, location, and timing rules

| rule | source |
|---|---|
| A consolidation after a breakout keeps the breakout's direction as the default. The default is dropped only on evidence, normally acceptance back inside the prior balance | A6 (74, 2022-11-29) |
| A directional move is expected to continue until price has auctioned far enough to attract a response from the side that has been absent. Continuation is the default, and the question is what price ends it | A11 (12, 2023-01-01) |
| A pullback or a fill of structure isn't bearish on its own. The tone shifts only on acceptance back inside the prior balance or the lower distribution | A8 (214, 2022-11-20) |
| The market doesn't become overbought or oversold. Extension is read against value and structure, never against a bounded oscillator scale, so a long run isn't on its own a reason to fade | A12 (7, 2026-03-22) |
| Fading a trend is allowed only on evidence that the trending side failed, not on price alone | F8 (214, 2022-11-15) |
| Resistance is where longs take profit, not where they start. Entering at the extremes of an emotional move is how traders get trapped, and the faster price reaches a level, the more caution for a late entry. A lack of confirmation warns of a reversal as well. Don't short in the hole, even when sellers are holding the gap | F7 (1,010, 2022-11-13) |
| On a trend day, consolidation at the extreme tends to resolve with the trend. A market that moved too far too fast slows down, and fading it is as poor as chasing it | F4 (28, 2023-09-19) |
| Sharp liquidation drops in a bullish context are normally bought, so they aren't chased unless they take out support, and profits on them are booked early. A break that stops at an obvious visual reference points at weak longs and not at strong sellers. The mirror holds for short-covering rallies | F2 (375, 2022-11-14) |
| When one side controls the day (a gap that held, the initial balance and an overnight extreme taken, value clearly moved), the afternoon counter-move is an inventory correction that offers a with-trend entry, best with VWAP confluence. That level is then a reference for the following days. In a strong trend the pullback level may not be reached at all, but it pays well when it is | F1 (217, 2022-11-28) |
| The full-session VWAP is a pullback reference on a directional day. Weekly, monthly, and anchored VWAPs are swing references | F9 (219, 2022-12-28) |
| The close relative to the day's value and to the final target is information for the next day. A first close beyond a final target after a long run without one is a change in dynamics | F6 (167, 2023-12-07) |
| Data releases and central bank days raise the odds of moves beyond the targets. The plan stays valid, but size and patience change. Positions are flattened around half an hour before a scheduled release, the market's response is read rather than the number, and option expiry sets up erratic trade | F10 (382, 2022-12-11) |
| The regular session is read in lettered 30-minute periods. The period where change took place, and the last period's behaviour, are named references | F5 (732, 2022-11-06) |

### Cross-market confirmation

| rule | source |
|---|---|
| A break is confirmed or doubted by the volatility index holding beyond its own level. Deferred for BookSmart by D577 | G8 (965, 2022-11-15) |
| Related indices are compared at matching references. One index failing to confirm another's break, or lagging inside its own balance, is relative weakness and a warning on the leader's break | G9 (217, 2023-05-15) |

Both rows are written for ES. Section 9 says what each becomes on our three products.

## 7. The reading that runs through every step

| rule | source |
|---|---|
| A market agrees on value, which is balance, or is moving to find it. Fading deviations works in balance and stops working once a move away gains acceptance. In imbalance, price shows little interest in the prior day's value area. An imbalance phase is named when it starts, carried while it holds, and closed when it completes or resolves | A1 (331, 2022-10-16) |
| Buying below value and selling above it is responsive and expected. Buying above value and selling below it is initiating, and it's what breaks a balance. When short-term value sits above price, the absence of initiating sellers is enough to bring in responsive buyers | A2 (994, 2022-11-15) |
| One side holds short-term control relative to a named reference. Control changes only when that reference is lost with acceptance | A5 (217, 2022-11-14) |
| In balance the auction waits for new information. Conflicting reads are stated as conflicts and resolved by where value develops next | A7 (144, 2023-03-26) |
| Moves driven by short covering or weak short-term traders don't shift value and don't last. A flush can strengthen a market by replacing weak holders with strong ones. In a downtrend a rally weakens the market further by using up the buying interest that was left | H1 (311, 2022-11-19) |
| An uneventful day with unchanged context needs no trade and no new analysis. In emotional conditions stepping back is a position. No interest in longs isn't a reason to look for shorts. Thin liquidity is a reason to stand aside, and reducing size is the least of the answers | H5 (484, 2022-11-15) |

A1's lifecycle is the one rule the images sharpen. The charts label a phase when it starts ("DAILY
OTFU IMBALANCE INITIATED", 2023-11-02), carry it while it holds ("Build-imb", 2025-10-21), and close
it ("Imbalance resolved."). 31 captures mark a phase resolved or complete, and 14 name its target
on the same line. The text uses the word the same way in 291 sentences across 210 posts (plan
section 23.3). It's D10's carry-forward applied to a phase instead of a level: a phase stays open,
with its target, until it resolves.

**Three rules bind the output as well as the analysis.** A7 says a conflict is reported as a
conflict. H5 says that no read is a valid read. C11 says that without conviction nothing is held.
A system that must always print a direction can't follow any of them.

## 8. Practice and discipline

| rule | source |
|---|---|
| The first job is to still be trading tomorrow. Size and exposure are set by what survives a wrong read, not by what a right read would earn | I1 (3, 2022-12-11) |
| The fade that worked for two days fails on the third. Conditions change faster than a rule, so the approach is revised against what the market is doing now | I2 (43, 2022-11-29) |
| The session is navigated as it develops rather than predicted in advance. A plan states conditions and responses, not a forecast | I3 (94, 2023-03-27) |
| Contextual awareness is the single largest factor in the result. A setup read without the context that frames it is a coin toss with extra steps | I4 (12, 2023-06-20) |
| The mistake is reviewed and then left alone. There is always another session, and dwelling on the last one is what costs the next | I5 (22, 2022-12-14) |

These carry no market input, so no rule is built on them. They belong to the manuals and to the
tone of a brief. Two of them say in plain words what sections 4 and 7 require of an output: I3 is
the pivot's conditional form, and I4 is why step 1 comes first.

## 9. What changes between GC, ES, and NQ

The concepts carry over unchanged. What doesn't carry over is every term that assumes a cash
equity session, plus the numbers the practitioner never states. Each needs one definition per
product before any rule that uses it can be built.

| term the corpus assumes | rules that depend on it | what must be defined per product |
|---|---|---|
| Regular session and overnight session | E1 to E8, D7, D10, D12, F1, F5, F6 | ES and NQ: the cash index hours. GC has no cash session, and gold's volume isn't concentrated in one: 42.3% of it trades in the New York cash hours, 46.3% between 08:20 and 13:30, and 43.2% between 18:00 and 08:20 (section 10.3). For opening-range rules the measured answer is the shared New York session BookSmart already defines, because gold's own 08:20 open produces an ordinary opening range. Where a gold daily profile should start and end is still *not measured and it matters*, and so is whether E8's day, with its targets met before the regular session, is commoner on gold |
| Session for one profile | D1, D4 to D12, D14 | The corpus profiles the regular session and treats overnight separately. A single CME-day profile mixes the two |
| 30-minute lettered periods | D5, D7, D9, F5, G7 | Period boundaries anchored at the regular-session open, which for GC is the New York open by the row above |
| The close and the settlement | D12, F6, B7 | Settlement time differs by product |
| Bin size | D4, D5, D8 | Already per product in our config. Single prints and poor extremes need a bin that is fine enough to show them |
| Contract roll | B7, D2, D3, D13 | ES and NQ roll quarterly, GC on its own active-month cycle. Every multi-day composite and every bar count crosses rolls |
| Acceptance numbers | A3, A10, G7 | The corpus states none (section 5), and on our tape one shared volume floor is 63% of a typical gold acceptance and 32% of an ES one (section 10.4). Each product needs its own pair of numbers, fitted together |
| Cross-market confirmation | G8, G9 | G8 is the volatility index, deferred by D577. The gap analysis gives its confirming role to the traded instrument's own acceptance beyond the level (A3, G7, A10) on every product, whose numbers are still to be fitted (section 10.4). G9 works for ES and NQ against each other. No market related to gold is subscribed on this platform (gap analysis, section 6), so G9 doesn't apply to GC |
| Model-derived extremes | G4 | The practitioner's model is unpublished, so this is a build and not a port |

## 10. What our own tape has said so far

This is the only *measured* section. The results come from BookSmart's stored data, not from the
corpus, and each one names the rules it bears on. None of them changes a rule's label. The scripts,
the samples, and the full tables are in sections 13, 15, and 16 of
`tasks/vp-specialist-upgrade-2026-09-21.md`.

### 10.1 The timeframe state carries no directional information out of sample (B1, B2)

In sample the state looked strong. Against the month's 125 live signals, signals against the daily
state reached their first target first on 8 of 33 (24.2%), against 43 of 92 (46.7%) for the rest,
and the state was against both of the week's loss runs from their first signal (*measured*, in
sample, plan section 13).

It didn't replicate. A screen placed one notional long and one notional short every ten minutes,
with each product's median stop and first target, which came out equal, so the null is exactly
0.500 by construction. The holdout is the stored tape outside September, the month the live
signals came from. There, with-state rates at 60 minutes are GC .501, ES .497, and NQ .497, on
9,412, 5,872, and 6,493 trades per side. Across the four holdout variants the products disagree in
sign and none is more than 2.5 points from the null. On July and August alone, which have complete
bar coverage, they are .505, .497, and .490. September itself shows a spread on ES and NQ, up to
.603 on NQ, but it's the month the observation came from, and GC, the product where the in-sample
split was strongest, is flat at .500 there (*measured*, plan section 15.1).

### 10.2 Absorption near a prior-day reference isn't consistently better than absorption away from one (F3, A9, H4)

Absorption events, traded in the direction the absorbing side implies, split by whether the event
sat near a prior-day reference: the value area edges, the point of control, and the session
extremes.

| product | near, 0.25 of a stop | away | near, 0.5 of a stop | away |
|---|---|---|---|---|
| GC | .568 (74) | .527 | .527 (146) | .530 |
| ES | .731 (26) | .512 | .681 (47) | .505 |
| NQ | .389 (18) | .507 | .419 (31) | .509 |

ES moves as the doctrine predicts in both bands, GC doesn't move at the wider band, and NQ moves
the wrong way. Six looks with one landing where chance would put one isn't a result. Absorption on
its own pools to .523 over 1,692 decided trades, under two standard errors once events in the same
hour are allowed for (*measured*, plan section 15.2).

Two limits. Only prior-day references were tested, and the doctrine's set is far larger: spike
bases, distribution edges, balance edges, and the rest of section 3. And the other half of effort
against result, the price response at a reference, wasn't screened. The nearest measurement reads
no reference: in a replay of the week's two loss runs, the 30-minute price response contradicted
the continuation call on 5 of the 8 signals, though never on the first signal of a run, while
value migration over 60 minutes (A4) did on 1 of 8 (*measured*, in sample, eight signals, plan
section 13).

### 10.3 No session window earns its own opening range (E7, F5)

For each window the first 30 minutes are an opening range, and the score is how often a break of
it runs one more stop distance before price returns through the far side.

| window, New York time | GC | ES | NQ |
|---|---|---|---|
| Asia, 18:00 | .667 (132) | .583 (72) | .702 (84) |
| London, 03:00 | .649 (131) | .618 (76) | .823 (79) |
| Gold pit, 08:20 | .708 (130) | .719 (89) | .768 (82) |
| NYSE, 09:30 | .810 (126) | .790 (105) | .917 (108) |
| Midday control, 10:30 to 15:00 | .758 (124) | .732 (82) | .840 (75) |

Against a midday control of comparable activity the NYSE open leads by 5.2 points on GC, 5.8 on ES,
and 7.7 on NQ. The three agree in direction, no single product reaches two standard errors, and
pooled they reach about 2.1.
**Gold's 08:20 open sits below gold's own midday control**, so the window holding 46.3% of gold's
volume produces an ordinary opening range: concentration of volume and behaviour of the open aren't
the same property (*measured*, plan section 15.3 and premise 17). The screen tests opening-range
extension only. It says nothing about where a profile should start and end.

### 10.4 The acceptance numbers bind, and one pair means three different rules (A3, G7, A10)

Over 979 stored break-and-accept episodes since 2026-09-02, 16 trading days, all three products
using a floor of 150 contracts and two one-minute closes (*measured*, plan sections 15.4, 16.2, and
16.3):

- **The volume floor sits inside the dense part of the distribution.** Accepted breaks reach their
  tenth percentile at 161 to 172 contracts, just above the floor, and rejected breaks have their
  median at 98 to 126, just below it. So the number decides real outcomes in both directions.
- **One floor is three rules.** The median accepted break carries 239 contracts on GC, 417 on NQ,
  and 463 on ES, and the ninetieth percentile is 709, 2,962, and 6,415. The floor is 63% of a
  typical gold acceptance and 32% of an ES one.
- **The close count rejects more breaks than the floor does.** Of 438 rejected breaks, 153 failed
  on closes alone, 86 on volume alone, and 199 on both. The median rejected break holds one close:
  a minute closes outside and the next closes back inside.
- **The market decides fast.** The median episode is decided one minute after its first close
  beyond the edge, and a 30-minute deadline decided 2 of 1,510 episodes. That fits the 5 to 10
  minute scale in section 5.

One caution sits under all four. The volume counted today includes contracts printed back inside
the value area during a minute that closed outside it, which section 5 says isn't acceptance, so
these figures are at or above the doctrine's quantity. Fitting either number waits on counting the
right one, and the two numbers are fitted together or not at all, because the doctrine states them
as one quantity.

### 10.5 What hasn't been tested

Every rule in sections 2 to 8 that isn't named above. That includes the pivot census's order, every
structure the platform doesn't compute yet (single prints, poor and excess extremes, spike bases,
distributions, gaps, the initial balance, composites), the balance rules, and the timing rules.

## 11. What this doctrine asks of any system that follows it

These follow from sections 1 to 8 and are stated here so the gap analysis has something to test.

1. **Structure is remembered across sessions.** Most references in step 2 are made in one session
   and used in later ones, with a flag for tested, filled, or negated.
2. **Levels come with their origin.** A level's meaning depends on what made it (a spike base, a
   poor low, a gap edge), so a list of prices without types loses the doctrine.
3. **Direction is conditional on a line.** The output is a pivot, two branches, what each side
   needs next, and where each scenario is wrong (G11, H3, I3). The ladder is filtered by the trend
   before it's traded (F12).
4. **Order flow is read at a reference.** Delta, absorption, and pace are evidence in the
   acceptance test. Resting book size confirms a level that already matters without ever making
   one (D15). The one way order flow makes a reference is heavy absorption, whose price later
   sessions carry and use as a pivot (32 posts, section 3), so an absorption event is stored with
   its price as well as read at the moment it happens.
5. **Context sets the expectation.** Timeframe state and day type decide whether to fade or follow,
   how far a target is set (G10), and whether a position is held at all (C11). On our tape the
   timeframe state is context and not a vote (section 10.1).
6. **No read is a valid output, and a conflict is reported as one** (A7, H5, C11).

One wording rule sits beside the six. A12 rules out the language of overbought and oversold, so an
output built on this doctrine describes extension against value and structure and never against a
bounded scale.

## 12. Limits, and what stays open

- **The pivot census is final at 666 typed posts, read by hand** (section 3). The 272 posts with no
  pivot sentence, and the 333 that name the pivot without typing it, are posts where the type isn't
  recorded anywhere, because the charts can't supply it.
- **H7 rests on its text, 2 posts.** The images give it one level (section 5).
- **G8 and G9 are written for ES.** G8 is deferred by D577, and G9 applies to ES and NQ only.
- **945 sentences in the corpus are one day's application of a rule already in the register**, with
  the rule never restated. They aren't a gap in this document. They're a ready set of dated
  examples for testing the rules on ES history.
- **The image capture closed at 1,357 of 1,643.** At 628 captures the novelty rate against
  register v2 was 4.0% (plan section 18.1), and across all 1,357 no concept for any specialist is
  first seen after capture 1,200 (plan section 23.6). Resolving the illegible marks in the captures
  is worth doing only for this document's worked examples.
- Every *not measured and it matters* line above is a study, not a claim.
