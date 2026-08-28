# 1. Defects

## CONFIRMED

### 1. BLOCKER — A visible card survives geometry-changing redraws

`frontend/src/features/chart/engine/ChartEngine.ts:242` (`ResizeObserver`), `:258` (`setBars`), and `:268` (`setView`) redraw the chart without clearing or recomputing the current card; only the hit indexes are rebuilt at `ChartEngine.ts:1027`.

**Scenario:** Hover a level at `(600,150)`, then receive a live bar that expands the price range and moves that level to `y=210`. The draw pass rebuilds the band at `y=210`, but the card remains anchored around `y=150` until another mousemove. Resizing the pane or programmatically changing the view has the same stale-position result.

### 2. BLOCKER — Oversized cards enter the forbidden gutter and time-axis regions

`frontend/src/features/chart/cardPlacement.ts:37` (`clampX`/`clampY`) deliberately preserves the top-left corner when the card is larger than the plot, allowing the opposite edges to escape.

**Scenario:** With plot `{x:0,y:18,w:120,h:90}`, card `{w:160,h:120}`, and mark `{x:60,y:63}`, `placeCard` returns `{x:0,y:18}`. The card ends at `x=160,y=138`, extending 40 px into the right-hand chrome and 30 px below the plot, contrary to D453’s unconditional “never leaves the plot” and “no gutter/time axis” requirements.

### 3. BLOCKER — Placement avoids only the mark’s centre, not its drawn disc

`frontend/src/features/chart/cardPlacement.ts:34` (`placeCard`) accepts only a `Point`, while `frontend/src/features/chart/useMarkerInfo.ts:45` discards `HoverHit.r`; consequently `clears` at `cardPlacement.ts:48` cannot determine whether the card covers the visible mark.

**Scenario:** A large-trade bubble at `(300,200)` with radius `22`, a `160×64` card, and a normal `526×356` plot produces card position `(312,124)`. Its nearest corner is only `sqrt(12²+12²) ≈ 17` px from the centre, inside the 22 px bubble, so the card covers the mark even though the centre itself lies outside the card.

### 4. BLOCKER — Added comments violate the stated three-line limit

`frontend/src/features/chart/chart.css:366` contains a five-line regular comment, while `frontend/src/features/chart/engine/ChartEngine.test.ts:2573` and `frontend/src/features/chart/ChartPage.settings.test.tsx:93` contain 12-line regular comments, with no budget annotation.

**Scenario:** Evaluating `087235a7` against the council’s explicit comment constraint rejects these files regardless of runtime correctness; these are ordinary `/* ... */` comments, not ≤15-line JSDoc declarations.

## PLAUSIBLE

### 5. A terminal reaction with an omitted `state` renders without its outcome

`frontend/src/features/chart/overlays/hydrate.ts:296` admits a history row through `drawsReactionPin` when `outcome` is non-empty but stores `state: ''`; `frontend/src/features/chart/markerCardContent.ts:118` then calls `reactionBadge('')`.

**Scenario:** A raw history row `{state: undefined, outcome:'S1_CONFIRMED', kind:'support', ...}` produces a pin whose card label is effectively `SUPPORT` instead of `SUPPORT HELD`. This is plausible rather than confirmed because the current serializer is documented as duplicating terminal outcomes into `state`, although the history boundary is typed as untrusted records and already handles other omitted fields.

The two-tier picker itself is clean: discs take unconditional precedence over bands; both indexes select the nearest centre on their thin metric and give exact ties to later draw order; horizontal and vertical band anchors are computed correctly at pick time. D22, the imperative DOM perf seam, and the no-emoji constraint are also clean.

# 2. trace-to-request

## Missing

- No lifecycle behavior keeps an already-visible card synchronized with `setBars`, `setView`, `applyLiveView`, or resize redraws.
- Placement has no whole-disc avoidance because the radius never reaches `placeCard`.
- There is no compliant behavior when the measured card cannot fit inside the plot. Suppressing it would satisfy the absolute containment rule; overflowing it does not.

## Nobody asked for

`frontend/src/features/chart/OverlayPopover.tsx:220` and `:348` add six “LABEL COLUMN” controls, while `frontend/src/features/chart/overlays/gex.ts:39` and `keyLevels.ts:77` alter existing gutter-label behavior under the separate identifier DE-42.

D453 requests one marker-info toggle and does not request per-category structural, liquidity, resting, naked, GEX-wall, or zero-gamma label controls. These changes affect the existing chart even when marker info is unused and are not dependencies of the hover card. They need separate authority/range or removal from this sprint.

## Different reading

- `frontend/src/features/chart/cardPlacement.ts:35` explicitly chooses to “lose the tail” of an oversized card, whereas D453 says the card never leaves the plot.
- `cardPlacement.ts:48` interprets “never covers the mark” as “never covers the centre point,” despite the feature carrying the actual drawn radius in every disc hit.
- The enumerated content, producer coverage, toolbar placement, default-on persistence, event suppressions, disc/band precedence, and band anchoring otherwise match D453.

# 3. Test quality

1. **The shipped page integration can be removed without killing a chart test.**  
   `frontend/src/features/chart/ChartPage.settings.test.tsx:105` asserts only controller setting calls, while `frontend/src/features/chart/useMarkerInfo.test.tsx:82` constructs its own hook/card harness. Removing `ChartPage.tsx:57` (`useMarkerInfo`) or `ChartPage.tsx:98` (`MarkerInfoCard`) leaves the unit harness intact and the real page with no working card.

2. **The placement sweep models a disc as a point.**  
   `frontend/src/features/chart/cardPlacement.test.ts:144` (`coversMark`) checks only whether the centre is inside the card. A placement that covers most of a 22 px bubble but misses its centre remains green; the comment at `:153` even calls the mark a disc without supplying a radius.

3. **The oversized-card test positively asserts the prohibited output.**  
   `frontend/src/features/chart/cardPlacement.test.ts:190` expects every oversized card to be uncontained. This turns D453’s gutter/time-axis violation into the green result instead of requiring suppression or another compliant policy.

4. **Lifecycle coverage omits redraws after a card is already visible.**  
   `frontend/src/features/chart/engine/ChartEngine.test.ts:2601` describes the product switch as the only external stale-card moment, but no arm shows a card and then invokes `setBars`, `setView`, `applyLiveView`, or the resize callback. The current stale behavior therefore passes.

5. **The “styling” contract pins only two properties.**  
   `frontend/src/features/chart/MarkerInfoCard.test.tsx:143` checks `pointer-events` and absolute positioning, but removing the authoritative 3 px bar, padding, gap, typography, border, radius, surface, or shadow leaves the styling tests green.

# 4. Verdict

**NEEDS-FIXES**

Blockers:

- Clear or recompute a visible card after every geometry-changing redraw.
- Keep the complete measured card inside the plot, including when it cannot fit.
- Make avoidance account for the drawn disc radius.
- Bring added comments within the project’s comment budget.
- Pin the real `ChartPage` integration and correct the placement harnesses.
- Remove or separately authorize the unrelated DE-42 label-toggle work.