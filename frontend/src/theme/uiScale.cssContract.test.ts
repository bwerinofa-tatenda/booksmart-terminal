/**
 * The rem contract, swept across the whole stylesheet tree.
 *
 * `uiScale.ts:3` states that the 90/100/110 setting scales all UI-chrome text by driving the
 * root `html` font-size, "which every chrome `font-size` declaration now expresses in `rem`".
 * That held for 22 of the 24 stylesheets and had silently stopped holding for `chart.css`,
 * whose entire control bar was opted out of the setting.
 *
 * Nothing caught the drift, and nothing could have. A px font-size is valid CSS that simply
 * ignores the root, so the breach is invisible to TypeScript, to eslint, and to every render
 * test, since those all run at 100% where rem and px agree by construction. The contract was
 * stated in a docstring and enforced by nobody.
 *
 * This is the enforcement. Every px font-size under `src/` must be listed below with the
 * reason it sits outside the scale on purpose. A new one fails this test, and the fix is
 * either `rem` or an entry here saying why not.
 */

import { readdirSync, readFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { describe, expect, it } from 'vitest';
import { pxToRem } from './uiScale';

const SRC = join(process.cwd(), 'src');

/** px font-sizes that are deliberately outside the UI scale, as `<file> :: <selector>`. */
const EXEMPT: string[] = [
  // The anchor. These four ARE the scale: every rem in the app resolves against
  // `html{font-size}`, so it cannot be written in rem without defining itself in its own terms.
  'theme/base.css :: html',
  'theme/base.css :: :root[data-ui-scale="90"]',
  'theme/base.css :: :root[data-ui-scale="100"]',
  'theme/base.css :: :root[data-ui-scale="110"]',

  // The chart-text ladder, which `uiScale.ts:10` puts on a separate path (`data-chtext`).
  // These DOM chips are one half of a pair whose other half is drawn on the canvas:
  // `ChartEngine.ts:779` reads `data-chtext` and sizes canvas text from `FS_MAP`
  // (`types.ts:259`) at 7.5 / 8.5 / 9.5 / 11 / 12.5 px, while `.lvl .p` runs
  // 8 / 9 / 10 / 11.5 / 13 across those same five steps. In rem the DOM half would scale with
  // the UI setting while its canvas twin stayed pinned, and the gutter labels would drift off
  // the price rows they name.
  'features/chart/chart.css :: .lvl .p',
  'features/chart/chart.css :: .lvl .d',
  "features/chart/chart.css :: :root[data-chtext='xs'] .lvl .p",
  "features/chart/chart.css :: :root[data-chtext='xs'] .lvl .d",
  "features/chart/chart.css :: :root[data-chtext='s'] .lvl .p",
  "features/chart/chart.css :: :root[data-chtext='s'] .lvl .d",
  "features/chart/chart.css :: :root[data-chtext='l'] .lvl .p",
  "features/chart/chart.css :: :root[data-chtext='l'] .lvl .d",
  "features/chart/chart.css :: :root[data-chtext='xl'] .lvl .p",
  "features/chart/chart.css :: :root[data-chtext='xl'] .lvl .d",

  // The last-price chip, exempt for the ladder's geometry rather than for the ladder itself.
  // `renderGutter` (`ChartEngine.ts:1129`) creates it into the same gutter as the `.lvl` chips
  // and holds a 22px exclusion band between them (`ChartEngine.ts:1088`, pinned by
  // `ChartEngine.test.ts:243`). That band is computed in px, so a chip whose rendered height
  // moved with the UI scale would collide with its neighbours at 110%.
  'features/chart/chart.css :: #lastpx',
];

/**
 * The chart chrome this contract covers, with the px size each carried before conversion.
 * Asserting the size, not merely the unit, is what stops a conversion that changes appearance
 * at 100%: `rem` alone would accept any value.
 */
const CHART_CHROME: Record<string, number> = {
  '.tf button': 10,
  '#ohlc': 10.5,
  '#histpill': 9.5,
  // The U1 control row, which absorbed `#jumplive` and the toolbar's zoom pair. It
  // carries the size for the whole row now, so `#jumplive` inherits and declares none.
  // 10 until the operator saw the row built and asked for larger buttons; 14 since.
  // The number is updated rather than left to fail, because what this contract exists
  // to catch is a px declaration escaping the scale, not a deliberate resize. Freezing
  // the original value forever would make every intended change look like a breach.
  '#chartctl button': 14,
};

/** A px length in a `font-size`, or in the `font` shorthand that would otherwise evade it. */
const PX_FONT = /font(?:-size)?:\s*[^;{}]*?[\d.]+px/;

/** Every `.css` under `src/`. */
function cssFiles(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const full = join(dir, e.name);
    if (e.isDirectory()) return cssFiles(full);
    return e.name.endsWith('.css') ? [full] : [];
  });
}

/** Flat (selector, body) pairs. An enclosing at-rule prelude is dropped, which is enough here. */
function rules(css: string): { selector: string; body: string }[] {
  return css
    .replace(/\/\*[\s\S]*?\*\//g, '')
    .split('}')
    .flatMap((chunk) => {
      const open = chunk.lastIndexOf('{');
      if (open === -1) return [];
      const selector = chunk
        .slice(0, open)
        .replace(/^[\s\S]*\{/, '')
        .replace(/\s+/g, ' ')
        .trim();
      return [{ selector, body: chunk.slice(open + 1) }];
    });
}

function chartRules(): Map<string, string> {
  const css = readFileSync(join(SRC, 'features', 'chart', 'chart.css'), 'utf8');
  return new Map(rules(css).map((r) => [r.selector, r.body]));
}

describe('every chrome font-size is on the UI scale', () => {
  it('names the parser control, so a silent parse failure cannot pass the sweep', () => {
    // Three claims at once: px is found (`.a`), an at-rule prelude is stripped off the
    // selector rather than becoming part of it (`.b`), and rem is not flagged (`.c`).
    const found = rules(
      '.a{font-size:11px}\n@media (min-width:1px){.b{font-size:9px}}\n.c{font-size:0.5rem}',
    )
      .filter((r) => PX_FONT.test(r.body))
      .map((r) => r.selector);
    expect(found).toEqual(['.a', '.b']);
  });

  it('has no px font-size outside the documented exemptions', () => {
    const offenders = cssFiles(SRC).flatMap((file) => {
      const rel = relative(SRC, file).split(sep).join('/');
      return rules(readFileSync(file, 'utf8'))
        .filter((r) => PX_FONT.test(r.body))
        .map((r) => `${rel} :: ${r.selector}`);
    });
    expect(offenders.sort()).toEqual([...EXEMPT].sort());
  });

  it('leaves the chart chrome at its exact original size at 100%', () => {
    const bySelector = chartRules();
    for (const [selector, px] of Object.entries(CHART_CHROME)) {
      expect(bySelector.get(selector)).toContain(`font-size: ${pxToRem(px)};`);
    }
  });
});
