/**
 * The control bar must not sit on the time axis.
 *
 * The engine reserves the bottom `PAD_B` px of the canvas for the x-axis and draws
 * into it: the axis line at `H - PAD_B`, ticks 3px below that, the time stamps on a
 * baseline of `H - 8`, and the crosshair time chip. `#chartctl` is an opaque DOM
 * element positioned from the same bottom edge, so any `bottom` below `PAD_B` puts
 * it on top of all of that.
 *
 * U1 shipped at `bottom: 10px` against `PAD_B = 26` and covered the axis line
 * outright. Nothing caught it: jsdom does no layout, the golden harness compares
 * canvas geometry rather than DOM overlap, and the UI-scale gate measures font
 * sizes. The two numbers live in different languages in different files and had no
 * stated relationship, which is the actual defect this pins.
 *
 * Read from source rather than imported, so that moving EITHER number re-tests the
 * relationship instead of quietly satisfying it.
 */

import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

const SRC = join(process.cwd(), 'src');

function readNumber(file: string, re: RegExp, what: string): number {
  const m = re.exec(readFileSync(file, 'utf8'));
  if (m === null) throw new Error(`could not read ${what} from ${file}`);
  return Number(m[1]);
}

describe('chart layout: the control bar clears the time axis', () => {
  it('#chartctl sits at or above the PAD_B band the engine draws the axis into', () => {
    const padB = readNumber(
      join(SRC, 'features', 'chart', 'engine', 'ChartEngine.ts'),
      /^const PAD_B = (\d+(?:\.\d+)?);/m,
      'PAD_B',
    );
    const bottom = readNumber(
      join(SRC, 'features', 'chart', 'chart.css'),
      /#chartctl \{[^}]*?\bbottom:\s*(\d+(?:\.\d+)?)px/,
      '#chartctl bottom',
    );

    // Premise: both numbers were actually found and are meaningful, so the
    // comparison below is not two zeroes agreeing with each other.
    expect(padB).toBeGreaterThan(0);
    expect(bottom).toBeGreaterThan(0);

    expect(bottom).toBeGreaterThanOrEqual(padB);
  });
});

/**
 * The same defect on the other axis, found by review rather than by eye.
 *
 * `#chartwrap` is the whole canvas box, but the engine plots into `W - GUT` of it and
 * spends the remaining `GUT` px on the price axis (`plotW: W - GUT`). A bar centred on
 * the wrap with `left: 50%` therefore sits `GUT / 2` px right of the candles it belongs
 * to, at every viewport width; a constant offset, not a responsive drift.
 *
 * The fix hardcodes half of a number that lives in TypeScript, so it gets the same
 * treatment as `PAD_B` above: read BOTH from source and assert the relationship, so that
 * changing `GUT` re-tests the centring instead of silently un-centring the bar.
 *
 * Note 136 and not 128. The DOM gutter div is 128px and the engine computes with 136;
 * `chart.css:3-4` rules that the two are deliberately not reconciled. The bar is centred
 * on what the engine DRAWS, so the engine's number is the one that binds here.
 */
describe('chart layout: the control bar is centred on the plot, not on the wrap', () => {
  it('#chartctl offsets left by exactly half the price-axis gutter the engine reserves', () => {
    const gut = readNumber(
      join(SRC, 'features', 'chart', 'engine', 'ChartEngine.ts'),
      /^const GUT = (\d+(?:\.\d+)?);/m,
      'GUT',
    );
    const offset = readNumber(
      join(SRC, 'features', 'chart', 'chart.css'),
      /#chartctl \{[^}]*?\bleft:\s*calc\(\s*50%\s*-\s*(\d+(?:\.\d+)?)px\s*\)/,
      '#chartctl left offset',
    );

    // Premise: both numbers were actually found and are meaningful, so the
    // comparison below is not two zeroes agreeing with each other.
    expect(gut).toBeGreaterThan(0);
    expect(offset).toBeGreaterThan(0);

    expect(offset * 2).toBe(gut);
  });
});
