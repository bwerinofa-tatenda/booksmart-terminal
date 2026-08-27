import '@testing-library/jest-dom/vitest';
import { cleanup, configure } from '@testing-library/react';
import { afterEach } from 'vitest';
import { resetAllViewCaches } from '../lib/viewCache';

// Testing Library's async utils default to 1000 ms, which describes an idle
// host, not the app: findBy/waitFor trip under full-suite load (D441). 4000
// stays under vitest's 5000 ms testTimeout, so a hung render still dumps DOM.
configure({ asyncUtilTimeout: 4000 });

afterEach(() => {
  cleanup();
  // A view cache deliberately outlives an unmount (U17), so `cleanup()` alone no
  // longer gets back to a cold app — the next test would inherit warm rows and
  // never see the loading state it asserts.
  resetAllViewCaches();
});

/* ---- jsdom polyfills ---------------------------------------------------- */

// localStorage/sessionStorage: the jsdom-29-under-vitest storage object has no
// methods — install a functional in-memory Storage so zustand persist works.
class MemoryStorage implements Storage {
  private map = new Map<string, string>();
  get length(): number {
    return this.map.size;
  }
  clear(): void {
    this.map.clear();
  }
  getItem(key: string): string | null {
    return this.map.get(key) ?? null;
  }
  key(index: number): string | null {
    return [...this.map.keys()][index] ?? null;
  }
  removeItem(key: string): void {
    this.map.delete(key);
  }
  setItem(key: string, value: string): void {
    this.map.set(key, String(value));
  }
}

for (const name of ['localStorage', 'sessionStorage'] as const) {
  if (typeof window[name]?.clear !== 'function') {
    const storage = new MemoryStorage();
    Object.defineProperty(window, name, { configurable: true, value: storage });
    Object.defineProperty(globalThis, name, { configurable: true, value: storage });
  }
}

// matchMedia (jsdom lacks it) — default: dark scheme, motion allowed.
if (typeof window.matchMedia !== 'function') {
  Object.defineProperty(window, 'matchMedia', {
    writable: true,
    value: (query: string): MediaQueryList =>
      ({
        matches: false,
        media: query,
        onchange: null,
        addEventListener: () => undefined,
        removeEventListener: () => undefined,
        addListener: () => undefined,
        removeListener: () => undefined,
        dispatchEvent: () => false,
      }) as unknown as MediaQueryList,
  });
}

// ResizeObserver (jsdom lacks it).
if (typeof globalThis.ResizeObserver !== 'function') {
  class ResizeObserverMock {
    observe(): void {}
    unobserve(): void {}
    disconnect(): void {}
  }
  globalThis.ResizeObserver = ResizeObserverMock as unknown as typeof ResizeObserver;
}

// Canvas 2D context stub (jsdom returns null without the `canvas` package).
function makeCtx(): CanvasRenderingContext2D {
  const gradient = { addColorStop: () => undefined };
  const ctx = {
    setTransform: () => undefined,
    clearRect: () => undefined,
    beginPath: () => undefined,
    closePath: () => undefined,
    moveTo: () => undefined,
    lineTo: () => undefined,
    arc: () => undefined,
    rect: () => undefined,
    roundRect: () => undefined,
    fill: () => undefined,
    stroke: () => undefined,
    fillRect: () => undefined,
    strokeRect: () => undefined,
    fillText: () => undefined,
    setLineDash: () => undefined,
    save: () => undefined,
    restore: () => undefined,
    translate: () => undefined,
    scale: () => undefined,
    measureText: () => ({ width: 10 }),
    createLinearGradient: () => gradient,
  };
  return ctx as unknown as CanvasRenderingContext2D;
}

// Only '2d'. The stub used to answer every context id with this same object,
// so `getContext('webgl2')` came back truthy and carrying none of WebGL's
// methods, which is worse than the null a real headless browser returns: a
// renderer that guards on null passes the guard and then dies on the first
// call. There is no GPU here, so null is the honest answer for anything else.
HTMLCanvasElement.prototype.getContext = function getContext(contextId: string) {
  return contextId === '2d' ? makeCtx() : null;
} as unknown as typeof HTMLCanvasElement.prototype.getContext;

// scrollIntoView (jsdom lacks it) — Chip click-to-scroll.
if (typeof Element.prototype.scrollIntoView !== 'function') {
  Element.prototype.scrollIntoView = () => undefined;
}
