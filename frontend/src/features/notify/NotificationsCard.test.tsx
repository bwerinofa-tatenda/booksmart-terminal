import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, within } from '@testing-library/react';
import { useNotificationsStore, withNotificationDefaults } from '../../store/notifications';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import { NotificationsCard } from './NotificationsCard';

type Permission = 'granted' | 'default' | 'denied';

function stubNotification(permission: Permission, answer: Permission = permission) {
  const fake = {
    permission,
    requestPermission: vi.fn(() => {
      fake.permission = answer;
      return Promise.resolve(answer);
    }),
  };
  vi.stubGlobal('Notification', fake);
  return fake.requestPermission;
}

function stubBridge() {
  const notify = vi.fn();
  window.__BOOKSMART_DESKTOP__ = { version: 1, notify };
  return notify;
}

function renderCard(patch: Record<string, unknown> = {}) {
  useNotificationsStore.setState({ settings: withNotificationDefaults(patch) });
  return renderShell(<NotificationsCard />, { ds: createFakeDataSource() });
}

const settings = () => useNotificationsStore.getState().settings;
const group = (name: string) => within(screen.getByRole('group', { name }));

beforeEach(() => {
  stubBridge();
});

afterEach(() => {
  delete window.__BOOKSMART_DESKTOP__;
  vi.unstubAllGlobals();
  useNotificationsStore.setState({ settings: withNotificationDefaults(undefined) });
});

describe('the NOTIFICATIONS card', () => {
  it('shows the card switched off, with every choice under the switch locked', () => {
    renderCard();
    expect(screen.getByText('NOTIFICATIONS')).toBeInTheDocument();
    expect(screen.getByLabelText('Desktop notifications')).not.toBeChecked();
    expect(screen.getByLabelText('Sweep')).toBeDisabled();
    expect(screen.getByLabelText('GC')).toBeDisabled();
    expect(screen.getByRole('button', { name: 'SEND TEST' })).toBeDisabled();
    expect(group('News impact').getByRole('button', { name: 'HIGH ONLY' })).toBeDisabled();
  });

  it('switches notifications on and unlocks the choices', () => {
    renderCard();
    fireEvent.click(screen.getByLabelText('Desktop notifications'));
    expect(settings().enabled).toBe(true);
    expect(screen.getByLabelText('Sweep')).toBeEnabled();
    expect(screen.getByRole('button', { name: 'SEND TEST' })).toBeEnabled();
  });

  it('writes each kind, product and frame switch to the store', () => {
    renderCard({ enabled: true });
    fireEvent.click(screen.getByLabelText('Sweep'));
    fireEvent.click(screen.getByLabelText('Absorption'));
    fireEvent.click(screen.getByLabelText('Level held or broken'));
    fireEvent.click(screen.getByLabelText('Stacking or pulling at a key level'));
    fireEvent.click(screen.getByLabelText('Large trade'));
    fireEvent.click(screen.getByLabelText('Bias change'));
    fireEvent.click(screen.getByLabelText('Economic release'));
    fireEvent.click(screen.getByLabelText('Headline'));
    expect(settings().kinds).toEqual({
      bias: false,
      newsRelease: false,
      newsHeadline: true,
      largeTrade: false,
      absorption: true,
      sweep: true,
      reaction: true,
      stackPull: true,
    });

    fireEvent.click(screen.getByLabelText('ES'));
    expect(settings().products).toEqual({ gc: true, es: false, nq: true });
    fireEvent.click(screen.getByLabelText('4H'));
    expect(settings().biasFrames).toEqual({ '30m': true, '4h': false, session: true, day: true });
    fireEvent.click(screen.getByLabelText('Session'));
    fireEvent.click(screen.getByLabelText('Day'));
    fireEvent.click(screen.getByLabelText('30m'));
    expect(settings().biasFrames).toEqual({ '30m': false, '4h': false, session: false, day: false });
  });

  it('writes the four segmented choices to the store', () => {
    renderCard({ enabled: true });
    fireEvent.click(group('News impact').getByRole('button', { name: 'HIGH + MEDIUM' }));
    fireEvent.click(group('News heads-up').getByRole('button', { name: '15 MIN' }));
    fireEvent.click(group('Minimum gap').getByRole('button', { name: '1 MIN' }));
    fireEvent.click(group('When to notify').getByRole('button', { name: 'ONLY IN BACKGROUND' }));
    const s = settings();
    expect([s.newsImpact, s.newsLeadMin, s.gapS, s.focusMode]).toEqual(['medium', 15, 60, 'background']);

    fireEvent.click(group('News heads-up').getByRole('button', { name: 'OFF' }));
    fireEvent.click(group('Minimum gap').getByRole('button', { name: 'NONE' }));
    expect([settings().newsLeadMin, settings().gapS]).toEqual([0, 0]);
  });

  it('marks the stored choice as the pressed one', () => {
    renderCard({ enabled: true, newsLeadMin: 1, gapS: 300 });
    expect(group('News heads-up').getByRole('button', { name: '1 MIN' })).toHaveAttribute('aria-pressed', 'true');
    expect(group('Minimum gap').getByRole('button', { name: '5 MIN' })).toHaveAttribute('aria-pressed', 'true');
    expect(group('Minimum gap').getByRole('button', { name: '1 MIN' })).toHaveAttribute('aria-pressed', 'false');
  });

  it('takes a minimum size per product and reads an empty or negative entry as no minimum', () => {
    renderCard({ enabled: true });
    const gc = screen.getByLabelText('GC large trade minimum size');
    fireEvent.change(gc, { target: { value: '80' } });
    fireEvent.change(screen.getByLabelText('NQ large trade minimum size'), { target: { value: '250' } });
    expect(settings().largeTradeMin).toEqual({ gc: 80, es: 0, nq: 250 });
    fireEvent.change(gc, { target: { value: '' } });
    expect(settings().largeTradeMin.gc).toBe(0);
    fireEvent.change(gc, { target: { value: '-5' } });
    expect(settings().largeTradeMin.gc).toBe(0);
  });

  it('locks the sizes while large trades are off, and the frames while bias is off', () => {
    renderCard({ enabled: true, kinds: { largeTrade: false, bias: false } });
    expect(screen.getByLabelText('GC large trade minimum size')).toBeDisabled();
    expect(screen.getByLabelText('30m')).toBeDisabled();
  });

  it('writes the sound switch', () => {
    renderCard({ enabled: true });
    fireEvent.click(screen.getByLabelText('Play sound'));
    expect(settings().sound).toBe(false);
  });
});

describe('delivery', () => {
  it('names the desktop app as the channel and asks the browser for nothing', () => {
    const ask = stubNotification('default', 'granted');
    renderCard();
    fireEvent.click(screen.getByLabelText('Desktop notifications'));
    expect(screen.getByText('Delivered by the BookSmart desktop app.')).toBeInTheDocument();
    expect(ask).not.toHaveBeenCalled();
  });

  it('sends a test through the channel with the sound switch applied', () => {
    const notify = stubBridge();
    renderCard({ enabled: true, sound: false });
    fireEvent.click(screen.getByRole('button', { name: 'SEND TEST' }));
    expect(notify).toHaveBeenCalledTimes(1);
    expect(notify.mock.calls[0][0]).toMatchObject({ title: 'BookSmart', silent: true, route: null });
  });

  it('says so when a test could not be shown', async () => {
    stubBridge().mockImplementation(() => {
      throw new Error('ipc blocked');
    });
    renderCard({ enabled: true });
    fireEvent.click(screen.getByRole('button', { name: 'SEND TEST' }));
    expect(await screen.findByText('The notification could not be shown')).toBeInTheDocument();
  });

  it('asks a browser first, and switches on only once it has said yes', async () => {
    delete window.__BOOKSMART_DESKTOP__;
    const ask = stubNotification('default', 'granted');
    renderCard();
    expect(screen.getByText('This browser has not been asked for permission yet.')).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText('Desktop notifications'));
    expect(ask).toHaveBeenCalledTimes(1);
    expect(settings().enabled).toBe(false);
    expect(await screen.findByText('Delivered by this browser while the page is open.')).toBeInTheDocument();
    expect(settings().enabled).toBe(true);
    expect(screen.getByLabelText('Desktop notifications')).toBeChecked();
  });

  it('stays off when the browser says no, and locks the switch', async () => {
    delete window.__BOOKSMART_DESKTOP__;
    stubNotification('default', 'denied');
    renderCard();
    fireEvent.click(screen.getByLabelText('Desktop notifications'));
    expect(
      await screen.findByText('This browser blocks notifications for this site. Allow them in the site settings.'),
    ).toBeInTheDocument();
    expect(settings().enabled).toBe(false);
    expect(screen.getByLabelText('Desktop notifications')).not.toBeChecked();
    expect(screen.getByLabelText('Desktop notifications')).toBeDisabled();
  });

  it('locks the switch off where the browser blocks notifications or has none', () => {
    delete window.__BOOKSMART_DESKTOP__;
    stubNotification('denied');
    const blocked = renderCard();
    expect(screen.getByLabelText('Desktop notifications')).toBeDisabled();
    blocked.unmount();

    vi.stubGlobal('Notification', undefined);
    renderCard();
    expect(screen.getByLabelText('Desktop notifications')).toBeDisabled();
  });

  it('leaves the switch free to turn off on a device that holds it on and can show nothing', () => {
    delete window.__BOOKSMART_DESKTOP__;
    stubNotification('denied');
    renderCard({ enabled: true });
    expect(screen.getByLabelText('Desktop notifications')).toBeEnabled();
    fireEvent.click(screen.getByLabelText('Desktop notifications'));
    expect(settings().enabled).toBe(false);
  });

  it('says where to allow notifications when the browser blocks them', () => {
    delete window.__BOOKSMART_DESKTOP__;
    const ask = stubNotification('denied');
    renderCard({ enabled: true });
    expect(
      screen.getByText('This browser blocks notifications for this site. Allow them in the site settings.'),
    ).toBeInTheDocument();
    // A browser that already answered is not asked again by the switch.
    fireEvent.click(screen.getByLabelText('Desktop notifications'));
    fireEvent.click(screen.getByLabelText('Desktop notifications'));
    expect(ask).not.toHaveBeenCalled();
  });

  it('says a browser with no notifications has none', () => {
    delete window.__BOOKSMART_DESKTOP__;
    vi.stubGlobal('Notification', undefined);
    renderCard();
    expect(screen.getByText('This browser has no notifications.')).toBeInTheDocument();
  });
});
