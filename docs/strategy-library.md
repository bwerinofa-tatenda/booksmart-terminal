# Strategy library

**Written:** 2026-09-25. **Last updated:** 2026-09-27.

Every trading strategy BookSmart has, in one place: the ones live in production, the ones
recommended for a screen, the ones another plan is measuring, the catalogued ideas, the trader-corpus
flags, the candidates from the edge screens, and the combinations the record rules out. The operator
asked for it on 2026-09-25 (`tasks/operator-rulings.md`, "a strategy library holds every strategy").

**What this file owns, and what it doesn't.** It owns each strategy's **status**. Each strategy's
definition lives in its write-up under `docs/strategy-library/`, one file per Id, linked from the Id
in sections 3 to 8; the documents named in the Source columns are now its history. Section 2's
revisions of the recommended strategies are carried into their write-ups.

**Nothing here is built into the product.** The screens are read-only measurement scripts; the first
ran its discovery on 2026-09-27 (section 2).

**How to change it.** When a strategy's status changes, edit its row here and the **Status** line at
the top of its write-up, and add a line to section 11 with the date and the evidence. A new strategy
gets a row in the section of its source and a write-up of its own. An id is never reused.

## 1. Reading an entry

**Status**, one per row:

| Status | Meaning |
|---|---|
| **live** | The running system emits it |
| **recommended** | In my current recommendation for a first screen (section 2). The operator selects |
| **selected** | The operator selected it for a screen: F1, F4, A4 and A5, on 2026-09-25 |
| **assigned** | Another plan owns its measurement, named in the row |
| **queued** | Named for a later round, or waiting on planned work |
| **candidate** | Passed a discovery round and waits on its confirmation |
| **idea** | Catalogued, not selected |
| **context** | Used as a split, a gate or a veto; never traded on its own |
| **management** | A rule for entries, stops or exits, applied to other strategies |
| **control** | Kept as another strategy's control |
| **blocked** | Needs data or a fix that no plan provides yet |
| **dropped** | Evidence against it, and no untested split |
| **ruled out** | A no-trade cell: a combination the record rules out |
| **operations** | A practice for the trader, not a signal |

**Track**, the rule its measurement answers to:

| Track | Rule |
|---|---|
| **edge** | Net expectancy per trade after costs against a control, with every variant counted in the multiple-comparison bar (catalog X3). Before a screen runs it names the smallest net edge worth finding, +0.1 R a trade, and checks that the sample can see it; a setup whose sample can't isn't screened on its own (ruling 2026-09-27; the process is being replanned in `tasks/edge-process-2026-09-27.md`). A result can pass or fail the strategy |
| **flag** | The three checks of the 2026-09-24 ruling: data, value against complexity, and integration. An outcome sets a parameter of the integration; it never passes or fails the concept |
| **review** | Live: the weekly signal review judges it (D506) |
| **confirmation** | Scored only on sessions a discovery round never saw |

**Data tier**, from section 2.6 of the catalog: **bars** (`public.minute_bars`), **options**
(since 06-15), **delta** (`public.delta_metrics`, since 07-19), **episodes** (since 08-25), and
**findings** (since 09-01). On bars, a strategy that reads the aggressor split starts GC on
2026-04-01 (section 2, revision 4); one that doesn't starts GC on 2026-03-04. ES and NQ start on
2026-06-01 either way.

**Sources**, abbreviated in the tables:

| Short | Document |
|---|---|
| Catalog | `tasks/combination-ideas-2026-09-24.md` (section numbers follow it) |
| Flags | `docs/trader-corpus-specialist-flags-2026-09.md` |
| Census | `tasks/book1-screen-2026-09-24.md` |
| Tower | `tasks/tower-autodesk-2026-09-23.md`, the trigger list |
| Confirmation | `tasks/edge-confirmation-2026-09-23.md` |
| Round two | `tasks/edge-screen-round-two-2026-09-23.md` and its results, `tasks/state-expectancy-results.md` |
| VP | `docs/vp-upgrade-design-2026-09.md` |
| Ledger | `docs/market-dynamics-ledger.md`, cited by entry number |

## 2. Recommended now

Revised 2026-09-25. This replaces section 5 of the catalog, which stays as written. The selection is
the operator's; this is my recommendation. On 2026-09-25 the operator selected the four arms marked
**selected** below; the screen's plan is `tasks/first-screen-2026-09-25.md`.

**Result, 2026-09-27.** No cell of the four selected arms passed discovery, so the holdout stays
unspent: `tasks/first-screen-results.md` at commit `9bc7fa1e`, read in ledger 8.72.

| Arm | Status | Change since 2026-09-24 | Control | Products, from |
|---|---|---|---|---|
| **F1** extension, pause, turn | selected | The pause (P5) is now defined from bars (revision 2) | A random entry in the same 30-minute slot | GC 04-01; ES and NQ 06-01 |
| **F4** post-flow give-back | selected | The flow episode is now defined from bars, not from svi (revision 1) | A random entry in the same slot | GC 04-01; ES and NQ 06-01 |
| **A4** the paid-against candle | selected | GC starts 04-01 (revision 4) | A random entry in the same slot | GC 04-01; ES and NQ 06-01 |
| **A5** absorbed counter-dip in a 1h trend | selected | GC starts 04-01 (revision 4) | The 1h trend filter alone | GC 04-01; ES and NQ 06-01 |
| **B1** failed break at a named reference | assigned: Tower breakout replay | Leaves this screen; scored once, on the census's events (revision 3) | The plain failed break, without B1's delta condition | As the census: GC 04-01; ES and NQ 06-01 |
| **B1t** B1 with heavy delta on the probe | assigned: Tower breakout replay | As B1 (revision 3) | The plain failed break | As B1 |
| **B2** faded break with a second family | queued: forward confirmation | Unchanged, and it is the same test as the Tower replay's loading confirmation, so it runs once (revision 5) | The faded break without the second family | Sessions after 09-22 |
| **G1** last-half-hour momentum | context: a diagnostic | Unchanged. It can flag a wrong sign, not promote | Split by regime, both labels (catalog 4.5, finding 3) | ES and NQ |
| **C2** narrow initial balance breakout | queued: second round | Unchanged | Momentum at the same minutes (M3) | ES |

**The revisions, each with its reason.**

1. **F4's flow episode is found from bars.** The catalog ends the episode when svi leaves
   `TRENDING`. SVI closes buckets by volume (`_close_bucket` and `bucket_volume` in
   `src/booksmart/indicators/svi/tracker.py`), so it can't be rebuilt from minute bars, and its
   findings exist only since 09-01. The catalog's own note on F4 says the episode is found from
   one-minute bars. The bar form: an episode is a run of minutes in which the rolling 15-minute delta stays
   beyond its 30-minute slot's 90th percentile on one side and the 15-minute return has the same
   sign. It ends at the first minute the rolling delta falls back under the slot's median absolute
   delta. The entry is the first 5-minute lower high after an up episode (higher low after a down
   one), 15 to 60 minutes after the end. The target is a give-back of a third of the episode's move
   (R-A 17). The stop is beyond the episode's extreme, floored by catalog 2.6. A new extreme with the
   flow one-sided again cancels it. The percentiles are named here so the screen's plan can fix them
   before any number exists.
2. **F1's pause is found from bars.** The catalog's P5 uses the delta states `BALANCED` and
   `UNREWARDED`, which are findings, hourly and only since 09-01. The bar form: the hour after the P4
   extreme is a pause when its range is under the median range of the same clock hour over the prior
   20 sessions, and its 1h delta is either inside its slot's middle band (the `BALANCED` form) or
   beyond it with the hour's return not paying it (the `UNREWARDED` form).
3. **B1 and B1t are scored once, in the Tower breakout replay.** The BOOK-1 census writes
   `probe_events` as the one failed-break definition, and the Tower replay imports it and scores net
   expectancy (Census section 7, and its anti-goal "no second failed-break definition"). A B1 arm in
   my screen would score the same events a second time and count them in two families. What B1 adds
   to the plain event is the reclaim bar's delta; what B1t adds is the probe bars' delta, which the
   census records. So their control changes from C1 to the plain event without either condition.
   Under the flag ruling the failed auction itself isn't passed or failed; the question a score can
   still answer is whether a delta condition belongs in its integration. C1, the accepted break,
   stays measured as the replay's other direction ("screen both directions", Tower).
4. **GC's delta arms start 2026-04-01, not 2026-03-04.** Measured 2026-09-25 (section 12, query 1):
   on GC's front contract, March has 1,035 bars a day, an aggressor split on 0.918 of bars, and 0.851
   of volume sided, against 1,182 to 1,378 bars, 0.989 to 1.000, and 0.956 to 0.984 from April. All
   four remaining arms read the split. The census starts GC on the same date.
5. **B2 is the Tower replay's loading confirmation.** Tower keeps LOADING_AGGRESSIVE "as the
   confirmation inside the faded-break setup, where 127 emits scored +0.20". That is B2's aggression
   half, so one forward confirmation answers both.
6. **The family drops from six arms to four.** N = 4 arms × 3 products × 10 timing cells + 12 slot
   permutation tests = 132, so the Bonferroni bar falls from about 3.6 to 3.7 to about 3.5 to 3.6
   (`scipy.stats.t.isf(0.05 / 132, df)`: 3.57 at 53 degrees of freedom, 3.50 at 84). Discovery
   sessions: about 85 on GC (127 trading days from April in section 12, the last one partial, less
   the holdout third) and about 56 on ES and NQ. On the catalog's power model (an SE of about
   1.41 R / √n, 0.126 R at 125 rows), a cell passes half the time at a true edge of about 0.44 R,
   against 0.46 R with six arms. So the smaller family buys little power; the reason for it is
   revision 3, not counting the same events twice.

Everything else in catalog section 5 stands: the holdout (the last third of each product's
sessions, frozen first), the geometry of catalog 2.6 with M10's cost, and the timing cells named
there.

**Multiple timeframes.** Three of the four arms read more than one: F1 reads a two-hour extension,
a one-hour pause and a 15-minute trigger; A5 reads a 1h trend and a 5 to 15-minute pullback; F4
reads a 15-minute rolling delta and a 5-minute entry. A4 reads one 15 or 30-minute candle at a
level. Outside the recommendation, A1 reads 15m to 4h, and J1 and J2 are the catalog's explicit
multi-timeframe ideas (4h context, 30m and 15m triggers). N2 stands: agreement across timeframes is
one reading, not two.

## 3. Live in production

Measured 2026-09-25 (section 12, query 2): 259 signals, the first at 2026-09-01 06:10Z and the last
at 2026-09-25 07:40Z. A family is named by the signal's `trigger`: an episode emission carries the episode's name,
and a directive signal carries a composite of the readings behind it, grouped here by its first one.

| Family | Status | ES | GC | NQ | Evidence so far | Nearest library entries |
|---|---|---|---|---|---|---|
| [Directive signal, led by `LARGE_TRADE`](strategy-library/live-directive.md) | live; review | 33 | 48 | 63 | No mechanical dimension leads price on its own side (ledger 8.69, 8.70); the fusion's dominant side was right 46.6% of the time (n 367, Flags section 2) | Catalog M1; N6 |
| [Directive signal, led by `SVI_REGIME`](strategy-library/live-directive.md) | live; review | 0 | 1 | 9 | As above; svi's sign accuracy at 60 minutes was 44.0% (n 150, Flags section 2) | N1; N6 |
| [Directive signal, led by `SQUEEZE_SETUP`](strategy-library/live-directive.md) | live; review | 2 | 3 | 0 | `_squeeze_watch` has no trapped side (Flags section 10, rank 6) | FLOW-4; DIR-2 |
| [Directive signal, led by `STACKING_AT_LEVEL`](strategy-library/live-directive.md) | live; review | 0 | 0 | 1 | As the first row | |
| [LOADING_AGGRESSIVE episode](strategy-library/live-loading-aggressive.md) | live; review | 36 | 6 | 9 | T3 hit rate 0.1 points under its control (n 949, Tower); +0.20 inside the faded break (n 127, in-sample) | B2; D2; B3 |
| [BREAK_ACCEPT episode](strategy-library/live-break-accept.md) | live; review | 16 | 15 | 10 | With its side, -0.42 T3 at 60 minutes over all ledger emits, 08-25 to 09-22 (z -5.8, 506 emits, ledger 8.67); faded, +0.41 (z +3.4, ledger 8.68) | B1; B2; C1 |
| [FLOW_ABSORPTION episode](strategy-library/live-flow-absorption.md) | live; review | 1 | 0 | 1 | Precedes quiet (range -0.61 T3 at 60 minutes, n 23); 320 of 396 expire (Tower) | A2; FLOW-1 |
| [LEVEL_RESOLUTION episode](strategy-library/live-level-resolution.md) | live; review | 0 | 0 | 2 | T3 hit rate 17.5 points under its control (n 7, Tower) | Tower "reactions" |
| [STOP_RUN_RECLAIM episode](strategy-library/live-stop-run-reclaim.md) | live; review | 1 | 0 | 0 | The one with-side episode cell, 16 rows (Tower) | B1; B3 |
| No trigger recorded | live | 1 | 0 | 1 | Two rows with an empty `trigger`; not examined | |

## 4. The catalog's ideas

From catalog sections 3 and 4. **Prior** is the catalog's latest (section 4.2 where it moved one).
**TF** is the timeframes an idea reads. The families are Aggression (Agg), Defence (Def), Structure
(Str), Positioning (Pos) and Context (Ctx).

### 4.1 A: defence at a level

| Id | Name | Type; families | Status | Track | Prior | Data, from | TF | Overlaps and notes |
|---|---|---|---|---|---|---|---|---|
| [A1](strategy-library/A1.md) | Rewarded delta into a defended low (the operator's template) | DEFEND; Def + Agg | idea | edge | Medium | Findings 09-01; A1r on bars | 15m trigger, 30m delta, 1h context, 4h lean | A1r (section 5) moves it to bars. Research favours A5 over it |
| [A2](strategy-library/A2.md) | Absorbed, then initiated | TRAP; Def then Agg | idea | flag, as FLOW-1 | Medium-high | Episodes 08-25; bar proxy GC 04-01 | 5m delta, 15-minute window | Is FLOW-1 and Tower's absorption trigger. Measured with C6 as the other outcome |
| [A3](strategy-library/A3.md) | Unpaid aggression at a named extreme | DEFEND; Agg + Str | idea | edge | Medium | Bars, GC 04-01 | 30m delta, 15m candle | Requiring A1 and A3 together is a variant of either |
| [A4](strategy-library/A4.md) | The paid-against candle | DEFEND; Str + Agg | **selected** | edge | Medium | Bars, GC 04-01 | 15m or 30m candle | Section 2 |
| [A5](strategy-library/A5.md) | Absorbed counter-dip inside a 1h trend | HOLD; Def + Agg | **selected** | edge | Medium-high | Bars, GC 04-01 | 1h trend, 5m to 15m pullback | Section 2. Its wall-level variant covers the Def + Pos HOLD cell. Carries J1 |
| [A6](strategy-library/A6.md) | Defended wall in long gamma | DEFEND; Def + Pos | idea | edge | Medium on ES and NQ | Options 06-15 | 15m candle at the wall | Needs a same-distance control (X5) |
| [A7](strategy-library/A7.md) | Excess-tail retest fade | DEFEND; Str + Def | idea | edge | Medium | Bars | session extreme, retest | Research-new (R-A 4) |
| [A8](strategy-library/A8.md) | Round-number first-touch fade | DEFEND; Str + Def | idea | edge | Medium | Bars | first touch in the session | Research-new (R-A 19). C7 is its other outcome |

### 4.2 B: failed breaks

| Id | Name | Type; families | Status | Track | Prior | Data, from | TF | Overlaps and notes |
|---|---|---|---|---|---|---|---|---|
| [B1](strategy-library/B1.md) | Look above or below and fail at a named reference | TRAP; Str + Agg | **assigned**: Tower breakout replay, on the census's `probe_events` | flag, as BOOK-1 | High | Bars, GC 04-01 | 5m reclaim, 10-minute window | Section 2, revision 3. Is BOOK-1 with DIR-4 and OPS-2 |
| [B2](strategy-library/B2.md) | The faded break with a second family | TRAP; Str + Agg or Def | queued: forward confirmation | confirmation | High, in-sample | Episodes 08-25 | the episode window | Section 2, revision 5 |
| [B3](strategy-library/B3.md) | Loaded, swept, reclaimed | TRAP; Def or Agg + Str | idea | edge | Medium-high | Episodes 08-25 | 2h loading window, 5m reclaim | AuclairsDad's fifth algo |
| [B4](strategy-library/B4.md) | Failed wall break in long gamma | TRAP; Str + Pos | idea | edge | Medium | Options 06-15 | 15 minutes | Wall breaks don't follow through at daily horizons (R-B S5, S18) |
| [B5](strategy-library/B5.md) | Opening-range rejection | TRAP; Str + Agg | idea | edge | Medium | Bars, GC 04-01 | first 15 or 30 minutes, then 1h | B5i (section 5). B1o is its overnight form |
| [B6](strategy-library/B6.md) | Release-range failure | TRAP; Str + Agg | blocked: release times are late (D575) | edge | Medium | Bars and a hand-kept calendar | first 5 minutes after a release | Is CAL-1's trade |
| [B7](strategy-library/B7.md) | Failed one-minute velocity burst | TRAP; Agg + Str | idea | edge | Medium | Bars | 1m burst | Research-new (R-A 20) |

### 4.3 C: continuation

| Id | Name | Type; families | Status | Track | Prior | Data, from | TF | Overlaps and notes |
|---|---|---|---|---|---|---|---|---|
| [C1](strategy-library/C1.md) | Break accepted by time and volume | JOIN; Str + Agg | control: the Tower replay's other direction | edge | Low | Bars, GC 04-01 | 30m delta, 10-minute acceptance | The shipped BREAK_ACCEPT traded with its side scored -0.41 T3 (ledger 8.67) |
| [C2](strategy-library/C2.md) | Narrow initial balance breakout | IGNITE, JOIN; Str + Agg | queued: second round, ES only | edge | Medium, ES first | Bars, ES 06-01 | 1h initial balance, 15m delta | Section 2 |
| [C3](strategy-library/C3.md) | Broken level retested and held | HOLD; Str + Def | idea | edge | Medium | Bars, GC 04-01 | 2h, 5m delta | R-A 9's retest numbers apply |
| [C4](strategy-library/C4.md) | Short-gamma chase | JOIN; Agg + Pos | idea | edge | Medium | Options 06-15 | 1h delta context, 15m pullback | I1 is its split across the flip |
| [C5](strategy-library/C5.md) | Poor high or low breaks on the revisit | JOIN; Str | idea | edge | Low | Bars | revisit of a session extreme | Research-new. B1 is the other outcome at the same level |
| [C6](strategy-library/C6.md) | Failed absorption | JOIN; Def then Agg | idea | edge | Low | As A2: episodes, or the bar proxy | as A2 | Research-new. Measured with A2 and A5 |
| [C7](strategy-library/C7.md) | Round-number stop cascade, joined | JOIN; Str + Agg | idea | edge | Low | Bars | through a round number | Research-new. A8's other outcome |
| [C8](strategy-library/C8.md) | Noise-band breakout | IGNITE, JOIN; Str + Ctx | idea | edge | Low | Bars | band from the open, by slot | Research-new. E3's short-gamma mirror |

### 4.4 D: loading and ignition

| Id | Name | Type; families | Status | Track | Prior | Data, from | TF | Overlaps and notes |
|---|---|---|---|---|---|---|---|---|
| [D1](strategy-library/D1.md) | Passive loading at a balance edge | LOAD; Def + Str | idea | edge | Medium | Episodes 08-25 | episode, then 5m or 15m delta | 258 LOADING_PASSIVE episodes, 27 promoted |
| [D2](strategy-library/D2.md) | Aggressive loading out of quiet | LOAD; Ctx + Agg | idea | edge | Medium-high | Findings 09-01, episodes 08-25 | 1h quiet, then the prints | The one measured range signal (ledger 8.69), given a side |
| [D3](strategy-library/D3.md) | Delta ignition out of compression | IGNITE; Agg + Ctx | idea | edge | Low | Bars, GC 04-01 | 2h range; 5m or 15m delta | AuclairsDad's algo 1. Flow is contemporaneous (X1) |
| [D4](strategy-library/D4.md) | Compression in short gamma | IGNITE; Str + Pos | idea | edge | Medium | Bars, options 06-15 | inside day or 2h range, 15m delta | Predicts range, not direction |

### 4.5 E: rotation

| Id | Name | Type; families | Status | Track | Prior | Data, from | TF | Overlaps and notes |
|---|---|---|---|---|---|---|---|---|
| [E1](strategy-library/E1.md) | Balance edge fade in long gamma | ROTATE; Def + Str | idea | edge | Medium | Bars, options 06-15 | daily range, initial balance, 15m candle | Becomes a variant of E5 if E5 is screened |
| [E2](strategy-library/E2.md) | The expiry pin | ROTATE; Def + Pos | split: E2g idea; ES and NQ dropped | edge | GC medium | Options 06-15 | expiry day, after 12:00 ET | Section 5, E2g |
| [E3](strategy-library/E3.md) | VWAP reversion on an unpaid extension | ROTATE; Str + Pos | idea | edge | Medium | Bars, options 06-15 | VWAP bands, 15m delta | Is CON-1's trade |
| [E4](strategy-library/E4.md) | Back into value | ROTATE; Str + Def | idea | edge | Medium | Bars | two 30m periods | Tower's value-area fade, queued behind the VP upgrade (VP R6). Needs a touch control (X5) |
| [E5](strategy-library/E5.md) | Long-gamma 15-minute fade | ROTATE; Str + Pos | idea | edge | Medium | Bars, options 06-15 | 15m move, by slot | Research-new (R-A 22) |
| [E6](strategy-library/E6.md) | Implied-move range fade | ROTATE; Pos + Str | idea | edge | Medium | Options, ES since 07-20 | the day's implied range | Research-new (R-B S15) |

### 4.6 F: exhaustion

| Id | Name | Type; families | Status | Track | Prior | Data, from | TF | Overlaps and notes |
|---|---|---|---|---|---|---|---|---|
| [F1](strategy-library/F1.md) | Extension, pause, turn | EXHAUST; Agg + Str, in sequence | **selected** | edge | Medium-high | Bars, GC 04-01 | 2h extension, 1h pause, 15m trigger | Section 2, revision 2. FLOW-2's effort that fades is its P4 |
| [F2](strategy-library/F2.md) | Climax bar at the extreme | EXHAUST; Agg + Str | idea | edge | Low | Bars | 5m bar, 15 minutes | M4's first-entry pattern unless it waits |
| [F3](strategy-library/F3.md) | Gamma exhaustion | EXHAUST; Pos + Str | split: the wall half is an idea; the flip half is dropped | edge | Wall half medium | Options 06-15 | 15m trigger | The zero-gamma level depends on how it's built |
| [F4](strategy-library/F4.md) | Post-flow give-back of about a third | EXHAUST; Agg then Str | **selected** | edge | Medium | Bars, GC 04-01 | 15m rolling delta, 5m entry | Section 2, revision 1. Research-new (R-A 17) |

### 4.7 G: the clock and the calendar

| Id | Name | Type; families | Status | Track | Prior | Data, from | TF | Overlaps and notes |
|---|---|---|---|---|---|---|---|---|
| [G1](strategy-library/G1.md) | Last-half-hour momentum | JOIN; Str + Pos, clock | context: a diagnostic beside the screen | edge | Medium-high on ES and NQ in short gamma | Bars, options 06-15 | the last 30 minutes | Section 2. Unconditional form is N13 |
| [G2](strategy-library/G2.md) | Open-drive join | JOIN; Agg + Str, clock | idea | edge | Medium on ES in short gamma; low elsewhere | Bars | the first 30 minutes | |
| [G3](strategy-library/G3.md) | The gap: fill or go | ROTATE or JOIN | split: G3f idea; G3g dropped | edge | G3f medium | Bars, options 06-15 | open against the prior day | CON-3 is the corpus's gap flag |
| [G4](strategy-library/G4.md) | Gold at the London auctions | varies; Ctx | idea | edge | Low | Bars | 10:00 to 11:00 ET | |
| [G5](strategy-library/G5.md) | Gold's own day-session open | TRAP or JOIN | idea | edge | Medium | Bars, GC | 08:20 to 08:50 ET | The census's GC pit-window reference |
| [G6](strategy-library/G6.md) | Month and quarter end | context | context | edge | Context only | Bars | calendar | CAL-4 |
| [G7](strategy-library/G7.md) | Day of week | context | context | edge | Context only | Bars | calendar | One of the named timing cells |
| [G8](strategy-library/G8.md) | Overnight inventory correction | ROTATE; Ctx + Str | idea | edge | Medium on ES and NQ | Bars | overnight, then cash | Research-new. Not tradeable after costs in its source |
| [G9](strategy-library/G9.md) | GC 08:30 flow agreement | JOIN; Ctx + Agg | blocked: release times are late (D575) | edge | Medium | Bars and a calendar | 08:30 to 08:35 ET | Research-new |
| [G10](strategy-library/G10.md) | FOMC in gold, the dovish asymmetry | JOIN; Ctx + Agg | idea | edge | Low power | Bars | 14:00 to 14:05 ET | Research-new. About four or five meetings of history, an estimate from the calendar |
| [G11](strategy-library/G11.md) | FOMC post-announcement reversal in ES and NQ | ROTATE; Ctx | context: a calendar exclusion | edge | Exclusion | Bars | after 14:00 ET | Research-new. A named exception to G1 |

### 4.8 H, I and J: the sibling, options as the lead, and candles across timeframes

| Id | Name | Type; families | Status | Track | Prior | Data, from | TF | Overlaps and notes |
|---|---|---|---|---|---|---|---|---|
| [H1](strategy-library/H1.md) | Sibling non-confirmation at an extreme | TRAP; Str + sibling | idea | edge | Medium, one test | Bars, ES and NQ 06-01 | session extreme | CROSS-1 |
| [H2](strategy-library/H2.md) | Lead and lag between ES and NQ at turns | context | context | edge | Context only | Bars | turns | |
| [H3](strategy-library/H3.md) | An extreme 5-minute ES decline, then GC buy flow | JOIN; sibling + Agg | idea | edge | Medium | Bars | 5m, held to 16:00 to 18:00 ET | Research-new |
| [I1](strategy-library/I1.md) | The gamma flip as the switch | context | context | edge | Context only | Options 06-15 | any | To be tested against ATM IV |
| [I2](strategy-library/I2.md) | The next wall as the JOIN target | target rule | idea | edge | Medium | Options 06-15 | P2 and P3 | Needs a same-distance control (M9, X5) |
| [I3](strategy-library/I3.md) | Options REVERSAL with a failed break | TRAP; Pos + Str | queued: after the options REVERSAL plan (P-b) ships | edge | Medium | Options | P3 and P5 | A permission for B1, not a direction (X2). `tasks/options-reversal-2026-09-24.md` |
| [I4](strategy-library/I4.md) | Unusual options activity as a direction | none | dropped | edge | Dropped | Findings | any | M11, R-B S16 |
| [I5](strategy-library/I5.md) | 5-day RSI as a stand-in for short gamma | context | context | edge | A split | Bars | 5 days | Research-new. For GC, and NQ overnight |
| [J1](strategy-library/J1.md) | The correction ends in the 4h's direction | HOLD; Str + Agg | idea | edge | Medium | Bars | 4h, 30m correction, 15m trigger | Supported through A5, which carries it |
| [J2](strategy-library/J2.md) | Stepping in from a 4h pause at a reference | DEFEND, IGNITE; Str + Agg | idea | edge | Medium | Bars | 4h and 30m | |
| [J3](strategy-library/J3.md) | An outside bar at a reference, with flow | DEFEND; Str + Agg | idea | edge | Medium | Bars | 30m | CAND-1 and CAND-5 |

## 5. Variants

Each counts as its own test when screened (catalog X3).

| Id | Of | What changes | Status | Notes |
|---|---|---|---|---|
| [A1r](strategy-library/A1r.md) | A1 | A named reference (prior-day, overnight or initial balance low) replaces the wall | idea | Moves A1 to bars |
| [B1t](strategy-library/B1t.md) | B1 | Heavy aggressor delta on the probe (M6: the more that traded beyond the level, the more is trapped) | **assigned**: Tower breakout replay | Section 2. Is FLOW-4 |
| [B1d](strategy-library/B1d.md) | B1 | A delta divergence on the probe: a new extreme on less aggressive volume | assigned: a split of the same replay | Is FLOW-3. C grade, and M1 leans against it |
| [B1o](strategy-library/B1o.md) | B1 | The overnight extreme, in the cash open bucket only | idea | The replay's cash-open timing cell reads it |
| [B5i](strategy-library/B5i.md) | B5 | The initial-balance form: the C period (10:30 to 11:00) closes back inside | idea | R-A 2 |
| [E2g](strategy-library/E2g.md) | E2 | GC's options, which exercise into futures | idea | A serial-month control separates the pin from the roll |
| [G3f](strategy-library/G3f.md) | G3 | A large gap up with the open still inside the prior day's range, in long gamma, faded | idea | |
| [G3g](strategy-library/G3g.md) | G3 | A gap outside the prior day's range, in short gamma, joined | dropped | Large futures opens reverse (R-C E7) |

## 6. Management rules and vetoes

| Id | Rule | Status | Source | Notes |
|---|---|---|---|---|
| [K1](strategy-library/K1.md) | The second attempt: take the second firing within 60 minutes of a stopped first | management | Catalog 3.12 | Ledger 8.47 |
| [K2](strategy-library/K2.md) | The burst add: add on a same-level, same-side repeat within the hour | management | Catalog 3.12 | Ledger 8.48 |
| [K3](strategy-library/K3.md) | Exit at the next phase: a phase-n trade exits when phase n+1's signature appears | management | Catalog 3.12, 4.2 | Two numbers to test: about 1.4 times the initial balance, and a give-back of a third |
| [K4](strategy-library/K4.md) | The chase limit | management | Catalog 3.12 | DIR-1 |
| [K5](strategy-library/K5.md) | Invalidation by reclaim | management | Catalog 3.12 | OPS-2 |
| [K6](strategy-library/K6.md) | Spoof veto: a displayed wall pulled on approach isn't a level | blocked: no MBO or book-event table is stored | Catalog 4.3 | |
| [K7](strategy-library/K7.md) | Negative-gamma veto on long fades | management | Catalog 4.3 | ES and NQ only |
| [H12](strategy-library/H12.md) | No LONG on a `SELLERS_IN_CONTROL` 15m candle, no SHORT on a `BUYERS_IN_CONTROL` one | queued: the candlestick specialist is planned and halted | `tasks/candlestick-specialist-plan.md`, deliverable 7 | Covers VP R7 option 1 (ruling 2026-09-25) |

## 7. The edge confirmation round's candidates

Fifteen condition-rules that passed round two's discovery and failed its holdout (Round two). They
are scored only on sessions starting 2026-09-24, with looks at 16 and 32 sessions and a Bonferroni bar
over 30 tests. **Status for all fifteen: candidate.** The round is planned and frozen, and not built.
The 2026-09-24 hold was lifted for its read-only script on 2026-09-25, and the build waits on the
first Cline leg, whose probe the operator runs (`tasks/edge-confirmation-2026-09-23.md` STATUS); the
sessions keep accruing while it waits. **Track:** confirmation. All fifteen share one write-up,
[confirmation-candidates](strategy-library/confirmation-candidates.md).

| # | Condition | Side rule | Product | Geometry (s, k, H) |
|---|---|---|---|---|
| 1 | Every finding | MOMENTUM | pooled | 0.67, 2, 60 |
| 2 | Every finding | MOMENTUM | GC | 0.67, 2, 240 |
| 3 | Every finding | MOMENTUM | NQ | 0.67, 1, 60 |
| 4 | cumulative_delta `BALANCED` | MOMENTUM | pooled | 0.67, 2, 60 |
| 5 | cumulative_delta `BALANCED` | MOMENTUM | ES | 0.67, 1, 60 |
| 6 | cumulative_delta `BALANCED` | MOMENTUM | GC | 0.67, 2, 240 |
| 7 | cumulative_delta `BALANCED` | MOMENTUM | NQ | 0.67, 1, 60 |
| 8 | large_trades `TWO_SIDED` | MOMENTUM | pooled | 0.67, 2, 60 |
| 9 | large_trades `TWO_SIDED` | MOMENTUM | NQ | 0.67, 0.5, 240 |
| 10 | liquidity `BREAKOUT` | MOMENTUM | pooled | 0.67, 3, 60 |
| 11 | liquidity `BREAKOUT` | MOMENTUM | NQ | 0.67, 1, 240 |
| 12 | liquidity `TWO_SIDED` | MOMENTUM | NQ | 0.67, 1, 60 |
| 13 | options `BALANCE` | MOMENTUM | ES | 0.67, 3, 60 |
| 14 | svi `DRIFT_LONG` | FADE | pooled | 0.67, 3, 60 |
| 15 | svi `NEUTRAL` | MOMENTUM | pooled | 0.67, 2, 60 |

Fourteen of the fifteen are momentum on a subset, and plain momentum is M3's control, so the round
mostly asks whether momentum on the last hour survives new sessions.

## 8. The trader-corpus flags

Thirty-five flags, from Flags section 8, ranked in its section 10. **Track for all: flag**, so an
outcome is a parameter, never a verdict on the concept. A flag that maps to an entry is written up
in that entry, which the last column links; a flag that maps to none has its own write-up, linked
from its Id.

| Id | Concept | Rank | Status | Library entries it maps to |
|---|---|---|---|---|
| BOOK-1 | Failed auction at a named extreme | 1 | **assigned**: the census (go 2026-09-25), done; its route A, a FAILED_AUCTION episode, was taken on 2026-09-25 and its build waits for a go in words (`tasks/book1-screen-2026-09-24.md` STATUS) | [B1](strategy-library/B1.md) |
| DIR-4 | Fade the failed breakout to the other side of balance | 1, inside BOOK-1 | assigned: a split of the census | [B1](strategy-library/B1.md)'s named target |
| FLOW-3 | Delta divergence at a failed extreme | 1, inside BOOK-1 | assigned: a split of the census and the Tower replay | [B1d](strategy-library/B1d.md) |
| OPS-2 | Invalidation by reclaim | 1, inside BOOK-1 | assigned: a split of the census | [K5](strategy-library/K5.md) |
| DIR-1 | Target ladder, final target, and chase limit | 2 | queued: needs VP R8's pivot | [K4](strategy-library/K4.md) |
| [VIX-1](strategy-library/VIX-1.md) | VIX as confirmation | 3 | blocked: no VIX series (D577 deferred it) | |
| CON-1 | The family of VWAPs | 4 | idea | [E3](strategy-library/E3.md); Tower's anchored-VWAP retest |
| FLOW-1 | Absorption, then the other side initiates | 5 | idea | [A2](strategy-library/A2.md) |
| FLOW-4 | Trapped traders | 6 | assigned: as B1t, in the Tower replay | [B1t](strategy-library/B1t.md) |
| DIR-2 | Squeeze timing and trapped side | 6, with FLOW-4 | idea | The live [`SQUEEZE_SETUP` signal](strategy-library/live-directive.md) |
| CON-3 | Gaps | 7 | idea | [G3](strategy-library/G3.md) |
| [CAL-2](strategy-library/CAL-2.md) | Roll, settlement, and the spliced chart | 7, with CON-3 | idea | |
| CON-5 | Session reference levels | 8 | assigned: the census computes them; standing levels are VP R3's store | [B1](strategy-library/B1.md)'s references |
| CAND-1 | Inside and outside bars | 9 | idea: its home is the candlestick specialist, halted, whose revision 2 has no inside or outside bar | [J3](strategy-library/J3.md) |
| CAND-2 | The close against a level | 9 | idea: its home is the halted candlestick specialist | [A4](strategy-library/A4.md) |
| CAND-3 | Timeframe state | 9 | idea: its home is the halted candlestick specialist | [J1](strategy-library/J1.md); [J2](strategy-library/J2.md) |
| CAL-1 | Release-anchored levels and behaviour | 10 | blocked: release times are late (D575) | [B6](strategy-library/B6.md); [G9](strategy-library/G9.md) |
| [DIR-3](strategy-library/DIR-3.md) | Stand aside and caution | 10, with CAL-1 | blocked: as CAL-1 | |
| [CAL-5](strategy-library/CAL-5.md) | Earnings | 10 | blocked: needs new data | |
| [CAL-6](strategy-library/CAL-6.md) | Unscheduled news and weekend headlines | 10 | blocked: needs new data | |
| [BOOK-2](strategy-library/BOOK-2.md) | Order-flow levels carried forward | 11 | idea | |
| CON-4 | Milestone levels | 12 | idea | [A8](strategy-library/A8.md) |
| CROSS-3 | The overnight session and its handoffs | 13 | idea: needs an overnight inventory measure first | [G8](strategy-library/G8.md) |
| CROSS-1 | Sibling indices | 13, with CROSS-3 | idea | [H1](strategy-library/H1.md); [H2](strategy-library/H2.md) |
| OPS-1 | Trade management | 14 | management | [K1](strategy-library/K1.md) to [K5](strategy-library/K5.md) |
| [OPS-3](strategy-library/OPS-3.md) | Process and psychology | 14 | operations | |
| [CON-2](strategy-library/CON-2.md) | Moving averages | 15 | idea: its use in the corpus is falling | |
| [CAND-4](strategy-library/CAND-4.md) | Islands | 16 | idea | |
| CAND-5 | Reversal bars read by order flow | 16 | idea | [A4](strategy-library/A4.md) |
| [CON-6](strategy-library/CON-6.md) | Reload areas | 16 | idea | |
| FLOW-2 | Delta per bar and per session | 16 | idea | [F1](strategy-library/F1.md)'s P4 detector |
| [FLOW-5](strategy-library/FLOW-5.md) | Pace | 16 | idea | Trigger T7 |
| [CROSS-2](strategy-library/CROSS-2.md) | Cash index translation | 16 | idea | |
| [CAL-3](strategy-library/CAL-3.md) | Holiday sessions | 16 | idea | |
| CAL-4 | Expiry and month end | 16 | idea | [G6](strategy-library/G6.md); [E2](strategy-library/E2.md) |

## 9. The Tower automated desk's triggers

Tower's trigger list, with my read recorded there. Each row points at the library entry that holds
the strategy.

| Tower trigger | Tower's read | Library entries |
|---|---|---|
| Value area fade | A candidate behind the VP upgrade, on the upgrade's definition (VP R6) | E4 |
| Breakout or breakdown | Screen both directions, led by the failed break | B1, B1t, B1d; C1 |
| Loading or aggressive orders | Dropped as a standalone trigger; kept as the confirmation inside the faded break | B2; live LOADING_AGGRESSIVE |
| Large trades | Dropped as a standalone trigger; posed at a level instead | A2; FLOW-4 |
| UOA | Dropped as a trigger; `conviction_weight` screened once as context on GC | I4 |
| "Rewarded" 10m and 15m delta | Momentum by construction; screened beside absorption, expected to fail | A1; A3 |
| Absorption | With and without the other side's initiation | A2; FLOW-1 |
| Sweeps | Part of BOOK-1 | B1; B3 |
| Reactions | A location input for BOOK-1 and FLOW-1, not a trigger | the live LEVEL_RESOLUTION |

## 10. Ruled out

**No-trade cells.** Status for all: ruled out.

| Id | Combination | Why |
|---|---|---|
| N1 | Two states of one family agreeing | One reading |
| N2 | Agreement across timeframes, or between ES and NQ | One reading (M8) |
| N3 | Chasing in P4 | P4 is where the earlier movers take profit (catalog 2.4); DIR-1's chase limit |
| N4 | Fading P2 without absorption | M2 |
| N5 | The first opposite reading at a turn | M4 |
| N6 | A direction from one specialist state, or from unusual options activity alone | M1, M11 |
| N7 | A liquidity level as the target | M9 |
| N8 | Charm flows into the close as a direction | R-B S13 |
| N9 | Trading a slot because it paid in the same slot yesterday | R-C R11 |
| N10 | The ES overnight drift at the European open | R-C R2 |
| N11 | The pre-FOMC drift | R-C R6 |
| N12 | 0DTE volume as a driver of direction | R-B S14 |
| N13 | The unconditional opening-range breakout, and the unconditional last-half-hour join | R-C R1, R3 |
| N14 | Yesterday's day type as a forecast of today's | Transitions match base rates (Firich 2012) |

**Found by the research and not buildable.** Status: blocked, except the last two rows.

| Item | Why |
|---|---|
| R-B S7 | Needs signed option trades, which we don't store |
| R-B S11 | Needs vanna exposure, and ES and NQ IV is delayed in the event windows where vanna matters |
| R-C E29 | Needs a dollar or yield feed |
| R-B S18 | Its horizon is daily, outside ours (dropped) |
| R-C E17, E19, E25 | A named event, and two flags rather than setups (context) |

## 11. Screen ledger and changes

**Screen ledger.** Every screen and the number of tests it counted, because the count of variants
is the multiple-comparison bar (catalog X3). A new screen gets a row before it runs.

| Screen | Date | Track | Tests counted | Result | Source |
|---|---|---|---|---|---|
| Round one, state leans | before 2026-09-23 | edge | Not recorded here | No state precedes movement on its own side (D595) | Ledger 8.69 |
| Round two, state expectancy | run 2026-09-23 | edge | 164 condition-rules, 66 with an eligible geometry; 5,344 cells over both halves | 15 pass discovery, 0 pass the holdout, against a chance expectation of 1.05 (D597) | Round two; ledger 8.70 |
| Edge confirmation | frozen 2026-09-23, not built | confirmation | 30: 15 candidates at 2 looks | Pending | Confirmation |
| BREAK_ACCEPT, traded both ways | before 2026-09-24 | edge | Not recorded here | -0.42 with its side (z -5.8, 506 emits); +0.41 faded (z +3.4) | Ledger 8.67, 8.68 |
| First screen: F1, F4, A4, A5 | discovery run 2026-09-27 | edge | 132 (section 2), fixed by the plan | 0 of 25 eligible cells and 0 of 9 permutation tests pass discovery, against a chance expectation of 0.013; the holdout is unspent | `tasks/first-screen-2026-09-25.md`; `tasks/first-screen-results.md`; ledger 8.72 |
| Walk-forward tuner: F1, F4, A4, A5 on GC | registered 2026-09-27, run 2026-09-27 | edge | 48: C1 44 (40 cells, 4 slot tests), C2 4; out-of-sample only, the 36 grid points tried inside the windows uncounted by design | 0 of 15 eligible tests pass on 44 out-of-sample sessions, against a chance expectation of 0.016; retuning beat the fixed parameters in no arm (`acdcf82a`) | `tasks/walk-forward-tuner-2026-09-26.md`; `tasks/walk-forward-tuner-results.md`; ledger 8.73 |
| BOOK-1 census | go 2026-09-25 | flag | None: a census scores no pass or fail | | Census |
| Tower breakout replay | planned | edge | Its own family, not yet written; it holds B1, B1t, B1d, and C1 | | Tower |

**Changes.**

- **2026-09-25:** the library created. Its entries come from the catalog at `25feaacd`, the flag
  register, the confirmation plan, Tower's trigger list, and the live signal table. Section 2 revises
  my recommendation of 2026-09-24: B1 and B1t move to the Tower replay, F1 and F4 take bar forms,
  GC's delta arms start 2026-04-01, B2 is run once with the Tower replay's loading confirmation, and
  the family falls from six arms to four.
- **2026-09-25:** the operator selected F1, F4, A4 and A5 for the first screen, and asked for its
  plan (ruling in the register).
- **2026-09-27:** the first screen's discovery ran and no cell passed (ledger 8.72). The four arms'
  statuses are unchanged, since a status is the operator's.

## 12. Measurements behind this file

Both read-only, run 2026-09-25 through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -f -`.

**Query 1, GC's aggressor split on its front contract, by month.** The front contract is the
day's highest-volume GC contract, the census's rule.

```sql
with b as (
  select instrument, volume, bid_volume, ask_volume,
         ((timestamp at time zone 'America/New_York') + interval '6 hours')::date as tday
  from public.minute_bars
  where left(instrument, 2) = 'GC' and timestamp >= '2026-03-01'
),
front as (
  select distinct on (tday) tday, instrument
  from (select tday, instrument, sum(volume) as v from b group by 1, 2) s
  order by tday, v desc
)
select date_trunc('month', b.tday)::date as month,
       count(distinct b.tday) as days,
       round(count(*)::numeric / count(distinct b.tday), 0) as bars_per_day,
       round(avg(case when coalesce(bid_volume, 0) + coalesce(ask_volume, 0) > 0
                 then 1 else 0 end)::numeric, 3) as ba_populated,
       round((sum(coalesce(bid_volume, 0) + coalesce(ask_volume, 0))::numeric
              / nullif(sum(volume), 0)), 3) as sided_share_of_volume
from b join front f using (tday, instrument)
group by 1 order by 1;
```

| Month | Days | Bars per day | Split populated | Sided share of volume |
|---|---|---|---|---|
| March | 20 | 1,035 | 0.918 | 0.851 |
| April | 21 | 1,377 | 1.000 | 0.984 |
| May | 21 | 1,371 | 1.000 | 0.967 |
| June | 22 | 1,368 | 1.000 | 0.983 |
| July | 23 | 1,182 | 0.989 | 0.968 |
| August | 21 | 1,378 | 1.000 | 0.956 |
| September | 19 | 1,274 | 1.000 | 0.973 |

**Query 2, live signal families since 2026-09-01.**

```sql
with s as (
  select left(instrument, 2) as product,
         case when trigger in ('LOADING_AGGRESSIVE', 'BREAK_ACCEPT', 'FLOW_ABSORPTION',
                               'STOP_RUN_RECLAIM', 'LEVEL_RESOLUTION', 'LOADING_PASSIVE')
              then trigger
              when coalesce(trigger, '') = '' then '(empty)'
              else 'composite: ' || split_part(split_part(trigger, ' + ', 1), ':', 1) end as family
  from booksmart_data.signals
  where generated_at >= '2026-09-01'
)
select family,
       sum(case when product = 'ES' then 1 else 0 end) as es,
       sum(case when product = 'GC' then 1 else 0 end) as gc,
       sum(case when product = 'NQ' then 1 else 0 end) as nq,
       count(*) as total
from s group by 1 order by 5 desc;
```

The result is section 3's table; the total is 259, the first at 2026-09-01 06:10Z and the last at
2026-09-25 07:40Z.
