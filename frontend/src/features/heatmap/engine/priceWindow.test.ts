import { describe, expect, it } from 'vitest';

import { viewForPrices } from './priceWindow';
import { TEX_ROWS } from './reDerive';

/**
 * Step 1.2's CPU half.
 *
 * The fixtures are gold's: a tick of 0.10, so a price of 3400.0 is tick 34,000,
 * and a viewport base of 34,000 puts that price on texture row 0. Whole numbers
 * throughout, because an arm that has to round is an arm testing the rounding.
 */

const TICK = 0.1;
const BASE = 34_000; // the viewport base tick, so price 3400.0 sits on row 0
const Q = 1; // gold's quantum: one tick to a row. NQ's four are in engineQuantum

describe('viewForPrices', () => {
  it('with no window, spreads the whole texture over the pane', () => {
    // The control, and the behaviour `/dev/heatmap` depends on.
    expect(viewForPrices(null, BASE, Q)).toEqual({ rowAtBottom: 0, rowSpan: TEX_ROWS });
  });

  it('resolves the pane edges into texture rows', () => {
    expect(
      viewForPrices({ loPrice: 3400, hiPrice: 3410, tickSize: TICK }, BASE, Q),
    ).toEqual({ rowAtBottom: 0, rowSpan: 100 });
  });

  it('a pane opening below the texture base gives a negative bottom row', () => {
    // The arm the shader's lower bound exists for. The chart's low is wherever
    // the user left it and has no reason to sit inside the book's band, so the
    // rows below it are outside the texture and must not be drawn from.
    expect(
      viewForPrices({ loPrice: 3390, hiPrice: 3400, tickSize: TICK }, BASE, Q),
    ).toEqual({ rowAtBottom: -100, rowSpan: 100 });
  });

  it('the tick size sets the span, not the price distance', () => {
    // Same ten points of price as the arm above, on a quarter-point tick. A
    // mapping that ignored the tick would return the same span for both.
    expect(
      viewForPrices({ loPrice: 3400, hiPrice: 3410, tickSize: 0.25 }, 13_600, Q),
    ).toEqual({ rowAtBottom: 0, rowSpan: 40 });
  });

  it('with nothing ingested there is no base to resolve against', () => {
    // Control. `viewportBaseTick` is null until the first column lands, and a
    // row derived from it then would be a row of an empty texture.
    expect(
      viewForPrices({ loPrice: 3400, hiPrice: 3410, tickSize: TICK }, null, Q),
    ).toEqual({ rowAtBottom: 0, rowSpan: TEX_ROWS });
  });
});
