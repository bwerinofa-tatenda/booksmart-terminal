# Axis-R replay over the continuation panels, 2026-09-22

The gate on work-order item 2. Before any code, the question was whether removing the p95 delta
floor from the mech divergence read changes anything at all. It changes a great deal, and it
changes it by a route the design questions did not cover.

Script: `divergence_replay.sql`, in this directory. Run:

```powershell
Get-Content "tasks\signal-diagnosis-2026-09-20\divergence_replay.sql" -Raw |
  docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -f -
```

Population: the 31 `CONTINUATION_UP` / `CONTINUATION_DOWN` panels in
`booksmart_data.staging_mech_directives` since `2026-09-14T16:35:00Z`. The panel persists none of
its own delta inputs, so the replay rebuilds them from `public.delta_metrics` and
`public.minute_bars`, reproducing `indicators/delta/reward.py` `axis_r_verdict` and
`feeds/bars/returns.py` `BarReturnsProvider.get_returns`.

## How many continuations would read DIVERGENT

| Configuration | Panels of 31 |
|---|---|
| Control, today's rules: floor on, 5m to 8h | **2** |
| (a) floor off, 5m to 8h | **21** |
| (b) floor on, 5m to 30m | **1** |
| (c) floor off, 5m to 30m | **14** |
| (c) plus 1h, floor off, 5m to 1h | **16** |

The floor is the whole of it. All 217 timeframe rows (31 panels by 7 timeframes) were evaluable:
no row was lost to a missing delta, a missing anchor bar, thin coverage, stale bars, or a short
span. Of those 217 verdicts, **47 clear the delta floor and 170 do not**, so today's classifier
discards 78% of the readings it computed.

## Which timeframe carries the divergence

| Timeframe | DIVERGENT | of which below floor | evaluable |
|---|---|---|---|
| 5m | 6 | 5 | 31 |
| 10m | 6 | 6 | 31 |
| 15m | 6 | 6 | 31 |
| 30m | 5 | 5 | 31 |
| 1h | 7 | 7 | 31 |
| 4h | 6 | 6 | 31 |
| 8h | 8 | 7 | 31 |

44 divergent timeframe rows across 31 panels, of which 42 sit below their floor.

**1h earns its place.** Cutting the long end takes the count from 21 to 14; adding 1h back takes it
to 16, so 1h flags two panels that no shorter timeframe flags. It is also not covered by the
prohibition in `skills/specialists/cumulative_delta.md:85`, which names 4h and 8h and is about the
delta that survives a session boundary. 8h is the largest single contributor at 8 rows and is
exactly what that line forbids reading as a divergence.

## The control disagrees on 2 of 31, and that is the error bar

A panel the replay calls above-floor DIVERGENT could not have been a continuation, because
`CONTINUATION_*` requires `not r3_raw`. Two panels break that, so the reconstruction is wrong on
about 6.5% of rows and every count above carries that error.

| Panel | Instrument | Timeframe | delta | returns points |
|---|---|---|---|---|
| 3151 | ESZ6 | 5m | +282 | -0.5 |
| 3212 | NQZ6 | 8h | -2556 | +32.5 |

3151 is marginal in both directions: 282 against a floor of 200, and half a point of return. A
delta row up to 120 seconds stale is enough to produce it. 3212 is a real 8h divergence well above
floor, and the likeliest cause is the one input that cannot be recovered: `window_fill_pct` is
persisted nowhere, the replay assumes it passes, and an 8h window at 05:00Z on a Tuesday is a
plausible place for it to fail. Every count above is therefore an **upper** bound.

## The finding the design questions did not cover

Un-blinding the divergence does not merely trip R3. It removes the panel from the continuation
branch before R3 is read.

Measured over all 426 panels in the window, delta state against `flow_agreement`:

| Delta state | COHERENT | INCONCLUSIVE | INTERNAL_DISAGREE | WARMING |
|---|---|---|---|---|
| BALANCED | 39 | 124 | 0 | 206 |
| DIVERGENT | **0** | 16 | 0 | 2 |
| TRENDING | 7 | 0 | 3 | 1 |
| UNREWARDED | 24 | 0 | 1 | 3 |

Zero of 18 DIVERGENT panels are COHERENT, and `CONTINUATION_UP` requires
`flow_agreement == "COHERENT"` (`ai/mech_directive.py:885-893`). The mechanism is B1:
`_COUNTER_STATES` lists `cumulative_delta: DIVERGENT` (`ai/specialists/fusion.py:76-78`), the mech
classifier publishes DIVERGENT with bias NEUTRAL, and `_counter_state_blocks` collapses any panel
whose counter leg is bias-neutral (`fusion.py:107-111`).

So an implementation that only relaxes R3 would still lose the continuation. On these numbers it
would lose 14 to 21 of 31, which is the emission cut the standing instruction forbids. The fix has
to keep the new, far more frequent divergence out of `_COUNTER_STATES` and route it to conviction
instead.

## The SVI half is mostly closed by work-order item 1

Half the window's panels carry a degraded SVI leg: `stale_clock` 198 of 426, `warmup` 14, and a
degraded leg is excluded from the counter-state test at `fusion.py:87-88`. ABSORBING firing once in
426 is downstream of that rather than a fact about absorption.

Splitting by instrument and by the 09-21 repoint:

| Instrument | Era | stale_clock | warmup | ok | total |
|---|---|---|---|---|---|
| ESU6:CME | pre | 78 | 5 | 19 | 102 |
| ESZ6:CME | post | 15 | 0 | 24 | 39 |
| NQU6:CME | pre | 81 | 5 | 16 | 102 |
| NQZ6:CME | post | 5 | 0 | 34 | 39 |
| GCZ6:COMEX | pre | 14 | 4 | 85 | 103 |
| GCZ6:COMEX | post | 4 | 0 | 35 | 39 |

The dying U6 contract stalled the volume clock on 76% and 79% of panels. After the repoint the rate
is 38% on ES, 13% on NQ and 10% on GC. What is left is a residual on ES, not the systemic defect
item 4 described, and it is small enough that its cause has to be measured before anything is
changed.
