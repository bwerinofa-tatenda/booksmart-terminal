# Dimension state edge screen: results

Plan: `tasks/edge-screen-2026-09-22.md`. Run 2026-09-23 from `main` at `cff3d527`, read-only, with
the defaults: findings since 2026-09-01, horizons 15 and 60 minutes, a local control of plus or
minus 60 minutes, and 30 rows as the smallest group shown. The command was
`$env:PYTHONPATH="src"; python scripts/score_dimension_states.py`. It took 9 seconds.

Units are T3 distances. `d_*` is the finding's own value minus its local control, `z` is on
`d_range`, and `beat` is the share of rows whose range beat their control. A NEUTRAL row carries
range only.

## Reading, against the answers written before the run

The plan wrote three answers before the numbers existed (step 5). The result is the third one:
**no state shows a wide split.**

- **No directional state reaches an action bin at 60 minutes in the pooled table or in any
  product.** At 15 minutes one per-product cell does: options CONTINUATION on GC, n=44, `d_range` +0.09, z +2.0,
  "action, no side". It sits on the z threshold and is gone at 60 minutes.
- **The side columns are small beside the range they sit in.** The local range is about 0.9 T3 at
  15 minutes and 1.8 T3 at 60. At 60 minutes, pooled, `d_mfe` minus `d_mae` for the six
  directional states is: liquidity BREAKOUT +0.02, options BALANCE -0.01, options CONTINUATION
  -0.05, svi DRIFT_SHORT -0.15, cumulative_delta UNREWARDED -0.18, svi DRIFT_LONG -0.22. So the
  flow states lean against the side they name, at both horizons. This screen tests range and not
  side, so those leans carry no z. They are observed, not an edge.
- **One state is outside flat, and it has no side.** large_trades NEUTRAL shows more range than its
  control: z +4.3 at 15 minutes and +3.1 at 60, holding on ES and NQ separately and not on GC. Its
  control is low, 0.55 T3 against 0.86 for the whole table, so it marks a quiet stretch that then
  gets busier. It cannot vote a side, and under the plan's second answer a single cell is reported
  and not acted on.
- **The z values overstate independence.** Findings arrive every few minutes, so neighbouring rows
  share most of a forward window. The large_trades NEUTRAL z is therefore weaker than it reads,
  and the flat verdicts are not affected, since a smaller z only moves a cell further into flat.
  ⚠️ **Wrong on the cadence, corrected 2026-09-23 the same day.** Findings are hourly per
  instrument and specialist, with a median gap of 60.0 minutes (premise 1 of
  `tasks/edge-screen-round-two-2026-09-23.md`). Rows of one cell on one contract share no 15 minute
  window, and at 60 minutes they abut. What is left is ES and NQ at the same hour moving together,
  which inflates only the pooled z, so the per-product large_trades z of +3.3 stands.

**What it answers for the work order.** No state that the four votable dimensions emit precedes
movement on its own side beyond the local control, at either horizon. A per-state clamp, which is
round two, would have nothing to clamp toward. This is the strongest evidence so far that 80% is
not reachable at the current ladder by reweighting these inputs. It does not say whether a
different input, or a different use of these states, could get there.

🔀 **Reframed by operator ruling 2026-09-23:** 80% was a figure of speech, and the objective is
maximised net expectancy per trade. This screen measured range, not what a trade earns, so it does
not answer that. Round two does: `tasks/edge-screen-round-two-2026-09-23.md`.

## What could not be screened

- **volume_profile: all 1,075 of its findings since 2026-09-01 are degraded**, on
  `developing_va_unimplemented`, so none reaches a table. The plan's DECIDED said its states would
  be reported; they can't be until the profile specialist stops deferring, which
  `tasks/vp-specialist-upgrade-2026-09-21.md` owns. Known before this run:
  `docs/signal-review/2026-09-20/diagnosis.md:24`.
- **Degraded findings on the other five**, of 1,075 each: options 409, svi 380, large_trades 249,
  cumulative_delta 141, liquidity 134. Measured with
  `select specialist_key, degraded, count(*) from booksmart_data.staging_specialist_findings
  where generated_at >= '2026-09-01' group by 1,2`.

## Correction to the plan's premises

Premise rows 80 and 81 say "non-degraded". Row 80's query has no `degraded` filter, so its 2,046
per product counted every finding: today there are 6,450 findings and 4,062 non-degraded. Row 81's
47 for volume_profile REVERSAL can't be non-degraded either, since no volume_profile finding is.
Neither changes the result.

⚠️ **The row 81 half is wrong, corrected the same day.** Row 81 is non-degraded but not date-bounded.
Its 47 volume_profile REVERSAL rows, like its 601 BALANCE and 88 CONTINUATION, span 2026-06-29
to 2026-08-05, the LLM specialist before the mech switch. Since 2026-09-01 every volume_profile
finding is degraded. The query is in `tasks/edge-screen-2026-09-22.md` under the premises table.

## Output, verbatim

```text
findings since 2026-09-01: 6450 read, 4062 kept
dropped before scoring, degraded: 2388
bar series: ESU6 17127, ESZ6 4506, GCZ6 21280, NQU6 16983, NQZ6 4506
units are T3 distances; a NEUTRAL row is range only, so d_mfe and d_mae are blank

# horizon 15 min: 3888 scored
not scored, no complete forward window or no local control: 174

## by specialist and state

| specialist       | state        | bias        | n   | range | ctl  | d_range | z    | beat | d_mfe | d_mae | bin             |
|------------------|--------------|-------------|-----|-------|------|---------|------|------|-------|-------|-----------------|
| cumulative_delta | BALANCED     | NEUTRAL     | 733 | 0.88  | 0.86 | +0.02   | +1.3 | 49%  |       |       | flat            |
| large_trades     | TWO_SIDED    | NEUTRAL     | 636 | 0.86  | 0.87 | -0.00   | -0.2 | 46%  |       |       | flat            |
| options          | BALANCE      | NEUTRAL     | 392 | 0.95  | 0.93 | +0.02   | +1.1 | 46%  |       |       | flat            |
| svi              | NEUTRAL      | NEUTRAL     | 386 | 0.95  | 0.95 | -0.00   | -0.2 | 46%  |       |       | flat            |
| liquidity        | TWO_SIDED    | NEUTRAL     | 353 | 0.80  | 0.78 | +0.02   | +1.0 | 45%  |       |       | flat            |
| liquidity        | BREAKOUT     | directional | 272 | 1.03  | 0.99 | +0.04   | +1.6 | 53%  | +0.06 | -0.02 | flat            |
| liquidity        | BREAKOUT     | NEUTRAL     | 245 | 0.81  | 0.82 | -0.01   | -0.6 | 45%  |       |       | flat            |
| options          | BALANCE      | directional | 138 | 1.00  | 0.97 | +0.03   | +0.8 | 50%  | +0.06 | -0.02 | flat            |
| large_trades     | NEUTRAL      | NEUTRAL     | 124 | 0.68  | 0.55 | +0.13   | +4.3 | 58%  |       |       | action, no side |
| options          | CONTINUATION | directional | 114 | 0.97  | 0.94 | +0.03   | +1.0 | 54%  | -0.00 | +0.03 | flat            |
| svi              | CHOPPY       | NEUTRAL     | 104 | 0.94  | 0.93 | +0.01   | +0.1 | 47%  |       |       | flat            |
| svi              | DRIFT_LONG   | directional | 93  | 0.95  | 0.95 | -0.01   | -0.1 | 43%  | -0.06 | +0.05 | flat            |
| svi              | DRIFT_SHORT  | directional | 92  | 0.90  | 0.88 | +0.02   | +0.5 | 46%  | -0.04 | +0.05 | flat            |
| cumulative_delta | UNREWARDED   | directional | 85  | 0.84  | 0.85 | -0.01   | -0.4 | 45%  | -0.06 | +0.05 | flat            |
| cumulative_delta | DIVERGENT    | NEUTRAL     | 58  | 0.83  | 0.92 | -0.10   | -2.6 | 33%  |       |       | flat            |

## by specialist, state and product

| specialist       | state        | product | bias        | n   | range | ctl  | d_range | z    | beat | d_mfe | d_mae | bin             |
|------------------|--------------|---------|-------------|-----|-------|------|---------|------|------|-------|-------|-----------------|
| cumulative_delta | BALANCED     | GC      | NEUTRAL     | 276 | 1.07  | 1.02 | +0.05   | +1.9 | 55%  |       |       | flat            |
| cumulative_delta | BALANCED     | NQ      | NEUTRAL     | 234 | 0.68  | 0.69 | -0.01   | -0.5 | 46%  |       |       | flat            |
| large_trades     | TWO_SIDED    | ES      | NEUTRAL     | 229 | 0.94  | 0.94 | +0.00   | +0.2 | 42%  |       |       | flat            |
| large_trades     | TWO_SIDED    | NQ      | NEUTRAL     | 227 | 0.67  | 0.69 | -0.03   | -1.5 | 44%  |       |       | flat            |
| cumulative_delta | BALANCED     | ES      | NEUTRAL     | 223 | 0.85  | 0.85 | +0.00   | +0.2 | 44%  |       |       | flat            |
| liquidity        | TWO_SIDED    | ES      | NEUTRAL     | 214 | 0.78  | 0.77 | +0.01   | +0.5 | 44%  |       |       | flat            |
| liquidity        | BREAKOUT     | GC      | directional | 212 | 1.07  | 1.01 | +0.05   | +1.7 | 53%  | +0.08 | -0.02 | flat            |
| options          | BALANCE      | GC      | NEUTRAL     | 185 | 1.09  | 1.05 | +0.03   | +0.9 | 50%  |       |       | flat            |
| large_trades     | TWO_SIDED    | GC      | NEUTRAL     | 180 | 1.01  | 0.99 | +0.02   | +0.6 | 54%  |       |       | flat            |
| svi              | NEUTRAL      | GC      | NEUTRAL     | 166 | 1.14  | 1.08 | +0.06   | +1.5 | 54%  |       |       | flat            |
| options          | BALANCE      | ES      | NEUTRAL     | 156 | 0.81  | 0.81 | +0.00   | +0.0 | 42%  |       |       | flat            |
| liquidity        | BREAKOUT     | NQ      | NEUTRAL     | 145 | 0.64  | 0.65 | -0.00   | -0.1 | 46%  |       |       | flat            |
| svi              | NEUTRAL      | NQ      | NEUTRAL     | 128 | 0.71  | 0.75 | -0.04   | -1.3 | 44%  |       |       | flat            |
| svi              | NEUTRAL      | ES      | NEUTRAL     | 92  | 0.93  | 1.01 | -0.08   | -2.5 | 36%  |       |       | flat            |
| liquidity        | TWO_SIDED    | NQ      | NEUTRAL     | 92  | 0.69  | 0.71 | -0.02   | -0.7 | 42%  |       |       | flat            |
| options          | BALANCE      | GC      | directional | 87  | 1.09  | 1.02 | +0.06   | +1.1 | 51%  | +0.09 | -0.02 | flat            |
| options          | CONTINUATION | ES      | directional | 65  | 0.91  | 0.92 | -0.02   | -0.4 | 46%  | -0.04 | +0.03 | flat            |
| liquidity        | BREAKOUT     | ES      | NEUTRAL     | 54  | 1.07  | 1.16 | -0.10   | -1.4 | 37%  |       |       | flat            |
| options          | BALANCE      | NQ      | NEUTRAL     | 51  | 0.87  | 0.81 | +0.06   | +1.2 | 43%  |       |       | flat            |
| liquidity        | TWO_SIDED    | GC      | NEUTRAL     | 47  | 1.11  | 0.98 | +0.12   | +1.8 | 55%  |       |       | flat            |
| liquidity        | BREAKOUT     | GC      | NEUTRAL     | 46  | 1.03  | 0.99 | +0.05   | +1.0 | 52%  |       |       | flat            |
| large_trades     | NEUTRAL      | GC      | NEUTRAL     | 46  | 0.72  | 0.68 | +0.04   | +0.9 | 48%  |       |       | flat            |
| svi              | DRIFT_SHORT  | GC      | directional | 45  | 0.87  | 0.88 | -0.01   | -0.1 | 49%  | -0.08 | +0.07 | flat            |
| options          | CONTINUATION | GC      | directional | 44  | 1.08  | 0.99 | +0.09   | +2.0 | 61%  | +0.05 | +0.04 | action, no side |
| svi              | CHOPPY       | GC      | NEUTRAL     | 44  | 1.04  | 1.03 | +0.01   | +0.2 | 52%  |       |       | flat            |
| svi              | DRIFT_LONG   | GC      | directional | 43  | 1.09  | 1.08 | +0.00   | +0.0 | 42%  | -0.08 | +0.08 | flat            |
| liquidity        | BREAKOUT     | NQ      | directional | 42  | 0.82  | 0.83 | -0.01   | -0.3 | 52%  | -0.06 | +0.05 | flat            |
| large_trades     | NEUTRAL      | ES      | NEUTRAL     | 42  | 0.68  | 0.49 | +0.19   | +3.3 | 64%  |       |       | action, no side |
| large_trades     | NEUTRAL      | NQ      | NEUTRAL     | 36  | 0.63  | 0.44 | +0.19   | +3.3 | 64%  |       |       | action, no side |
| options          | BALANCE      | ES      | directional | 36  | 0.83  | 0.84 | -0.00   | -0.0 | 47%  | +0.03 | -0.03 | flat            |
| cumulative_delta | DIVERGENT    | ES      | NEUTRAL     | 36  | 0.86  | 0.94 | -0.08   | -1.6 | 31%  |       |       | flat            |
| svi              | CHOPPY       | NQ      | NEUTRAL     | 35  | 0.71  | 0.71 | +0.00   | +0.0 | 46%  |       |       | flat            |
| cumulative_delta | UNREWARDED   | NQ      | directional | 35  | 0.74  | 0.75 | -0.01   | -0.4 | 46%  | -0.11 | +0.10 | flat            |

# horizon 60 min: 3613 scored
not scored, no complete forward window or no local control: 449

## by specialist and state

| specialist       | state        | bias        | n   | range | ctl  | d_range | z    | beat | d_mfe | d_mae | bin             |
|------------------|--------------|-------------|-----|-------|------|---------|------|------|-------|-------|-----------------|
| cumulative_delta | BALANCED     | NEUTRAL     | 682 | 1.87  | 1.85 | +0.03   | +1.1 | 47%  |       |       | flat            |
| large_trades     | TWO_SIDED    | NEUTRAL     | 592 | 1.87  | 1.84 | +0.03   | +1.1 | 47%  |       |       | flat            |
| svi              | NEUTRAL      | NEUTRAL     | 364 | 2.04  | 2.01 | +0.03   | +0.8 | 42%  |       |       | flat            |
| options          | BALANCE      | NEUTRAL     | 360 | 2.00  | 1.97 | +0.04   | +1.0 | 52%  |       |       | flat            |
| liquidity        | TWO_SIDED    | NEUTRAL     | 329 | 1.67  | 1.67 | -0.00   | -0.0 | 47%  |       |       | flat            |
| liquidity        | BREAKOUT     | directional | 252 | 2.08  | 2.06 | +0.02   | +0.4 | 49%  | +0.02 | -0.00 | flat            |
| liquidity        | BREAKOUT     | NEUTRAL     | 220 | 1.76  | 1.76 | +0.01   | +0.2 | 44%  |       |       | flat            |
| options          | BALANCE      | directional | 131 | 2.00  | 2.06 | -0.06   | -1.1 | 43%  | -0.03 | -0.02 | flat            |
| large_trades     | NEUTRAL      | NEUTRAL     | 110 | 1.23  | 1.14 | +0.09   | +3.1 | 67%  |       |       | action, no side |
| options          | CONTINUATION | directional | 109 | 2.04  | 2.01 | +0.03   | +0.5 | 45%  | -0.01 | +0.04 | flat            |
| svi              | CHOPPY       | NEUTRAL     | 99  | 1.90  | 1.90 | -0.00   | -0.0 | 47%  |       |       | flat            |
| svi              | DRIFT_LONG   | directional | 89  | 1.94  | 1.96 | -0.02   | -0.5 | 49%  | -0.12 | +0.10 | flat            |
| svi              | DRIFT_SHORT  | directional | 88  | 1.83  | 1.84 | -0.01   | -0.1 | 43%  | -0.08 | +0.07 | flat            |
| cumulative_delta | UNREWARDED   | directional | 80  | 1.73  | 1.76 | -0.04   | -0.7 | 46%  | -0.11 | +0.07 | flat            |
| cumulative_delta | DIVERGENT    | NEUTRAL     | 50  | 1.76  | 1.76 | -0.00   | -0.0 | 44%  |       |       | flat            |

## by specialist, state and product

| specialist       | state        | product | bias        | n   | range | ctl  | d_range | z    | beat | d_mfe | d_mae | bin             |
|------------------|--------------|---------|-------------|-----|-------|------|---------|------|------|-------|-------|-----------------|
| cumulative_delta | BALANCED     | GC      | NEUTRAL     | 263 | 2.21  | 2.17 | +0.04   | +0.9 | 51%  |       |       | flat            |
| large_trades     | TWO_SIDED    | ES      | NEUTRAL     | 214 | 2.00  | 1.98 | +0.01   | +0.4 | 50%  |       |       | flat            |
| cumulative_delta | BALANCED     | NQ      | NEUTRAL     | 212 | 1.49  | 1.48 | +0.01   | +0.3 | 40%  |       |       | flat            |
| large_trades     | TWO_SIDED    | NQ      | NEUTRAL     | 207 | 1.45  | 1.45 | -0.00   | -0.0 | 40%  |       |       | flat            |
| cumulative_delta | BALANCED     | ES      | NEUTRAL     | 207 | 1.84  | 1.82 | +0.02   | +0.6 | 49%  |       |       | flat            |
| liquidity        | TWO_SIDED    | ES      | NEUTRAL     | 204 | 1.63  | 1.62 | +0.02   | +0.5 | 50%  |       |       | flat            |
| liquidity        | BREAKOUT     | GC      | directional | 201 | 2.15  | 2.12 | +0.02   | +0.5 | 52%  | +0.04 | -0.01 | flat            |
| options          | BALANCE      | GC      | NEUTRAL     | 176 | 2.27  | 2.23 | +0.05   | +0.8 | 52%  |       |       | flat            |
| large_trades     | TWO_SIDED    | GC      | NEUTRAL     | 171 | 2.22  | 2.14 | +0.07   | +1.3 | 53%  |       |       | flat            |
| svi              | NEUTRAL      | GC      | NEUTRAL     | 158 | 2.33  | 2.31 | +0.01   | +0.2 | 46%  |       |       | flat            |
| options          | BALANCE      | ES      | NEUTRAL     | 141 | 1.71  | 1.70 | +0.01   | +0.1 | 51%  |       |       | flat            |
| liquidity        | BREAKOUT     | NQ      | NEUTRAL     | 133 | 1.39  | 1.36 | +0.03   | +0.9 | 44%  |       |       | flat            |
| svi              | NEUTRAL      | NQ      | NEUTRAL     | 121 | 1.60  | 1.55 | +0.05   | +1.2 | 40%  |       |       | flat            |
| svi              | NEUTRAL      | ES      | NEUTRAL     | 85  | 2.12  | 2.10 | +0.02   | +0.2 | 38%  |       |       | flat            |
| options          | BALANCE      | GC      | directional | 83  | 2.11  | 2.19 | -0.09   | -1.2 | 45%  | -0.02 | -0.07 | flat            |
| liquidity        | TWO_SIDED    | NQ      | NEUTRAL     | 79  | 1.55  | 1.57 | -0.02   | -0.4 | 38%  |       |       | flat            |
| options          | CONTINUATION | ES      | directional | 63  | 2.07  | 2.02 | +0.05   | +0.6 | 43%  | -0.04 | +0.09 | flat            |
| liquidity        | TWO_SIDED    | GC      | NEUTRAL     | 46  | 2.03  | 2.08 | -0.05   | -0.5 | 43%  |       |       | flat            |
| large_trades     | NEUTRAL      | GC      | NEUTRAL     | 45  | 1.41  | 1.40 | +0.01   | +0.2 | 51%  |       |       | flat            |
| liquidity        | BREAKOUT     | ES      | NEUTRAL     | 44  | 2.56  | 2.60 | -0.04   | -0.3 | 45%  |       |       | flat            |
| liquidity        | BREAKOUT     | GC      | NEUTRAL     | 43  | 2.12  | 2.14 | -0.03   | -0.3 | 44%  |       |       | flat            |
| svi              | DRIFT_SHORT  | GC      | directional | 43  | 1.84  | 1.80 | +0.04   | +0.5 | 49%  | -0.06 | +0.09 | flat            |
| options          | BALANCE      | NQ      | NEUTRAL     | 43  | 1.87  | 1.79 | +0.08   | +1.0 | 56%  |       |       | flat            |
| svi              | DRIFT_LONG   | GC      | directional | 42  | 2.19  | 2.20 | -0.02   | -0.2 | 52%  | -0.15 | +0.14 | flat            |
| svi              | CHOPPY       | GC      | NEUTRAL     | 42  | 2.15  | 2.15 | +0.00   | +0.0 | 55%  |       |       | flat            |
| options          | CONTINUATION | GC      | directional | 41  | 2.07  | 2.05 | +0.02   | +0.2 | 49%  | -0.01 | +0.02 | flat            |
| liquidity        | BREAKOUT     | NQ      | directional | 39  | 1.63  | 1.66 | -0.04   | -0.6 | 38%  | -0.12 | +0.08 | flat            |
| svi              | CHOPPY       | NQ      | NEUTRAL     | 35  | 1.35  | 1.42 | -0.06   | -0.8 | 31%  |       |       | flat            |
| options          | BALANCE      | ES      | directional | 34  | 1.82  | 1.78 | +0.04   | +0.6 | 47%  | +0.01 | +0.03 | flat            |
| large_trades     | NEUTRAL      | ES      | NEUTRAL     | 34  | 1.16  | 0.99 | +0.17   | +2.9 | 74%  |       |       | action, no side |
| large_trades     | NEUTRAL      | NQ      | NEUTRAL     | 31  | 1.05  | 0.92 | +0.14   | +2.5 | 84%  |       |       | action, no side |
| cumulative_delta | UNREWARDED   | NQ      | directional | 31  | 1.48  | 1.50 | -0.02   | -0.3 | 48%  | -0.23 | +0.21 | flat            |
```
