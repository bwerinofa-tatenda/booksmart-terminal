# Per-emission review, all products, 2026-09-13

EP ids 497, 498, 499, 510, 511, 512, 524, 530, 531, 533, 534, 535, 536, 537, 538; source
artefacts at commits `780af280` (scores, capture) and `9d464c0d` (index).

| id | code | product side | sent (UTC) | level | conviction / threshold | episode type | lag (min) | 60-min race | 240-min race | side first at 240 | MFE / MAE at 240 (T3 units) | burst |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 497 | EP080926NY1 | ES LONG | 09-08 15:48 | 7698.75 | 0.4491 / 0.40 | LOADING_AGGRESSIVE | 15 | DOWN | DOWN | no | 0.77 / 2.57 | 498, 499 |
| 498 | EP080926NY2 | ES LONG | 09-08 15:52 | 7698.50 | 0.5167 / 0.40 | LOADING_AGGRESSIVE | 17 | DOWN | DOWN | no | 0.67 / 2.67 | 497, 499 |
| 499 | EP080926NY3 | ES LONG | 09-08 16:00 | 7696.00 | 0.566 / 0.40 | LOADING_AGGRESSIVE | 20 | NEITHER | UP | yes | 1.17 / 2.77 | 497, 498 |
| 510 | EP090926NY1 | ES SHORT | 09-09 16:41 | 7633.75 | 0.4291 / 0.40 | LOADING_AGGRESSIVE | 22 | UP | UP | no | 0.30 / 1.53 | 511 |
| 511 | EP090926NY2 | ES SHORT | 09-09 16:54 | 7636.50 | 0.4419 / 0.40 | LOADING_AGGRESSIVE | 28 | NEITHER | UP | no | 0.67 / 1.10 | 510 |
| 512 | EP090926NY3 | ES SHORT | 09-09 20:01 | 7648.00 | 0.4541 / 0.40 | LOADING_AGGRESSIVE | 17 | UNSCORABLE (caveat 1) | UP | no | 0.33 / 1.07 | none |
| 524 | EP100926NY1 | GC SHORT | 09-10 14:43 | 4410.00 | 0.3696 / 0.36 | BREAK_ACCEPT | 12 | UP | UP | no | 2.99 / 1.54 | none |
| 530 | EP110926ASIA1 | GC LONG | 09-11 00:45 | 4362.00 | 0.361 / 0.36 | BREAK_ACCEPT | 0 | UP | UP | yes | 1.22 / 3.14 | none |
| 531 | EP110926ASIA2 | GC LONG | 09-11 01:36 | 4372.00 | 0.396 / 0.36 | BREAK_ACCEPT | 0 | DOWN | DOWN | no | 1.06 / 3.40 | none |
| 533 | EP110926LON1 | ES LONG | 09-11 12:43 | 7628.25 | 0.4705 / 0.40 | LOADING_AGGRESSIVE | 12 | UP | UP | yes | 4.90 / 0.27 | 534 |
| 534 | EP110926LON2 | ES LONG | 09-11 12:50 | 7628.25 | 0.547 / 0.40 | LOADING_AGGRESSIVE | 18 | UP | UP | yes | 3.03 / 1.00 | 533, 535 |
| 535 | EP110926LON3 | ES LONG | 09-11 13:00 | 7654.00 | 0.4752 / 0.40 | BREAK_ACCEPT | 4 | DOWN | DOWN | no | 0.03 / 3.80 | 534, 536, 537, 538 |
| 536 | EP110926NY1 | ES LONG | 09-11 13:08 | 7676.25 | 0.4979 / 0.40 | LOADING_AGGRESSIVE | 8 | DOWN | DOWN | no | 1.27 / 2.57 | 535, 537, 538 |
| 537 | EP110926NY2 | ES SHORT | 09-11 13:09 | 7681.00 | 0.4366 / 0.40 | LOADING_AGGRESSIVE | 9 | DOWN | DOWN | yes | 2.70 / 1.13 | 535, 536, 538 |
| 538 | EP110926NY3 | ES SHORT | 09-11 13:11 | 7680.50 | 0.4732 / 0.40 | LOADING_AGGRESSIVE | 10 | DOWN | DOWN | yes | 2.40 / 1.43 | 535, 536, 537 |

## Emission cohort

Copied from `scores.md` §3.

| horizon | n | decided | named side first | NEITHER | AMBIGUOUS | UNSCORABLE | median MFE pts | median MAE pts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 60 min | 15 | 12 | 42% | 2 | 0 | 1 | 5.25 | 8.50 |
| 240 min | 15 | 15 | 40% | 0 | 0 | 0 | 9.50 | 13.90 |

## Counts

Computed by `extract_ep.py` from the 15 rows above.

- Rows by product and side: ES LONG 7 of 15, ES SHORT 5 of 15, GC LONG 2 of 15, GC SHORT 1 of 15.
- `side first at 240`, by product: ES yes 5 of 12, no 7 of 12, NEITHER 0 of 12; GC yes 1 of 3, no
  2 of 3, NEITHER 0 of 3. All products: yes 6 of 15, which is the cohort's 40%.
- Lag in minutes, over 15 rows: minimum 0, median 12, maximum 28.

Corrected by the dispatching session before commit: the leg wrote `yes` for the four SHORT rows whose
240-minute race went UP (510, 511, 512, 524), and the counts above followed from it. A SHORT that
goes UP first moved against the named side, so those four read `no`. The corrected total, 6 of 15,
matches the cohort table's 40% at 240 minutes, and the leg's version (10 of 15) did not.

## Caveat

`complete = no` and 512's 60-minute UNSCORABLE race are a scorer artifact from counting
wall-clock minutes over the scheduled daily break and equity halt, not missing tape: tape
coverage measures 99.9% to 100.1%, a touch stands regardless, and a fix is in progress with
`scores.md` due to regenerate once it lands.
