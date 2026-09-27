# Tower P6 UI passes

- **Date:** 2026-09-27
- **Commit:** `fd70f5295d9d75f2aed67802959ec8fc4817ae7d` (`fd70f529`, branch `tower/integration`, worktree
  `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower`). `git status` was clean under
  `frontend/apps/tower/` and `frontend/packages/kit/` at that commit, so every `file:line` below
  resolves with `git show fd70f529:<path>`.
- **Required by:** `tasks/tower-design-2026-09-11.md` TD10: the `improve-ui` and
  `fixing-accessibility` passes run after P1, P5, P6 and P7, and their fixes go to the implementer
  as one batched brief.
- **Surface:** what P6 added to Tower. That is the MONITOR page (`/tower/:product/monitor`, all of
  `apps/tower/src/monitor/`), the rail's "Both desks" group (`apps/tower/src/app/pages.ts:20`,
  rendered by `app/TowerShell.tsx:44-45`), and the top bar's crumb on MONITOR
  (`TowerShell.tsx:25-27`). The shell, CASE and SPECS are in `docs/tower-p1-ui-passes-2026-09-27.md`,
  and nothing from that report is repeated here.
- **Read-only.** No product file was changed and nothing was committed. Paths below are relative to
  the worktree's `frontend/` unless they start with `docs/` or `tasks/`.

**Evidence.** The rendered evidence is `frontend/.artifacts/tower-monitor-{dark,light}.png` from
`scripts/headless-tower.mjs` in mock mode (`TOWER HEADLESS passed=92 failed=0 console-errors=0`,
1440x900, viewport only). Accessible names, roles, the Tab order, focus geometry, computed colours
and sizes, the empty and RANGE states, and full-page and panel screenshots in both themes were
**measured** with two throwaway Playwright probes (Chromium 149.0.7827.55) against Tower's Vite dev
server in mock mode on ports 5239 and 5240, launched as `headless-tower.mjs:29-35` launches it. No
build ran and nothing was written under `frontend/dist`. The probe scripts and their PNGs stayed in
the session scratchpad. Contrast ratios are **mechanism**: WCAG 2 ratios computed from the token hex
values in `packages/kit/src/theme/tokens.css`, against the card surface `--bg1` (measured as the
panel background, `rgb(16, 18, 22)` in dark). They aren't pixel reads.

**What the mock shows, and what it doesn't.** Under the mock, history is anchored in May 2026, so
every Components reading is stale (`stale · 121 d 13 h`) and LIVE's chart runs 127 columns, from
05-24 to 09-27. Neither is a finding by itself. The rows below judge how the page presents them.

---

# Pass 1: improve-ui

## Design language
- Audited surface: Tower's MONITOR page. `monitor/MonitorPage.tsx` (the strip and the two panels),
  `monitor/AlertsPanel.tsx` (the counts badge, the alerts table, its "show N more" row, and the
  loading, error and empty states), `monitor/AlertsByDay.tsx` (the per-day SVG chart and its
  legend), `monitor/ComponentsPanel.tsx` (the Components table and its state chips) and
  `monitor/monitor.css`, with the words and numbers from `monitor/alerts.ts`, `components.ts` and
  `format.ts`. Also the rail's "Both desks" group and the crumb. Traced from the route in
  `app/pages.ts:20` through the kit `ModuleCard`, `Chip`, `Badge`, `EmptyState` and `RangePicker`
  down to `packages/kit/src/theme/tokens.css` and `base.css`. Rendered in LIVE, in a May 2026
  RANGE, in an empty 2019 RANGE and on the 1D preset, in both themes, at 1440x900.
- Design sources: `frontend/DESIGN.md` (colour roles `:70`, `:77`; type scale `:114-115`; kit
  component table `:193-196`); `tasks/tower-design-2026-09-11.md` TD8 (hand-drawn SVG, no chart
  library), TD10 (tokens only, and the passes), TO7 (`:653-671`, the grouped rail and the
  `<desk> / <LABEL>` crumb) and TO3 (`:517-536`, restated for DESIGN.md at `:577-583`); the U17 brief
  `tasks/tower-plan/U17-monitor-page.md` items 7 to 13 (`:62-130`) and its report
  `tasks/tower-plan/U17-report.md`; `docs/tower-mockup.html` MONITOR (`:1232-1294`), its table rule
  `.t` (`:150-157`), chips (`:127-134`), chart labels (`:278-282`) and chart drawing
  (`:2113-2128`). The mockup is the visual contract except where the brief departs from it on
  purpose.
- Documented decisions: one column per UTC day with zero days included, which departs from the
  mockup's trading-day columns (brief item 9); CRITICAL filled `--warn`, WARNING outlined `--warn`,
  INFO a neutral ink token, each chip carrying its word (brief item 8, TO3); the message as a muted
  second line clamped to one line with the full text in `title` (brief item 8); the first 12 rows,
  then a button that shows the rest and collapses them again (brief item 8); the `RangePicker` in
  the page's strip, following the CASE and SPECS idiom, with Components independent of the range
  (brief items 7 and 10); `stale` plus the age in place of the state after 120 s (brief item 10);
  loading, error and empty as three renders per panel (brief item 11); tokens only and no `--fsd3`
  (brief item 12); the kpi tiles, DESIGN NOTE, `anno` paragraphs and plan tags not built (brief
  item 13); the LIVE chart in an `overflow-x` wrapper, and the stale rank between fresh warning and
  no reading (U17 report, DECIDED).
- Governing owners and consumers: `packages/kit/src/theme/tokens.css` and `base.css` (tokens, and
  the focus ring at `base.css:29`) feed `monitor/monitor.css`. `MonitorPage.tsx` owns the LIVE or
  RANGE context (`:12`) and passes it to `AlertsPanel` only; `useComponentReadings.ts` refreshes
  Components every 30 s whatever the range. `AlertsPanel.tsx` owns the severity chip map (`:14`)
  and the empty-state copy (`:98-101`); `ComponentsPanel.tsx` owns the state chip map (`:10-15`)
  and the stale branch (`:21-26`). The kit `ModuleCard` renders both panel frames and titles, the
  kit `Chip` every state word (DESIGN.md:193, `--ink` at `--fs3`).
- Explicit exceptions: DESIGN.md "Known departures" lists the kit `Badge` text size and the
  `EmptyState` radius and sizes; both reach this page through the kit.

## Findings
| # | Problem | Evidence | Proposed change | Scope | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | A stale Components reading renders in the page's quietest style, dashed `--ink-low`, identical to the static "outside" row, where the design marks a stale input with `--warn`. | **Contract:** TO3 item 3 (`tasks/tower-design-2026-09-11.md:531-532`): "`--warn`: needs attention. A warning, a stale or degraded input, an error to fix", restated at `:582-583` in the Do list that replaces DESIGN.md's in P5; DESIGN.md:77 already puts "an options snapshot older than 15 minutes" under `--warn`. **Runtime:** the stale branch at `monitor/ComponentsPanel.tsx:23` renders `<Chip className="mon-hollow" ...>`, and `monitor.css:8` sets `.chip.mon-hollow { color: var(--ink-low); border-style: dashed; background: transparent; }`. Measured: all seven metric rows read `stale · 121 d 13 h` in `rgb(92, 101, 112)` (`--ink-low`) with a dashed border, the same computed style as the Stack-down page row's `outside`. **Consequence:** a component whose collection stopped is the least visible thing on MONITOR, and looks the same as a row that is outside the page by design. | `monitor/ComponentsPanel.tsx:23`: change `className="mon-hollow"` to `className="mon-warnline"`, the existing outlined `--warn` chip (`monitor.css:6`) that TO3 gives a non-critical needs-attention state. The word `stale` and the age stay. | Components table, State column, the stale branch only. | High |
| 2 | In a RANGE with no alerts, the empty state says the whole alerts table is empty, while its own title says only the range is. | **Contract:** a direct contradiction in user-facing content within the same panel. Measured after applying 2019-01-01 to 2019-01-02, and again on the 1D preset: title `no alerts in this range`, description `monitoring_alerts holds no row for any product`, while LIVE on the same page lists 450 rows (badge `175 CRITICAL · 200 WARNING · 75 INFO`). **Runtime:** `monitor/AlertsPanel.tsx:99` switches the title on `since === null`, but `:100` passes one constant description for both branches. **Consequence:** a trader who picks a quiet range is told that `monitoring_alerts` has no rows at all, which is false and reads as a data fault. | `monitor/AlertsPanel.tsx:100`: `description={since === null ? 'monitoring_alerts holds no row for any product' : 'monitoring_alerts holds no row in this range for any product'}`. | ALERTS BY DAY empty state, RANGE branch. | High |
| 3 | Both MONITOR tables set their cells at `--fs3` (10.5 px), the chip size, where the design sets data tables at `--fs2` (11 px). | **Contract:** DESIGN.md:114, `--fs2` "Data tables" (and `:115`, `--fs3` "Chips"); the mockup's table rule `.t { ... font-size: var(--fs2) }` (`docs/tower-mockup.html:150`), which both MONITOR tables use (`:1248`, `:1278`). **Runtime:** `monitor.css:20` `.mon-t { width: 100%; border-collapse: collapse; font-size: var(--fs3); }`, used by `AlertsPanel.tsx:29` and `ComponentsPanel.tsx:50`. Measured: `.mon-t td` computes to 10.5 px. **Consequence:** the page's two tables are a step smaller than the design's data tables, and the cell text is the same size as the chip words inside it. | `monitor.css:20`: `font-size: var(--fs2);`. | `.mon-t`, both tables. | High |

## Improve first
Finding 1. It has the most direct contract (TO3 names a stale input by name), and it's the state
MONITOR exists to surface: when the monitoring service stops writing, every Components row goes
stale at once, and today that reads as calm grey. The fix reuses the page's own outlined `--warn`
chip and keeps the word and the age.

### Vetting notes (outside the skill's format)
**Held back by the three-finding cap.** These passed all three proofs and rank below the three
above on confidence or impact. They belong in the same batched brief if the operator wants them.
- **Day labels drop the weekday.** The mockup draws two lines per column, the weekday in
  `.lbl.ink` over the date in `.lbl` (`docs/tower-mockup.html:2124-2125`); `AlertsByDay.tsx:11-13`
  prints `MM-DD` only (`:46-48`). With zero days now included (brief item 9), the weekday is what
  tells a weekend's expected zero from a silent weekday. Correction: a weekday line over the date,
  with `HEIGHT` grown by one label line. Medium.
- **Zero totals print at full label weight.** The mockup prints a total in `.lbl.ink` when it's
  nonzero and `.lbl` (`--ink-low`) when it's zero (`:2123`, `:278-279`); `monitor.css:15-16` puts
  every `.mon-total` in `--ink-mid`. Measured: 122 of 127 LIVE totals are `0`, all in `--ink-mid`.
  Correction: the `.mon-day` style for a zero total at `AlertsByDay.tsx:43`. Medium.
- **Header cells aren't mono.** The mockup's `.t th` is `600 var(--fs5)/1.2 var(--mono)` (`:151`);
  `monitor.css:21-24` sets no family, and measured `th` computes to 9 px Inter. Correction:
  `font-family: var(--font-mono)` on `.mon-t th`. Medium.

**Rejected**, so they aren't raised again:
- The chart opens on its oldest day, with the newest columns off-screen right (measured LIVE:
  `scrollLeft` 0, 5588 px of content in a 1326 px box). Even a one-month RANGE overflows (measured
  May 2026: 1408 px in 1326 px, 32 columns at a fixed 44 px band), where the mockup draws the chart
  to the container's width (`svg.chart { width: 100% }`, `:269`). Rejected because the evidence
  supports two corrections (fit the bands to the width, or keep fixed bands and open at the newest
  day), and the U17 report records the `overflow-x` wrapper as its decision.
- The range picker in the page strip, where the mockup puts it inside the Alerts panel
  (`:1238-1244`): deliberate, brief item 7 follows the CASE and SPECS idiom.
- The legend below the chart, where the mockup draws it inside the SVG at top right (`:2127`): no
  interface consequence found. Its wording is pass 2's row 6.
- The kit `Chip` at `--fs3` against the mockup's `--fs5` 600 mono chip (`:127`): the kit primitive
  governs (DESIGN.md:193).
- The Note column in `--ink-low` (`ComponentsPanel.tsx:67`), where the mockup's notes are plain
  `td` in `--ink` (`:1281-1289`): DESIGN.md:70 gives notes to `--ink-low`, so the sources disagree
  and there is no single correction.
- "show N more" as a button, where the mockup has a plain `.lo` row, "5 more WARNINGs in range"
  (`:1261`): deliberate, brief item 8 asks for the button.
- A failed 60 s soft refetch replaces a loaded table with the error state
  (`useMonitorAlerts.ts:71`, `useComponentReadings.ts:78`): behaviour, not presentation, so outside
  improve-ui's scope. It is left to the code review of the same commit.
- Literal values under TD10: `monitor.css` holds no hex, `rgb()`, font size or radius outside the
  token set; spacing is `px`, as W83 allows.

---

# Pass 2: fixing-accessibility

Severity is the skill's priority table: 2 keyboard access (critical), 6 announcements
(medium-high), 7 contrast and states (medium). Every row is code P6 wrote, under
`apps/tower/src/monitor/`. **M** marks a measured claim and **Mech** a mechanism claim.

| # | Severity | file:line | Snippet | Why it matters | Minimal fix |
| --- | --- | --- | --- | --- | --- |
| 1 | 2 critical | `AlertsByDay.tsx:33`, `monitor.css:10` | `<div className="mon-chart">`; `.mon-chart { overflow-x: auto; padding-bottom: 8px; }` | The chart's scroller is the only way to reach the columns past the right edge (**M**: LIVE 5588 px in a 1326 px box, a May RANGE 1408 px). In Chromium it becomes a Tab stop only because the browser makes a scroller focusable, and it arrives unnamed (**M**: Tab lands on `div.mon-chart`, accessibility role `generic`, name empty; the arrow keys scroll it 40 px; the ring is the browser's default `auto`, not `--accent`). Safari doesn't make a scroller focusable, so there it can't be scrolled from the keyboard (**Mech**). | `<div className="mon-chart" tabIndex={0} role="region" aria-label="Alerts by day">`, and in `monitor.css`, `.mon-chart:focus-visible { outline: 1.5px solid var(--accent); }` (the house ring; `base.css:29` covers only `button`, `select`, `a` and `input`). |
| 2 | 6 medium-high | `AlertsPanel.tsx:61` | `<button type="button" className="mon-more low" onClick={() => setOpen((o) => !o)}>` | It expands and collapses 438 rows, and the skill requires `aria-expanded` with `aria-controls`. **M**: neither attribute is present. | `const bodyId = useId();` in `AlertsTable`, `<tbody id={bodyId}>` at `:40`, and `aria-expanded={open} aria-controls={bodyId}` on the button. |
| 3 | 7 medium | `monitor.css:5` | `.chip.mon-crit { color: var(--bg0); border-color: var(--warn); background: var(--warn); }` | The CRITICAL chip's word is 4.24:1 in the light theme (`#F4F4F1` on `#A66517`, **Mech**), under 4.5:1 for 10.5 px text. Dark passes at 6.30:1 (**M** computed `rgb(10, 11, 13)` on `rgb(201, 130, 46)`). It also carries every critical Components state (`ComponentsPanel.tsx:11`). The mockup has the same rule (`docs/tower-mockup.html:132`). | `color: var(--bg2);`: 5.74:1 dark, 4.67:1 light (**Mech**), one surface step from the mockup's colour. |
| 4 | 7 medium | `monitor.css:8`, used at `ComponentsPanel.tsx:14`, `:23`, `:28`, `:30` | `.chip.mon-hollow { color: var(--ink-low); border-style: dashed; background: transparent; }` | State words (`outside`, `no reading`, a neutral level's word, and `stale` until improve-ui finding 1 lands) are content, not one of the uses DESIGN.md:70 gives `--ink-low`. **M**: all eight chips compute to `rgb(92, 101, 112)`; that is 3.17:1 dark and 2.63:1 light on `--bg1` (**Mech**). The mockup's `.chip.hollow` uses `--ink-low` too (`:134`), but only for `outside`. | `color: var(--ink-mid);`: 7.35:1 dark, 6.49:1 light (**Mech**). The dashed border still marks it hollow. |
| 5 | 7 medium | `AlertsPanel.tsx:61` | `className="mon-more low"` | A control's label at `--ink-low`, 10 px (**M**: `rgb(92, 101, 112)`): 3.17:1 dark, 2.63:1 light (**Mech**). Only the hover state reaches `--ink` (`monitor.css:33`). | `className="mon-more"`, and add `color: var(--ink-mid);` to `.mon-more` at `monitor.css:32`: 7.35:1 and 6.49:1. |
| 6 | 7 medium | `monitor.css:14`, legend at `AlertsByDay.tsx:53` | `.mon-bar-info { fill: var(--ink-low); }`; `CRITICAL filled · WARNING outlined · INFO grey` | INFO and CRITICAL are both filled bars, so they differ by colour alone, which TO3 item 2 forbids (`tasks/tower-design-2026-09-11.md:523-528`). The two fills are 1.89:1 (dark) and 1.73:1 (light) against each other, and INFO is 2.63:1 against the light card, under the 3:1 non-text minimum (**Mech**; **M**: fill `rgb(92, 101, 112)`, no stroke, five INFO segments in LIVE). | `.mon-bar-info { fill: transparent; stroke: var(--ink-mid); stroke-width: 1; stroke-dasharray: 3 2; }` and the legend `INFO dashed`: a shape of its own, 7.35:1 and 6.49:1 against the card. |
| 7 | 7 medium | `AlertsPanel.tsx:48-50`, `monitor.css:28-31` | `<span className="mon-sub" title={r.message}>`; `display: -webkit-box; -webkit-line-clamp: 1; ... overflow: hidden;` | The rest of a clamped message is readable only by hovering its `title`, and the span can't take focus, so a sighted keyboard user can't read it. **M**: 4 of the first 12 messages are clipped, for example `INGEST LOSS: 2325 rows dropped before commit. ...`. A screen reader is fine: each cell's name carries the whole message (**M**). | Drop the clamp: `.mon-sub { display: block; margin-top: 2px; font-size: var(--fs4); color: var(--ink-low); }`, the mockup's own `.t .sub` (`:157`). Brief item 8 asked for the clamp, so which way this goes is the operator's call. |

### Kit, pre-existing
- `packages/kit/src/components/ModuleCard.tsx:37`: the panel title is `<span className="t">{title}</span>`, so ALERTS BY DAY and COMPONENTS aren't headings. **M**: MONITOR has no heading in LIVE; in the empty RANGE the only one is `EmptyState`'s `h3` (P1's list). The mockup gives each panel an `<h2>` (`:1237`, `:1277`). Fix: `<h2 className="t">`, with `margin: 0` added at `ModuleCard.css:6`. P1's row 4 (the crumb as `<h1>`) is in the shared `TowerShell.tsx`, so it gives MONITOR its page heading too (kit, pre-existing).

### Checked and passing
The rail puts MONITOR in its own group, measured as `group "Both desks"` holding
`link "MONITOR"` with `aria-current="page"`, after the discretionary group and the `aria-hidden`
hairline (`TowerShell.tsx:44-45`), as TO7 asks; the crumb measures `Both desks / MONITOR`. Both
tables are named (`table "Alerts"`, `table "Components"`) and their header cells are `th`
(measured `columnheader`). The chart is `role="img"` with a 1,231-character name (measured through
the Chrome DevTools accessibility tree) in the mockup's format (`docs/tower-mockup.html:1246`);
its SVG `text` nodes sit under the image role, whose children ARIA makes presentational
(mechanism, not tried with a screen reader). Every severity and state chip carries its word
(CRITICAL, WARNING, INFO, `stale · age`, `outside`), as TO3 asks. The WARNING chip's `--warn` text
is 6.00:1 (dark) and 4.55:1 (light) on `--bg1`, and the day totals in `--ink-mid` are 7.35:1 and
6.49:1 (mechanism). "show N more" is a native button that keeps focus after it toggles (measured),
and its accent ring stays inside the table's scroll box (measured: button 95,882 to 177,900; the
ring's 2 px offset keeps it inside the cell, 85,874 to 1411,908). Tab order follows the visual
order: rail, range picker, the ALERTS collapse button, the chart, "show N more", the COMPONENTS
collapse button (measured). Loading, error and empty are three distinct text renders per panel.
`monitor.css` adds no transition or animation. The stale chip's `title` repeats its visible age,
so nothing is `title`-only there. No live region was found on the page (measured); a new LIVE
alert changes the table silently, but every alert also goes to Telegram (the Sent to column), so
the page isn't the only channel, and this isn't raised.
