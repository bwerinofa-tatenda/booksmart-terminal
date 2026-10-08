/**
 * Where an alert is shown: the desktop shell's native toast when the page runs
 * inside the shell, the browser's Notification otherwise.
 *
 * The shell is found through one object it injects before the page's scripts run.
 * A page in a browser doesn't find it and falls back, so the same build serves both.
 */

import type { Alert } from './rules';

interface DesktopBridge {
  version: number;
  notify: (message: { title: string; body: string; silent: boolean; route: string | null }) => void;
  /** The sound commands; a shell built before the SOUND card has none. */
  get_sound?: () => Promise<Record<string, unknown>>;
  set_sound?: (sound: Record<string, unknown>) => Promise<Record<string, unknown>>;
  test_sound?: () => Promise<string>;
  stop_sound?: () => Promise<void>;
}

declare global {
  interface Window {
    __BOOKSMART_DESKTOP__?: DesktopBridge;
  }
}

/** Dispatched on `window` when a clicked notification names a page to open. */
export const OPEN_EVENT = 'booksmart:open';

export type ChannelStatus = 'desktop' | NotificationPermission | 'unsupported';

function bridge(): DesktopBridge | null {
  const b = window.__BOOKSMART_DESKTOP__;
  return b !== undefined && typeof b.notify === 'function' ? b : null;
}

export function channelStatus(): ChannelStatus {
  if (bridge() !== null) return 'desktop';
  if (typeof Notification === 'undefined') return 'unsupported';
  return Notification.permission;
}

/** Whether an alert raised now would be shown: inside the shell, or in a browser that said yes. */
export function canDeliver(status: ChannelStatus = channelStatus()): boolean {
  return status === 'desktop' || status === 'granted';
}

/** Ask a browser that has not answered yet; every other state is returned as it is. */
export async function requestPermission(): Promise<ChannelStatus> {
  const status = channelStatus();
  if (status !== 'default') return status;
  try {
    return await Notification.requestPermission();
  } catch {
    return channelStatus();
  }
}

/**
 * Show one alert. `false` means nothing was shown; it never throws into the caller's stream.
 * A browser replaces a notification that carries the same `tag`, so two tabs that raise one
 * event show it once. The shell has one window and takes no tag.
 */
export function deliver(alert: Alert, options: { silent: boolean; tag?: string }): boolean {
  try {
    const shell = bridge();
    if (shell !== null) {
      shell.notify({ title: alert.title, body: alert.body, silent: options.silent, route: alert.route });
      return true;
    }
    if (channelStatus() !== 'granted') return false;
    const shown = new Notification(alert.title, {
      body: alert.body,
      silent: options.silent,
      tag: options.tag,
    });
    shown.onclick = () => {
      window.focus();
      if (alert.route !== null) {
        window.dispatchEvent(new CustomEvent(OPEN_EVENT, { detail: { route: alert.route } }));
      }
    };
    return true;
  } catch {
    return false;
  }
}
