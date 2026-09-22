# Candlestick specialist, 2026-09-21: gap analysis of the operator's note

Operator ask, 2026-09-21 (`tasks/operator-rulings.md`, "a candlestick specialist"): a new specialist
that reads the previous 30-minute, 1-hour, 4-hour, and daily candle together with the order flow.
The source is the operator's own note in `docs/candlestick/`. First deliverable: a gap analysis of
that note and a check of which gaps research can fill. Token-efficient: Fable reasons, a cheaper
model researches.

## CONTRACT

**FROZEN:** 2026-09-21

Deliverables.

1. A gap analysis of the operator's note: what it says, what is missing, and who can fill each gap.
2. A research report on the gaps that published work and established practice can fill, with
   sources marked verified or not.
3. A synthesis: which gaps the research closes, which need a measurement on our own tape, which
   need outside data, and which only the operator can answer, as a short question list.

Checks that decide done.

- Every gap carries exactly one "filled by" label from the key in section 1.
- Every research claim in the synthesis cites a source the report marks verified, or is labelled
  unverified.
- The question list to the operator is ten items or fewer.

Anti-goals.

- No specialist design, classifier, code, prompt text, or skill text.
- No measurement study on the tape beyond the one depth query already run. That is sprint work.
- No edit to the operator's note.

## STATUS

**STATUS:** CLOSED on its CONTRACT. All three deliverables are written, the operator accepted the
answers, and the sprint plan is WRITTEN and committed: `tasks/candlestick-specialist-plan.md`, 3,340
lines, `STATUS: complete`. No agent is running. The plan's own STATUS block is the live log from here.
**LAST UPDATED:** 2026-09-21, at the return of the second planner leg.
**DONE:**
- Ruling recorded in `tasks/operator-rulings.md` (2026-09-21, "a candlestick specialist").
- Gap analysis, section 1 below, 18 gaps.
- Tape depth measured (Premises).
- Dispatch record `e880e712`; operator answers `f0369e4c`.
- Research report returned: `docs/candlestick/research-2026-09-21.md`, un-ignored together with the
  operator's note. Sections 2 and 3 written from it.
- The operator's answers to the ten questions, recorded in `tasks/operator-rulings.md` and in
  DECIDED below. Section 4 inventories what the project already has.
**NEXT:** a `fable-planner` leg (Fable 5.1 at xhigh, the operator's pick) was dispatched in the
background on 2026-09-21 to write the sprint plan. No plan reviewer follows it, by operator ruling.
- Plan path: `tasks/candlestick-specialist-plan.md`. The leg creates it in its first minute with a
  STATUS block, so a partial run still leaves a file.
- Commit it reads: the commit that records this dispatch, whose parent is `1160600c`.
- Scope: a full implementation plan for the candlestick specialist, measurement-first (describe,
  join, screen, wire survivors), with every algorithm and every piece of wording verbatim for a GLM
  5.3 Flash implementer, every implementer command under 30 s, and a model-run path beside the
  mechanical one on the same footing as the six existing specialists. It writes only the plan.
- Did it leave anything behind: `ls tasks/candlestick-specialist-plan.md`.
- 2026-09-21: the first leg DIED on a session rate limit with the plan at 1,738 lines and
  `STATUS: in progress`. On disk: CONTRACT, Premises P1 to P38, Decisions CS1 to CS24, the
  operator-editable vocabulary V1 to V7, the strike section, all of Package A, and Working notes
  N1 to N29. Missing: Package B (B1 to B8), the session and records steps, Risks, and the OPEN
  list. The partial plan is committed with this line. A FRESH leg was dispatched to continue from
  the file, not a resume of the dead one, which would replay its whole context.
- 2026-09-21: the second leg RETURNED with the plan complete. It corrected five things in the first
  leg's half, each marked in the plan (the decision count, an incomplete pin census, a
  `docker inspect` command that fails from PowerShell 5.1, a red-state count, an unreproducible
  baseline). I read the Decisions and the vocabulary and checked that `fusion._DIM_OF_KEY` holds
  three keys and no `volume_profile`, which is the footing the plan gives `candles`.
- The `**FROZEN:**` line stays UNDATED, which reverses what this bullet said before. The plan's
  vocabulary (V1 to V7) is text a human reads, and its two strike items (R-A, R-B) change the
  deliverables, so both are the operator's to settle before the block freezes.
- 2026-09-22: the operator reversed the information-only design (it votes on the 30m lean, it
  denies on the 15m candle), took my recommendations on the rest, and asked for the plan to be
  revised with the deferrals noted. A `fable-planner` leg was dispatched in the background to
  write REVISION 2 of the plan in place.
  - Plan path: `tasks/candlestick-specialist-plan.md` (same file; the revision header moves to 2).
  - Commit it reads: the commit that records this dispatch, whose parent is `367a7a6d`. The plan
    content it starts from is `bee44ca5` plus the one NEXT line added at `bee44ca5` itself.
  - Scope: apply the 2026-09-22 rulings (the three dated extensions in `tasks/operator-rulings.md`
    and the DECIDED bullets above): 15m added as the smallest timeframe, vote on the 30m lean as a
    fourth `_DIM_OF_KEY` entry, one hard deny gate in `signals/emission.py` on the 15m candle, the
    screen and survivor table replaced by a replay over the post-sprint signals, strength described
    and measured, target deferred, a `## Deferred` section with triggers. It edits only the plan.
  - Did it leave anything behind: `git diff --stat -- tasks/candlestick-specialist-plan.md` (a
    revision-2 header on line 3 means it started).
  - Deferrals recorded as `docs/work-inventory.md` rows D583 (tier clamp from the higher
    timeframes) and D584 (prior 1h and 4h candle extremes as key-level candidates).
- When it returns: read the changed decisions, date the `**FROZEN:**` line, commit, report the
  reworded skill-doctrine lines to the operator (a consequence of the bias ruling), then step S0
  (worktree `Projects\booksmart-candles`, branch `candles-specialist`).
Earlier dispatch record, kept so the report's origin is legible: the leg ran in the background
(Opus, general-purpose, web research only) and has finished.
- Report path: `docs/candlestick/research-2026-09-21.md`.
- Commit it reads: none. It reads only the operator's note under `docs/candlestick/`, which is
  ignored by git, and the web.
- Scope: ten literature questions (named patterns, close location, wicks, range contraction, candle
  plus volume and flow, multiple timeframes, candle boundaries on a 23-hour market, prior-candle
  levels, trend and location conditioning, TA-Lib and Nison numeric definitions) and free daily
  data sources. It writes only its report.
- Did it leave anything behind: `ls docs/candlestick/research-2026-09-21.md`.
- On its return the research went into section 2 rather than a column in section 1.
**DECIDED:**
- 2026-09-22, operator, on the finished plan: the specialist VOTES in fusion and CAN DENY a signal
  (a long on a strong bearish lower-timeframe candle is not emitted; 15 minutes and below). Both
  reverse the plan's information-only design and go into its revision 2. The remaining decisions
  are delegated to my recommendation on the premise "most effective without unnecessary
  complexity". Verbatim in `tasks/operator-rulings.md`.
- 2026-09-22, second message: the vote's direction is the 30-minute candle's lean (entry, not
  trend); the higher timeframes advise on strength and target, my view asked. Deny, replay in place
  of the screen, the emission drop, the size number and the wording all accepted as recommended.
  The dashboard card is the Intel section's, which moves to Tower: noted for that session in
  `tasks/tower-inputs.md`.
- Measured 2026-09-22 for the smallest-timeframe question: minutes from `signals.generated_at` to
  the first `signal_events` row (joined on `signal_code = signal_id`, events since 09-01, n=134):
  p25 1, median 7, p75 21, p90 50. GC alone (n=42): 2, 8, 15, 43. A signal's outcome usually lands
  inside one 15-minute candle, so a 30-minute candle is stale against the signal's own life.
- The research leg is literature only. Testing the note's claims on the tape is the sprint's first
  step, not part of this deliverable.
- The specialist is a mechanical dimension, not an LLM prompt: every finding since 09-01 is
  `provider='mech'` and `AI_SPECIALIST_ENABLED=false` on all three products.
- Operator answers, 2026-09-21 (verbatim in `tasks/operator-rulings.md`). G1 and G2: definitions are
  percentages of the full candle (body share, each wick's share, where the body sits). G5: the
  note's principles apply to all four timeframes. G10: a candle only describes how price moved in
  its window; "pressure" is not read from it and comes from the order flow, so the specialist's
  own output is a description and the prediction belongs to the joined state. G12 to G15 agreed as
  written. G17: 185 daily candles are taken as enough, with more fetched from the provider if not.
- The work is its own sprint. My recommendation, given on request: a full plan, written after the
  research returns and the question list is answered, measurement-first (describe, join, screen,
  then wire). This task stays a gap analysis and closes on its CONTRACT; the plan is a new file.
- Operator answers to the ten questions, 2026-09-21 (verbatim in `tasks/operator-rulings.md`).
  Q1 and Q2: the daily candle runs 00:00 to 23:00 operator time and the 4-hour and 1-hour candles
  start at 00:00 operator time. Q3: normalising size by time of day is overkill. Q4: what matters
  in the note is the framing of its readings. Q5: key levels are already in the project (section
  4). Q6: closed candles only. Q7: timeframes disagreeing is information, and the specialist is
  expected to produce readings such as a correction inside a continuation. Q8: the specialist
  confirms, denies, or provides information. Q9: direction is screened per product. Q10: the data
  provider first, and the planner is Fable at xhigh so that a weaker model can implement the plan.
- The percentages were one approach and not a ruling. Everything the operator suggests in
  discovery is open to pushback.
- Operator ruling at the dispatch, 2026-09-21: my five answers in section 5 are accepted, which
  settles the day anchor as the 18:00 New York open. No plan reviewer. Every algorithm and every
  piece of wording is verbatim in the plan. The specialist is also runnable by a model, on the
  same footing as the six existing specialists, which are mechanical today and each can be done
  by AI.
**OPEN:**
- CLOSED 2026-09-21 by the ruling above. The day boundary. The operator's 00:00 to 23:00 local candle is the exchange day while the US is
  on daylight time, and one hour off it after 2026-11-01, until March (measured 2026-09-21: 18:00 New
  York is 00:00 local in September and 01:00 local in December). My recommendation is to anchor on
  the 18:00 New York open through `_trading_date_window_utc`, which is what the operator's clock
  shows for eight months and what the published `dhi` and `dlo` levels already use.
- Whether one size number stays (range against the prior 10 candles of the same timeframe). The
  note's own "small candle" and "massive" are size words, and a percentage of the candle's own
  range cannot express them.
- CLOSED 2026-09-21: mechanical or model-written. The operator took my recommendation: a mechanical
  state vocabulary that names the relations (a correction inside a continuation is a state), with
  the wording the operator's to approve.
- How many joined states the screen may test. Disagreement as information multiplies the states,
  and the month's screen already showed the cost: 23 of about 610 tests crossed two standard errors
  against about 28 expected by chance.
- Whether the history plant can serve more daily bars. The record says expired contracts are
  deleted from it, so depth may stop at each contract's life. A premise for the plan to measure.
- Power at 185 daily candles: about 30 per state over six states puts one standard error near 9
  points, so only an edge of 18 points or more would show. Goes to the operator with the plan.

## Premises

| Claim | Label | Evidence | Date |
| --- | --- | --- | --- |
| No code under `src/booksmart` reads candles | measured | `Grep candle -i src/booksmart`: 0 matches in 0 files | 2026-09-21 |
| The panel has six dimensions and none is a price-structure reading | measured | `Grep "^def classify_" src/booksmart/ai/mech_dimensions.py`: svi, cumulative_delta, liquidity, options, large_trades, volume_profile | 2026-09-21 |
| Stored minute bars: ESU6 185 days, NQU6 183, GC about 200 days across GCM6, GCQ6, and GCZ6 | measured | `select instrument, min(timestamp), max(timestamp), count(distinct day), count(*) from public.minute_bars group by instrument` | 2026-09-21 |
| Per-candle signed volume is available at any timeframe | measured | `public.minute_bars` has `bid_volume` and `ask_volume` (column list, `information_schema`) | 2026-09-21 |
| T1-first by alignment with the prior hour was 29% against, 39% neutral, 53% with, over the month | measured | `docs/signal-review/2026-09-20/edge-decomposition.md` | 2026-09-20 |
| That spread did not replicate in the past week (10 of 17 losers and 7 of 13 winners against the move) | measured | `docs/signal-review/2026-09-20/past-week-diagnosis.md` | 2026-09-21 |
| A state of the daily candle cannot be screened on our tape with useful power | mechanism | about 185 daily candles per product, split over several states; a 30-minute state has about 8,000 | 2026-09-21 |

## 1. Gap analysis

What the note is: a worked reading of 16 daily candles on one chart. For each candle it reads
direction, body size, the wick's side and its share of the candle, where the close sits, what came
before, and where the candle is (all-time highs, "lower levels"), and it states an expectation for
the next day. The expectation is often conditional. The ideas are coherent and they are the way a
discretionary trader reads price response, which is the one input the panel lacks: in the past
week 8 of 17 losses were flow agreeing with itself while price went the other way.

"Filled by" key: **R** published research or established practice (the leg). **M** a measurement on
our own tape. **X** outside data, because our tape is too short. **O** only the operator knows.
**C** a code or platform fact.

| # | Gap | What the note has | What is missing | Filled by |
| --- | --- | --- | --- | --- |
| **A** | **Definitions** | | | |
| G1 | Size words have no numbers | "strong", "small", "the wick takes up a larger space" | Body over range, each wick over range, and range against a rolling norm per timeframe (and per time of day for intraday candles) | R for starting definitions, then M to calibrate per product |
| G2 | "Closed in control" | Used on almost every candle | Close location in the range, and the close against the prior candle's body and midpoint | R, M |
| G3 | Trend context | "within the context of the trend", "after a strong bullish candle" | A trend measure per timeframe, and how many candles back it looks | O, R |
| G4 | Location | "key levels", "all time highs", "at lower levels" | Which levels count. The platform has value-area levels, prior-day high and low, book liquidity, and options levels; it has no N-day-extreme or all-time-high flag | O, C |
| **B** | **Timeframes** | | | |
| G5 | Only the daily is worked | 16 daily candles | Whether the same reading carries to 30 minutes, 1 hour, and 4 hours. Intraday candles carry a time-of-day effect (the cash open against the Asian lunch hour) that a daily candle does not | O, M |
| G6 | Candle boundaries on a 23-hour market | The chart shows gaps between days, so it was likely a cash-session chart | What "the day" is for GC, ES, and NQ (exchange trade date, UTC, or cash session only) and where the 4-hour candles anchor. The choice changes the wicks | O, R |
| G7 | How timeframes combine | Nothing | A rule for agreement and conflict, for example daily up while the 1-hour prints a reversal | R, M, O |
| G8 | The candle still forming | Closed candles only | Whether the forming 4-hour or daily candle is read ("today is building a lower wick at yesterday's low") | O |
| G9 | How long a reading lasts | "the next day" | The shelf life per timeframe, and which timeframe matters for a signal whose median life was 8 minutes | M |
| **C** | **Output** | | | |
| G10 | The expectation is not a testable statement | "more bullish pressure", "this day will be key", "if bulls fail to take control" | An output grammar: bias, path type (continue, retrace then continue, decision day, reversal on confirmation), the level that confirms, and the level that invalidates. "Take control" needs a definition against the prior candle's high, low, midpoint, or close | O, R |
| G11 | No base rates | 16 candles, one chart, one regime (a V-reversal into all-time highs), labelled with the next candle already visible | A hit rate for each reading against a null. Until then every line is a hypothesis, and hindsight is a live risk | R, M, X |
| **D** | **The order-flow join** | | | |
| G12 | Volume is absent | Shape only | A small candle on heavy volume (absorption) and a small candle on a holiday look the same. Effort against result | M |
| G13 | Flow words are inferred from shape | "absorption", "profit taking", "entry liquidity", "sellers defending" | Each is measurable here: per-candle delta, `public.absorption_events`, book liquidity, large trades. The rule that joins them is unwritten, for example a lower wick counts as buyers only when delta in the wick was positive or an absorption event sits at the low | O, M |
| G14 | Candle against flow | Nothing | Which one wins when they disagree. This is the measured form of the past week's two losing runs | M |
| **E** | **Regime and exceptions** | | | |
| G15 | Candles that mean something else | "all time highs (tricky place to trade)" only | Release candles (the 09-16 rate decision moved gold 48 points in two minutes), expiry weeks, holidays, the daily break. Excluding release candles needs the calendar, which is four hours late (D575) | C |
| G16 | Direction per product | One reading for every market | The same candle state may continue on one product and revert on another, so each state's direction has to be the measured one | R, M, X |
| **F** | **Evidence and fit** | | | |
| G17 | Our tape is short for daily work | n/a | About 185 daily candles per product. Daily and 4-hour claims need 15 to 20 years of outside daily data; 30-minute and 1-hour claims can use our tape | X |
| G18 | Fit to the pipeline | n/a | A seventh voter with no measured edge adds noise to a panel that is already at the coin. The candle states go through the same edge screen the month's work order put first | decision, mine to recommend |

## 2. What the research says

The leg's report is `docs/candlestick/research-2026-09-21.md` (Opus, 25 sources, each marked
verified or not). Most sources are marked **not verified**: the leg saw an index summary or an
abstract, not the paper. The rows below say which. No peer-reviewed candlestick study exists on
GC, ES, or NQ, so every direction below is a hypothesis for our own screen, not a result.

| Gaps | What the research gives | Source status | Effect on the note |
| --- | --- | --- | --- |
| G1, G2 | TA-Lib's candle settings: 11 numeric thresholds, all relative to a trailing average (long body = longer than the mean body of the prior 10 candles; doji = body under 10% of the mean range; long shadow = longer than the candle's own body). They transfer across products and timeframes | verified (TA-Lib API page) | Fills the definitions. The operator's percentages give the shape; the trailing average supplies the one thing a percentage cannot, which is whether the whole candle is large or small |
| G2, G16 | Close location (close minus low, over the range) is a documented daily effect in equity indices and it is **mean reversion**: a close near the low precedes a better next day (EWJ 60.6% positive after a weak close against 51.4% after a strong one) | two of three sources verified; equities only, with no test on gold or on any future | Opposite to the note's "strong close continues" on the index products. Untested on gold. Confirms G16: direction is measured per product |
| G3 | In the one direct test, the trend definition did not change the result; the exit rule did | not verified | Keep the trend measure simple. It also joins the week's finding that the plans are too small |
| G4 | Levels that dealers publish, and round numbers, do predict intraday reversals (Osler). Nothing tests the prior day's high, low, close, or midpoint. Nearness to a 52-week high forecast continuation, not exhaustion | not verified | "Key levels" is a fair idea with no tested list. Test ours against random control levels |
| G6 | GC has three defensible daily closes: the 17:00 ET trade-date close, the 13:30 ET settlement, and the cash close. UTC midnight matches none. 4-hour candles usually anchor to the session open, giving five 4-hour candles and one 3-hour candle | session hours verified; the settlement window not verified | "Closed in control" is undefined until the boundary is named. Our tape can build all three and measure the difference |
| G7 | A higher-timeframe state does condition lower-timeframe outcomes (first half hour predicts the last; in gold the predictive half hour is not always the first). Overnight and intraday returns carry opposite signs, so a pooled daily candle can average a signal away | not verified | Supports reading several timeframes. Adds a reading the note lacks: the day's segments (Asia, London, New York) beside the pooled daily candle |
| G11 | Named patterns alone do not pay after costs in most studies. The one study on a product we trade (Micro Nasdaq, 5-minute, 947 days, a preprint) found no signal family that passed | the Nasdaq preprint verified; the rest not | The note's per-candle verdicts have no published support. This matches the operator's own answer: the candle describes, it does not predict |
| G12, G13 | Price change is linear in order-flow imbalance with a slope that falls as the book deepens (Cont and others). So heavy flow with little movement is first a reading of a deep book, and only then of an absorbing participant. Wyckoff and VSA "effort against result" has no published test | not verified | Supports the join, and sharpens it: the join needs book depth as a third input, which we store |
| Small candles (G1, G13) | A narrow range predicts a wider range next, not a direction (Crabel's NR4 and NR7) | not verified, practitioner | The note reads a small candle as exhaustion twice. The supported reading is "expansion is due", which bears on plan size, not on side |
| Wicks | The one direct test (Bulkowski, small and self-described as flawed) found tall wicks followed by moves opposite to doctrine | verified, weak | Nothing measured supports the wick reading alone. It goes through the join and the screen like the rest |
| G17 | Free daily data exists (Yahoo, Stooq) but no free source says which session its daily bar covers | not verified | Outside data needs a check against our own tape on the overlap before it is trusted |

## 3. Synthesis and the question list

**Closed by research:** G1 and G2 (definitions), the convention half of G6, and the form of G12 to
G14 (the join takes candle, flow, and depth). **Needs our own measurement:** G5, G7, G9, G11, G14,
G16, and the effect size in G6. **Needs outside data or the provider:** G17. **Needs the operator:**
the list below. The operator's 2026-09-21 answers already closed the doctrinal part of G10.

The research and the operator's answer 3 agree with each other. The research says a candle alone
predicts little, and the operator says a candle only reports how price moved. So the specialist
describes the price response, the order flow supplies the pressure, and the screen tests the
joined state.

Question list for the operator, each with my recommendation so the answer can be one word.

| # | Question | Recommendation |
| --- | --- | --- |
| 1 | Which daily candle do you read: the exchange day (18:00 to 17:00 New York) or the cash session only? | The exchange day as the main candle, plus the cash-session candle on ES and NQ. Build both from our tape and measure how often they disagree |
| 2 | Where do the 4-hour, 1-hour, and 30-minute candles anchor? | The session open at 18:00 New York, the usual convention |
| 3 | Your percentages describe a candle's shape. May the specialist also compare the candle's size with recent candles? | Yes: range against the mean of the prior 10 candles of the same timeframe, and for intraday candles against the same time of day |
| 4 | "Within the context of the trend": what do you look at, and how far back? | If you have no fixed rule: the net move over the last few candles of the same timeframe in noise units, plus the candle one timeframe up. The research says to keep this simple |
| 5 | Which levels are "key levels"? | The prior candle's high, low, close, and midpoint at each timeframe; the prior day's high and low; the value-area levels; a flag for an N-day extreme. Each tested against random control levels |
| 6 | Do you read the candle that is still forming, or only closed candles? | Both, closed candles first and the forming candle as the sprint's second layer |
| 7 | When timeframes disagree, which do you follow? | No rule up front. Record each timeframe and let the screen show which combination carries an edge. The default hypothesis: the higher timeframe is context, the lower is timing |
| 8 | Does the specialist vote on side like the other six, or does it confirm or deny the flow's call? | Confirm or deny. It fits your answer 3 and it targets the 8 of 17 losses where flow agreed with itself against price. A state changes a call only after it passes the screen |
| 9 | May a state's direction be whatever the tape measures per product, even where it reverses the note (a strong daily close on ES and NQ)? | Yes |
| 10 | Daily history: try the data provider first and fall back to a free vendor checked against our tape on the overlap? And the plan goes to `opus-planner`? | Yes to both |

## 4. What the project already has

Written 2026-09-21 after the operator corrected question 5: a discovery question carries what the
project already holds. Questions 1, 2, and 5 were asked as if nothing existed. All three already
have an answer in the code, read the same day.

| Subject | What exists | Where |
| --- | --- | --- |
| Key levels | One pipeline with three level types: `resting` (book liquidity), `structure` (a reference price with no resting size), and `confluence` (both) | `indicators/liquidity/clustering.py`, `_structure_dict` |
| Level sources, volume profile | `poc`, `vah`, `val`, `hvn`, `naked_poc`, `prior_poc`, `prior_vah`, `prior_val`, `prior_high`, `prior_low`, `session_high`, `session_low` | `telegram/formatters.py`, `_KEY_LEVEL_SRC_CODES`; `indicators/volume_profile/tracker.py`, `set_prior_day` |
| Level sources, historical extremes | Four families rolled up from `minute_bars`: session group (`sghi`, `sglo`, for ASIA, LON, and NY), daily (`dhi`, `dlo`), weekly (`whi`, `wlo`), monthly (`mhi`, `mlo`) | `indicators/liquidity/historical_levels.py`, `HILO_FAMILIES` |
| The daily window | 18:00 New York on the prior calendar day to 17:00 New York, DST-aware, read off the product's market hours | `historical_levels.py`, `_trading_date_window_utc` |
| Trading dates | Weekends and CME holidays skipped; Sunday evening belongs to Monday | `killzones/scheduler.py`, `recent_trading_dates` |
| Session groups on the operator's clock | ASIA 00:00 to 04:40, LON 06:30 to 11:30, NY 13:00 to 21:40, held in a UTC+2 source schedule | `killzones/scheduler.py`, `_SESSION_GROUP_SPANS` |
| Reactions at a level | A level-reaction event and a level-resolution episode detector | `core/types.py`, `LevelReactionEvent`; `episodes/detectors/level_resolution.py` |
| Minute bars in memory | A `BarSeries` on the live tape, with no database read on the emission path | `feeds/bars/series.py`; wired in `main.py` |

What follows for the sprint.

- **Question 5 needs no operator answer.** The specialist reads location from the existing level
  pipeline. The only level types it lacks are the prior candle's own high, low, close, and midpoint
  at 30 minutes, 1 hour, and 4 hours, and a flag for an all-time or N-day extreme.
- **The daily candle should reuse `_trading_date_window_utc`.** Its high and low are then the
  `dhi` and `dlo` levels the project already publishes, by construction. A second day boundary
  would give a daily candle whose extremes disagree with the published daily levels.
- **No candle reader exists.** `candle` matches nothing in `src/booksmart`. The roll-up above
  takes a maximum and a minimum only, so open, close, and the per-candle delta are new work.

## 5. The questions I left out of the list, and my answers

The contract capped the list at ten, and the cap was mine. Five questions were left out because I
had decided them or judged them measurable. The operator asked for the answers on 2026-09-21.
They are my recommendations and inputs to the plan, not rulings.

| # | Question | My answer | What the plan must check |
| --- | --- | --- | --- |
| A | How long does a reading stay valid? | Until the next candle of the same timeframe closes. "Closed candles only" makes this the natural life: the last closed 30-minute candle is current for 30 minutes and is then replaced | Whether the edge decays inside that life. Split each state's outcomes by the first and second half of the window. If the second half is at the coin, the reading expires at the halfway mark |
| B | What is the exact join rule? | A lookup table, not a formula. One cell per timeframe, candle state, and flow state, screened per product for the rate of reaching T1 first. Flow state is the candle's own delta, which is `bid_volume` minus `ask_volume` because `bid_volume` is the buy aggressor here (D578, ledger 8.65). Depth enters as the candle's range divided by its absolute delta, which is the slope Cont and others describe, read off `minute_bars` with no book history | Whether a stored depth series exists to check that proxy. `liquidity_dynamics` holds stacking and pulling events at a price, not depth at the touch, so it is not one |
| C | Mechanical or model-written? | Mechanical. Closed by the operator the same day | None |
| D | Read the Asia, London, and New York parts of the day separately? | Describe, do not screen, in the first round. For each daily candle record which session group made the high, which made the low, and each group's net move. The groups already exist on the operator's clock in `_SESSION_GROUP_SPANS`. Screening them would triple the daily states on 185 candles, and the source for the effect is equities only and unverified | Nothing in round one. It becomes a screen only if the daily states survive and the state budget has room |
| E | Which clock anchors the day when US daylight time ends? | The 18:00 New York open, through `_trading_date_window_utc`. Still open with the operator, in OPEN above | None |
