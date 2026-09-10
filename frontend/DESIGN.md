# Frontend design contract

## Overview

This file is for agents changing `frontend/`. It names each design token, the role the token plays,
and the tokens each shared component reads. It carries no values. Colours, sizes, radii, and
durations live in `frontend/src/theme/tokens.css`, fonts in `frontend/src/theme/base.css`, and a copy
of any of them here would be one more hand-written palette to drift out of step. Take a value from
those files, never from this one.

The sections follow the order of Google's DESIGN.md format, without its YAML front matter, which
exists to hold values. Motion and known departures are extra sections.

This file restates its sources and never overrides them. Where it disagrees with one, the source is
right and this file is stale:

- `docs/frontend-v2-sprint-plan.md` §3, whose §3.0 sets the authority order for the frontend.
- The mockup that `frontend/src/theme/base.css` names as the binding appearance authority.
- The comments in `frontend/src/theme/tokens.css`, which record why each palette rule exists.
- The contract tests beside it, `frontend/src/theme/tokens.cssContract.test.ts` and
  `frontend/src/theme/uiScale.cssContract.test.ts`.

A citation such as plan D11 names a locked decision in §1 of `docs/frontend-v2-sprint-plan.md`. The
plan numbers its decisions on its own, so plan D11 is not row D11 of `docs/work-inventory.md`. A
citation such as plan P3 names a phase of the same plan.

### Theme attributes

The theme and UI-scale runtimes stamp these attributes on `<html>`, and every themed token resolves
through them.

| Attribute | Selects | When absent | Set in |
| --- | --- | --- | --- |
| `data-theme` | `light` or `dark` | Follows `prefers-color-scheme` | `frontend/src/theme/theme.ts` |
| `data-scheme` | `custom`, the operator's MetaTrader palette | The house palette | `frontend/src/theme/theme.ts` |
| `data-accent` | `ice`, `violet`, `slate`, or `green` | Gold | `frontend/src/theme/theme.ts` |
| `data-updown` | `cb`, the colour-blind safe palette, or `bluered` | Classic green and red | `frontend/src/theme/theme.ts` |
| `data-chtext` | The chart text step, from `xs` to `xl` | Always stamped | `frontend/src/theme/theme.ts` |
| `data-ui-scale` | The UI text scale, as a percentage | Always stamped | `frontend/src/theme/uiScale.ts` |

With the product tint setting on, the accent follows the active product: gold for GC, ice for ES,
and violet for NQ (`PRODUCT_ACCENT` in `frontend/src/theme/theme.ts`). `useThemeVersion` in the same
file changes when any of the first five attributes changes and when `prefers-color-scheme` flips,
and that change is what redraws a canvas with the new tokens (plan D25).

## Colors

Every colour is a token in `frontend/src/theme/tokens.css`. A themed token is defined in four places:
bare `:root`, the light `prefers-color-scheme` query, and both `data-theme` stamps.
`frontend/src/theme/tokens.cssContract.test.ts` fails when a themed token misses one of them.

### Surfaces and the text on them

| Surface | Role | Text on it | Used by |
| --- | --- | --- | --- |
| `--bg0` | Page ground | `--ink` | `body` and the translucent `SummaryStrip` |
| `--bg1` | Card | `--ink`, with `--ink-mid` for titles | `ModuleCard`, `EmptyState`, the top bar, the rail, and a pressed `Seg` button |
| `--bg2` | Field or floating panel | `--ink` | `select`, `RangePicker` inputs, `Popover`, the peek dock, `DataTable` row hover, and rail button hover |
| `--bg3` | Hover and track | `--ink` | Hover on `Chip`, `Popover` rows, and card buttons; the `Seg` track, `Toast`, and the `Gauge` track |
| `--chip-bg` | Chip ground | `--ink` on `Chip`, `--ink-mid` on a neutral `Badge` | `Chip` and a neutral `Badge` |

### Lines and ink

| Token | Role |
| --- | --- |
| `--line-soft` | Hairline separators and resting borders: cards, chips, table rules, and the strip's lower edge |
| `--line` | Borders on controls and floating panels: `select`, date inputs, `Popover`, `Toast`, the peek dock, and a pressed `Seg` button. Also the edges of the top bar and the rail |
| `--ink` | Primary text and values |
| `--ink-mid` | Secondary text: card titles, idle `Seg` buttons, and empty-state copy |
| `--ink-low` | Tertiary text: micro-labels, table headers, notes, and axis labels |

### Semantic colours

| Token | Role |
| --- | --- |
| `--bull`, `--bear` | Direction (up or down) and side (buy or sell). The plan also puts them on the status dot for connected and disconnected, and `frontend/src/theme/tokens.css` records EXPANDED volatility in `--bear` |
| `--warn` | A warning phase: connecting or reconnecting, an options snapshot older than 15 minutes (plan P3, HedgingStrip), a level reaction pin, a contested level, and ELEVATED volatility |
| `--accent` | The viewer's accent, set by `data-accent`: focus rings, the active rail button, checkbox fill, and chart annotations such as GEX walls |

`--bull` and `--bear` resolve through the `--bull-d`, `--bull-l`, `--bear-d`, and `--bear-l` pairs,
and `--accent` through `--accent-d` and `--accent-l`. The `-d` token serves the dark theme and the
`-l` token the light one. A scheme or an up/down palette sets the pairs and never `--bull` or
`--bear`, so the theme blocks still pick the variant and CB-safe still outranks a scheme. Blue/red
sets only the `--bull-*` pair; its red arrives from whichever scheme sets one. The accent presets are
the `--gold-*`, `--ice-*`, `--violet-*`, `--slate-*`, and `--green-*` pairs. `--green-*` is an accent
preset with no up or down meaning, which is why it stays green under the CB-safe palette.

### Other tokens

- `--cur-arrow`: the chart's resting cursor in pointer mode, one variant per theme.
- `--shadow` and `--shadow-float`: see the elevation section.
- `--font-ui` and `--font-mono`: in `frontend/src/theme/base.css`, see Typography.

### Canvas

Canvas cannot resolve `var()` or `color-mix()`. Canvas code reads the tokens on every draw, with
`readChartTokens` in `frontend/src/lib/colors.ts` or `readTokens` in
`frontend/src/features/chart/engine/tokens.ts` (plan D25). `readChartTokens` has no fallback colour:
a token the cascade does not resolve comes back empty. `frontend/src/lib/colors.ts` also holds
`withAlpha` and `mixHex`, which stand in for `color-mix()` on canvas.

## Typography

`--font-mono`, with `tabular-nums`, sets every numeral, table, label, and chip, and the `.mono` and
`.num` classes apply both. `--font-ui` sets headings and prose (plan §3.2, plan D21).

The type scale has six steps, named by position rather than by role. A declaration sits on a step
because its size matches, so the step does not tell you the role of whatever uses it. The second
column is the role plan §3.2 names at that size.

| Step | Role in plan §3.2 |
| --- | --- |
| `--fs1` | UI base, the size of `body` |
| `--fs2` | Data tables |
| `--fs3` | Chips |
| `--fs4` | Section-strip titles |
| `--fs5` | Uppercase micro-labels, the larger size |
| `--fs6` | Uppercase micro-labels, the smaller size |

- A UI chrome font size is in `rem` against the `html` anchor, so `data-ui-scale` reaches it. Layout
  geometry stays in `px` and does not scale. Scaling the UI with `zoom`, CSS transforms, or container
  scaling is forbidden (plan D11). `frontend/src/theme/uiScale.cssContract.test.ts` fails on a new
  `px` font size.
- Chart canvas text, and the price-level labels `.lvl .p` and `.lvl .d` in
  `frontend/src/features/chart/chart.css`, take their size from `data-chtext`, not from the UI
  scale. Those labels carry a `px` size for each chart text step, which that test exempts by
  selector. The chart's chrome, meaning `.tf button`, `#ohlc`, `#histpill`, and `#chartctl button`,
  is in `rem` and scales with the UI.
- The chart's labels column is always smaller than the rest of the chart's text (operator,
  2026-08-21). The same test pins it.
- The type tokens are constants, so they are defined once, in bare `:root`. So are the radius and
  motion tokens.

## Layout

- There are no spacing tokens. Spacing is `px` geometry and does not scale (plan D11). It follows
  the mockup's rhythm, which plan §3.2 records for the top bar, the rail, the grid gap, and module
  padding.
- Pages place modules on the twelve-column `.grid` in `frontend/src/shell/shell.css`. A collapsed
  `ModuleCard` keeps its grid span (plan §3.3, built-component API constraints).

<!-- vale off -->
## Elevation & Depth
<!-- vale on -->

- `--shadow` is resting elevation, for a card sitting on the page, such as `ModuleCard`. It resolves
  to no shadow in the dark theme, because the plan allows shadows only in the light theme
  (plan §3.2).
- `--shadow-float` is for a layer floating above the page, such as the chart's marker card. It keeps
  a shadow in every theme, because a floating layer has no border against the chart (the comment on
  `--shadow-float` in `frontend/src/theme/tokens.css`, which names popovers as its other use).
- `SummaryStrip` is sticky, over a translucent `--bg0` with a backdrop blur.

## Shapes

The radius scale runs from `--radius1` to `--radius5` and stays inside the limit plan §3.2 sets.
Examples of where each step is used today:

- `--radius1`: small marks, thin fills, ticks, and cells, such as the brand mark, `.scv-fill`, the
  ticks on `.pp-track`, and `.spc-cell`.
- `--radius2`: `Badge`, tags, thin bar tracks such as `.hp-bar`, and the focus ring.
- `--radius3`: `Chip`, `select`, date inputs, `Seg` buttons, the product tiles, and card buttons.
- `--radius4`: the `Seg` track and the product switcher track, `Toast`, `Popover` rows, icon buttons,
  and the accent swatch.
- `--radius5`: `ModuleCard`, the orderflow tiles, the peek dock, the login card, and the rail
  buttons.

Circles (`50%`) and the pill (`999px`, on `#histpill` in `frontend/src/features/chart/chart.css`)
keep their literal values, because they are shapes rather than steps on the scale.

## Motion

Each duration token has one use and is named for it.

| Token | Motion |
| --- | --- |
| `--motion-page` | The fade-in of a page, `.page` in `frontend/src/shell/shell.css` |
| `--motion-toast` | `Toast` fading in and out |
| `--motion-flash` | The one-shot highlight on a changed regime cell, in `frontend/src/features/flow/flow.css` |
| `--motion-pulse` | The pulse of the LIVE dot in `SummaryStrip`, which stops while the market is closed or its state is unknown |

Every animation runs inside `@media (prefers-reduced-motion:no-preference)`. The `Toast` opacity
transition is the one motion outside it.

## Components

Each row names the tokens the component's style sheet reads. Plan §3.3 lists these components, and
the kitchen-sink dev route renders every variant.

| Component | Style sheet | Surface and lines | Text | Radius and motion |
| --- | --- | --- | --- | --- |
| `Badge` | `frontend/src/components/Badge.css` | `bull` and `bear`: a light mix of the variant's own token. `neut`: `--chip-bg` | `bull` and `bear`: the variant's token. `neut`: `--ink-mid`. Mono | `--radius2` |
| `Chip` | `frontend/src/components/Chip.css` | `--chip-bg` and `--line-soft`, with `--bg3` and `--line` on hover | `--ink` at `--fs3`, with the key in `--ink-low` at `--fs5` | `--radius3` |
| `DataTable` | `frontend/src/components/DataTable.css` | `--line-soft` rules, with `--bg2` on row hover | Mono at `--fs2`: cells in `--ink`, headers in `--ink-low` at `--fs6` | None |
| `EmptyState` | `frontend/src/components/EmptyState.css` | `--bg1` and `--line-soft` | Title in `--ink`, icon and body in `--ink-mid`, note in `--ink-low` at `--fs4` | A departure, listed at the end |
| `ModuleCard` | `frontend/src/components/ModuleCard.css` | `--bg1`, `--line-soft`, and `--shadow`, with a `--line-soft` rule under the header | Title in `--ink-mid` at `--fs4` and summary in `--ink-mid` at `--fs5`, both mono. Buttons in `--ink-low`, and `--ink` on `--bg3` on hover | `--radius5`, buttons `--radius3` |
| `Popover` | `frontend/src/components/Popover.css` | `--bg2` and `--line`, rows `--bg3` on hover, dividers `--line-soft` | Heading in `--ink-low` at `--fs5`, mono. Gear in `--ink-low`, and `--accent` on hover | Rows `--radius4`. The panel is a departure, listed at the end |
| `RangePicker` | `frontend/src/components/RangePicker.css` | Inputs on `--bg2` with `--line` | Inputs in `--ink` at `--fs3`, note in `--ink-low` at `--fs5` | `--radius3` |
| `Seg` | `frontend/src/components/Seg.css` | Track `--bg3`. A pressed button is `--bg1` with a `--line` inset | `--ink-mid` at `--fs3`, mono, and `--ink` when pressed or hovered. Note in `--ink-low` at `--fs5` | Track `--radius4`, buttons `--radius3` |
| `SummaryStrip` | `frontend/src/components/SummaryStrip.css` | Translucent `--bg0` with a blur, and `--line-soft` | Title in `--ink-low` at `--fs4` and LIVE label in `--ink-mid`, both mono. Dot in `--bull` while the market is open, `--bear` while it is closed, and `--ink-low` before the product's first market frame or during a scheduled break | Pulse `--motion-pulse` |
| `Toast` | `frontend/src/components/Toast.css` | `--bg3` and `--line` | `--ink` at `--fs2` | `--radius4`, fade `--motion-toast` |
| `KitchenSink` | `frontend/src/components/KitchenSink.css` | None | Labels in `--ink-low` at `--fs5`, mono | The swatches are a departure, listed at the end |

### Micro-chart kit

The micro charts in `frontend/src/components/micro/` draw on canvas and read their colours with
`readChartTokens`, so the names in the Marks column are that function's fields. Text beside a chart
uses the classes in `frontend/src/components/micro/micro.css`, and takes an ink token, never a
series colour (plan §3.4). `DepthBar` departs from that rule, as listed at the end.

| Component | Marks | Text |
| --- | --- | --- |
| `Sparkline` | A line in `bull`, `bear`, or `accent`. By default `bull` or `bear`, by the sign of the last value | None |
| `Gauge` | Track in `bg3`, and fill in `bull` by default, or in `bear` or `accent` | `.gaugelab`, `--ink-low` at `--fs5` |
| `DepthBar` | Bid in `bg1` mixed toward `bull`, ask in `bg1` mixed toward `bear` | `.dlabels`, `--ink-mid` at `--fs4`. The bid and ask labels carry `.up` and `.dn`, so they render in `--bull` and `--bear` |
| `Histogram` | Bars in `inkMid`, the POC in `accent`, and the value-area edges in `inkMid` | Labels in `inkLow` |
| `LadderBars` | Axis in `line`, bars in `bull` or `bear` by sign, and the zero-gamma line in `inkMid` | Strike labels and the zero-gamma label in `inkMid`, wall annotations in `accent` |

<!-- vale off -->
## Do's and Don'ts
<!-- vale on -->

**Awaiting the operator's wording.** Each item restates a rule already on record and names the
record. None is new doctrine, and the operator's wording replaces the list.

### Trading

- Do colour direction and side with `--bull` and `--bear`. The OHLC readout takes the colour of the
  bar's close against its open (plan P4a, OHLC readout). An absorption or sweep pin takes its side,
  `--bull` for a buy and `--bear` for a sell, and a signal pin takes its direction colour
  (plan P4b, Pins).
- Do highlight a changed price cell in its side colour, and a changed volatility cell in `--warn`,
  or in `--bear` for EXPANDED (the changed-cell highlight comment in
  `frontend/src/features/flow/flow.css`).
- Do show the volatility regime as heat, ELEVATED in `--warn` beside EXPANDED in `--bear` (the
  custom CB-safe comment in `frontend/src/theme/tokens.css`).
- Do draw a level reaction pin in `--warn` (plan P4b, Pins).
- Don't set `--bull` or `--bear` inside a scheme. Set the `-d` and `-l` pairs, so that the CB-safe
  override still wins (the custom scheme comment in `frontend/src/theme/tokens.css`).
- Don't let a palette outrank CB-safe up/down, which is an accessibility mode (the CB-safe comment
  in `frontend/src/theme/tokens.css`).
- Don't label blue/red an accessibility mode (the blue/red comment in the same file).
- Don't assign blue to down or red to up. Blue up and red down is the only assignment that keeps one
  meaning per colour (the blue/red comment).
- Don't declare a red in the blue/red rules. The red arrives through the cascade, so classic and
  blue/red cannot drift to two different reds (the blue/red comment).
- Don't give `--green-*` an up or down meaning. It is an accent preset
  (`frontend/src/theme/tokens.css`).
- Don't give a `Badge` any variant but `bull`, `bear`, or `neut`. A warn or muted phase is a CSS
  class on a neutral `Badge` (plan §3.3, built-component API constraints).
- Don't draw micro-chart text in a series colour (plan §3.4).
- Don't put hover tooltips on canvas marks. The plan allows the crosshair only (plan P4b, Pins).
- Don't animate the status dot (plan P3, StatusDot states).

Row 4 of `tasks/resource-review-2026-09-10.md` gave an example rule, that green and red mean
direction and nothing else. It is not listed, because no record carries it and the plan itself puts
`--bull` and `--bear` on connection state. That file lists the other uses for the operator.

### General

- Do reserve colour for semantics: bull, bear, warn, and accent (plan §3.2).
- Do style a component through CSS classes that consume tokens, never through an inline style that
  reads a variable (plan D25).
- Do separate with hairlines in `--line-soft` (plan §3.2).
- Don't add a resting shadow in the dark theme. Use `--shadow`, which has none there, and
  `--shadow-float` for a floating layer (plan §3.2, and the comment on `--shadow-float`).
- Do give every control a focus-visible outline in `--accent` (plan §3.2).
- Do render the active rail button exactly as plan D7 specifies (plan §3.2).
- Don't alter a palette value in `frontend/src/theme/tokens.css`. The palette is validator-passed
  (plan §3.1).
- Do define a new themed token in all four theme places
  (`frontend/src/theme/tokens.cssContract.test.ts`).
- Don't scale the UI with `zoom`, transforms, or container scaling (plan D11).
- Do read tokens on each canvas draw rather than caching a colour (plan §3.4, plan D25).
- Do stop the LIVE pulse under `prefers-reduced-motion` (plan §3.3).
- Do set numerals in `--font-mono` with `tabular-nums` (plan §3.2).

## Known departures

Shipped code that departs from a rule in this file. Each one waits on the operator, so don't copy it
into new code.

- `Popover` sets a literal shadow where `--shadow-float` exists for popovers, and a radius over the
  plan §3.2 limit (`frontend/src/components/Popover.css`).
- The peek dock sets a literal shadow too, in a rule its comment says is transcribed from the mockup
  (`frontend/src/shell/peek.css`).
- `EmptyState`, and the selection ring on a pressed accent swatch in `frontend/src/theme/base.css`,
  also set a radius over that limit.
- Some font sizes sit off the type scale, among them the `Badge` text, the `SummaryStrip` LIVE label,
  and text in `EmptyState` and `Popover`. The full list is in `tasks/resource-review-2026-09-10.md`,
  under row 2.
- The accent swatches in `frontend/src/components/KitchenSink.css`, a dev page, carry raw hex.
- The `DepthBar` bid and ask labels render in `--bull` and `--bear`, against the plan §3.4 rule that
  micro-chart text takes an ink token. The mockup, `docs/frontend-v2-mockup.html`, has the same
  markup, so the mockup and the plan disagree here.
