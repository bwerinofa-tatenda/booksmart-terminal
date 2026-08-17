# VP band paints the wrong session on first load

## STATUS

**STATUS:** CLOSED. Reviewed, the surviving major fixed, mutation-pinned.
**LAST UPDATED:** 2026-08-18

**DONE**
- Phase 1 gate satisfied: the live DB was read before any theory was formed.
- Hypothesis 1 REFUTED by its own control: the stale `GCQ6` row is unreachable.
- Root cause established, two coupled defects (below).
- Control run across ES and NQ: both carry it. It is not GC-specific.
- Found the reason it shipped green: the test mock models the server's
  `before` default incorrectly, so a test asserts behaviour production
  does not have.
- `f49a8a9` the two failing tests, committed alone, plus the mock correction
  and the probe's bin-width seam.
- `e2386d3` D264 allocated in `docs/work-inventory.md`, committed on its own
  so the number stops being claimable by the other session.
- The fix, this commit. Verified: the hydrate file 24/24, the whole frontend
  suite 134 files / 1499 tests, `tsc --noEmit` clean, eslint clean on the
  three changed files, `check:no-legacy-client` clean.
- `pin-the-defect`: three mutations, three kills, one assertion each.
  Dropping the same-session check kills only the stale-session test;
  dropping the request's `before` bound kills only F2; moving the bin-width
  assignment below the gate kills only the bin-width assertion.

- The review landed: `docs/vp-hydrate-stale-session-review.md`, verdict
  fix-first, one surviving major. It read `c5bbc4f`, so its line citations
  resolve with `git show c5bbc4f:<path>` and not against the working copy.
- `8f55a00` the two red contract tests, committed alone.
- `201a183` the contract fix, which closes the review's major. Verified: the
  hydrate file 26/26, `tsc -b --noEmit` exit 0, eslint clean on the three
  changed files, `check:no-legacy-client` clean, the whole frontend suite
  134 files / 1501 tests before the last two guards went in.
- `pin-the-defect` on the contract fix: three mutations, three kills.
  Neutralising the instrument check kills only the retired-contract-alone
  test; putting the request's `limit` back to 1 kills only the roll-date
  test; dropping the day truncation off the date gate kills three.
- A THIRD source of the same symptom, found while mutating and fixed rather
  than filed: the live handler read a frame with no derived quantities as
  malformed and returned, leaving the previous session's band drawn. It is
  not malformed. `tracker.py:267` withholds poc, vah and val until the
  session holds `min_occupied_bins` occupied bins, eight $2 bins on GC, so
  an overnight reopen sits below that floor until $16 of range has traded.
  `87d014a` the red test; `20adf58` its assertion moved onto the chart,
  because the hook's own state cannot see a missing `recompose`; `4c44aca`
  the fix. Full frontend suite 134 files / 1502 tests, tsc and eslint clean.

**NEXT**
1. Push, then close the VP/DP sprint's OPEN items C and D
   (`tasks/vp-dp-phase-b.md`), each with a `Dnnn` row.

**DECIDED**
- The gate is the snapshot's date against the trade date of the chart's
  NEWEST BAR, not against wall-clock now. Wall-clock breaks the weekend:
  on Saturday the current trade date has no snapshot, but Friday's bar and
  Friday's snapshot agree, which is the right thing to draw.
- `currentSessionAnchor()` in `frontend/src/products/tradingDay.ts` is the
  helper. It already implements the house 18:00 ET convention, is
  DST-correct, is pure, takes an arbitrary `nowMs`, and is tested. No new
  session math.
- The window fix goes in the CLIENT, at the one request that has the
  problem. `_before_since_values` is shared with `daily_bars`, and making
  it inclusive there would admit today's developing daily bar and risk a
  second regression.
- `before` is derived from the same anchor the gate uses, so the request
  and the gate agree by construction rather than by coincidence.
- The bin width keeps coming from a rejected snapshot. It is a grid step and
  not a profile, so the newest one available beats none at all. The second
  half of that sentence, that a grid step does not change between sessions,
  was WRONG and is corrected in the code comment: `cluster_ticks` is re-tuned
  at runtime by a bucket width typed into the Telegram key-levels thread. The
  decision stands, its reason is now the weaker one, and the width a refused
  row gives is the best answer available rather than a certain one.
- The date gate is not the whole of the session check. A roll saves a partial
  profile for the RETIRED contract stamped with the CURRENT date, so the row
  is matched on `instrument` against `ProductFacts.contract` as well. An
  unknown contract SKIPS the check rather than failing closed: it cannot tell
  a match from a mismatch, and refusing on it would blank the band for the
  whole session.
- The request asks for two rows rather than one. The domain resolves by root
  prefix, so a roll date carries a pair, and the server picks between them by
  volume only AFTER the SQL limit has already truncated.

**OPEN**
- Nothing. The review's disputed minor, that the day truncation on the date
  gate is unkillable, is REFUTED: dropping it kills three tests. The second
  stale-band source is fixed rather than filed, since it is the same symptom
  down the live path.

## Phase 1: the command, and its output

Production database, 2026-08-17 21:17 UTC.

```
 root | instrument |    date    | poc_price
------+------------+------------+------------
 GC   | GCZ6       | 2026-08-14 |  4430.0000
 ES   | ESU6       | 2026-08-14 |  7804.0000
 NQ   | NQU6       | 2026-08-14 | 30090.0000
```

That is the newest row each product's hydrate can actually reach, under the
filter the server applies. Beside it, the row the chart is showing:

| product | hydrated span (08-14) | live span (08-17) | overlap |
|---|---|---|---|
| GC | 4366 - 4452, POC 4430 | 4422 - 4486, POC 4452 | 30 of 64 points |
| ES | 7796 - 7832, POC 7804 | 7763 - 7824, POC 7776 | 28 of 61 points |
| NQ | 30045 - 30285, POC 30090 | 30054 - 30343, POC 30105 | 231 of 289 points |

GC's hydrated POC and its whole value area (4398 - 4450) sit at or below the
low of the range the chart is drawing. That is the "out of range". NQ's
overlap is 80%, which is why the operator saw it on GC.

## Hypothesis 1, refuted

`volume_profile_snapshots` holds a retired `GCQ6` contract, and GC is the
only product with one. The server resolves this date-keyed domain by root
prefix (`GC%`, `history_api.py:1296-1299`), so both contracts match, and a
14-day-old snapshot at POC 4030 against a live 4452 would be spectacularly
out of range.

Refuted by the control: `GCZ6` has a row for every session back to 08-04, so
`order_by(date desc) limit 1` never reaches `GCQ6`. The prefix spans the
roll exactly as intended. The asymmetry was real and was not the cause.

## Root cause

Two defects, one visible symptom. The second is why fixing the first alone
would leave the band empty after the close.

**1. The hydrate paints any snapshot it is given, with no check that it
belongs to the session the chart is showing.**

`frontend/src/features/chart/overlays/hydrate.ts:256-287`. `applyVolumeProfile`
takes the newest row and writes `data.vp` unconditionally. During a session
the newest snapshot available is the LAST COMPLETED session's, because
snapshots are written once a day at 21:00 UTC. So the band opens showing
yesterday's profile at yesterday's prices. `useOverlayData.ts:333-341`
overwrites `data.vp` wholesale on the first live `VOLUME_PROFILE` frame,
which is the "corrects after some seconds".

**2. Today's snapshot is excluded from the moment it is written.**

The request omits `before` (`useOverlayData.ts:522-523`). The server defaults
it to now (`history_api.py:1074`), truncates it to a DATE because the domain
is date-keyed (`:1327`), and filters strictly less-than (`:1359`). So
`date < today` drops today's row. The comment at `useOverlayData.ts:518-521`
states that requesting unwindowed avoids this. It does not: omitting `before`
does not remove the bound, it substitutes now.

## Why it shipped green

`useOverlayData.hydrate.test.tsx:74` reads an absent `before` as `Infinity`,
where the server reads it as `now`. Test F2 (`:373-376`) then asserts that a
snapshot dated today IS seeded, which is true of the mock and false of the
server. The mock's own comment at `:81-85` explains the date coercion
correctly and then models the default wrongly.

This is the "tests that pin the defect" failure in its exact form: green
means the test and the mock agree, and the mock is what is wrong.

## The fix

`useOverlayData.ts`, at the hydrate call site where `newest` is already in
scope:

- compute `tradeDate = currentSessionAnchor(newest * 1000).tradeDateEpoch`
  once;
- send `before: tradeDate + 86400` on the latest-only request, so the
  trade date's own snapshot is inside the window and nothing later is;
- pass `tradeDate` into `applyOverlayHistory`.

`hydrate.ts`:

- `applyVolumeProfile` truncates the row's `ts` to its UTC day (reading its
  date back) and writes `data.vp` only when that equals `tradeDate`;
- `data.vpBinWidth` is still taken from a rejected row.

Behaviour after the fix, all four cases:

| when | newest snapshot | trade date | drawn |
|---|---|---|---|
| mid-session | last session | today | nothing until live |
| after 21:00 UTC | today | today | today's, immediately |
| weekend | Friday | Friday | Friday's, immediately |
| overnight reopen | today | tomorrow | nothing until live |
