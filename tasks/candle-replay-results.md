# Candle replay

- ES: 38 signals, 2026-09-01 09:10Z to 2026-09-25 20:50Z; 38 trading dates and 51498 one-minute bars loaded.
- GC: 54 signals, 2026-09-02 02:10Z to 2026-09-25 15:10Z; 38 trading dates and 52042 one-minute bars loaded.
- NQ: 76 signals, 2026-09-01 06:10Z to 2026-09-25 09:50Z; 38 trading dates and 51460 one-minute bars loaded.

## ES

| group | signals | right | wrong | right share of resolved |
|---|---|---|---|---|
| all | 38 | 12 | 26 | 32% |
| with a candle payload | 38 | 12 | 26 | 32% |
| H12 denies | 8 | 2 | 6 | 25% |
| H12 keeps | 30 | 10 | 20 | 33% |
| 30m vote with | 13 | 8 | 5 | 62% |
| 30m vote against | 12 | 3 | 9 | 25% |
| 30m vote none | 13 | 1 | 12 | 8% |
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
- The 30m vote lifts the tier clamp on 7 of 29 signals with a stored panel count (9 without one). E1, P1 and B1 also read the counts and are not replayed.
- 4h with minus 4h against, right share, in binomial standard errors: -0.33.

## GC

| group | signals | right | wrong | right share of resolved |
|---|---|---|---|---|
| all | 54 | 12 | 42 | 22% |
| with a candle payload | 54 | 12 | 42 | 22% |
| H12 denies | 7 | 1 | 6 | 14% |
| H12 keeps | 47 | 11 | 36 | 23% |
| 30m vote with | 27 | 7 | 20 | 26% |
| 30m vote against | 19 | 3 | 16 | 16% |
| 30m vote none | 8 | 2 | 6 | 25% |
| 1h lean with | 40 | 10 | 30 | 25% |
| 1h lean against | 5 | 0 | 5 | 0% |
| 1h lean none | 9 | 2 | 7 | 22% |
| 4h lean with | 16 | 4 | 12 | 25% |
| 4h lean against | 21 | 4 | 17 | 19% |
| 4h lean none | 17 | 4 | 13 | 24% |
| daily lean with | 21 | 5 | 16 | 24% |
| daily lean against | 10 | 2 | 8 | 20% |
| daily lean none | 23 | 5 | 18 | 22% |

- H12 denies 7 of 54; 47 would have been emitted.
- The 30m vote lifts the tier clamp on 4 of 36 signals with a stored panel count (18 without one). E1, P1 and B1 also read the counts and are not replayed.
- 4h with minus 4h against, right share, in binomial standard errors: 0.43.

## NQ

| group | signals | right | wrong | right share of resolved |
|---|---|---|---|---|
| all | 76 | 19 | 57 | 25% |
| with a candle payload | 76 | 19 | 57 | 25% |
| H12 denies | 17 | 4 | 13 | 24% |
| H12 keeps | 59 | 15 | 44 | 25% |
| 30m vote with | 34 | 7 | 27 | 21% |
| 30m vote against | 27 | 9 | 18 | 33% |
| 30m vote none | 15 | 3 | 12 | 20% |
| 1h lean with | 34 | 9 | 25 | 26% |
| 1h lean against | 27 | 7 | 20 | 26% |
| 1h lean none | 15 | 3 | 12 | 20% |
| 4h lean with | 44 | 11 | 33 | 25% |
| 4h lean against | 20 | 7 | 13 | 35% |
| 4h lean none | 12 | 1 | 11 | 8% |
| daily lean with | 38 | 11 | 27 | 29% |
| daily lean against | 31 | 8 | 23 | 26% |
| daily lean none | 7 | 0 | 7 | 0% |

- H12 denies 17 of 76; 59 would have been emitted.
- The 30m vote lifts the tier clamp on 18 of 50 signals with a stored panel count (26 without one). E1, P1 and B1 also read the counts and are not replayed.
- 4h with minus 4h against, right share, in binomial standard errors: -0.80.

## pooled

| group | signals | right | wrong | right share of resolved |
|---|---|---|---|---|
| all | 168 | 43 | 125 | 26% |
| with a candle payload | 168 | 43 | 125 | 26% |
| H12 denies | 32 | 7 | 25 | 22% |
| H12 keeps | 136 | 36 | 100 | 26% |
| 30m vote with | 74 | 22 | 52 | 30% |
| 30m vote against | 58 | 15 | 43 | 26% |
| 30m vote none | 36 | 6 | 30 | 17% |
| 1h lean with | 89 | 25 | 64 | 28% |
| 1h lean against | 41 | 9 | 32 | 22% |
| 1h lean none | 38 | 9 | 29 | 24% |
| 4h lean with | 82 | 21 | 61 | 26% |
| 4h lean against | 50 | 14 | 36 | 28% |
| 4h lean none | 36 | 8 | 28 | 22% |
| daily lean with | 78 | 23 | 55 | 29% |
| daily lean against | 58 | 14 | 44 | 24% |
| daily lean none | 32 | 6 | 26 | 19% |

- H12 denies 32 of 168; 136 would have been emitted.
- The 30m vote lifts the tier clamp on 29 of 115 signals with a stored panel count (53 without one). E1, P1 and B1 also read the counts and are not replayed.
- 4h with minus 4h against, right share, in binomial standard errors: -0.30.

