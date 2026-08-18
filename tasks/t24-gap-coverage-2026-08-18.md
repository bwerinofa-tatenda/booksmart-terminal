# T24 Layer 1: the backfill's coverage test, and the tier 5 record correction

> **STATUS: IN PROGRESS.**
> **LAST UPDATED:** 2026-08-18, step 5a committed (the harness-check red).
>
> **DONE**
> - Step 1, the tier 5 record correction (`a00ccff`). Three sites in
>   `docs/implementation-order-2026-08-15.md`: the tier itself, the header table's tier 5
>   row, and the "blocks scheduled work" row.
> - Step 2, the four guards, committed alone so the red is in git history. Baseline first:
>   the file was 19 passed before any edit. **Two of the four are red and two are not, and
>   that is the honest count rather than a shortfall.** Guard a fails on
>   `len(fetcher.calls) == 0`, the hole discarded unfetched; guard b fails on nothing
>   written. Guards c and d assert that a covered chunk is still SKIPPED, which is what
>   today's code does for every chunk, so they cannot be red against a defect that
>   discards everything. Their evidence is the mutation pass in step 4, not the red.
> - Step 5a, the D250 harness check, red half committed on its own. The check fires:
>   `scripts/replay_signal_construction.py` samples signal outcomes from `trades` with
>   no `source` filter, so it can score a signal against a bar-derived synthetic print.
>   The query is now a module constant and a guard asserts the filter it does not carry
>   yet.
>
> **NEXT**
> - Step 5b, green on the harness check: add `AND source = 'live'` to `TRADE_PRINTS_SQL`
>   in `scripts/replay_signal_construction.py`. Verify with
>   `PYTHONPATH=src python -m pytest tests/scripts/test_replay_signal_construction.py -q`.
> - Then step 6, the record: a `Dnnn` row in `docs/work-inventory.md` (highest allocated
>   is **D276**, so take D277) and T24's own row moved off "surfaced, not patched".
>
> **UNCOMMITTED IN THE TREE, and it is the bulk of the work.** Step 3 (green) and step 4
> (the mutation pass) are both done and verified but are not committed yet, because the
> harness-check red had to land before the fix it belongs to. Everything in
> `src/booksmart/backfill/orchestrator.py`, `tests/test_backfill_orchestrator.py`,
> `src/booksmart/monitoring/service.py` and `src/booksmart/recorder/batch_writer.py` is
> the green step. Full suite at that state: 5853 passed, 27 skipped; ruff clean.
>
> **DECIDED**
> - The spec lives here rather than in `tasks/todo.md`. That file is 3,718 lines and a
>   second session shares this working tree with no branches, so a long append to it is a
>   collision the tooling never warns about. A dated task file is this repo's own habit
>   (`tasks/vp-hydrate-stale-session-2026-08-17.md` and eleven others).
> - Both rulings T24 needed are already closed and neither is re-opened here. D231 fixes
>   the semantics: "covered" means CONTIGUITY, the tolerance is 5 minutes, and closed
>   market periods are excluded structurally rather than absorbed into the tolerance.
>   D-D fixes the write: synthetic rows carry a distinct `source`, the first run is
>   scoped, and the reversal is one `DELETE`.
> - `source='backfill_vp'` is kept as the marker. D-D asks for a literal that names the
>   writer, and `_vp_bars_to_trade_rows` already writes exactly that
>   (`orchestrator.py:1157`, `:1169`). Changing it now would strand every harness that
>   already filters on it, which is the opposite of what D-D was protecting.
>
> **OPEN**
> - none inside this task. The four operator decisions this session surfaces are
>   separate and are listed in the last section, which is a record, not a work item.

---

## 1. The defect, in one paragraph

`_live_trades_present` (`src/booksmart/backfill/orchestrator.py:662-683`) is
`SELECT 1 FROM trades WHERE instrument = :instrument AND ts BETWEEN :start_ts AND :end_ts
LIMIT 1`. It answers "is there at least one row anywhere in this range", while its own
docstring claims it answers "live trade rows already **cover** the sub-range". `_fill_chunk`
asks it before fetching (`:388`) and on True abandons the chunk unfetched (`:428`), and
`_BACKFILL_CHUNK_HOURS = 24`, so the unit discarded on the strength of one row is a full
day. Because a gap's own endpoints are trade rows, a `BETWEEN` test over a gap always
matches its own boundary, so **every** gap is discarded, including the 73.9% that contain
nothing at all. The gap stays correctly recorded and is therefore re-detected and
re-skipped on every subsequent run, for good.

Measured, `ESU6` on 2026-08-13: trades run `00:00:00.008` to `00:30:05.626`, hours 01
through 04 return zero rows, and the tape resumes `05:22:56.238`. A 4 h 52 m hole whose
leading edge carries live rows, which is exactly the input that defeats a `LIMIT 1`.

## 2. What the fix is

Replace the existence test with a contiguity test, and fill only what is missing.

`_uncovered_trade_windows(instrument, start_ts, end_ts) -> list[tuple[datetime, datetime]]`
returns the open-market sub-ranges of the chunk that existing trade rows do not cover:

1. `open_windows = _market_open_windows(start_ts, end_ts)` - the structural exclusion.
   This helper already exists (`:985`) and already resolves the ACTIVE product's hours,
   so an ES backfill honours the ES session rather than gold's.
2. Select the trade timestamps in the chunk, ordered.
3. Each print covers `[ts - tolerance/2, ts + tolerance/2]`, merged. The half-tolerance
   radius is what makes two consecutive prints at most `tolerance` apart merge into one
   covered interval, which is the contiguity rule stated directly.
4. `_subtract_intervals(open_windows, covered)`, dropping fragments under one minute.

Empty result means the chunk is genuinely covered and it is skipped exactly as today.
A non-empty result means the chunk is fetched once, and the synthetic rows are filtered
to those windows before the write, so real tape is never overwritten.

**Why the fetch stays whole-chunk while the write is per-window.** D231's second half says
fill only the missing sub-ranges, and that is a constraint on what gets WRITTEN. Fetching
per window instead would multiply bridge requests on a backfill that T4 and T19 already
record as a login storm, and buys nothing: the response is minute-resolution, so filtering
it locally is exact.

### The two constants, and why they are those numbers

- **Tolerance 5 minutes.** D231, measured over 7 days on ES/GC/NQ front months. Every gap
  down to 9.32 minutes is shared by all three products in the same second, which is a feed
  loss; the largest product-specific gap in the whole sample is 1.90 minutes. The band
  from 1.90 to 9.32 is empty, so 5 minutes sits in dead space and the choice is insensitive
  to where in the band it sits. It is calibrated on the least liquid product, which is why
  one constant is safe for all three.
- **One-minute fragment floor.** Resolution, not tuning. `_vp_bars_to_trade_rows` emits one
  timestamp per minute bar, so nothing can be synthesised for a sub-minute fragment. Without
  the floor a boundary sliver would mark a chunk uncovered forever and re-fetch the whole
  tape on every run, which is the login storm the skip was introduced to stop.

### What must NOT be done, recorded because it was the first wrong answer

Do not raise the tolerance to swallow the daily close. The CME halt measures 60.0 to 71.8
minutes and the weekend 2,940. A tolerance above the halt would have to exceed 72 minutes
and would then miss every real loss in the 9-to-69-minute range. Structural exclusion via
`market_hours` is the only version of this that works.

## 3. Steps, each with its verification

1. **Record correction, tier 5.** `docs/implementation-order-2026-08-15.md:737-752` lists
   T7, T9 and T11 as pending work. T7 closed do-not-recalibrate 2026-08-12, T9 shipped
   `57e20c7`, T11 shipped `16345ea`. Correct the tier and state what is actually left.
   Verify: the tier names no shipped row as pending.
2. **Red.** Four guards in `tests/test_backfill_orchestrator.py`, committed alone so the
   red state is in git history. Verify: all four fail, each for its stated reason.
3. **Green.** The orchestrator change. Verify: the four pass, and the two existing skip
   tests still pass unchanged.
4. **Mutation pass.** `pin-the-defect` on each new guard.
5. **Gates.** `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check src
   scripts tests`, output shown.
6. **Record.** A `Dnnn` row in `docs/work-inventory.md`, and T24's own row moved off
   "surfaced, not patched".

### The four guards

| Guard | Pins |
|---|---|
| a straggler at the leading edge no longer discards the chunk | the defect itself |
| only the uncovered window is written, the covered half is left alone | D231's fill-only-the-missing-sub-ranges half |
| a contiguous range is still skipped, with a 4-minute quiet spell inside it | the tolerance, and that the fix did not simply disable the skip |
| the daily 17:00-18:00 ET close is not a hole | structural exclusion, the clause a naive tolerance breaks |

Guard 3 is the positive control and is built from a realistic tape (prints about a minute
apart, one 4-minute quiet spell), not by loosening the input until the guard admits it.

## 4. Blast radius

`src/booksmart/backfill/orchestrator.py` only, plus two comments elsewhere that my change
makes false and that are therefore mine to correct: `monitoring/service.py:184-195` and
`recorder/batch_writer.py:52-68`. Both cite `_live_trades_present` being a `LIMIT 1` as the
reason a trade hole is never repaired. After this change the repair exists but is
synthetic, derived from bar OHLCV, so both conclusions survive and only the premise
sentence moves.

**This is a behaviour change on production data.** It starts writing `source='backfill_vp'`
rows into ranges that today stay empty. It is authorised: D-D closed that decision on
2026-08-15 with the marking and the scoping as conditions, and the reversal is
`DELETE FROM public.trades WHERE source = 'backfill_vp'` restricted to rows written after
the deploy.
