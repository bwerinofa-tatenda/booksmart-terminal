/**
 * Drawing tools — the interaction half (docs/chart-drawing-tools-spec.md §1/§2/§5,
 * ruled 2026-07-27). Registers the paint overlay into the engine's single pass and
 * installs the ONE `PointerClient` the engine consults before it pans.
 *
 * The press logic is first-refusal, and the ORDER is the design:
 *   1. a tool is armed  → place, claim the press
 *   2. a drawing is hit → select + drag, claim the press
 *   3. otherwise        → DECLINE, and the engine pans exactly as it always did
 * So drag-to-pan is untouched whenever nothing is armed and nothing is under the
 * cursor, which is the overwhelmingly common case.
 *
 * No React state on this path (§0). Selection, the in-flight preview and the drag
 * live in closure variables the overlay's `getState` reads, and every mutation ends
 * in `controller.invalidate()` — the existing rAF coalescer, so a live drag redraws
 * at frame rate at no extra cost.
 */

import { useEffect, useRef } from 'react';
import { useToast } from '../../components/toastContext';
import type { ProductId } from '../../products/registry';
import { useChartToolsStore } from '../../store/chartTools';
import {
  DRAWINGS_MAX_PER_PRODUCT,
  useDrawingsStore,
  type Anchor,
  type Drawing,
} from '../../store/drawings';
import type { ChartController } from './ChartController';
import type { HitContext, PointerClient } from './engine/types';
import { makeDrawingsOverlay, type DrawingHit } from './overlays/drawings';
import { fracIndexToTs } from './overlays/format';

/** The in-flight trend line's id — never persisted, never hit-tested. */
const PREVIEW_ID = '__preview';

/** A press that never travelled this far (px) is a CLICK, not a drag: it places
 *  nothing and leaves the tool armed. Without it, one stray click on the chart
 *  leaves a zero-length trend line that is invisible and cannot be grabbed. */
const MIN_DRAG_PX = 3;

type Drag =
  | { mode: 'place'; a: Anchor; downX: number; downY: number; moved: number }
  | { mode: 'move'; id: string; part: DrawingHit['part']; start: Anchor; orig: Drawing };

/** Pointer position → a DATA-space anchor (§3). `ts` is whole seconds, the unit the
 *  bar times use; the price stays fractional (the y axis is continuous). */
function dataPoint(hc: HitContext): Anchor {
  return { ts: Math.round(fracIndexToTs(hc.vb, hc.x2i(hc.x))), px: hc.y2px(hc.y) };
}

/**
 * What a drag does to the anchors (§2). A horizontal line moves in y only and a
 * vertical in x only — they span the pane, so the other axis is meaningless, and
 * allowing it would silently turn a horizontal line into a shallow trend line.
 * A body drag translates from the anchors as they were AT THE PRESS, not
 * incrementally, so a long drag cannot accumulate rounding drift.
 */
function movePatch(drag: Extract<Drag, { mode: 'move' }>, at: Anchor): { a?: Anchor; b?: Anchor } {
  const { orig, part } = drag;
  if (orig.kind === 'hline') return { a: { ts: orig.a.ts, px: at.px } };
  if (orig.kind === 'vline') return { a: { ts: at.ts, px: orig.a.px } };
  if (part === 'a') return { a: at };
  if (part === 'b') return { b: at };
  const dts = at.ts - drag.start.ts;
  const dpx = at.px - drag.start.px;
  const patch: { a: Anchor; b?: Anchor } = { a: { ts: orig.a.ts + dts, px: orig.a.px + dpx } };
  if (orig.b) patch.b = { ts: orig.b.ts + dts, px: orig.b.px + dpx };
  return patch;
}

/** Typing in a field must keep Backspace/Delete as editing keys. */
function isTextTarget(t: EventTarget | null): boolean {
  const el = t as HTMLElement | null;
  if (!el || typeof el.tagName !== 'string') return false;
  return el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName);
}

export function useDrawings(controller: ChartController | null, product: ProductId): void {
  const toast = useToast();
  // Held in a ref so the toast identity cannot re-run the effect and re-register
  // the overlay mid-drag.
  const toastRef = useRef(toast);
  useEffect(() => {
    toastRef.current = toast;
  }, [toast]);

  useEffect(() => {
    if (!controller) return;

    let selectedId: string | null = null;
    let preview: Drawing | null = null;
    let drag: Drag | null = null;

    const store = () => useDrawingsStore.getState();
    const tools = () => useChartToolsStore.getState();

    const layer = makeDrawingsOverlay(() => ({
      drawings: store().byProduct[product] ?? [],
      selectedId,
      preview,
    }));

    const place = (draft: Omit<Drawing, 'id'>): void => {
      // At the cap `add` REFUSES and returns false — it never evicts (§4): making
      // room by deleting work the operator drew by hand is worse than refusing.
      if (!store().add(product, draft)) {
        toastRef.current(
          `Drawing limit reached (${DRAWINGS_MAX_PER_PRODUCT} per product) — delete one first`,
        );
      }
    };

    const client: PointerClient = {
      onPointerDown(_e, hc) {
        const at = dataPoint(hc);
        const tool = tools().tool;
        if (tool) {
          if (tool === 'trend') {
            // Two-point tool: the press anchors one end, the drag rubber-bands the
            // other, the release commits.
            drag = { mode: 'place', a: at, downX: hc.x, downY: hc.y, moved: 0 };
            preview = { id: PREVIEW_ID, kind: 'trend', a: at, b: at };
          } else {
            place({ kind: tool, a: at });
            tools().setTool(null); // §5 — armed for ONE placement
          }
          controller.invalidate();
          return true;
        }

        const hit = layer.hitTest(hc.x, hc.y);
        if (!hit) {
          // Clicking empty pane clears the selection (§1) and then gets out of the
          // way: declining is what lets the engine pan.
          if (selectedId !== null) {
            selectedId = null;
            controller.invalidate();
          }
          return false;
        }
        const orig = (store().byProduct[product] ?? []).find((d) => d.id === hit.id);
        if (!orig) return false;
        selectedId = hit.id;
        drag = { mode: 'move', id: hit.id, part: hit.part, start: at, orig };
        controller.invalidate();
        return true;
      },

      onPointerMove(_e, hc) {
        if (!drag) return;
        const at = dataPoint(hc);
        if (drag.mode === 'place') {
          drag.moved = Math.max(drag.moved, Math.hypot(hc.x - drag.downX, hc.y - drag.downY));
          preview = { id: PREVIEW_ID, kind: 'trend', a: drag.a, b: at };
          controller.invalidate();
          return;
        }
        store().move(product, drag.id, movePatch(drag, at));
      },

      onPointerUp() {
        if (!drag) return;
        if (drag.mode === 'place') {
          const p = preview;
          preview = null;
          if (p?.b && drag.moved >= MIN_DRAG_PX) {
            place({ kind: 'trend', a: p.a, b: p.b });
            tools().setTool(null);
          }
        }
        drag = null;
        controller.invalidate();
      },
    };

    const onKeyDown = (ev: KeyboardEvent) => {
      if (ev.key === 'Escape') {
        // The way out of an armed tool that hasn't been used yet — otherwise the
        // only exit is placing something you didn't want.
        if (tools().tool === null && selectedId === null) return;
        tools().setTool(null);
        selectedId = null;
        preview = null;
        drag = null;
        controller.invalidate();
        return;
      }
      if (ev.key !== 'Delete' && ev.key !== 'Backspace') return;
      if (selectedId === null || isTextTarget(ev.target)) return;
      ev.preventDefault(); // Backspace must not navigate the browser back
      store().remove(product, selectedId);
      selectedId = null;
      controller.invalidate();
    };

    const unregister = controller.registerOverlay(layer);
    // Repaint on any store change — a toolbar clear-all, or the settings-sync
    // hydrate landing another machine's drawings.
    const unsubscribe = useDrawingsStore.subscribe(() => controller.invalidate());
    controller.setPointerClient(client);
    window.addEventListener('keydown', onKeyDown);
    controller.invalidate();

    return () => {
      window.removeEventListener('keydown', onKeyDown);
      controller.setPointerClient(null);
      unsubscribe();
      unregister();
    };
    // `product` re-runs the effect on purpose: the drawings are per-product, so a
    // switch must also drop a selection that no longer refers to anything visible.
  }, [controller, product]);
}
