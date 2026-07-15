/** Canvas color helpers. Canvas can't consume CSS color-mix()/var(), so token
 *  values are read per draw via getComputedStyle and mixed here. */

function parseHex(color: string): [number, number, number] | null {
  const m = /^#([0-9a-f]{6})$/i.exec(color.trim());
  if (!m) return null;
  const n = parseInt(m[1], 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

/** `rgba()` of a hex color; passes non-hex values through untouched. */
export function withAlpha(color: string, alpha: number): string {
  const c = parseHex(color);
  if (!c) return color;
  return `rgba(${c[0]},${c[1]},${c[2]},${alpha})`;
}

/** sRGB mix of two hex colors: t=0 → a, t=1 → b (JS twin of CSS color-mix in srgb). */
export function mixHex(a: string, b: string, t: number): string {
  const ca = parseHex(a);
  const cb = parseHex(b);
  if (!ca || !cb) return a;
  const ch = (i: number) => Math.round(ca[i] + (cb[i] - ca[i]) * t);
  return `rgb(${ch(0)},${ch(1)},${ch(2)})`;
}

/** Read a CSS custom property off an element (cascade-resolved), with fallback. */
function readToken(el: Element, name: string, fallback: string): string {
  const v = getComputedStyle(el).getPropertyValue(name).trim();
  return v || fallback;
}

/** The token set every micro-chart needs, read fresh per draw (D25). */
export interface ChartTokens {
  bg0: string;
  bg1: string;
  bg3: string;
  line: string;
  lineSoft: string;
  ink: string;
  inkMid: string;
  inkLow: string;
  bull: string;
  bear: string;
  accent: string;
  warn: string;
}

export function readChartTokens(el: Element): ChartTokens {
  return {
    bg0: readToken(el, '--bg0', '#0A0B0D'),
    bg1: readToken(el, '--bg1', '#101216'),
    bg3: readToken(el, '--bg3', '#1A1E24'),
    line: readToken(el, '--line', '#22262D'),
    lineSoft: readToken(el, '--line-soft', '#1A1D23'),
    ink: readToken(el, '--ink', '#E8EAED'),
    inkMid: readToken(el, '--ink-mid', '#9BA3AD'),
    inkLow: readToken(el, '--ink-low', '#5C6570'),
    bull: readToken(el, '--bull', '#35A26C'),
    bear: readToken(el, '--bear', '#E5484D'),
    accent: readToken(el, '--accent', '#B9892F'),
    warn: readToken(el, '--warn', '#C9822E'),
  };
}
