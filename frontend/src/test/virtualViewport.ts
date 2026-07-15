/**
 * jsdom reports 0 for `offsetHeight`/`offsetWidth`, and @tanstack/react-virtual
 * measures its scroll element through those (virtual-core `getRect`). `vi.spyOn`
 * on the getter does NOT override jsdom's definition, so redefine the property
 * directly to give the virtualizer a non-zero viewport in RTL tests.
 */

function define(prop: 'offsetHeight' | 'offsetWidth', value: number): void {
  Object.defineProperty(HTMLElement.prototype, prop, { configurable: true, get: () => value });
}

/** Give every element a 800×600 box so the virtualizer renders a visible window. */
export function setVirtualViewport(): void {
  define('offsetHeight', 600);
  define('offsetWidth', 800);
}

/** Restore jsdom's default (0). */
export function restoreVirtualViewport(): void {
  define('offsetHeight', 0);
  define('offsetWidth', 0);
}
