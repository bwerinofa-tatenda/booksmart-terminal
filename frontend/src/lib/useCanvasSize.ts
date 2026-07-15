import { useEffect, useState, type RefObject } from 'react';

export interface CanvasSize {
  width: number;
  height: number;
}

/**
 * Tracks a canvas element's CSS size via ResizeObserver (DPR is read fresh at
 * draw time, never stored). StrictMode-idempotent: the observer is created in
 * the effect and disconnected in its cleanup.
 */
export function useCanvasSize(ref: RefObject<HTMLCanvasElement | null>): CanvasSize {
  const [size, setSize] = useState<CanvasSize>({ width: 0, height: 0 });

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const update = () => {
      const r = el.getBoundingClientRect();
      setSize((prev) =>
        prev.width === r.width && prev.height === r.height
          ? prev
          : { width: r.width, height: r.height },
      );
    };
    update();
    const ro = new ResizeObserver(update);
    ro.observe(el);
    return () => {
      ro.disconnect();
    };
  }, [ref]);

  return size;
}
