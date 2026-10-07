import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import { useLocation } from 'react-router';
import { useNotificationsStore, withNotificationDefaults } from '../../store/notifications';
import { createFakeDataSource, renderShell, type FakeDataSource } from '../../test/shellHarness';
import { OPEN_EVENT } from './channel';
import { useNotifier } from './useNotifier';

function Probe() {
  useNotifier();
  return <span data-testid="path">{useLocation().pathname}</span>;
}

let ds: FakeDataSource;
let notify: ReturnType<typeof vi.fn>;

function mount(patch: Record<string, unknown> = {}) {
  useNotificationsStore.setState({ settings: withNotificationDefaults({ gapS: 0, ...patch }) });
  return renderShell(<Probe />, { ds });
}

function trade(id: string, product: 'gc' | 'es' = 'gc') {
  act(() => {
    ds.emit(product, 'LARGE_TRADE', {
      ts: Math.floor(Date.now() / 1000),
      trade_id: id,
      price: 4012.3,
      volume: 120,
      side: 'BUY',
      threshold: 50,
    });
  });
}

function open(route: unknown) {
  act(() => {
    window.dispatchEvent(new CustomEvent(OPEN_EVENT, { detail: { route } }));
  });
}

/** A browser with no shell around the page; returns what it was asked to show. */
function inBrowser(permission: 'granted' | 'default' | 'denied') {
  delete window.__BOOKSMART_DESKTOP__;
  const made: { title: string; options: NotificationOptions | undefined }[] = [];
  class FakeNotification {
    static permission = permission;
    onclick: (() => void) | null = null;
    constructor(title: string, options?: NotificationOptions) {
      made.push({ title, options });
    }
  }
  vi.stubGlobal('Notification', FakeNotification);
  return made;
}

const isOn = () => useNotificationsStore.getState().settings.enabled;
const shownTitles = () => notify.mock.calls.map((c) => (c[0] as { title: string }).title);

beforeEach(() => {
  ds = createFakeDataSource();
  notify = vi.fn();
  window.__BOOKSMART_DESKTOP__ = { version: 1, notify };
});

afterEach(() => {
  delete window.__BOOKSMART_DESKTOP__;
  vi.unstubAllGlobals();
  useNotificationsStore.setState({ settings: withNotificationDefaults(undefined) });
});

describe('the notifier in the shell', () => {
  it('delivers nothing while notifications are off', () => {
    mount();
    trade('T1');
    expect(notify).not.toHaveBeenCalled();
  });

  it('delivers an alert for every product, not only the one on screen', () => {
    mount({ enabled: true });
    trade('T1', 'gc');
    trade('T2', 'es');
    expect(notify.mock.calls.map((c) => (c[0] as { title: string }).title)).toEqual([
      'GC · Large buy 120 @ 4012.3',
      'ES · Large buy 120 @ 4012.3',
    ]);
  });

  it('delivers silently when the sound switch is off', () => {
    mount({ enabled: true, sound: false });
    trade('T1');
    expect(notify.mock.calls[0][0]).toMatchObject({ silent: true });
  });

  it('starts when the switch goes on and stops when it goes off', () => {
    mount();
    act(() => useNotificationsStore.getState().set({ enabled: true }));
    trade('T1');
    expect(notify).toHaveBeenCalledTimes(1);
    act(() => useNotificationsStore.getState().set({ enabled: false }));
    trade('T2');
    expect(notify).toHaveBeenCalledTimes(1);
  });

  it('takes a baseline for a product switched on later, and alerts on its next change', async () => {
    const at = Math.floor(Date.now() / 1000) - 600;
    const answer = (id: number, permission: string) => ({
      id,
      frame: '30m',
      status: 'answered',
      trigger: 'scheduled',
      generated_at: at + id,
      as_of: at,
      close_at: at,
      permission,
      confidence: 'HIGH',
      model: 'm',
    });
    // Paged as the server pages: a request gets only the rows older than the cursor it sends.
    let rows = [answer(1, 'LONG')];
    ds.setHistoryReply('outlook_runs', (params: Record<string, unknown> | undefined) => ({
      rows: rows.filter((r) => r.generated_at < Number(params?.before)),
    }));
    mount({ enabled: true, products: { gc: true, es: false, nq: true } });
    act(() => useNotificationsStore.getState().set({ products: { gc: true, es: true, nq: true } }));

    rows = [answer(1, 'LONG'), answer(2, 'SHORT')];
    act(() => {
      ds.emit('es', 'OUTLOOK', { eventType: 'OUTLOOK', id: 2, frame: '30m', trigger: 'scheduled', status: 'answered' });
    });
    await waitFor(() => expect(notify).toHaveBeenCalled());
    expect(notify.mock.calls.map((c) => (c[0] as { title: string }).title)).toEqual(['ES 30m bias · Shorts only']);
  });

  it('takes a baseline when a frame is switched back on after every frame was off', async () => {
    const at = Math.floor(Date.now() / 1000) - 600;
    const answer = (id: number, permission: string) => ({
      id,
      frame: '30m',
      status: 'answered',
      trigger: 'scheduled',
      generated_at: at + id,
      as_of: at,
      close_at: at,
      permission,
      confidence: 'HIGH',
      model: 'm',
    });
    let rows = [answer(1, 'LONG')];
    ds.setHistoryReply('outlook_runs', (params: Record<string, unknown> | undefined) => ({
      rows: rows.filter((r) => r.generated_at < Number(params?.before)),
    }));
    const allOff = { '30m': false, '4h': false, session: false, day: false };
    mount({ enabled: true, products: { gc: true, es: false, nq: false }, biasFrames: allOff });
    act(() => useNotificationsStore.getState().set({ biasFrames: { ...allOff, '30m': true } }));
    await waitFor(() => expect(ds.requests.some((r) => r.action === 'get_history')).toBe(true));

    rows = [answer(1, 'LONG'), answer(2, 'SHORT')];
    act(() => {
      ds.emit('gc', 'OUTLOOK', { eventType: 'OUTLOOK', id: 2, frame: '30m', trigger: 'scheduled', status: 'answered' });
    });
    await waitFor(() => expect(notify).toHaveBeenCalled());
    expect(shownTitles()).toEqual(['GC 30m bias · Shorts only']);
  });

  it('raises a heads-up once in a page load, however often the notifier restarts', () => {
    const ts = Math.floor(Date.now() / 1000) + 120;
    ds.prime('gc', 'NEWS_STATE', {
      eventType: 'NEWS_STATE',
      events: [{ key: 'cpi', name: 'CPI m/m', country: 'USD', ts, actual: null, forecast: '0.3%', impact: 3 }],
      headlines: [],
    });
    mount({ enabled: true, newsLeadMin: 5 });
    expect(shownTitles()).toEqual(['USD CPI m/m in 2 min']);
    // Switching a product's bias off restarts the notifier, which reads the same snapshot again.
    act(() => useNotificationsStore.getState().set({ products: { gc: true, es: false, nq: true } }));
    act(() => useNotificationsStore.getState().set({ products: { gc: true, es: true, nq: true } }));
    expect(shownTitles()).toEqual(['USD CPI m/m in 2 min']);
  });

  it('opens the page a clicked notification names', () => {
    mount({ enabled: true });
    expect(screen.getByTestId('path').textContent).toBe('/');
    open('/es/intel');
    expect(screen.getByTestId('path').textContent).toBe('/es/intel');
  });

  it('opens nothing for a route that is not a product page', () => {
    mount({ enabled: true });
    open('/es/intel');
    const junk = [
      '//evil.example/x',
      'https://evil.example',
      'https://evil.example/gc/intel',
      '/es/intel/../x',
      '/es',
      '',
      null,
      7,
    ];
    for (const route of junk) open(route);
    expect(screen.getByTestId('path').textContent).toBe('/es/intel');
  });
});

describe('the notifier in a browser', () => {
  it('tags each notification with its event, so a second tab replaces it instead of adding one', () => {
    const made = inBrowser('granted');
    mount({ enabled: true });
    trade('T1');
    trade('T2');
    const shown = made.map((n) => n.options?.tag);
    expect(shown).toHaveLength(2);
    expect(shown.every((tag) => typeof tag === 'string' && tag.length > 0)).toBe(true);
    expect(shown[0]).not.toBe(shown[1]);
  });

  it.each(['denied', 'default'] as const)(
    'switches itself off where the browser (%s) can show no alert',
    (permission) => {
      const made = inBrowser(permission);
      mount({ enabled: true });
      expect(isOn()).toBe(false);
      trade('T1');
      expect(made).toEqual([]);
    },
  );

  it('stays on where the browser has granted permission', () => {
    inBrowser('granted');
    mount({ enabled: true });
    expect(isOn()).toBe(true);
  });
});
