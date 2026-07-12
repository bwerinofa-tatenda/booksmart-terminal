import { useEffect, useRef } from 'react';
import { useCanvasSize, type CanvasSize } from '../../lib/useCanvasSize';
import { readChartTokens, withAlpha } from '../../lib/colors';
import { useThemeVersion } from '../../theme/theme';
import './micro.css';

export interface HistogramBin {
  price: number;
  volume: number;
}

export interface HistogramProps {
  /** Volume-profile bins; rendered top (max price) → bottom (min price). */
  bins: readonly HistogramBin[];
  poc?: number;
  vah?: number;
  val?: number;
  /** CSS height in px. */
  height?: number;
  /** Price display precision for the marker labels. */
  decimals?: number;
}

function draw(
  canvas: HTMLCanvasElement,
  size: CanvasSize,
  bins: readonly HistogramBin[],
  markers: { poc?: number; vah?: number; val?: number },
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
  if (bins.length === 0) return;

  const t = readChartTokens(canvas);
  const labelGutter = 74;
  const barsW = W - labelGutter;
  const maxVol = Math.max(...bins.map((b) => b.volume)) || 1;
  const prices = bins.map((b) => b.price);
  const hi = Math.max(...prices);
  const lo = Math.min(...prices);
  const span = hi - lo || 1;
  const rowH = H / bins.length;
  const y = (price: number) => ((hi - price) / span) * (H - rowH) + rowH / 2;

  // volume bars (recessive)
  ctx.fillStyle = withAlpha(t.inkMid, 0.35);
  for (const b of bins) {
    const w = Math.max(1, (b.volume / maxVol) * barsW);
    ctx.fillRect(0, y(b.price) - Math.max(1, rowH * 0.36), w, Math.max(2, rowH * 0.72));
  }

  // POC / VA markers
  const marker = (price: number, color: string, dash: number[], label: string) => {
    const Y = y(price);
    ctx.save();
    ctx.strokeStyle = color;
    ctx.setLineDash(dash);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, Y);
    ctx.lineTo(barsW, Y);
    ctx.stroke();
    ctx.restore();
    ctx.fillStyle = t.inkLow;
    ctx.font = '8.5px "JetBrains Mono Variable", ui-monospace, monospace';
    ctx.textAlign = 'left';
    ctx.fillText(`${label} ${price.toFixed(decimals)}`, barsW + 6, Y + 3);
  };
  if (markers.poc !== undefined) marker(markers.poc, t.accent, [], 'POC');
  if (markers.vah !== undefined) marker(markers.vah, withAlpha(t.inkMid, 0.8), [3, 3], 'VAH');
  if (markers.val !== undefined) marker(markers.val, withAlpha(t.inkMid, 0.8), [3, 3], 'VAL');
}

/** Volume-profile histogram (§3.4): horizontal volume bars + POC/VA markers. */
export function Histogram({ bins, poc, vah, val, height = 160, decimals = 1 }: HistogramProps) {
  const ref = useRef<HTMLCanvasElement>(null);
  const size = useCanvasSize(ref);
  const themeVersion = useThemeVersion();

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas || size.width < 2 || size.height < 2) return;
    draw(canvas, size, bins, { poc, vah, val }, decimals);
  }, [size, bins, poc, vah, val, decimals, themeVersion]);

  return <canvas ref={ref} className="micro" style={{ height }} aria-hidden="true" />;
}
