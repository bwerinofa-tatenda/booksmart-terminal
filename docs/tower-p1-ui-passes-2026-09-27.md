# Tower P1 UI passes

- **Date:** 2026-09-27
- **Commit:** `790c68bed25305b54c21602044d562db1eefd014` (`790c68be`, branch `tower/integration`, worktree
  `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower`). The worktree was clean under
  `frontend/apps/tower/` at that commit, so every `file:line` below resolves with
  `git show 790c68be:<path>`.
- **Required by:** `tasks/tower-design-2026-09-11.md` TD10 (line 377): the `improve-ui` and
  `fixing-accessibility` passes run after P1, and their fixes go to the implementer as one batched
  brief.
- **Surface:** `frontend/apps/tower/`, meaning the shell (rail, top bar, product switch), CASE
  (`/tower/:product/case`) and SPECS (`/tower/:product/specialists`) with their tabs.
- **Read-only.** No product file was changed and nothing was committed. Paths below are relative to
  the worktree's `frontend/` unless they start with `docs/` or `tasks/`.

**Evidence.** Rendered evidence is the four PNGs in `frontend/.artifacts/` from
`scripts/headless-tower.mjs` (mock mode). Accessible names, roles, focus geometry and the focus-ring
screenshots were **measured** with two throwaway Playwright probes run against Tower's Vite dev
server in mock mode (ports 5237 and 5238, same launch as `headless-tower.mjs:26-32`; no build, and
nothing written under `frontend/dist`). Contrast ratios are **mechanism**: WCAG 2 ratios computed
from the token hex values in `packages/kit/src/theme/tokens.css` (house palette, gold accent), with
CSS opacity composited over the card surface. They aren't pixel reads.

**Where the findings sit.** Most violations are in the byte-copied Intel modules (PD12,
`tasks/tower-plan.md:755`), so the terminal's `src/features/intel/` has the same ones, and P5
replaces these pages whole. Tower's own P1 code (`src/app/TowerShell.tsx`, `src/app/tower.css`)
carries a11y rows 4 and 7.

---

# Pass 1: improve-ui

## Design language
- Audited surface: Tower (`apps/tower`), the shell in `src/app/TowerShell.tsx` and `src/app/tower.css`
  (top bar, rail, product switch), the CASE page (`src/case/IntelPage.tsx`: `BriefsReader`,
  `SignalBoard`, `GatedAttempts`) and the SPECS page (`src/case/specialists/SpecialistsPage.tsx`:
  `PanelNow`, `FusionStrip`, `CycleTimeline`, `HealthTiles`), with the CASE | SPECS tabs
  (`src/case/specialists/IntelTabs.tsx`). Traced from the routes through the shell, both pages, the
  copied modules and the kit components they import down to `packages/kit/src/theme/tokens.css` and
  `base.css`. Rendered in `frontend/.artifacts/tower-{case,specs}-{dark,light}.png` at 1440x900.
- Design sources: `frontend/DESIGN.md` (covers the kit and both apps, TD10 line 373); the plan it
  restates, `docs/frontend-v2-sprint-plan.md` (D7 at `:103`, §3.2 at `:334-335`, the P12 SPECS spec
  at `:637-641`); `tasks/tower-plan.md` W83 (`:2189-2193`), W84 (`:2194-2200`), W85
  (`:2201-2205`), PD12 (`:755`), PD15 (`:763`), PD17 (`:768`), PD25 (`:787`);
  `tasks/tower-design-2026-09-11.md` TD10 (`:371-380`). `docs/tower-mockup.html` is not the contract
  for P1's page layout (caller's scope); W84 and PD15 take only the rail's and top bar's structure
  from it.
- Documented decisions: the active rail button renders exactly as plan D7 (DESIGN.md:268), and
  `tower.css:23` matches it; top bar 46px, rail 56px, grid gap 10px (plan §3.2; `tower.css:3,5,29`);
  the top bar carries the brand, the crumb `<desk> / <LABEL>`, one link per product and the
  connection word in ink when connected and `--warn` otherwise (W85); the rail groups pages by desk
  with a hairline, a spacer and a TERMINAL link (W84); colour, font size, radius, shadow and
  duration are tokens and spacing is `px` (W83, PD17, TD10 "No literal values"); CASE and SPECS are
  byte copies of Intel that P5 redesigns (PD12); the copied tab strip stays, relabelled CASE and
  SPECS and named `Page tabs` (PD25); colour is reserved for semantics, every control gets a
  focus-visible outline in `--accent`, numerals are mono with `tabular-nums` (DESIGN.md:261, 267,
  276); on SPECS the timeline's live-dot "returns to newest" and the RANGE picker pages older cycles
  (plan `:640`).
- Governing owners and consumers: `packages/kit/src/theme/tokens.css` and `base.css` (tokens, and
  the global focus ring at `base.css:29`) feed `tower.css`, `case/intel.css` and
  `case/specialists/specialists.css`. `TowerShell.tsx` and `tower.css` own the frame. The kit
  `SummaryStrip` owns CASE's strip (`IntelPage.tsx:88`); SPECS uses a hand-rolled `.strip`
  (`SpecialistsPage.tsx:45-52`), the same shape the terminal's range and detail pages use (for
  example `src/features/flow/detail/SviDetail.tsx:134`). `SpecialistsPage.tsx` owns the LIVE or
  RANGE context (`:29`, `:33`) and the selected cycle (`:38-39`); `CycleTimeline.tsx` owns the
  timeline badge (`:186-197`). The kit `ModuleCard`, `Badge`, `Chip`, `EmptyState`, `RangePicker`
  and `Seg` render inside the modules.
- Explicit exceptions: DESIGN.md "Known departures" (`:278-295`) lists the kit's off-scale font
  sizes (the `Badge` text, the `SummaryStrip` LIVE label, text in `EmptyState`) and the `EmptyState`
  radius. Both reach this surface through the kit.

## Findings
| # | Problem | Evidence | Proposed change | Scope | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | On SPECS in RANGE mode, the cycle timeline's badge shows a green `LIVE` while the page is showing a historical window. | **Contract:** a direct contradiction inside one task. In `tower-specs-light.png` (and `-dark`), taken after `headless-tower.mjs:171-174` applies the 2026-05-01 to 2026-05-31 range, the strip's `RangePicker` shows the dates with LIVE unpressed while the CYCLE TIMELINE header shows `● LIVE` in `--bull`. **Runtime:** `SpecialistsPage.tsx:39` sets `isLive = selectedCycle === null`, which ignores `isRange` (`:33`), and passes it at `:76`; `CycleTimeline.tsx:189` then adds `.on` (`specialists.css:55-56`, `--bull`) and `:195` prints `LIVE`. **Consequence:** a May 2026 window is labelled live, in the colour the product uses for live. | When `ctx.mode === 'RANGE'`, render the badge in its idle presentation (no `.on`) with the word `NEWEST`, the name that the control's own `title` (`CycleTimeline.tsx:190`, "live (newest)") and `aria-label` (`:191`) already give this state. | SPECS page, `CycleTimeline` badge. Inherited unchanged from the terminal's `features/intel/specialists/` (PD12). | Medium |

## Improve first
Finding 1. It is the only candidate that survived vetting, it sits on the page's own time control,
and the wrong word appears exactly when the trader is reading history, which is when "live" misleads
most. The fix is local to one badge and reuses the control's existing idle style and wording.

### Vetting notes (outside the skill's format)
Candidates rejected, so they aren't raised again:
- CASE | SPECS tabs repeating the rail: deliberate (PD25).
- Rail and product-switch active states: `tower.css:23` is plan D7 exactly; `tower.css:12` matches
  the terminal's `.prod[aria-pressed="true"]` (`src/shell/shell.css:23-24`).
- SPECS strip without `SummaryStrip`'s market dot: the hand-rolled strip is the terminal's
  established shape for its detail pages (six use it, five of them with a `RangePicker` in it), and
  adding the market LIVE beside the range picker's LIVE would create the contradiction finding 1
  removes.
- Crumb label in `--ink-low` where the mockup emphasises the current page: PD15 takes the mockup's
  structure, not its colours, so no binding rule.
- Signal board's range picker wrapping APPLY to a second row at span 5: inherited layout, no binding
  rule; P5 redesigns the page.
- Literal values under TD10: a grep of Tower's CSS and TSX finds no hex, `rgb()`, literal font size
  or literal radius; the `50%` circles are allowed by DESIGN.md's Shapes section.

---

# Pass 2: fixing-accessibility

Severity is the skill's priority table: 1 accessible names and 2 keyboard access (critical), 4
semantics (high), 6 announcements (medium-high), 7 contrast and states (medium), 8 media and motion
(low-medium). Origin: **new** is code P1 wrote (`7421f2fb`); **copy** is a byte copy of Intel
(PD12). All rows are under `apps/tower/src/`.

| # | Severity | file:line | Snippet | Why it matters | Minimal fix | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 critical | `case/GatedAttempts.tsx:81-89` | `` <button type="button" className="mbtn" title={expanded ? 'Collapse' : 'Expand'} aria-expanded={expanded} ...> `` with only a `Minus` or `Plus` icon | An icon-only button named by `title` alone, and the name has no object. Measured: `button "Expand"`. | `aria-label={expanded ? 'Collapse blocked attempts' : 'Expand blocked attempts'}` | copy |
| 2 | 1 critical | `case/specialists/CycleTimeline.tsx:191`, visible text at `:195` | `aria-label="Return to newest cycle"` over `{isLive ? 'LIVE' : 'RETURN'}` | In the LIVE state the name doesn't contain the visible word (WCAG 2.5.3), so a speech-input user saying "LIVE" can't reach it. Measured: `button "Return to newest cycle": LIVE`. | `aria-label={isLive ? 'Live, newest cycle' : 'Return to newest cycle'}`; if improve-ui finding 1 lands, use its word in RANGE mode. | copy |
| 3 | 2 critical | `case/specialists/specialists.css:65` | `.spc-tl-cols { display: flex; gap: 2px; overflow-x: auto; padding: 1px; }` | `overflow-x: auto` makes `overflow-y` compute to `auto`, and the 1px padding sits inside the ring's 2px offset, so the top and bottom of every timeline column's focus ring are cut off. Measured: computed `overflowY: auto`, column top 1px below the clip edge; the screenshot shows only the two side bars. Lesser sibling: `case/intel.css:12` `.br-list` has no left padding, so a focused brief item loses the left side of its ring (measured: item left = clip left = 85px). | `padding: 4px;` (2px offset plus the 1.5px ring). For `.br-list`, add `padding-left: 4px;`. | copy |
| 4 | 4 high | `case/BriefsReader.tsx:72` and `app/TowerShell.tsx:25` | `<h4>{s.title}</h4>`; the crumb is `<span className="tw-crumb">` | The page's only headings are level 4, so heading navigation starts three levels deep. Measured on CASE: five `H4`, no `h1` to `h3`. | Render the crumb as `<h1 className="tw-crumb">` (add `margin:0` to `tower.css:7`), and change the brief section to `<h2>`, retargeting `case/intel.css:24` `.br-section h4` to `.br-section h2`. | copy, new |
| 5 | 4 high | `case/BriefsReader.tsx:30-34` | `` <button type="button" className={`br-item${selected ? ' sel' : ''}`} onClick={() => onSelect(brief.id)}> `` | The selected brief is marked by background colour only; assistive technology hears 50 buttons with no state. Measured: no pressed or current state in the tree. | Add `aria-pressed={selected}`, the pattern `CycleTimeline.tsx:229` and the kit `Seg` already use. | copy |
| 6 | 4 high | `case/BriefsReader.tsx:103`, `case/GatedAttempts.tsx:113` | `<div className="br-list">`, `<div className="gat-list">` | Both are lists of items rendered as `div`s, so the item count and position aren't announced. | `<ul className="br-list">` with each `BriefListItem` in an `<li>`, and `list-style: none; margin: 0;` on `.br-list`; the same for `.gat-list`. | copy |
| 7 | 6 medium-high | `app/TowerShell.tsx:39` | `` <span className={`tw-conn${state === 'connected' ? '' : ' warn'}`}>{state.toUpperCase()}</span> `` | A drop to RECONNECTING or DISCONNECTED changes only the word and its colour; nothing announces it. Measured: no `role`, no `aria-live`. | Add `role="status"` to the span. | **new** |
| 8 | 6 medium-high | `case/GatedAttempts.tsx:36`, `:85`; `case/SignalBoard.tsx:258`, `:288` | `aria-expanded={showDecision}` (and the same on the other three) | The skill requires `aria-controls` with `aria-expanded`; none of the four names the region it opens. | `const panelId = useId();` then `aria-controls={panelId}` on the button and `id={panelId}` on the element it reveals (the `DecisionPanel` wrapper, `p.sig-reason`, the `.body` div, the row's panel). | copy |
| 9 | 7 medium | `case/specialists/specialists.css:21`, applied at `PanelNow.tsx:71`, `:114`, `:127` | `.spc-is-degraded { opacity: 0.55; }` | The fade takes the text with the card: `--ink-mid` drops to 2.97:1 (dark) and 2.46:1 (light), `--ink-low` to 1.75 and 1.66, and even `--ink` to 3.82 in light. | Remove the `opacity` and dim the surface instead, for example `background: var(--bg1); border-style: dashed;`. Plan P12 asks for a dimmed card (`docs/frontend-v2-sprint-plan.md:638`), so the exact dimming is the operator's design call; the fix only requires that the text keep its contrast. The DEGRADED badge already names the state in words. | copy |
| 10 | 7 medium | `case/specialists/specialists.css:63`; `case/intel.css:113` | `.spc-tl-note { margin-left: 4px; opacity: 0.6; }`; `.dec-gate-skip { color: var(--ink-low); opacity: 0.7; }` | Opacity on top of `--ink-low`: the "not built" note falls to 1.91:1 (dark) and 1.71:1 (light), a SKIP gate chip to 2.16 and 1.90. | Remove `opacity` from both rules; the text stays on `--ink-low`, its tier. | copy |
| 11 | 7 medium | `case/specialists/CycleTimeline.tsx:228`, cells at `:136` | `` aria-label={`Cycle ${fmtTs(cycle.generatedAt)}`} ``; `<span className={cls} style={{ opacity: cell.opacity }} title={cell.title} />` | Each cell's bias is colour only, and the column's `aria-label` replaces its content, so assistive technology gets a time and nothing else. Measured: `button "Cycle 23:26:40"`. That loses the FUSION against DIRECTIVE disagreement the view exists to show (plan `:640`). Sighted colour-blind users have the CB-safe palette; this row is about assistive technology. | Build the label from the rows: `` aria-label={`Cycle ${fmtTs(cycle.generatedAt)}: ${[...ROWS, ...fusionRows].map((r) => `${r.label} ${cellWord(r.cell(cycle))}`).join(', ')}`} ``, with a small `cellWord(cell)` returning `no data`, `not built`, `long`, `short` or `neutral`, plus `degraded` and `mismatch` from `degraded` and `mark`. | copy |
| 12 | 7 medium | `case/specialists/HealthTiles.tsx:46` | `<b className={hot ? 'dn' : undefined}>{pctText(r.degradePct)}</b>` | The 25% degrade threshold is shown by red alone. | Add a word: `{pctText(r.degradePct)}{hot ? ' HIGH' : ''}`. | copy |
| 13 | 7 medium | `case/specialists/FusionStrip.tsx:37-43` | `<span className="spc-align-lbl num dn">{s.toFixed(1)}</span>` ... `<span className="spc-align-lbl num up">{l.toFixed(1)}</span>` | Which number is short and which is long is told by colour and position only; the `title` that names them isn't reliably exposed. | On `.spc-align`: `` role="img" aria-label={`long ${l.toFixed(1)}, short ${s.toFixed(1)}`} ``, following `ConvictionMeter` (`case/SignalBoard.tsx:39-51`). | copy |
| 14 | 8 low-medium | `case/SignalBoard.tsx:223` | `{t.hit && <Check size={12} strokeWidth={2.4} className="sig-ok" />}` | lucide adds `aria-hidden="true"` to an icon with no aria prop (`node_modules/lucide-react/dist/esm/Icon.mjs:36`), so a hit target reads the same as an open one. Measured: every `.sig-ok` carries `aria-hidden="true"`, and the first card's targets read `T1 2646.9 T2 2647.9 T3 2648.9`. Of the rows at this severity, this is the one that loses trading state. | `<Check size={12} strokeWidth={2.4} className="sig-ok" role="img" aria-label="hit" />`; any `aria-*` or `role` prop stops lucide adding `aria-hidden` (`hasA11yProp.mjs:8-14`). | copy |
| 15 | 8 low-medium | `case/specialists/FusionStrip.tsx:22` | `` <span className="spc-pips" title={`${n} / ${PIP_COUNT} dimensions aligned`}> `` | A graphic with no text alternative; the count lives in `title` only. Measured: no `role`, no label, empty text. | Add `` role="img" aria-label={`${n} of ${PIP_COUNT} dimensions aligned`} ``, as `ConvictionMeter` does. | copy |
| 16 | 8 low-medium | `case/PlacementSection.tsx:68-74` | `<span className={...} style={{ left: ... }} title={tickTitle(tick, decimals)}>{crossed ? '✓' : ''}</span>` | Each tick is a `title`-only mark; a crossed target reads as a bare "check mark" with no subject. | Add `role="img" aria-label={tickTitle(tick, decimals)}` to the tick span. | copy |

### Kit, pre-existing
- `packages/kit/src/components/ModuleCard.tsx:41-51`: the collapse button is icon-only and named by `title` alone, so every module on both pages offers an identical "Collapse" (kit, pre-existing).
- `packages/kit/src/components/EmptyState.tsx:18`: the title is an `<h3>`, a skipped level on a page with no `h1` or `h2` (kit, pre-existing).
- `packages/kit/src/components/SummaryStrip.tsx:80`: the strip title is a `<span>`, so the page's own name is not a heading (kit, pre-existing).
- `packages/kit/src/theme/tokens.css:20`, `:33`: `--ink-low` is below 4.5:1 on every surface in both themes (dark 2.83 to 3.33, light 2.30 to 2.70); Tower's crumb (`tower.css:7`) and rail labels (`tower.css:20-21`) use it as DESIGN.md assigns it, and DESIGN.md:269 forbids changing the palette (kit, pre-existing).
- `packages/kit/src/theme/tokens.css:34`: the light accent is 4.27:1 on `--bg1`, under 4.5:1 for the active product link (`tower.css:12`, the terminal's own choice at `src/shell/shell.css:24`) (kit, pre-existing).

### Checked and passing
The rail and product links have text names with decorative icons hidden (`TowerShell.tsx:54`,
`:66`); the rail, product switch and tabs are labelled `nav` landmarks with `aria-current="page"`
(`NavLink`, `IntelTabs.tsx:16`, `:23`); `main` is present (`TowerShell.tsx:71`); `index.html` sets
`lang="en"`; the page fade runs only under `prefers-reduced-motion: no-preference`
(`tower.css:27`); the connection word in `--warn` is 6.00:1 (dark) and 4.55:1 (light) on `--bg1`;
the active rail button is 6.61:1 and 5.29:1; the signal board's column groups, bias toggle and
conviction meter carry roles and names (`SignalBoard.tsx:39-51`, `:326`, `:388-397`); the
`RangePicker` inputs are labelled and `Seg` sets `aria-pressed` with a group label.
