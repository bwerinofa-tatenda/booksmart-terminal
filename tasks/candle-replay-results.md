# Candle replay

- ES: 38 signals, 2026-09-01 09:10Z to 2026-09-25 20:50Z; 38 trading dates and 51498 one-minute bars loaded.
- GC: 56 signals, 2026-09-02 02:10Z to 2026-09-28 03:00Z; 41 trading dates and 53892 one-minute bars loaded.
- NQ: 82 signals, 2026-09-01 06:10Z to 2026-09-28 02:10Z; 41 trading dates and 54625 one-minute bars loaded.

The population is emitted signals only: a candidate the vote would have lifted past `MECH_WAIT` or a gate is not in it, and a signal it would have closed to WAIT is scored as emitted.

## ES

| group | signals | right | wrong | right share of resolved |
|---|---|---|---|---|
| all | 38 | 12 | 26 | 32% |
| with a candle payload | 38 | 12 | 26 | 32% |
| H12 denies | 8 | 2 | 6 | 25% |
| H12 keeps | 30 | 10 | 20 | 33% |
| 30m vote at the panel: with | 15 | 4 | 11 | 27% |
| 30m vote at the panel: against | 12 | 3 | 9 | 25% |
| 30m vote at the panel: none | 11 | 5 | 6 | 45% |
| no panel before the signal | 0 | 0 | 0 | n/a |
| 1h lean with | 15 | 6 | 9 | 40% |
| 1h lean against | 9 | 2 | 7 | 22% |
| 1h lean none | 14 | 4 | 10 | 29% |
| 4h lean with | 22 | 6 | 16 | 27% |
| 4h lean against | 9 | 3 | 6 | 33% |
| 4h lean none | 7 | 3 | 4 | 43% |
| daily lean with | 19 | 7 | 12 | 37% |
| daily lean against | 17 | 4 | 13 | 24% |
| daily lean none | 2 | 1 | 1 | 50% |

- H12 denies 8 of 38; 30 would have been emitted.
- The 30m vote, read at the panel each signal used, raises the tier clamp on 14 and lowers it on 2 of 38 signals with a panel (0 without one). The stored `panel_aligned` matches the panel's own count on 29 of the 29 that carry one. E1, P1 and B1 also read the counts and are not replayed.
- 4h with minus 4h against, right share, in binomial standard errors: -0.33.

## GC

| group | signals | right | wrong | right share of resolved |
|---|---|---|---|---|
| all | 56 | 13 | 42 | 24% |
| with a candle payload | 56 | 13 | 42 | 24% |
| H12 denies | 7 | 1 | 6 | 14% |
| H12 keeps | 49 | 12 | 36 | 25% |
| 30m vote at the panel: with | 25 | 6 | 19 | 24% |
| 30m vote at the panel: against | 9 | 1 | 8 | 11% |
| 30m vote at the panel: none | 22 | 6 | 15 | 29% |
| no panel before the signal | 0 | 0 | 0 | n/a |
| 1h lean with | 40 | 10 | 30 | 25% |
| 1h lean against | 5 | 0 | 5 | 0% |
| 1h lean none | 11 | 3 | 7 | 30% |
| 4h lean with | 18 | 5 | 12 | 29% |
| 4h lean against | 21 | 4 | 17 | 19% |
| 4h lean none | 17 | 4 | 13 | 24% |
| daily lean with | 21 | 5 | 16 | 24% |
| daily lean against | 10 | 2 | 8 | 20% |
| daily lean none | 25 | 6 | 18 | 25% |

- H12 denies 7 of 56; 49 would have been emitted.
- The 30m vote, read at the panel each signal used, raises the tier clamp on 6 and lowers it on 4 of 56 signals with a panel (0 without one). The stored `panel_aligned` matches the panel's own count on 38 of the 38 that carry one. E1, P1 and B1 also read the counts and are not replayed.
- 4h with minus 4h against, right share, in binomial standard errors: 0.74.

## NQ

| group | signals | right | wrong | right share of resolved |
|---|---|---|---|---|
| all | 82 | 20 | 62 | 24% |
| with a candle payload | 82 | 20 | 62 | 24% |
| H12 denies | 17 | 4 | 13 | 24% |
| H12 keeps | 65 | 16 | 49 | 25% |
| 30m vote at the panel: with | 38 | 8 | 30 | 21% |
| 30m vote at the panel: against | 21 | 7 | 14 | 33% |
| 30m vote at the panel: none | 23 | 5 | 18 | 22% |
| no panel before the signal | 0 | 0 | 0 | n/a |
| 1h lean with | 40 | 10 | 30 | 25% |
| 1h lean against | 27 | 7 | 20 | 26% |
| 1h lean none | 15 | 3 | 12 | 20% |
| 4h lean with | 45 | 12 | 33 | 27% |
| 4h lean against | 25 | 7 | 18 | 28% |
| 4h lean none | 12 | 1 | 11 | 8% |
| daily lean with | 38 | 11 | 27 | 29% |
| daily lean against | 37 | 9 | 28 | 24% |
| daily lean none | 7 | 0 | 7 | 0% |

- H12 denies 17 of 82; 65 would have been emitted.
- The 30m vote, read at the panel each signal used, raises the tier clamp on 32 and lowers it on 0 of 82 signals with a panel (0 without one). The stored `panel_aligned` matches the panel's own count on 56 of the 56 that carry one. E1, P1 and B1 also read the counts and are not replayed.
- 4h with minus 4h against, right share, in binomial standard errors: -0.12.

## Pooled

| group | signals | right | wrong | right share of resolved |
|---|---|---|---|---|
| all | 176 | 45 | 130 | 26% |
| with a candle payload | 176 | 45 | 130 | 26% |
| H12 denies | 32 | 7 | 25 | 22% |
| H12 keeps | 144 | 38 | 105 | 27% |
| 30m vote at the panel: with | 78 | 18 | 60 | 23% |
| 30m vote at the panel: against | 42 | 11 | 31 | 26% |
| 30m vote at the panel: none | 56 | 16 | 39 | 29% |
| no panel before the signal | 0 | 0 | 0 | n/a |
| 1h lean with | 95 | 26 | 69 | 27% |
| 1h lean against | 41 | 9 | 32 | 22% |
| 1h lean none | 40 | 10 | 29 | 26% |
| 4h lean with | 85 | 23 | 61 | 27% |
| 4h lean against | 55 | 14 | 41 | 25% |
| 4h lean none | 36 | 8 | 28 | 22% |
| daily lean with | 78 | 23 | 55 | 29% |
| daily lean against | 64 | 15 | 49 | 23% |
| daily lean none | 34 | 7 | 26 | 21% |

- H12 denies 32 of 176; 144 would have been emitted.
- The 30m vote, read at the panel each signal used, raises the tier clamp on 52 and lowers it on 6 of 176 signals with a panel (0 without one). The stored `panel_aligned` matches the panel's own count on 123 of the 123 that carry one. E1, P1 and B1 also read the counts and are not replayed.
- 4h with minus 4h against, right share, in binomial standard errors: 0.25.

