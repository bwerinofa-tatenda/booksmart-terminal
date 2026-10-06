import { describe, expect, it } from 'vitest';
import { act, fireEvent, screen, waitFor } from '@testing-library/react';
import type { FakeDataSource } from '../../../test/shellHarness';
import { createFakeDataSource, renderShell } from '../../../test/shellHarness';
import { NOW_S } from '../testFixtures';
import { CADENCE_NOT_CHANGED } from '../wording';
import { CadenceSeg } from './CadenceSeg';

/** A rejected save, the reply a failed request settles with. */
const REJECTED = () => Promise.reject(Object.assign(new Error('boom'), {}));

/** A reply the test settles when it chooses, so a read or a save can be held open. */
function parked() {
  let open: (() => void) | null = null;
  const gate = new Promise<unknown>((resolve) => {
    open = () => resolve({ instrument: '', rows: [] });
  });
  return { reply: () => gate, release: () => open?.() };
}

const hour = () => screen.getByRole('button', { name: 'ON THE HOUR' });
const half = () => screen.getByRole('button', { name: 'EVERY 30m CLOSE' });

/** The switch over a fake data source: `hour` stored, a save that echoes it back. */
function draw(cadence: unknown = { cadence: 'hour' }, save: unknown = undefined) {
  const ds = createFakeDataSource();
  ds.setReply('get_specialist_cadence', cadence);
  ds.setReply('set_specialist_cadence', save ?? ((params: Record<string, unknown> | undefined) => ({ cadence: params?.cadence })));
  renderShell(<CadenceSeg product="gc" />, { ds });
  return ds;
}

function emitCycle(ds: FakeDataSource): void {
  ds.emit('gc', 'SPECIALIST_CYCLE', {
    eventType: 'SPECIALIST_CYCLE',
    ts: NOW_S,
    cycleId: 'c-1100',
    cycleMode: 'live_bias',
  });
}

describe('CadenceSeg', () => {
  it('shows the saved cadence', async () => {
    draw({ cadence: 'half' });
    await waitFor(() => expect(half()).toHaveAttribute('aria-pressed', 'true'));
    expect(hour()).toHaveAttribute('aria-pressed', 'false');
  });

  it('both options are off until the cadence is known', async () => {
    draw(parked().reply);
    await act(async () => {});
    expect(hour()).toBeDisabled();
    expect(half()).toBeDisabled();
    expect(hour()).toHaveAttribute('aria-pressed', 'false');
    expect(half()).toHaveAttribute('aria-pressed', 'false');
  });

  it('a malformed reply leaves the switch off', async () => {
    draw({ cadence: 'daily' });
    await act(async () => {});
    expect(hour()).toBeDisabled();
    expect(half()).toBeDisabled();
    expect(hour()).toHaveAttribute('aria-pressed', 'false');
    expect(half()).toHaveAttribute('aria-pressed', 'false');
  });

  it('a click saves and shows the new cadence', async () => {
    const ds = draw();
    await waitFor(() => expect(hour()).toHaveAttribute('aria-pressed', 'true'));
    fireEvent.click(half());
    await waitFor(() => expect(half()).toHaveAttribute('aria-pressed', 'true'));
    expect(ds.requests).toContainEqual({
      product: 'gc',
      action: 'set_specialist_cadence',
      params: { cadence: 'half' },
    });
  });

  it('both options are off while a save is in flight', async () => {
    draw(undefined, parked().reply);
    await waitFor(() => expect(hour()).toHaveAttribute('aria-pressed', 'true'));
    fireEvent.click(half());
    await waitFor(() => expect(hour()).toBeDisabled());
    expect(half()).toBeDisabled();
    expect(hour()).toHaveAttribute('aria-pressed', 'true');
  });

  it('a save that fails leaves the switch and says so', async () => {
    draw(undefined, REJECTED);
    await waitFor(() => expect(hour()).toHaveAttribute('aria-pressed', 'true'));
    fireEvent.click(half());
    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent(CADENCE_NOT_CHANGED));
    expect(hour()).toHaveAttribute('aria-pressed', 'true');
    expect(hour()).toBeEnabled();
    expect(half()).toBeEnabled();
  });

  it('a click on the pressed option sends nothing', async () => {
    const ds = draw();
    await waitFor(() => expect(hour()).toHaveAttribute('aria-pressed', 'true'));
    fireEvent.click(hour());
    await act(async () => {});
    expect(ds.requests.filter((r) => r.action === 'set_specialist_cadence')).toHaveLength(0);
  });

  it('a SPECIALIST_CYCLE event reads the cadence again', async () => {
    const ds = draw();
    await waitFor(() => expect(hour()).toHaveAttribute('aria-pressed', 'true'));
    ds.setReply('get_specialist_cadence', { cadence: 'half' });
    act(() => emitCycle(ds));
    await waitFor(() => expect(half()).toHaveAttribute('aria-pressed', 'true'));
  });
});
