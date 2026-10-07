import { afterEach, describe, expect, it, vi } from 'vitest';
import { OPEN_EVENT, channelStatus, deliver, requestPermission } from './channel';
import type { Alert } from './rules';

const ALERT: Alert = { title: 'GC · Large buy 120 @ 4012.3', body: 'Flagged at 50 or more', route: '/gc/chart' };

type Permission = 'granted' | 'default' | 'denied';

/** Stands in for the browser's Notification, which jsdom does not have. */
function stubNotification(permission: Permission, answer: Permission = permission) {
  const made: FakeNotification[] = [];
  class FakeNotification {
    static permission = permission;
    static requestPermission = vi.fn(() => {
      FakeNotification.permission = answer;
      return Promise.resolve(answer);
    });
    onclick: (() => void) | null = null;
    readonly title: string;
    readonly options: NotificationOptions | undefined;
    constructor(title: string, options?: NotificationOptions) {
      this.title = title;
      this.options = options;
      made.push(this);
    }
  }
  vi.stubGlobal('Notification', FakeNotification);
  return { made, ask: FakeNotification.requestPermission };
}

function stubBridge() {
  const notify = vi.fn();
  window.__BOOKSMART_DESKTOP__ = { version: 1, notify };
  return notify;
}

afterEach(() => {
  delete window.__BOOKSMART_DESKTOP__;
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe('inside the desktop app', () => {
  it('hands the alert to the shell and builds no browser notification', () => {
    const { made } = stubNotification('granted');
    const notify = stubBridge();
    expect(channelStatus()).toBe('desktop');
    // The shell shows what it is handed and needs no tag: it is one process, never two tabs.
    expect(deliver(ALERT, { silent: true, tag: 'gc:largeTrade:T1' })).toBe(true);
    expect(notify).toHaveBeenCalledWith({
      title: ALERT.title,
      body: ALERT.body,
      silent: true,
      route: '/gc/chart',
    });
    expect(made).toEqual([]);
  });

  it('asks the browser for nothing', async () => {
    const { ask } = stubNotification('default', 'granted');
    stubBridge();
    await expect(requestPermission()).resolves.toBe('desktop');
    expect(ask).not.toHaveBeenCalled();
  });

  it('reports a failed hand-over instead of throwing into the stream that raised it', () => {
    stubBridge().mockImplementation(() => {
      throw new Error('ipc blocked');
    });
    expect(deliver(ALERT, { silent: false })).toBe(false);
  });
});

describe('in a browser', () => {
  it('reports the permission the browser holds', () => {
    stubNotification('default');
    expect(channelStatus()).toBe('default');
    stubNotification('denied');
    expect(channelStatus()).toBe('denied');
    stubNotification('granted');
    expect(channelStatus()).toBe('granted');
  });

  it('reports a browser with no notifications as unsupported, and delivers nothing', () => {
    vi.stubGlobal('Notification', undefined);
    expect(channelStatus()).toBe('unsupported');
    expect(deliver(ALERT, { silent: false })).toBe(false);
  });

  it('builds a notification with the title, the body and the sound switch', () => {
    const { made } = stubNotification('granted');
    expect(deliver(ALERT, { silent: true })).toBe(true);
    expect(made).toHaveLength(1);
    expect(made[0].title).toBe(ALERT.title);
    expect(made[0].options).toMatchObject({ body: ALERT.body, silent: true });
  });

  it('tags the notification, so two tabs that raise one event show it once', () => {
    const { made } = stubNotification('granted');
    deliver(ALERT, { silent: false, tag: 'gc:largeTrade:T1' });
    expect(made[0].options).toMatchObject({ tag: 'gc:largeTrade:T1' });
  });

  it('builds nothing until the browser has granted permission', () => {
    for (const permission of ['default', 'denied'] as const) {
      const { made } = stubNotification(permission);
      expect(deliver(ALERT, { silent: false })).toBe(false);
      expect(made).toEqual([]);
    }
  });

  it('asks for permission and reports the answer', async () => {
    const { ask } = stubNotification('default', 'granted');
    await expect(requestPermission()).resolves.toBe('granted');
    expect(ask).toHaveBeenCalledTimes(1);
  });

  it('brings the window forward on a click and names the page to open', () => {
    const { made } = stubNotification('granted');
    const focus = vi.spyOn(window, 'focus').mockImplementation(() => undefined);
    const opened: unknown[] = [];
    const onOpen = (e: Event) => opened.push((e as CustomEvent).detail);
    window.addEventListener(OPEN_EVENT, onOpen);

    deliver(ALERT, { silent: false });
    made[0].onclick?.();
    expect(focus).toHaveBeenCalledTimes(1);
    expect(opened).toEqual([{ route: '/gc/chart' }]);

    // News belongs to no page: the click still brings the window forward and opens nothing.
    deliver({ ...ALERT, route: null }, { silent: false });
    made[1].onclick?.();
    expect(focus).toHaveBeenCalledTimes(2);
    expect(opened).toHaveLength(1);
    window.removeEventListener(OPEN_EVENT, onOpen);
  });
});
