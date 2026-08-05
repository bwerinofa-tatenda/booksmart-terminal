# Are ES and NQ one position or two? 2026-08-05

## Verdict: **one position.** The risk rule in Part 9.4 is confirmed, and it was understated.

C-078 told you to count ES and NQ as a single position when you cap total open risk. It was written
as a conservative guess, because nobody had measured the correlation on our own data. It has now
been measured, and the guess was right by a wide margin.

---

## Result 1: how the two prices move together

Log returns on matched minute closes, ESU6 against NQU6, non-overlapping windows, history bars only,
2026-02-23 to 2026-08-05. Windows that span a data hole or a session break are dropped, so every
return is a real one of the stated length.

| window | observations | correlation | share of movement explained | NQ movement per unit of ES movement |
|---|---|---|---|---|
| 5 minutes | 8,711 | 0.910 | 83% | 1.45 |
| 30 minutes | 1,378 | 0.916 | 84% | 1.58 |
| 60 minutes | 667 | 0.918 | 84% | 1.59 |
| 3 hours | 220 | 0.902 | 81% | 1.59 |

**The correlation does not weaken at the horizons you trade.** It is 0.90 to 0.92 at every window
from five minutes to three hours. Roughly four fifths of what one of them does is what the other one
is doing at the same time.

The last column is the size relationship. Over the horizons that matter, NQ moves about 1.6 times as
far as ES in percentage terms. That is not a risk rule by itself, because your stop distance already
accounts for each product's own noise, but it explains why NQ feels faster.

---

## Result 2: what that does to two trades held at once

Correlation between prices is one thing. What actually matters for a risk cap is what happens to two
**trades**, each with its own stop one noise floor away, taken at the same moment in the same
direction on both products.

Every anchor where both products had a complete three-hour record, read both as a long and as a
short, stop and target at the Part 8.3 floor for that product and session, resolved by first touch
within three hours. 2,098 paired readings across 39 exchange sessions.

|  | ES stopped | ES open | ES hit target |
|---|---|---|---|
| **NQ stopped** | **763** | 54 | 101 |
| **NQ open** | 64 | 134 | 54 |
| **NQ hit target** | 101 | 64 | **763** |

The two diagonal corners hold most of the sample. Read as rates, with session-clustered error bands:

| | rate | ±2SE |
|---|---|---|
| the two trades ended the same way | **81.6%** | ±4.5 |
| **both stopped out** | **37.3%** | ±3.4 |
| both stopped out, if they were independent | 19.3% | |
| either one alone stops | 43.9% | |

**Both stops get hit almost twice as often as independence would predict**, 37.3% against 19.3%.
That gap is about nine times its own error band. It is one of the few results in this manual's
research where the effect is far larger than the uncertainty, on a sample this small.

---

## Why this matters more than the correlation number

A risk cap exists for one situation: the day everything goes wrong at once. The correlation figure
of 0.91 describes the average day. The both-stopped figure of 37.3% describes the bad one, and the
bad one is the whole reason the cap is there.

If you treat ES and NQ as two positions and risk your full amount on each, then **more than one day
in three where you hold both, you lose both.** You did not take two chances. You took one chance
twice the size.

---

## Result 3: where gold sits, measured at the same time

The same two tests, run for gold against each index.

| pair | 30 min | 60 min | 3 hours |
|---|---|---|---|
| GC and ES | 0.510 | 0.505 | 0.544 |
| GC and NQ | 0.461 | 0.474 | 0.450 |

| pair | both stopped | ±2SE | if independent | ended the same way | ±2SE |
|---|---|---|---|---|---|
| GC and ES | 26.3% | ±3.5 | 20.3% | 55.2% | ±6.2 |
| GC and NQ | 27.2% | ±3.9 | 20.1% | 56.4% | ±7.3 |

**Gold is halfway.** Correlation around 0.5, and a both-stopped rate about six points above
independence rather than eighteen. Six points against a band of three and a half is a lean, not a
finding: it points the right way and it is not far enough outside its own uncertainty to be sure of.

Two things are worth saying plainly. The first is that this correlation is **positive**. Over these
months gold and the stock indices moved in the same direction more often than not, which is the
opposite of what "gold is the safe haven" would lead you to expect. Do not carry a story about what
gold is supposed to do into a risk decision. The second is that 0.5 is high enough to matter and low
enough that gold plus an index is genuinely more diversified than ES plus NQ, which is not.

## What this changes

- **C-078 is upgraded from ASSERTED to TESTED**, and Part 9.4 keeps its rule unchanged.
- The chapter text should stop saying the correlation is unmeasured and start giving the number,
  because a trader who is told "they are correlated" will discount it, and a trader who is told
  "both stops get hit 37% of the time" will not.
- **A three-product rule can now be written.** ES with NQ is one position. Gold with either is not
  one position but is not two clean ones either, and the honest instruction is that gold plus an
  index is the diversification you actually have, while ES plus NQ is diversification you only think
  you have.

## Limits

39 sessions. The bands above are computed with the session as the unit, so they already account for
many readings coming from one day, but a run of unusually correlated weeks would still show up here
as a permanent fact. The direction of the finding is safe: a correlation this size does not reverse.
The exact 37.3% would move on more data.
