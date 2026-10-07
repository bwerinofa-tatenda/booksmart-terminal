import { describe, expect, it } from 'vitest';
import { NOTIFICATION_DEFAULTS, withNotificationDefaults } from './notifications';

describe('notification settings', () => {
  it('ships off, with bias, releases and large trades chosen', () => {
    const d = NOTIFICATION_DEFAULTS;
    expect(d.enabled).toBe(false);
    expect(d.kinds).toEqual({
      bias: true,
      newsRelease: true,
      newsHeadline: false,
      largeTrade: true,
      absorption: false,
      sweep: false,
      reaction: false,
      stackPull: false,
    });
    expect(d.products).toEqual({ gc: true, es: true, nq: true });
    expect(d.biasFrames).toEqual({ '30m': true, '4h': true, session: true, day: true });
    expect(d.largeTradeMin).toEqual({ gc: 0, es: 0, nq: 0 });
    expect([d.newsImpact, d.newsLeadMin, d.gapS, d.sound, d.focusMode]).toEqual([
      'high',
      5,
      15,
      true,
      'always',
    ]);
  });

  it('keeps every valid field of a stored value', () => {
    const stored = {
      enabled: true,
      products: { gc: true, es: false, nq: true },
      kinds: { ...NOTIFICATION_DEFAULTS.kinds, sweep: true, bias: false },
      biasFrames: { '30m': false, '4h': true, session: false, day: true },
      newsImpact: 'medium',
      newsLeadMin: 15,
      largeTradeMin: { gc: 80, es: 0, nq: 250 },
      gapS: 300,
      sound: false,
      focusMode: 'background',
    };
    expect(withNotificationDefaults(stored)).toEqual(stored);
  });

  it('replaces a junk field with its default and keeps the fields beside it', () => {
    const out = withNotificationDefaults({
      enabled: 'yes',
      products: { gc: false, es: 'on' },
      kinds: { sweep: true, bias: 1, unknown: true },
      newsImpact: 'low',
      newsLeadMin: 7,
      largeTradeMin: { gc: -5, es: Number.NaN, nq: 40 },
      gapS: 16,
      focusMode: 'never',
    });
    expect(out.enabled).toBe(false);
    expect(out.products).toEqual({ gc: false, es: true, nq: true });
    expect(out.kinds).toEqual({ ...NOTIFICATION_DEFAULTS.kinds, sweep: true });
    expect(out.largeTradeMin).toEqual({ gc: 0, es: 0, nq: 40 });
    expect([out.newsImpact, out.newsLeadMin, out.gapS, out.focusMode]).toEqual([
      'high',
      5,
      15,
      'always',
    ]);
  });

  it('returns the defaults for a value that is not an object', () => {
    for (const junk of [undefined, null, 'x', 3, []]) {
      expect(withNotificationDefaults(junk)).toEqual(NOTIFICATION_DEFAULTS);
    }
  });

  it('hands back a copy, so a caller cannot edit the defaults', () => {
    const out = withNotificationDefaults(undefined);
    out.kinds.sweep = true;
    out.products.gc = false;
    expect(NOTIFICATION_DEFAULTS.kinds.sweep).toBe(false);
    expect(NOTIFICATION_DEFAULTS.products.gc).toBe(true);
  });
});
