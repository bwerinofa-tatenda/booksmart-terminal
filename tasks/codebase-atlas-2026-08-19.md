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
  - Spread the drawing out, added a theme switch, and fixed the tab contrast, on the operator's
    reading that it felt cluttered. Re-verified and republished. See the three DECIDED entries
    below on gains, tabs and the phone floor.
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
  - **Gains chosen by search, not by eye - and the objective changed once, which is the point.**
    The first search maximised the fit-to-frame scale subject to no two footprints touching, and
    returned `{s:1.00, l:3.30}`. That is the tightest legal packing there is: measured, the minimum
    gap between footprints was exactly **zero**. Every box sat as close to its neighbour as the
    rules allowed, which is what the operator was reading as clutter, and it was a property of the
    objective rather than a mistake in it. Re-running for **separation** gives a tradeoff, because
    the drawing is refitted to the frame afterwards, so spreading the centres never enlarges the
    picture - it trades box size for air:

    | gains | box | gap |
    |---|---|---|
    | 1.00 / 3.30 | 42px | 0px |
    | 1.20 / 4.60 | 36px | 7px |
    | **1.40 / 5.30** | **32px** | **13px** |
    | 1.60 / 6.00 | 29px | 17px |
    | 1.90 / 7.00 | 25px | 22px |

    `{1.40, 5.30}` is the last row where a box still comfortably carries its two-character key at
    11px, which is the floor: the key letter is screen-constant and does not shrink with the box it
    sits on. The air also bought five more names, 30 placed to 35, because the placement pass has
    more clear ground to work with. Edge and enclosure weights came down with it (`.edge` .85 to
    .72, `.edge.soft` .55 to .34, `.region` .5 to .3), since ink density is half of what reads as
    clutter and the enclosures are context rather than content.
  - **A theme switch, not a theme.** The page already answered all three viewer states correctly -
    a light `:root`, a `prefers-color-scheme` block guarded so an explicit light choice beats a dark
    OS, and a `[data-theme="dark"]` block so the toggle wins in both directions. What was missing
    was a control, so the button writes `data-theme` and its label names the theme you would move
    to. It follows the OS while untouched and stops following once pressed, which is the behaviour
    a reader expects and is why it reads `effective()` rather than tracking its own state.
  - **The unselected tabs were a real contrast defect, not a design choice.** They were `--ink-3`,
    the muted token, which is right for an eyebrow and wrong for a control: measured against the
    panel behind them, that is 2.9:1 in light and 3.0:1 in dark on 9.5px text, so an available tab
    read as a disabled one. They are `--ink-2` now, 5.6:1 and 6.3:1, with a hover state. This is
    what the operator was asking about when they asked why HOW IT'S BUILT and CONDITION were dark.
  - **A phone gets a legibility floor, not a fit.** Once the layout had air in it, fitting all 44
    boxes into a 366px stage came out at k=0.169, a 15px box - under a fingertip and too small to
    carry the key letter. So the phone floors at 0.30, which holds a box at 28px; the drawing is
    then about 1.8 screens wide, fits the height, and pans along the flow rather than up and down.
    It opens pinned left, because the flow starts at the exchange and reads rightwards. Selecting
    a box from the index also brings the camera to it, since on a phone the box you just chose can
    easily be off-screen.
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
on any collision, any horizontal page scroll, a box smaller than 24px, a failed selection, or any
console error. It additionally requires a wide screen to hold every box; a phone is exempt from that
one, because it opens at the legibility floor above and pans. Measured on the published revision:

| | desktop light | desktop dark | phone |
|---|---|---|---|
| boxes drawn / in view | 44 / 44 | 44 / 44 | 44 / 32 |
| smallest box | 32px | 32px | 28px |
| box names placed | 35 of 44 | 35 of 44 | 34 of 44 |
| stage names placed | 7 of 7 | 7 of 7 | 7 of 7 |
| names over a box, a stage name, or another name | 0 | 0 | 0 |
| opening scale | 0.345 | 0.345 | 0.300 |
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

A third number the harness cannot see: horizontal clearance between two names is 9px, not the 4 it
started at. At 4 the geometry was correct and the reading was not - two names on the same line
cleared the collision test and still ran together, which is how AUTO-HEAL and DEPLOY came out
looking like one label. Zero collisions is necessary and not sufficient, so this one came off the
screenshot. It costs one name on a wide screen, 36 placed down to 35.

Also held:

- Every file, class and env var named in a *how it's built* panel exists. Spot-checked with grep
  against `2f46876`, not asserted from memory.
- Every claim in a *condition* panel traces to AGENTS.md, `docs/work-inventory.md` or a measurement
  recorded in this repo.
- Opens with no network access at all (self-contained, no external request except the font link).
