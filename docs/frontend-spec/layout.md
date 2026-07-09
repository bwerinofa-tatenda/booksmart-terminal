# BookSmart — Dashboard Layout (Spec Transcription)

## Overall Structure
```
┌──────────────────────────────────────────────────────────────────────────────┐
│  HEADER BAR (fixed, 56px, full width)                                        │
│  [Date/Time/Killzone — left]      [Hedging Pressure — right]  [Toggle — far] │
├──────────────────────────────────────────────┬───────────────────────────────┤
│                                              │                               │
│  CENTRAL VIEW (~80% width)                   │  RIGHT SIDEBAR (~20% width)   │
│                                              │  (independently scrollable)   │
│  ┌────────────────────────────────────────┐  │  ┌───────────────────────┐    │
│  │  MAIN PRICE CHART (~75% central ht)   │  │  │  Buy/Sell Program     │    │
│  │  + all overlays                       │  │  │  Gauge                │    │
│  └────────────────────────────────────────┘  │  └───────────────────────┘    │
│  ┌──────────────────┐┌───────────────────┐  │  ┌───────────────────────┐    │
│  │  CVD BAR CHART   ││ LARGE TRADE       │  │  │  SVI Monitor         │    │
│  │  (~55% of row,   ││ TRACKER           │  │  └───────────────────────┘    │
│  │   ~25% of ht)    ││ (~45% of row)     │  │  ┌───────────────────────┐    │
│  └──────────────────┘└───────────────────┘  │  │  AI Trading Signals   │    │
│                                              │  └───────────────────────┘    │
│                                              │  ┌───────────────────────┐    │
│                                              │  │  Market Brief         │    │
│                                              │  └───────────────────────┘    │
└──────────────────────────────────────────────┴───────────────────────────────┘
```

## Header Bar
- Height: 56px, fixed, always visible, does not scroll
- Left: Date/Time/Killzone module (flexible width)
- Right: Hedging Pressure (~350px wide) + theme toggle (32×32px), 12px gap between them
- Background: `var(--bg-secondary)`, bottom border `1px solid var(--border-subtle)`
- Horizontal padding: 16px

## Central View
- Width: ~80% of total viewport
- Height: full viewport minus 56px header
- Internal vertical split:
  - Main price chart: **~75%** of central height
  - Bottom row: **~25%** of central height
- Bottom row horizontal split:
  - CVD bar chart: **~55%** of row width
  - Large Trade Tracker: **~45%** of row width
- **Section separators:** No panel gaps within the central view. Sections (chart → bottom row; CVD ← | → tracker) are separated by **1px solid `var(--border-subtle)` lines only**. The entire central view is one card (`var(--bg-secondary)` background, `border: 1px solid var(--border-subtle)`, `border-radius: 10px`), with internal 1px dividers between sections.



## Right Sidebar
- Width: ~20% of total viewport
- Height: full viewport minus 56px header
- Independently scrollable (central view does not scroll with it)
- Gap between panels: 12px
- Panel order top to bottom:
  1. Buy/Sell Program Gauge
  2. SVI Monitor
  3. AI Trading Signals
  4. Market Brief

## Sidebar Panel Header Layout Rule
- Every sidebar panel header is a flex row: `display: flex; justify-content: space-between; align-items: center`
- Title/label: left side (`--text-primary`, bold)
- Collapse/expand chevron: **far right** (`ChevronDown`/`ChevronUp` Lucide icon, `--text-secondary`)
- **Do not left-align the chevron** — it must be pushed to the far right by `justify-content: space-between`
- Settings gear icon (where present): to the left of the chevron, also right-aligned

## Panel Collapsing
- Every sidebar panel has a header row: title (left) + chevron icon (right)
- Clicking the header row toggles the panel body collapsed/expanded
- Collapsed state shows header only; panel body hidden
- Transition: 150ms ease-out
- Collapsed state persisted in localStorage:
  - `booksmart:sidebar:program:collapsed`
  - `booksmart:sidebar:SVI:collapsed`
  - `booksmart:sidebar:signals:collapsed`
  - `booksmart:sidebar:brief:collapsed`

## Responsive Breakpoint
- Minimum supported viewport: **1440×900px**
- Below 1440px: right sidebar collapses into a slide-out drawer
  - A hamburger/menu icon appears in the header to open/close it
  - Drawer overlays the central view, slides in from the right
  - Closing: click outside the drawer or toggle the icon again

## Special Panel Border Rules
- AI Trading Signals cards: `border-radius: 0` (no rounded corners — intentional per spec)
- Market Brief panel: `border-radius: 0` (intentional per spec)
- Zero gap between AI Trading Signals panel and Market Brief panel — they share sidebar flow directly
- All other panels: standard `border-radius: 10px`
