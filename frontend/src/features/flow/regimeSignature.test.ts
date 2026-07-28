/**
 * Regime SIGNATURE aggregation — the track-record columns behind the FLOW transitions table.
 *
 * Two of these exist specifically to stop a plausible-but-wrong implementation passing:
 * the noise floor must be derived from the signature's OWN window (an identical hold has to
 * classify differently on 15m and 1h — a hardcoded 15 would pass a single-window test), and
 * a null `held_minutes` must be EXCLUDED from the median rather than counted as zero, which
 * is what a naive `?? 0` would do and would drag every median toward the floor.
 */

import { describe, expect, it } from 'vitest';
import {
  buildSignatures,
  exitsFromCurrent,
  median,
  noiseFloorMinutes,
  signatureKey,
} from './regimeSignature';
import type { RegimeAnchor, RegimeTransitionRow } from './regimeTransition';

type RowSeed = Partial<RegimeTransitionRow> &
  Pick<RegimeTransitionRow, 'axis' | 'window' | 'previousLabel' | 'newLabel'>;

function row(seed: RowSeed): RegimeTransitionRow {
  return {
    createdAt: 1_000,
    kind: 'ONSET',
    magnitude: null,
    volRegime: null,
    windowFillPct: null,
    confirmedMinutes: 3,
    heldMinutes: null,
    grade: null,
    advisorySent: false,
    conjunction: null,
    direction: null,
    ...seed,
  };
}

function anchor(axis: 'PRICE' | 'VOL', window: string, label: string | null): RegimeAnchor {
  return { axis, window, label, heldMinutes: null } as RegimeAnchor;
}

describe('noiseFloorMinutes — the floor is the window, not a tuned constant', () => {
  it('parses each unit onto minutes', () => {
    expect(noiseFloorMinutes('15m')).toBe(15);
    expect(noiseFloorMinutes('30m')).toBe(30);
    expect(noiseFloorMinutes('1h')).toBe(60);
    expect(noiseFloorMinutes('4h')).toBe(240);
    expect(noiseFloorMinutes('1d')).toBe(1440);
  });
  it('unparseable → null, so the column says "—" instead of comparing against a guess', () => {
    expect(noiseFloorMinutes('')).toBeNull();
    expect(noiseFloorMinutes('session')).toBeNull();
    expect(noiseFloorMinutes('0m')).toBeNull();
    expect(noiseFloorMinutes('15')).toBeNull();
  });
});

describe('median', () => {
  it('odd length → the middle; even → the mean of the two middles', () => {
    expect(median([5, 1, 3])).toBe(3);
    expect(median([4, 1, 3, 2])).toBe(2.5);
  });
  it('empty → null', () => {
    expect(median([])).toBeNull();
  });
});

describe('buildSignatures — one row per signature, columns are its track record', () => {
  it('groups by (axis, window, edge) and counts fires', () => {
    const sigs = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'BALANCED', newLabel: 'DRIFT_UP' }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'BALANCED', newLabel: 'DRIFT_UP' }),
      row({ axis: 'PRICE', window: '1h', previousLabel: 'BALANCED', newLabel: 'DRIFT_UP' }),
    ]);
    expect(sigs).toHaveLength(2);
    expect(sigs[0].fires).toBe(2);
    expect(sigs[0].window).toBe('15m');
    expect(sigs[1].fires).toBe(1);
  });

  it('the SAME edge on a different window is a DIFFERENT signature', () => {
    const sigs = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'BALANCED', newLabel: 'DRIFT_UP' }),
      row({ axis: 'PRICE', window: '30m', previousLabel: 'BALANCED', newLabel: 'DRIFT_UP' }),
    ]);
    expect(sigs).toHaveLength(2);
    expect(new Set(sigs.map((s) => s.key)).size).toBe(2);
  });

  it('medianHeld EXCLUDES null holds — it does not count them as zero', () => {
    const sigs = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', heldMinutes: 40 }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', heldMinutes: 60 }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', heldMinutes: null }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', heldMinutes: null }),
    ]);
    // Counting the nulls as 0 would give a median of 20; excluding them gives 50.
    expect(sigs[0].medianHeld).toBe(50);
    expect(sigs[0].heldN).toBe(2);
    expect(sigs[0].fires).toBe(4);
  });

  it('no instance carries a hold → medianHeld null and heldN 0 (the thin-column case)', () => {
    const sigs = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B' }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B' }),
    ]);
    expect(sigs[0].medianHeld).toBeNull();
    expect(sigs[0].heldN).toBe(0);
    expect(sigs[0].pastFloor).toBe(0);
  });

  it('pastFloor scales with the WINDOW — an identical 30m hold clears 15m but not 1h', () => {
    const held = { heldMinutes: 30 };
    const short = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', ...held }),
    ]);
    const long = buildSignatures([
      row({ axis: 'PRICE', window: '1h', previousLabel: 'A', newLabel: 'B', ...held }),
    ]);
    expect(short[0].pastFloor).toBe(1); // 30 ≥ 15
    expect(long[0].pastFloor).toBe(0); // 30 < 60
  });

  it('a hold exactly ON the floor counts as clearing it', () => {
    const sigs = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', heldMinutes: 15 }),
    ]);
    expect(sigs[0].pastFloor).toBe(1);
  });

  it('checks count only GRADED instances; ungraded ones do not dilute the fraction', () => {
    const conj = (c1: boolean, c3: boolean, c4: boolean) => ({
      conjunction: { c1Vol: c1, c3Flow: c3, c4Brief: c4, grade: 'X' },
    });
    const sigs = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', ...conj(true, false, true) }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', ...conj(true, true, false) }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B' }), // ungraded
    ]);
    expect(sigs[0].checks).toEqual({ c1: 2, c3: 1, c4: 1, n: 2 });
    expect(sigs[0].fires).toBe(3);
  });

  it('NO graded instance → checks null (the return-to-BALANCED case, ruled to render "—")', () => {
    const sigs = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'DRIFT_UP', newLabel: 'BALANCED' }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'DRIFT_UP', newLabel: 'BALANCED' }),
    ]);
    expect(sigs[0].checks).toBeNull();
  });

  it('instances are newest-first and `newest` is the newest instance', () => {
    const sigs = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', createdAt: 100 }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', createdAt: 300 }),
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', createdAt: 200 }),
    ]);
    expect(sigs[0].instances.map((i) => i.createdAt)).toEqual([300, 200, 100]);
    expect(sigs[0].newest).toBe(300);
  });

  it('sorted by fires desc, ties broken on recency', () => {
    const sigs = buildSignatures([
      row({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B', createdAt: 100 }),
      row({ axis: 'PRICE', window: '30m', previousLabel: 'A', newLabel: 'B', createdAt: 500 }),
      row({ axis: 'PRICE', window: '1h', previousLabel: 'A', newLabel: 'B', createdAt: 100 }),
      row({ axis: 'PRICE', window: '1h', previousLabel: 'A', newLabel: 'B', createdAt: 900 }),
    ]);
    expect(sigs[0].window).toBe('1h'); // 2 fires
    expect(sigs[1].window).toBe('30m'); // 1 fire, newer
    expect(sigs[2].window).toBe('15m');
  });

  it('empty input → no signatures', () => {
    expect(buildSignatures([])).toEqual([]);
  });
});

describe('exitsFromCurrent — only transitions OUT of a label in force', () => {
  const sigs = buildSignatures([
    row({ axis: 'PRICE', window: '15m', previousLabel: 'BALANCED', newLabel: 'DRIFT_UP' }),
    row({ axis: 'PRICE', window: '15m', previousLabel: 'DRIFT_UP', newLabel: 'BALANCED' }),
    row({ axis: 'PRICE', window: '1h', previousLabel: 'BALANCED', newLabel: 'DRIFT_UP' }),
    row({ axis: 'VOL', window: '30m', previousLabel: 'QUIET', newLabel: 'ELEVATED' }),
  ]);

  it('keeps only signatures whose previousLabel is the pair’s live label', () => {
    const kept = exitsFromCurrent(sigs, [anchor('PRICE', '15m', 'BALANCED')]);
    expect(kept.map((s) => s.key)).toEqual(['PRICE|15m|BALANCED→DRIFT_UP']);
  });

  it('matches PER (axis, window) — the same label on another rung does not qualify', () => {
    // BALANCED is live on 15m only; the 1h BALANCED→DRIFT_UP signature must NOT appear.
    const kept = exitsFromCurrent(sigs, [anchor('PRICE', '15m', 'BALANCED')]);
    expect(kept.some((s) => s.window === '1h')).toBe(false);
  });

  it('separates the axes — a VOL label does not unlock a PRICE signature', () => {
    const kept = exitsFromCurrent(sigs, [anchor('VOL', '30m', 'QUIET')]);
    expect(kept.map((s) => s.key)).toEqual(['VOL|30m|QUIET→ELEVATED']);
  });

  it('a null label (unfilled rung / no ladder frame) contributes nothing', () => {
    expect(exitsFromCurrent(sigs, [anchor('PRICE', '15m', null)])).toEqual([]);
  });

  it('unions across pairs — every monitored rung offers its own exits', () => {
    const kept = exitsFromCurrent(sigs, [
      anchor('PRICE', '15m', 'BALANCED'),
      anchor('PRICE', '1h', 'BALANCED'),
      anchor('VOL', '30m', 'QUIET'),
    ]);
    expect(kept).toHaveLength(3);
  });

  it('no anchors at all → nothing (RANGE mode shows the unfiltered table instead)', () => {
    expect(exitsFromCurrent(sigs, [])).toEqual([]);
  });
});

describe('signatureKey', () => {
  it('is stable and carries all four identity fields', () => {
    expect(
      signatureKey({ axis: 'PRICE', window: '15m', previousLabel: 'A', newLabel: 'B' }),
    ).toBe('PRICE|15m|A→B');
  });
});
