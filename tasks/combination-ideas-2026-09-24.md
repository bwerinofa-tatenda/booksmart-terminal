# Signal combination ideas: a catalog (2026-09-24)

## STATUS

- **STATUS:** in progress. Ideas and research only; nothing is built, screened, or deployed. The
  2026-09-24 ruling *"no build we stop at planning for now"* holds.
- **LAST UPDATED:** 2026-09-24
- **DONE:**
  - `d46df2e5`: this file and the register entry in `tasks/operator-rulings.md`.
  - `8b8b5544`: my own catalog, sections 2 and 3.
  - `86496ad4`: R-B's report, `research-options.md` (18 setups; A 7, B 6, C 5).
  - `b1139398`, `91dabcbd`: R-A's report, `research-orderflow.md` (24 setups; A 7, B 11, C 6).
    Its M1 to M5 are the brief's labels, not section 2.1's: its M1 is our M5, its M5 our M7.
  - R-C's report, `research-timing.md` (30 items; A 24, A-minus 3, B 2, C 1), and the ES and NQ
    bar-depth correction in 2.6, committed with this line.
- **NEXT:** all three legs are back. Write section 4 (the merge) and section 5 (my first-screen
  recommendation), lint with `python scripts/vale_changed.py`, commit, then publish the catalog as
  an HTML artifact for the operator. The legs were dispatched 2026-09-24 from HEAD `e6e2e378`.

  | Leg | Report | Scope |
  |---|---|---|
  | R-A | `tasks/combination-ideas-2026-09-24/research-orderflow.md` | Auction theory, order flow and footprint practitioners, academic order-flow work, and the AuclairsDad four-algo sequence |
  | R-B | `tasks/combination-ideas-2026-09-24/research-options.md` | Dealer gamma, walls, pinning, vanna and charm, 0DTE, and gold options |
  | R-C | `tasks/combination-ideas-2026-09-24/research-timing.md` | Intraday momentum and reversal, opening range, calendar and event windows, gold fixes, intermarket |

  Each report's STATUS reads done. The merge marks each idea in section 3 as supported, extended
  or contradicted, and adds what the legs found that section 3 lacks.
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
- **OPEN:**
  - Which ideas go to a first screen, and on which products. That selection is text a human reads,
    so it comes back to the operator with my recommendation in section 5.
  - R-B found three things in `src/booksmart/options/engine.py` (at `8b8b5544`) that the planning
    hold keeps me from changing: the `wall_gravity` comment contradicts its code (`:910-916`), 50%
    of the hedging-direction weight rests on two inputs no source supports (`:929-938`), and DTE 0
    and 1 count gross volume as dealer position (`:545-551`). They go into section 4 as
    finished-but-unapplied, each with its test.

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

Pending the three legs. Each source gets one of four grades:

- **A:** peer-reviewed, with out-of-sample evidence.
- **B:** a practitioner with a published method or record that can be checked.
- **C:** a practitioner with a coherent mechanism and no record.
- **D:** no named author, or material that sells something.

The merge marks each idea in section 3 supported, extended, or contradicted, and adds the setups the
legs found that section 3 lacks.

## 5. A first screen: my recommendation

Pending the merge. The selection comes back to the operator (OPEN).
