# BookSmart Documentation Suite — Table of Contents

## Document 1: User Guide (Telegram-First)
*Functional · How-To Focused*

> BookSmart's runtime is Telegram-first. The five sections below are the canonical user guide. The legacy React dashboard guide is preserved at `user-guide/legacy-frontend/` for reference but is not the canonical channel — see Developer Manual Section 1.5 and Section 28.

---

[**Section 1 — Getting Started**](user-guide/ug-01-getting-started.md)
1.1 What Is BookSmart?
1.2 What's Required
1.3 The Three Cadences You'll See
1.4 If You're Confused By Anything

[**Section 2 — Thread Reference**](user-guide/ug-02-thread-reference.md)
2.1 Signals (`4`)
2.2 Briefs (`3`)
2.3 UOA (`2`)
2.4 Buy/Sell (`1033`)
2.5 VPIN (`1035`)
2.6 Liquidity (`1037`) and Key Levels (`2350`)
2.7 Delta (`1041`)
2.8 Hedging (`1046`)
2.9 Spoofing (`1043`)
2.10 Large Trades (`1039`)
2.11 Absorption (`1050`)
2.12 News (`2353`)
2.13 Monitoring (`1`)

[**Section 3 — Runtime Inputs**](user-guide/ug-03-runtime-inputs.md)
3.1 The Idea
3.2 Large Trades — `large_trade_min_size`
3.3 Liquidity Bucket Width
3.4 Key Levels Bin Width and Top-N
3.5 What's Not Mutable from Telegram

[**Section 4 — Briefs and Manual Triggers**](user-guide/ug-04-briefs-and-manual-triggers.md)
4.1 Pre-Killzone Briefs (Automatic)
4.2 Weekly Recap Brief (Automatic)
4.3 Manual Trigger (On Demand)
4.4 What Briefs Don't Do

[**Section 5 — Indicator Interpretation**](user-guide/ug-05-indicator-interpretation.md)
5.1 The Six Questions Each Thread Answers
5.2 Confluence Patterns You'll See Repeatedly
5.3 When Threads Disagree
5.4 Killzone-Specific Weighting
5.5 Cadence-Aware Interpretation
5.6 The One-Minute Pre-Trade Checklist

---

### Legacy React Dashboard Guide *(preserved, not canonical)*

[Index of legacy frontend sections](user-guide/legacy-frontend/README.md) — ug-01 through ug-13 from the previous documentation set, kept for reference. Only `legacy-frontend/ug-13-indicator-interpretation-guide.md` carries dashboard-agnostic interpretation logic that remains useful; the rest assume a browser dashboard that is no longer started by `docker-compose up`.

---

## Document 2: Developer Manual
*Architectural · Why-Focused*

---

### Part I — System Architecture

**1. Architectural Overview**
1.1 System Purpose and Design Philosophy
1.2 High-Level Component Map and Data Flow
1.3 The Startup Sequence — Walking Through `main.py`
1.4 Asynchronous Architecture Rationale (asyncio Event Loop, Task Topology)
1.5 Frontend Delivery Model — WebSocket Server as the Sole Client Interface
1.6 Feed Mode Strategy (SYNTHETIC → REPLAY → NATS progression)

**2. Core Infrastructure**
2.1 `EventBus` — Pub/Sub Backbone (Design, Subscribe/Publish API, Async Handlers)
2.2 `Scheduler` — APScheduler Wrapper (Cron Jobs, Interval Jobs, DST Awareness)
2.3 Database Layer — PostgreSQL (TimescaleDB) + SQLite Dual-Store Rationale
2.4 `DatabaseConfig` and Connection Lifecycle (`init_postgres`, `init_sqlite`, close hooks)
2.5 Alembic Migrations Strategy
2.6 Structured Logging (`setup_logging`, JSON vs. Console format)
2.7 Timezone Handling Utilities and DST-Aware Scheduling

---

### Part II — Data Feeds

**3. Feed Abstraction Layer**
3.1 `BaseFeed` Interface — `connect`, `subscribe`, `stream`, `disconnect`
3.2 Why a Unified Feed Interface (Seamless Mode Switching)
3.3 `ActiveInstrumentProvider` — Contract Auto-Roll Logic (`GCContractCalendar`)
3.4 Contract Symbol Format and Roll Window Calculation

**4. NATS Feed & C# Rithmic Bridge**
4.1 Architecture Overview — C# Sidecar as the Rithmic Protocol Layer
4.2 C# Bridge — Rithmic WSS/Protobuf Subscription and NATS Publishing
4.3 `NatsFeed` — Subject Map, MessagePack Deserialization, and Event Emission
4.4 MBO Handler (`mbo_handler.py`) — Order-Level Event Processing
4.5 Trade Handler (`trade_handler.py`) — Aggressor Side Classification
4.6 Shared `OrderBook` Instance — Why One Book Is Passed to Indicators
4.7 NATS Reconnect Policy and Backoff
4.8 Rithmic Bridge Configuration (`RITHMIC_*` env vars consumed by sidecar)

**5. Simulator Feeds**
5.1 `SyntheticFeed` — Pseudo-Random Market Data Generation for Development
5.2 `ReplayFeed` — JSONL Playback with Speed Control and Loop Support

---

### Part III — Market Indicators

**6. Indicator Design Patterns**
6.1 Event-Driven Indicator Architecture (subscribe to `TradeEvent`, `OrderBookEvent`, `BBOEvent`)
6.2 Separation of Config, Logic and State across each Indicator module
6.3 Indicator Warm-Up — Why Signals Are Suppressed Immediately After Startup

**7. Absorption Detector**
7.1 Absorption Theory — Detecting Hidden Demand/Supply
7.2 Detection Algorithms (`MANUAL` / `AUTO` threshold modes)
7.3 `AbsorptionConfig` Parameters and Tuning Guide
7.4 Event Shape: `AbsorptionEvent` — Fields and Their Semantics

**8. Delta Tracker**
8.1 Multi-Timeframe CVD Architecture — Rolling Windows per Timeframe
8.2 Buy/Sell Volume Classification and Imbalance Scoring
8.3 `DeltaUpdate` Alignment Logic (`ALIGNED_BULLISH`, `ALIGNED_BEARISH`, `MIXED`)
8.4 Session CVD vs. Timeframe Delta — Distinction and Use Cases

**9. Buy/Sell Program Detection**
9.1 Order Flow Imbalance (OFI) — Calculation and Z-Score Normalization
9.2 Detection Manager — State Machine and Regime Transitions
9.3 Confidence Computation and the `THRESHOLD` Method
9.4 BBO Update Integration — Why Spread State Affects OFI
9.5 `ProgramDetectionEvent` Schema and Downstream Consumers

**10. Liquidity Analytics**
10.1 `LiquidityMarker` — Real-Time Resting Volume Tracking per Price Level
10.2 Max Liquidity Levels — Aggregation Logic and Refresh Cadence
10.3 `LiquidityHeatmap` — MBO-Level Spoof / Pull / Stack Detection Algorithms
10.4 `LiquidityDynamicsEvent` — Detection Method Distinction (SPOOF vs. PULLING vs. STACKING)
10.5 `KeyLevelClustering` — How Persistent Liquidity Zones Become Key Levels
10.6 Key Level Role Assignment (Support / Resistance / Contested) and Persistence Scoring
10.7 `HeatmapConfig.for_gold()` — Instrument-Specific Tuning Defaults

[**11. VPIN Calculator**](developer-manual/dm-11-vpin-calculator.md)
11.1 Volume-Synchronized Probability of Informed Trading — Mathematical Basis
11.2 Bucket Construction — Volume Bucketing vs. Time Bucketing
11.3 Alert Level Thresholds (0.60 INFO / 0.75 WARNING / 0.85 CRITICAL) and Direction Classification
11.4 `VPINUpdate` and `VPINAlert` Event Contracts

---

### Part IV — Options Analytics

[**12. Options Engine Architecture**](developer-manual/dm-12-options-engine-architecture.md)
12.1 `OptionsEngine` — Orchestration of Feed, Repository, and UOA Adapter
12.2 Feed Factory Pattern (`create_options_feed`): NatsOptionsFeed vs. CboeOptionsFeed Selection
12.3 Streaming vs. Polling Feeds — When Each Is Used and Why

[**13. Options Data Providers**](developer-manual/dm-13-options-data-providers.md)
13.1 CBOE Index Options Feed (`cboe_feed.py`): Endpoint, Basis Translation, Polling Cadence, Session Window
13.2 NATS Options Feed (`nats_options_feed.py`) — Real-Time GC Options Chain via NATS
13.3 `OptionsProviderError`: Failure Handling and Degraded Startup
13.4 Replay Options Feed (`replay_feed.py`) — Historical Testing

**14. Greeks and Valuation**
14.1 `greeks.py` — Black-Scholes Implementation for GC (Risk-Free Rate, Strike Range)
14.2 GEX (Gamma Exposure) Calculation — Dealer Hedging Pressure Derivation
14.3 Options Repository (`repository.py`) — SQLite Schema and Persistence

**15. UOA Detection Pipeline**
15.1 UOA Architecture Overview — From Snapshot to Alert
15.2 `UOASnapshotAdapter` — Mapping Snapshot Data to `UOAEvent` Types
15.3 `UOADetector` — Volume Spike Detection and ADV Multiple Scoring
15.4 `ADVFetcher` — Hardcoded Seed ADV vs. Rolling 5-Day Baseline Transition
15.5 `UOASignalProvider` — Real-Time Alert Broadcasting and AI Context Formatting
15.6 Degraded Mode — What Is Missing Without Individual Trade Data and Why
15.7 End-of-Day Volume Recording and Session Reset Scheduler Jobs

---

### Part V — AI Pipeline

[**16. Two-Stage AI Architecture**](developer-manual/dm-16-two-stage-ai-architecture.md)
16.1 Design Rationale — Why Macro (Claude Opus) + Micro (DeepSeek) Are Separated
16.2 Stage 1 (Macro): Regime Assessment and Directional Brief
16.3 Stage 2 (Micro): Microstructure Confirmation and Signal Generation
16.4 Holiday Awareness — CLOSED (block), EARLY_CLOSE (0.7×), LOW_LIQUIDITY (0.8×) Confidence Adjustments
16.5 Signal Lifecycle — Generation → Confirmation Check → Invalidation

[**17. Context Engine**](developer-manual/dm-17-context-engine.md)
17.1 `ContextEngine.build_context()` — Assembling the Full Market Snapshot
17.2 Context Sections: Macro, Positioning, Microstructure, Options, Calendar, Killzone, VPIN, UOA
17.3 Context Versioning and Stale-Data Handling

[**18. Prompt Builder**](developer-manual/dm-18-prompt-builder.md)
18.1 Prompt Taxonomy — Macro Brief, Signal, Confirmation, Brief
18.2 System vs. User Prompt Structure
18.3 UOA Context Injection into Signal Prompts
18.4 Structured Response Parsing (`_parse_signal_response`)

[**19. Provider Manager**](developer-manual/dm-19-provider-manager.md)
19.1 `ProviderManager` — Registration, Fallback Chain, and Stats
19.2 Supported Providers: Claude, DeepSeek, Grok, Gemini, OpenRouter
19.3 `preferred_provider` and `model` Override Parameters
19.4 API Key Aliasing — Legacy and Standard Environment Variable Names
19.5 `AIOrchestrator` as the Coordination Layer — Wiring Providers to Context and Events

---

### Part VI — Killzones & Economic Calendar

**20. Killzone Scheduler**
20.1 Killzone Definitions — ASIA, LON1–LON4, NY1–NY6 (UTC+2 source times → UTC, DST-aware)
20.2 DST-Aware Time Resolution (`_is_dst_active`)
20.3 `KillzoneScheduler` — Active Killzone Detection (Polling Every 10s)
20.4 `KillzoneActivated` / `KillzoneDeactivated` Events — Downstream Consumers
20.5 KZ Multipliers — How Active Sessions Adjust Indicator Sensitivity
20.6 Pre-Killzone Brief Generation — 5-Minute Lead Window

[**21. Economic Calendar**](developer-manual/dm-21-economic-calendar.md)
21.1 `EconomicCalendar` — Forex Factory XML Feed (Scrape-Based)
21.2 `daily_refresh` Cron Job and `get_today()` Interface
21.3 `CalendarEvent` Schema and Impact Level Definitions

---

### Part VII — Communication Layer

[**22. WebSocket Server** *(legacy / dormant — see banner)*](developer-manual/dm-22-websocket-server.md)
22.1 `WebSocketServer` Architecture — `websockets` Library, Event-Bus Integration
22.2 Event Type Registry — All 21 Subscribed Event Types
22.3 `_on_event` Handler — Serialization and Concurrent Broadcast
22.4 Client Handshake Protocol — Holiday Seeding and `UOA_STATUS` on Connect
22.5 `_broadcast` with Graceful Disconnect Handling (BrokenPipeError, ConnectionClosed)
22.6 `serialize` and `serialize_price_tick` — Event-to-JSON Schema Contract
22.7 `WS_PORT` Configuration and `ping_interval` / `ping_timeout` Tuning

---

### Part VIII — Frontend Architecture *(legacy / optional — see banner)*

[**23. React Application Structure**](developer-manual/dm-23-react-application-structure.md)
23.1 Tech Stack — React 19, TypeScript, Vite, Lightweight Charts v5, Zustand, Lucide
23.2 `App.tsx` — Layout Orchestration, Data Source Selection, MockOrchestrator Dev Mode
23.3 Component Hierarchy — Header → Central View → Sidebar → Overlay Tree
23.4 CSS Custom Properties — Design Token System (Variables for Theme, Colors, Shadows)
23.5 Responsive Layout — Drawer Pattern for Mobile Sidebar

[**24. DataSource Abstraction Layer**](developer-manual/dm-24-datasource-abstraction-layer.md)
24.1 `DataSource` Interface — `subscribe` / `publish` Contract
24.2 `EventType` Registry — Canonical String Keys for All 21 Event Types
24.3 `WebSocketDataSource` — Exponential Backoff Reconnection with Jitter
24.4 Connection State Machine (CONNECTING → CONNECTED → DISCONNECTED → RECONNECTING)
24.5 `MockDataSource` and `MockOrchestrator` — Development Without a Backend
24.6 Mock Fixture Generators — How Each Indicator's Test Data Is Synthesized
24.7 `DataSourceContext` — React Context Provider and `useDataSource` Hook

[**25. State Management (Zustand Store)**](developer-manual/dm-25-state-management.md)
25.1 Store Architecture — Three Slices: UI, Chart, UOA
25.2 UI Slice — Theme Persistence and Panel Collapse State via `localStorage`
25.3 Chart Slice — Threshold, Time Window, Marker Sizes, Visibility Flags, Key Level Filters
25.4 UOA Slice — Event Ring Buffer (100-Event Cap), Filter State, Deduplication Guard
25.5 `localStorage` Key Namespace Convention (`booksmart:*`)
25.6 Zustand Selector Pattern — Minimizing Re-Renders

[**26. PriceChart and Overlay System**](developer-manual/dm-26-pricechart-overlay-system.md)
26.1 Lightweight Charts v5 Integration — `createChart`, `addSeries`, `LineSeries`
26.2 Theme-Driven Chart Rebuild — CSS Variable Extraction on Theme Toggle
26.3 `ChartContext` — Sharing `chartRef`, `seriesRef`, `containerRef` with Overlay Children
26.4 Overlay Layer Architecture — Named z-Index Slots (`OVERLAY_LAYER_IDS`)
26.5 `CanvasTooltipManager` — Singleton Hit-Area Registry and Priority Resolution
26.6 Trade → Price Line Pipeline — Monotonic Time Enforcement and Deduplication
26.7 Resize Observer — Chart Dimension Sync with Container
26.8 `subscribeVisibleLogicalRangeChange` → Zustand `timeWindow` (16ms Debounce)
26.9 Chart Settings Popover — Controlled Inputs for All Tunable Overlay Parameters

---

### Part IX — API Integration

[**27. AI Provider Integrations**](developer-manual/dm-27-ai-provider-integrations.md)
27.1 `BaseProvider` Interface and `AIResponse` Schema
27.2 `ProviderManager` — Registration, Preference, and Fallback Chain
27.3 Provider Implementations (Claude, Grok, Gemini, DeepSeek, OpenRouter)
27.4 API Key Configuration

[**28. Telegram Integration**](developer-manual/dm-28-telegram-integration.md)
28.1 Supergroup Topic-Thread Architecture (14 threads: Monitoring, UOA, Briefs, Signals, Buy/Sell, VPIN, Liquidity, Key Levels, Delta, Spoofing, Hedging, Large Trades, Absorption, News)
28.2 `BookSmartBot` — Construction and Lifecycle
28.3 Outbound Broadcast Methods
28.4 Runtime-Mutable Inputs (Inbound Thread Messages)
28.5 Scheduled Snapshot Loops
28.6 Event-Driven Telegram Fan-Out
28.7 Brief Generation Triggers
28.8 Configuration

[**29. NATS Feed and C# Bridge**](developer-manual/dm-29-nats-feed-and-bridge.md)
29.1 Architecture Overview — C# Sidecar + NATS + Python
29.2 NATS Subject Routing
29.3 `NormalizedTick` MessagePack Wire Format
29.4 Command Channel — `rithmic.command` JSON Protocol
29.5 Bridge Health Tracking
29.6 Shared NATS Connection

[**30. Database Layer**](developer-manual/dm-30-database-layer.md)
30.1 Dual-Database Design — TimescaleDB for Metrics, SQLite for Options
30.2 Alembic Migrations
30.3 Options Repository — SQLite Schema and Async Access
30.4 Configuration

---

### Part X — Data Pipelines

[**31. Data Recording and Replay**](developer-manual/dm-31-data-recording-and-replay.md)
31.1 Killzone JSONL Recording
31.2 `ReplayFeed` — Replaying JSONL Recordings
31.3 `ReplayOptionsFeed` — Replaying Options Chain Recordings
31.4 Replay Feed Activation

[**32. Monitoring and Alerting**](developer-manual/dm-32-monitoring-and-alerting.md)
32.1 `MonitoringService` — Metric Collection and Threshold Rules
32.2 `MetricsRegistry` — Gauge and Counter Store
32.3 Watchdog Process
32.4 Heartbeat Telegram Message Format

[**33. APScheduler Job Registry**](developer-manual/dm-33-apscheduler-job-registry.md)
33.1 Scheduler Configuration
33.2 Registered Jobs
33.3 Pre-Killzone Brief Date-Job Pattern
33.4 What Drives Signal and Snapshot Cadences (Not APScheduler)
33.5 Failure Isolation

---

### Part XI — Configuration & Environment

[**34. Configuration Reference**](developer-manual/dm-34-configuration-reference.md)
34.1 Configuration Classes
34.2 Root `Settings` Variables
34.3 Manual Brief Trigger Variables
34.4 AI Provider Variables
34.5 Options Variables
34.6 Telegram Variables
34.7 NATS Feed Variables
34.8 Rithmic Bridge (C# Sidecar) Variables
34.9 WebSocket Server Variables (Legacy / Dormant)
34.10 Reserved / Not-Yet-Wired
34.11 `data_root` Convention

---

### Part XII — Security Assumptions

[**35. Security Model**](developer-manual/dm-35-security-model.md)
35.1 Secret Management — `.env` File, `.gitignore`, No Hardcoding
35.2 WebSocket Server — No Authentication
35.3 Database Credentials
35.4 C# Bridge — Rithmic API Credentials
35.5 Telegram Bot Token
35.6 Frontend — No Secrets in Client Code

---

### Part XIII — Deployment & Operations

[**36. Deployment Guide**](developer-manual/dm-36-deployment-guide.md)
36.1 Docker Compose Service Topology
36.2 Service Configuration
36.3 Health Checks
36.4 Startup Sequence
36.5 Running the Frontend
36.6 First-Time Setup

[**37. Logging and Observability**](developer-manual/dm-37-logging-and-observability.md)
37.1 Python — `structlog` Structured Logging
37.2 C# Bridge — Serilog JSON Format Alignment
37.3 Log Volume Management
37.4 Observability — No External Telemetry

---

### Part XIV — Testing

[**38. Testing Strategy**](developer-manual/dm-38-testing-strategy.md)
38.1 Test Layout
38.2 NATS-Dependent Test Skipping
38.3 Async Test Patterns
38.4 Fixtures — Options Chain JSON
38.5 E2E Pipeline Tests
38.6 Running Tests

[**39. Adding New Indicators**](developer-manual/dm-39-adding-new-indicators.md)
39.1 Overview — The Seven Integration Points
39.2 Step 1 — Define the Event Type
39.3 Step 2 — Write the Calculator
39.4 Step 3 — Subscribe in `main.py`
39.5 Step 4 — Register the Event Type
39.6 Step 5 — Add the Serializer
39.7 Step 6 — Add to Context Engine
39.8 Step 7 — Frontend Integration
