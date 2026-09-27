# Rithmic history depth: recheck, 2026-09-27

**STATUS:** in progress
**LAST UPDATED:** 2026-09-27T05:55Z
**DONE:** task opened `97005170`; probe results recorded below (committed with this update).
**NEXT:**
- Sonnet research leg dispatched 2026-09-27T05:53Z (general-purpose, model sonnet, background).
  - Report path: `tasks/historical-data-research-2026-09-27.md`.
  - Reading the repo at `1e0ab4ce`.
  - Scope: public documentation and vendor pages only. What Rithmic's history plant serves (depth,
    expired contracts, retention, per-system differences), and priced alternatives for years of
    GC, ES and NQ minute or tick data with aggressor side. No repo edits except its report, no
    `.env`, no database, no Rithmic login, no docker.
  - Check: `ls tasks/historical-data-research-2026-09-27.md`.
- When the research report lands, read it, add its answer on the paper-versus-live-system question
  to the readings below, and commit both files path-scoped.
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

Two `scripts/backfill_minute_bars.py --dry-run` runs at `97005170`, 05:53:40Z (CME, `--months 1
--chunk-days 14`) and 05:54:04Z (COMEX, `--months 2 --chunk-days 30`). Gateway
`rprotocol-nyc.rithmic.com`, system `Rithmic Paper Trading`.

| Symbol | Exchange | State on 2026-09-27 | Answer | Time |
| --- | --- | --- | --- | --- |
| `ESU6` | CME | expired 2026-09-18, 9 days | `rp_code 7` "reference data not available" | 0.3 s |
| `NQU6` | CME | expired 2026-09-18, 9 days | `rp_code 7` | 0.3 s |
| `GCQ6` | COMEX | expired 2026-08-27, 31 days | `rp_code 7` | 0.3 s |
| `ESU26` | CME | expired, two-digit year | `rp_code 7` | 0.3 s |
| `ESZ26` | CME | live, two-digit year (format control) | `rp_code 7` | 0.3 s |
| `ESZ6` | CME | live (control) | 18,650 bars, 2026-08-27 to 2026-09-25 | 7.2 s |
| `GCZ6` | COMEX | live (control) | 20,000 bars from 2026-07-28 | 3.8 s |

Readings:

- **measured**: every expired contract asked for returns `rp_code 7` in 0.3 s, and the live
  control through the same code path and login returns bars. This repeats the July and August
  result on two more expiries, one of them only 9 days old.
- **measured**: the two-digit year is not a form the plant accepts, since it refuses the live
  `ESZ26` too. The `ESU26` refusal therefore says nothing about the contract.
- **observed**: the retention after expiry is under 9 days on this system.
- **measured, a side finding**: a single time-bar replay returns at most 10,000 bars. Three
  windows that span more than 10,000 minutes returned exactly 10,000 (`ESZ6` 2026-09-10 to
  09-24; `GCZ6` 07-28 to 08-27 and 08-27 to 09-26, the second ending at 2026-09-07 14:32Z), which
  confirms the cap `HistoryPlantClient.cs` marks as suspected (`HistoryReplayCapSecondary`). The
  default `--chunk-days 7` stays under it (7 x 1,380 = 9,660).
- **not tested, and it matters**: every probe so far ran on `Rithmic Paper Trading`. Whether a
  live system (`Rithmic 01`) or a paid history tier keeps expired contracts needs other credentials
  or Rithmic's own answer; the research leg covers the documentation side.

Cost to the running bridge: each probe login evicted the live-bar session (`live_bar_forced_logout`
at 05:53:42, 05:53:48 and 05:54:05Z), and it logged back in within 5 s each time (05:54:10Z last).
`rithmic.live_bar_session_stable_backoff_reset` followed at 05:55:10Z, so the bridge is recovered.
The market is closed, so no bars were lost.
