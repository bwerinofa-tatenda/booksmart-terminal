import { beforeAll, describe, expect, it, vi } from 'vitest';
import { render, waitFor } from '@testing-library/react';
import { Sparkline } from './Sparkline';
import { Gauge } from './Gauge';
import { DepthBar } from './DepthBar';
import { Histogram } from './Histogram';
import { LadderBars } from './LadderBars';

// Give canvases a real layout size so the draw path executes with the ctx stub.
beforeAll(() => {
  vi.spyOn(HTMLCanvasElement.prototype, 'getBoundingClientRect').mockReturnValue({
    width: 300,
    height: 100,
    top: 0,
    left: 0,
    right: 300,
    bottom: 100,
    x: 0,
    y: 0,
    toJSON: () => ({}),
  } as DOMRect);
});

async function expectDrawn(canvas: HTMLCanvasElement) {
  // draw sets the backing-store size to CSS size × DPR (1 in jsdom)
  await waitFor(() => {
    expect(canvas.width).toBe(300);
  });
}

describe('micro-chart kit', () => {
  it('Sparkline renders a canvas and draws without errors', async () => {
    const { container } = render(<Sparkline data={[1, 2, -1, 4, 3]} />);
    const canvas = container.querySelector('canvas');
    expect(canvas).not.toBeNull();
    if (canvas) await expectDrawn(canvas);
  });

  it('Sparkline tolerates short/empty data', () => {
    const { container, rerender } = render(<Sparkline data={[]} />);
    rerender(<Sparkline data={[1]} />);
    expect(container.querySelector('canvas')).not.toBeNull();
  });

  it('Gauge renders its label row and canvas', async () => {
    const { container, getByText } = render(
      <Gauge label="PRESSURE · SHORT" valueLabel="+0.31" value={0.65} />,
    );
    expect(getByText('PRESSURE · SHORT')).toBeInTheDocument();
    expect(getByText('+0.31')).toBeInTheDocument();
    const canvas = container.querySelector('canvas');
    if (canvas) await expectDrawn(canvas);
  });

  it('Gauge clamps out-of-range values without crashing', () => {
    render(<Gauge label="X" value={7} />);
    render(<Gauge label="Y" value={-3} />);
  });

  it('DepthBar renders bid/ask labels and canvas', async () => {
    const { container, getByText } = render(
      <DepthBar bidPct={58} bidLabel="BID 58%" askLabel="42% ASK" />,
    );
    expect(getByText('BID 58%')).toBeInTheDocument();
    expect(getByText('42% ASK')).toBeInTheDocument();
    const canvas = container.querySelector('canvas');
    if (canvas) await expectDrawn(canvas);
  });

  it('Histogram draws bins with POC/VA markers', async () => {
    const bins = [
      { price: 4190, volume: 100 },
      { price: 4189, volume: 900 },
      { price: 4188, volume: 400 },
    ];
    const { container } = render(<Histogram bins={bins} poc={4189} vah={4190} val={4188} />);
    const canvas = container.querySelector('canvas');
    expect(canvas).not.toBeNull();
    if (canvas) await expectDrawn(canvas);
  });

  it('Histogram tolerates empty bins', () => {
    const { container } = render(<Histogram bins={[]} />);
    expect(container.querySelector('canvas')).not.toBeNull();
  });

  it('LadderBars draws signed rows with wall + zero-γ annotations', async () => {
    const rows = [
      { strike: 4220, value: 2.1 },
      { strike: 4200, value: 0.7 },
      { strike: 4165, value: -1.4 },
    ];
    const { container } = render(
      <LadderBars rows={rows} callWall={4220} putWall={4165} zeroGamma={4186} />,
    );
    const canvas = container.querySelector('canvas');
    expect(canvas).not.toBeNull();
    if (canvas) await expectDrawn(canvas);
  });

  it('LadderBars tolerates empty rows', () => {
    const { container } = render(<LadderBars rows={[]} />);
    expect(container.querySelector('canvas')).not.toBeNull();
  });
});
