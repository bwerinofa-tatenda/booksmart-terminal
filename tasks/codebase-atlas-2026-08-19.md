# BookSmart Atlas - interactive isometric map of the running system

An interactive, isometric, technical-drawing rendering of the BookSmart runtime, published as a
private Artifact so it opens on a phone, with a self-contained copy kept in this repo. The operator
brought the reference: a hand-drawn isometric codebase map with a left index, a centre canvas
carrying animated data snippets along the edges, and a right reader panel with WHAT IT DOES / HOW
IT'S BUILT tabs.

## STATUS

- **STATUS:** built, verified and published. Live at
  <https://claude.ai/code/artifact/a3980992-ba00-49db-8eb4-89c836437a76>
- **LAST UPDATED:** 2026-08-19
- **DONE:**
  - All five extraction agents landed against `2f46876`. Their findings are in the model, not on
    disk as reports; the one that changed the drawing is under OPEN below.
  - `viz/booksmart-atlas.html`, one self-contained page: 44 nodes in 8 groups, 67 edges, an 11-hop
    trace, a left index, a right reader with three tabs, animated snippets on the edges, pan, zoom,
    pinch, and drill-in. Plus `viz/verify.mjs`, the gate. `dc691ef`.
  - Published as a private Artifact under the URL above. That is the phone route.
- **NEXT:** nothing is running and nothing is half-applied. To change what the map SAYS, edit the
  inline `<script type="application/json" id="model">` block and republish the same file path from
  this conversation, or pass the URL above as `url` from another one. To change how it DRAWS, the
  renderer is the second inline script. Re-verify with the Playwright harness described below
  before republishing; it is the only thing that catches the collision class of defect.
- **DECIDED:**
  - **Coverage: the whole running system.** Bridge, NATS, feeds, the eight indicator stacks, AI
    specialists, fusion, signals, Telegram, WebSocket, frontend panels, Postgres, scheduler, and the
    ops layer. Operator answer 2026-08-19. FX desk is excluded: the build has not started.
  - **Purpose: explain it.** Every box carries plain-English *what it does*, a *how it's built* tab
    naming real files and classes, and a *condition* tab drawn from the actual defect record.
    Operator answer 2026-08-19.
  - **Delivery: a published Artifact plus a repo copy.** The operator is at an AWS summit today and
    needs it on a phone; the Artifact URL is the phone route. Desktop is not demoted - laptop stays
    the primary experience and the phone layout is designed rather than degraded.
  - **It does not go in `frontend/`.** `frontend/dist` is bind-mounted into the running caddy
    container and served to the public TLS edge, so a page added there ships to the public internet
    on the next deploy and adds build surface. The atlas is a standalone self-contained HTML file
    with no build step. See AGENTS.md, the fourth live-from-the-tree path.
  - **The model is data, not code.** Nodes, edges, groups and prose live in one inline JSON block
    inside the HTML so the map can be corrected without touching the renderer. It stays inline
    rather than a sibling file because an Artifact must be self-contained: its CSP blocks every
    external fetch, and a `file://` fetch of a sibling JSON fails too.
  - **SVG, not canvas or three.js.** Text stays crisp at any zoom, hit-testing is free, and the
    aesthetic is line art. A CDN library cannot load under the Artifact CSP in any case.
  - **One orientation, on every screen.** A transposed portrait composition was written and then
    deleted: measured, it put 54 box footprints in collision against landscape's 0, and no pair of
    gains in the search space got below 5. The wide nodes carry footprints authored for one axis.
    A phone reads the same drawing a laptop does.
  - **Gains chosen by search, not by eye.** `{s:1.00, l:3.30}` is the pair that maximises the
    fit-to-frame scale with no two footprints touching. It raised the opening scale by 36% over the
    pair picked by eye.
  - **Names are placed, not positioned.** They are screen-constant text on a world-scaled drawing,
    so which of them fit changes at every zoom step. A greedy pass runs on every camera change,
    biggest box first, three anchors each, dropping any name that would land on a box, a stage name
    or another name. A dropped name loses nothing: the key letter stays on the box and the index
    rail carries the full list.
- **OPEN:**
  - Whether the moving snippets carry real captured payloads or schema-true representative ones.
    They are schema-true today. Real values would need a query per edge and most edges have no
    cheap one.
  - **The runtime node's `condition` tab records a disagreement rather than resolving it.** The
    operator's own `BookSmart Architecture.drawio` has the indicators subscribing to the event bus.
    The code has `main.py`'s stream loop calling them directly and the bus carrying their OUTPUTS,
    with `ai/context_engine.py` separately pulling indicator state through accessors. The drawing
    follows the code and says so on the box. Which one is meant to be true is the operator's call.

## Shape

- **Left index.** The parts of the system, grouped by the stage they belong to, each with a key
  letter and a count of what is inside it.
- **Centre canvas.** Isometric SVG. A box per component, its stack height set by how many parts it
  contains; edges routed on the iso grid; animated snippets travelling the edges, each one
  inspectable; pan, zoom, and drill in and out of a box.
- **Right reader.** Tabs: what it does, how it's built, condition.
- **Top strip.** Real counts measured from the repo, not decoration.

## Verification

`node viz/verify.mjs` (add `--shots` for PNGs). It drives headless Chromium through the Playwright
already installed at `frontend/node_modules/playwright` and borrows it by computed file URL, so it
installs nothing and adds no dependency to this directory. Three viewports: 1440x900 light, 1440x900
dark, and 390x844 with touch and `isMobile`. It loads the page over `file://`, captures `pageerror`
and console errors, probes the DOM, clicks a box, and checks the reader followed. It exits non-zero
on any collision, any horizontal page scroll, any box out of view, a failed selection, or any
console error. Measured on the published revision:

| | desktop light | desktop dark | phone |
|---|---|---|---|
| boxes drawn / in view | 44 / 44 | 44 / 44 | 44 / 44 |
| box names placed | 30 of 44 | 30 of 44 | 17 of 44 |
| stage names placed | 7 of 7 | 7 of 7 | 6 of 7 |
| names over a box, a stage name, or another name | 0 | 0 | 0 |
| opening scale | 0.458 | 0.458 | 0.223 |
| horizontal page scroll | none | none | none |
| errors | none | none | none |
| click selects and the reader follows | yes | yes | yes |

The collision counts are geometric, taken from `getBoundingClientRect` on the rendered text against
every box and every other visible name. They are the check that matters, because a screenshot read
by eye passed this page twice while it was still drawing `RITHMICRITHMIC BRIDGE` and
`SIGNAL ENGINEWEBSOCKET SERVER`. The harness earned itself immediately: on its first run it caught a
stage name lying across a box on the phone, which the ad-hoc probe it replaced was not looking for.

Two numbers in the placement code are measured off the rendered text and not derived from the font
size: a name advances 7.0px per character and its box runs from 10px above the baseline to 3px
below. The estimates they replaced (6.9 and 8) were close enough to look right and wrong enough to
leave names grazing boxes at the scale a phone opens at.

Also held:

- Every file, class and env var named in a *how it's built* panel exists. Spot-checked with grep
  against `2f46876`, not asserted from memory.
- Every claim in a *condition* panel traces to AGENTS.md, `docs/work-inventory.md` or a measurement
  recorded in this repo.
- Opens with no network access at all (self-contained, no external request except the font link).
