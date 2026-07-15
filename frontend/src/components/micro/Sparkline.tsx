import { useEffect, useRef } from 'react';
import { useCanvasSize, type CanvasSize } from '../../lib/useCanvasSize';
import { readChartTokens, withAlpha } from '../../lib/colors';
import { useThemeVersion } from '../../theme/theme';
import './micro.css';

export interface SparklineProps {
  data: readonly number[];
  /** CSS height in px (width fills the container). */
  height?: number;
  /** 'auto' colors by the endpoint's sign (mockup behavior). */
  color?: 'auto' | 'bull' | 'bear' | 'accent';
}

function draw(canvas: HTMLCanvasElement, size: CanvasSize, data: readonly number[], color: NonNullable<SparklineProps['color']>): void {
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const dpr = window.devicePixelRatio || 1;
  const W = size.width;
  const H = size.height;
  canvas.width = Math.round(W * dpr);
  canvas.height = Math.round(H * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, W, H);
  if (data.length < 2) return;

  const t = readChartTokens(canvas);
  const last = data[data.length - 1];
  const stroke =
    color === 'bull' ? t.bull
    : color === 'bear' ? t.bear
    : color === 'accent' ? t.accent
    : last >= 0 ? t.bull : t.bear;

  const hi = Math.max(...data);
  const lo = Math.min(...data);
  const span = hi - lo || 1;
  const X = (i: number) => (i / (data.length - 1)) * (W - 6) + 3;
  const Y = (v: number) => 3 + ((hi - v) / span) * (H - 8);

  // 1.5px line
  ctx.beginPath();
  data.forEach((v, i) => {
    if (i === 0) ctx.moveTo(X(0), Y(v));
    else ctx.lineTo(X(i), Y(v));
  });
  ctx.strokeStyle = stroke;
  ctx.lineWidth = 1.5;
  ctx.stroke();

  // area gradient fade
  ctx.lineTo(X(data.length - 1), H);
  ctx.lineTo(X(0), H);
  ctx.closePath();
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, withAlpha(stroke, 0.2));
  g.addColorStop(1, withAlpha(stroke, 0));
  ctx.fillStyle = g;
  ctx.fill();

  // endpoint dot
  ctx.beginPath();
  ctx.arc(X(data.length - 1), Y(last), 2.5, 0, Math.PI * 2);
  ctx.fillStyle = stroke;
  ctx.fill();
}

/** Sparkline (§3.4): 1.5px line + endpoint dot + area gradient fade. */
export function Sparkline({ data, height = 46, color = 'auto' }: SparklineProps) {
  const ref = useRef<HTMLCanvasElement>(null);
  const size = useCanvasSize(ref);
  const themeVersion = useThemeVersion();

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas || size.width < 2 || size.height < 2) return;
    draw(canvas, size, data, color);
  }, [size, data, color, themeVersion]);

  return <canvas ref={ref} className="micro" style={{ height }} aria-hidden="true" />;
}
