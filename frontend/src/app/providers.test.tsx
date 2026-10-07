import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import type { ContractEventType } from '../types/events';
import { MockDataSource } from '../services/datasource/MockDataSource';
import { useNotificationsStore, withNotificationDefaults } from '../store/notifications';
import { usePeekStore } from '../store/peek';
import { AppRoutes } from './router';

/** The topics of the FIRST default-product (gc) replaceTopics — the boot bootstrap. */
function firstBootTopics(calls: readonly (readonly unknown[])[]): readonly ContractEventType[] {
  const gcCalls = calls.filter((c) => c[0] === 'gc');
  expect(gcCalls.length).toBeGreaterThan(0);
  return gcCalls[0][1] as readonly ContractEventType[];
}

/**
 * DataSourceProvider boot topic arming (Fix 1). The default-product connection must be
 * armed with the CURRENT route's section topics at boot — NOT a hardcoded 'chart'. On the
 * live server the connect replay is topic-FILTERED (subscribe-before-replay), so arming
 * 'chart' on a direct /gc/flow load culls REGIME_UPDATE / SVI_ALERT from the replay forever.
 *
 * The boot arming is the FIRST replaceTopics for the default product (DataSourceProvider's
 * mount effect runs before ProductProvider's route effect, which only mounts once the source
 * exists), so `gcCalls[0]` is the boot bootstrap.
 */
function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  );
}

describe('DataSourceProvider boot topic arming (route → section)', () => {
  beforeEach(() => {
    usePeekStore.setState({ show: false, position: 'bottom' });
    useNotificationsStore.setState({ settings: withNotificationDefaults(undefined) });
  });

  it('arms what the notifier needs at boot, so the connect replay is not culled of it', async () => {
    // The server filters its connect replay by the topics armed BEFORE it. A boot set
    // without the news stream loses the one latest-only frame the heads-up reads.
    useNotificationsStore.setState({ settings: withNotificationDefaults({ enabled: true }) });
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/flow');
    await screen.findByText(/BOOKSMART/);
    const boot = firstBootTopics(spy.mock.calls);
    expect(boot).toContain('NEWS_STATE');
    expect(boot).toContain('OUTLOOK');
    expect(boot).toContain('LARGE_TRADE');
    useNotificationsStore.setState({ settings: withNotificationDefaults(undefined) });
  });

  it('arms nothing extra at boot while notifications are off', async () => {
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/flow');
    await screen.findByText(/BOOKSMART/);
    const boot = firstBootTopics(spy.mock.calls);
    expect(boot).not.toContain('NEWS_STATE');
    expect(boot).not.toContain('OUTLOOK');
  });

  it('arms the CURRENT route section on a direct /gc/flow load (flow-only topics present)', async () => {
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/flow');
    await screen.findByText(/BOOKSMART/);
    const boot = firstBootTopics(spy.mock.calls);
    // Flow-only topics that the old hardcoded 'chart' set never carried.
    expect(boot).toContain('REGIME_UPDATE');
    expect(boot).toContain('SVI_ALERT');
    expect(boot).toContain('COB_SNAPSHOT');
  });

  it('arms chart topics on a direct /gc/chart load (route-driven, not hardcoded flow)', async () => {
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/chart');
    await screen.findByText(/BOOKSMART/);
    const boot = firstBootTopics(spy.mock.calls);
    expect(boot).toContain('COB_SNAPSHOT'); // in the chart set
    expect(boot).not.toContain('REGIME_UPDATE'); // flow-only — absent from chart
    expect(boot).not.toContain('SVI_ALERT');
  });
});
