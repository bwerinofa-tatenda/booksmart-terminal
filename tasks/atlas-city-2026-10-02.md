# BookSmart Atlas: redraw as a city, and bring the content up to date

Operator request, 2026-10-02: *"this needs updating, in terms of design and the actual content. it
needs to be a lot more appealing visually ... the design is meant to be this project as a city. you
can plan then let sonnet at high do the implementation."*

## STATUS

- **STATUS:** complete. All five contract deliverables are met.
- **LAST UPDATED:** 2026-10-02
- **DONE:** one commit, the one that carries this file: the model generator and
  `viz/src/model.json` (52 nodes, 110 edges, 11 trace hops), leg 1 (the city, reader, directory,
  themes, phone layout; report `impl-report-leg1.md`), the planning session's review
  (`review-leg1.md`), and leg 2 (routes, traffic, Follow a print, Step inside, the seven review
  fixes; report `impl-report-leg2.md`). Verified by the planning session after each leg:
  `node viz/build.mjs` then `node viz/verify.mjs --shots` prints PASS on desktop light, desktop
  dark, phone and reduced motion, with 110 of 110 edges routed and 11 trace hops stepped; the
  screenshots were read. `docs/booksmart-atlas.html` is a byte copy of the built file (it is
  gitignored, so it is not in the commit).
- **NEXT:** nothing. To change content, edit `make-model.mjs`, regenerate, `node viz/build.mjs`,
  `node viz/verify.mjs`, and copy the output over `docs/booksmart-atlas.html`.
- **DECIDED:**
  - **Leg 2 ran through `sonnet-implementer-high`**, which loaded part-way through the session;
    leg 1 had run as a general-purpose agent on Sonnet, as the entry below says.
  - **Building heights were raised after leg 1** (1.5 times, landmarks more), in the generator,
    because the overview read flat.
  - **`viz/src/model.json` is generated.** Change `tasks/atlas-city-2026-10-02/make-model.mjs` and
    run `node tasks/atlas-city-2026-10-02/make-model.mjs viz/src/model.json`; it refuses to write a
    model that fails its checks.
  - **The agent type `sonnet-implementer-high` did not load in this session** (the definition was
    created in it), so the legs run as a general-purpose agent with the model set to Sonnet. Effort
    can't be set that way; the definition stays for the next session.
  - **The tracked file is `viz/booksmart-atlas.html`, and `docs/booksmart-atlas.html` is a stale
    copy of it.** Measured 2026-10-02: the `docs/` copy differs from the `viz/` copy in 55 diff
    lines, all of them the SVI correction of `5ca74961` that the `docs/` copy never received, and
    `docs/*` is gitignored. The redraw is built in `viz/` (tracked, with the harness beside it) and
    copied over the `docs/` path at the end, because that is the path the operator opens.
  - **Sources become several files with a one-step build.** `viz/src/` holds `atlas.css`,
    `model.json`, `city.js`, `app.js` and `shell.html`; `node viz/build.mjs` inlines them into the
    one self-contained `viz/booksmart-atlas.html`. This changes the August decision "no build
    step" and keeps the property it protected: the output is still one file with no fetch. The
    reason is ownership: the model (content and city plan) is planning work, the renderer is
    implementation, and one 100 KB file can't be handed to two authors.
  - **Edges are not drawn at rest.** The August drawing's 67 L-shaped edges crossing every box are
    what made it read as plaid. In the city the streets carry the traffic, and a building's own
    routes light up when it is selected. The reader lists each building's connections as well.
  - **Implementer: Sonnet at high, by operator request**, through a new agent definition
    `.claude/agents/sonnet-implementer-high.md`. No worktree: the harness borrows Playwright from
    `frontend/node_modules`, which a worktree doesn't have, and the leg writes only under `viz/`.
  - **Review need check:** no code review. The page is a standalone document outside the product,
    reaches no running system, and is cheap to undo. Its gate is the harness plus a visual read of
    the screenshots by the planning session.
- **OPEN:**
  - Whether the published Artifact (`claude.ai/code/artifact/a3980992-...`) gets the new page. It
    is the August phone route. Republishing is outward-facing, so it waits for the operator's word.

## CONTRACT

1. `viz/booksmart-atlas.html` draws the running system as an isometric city: districts, streets,
   buildings whose form says what they are, a harbour the tape arrives across, day and night
   themes. One self-contained file, built from `viz/src/` by `node viz/build.mjs`.
2. Every node's `does`, `built`, `files` and `cond` text is true of the tree at `777361c0`, each
   changed claim traceable to a research report under `tasks/atlas-city-2026-10-02/`. Components
   that run today and had no node get one.
3. Everything the August page could do still works: select a building and read three tabs, a
   directory of every building, a step-by-step trace of one print, a look inside the buildings that
   have steps, moving traffic whose payload can be inspected, pan, zoom, pinch, keyboard, a theme
   switch, a phone layout with a bottom sheet.
4. `node viz/verify.mjs` passes on desktop light, desktop dark and phone: no console error, no
   label overprinting a label, no horizontal page scroll, selection drives the reader, every model
   edge has a street route.
5. `docs/booksmart-atlas.html` is a byte copy of the built file.

Anti-goals: nothing under `frontend/`, `src/`, `config/` or `skills/` changes. No library, no
network fetch except the font stylesheet. The FX desk stays off the map unless research finds it
running. No sweep of other documents that mention the atlas.

**FROZEN:** 2026-10-02

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| The `docs/` copy is older than the `viz/` copy and differs only by the SVI correction | measured | `diff <(tr -d '\r' < viz/booksmart-atlas.html) <(tr -d '\r' < docs/booksmart-atlas.html)`: 55 lines, all SVI wording | 2026-10-02 |
| `docs/booksmart-atlas.html` is ignored by git | measured | `git check-ignore -v docs/booksmart-atlas.html` prints `.gitignore:93:docs/*` | 2026-10-02 |
| The atlas content dates from `2f46876` with one correction | observed | `tasks/codebase-atlas-2026-08-19.md` DONE block; `git log -- viz/` shows `dc691efb`, `d56219a0`, `5ca74961` | 2026-10-02 |
| Playwright is available to the harness | measured | `ls frontend/node_modules/playwright/index.mjs` prints the path; `node --version` prints v25.4.0 | 2026-10-02 |
| A file under `viz/src/` holding the text `client` followed by a slash fails a frontend gate | mechanism | `frontend/scripts/check-no-legacy-client.mjs`: the `HIT` pattern, and `isExcludedPath` excludes only the exact path `viz/booksmart-atlas.html` | 2026-10-02 |
| Which content claims are stale | observed | closed: each of the five `research-*.md` reports lists the stale claims of its district with the `file:line` that corrects them, read at `777361c0` | 2026-10-02 |

## Design, in one paragraph

BookSmart as a port town that trades gold. The exchanges stand on a far shore and the only way in
is a bridge, which is the Rithmic bridge. Cargo is typed on the quay, carried up the main avenue
through the instrument quarter, judged at the courts, struck at the Mint, and dispatched at the far
end of town. The vaults lie to the south and the public works to the north. Each landmark's
silhouette says what it does: the volume profile is a building shaped like a profile, the candle
readers are a row of candlesticks, liquidity is a water tower. By day it is a pale stone model; by
night the windows light, and a building that is dark in the system is dark in the city. The full
specification is `tasks/atlas-city-2026-10-02/design-spec.md`.
