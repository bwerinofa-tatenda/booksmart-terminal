/**
 * LargeTradeMarkers — pure marker→drawable math (Phase 6).
 *
 * Split out of the React component so the sqrt-scaling + threshold filtering +
 * (time, price) anchoring can be unit-tested without React / LWC, and so the
 * component file only exports a component (react-refresh hygiene).
 */
import type { Drawable } from "./DrawingPrimitive";

export interface TradeMarker {
  trade_id: string;
  /** Adjusted (monotonic) unix seconds. */
  timestamp: number;
  price: number;
  volume: number;
  side: "BUY" | "SELL";
}

const OPACITY = 0.85;

function sqrtDiameter(
  volume: number,
  minVol: number,
  maxVol: number,
  minPx: number,
  maxPx: number,
): number {
  if (maxVol <= minVol) return (minPx + maxPx) / 2;
  const t =
    (Math.sqrt(volume) - Math.sqrt(minVol)) /
    (Math.sqrt(maxVol) - Math.sqrt(minVol));
  const clamped = Math.max(0, Math.min(1, t));
  return minPx + clamped * (maxPx - minPx);
}

/**
 * Build the marker drawables from accumulated markers. One `marker` drawable per
 * above-threshold trade, anchored at the trade's logical (timestamp, price) —
 * the value the DrawingPrimitive re-projects each paint.
 */
export function buildMarkerDrawables(
  markers: TradeMarker[],
  threshold: number,
  ltmMin: number,
  ltmMax: number,
  bullishColor: string,
  bearishColor: string,
): Drawable[] {
  const displayed = markers.filter((m) => m.volume >= threshold);
  if (displayed.length === 0) return [];

  let minVol = Infinity;
  let maxVol = -Infinity;
  for (const m of displayed) {
    if (m.volume < minVol) minVol = m.volume;
    if (m.volume > maxVol) maxVol = m.volume;
  }

  return displayed.map((m) => {
    const diameter = sqrtDiameter(m.volume, minVol, maxVol, ltmMin, ltmMax);
    return {
      id: m.trade_id,
      kind: "marker" as const,
      anchors: [{ time: m.timestamp, price: m.price }],
      color: m.side === "BUY" ? bullishColor : bearishColor,
      radius: diameter / 2,
      opacity: OPACITY,
    };
  });
}
