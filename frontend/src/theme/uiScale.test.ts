import { afterEach, describe, expect, it } from 'vitest';
import { useUiStore } from '../store/ui';
import {
  applyUiScale,
  initUiScale,
  pxToRem,
  UI_REM_BASE_PX,
  UI_SCALE_ROOT_PX,
} from './uiScale';

/**
 * D11: 100% must preserve the EXACT original pixel sizes. The proof is arithmetic:
 * every UI-chrome px value, converted to rem against the 16px anchor, round-trips
 * back to the same px (rem × 16 === px). These are the px values used across the
 * P0/shell CSS.
 */
const UI_CHROME_PX = [8, 8.5, 9, 9.5, 10, 10.5, 11, 11.5, 12, 13];

afterEach(() => {
  delete document.documentElement.dataset.uiScale;
  useUiStore.setState({ uiScalePct: 100 });
});

describe('pxToRem / 100% preserves px metrics', () => {
  it('uses a 16px rem anchor', () => {
    expect(UI_REM_BASE_PX).toBe(16);
  });

  it('every UI-chrome px round-trips exactly (rem × 16 === px)', () => {
    for (const px of UI_CHROME_PX) {
      const rem = pxToRem(px);
      expect(rem.endsWith('rem')).toBe(true);
      expect(Number.parseFloat(rem) * UI_REM_BASE_PX).toBe(px);
    }
  });

  it('maps the scale steps to the right root font-size (100% == 16px anchor)', () => {
    expect(UI_SCALE_ROOT_PX[100]).toBe(16);
    expect(UI_SCALE_ROOT_PX[90]).toBeCloseTo(14.4);
    expect(UI_SCALE_ROOT_PX[110]).toBeCloseTo(17.6);
  });
});

describe('applyUiScale / initUiScale', () => {
  it('stamps the scale on <html> as data-ui-scale', () => {
    applyUiScale(90);
    expect(document.documentElement.dataset.uiScale).toBe('90');
    applyUiScale(100);
    expect(document.documentElement.dataset.uiScale).toBe('100');
    applyUiScale(110);
    expect(document.documentElement.dataset.uiScale).toBe('110');
  });

  it('applies the store value and follows store changes; cleanup unhooks', () => {
    useUiStore.setState({ uiScalePct: 90 });
    const stop = initUiScale();
    expect(document.documentElement.dataset.uiScale).toBe('90');
    useUiStore.getState().setUiScale(110);
    expect(document.documentElement.dataset.uiScale).toBe('110');
    stop();
    useUiStore.getState().setUiScale(100);
    expect(document.documentElement.dataset.uiScale).toBe('110'); // no longer synced
  });
});
