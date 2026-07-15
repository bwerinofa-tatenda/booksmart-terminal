import { useEffect, useRef } from 'react';
import { useCanvasSize, type CanvasSize } from '../../lib/useCanvasSize';
import { mixHex, readChartTokens } from '../../lib/colors';
import { useThemeVersion } from '../../theme/theme';
import './micro.css';

export interface DepthBarProps {
  /** Bid share in percent, 0..100. */
  bidPct: number;
  /** Optional label row under the bar (e.g. "BID 58% · 12.4k" / "9.0k · 42% ASK"). */
  bidLabel?: string;
  askLabel?: string;
}

function draw(canvas: HTMLCanvasElement, size: CanvasSize, bidPct: number): void {
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const dpr = window.devicePixelRatio || 1;
  const W = size.width;
  const H = size.height;
  canvas.width = Math.round(W * dpr);
  canvas.height = Math.round(H * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, W, H);

  const t = readChartTokens(canvas);
  // mockup: color-mix(in srgb, var(--bull|--bear) 55%, var(--bg1)) with a 2px surface gap
  const bidFill = mixHex(t.bg1, t.bull, 0.55);
  const askFill = mixHex(t.bg1, t.bear, 0.55);
  const pct = Math.max(0, Math.min(100, bidPct));
  const gap = 2;
  const split = ((W - gap) * pct) / 100;

  // outer corners rounded, gap edges square (mockup: rounded container + flex gap)
  ctx.beginPath();
  ctx.roundRect(0, 0, split, H, [3, 0, 0, 3]);
  ctx.fillStyle = bidFill;
  ctx.fill();
  ctx.beginPath();
  ctx.roundRect(split + gap, 0, W - split - gap, H, [0, 3, 3, 0]);
  ctx.fillStyle = askFill;
  ctx.fill();
}

/** Depth bar (§3.4): two-tone bid/ask split with a 2px surface gap. */
export function DepthBar({ bidPct, bidLabel, askLabel }: DepthBarProps) {
  const ref = useRef<HTMLCanvasElement>(null);
  const size = useCanvasSize(ref);
  const themeVersion = useThemeVersion();

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas || size.width < 4 || size.height < 1) return;
    draw(canvas, size, bidPct);
  }, [size, bidPct, themeVersion]);

  return (
    <div className="depthbar">
      <canvas ref={ref} className="micro" style={{ height: 14 }} aria-hidden="true" />
      {(bidLabel !== undefined || askLabel !== undefined) && (
        <div className="dlabels">
          <span className="up">{bidLabel}</span>
          <span className="dn">{askLabel}</span>
        </div>
      )}
    </div>
  );
}
