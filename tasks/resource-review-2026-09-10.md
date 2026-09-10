# Resource review for our workflows and systems, 2026-09-10

## STATUS

- **STATUS:** APPLYING. The list is closed and the operator went with my recommendations, so rows
  1 to 6 are applied in the order under the table, one commit per row. Rows 7 and 8 are not taken.
- **LAST UPDATED:** 2026-09-10 (session 2d38f8b0).
- **DONE:**
  - Resources 1 and 2 analysed, `f56382e7`. Resource 3 analysed, which closed the list,
    `10f5e835`.
  - Row 1 lives outside the repo, so it has no sha of its own. Copied from ui-skills at
    `f5dd1de9c0fc6c033a43dc3fd2a5be41366e9f43`: `~/.claude/skills/improve-ui/SKILL.md`,
    `~/.claude/skills/improve-ui/references/plan-template.md` and
    `~/.claude/skills/fixing-accessibility/SKILL.md`. Each skill directory also holds the MIT
    `LICENSE` and a `~/.claude/skills/<skill>/SOURCE.md` naming that commit. Every copy's SHA-256
    matches its source, and both skills appear in the session's skill list. The upstream
    agents/openai.yaml is not copied, because it is ChatGPT and Codex metadata that Claude Code
    does not read.
  - Row 6, the palette fallbacks. Red `0e486c4c`, where the two new cases failed on an invented
    colour (`bg0` read `#0A0B0D`, and the icon was stamped `#B9892F`). Green is `5ac2e90e`.
    `readChartTokens`
    returns only what the cascade resolves, and `updateFavicon` returns when its accent token is
    empty. From `frontend/`, `npx vitest run` passes 2,667 tests in 198 files and `npx tsc -b`
    exits 0. Mutation pass at the returned tokens and the stamped icon: six mutants, six killed,
    each by the case written for it. They were a fallback on the reader, a fallback on one field,
    a reader that ignores its element, the favicon guard removed, the gold fallback restored, and
    a favicon that never stamps. Both files were restored byte-identical.
  - Row 2, the type, radius, and motion scales. The chart chrome case resolves `var()` against
    `tokens.css` before it compares, committed alone at `1c6ba238` while the CSS still held
    literals. The migration is `568d31d4`. It adds 15 constants, moves 224 declarations in
    24 stylesheets onto them, and edits no test. A check script matched each file against HEAD
    outside the token references and compared every replaced literal with its token: 224
    references, no mismatch. From `frontend/`, `npx vitest run` passes 2,669 tests in 199 files
    and `npx tsc -b` exits 0. Mutation pass at the rendered size: four mutants, four killed. They
    were `--fs4` given another size, `--fs3` left undefined, `.tf button` pointed at the wrong
    step, and `--fs4` overridden under the light query alone, which the four-arm token contract
    caught. Both files were restored byte-identical.
  - Rows 3 and 4, the design contract for agents. `frontend/DESIGN.md` lands in `ba20166d`. It
    names each token's role,
    pairs each surface with the text token on it, maps the six type steps onto the plan §3.2
    roles, and indexes the plan §3.3 components and the micro-chart kit by the tokens each one
    reads. It carries no values. Row 4 is its Do's and Don'ts: each item restates a recorded rule
    with its citation, under a notice that the list awaits the operator's wording. From the repo
    root, `python scripts/vale_changed.py` reports 0 alerts and `python scripts/check_doc_paths.py`
    0 unresolved paths on both files.
  - The AGENTS.md link is the commit that carries this line, found from the repo root with
    `git log -1 --format=%h -S"frontend/DESIGN.md" -- AGENTS.md`. One sentence at the end of the
    paragraph that names `frontend/` as the frontend sends an agent to `frontend/DESIGN.md` before
    it changes the UI. `python scripts/vale_changed.py` reports 0 alerts on the changed line.
    `python scripts/check_doc_paths.py` reports 7 unresolved paths in `AGENTS.md`, all on lines
    this change does not touch, where the file cites retired paths as history.
- **NEXT:** row 5, the CSS token gate. Write its spec as the section "Row 5: the CSS token gate"
  in this file, with a Premises table, and commit it path-scoped. The build follows in four
  commits: a prefactor that moves `_new_lines` from `scripts/test_hygiene.py` into
  `scripts/check_encoding.py` as `new_lines` and touches no test file, the red tests alone, the
  gate script with its hook line, then the `Dnnn` row with this block.
- **DECIDED:**
  - Operator ruling 2026-09-10, verbatim *"ill go with your recommendations. thats all the
    resources from me for now - proceed"*. Taken: rows 1 (`improve-ui` and `fixing-accessibility`
    only), 2, 3, 4, 5, and 6. Not taken: rows 7 and 8, and `fixing-motion-performance`. Per D298
    each row is my recommendation, which the operator went with. Register entry in
    `tasks/operator-rulings.md`.
  - My delivery call for row 2, because the operator's scale values were asked for and not given:
    the migration preserves every value. Type tokens carry only the sizes plan §3.2 names, radius
    tokens only values within its 5 px limit, and motion tokens the durations already in use, named
    by what each motion does. A declaration moves onto a token only where its value already equals
    that token, so nothing rendered changes. Every declaration left off the scale is listed for the
    operator, who decides whether it joins a step or the scale gains one.
  - My delivery call for row 4, because the wording was asked for and not given: each Do or Don't
    restates a rule already on record and cites it, and the section is marked as awaiting the
    operator's wording.
  - The operator said on 2026-09-10 that resource 3 is the last, so the list closes after it, and
    asked for a token-efficient approach because it may be long.
  - Operator ruling 2026-09-10: every resource is reviewed first, and all additions are made
    **once, at the end**. The closing ruling above lifts that hold for the taken rows. Register
    entry in `tasks/operator-rulings.md`.
  - The ui-skills MCP server and CLI are not recommended (resource 1).
  - Row 6 reaches two copies of the palette. The resource 2 sweep named
    `frontend/src/lib/colors.ts:51-62` and missed `frontend/src/theme/theme.ts:84`, where
    `updateFavicon` falls back to the gold accent. Swept again on 2026-09-10 over every non-test
    `.ts` and `.tsx` file under `frontend/src` for a quoted hex, an `rgb(` or an `||` before a hex,
    those two are the only copies. `#888888` in `frontend/src/features/chart/engine/tokens.ts` and
    `frontend/src/features/chart/engine/ChartEngine.ts:1233` stays, because it copies no token; it
    is what `mix` returns for a token value that is not hex.
  - The fallbacks serve only the jsdom tests, so row 6 removes them rather than deriving them. In a
    browser the tokens resolve before the first draw: the built `frontend/dist/index.html:8-9`
    loads the module script and the stylesheet from `<head>`, `frontend/src/main.tsx:6` imports
    `tokens.css` before `applyStoredTheme()` runs at `:15`, and
    `frontend/src/components/micro/Sparkline.tsx:27` reads them inside the draw that the effect at
    `:74` runs. Under vitest nothing loads `tokens.css`, and `frontend/src/test/setup.ts` stubs the
    2d context, so the fallbacks are what those tests draw with. With its token unresolved,
    `updateFavicon` now leaves `frontend/public/favicon.svg` in place, which already carries the
    gold accent.
  - Peer canvass on 2026-09-10: sessions 01, e2, e5, ee and bf each answered that none holds
    `frontend/src`. Their conditions are that each row is committed as soon as it is done and the
    AGENTS.md link to DESIGN.md is its own commit (01), that `frontend/src/features/heatmap` is
    not touched (e2), and that row 5's script and its hook line land in one commit (ee), above the
    hook's early exit for a commit that stages no `.py` (e2). e2 has since committed B5, left
    `frontend/src/features/heatmap`, and cleared row 5 to land. Its next commit stages
    `src/booksmart/heatmap/column.py` with tests, which runs every leg of the reordered hook.
  - The rows go ahead without an answer from `bias-ledger-accumulator`. The only pending deploy
    the canvass found is 01's, and it holds nothing these rows touch.
  - Row 2's type tokens are named by step, `--fs1` at 12 px down to `--fs6` at 8.5 px, and not by
    role. A declaration moves by value, so a role name would claim a role the declaration may not
    have: a 10 px label is not necessarily a section-strip title. DESIGN.md maps the plan §3.2
    roles onto the steps. Radius follows the same rule (`--radius1` to `--radius5`). Each motion
    duration has one use, so those tokens are named by what the motion does.
  - The chart chrome case in `frontend/src/theme/uiScale.cssContract.test.ts` compared declaration
    text, so moving `.tf button` and `#ohlc` onto tokens would have forced an edit to an assert
    with nothing rendered changed. Under D497 that is change-detector evidence. The case now
    resolves `var()` against `tokens.css` first, committed alone at `1c6ba238` while the CSS still
    held literals, and the migration commit edits no test.
  - The `body` font shorthand at `frontend/src/theme/base.css:24` moved onto `--fs1` by hand,
    because the migration script moves only `font-size` longhands. Two groups are not off-scale
    and stay out of the list below: the px ladders the ui-scale test exempts (the chart `.lvl`
    chips and the `html` anchors), and the shape radii `50%` and `999px`.
  - `frontend/DESIGN.md` keeps the section order of Google's DESIGN.md format and leaves out its
    YAML front matter, which exists to hold values. It adds `## Motion`, because row 2 gave motion
    its own tokens, and `## Known departures`, so shipped code that breaks a listed rule is named
    rather than copied.
  - It cites identifiers and files rather than line numbers, which drift, and writes every path
    from the repo root, where `scripts/check_doc_paths.py` resolves it. A decision of
    `docs/frontend-v2-sprint-plan.md` is written as plan D11, never as a bare D11, because that
    plan numbers its own locked decisions and a bare number reads as a row of
    `docs/work-inventory.md`.
  - Row 4's example rule, that green and red mean direction and nothing else, is left out of the
    list. No record carries it, and the plan puts `--bull` and `--bear` on connection state
    (`docs/frontend-v2-sprint-plan.md:503`), so listing it would write new doctrine. The census in
    the row 4 section gives its search terms and file set, so it can be re-run, and the uses that
    rule would move.
- **OPEN:**
  - Whether `bias-ledger-accumulator`'s pending deploy, for which it asked this session to hold
    `frontend/src`, is still live. That session no longer appears in the session list, and its
    freeze protocol is at `tasks/todo.md:1616-1618`. The question goes to the operator in the
    final report.
  - The declarations row 2 leaves off the scale, listed in the next section, and row 4's wording.
    Both are the operator's: each off-scale size either joins a step or the scale gains one.
  - Whether green and red mean direction and nothing else. If the operator rules that they do, the
    rows marked "No" in the row 4 census are the code that moves.
  - The departures listed at the end of `frontend/DESIGN.md`, each waiting on the operator: the
    `Popover` literal shadow and 6 px radius, the peek dock's literal shadow, the 6 px radii on
    `EmptyState` and on the pressed accent swatch's ring, the raw hex in
    `frontend/src/components/KitchenSink.css`, and the `DepthBar` bid and ask labels in `--bull`
    and `--bear`, where the mockup and plan §3.4 disagree.

## Row 2: declarations left off the scale

Line numbers are unchanged by the migration. Every font-size here is in rem at the 16 px anchor.

| Size | Count | Where | Between |
|---|---|---|---|
| 20 px | 1 | `frontend/src/features/options/options.css:17` | above `--fs1` |
| 16.8 px | 1 | `frontend/src/features/orderflow/orderflow.css:34` | above `--fs1` |
| 14 px | 1 | `frontend/src/features/chart/chart.css:260`, `#chartctl button`, an operator resize | above `--fs1` |
| 13 px | 2 | `frontend/src/components/EmptyState.css:2`, `frontend/src/shell/peek.css:6` | above `--fs1` |
| 11.5 px | 7 | `frontend/src/components/EmptyState.css:4`, `frontend/src/components/Popover.css:5`, `frontend/src/features/chart/chart.css:322`, `frontend/src/shell/LoginScreen.css:31`, `frontend/src/shell/settings.css:9`, `frontend/src/shell/shell.css` at 14 and 55 | `--fs1` and `--fs2` |
| 9.5 px | 3 | `frontend/src/components/Badge.css:1`, `frontend/src/components/SummaryStrip.css:3`, `frontend/src/features/chart/chart.css:202` (`#histpill`) | `--fs4` and `--fs5` |
| 8 px | 19 | `frontend/src/features/flow/flow.css` at 37 and 124; `frontend/src/features/intel/intel.css` at 72, 73, 102, 105, 109, 119, 125, 152, 158, 163 and 177; `frontend/src/features/intel/specialists/specialists.css` at 28, 47, 53, 60 and 97; `frontend/src/shell/shell.css:73` | below `--fs6` |
| 7.5 px | 2 | `frontend/src/features/intel/specialists/specialists.css` at 100 and 103 | below `--fs6` |
| 7 px | 2 | `frontend/src/features/intel/intel.css` at 141 and 178 | below `--fs6` |
| 6 px radius | 3 | `frontend/src/components/EmptyState.css:1`, `frontend/src/components/Popover.css:1`, `frontend/src/theme/base.css:38` | over the 5 px limit |

## Row 4: `--bull` and `--bear` beyond direction

Row 4 gave an example rule of mine: green and red mean direction and nothing else. No record
carries it. The plan says colour is reserved for semantics, naming bull, bear, warn, and accent
(`docs/frontend-v2-sprint-plan.md:334`), which is broader, and it puts `--bull` and `--bear` on
connection state itself (`docs/frontend-v2-sprint-plan.md:503`). I searched the 885 Markdown files
on disk under `docs/`, `tasks/`, and `frontend/`, leaving out `node_modules` and the build output,
and `AGENTS.md`, for a line that names a colour, `--bull`, or `--bear` together with green, red,
bull, bear, or up/down and one of only, nothing else, one meaning, reserved, exclusively, or solely.
It returned 31 lines, and none states the rule. The closest record I found is the blue/red decision
at `tasks/todo.md:5227`, which keeps one meaning per colour by putting blue at up and red at down.
So `frontend/DESIGN.md` does not list the rule. Whether it becomes one is the operator's call, and
if it does, the rows marked "No" are the code it would move.

Measured 2026-09-10 by searching `frontend/src` for `var(--bull)`, `var(--bear)`, and the Badge
variants `bull` and `bear`, then reading each use. Uses that mean direction or side are left out,
and so are signed quantities, such as delta, the hedging score, or stacking against pulling
(`docs/frontend-v2-sprint-plan.md:501` and `:532`), which count as direction.

| Meaning | Where | On record |
| --- | --- | --- |
| Connection state | `.stat-dot` and `.stat-dot.down` in `frontend/src/shell/shell.css` | Yes, `docs/frontend-v2-sprint-plan.md:503` |
| Volatility heat | `.rgv-x` and the EXPANDED flash in `frontend/src/features/flow/flow.css` | Yes, `frontend/src/theme/tokens.css:179-180` |
| Support or resistance | `.lvl.sup` and `.lvl.res` in `frontend/src/features/chart/chart.css`, and `roleBadge` in `frontend/src/features/structure/keyLevels.ts` | The classes, `docs/frontend-v2-sprint-plan.md:530` |
| Market open or closed | The LIVE dot's states in `frontend/src/components/SummaryStrip.css` | No |
| A live toggle | `.spc-live-dot.on` in `frontend/src/features/intel/specialists/specialists.css` | No |
| Pass or fail | `.rt-ck.ok` and `.rt-ck.no` in `frontend/src/features/flow/flow.css`; `.dec-gate-pass`, `.dec-gate-fail`, `.sig-ok`, and `.sig-bad` in `frontend/src/features/intel/intel.css`; `.kl-table .yes` in `frontend/src/features/structure/structure.css` | No |
| An outcome | `.dec-marker.emit` and `.dec-marker.blocked` in `frontend/src/features/intel/intel.css`; HIT and INVALIDATED in `statusVariant` in `frontend/src/features/intel/SignalBoard.tsx`; the directive badge in `frontend/src/features/intel/specialists/FusionStrip.tsx`; HELD, REJECTED, and BROKEN in `reactionBadge` in `frontend/src/features/structure/levelReactions.ts`, whichever side the level is on | No |
| Favourable or adverse to a trade | `.pp-mfe`, `.pp-mae`, `.pp-track`, and `.pp-target.crossed` in `frontend/src/features/intel/intel.css` | No |
| A quality tier | `.dec-band.below` and `.dec-band.high` in `frontend/src/features/intel/intel.css` | No |
| Error, severity, or a destructive action | `.login-error` in `frontend/src/shell/LoginScreen.css`; `.badge.neut.sev-critical` in `frontend/src/features/options/options.css`; `.dec-reason` in `frontend/src/features/intel/intel.css`; `.spc-mismatch` in `frontend/src/features/intel/specialists/specialists.css`; the degraded badge in `frontend/src/features/intel/specialists/PanelNow.tsx`; `.set-logout` in `frontend/src/shell/settings.css` | No |

## Resource 1: ui-skills

Sources: <https://www.ui-skills.com/mcp/docs>, <https://www.ui-skills.com/cli>,
<https://github.com/ibelick/ui-skills>.

Measured 2026-09-10:

- A registry of skill markdown, MIT licensed. It holds ibelick's seven skills plus skills by other
  authors (addyosmani, jakubkrehel, emilkowalski, UI/UX Pro Max).
- The MCP server exposes `list_skills` and `get_skill`. Its server card (v0.2.4) lists no auth and
  no version parameter, so content is fetched live and unpinned.
- The CLI is `npx ui-skills start | categories | list | get <slug>` and prints to stdout.
  `npm view ui-skills`: version 0.2.4, modified 2026-07-20, 15 runtime dependencies including
  astro, tailwindcss, react, motion and @astrojs/cloudflare.
- `baseline-ui` requires Tailwind, motion/react, tw-animate-css, clsx with tailwind-merge, and
  Base UI, React Aria, or Radix. `frontend/package.json` has none of them.
- `improve-ui`, `fixing-accessibility` and `fixing-motion-performance` assume no framework.
  `improve-ui` is built to refine a UI without changing its identity, so it suits a pass after a
  redesign rather than the redesign itself.
- The frontend already has 41 `aria-label` occurrences across 23 files.

Verdict: no MCP server, no CLI. Candidate addition 1.

## Resource 2: "Voltagent Inspired" DESIGN.md

Source: pasted by the operator. It comes from <https://github.com/VoltAgent/awesome-design-md>, a
collection of DESIGN.md files extracted from public websites. The format is Google's,
<https://github.com/google-labs-code/design.md> (Apache-2.0, `version: alpha`).

### What it is

- One instance of the DESIGN.md format: YAML front matter with `colors`, `typography`, `rounded`,
  `spacing` and `components`, where components reference tokens as `{group.token}`, then eight
  prose sections in a fixed order ending in Do's and Don'ts.
- Extracted from a marketing site. The `ex-*` block is generator output that still carries a
  `TO_FILL` instruction.
- The format ships a CLI, `npx @google/design.md`, with `lint` (structure, token references, WCAG
  AA contrast), `export --format json-tailwind | css-tailwind | dtcg`, `diff` and `spec`. It has
  no import, so it cannot read an existing `tokens.css`. Unknown keys and headings are preserved,
  not rejected.

### What does not transfer

- **The look.** A near-black canvas with one electric-green accent is one of the looks the
  `artifact-design` skill lists as an AI-generated default. In a trading UI it is worse than
  generic: a green brand accent collides with `--bull` (`#35A26C`), and a trader reads green as up.
- **The single-accent and dark-only rules.** This app carries five accent presets, semantic
  bull, bear and warn, four up/down modes, a custom scheme, and a light variant of each
  (`frontend/src/theme/tokens.css`).
- **The components.** Hero band, pricing tiers, cart drawer, footer.

The file also contradicts itself, which is what an unlinted extraction looks like:

- `eyebrow-mono` is set in Inter, while the Do's say uppercase moments are "not a separate mono".
- "Don't drop a soft drop-shadow on cards" sits beside `ex-modal-card` and `ex-toast`, both
  specified with shadows, and an elevation level 3 that is a heavy drop shadow.
- Elevation level 2 is named "Inset Glow" and its value, `0 0 15px`, is an outer glow.
- The prose describes 3 px card borders, and the schema has no border-width field to hold one.

### What transfers, measured against this frontend

1. **Named scales for type and radius.** Colour is tokenised here. Type size and radius are not.
   - `font-size`: 188 literal declarations outside the four UI-scale anchors in
     `frontend/src/theme/base.css`. They resolve to 17 distinct sizes from 6 px to 20 px at the
     16 px anchor. Six sizes are written in both units, for example `7.5px` and `0.46875rem`.
     Ten declarations are in `px`, while `frontend/src/theme/base.css:14-15` says every UI-chrome font size is in
     `rem` so that the UI-scale setting reaches it. Whether those ten are chrome was not checked.
   - The plan names five type roles in prose (`docs/frontend-v2-sprint-plan.md:333`: base 12 px,
     tables 11 px, chip 10.5 px, strip title 10 px, micro-labels 8.5 to 9 px), so the CSS carries
     more than three times as many sizes as the plan names.
   - `border-radius`: 87 literal declarations, 8 distinct values: `3px` x22, `2px` x22, `4px` x19,
     `1px` x8, `50%` x7, `5px` x5, `6px` x3, `999px` x1. The plan says radius is 5 px or less
     (`docs/frontend-v2-sprint-plan.md:334`), and four declarations exceed that. Whether they
     are deliberate was not checked.
   - Method: a PowerShell `Select-String` tally of `font-size:` and `border-radius:` values over
     `frontend/src/**/*.css`.
2. **Component recipes that name tokens, never values.** The CSS already does this for colour.
   Raw hex outside `tokens.css` is four swatches in `frontend/src/components/KitchenSink.css`, a
   dev page, and three issue numbers in comments. The TypeScript is not clean:
   `frontend/src/lib/colors.ts:51-62` holds a second copy of the dark palette as `readToken`
   fallbacks.
3. **Do's and Don'ts as explicit negative rules.** Ours exist but are scattered: plan §3.2 ("color
   reserved for semantics"), comments in `tokens.css` (bluered is not an accessibility mode, CB
   outranks every palette), and operator rulings. The wording of a consolidated list is design
   doctrine, so it comes back to the operator.
4. **Checks that run on the design file itself.** The Google linter is tied to Tailwind and has
   no import, so it does not fit as it stands. The idea does: the `tokens.css` palette is already
   validator-passed (OKLCH band, CVD, contrast), according to its header.

### The hazard any DESIGN.md here has to avoid

The palette is already written by hand in three places: `docs/frontend-v2-sprint-plan.md` §3.1,
`frontend/src/theme/tokens.css`, and the fallbacks in `frontend/src/lib/colors.ts`. A DESIGN.md
carrying hex values in its front matter would be a fourth. That is the defect `tasks/lessons.md`
records on 2026-08-26 for the Dockerfile path list: transcribing is the defect, whichever copy
happens to be wrong. So a DESIGN.md here is either generated from `tokens.css` by a script that
fails on drift, or it names tokens and roles without carrying values.

## Resource 3: a post listing five UI sources

Source: <https://x.com/EXM7777/status/2092250905655812121>, read through
<https://api.fxtwitter.com/EXM7777/status/2092250905655812121> because x.com answers a fetch with
HTTP 402. The post's method: collect components other people built, give the agent the link, and
let it fetch the code and fit it into your own frontend foundation.

Measured 2026-09-10:

| Source | What it is | Stack it assumes | Licence |
| --- | --- | --- | --- |
| <https://www.beautifului.dev/> | 21+ primitives for AI agent interfaces: thinking states, streaming text, tool chips, approvals | Not stated on the home page, and `/llms.txt` returns 404 | MIT, per its footer |
| <https://beui.dev/> | 116+ animated components and blocks | React 19, Tailwind 4, Motion, installed through the shadcn registry | MIT, plus a paid Pro tier |
| <https://www.rareui.com/> | 19+ decorative animated components (a fluid orb, gravity letters) | Its `package.json` on GitHub: Next 16, React 19.2, Tailwind 4, `motion` 12, Radix Slot | MIT (`swamimalode07/rare-ui`) |
| <https://transitions.dev/> | 32 CSS transitions and a motion-token scale, shipped as agent skills | Plain CSS under `t-*` selectors, no framework, and a `prefers-reduced-motion` guard in every snippet, per [its skill file](https://github.com/Jakubantalik/transitions.dev/blob/HEAD/skills/transitions-dev/SKILL.md) | No licence file. Its terms allow use in commercial projects and forbid republishing the collection or a substantial part of it |
| <https://ui.shadcn.com/> | The registry the two animated libraries install through | Tailwind, with oklch theme variables named by role (`--background`, `--card` with `--card-foreground`, `--muted`, `--border`, `--ring`, `--chart-1` to `--chart-5`, and a `--radius` scale) | Not stated on the pages read |

Our side:

- The frontend is plain CSS with no Tailwind and no animation library (`frontend/package.json`), so
  nothing from beUI, Rare UI, or shadcn drops in. Each piece would be ported by hand.
- Motion is deliberately small. `@keyframes`, `animation:`, `transition:` and
  `prefers-reduced-motion` match 14 lines across 4 CSS files. The sprint plan allows a LIVE pulse
  dot that honours reduced motion and one-shot highlights (a 1 s cell fade, a 1.2 s ring), and rules
  out animation on the price tiles and the status dot (`docs/frontend-v2-sprint-plan.md:273`,
  `:339`, `:500`, `:503`, `:550`).

What does not transfer:

- **The drop-in method as written.** It works when your stack matches the source's. Matching it
  here means moving 25 CSS files and the token system onto Tailwind 4, Motion and shadcn, to import
  components whose showpiece motion the plan rules out on a trading screen. Row 8.
- **The decorative components,** such as tilt cards, orbs, and dynamic islands.

What transfers:

1. **A motion scale beside the type and radius scales.** transitions.dev names durations by usage,
   such as `--duration-quick` at 150 ms for a modal close and `--duration-slow` at 400 ms for a panel
   open, and maps an existing value to a token by what the motion does rather than by the nearest
   number. Folded into row 2.
2. **A read-only motion review.** transitions.dev's [`transitions-polish` skill](https://github.com/Jakubantalik/transitions.dev/blob/HEAD/skills/transitions-polish/SKILL.md) (142 lines) checks existing
   motion against that scale. With 14 matching lines there is little to review today. Row 7, and
   under the terms any copy stays in user scope, never in a tracked repo.
3. **Every surface token paired with its text token,** as shadcn pairs `--card` with
   `--card-foreground`. Our tokens are already named by role, so this is a rule for row 3's
   contract, not a rename.
4. **An index of components that an agent can read,** like shadcn's registry JSON and beUI's
   `/llms.txt`. Ours would list our own shared components and the tokens each one uses. Folded into
   row 3.
5. **Visual reference.** Beautiful UI's thinking and streaming states are relevant to Tower's AI
   brief surfaces as something to look at, not code to import.

## Candidate additions (applied once, at the end)

| # | From | Addition | Kind | Decided by | Recommendation |
| --- | --- | --- | --- | --- | --- |
| 1 | R1 | Copy `improve-ui`, `fixing-accessibility` and `fixing-motion-performance` into `~/.claude/skills/`, pinned to a commit | Tooling | Operator | Take the first two. Skip `fixing-motion-performance` while motion stays this small |
| 2 | R2, R3 | Type-role, radius and motion tokens in `tokens.css`, with the CSS moved onto them | Frontend code | Operator sets the values; the migration is a coding call | Take. It needs a scale first, and plan §3.2's five type roles are the ready starting point |
| 3 | R2, R3 | An agent-facing design contract in the DESIGN.md shape: token roles, paired text tokens, a component index with recipes, linked from `AGENTS.md`. It names tokens and carries no values | Doc | Operator | Take. Carrying no values removes the transcription hazard, so no generator script is needed |
| 4 | R2 | A trading-specific Do's and Don'ts list, for example green and red mean direction and nothing else, inside row 3's document | Doc | Operator, on wording | Take |
| 5 | R2, R3 | A pre-commit gate refusing raw colour literals and off-scale `font-size`, `border-radius` or duration values in added CSS lines, forward-only like `scripts/comment_budget.py` | Script plus hook | Coding call | Take, after row 2 |
| 6 | R2 | Remove the palette copy in `frontend/src/lib/colors.ts` fallbacks, or derive it | Frontend code | Coding call | Take, after checking what the fallbacks serve (tests, first paint) |
| 7 | R3 | Copy transitions.dev's `transitions-polish` skill into `~/.claude/skills/`, pinned, user scope only | Tooling | Operator | Skip for now. Revisit if the redesign adds motion |
| 8 | R3 | Adopt Tailwind 4, Motion and shadcn so these libraries drop in | Frontend stack | Operator | Do not take. Use the sites as reference and port a piece to plain CSS on our tokens when a design calls for it |

Order if taken: rows 1 and 7 (tooling), then 6, then 2, then 3 with 4, then 5. Rows 2, 5, and 6
touch `frontend/src` or its hook, so the peer hold under OPEN is checked first. Frontend changes
reach users only through `scripts/deploy.ps1`.
