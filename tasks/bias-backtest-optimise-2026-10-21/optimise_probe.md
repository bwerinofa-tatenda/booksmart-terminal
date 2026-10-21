## 0. Base, GC + NQ, reproduces the dashboard

| case | n | net $ | return | max DD | total R | disc R (n) | hold R (n) |
|---|---|---|---|---|---|---|---|
| base, GC + NQ | 243 | +3,284 | +32.8% | 7.7% | +29.9 | +30.6 (127) | -0.7 (116) |

## 1. Durations (minutes, fill to exit)

- winners, whole position: n 118, mode 10-20 min (16 of 118), p25 24, median 44, p75 72
- losers, whole position: n 125, mode 10-20 min (29 of 125), p25 10, median 21, p75 37
- fill to TP1: n 105, mode 10-20 min (23 of 105), p25 12, median 28, p75 40
- fill to full stop: n 93, mode 10-20 min (28 of 93), p25 10, median 19, p75 32
- TP1 within 15 min: 35 of 105; full stop within 15 min: 39 of 93
- TP1 within 30 min: 58 of 105; full stop within 30 min: 66 of 93
- TP1 within 60 min: 92 of 105; full stop within 60 min: 88 of 93
- TP1 within 90 min: 101 of 105; full stop within 90 min: 92 of 93

## 2. Path before the first half exits (in R of the stop distance)

Stop = 1.5 ATR; TP1 = 2 ATR = 1.33R; TP2 = 3 ATR = 2.0R. Full stops 93, TP1 hits 105.

- full stops that first reached +0.25R: 60 of 93
- full stops that first reached +0.5R: 38 of 93
- full stops that first reached +0.75R: 18 of 93
- full stops that first reached +1.0R: 4 of 93
- TP1 winners that first went -0.25R against: 56 of 105
- TP1 winners that first went -0.5R against: 29 of 105
- TP1 winners that first went -0.75R against: 13 of 105
- all trades reaching +0.5R before the first half exits: 168 of 243
- all trades reaching +1.0R before the first half exits: 121 of 243
- all trades reaching +1.33R before the first half exits: 105 of 243
- all trades reaching +2.0R before the first half exits: 1 of 243
- two-candle extreme + 1 tick, distance from entry in R: p25 61, median 88, p75 111 (in hundredths of R)
- TP1 winners that went beyond the two-candle extreme first: 12 of 105
- full stops where the two-candle stop is tighter than 1.5 ATR: 53 of 93

## 3. Breakeven armed at +X R before TP1 (estimate on the same trades)

| trigger | trades changed | stops turned to scratch | TP1 winners turned to scratch | delta R | disc | hold |
|---|---|---|---|---|---|---|
| +0.5R | 91 | 38 | 33 | -1.8 | -6.8 | +5.0 |
| +0.75R | 52 | 18 | 21 | -10.0 | -10.0 | +0.0 |
| +1.0R | 23 | 4 | 9 | -7.7 | -5.7 | -2.0 |

## 4. Time stop at N minutes if TP1 hasn't filled (estimate on the same trades)

| N | trades cut | their actual R | R if cut | delta R | disc | hold |
|---|---|---|---|---|---|---|
| 30 | 101 | +28.9 | +22.6 | -6.3 | -13.8 | +7.5 |
| 60 | 29 | +9.6 | +7.3 | -2.3 | -1.7 | -0.6 |
| 90 | 10 | +4.3 | +2.4 | -1.9 | -1.8 | -0.2 |
| 120 | 5 | +3.2 | +1.3 | -1.9 | -1.7 | -0.2 |

## 5. Loss limits, through the engine (GC + NQ)

| case | n | net $ | return | max DD | total R | disc R (n) | hold R (n) |
|---|---|---|---|---|---|---|---|
| 3 losses / -3R a session (base) | 243 | +3,284 | +32.8% | 7.7% | +29.9 | +30.6 (127) | -0.7 (116) |
| no limit | 633 | -3,592 | -35.9% | 46.7% | -14.1 | +6.7 (305) | -20.8 (328) |
| 3 / -3R per phase (Asia, London, US) | 517 | -535 | -5.4% | 33.2% | +7.4 | +24.5 (247) | -17.2 (270) |
| 2 / -2R per phase | 391 | -1,314 | -13.1% | 27.0% | -4.5 | +7.8 (187) | -12.3 (204) |
| 2 / -2R a session | 147 | +545 | +5.4% | 16.1% | +2.3 | +6.3 (73) | -4.0 (74) |
- no limit, Asia fills: n 237, total R +8.7, disc +13.5, hold -4.8
- no limit, London fills: n 191, total R +1.2, disc +11.9, hold -10.7
- no limit, US fills: n 205, total R -24.1, disc -18.8, hold -5.3

## 6. Add-ons case: the add legs alone, by state of the first entry

- before TP1: adds 54, net $-606, -5.6R (disc -1.5, hold -4.2)
- after TP1 (first entry at breakeven): adds 29, net $+2,119, +12.2R (disc +10.1, hold +2.0)

## 7. 1R in dollars at 2 micros (stop distance x point value x 2)

- GC: p25 93, median 111, p75 138, min 33, max 408
- NQ: p25 92, median 118, p75 148, min 52, max 280
- constant risk of $121 a trade (the mean 1R above), fractional size allowed: return +36.2%, max DD 7.7%
