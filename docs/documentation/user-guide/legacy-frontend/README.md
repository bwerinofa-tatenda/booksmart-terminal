# Legacy Frontend User Guide

> **STATUS — LEGACY / OPTIONAL.** These thirteen sections describe the React dashboard at `client/`, which is **not** the canonical delivery channel for BookSmart. The Python runtime is Telegram-first (see Developer Manual Section 1.5 and Section 28). The dashboard can still be run manually for development or screen-based monitoring (see Developer Manual Section 36.5), but it is not started by `docker-compose up` and is not required for normal operation.

For the canonical user-facing guide, see the Telegram User Guide files in the parent directory (`ug-01-overview.md` onward).

## Index

These files are preserved verbatim from the previous documentation set. References to "the dashboard", "the chart", "panels", "WebSocket", and "killzone times in UTC" are **stale** in this directory; they describe the dashboard contract as it was implemented when the React frontend was the primary delivery channel. Nothing in this directory has been updated to reflect the current Telegram-first runtime.

- `ug-01-getting-started.md` — Original getting-started guide (assumes browser dashboard)
- `ug-02-layout-and-interface.md` — Three-zone dashboard layout
- `ug-03-header-bar.md` — Header widgets (killzone, hedging pressure)
- `ug-04-price-chart.md` — Price chart and chart settings popover
- `ug-05-chart-overlays.md` — Liquidity heatmap, key levels, calendar overlays
- `ug-06-cvd-chart.md` — CVD chart
- `ug-07-large-trade-tracker.md` — Large trade panel
- `ug-08-unusual-options-activity.md` — UOA panel
- `ug-09-program-gauge.md` — Buy/sell program gauge
- `ug-10-vpin-monitor.md` — VPIN monitor panel
- `ug-11-ai-signals-panel.md` — Signal cards
- `ug-12-market-brief-panel.md` — Brief panel
- `ug-13-indicator-interpretation-guide.md` — Indicator confluence framework (the **interpretation logic** here is still useful even outside the dashboard)

The interpretation framework in `ug-13` (confluence patterns, conflict resolution, killzone-specific weighting) is dashboard-agnostic and remains relevant — read it after the new Telegram User Guide.
