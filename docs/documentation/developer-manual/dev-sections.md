# Developer Manual — As-Built Section Index

> ⚠️ **STALE AS OF 2026-07-30 — this manual describes the pre-relaunch system.**
> Every section below was written against a **single-product, GC-only** architecture. The
> **2026-07-20 relaunch** replaced that with **three product processes (GC, ES, NQ) on a shared
> spine** — one TimescaleDB, one NATS, one Rithmic bridge, three application containers — where GC
> runs `live`/`enforce` and ES and NQ run `observe` mode with shadow emission. Anything here that
> says "single instrument", "tuned for GC", or names a threshold without naming a product is
> describing a system that no longer exists.
>
> **Authoritative instead:** `docs/work-inventory.md` for current state and open work;
> `config/templates/{gc,es,nq}-draft.yaml` for the per-product values the runtime actually reads;
> `config/profiles/` for how a process selects its template.
>
> Not yet revised. Whether these 40 files are rewritten or retired is an open ruling (#142).

This is the as-built index of the Developer Manual. It supersedes earlier "writing queue" plans whose section numbering diverged from the files actually shipped.

## Part I — System Architecture
- 1 — `dm-01-architectural-overview.md`
- 2 — `dm-02-core-infrastructure.md`

## Part II — Data Feeds
- 3 — `dm-03-feed-abstraction-layer.md`
- 4 — `dm-04-nats-feed-rithmic-bridge.md`
- 5 — `dm-05-simulator-feeds.md`

## Part III — Market Indicators
- 6 — `dm-06-indicator-design-patterns.md`
- 7 — `dm-07-absorption-detector.md`
- 8 — `dm-08-delta-tracker.md`
- 9 — `dm-09-buysell-program-detection.md`
- 10 — `dm-10-liquidity-analytics.md`
- 11 — `dm-11-vpin-calculator.md`

## Part IV — Options Analytics
- 12 — `dm-12-options-engine-architecture.md`
- 13 — `dm-13-options-data-providers.md`
- 14 — `dm-14-greeks-and-valuation.md`
- 15 — `dm-15-uoa-detection-pipeline.md`

## Part V — AI Pipeline
- 16 — `dm-16-two-stage-ai-architecture.md`
- 17 — `dm-17-context-engine.md`
- 18 — `dm-18-prompt-builder.md`
- 19 — `dm-19-provider-manager.md`

## Part VI — Killzones & Calendar
- 20 — `dm-20-killzone-scheduler.md`
- 21 — `dm-21-economic-calendar.md`

## Part VII — Communication Layer (legacy / dormant)
- 22 — `dm-22-websocket-server.md` *(WebSocket server is preserved in source but not started by the default Telegram-first runtime — see banner)*

## Part VIII — Frontend Architecture (legacy / optional)
- 23 — `dm-23-react-application-structure.md`
- 24 — `dm-24-datasource-abstraction-layer.md`
- 25 — `dm-25-state-management.md`
- 26 — `dm-26-pricechart-overlay-system.md`

## Part IX — API Integration
- 27 — `dm-27-ai-provider-integrations.md`
- 28 — `dm-28-telegram-integration.md`
- 29 — `dm-29-nats-feed-and-bridge.md`
- 30 — `dm-30-database-layer.md`

## Part X — Data Pipelines
- 31 — `dm-31-data-recording-and-replay.md` *(recording subsystem is reserved/not implemented; replay feeds are functional — see §31.1)*
- 32 — `dm-32-monitoring-and-alerting.md`
- 33 — `dm-33-apscheduler-job-registry.md`

## Part XI — Configuration & Environment
- 34 — `dm-34-configuration-reference.md`

## Part XII — Security Assumptions
- 35 — `dm-35-security-model.md`

## Part XIII — Deployment & Operations
- 36 — `dm-36-deployment-guide.md`
- 37 — `dm-37-logging-and-observability.md`

## Part XIV — Testing & Extension
- 38 — `dm-38-testing-strategy.md`
- 39 — `dm-39-adding-new-indicators.md`

---

**Total: 39 sections.** The `table-of-contents.md` at the documentation root is the primary entry point with hyperlinked sub-section listings.
