import { useStore } from "@/store";
import type { SignalModel } from "@/types/events";

// useLatestSignal — the single most-recent signal from the canonical history
// store. The store keeps signals newest-first (mergeNewestFirst sorts by
// timestamp), so the newest live SIGNAL_CREATED frame sits at index 0. Returns
// null until at least one signal exists.
//
// Used by SuiteContribution to build the Signal-Lab jump target (Phase 8 ships
// the link fallback; the structured contribution ledger is deferred to 8b).
export function useLatestSignal(): SignalModel | null {
  return useStore((s) => (s.signals.length > 0 ? s.signals[0] : null));
}
