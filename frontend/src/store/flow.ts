import { create } from 'zustand';
import type { ProductId } from '../products/registry';

/**
 * Flow-dashboard app-session state (§5 P5). Holds the per-product "PRIOR SESSION"
 * CVD captured client-side at the last session-boundary crossing (no wire source
 * exists for it). NOT persisted — it resets on a full reload and stays "—" until
 * one session rollover has been observed this app session, per the pin.
 *
 * A rollover is a `KILLZONE_UPDATE.name` change: at that moment the latest
 * `full_session_cvd` seen (the ending session's running total) becomes the prior.
 */
export interface FlowState {
  /** Captured prior-session `full_session_cvd` per product (`null` until a rollover). */
  priorSessionCvd: Partial<Record<ProductId, number>>;
  /** Internal: last observed session name per product (rollover detector). */
  lastSession: Partial<Record<ProductId, string>>;
  /** Internal: latest `full_session_cvd` per product (the value captured on rollover). */
  latestFullCvd: Partial<Record<ProductId, number>>;
  /** Record the latest live `full_session_cvd` for a product. */
  noteFullCvd: (product: ProductId, value: number) => void;
  /** Record the current session name; a change captures the prior-session CVD. */
  noteSession: (product: ProductId, name: string) => void;
}

export const useFlowStore = create<FlowState>((set) => ({
  priorSessionCvd: {},
  lastSession: {},
  latestFullCvd: {},
  noteFullCvd: (product, value) =>
    set((s) => ({ latestFullCvd: { ...s.latestFullCvd, [product]: value } })),
  noteSession: (product, name) =>
    set((s) => {
      const prevName = s.lastSession[product];
      const rolled = prevName !== undefined && prevName !== name;
      const captured = s.latestFullCvd[product];
      const priorSessionCvd =
        rolled && captured !== undefined
          ? { ...s.priorSessionCvd, [product]: captured }
          : s.priorSessionCvd;
      return { priorSessionCvd, lastSession: { ...s.lastSession, [product]: name } };
    }),
}));
