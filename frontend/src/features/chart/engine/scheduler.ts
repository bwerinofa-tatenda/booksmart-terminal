/**
 * rAF-coalesced dirty-flag scheduler (§5 P4a — the ONE production addition over
 * the mockup, which redraws synchronously per event). Many `invalidate()` calls
 * within a frame collapse to a SINGLE draw on the next animation frame — the hard
 * perf gate (500 TRADEs ⇒ ≤1 draw/rAF) rides on this.
 *
 * The rAF/cancel pair is injectable so tests can drive frames deterministically.
 */

export interface RafLike {
  request: (cb: FrameRequestCallback) => number;
  cancel: (handle: number) => void;
}

const defaultRaf: RafLike = {
  request: (cb) => requestAnimationFrame(cb),
  cancel: (h) => {
    cancelAnimationFrame(h);
  },
};

export class RafScheduler {
  private readonly draw: () => void;
  private readonly raf: RafLike;
  private handle = 0;
  private dirty = false;
  private disposed = false;

  constructor(draw: () => void, raf: RafLike = defaultRaf) {
    this.draw = draw;
    this.raf = raf;
  }

  /** Mark dirty + schedule ONE frame. Repeated calls before the frame are free. */
  invalidate(): void {
    if (this.disposed || this.dirty) return;
    this.dirty = true;
    this.handle = this.raf.request(() => {
      this.handle = 0;
      this.dirty = false;
      if (!this.disposed) this.draw();
    });
  }

  /** Draw NOW, cancelling any pending frame (mount/resize/theme — never hot path). */
  flush(): void {
    if (this.disposed) return;
    if (this.handle) {
      this.raf.cancel(this.handle);
      this.handle = 0;
    }
    this.dirty = false;
    this.draw();
  }

  /** True while a frame is scheduled but not yet run (perf-gate assertion hook). */
  get pending(): boolean {
    return this.dirty;
  }

  dispose(): void {
    this.disposed = true;
    if (this.handle) {
      this.raf.cancel(this.handle);
      this.handle = 0;
    }
    this.dirty = false;
  }
}
