# Rithmic history depth: recheck, 2026-09-27

**STATUS:** in progress
**LAST UPDATED:** 2026-09-27T05:53Z
**DONE:** nothing committed yet.
**NEXT:**
- Sonnet research leg dispatched 2026-09-27T05:53Z (general-purpose, model sonnet, background).
  - Report path: `tasks/historical-data-research-2026-09-27.md`.
  - Reading the repo at `1e0ab4ce`.
  - Scope: public documentation and vendor pages only. What Rithmic's history plant serves (depth,
    expired contracts, retention, per-system differences), and priced alternatives for years of
    GC, ES and NQ minute or tick data with aggressor side. No repo edits except its report, no
    `.env`, no database, no Rithmic login, no docker.
  - Check: `ls tasks/historical-data-research-2026-09-27.md`.
- Re-probe the history plant with `scripts/backfill_minute_bars.py --dry-run`, sequentially, one
  run per exchange, and record the output below.
**DECIDED:**
- The operator named the subscription: Rithmic ("the historical plant should have that data check
  again").
- Probe now, while Globex is closed until 22:00Z: the probe's login evicts the bridge's live-bar
  history session (one session per login), which costs no bars with the market shut and heals on
  its own (`rithmic.live_bar_session_stable_backoff_reset`).
**OPEN:** whether expired contracts are queryable at all, and for how long after expiry.

## What was already measured

- `GCM6` and `GCJ6` returned `rp_code 7` "reference data not available" from the history plant in
  early July 2026 (`docs/archive/booksmart-data-phase0-measurements.md`, backfill table).
- `ESM6`, `NQM6`, `GCJ6` and `GCG6` returned the same on 2026-08-05, in about 0.2 s each, while the
  live `ESU6` returned 9,850 bars through the same code path (memory
  `expired-contracts-deleted-from-plant`).

## Probe, 2026-09-27

(results below)
