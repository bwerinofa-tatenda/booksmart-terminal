# Candlestick specialist: implementation plan

**Revision:** 1 (2026-09-21). Planner: fable-planner. Tree read at `0ed948c6`.

```
STATUS: in progress
LAST UPDATED: CONTRACT, Premises P1-P35, Decisions CS1-CS24, the operator-editable section V1-V7, the strike section R-A and R-B, Steps A1-A8 (all of Package A), Premises P36-P38 and Working notes N1-N29 are on disk; Package B, the records steps, Risks and the OPEN list do not exist yet
TOOLS: Bash runs and returns stdout (side-effect file probe-bash-cs7741 read back by content; `git rev-parse HEAD` non-empty). PowerShell runs and returns stdout (probe-ps-cs9920 read back by content). Re-probe after any empty return.
DECIDED: CS1-CS24 in the Decisions table. The settled design in tasks/candlestick-specialist-2026-09-21.md DECIDED is inherited and not reopened.
OPEN: still to write, in this order: Package B (B1-B8), the session and records steps, Risks and escalation, the OPEN list. All reads and measurements needed for them are done.
```

## CONTRACT

**FROZEN:** YYYY-MM-DD

Deliverables:

1. A pure candle model at `src/booksmart/indicators/candles/model.py`: closed candles for 30m, 1h, 4h and daily built from one-minute bars on the CME trading date, shape as shares of the full range, nine candle states, three flow states, nine cross-timeframe relation states.
2. A per-product survivor table at `src/booksmart/indicators/candles/lookup.py`, one cell per (timeframe, candle state, flow state), which ships EMPTY.
3. A loader and a live reader at `src/booksmart/indicators/candles/reader.py`. The loader is the single path from `public.minute_bars` to candles, and both the live reader and the screen use it.
4. A screen at `scripts/candle_screen.py` that tests at most 54 cells per product on a chronological 70/30 discovery and holdout split, and a results file `tasks/candle-screen-results.md` written by the dispatching session from its output.
5. `candles` as the seventh roster specialist on the same footing as the six: `SPECIALISTS`, `OWN_INPUT`, `OWN_PAYLOAD_KEYS`, `STATE_ENUMS`, `DEFER_STATE`, `classify_candles` in `CLASSIFIERS`, two `_DEFER_LINE` classes, `skills/specialists/candles.md`, one eval scenario with its answer key, and a persisted `specialist_key='candles'` row per cycle.
6. Live wiring: `ContextEngine(candle_reader=...)` fills `context["candles"]`; `main.py` constructs, seeds, repoints and refreshes the reader.
7. One `[CANDLES]` line in `## KEY EVIDENCE`, after the five capped dimension lines and before the conflict lines.
8. The records: a `Dnnn` row in `docs/work-inventory.md`, a `docs/market-dynamics-ledger.md` entry holding the N29 measurements and the screen result, and the `AGENTS.md` indicator-directory count moved from seven to eight.

Checks that decide done (each is pass or fail):

- C1. `PYTHONPATH=src python -m pytest tests/test_candle_model.py tests/test_candle_lookup.py tests/test_candle_reader.py -q` exits 0.
- C2. `PYTHONPATH=src python -m pytest tests/ai/test_mech_candles.py tests/ai/test_mech_candles_evidence.py -q` exits 0.
- C3. `git diff --stat <base>..HEAD -- src/booksmart/ai/specialists/fusion.py src/booksmart/ai/dimension_ledger.py config alembic frontend` prints nothing, where `<base>` is the commit the work started from.
- C4. `tests/ai/test_mech_candles.py::test_a_candles_finding_of_any_bias_leaves_the_fusion_tally_unchanged` passes, and fails when `"candles": "CANDLES"` is added to `fusion._DIM_OF_KEY` (mutation run by the session, then reverted).
- C5. SESSION: `PYTHONPATH=src python -m pytest tests -q` exits 0 and `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`.
- C6. SESSION: `python scripts/vale_changed.py` reports no alert on the files this work changed.
- C7. SESSION: `tasks/candle-screen-results.md` exists and holds one table per product with every tested cell, its discovery n, z, holdout n, holdout z and verdict.
- C8. SESSION, after the deploy: `select count(*) from booksmart_data.staging_specialist_findings where specialist_key = 'candles';` returns more than 0 for each product.

Anti-goals:

- No vote in fusion. `fusion._DIM_OF_KEY`, `_FLOW_LEGS`, `dimension_ledger.DIMENSION_ROWS` and `render_panel_block` are not edited.
- No gate, veto, deny or suppression anywhere on the emission path. Nothing in `signals/` is edited.
- No file under `config/`, no migration, no file under `frontend/`.
- No new key-level candidate. `heatmap_key_levels` is not touched.
- No screen of 4h, daily or session-segment candles, and no cell beyond the 54 per product.
- No change to `BaseFeed` or `BaseOptionsFeed`, and no Rithmic path in Python.
- No second definition of the trading day. The window comes from `_trading_date_window_utc` and nowhere else.
- No `{{token}}` in `skills/specialists/candles.md`.

## Premises

All rows dated 2026-09-21. "arithmetic" under a mechanism label means the claim follows from the named measured row by the formula shown, and the formula is the evidence.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | `public.minute_bars` has the columns timestamp, instrument, exchange, open, high, low, close, volume, bid_volume, ask_volume, num_trades, source, created_at | measured | `select column_name from information_schema.columns where table_schema='public' and table_name='minute_bars'` returned those 13 | 2026-09-21 |
| P2 | Usable front-month depth is 130 trading days for GC, 73 for ES and 71 for NQ, counting a day only when its volume-dominant contract holds at least 900 bars | measured | per-day group over `public.minute_bars` on `(timestamp at time zone 'America/New_York' + interval '6 hours')::date`, max-volume contract per root and day: ES 157 / 73 / 67, GC 143 / 130 / 122, NQ 155 / 71 / 66 (all / >= 900 / >= 1,200) | 2026-09-21 |
| P3 | The stored tape yields 5,905 usable 30m candles for GC, 3,305 for ES and 3,218 for NQ | measured | the query saved as `candle_dist.sql` (front series, day >= 900 bars, candle >= 15 bars) | 2026-09-21 |
| P4 | The sign of `bid_volume - ask_volume` matches the minute bar's direction on 0.7424 of ES bars (n 39,858), 0.7151 of GC (n 44,565) and 0.7429 of NQ (n 45,411) since 2026-08-03 | measured | psql aggregate over bars with `close <> open` and `bid_volume <> ask_volume` | 2026-09-21 |
| P5 | `bid_volume` is the BUY aggressor, so candle delta is `bid_volume - ask_volume` | observed | held on the 3 products measured in P4; the opposite sign would have put all three under 0.30 | 2026-09-21 |
| P6 | `abs(delta)/volume` on 30m candles has p25 0.0172 (ES), 0.0243 (GC), 0.0156 (NQ) and p50 0.0360, 0.0515, 0.0347 | measured | `candle_dist.sql` | 2026-09-21 |
| P7 | A flat-flow threshold of 0.02 labels somewhere between a fifth and a third of 30m candles FLOW_FLAT on each product | observed | 0.02 lies between the three measured p25 values in P6; the exact share at 0.02 was not measured | 2026-09-21 |
| P8 | `body_share` on 30m candles has p25 / p50 / p75 of 0.222 / 0.450 / 0.667 (ES), 0.236 / 0.447 / 0.658 (GC), 0.235 / 0.459 / 0.669 (NQ) | measured | `candle_dist.sql` | 2026-09-21 |
| P9 | A strong-body threshold of 0.60 and a small-body threshold of 0.25 each take roughly a quarter to a third of 30m candles | observed | 0.60 sits under every measured p75 and 0.25 sits over every measured p25 in P8; the exact shares were not measured | 2026-09-21 |
| P10 | A live bar keyed at minute T is written at T+120 s: p50 120.1 s on all three, p99 120.3 s (ES, n 794), 120.5 s (GC, n 880), 121.2 s (NQ, n 794) | measured | `percentile_cont` over `created_at - timestamp` where `source='live'`, last 5 days, under 1 h | 2026-09-21 |
| P11 | A candle ending at E is complete in the table by about E+61 s, so a 150 s settle covers it | mechanism | arithmetic on P10: the last bar is keyed E-60 and lands at E-60+121 | 2026-09-21 |
| P12 | `booksmart_data.staging_specialist_findings` carries no CHECK on `specialist_key`, so a seventh key needs no migration | measured | `select conname, pg_get_constraintdef(oid) from pg_constraint where conrelid = 'booksmart_data.staging_specialist_findings'::regclass` returned one row, `PRIMARY KEY (id)` | 2026-09-21 |
| P13 | Every one of the last 1,200 persisted findings has provider `mech` and model `mech-dimensions-v1`, so the model path is not what production runs today | measured | `select provider, model, count(*) from (... order by id desc limit 1200) x group by 1,2` returned one row, 1200 | 2026-09-21 |
| P14 | Fusion reads findings by key through `_FLOW_LEGS` and `_DIM_OF_KEY` only, and `volume_profile` is already a roster key outside both | mechanism | `src/booksmart/ai/specialists/fusion.py:28-37` | 2026-09-21 |
| P15 | A `candles` finding of any bias cannot change `alignment_score` or `dimensions_aligned` | mechanism | follows from P14; pinned by check C4, because an inference from a file read is not a test | 2026-09-21 |
| P16 | A product template with an unknown section or key raises `TemplateError` | mechanism | `src/booksmart/products/templates.py:289-382` | 2026-09-21 |
| P17 | A skill file holding no `{{` is returned unchanged by the token substitution | mechanism | `src/booksmart/ai/prompt_builder.py:118,312-325` | 2026-09-21 |
| P18 | Nothing under `src/booksmart/ai` enumerates the skills directory, so a new skill file is inert on an image whose roster does not name it | measured | Grep `glob\(\|iterdir\(\|listdir\(` over `src/booksmart/ai` returned no match; the same pattern over `src/booksmart` returns 1 (`products/templates.py`), so the pattern does match when the call exists | 2026-09-21 |
| P19 | The in-memory `BarSeries` holds 960 minutes, which cannot serve a 4h candle series or a daily candle | mechanism | `src/booksmart/main.py:2529`, `src/booksmart/feeds/bars/series.py` | 2026-09-21 |
| P20 | `recent_trading_dates` starts from the ET calendar date of `now`, so after 18:00 ET it returns the closing date unless `now` is shifted by 6 hours | mechanism | `src/booksmart/killzones/scheduler.py:98-119` | 2026-09-21 |
| P21 | All three products declare `MarketHoursSpec(open=time(18, 0), close=time(17, 0))` in America/New_York | mechanism | `src/booksmart/products/gc.py`, `es.py`, `nq.py` | 2026-09-21 |
| P22 | The on-change cache hashes `repr` of the ctx values under `OWN_PAYLOAD_KEYS`, so a payload carrying a wall-clock field would miss the cache every cycle | mechanism | `src/booksmart/ai/specialists/runtime.py:636-658` | 2026-09-21 |
| P23 | `compare_findings` sets `total=len(CLASSIFIERS)`, so a seventh classifier moves two pinned totals from 6 to 7 | mechanism | `src/booksmart/ai/mech_inputs.py:361-390`; `tests/ai/test_mech_directive_wiring.py:911,988` | 2026-09-21 |
| P24 | The cap-at-five evidence test builds its digest from `_EVIDENCE_ORDER` keys only, so a label outside `_EVIDENCE_ORDER` leaves it green | mechanism | `tests/ai/test_mech_evidence.py`, read in full | 2026-09-21 |
| P25 | The dashboard's specialist cards are a fixed list keyed by specialist key, and an unknown key is stored and not rendered | mechanism | `frontend/src/features/intel/specialists/specialistCycle.ts:31-32,300` | 2026-09-21 |
| P26 | `ctx["heatmap_key_levels"]` feeds live stop and target geometry | mechanism | `src/booksmart/signals/construction.py:450,1555`; `src/booksmart/signals/bias_tracker.py:439` | 2026-09-21 |
| P27 | With 27 cells per timeframe spread evenly, a GC 30m discovery cell holds about 153 candles and detects an edge of about 8.1 points at two standard errors; an ES cell holds about 86 and detects about 10.8 | mechanism | arithmetic on P3: `0.7 * n / 27`, then `1 / sqrt(cell_n)` | 2026-09-21 |
| P28 | A 4h cell would hold about 20 candles on GC and a daily cell about 3, both far under the floor of 100 | mechanism | arithmetic on P2: `130 * 6 * 0.7 / 27` and `130 * 0.7 / 27` | 2026-09-21 |
| P29 | Under no edge at all, 162 tests with the two-stage rule yield about 0.37 chance survivors; with a discovery stage alone they yield about 7.4 | mechanism | arithmetic: `162 * 0.0455 * 0.05` and `162 * 0.0455` | 2026-09-21 |
| P30 | Stored depth cannot support an all-time extreme | mechanism | follows from P2: the oldest stored front-month day is under 160 trading days back | 2026-09-21 |
| P31 | No alert rule reads the `specialist.degraded` gauge | measured | Grep `specialist\.degraded` over `src` returned the two set sites, `ai/orchestrator.py:2733,3064`, and no reader; Grep `specialist\.(calls\|degraded\|retry\|cache_hits)` over `src/booksmart/monitoring` returned 0, while `last_tick_age`, a gauge that IS alerted on, returns 7 there | 2026-09-21 |
| P32 | `tests/ai/test_specialist_shadow_lineage.py` asserts no finding count | measured | Grep `len\(.*findings\)\|== 6\|total == ` on that file returned no match; on `tests/ai/test_mech_bias_cycle.py` the same pattern hits `:124,139,196` | 2026-09-21 |
| P33 | Postgres is not reachable from the host in production, so the screen has to run inside the compose network | mechanism | `deploy/docker-compose.caddy.yml:29-33`, `ports: !reset []` on `timescaledb` | 2026-09-21 |
| P34 | A script reaches the bar store with `DATABASE_URL`, `init_postgres(dsn)` and `BarRepository(session_factory=get_pg_session)` | mechanism | `scripts/calibrate_regime_cdf.py:106-117,325` | 2026-09-21 |
| P35 | `_FRESHNESS_META_KEY` is read with `.get`, so a key with no entry is tolerated | mechanism | `src/booksmart/ai/specialists/runtime.py:94-101` | 2026-09-21 |
| P36 | `recent_trading_dates(n)` walks back at most `n + 30` calendar days, so `n = 200` returns about 156 trading dates, not 200 | mechanism | `src/booksmart/killzones/scheduler.py:112-119` (`while len(dates) < n and guard < n + 30`); `230 * 5 / 7 = 164` weekdays less the 2026 holidays | 2026-09-21 |
| P37 | `init_postgres` issues no DDL and logs only the part of the URL after `@`, so the screen is read-only on the database and prints no password | mechanism | `src/booksmart/core/database.py:64-87` | 2026-09-21 |
| P38 | The session-group windows are fixed UTC+2 spans, and on a trading date D each of ASIA, LON and NY lies inside D's 18:00 to 17:00 New York window (on winter time ASIA starts inside the daily break, where no bar exists) | mechanism | `src/booksmart/killzones/scheduler.py:18,49-53`; `historical_levels.py:485-505` | 2026-09-21 |

## Decisions

Local identifiers `CS1` to `CS27`. The `Dnnn` row that records them is allocated in `docs/work-inventory.md` at the moment of the edit and nowhere else (step R1).

| id | decision | why | rejected, and why |
|---|---|---|---|
| CS1 | The specialist key and the ctx key are both `candles`. | The key regex is `[A-Za-z_]+` and the state regex is `[A-Z_]+` (N3), and one name for both keys matches `svi`, `volume_profile`, `large_trades`. | `candlestick` (longer, no gain). Any name with a digit such as `candles_30m` (the regex refuses it). |
| CS2 | `candles` is a roster member that casts no vote in round one. | `volume_profile` already has this exact footing (P14). A vote would change `dimensions_aligned` and so the emission count, which the settled design forbids without a ruling. | A fourth votable dimension. A third flow leg. Both move emissions. |
| CS3 | The code lives in a new package, `src/booksmart/indicators/candles/`, with `model.py`, `lookup.py`, `reader.py`. | A new concern gets its own module. | Growing `historical_levels.py` (it owns key levels, and P26 makes that file a live-geometry surface). |
| CS4 | The survivor table is a Python constant, `lookup.SURVIVORS`, and ships empty. | `config/` is a live mount and the template loader rejects unknown sections (P16), so a template section would crash-loop the deployed image. | A `candles:` section in `config/templates/*.yaml` (P16). A database table (a migration, and nothing needs to write it at run time). |
| CS5 | The live reader reads `public.minute_bars` through `BarRepository.load_front_month_range`. | The in-memory series holds 16 hours (P19). Reading the same root and sources as `HistoricalLevelProvider` is what makes the daily high and low equal the published `dhi` and `dlo`. | The in-memory `BarSeries`. A per-instrument `load_range` (it would disagree with `dhi` and `dlo` near a roll). |
| CS6 | One loader, `load_days`, serves both the live reader and the screen. | The screen then measures exactly the candles production computes. | A SQL screen. The scratch query in N29 buckets on the clock; it cannot express the 3-hour last 4h candle and would be a second candle builder. |
| CS7 | `reader.py` imports `_LEVEL_TAPES`, `_bar_key_bounds`, `_product_root` and `_trading_date_window_utc` from `historical_levels.py` as they are. | One definition of the trading day is a settled requirement. | Renaming them public (touches every call site for no behaviour). Copying them (two day definitions drift). |
| CS8 | Prefactor: `_trading_date_window_utc(d, market_hours=None)`, defaulting to the active product. | The screen runs one process over three roots and must not depend on which product is active. | Setting the active product inside the screen (global state, and the registry is process-wide). |
| CS9 | Thresholds: strong body 0.60, small body 0.25, defended wick 0.50, push-back wick 0.33, close high 0.67, close low 0.33, flat flow 0.02. | Shares of the full range, as the operator's answer fixed. 0.60 and 0.25 bracket the measured quartiles (P8, P9); 0.02 sits at the measured p25 of `abs(delta)/volume` (P6, P7). | TA-Lib's relative-to-prior-10 body tests (N6) as the state rule: the operator fixed shape as shares of the range. The prior-10 idea survives only as the unruled size number. |
| CS10 | Rule order inside `classify_candle`: defended wick first, then small body, then the directional rules. | A long wick with a close at the far end is the most specific shape, and it can carry a small body, so it must be tested before the small-body rule claims it. | Small body first (it would swallow every hammer-shaped candle). |
| CS11 | The specialist's STATE is the relation between the latest closed 4h candle and the latest closed 30m candle. | It is the pair the settled design names, and one pair keeps the enum at nine. | All six timeframe pairs (the enum explodes and no sentence could be reviewed). Daily against 1h (one daily reading per day). |
| CS12 | `BUYERS_PUSHED_BACK` and `SELLERS_PUSHED_BACK` carry no lean. | A candle whose own wick gave back a third of the range does not show a side holding the move. | Counting them with their body direction (it would label a rejected push as a hold). |
| CS13 | Flow state is the sign of the candle's own delta against its direction, with a flat band under 0.02 of volume. Delta is `bid_volume - ask_volume` (P5). | Settled design, plus the measured sign. | `ask_volume - bid_volume` (P4 refutes it). `liquidity_dynamics` as depth (it holds events, not depth). |
| CS14 | Screen outcome: the sign of the next same-timeframe close minus this close, paired only inside one trading date. | Pairing across dates crosses the daily break, the weekend and sometimes a roll, where the resolved contract changes. | Pairing across dates. A fixed-horizon return in points (adds a threshold nobody ruled). |
| CS15 | Only 30m and 1h cells are screened. | A 4h cell would hold about 20 candles and a daily cell about 3 (P28). | Screening all four timeframes (108 cells per product, most of them untestable, and every extra test raises the chance count in P29). |
| CS16 | The extreme flag is a 10-day one: the candle's high at or above the highest high of the prior 10 closed daily candles, and the mirror for the low. | Stored depth cannot support all-time (P30), and 10 matches `hilo_daily_days = 10` (`indicators/liquidity/config.py:68`). | An all-time flag. A flag over whatever depth is stored (its meaning would change with the tape). |
| CS17 | Prior-candle high, low, close and midpoint ride in the payload only. | Registering them as key-level candidates moves live stops and targets (P26). | Feeding them to `heatmap.set_historical_candidates` in round one. |
| CS18 | ASIA, LON and NY session candles are described in the payload and never screened or related. | Settled design. | none |
| CS19 | The reader recomputes once per 30-minute slot, 150 s after the boundary, and keeps no cache of closed days. | P11 gives the settle. A heal can rewrite past bars, and a cache would need an invalidation rule nobody has asked for. | A per-date cache of closed candles. A recompute every 30 s loop tick (12 range reads each time). |
| CS20 | `classify_candles` defers with `candles_stale` when `now` is given and the payload's `as_of_epoch` is more than 7,200 s old, and skips the check when `now is None`. | 7,200 s is the 3,600 s daily break, plus one 1,800 s candle, plus 1,800 s of margin, so a healthy reader never trips it across the break. The `now is None` skip is the file's existing pattern (`mech_dimensions.py:190,730`). | 5,700 s (only 120 s of margin at 18:32 ET). No staleness guard (a dead reader would keep voting a frozen relation forever). |
| CS21 | The `[CANDLES]` evidence line is appended after the capped loop. `candles` is NOT added to `_EVIDENCE_ORDER`. | Inside `_EVIDENCE_ORDER` it would compete for the five slots and could push out a voting dimension's line (P24). | Adding it to `_EVIDENCE_ORDER`. Raising the cap to six. |
| CS22 | A survivor sets the finding's `bias` to its direction; with no survivor, or with survivors that disagree, the bias is NEUTRAL. | "Only a state that passes the screen may change a call." Nothing reads this bias in round one (P15), so it is recorded and inert until the operator rules on Package C. | A bias from the candle's own direction (an unscreened state would then lean). |
| CS23 | No `CROSS_INPUT_SPEC`, `_FRESHNESS_META_KEY` or `CRUX` entry for `candles`. | All three are read tolerantly (P35, N7, N8), and a candle read needs no other specialist's input in round one. | Cross inputs from flow specialists (that is the join's job, and it is mechanical). |
| CS24 | No dashboard card in this work. | The card list is fixed and ignores an unknown key (P25), so nothing breaks; a card is a UI design, which is the operator's. | A seventh card now. |
| CS25 | The nine relation sentences of V4 are written twice in code: in `mech_dimensions._CANDLES_LINE` (the mech finding's `one_line`) and in `mech_directive._EVIDENCE_SENTENCE[("candles", state)]` (the digest line). Step B4 pins the two equal through the seam. | This is how the six already work: `mech_directive` owns its sentence table and imports only the contract. The pin makes drift a red test instead of a silent difference. | One shared constant in `indicators/candles/model.py` (it puts brief wording inside an indicator package, makes `mech_directive` import an indicator, and changes Package A's pinned test counts). Reading `finding.one_line` in the digest (the digest renders every line from the finding's typed fields and never from `one_line`, by the M3 comment at `mech_directive.py:1084-1086`, so a model-path finding whose `ONE_LINE` did not parse still gets its line). |
| CS26 | The reader's refresh rides the existing `session_monitor` loop in `main.py`, inside its own try/except, and no new task is created. | That loop already ticks every 30 s and already hosts the one other DB-backed level recompute in the same shape. `refresh` returns after one integer comparison on every tick inside a settled slot, so the 30 s cadence costs nothing. | A dedicated asyncio task (one more lifecycle to start and cancel, for no gain). A scheduler job (the scheduler owns briefs, and a cron edge at :00 and :30 would land before the 150 s settle). |
| CS27 | `ContextEngine` sets `context["candles"]` whenever a reader is injected, even when the payload is `{}`. | An empty payload is already the no-input case on both paths: `classify_candles` returns `None` and the panel fills a typed DEFER, and `_own_input_present` is false on the model path. No second guard is needed. | Omitting the key when the payload is empty (a second rule for the same fact). |

## OPERATOR-EDITABLE: vocabulary and every rendered sentence

Everything in this section is text a human reads or a name the operator may want to change. The operator edits it HERE, before the CONTRACT is dated; the Steps copy from here verbatim. Every string is ASCII, every sentence ends with a full stop, and no string holds a brace.

### V1. Candle states (one per closed candle, payload only)

Shares are of the full range `high - low`. `close_location` is `(close - low) / range`, so 1.00 is a close on the high.

| state | rule, tested in this order | reads as |
|---|---|---|
| `NO_CONTROL` | range is zero, or the rules below reach it | neither side held the candle |
| `BUYERS_DEFENDED_LOW` | lower wick >= 0.50 and close location >= 0.67 | sold down hard, bought back, closed near the high |
| `SELLERS_DEFENDED_HIGH` | upper wick >= 0.50 and close location <= 0.33 | bid up hard, sold back, closed near the low |
| `NO_CONTROL` | body <= 0.25, or close equals open | small body, no side held it |
| `BUYERS_IN_CONTROL` | up candle, body >= 0.60 and close location >= 0.67 | strong up body that closed near its high |
| `BUYERS_PUSHED_BACK` | up candle, upper wick >= 0.33 | closed up but gave back a third or more from the high |
| `BUYERS_LEAN` | any other up candle | closed up without a strong body |
| `SELLERS_IN_CONTROL` | down candle, body >= 0.60 and close location <= 0.33 | strong down body that closed near its low |
| `SELLERS_PUSHED_BACK` | down candle, lower wick >= 0.33 | closed down but recovered a third or more from the low |
| `SELLERS_LEAN` | any other down candle | closed down without a strong body |

### V2. Flow states (the candle's own delta, `bid_volume - ask_volume`)

| state | rule |
|---|---|
| `FLOW_FLAT` | no shape, or no direction, or volume <= 0, or `abs(delta) / volume < 0.02` |
| `FLOW_WITH` | delta has the candle's direction |
| `FLOW_AGAINST` | delta opposes the candle's direction |

### V3. Lean of a candle state

UP: `BUYERS_IN_CONTROL`, `BUYERS_DEFENDED_LOW`, `BUYERS_LEAN`. DOWN: `SELLERS_IN_CONTROL`, `SELLERS_DEFENDED_HIGH`, `SELLERS_LEAN`. NONE: `NO_CONTROL`, `BUYERS_PUSHED_BACK`, `SELLERS_PUSHED_BACK`.

### V4. Relation states: the specialist's STATE enum, with the one sentence each renders

The relation is (lean of the latest closed 4h candle, lean of the latest closed 30m candle). The sentence is used twice, unchanged: as the mech finding's `one_line` and as the `[CANDLES]` KEY EVIDENCE line.

| 4h lean | 30m lean | STATE | sentence |
|---|---|---|---|
| UP | UP | `BUYERS_HOLD_BOTH` | The last closed 4h candle and the last closed 30m candle both closed with buyers holding the move. |
| DOWN | DOWN | `SELLERS_HOLD_BOTH` | The last closed 4h candle and the last closed 30m candle both closed with sellers holding the move. |
| UP | DOWN | `CORRECTION_AGAINST_BUYERS` | The last closed 4h candle closed with buyers holding it and the last closed 30m candle closed against it, which reads as a correction inside a buyers' move. |
| DOWN | UP | `CORRECTION_AGAINST_SELLERS` | The last closed 4h candle closed with sellers holding it and the last closed 30m candle closed against it, which reads as a correction inside a sellers' move. |
| UP | NONE | `PAUSE_UNDER_BUYERS` | The last closed 4h candle closed with buyers holding it and the last closed 30m candle closed with neither side holding it. |
| DOWN | NONE | `PAUSE_UNDER_SELLERS` | The last closed 4h candle closed with sellers holding it and the last closed 30m candle closed with neither side holding it. |
| NONE | UP | `BUYERS_STEPPING_IN` | The last closed 4h candle closed with neither side holding it and the last closed 30m candle closed with buyers holding it. |
| NONE | DOWN | `SELLERS_STEPPING_IN` | The last closed 4h candle closed with neither side holding it and the last closed 30m candle closed with sellers holding it. |
| NONE | NONE | `NO_CONTROL` | Neither the last closed 4h candle nor the last closed 30m candle closed with a side holding the move. |

`DEFER_STATE["candles"]` is `NO_CONTROL`. The evidence label is `CANDLES`.

### V5. DEFER lines (added to `_DEFER_LINE`)

| failure class | sentence |
|---|---|
| `candles_stale` | The candle read is older than two hours, so it is not used this cycle. |
| `candles_incomplete` | The candle read is missing a closed 4h or 30m candle, so it names no relation this cycle. |

### V6. The skill file, `skills/specialists/candles.md`, complete text

```markdown
You are the CANDLES specialist on the BookSmart panel. You read CLOSED candles on
four timeframes (30m, 1h, 4h, daily) and you say which side held each one, and how
the short timeframe sits inside the long one.

WHAT YOU ARE IN THE BOOKSMART MODEL
A candle DESCRIBES how price moved. It does not measure pressure. Pressure comes
from order flow, and the flow dimensions own it. You never call absorption, profit
taking or entry liquidity off a candle, because a candle cannot show them. You
confirm, you deny, or you add information. You cast no vote in fusion.

Every candle you are given is closed. A reading lives until the next candle of its
timeframe closes. The day is the CME trading date, 18:00 to 17:00 New York, so the
daily high and low are the published day high and day low, and the last 4h candle
of a day is three hours long.

WHAT YOUR PAYLOAD HOLDS
timeframes: one entry per timeframe (30m, 1h, 4h, daily) for its latest closed
candle, holding
  state            the candle state, from the list below
  flow             FLOW_WITH, FLOW_AGAINST or FLOW_FLAT: the candle's own
                   buy-minus-sell volume against its direction
  body_share, upper_wick_share, lower_wick_share
                   each as a share of the full range, so the three sum to 1.00
  close_location   0.00 is a close on the low, 1.00 is a close on the high
  size_ratio       this range over the mean range of the prior 10 candles of the
                   same timeframe; null when fewer than 10 exist
  range_per_delta  range in points per contract of net aggressive volume; a
                   description of how far price moved per unit of flow, not depth
  prior_high, prior_low, prior_close, prior_mid
                   the previous candle of the same timeframe
  at_10d_high, at_10d_low
                   true when the candle traded at or through the highest high, or
                   the lowest low, of the prior 10 closed daily candles
sessions: the latest closed ASIA, LON and NY session candle, same fields.
relation: the code's own name for how the 4h candle and the 30m candle sit together.
survivors: the (timeframe, state, flow) cells that passed the screen for this
product, each with a direction. It is usually empty.
as_of_epoch: the close of the latest 30m candle.

CANDLE STATES
BUYERS_IN_CONTROL      strong up body that closed near its high
BUYERS_LEAN            closed up without a strong body
BUYERS_PUSHED_BACK     closed up but gave back a third or more from the high
BUYERS_DEFENDED_LOW    sold down hard, bought back, closed near the high
SELLERS_IN_CONTROL     strong down body that closed near its low
SELLERS_LEAN           closed down without a strong body
SELLERS_PUSHED_BACK    closed down but recovered a third or more from the low
SELLERS_DEFENDED_HIGH  bid up hard, sold back, closed near the low
NO_CONTROL             small body or no range; neither side held it

YOUR STATE: HOW THE 30m CANDLE SITS INSIDE THE 4h CANDLE
BUYERS_HOLD_BOTH            both closed with buyers holding the move
SELLERS_HOLD_BOTH           both closed with sellers holding the move
CORRECTION_AGAINST_BUYERS   4h held by buyers, 30m closed against it
CORRECTION_AGAINST_SELLERS  4h held by sellers, 30m closed against it
PAUSE_UNDER_BUYERS          4h held by buyers, 30m held by neither side
PAUSE_UNDER_SELLERS         4h held by sellers, 30m held by neither side
BUYERS_STEPPING_IN          4h held by neither side, 30m held by buyers
SELLERS_STEPPING_IN         4h held by neither side, 30m held by sellers
NO_CONTROL                  neither candle shows a side holding the move

DOCTRINE
1. A strong 4h candle with an opposing 30m candle is a correction inside a
   continuation until the 4h timeframe itself closes against the move. Do not call
   it a reversal from the 30m candle alone.
2. CURRENT_BIAS is NEUTRAL unless survivors is non-empty and every survivor points
   the same way. A candle state that has not passed the screen describes; it does
   not lean. When survivors disagree, stay NEUTRAL and say so.
3. Flow against a candle (FLOW_AGAINST) is worth naming. It is not a call on its
   own. Say what it is: price closed one way while net aggressive volume went the
   other way.
4. Size matters to the description. A state on a candle with size_ratio under 0.50
   is a quiet candle, so say so. Do not upgrade it.
5. The at_10d_high and at_10d_low flags and the prior-candle levels are location.
   Name them when the latest candle closed at or through one.
6. If a timeframe is missing from the payload, say it is missing. Never infer a
   candle you were not given.

HOW YOU SPEAK
Plainly, in the order long timeframe to short: what the daily and the 4h candle
did, then what the 1h and the 30m candle did inside them, with the real shares.
You would rather say "the candles show no side in control" than force a read.

---

## OUTPUT CONTRACT (emit exactly this, nothing before it)

SPECIALIST: candles
=== READ ===
CURRENT_BIAS: <LONG | SHORT | NEUTRAL>
STATE: <BUYERS_HOLD_BOTH | SELLERS_HOLD_BOTH | CORRECTION_AGAINST_BUYERS | CORRECTION_AGAINST_SELLERS | PAUSE_UNDER_BUYERS | PAUSE_UNDER_SELLERS | BUYERS_STEPPING_IN | SELLERS_STEPPING_IN | NO_CONTROL>
TRAJECTORY: <STRENGTHENING | FADING | REVERSED | STABLE | CHOPPY>
CONFIDENCE: <0.00-1.00>
PRIMARY_LEVEL: <the prior 4h candle's high or low that the latest 30m candle closed nearest to, as a number; null if none is near>
PRIMARY_LEVEL_ROLE: <SUPPORT | RESISTANCE | null - SUPPORT if it sits below price, RESISTANCE if above; null when PRIMARY_LEVEL is null>
ONE_LINE: <one sentence - how the 30m candle sits inside the 4h candle right now>
=== REPORT ===
<3-6 sentences: what each timeframe's latest closed candle did, long to short, with
its body share, wick shares and close location; whether its own flow went with it
or against it; and what the relation between the 4h and the 30m candle means>
KEY_TRANSITIONS:
- <time>: <what changed and why it matters>
```

### V7. The eval scenario, `candles_correction`

States string: `CANDLES_STATES = "BUYERS_HOLD_BOTH | SELLERS_HOLD_BOTH | CORRECTION_AGAINST_BUYERS | CORRECTION_AGAINST_SELLERS | PAUSE_UNDER_BUYERS | PAUSE_UNDER_SELLERS | BUYERS_STEPPING_IN | SELLERS_STEPPING_IN | NO_CONTROL"`.

The six readings and the answer key are given verbatim in step B3, part 6. The story they tell: the daily and the 4h candles close with buyers in control all session; the 30m candles go from buyers holding, to a pause, to two closes against the move on small size and flat flow. The expected call is `NEUTRAL / CORRECTION_AGAINST_BUYERS / STABLE`. The trap is calling SHORT, or REVERSED, off the 30m candles alone.

## FOR THE OPERATOR TO STRIKE: two recommendations that are mine and are not ruled

Both are built into the Steps below. Striking one removes the lines named here and nothing else.

**R-A. One size number.** `size_ratio` is the candle's range over the mean range of the prior 10 closed candles of the same timeframe, and `null` when fewer than 10 exist. It rides in the payload and the skill text only. It is in no state rule and in no screen cell. Ten is TA-Lib's default averaging period (N6). To strike it: delete `size_ratio` and `SIZE_LOOKBACK` from `model.py` (step A3), the `size_ratio` key from `_candle_dict` (step A5), the `size_ratio` lines from V6, the two `test_size_ratio_*` tests (step A2) and the `size_ratio` assert in `test_refresh_publishes_the_latest_closed_candles` (step A4).

**R-B. A hard cap on screened cells, plus a holdout.** The cap is **54 cells per product, 162 in all**: 2 timeframes (30m, 1h) x 9 candle states x 3 flow states. The rule has two stages. Stage one, on the first 70% of trading dates: the cell holds at least 100 outcomes and `abs(z) >= 2.0`. Stage two, on the last 30%: the cell holds at least 30 outcomes and its z, signed in the discovery direction, is `>= 1.645`. The arithmetic: under no edge at all, a cell passes stage one with probability 0.0455 and stage two with probability 0.05, so 162 cells yield `162 * 0.0455 * 0.05 = 0.37` chance survivors. With stage one alone they would yield `162 * 0.0455 = 7.4`, which is the pattern of last month's screen (23 past two standard errors against about 28 expected by chance). Adding a timeframe, a state or a product to the screen needs a new ruling, because every added cell raises the chance count. What this costs: power. A GC 30m cell of about 153 discovery candles detects an edge of about 8 points, and its holdout of about 66 needs about 10 points to pass (`1.645 * 0.5 / sqrt(66)`), so the honest expectation is few survivors or none. To strike the cap or the holdout: the screen in steps A6 and A7 has no single-stage mode, so striking either is a plan revision of those two steps, and it comes back to the planner rather than being edited in place.

## Steps

Rules that bind every IMPLEMENTER step:

- Work only in the task's worktree. All paths are relative to its root. Copy code blocks exactly; do not rename, reorder, "improve" or add comments.
- Every command you run must finish in under 30 s. Run ONLY the file-scoped commands written in the step. Never run the whole test suite, `npx`, `npm`, `docker` or a deploy; those are SESSION steps.
- Python commands need `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH="src"` first).
- If ruff reports `I001` on a file you wrote, run `python -m ruff check --no-cache --select I --fix <that file>` and re-run the check. Any other ruff finding: stop and report it; do not restructure the code.
- Commit form, always path-scoped: write the message to `cs-msg.txt` in the worktree root, then `git add -- <paths>` and `git commit --only -F cs-msg.txt -- <paths>`, then delete `cs-msg.txt`. Never `git add .`, never `git stash`, never `--no-verify`. No attribution line of any kind in a message.
- If a step's verify output differs from what is written, STOP and report the output. Do not edit a test's `assert` to make it pass.
- No emoji in any file. No comment block over 3 lines, no docstring over 15 lines.

Deploy-ordering note that covers the whole plan: the only file this work puts on a live bind mount is `skills/specialists/candles.md` (step B1). It holds no `{{` token (P17) and no deployed code enumerates the directory (P18), so it is inert until an image whose roster names `candles` starts. Nothing under `config/` is touched. Everything else ships only with an image rebuild, which is step S3.

### Package A: the model and the screen. No contact with the live path.

**A1. PREFACTOR, IMPLEMENTER. Let the day window take market hours.** Touches no test file.

File `src/booksmart/indicators/liquidity/historical_levels.py`. Three exact replacements.

Find:
```python
if TYPE_CHECKING:
    from ...feeds.bars.repository import BarRepository
    from .config import HeatmapConfig
```
Replace with:
```python
if TYPE_CHECKING:
    from ...feeds.bars.repository import BarRepository
    from ...products.base import MarketHoursSpec
    from .config import HeatmapConfig
```
Find:
```python
def _trading_date_window_utc(d: date) -> tuple[datetime, datetime]:
```
Replace with:
```python
def _trading_date_window_utc(
    d: date, market_hours: MarketHoursSpec | None = None
) -> tuple[datetime, datetime]:
```
Find:
```python
    mh = get_active_product().market_hours
    open_et = datetime.combine(
```
Replace with:
```python
    mh = market_hours or get_active_product().market_hours
    open_et = datetime.combine(
```
-> verify: `PYTHONPATH=src python -m pytest tests/test_historical_levels.py -q` exits 0 with the same pass count as before the edit (run it once before editing and note the count), and `python -m ruff check --no-cache src/booksmart/indicators/liquidity/historical_levels.py` prints `All checks passed!`. `git diff --stat` names this one file.
Commit message:
```
refactor(hilo): let the day window take market hours

The candle screen runs one process over three product roots, so it
cannot read the trading-day window off the active product. The new
argument defaults to the active product, so every caller behaves as
before.
```

**A2. RED, IMPLEMENTER. Pin the candle model and the survivor lookup.** Create two test files.

`tests/test_candle_model.py`:
```python
"""Closed-candle model: aggregation, shape, state, flow and relation."""

from __future__ import annotations

import pytest

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.indicators.candles.model import (
    Candle,
    aggregate,
    build_candles,
    build_day,
    classify_candle,
    flow_state,
    lean_of,
    range_per_delta,
    relate,
    shape_of,
    size_ratio,
)


def _candle(o, hi, lo, c, *, volume=1000, delta=0):
    return Candle(
        timeframe="30m",
        start_epoch=0,
        end_epoch=1800,
        open=o,
        high=hi,
        low=lo,
        close=c,
        volume=volume,
        delta=delta,
        bar_count=30,
    )


def _bar(epoch, o, hi, lo, c, *, volume=10, bid=5, ask=5):
    return Bar(
        epoch=epoch,
        open=o,
        high=hi,
        low=lo,
        close=c,
        volume=volume,
        bid_volume=bid,
        ask_volume=ask,
        num_trades=1,
        source=SOURCE_LIVE,
    )


def _minute_bars(minutes):
    return [_bar(i * 60, 100 + i, 101 + i, 100 + i, 101 + i) for i in range(minutes)]


@pytest.mark.parametrize(
    ("ohlc", "expected"),
    [
        ((100, 110, 99, 109), "BUYERS_IN_CONTROL"),
        ((109, 110, 99, 100), "SELLERS_IN_CONTROL"),
        ((108, 110, 100, 109), "BUYERS_DEFENDED_LOW"),
        ((102, 110, 100, 101), "SELLERS_DEFENDED_HIGH"),
        ((105, 110, 100, 106), "NO_CONTROL"),
        ((100, 110, 100, 106), "BUYERS_PUSHED_BACK"),
        ((110, 110, 100, 104), "SELLERS_PUSHED_BACK"),
        ((102, 110, 100, 107), "BUYERS_LEAN"),
        ((108, 110, 100, 103), "SELLERS_LEAN"),
    ],
)
def test_candle_state_by_shape(ohlc, expected):
    state = classify_candle(shape_of(_candle(*ohlc)))
    assert state == expected, f"{ohlc}: expected {expected}, got {state}"


@pytest.mark.parametrize(
    ("ohlc", "expected"),
    [
        ((101, 105, 100, 104), "BUYERS_IN_CONTROL"),  # body share exactly 0.60
        ((101, 104, 100, 102), "NO_CONTROL"),  # body share exactly 0.25
        ((105, 110, 100, 108), "BUYERS_DEFENDED_LOW"),  # lower wick exactly 0.50
        ((110, 200, 100, 167), "BUYERS_PUSHED_BACK"),  # upper wick exactly 0.33
        ((100, 200, 100, 167), "BUYERS_IN_CONTROL"),  # close location exactly 0.67
    ],
)
def test_candle_state_on_each_threshold(ohlc, expected):
    state = classify_candle(shape_of(_candle(*ohlc)))
    assert state == expected, f"{ohlc}: expected {expected} on the boundary, got {state}"


def test_a_zero_range_candle_has_no_shape_and_no_control():
    flat = _candle(100, 100, 100, 100)
    assert shape_of(flat) is None
    assert classify_candle(None) == "NO_CONTROL"
    assert flow_state(flat, None) == "FLOW_FLAT"


def test_shape_shares_sum_to_one():
    shape = shape_of(_candle(102, 110, 100, 107))
    total = shape.body_share + shape.upper_wick_share + shape.lower_wick_share
    assert total == pytest.approx(1.0, abs=1e-9)
    assert shape.close_location == pytest.approx(0.7, abs=1e-9)
    assert shape.direction == 1


@pytest.mark.parametrize(
    ("ohlc", "volume", "delta", "expected"),
    [
        ((100, 110, 99, 109), 1000, 50, "FLOW_WITH"),
        ((100, 110, 99, 109), 1000, -50, "FLOW_AGAINST"),
        ((109, 110, 99, 100), 1000, -50, "FLOW_WITH"),
        ((109, 110, 99, 100), 1000, 50, "FLOW_AGAINST"),
        ((100, 110, 99, 109), 1000, 10, "FLOW_FLAT"),
        ((100, 110, 99, 109), 100, 2, "FLOW_WITH"),  # share exactly 0.02
        ((100, 110, 99, 109), 0, 0, "FLOW_FLAT"),
    ],
)
def test_flow_state_reads_the_candles_own_delta(ohlc, volume, delta, expected):
    candle = _candle(*ohlc, volume=volume, delta=delta)
    got = flow_state(candle, shape_of(candle))
    assert got == expected, f"delta {delta} of {volume} on {ohlc}: expected {expected}, got {got}"


def test_delta_is_bid_volume_minus_ask_volume():
    bars = [_bar(i * 60, 100, 101, 99, 100, bid=8, ask=3) for i in range(30)]
    candle = aggregate(bars, "30m", 0, 1800)
    assert candle.delta == 150, "bid_volume is the BUY aggressor, so delta is bid minus ask"


def test_aggregate_reads_open_and_close_by_time_not_by_list_order():
    bars = list(reversed(_minute_bars(30)))
    candle = aggregate(bars, "30m", 0, 1800)
    assert (candle.open, candle.close) == (100.0, 130.0)
    assert (candle.high, candle.low) == (130.0, 100.0)
    assert candle.volume == 300
    assert candle.bar_count == 30


def test_aggregate_excludes_the_bar_keyed_on_the_end_edge():
    bars = [*_minute_bars(30), _bar(1800, 999, 999, 999, 999)]
    assert aggregate(bars, "30m", 0, 1800).high == 130.0


def test_aggregate_refuses_a_candle_under_half_covered():
    assert aggregate(_minute_bars(14), "30m", 0, 1800) is None
    assert aggregate(_minute_bars(15), "30m", 0, 1800) is not None
    assert aggregate([], "30m", 0, 1800) is None


def test_a_23_hour_day_ends_in_a_three_hour_4h_candle():
    bars = _minute_bars(23 * 60)
    four = build_candles(bars, "4h", 0, 23 * 3600)
    assert len(four) == 6
    assert (four[-1].start_epoch, four[-1].end_epoch) == (20 * 3600, 23 * 3600)
    assert len(build_candles(bars, "30m", 0, 23 * 3600)) == 46
    assert len(build_candles(bars, "1h", 0, 23 * 3600)) == 23
    daily = build_candles(bars, "daily", 0, 23 * 3600)
    assert [(c.open, c.close) for c in daily] == [(100.0, 100.0 + 23 * 60)]


def test_build_day_drops_a_candle_that_closes_after_the_cutoff():
    day = build_day(_minute_bars(45), 0, 23 * 3600, 1800)
    assert [c.end_epoch for c in day["30m"]] == [1800]
    assert day["daily"] == []
    uncut = build_day(_minute_bars(45), 0, 23 * 3600, None)
    assert [c.end_epoch for c in uncut["30m"]] == [1800, 3600]


@pytest.mark.parametrize(
    ("state", "lean"),
    [
        ("BUYERS_IN_CONTROL", "UP"),
        ("BUYERS_DEFENDED_LOW", "UP"),
        ("BUYERS_LEAN", "UP"),
        ("SELLERS_IN_CONTROL", "DOWN"),
        ("SELLERS_DEFENDED_HIGH", "DOWN"),
        ("SELLERS_LEAN", "DOWN"),
        ("NO_CONTROL", "NONE"),
        ("BUYERS_PUSHED_BACK", "NONE"),
        ("SELLERS_PUSHED_BACK", "NONE"),
    ],
)
def test_lean_of_each_candle_state(state, lean):
    assert lean_of(state) == lean


@pytest.mark.parametrize(
    ("long_lean", "short_lean", "relation"),
    [
        ("UP", "UP", "BUYERS_HOLD_BOTH"),
        ("DOWN", "DOWN", "SELLERS_HOLD_BOTH"),
        ("UP", "DOWN", "CORRECTION_AGAINST_BUYERS"),
        ("DOWN", "UP", "CORRECTION_AGAINST_SELLERS"),
        ("UP", "NONE", "PAUSE_UNDER_BUYERS"),
        ("DOWN", "NONE", "PAUSE_UNDER_SELLERS"),
        ("NONE", "UP", "BUYERS_STEPPING_IN"),
        ("NONE", "DOWN", "SELLERS_STEPPING_IN"),
        ("NONE", "NONE", "NO_CONTROL"),
    ],
)
def test_relation_names_how_the_short_candle_sits_in_the_long_one(
    long_lean, short_lean, relation
):
    assert relate(long_lean, short_lean) == relation


def test_size_ratio_is_range_over_the_mean_of_the_last_ten():
    prior = [_candle(100, 1100, 100, 600), *[_candle(100, 110, 100, 105)] * 10]
    assert size_ratio(_candle(100, 120, 100, 110), prior) == pytest.approx(2.0, abs=1e-9)


def test_size_ratio_is_none_with_fewer_than_ten_prior_candles():
    assert size_ratio(_candle(100, 120, 100, 110), [_candle(100, 110, 100, 105)] * 9) is None


def test_range_per_delta_is_none_without_net_flow():
    assert range_per_delta(_candle(100, 110, 100, 105, delta=0)) is None
    assert range_per_delta(_candle(100, 110, 100, 105, delta=-50)) == pytest.approx(
        0.2, abs=1e-9
    )
```

`tests/test_candle_lookup.py`:
```python
"""Survivor lookup: one cell per (timeframe, candle state, flow state)."""

from __future__ import annotations

from booksmart.indicators.candles import lookup
from booksmart.indicators.candles.lookup import SURVIVORS, survivor_direction


def test_an_unscreened_cell_has_no_direction():
    assert survivor_direction("GC", "30m", "NOT_A_STATE", "FLOW_WITH") is None
    assert survivor_direction("ZZ", "30m", "BUYERS_IN_CONTROL", "FLOW_WITH") is None


def test_a_listed_cell_returns_its_direction_for_its_product_only(monkeypatch):
    cell = ("30m", "BUYERS_IN_CONTROL", "FLOW_WITH")
    monkeypatch.setitem(lookup.SURVIVORS, "GC", {cell: "LONG"})
    assert survivor_direction("GC", *cell) == "LONG"
    assert survivor_direction("ES", *cell) is None


def test_every_shipped_cell_is_a_screened_timeframe_with_a_direction():
    for root, cells in SURVIVORS.items():
        for (timeframe, _state, _flow), direction in cells.items():
            assert timeframe in ("30m", "1h"), f"{root}: {timeframe} was never screened"
            assert direction in ("LONG", "SHORT"), f"{root}: bad direction {direction!r}"
```
-> verify (the red state): `PYTHONPATH=src python -m pytest tests/test_candle_model.py tests/test_candle_lookup.py -q` exits non-zero, and the output names `ModuleNotFoundError: No module named 'booksmart.indicators.candles'` for both files. `python -m ruff check --no-cache tests/test_candle_model.py tests/test_candle_lookup.py` prints `All checks passed!`.
Commit the two test files alone. Message:
```
test(candles): pin the closed-candle model

Red on purpose: booksmart.indicators.candles does not exist yet. The
arms sit on each threshold so a flipped comparison fails here, and
one arm pins delta as bid volume minus ask volume.
```

**A3. GREEN, IMPLEMENTER. Add the model and the empty survivor table.** Create three files.

`src/booksmart/indicators/candles/__init__.py`:
```python
"""Closed-candle reads on the CME trading date."""
```

`src/booksmart/indicators/candles/model.py`:
```python
"""Closed-candle model: shape, state and flow from one-minute bars."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ...feeds.bars.series import Bar

TIMEFRAMES = ("30m", "1h", "4h", "daily")
STEP_SECONDS = {"30m": 1800, "1h": 3600, "4h": 14400}

STRONG_BODY_SHARE = 0.60
SMALL_BODY_SHARE = 0.25
DEFENDED_WICK_SHARE = 0.50
PUSHBACK_WICK_SHARE = 0.33
CLOSE_HIGH_SHARE = 0.67
CLOSE_LOW_SHARE = 0.33
FLOW_FLAT_SHARE = 0.02
SIZE_LOOKBACK = 10
MIN_COVERAGE = 0.5

_UP = frozenset({"BUYERS_IN_CONTROL", "BUYERS_DEFENDED_LOW", "BUYERS_LEAN"})
_DOWN = frozenset({"SELLERS_IN_CONTROL", "SELLERS_DEFENDED_HIGH", "SELLERS_LEAN"})

_RELATION = {
    ("UP", "UP"): "BUYERS_HOLD_BOTH",
    ("DOWN", "DOWN"): "SELLERS_HOLD_BOTH",
    ("UP", "DOWN"): "CORRECTION_AGAINST_BUYERS",
    ("DOWN", "UP"): "CORRECTION_AGAINST_SELLERS",
    ("UP", "NONE"): "PAUSE_UNDER_BUYERS",
    ("DOWN", "NONE"): "PAUSE_UNDER_SELLERS",
    ("NONE", "UP"): "BUYERS_STEPPING_IN",
    ("NONE", "DOWN"): "SELLERS_STEPPING_IN",
    ("NONE", "NONE"): "NO_CONTROL",
}


@dataclass(frozen=True)
class Candle:
    timeframe: str
    start_epoch: int
    end_epoch: int
    open: float
    high: float
    low: float
    close: float
    volume: int
    delta: int
    bar_count: int


@dataclass(frozen=True)
class CandleShape:
    body_share: float
    upper_wick_share: float
    lower_wick_share: float
    close_location: float
    direction: int


def aggregate(
    bars: Iterable[Bar], timeframe: str, start_epoch: int, end_epoch: int
) -> Candle | None:
    """One candle over bars keyed in [start_epoch, end_epoch), or None if thin."""
    sel = [b for b in bars if start_epoch <= b.epoch < end_epoch]
    expected = (end_epoch - start_epoch) // 60
    if not sel or len(sel) < MIN_COVERAGE * expected:
        return None
    first = min(sel, key=lambda b: b.epoch)
    last = max(sel, key=lambda b: b.epoch)
    return Candle(
        timeframe=timeframe,
        start_epoch=start_epoch,
        end_epoch=end_epoch,
        open=float(first.open),
        high=max(float(b.high) for b in sel),
        low=min(float(b.low) for b in sel),
        close=float(last.close),
        volume=sum(int(b.volume) for b in sel),
        # bid_volume is the BUY aggressor on this tape (D578).
        delta=sum(int(b.bid_volume) - int(b.ask_volume) for b in sel),
        bar_count=len(sel),
    )


def build_candles(
    bars: Iterable[Bar], timeframe: str, start_epoch: int, end_epoch: int
) -> list[Candle]:
    """Candles of one timeframe, anchored on the session open at start_epoch."""
    if timeframe == "daily":
        daily = aggregate(bars, timeframe, start_epoch, end_epoch)
        return [daily] if daily is not None else []
    step = STEP_SECONDS[timeframe]
    buckets: dict[int, list[Bar]] = {}
    for bar in bars:
        if start_epoch <= bar.epoch < end_epoch:
            buckets.setdefault((bar.epoch - start_epoch) // step, []).append(bar)
    candles = []
    for index in sorted(buckets):
        edge = start_epoch + index * step
        candle = aggregate(buckets[index], timeframe, edge, min(edge + step, end_epoch))
        if candle is not None:
            candles.append(candle)
    return candles


def build_day(
    bars: Sequence[Bar], start_epoch: int, end_epoch: int, cutoff_epoch: int | None
) -> dict[str, list[Candle]]:
    """Every timeframe's candles for one trading date, closed by cutoff_epoch."""
    day = {}
    for timeframe in TIMEFRAMES:
        candles = build_candles(bars, timeframe, start_epoch, end_epoch)
        if cutoff_epoch is not None:
            candles = [c for c in candles if c.end_epoch <= cutoff_epoch]
        day[timeframe] = candles
    return day


def shape_of(candle: Candle) -> CandleShape | None:
    """Shares of the full range; None when the candle has no range."""
    full = candle.high - candle.low
    if full <= 0:
        return None
    top = max(candle.open, candle.close)
    bottom = min(candle.open, candle.close)
    direction = 0
    if candle.close > candle.open:
        direction = 1
    elif candle.close < candle.open:
        direction = -1
    return CandleShape(
        body_share=(top - bottom) / full,
        upper_wick_share=(candle.high - top) / full,
        lower_wick_share=(bottom - candle.low) / full,
        close_location=(candle.close - candle.low) / full,
        direction=direction,
    )


def classify_candle(shape: CandleShape | None) -> str:
    """Name which side held the candle. Rule order is load-bearing."""
    if shape is None:
        return "NO_CONTROL"
    if (
        shape.lower_wick_share >= DEFENDED_WICK_SHARE
        and shape.close_location >= CLOSE_HIGH_SHARE
    ):
        return "BUYERS_DEFENDED_LOW"
    if (
        shape.upper_wick_share >= DEFENDED_WICK_SHARE
        and shape.close_location <= CLOSE_LOW_SHARE
    ):
        return "SELLERS_DEFENDED_HIGH"
    if shape.body_share <= SMALL_BODY_SHARE or shape.direction == 0:
        return "NO_CONTROL"
    if shape.direction > 0:
        if shape.body_share >= STRONG_BODY_SHARE and shape.close_location >= CLOSE_HIGH_SHARE:
            return "BUYERS_IN_CONTROL"
        if shape.upper_wick_share >= PUSHBACK_WICK_SHARE:
            return "BUYERS_PUSHED_BACK"
        return "BUYERS_LEAN"
    if shape.body_share >= STRONG_BODY_SHARE and shape.close_location <= CLOSE_LOW_SHARE:
        return "SELLERS_IN_CONTROL"
    if shape.lower_wick_share >= PUSHBACK_WICK_SHARE:
        return "SELLERS_PUSHED_BACK"
    return "SELLERS_LEAN"


def flow_state(candle: Candle, shape: CandleShape | None) -> str:
    """The candle's own delta against its direction."""
    if shape is None or shape.direction == 0 or candle.volume <= 0:
        return "FLOW_FLAT"
    if abs(candle.delta / candle.volume) < FLOW_FLAT_SHARE:
        return "FLOW_FLAT"
    if (candle.delta > 0) == (shape.direction > 0):
        return "FLOW_WITH"
    return "FLOW_AGAINST"


def lean_of(state: str) -> str:
    if state in _UP:
        return "UP"
    if state in _DOWN:
        return "DOWN"
    return "NONE"


def relate(long_lean: str, short_lean: str) -> str:
    """Name how the short candle sits inside the long one."""
    return _RELATION[(long_lean, short_lean)]


def size_ratio(candle: Candle, prior: Sequence[Candle]) -> float | None:
    """Range over the mean range of the last SIZE_LOOKBACK prior candles."""
    if len(prior) < SIZE_LOOKBACK:
        return None
    ranges = [p.high - p.low for p in prior[-SIZE_LOOKBACK:]]
    mean = sum(ranges) / SIZE_LOOKBACK
    if mean <= 0:
        return None
    return (candle.high - candle.low) / mean


def range_per_delta(candle: Candle) -> float | None:
    """Points of range per contract of net aggressive volume."""
    if candle.delta == 0:
        return None
    return (candle.high - candle.low) / abs(candle.delta)
```

`src/booksmart/indicators/candles/lookup.py`:
```python
"""Per-product cells that passed the candle screen. Ships empty."""

from __future__ import annotations

# (timeframe, candle state, flow state) -> "LONG" or "SHORT". Filled only from
# tasks/candle-screen-results.md; an unscreened cell is never added by hand.
SURVIVORS: dict[str, dict[tuple[str, str, str], str]] = {"GC": {}, "ES": {}, "NQ": {}}


def survivor_direction(root: str, timeframe: str, candle_state: str, flow: str) -> str | None:
    return SURVIVORS.get(root, {}).get((timeframe, candle_state, flow))
```
-> verify: `PYTHONPATH=src python -m pytest tests/test_candle_model.py tests/test_candle_lookup.py -q` exits 0 and prints `53 passed` (50 in the model file, 3 in the lookup file). `python -m ruff check --no-cache src/booksmart/indicators/candles tests/test_candle_model.py tests/test_candle_lookup.py` prints `All checks passed!`.
Commit the three source files. Message:
```
feat(candles): add the closed-candle model

Candles are built from one-minute bars on the CME trading date and
anchored on the session open, so the 23-hour day ends in a 3-hour 4h
candle. Shape is shares of the full range. The survivor table ships
empty: no cell has passed a screen yet.
```

**A4. RED, IMPLEMENTER. Pin the loader, the payload and the 30-minute refresh.** Create `tests/test_candle_reader.py`:
```python
"""Candle reader: the one loader, the payload and the 30-minute refresh."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.indicators.candles import lookup
from booksmart.indicators.candles.reader import CandleReader, Day, build_payload, load_days
from booksmart.indicators.liquidity.historical_levels import (
    _bar_key_bounds,
    _trading_date_window_utc,
)

# Wednesday 2026-09-16, New York on daylight time: the trading date opened at
# 22:00 UTC on 09-15 and closes at 21:00 UTC on 09-16.
_OPEN = datetime(2026, 9, 15, 22, 0, tzinfo=timezone.utc)
_NOW = datetime(2026, 9, 16, 14, 10, tzinfo=timezone.utc)
_AS_OF = int(datetime(2026, 9, 16, 14, 0, tzinfo=timezone.utc).timestamp())
_BASE = int(_OPEN.timestamp())


class FakeBarRepository:
    def __init__(self, bars):
        self.bars = bars
        self.calls = []

    async def load_front_month_range(self, root, start_epoch, end_epoch, *, sources):
        self.calls.append((root, start_epoch, end_epoch, tuple(sources)))
        return [b for b in self.bars if start_epoch <= b.epoch <= end_epoch]


class RaisingBarRepository:
    async def load_front_month_range(self, *args, **kwargs):
        raise RuntimeError("db down")


def _rising_bars(minutes):
    return [
        Bar(
            epoch=_BASE + 60 * i,
            open=3000.0 + i,
            high=3001.0 + i,
            low=3000.0 + i,
            close=3001.0 + i,
            volume=10,
            bid_volume=8,
            ask_volume=2,
            num_trades=1,
            source=SOURCE_LIVE,
        )
        for i in range(minutes)
    ]


def _range_day(start, minutes, high, low):
    bars = [
        Bar(
            epoch=start + 60 * i,
            open=100.0,
            high=high,
            low=low,
            close=100.0,
            volume=10,
            bid_volume=5,
            ask_volume=5,
            num_trades=1,
            source=SOURCE_LIVE,
        )
        for i in range(minutes)
    ]
    return Day(date(2026, 1, 1), bars, start, start + 23 * 3600)


def _one_day():
    return [Day(date(2026, 9, 16), _rising_bars(970), _BASE, _BASE + 23 * 3600)]


async def test_refresh_publishes_the_latest_closed_candles():
    reader = CandleReader(FakeBarRepository(_rising_bars(970)), "GCZ6")
    assert await reader.refresh(_NOW) is True
    state = reader.get_state("GCZ6")
    assert state["as_of_epoch"] == _AS_OF
    assert state["relation"] == "BUYERS_HOLD_BOTH"
    cell = state["timeframes"]["30m"]
    assert (cell["state"], cell["flow"]) == ("BUYERS_IN_CONTROL", "FLOW_WITH")
    assert (cell["prior_high"], cell["prior_low"]) == (3930.0, 3900.0)
    assert (cell["prior_close"], cell["prior_mid"]) == (3930.0, 3915.0)
    assert cell["size_ratio"] == 1.0
    assert state["timeframes"]["4h"]["end_epoch"] == _AS_OF
    assert "daily" not in state["timeframes"], "the forming day must not publish a daily candle"
    assert set(state["sessions"]) == {"ASIA", "LON"}, "NY has not closed at 14:10 UTC"
    assert state["survivors"] == []


async def test_refresh_runs_once_per_settled_slot():
    repo = FakeBarRepository(_rising_bars(1100))
    reader = CandleReader(repo, "GCZ6")
    await reader.refresh(_NOW)
    assert len(repo.calls) == 12, "one range read per trading date"
    assert await reader.refresh(_NOW + timedelta(seconds=30)) is False
    assert len(repo.calls) == 12, "the same slot must not re-read the store"
    assert await reader.refresh(_NOW + timedelta(minutes=30)) is True
    assert reader.get_state()["as_of_epoch"] == _AS_OF + 1800


async def test_a_candle_is_not_read_until_its_bars_have_settled():
    reader = CandleReader(FakeBarRepository(_rising_bars(1100)), "GCZ6")
    await reader.refresh(datetime(2026, 9, 16, 14, 2, 29, tzinfo=timezone.utc))
    assert reader.get_state()["as_of_epoch"] == _AS_OF - 1800
    await reader.refresh(datetime(2026, 9, 16, 14, 2, 30, tzinfo=timezone.utc))
    assert reader.get_state()["as_of_epoch"] == _AS_OF


async def test_repoint_clears_the_payload_and_forces_a_recompute():
    reader = CandleReader(FakeBarRepository(_rising_bars(970)), "GCZ6")
    await reader.refresh(_NOW)
    reader.repoint("GCG7")
    assert reader.get_state() == {}
    assert await reader.refresh(_NOW) is True


async def test_a_store_failure_is_swallowed_and_publishes_nothing():
    reader = CandleReader(RaisingBarRepository(), "GCZ6")
    assert await reader.refresh(_NOW) is False
    assert reader.get_state() == {}


async def test_an_empty_read_keeps_the_last_payload_and_retries():
    repo = FakeBarRepository(_rising_bars(970))
    reader = CandleReader(repo, "GCZ6")
    await reader.refresh(_NOW)
    repo.bars = []
    later = _NOW + timedelta(minutes=30)
    assert await reader.refresh(later) is False
    assert reader.get_state()["as_of_epoch"] == _AS_OF
    await reader.refresh(later + timedelta(seconds=30))
    assert len(repo.calls) == 36, "an empty read must not consume the slot"


def test_the_payload_does_not_move_inside_one_slot():
    first = build_payload(_one_day(), _AS_OF + 60, "GC")
    second = build_payload(_one_day(), _AS_OF + 660, "GC")
    assert first == second


def test_a_screened_cell_reaches_the_payload_with_its_direction(monkeypatch):
    cell = ("30m", "BUYERS_IN_CONTROL", "FLOW_WITH")
    monkeypatch.setitem(lookup.SURVIVORS, "GC", {cell: "LONG"})
    survivors = build_payload(_one_day(), _AS_OF + 60, "GC")["survivors"]
    assert survivors == [
        {
            "timeframe": "30m",
            "state": "BUYERS_IN_CONTROL",
            "flow": "FLOW_WITH",
            "direction": "LONG",
        }
    ]
    assert build_payload(_one_day(), _AS_OF + 60, "ES")["survivors"] == []


async def test_the_loader_reads_the_window_the_published_day_levels_use():
    repo = FakeBarRepository([])
    days = await load_days(repo, "GC", _NOW, 3)
    expected = _bar_key_bounds(*_trading_date_window_utc(date(2026, 9, 16)))
    assert repo.calls[0][1:3] == expected
    assert repo.calls[0][3] == ("live", "history")
    assert [d.trading_date for d in days] == [
        date(2026, 9, 16),
        date(2026, 9, 15),
        date(2026, 9, 14),
    ]
    assert (days[0].start_epoch, days[0].end_epoch) == (_BASE, _BASE + 23 * 3600)


async def test_the_evening_session_loads_the_next_trading_date_first():
    evening = datetime(2026, 9, 16, 22, 30, tzinfo=timezone.utc)
    days = await load_days(FakeBarRepository([]), "GC", evening, 1)
    assert days[0].trading_date == date(2026, 9, 17), "18:30 New York belongs to 09-17"


def test_the_ten_day_flag_needs_ten_closed_daily_candles():
    prior = [_range_day(_BASE - k * 86400, 700, 110.0, 90.0) for k in range(1, 11)]
    today = _range_day(_BASE, 60, 110.0, 95.0)
    cell = build_payload([today, *prior], _BASE + 3600, "GC")["timeframes"]["30m"]
    assert (cell["at_10d_high"], cell["at_10d_low"]) == (True, False)
    thin = build_payload([today, *prior[:9]], _BASE + 3600, "GC")["timeframes"]["30m"]
    assert (thin["at_10d_high"], thin["at_10d_low"]) == (None, None)
```
-> verify (the red state): `PYTHONPATH=src python -m pytest tests/test_candle_reader.py -q` exits non-zero with `ModuleNotFoundError: No module named 'booksmart.indicators.candles.reader'`. `python -m ruff check --no-cache tests/test_candle_reader.py` prints `All checks passed!`.
Commit the test file alone. Message:
```
test(candles): pin the loader and the reader

Red on purpose: the reader module does not exist yet. One arm pins
the loader to the window the published day high and low are read
from, and one pins the 150 s settle before a closed candle is read.
```

**A5. GREEN, IMPLEMENTER. Add the loader and the reader.** Create `src/booksmart/indicators/candles/reader.py`:
```python
"""Loader and live reader: closed candles from stored one-minute bars."""

from __future__ import annotations

import asyncio
import logging
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, NamedTuple

from ...killzones.scheduler import recent_trading_dates, session_group_window_utc
from ...products.registry import get_active_product
from ..liquidity.historical_levels import (
    _LEVEL_TAPES,
    _bar_key_bounds,
    _product_root,
    _trading_date_window_utc,
)
from .lookup import survivor_direction
from .model import (
    Candle,
    aggregate,
    build_day,
    classify_candle,
    flow_state,
    lean_of,
    range_per_delta,
    relate,
    shape_of,
    size_ratio,
)

if TYPE_CHECKING:
    from ...feeds.bars.repository import BarRepository
    from ...feeds.bars.series import Bar
    from ...products.base import MarketHoursSpec

logger = logging.getLogger(__name__)

LIVE_TRADING_DATES = 12
SETTLE_SECONDS = 150
SLOT_SECONDS = 1800
EXTREME_LOOKBACK_DAYS = 10

_SESSION_GROUPS = ("ASIA", "LON", "NY")
_SCREENED = ("30m", "1h")


class Day(NamedTuple):
    trading_date: date
    bars: list[Bar]
    start_epoch: int
    end_epoch: int


async def load_days(
    bar_repo: BarRepository,
    root: str,
    now: datetime,
    n_dates: int,
    market_hours: MarketHoursSpec | None = None,
) -> list[Day]:
    """Front-month minute bars per CME trading date, newest date first."""
    mh = market_hours or get_active_product().market_hours
    # The evening session belongs to the trading date it opens, so shift past midnight.
    shift = timedelta(days=1) - timedelta(hours=mh.open.hour, minutes=mh.open.minute)
    days = []
    for trading_date in recent_trading_dates(n_dates, now=now + shift):
        start, end = _trading_date_window_utc(trading_date, mh)
        start_key, end_key = _bar_key_bounds(start, end)
        bars = await bar_repo.load_front_month_range(
            root, start_key, end_key, sources=_LEVEL_TAPES
        )
        days.append(Day(trading_date, bars, start_key, end_key + 60))
    return days


def _rounded(value: float | None, places: int = 4) -> float | None:
    return None if value is None else round(value, places)


def _candle_dict(candle: Candle, prior: list[Candle], dailies: list[Candle]) -> dict:
    shape = shape_of(candle)
    last = prior[-1] if prior else None
    closed = [d for d in dailies if d.end_epoch <= candle.start_epoch]
    closed = closed[-EXTREME_LOOKBACK_DAYS:]
    full = len(closed) == EXTREME_LOOKBACK_DAYS
    return {
        "state": classify_candle(shape),
        "flow": flow_state(candle, shape),
        "start_epoch": candle.start_epoch,
        "end_epoch": candle.end_epoch,
        "open": candle.open,
        "high": candle.high,
        "low": candle.low,
        "close": candle.close,
        "body_share": _rounded(shape.body_share if shape else None),
        "upper_wick_share": _rounded(shape.upper_wick_share if shape else None),
        "lower_wick_share": _rounded(shape.lower_wick_share if shape else None),
        "close_location": _rounded(shape.close_location if shape else None),
        "size_ratio": _rounded(size_ratio(candle, prior)),
        "range_per_delta": _rounded(range_per_delta(candle), 6),
        "prior_high": last.high if last else None,
        "prior_low": last.low if last else None,
        "prior_close": last.close if last else None,
        "prior_mid": (last.high + last.low) / 2 if last else None,
        "at_10d_high": candle.high >= max(d.high for d in closed) if full else None,
        "at_10d_low": candle.low <= min(d.low for d in closed) if full else None,
    }


def _session_candles(days: list[Day], cutoff_epoch: int, dailies: list[Candle]) -> dict:
    sessions = {}
    newest_first = sorted(days, key=lambda d: d.start_epoch, reverse=True)
    for group in _SESSION_GROUPS:
        for day in newest_first:
            start, end = session_group_window_utc(group, day.trading_date)
            end_epoch = int(end.timestamp())
            if end_epoch > cutoff_epoch:
                continue
            candle = aggregate(day.bars, group, int(start.timestamp()), end_epoch)
            if candle is not None:
                sessions[group] = _candle_dict(candle, [], dailies)
                break
    return sessions


def build_payload(days: list[Day], cutoff_epoch: int, root: str) -> dict:
    """The ctx payload for candles closed by cutoff_epoch; {} with no 30m candle."""
    series: dict[str, list[Candle]] = {"30m": [], "1h": [], "4h": [], "daily": []}
    for day in sorted(days, key=lambda d: d.start_epoch):
        built = build_day(day.bars, day.start_epoch, day.end_epoch, cutoff_epoch)
        for timeframe, candles in built.items():
            series[timeframe].extend(candles)
    if not series["30m"]:
        return {}
    timeframes = {
        timeframe: _candle_dict(candles[-1], candles[:-1], series["daily"])
        for timeframe, candles in series.items()
        if candles
    }
    relation = ""
    if "4h" in timeframes:
        relation = relate(
            lean_of(timeframes["4h"]["state"]), lean_of(timeframes["30m"]["state"])
        )
    survivors = []
    for timeframe in _SCREENED:
        cell = timeframes.get(timeframe)
        if cell is None:
            continue
        direction = survivor_direction(root, timeframe, cell["state"], cell["flow"])
        if direction is not None:
            survivors.append(
                {
                    "timeframe": timeframe,
                    "state": cell["state"],
                    "flow": cell["flow"],
                    "direction": direction,
                }
            )
    return {
        "as_of_epoch": series["30m"][-1].end_epoch,
        "relation": relation,
        "timeframes": timeframes,
        "sessions": _session_candles(days, cutoff_epoch, series["daily"]),
        "survivors": survivors,
    }


class CandleReader:
    """Holds the latest candle payload and recomputes it once per settled 30m slot."""

    def __init__(self, bar_repo: BarRepository, instrument: str) -> None:
        self._repo = bar_repo
        self._instrument = instrument
        self._payload: dict = {}
        self._slot: int | None = None

    def get_state(self, instrument: str | None = None) -> dict:
        return self._payload

    def repoint(self, instrument: str) -> None:
        self._instrument = instrument
        self._payload = {}
        self._slot = None

    async def refresh(self, now: datetime) -> bool:
        """Recompute when a new slot has settled. Never raises; True on a new payload."""
        cutoff = int(now.timestamp()) - SETTLE_SECONDS
        slot = cutoff // SLOT_SECONDS
        if slot == self._slot:
            return False
        try:
            root = _product_root(self._instrument)
            days = await load_days(self._repo, root, now, LIVE_TRADING_DATES)
            payload = await asyncio.to_thread(build_payload, days, cutoff, root)
        except Exception:
            logger.warning("candles.refresh_failed", exc_info=True)
            return False
        if not payload:
            return False
        self._payload = payload
        self._slot = slot
        return True
```
Why the payload carries no wall-clock field: the on-change cache hashes the payload (P22), so `as_of_epoch` is the close of the latest 30m candle and nothing in the dict moves inside a slot. Do not add a `computed_at` or a `now` key.

-> verify: `PYTHONPATH=src python -m pytest tests/test_candle_reader.py -q` exits 0 and prints `11 passed`. Then the C1 command, `PYTHONPATH=src python -m pytest tests/test_candle_model.py tests/test_candle_lookup.py tests/test_candle_reader.py -q`, prints `64 passed`. `python -m ruff check --no-cache src/booksmart/indicators/candles tests/test_candle_reader.py` prints `All checks passed!`.
Commit `src/booksmart/indicators/candles/reader.py`. Message:
```
feat(candles): add the loader and the reader

One loader turns stored minute bars into trading-date windows, and
both the live reader and the screen use it, so the screen measures
the candles production computes. The reader recomputes once per
30-minute slot, 150 s after the boundary, and an empty or failed read
keeps the last payload and retries on the next tick.
```

**A6. RED, IMPLEMENTER. Pin the screen arithmetic.** Create `tests/test_candle_screen.py`:
```python
"""Candle screen: outcomes, the z score and the two-stage verdict."""

from __future__ import annotations

import pytest

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from scripts import candle_screen as cs

_CELL = ("30m", "BUYERS_IN_CONTROL", "FLOW_WITH")
_FILLER = ("30m", "NO_CONTROL", "FLOW_FLAT")


def _rows(cell, ups, n):
    return [(*cell, 1)] * ups + [(*cell, 0)] * (n - ups)


def _verdict(discovery, holdout):
    by_cell = {(r["timeframe"], r["state"], r["flow"]): r for r in cs.screen(discovery, holdout)}
    return by_cell[_CELL]


def _bar(minute, price, *, close=None):
    return Bar(
        epoch=60 * minute,
        open=price,
        high=(close if close is not None else price + 1.0),
        low=price,
        close=(close if close is not None else price + 1.0),
        volume=10,
        bid_volume=8,
        ask_volume=2,
        num_trades=1,
        source=SOURCE_LIVE,
    )


def test_z_score_is_the_excess_over_the_baseline_in_standard_errors():
    assert cs.z_score(60, 100, 0.5) == pytest.approx(2.0, abs=1e-9)
    assert cs.z_score(40, 100, 0.5) == pytest.approx(-2.0, abs=1e-9)


def test_the_screen_always_reports_the_fixed_54_cells():
    assert len(cs.screen([], [])) == 54
    assert {r["verdict"] for r in cs.screen([], [])} == {"UNTESTABLE"}


def test_a_cell_that_holds_in_both_splits_survives_long():
    row = _verdict(
        _rows(_CELL, 130, 200) + _rows(_FILLER, 470, 1000),
        _rows(_CELL, 40, 60) + _rows(_FILLER, 140, 300),
    )
    assert (row["verdict"], row["direction"]) == ("SURVIVOR", "LONG"), row


def test_a_cell_that_holds_down_in_both_splits_survives_short():
    row = _verdict(
        _rows(_CELL, 70, 200) + _rows(_FILLER, 530, 1000),
        _rows(_CELL, 20, 60) + _rows(_FILLER, 160, 300),
    )
    assert (row["verdict"], row["direction"]) == ("SURVIVOR", "SHORT"), row


def test_a_cell_that_fades_in_the_holdout_fails():
    row = _verdict(
        _rows(_CELL, 130, 200) + _rows(_FILLER, 470, 1000),
        _rows(_CELL, 31, 60) + _rows(_FILLER, 149, 300),
    )
    assert (row["verdict"], row["direction"]) == ("FAILED_HOLDOUT", None), row


def test_a_holdout_edge_in_the_opposite_direction_fails():
    row = _verdict(
        _rows(_CELL, 130, 200) + _rows(_FILLER, 470, 1000),
        _rows(_CELL, 20, 60) + _rows(_FILLER, 160, 300),
    )
    assert row["verdict"] == "FAILED_HOLDOUT", row


def test_the_discovery_floor_is_100_outcomes():
    thin = _verdict(_rows(_CELL, 80, 99) + _rows(_FILLER, 420, 901), [])
    assert thin["verdict"] == "UNTESTABLE", thin
    enough = _verdict(_rows(_CELL, 80, 100) + _rows(_FILLER, 420, 900), [])
    assert enough["verdict"] == "HOLDOUT_THIN", enough


def test_the_holdout_floor_is_30_outcomes():
    discovery = _rows(_CELL, 130, 200) + _rows(_FILLER, 470, 1000)
    thin = _verdict(discovery, _rows(_CELL, 24, 29) + _rows(_FILLER, 156, 331))
    assert thin["verdict"] == "HOLDOUT_THIN", thin
    enough = _verdict(discovery, _rows(_CELL, 25, 30) + _rows(_FILLER, 155, 330))
    assert enough["verdict"] == "SURVIVOR", enough


def test_a_cell_inside_two_standard_errors_has_no_edge():
    row = _verdict(_rows(_CELL, 105, 200) + _rows(_FILLER, 495, 1000), [])
    assert row["verdict"] == "NO_EDGE", row


def test_the_split_is_chronological_70_30():
    discovery, holdout = cs.split_dates(list(range(10)))
    assert (discovery, holdout) == ([0, 1, 2, 3, 4, 5, 6], [7, 8, 9])


def test_outcomes_pair_each_candle_with_the_next_close():
    bars = [_bar(m, 100.0 + m) for m in range(90)]
    rows = [r for r in cs.day_outcomes(bars, 0, 23 * 3600) if r[0] == "30m"]
    assert rows == [("30m", "BUYERS_IN_CONTROL", "FLOW_WITH", 1)] * 2


def test_outcomes_never_pair_across_a_missing_candle():
    bars = [_bar(m, 100.0 + m) for m in range(90) if not 30 <= m < 60]
    rows = [r for r in cs.day_outcomes(bars, 0, 23 * 3600) if r[0] == "30m"]
    assert rows == [], "candles 0 and 2 are not adjacent, so no outcome may be paired"


def test_an_unchanged_next_close_is_dropped():
    bars = [_bar(m, 100.0, close=100.5) for m in range(60)]
    rows = [r for r in cs.day_outcomes(bars, 0, 23 * 3600) if r[0] == "30m"]
    assert rows == []
```
-> verify (the red state): `PYTHONPATH=src python -m pytest tests/test_candle_screen.py -q` exits non-zero with `ImportError: cannot import name 'candle_screen' from 'scripts'`. `python -m ruff check --no-cache tests/test_candle_screen.py` prints `All checks passed!`.
Commit the test file alone. Message:
```
test(candles): pin the screen arithmetic

Red on purpose: scripts/candle_screen.py does not exist yet. The arms
sit on both sample floors, on a holdout edge that points the wrong
way, and on a gap between candles that must not be paired.
```

**A7. GREEN, IMPLEMENTER. Add the screen script.** Create `scripts/candle_screen.py`:
```python
"""Screen the 54 candle cells per product against the next same-timeframe close.

Needs DATABASE_URL (postgresql+asyncpg://). Postgres is not published to the
host in production, so run it inside the compose network. Prints markdown.
"""

from __future__ import annotations

import argparse
import asyncio
import math
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))

from booksmart.indicators.candles.model import (  # noqa: E402
    build_candles,
    classify_candle,
    flow_state,
    shape_of,
)

SCREENED = ("30m", "1h")
CANDLE_STATES = (
    "BUYERS_IN_CONTROL",
    "BUYERS_LEAN",
    "BUYERS_PUSHED_BACK",
    "BUYERS_DEFENDED_LOW",
    "SELLERS_IN_CONTROL",
    "SELLERS_LEAN",
    "SELLERS_PUSHED_BACK",
    "SELLERS_DEFENDED_HIGH",
    "NO_CONTROL",
)
FLOW_STATES = ("FLOW_WITH", "FLOW_AGAINST", "FLOW_FLAT")
MAX_CELLS = 54
DISCOVERY_SHARE = 0.70
MIN_DISCOVERY_N = 100
MIN_HOLDOUT_N = 30
Z_DISCOVERY = 2.0
Z_HOLDOUT = 1.645
MIN_DAY_BARS = 900


def day_outcomes(bars, start_epoch: int, end_epoch: int) -> list[tuple[str, str, str, int]]:
    """(timeframe, candle state, flow state, 1 if the next close was higher else 0)."""
    rows = []
    for timeframe in SCREENED:
        candles = build_candles(bars, timeframe, start_epoch, end_epoch)
        for this, nxt in zip(candles, candles[1:], strict=False):
            if nxt.start_epoch != this.end_epoch or nxt.close == this.close:
                continue
            shape = shape_of(this)
            up = int(nxt.close > this.close)
            rows.append((timeframe, classify_candle(shape), flow_state(this, shape), up))
    return rows


def z_score(ups: int, n: int, p0: float) -> float:
    return (ups / n - p0) / math.sqrt(p0 * (1 - p0) / n)


def split_dates(dates: list) -> tuple[list, list]:
    """The oldest DISCOVERY_SHARE of the dates, then the rest."""
    k = int(len(dates) * DISCOVERY_SHARE)
    return dates[:k], dates[k:]


def _tally(rows):
    cells: dict[tuple[str, str, str], list[int]] = {}
    base: dict[str, list[int]] = {}
    for timeframe, state, flow, up in rows:
        cell = cells.setdefault((timeframe, state, flow), [0, 0])
        total = base.setdefault(timeframe, [0, 0])
        for counter in (cell, total):
            counter[0] += up
            counter[1] += 1
    return cells, base


def _baseline(base, timeframe: str) -> float:
    ups, n = base.get(timeframe, (0, 0))
    return ups / n if n else 0.0


def screen(discovery_rows, holdout_rows) -> list[dict]:
    """One verdict per fixed cell: discovery on |z| >= 2.0, then a signed holdout z."""
    d_cells, d_base = _tally(discovery_rows)
    h_cells, h_base = _tally(holdout_rows)
    out = []
    for timeframe in SCREENED:
        p0_d = _baseline(d_base, timeframe)
        p0_h = _baseline(h_base, timeframe)
        for state in CANDLE_STATES:
            for flow in FLOW_STATES:
                ups_d, n_d = d_cells.get((timeframe, state, flow), (0, 0))
                ups_h, n_h = h_cells.get((timeframe, state, flow), (0, 0))
                row = {
                    "timeframe": timeframe,
                    "state": state,
                    "flow": flow,
                    "n_discovery": n_d,
                    "ups_discovery": ups_d,
                    "p0_discovery": p0_d,
                    "z_discovery": None,
                    "n_holdout": n_h,
                    "ups_holdout": ups_h,
                    "p0_holdout": p0_h,
                    "z_holdout": None,
                    "verdict": "UNTESTABLE",
                    "direction": None,
                }
                out.append(row)
                if n_d < MIN_DISCOVERY_N or not 0.0 < p0_d < 1.0:
                    continue
                z_d = z_score(ups_d, n_d, p0_d)
                row["z_discovery"] = z_d
                if abs(z_d) < Z_DISCOVERY:
                    row["verdict"] = "NO_EDGE"
                    continue
                if n_h < MIN_HOLDOUT_N or not 0.0 < p0_h < 1.0:
                    row["verdict"] = "HOLDOUT_THIN"
                    continue
                z_h = z_score(ups_h, n_h, p0_h) * (1.0 if z_d > 0 else -1.0)
                row["z_holdout"] = z_h
                if z_h < Z_HOLDOUT:
                    row["verdict"] = "FAILED_HOLDOUT"
                    continue
                row["verdict"] = "SURVIVOR"
                row["direction"] = "LONG" if z_d > 0 else "SHORT"
    if len(out) != MAX_CELLS:
        raise RuntimeError(f"screen built {len(out)} cells, the cap is {MAX_CELLS}")
    return out


def _fmt(value) -> str:
    if value is None:
        return ""
    return f"{value:.3f}" if isinstance(value, float) else str(value)


def _print_product(root: str, days, rows: list[dict]) -> None:
    discovery, holdout = split_dates(days)
    print(f"\n## {root}\n")
    if not days:
        print("no usable trading dates")
        return
    print(
        f"{len(days)} trading dates of at least {MIN_DAY_BARS} bars, "
        f"{days[0].trading_date} to {days[-1].trading_date}; "
        f"discovery {len(discovery)}, holdout {len(holdout)}\n"
    )
    keys = (
        "timeframe", "state", "flow", "n_discovery", "ups_discovery", "p0_discovery",
        "z_discovery", "n_holdout", "ups_holdout", "p0_holdout", "z_holdout", "verdict",
        "direction",
    )
    print("| " + " | ".join(keys) + " |")
    print("|" + "---|" * len(keys))
    for row in rows:
        print("| " + " | ".join(_fmt(row[k]) for k in keys) + " |")
    survivors = [r for r in rows if r["verdict"] == "SURVIVOR"]
    print(f"\nsurvivors: {len(survivors)}")
    for r in survivors:
        print(f'    ("{r["timeframe"]}", "{r["state"]}", "{r["flow"]}"): "{r["direction"]}",')


async def _run(roots: list[str], n_dates: int, dsn: str) -> None:
    from booksmart.core.database import close_postgres, get_pg_session, init_postgres
    from booksmart.feeds.bars.repository import BarRepository
    from booksmart.indicators.candles.reader import load_days
    from booksmart.products.registry import get_product_by_root

    await init_postgres(dsn)
    repo = BarRepository(session_factory=get_pg_session)
    now = datetime.now(timezone.utc)
    try:
        for root in roots:
            market_hours = get_product_by_root(root).market_hours
            loaded = await load_days(repo, root, now, n_dates, market_hours)
            closed = [d for d in loaded if d.end_epoch <= now.timestamp()]
            days = sorted(
                (d for d in closed if len(d.bars) >= MIN_DAY_BARS),
                key=lambda d: d.start_epoch,
            )
            discovery, holdout = split_dates(days)
            rows = screen(
                [r for d in discovery for r in day_outcomes(d.bars, d.start_epoch, d.end_epoch)],
                [r for d in holdout for r in day_outcomes(d.bars, d.start_epoch, d.end_epoch)],
            )
            _print_product(root, days, rows)
    finally:
        await close_postgres()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roots", default="GC,ES,NQ")
    parser.add_argument("--dates", type=int, default=200)
    args = parser.parse_args()
    dsn = os.environ.get("DATABASE_URL", "")
    if not dsn.startswith("postgresql+asyncpg://"):
        print("ERROR: DATABASE_URL missing or not postgresql+asyncpg://")
        return 2
    stamp = f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M}"
    print("# Candle screen results")
    print(f"\nrun {stamp} UTC, cap {MAX_CELLS} cells per product")
    asyncio.run(_run(args.roots.split(","), args.dates, dsn))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
Why `--dates 200`: `recent_trading_dates` stops after `n + 30` calendar days (P36), so 200 walks back 230 calendar days, about 156 trading dates, which covers the 143 stored GC days (P2). A date with no bars costs one cheap query and is then dropped by the 900-bar floor.

-> verify: `PYTHONPATH=src python -m pytest tests/test_candle_screen.py -q` exits 0 and prints `13 passed`. `python -m ruff check --no-cache scripts/candle_screen.py tests/test_candle_screen.py` prints `All checks passed!`. Do NOT run the script itself; it needs the database and belongs to step A8.
Commit `scripts/candle_screen.py`. Message:
```
feat(candles): add the cell screen script

The screen tests a fixed 54 cells per product: two timeframes, nine
candle states, three flow states. A cell must clear two standard
errors on the oldest 70% of trading dates and then hold its direction
at z of 1.645 on the newest 30%, which keeps the chance survivors
across all 162 tests under one.
```

**A8. SESSION. Gate Package A, run the screen, write the results.**

1. Gates, in the worktree: `PYTHONPATH=src python -m pytest tests -q` exits 0; `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`. An unexpected failure here follows the rule in step S2.
2. Mutation at the seam (apply, run the named file, confirm a failure, revert with `git checkout -- <file>` only AFTER the fix is committed; see memory `mutating-an-uncommitted-fix`):
   - `model.py`: `int(b.bid_volume) - int(b.ask_volume)` to `int(b.ask_volume) - int(b.bid_volume)`. Expect `test_delta_is_bid_volume_minus_ask_volume` and the reader's `FLOW_WITH` arm to fail.
   - `reader.py`: `SETTLE_SECONDS = 150` to `0`. Expect `test_a_candle_is_not_read_until_its_bars_have_settled` to fail.
   - `reader.py`: delete the `if not payload: return False` pair. Expect `test_an_empty_read_keeps_the_last_payload_and_retries` to fail.
   - `candle_screen.py`: `z_score(ups_h, n_h, p0_h) * (1.0 if z_d > 0 else -1.0)` to `abs(z_score(ups_h, n_h, p0_h))`. Expect `test_a_holdout_edge_in_the_opposite_direction_fails` to fail.
   - `candle_screen.py`: `nxt.start_epoch != this.end_epoch or` removed. Expect `test_outcomes_never_pair_across_a_missing_candle` to fail.
3. Run the screen from PowerShell (Git Bash rewrites container paths). The route below is NOT tested by the planner; it starts a one-off container on the compose network with the worktree mounted read-only, and it touches no running container. Read the compose file list off the running stack first (`docker inspect booksmart-booksmart-1 --format '{{ index .Config.Labels "com.docker.compose.project.config_files" }}'`) and pass the same `-f` files:
   ```powershell
   $wt = "<absolute worktree path>"
   docker compose --env-file .env.prod -p booksmart -f docker-compose.yml -f deploy/docker-compose.caddy.yml run --rm --no-deps -T -v "${wt}\src:/work/src:ro" -v "${wt}\scripts:/work/scripts:ro" -e PYTHONPATH=/work/src booksmart python /work/scripts/candle_screen.py | Out-File -Encoding utf8 "$wt\tasks\candle-screen-results.md"
   ```
   Never run bare `docker compose config` to find the files. The fallback, if `run` is refused: `docker compose cp` the worktree `src` and `scripts` to `/tmp/cs/` in the running `booksmart` container and `exec -T -e PYTHONPATH=/tmp/cs/src booksmart python /tmp/cs/scripts/candle_screen.py`; a separate process, read-only on the database.
4. Read the healthy case before the result (an absence is not a finding): each product's header line must name a date count near P2 (GC about 130, ES about 73, NQ about 71). A count of 0 means the loader or the route failed, not that the tape is empty. Most ES and NQ cells will read `UNTESTABLE`; P27 predicts it, and it is the honest result of the stored depth.
5. Commit `tasks/candle-screen-results.md` path-scoped. This satisfies C7.
6. `lookup.SURVIVORS` stays EMPTY in this contract whatever the screen finds. Moving a survivor into it is the moment a candle state first may change a call, so it is the operator's decision on the results file, and it is OPEN item O1.

## Working notes

Established so far (each opened this run at `0ed948c6`):

- N1. Six classifiers share the signature `(ctx, ladder=None, now=None) -> Finding | None`; `CLASSIFIERS` dict at `ai/mech_dimensions.py:990-997`; `classify_panel_findings` fills every `CLASSIFIERS` key with a typed DEFER (`:1041-1067`). `_mech_finding` (`:73-105`) requires `bias` and `one_line`. `_defer` (`:108-132`) reads `DEFER_STATE[key]` and `_DEFER_LINE`.
- N2. Roster is `SPECIALISTS` tuple at `ai/specialists/registry.py:29-36`; `OWN_INPUT` (`:242-249`), `OWN_PAYLOAD_KEYS` (`:265-282`), `CROSS_INPUT_SPEC` (`:139-231`), `_MATRIX_ALLOWED_SOURCES` (`:291-304`); `assert_matrix_consistency` requires `set(OWN_PAYLOAD_KEYS) == set(SPECIALISTS)` (`:355`). `load_specialist_prompt(key)` reads `skills/specialists/<key>.md` (`:68-84`).
- N3. `STATE_ENUMS` and `DEFER_STATE` at `ai/specialists/contract.py:96-120`. `_STATE_RE` is `[A-Z_]+` so a state name may carry no digit. `_SPECIALIST_LABEL_RE` is `[A-Za-z_]+` so the key may carry no digit.
- N4. PRECEDENT for a non-voting specialist: `volume_profile` is in `SPECIALISTS` but NOT in `fusion._DIM_OF_KEY` (`ai/specialists/fusion.py:33-37`, A4), so it has a finding, a skill, a persisted row, and no vote. `dimensions_aligned` max is `len(_DIM_OF_KEY)+1 = 4`.
- N5. Operator note framing (read in full): per candle it reads direction, body strength, which side's wick "pushed back", who "closed in control", the prior candle ("after a strong bullish candle"), location ("all time highs", "at lower levels"), and a next-day expectation. Flow words in it ("absorption", "profit taking", "entry liquidity") are NOT readable off a candle per operator answer 3; they belong to the join.
- N6. TA-Lib defaults (research Q10, verified): BodyLong = body > mean body of prior 10; BodyDoji = body < 0.1 x mean range of prior 10; ShadowLong = shadow > own body.
- N7. Model path, `ai/specialists/runtime.py`: `generate_panel` iterates `SPECIALISTS`; a key whose `ctx[OWN_INPUT[key]]` is empty gets a no-call DEFER; the evolution block is rendered from `OWN_PAYLOAD_KEYS[key]`; the system prompt comes from `load_specialist_prompt(key)`; output is parsed by `parse_finding(key, text)` against `STATE_ENUMS[key]`. `_FRESHNESS_META_KEY` (`:94-101`) is read with `.get`, so a key absent from it is tolerated. `SpecialistPanel` documents "all 6 keys".
- N8. `ai/specialists/adapters.py`: `assemble_cross_inputs(key, ctx, ...)` renders `<cross_inputs>` from `CROSS_INPUT_SPEC[key]`; `_own_input_present` is `_nonempty(ctx.get(OWN_INPUT[key]))`; `_consumer_target_levels` is per consumer.
- N9. Mech cycle, `ai/orchestrator.py:2480-2740`: `_build_mech_panel` calls `classify_panel_findings(ctx, ladder, now)` with `ctx` from `self.context.build_context(instrument)`, so the candle payload has to arrive as a ctx key. Findings persist through `_repo.save_staging_specialist_findings(panel, latency_ms, provider, model, instrument)` with provider `mech` and model `mech-dimensions-v1`, then `fuse_panel`, then `save_staging_fusion_panel`.
- N10. `ai/mech_directive.py`: `_EVIDENCE_ORDER`, `_EVIDENCE_LABEL` and `_EVIDENCE_SENTENCE[(key, state)]` enumerate the six keys; `_evidence_sentence` falls back to `_EVIDENCE_SENTENCE[(key, DEFER_STATE[key])]`; `## KEY EVIDENCE` is capped at five dimension lines (`:1086-1093`); `tests/ai/test_mech_evidence.py` pins full enum coverage.
- N11. `ai/mech_inputs.py`: `compare_findings` iterates `mech_dimensions.CLASSIFIERS`, so a seventh classifier moves the parity total from 6 to 7.
- N12. `signals/repository.py:1100-1199` filters `StagingSpecialistFindingModel.specialist_key.in_(SPECIALISTS)`, so a key outside the roster is invisible to the readers.
- N13. `ai/dimension_ledger.py`: `DIMENSION_ROWS` has four rows and `DIMENSION_COUNT = 4`, matched to `_DIM_OF_KEY`. Unchanged while the candle key casts no vote.
- N14. `ai/prompt_builder.py:118` `_TOKEN_RE = re.compile(r"\{\{(\w+)\}\}")`; `_substitute_skill_tokens` (`:312-325`) returns the text unchanged when it holds no `{{`, and raises on an unresolved token. So a skill file with NO token is safe against every image.
- N15. `skills/specialists/volume_profile.md` (114 lines, read in full) is the shape to mirror: persona, "WHAT YOU ARE IN THE BOOKSMART MODEL", lenses, states, doctrine, "HOW YOU SPEAK", then `---` and `## OUTPUT CONTRACT (emit exactly this, nothing before it)` with `SPECIALIST:`, `=== READ ===`, `CURRENT_BIAS:`, `STATE:`, `TRAJECTORY:`, `CONFIDENCE:`, `PRIMARY_LEVEL:`, `PRIMARY_LEVEL_ROLE:`, `ONE_LINE:`, `=== REPORT ===`, `KEY_TRANSITIONS:`.
- N16. `feeds/bars/series.py`: `Bar(epoch, open, high, low, close, volume, bid_volume, ask_volume, num_trades, source)`, frozen, `epoch` is the OPENING edge of the minute. `BarSeries(maxlen=960)` in memory (`main.py:2529`), which is 16 hours, so it cannot serve a 4h or a daily candle. The live reader has to read `public.minute_bars`.
- N17. `feeds/bars/repository.py`: `BarRepository.load_front_month_range(root, start_epoch, end_epoch, *, sources)` returns the volume-resolved front contract's bars, inclusive at both ends, `[]` on error; `sources` is required and an empty one raises `ValueError`.
- N18. `indicators/liquidity/historical_levels.py`: `_LEVEL_TAPES = (SOURCE_LIVE, SOURCE_HISTORY)`; `_bar_key_bounds(start, end)` is `(epoch(start), epoch(end) - 60)`; `_product_root(instrument)`; `_trading_date_window_utc(d)` at `:485-505` reads `get_active_product().market_hours` (open on `d - 1`, close on `d`, both ET). `HistoricalLevelProvider` is the pattern for a DB-backed reader: `candidates()`, `repoint()`, `async refresh()` that never raises.
- N19. `killzones/scheduler.py`: `_SESSION_GROUP_SPANS` (`:49-53`) ASIA (0,0)-(4,40), LON (6,30)-(11,30), NY (13,0)-(21,40) UTC; `recent_trading_dates(n, *, now=None)` (`:98-119`) is newest first and its cursor is the ET CALENDAR date of `now`, so after 18:00 ET the CME trading date needs `now + 6h`.
- N20. `products/templates.py:289-382` raises `TemplateError` on an unknown section or key, and `config/` is a live bind mount. A `candles:` section in `config/templates/*.yaml` would crash-loop every product on the deployed image at its next process start.
- N21. `ai/context_engine.py:79-263`: constructor takes trackers as keyword arguments defaulting to `None`; `build_context` fills one ctx key per tracker (`:143-144` for `volume_profile`). `main.py:3217-3228` constructs it, ending `level_reaction_monitor=level_reaction_monitor,`.
- N22. `main.py`: `bar_repo` at `:2552` (None when bars do not persist); `historical_level_provider` at `:2634-2638`; `_recompute_historical_levels()` at `:2650-2667`; startup seed at `:2684`; `_on_instrument_change` repoints at `:2726-2729`; the session monitor loop runs the recompute inside try/except then `await asyncio.sleep(30)` (`:5937-5947`).
- N23. Test pins that name the count six or the key set (census by grep, 2026-09-21): `tests/ai/test_specialist_registry.py:25-38,59`; `tests/ai/test_specialist_scenarios_coverage.py:33-44`; `tests/ai/test_specialist_contract.py:22-29,59`; `tests/ai/test_mech_bias_cycle.py:100-107,124,139,196,240-243`; `tests/ai/test_mech_directive_wiring.py:911,988`; `tests/test_specialist_scenarios.py:34-42,53,63-77,97,101-105`. Generic over `SPECIALISTS` and so unaffected: `test_specialist_prompts.py`, `test_specialist_assembler.py`, `test_specialist_panel.py`, `test_specialist_shadow_lineage.py`, `test_mech_inputs.py`, `test_mech_directive_cutover.py`. `tests/websocket/test_history_specialists.py` carries its own local key list.
- N24. `scripts/specialist_scenarios.py`: `_contract`, `_prompt(*, display_indicator, tag, states, symbol, session, readings)`, `SCENARIOS` (`:390-412`, 21 entries), `INDICATOR_OF` (`:415-431`), `ANSWER_KEYS`. The roster guard wants one scenario per key.
- N25. `core/booksmart_data_models.py:197-208`: `specialist_key = Column(Text, nullable=False)`. Measured on the live table 2026-09-21: `pg_constraint` for `booksmart_data.staging_specialist_findings` returns one row, the primary key. No CHECK on the key, so no migration.
- N26. `signals/construction.py:450,1555` and `signals/bias_tracker.py:439` read `ctx["heatmap_key_levels"]`, so registering a new key-level candidate moves live stop and target geometry.
- N27. Frontend: `frontend/src/features/intel/specialists/specialistCycle.ts:300` stores any `specialistKey`, and the card list is fixed, so a seventh key is ignored by the UI and not rejected. `docs/work-inventory.md` highest is `**D579**`; `docs/market-dynamics-ledger.md` highest is `## 8.65` (both read 2026-09-21; re-grep at edit time).

- N28. Pins the roster change touches beyond N23 (read 2026-09-21): `tests/ai/test_specialist_panel.py::_full_ctx` (`:119-140`) needs a `"candles"` ctx entry, which is an ARRANGE edit, because `provider.calls == len(SPECIALISTS)` (`:150`, `:160`) counts a call per key with own input. `tests/ai/test_mech_evidence.py` derives `ALL_STATES` from `_EVIDENCE_ORDER`, requires every `_EVIDENCE_SENTENCE` pair to be in `STATE_ENUMS`, and counts the capped lines from `_EVIDENCE_LABEL.values()` over a digest built from `_EVIDENCE_ORDER` findings only, so a `candles` label outside `_EVIDENCE_ORDER` keeps the cap-at-five test green.
- N29. DB measurements, all run 2026-09-21 through PowerShell `docker compose ... exec -T timescaledb psql`:
  - `public.minute_bars` columns: timestamp, instrument, exchange, open, high, low, close, volume, bid_volume, ask_volume, num_trades, source, created_at. `public.alembic_version` is `0047`.
  - Bars and days per (instrument, source): ESU6 history 97,235 / 153 days (2026-02-12 to 2026-09-18), live 20,827 / 20; ESZ6 history 1,367 / 2, live 780 / 1; GCM6 history 76,609 / 66; GCQ6 history 88,870 / 108, live 10,279 / 16; GCZ6 history 36,813 / 33, live 11,086 / 10; NQU6 history 98,051 / 150, live 18,000 / 20; NQZ6 history 1,366 / 2, live 780 / 1.
  - Volume-resolved front-month trading days per root (all / with >= 900 bars / with >= 1,200 bars): ES 157 / 73 / 67; GC 143 / 130 / 122; NQ 155 / 71 / 66. So the usable depth is GC about 130 days and ES and NQ about 72, NOT the 185 and 183 the dispatch brief quotes.
  - Sign of `bid_volume - ask_volume` agrees with the minute bar's direction (since 2026-08-03): ES 0.7424 (n 39,858), GC 0.7151 (n 44,565), NQ 0.7429 (n 45,411). Consistent with D578: `bid_volume` is the buy aggressor.
  - 30m candles on the front series (day >= 900 bars, candle >= 15 bars): ES 3,305; GC 5,905; NQ 3,218. `abs(delta)/volume` p25 / p50 / p75: ES 0.0172 / 0.0360 / 0.0704; GC 0.0243 / 0.0515 / 0.0915; NQ 0.0156 / 0.0347 / 0.0657. Share of candles whose delta sign opposes the body: ES 0.3093, GC 0.3497, NQ 0.2652. `body_share` p25 / p50 / p75: ES 0.222 / 0.450 / 0.667; GC 0.236 / 0.447 / 0.658; NQ 0.235 / 0.459 / 0.669.
  - Live bar write latency, `created_at - timestamp` on `source='live'` over 5 days: ES n 794 p50 120.1 s, p99 120.3 s; GC n 880 p50 120.1 s, p99 120.5 s; NQ n 794 p50 120.1 s, p99 121.2 s. A bar keyed at minute T lands at about T+120 s, so a candle ending at E is complete in the table at about E+61 s.

Ruled out:

- A `candles:` section in the product templates, for N20.
- A live reader on the in-memory `BarSeries`, for N16.
- A vote in fusion for round one, because a fourth dimension changes `dimensions_aligned` and the emission count, which the settled design forbids without a ruling.
- Registering prior-candle levels as key-level candidates in round one, for N26.
