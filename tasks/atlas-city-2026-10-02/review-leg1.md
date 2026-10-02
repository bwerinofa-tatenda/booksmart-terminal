# Review of leg 1, and the brief for leg 2

Written by the planning session on 2026-10-02 after reading `desk.png`, `dark.png`, `zoom.png`,
`zoom-dark.png`, `phone.png` and `sel.png`. `node viz/build.mjs` and `node viz/verify.mjs --shots`
both pass at `777361c0` plus the uncommitted `viz/` work.

Leg 1 is accepted. The building kit, the palette, the night theme and the reader are good. The
sixteen deviations in `impl-report-leg1.md` are all accepted, including `window.__atlas.go`.

## What changed under you

`viz/src/model.json` was regenerated after leg 1: building heights (`h`) are about 1.5 times
taller, and the landmarks more (dashboard 250, socket mast 170, the Mint 120). Nothing else in the
model changed. Rebuild and re-read every screenshot before you start, because roofs, props, lamps
and label anchors now sit higher. You still must not edit `model.json`.

## Leg 2 scope

Section 10 of `design-spec.md` in full (routes, traffic, Follow a print, Step inside, the
connections list in the reader, the `.node.conn` rule), plus the fixes below. Section 11's harness
checks for leg 2 apply: every model edge has a street route (`window.__atlas.unrouted` is empty),
and `--shots` also writes `inside.png` and `trace.png`.

## Fixes from the visual read

1. **The opening view wastes the stage.** In `desk.png` the town covers roughly the middle half of
   the stage and the rest is open water. Fit the town to the stage with a margin of about 4% on the
   tight axis, measured from the drawn bounds of the land and buildings, and centre it in the space
   left of the reader and right of the directory. Keep the phone's pinned view as it is.
2. **A selected building can't be found at the opening zoom.** In `sel.png` the runtime is selected
   and nothing on the map says so. Selection needs a mark that holds a constant screen size: a
   ground halo under the footprint at least 3 px thick on screen at any zoom, in the gold of the
   selection ring, plus the building's own tag always shown and drawn in the selected style. With
   leg 2's routes lit as well, the selected building has to be the first thing the eye lands on.
3. **Buildings that are not selected or connected should step back while something is selected.**
   Lower their opacity or saturation a little (not below what keeps them readable), so the routes
   and connected buildings carry the picture. This is the answer to the August page's plaid.
4. **The zoom buttons cover a label** (`zoom.png`, the dashboard's tag under the `+` button). Treat
   the rectangles of the legend, the zoom buttons and any other overlay as occupied space in the
   label placement.
5. **More tags at the opening zoom.** After fix 1 there is more room. Try a second candidate ring
   (further from the anchor, with a thin leader line to the building) for rank 1 and 2 buildings
   before giving up on a tag. The harness rule stays: no tag overprints a tag.
6. **The Mint's dome reads as a flat disc** in both themes. Give it a visible drum (a short
   cylinder wall under the dome), a specular highlight, and at night a soft warm glow when its
   building is lit.
7. **Check the taller skyline for occlusion.** With the new heights, a tall building can hide the
   one behind it. Hidden buildings must still be selectable from the directory, and the selected
   one must stay findable: when the selected building is more than half covered, draw the covering
   buildings at reduced opacity.

## Traffic and routes: what good looks like

- Vehicles are small and quiet at rest: the town should feel alive, not busy. Count scales with
  the edge's `rate`; an edge with `rate` 0 has a route and no vehicle, and its route is drawn
  dashed and grey when lit (those are the two roads to the old toll gate that nothing drives).
- Vehicles are depth-sorted with the buildings through `sortCity`, so one passing behind a
  building is hidden by it.
- Selecting a building lights its routes: outbound in the district hue of the destination, inbound
  dimmer, with a small arrowhead or moving dash showing direction. The reader lists the same
  connections as two groups, "Sends to" and "Receives from", each row carrying the edge label and
  selecting the other building when chosen.
- Choosing a vehicle shows its edge's `samples` payload in the reader, in a monospace block that
  keeps the line breaks. An edge without samples shows its label and the two building names.
- Follow a print steps through `model.trace`: the camera eases to each hop's building, the route
  from the previous hop lights, and the reader shows the hop's title, payload and note with
  previous and next buttons and a step count. Arrow keys step it; Escape leaves it.
- Respect `prefers-reduced-motion`: no moving vehicles, routes still light.

## Rules, unchanged

Write only `viz/src/{shell.html,atlas.css,city.js,app.js}`, `viz/build.mjs`, `viz/verify.mjs`,
`viz/booksmart-atlas.html`, PNGs under `viz/`, and your report
`tasks/atlas-city-2026-10-02/impl-report-leg2.md`. No commit, no stage, no stash. No environment
files. No `npm run build`. No library. No file holding the legacy path text the repo gate greps
for, and no emoji. Look at every screenshot with Read and iterate until it is right.
