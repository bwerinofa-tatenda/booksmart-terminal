/**
 * Demo-mode switch for the mock data flow.
 *
 * When enabled:
 *   • The session-activity profile is short-circuited to a fixed high
 *     multiplier (`DEMO_MULTIPLIER`), so every session-scaled generator
 *     (trades, spoof/pull/stack, absorption, liquidity markers, UOA,
 *     depth walls, …) fires at overlap-peak cadence regardless of the
 *     wall-clock time.
 *   • Slow fixed-cadence generators (hedging pressure @ 15 min, delta @
 *     5 min, market brief @ 10 min) switch to a dense demo cadence so
 *     every panel cycles through its visual states within ~10 min.
 *
 * The flag is deliberately a module-level boolean rather than Zustand
 * state: generators instantiated by `MockOrchestrator` are pure TS and
 * shouldn't need a React dependency, and a boolean setter matches the
 * "set once at boot" semantics of the `VITE_MOCK_DEMO_MODE` env var.
 */

let demoModeEnabled = false;

/**
 * Fixed activity multiplier applied when demo mode is on. Chosen so
 * that base cadences (trades, markers, spoofs) collapse to ~1/3 of
 * their normal spacing — frequent enough to cycle every feature on
 * screen within a 10-minute demo, not so fast that the chart becomes
 * unreadable.
 */
export const DEMO_MULTIPLIER = 3.0;

export function setDemoMode(enabled: boolean): void {
  const prev = demoModeEnabled;
  demoModeEnabled = enabled;
  if (prev !== enabled) {
    // Console breadcrumb is the only UX surface — keeps this module
    // free of React deps while still letting operators confirm the
    // toggle flipped when debugging in the browser DevTools.
    console.info(`[mocks] demo mode ${enabled ? 'ENABLED' : 'disabled'}`);
  }
}

export function isDemoMode(): boolean {
  return demoModeEnabled;
}
