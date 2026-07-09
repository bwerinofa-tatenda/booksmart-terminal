# Mock Data, Chart UX, Session Activity, and Demo Mode Report

Date: 2026-04-21

## Executive summary

This workstream took the frontend from a partially wired mock path with missing event coverage and several chart-rendering issues to a self-contained, demo-ready mock environment.

The work fell into four main areas:

1. Completing mock-data coverage so the frontend can run fully populated without the backend.
2. Fixing chart and panel issues including trade-marker alignment, bar-chart zoom behavior, heatmap persistence, and UOA layout.
3. Making the mock flow session-aware so GC activity changes across the ET trading day.
4. Adding a demo-mode config switch that disconnects the realistic session schedule and forces all features to surface within roughly ten minutes.

Final verification status:

- `npx tsc -b --noEmit`: clean
- `npm run lint`: clean
- `npm test`: 82 / 82 passing

---

## 1. Mock data hookup and missing stream coverage

### Frontend mock toggle

File:

- `client/src/App.tsx`

Changes:

- Added `VITE_USE_MOCK` handling.
- Mock mode now defaults to enabled when unset.
- WebSocket mode is only used when `VITE_USE_MOCK=false` and `VITE_WS_URL` is provided.
- In mock mode, connection status is set to `connected` immediately so the UI behaves like a live session.

Effect:

- The frontend can be run independently of the backend.
- The app is usable out of the box in local development and demos.

### New unusual options activity mock stream

File:

- `client/src/services/mocks/fixtures/UOAGenerator.ts`

Changes:

- Added a dedicated UOA generator.
- Emits realistic-looking unusual options flow with weighted severities and signal types.
- Generates strikes around live mock spot, variable DTE, flow size, premium, and alert-style metadata.
- Later updated to use session-scaled cadence so options flow is denser during active windows.

Effect:

- The UOA panel is now always populated in mock mode.
- The flow feels materially closer to actual intraday options activity.

### New options status keepalive generator

File:

- `client/src/services/mocks/fixtures/OptionsStatusGenerator.ts`

Changes:

- Added periodic `OPTIONS_STATUS` publishing for the options feed header / status UX.

Effect:

- The UI no longer has blank or stale options-status surfaces when running purely on mock data.

### Mock orchestration wiring

File:

- `client/src/services/mocks/MockOrchestrator.ts`

Changes:

- Registered `UOAGenerator` and `OptionsStatusGenerator` with the orchestrator.
- Ensured constructor, start, and stop lifecycles manage the full mock suite.

Effect:

- The new streams participate in the mock environment just like the pre-existing generators.

### Environment documentation

File:

- `client/.env.example`

Changes:

- Documented `VITE_USE_MOCK`.
- Documented `VITE_WS_URL` behavior.
- Later documented `VITE_MOCK_DEMO_MODE`.

---

## 2. Chart and panel fixes

### Trade markers now sit on the price line

File:

- `client/src/services/mocks/fixtures/TradeEventGenerator.ts`

Problem:

- Large-trade markers were sometimes vertically misaligned because the overlay was snapping to the most recent `PRICE_TICK`, while a `TRADE` could arrive first with a newer price.

Fix:

- Changed publish order so `PRICE_TICK` is emitted before `TRADE` for the same mock tick.

Effect:

- Large-trade bubbles align with the live price line consistently.

### Bar-chart zoom anchoring fixed

File:

- `client/src/components/charts/PriceChart.tsx`

Problem:

- When there was not enough bar data, the visible range could anchor incorrectly and hide or misframe the last bar.
- Zoom sensitivity was also supposed to reflect the viewing timeframe rather than the bar aggregation period.

Fix:

- Anchored the visible range to the effective last bar end rather than only the rounded bar bucket timestamp.
- Audited the bar path and ensured bar timeframe selection only appears when bar mode is active.

Effect:

- Bars remain visible and framed correctly.
- Viewing timeframe behavior is more intuitive.

### Heatmap persistence and usability improved

Files:

- `client/src/components/charts/overlays/DepthRingBuffer.ts`
- `client/src/components/charts/PriceChart.tsx`
- `client/src/components/charts/overlays/LiquidityHeatmap.tsx`

Problem:

- The heatmap did not feel persistent enough for resting-order visualization.
- There was no quick toggle directly in the chart toolbar.

Fix:

- Increased the heatmap ring-buffer capacity from `1200` to `7200` snapshots.
- Added a direct chart-toolbar toggle for heatmap visibility.
- Verified the overlay continues to render continuously updated resting-depth state.

Effect:

- The heatmap now behaves like a persistent resting-liquidity display rather than a short-lived flash.
- It is easier to enable and disable while exploring the chart.

### UOA panel layout uses the full width

File:

- `client/src/components/panels/UnusualOptionsActivity.tsx`

Problem:

- The UOA grid left significant unused space due to fixed pixel columns.

Fix:

- Replaced fixed-width columns with flexible `fr`-based grid sizing.

Effect:

- The panel content spreads cleanly across the available width.
- The table is easier to scan.

### Spoof / pull / stack markers now render where they make sense

File:

- `client/src/services/mocks/fixtures/LiquidityDynamicsGenerator.ts`

Problem:

- Stacking, spoofing, and pulling markers were often placed at implausible price levels relative to the current market.

Fix:

- Made marker placement type-aware and side-aware.
- `SPOOF` and `PULLING` stay near the touch.
- `STACKING` is placed farther away to represent resting walls.
- Buy-side events are kept below price; sell-side events are kept above price.

Effect:

- Liquidity-dynamics overlays read much more realistically.

### Marker frequencies reduced for realism

Files:

- `client/src/services/mocks/fixtures/LiquidityGenerator.ts`
- `client/src/services/mocks/fixtures/LiquidityDynamicsGenerator.ts`
- `client/src/services/mocks/fixtures/AbsorptionGenerator.ts`
- `client/src/services/mocks/fixtures/TradeEventGenerator.ts`

Changes:

- Reduced marker cadence and event density across spoof/pull/stack, absorption, key levels, and large trades.
- Reduced small-trade sizes and large-trade base probability.

Effect:

- The chart is less crowded.
- Marker density is closer to plausible market structure.

### Mock price levels updated to current GC regime

Files:

- `client/src/services/mocks/fixtures/TradeEventGenerator.ts`
- `client/src/services/mocks/fixtures/HedgingPressureGenerator.ts`

Changes:

- Updated base mock pricing and wall ranges from older GC levels to the current higher price regime around `4850`.

Effect:

- Mock visuals no longer feel obviously stale.

---

## 3. Session-aware GC activity model

### New session-activity helper

Files:

- `client/src/services/mocks/sessionActivity.ts`
- `client/src/services/mocks/sessionActivity.test.ts`

Purpose:

- Centralized all time-of-day activity logic for GC in ET using `America/New_York`.
- Handles weekend closure, daily break, Asian session, London open, London/NY overlap, midday, COMEX settle, and NY afternoon.

Exports:

- `getSessionActivity(now?)`
- `scaleCadence(baseMs, now?)`
- `sampleScaledCadence(minMs, maxMs, now?)`

Representative windows:

- Asian session: quieter
- London open: higher activity
- London/NY overlap: peak activity
- COMEX settle: short spike
- Daily break: very quiet
- Weekend: near-closed behavior

Effect:

- There is now a single source of truth for activity scaling.
- Future generators can plug into the same model without re-implementing schedule logic.

### Session-aware trade generation

File:

- `client/src/services/mocks/fixtures/TradeEventGenerator.ts`

Changes:

- Replaced the fixed interval with variable session-scaled cadence.
- Price evolution now uses elapsed real wall-clock time so the GBM process stays coherent under varying emission intervals.
- Volatility scales with session activity.
- Large-trade probability scales up during busier windows.

Effect:

- Tape speed and bar movement now change across the day.
- The price process feels more natural than a fixed-cadence loop.

### Session-aware liquidity and absorption cadence

Files:

- `client/src/services/mocks/fixtures/LiquidityGenerator.ts`
- `client/src/services/mocks/fixtures/LiquidityDynamicsGenerator.ts`
- `client/src/services/mocks/fixtures/AbsorptionGenerator.ts`

Changes:

- Routed their scheduling through `sampleScaledCadence(...)`.

Effect:

- Liquidity markers, spoof/pull/stack events, and absorption bubbles cluster during active sessions and thin out during quiet ones.

### Session-aware depth-wall generation

File:

- `client/src/services/mocks/fixtures/DepthSnapshotGenerator.ts`

Changes:

- Kept the fast depth snapshot publish rate for visual continuity.
- Scaled wall-spawn chance by session activity.

Effect:

- Heatmap structure becomes denser during active windows while remaining continuously updated.

### Session-aware options flow cadence

File:

- `client/src/services/mocks/fixtures/UOAGenerator.ts`

Changes:

- Scaled UOA emission cadence using the same session activity multiplier.

Effect:

- Options flow feels busier during the most relevant periods of the GC day.

### Session-activity tests

File:

- `client/src/services/mocks/sessionActivity.test.ts`

Coverage included:

- London/NY overlap
- COMEX settle
- Daily break
- Asian session
- Weekend closure
- Cadence-scaling math

Effect:

- The time-window model is deterministic and protected against regression.

---

## 4. Demo mode for showcasing every feature quickly

### New demo-mode switch

Files:

- `client/src/services/mocks/demoMode.ts`
- `client/src/services/mocks/demoMode.test.ts`

Purpose:

- Provide a config switch that disconnects the realistic session-aware mock flow from the actual wall clock and forces a dense demo profile.
- Intended for demonstrations, recordings, and product walkthroughs.

Core behavior:

- Exposes `setDemoMode(...)` and `isDemoMode()`.
- Uses `DEMO_MULTIPLIER = 3.0`.
- Emits a console breadcrumb when toggled.

### Session model short-circuit in demo mode

File:

- `client/src/services/mocks/sessionActivity.ts`

Changes:

- When demo mode is enabled, `getSessionActivity()` returns a fixed open, high-activity profile labeled `Demo Mode`.

Effect:

- All session-aware generators automatically speed up regardless of whether it is overnight, during the daily break, or on the weekend.

### Explicit demo overrides for slower generators

Files:

- `client/src/services/mocks/fixtures/HedgingPressureGenerator.ts`
- `client/src/services/mocks/fixtures/DeltaGenerator.ts`
- `client/src/services/mocks/fixtures/MarketBriefGenerator.ts`

Changes:

- Added demo-mode interval overrides:
  - Hedging pressure: `15 min` -> `30 s`
  - Delta / CVD updates: `5 min` -> `20 s`
  - Market briefs: `10 min` -> `2 min`

Reason:

- These generators do not naturally speed up enough from the session multiplier alone, but they still need to surface during a short demo run.

Effect:

- Slow panels also participate in the ten-minute showcase window.

### App boot wiring for demo mode

File:

- `client/src/App.tsx`

Changes:

- Added support for `VITE_MOCK_DEMO_MODE`.
- Reads the env var before starting the `MockOrchestrator`.
- Resets demo mode on unmount.

Effect:

- Demo mode is controlled entirely through configuration.
- No code change is required to switch between realistic session flow and demo flow.

### Demo-mode environment docs

File:

- `client/.env.example`

Changes:

- Added usage notes for `VITE_MOCK_DEMO_MODE`.
- Documented that it is intended to surface all features quickly, including absorption, liquidity markers, spoof/pull/stack, depth walls, UOA, hedging shifts, CVD updates, and market briefs.

### Demo-mode test coverage

File:

- `client/src/services/mocks/demoMode.test.ts`

Coverage included:

- Default state is off.
- Toggle on / off behavior.
- Console logging on transitions.
- Session short-circuit during weekend and daily-break timestamps.
- Return to normal session schedule when disabled.
- `scaleCadence(...)` respects the demo multiplier.

---

## 5. Files created

- `client/src/services/mocks/fixtures/UOAGenerator.ts`
- `client/src/services/mocks/fixtures/OptionsStatusGenerator.ts`
- `client/src/services/mocks/sessionActivity.ts`
- `client/src/services/mocks/sessionActivity.test.ts`
- `client/src/services/mocks/demoMode.ts`
- `client/src/services/mocks/demoMode.test.ts`
- `docs/changelog-2026-04-21-mock-data-session-demo-report.md`

## 6. Files modified

- `client/src/App.tsx`
- `client/.env.example`
- `client/src/services/mocks/MockOrchestrator.ts`
- `client/src/services/mocks/fixtures/TradeEventGenerator.ts`
- `client/src/services/mocks/fixtures/LiquidityGenerator.ts`
- `client/src/services/mocks/fixtures/LiquidityDynamicsGenerator.ts`
- `client/src/services/mocks/fixtures/AbsorptionGenerator.ts`
- `client/src/services/mocks/fixtures/DepthSnapshotGenerator.ts`
- `client/src/services/mocks/fixtures/HedgingPressureGenerator.ts`
- `client/src/services/mocks/fixtures/DeltaGenerator.ts`
- `client/src/services/mocks/fixtures/MarketBriefGenerator.ts`
- `client/src/components/charts/PriceChart.tsx`
- `client/src/components/charts/overlays/DepthRingBuffer.ts`
- `client/src/components/charts/overlays/DepthRingBuffer.test.ts`
- `client/src/components/charts/overlays/LiquidityHeatmap.tsx`
- `client/src/components/panels/UnusualOptionsActivity.tsx`

---

## 7. Verification run

Commands executed successfully:

- `npx tsc -b --noEmit`
- `npm test`
- `npm run lint`

Result:

- Typecheck clean
- Lint clean
- 82 / 82 tests passing

---

## 8. Operational usage

### Normal realistic mock mode

Use:

```env
VITE_USE_MOCK=true
VITE_MOCK_DEMO_MODE=false
```

Behavior:

- Mock activity follows the GC ET session schedule.
- Quiet overnight periods, active overlap windows, subdued daily break, near-closed weekend behavior.

### Demo mode

Use:

```env
VITE_USE_MOCK=true
VITE_MOCK_DEMO_MODE=true
```

Behavior:

- Session-aware realism is bypassed.
- Activity is forced to a dense, high-visibility flow so all markers and panels surface quickly.
- Intended for demos, recordings, and stakeholder walkthroughs.

### Live backend mode

Use:

```env
VITE_USE_MOCK=false
VITE_WS_URL=ws://localhost:8765
```

Behavior:

- Mock orchestration is skipped.
- The frontend uses the backend WebSocket data source.

---

## 9. Outcome

At the end of this cascade, the frontend supports three practical operating modes:

1. Full mock mode for everyday development.
2. Realistic session-aware mock mode for higher-fidelity behavior.
3. Demo mode for compressing the full feature set into a short showcase run.

This leaves the application in a much stronger state for development, validation, demos, and UX iteration without depending on backend availability.
