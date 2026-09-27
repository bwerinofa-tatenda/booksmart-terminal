# Trader corpus: flags for other specialists

**Written:** 2026-09-23, by the volume profile upgrade session, under section 23 of
`tasks/vp-specialist-upgrade-2026-09-21.md`.

**Code read at:** `edc5b392`. `git diff --stat edc5b392 HEAD -- src config skills scripts` was
empty at 2026-09-23T18:01Z, so every code statement below describes the tree as it stood then.

**Line numbers are hints.** The identifier next to each one is the anchor. Grep for the identifier
before acting on a line number.

**Running state, measured 2026-09-23:** the LLM specialists are off and the mechanical dimensions
are on in all three products, and `file_break_accept` is False in all three (premises P2 and P3).

This is a register of findings, not a plan. The volume profile upgrade implements none of these
flags. Each flag is a concept a professional trader uses, pointed at a specialist other than volume
profile. Under the operator's ruling of 2026-09-24, a flag earns work by passing three checks: we
have the data, the value justifies the complexity, and it integrates into the existing system.
Section 2 says what that means. *Until 2026-09-24 this paragraph said a flag earns work only by
passing a screen on our own tape; the ruling replaced that.*

## 1. What this is

The operator's request of 2026-09-23 was to "flag the information and concepts that would be useful
to other specialists", because the images "are the entire approach of a professional trader", with
the expectation that the flags would lead to "future work on investigating and upgrading the
specialists where the flags point to". The operator then ruled that there are no design directives
here and that the work relies on my own reasoning. So the grouping, the dispositions, and the
ranking below are my recommendations, recorded as mine under D298. They aren't the operator's
decisions.

The corpus is Smashelito's ES "Daily Plan" and "Weekly Plan" posts, November 2022 to September
2026, held untracked in `docs/volumeprofiledocs`. The post text was read in full. The chart images
were transcribed by a vision model into structured captures, and 1,357 of the 1,643 images were
captured (section 6 covers the other 286).

| Year | Posts | Captured images |
|---|---|---|
| 2022 | 112 | 0 |
| 2023 | 321 | 378 |
| 2024 | 306 | 280 |
| 2025 | 314 | 375 |
| 2026 | 218 | 324 |
| **Total** | **1,271** | **1,357** |

Captured images by chart type: CONTEXT_PLAN 807, INTRADAY_REVIEW 393, FOOTPRINT 139, and OTHER 18.
Every one of the 1,643 index records joins to a post.

Four bounds apply to everything below.

1. **The author trades ES.** A rule tied to the cash session transfers to GC only after GC's own
   session is measured. ES trades 80.6% of its volume in the 09:30 to 16:00 New York window. GC
   trades 42.3% there, 46.3% in 08:20 to 13:30, 25.2% in 18:00 to 03:00, and 18.0% in 03:00 to
   08:20 (plan premise 17).
2. **Evidence labels.** A practitioner rule is *convention*. A count from the corpus is *measured*.
   A statement about our code is *mechanism*. A quoted sample or a hand-read precision is
   *observed*. No practitioner rule is labelled *measured*, because the corpus records what the
   author does and not whether it pays on our tape.
3. **Citations** follow plan premise 64a. "Capture 2025-10-09" means text read from a chart image
   in the post of that date. A bare date means the post's prose. Quotations stay under 25 words,
   and every ES price in them is an example, not a level.
4. **Every flag is a seasoned professional's practice** (operator ruling 2026-09-24). Frequency in
   the corpus says how much the author relies on the concept, which is part of its value. The flag
   work doesn't set out to prove the concept on our tape; it checks the data, the cost against the
   value, and the integration. *Until the ruling this bound read "Every flag is a hypothesis", and
   said corpus frequency tells us nothing about edge on our tape.*

## 2. The three checks, and the screening rule they replace

**The rule since 2026-09-24.** The operator ruled that the corpus is a seasoned professional's
practice and that a flag task checks three things (`tasks/operator-rulings.md`, 2026-09-24):

1. **Data.** Whether we have what the concept needs, live and stored, on each product.
2. **Complexity against value.** Value is what the concept adds: how often it fires on our tape,
   what the system does at those moments today, and whether something already built covers it.
3. **Integration.** Where it enters the existing system, and at what blast radius.

My readings, recorded as mine (D298): outcome measurement survives only as the parameters an
integration needs (a threshold, a window, a weight) and as information on whether an ES practice
carries to GC and NQ. It is never a pass or fail on the concept. The scope is the flag tasks, and
the operator extended it to R3 in `docs/vp-upgrade-design-2026-09.md` on 2026-09-25, so R3 stores
every opening type and its screen orders them; R7 option 1 went to the candlestick specialist's H12
deny instead. The net-expectancy ruling of 2026-09-23 still judges the signal set after
anything ships, through the weekly review (D506). The worked example is BOOK-1's plan,
`tasks/book1-screen-2026-09-24.md`.

**Timing is one of those parameters (operator ruling 2026-09-24, "edge measurements carry a timing
component").** When a flag's concept pays, meaning the hours it may fire in, is part of check 3. The
time buckets are named in the flag's plan before any number exists, with the cash session read from
`MarketHoursSpec.cash_session`, and a timing result can narrow the hours but never rejects the
concept. The ruling's addendum adds 30-minute slots on the exchange clock as the detail under the
buckets; a slot is tested only after the slots pass as one question, and a standout slot needs its
own holdout before it sets anything.

The rest of this section is the context the old rule was written in. It still describes the
system's state, which is what check 2 weighs a concept against.

**The objective.** Work-order item 5, round two, records an operator ruling of 2026-09-23 (the
plan's wording at `tasks/edge-screen-round-two-2026-09-23.md:3-5`, pointing at
`tasks/operator-rulings.md`): the objective is maximised net expectancy per trade, meaning win rate
and payoff shape together, and the screen is how edges get identified. The 80% figure was a figure
of speech.

**What the screens found so far, recorded by the edge-screen session and not re-run here.**

- **D595, ledger entry 8.69:** no dimension state precedes movement on its own side beyond the local
  control, and the flow states lean slightly against the side they name.
- **D597, ledger entry 8.70:** 6,486 findings were read and 3,327 kept, and 130,451 bracket trades
  were scored over 8 discovery and 8 holdout sessions. Fifteen condition-rules passed discovery and
  none passed the holdout, against a chance expectation of 1.05. The unconditional baseline, all
  rows on the MOMENTUM side, earned +0.148 R in discovery and -0.038 R in the holdout. The best
  holdout cell was cumulative_delta BALANCED on GC, at +0.112 R. At 8 sessions a half, a discovery
  pass needs about +0.25 R (`tasks/state-expectancy-results.md:17-18`).
- **The fifteen candidates** go to a frozen confirmation, `tasks/edge-confirmation-2026-09-23.md`,
  with looks at the first 16 and the first 32 sessions starting 2026-09-24 and a Bonferroni bar over
  15 candidates and 2 looks.
- **Sign accuracy at 60 minutes** (`docs/signal-review/2026-09-20/diagnosis.md`): liquidity 50.2%
  (n=239), cumulative_delta 51.9% (n=79), options 46.2% (n=210), and svi 44.0% (n=150). The fusion's
  dominant side is right 46.6% of the time (n=367).

**Superseded 2026-09-24:** *"So: a flag's concept must be scored before it votes, gates, or lifts
a gate, and the harness that scored D597 is the template: R after a two-tick cost, against the same
trade at grid minutes within 60 minutes, discovery and holdout halves, and a multiple-comparison bar
over every rule tried."* The three checks above replace it for flag tasks.

**What the instrument can read today**, which is now part of the data check.
`scripts/score_state_expectancy.py` reads `booksmart_data.staging_specialist_findings` only. An
episode type needs an adapter, and a concept with no persisted state needs a minute-bar replay.
`volume_profile` findings are all degraded (the D597 gate).

**How to read each flag's "Screen:" line.** Those lines were written under the old rule and aren't
rewritten. Read one as the data check and the census: it names the stored data and the replay.
Its outcome half becomes parameter measurement, not a gate.

## 3. What a screen has to respect

- **The roll.** `minute_bars` holds one contract per product at a time. Join `research.front_month`
  or read `research.fm_bars`. D597 dropped the ES and NQ U6 rows on or after 09-14 as a dying
  contract.
- **Synthetic trades.** `backfill_vp` fills holes in `public.trades` with synthetic rows (D310).
  Filter `source='live'` for any aggressor or sequence work.
- **The episode log starts 2026-08-25.** Nothing earlier exists in `public.pattern_episodes`.
- **Release times are late (D575).** `news_items.event_time` runs late by the New York offset, so
  the directive's CAUTION line appears four hours after a release and never before it. Any
  release-anchored screen corrects the time first.
- **GC's session isn't ES's** (bound 1). A reference built on the cash session is a different
  object on GC.

## 4. Summary

| Group | Owner in the code | Flags | Highest ranked (section 10) |
|---|---|---|---|
| FLOW | the flow vote (`fuse_flow_vote` fuses svi and cumulative_delta), large trades, and the episode layer | 5 | FLOW-1 (5th), FLOW-4 (6th) |
| BOOK | liquidity and STOP_RUN_RECLAIM | 2 | BOOK-1 (1st) |
| CAND | the planned candlestick specialist | 5 | CAND-1 to CAND-3 (9th) |
| CAL | the calendar path into the directive | 6 | CAL-2 (7th, with CON-3) |
| VIX | none: D577 deferred VIX | 1 | VIX-1 (3rd) |
| CROSS | none on the mechanical path | 3 | CROSS-3 (13th) |
| DIR | the directive and construction | 4 | DIR-4 (1st, inside BOOK-1), DIR-1 (2nd) |
| CON | the level catalogue, which has no owner for these families | 6 | CON-1 (4th) |
| OPS | not a specialist | 3 | OPS-2 (1st, inside BOOK-1) |

The top five, in order: **BOOK-1** (a failed auction at a named extreme, with DIR-4, FLOW-3, and
OPS-2 as splits of one replay), **DIR-1** (the target ladder and its chase limit), **VIX-1** (VIX as
confirmation), **CON-1** (the VWAP family), and **FLOW-1** (absorption followed by the other side
initiating).

## 5. How the register was built

The method is plan section 23.4, run as five steps.

1. **Discovery.** `D:\vpx-work\flag_discover.py` wrote the vocabulary of all 1,357 captures: 1,938
   words found in 3 or more captures, 2,586 word pairs found in 5 or more, and 878 distinct
   footprint lines, beside a 4,254-line term list from the post text.
   **Deviation 1:** the method asked for a sample of the 393 INTRADAY_REVIEW captures. The whole set
   cost little more and removes the sampling question.
2. **Concepts.** 108 concepts in nine groups, each a pattern with optional exclusions and required
   terms (`CONCEPTS` in `D:\vpx-work\flag_census.py`). The second version fixed the first version's
   false matches on imb, 20D VPOC, gold, witch, expir, sizing, reflect, edge, triangle, channel,
   USD, and occurrence, and F-ABSAGG now requires the sequence rather than both words.
3. **Census.** One row per concept, with the columns defined below.
4. **Flags.** **Deviation 2:** the method said one flag per concept. The 108 concepts are grouped
   into 35 flags, because many concepts are facets of one testable idea: a failed auction is
   B-LAAF, B-FAILBO, and B-STOPRUN at once, and one replay tests all three. Every concept keeps a
   census row naming its flag, or naming why it has none (section 9).
5. **Saturation.** New concepts and new flags per block of 100 captures, in capture order
   (section 6).

**How the census counts.** Captures are taken in file-modification order, which is the order they
were captured, and a capture counts only if it is complete. A capture's authored lines are its
key fields, level labels, and callouts (`AUTHORED` in the script); its description of the chart's
visual structure is counted separately. Post text is split into sentences, with figure markers
dropped. A **standing sentence** is a normalized sentence (lowercase, digits folded, other
characters removed) found in 15 or more posts; there are 190.

| Column | Meaning |
|---|---|
| Capt | captures with at least one hit on an authored line (the key fields, level labels, and callouts), with the number of distinct posts they come from in brackets |
| Vis | captures whose description of the chart's visual structure names the concept (not authored text) |
| Types | authored captures by chart type: CP CONTEXT_PLAN, IR INTRADAY_REVIEW, FP FOOTPRINT, OT OTHER |
| Capt by year | authored captures by year, 2023 to 2026 |
| Text | posts with at least one hit in a sentence that is not a standing sentence, with the number of such sentences in brackets; "+ N bp" adds the posts where a standing sentence hits |
| Text by year | text posts by year, 2022 to 2026 |
| Union | posts with an authored capture or a text hit; posts whose only hit is a standing sentence are left out |
| First, Third | the capture-order rank of the first authored capture and of the third |
| Prec. | hand-read precision: of up to 6 sampled captures and 6 sampled text hits (`random.Random(23)`), how many use the concept in the sense named |

**The instrument.** The census output `D:\vpx-work\flag_census_out.txt` is 187,746 bytes with
SHA-256 `E1A7E57C28013EFA245E063F4DBCF00597C3734D6C9FAB075B12561FBF39C7C5`. The scripts and the
captures sit beside `h7_recount.py` in `D:\vpx-work\`, outside the repo, so the hash is what pins
the numbers here to one run.

**The legend check.** Some concepts are printed in every chart's key as a definition, so a raw
capture count can be a count of legends rather than uses. `D:\vpx-work\flag_legend_check.py` puts
each authored capture in one bin: **placed** if at least one hit is a level label or a callout, so
the author put it at a price or a bar, and **key-only** if every hit is in the key.

| Concept | Placed | Placed by year, 2023 to 2026 | Key-only | Key-only by year | Most common key lines, with captures |
|---|---|---|---|---|---|
| B-LAAF | 168 | 9/15/51/93 | 27 | 0/2/5/20 | `laaf: look above and fail` 31, `lbaf: look below and fail` 22, `lbaf area` 13 |
| V-VIXCONF | 34 | 27/5/2/0 | 2 | 0/2/0/0 | `break and hold above # with vix below # would confirm strength.` 5 |
| S-TARGET | 620 | 70/29/261/260 | 450 | 206/187/55/2 | the targets key naming yellow as intraday targets 564, `fut: final upside target` 106, `fdt: final downside target` 104 |
| S-VWAP | 579 | 148/148/164/119 | 12 | 5/3/3/1 | `weekly vwap` 47, `fs vwap` 44, `monthly vwap` 35, `rth vwap` 9 |
| S-MA | 281 | 89/76/87/29 | 1 | 1/0/0/0 | `ma# #` 23 |
| S-OPEN | 68 | 20/15/17/16 | 26 | 12/10/4/0 | `rth open` 48 |
| K-TF | 39 | 2/1/1/35 | 6 | 0/1/2/3 | `htf level #` 5 |

So S-TARGET's capture count carries a 2023 and 2024 legend effect, and the placed column is the
measure of use. B-LAAF, S-VWAP, and S-MA are used, not merely defined.

## 6. Saturation

The operator's question was whether more captures teach anything new or only add repetition. In
capture order, blocks of 100:

| Block | Captures | Years in the block | Concepts first seen | Concepts reaching a third capture | New flags |
|---|---|---|---|---|---|
| 1 | 1 to 100 | 2023: 95, 2024: 5 | 62 | 42 | 26 |
| 2 | 101 to 200 | 2024: 77, 2025: 23 | 10 | 7 | 6 |
| 3 | 201 to 300 | 2025: 99, 2026: 1 | 5 | 3 | 0 |
| 4 | 301 to 400 | 2024: 1, 2025: 3, 2026: 96 | 3 | 3 | 1 |
| 5 | 401 to 500 | 2023: 89, 2026: 11 | 4 | 9 | 0 |
| 6 | 501 to 600 | 2023: 6, 2024: 83, 2025: 11 | 3 | 2 | 0 |
| 7 | 601 to 700 | 2025: 100 | 3 | 2 | 0 |
| 8 | 701 to 800 | 2025: 14, 2026: 86 | 1 | 1 | 0 |
| 9 | 801 to 900 | 2023: 78, 2026: 22 | 5 | 1 | 1 |
| 10 | 901 to 1,000 | 2023: 16, 2024: 84 | 2 | 2 | 0 |
| 11 | 1,001 to 1,100 | 2025: 100 | 1 | 2 | 0 |
| 12 | 1,101 to 1,200 | 2025: 25, 2026: 75 | 2 | 3 | 1 |
| 13 | 1,201 to 1,300 | 2023: 67, 2026: 33 | 0 | 1 | 0 |
| 14 | 1,301 to 1,357 | 2023: 27, 2024: 30 | 0 | 0 | 0 |
| **Total** | | | **101** | **78** | **35** |

A new flag is counted in the block where its earliest concept is first seen. Block 2's six are
FLOW-3, FLOW-5, CAL-3, CAL-6, CROSS-1, and CROSS-2. The three later ones are CAND-3 at capture 307,
CAL-4 at 820, and CAL-5 at 1,101.

Eleven concepts are first seen after capture 700: F-TAPE, C-EXPIRY, C-EARN, C-MONTHEND, O-GAMMA,
X-CRYPTO, X-SESS, S-PATTERN, R-REVIEW, G-SENT, and G-VOLREG. Every one of them except X-CRYPTO,
which is a misread, already appears in the post text, so no capture after 700 added a concept the
text didn't already carry. The two concepts that exist only in images, F-MISMATCH and F-VPS, arrived
by capture 113. No concept is first seen after capture 1,200.

Footprint vocabulary tells the same story. New words per block, and how many of those recur in a
second capture:

| Block | Footprint captures | New words | Recurring in 2 or more |
|---|---|---|---|
| 1 | 16 | 145 | 119 |
| 2 | 12 | 27 | 19 |
| 3 | 14 | 27 | 15 |
| 4 | 13 | 8 | 3 |
| 5 | 22 | 50 | 32 |
| 6 | 5 | 2 | 1 |
| 7 | 7 | 5 | 2 |
| 8 | 6 | 3 | 0 |
| 9 | 4 | 10 | 6 |
| 10 | 9 | 18 | 2 |
| 11 | 5 | 6 | 0 |
| 12 | 8 | 4 | 1 |
| 13 | 11 | 11 | 0 |
| 14 | 7 | 4 | 0 |

**The 286 uncaptured images** are 53 from 2024, 126 from 2025, and 107 from 2026, all from daily
posts. 232 of them have a captured sibling from the same post, and the post text of all 286 was
read. Their median size is 185,875 bytes, against captured medians of 438,207 (CONTEXT_PLAN),
26,213 (INTRADAY_REVIEW), 147,112 (FOOTPRINT), and 54,127 (OTHER). About 24 to 32 of them are
expected to be footprints; that estimate is not measured.

**My recommendation is not to resume the capture**, because the concept list stopped growing long
before the capture stopped and the text already covers what the late captures added. Completeness
is the operator's call, and the operator's standing wish is "I want all of the images captured if
possible".

## 7. Standing rules

Sentences found in 15 or more posts are the author's standing rules. They're *convention*, and
they're written here in the census's normalized form (lowercase, digits folded to `#`).

| Posts | Standing sentence | Flag |
|---|---|---|
| 931 | `overall it s important to exercise caution when trading outside of the highlighted yellow levels` | DIR-1 |
| 931 | `a non cooperative vix may suggest possible reversals i e trade setups` | VIX-1 |
| 911 | `these levels can provide confirmation of strength or weakness` | VIX-1 |
| 908 | `break and hold above # with vix below # # would confirm strength` | VIX-1 |
| 906 | `break and hold below # with vix above # # would confirm weakness` | VIX-1 |
| 888 | `additionally pay attention to the following vix levels # # and # #` | VIX-1 |
| 413 | `my strategy for preventing impulsive decisions at unfavorable locations involves following a simple yet effective rule` (first words) | OPS-3 |
| 412 | `it is crucial to understand that refraining from chasing a trade is not an automatic invitation to initiate a trade in the opposite direction` | DIR-1 |
| 397 | `this implies that i am cautious chasing longs above the final yellow upside target and shorts below the final yellow downside target` | DIR-1 |
| 340 | `going into tomorrow s session i ll closely observe the behavior around #` | R-PREP |
| 327 | `the yellow levels highlighted at the bottom left of the chart are the primary intraday levels i focus on` | DIR-1 |
| 327 | `to avoid impulsive decisions at poor trade locations i follow a simple but effective rule` (first words) | OPS-3 |
| 327 | `this means i m cautious about chasing longs above the final upside target fut and shorts below the final downside target fdt` | DIR-1 |
| 323 | `break and hold above # would target # #` | DIR-1 |
| 312 | `holding below # would target # # #` | DIR-1 |
| 306 | `going into tomorrow s session i will observe #` | R-PREP |
| 289 | `break and hold below # would target # #` | DIR-1 |
| 280 | `holding above # would target # # #` | DIR-1 |
| 60 | the balance guidelines rule: fade a failed breakout to the other side of balance (paraphrase) | DIR-4 |
| 21 | `if there s a lack of continuation following a breakout attempt it can trigger moves in the opposite direction` | BOOK-1 |
| 19 and 7 | `i do not back adjust my charts`, in two wordings | CAL-2 |
| 7 | `roll gaps often tend to get filled` (below the 15-post bar, kept for CAL-2) | CAL-2 |

The census also found posts whose only hit on a concept is a standing sentence: D-CAUTION 325 and
295 posts on its top two, D-CHASE 299 and 253, R-PSY 378 and 302, V-VIX 445, V-VIXCONF 756, and
D-FADE 60. Those posts count in the "+ N bp" figures and not in Text or Union.

## 8. The flags

**Namespaces.** The directive's rules carry the labels R1 to R8 in the code
(`mech_directive.py:516-656`), written here as "directive rule R1" and so on. The volume profile
gap analysis has its own R1 to R14 (`docs/vp-gap-analysis-2026-09.md:194-242`), written here as
"VP R1" and so on. Codes like A2 or H7 are the volume profile doctrine's rows
(`docs/vp-doctrine-2026-09.md`).

**Card fields.** Concepts; Counts (*measured*, from the census); The trader (*convention*); The
code today (*mechanism*); Screen (my proposal); Examples (*observed*).

### `FLOW-1`: absorption, then the other side initiates

- **Concepts:** F-ABS, F-AGGPASS, F-ABSAGG, F-MISMATCH, and F-EFFORT (also VP A9). L-BIG is
  evidence: both of its captures are absorption callouts.
- **Counts:** F-ABS 79 captures (77 posts) and 207 text posts, 230 in the union. F-AGGPASS 115
  captures and 329 text posts, 351 in the union. F-ABSAGG 3 captures and 14 posts. F-MISMATCH 8
  captures, all footprints, and no post. F-EFFORT 30 captures and 110 posts, first authored in
  capture 1.
- **The trader:** absorption is half a read. Aggressive participants hit into passive ones and
  price doesn't move, and the setup completes only when the other side then initiates. The
  footprints label both halves in delta: the absorbed side's minimum delta, then the finishing
  delta of the side that stepped in.
- **The code today:**
  - The reversal gate (`mech_directive.py:462-506`) counts states present together (svi ABSORBING,
    delta DIVERGENT, large trades ABSORBED or CLIMAX, liquidity ABSORPTION_WALL). It has no order,
    so it can't tell absorption followed by initiation from the reverse.
  - `_absorption_wall` (`ai/mech_dimensions.py:436`) sees the passive half only.
  - Three episode types are relatives, and none tests the second half. FLOW_ABSORPTION, 404
    episodes (46 promoted, 31 invalidated, 327 expired), is a forward 300 s price test against the
    aggressor by the event's own `returns_floor_points`. LOADING_PASSIVE, 258 (27, 9, 222), needs
    two held absorptions within 4 ticks. LEVEL_RESOLUTION, 46 (12, 0, 34), opens only on a
    trend-side aggressor.
  - Their ledger weights are 0.08, 0.05, and 0.08 against a conviction threshold of 0.60. Emission
    is armed in all three templates (D465), and D433 measured zero emissions at the shipped
    threshold.
- **Screen:** join `public.absorption_events` to `public.trades` filtered to `source='live'`,
  require an opposite-side initiation within a fixed window after a held absorption, and score the
  trade with and without that second half through the D597 geometry. The difference between the two
  arms is the answer; the first arm alone repeats FLOW_ABSORPTION's test.
- **Examples:**
  - "Aggressive sellers (Min Delta -746) were absorbed, followed by aggressive buyers stepping in
    (Delta Finish +524)." (capture 2025-10-09)
  - "The buying effort was absorbed by passive sellers. Note the positive delta, but negative
    candle." (capture 2023-05-15)
  - "The highest-probability setups occur when counter-trend initiative fails to meaningfully shift
    the direction of the auction." (2026-04-19)
  - "that selling effort didn't result in any downward momentum at the balance low" (2023-01-31)

### `FLOW-2`: delta per bar and per session

- **Priority:** low.
- **Concepts:** F-BARDELTA, F-SESSPLIT, F-DPROF, and F-DELTA.
- **Counts:** F-BARDELTA 59 captures (48 of them footprints) but only 2 posts. F-SESSPLIT 41
  captures (32 footprints) and 2 posts. F-DPROF 14 captures and 30 posts. F-DELTA 135 captures and
  132 posts.
- **The trader:** the footprints print each bar's maximum, minimum, and finishing delta, and split
  delta and volume by session. A period that peaks hard and finishes weak is effort that faded.
- **The code today:** `classify_cumulative_delta` (`ai/mech_dimensions.py:309`) classifies a running
  cumulative series. It keeps no period's peak against its finish and no split by session.
- **Screen:** none on its own. The concept is almost entirely visual, so the corpus gives no rule to
  test. It's a feature for FLOW-1 and FLOW-3.
- **Example:** "The A-period experienced a Max Delta of +3118 but ultimately closed at +799"
  (2023-06-20)

### `FLOW-3`: delta divergence at a failed extreme

- **Concepts:** F-DIV, F-CVD, F-EXHPRINT, and D-EXH.
- **Counts:** F-DIV 14 captures and 18 posts. F-CVD 8 captures and 4 posts. F-EXHPRINT 10 captures
  and 13 posts. D-EXH 18 captures and 57 posts.
- **The trader:** a divergence matters where price makes a new extreme and fails. The divergence is
  the evidence that the failure is real, and the trade is the fade.
- **The code today:** DIVERGENT from `classify_cumulative_delta` carries bias NEUTRAL and no level,
  and directive rule R3 (`mech_directive.py:578-583`) turns a price and delta divergence into WAIT
  unless the reversal gate passes. So the code stands aside on the condition the author fades.
- **Screen:** a split of BOOK-1's replay: the failed-extreme events with and without a delta
  divergence on the probe.
- **Examples:**
  - "The look below the ON low and fail had a notable delta divergence, indicating downward
    exhaustion." (2023-05-15)
  - "Failure above ONH with notable delta divergence." (capture 2023-06-30)
  - "Notice how price made a new low while cumulative volume delta (CVD) did not, signaling a lack
    of aggressive seller participation" (2026-04-29)

### `FLOW-4`: trapped traders

- **Concepts:** F-TRAP.
- **Counts:** 105 captures (100 posts) and 230 text posts, 285 in the union. First authored at
  capture 26.
- **The trader:** a failed break leaves the side that initiated it offside. Their exit fuels the
  move back, and the author marks where they're trapped as a level to carry forward.
- **The code today:** "trapped" is absent from `src/` as an identifier (premise P10).
  `_squeeze_watch` (`mech_directive.py:1007-1028`) names a side from the price trend plus an
  exhaustion state or from the carried squeeze. It uses no level and no trapped side.
- **Screen:** with DIR-2. Record the trapped side and its level at each failed break from BOOK-1's
  replay, then test whether moves toward the trapped side's stops travel further than the control.
- **Examples:**
  - "I marked an area from Tuesday's session where sellers are potentially trapped, given how
    Wednesday's session rejected Tuesday's weakness." (2024-12-12)
  - "TRAPPED AGGRESSIVE BUYERS" (capture 2026-03-18)

### `FLOW-5`: pace

- **Priority:** low.
- **Concepts:** F-VPS, F-PACE, F-TAPE, and D-MOMO.
- **Counts:** F-VPS 20 captures, all footprints, and no post. F-PACE 2 captures and 100 posts.
  F-TAPE 2 captures and 11 posts, with 4 of 8 hand-read uses in the tape-reading sense. D-MOMO 4
  captures and 325 posts.
- **The trader:** pace is how fast a move travels, and a false breakout should reverse at speed. It
  is used descriptively, with no threshold.
- **The code today:** "momentum" in the code is the options regime, where MOMENTUM means short
  gamma (`ai/mech_dimensions.py:745`). In `ai/cross_context.py`, which builds the ES and NQ brief,
  "pace" is the sibling's relative volume against its 20-day pace.
- **Screen:** none. The corpus gives no testable rule.
- **Example:** "During a false breakout, this is the downside pace you want to see." (capture
  2024-02-21)

### `BOOK-1`: failed auction at a named extreme

- **Concepts:** B-LAAF, B-FAILBO, and B-STOPRUN, with S-PRIOR as the references.
- **Counts:** B-LAAF 195 captures (189 posts) and 102 text posts, 254 in the union. 168 of the 195
  place it at a price, rising by year, 2023 to 2026: 9, 15, 51, and 93. B-FAILBO 50 captures and 214
  posts, plus 21 posts carrying the standing sentence. B-STOPRUN 11 captures and 21 posts.
- **The trader:** "look above and fail" (LAAF) and "look below and fail" (LBAF): price trades beyond
  a named reference, finds no continuation, and returns. The author fades it to the other side of
  balance. The references are named: the prior RTH high and low, the overnight high and low, the
  prior day, the prior week, and the edges of balance.
- **The code today:**
  - STOP_RUN_RECLAIM is the nearest relative: 55 episodes (20 promoted, 19 invalidated, 16
    expired). The reclaim is a completed minute bar within 3 bars (600 s), the penetration is 5% of
    `near_max_ticks`, and confirmation has 300 s.
  - The nearest references are the volume profile tracker's `prior_high` and `prior_low`, which are
    the prior full CME session's extremes, rolled at 17:00 New York time (`main.py:4588-4617`,
    `indicators/volume_profile/tracker.py:261-278`), and `_session_candidates`' five-day extremes
    per killzone (`indicators/liquidity/historical_levels.py:286`). No RTH high or low, overnight high or low, or initial
    balance exists as an identifier on the live path (premise P11). The research path has the prior
    RTH extremes, `research/signal_capture.py` `prior_cash_session_extremes`.
  - Those references reach STOP_RUN_RECLAIM only as confluence.
    `indicators/liquidity/heatmap.py:280` passes them as `extra_candidates`, a level is tagged
    confluence only with more than one source (`indicators/liquidity/clustering.py:788-789`), and
    a one-source bin becomes a structure level (`clustering.py:799-801`) that fires no event
    (`heatmap.py:284`).
  - The hilo families aren't the author's references. The daily family spans the CME session, the
    weekly one is a rolling seven days, the monthly one is month to date, and `_aggregate_window`
    mixes contracts across a roll.
  - `_realized_break` (`ai/mech_dimensions.py:486`) has no reclaim test, and directive rule R7 caps a
    sweep into emptiness at WEAK and never fades it.
  - BREAK_ACCEPT, the opposite reading, has 1,618 episodes (926 promoted, 690 invalidated, 2
    expired). They're still recorded, and they file nothing into the ledger while
    `file_break_accept` is False (`episodes/ledger.py:551-552`, D581).
- **Screen:** a minute-bar replay from `research.fm_bars` at the prior RTH high and low, the
  overnight high and low, and the prior week's extremes. The event is a probe beyond the reference
  that closes back inside within N bars, faded to the other side of balance, scored beside the
  STOP_RUN_RECLAIM episodes as they stand. DIR-4, FLOW-3, and OPS-2 are splits of this replay, and
  it answers D577's first reopen trigger, break confirmation as a measured weakness. The value-area
  half belongs to VP R6.
- **Checks (2026-09-24):** planned in `tasks/book1-screen-2026-09-24.md` under the ruling. Data:
  full sessions from June 2026 on ES and NQ and from April on GC, read from `public.minute_bars`
  rather than `research.fm_bars`. Integration: my recommendation is to open STOP_RUN_RECLAIM from
  probes at the session references, with a separate episode type only if the census shows that
  reference probes are rarely confirmed. Value is the census's to measure.
- **Examples:**
  - "The overnight session kicked off with a sneaky look above and fail of Monday's RTH high,
    trapping aggressive buyers" (2025-11-11)
  - "after a look below and fail of Friday's low, buyers essentially took control of the auction."
    (2025-05-05)
  - "This setup involved a liquidity sweep above 4141, which was followed by a solid flush."
    (2023-05-10)
  - "This failed breakout triggered a move in the opposite direction" (2024-03-14)
  - "a failure below the overnight low (ONL) is a solid fade setup when gapping lower" (2026-07-23)

### `BOOK-2`: order-flow levels carried forward

- **Concepts:** B-OFL and F-IMB (order-flow imbalance, VP H7).
- **Counts:** B-OFL 9 captures and 83 posts, 88 in the union, and plan premise 63 counted 32 posts
  that pivot on such a level. F-IMB 2 captures and 2 posts.
- **The trader:** a price where order flow showed notable activity (absorption or a defended level)
  is carried as a level into later sessions and dated by the session that made it.
- **The code today:** no identifier names a carried order-flow level (premise P12). Refill episodes
  (D358) are published and persisted with no influence on emission
  (`indicators/liquidity/refill.py:25-26`). The stored absorption and sweep events are the raw
  material.
- **Screen:** carried levels built from held absorptions, scored on the first retest against a
  random price at the same distance.
- **Examples:**
  - "I'm observing 4040 short term, orderflow level from 1/23." (capture 2023-01-25)
  - "Notable orderflow activity was observed at 4410, which is the Monthly Extreme High (June)."
    (2023-06-22)

### `CAND-1`: inside and outside bars

- **Concepts:** K-INOUT.
- **Counts:** 183 captures (181 posts) and 292 text posts, 357 in the union. First authored at
  capture 5.
- **The trader:** an inside day defines a range. Its break, and above all a failed break, is the
  setup. Outside days and weeks are marked as directional.
- **The code today:** no identifier (premise P10). The candlestick plan's revision 2
  (`tasks/candlestick-specialist-plan.md:190-264`) has no inside or outside bar.
- **Screen:** add the inside day's high and low as a reference family in BOOK-1's replay.
- **Examples:**
  - "OUTSIDE WEEK UP AT 4492" (capture 2023-07-03)
  - "after the failure above Friday's inside day high" (2024-05-28)

### `CAND-2`: the close against a level

- **Concepts:** K-CLOSE.
- **Counts:** 35 captures (34 posts) and 95 text posts, 123 in the union.
- **The trader:** acceptance is a close. A daily close beyond a level, or a 30-minute bar close,
  separates a break from a probe.
- **The code today:** the PRICE_CLOSE tokens from `_select_invalidation`
  (`mech_directive.py:918`), consumed at `signals/bias_tracker.py:515`, only end a trade.
- **Screen:** split BOOK-1 and VP R6 by whether a 30-minute bar closed beyond the level.
- **Examples:**
  - "DAILY CLOSE ABOVE IS THE MOST BULLISH OUTCOME" (capture 2023-07-12)
  - "the market failed to achieve a 30-minute bar close above the Smashlevel of 4403" (2023-10-11)
  - "Daily close above is buyers most favorable scenario." (capture 2023-03-28)

### `CAND-3`: timeframe state

- **Concepts:** K-TF (also VP R1).
- **Counts:** 45 captures (44 posts), 38 of them in 2026, and 167 text posts. 39 place it, 35 of
  those in 2026.
- **The trader:** each timeframe's state is named (one-time framing up or down, or balance), and the
  daily trade is read inside the weekly and the monthly.
- **The code today:** the candlestick plan's CS32 covers 15 minutes to daily, and CS35 records that
  the higher timeframe isn't wired (D583 and D584).
- **Screen:** condition an existing screen on the higher timeframe's state. No new detector.
- **Example:** "The daily is now one-time framing down, while the weekly timeframe is back in balance
  after ending its one-time framing higher." (2026-08-18)

### `CAND-4`: islands

- **Priority:** low.
- **Concepts:** K-ISLAND.
- **Counts:** 14 captures and 8 posts.
- **The trader:** an island top or bottom traps inventory on the far side of the gaps.
- **The code today:** nothing.
- **Screen:** too rare on this tape to screen alone.
- **Example:** "ISLAND TOP TRAPPED INVENTORY" (capture 2025-01-31)

### `CAND-5`: reversal bars read by order flow

- **Priority:** low.
- **Concepts:** K-CANDLE, K-REV, and K-NAMED.
- **Counts:** K-CANDLE 24 captures and 12 posts, with 278 mentions in the visual descriptions. K-REV
  7 captures and 9 posts. K-NAMED 6 captures and 1 post.
- **The trader:** the reversal bar is defined by its order flow, absorption followed by initiation,
  and not by its shape.
- **The code today:** the candlestick plan names shapes.
- **Screen:** none of its own. It is FLOW-1 read on one bar.
- **Examples:**
  - "Entry bar using reversal bar as risk" (capture 2026-08-14)
  - "A textbook reversal bar printed in terms of order flow, with seller absorption followed by buyer
    initiation." (2026-01-06)

### `CAL-1`: release-anchored levels and behaviour

- **Concepts:** C-REL, C-PRE, and C-POST, with G-VOLREG's release sense.
- **Counts:** C-REL 63 captures (62 posts) and 359 text posts, 386 in the union, first authored at
  capture 3. C-PRE 2 captures and 56 posts. C-POST 3 captures and 76 posts.
- **The trader:** a release is an event and a level. The release high, the FOMC breakout point, and
  the CPI high are carried as levels. Trading quietens before a release, and positions are closed
  ahead of FOMC.
- **The code today:** no release-anchored level. The directive's CAUTION line fires when the next
  event is 60 minutes or less away (`mech_directive.py:1115-1128`), and D575 puts it four hours late.
  The calendar keeps USD, EUR, GBP, and JPY events (`news/calendar.py:36`) of impact 3 and above
  (`:327`).
- **Screen:** the timing half is blocked on D575. After it, add the release high and low as
  references in BOOK-1's replay, and compare the realized range in the window before a release with
  a control.
- **Examples:**
  - "FOMC BREAKOUT POINT AT 5247" (capture 2024-04-11)
  - "CPI HIGH AT 5221.00" (capture 2024-03-14)
  - "it is notably less risky to engage in trading activities prior to the FOMC meeting and close
    all positions 30 minutes in advance" (capture 2023-05-03)
  - "ROTATIONAL ACTIVITY PRIOR TO FOMC" (capture 2023-05-04)
  - "News-driven liquidation break finds responsive buyers at the initial downside target (DT1)"
    (capture 2026-07-13)

### `CAL-2`: roll, settlement, and the spliced chart

- **Concepts:** C-ROLL, C-SETTLE, and C-SPLICE.
- **Counts:** C-ROLL 27 captures and 99 posts, plus 46 standing. C-SETTLE 57 captures and 92 posts.
  C-SPLICE 42 captures and 108 posts, plus 70 standing.
- **The trader:** the charts aren't back-adjusted. After a roll the expiring contract's settlement
  is marked as a gap level, because roll gaps tend to fill. The daily close is read against
  settlement.
- **The code today:** `settlement_price` is stored by the historical feed, the backfill, and the
  models, and never used as a level (premise P11). `_aggregate_window` mixes contracts across a
  roll.
- **Screen:** with CON-3. After each quarterly roll in `research.front_month`, test whether price
  trades the old contract's settlement, in the new contract's terms, within N sessions, against a
  random level at the same distance. There are four rolls a year, so the power is low.
- **Examples:**
  - "I suggest marking 4461.75 (ESU23 Settlement) on your chart, as roll gaps often tend to get
    filled." (2023-09-13)
  - "sellers have yet to secure a daily close below Tuesday's settlement." (2025-08-18)

### `CAL-3`: holiday sessions

- **Priority:** low.
- **Concepts:** C-HOL and B-THIN.
- **Counts:** C-HOL 18 captures and 87 posts. B-THIN 24 posts, and every hand-read sample was a
  holiday.
- **The trader:** a holiday session is treated as overnight, and the holiday gap is a level.
- **The code today:** holidays are handled (`context_engine.py:474-487`, `mech_inputs.py:216`,
  and `CalendarFacts.holiday_semantics`). Only the holiday gap is missing, and that belongs to CON-3.
- **Screen:** inside CON-3.
- **Examples:**
  - "Monday's holiday session has been removed from the chart, as it is treated as an overnight
    session." (2026-01-20)
  - "Holiday Gap 7495.00" (capture 2026-05-29)

### `CAL-4`: expiry and month end

- **Priority:** low.
- **Concepts:** C-EXPIRY and C-MONTHEND.
- **Counts:** C-EXPIRY 1 capture and 30 posts. C-MONTHEND 1 capture and 3 posts.
- **The trader:** quarterly options expiry and VIX expiry are named as event risk.
- **The code today:** `CalendarFacts` already carries `front_expiration`, `front_dte`, and
  `next_monthly_termination_dte`.
- **Screen:** none needed before the others.
- **Example:** "given high-impact events such as NFP, VIXperation, CPI, and quarterly OPEX"
  (2025-12-21)

### `CAL-5`: earnings

- **Concepts:** C-EARN.
- **Counts:** 1 capture and 55 posts, plus 97 standing.
- **The trader:** megacap earnings after the close are named as event risk for the next session.
- **The code today:** "earning" appears only in `ai/prompt_builder.py`, on the LLM path, which is
  off. This applies to ES and NQ only.
- **Screen:** needs an earnings calendar first.
- **Example:** "NVDA earnings tomorrow after hours." (2024-08-27)

### `CAL-6`: unscheduled news and weekend headlines

- **Concepts:** C-NEWS, C-WEEKEND, and G-GEO.
- **Counts:** C-NEWS 6 captures (5 posts) and 154 posts, plus 185 standing. C-WEEKEND 14 posts.
  G-GEO 7 captures and 31 posts.
- **The trader:** headlines move the market off-schedule. A weekend with headlines means an
  emotional open, and a news-driven gap is marked as unfinished business.
- **The code today:** the directive's calendar inputs carry scheduled events only, and `ai/`
  imports nothing from `news/`.
- **Screen:** whether stored news items carry unscheduled headlines with usable times is *not
  measured and it matters*, and nothing can be screened until it is.
- **Examples:**
  - "Plenty of headlines over the weekend could set the stage for an emotional open, so stay sharp."
    (2026-04-12)
  - "Unfilled news business AT ~7040.00" (capture 2026-02-02)
  - "tariff pause headlines triggered a vicious move to the upside" (2025-04-07)
  - "Change occurred when a headline about Trump and Xi holding a call dropped, causing the market to
    spike higher." (2025-06-05)
  - "Election gap at 5813.50 filled, triggering a reversal" (capture 2025-01-14)

### `VIX-1`: VIX as confirmation

- **Concepts:** V-VIX and V-VIXCONF.
- **Counts:** V-VIX 835 captures (741 posts) and 506 text posts, plus 931 posts carrying a standing
  VIX sentence, 864 in the union. V-VIXCONF 36 captures and 155 posts. Placed confirmation callouts
  by year, 2023 to 2026: 27, 5, 2, and 0, because the standing sentences carry the rule after 2023.
- **The trader:** every plan names VIX levels. A break and hold with VIX on the confirming side
  confirms it, and a VIX that doesn't cooperate warns of a reversal. There is no fading once price
  and VIX agree.
- **The code today:** no VIX on the mechanical path. D577 deferred it and named the route: CBOE
  at-the-money implied volatility, with a proxy for GC from the Rithmic chain.
- **Screen:** needs a VIX series first. Then split BOOK-1's break events by VIX agreement. GC's
  proxy is its own question.
- **Examples:**
  - "Break of 4114 with the VIX confirming the weakness is not optimal conditions to expect lasting
    reversals." (capture 2023-04-26)
  - "The VIX was not confirming strength, implying that chasing further upside was not favorable."
    (2023-09-14)
  - "Additionally, note the VIX divergence on the lower low in ES." (capture 2025-03-12)

### `CROSS-1`: sibling indices

- **Concepts:** X-SIB (also VP R12).
- **Counts:** 2 captures and 29 posts.
- **The trader:** relative strength between ES and NQ is read as context for the ES trade.
- **The code today:** `ai/cross_context.py` gives the ES and NQ briefs the sibling's price, session
  change, and relative volume. GC gets none, and no mechanical file reads it.
- **Screen:** condition an existing screen on the ES and NQ relative move.
- **Example:** "While ES was consolidating most of the week, NQ was more directional, showing
  relative strength." (2026-04-26)

### `CROSS-2`: cash index translation

- **Priority:** low.
- **Concepts:** X-CASH.
- **Counts:** 20 captures and 38 posts, plus 132 standing.
- **The trader:** cash index levels are translated into futures points.
- **The code today:** the CBOE `_SPX` and `_NDX` chains are translated into futures points for the
  options dimension only.
- **Screen:** none needed.
- **Example:** "10% correction level at 5550 (or SPX 5532 ~ES 5538)" (2025-03-10)

### `CROSS-3`: the overnight session and its handoffs

- **Concepts:** X-SESS and X-ONSESS (also VP R9).
- **Counts:** X-SESS 7 captures and 314 posts. X-ONSESS 31 captures and 583 posts, 590 in the union.
- **The trader:** the overnight inventory (net long or net short), the overnight range against the
  open, and the handoffs between Asia, Europe, and New York are read before the cash open.
- **The code today:** killzones and `_session_candidates` exist. Nothing measures overnight
  inventory. This matters more for GC, which trades 25.2% of its volume in 18:00 to 03:00 and 18.0%
  in 03:00 to 08:20.
- **Screen:** condition BOOK-1 on the overnight inventory's side.
- **Examples:**
  - "The failure of sellers to break below 3975 during the Asian session led to a significant upward
    move in the European session" (2023-03-05)
  - "breaching the overnight low, which is typically the most bearish outcome when gapping lower"
    (2024-10-29)
  - "the overnight inventory was 100% net long" (2025-07-23)

### `DIR-1`: target ladder, final target, and chase limit

- **Concepts:** S-TARGET (also VP R8), D-CHASE, and D-TREND.
- **Counts:** S-TARGET 1,070 captures (811 posts), the most used concept in the corpus. 620 place
  targets at prices and 450 carry only the legend (mostly in 2023 and 2024). 1,113 text posts, plus
  1,083 standing. D-CHASE 44 captures and 305 posts, plus 899 standing. D-TREND 8 captures and 48
  posts.
- **The trader:** every plan lists intraday targets as a ladder with a final upside target (FUT) and
  a final downside target (FDT). The standing rule is caution chasing beyond the final target, and
  refraining from a chase is not an invitation to fade.
- **The code today:** H9 (`_assess_targets`, `signals/construction.py:1362`) matches each target to a
  distinct catalogue magnet. It has no ladder, no final target, and no chase limit. Directive rule
  R8 fades by distance, beyond one value-area width.
- **Screen:** after VP R8 builds the pivot and the ladder, compare entries beyond the final target
  with entries inside it.
- **Examples:**
  - "In the event of Immediate upside continuation, exercise caution chasing into these levels."
    (capture 2026-05-15)
  - "If fading, you know that you are initiating trades against the trend, implying the need to
    adjust your target expectations accordingly." (2023-06-13)

### `DIR-2`: squeeze timing and trapped side

- **Concepts:** D-SQZ and D-SQZTIME.
- **Counts:** D-SQZ 128 captures (124 posts) and 486 posts. D-SQZTIME 7 captures and 42 posts.
- **The trader:** a squeeze has a trapped side, a level, and a time (often the open or the close).
- **The code today:** `_squeeze_watch` has no time, no level, and no trapped side (see FLOW-4).
- **Screen:** with FLOW-4.
- **Examples:**
  - "The M-period formed a poor high, leading to a closing liquidation of trapped late longs."
    (2025-05-13)
  - "True gap down failed, triggering a squeeze" (capture 2025-05-20)

### `DIR-3`: stand aside and caution

- **Concepts:** D-ASIDE and D-CAUTION (also VP H5).
- **Counts:** D-ASIDE 3 captures and 31 posts. D-CAUTION 36 captures (35 posts) and 248 posts, plus
  1,090 standing.
- **The trader:** standing aside is a position. Around FOMC, and whenever clarity is missing, the
  author steps back or sizes down.
- **The code today:** WAIT exists and the directive's rules produce it. The release half waits on
  D575.
- **Screen:** after D575, compare the D597 baseline's expectancy inside and outside the windows the
  author stands aside in.
- **Examples:**
  - "Always remember, not trading is also a position." (2023-01-24)
  - "The market showed its typical volatility during the FOMC meeting, where I prefer to take a step
    back" (2026-07-29)
  - "you either size down or step aside and let the market stabilize" (2025-03-04)

### `DIR-4`: fade the failed breakout to the other side of balance

- **Concepts:** D-FADE, with B-FAILBO.
- **Counts:** D-FADE 18 captures and 130 posts, plus 60 posts carrying the balance guidelines rule.
- **The trader:** fade only after the breakout fails, never while it holds, and never while VIX
  confirms it. The target is the other side of balance.
- **The code today:** directive rule R8 fades by distance from value, and R7 never fades.
- **Screen:** a split of BOOK-1, with the other side of balance as the target.
- **Examples:**
  - "Lack of continuation (Failed breakout / Look above/below and fail), you want to fade and target
    other side of balance." (2023-02-08)
  - "Cautious fading a breakout, unless it clearly fails." (capture 2023-10-17)
  - "CAUTION FADING BALANCE BREAKOUT" (capture 2023-07-12)
  - "There should be no fading once ES > 4117 and VIX < 17.80." (capture 2023-04-28)

### `CON-1`: the family of VWAPs

- **Concepts:** S-VWAP (also VP R10).
- **Counts:** 591 captures (526 posts) and 219 text posts, 626 in the union. First authored at
  capture 2. 579 place it, by year: 148, 148, 164, and 119. The keys name weekly (47 captures), FS
  (44), monthly (35), and RTH (9) anchors, and the prose adds YTD and all-time-high anchors.
- **The trader:** anchored VWAPs are standing references, used every year of the corpus.
- **The code today:** no VWAP computation in `src/`. The one hit is a word list in
  `ai/output_quality.py:70` (premise P10). VP R10 is a session VWAP; this flag extends it to
  anchors.
- **Screen:** computable from stored minute bars. Score the first retest of each anchored VWAP
  against a random level at the same distance.
- **Examples:**
  - "YTD VWAP AT 4032" (capture 2023-05-05)
  - "the ATH VWAP, the 20-day VPOC" (2025-04-13)

### `CON-2`: moving averages

- **Concepts:** S-MA.
- **Counts:** 282 captures (273 posts) and 90 text posts. Placed by year: 89, 76, 87, and 29, so use
  is falling.
- **The trader:** daily moving averages, the 200 above all, are marked as references.
- **The code today:** no price moving average. The only EMA is svi's pressure EMA (premise P10).
- **Screen:** first retest against a random level, as for CON-1.
- **Example:** "we've breached the daily MA200." (2026-03-22)

### `CON-3`: gaps

- **Concepts:** S-GAP (also VP R9).
- **Counts:** 450 captures (423 posts) and 694 text posts, 804 in the union. First authored at
  capture 1.
- **The trader:** unfilled gaps, true gaps, holiday gaps, election gaps, and roll gaps are carried
  as levels until filled.
- **The code today:** no gap level (premise P10).
- **Screen:** fill rate by gap type against a random level at the same distance, with CAL-2's roll
  gaps and CAL-3's holiday gaps as two of the types.
- **Examples:**
  - "Unfilled Gap 6792.00" (capture 2025-12-01)
  - "TRUE GAP FILLED" (capture 2025-02-10)

### `CON-4`: milestone levels

- **Concepts:** S-ATH, S-PCT, S-QTR, and S-OPEN in its level sense.
- **Counts:** S-ATH 222 captures and 360 posts. S-PCT 91 captures and 81 posts. S-QTR 35 captures
  and 43 posts. S-OPEN 94 captures and 329 posts, of which about 4 in 12 hand-read uses are the open
  as a level.
- **The trader:** the all-time high, the year's opening price, the prior year-to-date extremes,
  correction percentages, and quarterly extremes are levels.
- **The code today:** none of them exists as an identifier (premise P10).
- **Screen:** first retest against a random level, as for CON-1.
- **Examples:**
  - "We carry forward the overnight all-time high at 7036.25 as unfinished business, given that it
    remained untested during RTH." (2026-01-13)
  - "aligns with the 2026 opening price at 6927" (2026-02-01)
  - "Prior YTD Low 5813.00" (capture 2025-03-07)
  - "QUARTERLY EXTREME HIGH AT 5071" (capture 2024-03-06)

### `CON-5`: session reference levels

- **Concepts:** S-ON, S-IB, S-MID, and S-PRIOR (also VP R3 and R4).
- **Counts:** S-ON 148 captures and 302 posts. S-IB 135 captures and 401 posts, rising by year: 14,
  10, 53, and 58. S-MID 110 captures and 94 posts. S-PRIOR 68 captures and 45 posts.
- **The trader:** the overnight high, low, and midpoint, the overnight VPOC, the prior RTH high and
  low, and the initial balance and its width frame each session.
- **The code today:** prior extremes exist only as the CME-session `prior_high` and `prior_low`
  (BOOK-1). No RTH, overnight, midpoint, or initial balance level exists on the live path; the
  research path has the prior RTH extremes (P11, corrected 2026-09-24). The initial balance width
  would feed VP R6.
- **Screen:** these are BOOK-1's references, so they're built there first.
- **Examples:**
  - "ON Mid AT 7134.75" (capture 2026-04-23)
  - "Prev. RTH High AT 6722.50" (capture 2025-10-16)
  - "the initial balance was 60 handles wide, which typically sets the stage for rotational
    activity" (2024-11-21)

### `CON-6`: reload areas

- **Priority:** low.
- **Concepts:** S-RELOAD.
- **Counts:** 28 captures and 82 posts.
- **The trader:** a pullback without a failed breakout meets the side that reloads there.
- **The code today:** nothing.
- **Screen:** inside BOOK-1, as the arm without a failure.
- **Examples:**
  - "Sellers tend to reload at higher levels, so caution is necessary." (capture 2023-08-03)
  - "An immediate pullback without a failed breakout is likely to encounter reloading buyers."
    (2023-12-24)

### `OPS-1`: trade management

- **Concepts:** R-MGMT.
- **Counts:** 10 captures and 83 posts.
- **The trader:** book profits at the final intraday targets, before the RTH open if they're reached
  overnight, and at a filled gap. Exhaustion is an exit. Runners are held from a better level.
- **The code today:** MFE and MAE are stored (`signals/path_metrics.py`,
  `research/signal_outcomes.py`, and `research/signal_capture.py:113`), so exit rules can be tested
  against stored signal paths.
- **Screen:** replay the stored paths under the author's exits against the current ones.
- **Examples:**
  - "Exhaustion = exit" (capture 2026-02-13)
  - "Conservative traders should always book profits at the final intraday targets" (capture
    2023-09-08)
  - "Gap filled = good location to book profits if short" (capture 2023-07-28)

### `OPS-2`: invalidation by reclaim

- **Concepts:** R-STOP.
- **Counts:** 16 captures and 44 posts; about 9 in 12 hand-read uses are the author's own stop.
- **The trader:** a short is invalidated when price reclaims the level it broke, and the target
  flips to the other side.
- **The code today:** the `_select_invalidation` tokens are closes beyond a level, not a reclaim,
  and H8 (`_assess_stop_hunt`, `signals/construction.py:1286`) judges stop placement, not
  invalidation.
- **Screen:** a split of BOOK-1.
- **Examples:**
  - "Upon reclaiming 4775.75, the short play is invalidated." (capture 2024-01-19)
  - "once back within range, the short play was invalidated and the target becomes the other side of
    the balance area" (2022-12-09)

### `OPS-3`: process and psychology

- **Concepts:** R-PSY, R-SIZE, R-REVIEW, and R-STATS.
- **Counts:** R-PSY 8 captures and 115 posts, plus 899 standing. R-SIZE 2 posts, 1 genuine. R-REVIEW
  2 captures and 5 posts. R-STATS 6 captures and 43 posts.
- **The trader:** avoid impulsive entries at poor locations, review what went wrong, keep emotions
  in check, and think in odds.
- **The code today:** not a specialist. The material serves the manuals, the MT5 journal, and the
  narrative's wording of odds (section 11).
- **Screen:** none.
- **Examples:**
  - "Remaining within the short-term balance increases the odds of sustained responsive activity."
    (2023-12-17)
  - "That time is better spent reflecting on what went wrong, as it's the only way to truly improve."
    (2024-07-10)
  - "Always strive to keep your emotions in check, and if lacking clarity, take a step back and
    reassess the situation." (2024-02-18)

## 9. Measured and not flagged

| Concept | Why no flag |
|---|---|
| O-GAMMA, O-OPTS | The author is silent on dealer gamma and options: 3 and 1 posts in the union. Our options dimension owns the subject on its own evidence. |
| X-OIL, X-GOLD, X-DOLLAR, X-BONDS, X-GLOBAL | Silent. X-DOLLAR and X-BONDS each have one false positive. For GC this means the corpus says nothing about gold's own drivers. |
| X-CRYPTO | One capture, a misread. |
| X-DIV | One use: "Note the NYSE TICK divergence." (capture 2025-05-21). |
| G-BREADTH, G-SENT | G-BREADTH has 2 posts in the union. G-SENT has 6 posts, and none of the 6 uses sentiment as data. |
| G-SEAS | One capture: "Sustained inside day breakout = Santa rally" (capture 2024-12-24). |
| G-RENKO, S-FIB, S-PATTERN | Rare: 8, 12, and 2 posts in the union. |
| B-ICE | 3 posts. Refill (D358) already carries the idea. |
| B-ROUND | 1 of 8 hand-read hits is a round-number level. |
| L-BIG | Evidence for FLOW-1: both captures are absorption callouts. |
| C-LUNCH | 1 post. |
| G-VOLREG | In its regime sense, 0 or 1 of 7 hand-read hits. Its release sense is CAL-1 and VP G4. |
| B-REST, B-BOOKCHART | The liquidity dimension carries resting liquidity and the book chart. |
| C-CLOSE, C-OPENTIME | Volume profile rows: VP F6 and the E rows. |
| F-INIT, VP-IMB | Volume profile rows: VP A2 and A1. |
| S-SWING, S-PIVOT, S-CONF, G-DAYTYPE | Volume profile rows: VP B1, section 18.3 of the doctrine, G6, and D6 with G10. |
| R-PREP | The directive's alternates carry the if-then preparation. |
| D-CHOP | Directive rule R6 plus CON-5. |

## 10. Ranked future work

Since 2026-09-24 the ranking reads through the three checks of section 2. How often the author uses
the concept and how far our code is from it are the value side; whether stored data can test it is
the data check; what it costs is the complexity; whether it transfers to GC and NQ is transfer
information. The order below stands: every reason in it is one of those, and none rests on a
concept passing an edge screen. Each flag's own plan re-checks its row. *Until the ruling this
paragraph listed five criteria in this order of weight: how often the author uses the concept, how
far our code is from it, whether stored data can test it, whether it transfers to GC and NQ, and
what it costs.*

| Rank | Flags | Reason |
|---|---|---|
| 1 | BOOK-1, with DIR-4, FLOW-3, and OPS-2 | The most placed failed-auction concept, rising every year. The code has the nearest relative, STOP_RUN_RECLAIM, but not the author's references. Its data is stored in `public.minute_bars` (`research.fm_bars` is thinner and ends 2026-08-20; `tasks/book1-screen-2026-09-24.md`), the references exist on every product, and one replay answers four flags and D577's first trigger. |
| 2 | DIR-1 | The most used concept in the corpus, and H9 has no ladder. It needs VP R8's pivot first. |
| 3 | VIX-1 | In 931 posts as standing rules and absent from the mechanical path. The cost is a new series (D577). |
| 4 | CON-1 | Placed in 579 captures across every year, absent from `src/`, and computable from stored bars. |
| 5 | FLOW-1 | Supplies the order the reversal gate lacks. Its inputs are stored absorption events and live trades. |
| 6 | FLOW-4 with DIR-2 | 285 posts, and `_squeeze_watch` has no trapped side. It builds on BOOK-1's events. |
| 7 | CON-3 with CAL-2 | 804 posts on gaps, no gap level, and settlement already stored. The roll half has low power. |
| 8 | CON-5 | These are BOOK-1's references; this rank is the cost of keeping them as standing levels. |
| 9 | CAND-1, CAND-2, and CAND-3 | Inside days are frequent (357 posts), and the close and the timeframe state are conditions on other screens. |
| 10 | CAL-1 with DIR-3, then CAL-5 and CAL-6 | Frequent, but the timing half is blocked on D575 and the rest needs new data. |
| 11 | BOOK-2 | A clear idea with little authored use (88 posts). |
| 12 | CON-4 | Frequent, but milestone levels are far apart, so retests are few. |
| 13 | CROSS-3 with CROSS-1 | Needs an overnight inventory measure first. Matters more for GC. |
| 14 | OPS-1 and OPS-3 | Operations material rather than a specialist, though OPS-1 is testable on stored paths. |
| 15 | CON-2 | Use is falling. |
| 16 | CAND-4, CAND-5, CON-6, FLOW-2, FLOW-5, CROSS-2, CAL-3, and CAL-4 | Low: rare, visual only, or already carried. |

## 11. Where else the corpus serves operations

This is the one place the corpus's uses outside the specialists are listed. The volume profile
documents point here rather than keep a second list. The order is my recommendation (D298). Rows
marked *operator* produce text or a design a person reads, so they come back to the operator.

| Order | Use | What the corpus gives | What it needs | Recorded in |
|---|---|---|---|---|
| 1 | **Test the author's own pivots on our ES tape** | Each post names one pivot with a price, for a dated session on the same instrument we store. In July and August 2026, 45 dated pivots have stored ES bars on their date, 37 of them inside our day's range, and the median pivot sits within 3 points of our day's midpoint, so both quote ESU6 (P33). Before the June roll the pivots sit 49 to 70 points below our stored series, a gap I read as the spread to the later contract (P34) | A read-only script. The screen is R3's: when price returns to the pivot, does it respond more often than a matched random level at the same distance? Written now, before any run: the author's pivots pass when they do, with at least 30 pivots. Some posts are dated on a weekend, so the script maps each post to the session it was written for before scoring | This row; P31 to P34 |
| 2 | **The other specialists** | 35 flags | Each flag's screen | Sections 8 and 10 |
| 3 | **The weekly signal review (D506)** | A flag's screen result, and row 1's running result | Nothing new | This row |
| 4 | **The MT5 journal** | Setup names: look above and fail, look below and fail, failed breakout, and fade to the other side of balance | A tag per trade, so D506 can score our own trades by setup | This row |
| 5 | **The narrative's level list** | The CON families | A line in `_LEVELS` (`ai/narrative.py:43-49`, which names VAH, VAL, POC, call wall, and put wall) for any family that ships. The file belongs to another session | This row |
| 6 | **The Tower desk** | Its trigger list maps to BOOK-1, DIR-4, FLOW-1, and FLOW-3 | Nothing until those flags pass a screen | This row |
| 7 | **The brief and the directive's output form** (*operator*) | Three rules bind the output: a conflict is reported as one, no read is a valid read, and without conviction nothing is held. A plan states conditions and responses, not a forecast | R8, which reaches the brief first and signal geometry only after its screen. The brief's wording is the operator's | Doctrine sections 7 and 8; gap analysis W4 and W10 |
| 8 | **The chart** (*operator*) | Which references a practitioner draws | R14; the serializer drops the developing value area, low volume nodes, and untouched points of control | Gap analysis W12 |
| 9 | **The manuals** (*operator*) | The standing rules in section 7 and OPS-3, as *convention* material | The prose | Section 7; doctrine section 8 |
| 10 | **A pre-session drill** (*operator*) | Dated plans that can be compared with our stored sessions: call the pivot and both branches first, then read the author's plan and the tape | Private use only. The text is the author's, so nothing from it is republished | This row |

**Why row 1 comes first.** Every other use carries a practitioner rule as *convention*. Row 1
measures the author's choices themselves on our tape, reads only stored data, and reuses a screen
this work already defines. It has a second use once R8 exists: the share of sessions on which R8's
rule picks the author's pivot measures how faithful the port is. Its limit is size. Price reached
37 of the 45 pivots on their day, which clears the floor of 30 by only seven, so a first result is
weak either way. It grows only if newer posts are added to the corpus, which the operator decides.
The posts before July need a per-day spread to our contract, and our stored ES series can't supply
one, because the expired contracts' history is gone from the plant.

## 12. Premises

| ID | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | The code read is `edc5b392`, and no product path changed after it | measured | `git rev-parse HEAD`; `git diff --stat edc5b392 HEAD -- src config skills scripts` returned nothing | 2026-09-23T18:01Z |
| P2 | The LLM specialists are off and the mechanical dimensions are on, in all three products | measured | `docker compose --env-file .env.prod -p booksmart exec -T <svc> python -c "from booksmart.config import load_ai_config as f; c=f(); print(c.specialist_enabled, c.mech_dimensions_enabled)"` printed `False True` for booksmart, booksmart-es, and booksmart-nq | 2026-09-23T14:10:58Z |
| P3 | `file_break_accept` is False in all three products | measured | the same command with `load_episodes_config` and `print(c.file_break_accept)` printed `False` three times | 2026-09-23T18:01:41Z |
| P4 | The three product containers were created at the 09:48:25Z recreate, from an image built at 09:48:11Z | measured | `docker inspect <c> --format '{{.Created}}'` returned 09:48:25.95Z to 09:48:25.97Z; `docker image inspect booksmart-booksmart --format '{{.Created}}'` returned 09:48:11.85Z | 2026-09-23T18:01Z |
| P5 | With `file_break_accept` False, a BREAK_ACCEPT episode files nothing into the ledger | mechanism | `episodes/ledger.py:551-552`; the default at `ledger.py:97-99`; no template sets the field | 2026-09-23 |
| P6 | BREAK_ACCEPT episodes are still recorded | measured | the P7 query returned 1,615 at 13:36:24Z and 1,618 at 13:58:25Z | 2026-09-23 |
| P7 | Episode counts by type and verdict, as quoted in the cards | measured | `select episode_type, count(*) as n, count(*) filter (where verdict='PROMOTED') as promoted, count(*) filter (where verdict='INVALIDATED') as invalidated, count(*) filter (where verdict='EXPIRED') as expired, min(opened_at)::date as first, max(opened_at)::date as last, now() as at from public.pattern_episodes group by 1 order by 1;` through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c $q` | 2026-09-23T13:58:25Z |
| P8 | `prior_high` and `prior_low` are the prior full CME session's extremes, rolled at 17:00 New York time | mechanism | `main.py:4588-4617` runs the reset at hour 21 or 22 UTC and calls `set_prior_day`; `indicators/volume_profile/tracker.py:261-278` keeps the snapshot's `session_high` and `session_low`; `indicators/liquidity/clustering.py:739-750` tags them `prior_high` and `prior_low` | 2026-09-23 |
| P9 | A one-source level becomes a structure level that fires no event | mechanism | `indicators/liquidity/clustering.py:788-789` and `:799-801`; `indicators/liquidity/heatmap.py:280` and `:284` | 2026-09-23 |
| P10 | These identifiers are absent from `src/`: a VWAP computation, a price moving average, overnight high, low, range, or inventory, initial balance, inside or outside bar, trapped, all-time high, year to date, and a gap level | measured | grep 1 below, case-insensitive over `src`. The hits were a word list at `ai/output_quality.py:70`, svi's pressure EMA (`telegram/formatters.py:489`, `ai/prompt_builder.py:1129-1130`), PULL_UNFILLED in the liquidity path, and one comment at `websocket/serializers.py:864` | 2026-09-23 |
| P11 | No RTH high, low, or open, overnight level, initial balance, opening range, or gap level exists, and `settlement_price` is never used as a level. **Corrected 2026-09-24:** true of the live path only. `research/signal_capture.py` `prior_cash_session_extremes` computes the prior RTH high and low, tested and used by `scripts/score_week_capture.py` (`tasks/book1-screen-2026-09-24.md` P10) | measured | grep 2 below. The hits were `settlement_price` in the historical feed, the backfill, and the models, `prior_high` and `prior_low`, the ATR's `prev_close` (`signals/geometry.py:218-231`), and `prior_close` on the LLM path and in `ai/cross_context.py`. The broad words "overnight" and "gap" have 151 hits in 43 files that weren't read, so the claim covers the named identifiers only | 2026-09-23 |
| P12 | No identifier names a carried order-flow level | measured | grep 3 below hit only the LLM brief's `CARRY_FORWARD` section (`ai/prompt_builder.py`, `ai/output_quality.py:172`) | 2026-09-23 |
| P13 | Census counts, by concept | measured | `python D:\vpx-work\flag_census.py`; output SHA-256 `E1A7E57C28013EFA245E063F4DBCF00597C3734D6C9FAB075B12561FBF39C7C5`, 187,746 bytes | 2026-09-23 |
| P14 | The placed and key-only split | measured | `python D:\vpx-work\flag_legend_check.py`, whose output begins `complete captures read: 1357` | 2026-09-23 |
| P15 | Hand-read precision | observed | up to 6 captures and 6 text hits per concept, sampled by `random.Random(23)` in the census output and read by hand | 2026-09-23 |
| P16 | Saturation by block | measured | the census output's SATURATION and footprint novelty blocks | 2026-09-23 |
| P17 | The code labels the directive's rules R1 to R8 | mechanism | the comments at `mech_directive.py:516-640` and the `fired.append` calls at `:664-699` | 2026-09-23 |
| P18 | `classify_volume_profile` always defers | mechanism | `mech_dimensions.py:953` | 2026-09-23 |
| P19 | The flow vote fuses svi and cumulative_delta, and `_DIM_OF_KEY` covers liquidity, options, and large_trades | mechanism | `ai/specialists/fusion.py:33` and `:205` | 2026-09-23 |
| P20 | H9 matches targets to magnets with no ladder, final target, or chase limit | mechanism | `_assess_targets`, `signals/construction.py:1362` | 2026-09-23 |
| P21 | `_squeeze_watch` has no time, level, or trapped side | mechanism | `mech_directive.py:1007-1028` | 2026-09-23 |
| P22 | The CAUTION line fires within 60 minutes of the next event | mechanism | `mech_directive.py:1115-1128` | 2026-09-23 |
| P23 | The calendar keeps USD, EUR, GBP, and JPY events of impact 3 and above | mechanism | `news/calendar.py:36` and `:327` | 2026-09-23 |
| P24 | Cross context reaches the ES and NQ briefs only | mechanism | `ai/cross_context.py:1-6`; `main.py:2239-2265` builds the binding only when `features.cross_context` is set; `ai/orchestrator.py:2313-2321` | 2026-09-23 |
| P25 | Refill episodes are published and persisted with no influence on emission | mechanism | `indicators/liquidity/refill.py:25-26` | 2026-09-23 |
| P26 | MFE and MAE are stored | mechanism | `signals/path_metrics.py`, `research/signal_outcomes.py`, `research/signal_capture.py:113` | 2026-09-23 |
| P27 | D595 and D597 results | observed | recorded by the edge-screen session in `tasks/state-expectancy-results.md:17-18` and ledger entries 8.69 and 8.70; not re-run here | 2026-09-23 |
| P28 | Sign accuracy at 60 minutes | observed | recorded in `docs/signal-review/2026-09-20/diagnosis.md`; not re-run here | 2026-09-20 |
| P29 | Release times run late by the New York offset | observed | recorded as D575; not re-measured here | 2026-09-23 |
| P30 | ES and GC session volume shares | measured | plan premise 17, which carries its command | 2026-09-21 |
| P31 | 183 posts are dated on or after 2026-02-12, and 181 of them name a pivot price, on 152 dates. 56 are dated on or after 2026-07-16, all with a price | measured | `python D:\vpx-work\overlap_census.py` | 2026-09-23T19:09:06Z |
| P32 | Our stored ES tape: `public.minute_bars` since 2026-02-12, on 189 dates; `public.trades` since 2026-07-16, on 59 dates; and `research.fm_bars` for 2026-06-15 to 2026-08-20, on 51 dates. In `public.minute_bars`, every ES date before September is ESU6, and September holds 16 ESU6 dates and 6 ESZ6 dates | measured | queries 4 and 5 below, and a count of query 5's rows by month and contract | 2026-09-23T19:08:58Z |
| P33 | The median of the author's pivot minus our day's midpoint on ESU6, by month: February -70.0, March -49.0, April -49.2, May -59.0, June -35.6, July -3.0, August +2.6, and September +33.1. In July and August, 45 dated pivots have bars on their date and 37 of them lie inside our day's range | measured | query 5 below, then `python D:\vpx-work\overlap_scale.py` | 2026-09-23T19:09:06Z |
| P34 | So the author's pivots and our stored bars quote the same contract in July and August 2026 only. Before the June roll the author quoted the front month while we store ESU6, and in September the author quoted ESZ6 before our tape rolled on 2026-09-17 | observed | inferred from P32 and P33. The offsets fit a spread to a later contract in sign and size, which isn't measured here, because the expired contracts' history is gone from the plant | 2026-09-23 |

The three greps, each run over `src` on 2026-09-23:

```text
grep 1 (case-insensitive):
vwap|moving_average|\bsma\d*\b|\bema\d*\b|ma200|overnight_(high|low|range|inventory)|\bonh\b|\bonl\b|initial_balance|inside_bar|outside_bar|trapped|all_time_high|\bath\b|unfilled|gap_fill|gap_level|ytd

grep 2:
(?i)globex_(high|low)|\beth_(high|low)|\bon_(high|low|mid|range)\b|\brth_(high|low|open)\b|prior_(high|low|close)|prev(ious)?_(high|low|close)|\bib_(high|low|range|width)\b|opening_range|\bgap_(up|down|size|open)\b|true_gap|roll_gap|settlement_price

grep 3:
(?i)order_?flow_level|orderflow|carried_level|carry_forward
```

Queries 4 and 5, run read-only through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`
on 2026-09-23. Query 5's output went to `D:\vpx-work\es_daily_ranges.csv`, which
`overlap_scale.py` reads.

```sql
-- query 4
SELECT 'minute_bars', min(timestamp)::date, max(timestamp)::date, count(DISTINCT timestamp::date)
  FROM public.minute_bars WHERE left(instrument,2)='ES'
UNION ALL SELECT 'trades', min(ts)::date, max(ts)::date, count(DISTINCT ts::date)
  FROM public.trades WHERE left(instrument,2)='ES'
UNION ALL SELECT 'fm_bars', min(timestamp)::date, max(timestamp)::date, count(DISTINCT timestamp::date)
  FROM research.fm_bars WHERE product='ES';
-- query 5
COPY (SELECT instrument, (timestamp AT TIME ZONE 'America/New_York')::date AS day,
             min(low) AS low, max(high) AS high
      FROM public.minute_bars WHERE left(instrument,2)='ES' AND timestamp >= '2026-02-12'
      GROUP BY 1,2 ORDER BY 2,1) TO STDOUT WITH CSV HEADER
```

## 13. Census rows

Captures by year run 2023 to 2026 and text posts by year run 2022 to 2026, each as a split
separated by slashes. "bp" is the posts where a standing sentence hits. "none" in First or Third
means fewer than one or three authored captures.

| Concept | Flag | Capt | Vis | Types | Capt by year | Text | Text by year | Union | First | Third | Prec. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F-DELTA: delta, any use | FLOW-2 | 135 (127) | 131 | CP25 IR20 FP89 OT1 | 55/26/31/23 | 132 (155) | 10/70/30/13/9 | 227 | 2 | 26 | 12/12 |
| F-CVD: cumulative delta named | FLOW-3 | 8 | 12 | CP1 IR4 FP3 | 4/3/0/1 | 4 (7) | 0/2/0/0/2 | 9 | 167 | 421 | 10/10 |
| F-ABS: absorption | FLOW-1 | 79 (77) | 6 | CP17 IR17 FP44 OT1 | 37/13/16/13 | 207 (270) | 7/68/36/44/52 | 230 | 9 | 40 | 12/12 |
| F-ABSAGG: absorption then aggression | FLOW-1 | 3 | 0 | IR1 FP2 | 0/0/2/1 | 14 | 0/4/1/7/2 | 16 | 269 | 1,093 | 9/9 |
| F-MISMATCH: delta against the bar | FLOW-1 | 8 | 1 | FP8 | 5/1/2/0 | 0 | | 8 | 62 | 313 | 6/6 |
| F-BARDELTA: per-bar delta | FLOW-2 | 59 (57) | 52 | CP4 IR6 FP48 OT1 | 26/9/13/11 | 2 (3) | 0/1/1/0/0 | 58 | 33 | 45 | 8/8 |
| F-DIV: delta divergence | FLOW-3 | 14 | 3 | CP2 IR5 FP6 OT1 | 4/2/4/4 | 18 (19) | 1/8/5/2/2 | 26 | 109 | 280 | 12/12 |
| F-EXHPRINT: exhaustion prints | FLOW-3 | 10 | 5 | CP1 IR2 FP7 | 6/1/1/2 | 13 | 3/4/1/1/4 | 22 | 361 | 424 | 12/12 |
| F-VPS: volume per second, bar duration | FLOW-5 | 20 | 21 | FP20 | 0/6/8/6 | 0 | | 20 | 113 | 159 | 6/6 |
| F-PACE: pace, speed, grind | FLOW-5 | 2 | 3 | FP2 | 1/1/0/0 | 100 (114) | 6/22/22/39/11 | 102 | 433 | none | 8/8 |
| F-TAPE: the tape and time and sales | FLOW-5 | 2 | 0 | IR2 | 1/0/1/0 | 11 | 0/4/2/2/3 | 12 | 838 | none | 4/8 |
| F-TRAP: trapped traders | FLOW-4 | 105 (100) | 27 | CP62 IR14 FP29 | 58/17/19/11 | 230 (305) | 6/71/42/62/49 | 285 | 26 | 40 | 11/12 |
| F-AGGPASS: aggressive and passive participants | FLOW-1 | 115 (113) | 7 | CP27 IR20 FP67 OT1 | 59/26/19/11 | 329 (477) | 17/122/71/54/65 | 351 | 9 | 40 | 12/12 |
| F-INIT: initiative and responsive | VP A2 | 81 (79) | 11 | CP76 IR3 FP2 | 39/18/10/14 | 388 (580) | 10/98/73/105/102 | 427 | 4 | 54 | 12/12 |
| F-EFFORT: effort against result | FLOW-1, VP A9 | 30 | 4 | CP3 IR12 FP15 | 17/5/3/5 | 110 (139) | 8/50/17/15/20 | 126 | 1 | 17 | 12/12 |
| F-SESSPLIT: delta and volume by session | FLOW-2 | 41 | 32 | CP3 IR6 FP32 | 17/8/8/8 | 2 | 0/1/0/0/1 | 43 | 63 | 81 | 8/8 |
| F-DPROF: delta by price | FLOW-2 | 14 | 82 | CP3 IR2 FP9 | 8/3/2/1 | 30 (31) | 4/14/6/3/3 | 41 | 120 | 435 | 12/12 |
| F-IMB: order-flow imbalance | BOOK-2, VP H7 | 2 | 0 | CP2 | 2/0/0/0 | 2 | 1/1/0/0/0 | 4 | 417 | none | 4/4 |
| VP-IMB: auction imbalance | VP A1 | 92 | 36 | CP92 | 12/4/51/25 | 62 (72) | 3/26/8/10/15 | 136 | 8 | 60 | 12/12 in the auction sense |
| B-STOPRUN: stop runs and sweeps | BOOK-1 | 11 | 15 | CP1 IR3 FP7 | 9/0/2/0 | 21 (22) | 2/9/2/4/4 | 30 | 15 | 30 | 12/12 |
| B-LAAF: look above or below and fail | BOOK-1 | 195 (189) | 77 | CP183 IR7 FP4 OT1 | 9/17/56/113 | 102 (123) | 2/11/20/13/56 | 254 | 11 | 31 | 12/12 |
| B-FAILBO: failed breakout or breakdown | BOOK-1, DIR-4 | 50 (49) | 12 | CP46 IR3 FP1 | 6/20/13/11 | 214 (304) + 25 bp | 5/51/52/60/46 | 239 | 48 | 98 | 9/12 |
| B-ICE: iceberg and refill | none | 1 | 0 | FP1 | 1/0/0/0 | 3 (5) | 0/3/0/0/0 | 3 | 420 | none | 4/4 |
| B-REST: resting liquidity | liquidity | 4 | 4 | IR3 FP1 | 3/1/0/0 | 12 (15) | 1/4/1/4/2 | 13 | 15 | 1,288 | 10/10 |
| B-BOOKCHART: order book and liquidity charts | liquidity | 5 | 0 | IR2 FP3 | 2/2/1/0 | 34 (37) | 1/18/5/4/6 | 37 | 34 | 643 | 11/11 |
| B-ROUND: round numbers | none | 2 | 9 | CP1 FP1 | 0/0/2/0 | 22 (26) | 1/6/5/9/1 | 24 | 699 | none | 1/8 |
| B-OFL: order-flow level | BOOK-2 | 9 | 1 | CP3 IR3 FP3 | 6/1/2/0 | 83 (94) | 0/29/21/18/15 | 88 | 19 | 117 | 12/12 |
| B-THIN: thin liquidity | CAL-3 | 1 | 1 | CP1 | 0/0/1/0 | 24 (29) | 1/1/3/10/9 | 24 | 221 | none | 0/7 as liquidity; every sample a holiday |
| L-BIG: large prints | FLOW-1 evidence | 2 | 12 | IR2 | 2/0/0/0 | 0 | | 2 | 19 | none | both absorption callouts |
| K-CANDLE: candles, any use | CAND-5 | 24 | 278 | CP2 IR3 FP19 | 14/5/3/2 | 12 | 2/7/2/1/0 | 34 | 9 | 68 | 12/12 |
| K-CLOSE: the close | CAND-2 | 35 (34) | 15 | CP27 IR1 FP7 | 24/4/2/5 | 95 (106) | 10/54/18/5/8 | 123 | 9 | 24 | 11/12 |
| K-REV: reversal candles and wicks | CAND-5 | 7 | 83 | CP1 IR2 FP4 | 1/2/2/2 | 9 | 0/2/3/3/1 | 15 | 40 | 223 | 12/12 |
| K-INOUT: inside and outside bars | CAND-1 | 183 (181) | 69 | CP181 IR1 FP1 | 56/62/45/20 | 292 (592) | 12/82/95/81/22 | 357 | 5 | 24 | 12/12 |
| K-ISLAND: island | CAND-4 | 14 | 9 | CP14 | 10/0/4/0 | 8 | 0/4/0/4/0 | 17 | 35 | 443 | 12/12 |
| K-NAMED: named candles | CAND-5 | 6 | 1 | CP1 IR1 FP4 | 2/1/0/3 | 1 | 0/0/1/0/0 | 7 | 9 | 1,128 | 7/7 |
| K-TF: timeframes named | CAND-3, VP R1 | 45 (44) | 23 | CP43 IR1 OT1 | 2/2/3/38 | 167 (225) | 5/24/32/44/62 | 193 | 307 | 319 | 12/12 |
| C-REL: named releases and the Fed | CAL-1 | 63 (62) | 20 | CP54 IR9 | 33/24/5/1 | 359 (537) | 13/88/125/95/38 | 386 | 3 | 8 | 12/12 |
| C-NEWS: news | CAL-6 | 6 (5) | 0 | CP4 IR2 | 0/0/3/3 | 154 (180) + 185 bp | 15/22/28/52/37 | 157 | 199 | 607 | 12/12 |
| C-PRE: before a release | CAL-1 | 2 | 0 | CP1 IR1 | 2/0/0/0 | 56 (73) | 3/23/15/12/3 | 56 | 37 | none | 8/8 |
| C-POST: after a release | CAL-1 | 3 | 0 | IR3 | 1/0/1/1 | 76 (82) | 3/17/21/18/17 | 77 | 421 | 1,198 | 8/9 |
| C-HOL: holidays | CAL-3 | 18 | 6 | CP17 OT1 | 1/3/8/6 | 87 (121) | 4/13/22/31/17 | 98 | 171 | 221 | 12/12 |
| C-ROLL: roll | CAL-2 | 27 | 13 | CP27 | 9/2/10/6 | 99 (226) + 46 bp | 0/29/30/18/22 | 114 | 59 | 88 | 12/12 |
| C-SETTLE: settlement | CAL-2 | 57 | 12 | CP56 IR1 | 21/19/12/5 | 92 (110) | 2/39/23/20/8 | 125 | 14 | 80 | 12/12 |
| C-SPLICE: spliced chart | CAL-2 | 42 | 4 | CP42 | 3/18/12/9 | 108 (175) + 70 bp | 1/20/33/29/25 | 130 | 88 | 154 | 12/12 |
| C-EXPIRY: options expiry and witching | CAL-4 | 1 | 0 | CP1 | 0/0/0/1 | 30 | 2/3/8/15/2 | 31 | 820 | none | 7/7 |
| C-EARN: earnings | CAL-5 | 1 | 1 | CP1 | 0/0/1/0 | 55 (64) + 97 bp | 0/8/8/29/10 | 56 | 1,101 | none | 7/7 |
| C-MONTHEND: month, quarter, and year end | CAL-4 | 1 | 0 | CP1 | 0/0/1/0 | 3 | 1/1/1/0/0 | 4 | 1,004 | none | 4/4 |
| C-WEEKEND: the weekend | CAL-6 | 0 | 1 | | | 14 | 0/0/2/6/6 | 14 | none | none | 6/6 |
| C-LUNCH: lunch | none | 0 | 24 | | | 1 | 0/0/0/0/1 | 1 | none | none | 1/1 |
| C-CLOSE: into the close | VP F6 | 4 | 20 | CP3 IR1 | 2/0/1/1 | 51 | 3/12/14/12/10 | 55 | 397 | 1,102 | 10/10 |
| C-OPENTIME: opening minutes | VP E rows | 4 | 5 | CP1 IR1 FP2 | 2/2/0/0 | 90 (95) | 4/28/28/19/11 | 92 | 17 | 971 | 10/10 |
| O-GAMMA: gamma and dealer hedging | none | 2 | 1 | CP2 | 1/1/0/0 | 1 | 0/1/0/0/0 | 3 | 888 | none | not read |
| O-OPTS: options | none | 0 | 0 | | | 1 | 0/0/0/1/0 | 1 | none | none | not read |
| V-VIX: VIX | VIX-1 | 835 (741) | 88 | CP730 IR96 FP8 OT1 | 268/214/194/159 | 506 (1,011) + 931 bp | 14/166/106/136/84 | 864 | 1 | 3 | 12/12 |
| V-VIXCONF: VIX as confirmation or divergence | VIX-1 | 36 (33) | 3 | CP6 IR29 FP1 | 27/7/2/0 | 155 (215) + 931 bp | 8/77/38/21/11 | 165 | 1 | 19 | 12/12 |
| X-SIB: sibling indices | CROSS-1 | 2 | 0 | CP2 | 0/2/0/0 | 29 (50) | 6/2/8/1/12 | 30 | 103 | none | 8/8 |
| X-CASH: cash index and ETF | CROSS-2 | 20 | 4 | CP20 | 1/1/5/13 | 38 (46) + 132 bp | 1/5/12/12/8 | 55 | 149 | 327 | 12/12 |
| X-BONDS: bonds | none | 1 | 0 | OT1 | 0/1/0/0 | 1 | 0/0/0/1/0 | 2 | 545 | none | false positive |
| X-DOLLAR: the dollar | none | 1 | 0 | OT1 | 0/1/0/0 | 1 | 0/1/0/0/0 | 2 | 545 | none | false positive |
| X-OIL: oil | none | 0 | 0 | | | 0 | | 0 | none | none | no hits |
| X-GOLD: gold | none | 0 | 0 | | | 0 | | 0 | none | none | no hits |
| X-CRYPTO: crypto | none | 1 | 0 | CP1 | 1/0/0/0 | 0 | | 1 | 886 | none | a misread |
| X-GLOBAL: foreign markets | none | 0 | 0 | | | 3 | 0/2/0/1/0 | 3 | none | none | not read |
| X-SESS: Asia, London, and Europe sessions | CROSS-3 | 7 | 8 | CP4 IR3 | 3/1/1/2 | 314 (418) | 15/128/80/60/31 | 317 | 777 | 988 | 12/12 |
| X-ONSESS: the overnight session as context | CROSS-3, CON-5 | 31 | 21 | CP23 IR4 FP3 OT1 | 6/15/4/6 | 583 (810) | 5/64/184/205/125 | 590 | 58 | 92 | 12/12 |
| X-DIV: cross-market divergence other than VIX | none | 1 | 0 | IR1 | 0/0/1/0 | 0 | | 1 | 623 | none | NYSE TICK |
| D-SQZ: squeeze and liquidation | DIR-2 | 128 (124) | 24 | CP88 IR27 FP12 OT1 | 49/25/37/17 | 486 (871) | 26/125/108/131/96 | 524 | 10 | 29 | 12/12 |
| D-SQZTIME: squeeze tied to the open or close | DIR-2 | 7 | 2 | CP1 IR2 FP4 | 3/2/1/1 | 42 (44) | 4/8/5/17/8 | 46 | 19 | 433 | 12/12 |
| D-ASIDE: stand aside | DIR-3 | 3 | 0 | IR2 FP1 | 2/1/0/0 | 31 (32) | 4/6/12/4/5 | 33 | 95 | 893 | 8/9 |
| D-CAUTION: defense and caution | DIR-3 | 36 (35) | 0 | CP23 IR12 FP1 | 21/9/4/2 | 248 (318) + 1,090 bp | 26/86/49/55/32 | 269 | 10 | 74 | about 12/12 |
| D-CHASE: chasing and location | DIR-1 | 44 | 1 | CP15 IR21 FP8 | 22/10/9/3 | 305 (430) + 899 bp | 20/85/70/67/63 | 322 | 1 | 43 | 12/12 |
| D-FADE: fading | DIR-4 | 18 | 4 | CP6 IR8 FP4 | 12/4/2/0 | 130 (156) + 69 bp | 8/51/26/26/19 | 135 | 26 | 63 | 11/12 |
| D-EXH: exhausted move | FLOW-3 | 18 | 4 | CP2 IR11 FP4 OT1 | 9/1/5/3 | 57 (67) | 6/14/9/10/18 | 68 | 250 | 431 | 12/12 |
| D-TREND: with or against the trend | DIR-1 | 8 (7) | 0 | CP2 IR6 | 6/1/1/0 | 48 (56) | 3/20/8/9/8 | 52 | 10 | 591 | 12/12 |
| D-MOMO: momentum | FLOW-5 | 4 | 0 | CP2 IR1 FP1 | 2/2/0/0 | 325 (408) | 0/51/101/104/69 | 328 | 167 | 533 | 10/10 |
| D-CHOP: chop | directive rule R6, CON-5 | 4 | 21 | CP2 IR2 | 2/0/1/1 | 74 (85) | 1/18/8/27/20 | 75 | 289 | 440 | 10/10 |
| S-OPEN: the open as a level | CON-4 | 94 (93) | 75 | CP11 IR64 FP19 | 32/25/21/16 | 329 (451) | 13/68/80/93/75 | 376 | 26 | 44 | about 4/12 in the level sense |
| S-MID: midpoints | CON-5 | 110 (102) | 41 | CP55 IR29 FP24 OT2 | 21/12/37/40 | 94 (109) | 1/20/23/24/26 | 178 | 21 | 55 | 12/12 |
| S-PRIOR: prior session extremes | CON-5, BOOK-1 | 68 (63) | 16 | CP24 IR17 FP27 | 34/8/9/17 | 45 (50) | 6/31/8/0/0 | 104 | 20 | 55 | 12/12 |
| S-ON: overnight levels | CON-5, CROSS-3 | 148 (133) | 59 | CP52 IR44 FP51 OT1 | 44/19/34/51 | 302 (477) | 15/115/85/49/38 | 378 | 9 | 36 | 12/12 |
| S-IB: initial balance | CON-5 | 135 (124) | 45 | CP71 IR33 FP31 | 14/10/53/58 | 401 (569) | 12/83/85/127/94 | 449 | 17 | 101 | 12/12 |
| S-VWAP: VWAP family | CON-1 | 591 (526) | 114 | CP473 IR59 FP57 OT2 | 153/151/167/120 | 219 (280) | 9/54/67/44/45 | 626 | 2 | 5 | 12/12 |
| S-MA: moving averages | CON-2 | 282 (273) | 24 | CP267 IR6 FP6 OT3 | 90/76/87/29 | 90 (105) | 12/40/22/13/3 | 343 | 2 | 5 | 12/12 |
| S-ATH: all-time highs | CON-4 | 222 (221) | 66 | CP220 IR2 | 11/81/61/69 | 360 (843) | 0/13/126/119/102 | 448 | 88 | 92 | 12/12 |
| S-CONF: confluence | VP G6 | 34 (33) | 18 | CP25 IR5 FP4 | 13/14/4/3 | 405 (589) | 12/98/108/109/78 | 425 | 10 | 64 | 12/12 |
| S-GAP: gaps | CON-3 | 450 (423) | 303 | CP425 IR14 FP11 | 147/100/115/88 | 694 (2,039) + 26 bp | 24/191/164/179/136 | 804 | 1 | 4 | 12/12 |
| S-FIB: Fibonacci | none | 4 | 1 | CP4 | 0/0/3/1 | 8 | 0/1/1/5/1 | 12 | 219 | 719 | 10/10 |
| S-PCT: percentage levels | CON-4 | 91 (88) | 13 | CP89 IR2 | 14/27/47/3 | 81 (113) | 8/14/18/29/12 | 146 | 14 | 59 | 12/12 |
| S-PATTERN: chart patterns | none | 1 | 3 | CP1 | 0/1/0/0 | 1 (2) | 0/1/0/0/0 | 2 | 986 | none | not read |
| S-SWING: swing structure | VP B1 | 513 (507) | 52 | CP508 IR2 FP3 | 169/166/116/62 | 634 (1,255) + 192 bp | 52/234/148/119/81 | 882 | 2 | 4 | 12/12 |
| S-TARGET: target ladder, FUT, and FDT | DIR-1, VP R8 | 1,070 (811) | 285 | CP738 IR305 FP27 | 276/216/316/262 | 1,113 (4,011) + 1,083 bp | 37/270/301/293/212 | 1,144 | 1 | 3 | 12/12 |
| S-RELOAD: reload areas | CON-6 | 28 (27) | 12 | CP23 IR1 FP4 | 18/8/2/0 | 82 (90) | 3/27/26/14/12 | 98 | 5 | 79 | 12/12 |
| S-PIVOT: the Smashlevel pivot | VP doctrine section 18.3 | 1,124 (830) | 653 | CP774 IR304 FP44 OT2 | 285/234/328/277 | 994 (1,416) + 150 bp | 29/207/265/277/216 | 1,082 | 2 | 4 | 12/12 |
| S-QTR: quarterly and yearly levels | CON-4 | 35 (34) | 10 | CP34 OT1 | 7/24/4/0 | 43 (64) | 0/8/17/6/12 | 66 | 85 | 108 | 12/12 |
| R-STOP: stops and invalidation | OPS-2 | 16 | 0 | CP3 IR6 FP7 | 9/5/2/0 | 44 (46) | 10/7/4/12/11 | 60 | 34 | 109 | 12/12; own stop about 9/12 |
| R-MGMT: trade management | OPS-1 | 10 | 33 | CP2 IR7 FP1 | 8/0/2/0 | 83 (89) | 11/42/13/11/6 | 88 | 63 | 95 | 11/12 |
| R-PSY: psychology | OPS-3 | 8 | 0 | CP6 IR2 | 6/0/1/1 | 115 (133) + 899 bp | 9/32/30/25/19 | 120 | 1 | 459 | 12/12 |
| R-SIZE: sizing | OPS-3 | 0 | 1 | | | 2 | 0/1/0/1/0 | 2 | none | none | 1 genuine |
| R-REVIEW: review | OPS-3 | 2 | 0 | CP2 | 0/1/1/0 | 5 (7) | 1/2/2/0/0 | 7 | 923 | none | 7/7 |
| R-PREP: preparation | directive alternates | 58 | 14 | CP52 IR6 | 27/19/11/1 | 274 (351) + 159 bp | 15/80/74/61/44 | 314 | 11 | 24 | about 11/12 |
| R-STATS: probabilistic thinking | OPS-3 | 6 | 8 | CP5 IR1 | 2/3/0/1 | 43 (49) | 0/17/12/5/9 | 48 | 82 | 425 | 10/12 |
| G-RENKO: Renko charts | none | 3 | 2 | IR3 | 2/0/1/0 | 5 (6) | 0/0/0/2/3 | 8 | 19 | 1,045 | 8/8 |
| G-SEAS: seasonality | none | 2 (1) | 1 | CP1 IR1 | 0/2/0/0 | 0 | | 1 | 599 | none | not read |
| G-SENT: sentiment | none | 1 | 0 | IR1 | 1/0/0/0 | 5 | 0/2/1/2/0 | 6 | 897 | none | 0/6 as data |
| G-GEO: geopolitics and headlines | CAL-6 | 7 | 0 | CP7 | 0/3/4/0 | 31 (38) | 0/0/7/22/2 | 37 | 166 | 186 | 12/12 |
| G-BREADTH: breadth | none | 1 | 1 | IR1 | 0/0/1/0 | 1 | 1/0/0/0/0 | 2 | 623 | none | not read |
| G-VOLREG: volatility regime | CAL-1, VP G4 | 1 | 3 | CP1 | 0/0/1/0 | 138 (164) | 3/73/35/18/9 | 139 | 1,104 | none | 0 or 1 of 7 in the regime sense |
| G-DAYTYPE: day types | VP D6, G10 | 182 (181) | 45 | CP179 IR2 OT1 | 26/43/70/43 | 299 (446) | 7/63/62/89/78 | 402 | 31 | 53 | 12/12 |

Seven concepts are never authored in a capture: C-WEEKEND, C-LUNCH, O-OPTS, X-OIL, X-GOLD,
X-GLOBAL, and R-SIZE. So 101 of the 108 are authored, which is the saturation table's total.
