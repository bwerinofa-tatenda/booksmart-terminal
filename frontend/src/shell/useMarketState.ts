import { useEffect, useRef, useState } from 'react';
import { useDataSource } from '../app/dataSourceContext';
import { finiteNumber, str } from '../lib/guard';
import { useProduct } from '../products/productContext';
import type { ProductId } from '../products/registry';

/**
 * Market-open state derived from the ACTIVE product's KILLZONE_UPDATE stream
 * (extracted verbatim from KillzoneChip's closed-aware logic). The killzone loop
 * broadcasts ~every 30s ONLY while the market is open, so a frame OLDER than
 * `STALE_AFTER_S` (3 cadences) — or no frame at all — means the market is closed.
 * Staleness is re-evaluated on a coarse ~30s interval tick + immediately on each
 * fresh frame — NEVER a per-render `Date.now()` in the hot path.
 *
 * `open` is TRISTATE: `null` = no killzone frame seen for THIS product yet (fresh
 * deploy / just after a product switch) → NEUTRAL, not closed; `true` = a fresh frame
 * (`nowSec − ts <= 90`); `false` = a frame was seen but has gone stale, OR none has
 * arrived for `NO_FRAME_CAP_S` since the wait began (empty latest-frame cache / a product
 * that never emits a killzone) — either way, market closed.
 *
 * A fresh frame carrying `phase: "break"` (#112, D123) ALSO maps to `open: null`. A
 * scheduled halt — the 16:15–16:30 ET equity-futures break, five times a week on ES and
 * NQ — is not "the page has stopped working", and an alarm that routine becomes wallpaper
 * before the day it matters. Neutral is the correct inheritance for every existing
 * consumer: idle status dot, no chart MARKET CLOSED watermark, and `useStructureLive`
 * keeps a clock-live session (only `false` demotes it). The one surface that says
 * anything is `SummaryStrip`, off `phase`/`resumesAt` below.
 * The `null` state suppresses the product-switch MARKET CLOSED flash — consumers render
 * neutral (no LIVE / no MARKET CLOSED / idle dot / KZ dash) for up to `NO_FRAME_CAP_S`,
 * i.e. until the first frame lands or the no-frame wait caps out.
 * Consumers (StatusDot is UNKEYED in the TopBar) rely on the subscription effect resetting
 * name/ts to null on `active` change so a product switch never re-serves the
 * previous product's frame.
 */

const STALE_AFTER_S = 90; // 3 × the 30s broadcast cadence
const TICK_MS = 30_000;

/**
 * How long to wait with NO killzone frame at all before calling the market closed —
 * deliberately SHORTER than `STALE_AFTER_S`, which measures the decay of a frame we
 * HAVE seen (3 missed cadences ⇒ genuinely dead). Nothing has to decay here: the
 * server replays its latest-only KILLZONE_UPDATE within milliseconds of `subscribe`,
 * so an empty cache means the killzone loop has not published since boot, and one
 * broadcast cadence plus margin is all the evidence that can ever arrive.
 *
 * Measured 2026-07-26 (market shut): `gc/options` reached MARKET CLOSED in 5s and
 * `es|nq/options` in 120s. Not a publisher difference — the loop is shared and gated
 * on `market_data_allowed()`, so NO product publishes while shut. GC was fast only
 * because its on-disk ring still holds a 2026-07-19 KILLZONE_UPDATE that restores
 * pre-stale; ES/NQ's rings hold no killzone at all (`latest_events`: DELTA, SVI) and
 * so had to wait out the 90s cap plus up to a 30s tick. GC's 5s is the accident —
 * once that fossil is cleared it takes this path too.
 */
const NO_FRAME_CAP_S = 40;

// Epoch-sec when the no-frame wait began, keyed by PRODUCT at MODULE scope so it is shared
// across every hook instance (the persistent TopBar StatusDot + each section page's own
// instance). A freshly-mounted instance (section-nav remount) ADOPTS the product's existing
// wait epoch instead of restarting its own — so once a product's wait has capped out to
// closed, re-entering a section stays closed instead of flashing a fresh neutral window
// indefinitely. Cleared on a genuine product switch (below) so the incoming mount re-seeds a fresh
// grace window from real time; otherwise never removed (bounded by the finite product set → no
// leak). Every value stored here is a REAL-time epoch (once-run initializer / switch effect, never
// the coarse tick clock), so the adopt-on-remount path can never inherit a stale `nowSec`.
const waitStartByProduct = new Map<ProductId, number>();

/** Market tristate as the WIRE carries it, plus `null` for "no frame seen yet". */
export type MarketPhase = 'open' | 'break' | 'closed';

export interface MarketState {
  /** null = no frame seen yet OR a scheduled break (neutral); true = open; false = closed. */
  open: boolean | null;
  /** The wire's tristate, or `null` before the first frame. `'closed'` is never SENT —
   *  it is what a stale/absent frame means, so it is derived here, not received. */
  phase: MarketPhase | null;
  /** ISO end of the current scheduled break; non-null only while `phase === 'break'`. */
  resumesAt: string | null;
  name: string | null;
  ts: number | null;
  stale: boolean;
}

export function useMarketState(): MarketState {
  const ds = useDataSource();
  const { active } = useProduct();
  const [name, setName] = useState<string | null>(null);
  // newest frame ts (epoch seconds — the worker coerces the ISO `ts` at the boundary).
  const [ts, setTs] = useState<number | null>(null);
  // Phase + resume instant of the NEWEST frame. Written only alongside `ts` (below) so
  // they can never describe a different frame than the one staleness is measured on.
  const [framePhase, setFramePhase] = useState<'open' | 'break'>('open');
  const [resumesAt, setResumesAt] = useState<string | null>(null);
  const [nowSec, setNowSec] = useState<number>(() => Math.floor(Date.now() / 1000));
  // Epoch-sec when the no-frame wait began (mount / product switch). After NO_FRAME_CAP_S of
  // waiting with NO frame at all, `open` caps out from null to false so a never-served product
  // (empty latest-frame cache on a cold weekend boot) still surfaces MARKET CLOSED instead of
  // staying neutral for hours. Seeded from the MODULE-scoped per-product epoch: a remount for a
  // product whose wait already expired adopts that past epoch → closed AT ONCE (not a new null
  // window); the first-ever wait for a product records `now`. (useState initializers run once,
  // so the map read/write here is exempt from the render-purity rule.)
  const [waitStart, setWaitStart] = useState<number>(() => {
    const now = Math.floor(Date.now() / 1000);
    const existing = waitStartByProduct.get(active);
    if (existing !== undefined) return existing;
    waitStartByProduct.set(active, now);
    return now;
  });

  // StatusDot is UNKEYED in the TopBar (no remount on product switch), so reset
  // name/ts on `active` change — otherwise the previous product's frame would keep
  // the dot "open" until the new product's first killzone frame. React's documented
  // "adjust state on prop change" pattern (a guarded setState during render, never in
  // an effect) — runs once per switch, then the guard is false. The no-frame wait
  // restarts too, so the switch gets a fresh neutral window (no delayed MARKET CLOSED).
  const [prevActive, setPrevActive] = useState(active);
  if (prevActive !== active) {
    setPrevActive(active);
    setName(null);
    setTs(null);
    setFramePhase('open');
    setResumesAt(null);
    // Genuine product switch (this persistent StatusDot instance renders BEFORE the routed page):
    // grant a FRESH neutral grace window. We can't read real time in render (purity rule) and
    // `nowSec` is a coarse tick that lags real time after sleep/resume — writing that stale value
    // to the SHARED epoch would make the remounting page (which seeds nowSec from real Date.now())
    // read an already-expired wait and flash MARKET CLOSED while this instance stays neutral. So
    // CLEAR the epoch: the incoming page's once-run initializer re-seeds it from real time, keeping
    // the map holding ONLY real-time values (the adopt-on-remount path never inherits a stale tick).
    // This instance's own clock is re-synced from real time in the active-change effect below;
    // setWaitStart(nowSec) just keeps THIS render self-consistent (neutral) until that effect runs.
    waitStartByProduct.delete(active);
    setWaitStart(nowSec);
  }

  // Re-sync THIS instance's clock from REAL time on a genuine product switch: `nowSec` may be a
  // stale tick after sleep/resume, so the render-adjust above only made it self-consistent, not
  // real. Effects may be impure (Date.now() allowed). Re-seed the shared epoch too so it agrees
  // with the remounting page's real-time seed. Runs on an active CHANGE only (ref guard) — a
  // same-product section-nav remount must still ADOPT a capped-out epoch, not reset it; and only
  // the unkeyed instance observes the change (a keyed page mounts fresh and skips this).
  const switchClock = useRef(active);
  useEffect(() => {
    if (switchClock.current === active) return;
    switchClock.current = active;
    const now = Math.floor(Date.now() / 1000);
    waitStartByProduct.set(active, now);
    setWaitStart(now);
    setNowSec(now);
  }, [active]);

  useEffect(() => {
    return ds.subscribe(active, 'KILLZONE_UPDATE', (ev) => {
      const n = str((ev as { name?: unknown }).name);
      const frameTs = finiteNumber((ev as { ts?: unknown }).ts);
      if (n) setName(n);
      if (frameTs !== null) {
        setTs(frameTs);
        // A frame with no `phase` is a pre-#112 backend: it only ever published while
        // the gate was open, so `open` preserves today's behaviour exactly.
        const p = str((ev as { phase?: unknown }).phase);
        setFramePhase(p === 'break' ? 'break' : 'open');
        setResumesAt(p === 'break' ? str((ev as { resumesAt?: unknown }).resumesAt) : null);
        // A fresh frame re-evaluates staleness immediately (reopen at once).
        setNowSec(Math.floor(Date.now() / 1000));
      }
    });
  }, [ds, active]);

  // Re-evaluate staleness on a coarse interval tick (not per-render). Cleaned up on unmount.
  useEffect(() => {
    const id = setInterval(() => setNowSec(Math.floor(Date.now() / 1000)), TICK_MS);
    return () => clearInterval(id);
  }, []);

  // The coarse tick alone would defer the no-frame verdict to whenever it next fires —
  // up to a full TICK_MS past the cap (the measured 120s was 90s + that lag). Fire once,
  // at the cap, only while still waiting; a frame arriving first makes it a no-op.
  useEffect(() => {
    if (ts !== null) return;
    const dueMs = (waitStart + NO_FRAME_CAP_S + 1) * 1000 - Date.now();
    if (dueMs <= 0) return;
    const id = setTimeout(() => setNowSec(Math.floor(Date.now() / 1000)), dueMs);
    return () => clearTimeout(id);
  }, [ts, waitStart]);

  const stale = ts !== null && nowSec - ts > STALE_AFTER_S;
  // Tristate: a FRESH frame → open (true) unless it says `break` (null, neutral — a
  // scheduled halt is not a broken page); a stale frame → false. No frame yet → null
  // (neutral) until NO_FRAME_CAP_S of waiting elapses with none delivered, then → false
  // (closed) so a never-served product / empty cache still surfaces MARKET CLOSED.
  const open =
    ts === null
      ? nowSec - waitStart > NO_FRAME_CAP_S
        ? false
        : null
      : stale
        ? false
        : framePhase === 'break'
          ? null
          : true;
  // Staleness outranks the frame's own label: a `break` frame that stopped arriving is a
  // dead feed, not a break that never ended. `'closed'` is only ever DERIVED here.
  const phase: MarketPhase | null = ts === null ? null : stale ? 'closed' : framePhase;
  return { open, phase, resumesAt: phase === 'break' ? resumesAt : null, name, ts, stale };
}

/**
 * The three props `SummaryStrip` reads off this hook, as one spread. Every page's strip
 * wires them TOGETHER or not at all: a page that passed `marketOpen` alone would sit
 * blank through a scheduled break instead of saying SCHEDULED BREAK — silently, and only
 * on the ~15 minutes a week nobody is looking at that page. That is the same failure #112
 * exists to fix, so the wiring is not left to be remembered per page.
 */
export function marketStripProps(m: MarketState): {
  marketOpen: boolean | null;
  marketPhase: MarketPhase | null;
  resumesAt: string | null;
} {
  return { marketOpen: m.open, marketPhase: m.phase, resumesAt: m.resumesAt };
}
