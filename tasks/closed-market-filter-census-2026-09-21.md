STATUS: partial — Section 1 (primitives) and Section 2a (frontend date-range selectors) are
complete, per the coordinator's fallback instruction. Section 2's Options/Signals/Indicators areas
are complete (45 rows). Not covered at all: Frontend beyond Section 2a's selectors, Websocket/history
API beyond what Section 2a's backend-handler writeup already documents, AI/briefs, config durations,
Monitoring, Telegram, and "the rest" (core/feeds/recorder/backfill/products beyond Section 1). See
Section 4 for the itemized breakdown.

Census of every site in booksmart-terminal that computes/compares a span of wall-clock time and
uses it to select, bucket, age, expire, rank or baseline market data or market-derived output. Built
per the operator ruling that every time-span filter must count only open-market time. Read-only
survey; no changes recommended.

Reference: `tasks/options-fixes-b-2026-09-19.md` deliverable B1 (`D-B1a` to `D-B1h`, around line
409-449) is the worked example already planned: a new `src/booksmart/options/trading_dte.py`
helper, business-day counting off `products/cme_holidays.CME_HOLIDAYS_2026`, deletes the duplicate
`calendar_dte`, leaves `snapshot_adapter._calculate_dte` (dead code, not touched), no frontend
change needed since the wire `dte` is what renders.

## Section 1: Primitives already in the codebase

| Name | file:line | Question answered | Weekends | Holidays | Daily break | Products |
|---|---|---|---|---|---|---|
| `MarketHoursSpec.is_open` | `src/booksmart/products/base.py:52` | Is the market open right now (bool)? | Yes (Sat closed, Fri after `close`, Sun before `open`) | Yes, via the `holidays` field (each product wired to `CME_HOLIDAYS_2026`) | Yes, `daily_break` tuple plus arbitrary `extra_breaks` | Per-product: one `MarketHoursSpec` instance built in each of `products/gc.py`, `products/es.py`, `products/nq.py`; the class itself is generic |
| `MarketHoursSpec.get_closure_reason` | `base.py:80` | Why is it closed (holiday/weekend dict), or `None` if open or in a routine break? | Yes | Yes | No — routine breaks return `None` by design (distinguishes "broadcast-worthy" closures from the daily halt) | Same as above |
| `MarketHoursSpec.market_phase` | `base.py:115` | Tristate `"open"` / `"break"` / `"closed"` | Yes (via `get_closure_reason`) | Yes | Yes (returns `"break"`) | Same as above |
| `MarketHoursSpec.break_resumes_at` | `base.py:134` | UTC instant the current break ends | N/A (only meaningful inside a break) | N/A | Yes — reads `daily_break` / `extra_breaks` | Same as above |
| `MarketHoursSpec.open_since` | `base.py:153` | UTC instant of the start of the current open run | Yes | Partially — a holiday breaks the edge-scan (documented limit at `base.py:167-178`, only looks back 1 day) | Yes | Same as above |
| `core.market_hours.is_gc_market_open` / `is_market_open` | `src/booksmart/core/market_hours.py:44,56` | Deprecated shim, GC only, delegates to `GC.market_hours.is_open` | Yes (via GC spec) | Yes (via GC spec) | Yes (via GC spec) | **GC only** — `is_market_open` hardcodes the GC spec even when called generically |
| `core.market_hours.get_closure_reason` | `market_hours.py:73` | Deprecated shim, GC only | Yes | Yes | No (routine break) | GC only |
| `core.market_hours.get_market_status` | `market_hours.py:82` | Monitoring dict: `market_open`, `in_maintenance`, `next_open`, `expect_data` | Yes | Yes (via `is_market_open`) | Yes (`expect_data` folds in `is_maintenance_window`, a *Rithmic platform* maintenance window, not an exchange hours concept) | GC only |
| `core.market_hours.is_maintenance_window` | `market_hours.py:60` | Is now inside a Rithmic-platform maintenance window (weekend + a short daily window)? Not an exchange-hours concept — infra timing | Partial (hardcoded Saturday all-day) | No | Partial (22:00-22:15 UTC daily window, not the real CME break) | Not product-specific; one hardcoded schedule |
| `ContractCalendar._is_business_day` / `_get_us_holidays` | `src/booksmart/core/contract_calendar.py:155,170` | Is a **date** (not instant) a US market business day, for contract expiry/roll/FND math | Yes | Yes — but a **separately computed** US-holiday set (algorithmic: New Year's, MLK, Presidents, Good Friday, Memorial Day, Juneteenth, July 4, Labor Day, Thanksgiving, Christmas), independent of `products.cme_holidays.CME_HOLIDAYS_2026` | N/A (day-level, no intraday break concept) | Generic; used by `GCContractCalendar` and `EquityIndexContractCalendar` (GC, ES, NQ) |
| `EquityIndexOptionSymbology` / `GCOptionSymbology` expiry helpers | `base.py:199-548` | Contract/option expiry **dates**, not spans | N/A | Via `ContractCalendar._is_business_day` (see above) | N/A | GC / ES+NQ respectively |
| `CboeIndexOptionsSpec`-bound `is_poll_window_open` | `src/booksmart/options/feeds/cboe_feed.py:184` | Should the CBOE poller run now (RTH ±15 min when `rth_only`)? | Yes (`now_et.weekday() >= 5` returns False) | **No** — no holiday check at all | N/A (a poll gate, not a break-aware span) | ES/NQ (CBOE arm); NQ has `rth_only=True`, ES has `rth_only=False` per AGENTS.md |
| `scripts/tape_coverage.py::expected_open_minutes` | `scripts/tape_coverage.py:44` | Minutes of exchange-open time inside `[start, end)`, minute-by-minute | Yes (delegates to `MarketHoursSpec.is_open`) | Yes (same) | Yes (same) | GC/ES/NQ, whichever `MarketHoursSpec` is passed in (per `products.registry.get_product`) — read only for its primitive use, per task instructions; it is under `scripts/` |
| `scripts/docker_autoheal.ps1` → `Test-MarketClosed` (`scripts/market_window.ps1:13`) | `scripts/market_window.ps1:13`, called at `scripts/docker_autoheal.ps1:325` | Is the whole week-end window (Fri 21:00Z-Sun 21:00Z) closed, for the host watchdog | Yes (that is its entire job) | **No, explicitly documented as not covered** (`market_window.ps1:39-42`, "the error runs the safe way round: on a holiday this returns false") | No (weekly-scale only; not break-aware) | One uniform window applied to GC+ES+NQ together, approximated off CME's 16:00 CT close, not per-product |
| `killzones/scheduler.py` — `recent_trading_dates` / `_is_trading_date` / `session_group_window_utc` | `src/booksmart/killzones/scheduler.py:98-115` / `:87-95` / `:56-84` | Which of the last N **dates** were CME trading dates (weekday-and-not-holiday), and the UTC session-group span for one date | Yes (`d.weekday() >= 5` excluded, `:93-94`) | Yes, via `CME_HOLIDAYS_2026` (same 2026-only table as `MarketHoursSpec`, imported at `:14`) | N/A (date-level, no intraday break concept) | Generic (ET-session convention, not product-specific); consumed by `indicators/liquidity/historical_levels.py` (census rows **I3**/**I4**) |

Note: `products.cme_holidays.CME_HOLIDAYS_2026` (the table `MarketHoursSpec.holidays` is wired to for GC/ES/NQ) only covers calendar year 2026, per `base.py:34-38`'s own comment.

Not covered in this section: `options/trading_dte.py` (the B1 plan's new helper) does not exist yet on disk (confirmed absent).

## Section 2: Census

### Options (`src/booksmart/options/`)

| id | file:line | identifier | span | unit today | what it selects/ages | consumer | closed period inside window? |
|---|---|---|---|---|---|---|---|
| C1 | `options/engine.py:1050-1059` (also `uoa/detector.py:29-32`, `calendar_dte`) | `OptionsEngine._bucket_dte` | n/a (date diff, "0dte"/"1dte" bucket predicates at `:1090-1091`) | calendar-date diff (`expiration.date() - now.date()`) | Which quotes fall in the 0DTE/1DTE bucket view (`_compute_buckets`, `:1066-1123`) | GEX ladder buckets, hedging-pressure gauges, 0DTE Telegram/context view, and the `dte<=1` volume-vs-OI weight rule (`:79`, `:512`, `:548-551`) | Yes always — this is the exact site `tasks/options-fixes-b-2026-09-19.md` D-B1a/D-B1h already plans to fix (`trading_dte.py`, not yet created on disk) |
| C2 | `options/engine.py:389` | `front_dte=(front - now.date()).days` | n/a (per-call) | calendar days | Selects which prior sessions pool as comparable in `get_front_volume_baseline` (matched on calendar-day front DTE) | Options volume baseline used by the expiration ledger / hedging pressure | Yes always — weekend/holiday sessions pool by calendar DTE, not trading DTE |
| C3 | `options/repository.py:263-303`, `get_front_volume_baseline` | `lookback_days: int = 90` | 90 days | calendar days (`reference_time - timedelta(days=lookback_days)`) | Selects the pool of prior options snapshots eligible as a volume baseline | Options expiration-ledger baseline ratio (`BASELINE_MIN_SESSIONS` gate in `expiration_ledger.py:37`) | Yes always (90-day window always spans multiple weekends) |
| C4 | `options/engine.py:60,1213-1216` | `OptionsEngine.HYDRATE_MAX_AGE = timedelta(hours=24)` | 24 h | calendar hours | Whether a persisted hedging-pressure row is fresh enough to restore on cold start (`_hydrate_hedging_pressure`, or similarly named) | Hedging pressure shown after a restart | Yes for windows over ~1 h across the daily break, and also across weekends — a restart after a weekend gap discards Friday's last-known value even though nothing has traded since |
| C5 | `options/feeds/nats_options_feed.py:76,1190-1208` | `_CHAIN_CACHE_MAX_AGE_DAYS = 7.0` | 7 days | calendar days (`(now - saved_at).total_seconds()/86400`) | Whether a locally cached options-chain JSON file is fresh enough to seed bridge discovery on startup | Bridge discovery seed contracts (GC options) | Yes always (7 calendar days always includes at least one weekend) |
| C6 | `options/engine.py:799-810,1854-1870`; `options/feeds/config.py:326-332`; `options/feeds/cboe_feed.py` (`_spot_stale_seconds`, `:88-103,455-461`) | `spot_stale_seconds = 300.0` | 5 min | calendar seconds | Whether the cached underlying spot is "live" vs "stale" vs "fallback"; a stale/fallback spot cannot seed the strike band | Options chain strike-window centering (GC Rithmic path and ES/NQ CBOE path) | Yes, but only for a check made within ~5 min of the reopen edge — the span itself (5 min) is far shorter than the 1 h daily break so cannot straddle it except right at the boundary |
| C7 | `options/engine.py:1024-1081`; `options/config.py:303,307` | `max_days_to_expiry = 75`, `weekly_max_days_to_expiry = 14` | 75 / 14 days | calendar days (`dte = (exp_date - today).days`) | Which option quotes are admitted into the tracked chain at all (subscription pruning + bridge-side filter payload at `:1262-1263`) | The whole GC options chain — every downstream GEX/UOA/dealer-flow view | Yes always (both windows always span weekends) |
| C8 | `options/uoa/config.py:50-63` (`ShortDatedThresholds.max_dte=2`), `options/uoa/detector.py:503-516` (`check_short_dated_otm`, via `calendar_dte`) | `max_dte` | 2 days | calendar days (`_calculate_dte` → `calendar_dte`) | Whether a UOA trade is classified "short-dated OTM" | UOA alert severity/classification a trader reads | Yes always — same `calendar_dte` helper D-B1d already plans to replace |
| C9 | `options/uoa/detector.py:250-252,284,366`; `options/uoa/summary.py:349-350` | `event.dte` (severity/format bucketing, `<=7`, `<=14`) | 7 / 14 days | calendar days (inherits `calendar_dte`) | Selects the DTE-based urgency phrasing on an emitted UOA event | UOA alert text (Telegram-bound) | Yes always — same root cause as C8 |
| C10 | `options/uoa/adv_fetcher.py:22,116,172-212,329-360,394` | `ADVFetcher.ROLLING_WINDOW_DAYS = 5` | 5 days | calendar days (`date.today() - timedelta(days=ROLLING_WINDOW_DAYS)`) | Which recorded daily-volume/premium rows enter the rolling 5-day ADV baseline | UOA volume-spike severity thresholds (multiplied against ADV) | Yes always — a 5-calendar-day window on a Monday captures only ~3 trading days, understating the true trading-day ADV denominator |
| C11 | `options/uoa/detector.py:28-33,168-173` | `low_medium_cooldown_sec=300`, `high_cooldown_sec=60`, `extreme_cooldown_sec=60` | 1-5 min | calendar seconds (`elapsed >= cooldown`) | Whether a duplicate UOA alert is suppressed | UOA alert delivery rate to Telegram | No — spans (1-5 min) are far shorter than the ~1 h daily break and cannot practically straddle it |
| C12 | `options/expiration_ledger.py:8-11,257-258` | `stale = expiration <= evaluation_date` (`OPEN_INTEREST_WITHHELD_REASON`) | n/a (date compare, not a duration) | calendar date | Whether a block's open interest is withheld as "structurally stale" once at/past expiry | Expiration-ledger `largest.oi_share` and the GEX ladder's per-expiry OI figures | No — this is a date-boundary check (expired or not), not a span that can contain closed time; listed for completeness since it shares the `stale`/`dte` vocabulary |
| C13 | `options/greeks.py:173-187` | `BlackScholesGreeks._time_to_expiry` | n/a (continuous) | calendar-clock delta, annualized by `365.25*24*3600` seconds | Time-to-expiry input to the Black-76/Black-Scholes delta, gamma and IV solve | All computed greeks feeding hedging pressure, dealer flow, GEX | See Section 3 — uncertain whether the ruling is meant to reach continuous-time option-pricing math |

Options count: **13**.

### Signals (`src/booksmart/signals/`)

| id | file:line | identifier | span | unit today | what it selects/ages | consumer | closed period inside window? |
|---|---|---|---|---|---|---|---|
| S1 | `signals/repository.py:222-237` | `load_active_signals(max_age_hours=24)` | 24 h | calendar hours | Which persisted signals are recent enough to rehydrate as ACTIVE on process boot (TARGET_HIT/STOP_HIT lifecycle survival) | `AIOrchestrator.rehydrate_active_signals` | Yes for windows over ~1 h across the daily break, and across weekends — a boot on Monday morning after a Friday-afternoon signal can fall outside 24 wall-clock hours though the market was shut the whole gap |
| S2 | `signals/repository.py:530-539` | `load_active_staging_signals(max_age_hours=24)` | 24 h | calendar hours | Mirror of S1 for the `staging_signals` shadow table | Staging/shadow signal rehydration | Same as S1 |
| S3 | `signals/repository.py:1080-1092` | `summarize_staging_specialist_findings(since, instrument)` | caller-supplied (docstring: "a 24h window") | calendar (caller decides) | Which specialist GO/NO-GO rows are aggregated into the digest | Monitoring specialist-findings digest (see Monitoring section) | Depends on caller's `since`; see M-series rows |
| S4 | `signals/repository.py:1227-1238` | `summarize_mech_directive_diff(since)` | caller-supplied | calendar (caller decides) | Which `staging_mech_directives` rows enter the mech-vs-brain diff summary | Monitoring digest / diagnostics | Depends on caller |
| S5 | `signals/outcomes.py:48-74` | `summarize_signal_events(since=None, until=None)` | 24 h default | calendar hours (`now - timedelta(hours=24)`) | Which signal-lifecycle transition rows are aggregated (`update_type_counts`, mean-time-to-target) | `/signal_stats` Telegram command; hourly digest | Yes, same shape as S1 |
| S6 | `signals/attempts.py:240-268` | `summarize(since=None, until=None)` | 24 h default | calendar hours | Which signal-attempt rows enter the per-outcome/gate-failure histogram | Hourly `signal_attempts_digest`; `/signal_stats` | Yes, same shape as S1 |
| S7 | `signals/attempts.py:338-364` | `list_attempts(since=None, until=None)` | 24 h default | calendar hours | Which raw attempt rows are listed, newest-first | Diagnostic/attempt listing reader | Yes, same shape as S1 |
| S8 | `signals/level_reactions.py:101-120` | `list_level_reactions(since=None)` | 7 days default | calendar days (`timedelta(days=7)`) | Which level-reaction rows are read back for Signal Lab parity | Signal Lab reader | Yes always (7 calendar days spans at least one weekend) |
| S9 | `signals/brief_failures.py:109-138` | `list_brief_failures(since=None, until=None)` | 24 h default | calendar hours | Which `brief_failures` rows are aggregated for the weekly recap | Weekly brief-failure recap | Yes, same shape as S1 |
| S10 | `signals/bias_tracker.py:58-63` | `_LEVEL_REACTION_RECENT_SECONDS = 660.0` | 11 min | calendar seconds | Whether a level-reaction terminal confirmation is still "recent" enough to count toward a BIAS-FLIP | Bias-tracker BIAS-FLIP evaluation feeding trade-plan construction | No — 11 min is shorter than the ~1 h daily break and cannot practically straddle it |
| S11 | `signals/bias_tracker.py:65-67,1064-1081` | `SQUEEZE_WATCH_TTL_MINUTES = 180` | 3 h | calendar minutes | Whether an armed SQUEEZE watch has expired and should auto-disarm | Bias-tracker squeeze-watch exposure shown on `BiasStatus` | Yes for windows over ~1 h across the daily break (3 h comfortably spans it); no across weekends (3 h << the ~2-day gap) |
| S12 | `signals/construction.py:150,153-154` | `event_freshness_s=660.0`, `baseline_max_age_s=90.0`, `block_min_age_s=60.0` | 60 s-11 min | calendar seconds | Whether an absorption/liquidity baseline or block event is fresh enough to feed the trade-construction menu | Signal construction's recipe stops/targets | No for all three — each span is shorter than the ~1 h daily break |
| S13 | `signals/geometry.py:29-37,300-357` | `MinuteBarATR` (`ATR_PERIOD=14`, `ATR_BUCKET_MINUTES=15`, `staleness_s=180.0`) | ATR lookback ~3.5 h (14×15 min buckets); staleness check 180 s | Both calendar — the ATR walks the most recent N *bars actually present* (so closed hours with no bars do not enter the average), but the `staleness_s` freshness check compares wall-clock `now` against the last bar's timestamp | The ATR feeds every directional signal's `stop_loss`/target geometry; the staleness check decides whether the ATR reading is served at all or returned `None` (`ATR_THIN`) | Yes — right after the daily break (or a weekend reopen) resumes, `now - last_bar.epoch` exceeds 180 s purely because the market was shut, so the geometry engine serves no ATR for a stretch after every reopen even though nothing is actually wrong with the feed |
| S14 | `signals/regime_transitions.py:103-120,307-319` | `RegimeTransitionDetector(confirm_minutes=3, cooldown_seconds=600)` | 3 min confirm / 10 min cooldown | calendar minutes/seconds | Whether a regime-transition event is confirmed (streak) and whether it clears the publish cooldown | Regime-transition events (Telegram/monitoring-bound) | No — both spans (3 min, 10 min) are shorter than the ~1 h daily break |

Signals count: **14**.

### Indicators (`src/booksmart/indicators/`)

| id | file:line | identifier | span | unit today | what it selects/ages | consumer | closed period inside window? |
|---|---|---|---|---|---|---|---|
| I1 | `indicators/volume_profile/tracker.py:434-493`; `config.py:47` (`developing_window_minutes=120`) | `_route_developing` / `_evict_developing_slices` | 120 min rolling | calendar seconds, anchored on the **last trade's own timestamp** (`cutoff_epoch = _developing_latest_ts.timestamp() - _developing_window_seconds`) | Which time-slices sum into the developing (intra-session, forming) Value Area/POC | Construction's `developing_poc`/`vah`/`val` level candidates, which feed `_recipe_stops` (live stop distance) per `construction-menu-feeds-live-geometry` | Yes — the eviction anchor only advances when a new trade arrives, so the first post-close trade's cutoff still includes up to a full window's worth of pre-close slices; a 120 min window against a ~60 min daily break blends the last hour of the prior session into the same "developing" window as the reopen with no gap accounting |
| I2 | `indicators/volume_profile/config.py:19`; `analytics.py:187-213` | `naked_poc_lookback_sessions=10`, `compute_naked_pocs`, `age_days` | 10 sessions | **session count**, not calendar days (`age_days=(newest_date-row['date']).days+1` is reported metadata, not the selector — the selector is "how many persisted session rows were passed in") | Which persisted session POC rows are eligible to be flagged "naked" | Naked-POC level candidates shown to the trader | No — the window is a count of session rows already keyed one-per-trading-session, so weekends/holidays cannot inflate it; `age_days` is a descriptive field only |
| I3 | `indicators/liquidity/historical_levels.py:324-341` (`hilo_daily_days=10`), `:283-314` (`hilo_session_days=5`) | `HistoricalLevelsCalculator` daily/session hi-lo | 5 / 10 sessions | Trading-date count via `killzones/scheduler.py::recent_trading_dates` (weekend + `CME_HOLIDAYS_2026`-aware, see Section 1) | Which recent CME trading dates' bars feed the daily/session hi-lo levels | Historical hi/lo level candidates (liquidity levels shown to the trader) | No — already routed through the trading-date-aware primitive; inherits that primitive's single-year (`CME_HOLIDAYS_2026`) holiday-table limitation only |
| I4 | `indicators/liquidity/historical_levels.py:349-360` (weekly), `:380-390` (monthly), `:405-419` (`_aggregate_window`), `:467-482` (`_window_trading_dates`) | Weekly/monthly hi-lo aggregation | 4 weeks / 1 month, built from `week_end - timedelta(days=7*w)` / `_shift_month` | Calendar week/month boundaries, but the bars actually loaded are filtered back down to CME trading dates inside that span via `_window_trading_dates` before any bar is read | Which calendar weeks/months' sessions feed the weekly/monthly hi-lo levels | Same as I3 | No — the calendar span is only used to derive candidate dates, and every date is filtered through the CME-trading-date primitive before touching bars |
| I5 | `indicators/liquidity/heatmap.py:79-92,139,294,312,346` (`config.py:20`, `buffer_minutes=60`) | `_RollingFrame` buffer / `buffer_seconds` | 60 min rolling | calendar seconds (buffer keyed on frame wall-clock timestamps) | Which depth-book frames remain in the rolling clusterer buffer (zone/absorption analytics) | Liquidity heatmap zones, absorption-baseline capture (feeds I6) | Yes for windows at or above the ~1 h daily break — a 60 min buffer flushed right at reopen still nominally spans the whole break with no gap awareness (the module has no market-hours check anywhere) |
| I6 | `indicators/liquidity/heatmap.py:28-30,568-685` | `_BASELINE_VALIDITY_S = 90.0`, `baseline_age_seconds` | 90 s | calendar seconds (`(baseline_captured_at - event_ts).total_seconds()`) | Whether a resting-volume baseline captured at absorption-event start is still valid enough to verdict HELD/BROKEN | Absorption `level_outcome` shown in the liquidity heatmap panel | No in the ordinary case (90 s is far shorter than the daily break); only reachable near the boundary, and there it fails toward `UNKNOWN` (degrades rather than silently spanning) |
| I7 | `indicators/liquidity/dynamics.py:79-200,391-598` (`config.py:74`, `comparison_window_seconds=60.0`) | `LiquidityMarker` flush window | 60 s | wall-clock via `now_mono` monotonic delta (`now_mono - self._window_start_mono >= self._comparison_window_seconds`) | Which resting-size/traded-volume deltas are aggregated into one liquidity-marker flush event | Liquidity marker events (S2/S3/S4/S5 level-reaction scenarios), refill tracker (I13) | No — 60 s cannot straddle the ~1 h break in the ordinary case |
| I8 | `indicators/liquidity/dynamics.py:76,103,128,827-829` (`config.py:76`, `marker_window_minutes=20`) | Recent-event buffer for `get_summary()` | 20 min | calendar (`cutoff = ref - timedelta(minutes=marker_window_minutes)`) | Which recent liquidity-marker events are surfaced in the dynamics summary payload | Liquidity dynamics summary (dashboard/AI context) | No in the ordinary case — 20 min is shorter than the ~1 h break; only reachable within 20 min of the boundary |
| I9 | `indicators/liquidity/level_reaction.py:637-643,720-730,775` (`config.py:49`, `acceptance_window_s=120.0`) | `in_state_s`/`elapsed` vs `acceptance_window_s` | 120 s | **monotonic** process-uptime seconds (`now_mono - lvl.entered_state_mono`), not wall-clock datetime | Whether a level-reaction state (S3/S4 acceptance scenarios) has held long enough to confirm | Level-reaction scenario classification (feeds signal construction, `construction.py`) | No in the ordinary case (120 s << the break); monotonic time advances identically to wall-clock while the process stays up, so it is exactly as market-hours-blind as a datetime-based check would be, just immune to clock-skew |
| I10 | `indicators/liquidity/level_reaction.py:997-999` (`config.py:54`, `test_decay_lookback_min=45`) | Test-time decay window | 45 min | monotonic seconds (`now_mono - lvl.test_times_mono[0] > window`) | Which recorded "test" timestamps still count toward a level's repeated-test counter (S5) | Level-reaction S5 scenario ("too many rapid tests") | Yes — 45 min is close to the ~1 h daily break's length and the check has no market-hours awareness at all (monotonic, not calendar-filtered), so a level tested right before a close can still count that test 45 minutes into the reopen |
| I11 | `indicators/liquidity/level_reaction.py:745-747` (`config.py:53`, `retest_grace_windows=2`) | Retest grace period | 2 x `comparison_window_seconds` = 120 s | monotonic seconds | Whether a re-stack arriving after a level break still counts as the same interaction (vs. a fresh level) | Level-reaction break/retest scenario transitions | No — 120 s cannot straddle the ~1 h break in the ordinary case |
| I12 | `indicators/liquidity/refill.py:85-89,225-259` | `max_gap_windows=1` (grace before an episode closes FADED) | 1 flush window (~60 s, tied to I7) | wall-clock, inherits `dynamics.py`'s flush cadence | Whether a refill episode tolerates one non-qualifying window before closing | Refill-episode FADED/HELD classification (liquidity refill panel) | No — one ~60 s window cannot straddle the ~1 h break in the ordinary case |
| I13 | `indicators/delta/tracker.py:56-69,121-159,496-508` (5m/10m/15m/30m/1h/4h/8h ladder) | `_TimeframeState.trimmed_buckets` / `window_fill_pct` | 5m-8h ladder, widest 8h | calendar seconds (`cutoff = now - timedelta(seconds=window_seconds)`) | Which buckets remain in each rolling delta/CVD timeframe, and what fraction of the window is "covered" by tape (`window_fill_pct`) vs. a "hole" | Every delta/CVD timeframe reading (regime axes, `reward.py`, `vol_regime.py`, `price_regime.py`), signal construction | Yes for the 1h/4h/8h members — the daily break (and any weekend gap inside an 8h lookback right at Sunday reopen) is counted as a "hole" in `window_fill_pct` by the same mechanism as a genuine feed outage; the module has no market-hours awareness, so a scheduled closure and a real gap are indistinguishable in the fill-pct denominator |
| I14 | `indicators/absorption/config.py:60-61` (`cooldown_5m_s=300`, `cooldown_10m_s=600`); `flow_absorption.py:155` | Per-timeframe flow-delta cooldown | 5 / 10 min | calendar seconds (`state.cooldown_until = update.timestamp + timedelta(seconds=spec.cooldown_s)`) | Whether a repeat FLOW_DELTA alert for the same (instrument, timeframe) is suppressed | Flow-absorption alert delivery rate | No in the ordinary case — both spans are well under the ~1 h break |
| I15 | `indicators/absorption/detector.py:113,176-178,239,611,671,684,732` (`config.py:19-28`, `confirmation_window_ms=45000`, `accumulation_max_age_ms=45000`, `cooldown_ms=30000`) | Sweep-candidate confirmation window / pre-candidate max age / post-emit cooldown | 45 s / 45 s / 30 s | calendar milliseconds | Whether a sweep candidate is finalized (HELD/BROKEN), retired for staleness, or suppressed by a post-emit price-level cooldown | Absorption sweep events (liquidity heatmap panel, signal construction inputs) | No — all three spans are well under the ~1 h break in the ordinary case |
| I16 | `indicators/large_trades/config.py:12-13` (`followthrough_1m_window_seconds=60`, `followthrough_5m_window_seconds=300`); `tracker.py:201-260` | Follow-through window | 60 s / 300 s | calendar (`window_end = window_start + timedelta(seconds=window_seconds)`, compared against `trade.exchange_timestamp`) | Whether subsequent trades count toward a large-trade's 1m/5m follow-through volume threshold | Large-trade follow-through alert (did size get defended/rewarded) | No in the ordinary case — both spans are well under the ~1 h break |
| I17 | `indicators/concentration/config.py:16-21`; `clusterer.py:123-139,220-233` | `window_seconds=300.0` | 5 min rolling | calendar seconds (`cutoff = timestamp - timedelta(seconds=window_seconds)`) | Which recent completed volume bursts feed the rolling HHI concentration read | Concentration/HHI regime read | No in the ordinary case — 5 min is well under the ~1 h break |
| I18 | `indicators/svi/config.py:100`; `tracker.py:414` | `cooldown_seconds=120` | 2 min | calendar seconds (`(timestamp - self._last_alert_ts).total_seconds() < cooldown_seconds`) | Whether a repeat SVI regime-transition alert is suppressed | SVI alert delivery rate | No — 2 min is well under the ~1 h break in the ordinary case |

Indicators count: **18**.

## Section 2a: Date-range selectors (frontend)

Every UI control across the six rail sections (`chart`, `flow`, `orderflow`/EVENTS, `structure`,
`options`, `intel` — `frontend/src/app/sections.ts:22-115`) that lets the trader pick which span of
history to look at. Two mechanisms cover almost everything found; each is written once, then its
instances are listed.

**Mechanism A — the shared `RangePicker` seam.** `frontend/src/components/RangePicker.tsx` (read in
full) exports `TimeContext = { mode: 'LIVE' } | { mode: 'RANGE'; start: Date; end: Date }` and:

```ts
const PRESETS = [
  { label: '1D', days: 1 }, { label: '3D', days: 3 }, { label: '1W', days: 7 },
  { label: '1M', days: 30 }, { label: '3M', days: 90 },
] as const;
export function rangeBounds(ctx: TimeContext): { since: number | null; before: number | null } {
  if (ctx.mode === 'LIVE') return { since: null, before: null };
  return { since: Math.floor(ctx.start.getTime() / 1000), before: Math.floor(ctx.end.getTime() / 1000) };
}
```

A preset click sets `start = subDays(end, p.days)` (`date-fns`, `RangePicker.tsx:` `pick()`), a pure
calendar-day subtraction with no market-hours awareness. `rangeBounds()` converts to epoch-second
`since`/`before`, sent verbatim as `get_history` WebSocket request fields by every consumer below via
the shared pager `frontend/src/features/flow/useRangeHistory.ts:34-40` (`MAX_PAGES=5`,
`PAGE_LIMIT=1000`) or a domain-specific variant of the same pattern.

**Backend handler for Mechanism A**, dispatched at `src/booksmart/websocket/server.py:1565-1571`
(`action == "get_history"` → `self._history_api.get_history(msg)`), landing in
`src/booksmart/websocket/history_api.py`:
- `before_epoch = int(msg.get("before") or time.time())` — `history_api.py:1122`
- `since_epoch = int(since_raw) if since_raw is not None else None` — `history_api.py:1124`
- `_load_rows` builds `filters = [ts_col < before_value]`, `+ [ts_col >= since_value]` when since is
  given — `history_api.py:1404-1408` — a plain epoch/datetime (or date, when `date_keyed`) column
  comparison. **No market-hours filter appears anywhere in this dispatch path**; `ET_TZ` is imported
  only for `_session_trade_date`'s trade-date bucketing of the `daily_bars` minute-fallback
  (`history_api.py:43,122-136`), not for gating `since`/`before` itself.

Unit today: **calendar time throughout** — the frontend preset, `rangeBounds()`, and the backend
comparison are all plain epoch seconds with nothing market-aware in between.

Weekend-spanning effect: any of these pages open to a 1D preset on a Monday shows Saturday and Sunday
(0 rows expected) inside the window alongside whatever Friday/Monday data exists, understating the
row density and (for the `maxDays`-bounded pickers) burning retention budget on closed time. A 1D
preset opened right after the Sunday 22:00 UTC reopen returns an almost-empty page for the same
reason C1-C10 in the Options section already describe for calendar-DTE.

**Mechanism A instances** (component that owns its own `RangePicker`; `product` is prop-drilled from
the route):

| id | section/page | component file:line | option labels | domain(s) fetched | `maxDays` (retention bound) |
|---|---|---|---|---|---|
| R1 | orderflow (EVENTS), main page | `features/orderflow/TapePage.tsx:234` | 1D/3D/1W/1M/3M + custom from/to | `absorption`,`sweeps`,`large_trades`,`large_trade_fts`,`liquidity_markers`,`level_reactions`,`pattern_episodes` (7, via `useOrderflowHistory.ts:48-59`) | 365 (`MAX_RANGE_DAYS`, `TapePage.tsx:43`) |
| R2 | intel, main page (SignalBoard) | `features/intel/SignalBoard.tsx:385` | 1D/3D/1W/1M/3M + custom | `signal_events` (`useSignalEvents.ts:45`) | `null` (unbounded) |
| R3 | intel/specialists | `features/intel/specialists/SpecialistsPage.tsx:51` | 1D/3D/1W/1M/3M + custom | `specialist_findings`,`fusion_panels`,`staging_market_briefs`,`mech_directives` (4, `useSpecialistCycles.ts:176-181`) | `null` (unbounded) |
| R4 | flow/detail (SVI) | `features/flow/detail/SviDetail.tsx:140` | 1D/3D/1W/1M/3M + custom | `svi`, `svi_alerts` (`SviDetail.tsx:128-129`) | 30 |
| R5 | flow/detail (Delta) | `features/flow/detail/DeltaDetail.tsx:151` | 1D/3D/1W/1M/3M + custom | `delta` (`DeltaDetail.tsx:140`) | 30 |
| R6 | flow, main page (embedded module `#m-regime-transitions`) | `features/flow/RegimeTransitionsRibbon.tsx:92` | 1D/3D/1W/1M/3M + custom | `regime_transitions` (`useRegimeTransitions.ts:70,115`) | 365 (`MAX_DAYS`, `RegimeTransitionsRibbon.tsx:39`) |
| R7 | options/detail (UOA) | `features/options/detail/UoaDetail.tsx:84` | 1D/3D/1W/1M/3M + custom | `uoa` (`UoaDetail.tsx:73`) | 365 |
| R8 | options/detail (Hedging) | `features/options/detail/HedgingDetail.tsx:100` | 1D/3D/1W/1M/3M + custom | `hedging` (`HedgingDetail.tsx:89`) | 365 |
| R9 | structure/detail (Level Reactions) | `features/structure/detail/ReactionsDetail.tsx:83` | 1D/3D/1W/1M/3M + custom | `level_reactions` (`ReactionsDetail.tsx:72`) | 730 |

All nine feed the identical `get_history` backend handler above; none of the nine differs from any
other in how the bound is computed. This is the single biggest shared finding in this section.

**A market-aware exception inside R1's own LIVE mode, kept distinct from the RANGE-mode presets
above.** `TapePage.tsx:73` sets the LIVE stat-tile lower bound to `tradingDayStartEpoch()` (the
21:00-UTC trading-day boundary, `products/tradingDay.ts`), and `TapePage.tsx:123-148` adds a
"closed-market fallback" (comment cites "operator item 7") that walks back up to
`CLOSED_FALLBACK_DAYS` (7, a week — "clears every weekend and long-holiday gap") when the plain
today-since-21:00 window is empty, rather than showing a false empty tape on a Sunday afternoon or a
holiday. **This fallback applies only to R1's LIVE default**, not to its own RANGE-mode preset
buttons (1D/3D/1W/1M/3M), which are the same calendar `subDays` as every other Mechanism-A instance
once the trader clicks into RANGE mode.

**Mechanism B — live-pushed DTE/bucket tabs (client-side index into an already-computed structure,
no `since`/`before` request at all).**

| id | section/page | component file:line | option labels | how selection resolves | server-side computation |
|---|---|---|---|---|---|
| R10 | options, main dashboard, GEX Ladder module `#m-gex` | `features/options/modules/GexLadderModule.tsx:22-28,35-36` | ALL / 0DTE / 1DTE / WEEKLY / MONTHLY | `useState` selects a key into `ladder.buckets[tab]`, a struct already bucketed server-side and pushed over the live `OPTIONS_LADDER` frame (no history fetch, no WS request field) | `OptionsEngine._bucket_dte`, `src/booksmart/options/engine.py:1050-1059` — this is census row **C1**, already flagged "Yes always" (calendar-date diff, no trading-day awareness); B1 plan targets it |
| R11 | options, dashboard module `#m-uoa` (`UoaFeedModule.tsx`) and options/detail (`UoaDetail.tsx`) | `features/options/UoaFeed.tsx:109`; chip set `features/options/optionsLogic.ts:153` (`DTE_BUCKETS`) | 0 / ≤1 / ≤7 / >7 | Client-side filter over already-fetched rows: `dteInBucket(row.dte, bucket)` — `optionsLogic.ts:156,180` — against the wire-supplied `dte` field, no new request | UOA `dte` is computed at two independent sites depending on the ingest path: `options/uoa/detector.py`'s `calendar_dte` helper (census rows **C8**/**C9**) and, separately, `options/uoa/snapshot_adapter.py:321-327` `_calculate_dte` (`now = datetime.now(timezone.utc)`; `delta = expiry - now`; `return max(0, delta.days)`), called at `snapshot_adapter.py:238` and stamped onto `UOAEvent(..., dte=dte, ...)` at `:274`. **Flag:** this file's own intro paragraph (line 11 above) describes `snapshot_adapter._calculate_dte` as "dead code, not touched" by the B1 plan; that characterization could not be confirmed here — `_calculate_dte` is called at `:238` and its result is on the constructed `UOAEvent`, which is not what "dead code" ordinarily means. Whether this adapter's output actually reaches a running product (vs. an unwired/legacy ingest path) was not traced in this session; recorded as a discrepancy, not resolved. |

**Sections with no date-range selector at all** (checked and confirmed absent, not assumed):
- **chart** — `ChartToolbar.tsx:22-32` offers `1M/5M/15M/1H/4H/1D`, but this is a **candle-interval
  (bar-aggregation) selector**, not a lookback window: it sets `chart.timeframe`, which controls bar
  size, not how far back data is fetched. The chart's own history load is
  `src/booksmart/websocket/server.py:1482-1551` (`action == "get_bars"`), a **count-based** backward
  pager (`cursor = int(before_raw) if before_raw is not None else int(time.time())`, then
  `self._bar_repo.load_before(instrument, cursor, limit, ...)` — `server.py:1523,1543-1545`):
  triggered by panning/scrolling rather than by any explicit "how far back" control, and because it
  pages by bar **count** rather than by calendar span, a closed period does not shrink the row count
  the way it shrinks a Mechanism-A page — it just makes the pager reach further back in wall-clock
  time to fill the same `limit`. (A legacy fixed-range form also exists at `server.py:1497-1519`,
  `{end, limit}` → `start = end - limit * 60`, treating `limit` as literal minutes; whether any
  current caller still uses this form vs. the count-based form was not traced.)
- **structure**, main page — no `RangePicker` and no other range control found in
  `features/structure/StructurePage.tsx` or `modules/SessionRangesModule.tsx` (both read/grepped).
  The "Multi-horizon hi/lo" chip advertised in `sections.ts:77` is the fixed, non-selectable
  session/daily/weekly/monthly ladder already in the Indicators section (**I3**/**I4**,
  `hilo_session_days=5` etc.) — the trader sees all horizons at once with no picker. Only the
  section's **detail** route (`ReactionsDetail.tsx`, **R9** above) carries a `RangePicker`.
- **options**, main dashboard — no free-range picker; `OptionsPage.tsx` (read) has only the live
  DTE-bucket tabs (**R10**) and a static "UOA·8H" chip (`OptionsPage.tsx:41`, explicitly commented as
  counting only prints received since the client mounted — not a selector, no stored/persisted
  window). Free-range picking exists only on the **detail** routes (**R7**, **R8** above).
- **intel**, `GatedAttempts` widget — explicitly documented as having no `RangePicker`:
  `features/intel/useGatedAttempts.ts:20` ("has no RangePicker ... this is the LIVE seam"), domain
  `signal_attempts`, live-only.

## Section 3: Uncertain sites

Sites that match criterion (a) or (b) ambiguously — flagged rather than counted into an area total.

| id | file:line | why uncertain |
|---|---|---|
| U1 | `options/greeks.py:173-187`, `BlackScholesGreeks._time_to_expiry` (census row **C13**) | Continuous-time Black-76/Black-Scholes input (`annualized by 365.25*24*3600 seconds`), not a discrete selection/bucketing/aging window. Unclear whether the operator's ruling is meant to reach option-pricing math itself (which conventionally uses calendar/annualized time in every options-pricing textbook and vendor implementation) as opposed to the DTE-bucket/lookback sites around it (C1, C7-C9), which clearly are in scope. |
| U2 | `indicators/svi/config.py:38-40` (`short_window=10`, `long_window=50`, `snr_window=30`) | These are **bucket counts** (buckets are volume-triggered, not fixed-duration — the module's own gate is `bucket_volume`, per `svi-warmup-gate-hardcoded-20.md`), not an explicit wall-clock span. Whether a bucket-count window counts as "a span of time" under criterion (a) is unclear: elapsed wall-clock time per N buckets varies with trade rate, so the window has no fixed calendar-time width to check against the ~1 h daily break, and during a closed market no new buckets form at all (the module cannot advance), unlike a `datetime.now() - x` style window which keeps advancing through a closure. |
| U3 | `indicators/liquidity/clustering.py:102,590` (`_trend_window_size = max(1, config.trend_shift_lookback_frames)`); `indicators/liquidity/config.py:81` (`trend_shift_lookback_frames=12000`, comment "20 minutes at 100ms cadence") | Same shape as U2: a **frame count**, not a wall-clock span, and frames are produced by the depth-book feed cadence rather than a clock. The config comment's "20 minutes" is a documentation estimate of typical elapsed time at the *expected* 100 ms cadence, not the actual selector — during a closed market no frames arrive, so (like U2) the window cannot itself straddle a closure the way a `now - x` filter can, but if the feed cadence varies while open the true elaped span is unknown without instrumentation. |

## Section 4: Counts

| Area | Rows | Status |
|---|---|---|
| Options (`src/booksmart/options/`) | 13 (C1-C13) | Complete |
| Signals (`src/booksmart/signals/`) | 14 (S1-S14) | Complete |
| Indicators (`src/booksmart/indicators/`) | 18 (I1-I18) | Complete |
| Date-range selectors, frontend (Section 2a) | 11 Mechanism-A/B rows (R1-R11) + 4 explicitly-absent sections recorded | Complete |
| Section 1 primitives | 13 rows | Complete |
| Section 3 uncertain | 3 rows (U1-U3) | Complete |
| **Total scored rows (C+S+I+R+U)** | **13 + 14 + 18 + 11 + 3 = 59** | |
| Frontend, general (beyond Section 2a's selectors — e.g. `products/tradingDay.ts::sessionOpensBetween`'s documented non-filtering, `store/staleness.ts` restore-age display, chart overlay hydrate windows) | 0 | **Not covered** |
| Websocket/history API, non-selector spans (e.g. `history_api.py`'s `_RESOLVE_WINDOW_SECONDS=168*3600` front-month resolution window, `_DAILY_AGG_CACHE_TTL_S=60.0`, `useMarketState.ts`'s `STALE_AFTER_S`) | 0 | **Not covered** beyond what Section 2a's backend-handler writeup already documents (`get_history`/`get_bars` dispatch mechanics) |
| AI/briefs (`src/booksmart/ai/`, `src/booksmart/briefs/`) | 0 | **Not covered** |
| Config durations (`config/templates/*.yaml`, `config/profiles/*.yaml`) | 0 | **Not covered** |
| Monitoring (`src/booksmart/monitoring/`) | 0 | **Not covered**, including the S3/S4 caller-context question (which `since` value `specialist_findings_digest.py`/`signal_attempts_digest.py` actually pass) |
| Telegram (`src/booksmart/telegram/`) | 0 | **Not covered** |
| The rest (`src/booksmart/core/`, `feeds/`, `recorder/`, `backfill/`, `products/` beyond the Section 1 primitives) | 0 | **Not covered** |
