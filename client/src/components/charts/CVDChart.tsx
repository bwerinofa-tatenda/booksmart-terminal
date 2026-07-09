import { useEffect, useRef, useState, useCallback } from 'react';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import { useStore } from '@/store/index.ts';
import type { DeltaUpdate, TimeframeData } from '@/types/events';

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

const TIMEFRAME_KEYS = ['5m', '10m', '15m', '30m', '1h', '4h'] as const;
const INNER_GAP = 1; // 1px gap between D and R bars within a pair
const MAX_BAR_WIDTH = 24;
const BAR_RADIUS = 2;
const LABEL_FONT_SIZE = 10;
const LABEL_FONT = `${LABEL_FONT_SIZE}px 'JetBrains Mono', 'SF Mono', monospace`;
const TF_LABEL_FONT = `10px 'Inter', system-ui, sans-serif`;
const HEADER_FONT = `12px 'JetBrains Mono', 'SF Mono', monospace`;
const LEGEND_FONT = `11px 'Inter', system-ui, sans-serif`;

const DELTA_MAX = 100;
const DELTA_GRIDLINES = [-75, -50, -25, 25, 50, 75];
const MIN_RETURNS_RANGE = 0.05; // ±0.05%

const LEFT_MARGIN = 34;
const RIGHT_MARGIN = 48; // widened to accommodate right Y-axis labels for returns
const TOP_PADDING = 38;
const BOTTOM_PADDING = 16;
const TF_LABEL_AREA = 16;

// ---------------------------------------------------------------------------
// Color helpers
// ---------------------------------------------------------------------------

function getCssVar(name: string): string {
  return getComputedStyle(document.documentElement)
    .getPropertyValue(name)
    .trim();
}

function hexToRgba(hex: string, alpha: number): string {
  const r = parseInt(hex.slice(1, 3), 16);
  const g = parseInt(hex.slice(3, 5), 16);
  const b = parseInt(hex.slice(5, 7), 16);
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

function cssVarToRgba(varName: string, alpha: number): string {
  const hex = getCssVar(varName);
  if (hex.startsWith('#')) return hexToRgba(hex, alpha);
  return hex; // fallback
}

// ---------------------------------------------------------------------------
// Delta bar color logic
// ---------------------------------------------------------------------------

function getDeltaBarColor(tf: TimeframeData): { color: string; direction: 'up' | 'down' } {
  const total = tf.buy_volume + tf.sell_volume;
  if (total === 0) {
    return { color: getCssVar('--text-tertiary'), direction: 'up' };
  }
  const buyPct = (tf.buy_volume / total) * 100;
  const sellPct = (tf.sell_volume / total) * 100;

  if (buyPct > sellPct) {
    // Buy dominant
    const color = buyPct > 60
      ? getCssVar('--delta-positive')
      : cssVarToRgba('--delta-positive', 0.7);
    return { color, direction: 'up' };
  } else {
    // Sell dominant
    const color = sellPct > 60
      ? getCssVar('--delta-negative')
      : cssVarToRgba('--delta-negative', 0.7);
    return { color, direction: 'down' };
  }
}

// ---------------------------------------------------------------------------
// Returns bar color logic
// ---------------------------------------------------------------------------

function getReturnsBarColor(returnsPct: number): { color: string; direction: 'up' | 'down' } {
  // returnsPct is raw decimal (e.g. 0.0012 means +0.12%)
  const pct = returnsPct * 100; // convert to percentage

  if (pct >= 0) {
    const color = pct > 0.05
      ? getCssVar('--bullish')
      : cssVarToRgba('--bullish', 0.7);
    return { color, direction: 'up' };
  } else {
    const color = pct < -0.05
      ? getCssVar('--bearish')
      : cssVarToRgba('--bearish', 0.7);
    return { color, direction: 'down' };
  }
}

// ---------------------------------------------------------------------------
// Returns percent label
// ---------------------------------------------------------------------------

function getReturnsPctLabel(returnsPct: number): string {
  const pct = returnsPct * 100;
  if (pct < 0) return `(${Math.abs(pct).toFixed(2)}%)`;
  return `${pct.toFixed(2)}%`;
}

// ---------------------------------------------------------------------------
// Rounded-rect path helper (only rounds the outer end away from zero line)
// ---------------------------------------------------------------------------

function drawRoundedBar(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  radius: number,
  direction: 'up' | 'down',
) {
  const r = Math.min(radius, Math.abs(w) / 2, Math.abs(h) / 2);
  if (r <= 0 || h === 0) {
    ctx.fillRect(x, y, w, h);
    return;
  }

  ctx.beginPath();
  if (direction === 'up') {
    // Bar extends upward from zero — round top corners
    ctx.moveTo(x, y + h); // bottom-left (at zero line)
    ctx.lineTo(x, y + r); // left side going up
    ctx.arcTo(x, y, x + r, y, r); // top-left rounded
    ctx.lineTo(x + w - r, y); // top edge
    ctx.arcTo(x + w, y, x + w, y + r, r); // top-right rounded
    ctx.lineTo(x + w, y + h); // right side down to zero
    ctx.closePath();
  } else {
    // Bar extends downward from zero — round bottom corners
    ctx.moveTo(x, y); // top-left (at zero line)
    ctx.lineTo(x + w, y); // top edge
    ctx.lineTo(x + w, y + h - r); // right side going down
    ctx.arcTo(x + w, y + h, x + w - r, y + h, r); // bottom-right rounded
    ctx.lineTo(x + r, y + h); // bottom edge
    ctx.arcTo(x, y + h, x, y + h - r, r); // bottom-left rounded
    ctx.lineTo(x, y); // left side up to zero
    ctx.closePath();
  }
  ctx.fill();
}

// ---------------------------------------------------------------------------
// Alignment colors
// ---------------------------------------------------------------------------

function getAlignmentDotColor(alignment: DeltaUpdate['alignment']): string {
  switch (alignment) {
    case 'ALIGNED_BULLISH': return getCssVar('--bullish');
    case 'ALIGNED_BEARISH': return getCssVar('--bearish');
    case 'MIXED': return getCssVar('--text-tertiary');
  }
}

function getAlignmentLabel(alignment: DeltaUpdate['alignment']): string {
  switch (alignment) {
    case 'ALIGNED_BULLISH': return 'Bullish';
    case 'ALIGNED_BEARISH': return 'Bearish';
    case 'MIXED': return 'Mixed';
  }
}

// ---------------------------------------------------------------------------
// Tooltip state
// ---------------------------------------------------------------------------

interface TooltipInfo {
  visible: boolean;
  x: number;
  y: number;
  lines: string[];
}

// ---------------------------------------------------------------------------
// CVDChart Component
// ---------------------------------------------------------------------------

export default function CVDChart() {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);
  const dataRef = useRef<DeltaUpdate | null>(null);
  const rafRef = useRef<number | null>(null);
  const [tooltip, setTooltip] = useState<TooltipInfo>({ visible: false, x: 0, y: 0, lines: [] });

  const dataSource = useDataSource();
  const timeWindow = useStore((s) => s.timeWindow);

  // -----------------------------------------------------------------------
  // Legend drawing (declared before draw useCallback to satisfy hoisting rules)
  // -----------------------------------------------------------------------
  function drawLegend(
    ctx: CanvasRenderingContext2D,
    rightEdge: number,
    leftEdge: number,
    bullish: string,
    bearish: string,
    returnsPositive: string,
    returnsNegative: string,
    textSecondary: string,
  ) {
    ctx.font = LEGEND_FONT;
    ctx.textBaseline = 'top';

    // "■ Delta (left axis)   ■ Returns (right axis)"
    const deltaLabel = 'Delta (left)';
    const returnsLabel = 'Returns (right)';
    const spacing = 16;
    const swatchSize = 8;
    const swatchGap = 4;

    const returnsLabelWidth = ctx.measureText(returnsLabel).width;
    const deltaLabelWidth = ctx.measureText(deltaLabel).width;

    // Returns section (rightmost)
    const rLabelX = rightEdge - returnsLabelWidth;
    const rSwatch2X = rLabelX - swatchGap - swatchSize / 2;
    const rSwatch1X = rSwatch2X - swatchSize / 2;

    // Delta section
    const dEnd = rSwatch1X - spacing;
    const dLabelX = dEnd - deltaLabelWidth;
    const dSwatch2X = dLabelX - swatchGap - swatchSize / 2;
    const dSwatch1X = dSwatch2X - swatchSize / 2;

    // If legend extends past left edge, hide it entirely
    if (dSwatch1X < leftEdge) return;

    const y = 6;

    // Delta swatch: split bullish/bearish
    ctx.fillStyle = bullish;
    ctx.fillRect(dSwatch1X, y, swatchSize / 2, swatchSize);
    ctx.fillStyle = bearish;
    ctx.fillRect(dSwatch1X + swatchSize / 2, y, swatchSize / 2, swatchSize);

    ctx.fillStyle = textSecondary;
    ctx.textAlign = 'left';
    ctx.fillText(deltaLabel, dLabelX, y - 1);

    // Returns swatch: split violet/amber
    ctx.fillStyle = returnsPositive;
    ctx.fillRect(rSwatch1X, y, swatchSize / 2, swatchSize);
    ctx.fillStyle = returnsNegative;
    ctx.fillRect(rSwatch1X + swatchSize / 2, y, swatchSize / 2, swatchSize);

    ctx.fillStyle = textSecondary;
    ctx.textAlign = 'left';
    ctx.fillText(returnsLabel, rLabelX, y - 1);
  }

  // -----------------------------------------------------------------------
  // Draw function
  // -----------------------------------------------------------------------
  const draw = useCallback(() => {
    const canvas = canvasRef.current;
    const container = containerRef.current;
    if (!canvas || !container) return;

    const dpr = window.devicePixelRatio || 1;
    const rect = container.getBoundingClientRect();
    const W = rect.width;
    const H = rect.height;

    canvas.width = W * dpr;
    canvas.height = H * dpr;
    canvas.style.width = `${W}px`;
    canvas.style.height = `${H}px`;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.scale(dpr, dpr);
    ctx.clearRect(0, 0, W, H);

    const data = dataRef.current;

    // ---- CSS var colors ----
    const textSecondary = getCssVar('--text-secondary');
    const textTertiary = getCssVar('--text-tertiary');
    const borderSubtle = getCssVar('--border-subtle');
    const bullish = getCssVar('--bullish');
    const bearish = getCssVar('--bearish');
    const deltaPositive = getCssVar('--delta-positive');
    const deltaNegative = getCssVar('--delta-negative');
    const returnsPositive = getCssVar('--returns-positive');
    const returnsNegative = getCssVar('--returns-negative');

    // ---- Chart area ----
    const chartLeft = LEFT_MARGIN;
    const chartRight = W - RIGHT_MARGIN;
    const chartTop = TOP_PADDING;
    const chartBottom = H - BOTTOM_PADDING - TF_LABEL_AREA;
    const chartWidth = chartRight - chartLeft;
    const chartHeight = chartBottom - chartTop;
    const zeroY = chartTop + chartHeight / 2;

    // ---- Compute returns scale ----
    let maxAbsReturns = MIN_RETURNS_RANGE;
    if (data) {
      for (const key of TIMEFRAME_KEYS) {
        const tf = data.timeframes[key];
        const absPct = Math.abs(tf.returns_pct * 100);
        if (absPct > maxAbsReturns) maxAbsReturns = absPct;
      }
    }
    const returnsRange = maxAbsReturns; // ±returnsRange

    // ---- Helper: delta value → y pixel ----
    function deltaToY(pct: number): number {
      // pct in -100..+100, up is positive
      const ratio = pct / DELTA_MAX; // -1..+1
      return zeroY - ratio * (chartHeight / 2);
    }

    // ---- Draw gridlines (delta) ----
    ctx.strokeStyle = borderSubtle;
    ctx.lineWidth = 1;
    ctx.setLineDash([]);
    for (const g of DELTA_GRIDLINES) {
      const y = deltaToY(g);
      ctx.beginPath();
      ctx.moveTo(chartLeft, y);
      ctx.lineTo(chartRight, y);
      ctx.stroke();
    }

    // ---- Draw zero line ----
    ctx.strokeStyle = textTertiary;
    ctx.lineWidth = 1;
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.moveTo(chartLeft, zeroY);
    ctx.lineTo(chartRight, zeroY);
    ctx.stroke();

    // ---- Left y-axis labels (delta) ----
    ctx.font = LABEL_FONT;
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = textSecondary;

    const deltaLabels = [100, 75, 50, 25, 0, -25, -50, -75, -100];
    for (const val of deltaLabels) {
      const y = deltaToY(val);
      const label = val === 0 ? '0%' : val < 0 ? `(${Math.abs(val)})` : `${val}`;
      ctx.fillText(label, chartLeft - 6, y);
    }

    // ---- Right y-axis labels (returns) ----
    ctx.font = LABEL_FONT;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = textSecondary;

    const returnsAxisLabels = [returnsRange, returnsRange / 2, 0, -returnsRange / 2, -returnsRange];
    for (const val of returnsAxisLabels) {
      const ratio = returnsRange === 0 ? 0 : val / returnsRange;
      const y = zeroY - ratio * (chartHeight / 2);
      const label =
        val === 0
          ? '0%'
          : val < 0
            ? `(${Math.abs(val).toFixed(2)}%)`
            : `${val.toFixed(2)}%`;
      ctx.fillText(label, chartRight + 6, y);
    }

    // ---- Draw bars ----
    if (!data) return;

    const numGroups = TIMEFRAME_KEYS.length;
    // Dynamic bar width: fill the full chart width
    const availableForBarsInit = chartWidth - numGroups * INNER_GAP;
    const BAR_WIDTH = Math.min(Math.floor(availableForBarsInit / (numGroups * 2 + (numGroups - 1))), MAX_BAR_WIDTH);
    const pairWidth = BAR_WIDTH * 2 + INNER_GAP;
    const GROUP_GAP = numGroups > 1
      ? Math.max(2, Math.floor((chartWidth - numGroups * pairWidth) / (numGroups - 1)))
      : 0;
    const startX = chartLeft;

    for (let i = 0; i < TIMEFRAME_KEYS.length; i++) {
      const key = TIMEFRAME_KEYS[i];
      const tf = data.timeframes[key];

      const groupX = startX + i * (pairWidth + GROUP_GAP);
      const deltaX = groupX;
      const returnsX = groupX + BAR_WIDTH + INNER_GAP;

      // ---- Delta bar ----
      const { color: deltaColor, direction: deltaDir } = getDeltaBarColor(tf);
      const total = tf.buy_volume + tf.sell_volume;
      const dominantPctValue = total === 0 ? 0 : Math.max(tf.buy_volume, tf.sell_volume) / total * 100;

      // Delta bar height: map dominant_pct (50..100) to 0..chartHeight/2
      const deltaBarRatio = Math.min(Math.max((dominantPctValue - 50) / 50, 0), 1);
      const deltaBarHeight = deltaBarRatio * (chartHeight / 2);

      if (deltaBarHeight > 0) {
        ctx.fillStyle = deltaColor;
        if (deltaDir === 'up') {
          drawRoundedBar(ctx, deltaX, zeroY - deltaBarHeight, BAR_WIDTH, deltaBarHeight, BAR_RADIUS, 'up');
        } else {
          drawRoundedBar(ctx, deltaX, zeroY, BAR_WIDTH, deltaBarHeight, BAR_RADIUS, 'down');
        }

      }

      // ---- Returns bar ----
      const returnsPctDisplay = tf.returns_pct * 100; // e.g. 0.12
      const { color: returnsColor, direction: returnsDir } = getReturnsBarColor(tf.returns_pct);
      const returnsBarRatio = Math.min(Math.abs(returnsPctDisplay) / returnsRange, 1);
      const returnsBarHeight = returnsBarRatio * (chartHeight / 2);

      if (returnsBarHeight > 0.5) {
        ctx.fillStyle = returnsColor;
        if (returnsDir === 'up') {
          drawRoundedBar(ctx, returnsX, zeroY - returnsBarHeight, BAR_WIDTH, returnsBarHeight, BAR_RADIUS, 'up');
        } else {
          drawRoundedBar(ctx, returnsX, zeroY, BAR_WIDTH, returnsBarHeight, BAR_RADIUS, 'down');
        }

      }

      // ---- Timeframe label below pair ----
      ctx.font = TF_LABEL_FONT;
      ctx.fillStyle = textTertiary;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      ctx.fillText(key, groupX + pairWidth / 2, chartBottom + 4);
    }

    // ---- Top-left: Session CVD + Alignment ----
    const sessionCvd = data.session_cvd;
    const cvdColor = sessionCvd >= 0 ? bullish : bearish;

    ctx.font = HEADER_FONT;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'top';
    ctx.fillStyle = cvdColor;
    const cvdText = sessionCvd < 0
      ? `Session CVD: (${Math.abs(sessionCvd).toFixed(0)})`
      : `Session CVD: ${sessionCvd.toFixed(0)}`;
    ctx.fillText(cvdText, chartLeft + 4, 4);

    // Alignment indicator
    const alignDotColor = getAlignmentDotColor(data.alignment);
    const alignLabel = getAlignmentLabel(data.alignment);
    const alignY = 18;

    // Dot
    ctx.beginPath();
    ctx.arc(chartLeft + 9, alignY + 6, 4, 0, Math.PI * 2);
    ctx.fillStyle = alignDotColor;
    ctx.fill();

    // Label
    ctx.font = HEADER_FONT;
    ctx.fillStyle = textSecondary;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'top';
    ctx.fillText(`Alignment: ${alignLabel} (${data.alignment_score.toFixed(2)})`, chartLeft + 18, alignY);

    // ---- Top-right: Legend ----
    drawLegend(ctx, chartRight - 4, chartLeft, deltaPositive, deltaNegative, returnsPositive, returnsNegative, textSecondary);
  }, []);

  // -----------------------------------------------------------------------
  // Hit-test for tooltip on mouse move
  // -----------------------------------------------------------------------
  const handleMouseMove = useCallback(
    (e: React.MouseEvent<HTMLCanvasElement>) => {
      const canvas = canvasRef.current;
      const container = containerRef.current;
      const data = dataRef.current;
      if (!canvas || !container || !data) {
        setTooltip((prev) => (prev.visible ? { ...prev, visible: false } : prev));
        return;
      }

      const rect = container.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;

      const W = rect.width;
      const H = rect.height;
      const chartLeft = LEFT_MARGIN;
      const chartRight = W - RIGHT_MARGIN;
      const chartTop = TOP_PADDING;
      const chartBottom = H - BOTTOM_PADDING - TF_LABEL_AREA;
      const chartWidth = chartRight - chartLeft;

      const numGroups = TIMEFRAME_KEYS.length;
      const availableForBarsInit = chartWidth - numGroups * INNER_GAP;
      const BAR_WIDTH = Math.min(Math.floor(availableForBarsInit / (numGroups * 2 + (numGroups - 1))), MAX_BAR_WIDTH);
      const pairWidth = BAR_WIDTH * 2 + INNER_GAP;
      const GROUP_GAP = numGroups > 1
        ? Math.max(2, Math.floor((chartWidth - numGroups * pairWidth) / (numGroups - 1)))
        : 0;
      const startX = chartLeft;

      for (let i = 0; i < TIMEFRAME_KEYS.length; i++) {
        const key = TIMEFRAME_KEYS[i];
        const tf = data.timeframes[key];
        const groupX = startX + i * (pairWidth + GROUP_GAP);
        const deltaX = groupX;
        const returnsX = groupX + BAR_WIDTH + INNER_GAP;

        // Check delta bar
        if (mx >= deltaX && mx <= deltaX + BAR_WIDTH && my >= chartTop && my <= chartBottom) {
          setTooltip({
            visible: true,
            x: mx,
            y: my,
            lines: [
              key,
              `Buy Vol: ${tf.buy_volume.toLocaleString()}`,
              `Sell Vol: ${tf.sell_volume.toLocaleString()}`,
              `Delta: ${tf.delta.toLocaleString()}`,
              `Rate: ${tf.delta_rate.toFixed(2)}`,
              `Bias: ${tf.bias}`,
            ],
          });
          return;
        }

        // Check returns bar
        if (mx >= returnsX && mx <= returnsX + BAR_WIDTH && my >= chartTop && my <= chartBottom) {
          setTooltip({
            visible: true,
            x: mx,
            y: my,
            lines: [
              key,
              `Returns: ${getReturnsPctLabel(tf.returns_pct)}`,
              `Delta: ${tf.delta.toLocaleString()}`,
              `Bias: ${tf.bias}`,
            ],
          });
          return;
        }
      }

      setTooltip((prev) => (prev.visible ? { ...prev, visible: false } : prev));
    },
    [],
  );

  const handleMouseLeave = useCallback(() => {
    setTooltip((prev) => (prev.visible ? { ...prev, visible: false } : prev));
  }, []);

  // -----------------------------------------------------------------------
  // Subscribe to DeltaUpdate events
  // -----------------------------------------------------------------------
  useEffect(() => {
    const unsub = dataSource.subscribe<DeltaUpdate>(EventType.DELTA, (event) => {
      dataRef.current = event;
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      rafRef.current = requestAnimationFrame(() => draw());
    });

    return () => {
      unsub();
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [dataSource, draw]);

  // -----------------------------------------------------------------------
  // Redraw on timeWindow change (chart sync)
  // -----------------------------------------------------------------------
  useEffect(() => {
    if (rafRef.current) cancelAnimationFrame(rafRef.current);
    rafRef.current = requestAnimationFrame(() => draw());
  }, [timeWindow, draw]);

  // -----------------------------------------------------------------------
  // Resize observer
  // -----------------------------------------------------------------------
  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const ro = new ResizeObserver(() => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      rafRef.current = requestAnimationFrame(() => draw());
    });
    ro.observe(container);
    return () => ro.disconnect();
  }, [draw]);

  // -----------------------------------------------------------------------
  // Render
  // -----------------------------------------------------------------------
  return (
    <div
      ref={containerRef}
      style={{
        position: 'relative',
        width: '100%',
        height: '100%',
        overflow: 'hidden',
      }}
    >
      <canvas
        ref={canvasRef}
        style={{ display: 'block', width: '100%', height: '100%' }}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
      />

      {/* Tooltip */}
      {tooltip.visible && (
        <CVDTooltip
          x={tooltip.x}
          y={tooltip.y}
          lines={tooltip.lines}
          containerRef={containerRef}
        />
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Tooltip component
// ---------------------------------------------------------------------------

function CVDTooltip({
  x,
  y,
  lines,
  containerRef,
}: {
  x: number;
  y: number;
  lines: string[];
  containerRef: React.RefObject<HTMLDivElement | null>;
}) {
  const container = containerRef.current;
  // eslint-disable-next-line react-hooks/refs
  if (!container) return null;

  // eslint-disable-next-line react-hooks/refs
  const rect = container.getBoundingClientRect();
  const flipX = x > rect.width - 200;
  const flipY = y < 80;

  const left = flipX ? x - 12 : x + 12;
  const top = flipY ? y + 8 : y - 8;

  return (
    <div
      style={{
        position: 'absolute',
        left,
        top,
        transform: `translate(${flipX ? '-100%' : '0'}, ${flipY ? '0' : '-100%'})`,
        zIndex: 8,
        background: 'var(--bg-elevated)',
        border: '1px solid var(--border-subtle)',
        borderRadius: 8,
        padding: '8px 12px',
        boxShadow: 'var(--shadow-elevated)',
        pointerEvents: 'none',
        whiteSpace: 'nowrap',
      }}
    >
      {lines.map((line, i) => (
        <div
          key={i}
          className="font-mono"
          style={{
            fontSize: i === 0 ? 12 : 11,
            fontWeight: i === 0 ? 700 : 400,
            color: i === 0 ? 'var(--text-primary)' : 'var(--text-secondary)',
            lineHeight: 1.5,
          }}
        >
          {line}
        </div>
      ))}
    </div>
  );
}
