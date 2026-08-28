/**
 * The four-selector contract for theme tokens.
 *
 * A viewer is in one of THREE states, not two: an explicit choice stamps
 * `data-theme` on the root, and the default setting stamps nothing at all, where
 * only `prefers-color-scheme` separates light from dark. So every themed token
 * needs a value in four places - the bare `:root` default, the light media query,
 * and both `[data-theme]` stamps - and a token that reaches only some of them
 * renders one theme's ink on the other theme's ground for whoever is in the state
 * it missed.
 *
 * That breach is invisible to TypeScript and to every render test, because jsdom
 * reports no `prefers-color-scheme` and stamps no attribute, so the tests all run
 * in the one state a partial token still looks right in.
 */

import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

const TOKENS = join(process.cwd(), 'src', 'theme', 'tokens.css');

type Rule = { at: string; selector: string; body: string };

/** (at-rule context, selector, body) triples. The context is kept, which is the whole
 *  point here: `:root` inside the light query and `:root` outside it are different rules
 *  and a parser that drops the prelude reports them as one. */
function rules(css: string): Rule[] {
  const clean = css.replace(/\/\*[\s\S]*?\*\//g, '');
  const out: Rule[] = [];
  const stack: string[] = [];
  let head = '';
  for (let i = 0; i < clean.length; i++) {
    const ch = clean[i];
    if (ch === '{') {
      const name = head.replace(/\s+/g, ' ').trim();
      head = '';
      if (name.startsWith('@')) {
        stack.push(name);
        continue;
      }
      let depth = 1;
      let j = i + 1;
      while (j < clean.length && depth > 0) {
        if (clean[j] === '{') depth += 1;
        else if (clean[j] === '}') depth -= 1;
        j += 1;
      }
      out.push({ at: stack.join(' '), selector: name, body: clean.slice(i + 1, j - 1) });
      i = j - 1;
    } else if (ch === '}') {
      stack.pop();
      head = '';
    } else {
      head += ch;
    }
  }
  return out;
}

const declared = (body: string): string[] => [...body.matchAll(/(--[a-z0-9-]+)\s*:/g)].map((m) => m[1]);

const LIGHT_QUERY = '@media (prefers-color-scheme: light)';

/** The four rules a themed token has to reach, as (at-rule, selector) pairs. The custom
 *  palette's own `[data-scheme]` blocks are a separate layer and are excluded: they
 *  override some of these and inherit the rest, which is correct. */
const ARMS: { name: string; at: string; selector: string }[] = [
  { name: 'the bare :root default', at: '', selector: ':root' },
  { name: 'the light media query', at: LIGHT_QUERY, selector: ':root' },
  { name: 'the light stamp', at: '', selector: ':root[data-theme="light"]' },
  { name: 'the dark stamp', at: '', selector: ':root[data-theme="dark"]' },
];

function armTokens(css: string): Map<string, Set<string>> {
  const parsed = rules(css);
  return new Map(
    ARMS.map((arm) => [
      arm.name,
      new Set(
        parsed
          .filter((r) => r.at === arm.at && r.selector === arm.selector)
          .flatMap((r) => declared(r.body)),
      ),
    ]),
  );
}

describe('every themed token reaches all four theme selectors', () => {
  it('names the parser control, so a silent parse failure cannot pass the sweep', () => {
    // The sweep below is a set DIFFERENCE, so a parser that returned nothing would
    // report every arm complete. Three claims: the two `:root` rules are told apart by
    // their at-rule context, and a token inside the query is not credited to the bare one.
    const parsed = armTokens(
      `:root{--a:1;--b:2}\n${LIGHT_QUERY}{:root{--a:9}}\n` +
        ':root[data-theme="light"]{--a:9}\n:root[data-theme="dark"]{--a:1}\n',
    );
    expect([...(parsed.get('the bare :root default') ?? [])]).toEqual(['--a', '--b']);
    expect([...(parsed.get('the light media query') ?? [])]).toEqual(['--a']);
    expect([...(parsed.get('the dark stamp') ?? [])]).toEqual(['--a']);
  });

  it('defines each of them in all four, so no viewer state falls through', () => {
    const arms = armTokens(readFileSync(TOKENS, 'utf8'));
    // A token is THEMED if it takes a different value under light, which is exactly the
    // set the light query names. Anything else is a constant and belongs in `:root` alone.
    const themed = arms.get('the light media query') ?? new Set<string>();
    // Second half of the control: the themed set is the thing being swept, so an empty
    // one passes the assertion below while measuring nothing.
    expect(themed.size).toBeGreaterThanOrEqual(16);
    expect(themed).toContain('--shadow-float');

    const gaps = ARMS.map((arm) => ({
      arm: arm.name,
      missing: [...themed].filter((t) => !arms.get(arm.name)?.has(t)).sort(),
    })).filter((g) => g.missing.length > 0);
    expect(gaps).toEqual([]);
  });
});
