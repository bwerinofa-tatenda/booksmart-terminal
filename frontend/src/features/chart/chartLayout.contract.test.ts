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
import { bands } from './engine/bands';

const SRC = join(process.cwd(), 'src');

function readText(file: string, re: RegExp, what: string): string {
  const m = re.exec(readFileSync(file, 'utf8'));
  if (m === null) throw new Error(`could not read ${what} from ${file}`);
  return m[1];
}

function readNumber(file: string, re: RegExp, what: string): number {
  return Number(readText(file, re, what));
}

describe('chart layout: the control bar clears the time axis', () => {
  it('#chartctl sits at or above the PAD_B band the engine draws the axis into', () => {
    const padB = readNumber(
      join(SRC, 'features', 'chart', 'engine', 'ChartEngine.ts'),
      /^export const PAD_B = (\d+(?:\.\d+)?);/m,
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
 * The chrome used to be one constant, `GUT = 136`, and this test used to assert that the
 * CSS offset was exactly half of it. The gutter redesign (GD1) makes it a computed value
 * that differs between the wide and narrow arms, so half of it cannot be written into a
 * stylesheet at all. The coupling survives in a different form: the engine publishes the
 * chrome as a CSS custom property on `#chartwrap` every draw, and the stylesheet centres
 * on that property. What this test pins is that the two use the SAME property name, which
 * is the part no compiler checks and the part that fails silently, because an unknown
 * `var()` falls back and leaves the bar plausibly but wrongly placed.
 */
describe('chart layout: the control bar is centred on the plot, not on the wrap', () => {
  it('#chartctl centres on the chrome custom property the engine publishes', () => {
    const inCss = readText(
      join(SRC, 'features', 'chart', 'chart.css'),
      /#chartctl \{[^}]*?\bleft:\s*calc\(\s*50%\s*-\s*var\(\s*(--[a-z0-9-]+)/,
      '#chartctl left custom property',
    );
    const inEngine = readText(
      join(SRC, 'features', 'chart', 'engine', 'ChartEngine.ts'),
      /setProperty\(\s*'(--[a-z0-9-]+)'/,
      'the chrome property the engine sets',
    );

    // Premise: both were actually found, so the comparison below is not two empty
    // strings agreeing with each other.
    expect(inCss).toMatch(/^--/);
    expect(inEngine).toMatch(/^--/);

    expect(inCss).toBe(inEngine);
  });

  /**
   * F7 of `docs/chart-gutter-redesign-g1-g4-review.md`. The `var()` fallback covers the
   * window between the element being laid out and the first draw publishing a value, so
   * it has to be a chrome the engine can actually produce. It was 136, the pre-redesign
   * constant, which no code path computes any more: the bar starts 69 px off centre and
   * jumps when the first draw lands. The narrow arm is the right default because it is
   * what every width below the profile breakpoint resolves to.
   *
   * The CSS side is read from source, as everywhere else in this file. The TypeScript side
   * is CALLED rather than read, because the narrow chrome is a sum of four ruled widths
   * rather than a literal, so a regex would pin the spelling and not the value; calling
   * `bands()` re-tests the relationship whenever any of the four moves.
   */
  it('falls back to a chrome the engine can actually produce', () => {
    const fallback = readNumber(
      join(SRC, 'features', 'chart', 'chart.css'),
      /#chartctl \{[^}]*?\bleft:\s*calc\(\s*50%\s*-\s*var\(\s*--[a-z0-9-]+\s*,\s*(\d+(?:\.\d+)?)px/,
      '#chartctl chrome fallback',
    );
    expect(fallback).toBe(bands(800, false).chrome);
  });

  it('divides that property by two rather than by any other number', () => {
    // Half the chrome is what moves the bar from the wrap's centre to the plot's, and
    // it is the one piece of the old assertion that still has a fixed value.
    const divisor = readNumber(
      join(SRC, 'features', 'chart', 'chart.css'),
      /#chartctl \{[^}]*?\bleft:\s*calc\(\s*50%\s*-\s*var\([^)]*\)\s*\/\s*(\d+(?:\.\d+)?)\s*\)/,
      '#chartctl chrome divisor',
    );
    expect(divisor).toBe(2);
  });
});
