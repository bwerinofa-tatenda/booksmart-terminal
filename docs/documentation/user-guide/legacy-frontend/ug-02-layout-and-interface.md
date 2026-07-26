# Section 2 — Layout & Interface

## 2.1 Three-Zone Layout

### What it is
The BookSmart interface is divided into three fixed zones that are always visible: the **header bar** at the top, the **central view** occupying most of the screen, and the **right sidebar** for indicator panels. This layout keeps real-time price action front and centre while putting AI output and indicators where your eye naturally goes for context.

### How to use it
- The **central view** is your primary workspace. The price chart takes ~75% of its height; the bottom row (CVD, large trades, UOA) fills the remaining ~25%.
- The **right sidebar** stacks four panels vertically: Program Gauge, VPIN Monitor, Signals, and Market Brief.
- On screens narrower than the breakpoint (tablet / mobile), the sidebar collapses. Tap the **hamburger icon** (☰) in the top-right to open it as a drawer.

### Pro Tip
On a 1080p screen, keep your browser at 100% zoom. At 90% zoom you get more sidebar panel content visible, which is useful when reviewing a detailed market brief.

---

## 2.2 Dark and Light Themes

### What it is
BookSmart supports dark and light themes. Dark is the default — it reduces eye strain during extended screen sessions. Light mode is provided for high-ambient-light environments or personal preference.

### How to use it
Click the **sun icon** (if dark mode is active) or **moon icon** (if light mode is active) in the top-right of the header bar to toggle themes. The choice is saved in your browser's `localStorage` and persists across page reloads.

### Pro Tip
Dark mode is strongly recommended during live trading sessions. Chart markers (spoof dots, absorption markers) are more visually distinct on the dark background. Light mode is better for reviewing market briefs and exported content.

---

## 2.3 Collapsible Sidebar Panels

### What it is
Each of the four sidebar panels (**Program Gauge**, **VPIN Monitor**, **Signals**, **Market Brief**) can be independently collapsed to a header-only bar. This lets you dedicate more vertical space to the panels you are currently using.

### How to use it
Click the **panel title bar** (the bar with the panel name) to toggle collapse. The collapsed state is saved per panel in `localStorage` and restored on page reload.

### Pro Tip
During a killzone, collapse **Market Brief** to give **Signals** full sidebar height. When reviewing context between sessions, collapse **Program Gauge** and **VPIN Monitor** to read the brief without scrolling.

---

## 2.4 Responsive Drawer (Mobile/Tablet)

### What it is
On smaller screens, the right sidebar becomes a full-height drawer that slides in from the right. This keeps the central chart fully visible while allowing on-demand access to indicator panels.

### How to use it
Tap the **☰ hamburger icon** in the top-right corner of the header to open the drawer. Tap anywhere outside the drawer, or tap the **✕ close icon**, to dismiss it.

### Pro Tip
On a second monitor or tablet in portrait orientation, open the drawer before a killzone starts, read the brief and check the VPIN level, then close it and watch the chart. This gives you a consistent pre-killzone review workflow.
