# BookSmart Atlas, the city: design and build specification

This is the implementer's brief. Read all of it before writing code. The plan that owns it is
`tasks/atlas-city-2026-10-02.md`.

- **Base commit:** `777361c0` (check with `git rev-parse --short HEAD` in the repo root).
- **You write only:** `viz/src/atlas.css`, `viz/src/shell.html`, `viz/src/city.js`,
  `viz/src/app.js`, `viz/build.mjs`, `viz/verify.mjs`, `viz/booksmart-atlas.html` (build output),
  the PNGs the harness writes under `viz/`, and your report.
- **You read and never edit:** `viz/src/model.json` (the content and the city plan, authored by
  the planner). If the model looks wrong, say so in the report under OPEN and carry on.
- **Reference for behaviour to keep:** the current `viz/booksmart-atlas.html` at `777361c0`
  (`git show 777361c0:viz/booksmart-atlas.html`). Its camera, pinch, bottom-sheet, theme-switch and
  label-placement code works and may be carried over. Its drawing code is replaced whole.
- **Don't commit.** The planner commits.
- **Never write the six characters `client` followed by a slash** in any file under `viz/src/` or
  in `viz/build.mjs`: a frontend gate scans those paths for that string and fails on it.
- **Report:** `tasks/atlas-city-2026-10-02/impl-report-leg1.md` (leg 2 writes `-leg2.md`).

The work is two legs. Your prompt says which one you are. Sections 1 to 9 are leg 1. Section 10 is
leg 2. Section 11 (verification) applies to both.

---

## 1. What this page is

An interactive map of the BookSmart trading system, drawn as an isometric port town. A reader
selects a building and reads what that part of the system does, how it is built and what condition
it is in. The old page drew 44 identical boxes joined by 67 crossing lines; it was accurate and
nobody wanted to look at it. The job is a city somebody wants to explore, where the form of each
building says what it is.

The story of the town, which the layout in `model.json` follows:

- The exchanges stand on a **far shore**. They are outside this repository.
- The only way into town is **the bridge**, which is the Rithmic bridge service.
- Cargo lands at **the harbour**, is carried up **the main avenue** through the **instrument
  quarter** (the indicators), judged at **the courts** (the AI layer), struck at **the Mint**
  (the signal engine) and sent out from **the dispatch quarter** (Telegram, the dashboard).
- **The vaults** (storage) lie south of the avenue and **the public works** (operations) north.

Quality bar: at the opening zoom the picture reads as a town on the water, not as a diagram. Each
landmark is recognisable by silhouette at 48 screen pixels. Nothing overlaps wrongly, nothing
flickers, text is always legible in both themes.

## 2. Files and build

```
viz/src/shell.html   page markup with four placeholders
viz/src/atlas.css    all CSS
viz/src/model.json   data (planner's; read-only for you)
viz/src/city.js      geometry: projection, ground, building kit. No DOM events.
viz/src/app.js       state, camera, selection, panels, traffic, trace
viz/build.mjs        inlines the four into viz/booksmart-atlas.html
```

`shell.html` starts with `<title>BookSmart Atlas</title>`, the viewport meta
(`width=device-width, initial-scale=1, viewport-fit=cover`) and the font links. It has **no**
`<!doctype>`, `<html>`, `<head>` or `<body>` tags: the page is also published through a host that
wraps it in its own skeleton. Placeholders, each on its own line: `<!--@CSS-->`, `<!--@MODEL-->`,
`<!--@CITY-->`, `<!--@APP-->`. `build.mjs` replaces them with `<style>...</style>`,
`<script type="application/json" id="model">...</script>` and two `<script>` blocks. It fails
loudly if a placeholder is missing, if `model.json` doesn't parse, or if the model text contains
`</script`. It uses only Node built-ins. Run: `node viz/build.mjs`.

`city.js` exposes one global, `City`, and `app.js` uses it. Both are plain scripts in strict mode,
no modules, no library.

Fonts, one stylesheet link (Google Fonts is the only font host the publishing host allows):
`Barlow Condensed` 500 and 600, `Barlow Semi Condensed` 400, 500 and 600, `Newsreader` 400, 400
italic and 600, `JetBrains Mono` 400 and 500. Every `font-family` carries a real fallback stack.

## 3. The model you are given

`model.json` has this shape. Coordinates are tiles on a grid; `i` runs along the avenue, `j`
across it.

```
meta      { title, subtitle, intro, howto, asBuilt, date, census:[{label,value,flag?}] }
grid      { cols, rows }
land      [ [i0,j0,i1,j1], ... ]            rectangles of tiles, inclusive; the rest is water
districts [ { id, name, blurb, hue, plate:[[i0,j0,i1,j1],...], label:{i,j,size} } ]
roads     [ { kind:"avenue"|"street"|"bridge"|"lane", cells:[i0,j0,i1,j1] } ]   1 tile wide runs
parks     [ [i0,j0,i1,j1], ... ]
nodes     [ { id, name, place, group, kind, rank,
              at:[i,j], size:[w,d], h, form:{type, ...}, door:[i,j]?,
              does, built, files:[...], inside:[{n,d}]?, cond:[{l,t}] } ]
edges     [ { a, b, label, rate, soft?, samples:[{t,p}]? } ]
trace     [ { n, t, p, note } ]
```

- `kind` is `ext` (outside this repo), `svc`, `proc`, `ind`, `store`, `ui`, `out`.
- `place` is the building's name in the town ("The Mint"); `name` is the system's name
  ("Signal engine"). The reader shows both.
- `rank` is 1 for a landmark, 2 or 3 for the rest; it orders label placement.
- `cond[].l` is `warn`, `dark`, `ok` or `note`.
- `door` is the road tile a building opens onto. When absent, use the road tile nearest the
  footprint (4-neighbour distance from any footprint tile; ties go to the lower `i+j`).
- `does`, `built`, `cond[].t`, `intro` and `howto` are plain text except `intro` and `howto`, which
  may carry `<mark>`. Escape everything else.

Validate the model at start and expose the result as `window.__atlas` (see section 11). A model
error is drawn as a plain message in the reader, never as a blank page.

## 4. Projection and drawing order

```
HW = 32, HH = 20                       half-width and half-height of one tile, world px
P(i, j, z) = { x: (i - j) * HW,  y: (i + j) * HH - z }
```

`i` grows down and to the right, `j` down and to the left, `z` is height in world px. The tile
`(i,j)` covers `i..i+1`, `j..j+1`; its centre is `P(i+.5, j+.5, 0)`. The ratio is flatter than true
isometric on purpose: the camera sits higher, so roofs and streets show and tall buildings hide
less of what is behind them.

A footprint `at:[i,j], size:[w,d]` is seen from the corner `(i+w, j+d)`. Two vertical faces show:

- the **left face**, the wall along `j+d`, from `(i, j+d)` to `(i+w, j+d)`;
- the **right face**, the wall along `i+w`, from `(i+w, j)` to `(i+w, j+d)`.

Light comes from the left: roof lightest, left face mid, right face darkest.

**Face space.** To put windows, doors, clocks or signs on a wall, draw them in a `<g>` with an
affine matrix and plain rectangles inside, never by projecting each corner by hand:

```
left face:   matrix( HW, HH, 0, -1,  P(i,   j+d, z0).x, P(i,   j+d, z0).y )   u = tiles along i, v = px up
right face:  matrix(-HW, HH, 0, -1,  P(i+w, j,   z0).x, P(i+w, j,   z0).y )   u = tiles along j, v = px up
```

Inside the group a window is `<rect x=u y=v width=.. height=..>` with `u` in tiles (0 to `w` or
`d`) and `v` in px. A circle drawn there comes out as the correct ellipse. Strokes inside these
groups use `vector-effect: non-scaling-stroke`.

**Ground space.** Lettering painted on the ground uses
`matrix(HW/32, HH/32, -HW/32, HH/32, P(i,j,0).x, P(i,j,0).y)`: text then runs along `+i` and its
font size is in world px where 32 is one tile.

**Order.** One `<svg>` fills the stage. Inside the camera group, layers bottom to top: water
texture, sea lanes, land slabs, district plates, parks, roads, ground lettering, route highlights,
building shadows, then **one depth-sorted layer** holding buildings, trees and vehicles together,
then labels. Sort key is `i + j` of the front corner (`at[0]+size[0] + at[1]+size[1]`), larger
drawn later; a vehicle's key is its current tile position, re-inserted when it changes tile.

## 5. Palette, type and tokens

All colour is a CSS custom property, defined in the three-block shape: every token on bare `:root`
(day), redefined under `@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]) }`
and again under `:root[data-theme="dark"]` (night), with `color-scheme: dark` in both night blocks.
`body` sets `background: var(--water)`. SVG elements take colour through classes, never literals.

| token | day | night | role |
|---|---|---|---|
| `--water` | `#A9C3CB` | `#0A1821` | the sea, and the page ground |
| `--water-2` | `#8FAEB9` | `#12303E` | ripples, sea lanes |
| `--land` | `#DCDFD8` | `#12161C` | pavement between buildings |
| `--land-edge` | `#AEB3AA` | `#07090C` | the quay wall under the land slab |
| `--road` | `#F1F1EB` | `#1D232C` | streets |
| `--road-line` | `#C6C9C0` | `#313A47` | kerbs and centre dashes |
| `--park` | `#C3D2B2` | `#12211A` | parks |
| `--tree` | `#86A873` | `#1F3D2C` | tree crowns |
| `--roof` | `#F7F5EE` | `#2B323D` | roofs |
| `--wall-l` | `#E3E0D4` | `#1E242D` | left faces |
| `--wall-r` | `#C5C2B4` | `#141920` | right faces |
| `--edge` | `#6F6D62` | `#3A4350` | building outlines |
| `--glass` | `#7F93A6` | `#0D1116` | an unlit window |
| `--lit` | `#7F93A6` | `#F0C36A` | a lit window (same as glass by day) |
| `--ink` | `#1C2025` | `#E6E8EB` | text |
| `--ink-2` | `#4B535C` | `#A3AAB3` | secondary text |
| `--ink-3` | `#7C848C` | `#68717C` | tertiary text |
| `--rule` | `#CBCEC6` | `#262C35` | hairlines |
| `--panel` | `#F7F6F1` | `#0F1217` | panels |
| `--panel-2` | `#EEEDE6` | `#161A21` | panel insets, hover |
| `--gold` | `#9C7118` | `#B9892F` | selection, the print being followed, focus |
| `--bull` | `#1F8A5B` | `#35A26C` | buy side; traffic into the Mint and out to delivery |
| `--bear` | `#C93438` | `#E5484D` | sell side; traffic into the veto; a dark condition |
| `--warn` | `#A66517` | `#C9822E` | a watch condition |
| `--shade` | `rgba(40,50,60,.16)` | `rgba(0,0,0,.35)` | ground shadows |

Gold, bull, bear and warn are the house tokens from `frontend/src/theme/tokens.css`; don't alter
them. District hues are one value each, used in both themes, always mixed and never raw:

| district | `hue` token | value |
|---|---|---|
| tape | `--h-tape` | `#2F8F95` |
| spine | `--h-spine` | `#6E7C8E` |
| read | `--h-read` | `#3F86CF` |
| judge | `--h-judge` | `#7D62D6` |
| decide | `--h-decide` | `#B4862C` |
| out | `--h-out` | `#C2607F` |
| keep | `--h-keep` | `#9A6B3F` |
| alive | `--h-alive` | `#6F9440` |

A building sets `--h` on its group from its district. Roof fill is
`color-mix(in oklab, var(--h) 34%, var(--roof))`. A district plate is
`color-mix(in oklab, var(--h) 9%, var(--land))`. The directory swatch is the raw hue.

Type roles:

- **Map lettering and small UI labels:** Barlow Condensed 600, letter-spacing .08em. District
  names on the ground are uppercase, as on a printed town plan. Building tags are sentence case.
- **UI text and controls:** Barlow Semi Condensed. Sentence case everywhere. No all-caps
  eyebrows above headings in the panels.
- **Reading text in the reader:** Newsreader, 15px, line-height 1.6, max 62ch.
- **File paths and payloads:** JetBrains Mono, 11.5px, `tabular-nums`.
- Scale: 11, 12, 13, 15, 19, 27 px. Nothing outside it except world-space lettering.

## 6. The ground

- **Water.** The stage background is `--water`. Over it, a sparse ripple texture in `--water-2`:
  an SVG `<pattern>` of short strokes lying along the `i` axis, opacity about .5. Still, never
  animated.
- **Land.** Each `land` rectangle is a slab: a top in `--land` and the two visible side faces
  (left and right, 9 px tall) in `--land-edge`, so the town sits on a base like an architect's
  model. Draw slabs in depth order so a neighbour's top covers the seam.
- **District plates.** Each `plate` rectangle is filled with the tinted plate colour, flat, no
  outline.
- **Parks.** `--park` fill. Scatter trees: a deterministic pseudo-random choice per tile (seed on
  `i*31+j*17`), about one tree per tile, each a small trunk line and a crown (circle radius 5 to
  7 in `--tree`, a lighter highlight arc on the left). Trees go in the depth-sorted layer.
- **Roads.** A `street` is one tile wide in `--road` with a thin kerb line each side in
  `--road-line`. The `avenue` is the same with a dashed centre line. Merge each run into one
  polygon; don't draw per tile, or seams show. A `bridge` is described in section 7. A `lane` is a
  sea route: a dashed line on the water in `--water-2`, no surface.
- **Lettering.** Each district name is painted on the ground at `label.i, label.j` with ground
  space (section 4), Barlow Condensed 600, uppercase, size `label.size` (about 22),
  letter-spacing .2em, fill `color-mix(in oklab, var(--h) 55%, var(--ink-3))`, opacity .75. It is
  ground, not a label: buildings may stand on it, and it takes no part in label placement.
- **Shadows.** Each building throws a soft ground shadow: its footprint extruded along `+i` by
  `0.35 * h / HW` tiles, one polygon, fill `--shade`, under all buildings.

## 7. The building kit

Every building is a `<g class="node" data-id=... tabindex="0" role="button" aria-label=...>`
holding the parts below. `City.building(node)` returns it. The kit is a set of small functions; a
node's `form` picks from it. Outlines are `--edge`, 1px, non-scaling, round joins.

### 7.1 Bodies

`form.type` selects the body. `h` is the wall height in px; one floor is 14 px.

| type | what it draws |
|---|---|
| `block` | One prism `w x d x h`. `form.style` sets the walls (below), `form.roof` the roof, `form.props` the rooftop. |
| `tower` | A podium (full footprint, 30% of `h`), a shaft (inset .15 tile each side, to 85%), a crown (inset .3, to 100%). Windows on all three. |
| `profile` | Five slabs stacked, equal height, widths `[.55, .8, 1, .7, .4]` of the footprint, centred. The silhouette is a volume profile turned on its side. The widest slab's roof is tinted gold. |
| `candles` | Four slim prisms (.45 x .45 tile) spaced along `i`, heights `[.6, 1, .75, .9] * h`, each with a thin wick line above and below its body. Walls tinted alternately `--bull` and `--bear` at 55% into the wall colours. |
| `terrace` | `form.n` narrow houses side by side along `i`, heights alternating `h` and `h - 10`, each with its own small gable roof (ridge along `j`) and a door. One house per specialist. |
| `cluster` | Five small prisms (.6 x .6 tile) packed tightly, heights between `.5h` and `h`. |
| `rotunda` | A cylinder (radius `.45 * w` tiles) with a ring of thin pilaster lines, under a dome. |
| `silos` | `form.n` cylinders in a row along `i`, each capped with a shallow cone. |
| `lighthouse` | A tapered tower (a trapezoid, 16 px wide at the base, 9 at the top) with two horizontal bands, a lamp room and a cap. At night a faint beam wedge (a gradient polygon, opacity .25) points toward the town. Stands on a small rock (an irregular 5-point polygon in `--land-edge`). |
| `lattice` | A broadcast mast: two legs converging to a point `h` high, X-bracing between them, a small equipment hut at the foot, a `--warn` lamp at the tip. |
| `watchtower` | A slim prism (.5 x .5 tile) to `.75h`, a wider cab on top with a band of windows all round, a lamp above. |
| `gate` | Two pillars either side of the road tile the node stands on and a beam across between them at `h`; under it a striped barrier arm. Traffic passes under it. |
| `vault` | A low, wide, thick block. On the left face a round vault door: two concentric circles and a spoked handle, drawn in face space. Roof hatched with fine lines. |
| `bridge` | See 7.5. |

### 7.2 Wall styles, for `block` and `tower`

Windows are rectangles in face space, class `win`, on both visible faces.

| style | windows |
|---|---|
| `office` | A regular grid: one row per floor, a window every .5 tile, each .28 tile wide and 7 px tall, starting 6 px above the ground. |
| `glass` | The whole face is glazing: fill the face with `--glass` at 60% over the wall colour and rule it with vertical mullions every .33 tile and a floor line every 14 px. At night whole floors light. |
| `civic` | Tall narrow openings, .16 tile wide, from 6 px above the ground to 5 px under the eaves, every .4 tile; they read as a colonnade. A wide door in the middle of the left face. |
| `warehouse` | No small windows. One large door on the left face (.6 tile wide, 16 px tall), a horizontal band of clerestory glazing just under the eaves. |
| `plain` | A door and two small windows. For huts and small offices. |

### 7.3 Roofs, for `block`

| roof | geometry (`rh` is the roof rise, default 12 px) |
|---|---|
| `flat` | The top face in the roof colour and a parapet: a second diamond inset .08 tile, stroked only. |
| `gable-i` | Ridge along `i` at mid-depth. Far plane first, then the near plane `[(i,j+d,h), (i+w,j+d,h), ridge1, ridge0]`, then the gable triangle on the right face. |
| `gable-j` | Ridge along `j` at mid-width, so the gable triangle (the pediment) is on the left face, toward the viewer. Used by `civic` buildings. |
| `sawtooth` | `form.teeth` (default 3) teeth along `i`. Each tooth: a slope rising toward `+i` and a vertical glazed face at its high end. The factory roof. |
| `hip` | Four triangles to an apex over the centre; two are visible. |
| `vault` | A barrel roof along `i`: five flat strips following a half-sine over the depth, and a rounded end cap on the right face. The station roof. |
| `dome` | A hemisphere over the centre, radius `.3 * min(w,d)` tiles: a base ellipse and an arc above it, shaded with a left-to-right linear gradient from `--roof` to `--wall-r`. |

Roof planes take the tinted roof colour; the plane facing right is 12% darker.

### 7.4 Props

`form.props` is a list. Each prop sits on the roof (or where noted) and is drawn after it.

| prop | what it draws |
|---|---|
| `mast` | A thin vertical line 26 px tall with two short crossbars and a 2 px `--warn` lamp at the tip. |
| `dish` | A tilted ellipse (rx 7, ry 4) on a short stem, facing up and left. |
| `clock` | A clock face in face space on the left wall near the top: a circle, radius 7 px equivalent, `--roof` fill, two hands. |
| `flags:n` | `n` short poles along the roof edge, each with a small pennant in the district hue. |
| `chimney` | A small prism (.2 x .2 tile, 14 px) near the back corner. By day, three static, faint smoke circles above it. |
| `tank` | A small cylinder on four short legs. The water tower. |
| `vane` | A pole with a horizontal arrow on a pivot, pointing toward `+i`. |
| `telescope` | For a `dome` roof only: a dark slit from the dome's crown down its front. |
| `crane` | A vertical post beside the building and a horizontal jib over it, a short cable and a hook. |
| `sign:TEXT` | A small board above the roof on two posts, with up to four characters in Barlow Condensed. |
| `lamp` | A single small lamp on a short post. Used by the condition marker, see section 8. |

### 7.5 The bridge

The node with `form.type: "bridge"` is not a block. Its `at` and `size` give a run of tiles over
water along `i`. Draw a road deck raised 12 px above the water (deck top in `--road`, a side face
in `--land-edge`), two piers down to the water, two towers rising 46 px above the deck with a
suspension cable (a sagging curve tower to tower and down to each end) and thin hangers every half
tile. The whole bridge is the clickable node. The deck is also a road: traffic crosses it at deck
height.

### 7.6 Plots outside the repo

A node with `kind: "ext"` is drawn normally, standing on a plot whose outline is a dashed line in
`--ink-3` just outside the footprint. The legend says what the dashed plot means.

## 8. States

- **Night.** In the night theme about 65% of windows take `--lit`, chosen by a seeded hash of the
  node id and the window's index, so the pattern is stable across redraws. A node with a `dark`
  condition lights none. By day all windows are `--glass`.
- **Condition marker.** A node whose worst condition is `warn` carries a `lamp` in `--warn` on its
  roof. A node whose worst is `dark` carries a `lamp` in `--bear`, and its walls are 25% toward
  `--ink-3`. Worst is ordered dark, warn, note, ok. The lamps don't blink.
- **Hover** (fine pointers only): the building's outline goes to `--ink` and its tag is forced
  visible.
- **Selected:** outline `--gold` at 2 px, a gold footprint ring on the ground, every window lit,
  the tag forced visible and set in `--ink`. Its routes are drawn (section 10.1; in leg 1 draw no
  routes).
- **Dimmed** (used by the trace in leg 2): opacity .35.
- **Focus-visible:** a 2 px gold outline on the group's bounding box.

## 9. The page around the city (leg 1)

```
+----------------------------------------------------------------------------------+
| BookSmart Atlas   [census cells ...]                [Follow a print][Traffic][Night] |
+-------------+------------------------------------------------------+-------------+
| Directory   |                                                      | Reader      |
| [search]    |                    the city                          |  name       |
| district    |                                                      |  place      |
|   building  |                                                      |  tabs       |
|   building  |  legend (bottom left)            + - reset (right)   |  text       |
+-------------+------------------------------------------------------+-------------+
```

Grid columns `232px minmax(0,1fr) 392px`; rows `auto minmax(0,1fr)`; the app is `height:100dvh`,
with `html, body { height:100% }`. Panels are `--panel` with a `--rule` hairline against the stage.
No bottom hint bar.

- **Top bar.** The name "BookSmart Atlas" in Barlow Condensed 600 at 19 px, then the census from
  `meta.census` as quiet cells (label in `--ink-3` at 11 px over the value at 13 px, tabular); a
  cell with `flag` shows its value in `--warn`. Then the controls, right-aligned: "Follow a
  print", "Traffic" (a pressed toggle), and a theme button that names the theme you would move
  to ("Night" or "Day"). In leg 1 the first two exist and are disabled.
- **Directory.** A search field (`id="q"`, placeholder "Find a building") that filters the list
  on `name`, `place` and `files`. Below it the districts in model order: the district name with
  its hue swatch and blurb, then its buildings. Each row: the name, the place in `--ink-3`
  beneath it, and at the right a condition dot (`--bear` for dark, `--warn` for watch, nothing
  otherwise). Choosing a row selects the building and brings the camera to it. The current row is
  marked with a gold left edge.
- **Stage.** The city. Bottom left, a legend card that can be folded away: the eight district
  hues with names; "Amber lamp: something to watch"; "Red lamp, dark windows: not running";
  "Dashed plot: outside this repository". Bottom right: zoom in, zoom out, reset.
- **Reader, nothing selected.** `meta.title` at 27 px in Newsreader 600, the subtitle, `intro`,
  `howto`, then the districts as a short list. This is also what Escape returns to.
- **Reader, a building selected.** The district as a small chip with its swatch. The system name
  at 27 px. The `place` beneath it in Newsreader italic. Three tabs: "What it does", "How it's
  built", "Condition"; the Condition tab shows a count when the node has any `warn` or `dark`
  entry. Under "What it does": the text, then the connections (leg 2). Under "How it's built":
  the text, the files as mono chips, and the inside steps as a numbered list when present. Under
  "Condition": each entry with a pill (Watch, Dark, Closed, Note, coloured warn, bear, bull,
  ink-3) beside its text, or "Nothing recorded against this one."
- **Labels.** Each building has a tag: its `name` in Barlow Condensed 600, screen-constant at
  12 px (`calc(12px / var(--k))` as in the old page), with a halo
  (`paint-order: stroke; stroke: var(--land); stroke-width: 3px`). Preferred position: centred
  above the highest point of the building; then right of it; then left. Place greedily in rank
  order, then by footprint area; a tag that would overlap an already placed tag is hidden. Tags
  may overlap buildings behind them; the halo keeps them legible. Below `k = 0.5` only rank 1 and
  2 are tried. The selected and hovered tags always show.
- **Camera.** Carry over the old pan, wheel-zoom, pinch and `fitAll` behaviour. Opening view fits
  the whole grid in the stage with 24 px of padding (floor `k = 0.22` on wide screens, `0.34` on
  a phone, pinned to the bridge end). Zoom limits `0.2` to `3`. Selecting from the directory eases
  the camera to the building over 350 ms; no easing under `prefers-reduced-motion`.
- **Keyboard.** Tab reaches every building in directory order. Enter or Space selects. Escape
  clears. Arrow up and down move through the directory order.
- **Responsive.** Up to 1180 px the directory becomes a drawer behind a "Directory" button. Up to
  760 px the reader becomes the old page's three-position bottom sheet, the controls float bottom
  left above the sheet, the census scrolls sideways inside the bar, and the legend starts folded.
  The page body never scrolls horizontally. Touch targets are at least 40 px.
- **Opening moment.** Once, on load, and only without `prefers-reduced-motion`: buildings rise
  from the ground in depth order over about 900 ms in total (each scales its height from 0 with a
  short ease, staggered by sort key). The page must be complete and correct if that animation
  never runs.

## 10. Leg 2: movement

Leg 2 starts from leg 1's files after the planner has reviewed them. The planner's review notes,
if any, are in `tasks/atlas-city-2026-10-02/review-leg1.md`; fix those first.

### 10.1 Routes

Road cells form a graph (4-neighbour; `bridge` and `lane` cells count). The route for an edge is
the shortest path, breadth-first, from `a`'s door to `b`'s door, as a polyline through tile
centres at ground height (deck height on bridge cells). Cache routes. An edge with no path is a
model error: list it in `window.__atlas.unrouted`.

When a building is selected, draw its routes on the road surface in the route layer: outgoing in
`--gold`, incoming in `--ink-2`, 3 px, round joins, opacity .85, with a small arrowhead at the
destination door. Soft edges are dashed. Put a gold footprint outline, thinner than the
selection's, under each connected building.

In the reader, under "What it does", list the connections: "Receives from" and "Sends to", each a
row with the other building's name and the edge label, and a small mark when the edge has a
sample payload. A row selects that building.

### 10.2 Traffic

Vehicles are the messages. Each is a small isometric box, 9 x 5 px on the ground and 4 px tall,
in the depth-sorted layer, travelling its edge's route at 60 world px per second. Colour: gold by
default; `--bull` into the signal engine and into delivery nodes; `--bear` into the veto; pale
(`--roof`) for soft edges. At night each carries a small radial-gradient headlight glow. On a
`lane` the vehicle is drawn as a boat: a pointed hull polygon, no height.

Spawn per edge with probability `rate * dt * 0.5`, at most 60 vehicles alive. A vehicle is
clickable (give it a transparent hit circle of radius 9): the reader shows "On the road", the two
building names, the edge label and its sample payloads in mono blocks, or "No sample recorded for
this route." when it has none. The "Traffic" toggle pauses and resumes. Under
`prefers-reduced-motion` nothing moves: place two parked vehicles on each non-soft route.

### 10.3 Follow a print

"Follow a print" walks `model.trace`. The reader shows "Step 3 of 11", the hop's title, its
payload in a mono block, its note, and Back, Next and Stop controls. On each step: the camera
eases to the hop's building, the route from the previous hop's building lights in gold, a courier
(a gold vehicle with a soft halo, 1.4 times the usual size) drives it once, and every building not
yet visited is dimmed. Stop restores the city. `T` starts or advances it; Escape stops it.

### 10.4 Step inside

A building with `inside` steps has a "Step inside" button in the reader, and `+` on the keyboard
does the same. The stage then shows that building alone as an exploded cutaway: one floor slab
per step, the building's footprint by 10 px thick, stacked bottom to top with 44 px of air between
them, the roof lifted off above the last. Beside each slab, on its right, the step's number, name
and sentence (HTML positioned over the stage, or SVG text; wrap at 34 characters). A dashed lift
line runs up through the slabs and a gold packet climbs it, floor to floor, pausing at each. A
"Back to the city" button, `-` and Escape return, restoring the camera.

## 11. Verification (both legs)

Rewrite `viz/verify.mjs` for the city, keeping its shape: three views (1440 x 900 light, 1440 x
900 dark, 390 x 844 touch), `--shots` writes `desk.png`, `dark.png`, `phone.png` beside it, exit
non-zero on any failure. It loads `viz/booksmart-atlas.html` over `file://` after running the
build is your job, not the harness's.

`app.js` exposes `window.__atlas = { nodes, buildings, modelErrors, unrouted, k }` for it.

A view fails on any of: a `pageerror` or console error; horizontal page scroll; `modelErrors`
not empty; the count of `g.node` differing from the model's node count; any two visible tags
overlapping (by `getBoundingClientRect`, 1 px slack); clicking the building `runtime` not
selecting it and not putting its name in the reader's heading; on the two desktop views, any
building outside the stage at the opening zoom or narrower than 22 screen px; and, in leg 2,
`unrouted` not empty.

Add `--shots` extras for the planner's visual read: `zoom.png` (desktop light, camera eased to
the signal engine at `k = 1.4`) and `zoom-dark.png` (the same at night). In leg 2 add
`inside.png` (stepped inside the first node that has steps) and `trace.png` (at step 5).

Before you report done: `node viz/build.mjs`, then `node viz/verify.mjs --shots`, and paste the
harness output into the report. Then open each PNG with `Read` and look at it. Fix what is
visibly wrong (a face drawn in front of another, a roof floating off its walls, text that can't
be read, a building in the sea) and say in the report what you saw and fixed. A harness pass with
a broken picture is not done.
