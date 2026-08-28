import { describe, expect, it } from 'vitest';

import { MAX_COLUMNS, MIN_COLUMNS, columnBudget } from './columnBudget';

/**
 * Step 1.3, staged the way 1.1 and 1.2 were: the module ships answering with
 * today's behaviour, which is the server's own default for a request carrying
 * no budget, so these arms fail on the arithmetic rather than on an import.
 *
 * The budget is the only lever the client has over the tier. `select_tier`
 * takes the span and this number and picks the finest tier that fits, so a
 * budget that is too small is a coarse heatmap and one that is too large is a
 * request the server clamps without saying so.
 */

const DEFAULT_BUDGET = 2600;

describe('columnBudget', () => {
  it('spends one column per device pixel', () => {
    expect(columnBudget(1280, 1)).toBe(1280);
  });

  it('asks in device pixels, not css pixels', () => {
    // The property a css-pixel budget would get wrong on every retina display:
    // half the columns for the same plot, so a tier coarser than it needs.
    expect(columnBudget(1280, 2)).toBe(2560);
  });

  it('rounds a fractional ratio up rather than short', () => {
    // 1.25 and 1.5 are ordinary Windows scaling factors, so this is the common
    // case rather than the edge one.
    expect(columnBudget(1281, 1.5)).toBe(1922);
  });

  it('asks for no more than the server would serve', () => {
    // Past the clamp the client would believe it had a column per pixel while
    // being served two thirds of one, and nothing in the reply says so.
    expect(columnBudget(3000, 2)).toBe(MAX_COLUMNS);
  });

  it('asks for no less than the server would serve', () => {
    expect(columnBudget(100, 1)).toBe(MIN_COLUMNS);
  });

  it('a plot with no width yet asks for nothing at all', () => {
    // Before the first layout `getBoundingClientRect` is zero. Asked with that,
    // the server clamps up to 200 columns, which over any real span selects the
    // coarsest tier: 256-second buckets answering a two-minute viewport.
    expect(columnBudget(0, 2)).toBeNull();
  });

  it('a width that did not parse asks for nothing at all', () => {
    // The plot width is the wrap less `--chart-chrome`, read through
    // `parseFloat`, which answers NaN for a property that is missing or
    // malformed. Unrefused it reaches the query string as `max_columns=NaN`.
    expect(columnBudget(Number.NaN, 2)).toBeNull();
  });

  it('a ratio that is not a ratio asks for nothing at all', () => {
    // Same property as the zero width above: the pixel count is not real yet.
    expect(columnBudget(1280, 0)).toBeNull();
  });

  it('a plot at the default budget asks for the default', () => {
    // Control. Passes against the staged red, so a failure here is the harness.
    expect(columnBudget(DEFAULT_BUDGET, 1)).toBe(DEFAULT_BUDGET);
  });

  it('always asks for a whole number of columns', () => {
    // Control on the shape rather than the value: a fractional budget reaches
    // `int()` on the server, which answers `invalid_max_columns` for a float
    // string and truncates otherwise.
    expect(Number.isInteger(columnBudget(1281, 1.5))).toBe(true);
  });
});
