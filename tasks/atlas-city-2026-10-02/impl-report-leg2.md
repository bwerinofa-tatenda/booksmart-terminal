# Atlas city, leg 2: implementation report

STATUS: done, harness PASS on desk, dark, phone and reduced-motion
LAST UPDATED: 2026-10-02
DONE: routes and the unrouted check, traffic, Follow a print, Step inside, the reader's connections list, the `.node.conn` rule, the seven review fixes, harness extended, all screenshots read and judged
NEXT: review (not mine to start)
OPEN: see "Deviations" and "Model oddities" below; nothing blocks

Base: HEAD 777361c0 plus the uncommitted viz/ work. Nothing committed, staged or stashed. Files written:
viz/src/shell.html, viz/src/atlas.css, viz/src/city.js, viz/src/app.js, viz/verify.mjs, viz/booksmart-atlas.html (build output, 255,675 bytes), the PNGs under viz/, and this report. viz/build.mjs and viz/src/model.json are unchanged.

## What was built

| Feature | Where | What it does |
|---|---|---|
| Routes | city.js `router`, app.js `refreshLit` | Breadth-first shortest path over the road cells, door to door, with a half-tile stub at each end so a route starts and ends at a wall. Bridge cells run at deck height, sea lanes at sea level, with a z-step at each cell boundary. All 110 edges route; `window.__atlas.unrouted` is empty and `routed === edges`. |
| Lit routes | app.js `routeSvg`, atlas.css | Selecting a building lights every edge it touches. Outbound routes take the destination district hue and are full strength. Inbound routes take the selected building's hue, thinner and dimmer. Each route has a casing, a line, an arrowhead of constant screen size and (with motion allowed) a flowing overlay. Soft edges are dashed. Rate 0 edges are dashed grey. |
| Traffic | app.js `frame`, city.js `vehicleMarkup` | Small vans on roads, boats on sea lanes, depth-sorted into the same `#city` layer as the buildings (each vehicle re-enters the sort when it changes tile). Spawn chance and the per-edge cap scale with `rate`; rate 0 edges never spawn. Steady state is about 30 vehicles at 60 fps. The Traffic button pauses it. |
| Choosing a vehicle | app.js `edgeView` | Opens "On the road": the edge label, the two buildings (each a button), and each sample in a monospace block that keeps line breaks. With no samples it shows the label and both building names. |
| Connections list | app.js `connections` | "Sends to" and "Receives from" in the What it does tab. Each row shows the other building and the edge label, and selects that building. A `{}` mark shows when the edge has samples. |
| Follow a print | app.js `startTrace`, `showHop` | Steps through `model.trace` (11 hops). The camera eases to each hop, the previous hop's route lights in gold, earlier routes stay as a faint trail, a courier van drives each leg, visited buildings keep a gold ring and the rest step back. The reader shows the step count with a progress bar, the title, the place, the payload (monospace), the note, and Back, Next and Stop buttons. Arrow keys step, `T` starts or advances, Escape leaves. |
| Step inside | city.js `cutaway`, app.js `enterInside` | An exploded cutaway: one floor slab per step with air between, the roof lifted off above, dashed corner guides, and a packet that climbs floor to floor. Step labels sit in a column beside it with leader lines. Clicking a slab or a label parks the packet there. Back button, `-` and Escape leave; `+` enters. 19 buildings have steps. |
| `.node.conn` | atlas.css | A connected building keeps full colour and gets a gold ground ring. |
| Reduced motion | app.js, atlas.css | No moving vehicles (a few parked ones remain so a vehicle can still be chosen), no flow overlay, no packet animation, instant camera moves. Routes still light. |

## The seven review fixes

1. **Opening view fitted to the stage.** Desktop frame is now the buildings' own bounding box with 4% of the stage left on the tight axis, centred on both axes. Measured on the 1440 x 900 view: buildings fill 92.9% of the stage width and are centred to within 1 px on both axes (`frame` in the harness line). The empty NE tip of the land runs off the stage on purpose. The buildings fill only 53.6% of the height: that is the isometric diamond, not slack, and cannot be tightened without cropping buildings. The phone pinned view is unchanged.
2. **Selection findable at the opening zoom.** The `.ring` inside the node is gone. A halo layer under the buildings draws a gold ground ring at least 4 px thick on screen at any zoom (non-scaling stroke), a gold wash inside it, and a wider faint glow. The tag is always placed and always drawn in the selected style (gold plate), and gets a gold leader line if it had to move to a far candidate. The harness checks halo width >= 3 px and that the tag is visible.
3. **Others step back.** While anything is selected, buildings that are neither selected nor connected are washed toward the ground colour (opaque, no ghosting), their windows dim and their lamps stay. Trees dim too. In Follow a print the wash is stronger. The harness checks that `dim = total - 1 - connected`.
4. **Overlays occupy space.** Label placement reads the legend, the zoom buttons and (phone) the bottom sheet as rectangles and treats them as already-placed tags.
5. **Second candidate ring.** Rank 1 and 2 tags, and the hovered or selected one, get six extra candidates (above and below, left and right, further out) with a leader line. The rule stays: no tag overprints a tag, checked at the opening view, after a select, after a trace and at zoom.
6. **Mint dome.** A drum (cylinder with seven windows that light at night, and a cornice), a specular highlight (`#spec` radial gradient) and a night glow (`#dglow`). Visible in zoom.png and zoom-dark.png.
7. **Occlusion.** Hidden buildings stay selectable from the directory (harness selects the most covered one that way and checks it is selected and tagged). When the selected building is more than half covered by buildings drawn after it, those buildings go to 30% opacity (`.veil`). Coverage is measured on the outlines (24 x 24 sample grid, `window.__atlas.coverage(id)`). **At the opening zoom no building exceeds 50%: the worst is the veto at 0.48**, so the veil never fires there. I proved the mechanism by building a scratch copy with the threshold at 0.3: selecting the veto then veiled the Fusion building and exposed it (looked at the crop). The harness asserts the invariant (`share > .5` if and only if some building is veiled) for the most covered building. Note the outline is a convex hull, so it overstates the covered share a little.

## Harness output (exact)

```
wrote ...\viz\booksmart-atlas.html (255675 bytes)
{"view":"desk","ok":true,"nodes":52,"buildings":52,"edges":110,"routed":110,"k":1.4,"labels":18,"hops":11,"frame":{"fillX":0.929,"fillY":0.536,"offX":0,"offY":1},"covered":["veto",0.48],"problems":[]}
{"view":"dark","ok":true,"nodes":52,"buildings":52,"edges":110,"routed":110,"k":1.4,"labels":18,"hops":11,"frame":{"fillX":0.929,"fillY":0.536,"offX":0,"offY":1},"covered":["veto",0.48],"problems":[]}
{"view":"phone","ok":true,"nodes":52,"buildings":52,"edges":110,"routed":110,"k":0.504,"labels":21,"hops":11,"frame":{"fillX":1.802,"fillY":0.571,"offX":199,"offY":-4},"covered":["veto",0.48],"problems":[]}
{"view":"reduced-motion","ok":true,"lines":14,"flow":0,"problems":[]}
PASS
```

(`k` is the zoom at the end of each run, after the harness has zoomed; it is not the opening zoom.)

What the harness checks beyond leg 1, per view: every edge routed and `unrouted` empty; a vehicle on the road at the opening view; selecting the runtime lights at least one route, shows a connections list with exactly out + in rows, makes exactly the connected buildings `.conn` and the rest `.dim`, gives a halo of at least 3 px and a visible tag; a connections row selects the other building; a vehicle is reached by a real pointer click or tap (traffic held still) and its payload block equals the model sample; a vehicle with no sample shows its label and both building names; Follow a print passes through all 11 hops by ArrowRight with the right count, title, payload and note at each, ArrowLeft steps back, Escape leaves; Step inside opens for the runtime with one floor and one label per step, all labels inside the stage and none overlapping; Escape leaves it; the most covered building is selectable from the directory. A separate reduced-motion desktop context checks that vehicle transforms do not change over 900 ms, routes light, and no flow overlay exists.

Screenshots written under viz/: desk.png, dark.png, phone.png, zoom.png, zoom-dark.png, sel.png, inside.png, trace.png, plus inside-dark.png, phone-sel.png, phone-trace.png and phone-inside.png. I opened each with Read.

## What I judged and changed after looking

- First desk shot: the opening frame left the buildings 40 px above centre because the land's south corner was in the fit; the fit now uses the buildings only.
- Selected state at the opening zoom: the first halo was too thin where the runtime sits behind Volume profile; thickened it to 4 px with a stronger wash. In the dark theme the selection is unmistakable; in the day theme it relies on the gold tag, the washed surroundings and the halo, which I judge findable but less loud, because the runtime's own footprint is partly behind a taller neighbour.
- Inside view on a phone: the half-open bottom sheet covered the slabs. Entering Step inside now folds the sheet to its peek bar, and the label column keeps clear of the peek bar.
- Traffic: the first spawn rate gave about 50 vehicles; cut to about 30 so it stays quiet.
- Cutaway slabs took the district hue too faintly; strengthened (visible for coloured districts; the runtime is in the grey Spine so its slabs read grey).

## Deviations

1. Vehicles are a little larger than the spec's 9 x 5 x 4 (about 0.38 x 0.2 tile, 5 px tall) so they stay legible at the opening zoom.
2. Route colours follow the review brief (destination hue for outbound, source hue dimmer for inbound), not spec 10.1's gold and ink-2. Gold is used for the focus: the selected-edge route, the trace hop and its trail.
3. The in-node `.ring` is replaced by the halo layer (a ring inside the group was hidden by the walls).
4. The cutaway labels sit in a relaxed column with leader lines rather than straight beside each slab, because the longest step text (151 characters) would otherwise overlap at slab spacing.
5. Opening-view fit crops the empty NE tip of the land (see fix 1). I am reporting it rather than treating it as a defect.
6. All box-drawing and middle-dot characters in comments and in the inside bar are now plain ASCII (the brief bans non-ASCII; leg 1 files had the divider comments). The inside bar reads "The runtime - The Roundhouse".
7. Leg 1's palette differs from the spec table and was accepted; I kept it.
8. Under reduced motion a few static vans (one per edge with rate >= 0.3) stay on the roads so a vehicle can still be chosen; none moves.
9. Extra hooks on `window.__atlas` for the harness: `edges`, `routed`, `vehicles()`, `spawn(k, f)`, `traceIndex()`, `insideSlabs()`, `mode`, `coverage(id)`. None changes behaviour.

## Model oddities seen

- Two edges have `rate` 0; they have a route and no vehicle, drawn dashed grey when lit, as asked.
- 78 of 110 edges are `soft`; only 18 edges carry samples, so most vehicles open the label-and-two-buildings view.
- `veto` is the most covered building at 48% by the Fusion building; no building passes the 50% bar at the opening zoom.
- Several steps in the `inside` lists are long (up to 151 characters); fine in the reader, tight in the cutaway.
- Nothing in model.json was edited.

## Not run

No test suite exists for viz/; nothing else was run. I did not open `.env*`, run `docker compose config`, run `npm run build`, install packages, or touch git state. Scratch scripts live in the session scratchpad, outside the repo.
