/**
 * The new intel page's tests (K36, K49 to K54, M1, M19, W8, W9, W12, W14 to W17).
 *
 * Only `Date` is faked; the waits run on real timers.
 */

import { useEffect, useState } from 'react';
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { ProductContext } from '../../products/productContext';
import { useConnectionStore } from '../../store/connection';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import type { FakeDataSource, ReplyFn } from '../../test/shellHarness';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import type { ProductFacts } from '../../types/hello';
import { IntelPage } from './IntelPage';
import { useSpecialistCache } from './specialists/specialistCache';
import { C1000, C1100, findingRow, fullRun, leanRun, NOW_S, NY_CAL, serve } from './testFixtures';

const FACTS: ProductFacts = {
  ...MOCK_PRODUCT_FACTS.gc,
  contract: 'GCZ6',
  market_hours: { ...NY_CAL },
};

type FactsSetter = (f: ProductFacts | null) => void;

/**
 * The page's own product provider (N58): `renderShell`'s `rerender` would drop the
 * providers, so `Host` holds the facts in state and hands its setter to the test.
 */
function Host({
  initial,
  onSetter,
}: {
  initial: ProductFacts | null;
  onSetter: (s: FactsSetter) => void;
}) {
  const [facts, setFacts] = useState<ProductFacts | null>(initial);
  useEffect(() => {
    onSetter(setFacts);
  }, [onSetter]);
  return (
    <ProductContext.Provider
      value={{ active: 'gc', section: 'intel', facts: { gc: facts }, closes: {} }}
    >
      <IntelPage />
    </ProductContext.Provider>
  );
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] });
  vi.setSystemTime(NOW_S * 1000);
  useSpecialistCache.getState().clear();
});

afterEach(() => {
  vi.useRealTimers();
  useConnectionStore.getState().reset();
  vi.restoreAllMocks();
});

const DEFAULT_FINDINGS = [...C1000.findings, ...C1100.findings];
const DEFAULT_FUSIONS = [C1000.fusion, C1100.fusion];

/** The three 30m runs the default outlook list serves, oldest first. */
interface RunEntry {
  id: number;
  closeS: number;
  over: Record<string, unknown>;
}

const RUNS: readonly RunEntry[] = [
  { id: 1, closeS: 1_790_949_600, over: { permission: 'SHORT' } },
  { id: 2, closeS: 1_790_951_400, over: {} },
  { id: 3, closeS: 1_790_953_200, over: {} },
];

/** A parked reply is a promise the test never settles. */
const PARKED: ReplyFn = () => new Promise(() => {});

/** A rejected reply, the shape the pager's failure log names. */
const REJECTED = () =>
  Promise.reject(
    Object.assign(new Error('boom'), { name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9' }),
  );

interface OpenOver {
  /** A list of rows is served through `serve`; a function is the reply itself. */
  findings?: Record<string, unknown>[] | ReplyFn;
  fusions?: Record<string, unknown>[] | ReplyFn;
  /** Replaces `RUNS`. */
  runs?: readonly RunEntry[];
  /** Replaces the reply of `outlook_runs`. */
  outlookReply?: ReplyFn;
  /** Replaces `FACTS`, and may be null. */
  facts?: ProductFacts | null;
  /** `false` for no primed frame; otherwise the fields replace the frame's. */
  market?: false | Record<string, unknown>;
}

/** One read of `domain`: the pager's window opens at NOW_S + 300. */
function reads(ds: FakeDataSource, domain: string): number {
  return ds.requests.filter(
    (r) => r.action === 'get_history' && r.params?.domain === domain && r.params?.before === 1_790_954_520,
  ).length;
}

async function open(over: OpenOver = {}): Promise<{ ds: FakeDataSource; setFacts: FactsSetter }> {
  const ds = createFakeDataSource();
  const findings = over.findings ?? DEFAULT_FINDINGS;
  ds.setHistoryReply('specialist_findings', Array.isArray(findings) ? serve(findings) : findings);
  const fusions = over.fusions ?? DEFAULT_FUSIONS;
  ds.setHistoryReply('fusion_panels', Array.isArray(fusions) ? serve(fusions) : fusions);
  const runs = over.runs ?? RUNS;
  ds.setHistoryReply(
    'outlook_runs',
    over.outlookReply ?? serve(runs.map((entry) => leanRun(entry.id, '30m', entry.closeS, entry.over))),
  );
  ds.setReply('get_outlook_run', (params: Record<string, unknown> | undefined) => {
    const entry = runs.find((r) => r.id === Number(params?.id));
    return entry === undefined
      ? { run: null }
      : { run: fullRun(entry.id, '30m', entry.closeS, entry.over) };
  });
  ds.setReply('get_specialist_cadence', { cadence: 'hour' });
  ds.setReply('generate_outlook', { accepted: true, running_frame: null });
  if (over.market !== false) {
    ds.prime('gc', 'KILLZONE_UPDATE', {
      eventType: 'KILLZONE_UPDATE',
      ts: NOW_S,
      name: 'NEW_YORK',
      ...(over.market ?? {}),
    });
  }
  const box: { setFacts?: FactsSetter } = {};
  const initial = over.facts !== undefined ? over.facts : FACTS;
  renderShell(
    <Host
      initial={initial}
      onSetter={(s) => {
        box.setFacts = s;
      }}
    />,
    { ds },
  );
  await screen.findByRole('group', { name: 'Specialist run cadence' });
  const setFacts = box.setFacts;
  if (setFacts === undefined) throw new Error('Host never handed over its facts setter');
  return { ds, setFacts };
}

describe('IntelPage', () => {
  it('the strip holds the title, the cadence switch, the stepper and the run in force', async () => {
    await open();
    expect(screen.getByText('INTEL')).toBeInTheDocument();
    const cadence = screen.getByRole('group', { name: 'Specialist run cadence' });
    await waitFor(() =>
      expect(within(cadence).getByRole('button', { name: 'ON THE HOUR' })).toHaveAttribute(
        'aria-pressed',
        'true',
      ),
    );
    expect(screen.getByRole('button', { name: 'Earlier close' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Later close' })).toBeInTheDocument();
    expect(screen.getByText('11:00 NY')).toBeInTheDocument();
    expect(screen.getByText('15:00Z · hourly run')).toBeInTheDocument();
  });

  it('live, the later-close button is off and the pill is the only LIVE', async () => {
    await open();
    expect(await screen.findByRole('button', { name: 'Later close' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Earlier close' })).toBeEnabled();
    expect(screen.getByText('LIVE')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'RETURN TO LIVE' })).toBeNull();
    expect(screen.queryByText(/^VIEWING/)).toBeNull();
  });

  it('the right column draws the run in force', async () => {
    // The state text is not DEFER, so the one DEFER in the card is the vote chip.
    await open({
      findings: DEFAULT_FINDINGS.map((row) =>
        row.state === 'DEFER' ? { ...row, state: 'CHAIN_STALE' } : row,
      ),
    });
    const svi = await screen.findByRole('region', { name: 'svi' });
    for (const name of ['liquidity', 'large_trades', 'options', 'cumulative_delta', 'candles', 'Fusion', 'Cycles']) {
      expect(screen.getByRole('region', { name })).toBeInTheDocument();
    }
    expect(within(svi).getByText('▼ SHORT')).toBeInTheDocument();
    expect(within(screen.getByRole('region', { name: 'options' })).getByText('DEFER')).toBeInTheDocument();
    expect(screen.getByRole('region', { name: 'Fusion' })).toHaveTextContent('dominant ▼ SHORT');
    expect(screen.getByText('24 columns · from THU 1 OCT 11:00 NY')).toBeInTheDocument();
  });

  it.each([
    ['a model stored on every finding', true],
    ['the default rows, which store no model', false],
  ])('the engine chip is the model that the run stored (%s)', async (_label, modelled) => {
    const over: OpenOver = modelled
      ? {
          findings: [...C1000.findings, ...C1100.findings].map((row) => ({
            ...row,
            model: 'mech-dimensions-v1',
          })),
        }
      : {};
    await open(over);
    const fusion = await screen.findByRole('region', { name: 'Fusion' });
    if (modelled) {
      expect(fusion).toHaveTextContent('mech-dimensions-v1');
    } else {
      expect(fusion.textContent ?? '').toMatch(/COHERENT$/);
    }
  });

  it('Earlier close opens the close before, and the page says so', async () => {
    await open();
    fireEvent.click(await screen.findByRole('button', { name: 'Earlier close' }));
    await screen.findByText('10:00 NY');
    expect(screen.getByText('14:00Z · hourly run')).toBeInTheDocument();
    expect(screen.getByText('VIEWING FRI 2 · 10:00 NY CLOSE')).toBeInTheDocument();
    const svi = await screen.findByRole('region', { name: 'svi' });
    await waitFor(() => expect(within(svi).getByText('▲ LONG')).toBeInTheDocument());
    const grid = screen.getByRole('region', { name: 'Cycles' });
    expect(
      within(grid).getByRole('button', { name: 'Open the 10:00 New York close' }),
    ).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByRole('button', { name: 'Later close' })).toBeEnabled();
  });

  it("at a past close RETURN TO LIVE takes the pill's place", async () => {
    await open();
    fireEvent.click(await screen.findByRole('button', { name: 'Earlier close' }));
    const back = await screen.findByRole('button', { name: 'RETURN TO LIVE' });
    expect(screen.queryByText('LIVE')).toBeNull();
    fireEvent.click(back);
    await screen.findByText('LIVE');
    expect(screen.queryByRole('button', { name: 'RETURN TO LIVE' })).toBeNull();
    expect(screen.getByText('11:00 NY')).toBeInTheDocument();
    expect(screen.queryByText(/^VIEWING/)).toBeNull();
  });

  it('Later close steps forward, and the last step is the live view', async () => {
    await open();
    fireEvent.click(await screen.findByRole('button', { name: 'Earlier close' }));
    await screen.findByRole('button', { name: 'RETURN TO LIVE' });
    fireEvent.click(screen.getByRole('button', { name: 'Later close' }));
    await waitFor(() =>
      expect(screen.queryByRole('button', { name: 'RETURN TO LIVE' })).toBeNull(),
    );
    expect(screen.getByRole('button', { name: 'Later close' })).toBeDisabled();
  });

  it('Escape returns to live', async () => {
    await open();
    fireEvent.click(await screen.findByRole('button', { name: 'Earlier close' }));
    await screen.findByRole('button', { name: 'RETURN TO LIVE' });
    fireEvent.keyDown(document, { key: 'a' });
    expect(screen.getByRole('button', { name: 'RETURN TO LIVE' })).toBeInTheDocument();
    fireEvent.keyDown(document, { key: 'Escape' });
    await waitFor(() =>
      expect(screen.queryByRole('button', { name: 'RETURN TO LIVE' })).toBeNull(),
    );
  });

  it('the first column turns the earlier-close button off', async () => {
    await open();
    fireEvent.click(
      within(await screen.findByRole('group', { name: 'Cycle frame' })).getByRole('button', {
        name: '30m',
      }),
    );
    fireEvent.click(await screen.findByRole('button', { name: 'Open the 23:30 New York close' }));
    await screen.findByText('VIEWING THU 1 · 23:30 NY CLOSE');
    await waitFor(() =>
      expect(screen.getByRole('button', { name: 'Earlier close' })).toBeDisabled(),
    );
  });

  it('a close with no run in force says so on the strip, the cards and the FUSION line', async () => {
    await open();
    fireEvent.click(
      within(await screen.findByRole('group', { name: 'Cycle frame' })).getByRole('button', {
        name: '30m',
      }),
    );
    fireEvent.click(await screen.findByRole('button', { name: 'Open the 23:30 New York close' }));
    await screen.findByText('no specialist run in force');
    const svi = screen.getByRole('region', { name: 'svi' });
    expect(within(svi).getByText('no reading')).toBeInTheDocument();
    expect(
      within(screen.getByRole('region', { name: 'Fusion' })).getByText(
        'no fused panel for this cycle',
      ),
    ).toBeInTheDocument();
    expect(screen.getByText('No stored answer for the 05:30 SAST close.')).toBeInTheDocument();
  });

  it('a change of grain keeps the close that is open, or moves to the one before', async () => {
    await open();
    fireEvent.click(await screen.findByRole('button', { name: 'Earlier close' }));
    await screen.findByText('VIEWING FRI 2 · 10:00 NY CLOSE');
    const frame = await screen.findByRole('group', { name: 'Cycle frame' });
    fireEvent.click(within(frame).getByRole('button', { name: '30m' }));
    await screen.findByRole('button', { name: 'Open the 09:30 New York close' });
    expect(
      screen.getByRole('button', { name: 'Open the 10:00 New York close' }),
    ).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByRole('button', { name: 'Later close' }));
    await screen.findByText('VIEWING FRI 2 · 10:30 NY CLOSE');
    expect(screen.getByText('14:00Z · hourly run · in force at 10:30')).toBeInTheDocument();
    fireEvent.click(within(screen.getByRole('group', { name: 'Cycle frame' })).getByRole('button', { name: '1H' }));
    await screen.findByText('VIEWING FRI 2 · 10:00 NY CLOSE');
  });

  it('the BIAS card shows the newest run and its full answer', async () => {
    const { ds } = await open();
    expect(await screen.findByRole('heading', { name: 'BIAS' })).toBeInTheDocument();
    expect(screen.getByText('▲ Longs only')).toBeInTheDocument();
    expect(screen.getByText('Buyers hold the 30m.')).toBeInTheDocument();
    expect(within(screen.getByRole('region', { name: 'Bias' })).getByRole('status')).toHaveTextContent(
      'as of 17:02 SAST · after the 17:00 close',
    );
    expect(ds.requests).toContainEqual({
      product: 'gc',
      action: 'get_outlook_run',
      params: { id: 3 },
    });
  });

  it("at a past close the BIAS card shows that close's run", async () => {
    const { ds } = await open();
    fireEvent.click(await screen.findByRole('button', { name: 'Earlier close' }));
    await screen.findByText('▼ Shorts only');
    expect(within(screen.getByRole('region', { name: 'Bias' })).getByRole('status')).toHaveTextContent(
      'as of 16:02 SAST · return to live to generate',
    );
    expect(screen.getByRole('button', { name: 'GENERATE NOW' })).toBeDisabled();
    expect(ds.requests).toContainEqual(
      expect.objectContaining({ action: 'get_outlook_run', params: { id: 1 } }),
    );
  });

  it.each([
    ['on the shown frame', '30m'],
    ['after a click on 4H', '4h'],
  ])('GENERATE NOW asks for the frame shown (%s)', async (_label, frame) => {
    const { ds } = await open();
    if (frame === '4h') {
      const bias = await screen.findByRole('group', { name: 'Bias frame' });
      fireEvent.click(within(bias).getByRole('button', { name: '4H' }));
    }
    const gen = await screen.findByRole('button', { name: 'GENERATE NOW' });
    await waitFor(() => expect(gen).toBeEnabled());
    fireEvent.click(gen);
    expect(ds.requests).toContainEqual({
      product: 'gc',
      action: 'generate_outlook',
      params: { frame },
    });
    await screen.findByText('GENERATING…');
  });

  it('GENERATE NOW is off until the market reads open', async () => {
    await open({ market: false });
    await screen.findByText('▲ Longs only');
    expect(screen.getByRole('button', { name: 'GENERATE NOW' })).toBeDisabled();
  });

  it('a scheduled break shows on the strip and on the status line', async () => {
    await open({ market: { phase: 'break' } });
    await screen.findByText('SCHEDULED BREAK');
    await screen.findByText('as of 17:02 SAST · after the 17:00 close · scheduled break');
  });

  it('a fact chip marks the cards of its family', async () => {
    await open();
    const f2 = await screen.findByRole('button', { name: 'Open fact F2' });
    fireEvent.pointerEnter(f2);
    expect(screen.getByRole('region', { name: 'svi' })).toHaveClass('itl-hl');
    expect(screen.getByRole('region', { name: 'cumulative_delta' })).toHaveClass('itl-hl');
    for (const name of ['liquidity', 'large_trades', 'options', 'candles']) {
      expect(screen.getByRole('region', { name })).not.toHaveClass('itl-hl');
    }
    fireEvent.pointerLeave(f2);
    await waitFor(() => {
      for (const name of ['svi', 'cumulative_delta', 'liquidity', 'large_trades', 'options', 'candles']) {
        expect(screen.getByRole('region', { name })).not.toHaveClass('itl-hl');
      }
    });
    const b1 = await screen.findByRole('button', { name: 'Open fact B1' });
    fireEvent.pointerEnter(b1);
    expect(screen.getByRole('region', { name: 'liquidity' })).toHaveClass('itl-hl');
    for (const name of ['svi', 'cumulative_delta', 'large_trades', 'options', 'candles']) {
      expect(screen.getByRole('region', { name })).not.toHaveClass('itl-hl');
    }
  });

  it.each<{ label: string; over: OpenOver; failing: boolean }>([
    { label: 'a parked reply', over: { findings: PARKED }, failing: false },
    { label: 'a rejected reply', over: { findings: REJECTED }, failing: true },
    { label: 'empty stores', over: { findings: [], fusions: [] }, failing: false },
  ])('the right column says that it is loading, that its read failed, and that nothing is stored (%s)', async ({ label, over, failing }) => {
    if (failing) vi.spyOn(console, 'error').mockImplementation(() => {});
    await open(over);
    if (label === 'a parked reply') {
      expect(await screen.findByText('loading specialist cycles…')).toBeInTheDocument();
      expect(screen.getByText('hydrating the newest panels')).toBeInTheDocument();
      expect(screen.queryByRole('region', { name: 'svi' })).toBeNull();
      expect(screen.getByRole('heading', { name: 'BIAS' })).toBeInTheDocument();
    } else if (failing) {
      expect(await screen.findByText('specialist query failed')).toBeInTheDocument();
    } else {
      expect(await screen.findByText('no specialist cycles yet')).toBeInTheDocument();
      expect(screen.queryByRole('region', { name: 'Cycles' })).toBeNull();
    }
  });

  it.each([
    { same: true },
    { same: false },
  ])('a new facts object with the same calendar starts no read ($same)', async ({ same }) => {
    const { ds, setFacts } = await open();
    await screen.findByRole('region', { name: 'svi' });
    act(() => {
      setFacts({
        ...FACTS,
        market_hours: same ? { ...NY_CAL } : { ...NY_CAL, holidays: ['2026-12-25'] },
      });
    });
    await act(async () => {});
    expect(reads(ds, 'specialist_findings')).toBe(same ? 1 : 2);
    expect(reads(ds, 'outlook_runs')).toBe(same ? 1 : 2);
  });

  it("before the product's facts arrive the page reads nothing", async () => {
    const { ds, setFacts } = await open({ facts: null });
    expect(screen.getByText('INTEL')).toBeInTheDocument();
    expect(await screen.findByText('loading specialist cycles…')).toBeInTheDocument();
    expect(screen.queryByRole('heading', { name: 'BIAS' })).toBeNull();
    await act(async () => {});
    expect(ds.requests.some((r) => r.action === 'get_history')).toBe(false);
    act(() => {
      setFacts(FACTS);
    });
    await screen.findByRole('region', { name: 'svi' });
  });

  it("with no stored run the card says so and names the product's contract", async () => {
    await open({ runs: [], facts: { ...FACTS, contract: 'GCG7' } });
    await screen.findByText('No 30m answer yet.');
    expect(screen.getByText('GCG7')).toBeInTheDocument();
  });

  it.each<{ label: string; over: OpenOver }>([
    {
      label: 'the specialists load',
      over: {
        findings: (params) => ({
          instrument: '',
          rows: [findingRow('c-p', Number(params?.before) - 3600, 'svi')],
        }),
      },
    },
    {
      label: 'the bias list load',
      over: {
        outlookReply: (() => {
          let n = 1;
          return (params: Record<string, unknown> | undefined) => ({
            instrument: '',
            rows: [leanRun(n++, '30m', Number(params?.before) - 3600)],
          });
        })(),
      },
    },
  ])('a cut load says so on the span line (%s)', async ({ over }) => {
    await open(over);
    await screen.findByText('24 columns · from THU 1 OCT 11:00 NY · older columns not loaded');
  });
});
