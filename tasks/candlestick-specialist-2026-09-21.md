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

**STATUS:** gap analysis written; research leg running.
**LAST UPDATED:** 2026-09-21, after the dispatch.
**DONE:**
- Ruling recorded in `tasks/operator-rulings.md` (2026-09-21, "a candlestick specialist").
- Gap analysis, section 1 below, 18 gaps.
- Tape depth measured (Premises).
**NEXT:** a research leg is RUNNING in the background (Opus, general-purpose, web research only).
- Report path: `docs/candlestick/research-2026-09-21.md`.
- Commit it reads: none. It reads only the operator's note under `docs/candlestick/`, which is
  ignored by git, and the web.
- Scope: ten literature questions (named patterns, close location, wicks, range contraction, candle
  plus volume and flow, multiple timeframes, candle boundaries on a 23-hour market, prior-candle
  levels, trend and location conditioning, TA-Lib and Nison numeric definitions) and free daily
  data sources. It writes only its report.
- Did it leave anything behind: `ls docs/candlestick/research-2026-09-21.md`.
- When it returns: fill the "research says" column in section 1, write section 3, add the
  `!docs/candlestick/...` lines to `.gitignore`, commit, push, reply.
**DECIDED:**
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
**OPEN:**
- The operator's answers to the question list (section 3, written after the research returns).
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

Pending. The leg's report is `docs/candlestick/research-2026-09-21.md`.

## 3. Synthesis and the question list

Pending.
