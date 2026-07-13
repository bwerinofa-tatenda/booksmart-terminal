/**
 * `useChartController` (§2.5) — creates/destroys the `ChartController` from the
 * ChartPage's DOM refs. StrictMode-idempotent: the controller (and its engine's
 * listeners/observers) is created in the effect and destroyed in cleanup, so the
 * dev double-mount leaves exactly ONE live controller (v1 double-subscribe lesson).
 * The controller owns ALL render internals — React only holds the null→instance
 * handle so consumers (data/history hooks, toolbar) can call into it.
 */

import { useEffect, useState, type RefObject } from 'react';
import { ChartController } from './ChartController';

export interface ChartControllerRefs {
  canvasRef: RefObject<HTMLCanvasElement | null>;
  wrapRef: RefObject<HTMLElement | null>;
  gutterRef: RefObject<HTMLElement | null>;
}

export function useChartController(refs: ChartControllerRefs): ChartController | null {
  const { canvasRef, wrapRef, gutterRef } = refs;
  const [controller, setController] = useState<ChartController | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const wrap = wrapRef.current;
    const gutter = gutterRef.current;
    if (!canvas || !wrap || !gutter) return;
    const c = new ChartController({ canvas, wrap, gutter });
    // Canonical create-external-resource-in-effect: the controller owns the
    // engine's listeners/observers with cleanup, so it is created here and
    // exposed via state (a single null→instance transition, not a loop).
    setController(c);
    return () => {
      c.destroy();
      setController(null);
    };
  }, [canvasRef, wrapRef, gutterRef]);

  return controller;
}
