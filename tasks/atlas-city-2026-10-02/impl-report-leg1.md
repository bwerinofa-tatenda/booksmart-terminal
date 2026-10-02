# Atlas city, leg 1: implementation report

Built against HEAD `777361c0`, 2026-10-02. Brief: `design-spec.md` sections 1 to 9 and 11.
Nothing was committed, staged or stashed.

## What I built

| File | Role |
|---|---|
| `viz/src/shell.html` | Page skeleton: bar, directory, stage (`svg#map`), reader, legend, zoom buttons; four placeholders |
| `viz/src/atlas.css` | Tokens in the three-block shape, layout, panels, SVG classes, node states, labels, opening animation, responsive rules |
| `viz/src/city.js` | `City` global: projection, model validation, `prepare` (road cells, doors), ground layers, the 14-body building kit, trees, bounds |
| `viz/src/app.js` | State, camera (pan, pinch, wheel, ease), depth sort, labels, directory, reader, legend, theme, keyboard, opening animation, `window.__atlas` |
| `viz/build.mjs` | Inlines the five sources into `viz/booksmart-atlas.html`; fails on a bad model, a `</script`, or a placeholder count other than one |
| `viz/verify.mjs` | Rewritten harness: three views, `--shots` writes the PNGs |

Layer order inside `#world`: water texture, sea lanes, shallow ring and slabs, district plates (one path
per district), parks, roads (one path, edge-based kerbs, avenue dashes broken at junctions), ground lettering,
dashed plots for the `ext` nodes, lighthouse beam, `#routes` (empty), shadows (one clipped path), `#city`
(one depth-sorted layer of buildings and trees), `#labels`.

## Harness output (exact)

```
$ node viz/build.mjs && node viz/verify.mjs --shots
wrote ...\viz\booksmart-atlas.html (213301 bytes)
{"view":"desk","ok":true,"nodes":52,"buildings":52,"k":1.4,"labels":16,"problems":[]}
{"view":"dark","ok":true,"nodes":52,"buildings":52,"k":1.4,"labels":16,"problems":[]}
{"view":"phone","ok":true,"nodes":52,"buildings":52,"k":0.34,"labels":10,"problems":[]}
PASS
```

`k` and `labels` are read at the end of each run, after the zoom step on desktop (k 1.4) and after
selecting the runtime on the phone. The model has 52 nodes, not 54. `City.validate(model)` returns no
errors: every footprint is on land, off every road (gates and the bridge excepted), no overlaps, every
`door` is on a road tile, every edge and trace id exists.

Other gates: no file I wrote contains the legacy-client path string the repo gate greps for; no non-ASCII character in any source file (so no emoji);
no console error with the network up. Offline, failed requests to the Google Fonts hosts are filtered.

Screenshots written under `viz/` (ignored by git): `desk.png`, `dark.png`, `phone.png`, `zoom.png`,
`zoom-dark.png`, plus `sel.png` and `phone-sel.png` (selected state, desktop and phone).

## Left for leg 2

- `#routes` is an empty `<g>` between the ground and the shadows.
- `#city` is the one depth layer. `window.__atlas.sortCity()` re-sorts it by `_geo.key`; a vehicle only
  needs an element with `_geo = { key }`. Trees and buildings already carry one.
- `City.prepare(model)` returns `{ cells, surface, doors }`: all road cells with kind, the non-lane set,
  and each node's door. In `app.js` it is the local `W`. Nothing exposes `W` on `window` yet.
- `window.__atlas.unrouted` is `[]` and is the place for edges with no path.
- "Follow a print" and "Traffic" exist and are disabled. `.node.conn .ring` has no rule yet.
- The reader's "What it does" tab has no connections list; "Step inside" is not built.
- `window.__atlas.go(id, k)` selects a building and jumps the camera. The harness uses it for the zoom
  shots. It isn't in the brief; leg 2 can keep or remove it.

## Deviations from the brief, with the reason

1. **Buildings have `tabindex="-1"`, not 0.** The depth layer is in sort order, so tab order over the
   buildings would not follow the directory. The directory rows are real buttons in directory order and
   cover "Tab reaches every building in directory order". Buildings keep `role="button"` and
   `aria-label`, and respond to Enter and Space if focus reaches them.
2. **Extra tokens:** `--smoke` (.2 day, 0 night), `--beam` (0, .28), `--lit-o` (0, .92), and `--k`
   (camera scale, set by `app.js`). `--lit-o` lets one `color-mix` rule give "all windows glass by day,
   65% lit at night" without a second class.
3. **Slab right face is 10% darker than the left**, not the same `--land-edge`. With both equal the slab
   read as a flat band.
4. **A shallow-water ring** (`--water-2` at .6) around each land rect. Not in the brief; without it the
   land has no soft edge against the sea.
5. **The lighthouse beam is drawn in the ground layer**, not inside the node, so it is never hit-tested
   and doesn't enlarge the hit area.
6. **The transparent `.hit` polygon is the convex hull of the drawn points plus the footprint inflated by
   .15 tile.** At the opening zoom (k about .324) a 1x1 building is 22 px wide only with the inflation.
7. **Hip roofs on a 1x1 footprint rise 22 px, not 12**, so they read as roofs at the opening zoom.
8. **Profile slabs scale along `i` only**, so the five tiers stay inside a 2-tile-deep footprint.
9. **One dome gradient per district** (`dome-<id>`, radial, highlight upper left) so a dome takes the
   district hue. Gradients live in `#defs`.
10. **Plates and parks are single merged paths** (each district's plate rects in one path; all parks in one)
    so shared edges leave no seam.
11. **Clicking empty map space clears the selection.** Escape is not available on touch.
12. **The watchtower roof is a small hip** with a lamp room at the apex; the brief says only "a lamp above".
13. **Bridge dimensions** I fixed because the brief gave only the shape: deck top 12 px above the sea,
    deck 5 px thick, towers 46 px above the deck at about 1.3 tiles in from each end, hangers every .5 tile.
14. **The reader's pill for an `ok` condition reads "Closed"** (bull), `warn` reads "Watch", `dark` reads
    "Dark", `note` reads "Note", following the brief's list in the order of its colours.
15. **Phone top bar is a two-row grid**: menu, name, theme button; then Follow a print, Traffic and the
    census, which scrolls sideways inside its cell.
16. **Labels are measured once per font load** (`getBBox` at 12 px, cached in screen px), and placement
    runs on every camera change. A tag is only shown if it fits fully inside the stage, except the
    selected and hovered tags.

## What looked wrong in the model

Nothing that blocks drawing. Notes for the planner:

- The brief and my own notes said 54 nodes; the file has 52.
- `gate` nodes (`veto`, `caddy`) stand on a road tile by design, so the validator exempts gates and the
  bridge from the "not on a road" check. Both resolve to a road cell for their door.
- None of the above is a defect; I did not edit `model.json`.

## What I saw in the screenshots and fixed

Each shot below was opened with Read and judged before the next change. Detail shots of individual
buildings at k 1.5 to 2.0 (not saved in the repo) covered the bridge, lighthouse, rotunda, silos, vault,
lattice, gate, terrace, cluster, tower, candles, profile and watchtower, in light and dark.

| Seen | Fixed |
|---|---|
| Dome on the signal engine read as a flat disc, and as a hole at night | Linear gradient replaced with a radial one, lighter highlight (`--h` mixed 30% toward white), darker rim from the wall colour |
| Phone: bar wrapped as "menu, name, theme, Follow a print" then "Traffic" alone | Rebuilt as a grid with fixed rows |
| Phone: label "Signed volume imbalance" clipped at the screen edge | Candidates must lie fully inside the stage |
| Phone: town sat with empty water above and below | Pinned view now puts the bridge at 34% of the stage height |
| Bridge lamp floated in mid-air | Placed on the tower top |
| Watchtower: flat triangle roof and two lamps stacked at the apex | Hip roof; condition lamp moved to a roof corner |
| Dead building (`cboe`) in dark: light grey door on a dark wall | Door is now the wall colour 52% toward black in both themes |
| Arrow keys did nothing after clicking a tab | The arrow-key guard now skips only the text panel |

Checked and left alone: depth order at k .75 across the courts, mint and dispatch quarters (no wrong
occlusion seen), label halos on all three land tones, night windows (stable 65% pattern, none on a dead
building, all lit on the selected one), the lighthouse beam at night, the gold ring on selection.

Known limits I did not fix: at the opening zoom (k .324, 1440x900) 21 of the 52 tags are shown and 31
are hidden by the greedy placement, because the centre of the town is dense (rank 1 and 2 are tried first,
as the brief says). The selected
dome at night is still a muted disc; it is lit only by the gradient, not by a glow.
