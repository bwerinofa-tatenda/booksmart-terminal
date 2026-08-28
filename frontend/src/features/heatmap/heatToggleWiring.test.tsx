/**
 * The chart setting reaching the subscription, from the route to `replaceTopics`.
 *
 * `liveHeatWiring.test.tsx` pins the URL door and this file pins the second one.
 * The harness is copied from it rather than shared, because that file belongs to
 * the POC's own arms and this one moves with the toggle.
 *
 * Why the setting has to reach the topics at all: without it the toggle mounts a
 * heatmap whose right edge never advances, since nothing asks the server for the
 * live column. That failure is silent and looks like a stale feed.
 */

import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';

import { AppRoutes } from '../../app/router';
import { MockDataSource } from '../../services/datasource/MockDataSource';
import { CHART_DEFAULTS, useChartSettingsStore } from '../../store/chartSettings';
import { usePeekStore } from '../../store/peek';

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  );
}

/** Every `replaceTopics` call made for one product, flattened to its topic lists. */
type TopicCall = readonly [product: string, topics: readonly string[]];

function topicsFor(calls: readonly TopicCall[], product: string): readonly (readonly string[])[] {
  return calls.filter((call) => call[0] === product).map((call) => call[1]);
}

beforeEach(() => {
  usePeekStore.setState({ show: false, position: 'bottom' });
  useChartSettingsStore.setState({
    byProduct: { gc: { ...CHART_DEFAULTS }, es: { ...CHART_DEFAULTS }, nq: { ...CHART_DEFAULTS } },
  });
  vi.restoreAllMocks();
});

describe('the chart setting asking for the live column', () => {
  it('subscribes the live column with the setting on and no URL flag', async () => {
    useChartSettingsStore.getState().set('gc', { heatmap: true });
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/chart');
    await screen.findByText(/BOOKSMART/);

    const gc = topicsFor(spy.mock.calls, 'gc');
    // Measured `[false, true]`, and the shape is the mechanism. The boot
    // connection reads the URL and no store, so it cannot carry a topic the
    // setting asks for; the provider's REPLACE adds it one effect later. That
    // makes the subscription LATE by a frame rather than wrong, the benign
    // mirror of the wrong-product window `liveHeatWiring` pins.
    expect(gc.length).toBeGreaterThan(1);
    expect(gc[0]).not.toContain('HEAT_COLUMN');
    expect(gc.at(-1)).toContain('HEAT_COLUMN');
  });

  it('subscribes nothing with the setting off and no URL flag', async () => {
    // The control, and the expensive direction: the default has to stay quiet.
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/chart');
    await screen.findByText(/BOOKSMART/);

    const gc = topicsFor(spy.mock.calls, 'gc');
    expect(gc.length).toBeGreaterThan(0);
    for (const topics of gc) expect(topics).not.toContain('HEAT_COLUMN');
  });

  it('still subscribes on the URL flag alone', async () => {
    // The dev route reaches the live column without the chart setting, so the
    // two doors are an OR and neither one may close the other.
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/chart?heat=1');
    await screen.findByText(/BOOKSMART/);

    const gc = topicsFor(spy.mock.calls, 'gc');
    expect(gc.length).toBeGreaterThan(0);
    for (const topics of gc) expect(topics).toContain('HEAT_COLUMN');
  });

  it('reads the routed product and not some other product slice', async () => {
    // The setting is per product. Reading the wrong slice arms a book walk on a
    // product the trader is not looking at, which is the same cost as the bug
    // `liveHeatWiring` found in the bootstrap.
    useChartSettingsStore.getState().set('gc', { heatmap: true });
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/nq/chart');
    await screen.findByText(/BOOKSMART/);

    for (const topics of spy.mock.calls.map((call) => call[1])) {
      expect(topics).not.toContain('HEAT_COLUMN');
    }
  });
});
