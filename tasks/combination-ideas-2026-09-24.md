# Signal combination ideas: a catalog (2026-09-24)

## STATUS

- **STATUS:** in progress. Ideas and research only; nothing is built, screened, or deployed. The
  2026-09-24 ruling *"no build we stop at planning for now"* holds.
- **LAST UPDATED:** 2026-09-25
- **DONE:**
  - `d46df2e5`: this file and the register entry in `tasks/operator-rulings.md`.
  - `8b8b5544`: my own catalog, sections 2 and 3.
  - `86496ad4`: R-B's report, `research-options.md` (18 setups; A 7, B 6, C 5).
  - `b1139398`, `91dabcbd`: R-A's report, `research-orderflow.md` (24 setups; A 7, B 11, C 6).
    Its M1 to M5 are the brief's labels, not section 2.1's: its M1 is our M5, its M5 our M7.
  - `11949ee9`: R-C's report, `research-timing.md` (30 items; A 24, A-minus 3, B 2, C 1), and the
    ES and NQ bar-depth correction in 2.6.
  - `74ca6330`: section 4 (the merge, with two engine measurements) and section 5 (my first-screen
    recommendation).
  - The catalog published from `74ca6330` as a private artifact,
    <https://claude.ai/artifact/99Edq6UwGYt9g6mJVNYqco>, generated from this file by the session's
    scratchpad script `build_catalog_page.py`. It pre-selects section 5's arms and copies the
    operator's selection as one line. Committed with this line, `25feaacd`.
  - The strategy library, `docs/strategy-library.md` (ruling 2026-09-25): every strategy here and
    elsewhere with its status, and my revised recommendation in its section 2, which supersedes
    section 5 below. Committed with this line; the artifact's pre-selection updated to match.
  - The operator selected F1, F4, A4 and A5 for the first screen on 2026-09-25 and asked for its
    plan (register). Recorded in the library, with this line.
  - `11f415b8`: the selection recorded in the register, the library, and this STATUS.
  - The first planner leg died on the session limit (HTTP 429) with most of the plan on disk. The
    partial plan is committed with this line so a second kill can't lose it.
- **NEXT:** a fresh `opus-planner-xhigh` is DISPATCHED (2026-09-25, second leg) to FINISH the first
  screen's plan. Report path: `tasks/first-screen-2026-09-25.md`, the partial plan committed with
  this line. It reads HEAD at that commit. Scope: only what the first leg left unwritten (Premises
  rows 47 to 65, Decisions 21 to 23, Working notes 40 onward, Risks, STATUS) and the re-run of the
  89-mutant scratch routine the first leg's run left at 66 of 89; no finished section redone, no
  script in the repo, no product code, no commit. Check: `git diff --stat HEAD --
  tasks/first-screen-2026-09-25.md`. When it returns, read the plan, commit it path-scoped, and
  stop: the script and the plan review wait for a go in words.
  The three research legs, dispatched 2026-09-24 from HEAD `e6e2e378`, are all back:

  | Leg | Report | Scope |
  |---|---|---|
  | R-A | `tasks/combination-ideas-2026-09-24/research-orderflow.md` | Auction theory, order flow and footprint practitioners, academic order-flow work, and the AuclairsDad four-algo sequence |
  | R-B | `tasks/combination-ideas-2026-09-24/research-options.md` | Dealer gamma, walls, pinning, vanna and charm, 0DTE, and gold options |
  | R-C | `tasks/combination-ideas-2026-09-24/research-timing.md` | Intraday momentum and reversal, opening range, calendar and event windows, gold fixes, intermarket |
- **DECIDED:**
  - The operator's four-step logic is the frame: group states by polarity, two agreeing states make
    conviction, context says what the market has already done, and a trigger fires the entry.
  - The ideas are mine first (the operator's stated preference); practitioner and academic sources
    are graded and used to check and extend them, never taken on trust.
  - The catalog is not a test list. A test list is a short selection from it, pre-registered, with
    every variant counted, under the rules on the Specialist State Sheet.
  - Grouping has two axes, direction and evidence family, because two states from one family are
    one reading (section 2.2).
  - 5m to 30m delta is a trigger or a confirmation, and 1h delta is context; the operator's note on
    delta is applied that way because of ledger 6.8 (section 2.5).
  - The first screen's arms are F1, F4, A4 and A5, on all three products (operator, 2026-09-25,
    going with my recommendation in section 2 of the library).
- **OPEN:**
  - The `wall_gravity` comment at `src/booksmart/options/engine.py:907-908` contradicts its code,
    and a test docstring carries stale weights. Finished but unapplied under the planning hold; the
    exact change is in 4.5, finding 1. R-B's other two engine findings are measured and closed with
    no change (4.5, findings 2 and 3).

## 1. The request

Operator, 2026-09-24, verbatim in `tasks/operator-rulings.md`. The combinations follow a simple
logic that I can generate: group similar states (bullish, bearish, neutral), two states that agree
make conviction, conviction is put into context (timing, the previous move, options), then wait for
a trigger. Delta can be read from 5m to 30m. The list should be exhaustive, may draw on practitioner
research, and must be careful with sources, because much of what is shared online is misleading. The
AuclairsDad four-algo sequence is an example to consider.

## 2. The frame

### 2.1 What the measured record already rules

Eleven results bind every idea below. Each idea names the ones it has to answer to.

| Id | Result | Ledger | What it means for a combination |
|---|---|---|---|
| M1 | No specialist state leads price on its own side, on four separate instruments. The flow states lean slightly against the side they name | 8.61, 8.63, 8.69, 8.70 | An idea can't rest on a state being a forecast. It has to rest on order (what came first), location (where it happened), or a trapped side |
| M2 | Signals with the last hour's move reached T1 before the stop 53% of the time; against it, 29% (n=43 and 41) | 8.63 | Continuation goes with the last hour. A reversal needs a stated reason to stand against it |
| M3 | Plain momentum passed discovery at +0.15 R and failed the holdout at -0.04 R; 14 of the 15 passing cells were momentum on a subset | 8.70 | Momentum is the control every idea has to beat, not an idea |
| M4 | A trend goes flat before it turns, and the turn takes about an hour to confirm. The first signal at a directive flip won 32.5%; the repeat 55.2% | 2.20, 8.47 | A reversal needs an extension, then a pause, then a trigger. Entering on the first opposite reading is the losing trade |
| M5 | Trailing delta at 5, 10 and 15 minutes has no forward correlation; at one hour it has 0.10 to 0.25, and 0.39 to 0.58 above the floor | 6.8 | 5m to 30m delta times the entry. The direction comes from 1h delta or from structure |
| M6 | Delta counts aggression, not outcome: gold's heaviest selling hour was its biggest rally hour | 7.9 | Delta against a price that holds names the trapped side and points the other way |
| M7 | The faded break-and-accept is the only confirmation that beats its control (+0.41 T3, z +3.4 on its own 132 rows), and it works mostly by lifting LOADING_AGGRESSIVE and FLOW_ABSORPTION over the threshold | 8.68 | Failed breaks are the best-supported family, and they work best as one half of a pair |
| M8 | One market turn prints on every timeframe and on both index products at once | 2.4, 2.21 | Agreement across timeframes, or between ES and NQ, is one reading counted twice |
| M9 | A resting level is reached no more often than an empty price the same distance away | 1.22 | A liquidity level isn't a target on its own |
| M10 | A two-tick round trip costs 0.10 R on ES at a stop of two thirds of a T3, 0.03 on GC, 0.01 on NQ. Stops near half of one hour's noise were run and price kept going | 8.70, 8.63 | ES needs a wider stop or a bigger edge. Stops sit at a structural invalidation and outside the hour's noise |
| M11 | Three unread streams carry a direction and none predicts at 60 minutes; `uoa_alerts` sits at 0.495 on 1,659 decided rows (before the 09-01 deploy) | 8.35 | The direction field of unusual options activity is not a vote |

### 2.2 Step 1, grouping: two axes

The operator groups states by direction: bullish, bearish, neutral. That needs a second axis, the
kind of evidence, because two states of one kind are one reading (M8). Cumulative delta `TRENDING`
and SVI `TRENDING` both count aggressor-signed volume off the same prints; when they agree, the tape
has said one thing twice.

Four families carry a side, and a fifth carries none:

| Family | What it reads | States, episodes, and derived readings |
|---|---|---|
| **Aggression** | who is crossing the spread, and whether price pays them | cumulative_delta `TRENDING`, `UNREWARDED`; svi `TRENDING`, `DRIFT`; large_trades `CONTINUATION`; candle flow; LOADING_AGGRESSIVE; per-timeframe delta from bars |
| **Defence** | who is resting, absorbing, and holding a price | liquidity `ABSORPTION_WALL`; large_trades `ABSORBED`; svi `ABSORBING`; cumulative_delta `DIVERGENT`; candle `DEFENDED_LOW`/`HIGH` and `PUSHED_BACK`; FLOW_ABSORPTION; LOADING_PASSIVE; `absorption_events` |
| **Structure** | where price stands against references, and whether it was accepted there | candle 4h-to-30m relations and `IN_CONTROL`/`LEAN` shapes; volume_profile `CONTINUATION`/`REVERSAL`; liquidity `CONTINUATION`, `BREAKOUT`; BREAK_ACCEPT; STOP_RUN_RECLAIM; level_resolution; references built from bars (prior day, overnight, initial balance, VWAP) |
| **Positioning** | who will have to trade later, whatever happens now | options regime (`MOMENTUM` when GEX is negative, else `MEAN_REVERSION`), walls, the gamma flip, hedging direction, options `REVERSAL` (P-b, planned); the trapped side of a failed break |
| **Context** (no side) | what kind of market it is | clock and calendar; the last hour's and the session's move; range against its time-of-day norm; large_trades `NEUTRAL`, `TWO_SIDED`; svi `CHOPPY`, `NEUTRAL`; liquidity `TWO_SIDED` |

**A state's side is what it implies, not its label.** Selling that price doesn't pay (cumulative
delta `UNREWARDED` short, or `DIVERGENT` with price holding) is defence evidence for LONG, because the
sellers are the side being absorbed (M6). The sheet already inverts large_trades `ABSORBED` this way;
the catalog reads delta the same way.

### 2.3 Step 2, conviction: the pair and where it stands against the move

Conviction is two families agreeing on a side. Four families make six pairs, and each pair means
something different when it agrees with the move already made, stands against it, or appears where
nothing has moved yet. Six pairs by three relations is eighteen cells. **Every idea sits in a cell,
and that is how the list is shown to be exhaustive**: a cell with no idea says why.

The conviction types used through the catalog:

- **JOIN**: aggression or positioning behind a move that has been accepted.
- **HOLD**: defence at a level in the direction of the larger move. A pullback that fails.
- **DEFEND**: defence at an extreme, against the move. A level holds and the move stops.
- **TRAP**: a failed break, with the other side now initiating. The breaking side is offside.
- **EXHAUST**: aggression that stops being paid after an extension.
- **LOAD**: aggression or absorption arriving while price hasn't moved.
- **ROTATE**: balance. Its edges are defended, or positioning pins it.
- **IGNITE**: a first push out of balance, into positioning that amplifies it.

| Pair | With the move | Against the move | No move yet |
|---|---|---|---|
| Aggression + Defence | HOLD: the pullback's aggression absorbed, then the trend side initiates again (A5) | TRAP or EXHAUST: absorbed, then the other side initiates (A2, A3, A4) | LOAD (D1, D2) |
| Aggression + Structure | JOIN: break accepted with paid delta (C1, C2, J1) | TRAP: failed break reclaimed with the other side's delta (B1, B3, B5, B6) | IGNITE: range break out of balance (C2, D3) |
| Aggression + Positioning | JOIN: short gamma chases the move (C4, G1) | IGNITE the other way: aggression across the gamma flip (I1 as a split of C4) | IGNITE: aggression out of balance into short gamma (D4) |
| Defence + Structure | HOLD: a broken level retested and held (C3) | DEFEND: a named extreme defended (A1, J2, J3) | ROTATE: a balance edge defended (E1, E4) |
| Defence + Positioning | HOLD at a wall: A5 with the wall as its level, a variant, not a new idea | DEFEND at a wall in long gamma (A6) | ROTATE: the expiry pin (E2) |
| Structure + Positioning | JOIN: a wall cleared in short gamma. The shipped options `CONTINUATION` already is this pair, so it adds nothing as a combination | DEFEND: an extension into a wall or across the flip (B4, F3, E3) | ROTATE: price between walls near expiry (E2) |

Sequence ideas (F1, the extension-pause-turn) and clock ideas (G) use a pair plus a context
condition, and sit in the cell of their pair.

### 2.4 Step 3, context, and the AuclairsDad sequence as phases

Context says what the market has already done. Seven variables, all built from minute bars unless
marked:

1. **Phase** of the move, from the table below.
2. **The last hour's move** in units of one hour's noise (the 8.63 measure: sigma of 1-minute changes
   over the prior 240 minutes, times root 60), and the session's move from its open.
3. **Location** against named references: the prior day's high, low and close (cash session and full
   session), the overnight high and low, the initial balance (the first cash hour), session VWAP and
   its bands, the prior day's value area and POC (approximate from bars; exact needs `public.trades`,
   which has RTH holes), round numbers, and the options walls and gamma flip (options data, from
   06-15).
4. **Clock**: the named buckets in 2.6.
5. **Options regime**: short or long gamma, distance to the nearest wall in T3, and days to expiry.
6. **Range state**: realized range over the last two hours and over the session, against the same
   clock times across the prior 20 sessions. Compressed or expanded.
7. **The sibling**, ES against NQ. Agreement is not a second vote (M8); disagreement at an extreme
   is the information (H1).

AuclairsDad's post names four algorithms in sequence, and a reply adds a fifth. Read as phases of one
move:

| Phase | AuclairsDad | What it looks like in our data | Types that fit | No trade |
|---|---|---|---|---|
| P0 balance | before algo 1 | range compressed against its norm; delta `BALANCED`; svi `CHOPPY` or `NEUTRAL`; large_trades `NEUTRAL` | ROTATE at the edges, LOAD | a breakout on one state |
| P1 ignition | 1: a low or high delta reading starts the trend | delta far outside its clock-slot norm while price has barely moved | LOAD, IGNITE | fading it before price refuses to pay it (M6 needs the refusal) |
| P2 momentum | 2: momentum algos join | price paying delta; 30m and 1h rewarded; candles `IN_CONTROL` with flow | JOIN, HOLD on pullbacks | a fade with no absorption (M2) |
| P3 range break | 3: the range-break code triggers | price leaves a named range: overnight, initial balance, prior day, balance | JOIN on acceptance, TRAP on failure | the break bar itself (M4's first-entry pattern) |
| P4 extension | 4: the others take profit | move beyond k hours' noise from its origin; delta paid less per contract; large prints at the extreme | none; this phase only arms EXHAUST | chasing (DIR-1's chase limit) |
| P5 pause | 4: mean reversion kicks in | a flat stretch of about an hour after P4 (M4) | EXHAUST's trigger, DEFEND, ROTATE back toward the P3 level | re-joining the trend without a new P1 |
| PX predatory | 5: run the sequence so the others misfire | a push through a reference that is reclaimed within minutes | TRAP | taking the first break as real |

Two things in the post are usable beyond the phase names. **Each group exits when the next group
arrives**, which gives an exit rule for free: a trade taken in phase n exits when phase n+1's
signature appears, instead of at a fixed target (K3). And **"choose your poison"** says to specialise
in one phase, which matches the sheet's rule to screen a short list.

**Grade of the source:** an anonymous social post with no record behind it. It has a mechanism and
no evidence. The ledger agrees with two parts, momentum with the last hour (M2) and a pause before
the turn (M4), and disagrees with one: a short-horizon delta extreme carries no forward information
on average (M5), so algo 1 either lives only inside balance or doesn't show in our averages (D3
tests which).

### 2.5 Step 4, triggers

A trigger times the entry and places the stop. It doesn't pick the direction (M5).

| Id | Trigger | Built from |
|---|---|---|
| T1 | A closed 15m candle of a named shape: `DEFENDED_LOW`/`HIGH`, `IN_CONTROL`, or an outside bar | bars |
| T2 | A reclaim: a closed 5m bar back inside a reference within 10 minutes of trading beyond it, the 5 to 10 minute window of 8.66 | bars |
| T3 | A delta flip: 5m or 15m delta changes sign and price moves with it over the same bar | bars, where delta is `bid_volume - ask_volume` (8.65) |
| T4 | Acceptance: time and volume spent at the new prices (8.66), called within 10 minutes | bars; exact at-price volume needs trades |
| T5 | A retest: price returns to a broken level and T1 or T3 fires there | bars |
| T6 | A clock time | none |
| T7 | Pace: a 5m range above k times its slot norm, after a compressed hour | bars |

**The operator's delta note, applied.** "Perhaps when we consider delta we can look at 5m to 30m
delta." Under M5 the catalog reads 5m to 30m delta as the trigger (T3) and as confirmation, and 1h
delta as context. Every delta is normalised by its 30-minute clock slot, because a 5m delta of 300
lots is noise at the cash open and an extreme at 02:00 ET.

### 2.6 Common geometry, clock buckets, and data depth

Every idea uses these defaults unless it names otherwise, so the variants stay countable:

- **Entry:** the open of the minute after the trigger closes.
- **Stop:** beyond the trigger's structural invalidation (the probe's extreme, the trigger candle's
  extreme), and never tighter than two thirds of a T3 (M10).
- **Target:** 2 R, or the idea's named reference where it has a mechanism (the other side of
  balance, VWAP, the P3 level). One of the two, named before the screen.
- **Time limit:** four hours.
- **Clock buckets**, on the New York clock from `MarketHoursSpec`: overnight (18:00 to 09:29),
  cash open (09:30 to 10:29), midday (10:30 to 14:59), close (15:00 to 17:00), and day of week.
  `MarketHoursSpec.cash_session` is 09:30 to 16:00 on all three products (`es.py:80`, `gc.py:63`,
  `nq.py:78`). Gold's own day session, 08:20 to 13:30 ET, isn't the equity cash session; GC ideas may
  name it as an extra bucket (G5). Its 13:30 close matches the 12:30 Chicago options termination
  time carried in `gc.py`.

| Data tier | Source | From | Depth at 09-24 | Supports |
|---|---|---|---|---|
| **Bars** | `public.minute_bars`, OHLCV with the aggressor split | GC 2026-03-04; ES and NQ full days from 2026-06-01 | GC about 6.5 months; ES and NQ about 4 | candles, per-timeframe delta, references, VWAP, range state, clock |
| **Options** | `options_snapshots`, `hedging_pressure` | 06-15 | about 3 months | regime, walls, gamma flip |
| **Delta** | `public.delta_metrics` | 07-19, kept 120 days | about 2 months | the pipeline's own delta windows |
| **Episodes** | `public.pattern_episodes`, `public.absorption_events` | 08-25 | about 1 month | STOP_RUN_RECLAIM, BREAK_ACCEPT, LOADING, FLOW_ABSORPTION, absorptions |
| **Findings** | specialist findings, hourly | 09-01, where not degraded | about 3 weeks | the specialist states as the live system sees them |

`minute_bars` holds one contract per product per period, so a roll is a break in every series, and
ES and NQ thin out in expiry week (8.64). **Bar-tier ideas get about six and a half months of GC
history and about four months of ES and NQ, and findings-tier ideas about three weeks at hourly
cadence.** That difference decides which ideas can be screened with any power now. Several ideas
below have a bar-tier variant for that reason.

The ES and NQ depth is *measured* (2026-09-24, over `public.minute_bars`, days keyed on the 18:00 ET
Globex open): February to May hold rows on most days, but the median day carries 8 to 400 bars
against a full day's 1,380. From June the median is 1,365 to 1,380 and every median cash session is
complete at 390. GC has 142 of 146 days at 600 bars or more from 2026-03-04. The ledger's own
minute-bar studies already start at 2026-06-01 (for example 7353). A screen that starts ES or NQ
before June averages over whichever minutes survived.

## 3. The ideas

### 3.1 Index

**Prior** grades the idea before any screen. *High*: a mechanism and a ledger measurement in its
favour. *Medium-high*: a mechanism, nothing in the ledger against it, and corpus or academic
support. *Medium*: a mechanism, and no evidence either way. *Low*: evidence against it on average,
kept for a split that evidence didn't test. *Dropped*: evidence against it and no untested split.

| Id | Name | Type | Phase | Pair | Data | Prior |
|---|---|---|---|---|---|---|
| A1 | Rewarded delta into a defended low (the operator's template) | DEFEND | P5, P2 pullback | Defence + Aggression | Findings; bar variant | Medium |
| A2 | Absorbed, then initiated | TRAP | P4, P5 | Defence then Aggression | Episodes; bar proxy | Medium-high |
| A3 | Unpaid aggression at a named extreme | DEFEND | P4, P5 | Aggression + Structure | Bars | Medium |
| A4 | The paid-against candle | DEFEND | any, at a level | Structure + Aggression | Bars | Medium |
| A5 | Absorbed counter-dip inside a 1h trend | HOLD | P2 | Defence + Aggression | Bars | Medium-high |
| A6 | Defended wall in long gamma | DEFEND | P4, P5 | Defence + Positioning | Options | Medium |
| B1 | Look above or below and fail at a named reference | TRAP | P3, PX | Structure + Aggression | Bars | **High** |
| B2 | The faded break with a second family | TRAP | P3, PX | Structure + Aggression or Defence | Episodes | **High**, in-sample |
| B3 | Loaded, swept, reclaimed | TRAP | P0 to P1, PX | Defence or Aggression + Structure | Episodes | Medium-high |
| B4 | Failed wall break in long gamma | TRAP | P3 | Structure + Positioning | Options | Medium |
| B5 | Opening-range rejection | TRAP | P3 at the open | Structure + Aggression | Bars | Medium |
| B6 | Release-range failure | TRAP | P3 after a release | Structure + Aggression | Bars and a calendar | Medium |
| C1 | Break accepted by time and volume | JOIN | P3 | Structure + Aggression | Bars | Low |
| C2 | Narrow initial balance breakout | IGNITE, JOIN | P0 to P3 | Structure + Aggression | Bars; options split | Medium |
| C3 | Broken level retested and held | HOLD | P3 to P2 | Structure + Defence | Bars | Medium |
| C4 | Short-gamma chase | JOIN | P2 | Aggression + Positioning | Options | Medium |
| D1 | Passive loading at a balance edge | LOAD | P0 to P1 | Defence + Structure | Episodes | Medium |
| D2 | Aggressive loading out of quiet | LOAD | P0 to P1 | Context + Aggression | Findings, episodes | Medium-high |
| D3 | Delta ignition out of compression | IGNITE | P0 to P1 | Aggression + Context | Bars | Low |
| D4 | Compression in short gamma | IGNITE | P0 to P3 | Structure + Positioning | Bars, options | Medium |
| E1 | Balance edge fade in long gamma | ROTATE | P0 | Defence + Structure | Bars, options | Medium |
| E2 | The expiry pin | ROTATE | P0 on expiry day | Defence + Positioning | Options | Medium |
| E3 | VWAP reversion on an unpaid extension | ROTATE | P4 | Structure + Positioning | Bars, options | Medium |
| E4 | Back into value | ROTATE | P0 at the open | Structure + Defence | Bars | Medium |
| F1 | Extension, pause, turn | EXHAUST | P4 to P5 | Aggression + Structure, in sequence | Bars | Medium-high |
| F2 | Climax bar at the extreme | EXHAUST | P4 | Aggression + Structure | Bars | Low |
| F3 | Gamma exhaustion | EXHAUST | P4 | Positioning + Structure | Options | Medium |
| G1 | Last-half-hour momentum | JOIN | P2 | Structure + Positioning, clock | Bars, options | Medium-high |
| G2 | Open-drive join | JOIN | P2 at the open | Aggression + Structure, clock | Bars | Medium |
| G3 | The gap: fill or go | ROTATE or JOIN | the open | Structure + Positioning, clock | Bars, options | Medium |
| G4 | Gold at the London auctions | varies | clock | Context-led | Bars | Medium |
| G5 | Gold's own day-session open | TRAP or JOIN | the open | as B5 and C2 | Bars | Medium |
| G6 | Month and quarter end | context | clock | Context-led | Bars | Medium |
| G7 | Day of week | context | clock | Context only | Bars | Context only |
| H1 | Sibling non-confirmation at an extreme | TRAP | P3, PX | Structure + Sibling | Bars | Medium |
| H2 | Lead and lag between ES and NQ at turns | context | any | Sibling | Bars | Context only |
| I1 | The gamma flip as the switch | context | any | Positioning | Options | Context only |
| I2 | The next wall as the JOIN target | target rule | P2, P3 | Positioning | Options | Medium |
| I3 | Options REVERSAL with a failed break | TRAP | P3, P5 | Positioning + Structure | After P-b ships | Medium |
| I4 | Unusual options activity as a direction | none | any | Positioning | Findings | Dropped (M11) |
| J1 | The correction ends in the 4h's direction | HOLD | P2 | Structure + Aggression | Bars | Medium |
| J2 | Stepping in from a 4h pause at a reference | DEFEND, IGNITE | P0 to P1 | Structure + Aggression | Bars | Medium |
| J3 | An outside bar at a reference, with flow | DEFEND | P4, P5 | Structure + Aggression | Bars | Medium |

Then five management rules (K1 to K5), which are geometry variants of any idea, and seven no-trade
cells (N1 to N7), which are the combinations the record rules out.

The research added sixteen ideas (A7, A8, B7, C5 to C8, E5, E6, F4, G8 to G11, H3, I5), two
management rules (K6, K7), two variants (E2g, B5i) and seven no-trade cells (N8 to N14); they're in
4.3. Section 4.2 moves some priors above.

### 3.2 A: defence at a level

**A1. Rewarded delta into a defended low.** The operator's template, with the delta read the way
the operator asked.
- **Why:** buyers absorbed the push at support, and delta is now being paid, so the rejection has
  real flow behind it.
- **Reads:** defence (the 15m `BUYERS_DEFENDED_LOW`) and aggression (buying delta, paid). The template
  also names a liquidity `ABSORPTION_WALL`; that is defence too, so under 2.2 it supplies the
  location, not a second vote.
- **Delta, per the operator:** the trigger candle's own 15m delta positive and paid, the 30m delta not
  negative and paid, and 1h delta as context rather than a gate (M5).
- **Context:** candles 4h lean not DOWN.
- **Trigger and trade:** T1; long; stop 2 ticks beyond the trigger candle's low (floored by 2.6);
  target 2 R. Mirror for short.
- **Bar variant A1r:** the named reference (prior-day low, overnight low, initial balance low) replaces
  the wall. That puts it on the bar tier with four to six months of history; the wall version has three
  weeks.
- **Record:** A1 stands against the last hour by construction, since price came down into the level,
  so it must beat M2's against-the-move tercile (29%). Liquidity's own bias sits at 50.2% (8.63).
- **Prior:** medium.

**A2. Absorbed, then initiated.** Corpus flag FLOW-1.
- **Why:** absorption is half a read. Aggressive participants hit into passive ones and price doesn't
  move; the setup completes only when the other side then initiates. The shipped reversal gate counts
  states present together and has no order, so it can't tell this from the reverse.
- **Reads:** defence first (an `absorption_events` row `HELD` or `REJECTED` at a level, or the bar
  proxy: 5m delta beyond its slot's 90th percentile against the move, with the 5m range under its
  median), then aggression (T3 on the absorbing side within 15 minutes).
- **Context:** at a named reference, or in P4 or P5. Not inside strong P2 without a pause (N4).
- **Trade:** the absorbing side; stop beyond the absorption's extreme; target 2 R.
- **Control, beyond the usual two:** the same absorptions without the second half. That is the corpus
  screen, and the difference is the answer.
- **Record:** the first half alone is at chance (`absorption_events` 0.512 on 207 decided, 8.35). The
  idea is that the second half adds what the first lacks.
- **Prior:** medium-high.

**A3. Unpaid aggression at a named extreme.** Ledger 7.9 placed at a level.
- **Why:** heavy selling into a price that won't go lower means a resting buyer is taking every print,
  and the sellers are the ones who have to buy back (M6).
- **Reads:** aggression (30m delta beyond its slot's 90th percentile, and the 30m return inside its
  floor: selling not paid) and structure (price at or just through a named low, and holding).
- **Trigger and trade:** T1 `DEFENDED_LOW` or T3 upward; long; stop beyond the extreme; target 2 R or
  VWAP.
- **Differs from A1:** A1's evidence is the buyers being paid; A3's is the sellers not being paid.
  Requiring both is a variant of either.
- **Record:** 8.69 found cumulative delta `UNREWARDED` leaning against its own side (-0.18 T3 at 60
  minutes), which is A3's direction. 8.70 found fading it unconditionally didn't pass. Location is
  what A3 adds.
- **Prior:** medium.

**A4. The paid-against candle.** The bar-level form of 7.9.
- **Why:** a 15m or 30m candle that closes up in its top third while its own delta is negative
  (`FLOW_AGAINST`) had sellers hitting all bar and price rising anyway. The passive buyer won.
- **Reads:** structure (the candle shape, `BUYERS_IN_CONTROL` or `BUYERS_DEFENDED_LOW`) and the
  aggression reading inverted (`FLOW_AGAINST`), at a named support.
- **Trigger and trade:** the candle's close is the trigger; long; stop below the candle; target 2 R.
- **Scope:** all three products, bars, high frequency. The cheapest idea in the catalog to screen.
- **Prior:** medium.

**A5. Absorbed counter-dip inside a 1h trend.** A HOLD.
- **Why:** in P2, counter-trend traders sell the pullback. If their selling is absorbed at a
  reference, the trend side re-initiates. Corpus: "the highest-probability setups occur when
  counter-trend initiative fails to meaningfully shift the direction of the auction" (2026-04-19).
- **Reads:** context (1h delta paid with the trend, the horizon M5 says carries information), defence
  (the pullback's 5m to 15m delta against the trend and not paid) at a reference (VWAP, a broken
  level, the initial balance edge), then aggression (T3 back with the trend).
- **Trade:** with the trend; stop beyond the pullback's extreme; target 2 R or the trend's prior
  extreme.
- **Tension to test:** at entry the last 30 minutes run against the trend, so A5 and M2 can disagree.
  The named control is momentum on the last hour at the same minutes.
- **Variant:** a put or call wall as the level, which covers the Defence + Positioning HOLD cell.
- **Prior:** medium-high.

**A6. Defended wall in long gamma.**
- **Why:** dealers long gamma buy dips and sell rallies at strikes where they hold the most gamma, so a
  large open-interest strike is where resting interest meets hedging flow.
- **Reads:** positioning (`MEAN_REVERSION`, price within 0.25 T3 of the largest put or call wall) and
  defence (absorption or a T1 defended shape at the wall).
- **Trade:** fade back toward the gamma centre or VWAP; stop beyond the wall by 2.6's floor.
- **Record:** options' own bias is 46.2% at 60 minutes (8.63), which is hedging direction, not walls.
  Nothing in the ledger has scored walls.
- **Source:** pinning at expiry (Ni, Pearson and Poteshman 2005; Golez and Jackwerth 2012 on S&P 500
  futures options), graded by R-B.
- **Prior:** medium.

**Ruled out here:** large_trades `ABSORBED` with liquidity `ABSORPTION_WALL`, alone. Both are defence,
so the pair is one reading (N1). With a T3 it becomes A2.

### 3.3 B: failed breaks

**B1. Look above or below and fail at a named reference.** Corpus flags BOOK-1, DIR-4, OPS-2, ranked
first.
- **Why:** a move beyond a reference that finds no continuation leaves the breaking side offside.
  Their exit fuels the move back, and the author fades it to the other side of balance.
- **Reads:** structure (price trades beyond the prior cash-session high or low, the overnight high or
  low, the initial balance, the prior week, or a balance edge, then T2 reclaims it) and aggression
  (the reclaim bar's 5m delta on the fade side, and paid).
- **Trade:** fade; stop beyond the probe's extreme; target 2 R, or the other side of balance as the
  named alternative.
- **Variants, each counted:** B1d, a delta divergence on the probe (FLOW-3: a new extreme on less
  aggressive volume); B1t, heavy aggressor delta on the probe (M6: the more that traded beyond the
  level, the more is trapped, FLOW-4); B1o, the overnight extreme in the cash open bucket only.
- **Frequency, by arithmetic:** at most about six references, two sides each, per session per
  product.
- **Record:** M7 is the only confirmation in the ledger that beats its control, and it is this shape.
  The corpus has 254 captures of it.
- **Prior:** high. The best-supported idea here, and screenable on bars (GC from March, ES and NQ
  from June).

**B2. The faded break with a second family.** Ledger 8.68 as a combination.
- **Why:** 8.68 found the faded break works mostly as a multiplier: it lifts other episodes on the fade
  side over the line.
- **Reads:** structure (a promoted BREAK_ACCEPT, faded) and aggression (LOADING_AGGRESSIVE on the fade
  side) or defence (FLOW_ABSORPTION on the fade side), inside the episode window.
- **Record:** the group it carries scored +0.30 T3 (z +3.2, n=270), LOADING_AGGRESSIVE within it +0.20
  (z +1.5, n=127).
- **The catch:** that evidence is in-sample. B2 isn't a discovery candidate; it is a forward
  confirmation on sessions after 09-22, which is what 8.67 already asks for.
- **Prior:** high, in-sample.

**B3. Loaded, swept, reclaimed.** Ledger 1.21 and AuclairsDad's fifth algo.
- **Why:** a sweep against the loaded direction that reclaims clears the stops that would have fuelled
  a move against the loaders, and the loader likely filled better. The predatory algo runs the
  sequence so the others misfire.
- **Reads:** loading on side X within the prior two hours (LOADING_PASSIVE or LOADING_AGGRESSIVE), then
  a STOP_RUN_RECLAIM, or a bar-built sweep of a reference against X, reclaimed by T2.
- **Trade:** side X; stop beyond the sweep's extreme.
- **Record:** 1.21 is doctrine with no base rate. LOADING_AGGRESSIVE sits in 8.68's carried group.
- **Prior:** medium-high. Episode tier, so one month.

**B4. Failed wall break in long gamma.**
- **Why:** in long gamma, a poke through the call wall meets dealers selling into it. A close back
  inside within 15 minutes means the poke was absorbed by hedging.
- **Reads:** structure (a break and reclaim of the wall, T2) and positioning (`MEAN_REVERSION`).
- **Trade:** fade toward the gamma centre.
- **Prior:** medium.

**B5. Opening-range rejection.** Dalton's open-rejection-reverse.
- **Why:** the first 15 or 30 minutes of the cash session set a range; a break of one side in the
  first hour that fails leaves the open's early initiators trapped.
- **Reads:** structure (the break and T2 reclaim) and aggression (the reclaim's delta, paid).
- **Scope:** cash open bucket only. B1o is the overnight form of this at the same hour.
- **Source:** Dalton's open types and Crabel's opening-range tests, graded by R-A and R-C.
- **Prior:** medium.

**B6. Release-range failure.** Corpus flag CAL-1.
- **Why:** a scheduled release (08:30 or 14:00 ET) prints a fast first range. A break of it that fails
  is B1 on a reference the release made.
- **Reads:** the first 5 minutes' range after the release; a break and T2 reclaim; the reclaim's
  delta.
- **Data:** bars, and a hand-kept release calendar, because `news_items.event_time` is late by the ET
  offset (D575).
- **Frequency:** a few releases a month, so a screen needs the full bar history, and on ES and NQ
  that is only four months.
- **Prior:** medium.

### 3.4 C: continuation

**C1. Break accepted by time and volume.**
- **Why:** a break that holds time and volume at the new prices has found new value, and the breaking
  side is paid.
- **Reads:** structure (acceptance built the way 8.66 describes: volume spent AT the new prices,
  called within about 10 minutes) and aggression (30m delta paid with the break); short gamma as a
  split.
- **Record against:** the shipped BREAK_ACCEPT, traded with its side, scored -0.41 T3 at 60 minutes
  (z -5.8, 8.67). The shipped rule counts volume the way 8.66 says is wrong, which is the untested
  split.
- **Use:** the paired arm of B1. It runs on B1's breaks and keeps the accepted ones.
- **Prior:** low.

**C2. Narrow initial balance breakout.**
- **Why:** a narrow first hour means neither side has committed; the break of it is the first
  commitment of the day, and short gamma makes dealers chase it.
- **Reads:** context (the initial balance range under its 20-session median), structure (a close
  beyond it, T4), aggression (15m delta paid with the break); short gamma as the split.
- **Trade:** join; stop back inside the initial balance; target one initial-balance width beyond the
  break.
- **Record:** this is momentum with a compression and location filter, so M3's control is the bar to
  clear.
- **Source:** Dalton (trend days out of a narrow initial balance); Crabel (opening range breakout).
- **Prior:** medium.

**C3. Broken level retested and held.**
- **Why:** a retest of a broken level from the new side is where late traders of the old side try
  again; if their aggression isn't paid there, the new side is confirmed.
- **Reads:** structure (a break accepted in the prior two hours) and defence (on the retest, the old
  side's 5m delta not paid), then T1 or T3 with the break.
- **Record:** it avoids M4's first entry by construction.
- **Prior:** medium.

**C4. Short-gamma chase.**
- **Why:** short-gamma dealers hedge in the direction of the move, which adds flow to it.
- **Reads:** positioning (`MOMENTUM`, price moving away from the flip) and aggression (1h delta paid
  with the move as context; T1 or T3 on a 15m pullback as the trigger).
- **Split:** I1, the same trade on each side of the gamma flip.
- **Record:** options `CONTINUATION` on GC showed range +0.09 T3 at 15 minutes (z +2.0, n=44), gone at
  60 (8.69). That is range, not side.
- **Source:** Baltussen, Da, Lammers and Martens 2021 on hedging demand; R-B grades the dealer-gamma
  literature.
- **Prior:** medium.

### 3.5 D: loading and ignition

**D1. Passive loading at a balance edge.** Ledger 1.21.
- **Reads:** defence (LOADING_PASSIVE: two held absorptions within 4 ticks) at structure (the edge of a
  compressed range, P0), then T3 on the loading side.
- **Trade:** the loading side; stop beyond the absorbed level.
- **Record:** 258 LOADING_PASSIVE episodes, 27 promoted (corpus census). No base rate for loading
  before a move (1.21).
- **Prior:** medium.

**D2. Aggressive loading out of quiet.**
- **Why:** 8.69's one state outside flat is large_trades `NEUTRAL`, a quiet stretch that then gets
  busier (+0.13 T3 of range at 15 minutes, z +4.3, on ES and NQ). It has no side. Large same-side
  prints arriving out of that quiet supply one.
- **Reads:** context (large_trades `NEUTRAL` in the prior hour) and aggression (LOADING_AGGRESSIVE, or
  large_trades `CONTINUATION`, with price following), then T3.
- **Trade:** the prints' side; stop beyond the range the quiet built.
- **Prior:** medium-high: the only measured range signal, given a side by a separate family.

**D3. Delta ignition out of compression.** AuclairsDad's algo 1, taken literally.
- **Reads:** context (the last two hours' range under its clock norm) and aggression (5m or 15m delta
  beyond its slot's 95th percentile, and the next bar paying it).
- **Record against:** M5, on average. D3 claims the average hides a compression split.
- **Prior:** low.

**D4. Compression in short gamma.**
- **Reads:** structure (an inside day, or the last two hours' range in the bottom decile of its clock
  norm) and positioning (`MOMENTUM`); T4 on the break of the compressed range; 15m delta paid.
- **Trade:** join either side; stop inside the range.
- **Source:** Crabel's narrow-range days, graded by R-C.
- **Prior:** medium.

### 3.6 E: rotation

**E1. Balance edge fade in long gamma.**
- **Reads:** context (a balance day: price inside the prior day's range and a wide initial balance),
  positioning (`MEAN_REVERSION`), and defence (a T1 defended shape at the prior value area edge or the
  range edge).
- **Trade:** fade to the POC or VWAP.
- **Prior:** medium.

**E2. The expiry pin.**
- **Reads:** positioning (long gamma, expiry day, within one T3 of the largest open-interest strike
  after 12:00 ET) and defence (moves away from the strike fail).
- **Trade:** fade moves away from the strike, back toward it.
- **Data:** GC from its own chain; ES and NQ from CBOE index chains that are delayed and
  basis-translated, which weakens the strike's location.
- **Source:** Ni, Pearson and Poteshman 2005; Golez and Jackwerth 2012.
- **Prior:** medium for GC. Uncertain for ES and NQ.

**E3. VWAP reversion on an unpaid extension.** Corpus flag CON-1.
- **Reads:** structure (price beyond two bands from session VWAP), positioning (`MEAN_REVERSION`), and
  aggression (the extension's 15m delta not paid).
- **Trade:** fade to VWAP.
- **Prior:** medium.

**E4. Back into value.** The market-profile "80% rule".
- **Why:** an open outside yesterday's value that returns inside and stays has rejected the new
  prices, and the other side of value is the next stop.
- **Reads:** structure (open outside the prior value area, then two consecutive 30m periods inside) and
  defence (the outside prices failed).
- **Record:** the 80% is folklore with no published test I know of; R-A grades it. Our value area from
  bars is approximate.
- **Prior:** medium.

### 3.7 F: exhaustion

**F1. Extension, pause, turn.** The reversal M4 allows.
- **P4 detector:** a move of at least k hours' noise from the P3 origin over at least two hours, with
  delta paid less per contract as it goes (FLOW-2's effort that faded).
- **P5:** about an hour flat: delta `BALANCED` or `UNREWARDED`, range contracting.
- **Trigger:** T1 `IN_CONTROL` against the move, with T3 against it.
- **Trade:** fade; stop beyond the P4 extreme; target the P3 level, where AuclairsDad's range-break
  algo came in.
- **Record:** 2.20 (flat, then the turn, about an hour) and 8.47 (the first signal at a flip loses).
  F1 is the reversal built to comply with both.
- **Prior:** medium-high.

**F2. Climax bar at the extreme.**
- **Reads:** aggression (a 5m bar at a new session extreme, volume above k times its slot norm) and
  structure (it closes in its opposite third, and no new extreme follows in 15 minutes).
- **Note:** the large_trades `CLIMAX` state is dead in the code; this is the bar version.
- **Record against:** it enters without F1's pause, so it is M4's first-entry pattern unless it waits.
- **Prior:** low.

**F3. Gamma exhaustion.**
- **Why:** a move in short gamma that reaches the largest wall, or crosses the flip into long gamma,
  changes dealer hedging from chasing to fading.
- **Reads:** positioning (the regime boundary or the wall reached) and structure (the move stalls
  there), then T1 or T3 against the move.
- **Prior:** medium. R-B grades the mechanism.

### 3.8 G: the clock and the calendar

**G1. Last-half-hour momentum.**
- **Reads:** structure (the session's return from the prior close to 15:30 ET, beyond its norm) and
  positioning (short gamma, the split). T6 at 15:30; out at the close.
- **Source:** Gao, Han, Li and Zhou 2018 (the first half-hour's return predicts the last half-hour's);
  Baltussen, Da, Lammers and Martens 2021 (across many futures, tied to gamma hedging). Peer-reviewed;
  R-C checks whether it has decayed since publication.
- **GC:** the matching clock is the 13:30 ET day-session close (G5).
- **Prior:** medium-high for ES and NQ.

**G2. Open-drive join.** Dalton's open-drive.
- **Reads:** structure (the first 15 cash minutes one-directional, opening outside the prior value
  area) and aggression (15m delta paid from the open), then T5 on the first pullback.
- **Prior:** medium.

**G3. The gap: fill or go.** Two ideas on one reference.
- **G3f:** a small gap inside the prior day's range, in long gamma, faded toward the prior close.
- **G3g:** a gap outside the prior day's range, in short gamma, joined once the first 30 minutes
  accept (T4).
- **Prior:** medium.

**G4. Gold at the London auctions.** 10:30 and 15:00 London.
- **Why:** a twice-daily benchmark auction concentrates hedging and benchmark flow at a known time.
- **Reads:** drift into each auction and the reversal after it, as two variants.
- **Clock:** London time, so its New York slot moves in the weeks when UK and US daylight saving
  differ. Name it as its own bucket.
- **Source:** Caminschi and Heaney 2014 found patterns around the old PM fixing; the auction replaced
  the fixing in 2015. R-C grades what survives.
- **Prior:** medium.

**G5. Gold's own day-session open.**
- **Why:** gold does 42.3% of its volume in the New York cash hours against ES's 80.6% (8.66), and its
  first cash hour runs busier than usual (1.20 on volume, 8.49). The day session opens at 08:20 ET,
  before the equity open.
- **Reads:** B5 and C2 rebuilt on an 08:20 opening range, with 08:30 releases falling inside it.
- **Prior:** medium.

**G6. Month and quarter end.** Rebalancing windows. Context only until R-C grades the literature.

**G7. Day of week.** 8.49: Friday's overnight and close run 10% to 18% quieter on all three products,
and Friday's cash session doesn't. A context filter for range-based targets, never a direction.

### 3.9 H: the sibling

**H1. Sibling non-confirmation at an extreme.**
- **Why:** index arbitrage ties ES and NQ, so one market turn prints on both (2.21). A break on one
  that the other doesn't make is a local liquidity event, and more likely to fail.
- **Reads:** structure (ES trades beyond a named extreme) and the sibling (NQ doesn't), or the reverse;
  T2 on the breaking product.
- **Trade:** fade on the breaking product.
- **Source:** Dow's non-confirmation; "SMT divergence" in retail material, which is grade D.
- **Prior:** medium.

**H2. Lead and lag at turns.** Whether NQ turns before ES, or ES before NQ. Context only; untested.

### 3.10 I: options as the lead

**I1. The gamma flip as the switch.** Not an idea on its own: it splits C4, D4, E1 to E3, and G1 by
regime. Each use counts as a variant.

**I2. The next wall as the JOIN target.** A target rule for C2, C4, and D4 in short gamma. It
answers M9 only if walls, unlike liquidity levels, are reached more often than empty prices, so the
screen measures that first.

**I3. Options REVERSAL with a failed break.** Once P-b ships (`tasks/options-reversal-2026-09-24.md`),
its state is the positioning family confirming B1. Waits on the build.

**I4. Unusual options activity as a direction.** Dropped under M11. Its strike and premium can still
serve as a location in A6, as a variant.

### 3.11 J: candles across timeframes

**J1. The correction ends in the 4h's direction.** A5 without the order-flow parts, so it can run on
bars alone.
- **Reads:** structure (4h `BUYERS_HOLD_BOTH` before, then 30m `CORRECTION_AGAINST_BUYERS`) and
  aggression (a 15m `BUYERS_IN_CONTROL` with `FLOW_WITH`).
- **Trade:** long; stop below the correction's low. Mirror for short.
- **Prior:** medium.

**J2. Stepping in from a 4h pause at a reference.**
- **Reads:** structure (4h `NO_CONTROL` or a pause, at a named support) and aggression (30m
  `BUYERS_STEPPING_IN` with `FLOW_WITH`).
- **Prior:** medium.

**J3. An outside bar at a reference, with flow.** Corpus flags CAND-1 and CAND-5.
- **Reads:** structure (a 30m outside bar at a named low, closing in its top third) and aggression
  (`FLOW_WITH`).
- **Prior:** medium.

### 3.12 K: management rules

Each is a variant of any idea above, and counts as a test when used.

- **K1. The second attempt.** Take an idea's second firing in a direction within 60 minutes of a
  stopped first; skip the first (8.47).
- **K2. The burst add.** Add on a same-level, same-side repeat within the hour (8.48).
- **K3. Exit at the next phase.** Exit a phase-n trade when phase n+1's signature appears
  (AuclairsDad).
- **K4. The chase limit.** No entry once price is more than k hours' noise past the trigger (DIR-1).
- **K5. Invalidation by reclaim.** Exit when a reclaimed level is lost again, before the stop (OPS-2).

### 3.13 N: combinations the record rules out

- **N1.** Two states of one family agreeing (two aggression, or two defence): one reading.
- **N2.** Agreement across timeframes, or between ES and NQ: one reading (M8).
- **N3.** Chasing in P4.
- **N4.** Fading P2 without absorption (M2).
- **N5.** The first opposite reading at a turn (M4).
- **N6.** A direction from one specialist state (M1), or from unusual options activity alone (M11).
- **N7.** A liquidity level as the target (M9).

## 4. Research, graded

Three research legs reported on 2026-09-24. Each source carries one of four grades, and R-C adds a
fifth between A and B:

- **A:** peer-reviewed, with out-of-sample evidence.
- **A-minus** (R-C only): a working paper with a stated out-of-sample or permutation protocol.
- **B:** a practitioner with a published method or record that can be checked.
- **C:** a practitioner with a coherent mechanism and no record.
- **D:** no named author, or material that sells something. Each report lists its D sources as
  excluded.

This section cites each report by its own item ids, always with the leg's name in front, because
R-C's item ids (E1 to E30) share letters with this catalog's E ideas: **R-A 9** is R-A's setup 9,
**R-B S2** is R-B's setup S2, **R-C E6** is R-C's item E6, and **R-C R3** is R-C's refutation R3.
R-A's own M labels are its brief's, not section 2.1's (STATUS).

### 4.1 What the legs found

| Leg | Report | Items | A | B | C | Excluded as D | Refutations |
|---|---|---|---|---|---|---|---|
| R-A | `research-orderflow.md` | 24 setups | 7 | 11 | 6 | 9 sources | 12 |
| R-B | `research-options.md` | 18 setups | 7, two of them nulls (S14, S16) | 6 | 5 | 7 sources | 12 |
| R-C | `research-timing.md` | 30 items | 24, plus 3 A-minus | 2 | 1 | 12 sources | 12 (R1 to R12) |

The three legs worked apart and agree on three things:

1. **Flow and positioning describe the present, and don't forecast it.** Order-flow imbalance
   explains the price change over the same interval, and dealer gamma predicts how far price moves,
   not which way. That's M1, M5 and M11 again, from outside the ledger.
2. **What survives is conditional.** The unconditional forms (the opening-range breakout,
   last-half-hour momentum, the overnight drift, the pre-FOMC drift) have decayed or fail after
   costs. What survives is conditioned on dealer gamma, on a contraction before the move, or on a
   location.
3. **Gold is its own market.** Its clock is 08:30 data, the London auctions and the 13:30
   settlement; its intraday momentum is weak (out-of-sample R² 0.08% on 9,044 days, R-C E2); and no
   source measures a dealer side in gold options. An equity-index result transfers to GC only where
   its mechanism does.

### 4.2 Verdicts on section 3

Each idea gets one verdict:

- *Supported:* the research agrees with the mechanism and adds evidence.
- *Extended:* it agrees, and adds a condition, a variant, or a control the idea lacked.
- *Narrowed:* the evidence holds on part of the idea's scope only.
- *Split:* one half stays and the other is dropped.
- *Contradicted:* the evidence is against it; it stays only as a control or for one untested split.
- *Unchanged:* nothing new.
- *Dropped:* evidence against it, and no untested split.

| Idea | Verdict | Evidence and what changes | Prior before | Prior now |
|---|---|---|---|---|
| A1 | Unchanged | Jigsaw (B): "don't try to trade reversals", and absorption matters with the trend at a pullback's end. That favours A5 over A1 | Medium | Medium |
| A2 | Supported | Jigsaw's "confirm first" (B); van Kervel and Menkveld (A, Swedish stocks): fast traders lean against a large order at first, then trade with it. Screened with C6, the other outcome of the same absorption | Medium-high | Medium-high |
| A3 | Extended | Cont, Kukanov and Stoikov give the mechanism (A); Ready and Ready give a gold impact baseline (R² 0.305). The baseline is time-of-day dependent, because gold's impact is lowest before the 13:30 settlement | Medium | Medium |
| A4 | Supported | Mechanism as A3 (Cont et al., A) | Medium | Medium |
| A5 | Supported | R-A 12 (B) and R-A 16 (A). The control arm is the 1h trend filter alone | Medium-high | Medium-high |
| A6 | Extended | R-B S3 and S4 report wall hold rates of 83% and 89% with no baseline, so a same-distance control is needed (X5). Under our sign convention the put wall is a short-gamma strike (X8). ES and NQ only | Medium | Medium on ES and NQ |
| B1 | Supported | Dalton (B); Osler 2003 and 2005 (A, FX): stops cluster just beyond round numbers, and the cascade side is the larger. So the stop goes beyond the probe's extreme, never at the level. M7 already measures the family in its favour | High | High |
| B2 | Unchanged | Its evidence is in-sample (M7). The test is forward confirmation on data after 09-22 | High, in-sample | High, in-sample |
| B3 | Supported | Mechanism: Brunnermeier and Pedersen 2005 (A, theory): predators trade alongside a forced seller, then buy back, and price overshoots. The SEC's 2010 concept release defines momentum ignition. B3 is AuclairsDad's fifth algo | Medium-high | Medium-high |
| B4 | Weakly supported | R-B S5 and S18: wall breaks don't follow through, but at daily horizons only | Medium | Medium |
| B5 | Extended | B5i, the initial-balance form: the C period (10:30 to 11:00) closes back inside the IB, entry 10:30 to 11:30 (R-A 2). R-A 6 makes the trigger a trade back through the open. The IB breaks on 97.8% of ES days and 96.2% of NQ days (R-A 2), so the break is a touch statistic and the failure is the event (X5) | Medium | Medium |
| B6 | Unchanged | R-C E15: gold's response to 08:30 releases takes minutes, which suits a failure trigger. Needs correct release times first (D575) | Medium | Medium |
| C1 | Contradicted | R-A 10; M7 (the accepted break loses to the faded one); Kurth et al. 2026 (continuation survives on large-tick contracts only, X6). Kept as B1's paired control | Low | Low, control only |
| C2 | Extended | R-A 9: retests after a narrow IB (extension under 1.2 times the IB) held 73% against 54% after a wide one; 58% from 10:30 to 12:00 against 23% from 14:00 to 16:00; a coin flip near 1.4 times. So: narrow IB, a retest from 10:30 to 12:00, no afternoon entries, and a contraction before it (an inside day or NR4, R-C E6). The unconditional ORB fails (R-C R3). ES first (X6) | Medium | Medium, ES first |
| C3 | Extended | R-A 9's retest numbers apply directly; C3 is the retest that holds | Medium | Medium |
| C4 | Narrowed | The A evidence (R-B S6: 3.3 volatility points more on short-gamma days) is about volatility and the close. A midday chase is untested | Medium | Medium |
| D1 | Unchanged | Nothing new | Medium | Medium |
| D2 | Supported | R-A 16 (A); Sobti 2024 (R-C E15): order imbalance predicts gold jumps | Medium-high | Medium-high |
| D3 | Contradicted as a lead | Flow is contemporaneous (X1). Kept only to test the transition out of compression | Low | Low |
| D4 | Supported, on volatility | R-C E6, R-C E10, R-B S6: contraction in short gamma comes before range expansion. The direction still comes from the trigger | Medium | Medium |
| E1 | Supported | R-B S2 (A); Baule, Schlie and Zhou 2025 (A, US stocks): reversal is strongest at 15 minutes and stronger when dealers are long gamma. The regime is a permission, not a trigger (X2) | Medium | Medium |
| E2 | Split | GC: extended to E2g. Golez and Jackwerth find the pin in options that exercise into futures (A on S&P futures options; C for GC by extension, R-B S8), and GC's options are that kind. A serial-month control separates it from the roll (R-B S9). ES and NQ: dropped. Our ES and NQ chains are cash-settled index options, SPX anti-pins, and the futures options that pin aren't on our feeds (R-B refutation 11) | Medium | GC medium; ES and NQ dropped |
| E3 | Extended | The band is scaled by slot (R-C E9, R-C E27); reversion is expected in long gamma only; C8 is its short-gamma mirror | Medium | Medium |
| E4 | Unchanged | The touch control is mandatory (X5); the published "back into value" percentages are grade D | Medium | Medium |
| F1 | Supported | R-A 17 (A): impact relaxes to about two thirds of its peak once the flow stops; Baule's 15-minute reversal. Waiting for P5 lets Osler's cascade finish first | Medium-high | Medium-high |
| F2 | Unchanged | Nothing new | Low | Low |
| F3 | Split | The wall half stays. The flip half is dropped: the zero-gamma level depends on how it's built (R-B refutation 10), and positioning is a volatility label (X2) | Medium | Wall half medium; flip half dropped |
| G1 | Supported, conditional | R-B S1 and R-C E2: the last-half-hour slope is 6.63 (t 4.78) on days when dealer net gamma is negative, and 0.82 (t 1.03) when it's positive. Unconditional, it's flat from 2022 to 2026 (R-C R1); the short-gamma subset is +0.055 (t 3.1, a vendor measurement, grade C). Exit by 16:00, because the move reverses over three days (R-C E21). Option gamma persists where leveraged-ETF rebalancing has decayed (R-C E22). GC's window is 13:00 to 13:30 at about a thirtieth of the size. News days and high-volatility days are reported apart (R-C E3) | Medium-high | Medium-high on ES and NQ in short gamma; a flag on GC |
| G2 | Narrowed | The overnight and first-half-hour return, as a predictor of the last half hour, has an out-of-sample R² of -1.71% in the equity panel (R-C E2), so the open's direction doesn't carry on its own. Mesfin finds no edge on MNQ | Medium | Medium on ES in short gamma; low elsewhere |
| G3 | Split | G3g dropped: large futures opens reverse (Grant, Wolf and Yu, A, R-C E7), and the cash-index "continuation" rests on a stale open. G3f extended and changed: a *large* gap up with the open still inside the prior day's range, in long gamma, faded. A small-gap fill is a touch statistic (X5). GC measures its gap from the 13:30 settlement or drops out | Medium | G3f medium; G3g dropped |
| G4 | Narrowed | The auctions are at 05:30 and 10:00 ET, and at 06:30 and 11:00 in the weeks when UK and US daylight saving differ. Only the PM auction has evidence, from a six-week sample after the 2015 reform (Aspris et al., R-C R5). Without the ICE imbalance feed, the test is "flow from 10:00 to 10:15 carries into 10:15 to 11:00". 10:00 data days are separated out | Medium | Low |
| G5 | Extended | The 08:20 to 08:50 opening range (R-C E6). R-C E13 (A): gold rises overnight and falls in the day session, so a day-session long needs stricter confirmation | Medium | Medium |
| G6 | Decayed | R-C R7, and the T+1 settlement change. R-B S10's OPEX tag applies to ES and NQ, not GC | Medium | Context only |
| G7 | Unchanged | R-C E18, E26, R10 | Context only | Context only |
| H1 | Narrowed | R-C E28 supports one test; the SMT divergence material is grade D | Medium | Medium, one test |
| H2 | Unchanged | Nothing new | Context only | Context only |
| I1 | Extended | Test the flip against ATM IV. FlashAlpha (B, SPY): GEX's rank correlation with next-day realised volatility falls from -0.36 to -0.03 once VIX and ATM IV are controlled (R-B refutation 2). Per-strike IV is stored, so it's measurable | Context only | Context only |
| I2 | Unchanged | Reach rate against the same distance (M9); R-B S3 and S4's hold rates are the baseline question | Medium | Medium |
| I3 | Reframed | X2 makes REVERSAL a permission for B1, not a direction. P-b's vote already waits on a confirmed edge, so the research lowers its Phase 1 prior and doesn't change its design | Medium | Medium |
| I4 | Dropped, confirmed | R-B S16 (A null: Pan and Poteshman; retail NDX option flow is contrarian); `pc_trend_score` has no support (4.5) | Dropped | Dropped |
| J1 | Supported | Through A5 | Medium | Medium |
| J2 | Unchanged | Nothing new | Medium | Medium |
| J3 | Unchanged | Nothing new | Medium | Medium |

**K3 becomes measurable.** Retests reach a coin flip near 1.4 times the IB (R-A 9), and the
give-back after a flow episode is about a third (R-A 17), so "the next phase's signature" now has two
numbers to test.

**N1 to N7 all stand.** N2 gains R-C E28, and N6 gains R-B S16 and R-B refutation 9.

### 4.3 New ideas

New ids go to new cells only. The prior scale is section 3.1's.

| Id | Idea | Conviction and families | Source | Prior | Notes |
|---|---|---|---|---|---|
| A7 | Excess-tail retest fade: a session extreme left with a tail of single prints, revisited and held, faded | DEFEND; Structure + Defence | R-A 4; Dalton (B) | Medium | The tail carries it. The flow half is weak: four absorptions in five resolve to nothing (ledger 8.16, 8.30) |
| A8 | Round-number first-touch fade: the session's first touch of a round number, faded, with the stop two ticks through | DEFEND; Structure + Defence | R-A 19; Osler 2003 (A, FX); Kavajecz and Odders-White (A) | Medium | R-A's grid, not measured here: GC $10 and $50, ES 25 and 50 points, NQ 100. M9 is about reaching a level; A8 is about the reaction once there. Past the stop, C7 takes over |
| B7 | Failed one-minute velocity burst: a burst of one-minute range and volume that doesn't extend, faded | TRAP; Aggression + Structure | R-A 20 (C); mechanism A | Medium | Bar form only, because no MBO is stored. Overnight and release-minute buckets |
| C5 | Poor high or low breaks on the revisit: an extreme with no tail is broken when price returns | JOIN; Structure | R-A 3 (B, C) | Low | Touch control (X5). B1 is the opposite read at the same level, so the two are one question with two outcomes |
| C6 | Failed absorption: the wall gives way and price breaks through | JOIN; Defence then Aggression | R-A 13 (B) | Low | Ledger 2.32: large-print follow-through has no edge. Measured with A2 and A5 as the other outcomes of the same absorption, split by the 1h trend |
| C7 | Round-number stop cascade, joined: price trades through a round number and the stops beyond carry it | JOIN; Structure + Aggression | R-A 18; Osler 2005, Fett and McPhail (A) | Low | Ledger 2.32. Osler's cascades are larger than the reversals at the same numbers. NQ is the worst candidate by tick (X6) |
| C8 | Noise-band breakout: price leaves a band scaled by the slot's usual move from the open; joined with a VWAP trail | IGNITE, JOIN; Structure + Context | R-A 23; R-C E9 (A-minus) | Low | Against: Holmberg et al., Marshall et al., Mesfin, Kurth et al. Split by gamma (R-C E27) |
| E5 | Long-gamma 15-minute fade: a slot-scaled 15-minute move into the value edge, after the first 30 minutes and not on a stress day, faded | ROTATE; Structure + Positioning | R-A 22; Baule et al. (A, US stocks); R-B S2 | Medium | If it's screened, E1 and E3 become its variants rather than tests of their own |
| E6 | Implied-move range fade: fade at the edge of the day's option-implied range | ROTATE; Positioning + Structure | R-B S15 (B; SPX only) | Medium | Touch control (X5). Buildable from stored per-strike IV, on ES since 07-20. GC not measured by any source |
| F4 | Post-flow give-back of about a third: after a flow episode, enter on the first 5m lower high once svi leaves `TRENDING`, 15 to 60 minutes after the episode | EXHAUST; Aggression then Structure | R-A 17 (A) | Medium | The episode is found from one-minute bars. In tension with M4, which puts the confirmed turn about an hour out |
| G8 | Overnight inventory correction: a large overnight move partly reverses in the cash session | ROTATE; Context + Structure | R-A 7 (B); Boyarchenko et al. (A, context) | Medium on ES and NQ; not GC | Boyarchenko et al. find the overnight reversal after selloffs on ES, but not tradeable after costs. The overnight drift itself has decayed (R-C R2) |
| G9 | GC 08:30 flow agreement: on a release day, join the 08:35 flow when it agrees with the surprise | JOIN; Context + Aggression | R-C E15 (A) | Medium | Needs correct release times first (D575) |
| G10 | FOMC in gold, the dovish asymmetry | JOIN; Context + Aggression | R-C E16 (A) | Low power | The surprise proxy is the 14:00 to 14:05 move. GC history holds about four or five meetings (an estimate from the calendar, not a count) |
| G11 | FOMC post-announcement reversal in ES and NQ | ROTATE; Context | R-C E20 (A-minus) | A calendar exclusion for now | About three meetings in the ES and NQ window. A named exception to G1 |
| H3 | An extreme 5-minute decline in ES, then GC buy flow | JOIN; Sibling + Aggression | R-C E30; Baur and Kuck (A) | Medium | Held into 16:00 to 18:00. Caveat: a rates shock sells both |
| I5 | 5-day RSI as a stand-in for short gamma | context | R-B S17 (B) | A context split | For GC, and for NQ overnight, where the regime is missing |
| K6 | Spoof veto: a displayed wall that's pulled as price approaches isn't a level, so no idea uses it as one | management | R-A 24; the CFTC's 2020 JPMorgan order (A, existence in COMEX gold) | Not screenable | No MBO or book-event table is stored |
| K7 | Negative-gamma veto on long fades | management | R-B S12 | ES and NQ only | |

Two variants of existing ideas: **E2g** (4.2, E2) and **B5i** (4.2, B5).

New no-trade cells, each a combination the research rules out:

- **N8.** Charm flows into the close as a direction (R-B S13).
- **N9.** Trading a slot because it paid in the same slot yesterday (R-C R11).
- **N10.** The ES overnight drift at the European open (R-C R2).
- **N11.** The pre-FOMC drift (R-C R6).
- **N12.** 0DTE volume as a driver of direction (R-B S14).
- **N13.** The unconditional opening-range breakout, and the unconditional last-half-hour join (R-C
  R1, R-C R3).
- **N14.** Yesterday's day type as a forecast of today's: transitions match base rates (Firich 2012,
  1,688 ES days).

Found by the legs, and not buildable or context only:

| Item | Why not |
|---|---|
| R-B S7 | Needs signed option trades, which we don't store |
| R-B S11 | Needs vanna exposure, and ES and NQ IV is delayed in the event windows where vanna matters |
| R-C E29 | Needs a dollar or yield feed |
| R-B S18 | Its horizon is daily, outside ours |
| R-C E17 | A named event only |
| R-C E19, R-C E25 | Flags, not setups |

### 4.4 Rules that cut across the ideas

| Id | Rule | What it does to a screen |
|---|---|---|
| X1 | Flow is contemporaneous: it explains the move it happens in (Cont et al.; R-A; M5) | Flow is a trigger or a confirmation, never the direction's source |
| X2 | Positioning labels volatility, not direction (R-B refutations 1 and 2; S6, S14, S16) | The gamma regime is a permission or a veto, never a vote |
| X3 | Data snooping: none of 7,846 technical rules survived correction (Marshall et al.) | Every variant counts in N (section 5) |
| X4 | Published effects decay: returns are 26% lower out of sample and 58% lower after publication (McLean and Pontiff) | A published number is an upper bound |
| X5 | The touch-frequency flaw: a price that's touched often shows a high hold or fill rate by construction | A6, B4, B5, C5, E4, E6, G3f and I2 carry the same statistic at an equally distant empty price as their control |
| X6 | Tick size decides whether continuation survives (Kurth et al. 2026). Measured 2026-09-24, tick over median daily range: ES 31.7 bp (81 days), GC 8.5 bp (142), NQ 4.7 bp (80) | Continuation ideas lead on ES |
| X7 | Mesfin's 2.0-point cost floor is 8 NQ ticks, against our 0.01 R (M10) | His nulls on gross edge bind; his one survivor, picked from a sweep, is excluded (R-C) |
| X8 | Our dealer sign matches Baltussen's and SqueezeMetrics': `total_gex` is call GEX minus put GEX (`engine.py:588`). That supersedes R-C E2's note that ours is built differently. The unsigned convention still mislabels some days, and dealers don't hedge mechanically (R-B refutations 3 and 4) | R-B S1, R-B S2, and R-C E2 transfer to ES and NQ, as a noisy label. GC's regime has no measured dealer side, so it neither vetoes nor directs a GC trade |
| X9 | A threshold's meaning moves about seven-fold across the day (R-C E8) | Every threshold is scaled by its 30-minute slot |

### 4.5 Three findings in the options engine

R-B flagged three things in `src/booksmart/options/engine.py`. Its code is unchanged since
`8b8b5544`. Two are now measured, both read-only, from the scratchpad queries `hp_components.sql` and
`gex_basis_range.sql`.

**1. The `wall_gravity` comment contradicts the code. Finished but unapplied.** The planning hold
covers `src/`. The comment at `engine.py:907-908` says long-gamma walls "are magnets, in-band tilt
toward the nearer". The code at `:916` is `(call_dist - put_dist) / total_dist`, which tilts *away*
from the nearer wall. Separately, the docstring at `tests/options/test_hedging_composite.py:4` still
carries the old three-input weights. The change touches no behaviour, and
`test_mean_reversion_in_band_distance_formula` already pins the behaviour (30/70 for put 1980, call
2050, spot 2000).

| File | Find | Replace with |
|---|---|---|
| `src/booksmart/options/engine.py:908` | `# are magnets, in-band tilt toward the nearer, 0.0 beyond either.` | `# hold: in-band tilt away from the nearer wall, 0.0 beyond either.` |
| `tests/options/test_hedging_composite.py:4` | `score = 0.40*wall_gravity + 0.30*zero_gamma_score + 0.30*pc_trend_score` | `score = 0.35*wall_gravity + 0.25*zero_gamma_score + 0.25*pc_trend_score + 0.15*oi_shift_score` |

Fixing the comment is the right fix and flipping the code is not: measured below, neither sign of
`wall_gravity` forecasts. On GC, the wall reading hits 0.477 (clustered SE 0.019), so the magnet
reading would hit 0.523, 1.2 SE from a coin.

**2. Half the direction weight rests on two unsupported inputs. Measured; no change.** Measured
2026-09-24: the sign of each component, and of the composite, against the sign of the next 60
minutes, from `hedging_pressure` since 06-15, with SEs clustered by session.

| Reading | ES hit (n) | GC hit (n) | NQ hit (n) |
|---|---|---|---|
| Composite as shipped | 0.497 ± 0.017 (2,072) | 0.481 ± 0.012 (2,107) | 0.461 ± 0.028 (458) |
| Without the two unsupported inputs (0.35 wall + 0.15 OI shift) | 0.488 ± 0.016 (1,909) | 0.485 ± 0.013 (1,437) | 0.494 ± 0.029 (358) |
| `wall_gravity` | 0.482 ± 0.027 (815) | 0.477 ± 0.019 (966) | 0.502 ± 0.041 (261) |
| `zero_gamma_score` | 0.481 ± 0.020 (2,050) | 0.486 ± 0.016 (1,532) | 0.487 ± 0.029 (456) |
| `pc_trend_score` | 0.504 ± 0.018 (2,072) | 0.484 ± 0.014 (1,867) | 0.503 ± 0.027 (459) |
| `oi_shift_score` | 0.510 ± 0.019 (1,789) | 0.484 ± 0.019 (1,131) | 0.492 ± 0.035 (238) |

No component and no weighting beats a coin; the largest distance from 0.5 is GC's composite, 1.6 SE
below it. Removing the two inputs doesn't create an edge, so reweighting has nothing to gain. The
direction field isn't a forecast in any weighting, which is M1, M11, and X2 again. It's consumed as a
direction nowhere in this catalog.

**3. DTE 0 and 1 count gross volume as dealer position. Measured; no change.** At `:545-551`, an
expiry within a day is weighted by volume where volume is positive, else by open interest. The test
is whether the regime label from that mixed weighting (`total_gex_weighted`) separates the next
hour's range better than the pure open-interest label (`total_gex_oi`). Measured 2026-09-24: one
snapshot per 30 minutes since 06-14, the log of the next 60 minutes' range over the last 60 minutes',
short gamma minus long gamma, with SEs clustered by session.

| Product | Mixed label (n short, long) | OI-only label (n short, long) | Labels disagree |
|---|---|---|---|
| ES | -0.002 ± 0.022 (633, 764) | -0.005 ± 0.021 (721, 676) | 18% of rows |
| GC | +0.045 ± 0.018 (482, 1,257) | +0.031 ± 0.018 (464, 1,275) | 5% |
| NQ | +0.037 ± 0.068 (95, 241) | +0.098 ± 0.067 (76, 260) | 21% |

On ES neither label separates range. On GC both do by a similar amount (the mixed one at about 2.5
SE). On NQ the OI-only label reads higher, on few rows, and within one SE of the mixed one. No basis
is shown better, so there's no change. Any screen that uses the regime as a gate (E1, E5, G1, K7)
reports both labels, which settles the question on the data where it matters.

## 5. A first screen: my recommendation

**Superseded 2026-09-25 by section 2 of `docs/strategy-library.md`**, which drops B1 and B1t to the
Tower breakout replay, gives F1 and F4 bar forms, and starts GC's delta arms on 2026-04-01. This
section stays as written.

The selection is the operator's (OPEN). This is my recommendation, gated as section 2.6 and the
2026-09-24 timing ruling require. Nothing here is built or run while the planning hold stands.

**Arms.** Six discovery arms, each with its paired control:

| Arm | Why it's in | Control |
|---|---|---|
| B1 | High prior; M7 and Osler in its favour | C1 at the same level and minute |
| B1t | M6's trapped side, heavy delta on the probe | B1 without the delta condition |
| F1 | Medium-high; R-A 17 and Baule support it; bar tier | A random entry in the same slot |
| F4 | A-grade mechanism; bar tier | A random entry in the same slot |
| A4 | Bar tier, runs on all three products | A random entry in the same slot |
| A5 | Medium-high; R-A 12 and 16 | The 1h trend filter alone |

Left out: B1d, because it's C grade and M1 leans against a delta divergence; B1o, because the cash
open bucket already covers it.

**Products and dates.** All three, reported separately. GC since 2026-03-04; ES and NQ since
2026-06-01 (2.6).

**Holdout.** The last third of each product's sessions, frozen before discovery starts. That leaves
about 95 discovery sessions on GC and about 54 on ES and NQ.

**Geometry.** Section 2.6's entry, stop, target and time limit, with M10's cost per product.

**Timing,** named here before any number exists, as the ruling requires:

- Per arm and product: pooled; the four clock buckets (overnight, cash open, midday, close, with the
  cash session read from `MarketHoursSpec.cash_session`); and Monday to Friday. That's 10 cells.
- Per arm and product: one test of all 46 thirty-minute slots on the `MarketHoursSpec.tz` clock,
  permuting outcomes across slots within each session date. A single slot is read only if that
  passes, and a slot read that way is a next-round candidate, not a result.
- A slot with fewer than 30 rows is reported and not tested.
- How wins and losses run across sessions is reported beside each cell, so a regime that pays for a
  week and then stops shows as a run.
- SEs are clustered by session date.

**The bar.** N = 6 arms × 3 products × 10 cells + 18 permutation tests = 198, so the Bonferroni bar is
about t 3.6 to 3.7 at these session counts. A cell passes at n ≥ 30 over ≥ 5 sessions, `E_net > 0`,
`E_net - E_ctrl > 0`, and t over the bar. The chance expectation is computed over all 198.

**Power.** The SE is about 1.41 R / √n, so 0.126 R at 125 rows. At that n a cell passes half the time
only when its true edge is about 0.46 R. Halving the arms would lower the bar only to about 3.4, so
six arms cost little power; the bucket count is what costs it, and the ruling fixes that.

**Beside the family, not in it:**

- **G1 as a diagnostic,** on ES and NQ, split by regime on both labels (4.5, finding 3). It can only
  flag a wrong sign, not promote.
- **B2:** forward confirmation on data after 09-22, as already planned.
- **C2:** the second round, on ES only, once the first round's harness exists.
