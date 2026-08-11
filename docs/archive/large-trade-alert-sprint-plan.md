# Large Trade Alert Backend Sprint Plan

**Date:** 2026-05-15  
**Author:** Cascade  
**Status:** DRAFT — Awaiting approval before implementation  
**Feature:** Large Trade Alerts

---

## Executive Summary

| Phase | Days | Goal | De-risks |
|-------|------|------|----------|
| **0 — Contract & Behaviour Lock** | 0.5 | Replace the current per-print Telegram filter with an explicit rolling-window alert contract | Ambiguous timeframe, threshold semantics, duplicate alert spam |
| **1 — Core Detector** | 1 | Implement pure backend large-trade aggregation and alert emission | Incorrect rolling sums, repeated alerts while a window stays above threshold |
| **2 — Runtime Wiring & Telegram** | 1 | Wire detector into main runtime and route alerts to the existing Large Trades thread | Silent-drop bugs, wrong thread, stale bot-owned threshold state |
| **3 — AI Suite Integration** | 1 | Add large-trade context to ContextEngine, PromptBuilder, and AI evaluation checks | AI prompt drift, over-weighting tactical prints, missing signal/brief context |
| **4 — Skills Suite Integration** | 0.75 | Update macro, micro, and options-flow skills with precise interpretation rules | Skills mention the feature vaguely or make it standalone signal evidence |
| **5 — Tests, Config, and Hardening** | 1 | Add focused tests, env documentation, metrics, and verification commands | Runtime regressions, config mismatch, no acceptance proof |
| **Buffer** | 0.75 | Bug fixes and calibration | Edge cases from replay or live data |

**Total:** 6 days

---

## Context & Considerations

### What this feature is

The feature replaces the current large-trade handling, which sends Telegram messages directly from individual TradeEvent objects when a bot-owned minimum size is exceeded. The new backend feature should detect large-trade activity over a configured rolling timeframe and emit a typed LargeTradeAlert when the configured volume threshold is crossed.

The user-requested threshold is 20 contracts within the configured timeframe. The Telegram destination is the pre-existing Large Trades topic thread, not the former spoofing topic. The former spoofing topic must not be reused for this feature.

### Development discipline requirements

This plan must follow the local development discipline skill. The implementation should ask before locking ambiguous behaviour, keep the solution surgical, avoid speculative abstractions, and verify each phase against explicit acceptance criteria before moving on.

### Behaviour assumptions requiring approval

| Decision | Proposed plan default | Why it matters |
|----------|-----------------------|----------------|
| Timeframe length | Confirm before implementation; recommended starting candidate is 60 seconds | The user specified “in that timeframe” but not the duration |
| Threshold semantics | Aggregate traded contracts in the rolling timeframe, not single-print size | This explicitly replaces the current per-trade threshold |
| Alert side | Report buy volume, sell volume, mixed volume, and dominant side instead of requiring side-specific thresholds | Avoids hiding useful mixed burst activity |
| Duplicate control | Emit only on a below-threshold to at-or-above-threshold crossing, then reset when the rolling window falls below threshold | Prevents Telegram spam while high volume remains in-window |
| Runtime thread input | Preserve existing Large Trades thread numeric input as a runtime threshold override unless the user requests config-only behaviour | Avoids removing existing operator workflow while making config the startup source of truth |

### Inputs and outputs

| Category | Detail |
|----------|--------|
| Inputs | TradeEvent from the existing NATS feed path, including instrument, exchange timestamp, price, volume, side, and trade_id |
| Config inputs | Large-trade threshold contracts, rolling timeframe seconds, recent alert history size, optional dominance ratio |
| Outputs | LargeTradeAlert event on the internal event bus, Telegram alert in the Large Trades thread, AI context section for briefs and signals, optional monitoring counters |
| Non-outputs | No frontend work, no WebSocket activation, no new Rithmic path, no direct feed-side changes |

### Touch points by layer

| Layer | Module / Area | New? | Notes |
|-------|---------------|------|-------|
| Data feed | src/booksmart/main.py process_feed | No | Continue consuming existing TradeEvent objects |
| Core feature | src/booksmart/large_trades | Yes | New focused package for config, types, tracker |
| Runtime config | src/booksmart/config.py and .env.example | Yes | New config source with threshold default 20 |
| Event bus | src/booksmart/core/event_bus.py | No | Publish typed LargeTradeAlert objects through existing bus |
| Telegram bot | src/booksmart/telegram/bot.py | No | Keep existing Large Trades thread route |
| Telegram formatter | src/booksmart/telegram/formatters.py | No | Replace per-print formatter with alert formatter |
| Main wiring | src/booksmart/main.py | No | Remove current TradeEvent subscriber for large trades and subscribe to LargeTradeAlert |
| AI context | src/booksmart/ai/context_engine.py | No | Inject current window state and recent alerts |
| AI prompts | src/booksmart/ai/prompt_builder.py | No | Add a structured large-trades section |
| AI eval | src/booksmart/ai/eval.py | No | Update rubric text only if needed; keep axes stable |
| Skills | skills/market_macro.md, skills/trader_expert.md, skills/options_flow.md | No | Add precise interpretation rules |
| Monitoring | src/booksmart/monitoring/service.py | No | Add gauges/counters only if the existing registry makes this surgical |
| Persistence | Alembic and database models | No | Do not persist unless Phase 0 explicitly changes scope |

### Dependencies and constraints

| Constraint | Plan response |
|------------|---------------|
| Rithmic connectivity | Use the existing NATS feed path only; do not add any Python Rithmic client |
| Telegram-first runtime | Backend Telegram is the implementation target; frontend and WebSocket remain dormant unless explicitly requested |
| Spoofing deleted | Do not reintroduce spoof types, spoof formatting, spoof thread config, or spoof skills language |
| Existing Large Trades thread | Keep TELEGRAM_LARGE_TRADES_THREAD_ID as the route for alert messages |
| Config drift | Deprecate the old per-print TELEGRAM_LARGE_TRADE_MIN_SIZE semantics or map it with a clear warning only if compatibility is required |
| AI safety | Treat large-trade bursts as tactical evidence unless they persist or align with session/structural evidence |

---

## Phase 0 — Contract & Behaviour Lock

### Objective

Lock the exact event contract, threshold semantics, timeframe, Telegram routing, and AI interpretation before code changes begin.

### Cascade Prompt

```
## Task: Large Trade Alerts — Contract & Behaviour Lock

### Read First
- .windsurf/skills/development-discipline/SKILL.md
- src/booksmart/core/types.py, TradeEvent definition
- src/booksmart/config.py, TelegramConfig and existing large-trade fields
- src/booksmart/main.py, existing on_large_trade subscriber and process_feed trade path
- src/booksmart/telegram/bot.py, Large Trades thread routing and input handler
- src/booksmart/telegram/formatters.py, current large-trade formatter
- src/booksmart/ai/context_engine.py, build_context assembly
- src/booksmart/ai/prompt_builder.py, _format_context_sections
- skills/market_macro.md
- skills/trader_expert.md
- skills/options_flow.md

### Deliverable
1. Confirm these behaviour decisions in chat before implementation:
   - rolling timeframe duration
   - aggregate total threshold versus side-specific threshold
   - whether Large Trades thread numeric input remains a runtime override
   - whether old TELEGRAM_LARGE_TRADE_MIN_SIZE should be removed or kept as a temporary alias

2. Define the LargeTradeAlert contract:
   - instrument
   - alert_timestamp
   - window_start
   - window_end
   - threshold_contracts
   - window_seconds
   - total_volume
   - buy_volume
   - sell_volume
   - dominant_side
   - largest_trade_volume
   - largest_trade_price
   - price_low
   - price_high
   - trade_count
   - triggering_trade_id
   - signal_horizon, expected value TACTICAL

3. Define the tracker state contract for AI context:
   - current_window_total_volume
   - current_window_buy_volume
   - current_window_sell_volume
   - current_window_trade_count
   - recent_alerts, capped list
   - last_alert_age_seconds
   - threshold_contracts
   - window_seconds

4. Write a short implementation note at the top of the sprint execution branch or task summary stating that this feature replaces the current per-print large-trade subscriber.

### Acceptance Criteria
- [ ] Timeframe duration is confirmed before implementation starts
- [ ] Threshold semantics are explicitly aggregate rolling-window volume
- [ ] Telegram route is confirmed as existing Large Trades thread only
- [ ] LargeTradeAlert fields are locked with units and nullability
- [ ] AI context shape is locked before PromptBuilder changes
- [ ] No spoofing thread or spoofing type is included in the contract

### STOP Conditions
- The timeframe remains ambiguous after Phase 0
- The user chooses config-only behaviour but the implementation would preserve Telegram runtime mutation
- Any proposed implementation requires changing BaseFeed or direct Rithmic access

### Files
- docs/archive/large-trade-alert-sprint-plan.md
```

---

## Phase 1 — Core Detector

### Objective

Build the pure backend detector that converts TradeEvent streams into LargeTradeAlert objects without Telegram, database, AI, or event-bus side effects in the core logic.

### Cascade Prompt

```
## Task: Large Trade Alerts — Core Detector

### Read First
- Phase 0 contract in docs/archive/large-trade-alert-sprint-plan.md
- src/booksmart/core/types.py, TradeEvent and Side
- src/booksmart/indicators/delta/tracker.py, style for trade ingestion and state summaries
- src/booksmart/indicators/absorption/detector.py, style for recent-event buffers
- tests/test_telegram_bot.py, existing large-trade threshold behaviour tests

### Deliverable
1. Create a focused large-trades package:
   - src/booksmart/large_trades/__init__.py
   - src/booksmart/large_trades/config.py
   - src/booksmart/large_trades/types.py
   - src/booksmart/large_trades/tracker.py

2. Implement LargeTradeConfig:
   - threshold_contracts default 20
   - window_seconds from the Phase 0 decision
   - recent_alert_limit default suitable for prompts
   - optional dominance_ratio only if Phase 0 approved it
   - validation for positive threshold and positive timeframe

3. Implement LargeTradeTracker as pure logic:
   - on_trade accepts TradeEvent
   - prunes trades older than the rolling window
   - computes total, buy, sell, dominant side, largest print, price range, and trade count
   - returns LargeTradeAlert only when the window crosses from below threshold to at-or-above threshold
   - does not emit repeated alerts while already above threshold
   - resets arming state when the rolling window falls below threshold
   - exposes get_state for AI context and recent alert summaries

4. Unit tests:
   - no alert below threshold
   - alert exactly at 20 contracts within the window
   - alert above 20 contracts within the window
   - old trades prune out of the window
   - duplicate alert is suppressed while still above threshold
   - tracker re-arms after the window falls below threshold
   - buy/sell/mixed dominant-side metadata is correct
   - largest trade and price range metadata is correct
   - invalid config values fail fast

### Acceptance Criteria
- [ ] Core tracker has no Telegram, event bus, database, network, or AI dependencies
- [ ] Threshold default is 20 contracts
- [ ] Alert emission is crossing-based, not every-trade spam
- [ ] Unit tests cover threshold, pruning, re-arm, and metadata correctness
- [ ] Ruff passes on new package and tests

### STOP Conditions
- TradeEvent lacks a field needed for the locked contract
- The detector requires feed-level changes to work
- Test expectations expose a mismatch with Phase 0 semantics

### Files
- src/booksmart/large_trades/__init__.py
- src/booksmart/large_trades/config.py
- src/booksmart/large_trades/types.py
- src/booksmart/large_trades/tracker.py
- tests/test_large_trade_alerts.py
```

---

## Phase 2 — Runtime Wiring & Telegram

### Objective

Replace the current direct TradeEvent to Telegram filter with the new detector and route typed LargeTradeAlert messages to the existing Large Trades Telegram thread.

### Cascade Prompt

```
## Task: Large Trade Alerts — Runtime Wiring & Telegram

### Read First
- Phase 0 contract in docs/archive/large-trade-alert-sprint-plan.md
- Phase 1 large_trades package
- src/booksmart/main.py, process_feed and existing on_large_trade callback
- src/booksmart/config.py, config loading patterns
- src/booksmart/telegram/bot.py, broadcast_large_trade and thread input handling
- src/booksmart/telegram/formatters.py, current format_large_trade
- tests/test_telegram_bot.py
- tests/test_telegram_formatters.py
- tests/test_main_snapshot_scheduling.py, examples of runtime wiring tests

### Deliverable
1. Configuration wiring:
   - add loadable large-trade alert config to src/booksmart/config.py
   - update .env.example with threshold default 20 and the approved timeframe variable
   - keep TELEGRAM_LARGE_TRADES_THREAD_ID as the Telegram route
   - remove or explicitly deprecate the old per-print TELEGRAM_LARGE_TRADE_MIN_SIZE path according to Phase 0

2. Runtime wiring:
   - instantiate LargeTradeTracker in main.py
   - call tracker.on_trade from process_feed after market-open gating accepts a TradeEvent
   - publish LargeTradeAlert to the event bus when tracker returns an alert
   - remove the existing event_bus.subscribe(TradeEvent, on_large_trade) detection path
   - subscribe LargeTradeAlert to a new Telegram callback
   - pass the tracker into ContextEngine for AI context

3. Telegram behaviour:
   - keep broadcast_large_trade routed to large_trades_thread_id
   - replace format_large_trade with a LargeTradeAlert formatter or add format_large_trade_alert and update imports
   - message must include instrument, timeframe, threshold, total volume, buy/sell volume, dominant side, largest print, price range, trade count, and CAT time
   - if runtime threshold input is preserved, route numeric Large Trades thread input to the tracker/config runtime override instead of bot-owned large_trade_min_size

4. Tests:
   - formatter output includes threshold and timeframe
   - bot sends to Large Trades thread, not spoofing or stackpull thread
   - runtime threshold input updates detector threshold if preserved
   - main wiring publishes LargeTradeAlert only through the tracker path

### Acceptance Criteria
- [ ] Existing per-print threshold implementation is removed or fully bypassed
- [ ] Alert Telegram messages go to TELEGRAM_LARGE_TRADES_THREAD_ID
- [ ] Bot no longer owns detection state as large_trade_min_size
- [ ] Market-closed gating still suppresses alerts
- [ ] Runtime wiring test proves TradeEvent below aggregate threshold does not send Telegram
- [ ] Runtime wiring test proves aggregate threshold crossing sends exactly one alert
- [ ] No spoofing thread, spoofing formatter, or spoofing config is introduced

### STOP Conditions
- Large Trades thread input behaviour conflicts with the approved config source of truth
- Existing tests reveal unrelated failures before this phase starts
- Any implementation attempts to reuse deleted spoofing constructs

### Files
- src/booksmart/config.py
- .env.example
- src/booksmart/main.py
- src/booksmart/telegram/bot.py
- src/booksmart/telegram/formatters.py
- tests/test_large_trade_alerts.py
- tests/test_telegram_bot.py
- tests/test_telegram_formatters.py
- tests/test_main_large_trade_alerts.py
```

---

## Phase 3 — AI Suite Integration

### Objective

Make large-trade alerts available to market briefs, signal generation, confirmation checks, and AI evaluation without letting tactical prints become standalone trade justification.

### Cascade Prompt

```
## Task: Large Trade Alerts — AI Suite Integration

### Read First
- Phase 0 AI context contract in docs/archive/large-trade-alert-sprint-plan.md
- src/booksmart/ai/context_engine.py
- src/booksmart/ai/prompt_builder.py
- src/booksmart/ai/orchestrator.py
- src/booksmart/ai/eval.py
- tests/ai/test_uoa_briefing.py, PromptBuilder integration examples
- tests/ai/test_macro_skill_contract.py
- tests/ai/test_micro_skill_contract.py
- tests/ai/test_brief_judge.py
- tests/ai/test_signal_judge.py
- skills/market_macro.md
- skills/trader_expert.md

### Deliverable
1. ContextEngine integration:
   - accept large_trade_tracker in the constructor
   - include large_trades in build_context when available
   - include large-trade session recap fields in capture_session_snapshot if alerts occurred in the ending session
   - include freshness metadata for large_trades using live, stale, or unavailable language consistent with existing sections

2. PromptBuilder integration:
   - add a structured large_trades section inside _format_context_sections
   - include current rolling window state and recent alerts
   - label the evidence as TACTICAL by default
   - include window_seconds, threshold_contracts, last_alert_age_seconds, and recent alert summaries
   - ensure macro, brief, signal, weekly brief, and confirmation prompts all receive the section through the shared context formatting path

3. Orchestrator audit:
   - verify generate_brief_result, generate_weekly_brief_result, generate_signal, and confirmation paths all use ContextEngine plus PromptBuilder in a way that includes large_trades automatically
   - do not add provider-specific code unless tests prove it is necessary

4. AI eval integration:
   - update rubric descriptions only if needed so large-trade flow is recognized as an allowed tactical evidence family
   - do not change the existing JSON axes unless the user approves a wider judge-contract change
   - add tests that the relevant rubrics mention large-trade flow when expected

5. AI tests:
   - ContextEngine includes large_trades when tracker is present
   - PromptBuilder emits a large_trades section with threshold, timeframe, current window volume, and recent alerts
   - PromptBuilder omits or gracefully marks the section when no tracker exists
   - Macro and micro skill contract tests enforce the interpretation rules added in Phase 4

### Acceptance Criteria
- [ ] Large-trade context appears in macro, brief, signal, weekly, and confirmation prompts through the shared formatter
- [ ] Prompt text labels large-trade alerts as tactical evidence
- [ ] AI tests prove recent alerts and current window state are available
- [ ] Eval rubric contract remains backward-compatible unless explicitly approved otherwise
- [ ] No prompt instructs the model to trade on large trades alone

### STOP Conditions
- AI context shape needs a field not defined in Phase 0
- Rubric axis changes would break existing judge parsers
- Skills updates from Phase 4 are not ready to define how the models should interpret the section

### Files
- src/booksmart/ai/context_engine.py
- src/booksmart/ai/prompt_builder.py
- src/booksmart/ai/eval.py
- tests/ai/test_uoa_briefing.py or tests/ai/test_large_trade_context.py
- tests/ai/test_macro_skill_contract.py
- tests/ai/test_micro_skill_contract.py
- tests/ai/test_brief_judge.py
- tests/ai/test_signal_judge.py
```

---

## Phase 4 — Skills Suite Integration

### Objective

Update the skills suite so the AI understands what large-trade alerts mean, how they interact with other indicators, and when they must not be over-weighted.

### Cascade Prompt

```
## Task: Large Trade Alerts — Skills Suite Integration

### Read First
- Phase 0 contract in docs/archive/large-trade-alert-sprint-plan.md
- skills/market_macro.md
- skills/trader_expert.md
- skills/options_flow.md
- src/booksmart/ai/prompt_builder.py, sections that load each skill
- tests/ai/test_macro_skill_contract.py
- tests/ai/test_micro_skill_contract.py
- tests/ai/test_uoa_briefing.py

### Deliverable
1. Update skills/market_macro.md:
   - In Participant Map, define large-trade bursts as informed-flow or aggressive-taker evidence only when threshold, side dominance, and freshness are known
   - In Intent Inference, describe how repeated one-sided bursts can support accumulating, distributing, trapping, or exhausting reads when cross-referenced with SVI, delta, absorption, and liquidity
   - In Evidence Selection, allow large-trade alerts as a candidate biggest shift only when the alert is fresh and cross-referenced with at least one other indicator family
   - In Non-Negotiable Rules, state that large-trade alerts cannot be the sole evidence bullet
   - In Blind Spot guidance, mention stale or unavailable large-trade context if it materially weakens the read

2. Update skills/trader_expert.md:
   - Add Large Trade Flow as a tactical framework or explicit sub-framework under Institutional Flow
   - State that large-trade alerts are TACTICAL unless repeated across enough configured windows to become session context
   - Add gate language: same-side large-trade bursts can increase confidence only when at least one SESSION or STRUCTURAL framework already supports the direction
   - Add adverse-flow language: opposing fresh large-trade bursts reduce confidence or force NO SIGNAL when they conflict with SVI, delta, or program evidence
   - Add invalidation vocabulary for an opposing large-trade burst crossing the configured threshold within the rolling window, only if the runtime context can evaluate it

3. Update skills/options_flow.md:
   - Explain how futures large-trade alerts confirm, contradict, or time unusual options activity
   - UOA plus same-side large-trade burst means stronger urgency and better timing
   - UOA opposed by fresh futures large-trade burst means information conflict and requires price confirmation
   - Do not make futures large trades part of options classification itself; keep it as cross-market confirmation

4. Tests:
   - Add macro skill contract assertions for large-trade evidence rules
   - Add micro skill contract assertions for tactical-only treatment and no-standalone-signal rule
   - Add options-flow test or extend existing UOA prompt tests to assert futures large-trade confirmation language is present

### Acceptance Criteria
- [ ] Macro skill explains participant intent interpretation for large-trade bursts
- [ ] Micro skill treats large-trade alerts as tactical, cross-confirming evidence
- [ ] Options-flow skill explains UOA plus futures large-trade confluence and conflict
- [ ] Skill contract tests guard against removing these rules later
- [ ] Skills contain no spoofing revival language

### STOP Conditions
- A skills edit would encourage trading on large trades alone
- The invalidation vocabulary mentions conditions the runtime cannot provide
- The skills changes require a new AI task type instead of using existing prompt paths

### Files
- skills/market_macro.md
- skills/trader_expert.md
- skills/options_flow.md
- tests/ai/test_macro_skill_contract.py
- tests/ai/test_micro_skill_contract.py
- tests/ai/test_uoa_briefing.py
```

---

## Phase 5 — Tests, Config, and Hardening

### Objective

Close the feature with targeted verification, config documentation, and runtime observability while avoiding unrelated cleanup.

### Cascade Prompt

```
## Task: Large Trade Alerts — Tests, Config, and Hardening

### Read First
- .windsurf/skills/development-discipline/SKILL.md
- Phase 0 through Phase 4 acceptance criteria in docs/archive/large-trade-alert-sprint-plan.md
- pyproject.toml, test and Ruff config
- README.md, env/config documentation patterns
- tests/test_config_env_aliases.py
- tests/test_telegram_bot.py
- tests/ai

### Deliverable
1. Config cleanup:
   - ensure .env.example documents the approved large-trade config variables
   - update README.md only if it already documents Telegram thread or alert configuration in the relevant section
   - add config alias tests only if an old env var is intentionally supported

2. Observability:
   - add structured log events for alert emitted, threshold update, and invalid config fallback if applicable
   - add metrics only if the existing metrics registry path supports a surgical addition
   - suggested metric names are alert count, current window volume, and seconds since last alert

3. Verification commands:
   - python -m ruff check src tests skills scripts
   - python -m pytest tests/test_large_trade_alerts.py -q
   - python -m pytest tests/test_telegram_bot.py tests/test_telegram_formatters.py -q
   - python -m pytest tests/ai -q
   - python -m pytest tests/test_config_env_aliases.py -q

4. Manual smoke check plan:
   - run FEED_MODE=synthetic python -m booksmart only if the user approves runtime smoke testing
   - inject synthetic TradeEvent sequences in a unit test rather than requiring live Rithmic data
   - confirm no direct Rithmic or NATS bridge changes were made

5. Final review:
   - compare every changed file against Phase 0 contract
   - verify no spoofing references were added
   - verify no frontend or WebSocket activation was added
   - summarize any deferred choices

### Acceptance Criteria
- [ ] All focused tests pass
- [ ] Ruff passes on changed backend, tests, and skills-related files
- [ ] Config defaults show threshold 20 and the approved timeframe
- [ ] Old per-print detection no longer sends alerts
- [ ] AI prompts and skills are covered by tests
- [ ] Final summary states what was implemented and what was deliberately left out

### STOP Conditions
- A pre-existing test failure appears before feature changes start
- Full test suite requires live infrastructure and cannot be run locally
- Any hardening change becomes a refactor outside the feature scope

### Files
- .env.example
- README.md
- tests/test_config_env_aliases.py
- tests/test_large_trade_alerts.py
- tests/test_telegram_bot.py
- tests/test_telegram_formatters.py
- tests/ai/test_large_trade_context.py
- tests/ai/test_macro_skill_contract.py
- tests/ai/test_micro_skill_contract.py
- tests/ai/test_uoa_briefing.py
```

---

## Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Timeframe ambiguity | Implementation does not match user intent | Phase 0 must confirm timeframe before coding |
| Alert spam | Telegram floods during active tape | Emit only on threshold crossing and re-arm after volume falls below threshold |
| Config drift | Operators tune the wrong variable | Move threshold out of bot-owned per-print state and document new large-trade config names |
| Wrong Telegram thread | Alerts land in an obsolete spoofing topic | Tests assert broadcast_large_trade uses the Large Trades thread only |
| AI over-weighting | Model treats tactical prints as standalone signal | Skills and PromptBuilder label the section TACTICAL and require cross-confirmation |
| Prompt drift | Feature is present in runtime but absent from briefs/signals | ContextEngine and PromptBuilder tests assert large_trades section appears in all shared prompt paths |
| Runtime coupling | Detector becomes hard to test | Keep tracker pure and side-effect free; event bus and Telegram wiring only in main.py |
| Spoofing revival | Deleted spoof functionality leaks back into code | Non-negotiable rule and tests forbid spoofing route/type reuse |
| Live-feed dependency | Tests become flaky or require Rithmic | Use synthetic TradeEvent unit tests and avoid feed changes |

---

## Files Summary

| Area | Files |
|------|-------|
| Plan | docs/archive/large-trade-alert-sprint-plan.md |
| Config | src/booksmart/config.py, .env.example |
| Core feature | src/booksmart/large_trades/__init__.py, src/booksmart/large_trades/config.py, src/booksmart/large_trades/types.py, src/booksmart/large_trades/tracker.py |
| Runtime | src/booksmart/main.py |
| Telegram | src/booksmart/telegram/bot.py, src/booksmart/telegram/formatters.py |
| AI suite | src/booksmart/ai/context_engine.py, src/booksmart/ai/prompt_builder.py, src/booksmart/ai/eval.py |
| Skills suite | skills/market_macro.md, skills/trader_expert.md, skills/options_flow.md |
| Tests | tests/test_large_trade_alerts.py, tests/test_telegram_bot.py, tests/test_telegram_formatters.py, tests/test_config_env_aliases.py, tests/ai/test_large_trade_context.py, tests/ai/test_macro_skill_contract.py, tests/ai/test_micro_skill_contract.py, tests/ai/test_uoa_briefing.py |
| Optional docs | README.md, only if an existing config section needs updating |

---

## Environment Variables

| Variable | Default | Purpose | Status |
|----------|---------|---------|--------|
| LARGE_TRADE_THRESHOLD_CONTRACTS | 20 | Aggregate rolling-window contract threshold for alert emission | New |
| LARGE_TRADE_WINDOW_SECONDS | Phase 0 decision | Rolling timeframe used for volume aggregation | New |
| LARGE_TRADE_RECENT_ALERT_LIMIT | 10 | Number of recent alerts exposed to AI context | New |
| TELEGRAM_LARGE_TRADES_THREAD_ID | 1039 | Existing Telegram thread for large-trade alerts | Existing, keep |
| TELEGRAM_LARGE_TRADE_MIN_SIZE | None or compatibility alias | Old per-print threshold; remove or warn if Phase 0 approves alias support | Deprecated decision |

---

## Non-Negotiable Rules

| Rule | Reason |
|------|--------|
| Do not add a Python Rithmic client | Live market data comes through the C# bridge and NATS |
| Do not modify BaseFeed or BaseOptionsFeed | Large trade alerts can be built from existing TradeEvent data |
| Do not use the former spoofing thread | User corrected the destination to the existing Large Trades thread |
| Do not revive spoofing code or terminology | Spoofs have been deleted and are not part of this feature |
| Do not activate frontend or WebSocket paths | User requested full backend implementation, and runtime is Telegram-first |
| Do not let Telegram bot state be the source of detection truth | Config and tracker own alert semantics; bot only routes messages and optional runtime updates |
| Do not let large-trade alerts stand alone as AI trade evidence | They are tactical flow evidence and must be cross-confirmed |
| Do not persist alerts unless Phase 0 expands scope | In-memory recent alert context is enough for the requested backend feature |
| Verify each phase before moving to the next | Required by the development-discipline skill |
