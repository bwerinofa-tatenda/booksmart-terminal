# The 30m bias backtest, entries only around each product's ten busiest half hours

Operator, 2026-10-26: *"can you rerun our backtests, now with the condition that trades are only
executed in the 10 slots which move the most for each asset(actually trades are only permitted from
30 minutes before each slot)"*, then *"by backtest I hope you know i mean from the 30m bias
backtest"*.

## STATUS

- **STATUS:** done. The gate turns every bias case from a gain into a loss (C1 +24.3R to -17.0R,
  F1 +35.2R to -14.9R, F3 +39.2R to -14.9R); the ungated trades inside the windows average about
  zero and the gain sits outside them. Numbers in `results.md`; ledger 8.84.
- **LAST UPDATED:** 2026-10-26
- **DONE:** plan, script and results (this commit).
- **NEXT:** none. A re-run is `python tasks/slot-filter-2026-10-26/slot_filter.py --out tasks/slot-filter-2026-10-26/results.md`
  from the repo root with `$env:PYTHONPATH="src;scripts;tasks/bias-backtest-optimise-2026-10-21"` (65 s);
  it asserts that the ungated C1, add-ons, C2 and F1 to F3 runs equal `extend_probe.py`'s.
- **DECIDED:**
  - "The 30m bias backtest" is the model-run study `extend_probe.py` reads: the on-mark replay to
    session 10-19, the live runs after (D647), GC + NQ, every case on its dashboard (C1 to C5, C1
    with add-ons, F1 to F3), run unchanged apart from the gate.
  - The ten slots per product are the top ten by median 60-minute available move in ledger 8.56
    (`Forty-Six Half Hours`, 20:30Z excluded as the study excludes it). GC: 00:30, 01:00, 01:30,
    12:00, 12:30, 13:00, 13:30, 14:00, 14:30, 15:00Z. NQ: 00:00, 12:00, 13:00, 13:30, 14:00, 14:30,
    15:00, 15:30, 16:00, 16:30Z.
  - "Permitted from 30 minutes before each slot" is read as a window from the slot's start less
    30 minutes to the slot's end: [S - 30, S + 30). GC: 00:00 to 02:00 and 11:30 to 15:30Z. NQ:
    23:30 to 00:30 and 11:30 to 17:00Z.
  - The gate is on the fill bar's start, the time the engine executes, and it covers add-ons too,
    because an add is an execution. Exits are not gated. Implemented by dropping the signal before
    the engine sees it, which is what a refused entry or add does.
  - Every case keeps its own framing: F1 to F3 stay "Asia C1, London K1, US off", so under the gate
    they trade only the Asia windows and 11:30 to 13:30Z (London runs to 09:30 New York).
  - Sessions 09-21 to 10-23, the last complete session. Halves split at 10-02 as before.
  - UTC slots are valid across the sample: the slot study and every session here are on US summer
    time, which ends 2026-11-01.
- **OPEN:** none.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | The slot ranking (median 60-min move, points) is the one published in the study | measured | `PTS` arrays of artifact 2dpbMJq4oxLdFH91oYjZuc, read 2026-10-26; ledger 8.56 | 2026-10-26 |
| P2 | The slot study used 1 June to 8 September, so it doesn't overlap the backtest's sessions (09-21 on) | measured | ledger 8.56 header | 2026-10-26 |
| P3 | The harness reproduces: sessions to 10-19 unchanged, live runs reach session 10-26 | measured | `extend_probe.py` run 2026-10-26, Control 2 equal on all six cases | 2026-10-26 |
| P4 | Dropping a signal before `simulate` has the same effect as a refusal inside it | mechanism | `scripts/bias_backtest.py` `simulate`: a refused entry or add `continue`s without touching `prior`, `pos` or `trades` | 2026-10-26 |
