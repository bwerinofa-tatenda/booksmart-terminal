# Resource review for our workflows and systems, 2026-09-10

## STATUS

- **STATUS:** IN PROGRESS. The operator sends resources one at a time. Each is analysed here.
  Nothing is applied yet.
- **LAST UPDATED:** 2026-09-10 (session 2d38f8b0).
- **DONE:**
  - Resource 1, ui-skills (MCP server and CLI), analysed. Recorded in this file's first commit.
  - Resource 2, the "Voltagent Inspired" DESIGN.md, analysed. Recorded in this file's first commit.
- **NEXT:** resource 3, the last one. The operator described it as a list whose entries link to
  further resources, but the message carried no link or text, so get that first. Then triage the
  entries by title and description, deep-read only the ones that fit this stack and workflow, and
  add a section below as each is read. After resource 3, walk the candidate additions table with
  the operator and apply the rows they take in one pass, one commit per row.
- **DECIDED:**
  - The operator said on 2026-09-10 that resource 3 is the last, so the list closes after it, and
    asked for a token-efficient approach because it may be long.
  - Operator ruling 2026-09-10: every resource is reviewed first, and all additions are made
    **once, at the end**. Nothing is copied, installed, or edited before then. The ui-skills copy
    recommended in resource 1 is on hold under this ruling. Register entry in
    `tasks/operator-rulings.md`.
  - The ui-skills MCP server and CLI are not recommended (resource 1).
- **OPEN:**
  - Which candidate additions to take. That is the operator's call, made at the end.
  - Before applying anything under `frontend/src`, confirm that no peer session still has a hold
    on that tree. The `bias-ledger-accumulator` session asked for one, and no closure was seen by
    this session.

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

## Candidate additions (applied once, at the end)

| # | From | Addition | Kind | Decided by |
| --- | --- | --- | --- | --- |
| 1 | R1 | Copy `improve-ui`, `fixing-accessibility` and `fixing-motion-performance` into `~/.claude/skills/`, pinned to a commit | Tooling | Operator |
| 2 | R2 | Type-role and radius tokens in `tokens.css`, with the CSS moved onto them. Best folded into the redesign, which sets the scale anyway | Frontend code | Operator sets the scale values; the migration is a coding call |
| 3 | R2 | An agent-facing design contract in the DESIGN.md shape (token roles, component recipes, Do's and Don'ts), generated from `tokens.css` and linked from `AGENTS.md` | Doc plus script | Operator |
| 4 | R2 | A trading-specific Do's and Don'ts list, for example green and red mean direction and nothing else | Doc | Operator, on wording |
| 5 | R2 | A pre-commit gate refusing raw colour literals and off-scale `font-size` or `border-radius` values in added CSS lines, forward-only like `scripts/comment_budget.py` | Script plus hook | Coding call, after row 2 |
| 6 | R2 | Remove the palette copy in `frontend/src/lib/colors.ts` fallbacks, or derive it | Frontend code | Coding call |
