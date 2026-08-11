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
