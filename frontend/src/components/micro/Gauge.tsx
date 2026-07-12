import { useEffect, useRef } from 'react';
import { useCanvasSize, type CanvasSize } from '../../lib/useCanvasSize';
import { readChartTokens } from '../../lib/colors';
import { useThemeVersion } from '../../theme/theme';
import './micro.css';

export interface GaugeProps {
  /** Left micro-label (e.g. "PRESSURE · SHORT"). */
  label: string;
  /** Right value label (e.g. "+0.31"). */
  valueLabel?: string;
  /** Fill fraction 0..1 (clamped). */
  value: number;
  color?: 'bull' | 'bear' | 'accent';
}

function draw(canvas: HTMLCanvasElement, size: CanvasSize, value: number, color: NonNullable<GaugeProps['color']>): void {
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
  const fill = color === 'bear' ? t.bear : color === 'accent' ? t.accent : t.bull;
  const pct = Math.max(0, Math.min(1, value));

  // 5px track
  ctx.beginPath();
  ctx.roundRect(0, 0, W, H, 2);
  ctx.fillStyle = t.bg3;
  ctx.fill();
  // fill
  if (pct > 0) {
    ctx.beginPath();
    ctx.roundRect(0, 0, Math.max(2, W * pct), H, 2);
    ctx.fillStyle = fill;
    ctx.fill();
  }
}

/** Gauge (§3.4): 5px track + fill with a micro-label row above. */
export function Gauge({ label, valueLabel, value, color = 'bull' }: GaugeProps) {
  const ref = useRef<HTMLCanvasElement>(null);
  const size = useCanvasSize(ref);
  const themeVersion = useThemeVersion();

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas || size.width < 2 || size.height < 1) return;
    draw(canvas, size, value, color);
  }, [size, value, color, themeVersion]);

  return (
    <div className="gauge">
      <div className="gaugelab">
        <span>{label}</span>
        {valueLabel !== undefined && <span>{valueLabel}</span>}
      </div>
      <canvas ref={ref} className="micro" style={{ height: 5 }} aria-hidden="true" />
    </div>
  );
}
