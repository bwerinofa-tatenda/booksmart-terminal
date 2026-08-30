/**
 * MH6b, D453 - the hook half of the marker info card.
 *
 * The engine owns the hover: it coalesces to one hit-test per frame and suppresses the
 * card for every reason it can see for itself. This owns the two it cannot, an ARMED
 * drawing tool and `Escape`, plus the DOM host and the mapping to card content.
 *
 * Imperative through the sink rather than React state, which is the perf gate stated at
 * `ChartToolbar.tsx:9-11`: a `useState` card renders on every pointer move.
 */

import { useEffect, type RefObject } from 'react';
import { useChartToolsStore } from '../../store/chartTools';
import type { ChartController } from './ChartController';
import { placeCard } from './cardPlacement';
import type { HoverHit } from './engine/types';
import { getHoveredMark, setHoveredMark } from './hoveredMark';
import { markerCardContent } from './markerCardContent';
import { writeMarkerCard } from './MarkerInfoCard';

export function useMarkerInfo(
  controller: ChartController | null,
  hostRef: RefObject<HTMLDivElement | null>,
  decimals: number,
): void {
  useEffect(() => {
    if (controller === null) return;
    // Captured, not read per call, and the CLEANUP is why: React detaches a ref before
    // it runs the passive cleanup, so a teardown reading `hostRef.current` finds null
    // and leaves the last card written on a host that is still on screen.
    const host = hostRef.current;
    if (host === null) return;

    // The tether is drawn from this, and nothing else redraws on a hover, so the redraw
    // is asked for here. `setHoveredMark` reports whether the value MOVED and the request
    // hangs off that: a draw re-resolves the card it is showing, so an unconditional
    // request is hover to redraw to resolve to here again, without end.
    // Tracked so the cleanup can tell its own hover from a sibling chart's: the ref is
    // module state shared by every instance, so an unconditional clear on teardown wipes
    // a hover a live chart still owns.
    let ownHover: string | null = null;
    const hover = (code: string | null): void => {
      ownHover = code;
      if (setHoveredMark(code)) controller.invalidate();
    };

    const show = (hit: HoverHit | null): void => {
      if (hit === null) {
        hover(null);
        writeMarkerCard(host, null, null);
        return;
      }
      // Read per hover, not captured at install: a tool is armed for ONE placement and
      // then clears itself, so a decision taken once would leave the card suppressed
      // until something unrelated re-ran this effect. Cleared through the controller for
      // the same reason as Escape below, and the engine's answer cache is what makes it
      // load-bearing: hiding the host behind the engine's back leaves that cache naming
      // a card the trader cannot see, and the identical next resolve is then dropped.
      if (useChartToolsStore.getState().tool !== null) {
        hover(null);
        controller.clearMarkerCard();
        return;
      }
      // The two marks that draw a full-height rule, each keyed on the group LEAD, which is
      // the member the card prints.
      hover(hit.kind === 'bias' ? hit.mark[0].code : hit.kind === 'news' ? hit.mark[0].key : null);
      // Written before it is placed, because a card with no content has no size. Both
      // steps are one task, so the provisional position never reaches a paint.
      writeMarkerCard(host, markerCardContent(hit, decimals), { x: 0, y: 0 });
      const plot = controller.plotRect();
      // Capped BEFORE it is measured, so the box below is already the drawn size (MH9
      // C4). Placement cannot keep an oversized card off the price gutter on its own:
      // the node is whatever its content measures, and `.mkcard` clips what is left.
      host.style.maxWidth = `${plot.w}px`;
      host.style.maxHeight = `${plot.h}px`;
      const box = host.getBoundingClientRect();
      // `r` where the hit is a disc; a band anchor is a point and carries none (MH9 C5).
      const pos = placeCard(
        { x: hit.x, y: hit.y, ...('r' in hit ? { r: hit.r } : {}) },
        { w: box.width, h: box.height },
        plot,
      );
      host.style.left = `${pos.x}px`;
      host.style.top = `${pos.y}px`;
    };

    const onKey = (e: KeyboardEvent): void => {
      // Through the controller rather than by hiding the host: the engine holds a
      // `markerShown` latch, and a card hidden behind its back is never re-shown,
      // because the next null it publishes is suppressed as a no-op.
      if (e.key === 'Escape') controller.clearMarkerCard();
    };

    controller.setMarkerInfoSink(show);
    window.addEventListener('keydown', onKey);
    return () => {
      window.removeEventListener('keydown', onKey);
      controller.setMarkerInfoSink(null);
      writeMarkerCard(host, null, null);
      // The hover outlives this effect, so a remount inherits a tether with no pointer
      // behind it. No `invalidate` with it: this controller is going away, and a sibling
      // reads the ref on its next frame anyway.
      if (getHoveredMark() === ownHover) setHoveredMark(null);
    };
  }, [controller, hostRef, decimals]);
}
