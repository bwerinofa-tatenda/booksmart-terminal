# Per-component directional accuracy vs forward return

Population: every directional opinion recorded since 2026-09-01T00:00:00Z, deduped to one per (component, product, 30-minute bucket), kept first. Correct = the sign of the close-to-close move matches the bias. A flat move is excluded. Chance is 0.500.

Bookkeeping: {'deduped': 47, 'unknown_instrument': 6, 'no_bar_at_+60m': 4, 'no_bar_at_+240m': 56, 'flat_240': 7, 'flat_60': 7, 'no_bar_at_vote': 2}


## All, 2026-09-01 to 2026-09-18

| component | product | n60 | acc60 | SE | z | n240 | acc240 | SE | z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| directive:bias | ALL | 73 | 0.438 | 0.058 | -1.05 | 73 | 0.425 | 0.058 | -1.29 |
| directive:bias | ES | 16 | 0.500 | 0.125 | +0.00 | 16 | 0.438 | 0.124 | -0.50 |
| directive:bias | GC | 30 | 0.533 | 0.091 | +0.37 | 30 | 0.500 | 0.091 | +0.00 |
| directive:bias ** | NQ | 27 | 0.296 | 0.088 | -2.12 | 27 | 0.333 | 0.091 | -1.73 |
| directive:bias@MODERATE | ALL | 22 | 0.545 | 0.106 | +0.43 | 23 | 0.478 | 0.104 | -0.21 |
| directive:bias@MODERATE | ES | 3 | n<5 | . | . | 3 | n<5 | . | . |
| directive:bias@MODERATE | GC | 18 | 0.611 | 0.115 | +0.94 | 19 | 0.526 | 0.115 | +0.23 |
| directive:bias@MODERATE | NQ | 1 | n<5 | . | . | 1 | n<5 | . | . |
| directive:bias@STRONG | ALL | 4 | n<5 | . | . | 4 | n<5 | . | . |
| directive:bias@STRONG | GC | 4 | n<5 | . | . | 4 | n<5 | . | . |
| directive:bias@WEAK | ALL | 47 | 0.362 | 0.070 | -1.90 | 46 | 0.391 | 0.072 | -1.47 |
| directive:bias@WEAK | ES | 13 | 0.538 | 0.138 | +0.28 | 13 | 0.462 | 0.138 | -0.28 |
| directive:bias@WEAK | GC | 8 | 0.250 | 0.153 | -1.41 | 7 | 0.429 | 0.187 | -0.38 |
| directive:bias@WEAK | NQ | 26 | 0.308 | 0.091 | -1.96 | 26 | 0.346 | 0.093 | -1.57 |
| emitted:signal_side ** | ALL | 136 | 0.441 | 0.043 | -1.37 | 132 | 0.409 | 0.043 | -2.09 |
| emitted:signal_side | ES | 38 | 0.474 | 0.081 | -0.32 | 35 | 0.343 | 0.080 | -1.86 |
| emitted:signal_side | GC | 48 | 0.438 | 0.072 | -0.87 | 48 | 0.583 | 0.071 | +1.15 |
| emitted:signal_side ** | NQ | 50 | 0.420 | 0.070 | -1.13 | 49 | 0.286 | 0.065 | -3.00 |
| fusion:dominant_side | ALL | 367 | 0.466 | 0.026 | -1.30 | 350 | 0.469 | 0.027 | -1.18 |
| fusion:dominant_side | ES | 103 | 0.417 | 0.049 | -1.68 | 99 | 0.475 | 0.050 | -0.50 |
| fusion:dominant_side | GC | 189 | 0.524 | 0.036 | +0.65 | 182 | 0.489 | 0.037 | -0.30 |
| fusion:dominant_side | NQ | 75 | 0.387 | 0.056 | -1.96 | 69 | 0.406 | 0.059 | -1.57 |
| fusion:flow_vote_COHERENT | ALL | 162 | 0.438 | 0.039 | -1.57 | 158 | 0.462 | 0.040 | -0.95 |
| fusion:flow_vote_COHERENT | ES | 40 | 0.450 | 0.079 | -0.63 | 39 | 0.487 | 0.080 | -0.16 |
| fusion:flow_vote_COHERENT | GC | 75 | 0.480 | 0.058 | -0.35 | 74 | 0.486 | 0.058 | -0.23 |
| fusion:flow_vote_COHERENT | NQ | 47 | 0.362 | 0.070 | -1.90 | 45 | 0.400 | 0.073 | -1.34 |
| specialist:cumulative_delta | ALL | 79 | 0.519 | 0.056 | +0.34 | 73 | 0.493 | 0.059 | -0.12 |
| specialist:cumulative_delta | ES | 23 | 0.565 | 0.103 | +0.63 | 22 | 0.455 | 0.106 | -0.43 |
| specialist:cumulative_delta | GC | 33 | 0.576 | 0.086 | +0.87 | 31 | 0.581 | 0.089 | +0.90 |
| specialist:cumulative_delta | NQ | 23 | 0.391 | 0.102 | -1.04 | 20 | 0.400 | 0.110 | -0.89 |
| specialist:large_trades | ALL | 3 | n<5 | . | . | 2 | n<5 | . | . |
| specialist:large_trades | GC | 2 | n<5 | . | . | 2 | n<5 | . | . |
| specialist:large_trades | NQ | 1 | n<5 | . | . | 0 | n<5 | . | . |
| specialist:liquidity | ALL | 239 | 0.502 | 0.032 | +0.06 | 229 | 0.480 | 0.033 | -0.59 |
| specialist:liquidity | ES | 18 | 0.444 | 0.117 | -0.47 | 17 | 0.529 | 0.121 | +0.24 |
| specialist:liquidity | GC | 189 | 0.529 | 0.036 | +0.80 | 182 | 0.495 | 0.037 | -0.15 |
| specialist:liquidity | NQ | 32 | 0.375 | 0.086 | -1.41 | 30 | 0.367 | 0.088 | -1.46 |
| specialist:options | ALL | 210 | 0.462 | 0.034 | -1.10 | 203 | 0.468 | 0.035 | -0.91 |
| specialist:options | ES | 75 | 0.413 | 0.057 | -1.50 | 73 | 0.479 | 0.058 | -0.35 |
| specialist:options | GC | 121 | 0.488 | 0.045 | -0.27 | 117 | 0.470 | 0.046 | -0.65 |
| specialist:options | NQ | 14 | 0.500 | 0.134 | +0.00 | 13 | 0.385 | 0.135 | -0.83 |
| specialist:svi | ALL | 150 | 0.440 | 0.041 | -1.47 | 147 | 0.449 | 0.041 | -1.24 |
| specialist:svi | ES | 37 | 0.432 | 0.081 | -0.82 | 37 | 0.486 | 0.082 | -0.16 |
| specialist:svi | GC | 72 | 0.472 | 0.059 | -0.47 | 70 | 0.486 | 0.060 | -0.24 |
| specialist:svi | NQ | 41 | 0.390 | 0.076 | -1.41 | 40 | 0.350 | 0.075 | -1.90 |

## Era: pre 2026-09-14T16:35Z

| component | product | n60 | acc60 | SE | z | n240 | acc240 | SE | z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| directive:bias | ALL | 52 | 0.423 | 0.069 | -1.11 | 52 | 0.385 | 0.067 | -1.66 |
| directive:bias | ES | 15 | 0.467 | 0.129 | -0.26 | 15 | 0.400 | 0.126 | -0.77 |
| directive:bias | GC | 13 | 0.538 | 0.138 | +0.28 | 13 | 0.462 | 0.138 | -0.28 |
| directive:bias | NQ | 24 | 0.333 | 0.096 | -1.63 | 24 | 0.333 | 0.096 | -1.63 |
| directive:bias@MODERATE | ALL | 10 | 0.600 | 0.155 | +0.63 | 10 | 0.500 | 0.158 | +0.00 |
| directive:bias@MODERATE | ES | 3 | n<5 | . | . | 3 | n<5 | . | . |
| directive:bias@MODERATE | GC | 6 | 0.833 | 0.152 | +1.63 | 6 | 0.667 | 0.192 | +0.82 |
| directive:bias@MODERATE | NQ | 1 | n<5 | . | . | 1 | n<5 | . | . |
| directive:bias@STRONG | ALL | 3 | n<5 | . | . | 3 | n<5 | . | . |
| directive:bias@STRONG | GC | 3 | n<5 | . | . | 3 | n<5 | . | . |
| directive:bias@WEAK | ALL | 39 | 0.359 | 0.077 | -1.76 | 39 | 0.359 | 0.077 | -1.76 |
| directive:bias@WEAK | ES | 12 | 0.500 | 0.144 | +0.00 | 12 | 0.417 | 0.142 | -0.58 |
| directive:bias@WEAK | GC | 4 | n<5 | . | . | 4 | n<5 | . | . |
| directive:bias@WEAK | NQ | 23 | 0.348 | 0.099 | -1.46 | 23 | 0.348 | 0.099 | -1.46 |
| emitted:signal_side ** | ALL | 103 | 0.427 | 0.049 | -1.48 | 100 | 0.350 | 0.048 | -3.00 |
| emitted:signal_side | ES | 32 | 0.438 | 0.088 | -0.71 | 31 | 0.387 | 0.087 | -1.26 |
| emitted:signal_side | GC | 28 | 0.429 | 0.094 | -0.76 | 26 | 0.462 | 0.098 | -0.39 |
| emitted:signal_side ** | NQ | 43 | 0.419 | 0.075 | -1.07 | 43 | 0.256 | 0.067 | -3.20 |
| fusion:dominant_side | ALL | 248 | 0.464 | 0.032 | -1.14 | 235 | 0.485 | 0.033 | -0.46 |
| fusion:dominant_side | ES | 69 | 0.435 | 0.060 | -1.08 | 66 | 0.545 | 0.061 | +0.74 |
| fusion:dominant_side | GC | 115 | 0.522 | 0.047 | +0.47 | 111 | 0.468 | 0.047 | -0.66 |
| fusion:dominant_side | NQ | 64 | 0.391 | 0.061 | -1.75 | 58 | 0.448 | 0.065 | -0.79 |
| fusion:flow_vote_COHERENT | ALL | 127 | 0.425 | 0.044 | -1.69 | 124 | 0.444 | 0.045 | -1.26 |
| fusion:flow_vote_COHERENT | ES | 38 | 0.447 | 0.081 | -0.65 | 37 | 0.459 | 0.082 | -0.49 |
| fusion:flow_vote_COHERENT | GC | 45 | 0.444 | 0.074 | -0.75 | 45 | 0.444 | 0.074 | -0.75 |
| fusion:flow_vote_COHERENT | NQ | 44 | 0.386 | 0.073 | -1.51 | 42 | 0.429 | 0.076 | -0.93 |
| specialist:cumulative_delta | ALL | 62 | 0.500 | 0.064 | +0.00 | 58 | 0.466 | 0.065 | -0.53 |
| specialist:cumulative_delta | ES | 23 | 0.565 | 0.103 | +0.63 | 22 | 0.455 | 0.106 | -0.43 |
| specialist:cumulative_delta | GC | 16 | 0.562 | 0.124 | +0.50 | 16 | 0.562 | 0.124 | +0.50 |
| specialist:cumulative_delta | NQ | 23 | 0.391 | 0.102 | -1.04 | 20 | 0.400 | 0.110 | -0.89 |
| specialist:large_trades | ALL | 3 | n<5 | . | . | 2 | n<5 | . | . |
| specialist:large_trades | GC | 2 | n<5 | . | . | 2 | n<5 | . | . |
| specialist:large_trades | NQ | 1 | n<5 | . | . | 0 | n<5 | . | . |
| specialist:liquidity | ALL | 170 | 0.476 | 0.038 | -0.61 | 162 | 0.469 | 0.039 | -0.79 |
| specialist:liquidity | ES | 17 | 0.412 | 0.119 | -0.73 | 16 | 0.500 | 0.125 | +0.00 |
| specialist:liquidity | GC | 124 | 0.508 | 0.045 | +0.18 | 119 | 0.487 | 0.046 | -0.28 |
| specialist:liquidity | NQ | 29 | 0.379 | 0.090 | -1.30 | 27 | 0.370 | 0.093 | -1.35 |
| specialist:options | ALL | 134 | 0.485 | 0.043 | -0.35 | 129 | 0.512 | 0.044 | +0.26 |
| specialist:options | ES | 44 | 0.455 | 0.075 | -0.60 | 43 | 0.628 | 0.074 | +1.68 |
| specialist:options | GC | 82 | 0.500 | 0.055 | +0.00 | 79 | 0.443 | 0.056 | -1.01 |
| specialist:options | NQ | 8 | 0.500 | 0.177 | +0.00 | 7 | 0.571 | 0.187 | +0.38 |
| specialist:svi | ALL | 111 | 0.423 | 0.047 | -1.61 | 110 | 0.427 | 0.047 | -1.53 |
| specialist:svi | ES | 33 | 0.424 | 0.086 | -0.87 | 33 | 0.455 | 0.087 | -0.52 |
| specialist:svi | GC | 41 | 0.439 | 0.078 | -0.78 | 41 | 0.439 | 0.078 | -0.78 |
| specialist:svi | NQ | 37 | 0.405 | 0.081 | -1.15 | 36 | 0.389 | 0.081 | -1.33 |

## Era: post 2026-09-14T16:35Z

| component | product | n60 | acc60 | SE | z | n240 | acc240 | SE | z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| directive:bias | ALL | 21 | 0.476 | 0.109 | -0.22 | 21 | 0.524 | 0.109 | +0.22 |
| directive:bias | ES | 1 | n<5 | . | . | 1 | n<5 | . | . |
| directive:bias | GC | 17 | 0.529 | 0.121 | +0.24 | 17 | 0.529 | 0.121 | +0.24 |
| directive:bias | NQ | 3 | n<5 | . | . | 3 | n<5 | . | . |
| directive:bias@MODERATE | ALL | 12 | 0.500 | 0.144 | +0.00 | 13 | 0.462 | 0.138 | -0.28 |
| directive:bias@MODERATE | GC | 12 | 0.500 | 0.144 | +0.00 | 13 | 0.462 | 0.138 | -0.28 |
| directive:bias@STRONG | ALL | 1 | n<5 | . | . | 1 | n<5 | . | . |
| directive:bias@STRONG | GC | 1 | n<5 | . | . | 1 | n<5 | . | . |
| directive:bias@WEAK | ALL | 8 | 0.375 | 0.171 | -0.71 | 7 | 0.571 | 0.187 | +0.38 |
| directive:bias@WEAK | ES | 1 | n<5 | . | . | 1 | n<5 | . | . |
| directive:bias@WEAK | GC | 4 | n<5 | . | . | 3 | n<5 | . | . |
| directive:bias@WEAK | NQ | 3 | n<5 | . | . | 3 | n<5 | . | . |
| emitted:signal_side | ALL | 33 | 0.485 | 0.087 | -0.17 | 32 | 0.594 | 0.087 | +1.06 |
| emitted:signal_side | ES | 6 | 0.667 | 0.192 | +0.82 | 4 | n<5 | . | . |
| emitted:signal_side ** | GC | 20 | 0.450 | 0.111 | -0.45 | 22 | 0.727 | 0.095 | +2.13 |
| emitted:signal_side | NQ | 7 | 0.429 | 0.187 | -0.38 | 6 | 0.500 | 0.204 | +0.00 |
| fusion:dominant_side | ALL | 119 | 0.471 | 0.046 | -0.64 | 115 | 0.435 | 0.046 | -1.40 |
| fusion:dominant_side | ES | 34 | 0.382 | 0.083 | -1.37 | 33 | 0.333 | 0.082 | -1.91 |
| fusion:dominant_side | GC | 74 | 0.527 | 0.058 | +0.46 | 71 | 0.521 | 0.059 | +0.36 |
| fusion:dominant_side ** | NQ | 11 | 0.364 | 0.145 | -0.90 | 11 | 0.182 | 0.116 | -2.11 |
| fusion:flow_vote_COHERENT | ALL | 35 | 0.486 | 0.084 | -0.17 | 34 | 0.529 | 0.086 | +0.34 |
| fusion:flow_vote_COHERENT | ES | 2 | n<5 | . | . | 2 | n<5 | . | . |
| fusion:flow_vote_COHERENT | GC | 30 | 0.533 | 0.091 | +0.37 | 29 | 0.552 | 0.092 | +0.56 |
| fusion:flow_vote_COHERENT | NQ | 3 | n<5 | . | . | 3 | n<5 | . | . |
| specialist:cumulative_delta | ALL | 17 | 0.588 | 0.119 | +0.73 | 15 | 0.600 | 0.126 | +0.77 |
| specialist:cumulative_delta | GC | 17 | 0.588 | 0.119 | +0.73 | 15 | 0.600 | 0.126 | +0.77 |
| specialist:liquidity | ALL | 69 | 0.565 | 0.060 | +1.08 | 67 | 0.507 | 0.061 | +0.12 |
| specialist:liquidity | ES | 1 | n<5 | . | . | 1 | n<5 | . | . |
| specialist:liquidity | GC | 65 | 0.569 | 0.061 | +1.12 | 63 | 0.508 | 0.063 | +0.13 |
| specialist:liquidity | NQ | 3 | n<5 | . | . | 3 | n<5 | . | . |
| specialist:options | ALL | 76 | 0.421 | 0.057 | -1.38 | 74 | 0.392 | 0.057 | -1.86 |
| specialist:options ** | ES | 31 | 0.355 | 0.086 | -1.62 | 30 | 0.267 | 0.081 | -2.56 |
| specialist:options | GC | 39 | 0.462 | 0.080 | -0.48 | 38 | 0.526 | 0.081 | +0.32 |
| specialist:options | NQ | 6 | 0.500 | 0.204 | +0.00 | 6 | 0.167 | 0.152 | -1.63 |
| specialist:svi | ALL | 39 | 0.487 | 0.080 | -0.16 | 37 | 0.514 | 0.082 | +0.16 |
| specialist:svi | ES | 4 | n<5 | . | . | 4 | n<5 | . | . |
| specialist:svi | GC | 31 | 0.516 | 0.090 | +0.18 | 29 | 0.552 | 0.092 | +0.56 |
| specialist:svi | NQ | 4 | n<5 | . | . | 4 | n<5 | . | . |
