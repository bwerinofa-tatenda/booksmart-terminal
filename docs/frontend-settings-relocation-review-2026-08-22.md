# Frontend settings-relocation review (07ff1fc1 red, c69ec170 green)

```
STATUS: complete
LAST UPDATED: report finished - verdict, 4 findings, 1 open question, cull 19 -> 4 / 14 / 1
CHECKED: see "What came back clean" - every scope item 1-7 covered
CONFIRMED: 4 minor findings below (F1-F4)
OUTSTANDING: nothing planned. One open question (toolbar width) that needs a browser to settle.
```

**Verdict: APPROVE.** All four operator asks are implemented as stated, red-before-green
integrity holds and is verifiable from git, and every mechanical gate is green. The four
findings are guard-quality gaps, not defects: nothing here is wrong today. Not an
escalation case - this touches no irreversible operation and no live trading or
emission path, and is one phase rather than a whole plan.

**Cull: 19 raw candidates -> 4 verified, 14 refuted, 1 open question.**

Citations resolve against `c69ec170`. `git diff c69ec170 -- <the nine files>` is empty, so
the working copy is byte-identical to the reviewed revision and the line numbers below
also open correctly in the tree.

---

## Findings

### F1 [minor] - `frontend/src/shell/TopBar.tsx:91-108`: the gear is the only ask with no test and no red commit

07ff1fc1's message names four pins and the gear is not among them; `tasks/todo.md` step 1
likewise lists only four test edits, so this was planned rather than dropped silently.
There is no `TopBar.test.tsx` anywhere in the tree, so nothing asserts that the settings
button renders a gear, keeps `aria-label="Settings"`, or keeps `aria-hidden` on the svg.

AGENTS.md exempts "changes with no behaviour to pin - copy, colour, pure layout" from
red-before-green, and a glyph swap plausibly is that. Worth naming anyway, because the
exemption was applied inconsistently inside one commit pair: the *colour* change to
drawings, which the same clause names explicitly, WAS pinned red-first.

**Failure scenario.** A later edit drops `aria-label="Settings"` from TopBar.tsx:70 on the
reasoning that the svg now carries its own markup, and the settings button becomes
unnameable to a screen reader with the full 1602-test suite green.

**Suggested fix.** A three-line `TopBar.test.tsx`:
`getByRole('button', { name: 'Settings' })`, and assert its child `svg` has
`aria-hidden="true"`. That pins the accessibility contract without pinning the glyph.

I verified the glyph the only way available instead, and it is sound - see "gear geometry"
under What came back clean.

### F2 [minor] - `frontend/src/features/chart/overlays/drawings.ts:142-151`: the dashed preview's colour is unpinned

`x.strokeStyle = dc.colors.ink` is set once at `:134`, before the committed-stroke loop,
and the preview block at `:142-151` deliberately inherits it. Correct today. But the
existing preview test, `drawings.test.ts:290-297`, asserts `spy.segments` length,
`spy.dashes` and `hitTest` - and nothing about colour. The two new colour assertions
(`:394`, `:408-409`) both use fixtures with a committed drawing present, so neither
exercises the preview-only path.

**Failure scenario, and it is a likely next feature rather than a contrived mutation.**
Per-drawing colour lands, and `x.strokeStyle = ...` moves from `:134` into the
`for (const s of segs)` loop at `:135`. A preview-only draw (`drawings: []`,
`preview` set - exactly the `:292` fixture) then never assigns `strokeStyle` at all and
strokes with the canvas default `#000`, invisible on a dark chart. `:394` still passes,
because its fixture has an hline in `drawings`. Green suite, invisible in-flight drawing.

**Suggested fix.** One line inside the existing `:290` test:
`expect(spy.ctx.strokeStyle).toBe('#eee');`

### F3 [minor] - `ChartToolbar.tsx:103` and `SettingsPopover.tsx:78`: both new tests pin the write path only, never the read

`ChartToolbar.test.tsx:16-18` clicks the pan option and asserts the store; it never asserts
which option renders pressed. `SettingsPopover.test.tsx:123-126` is the same shape for
`chtext`. Verified there is no other cover for either read path:

- `grep -rn "aria-pressed" src --include=*.test.tsx` returns three files only -
  `Seg.test.tsx`, `ChartDrawTools.test.tsx`, `ProductSwitcher.test.tsx`. Neither the wheel
  seg nor any chart-text seg is among them.
- `SettingsPage.test.tsx` never mentions `chtext`, even though `SettingsPage.tsx:239-242`
  carries the same control, so the page does not cover it either.
- `grep -rn "toMatchSnapshot\|toMatchInlineSnapshot" src` returns **nothing** - there are no
  snapshot tests in this suite to catch it incidentally.

So a `value=` mutation on either line is unkillable by construction, not merely unkilled.

**Honest caveat, stated because it materially reduces the severity.** `tsc` covers most of
this hole. `WheelMode`, `CursorMode` and `ChartType` are disjoint string unions, so the
realistic copy-paste failure this file now invites - four near-identical six-line `<Seg>`
blocks at `:77`, `:84`, `:91`, `:99` differing by two tokens - is a type error, and
`npx tsc -b` exits 0. The residual hole is a *same-type* substitution that type-checks:
`value={'zoom'}` or `value={CHART_DEFAULTS.wheel}`, the latter being a plausible wrong
"fix" if somebody hits an `undefined` during a persisted-slice hydration.

**Failure scenario.** Someone applies that constant, the toolbar stops reflecting the
stored mode while continuing to write it, `chart.wheel` still drives
`ChartPage.tsx:63-64 -> setWheelMode`, so the wheel behaves one way and the control shows
another. No test fails.

**Suggested fix.** One assertion per test, before the click:
`expect(screen.getByTitle('Scroll wheel zooms')).toHaveAttribute('aria-pressed', 'true')`
in ChartToolbar.test.tsx, and the `getByText('M')` equivalent in SettingsPopover.test.tsx.

### F4 [minor] - `OverlayPopover.test.tsx:32-33`: the absence pins are text-based, so a heading-less re-add slips through

`queryByText('CHART TEXT')` and `queryByText('SCROLL WHEEL')` match the removed `<h4>`
headings and nothing else. The positive control in the same test is fine - the seven
master labels at `:19-29` mean a render failure cannot make these pass vacuously - but the
assertion is on the heading, not on the control.

**Failure scenario, and this repo's own hazard makes it concrete.** AGENTS.md and the
project memory record two to three concurrent sessions on one working tree, no branches,
and no conflict that ever warns you. Another session reinstates the wheel seg inside an
OverlayPopover row (no `<h4>`, which is what a row-shaped re-add looks like). Then
`:32-33` pass, `ChartToolbar.test.tsx` passes, and the user gets two live controls writing
the same `chartSettings.wheel` slice from two surfaces.

**Suggested fix.** Assert on what the moved control actually carries into its new home,
which survives any re-shaping:
```
expect(screen.queryByRole('group', { name: 'Chart text size' })).toBeNull();
expect(screen.queryByRole('group', { name: 'Scroll wheel mode' })).toBeNull();
```
Role queries work in this file - `:46` already uses `getByRole('button', ...)`, because
OverlayPopover renders bare here rather than through the a11y-hidden Popover portal that
forces `getByText` in SettingsPopover.test.tsx.

---

## Open question

**#chartbar has no wrap and no shrink guards, and just gained a fifth control.**
`chart.css:15-22` is `display:flex; gap:14px` with no `flex-wrap`; `.tf` (`:23`) sets no
`flex-shrink:0`, `.seg button` (`Seg.css:16`) is `white-space:nowrap`, and no app-level
`min-width` exists (`grep -rn "min-width"` over the shell/app CSS returns only `.prod` and
`.hedging`). The bar now carries TF(6) + TYPE(2) + CURSOR(2) + DrawTools(~5) + WHEEL(2) +
the five-cell OHLC readout + the OVERLAYS chip, so the wheel seg adds roughly 60-75px of
irreducible width. I estimate the content minimum in the neighbourhood of 1150px, which is
comfortable at 1920 and tight at 1366.

I could not settle this: jsdom does no layout, and measuring it needs a browser, which is
outside what I can run read-only. Flagging rather than asserting. If it does bite, the
failure mode is the OHLC readout squeezing or overflowing rather than the bar wrapping.

---

## What came back clean

### Scope item 1 - the four asks, exactly

| Ask | Implementation | Verified |
| --- | --- | --- |
| text size out of overlay into main settings | `SettingsPopover.tsx:75-87`, removed at `OverlayPopover.tsx` (was `:156`) | yes |
| pan/zoom scroll out of overlay into chart toolbar | `ChartToolbar.tsx:99-105`, removed (was `OverlayPopover.tsx:159`) | yes |
| main settings icon -> gear | `TopBar.tsx:75`, `GearIcon` at `:91-108` | yes |
| drawing line light-on-dark / dark-on-light | `drawings.ts:134`, `:159` via `dc.colors.ink` | yes |

Nothing extra. The green commit's five source files are exactly `tasks/todo.md` step 2, and
the plan's "Out of scope: SettingsPage duplicates, per-row overlay gears, KitchenSink,
stores, settingsSync" is honoured in full - `SettingsPage.tsx:239` still carries its own
CHART TEXT control untouched (and the popover duplicating the page is the pre-existing
pattern there, matching theme, accent and up/down), `OverlayPopover.tsx:132` keeps its
lucide `Settings2` row gears, and no store or `settingsSync` file is in either commit.

The ratified decisions were implemented as stated: custom inline SVG gear rather than a
lucide glyph; icon-only wheel seg with `ZoomIn`/`MoveHorizontal` (`ChartToolbar.tsx:41-44`);
`dc.colors.ink` rather than the `#f0f0f5` hex the operator offered as an example.

### Scope item 2 - red-before-green integrity

07ff1fc1 touches four test files and `tasks/todo.md`, and no source. The red state is
verifiable from history rather than taken on trust - at 07ff1fc1 the source still had:

| Assertion | Pre-image at 07ff1fc1 | Red? |
| --- | --- | --- |
| `queryByText('CHART TEXT')).toBeNull()` | `OverlayPopover.tsx:156` renders that `<h4>` | yes |
| `queryByText('SCROLL WHEEL')).toBeNull()` | `OverlayPopover.tsx:159` renders that `<h4>` | yes |
| `getByText('CHART TEXT')` in SettingsPopover | 0 occurrences in that file | yes |
| `getByRole('group', {name:'Scroll wheel mode'})` | 0 occurrences in ChartToolbar.tsx | yes |
| `strokeStyle).toBe('#eee')` | `drawings.ts:132` is `colors.acc` -> `'#0ff'` | yes |
| `fillStyle).toBe('#eee')` | `drawings.ts:157` is `colors.acc` | yes |

Six of the new assertions do not hold against that tree, spread across five tests - and
since a test aborts at its first failure that is five failing tests, matching the plan's
recorded "5 failures". Two
unrelated commits (`6f2dd83a`, `4d8af3bc`) sit between red and green, which is inherent to
the ruled red-first process rather than a defect.

The tests are written against the requirement, not the implementation: each names a target
placement or colour that did not exist when it was written, which is the property
`pin-the-defect` is after.

### Scope item 3 - guard quality

Beyond F2/F3/F4 above, the surviving guards are load-bearing:

- `drawings.test.ts:408-409` is the strongest of the set. `spyCtx` (`:45-77`) makes `save`
  and `restore` no-ops and holds `strokeStyle`/`fillStyle` as plain properties, so the
  assertions read final state. Deleting the whole handle block leaves `strokeStyle` at
  `'#eee'` and `:409` fails; changing the handle fill back to `acc` fails `:408`. The
  ordering the comment claims ("set last") is real and is what makes the pair work.
- `ChartToolbar.test.tsx:18` pins `ariaLabel`, `:19` pins the option `title` string, and
  `:21` pins per-product isolation (a write that fanned out to all products makes `nq`
  `'pan'` and fails).
- `OverlayPopover.test.tsx:19-29` is a genuine positive control sitting in the same test as
  the two negative assertions, so those cannot pass vacuously on a render failure.

### Scope items 4-6 - correctness of the moves

- **No orphans.** `Seg`/`SegOption` are still used in OverlayPopover at `:52`, `:57`, `:69`,
  `:154`, `:214`, `:248`, `:359`. `tsconfig.app.json:22-23` sets `noUnusedLocals` and
  `noUnusedParameters`, and `npx tsc -b` exits 0 - that is a mechanical no-orphan gate, not
  an eyeball.
- **The wheel consumer is untouched by the move.** `ChartPage.tsx:63-64` reads `chart.wheel`
  and calls `controller.setWheelMode`, which is independent of where the seg lives.
- **The `?? CHART_DEFAULTS` fallback is right, and is an improvement.** `ChartToolbar.tsx:52`
  falls back to the full defaults object; the code it replaced used a bare literal
  `(s.byProduct[product] ?? { wheel: 'zoom' })`.
- **Store targeting is right.** Wheel -> per-product `chartSettings` via `set(product, ...)`;
  chtext -> app-wide `useThemeStore` via `setChtext`. Both preserve the pre-move semantics.
- **Gear geometry.** 32 path points = exactly 8 teeth on a 45.00 degree pitch; root radius
  7.20, tip radius 10.20, half-tooth 9.02 degrees, all consistent to 0.01. Bounding box
  1.93-22.07, or 1.13-22.87 once the 1.6 stroke is included, inside the 0-24 viewBox with
  room to spare. Rasterised at 15px and at 30px: it reads as an 8-tooth cog with a distinct
  inner ring and centre circle. Ring at r=4.6 clears the body's inner edge by 0.8 viewBox
  units at the worst point (mid-chord between teeth), which is about 0.5px at 15px - tight
  at 1x, clean at 2x, and a consequence of the "large inner ring" the operator's reference
  image asked for rather than an error.
- **Accessibility unchanged.** `TopBar.tsx:65-76` keeps `title="Settings"` and
  `aria-label="Settings"` on the button; `GearIcon` keeps `aria-hidden="true"` on the svg
  (`:101`). No CSS anywhere targets `.lucide` (`grep -rn "lucide" src --include=*.css`
  returns nothing), and `.iconbtn` (`shell.css:67-68`) colours via `color` + the svg's
  `stroke="currentColor"`, so losing lucide's class costs nothing including on hover.
- **drawings.ts is minimal and correct.** Two colour lines changed in the file. `save`/
  `restore` (`:126`, `:172`) still wrap; the clip (`:129-131`) and `hitTest` (`:175-188`)
  are untouched; the handle outline stays `dc.colors.bg` (`:160`).
- **`ink` collides with nothing, and the change removes a collision.** `drawings.ts:134` is
  the only `strokeStyle = C.ink` on the entire chart (every `strokeStyle =` in
  `engine/*.ts` and `overlays/*.ts` enumerated). More to the point, the LINE chart price
  series is `C.acc` at lineWidth 1.6 (`ChartEngine.ts:1102-1103`) - which is what drawings
  used to be at 1.5 - so before this change a drawn line was near-indistinguishable from
  the price series in line mode. The crosshair is `C.acc` too (`:1130`).
- **`--ink` really is the operator's colour.** `#E8EAED` (default dark) and `#E8ECF2`
  (house dark) against `#1B1E22` / `#1E2121` on light (`theme/tokens.css:20,29,38,46,76,
  107,118,125`), read per draw through `getComputedStyle` at `engine/tokens.ts:31` - so it
  follows a theme flip live and carries no hex literal, as the ratified decision required.
- **Every reused CSS class exists.** `.tf` at `chart.css:23-44` (imported by
  `ChartToolbar.tsx:23`), `.pop h4` at `Popover.css:2`, `.pop hr` at `:8`, `.seg` at
  `Seg.css:1`. The wheel seg is `className="tf"` with icon labels, which is exactly the
  pre-existing cursor seg at `ChartToolbar.tsx:91-97` - and `Seg.css:9-15` documents that
  icon-in-`.tf` case as already measured. No CSS edit is needed. The five-option chart-text
  seg fits the `.pop` `min-width:230px` comfortably: the same popover already renders
  "GREEN / RED / BLUE / ORANGE / BLUE / RED" (`SettingsPopover.tsx:121-130`), which is
  wider than XS/S/M/L/XL.

### Scope item 7 - repo rules

- **No emoji** in any of the nine files. Enumerated every non-ASCII codepoint per file: only
  section signs, em dashes, middle dots, an epsilon, plus/minus, multiplication, a rightwards
  arrow, an ellipsis, and a right single quote. Zero in any emoji block. Em dashes in code
  comments are allowed - the ban binds commit messages and manual chapters, and no en dash
  (U+2013) appears anywhere.
- **No hex colour literals** in the five source files. The single `#` match is
  `OverlayPopover.tsx:396`, a pre-existing issue reference (`#144`) in a comment.
- **Comments state constraints.** `drawings.ts:132-133` gives the reason (theme behaviour,
  distinctness from the crosshair); `TopBar.tsx:87-90` gives the reason the two lucide
  glyphs were rejected; `SettingsPopover.tsx:73-74` gives the reason chtext belongs with the
  appearance axes. Each is a constraint, not narration.
- **Commit-message gate.** Subjects 62 and 64 characters; 45 and 47 after the prefix; no em
  dash, no prose double hyphen, no AI attribution footer. Both pass
  `scripts/hooks/commit_msg_check.py`'s rules.

---

## What I verified (commands and their output)

| Check | Command | Result |
| --- | --- | --- |
| Worktree matches the reviewed revision | `git diff c69ec170 -- <the nine files>` | empty |
| Red commit is tests + log only | `git show --stat 07ff1fc1` | 4 test files + `tasks/todo.md`, 104 insertions |
| Red state was genuinely red | `git show 07ff1fc1:<each source file>` grepped | all six assertions fail against that tree |
| Targeted suite | `npx vitest run` on the four files | **4 files / 48 tests passed** |
| Full frontend suite | `npx vitest run` | **144 files / 1602 tests passed**, 87.24s |
| Typecheck (also the orphan gate) | `npx tsc -b` | exit 0, no output |
| Lint | `npx eslint` on the nine files | exit 0, no output |
| Gear geometry | arithmetic over the 32 path points | 8 teeth, 45.00 deg pitch, inside the viewBox |
| Gear legibility | own rasteriser at 15px and 30px | reads as a cog with ring + centre |
| Emoji sweep | per-codepoint enumeration of all nine files | none |

**What I could not check.** The `#chartbar` width question in Open Questions needs a real
browser layout pass; jsdom does none. And no automated check exists for how the gear
actually looks at 15px on this display - my rasteriser models stroke coverage, not the
browser's antialiasing, so the half-pixel ring clearance is an estimate rather than a
measurement.

The one thing I deliberately did not run is the `value=` mutation for F3 in the tree
itself. Editing source is outside a reviewer's remit and this working tree is shared with
other sessions; the grep evidence above (no `aria-pressed` assertion on either control, no
snapshot tests in the suite at all) settles it without the edit, because a mutation with no
assertion anywhere that could observe it cannot be killed.

**I did not run the request/scope axis.** `trace-to-request` is dispatched separately by
design. The plan-drift check above is the defect-review half only.
