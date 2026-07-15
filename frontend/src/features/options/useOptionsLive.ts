/**
 * `useOptionsLive` (§5 P8) — one subscription hub for the Options dashboard.
 * Subscribes the active product's options events and exposes the latest parsed
 * snapshot for the strip chips + every live module:
 *  - OPTIONS_LADDER → the per-DTE buckets (GEX ladder, hedging, 0DTE) + top-level
 *    spot / oi_coverage / gex_basis / basis (LIVE-only — §4.9 GEX exclusion);
 *  - OPTIONS_STATUS → Health FEED;
 *  - UOA           → a rolling, source-local-deduped feed (newest-first, capped);
 *  - UOA_STATUS    → the degraded warn banner + supported_signals.
 *
 * A 1s clock drives the SNAP AGE + the UOA·8h strip count. Source-local dedup on
 * the live `event_id` only (D-H9: live id ≠ history-derived id until P8-0 — cross-
 * source dedup is deferred, FLAGGED). Remounted per product via `key`.
 */

import { useEffect, useRef, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { bool, finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { parseLadderBuckets } from '../../types/guards';
import type { LadderBuckets } from '../../types/events';
import type { ProductId } from '../../products/registry';
import { parseUoaRow, type UoaRow } from './optionsLogic';

const UOA_CAP = 250;

export interface LadderSnapshot {
  buckets: LadderBuckets | null;
  ts: number | null;
  spot: number | null;
  oiCoverage: number | null;
  gexBasis: string | null;
  basis: number | null;
}

export interface OptionsStatusView {
  connected: boolean | null;
  message: string | null;
}

export interface UoaStatusView {
  degraded: boolean;
  message: string | null;
  supportedSignals: readonly string[];
}

export interface OptionsLive {
  ladder: LadderSnapshot;
  optionsStatus: OptionsStatusView | null;
  uoaStatus: UoaStatusView | null;
  uoa: readonly UoaRow[];
  nowMs: number;
}

const EMPTY_LADDER: LadderSnapshot = {
  buckets: null,
  ts: null,
  spot: null,
  oiCoverage: null,
  gexBasis: null,
  basis: null,
};

function parseLadder(ev: Record<string, unknown>): LadderSnapshot {
  return {
    buckets: parseLadderBuckets(ev.buckets),
    ts: finiteNumber(ev.ts),
    spot: finiteNumber(ev.spot),
    oiCoverage: finiteNumber(ev.oi_coverage),
    gexBasis: str(ev.gex_basis),
    basis: finiteNumber(ev.basis),
  };
}

function parseUoaStatus(ev: Record<string, unknown>): UoaStatusView {
  const signals = isArray(ev.supported_signals)
    ? ev.supported_signals.map(str).filter((s): s is string => s !== null)
    : [];
  return {
    degraded: bool(ev.degraded) ?? false,
    message: str(ev.message),
    supportedSignals: signals,
  };
}

export function useOptionsLive(product: ProductId, enabled = true): OptionsLive {
  const ds = useDataSource();
  const [ladder, setLadder] = useState<LadderSnapshot>(EMPTY_LADDER);
  const [optionsStatus, setOptionsStatus] = useState<OptionsStatusView | null>(null);
  const [uoaStatus, setUoaStatus] = useState<UoaStatusView | null>(null);
  const [uoa, setUoa] = useState<readonly UoaRow[]>([]);
  const [nowMs, setNowMs] = useState(() => Date.now());

  // Source-local dedup: live event_id → row. Newest-first; capped.
  const seen = useRef(new Set<string>());

  useEffect(() => {
    if (!enabled) return;
    const unsubs = [
      ds.subscribe(product, 'OPTIONS_LADDER', (ev) => {
        if (isObject(ev)) setLadder(parseLadder(ev));
      }),
      ds.subscribe(product, 'OPTIONS_STATUS', (ev) => {
        if (isObject(ev)) setOptionsStatus({ connected: bool(ev.connected), message: str(ev.message) });
      }),
      ds.subscribe(product, 'UOA_STATUS', (ev) => {
        if (isObject(ev)) setUoaStatus(parseUoaStatus(ev));
      }),
      ds.subscribe(product, 'UOA', (ev) => {
        const row = parseUoaRow(ev);
        if (!row || seen.current.has(row.id)) return; // source-local dedup (D-H9)
        seen.current.add(row.id);
        setUoa((prev) => [row, ...prev].slice(0, UOA_CAP));
      }),
    ];
    return () => {
      for (const u of unsubs) u();
    };
  }, [ds, product, enabled]);

  useEffect(() => {
    if (!enabled) return;
    const id = setInterval(() => setNowMs(Date.now()), 1000);
    return () => clearInterval(id);
  }, [enabled]);

  return { ladder, optionsStatus, uoaStatus, uoa, nowMs };
}
