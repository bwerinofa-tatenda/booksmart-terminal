import { useEffect, useRef } from 'react';
import { useCanvasSize, type CanvasSize } from '../../lib/useCanvasSize';
import { readChartTokens, withAlpha } from '../../lib/colors';
import { useThemeVersion } from '../../theme/theme';
import './micro.css';

export interface LadderRow {
  strike: number;
  /** Signed value (net GEX); positive → bull side, negative → bear side. */
  value: number;
}

export interface LadderBarsProps {
  rows: readonly LadderRow[];
  /** Wall strikes annotated in the gutter. */
  callWall?: number;
  putWall?: number;
  /** Zero-gamma level: dash-dot line at its interpolated position. */
  zeroGamma?: number;
  height?: number;
  decimals?: number;
}

const MONO = '8.5px "JetBrains Mono Variable", ui-monospace, monospace';

/** y for a zero-gamma price on the rows' ORDINAL axis, or null if unplaceable.
 *
 * Rows are equal-height bands whatever their strikes, so a price is placed by
 * interpolating between the band centres of the two rows that bracket it, and
 * clamped to the end row when it sits outside the ladder. Strike-linear
 * placement reads correctly only on an evenly-spaced ladder (D-A4.1).
 */
export function zeroGammaY(
  sortedDescending: readonly LadderRow[],
  price: number | undefined,
  height: number,
): number | null {
  const n = sortedDescending.length;
  if (price === undefined || !Number.isFinite(price) || n < 2) return null;
  const rowH = height / n;
  const centre = (i: number) => i * rowH + rowH / 2;
  if (price >= sortedDescending[0].strike) return centre(0);
  if (price <= sortedDescending[n - 1].strike) return centre(n - 1);
  for (let i = 0; i < n - 1; i += 1) {
    const hi = sortedDescending[i].strike;
    const lo = sortedDescending[i + 1].strike;
    if (price <= hi && price >= lo) {
      const t = hi === lo ? 0 : (hi - price) / (hi - lo);
      return centre(i) + t * rowH;
    }
  }
  return centre(n - 1);
}

function draw(
  canvas: HTMLCanvasElement,
  size: CanvasSize,
  rows: readonly LadderRow[],
  ann: { callWall?: number; putWall?: number; zeroGamma?: number },
  decimals: number,
): void {
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const dpr = window.devicePixelRatio || 1;
  const W = size.width;
  const H = size.height;
  canvas.width = Math.round(W * dpr);
  canvas.height = Math.round(H * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, W, H);
  if (rows.length === 0) return;

  const t = readChartTokens(canvas);
  const strikeGutter = 52;
  const annGutter = 66;
  const left = strikeGutter;
  const right = W - annGutter;
  const mid = left + (right - left) / 2;
  const maxAbs = Math.max(...rows.map((r) => Math.abs(r.value))) || 1;
  // rows sorted descending by strike, top → bottom
  const sorted = [...rows].sort((a, b) => b.strike - a.strike);
  const rowH = H / sorted.length;
  const barH = Math.max(2, Math.min(9, rowH * 0.62));

  // zero axis
  ctx.strokeStyle = t.line;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(mid, 0);
  ctx.lineTo(mid, H);
  ctx.stroke();

  sorted.forEach((r, i) => {
    const y = i * rowH + rowH / 2;
    const w = (Math.abs(r.value) / maxAbs) * (right - left) * 0.5;
    ctx.fillStyle = withAlpha(r.value >= 0 ? t.bull : t.bear, 0.75);
    if (r.value >= 0) ctx.fillRect(mid, y - barH / 2, Math.max(1, w), barH);
    else ctx.fillRect(mid - Math.max(1, w), y - barH / 2, Math.max(1, w), barH);

    // strike label
    ctx.fillStyle = t.inkMid;
    ctx.font = MONO;
    ctx.textAlign = 'right';
    ctx.fillText(r.strike.toFixed(decimals), strikeGutter - 8, y + 3);

    // wall annotations
    const isCall = ann.callWall !== undefined && r.strike === ann.callWall;
    const isPut = ann.putWall !== undefined && r.strike === ann.putWall;
    if (isCall || isPut) {
      ctx.fillStyle = t.accent;
      ctx.textAlign = 'left';
      ctx.fillText(isCall ? 'CALL WALL' : 'PUT WALL', right + 6, y + 3);
    }
  });

  // zero-gamma dash-dot line at its interpolated position
  const yz = zeroGammaY(sorted, ann.zeroGamma, H);
  if (yz !== null) {
    ctx.save();
    ctx.strokeStyle = t.inkMid;
    ctx.setLineDash([2, 3]);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(left, yz);
    ctx.lineTo(right, yz);
    ctx.stroke();
    ctx.restore();
    ctx.fillStyle = t.inkMid;
    ctx.font = MONO;
    ctx.textAlign = 'left';
    ctx.fillText('ZERO-Γ', right + 6, yz + 3);
  }
}

/** GEX ladder (§3.4): signed horizontal bars around a zero axis with wall + zero-γ annotations. */
export function LadderBars({
  rows,
  callWall,
  putWall,
  zeroGamma,
  height = 180,
  decimals = 0,
}: LadderBarsProps) {
  const ref = useRef<HTMLCanvasElement>(null);
  const size = useCanvasSize(ref);
  const themeVersion = useThemeVersion();

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas || size.width < 2 || size.height < 2) return;
    draw(canvas, size, rows, { callWall, putWall, zeroGamma }, decimals);
  }, [size, rows, callWall, putWall, zeroGamma, decimals, themeVersion]);

  return <canvas ref={ref} className="micro" style={{ height }} aria-hidden="true" />;
}
