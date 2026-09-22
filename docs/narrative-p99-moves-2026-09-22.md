# What the briefs were saying into the week's biggest moves: 2026-09-14 to 2026-09-22

**Question asked by the operator, 2026-09-22:** show the narratives that came in the hour on or
before moves in the 99th percentile, over the time the narrative layer was on, for all three
products.

**Answer in one paragraph.** There were 12 such moves. Every one of them had a brief inside the
preceding hour, with 4 to 56 minutes of lead. All 12 briefs read the same: BALANCE, NEUTRAL,
WAIT, stand aside. Not one leaned with the move and not one leaned against it. The narrative was
actually delivered on 2 of the 12; on the other 10 it was written and then blocked for
writing a digit, so the mech brief went out instead. Both versions are reproduced in full below,
because the blocked ones are still the model's read of that hour. The largest move of the week
hit all three products inside 60 seconds of each other and was the Fed decision, which the
calendar had stored four hours late, so neither layer warned about it.

---

## 1. What counts as a move

A move is the price change over a rolling 30 minute window, measured on every minute bar, as a
percentage of the price 30 minutes earlier. 30 minutes because it is the shorter of the two
horizons the narrative envelope itself pre-declares, and because it is long enough that a single
thin print cannot manufacture one. The 99th percentile is taken per product over the whole window
the layer was on, so the threshold is that product's own week rather than a number carried in
from somewhere else.

| product | minutes measured | median 30 min move | p99 threshold | largest |
|---|---|---|---|---|
| GC | 7,559 | 0.1045% | **0.6589%** | 1.6241% |
| ES | 7,275 | 0.0387% | **0.3352%** | 1.1199% |
| NQ | 7,095 | 0.0617% | **0.4419%** | 1.2079% |

Minutes over the threshold are grouped into episodes, merging anything within 31 minutes, so one
move is counted once rather than once per minute it stays extended. The episode's move starts 30
minutes before its first exceedance, which is where the price the move is measured from sits.

Two things the arithmetic has to get right here, and both would otherwise invent moves:

- **Returns are computed inside one contract.** ES and NQ rolled from U6 to Z6 during the window.
  Measuring across the roll produced two fake p99 episodes at exactly 2026-09-18 00:00Z, +0.88%
  on ES and +1.01% on NQ, which is the calendar spread and not a move. Partitioning the window
  function by contract removes both.
- **The window needs 25 of its 30 minutes present.** Without that, the first bar after a session
  break compares against a price from the previous session.

The front month is GCZ6 throughout, ESU6 and NQU6 to 2026-09-18 00:00Z, ESZ6 and NQZ6 after it.
That cut is where the volume moved: on 09-18 ESZ6 traded 1,260,294 against ESU6's 7,074.

## 2. The 12 moves and the brief that preceded each one

The brief cadence is hourly, so at most one brief falls in the hour before a move. All 12
episodes matched exactly one, none matched zero.

| # | product | move window (UTC) | from -> to | move | brief (UTC) | lead | what the trader got | directive |
|---|---|---|---|---|---|---|---|---|
| 1 | GC | 2026-09-16 02:06 -> 2026-09-16 02:36 | 4324.9 -> 4353.5 | +0.66% | 2026-09-16 02:00 | 6 min | mech | BALANCE/NEUTRAL/WAIT |
| 2 | GC | 2026-09-16 17:31 -> 2026-09-16 18:37 | 4383.9 -> 4312.7 | -1.62% | 2026-09-16 17:00 | 31 min | mech | BALANCE/NEUTRAL/WAIT |
| 3 | NQ | 2026-09-16 18:04 -> 2026-09-16 19:13 | 29183.0 -> 28830.5 | -1.21% | 2026-09-16 18:00 | 4 min | mech | BALANCE/NEUTRAL/WAIT |
| 4 | ES | 2026-09-16 18:05 -> 2026-09-16 19:13 | 7612.5 -> 7527.25 | -1.12% | 2026-09-16 18:00 | 5 min | mech | BALANCE/NEUTRAL/WAIT |
| 5 | GC | 2026-09-17 00:54 -> 2026-09-17 01:25 | 4317.2 -> 4350.0 | +0.76% | 2026-09-17 00:00 | 54 min | mech | BALANCE/NEUTRAL/WAIT |
| 6 | GC | 2026-09-17 11:41 -> 2026-09-17 12:22 | 4377.1 -> 4412.9 | +0.82% | 2026-09-17 11:00 | 41 min | mech | BALANCE/NEUTRAL/WAIT |
| 7 | ES | 2026-09-17 11:50 -> 2026-09-17 12:33 | 7623.75 -> 7653.25 | +0.39% | 2026-09-17 11:00 | 50 min | mech | BALANCE/NEUTRAL/WAIT |
| 8 | NQ | 2026-09-17 11:56 -> 2026-09-17 12:33 | 29301.75 -> 29439.5 | +0.47% | 2026-09-17 11:00 | 56 min | mech | BALANCE/NEUTRAL/WAIT |
| 9 | ES | 2026-09-17 13:11 -> 2026-09-17 13:45 | 7648.5 -> 7622.5 | -0.34% | 2026-09-17 13:00 | 11 min | mech | BALANCE/NEUTRAL/WAIT |
| 10 | NQ | 2026-09-18 19:40 -> 2026-09-18 20:11 | 29843.75 -> 29985.75 | +0.48% | 2026-09-18 19:00 | 40 min | mech | BALANCE/NEUTRAL/WAIT |
| 11 | NQ | 2026-09-21 13:15 -> 2026-09-21 13:54 | 30203.0 -> 30407.75 | +0.68% | 2026-09-21 13:00 | 15 min | narrative | BALANCE/NEUTRAL/WAIT |
| 12 | GC | 2026-09-21 13:35 -> 2026-09-21 14:05 | 4391.2 -> 4362.1 | -0.66% | 2026-09-21 13:00 | 35 min | narrative | BALANCE/NEUTRAL/WAIT |

**The directive column is the finding.** All 12 are BALANCE / NEUTRAL / WAIT, and 11 of the 12
carry p=0.30, the floor. That is not a reaction to the moves, and it should not be read as one:
370 of the 402 directives in this window, 92.0%, are NEUTRAL / WAIT. Twelve of twelve is what
that base rate predicts, which is the point. The system said exactly the same thing into the
week's twelve largest moves as it said into every other hour of the week.

**The narrative reached the trader on 2 of the 12.** Across the whole window it is accepted on
84 of 402 attempts, 20.9%, so 2 of 12 is the base rate again rather than a failure specific to
volatile hours. What the other 10 wrote is preserved in the envelope, so it is below as well.

⚠️ **Rejected does not mean it was never written, and on all ten here the rejection reason is
wrong. Added 2026-09-22, recorded as D586.** The envelope keeps the prose on every one of them, so
every narrative in section 3 is the model's own text, generated and then thrown away at the gate.
The reason string on all ten is `numeral`, which reads as the model having typed a digit. None of
them did. `narrative_validator.py:35` scans the raw prose before the placeholder loop at `:37`, so
the `2` inside `[[alt2_activation]]` is what fails, and nine of the bound names the prompt hands
the model carry a digit. Over the full week 278 of 279 `numeral` rejections are this and one is a
real typed digit. **Read every "rejected (`numeral`)" line below as "the narrator used the token it
was told to use".**

## 3. Every one of them, in full

### 1. GC +0.66% starting 2026-09-16 02:06Z

4324.9 to 4353.5 on GCZ6, peak 2026-09-16 02:36Z, 1 minute(s) over the p99 threshold, last exceedance 2026-09-16 02:36Z.

Brief 2026-09-16 02:00Z on GCZ6:COMEX, 6 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.35.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price carries no labelled trend; stand aside until VALUE_ACCEPT:BELOW@VAL fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> The tape is in BALANCE with a NEUTRAL lean as price rotates between 4318 and 4330 around 4324. Directional evidence is unresolved, so the directive is to wait for VALUE_ACCEPT:BELOW@VAL or VALUE_ACCEPT:ABOVE@VAH before a bias can form. Options flow favours SHORT while signed volume leans LONG, but cumulative delta is balanced.

### 2. GC -1.62% starting 2026-09-16 17:31Z

4383.9 to 4312.7 on GCZ6, peak 2026-09-16 18:37Z, 51 minute(s) over the p99 threshold, last exceedance 2026-09-16 19:50Z.

Brief 2026-09-16 17:00Z on GCZ6:COMEX, 31 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price carries no labelled trend; stand aside until VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> The market is in BALANCE with NEUTRAL bias and WAIT conviction. Price sits at 4388.5 between 4366 and 4397 with POC at 4388. The primary trigger is VALUE_ACCEPT:ABOVE@VAH while the long alternative at 0.4 activates on VALUE_ACCEPT:ABOVE@VAH and the short alternative at 0.25 activates on VALUE_ACCEPT:BELOW@VAL. Flow is NEUTRAL with INCONCLUSIVE agreement.

### 3. NQ -1.21% starting 2026-09-16 18:04Z

29183.0 to 28830.5 on NQU6, peak 2026-09-16 19:13Z, 43 minute(s) over the p99 threshold, last exceedance 2026-09-16 19:58Z.

Brief 2026-09-16 18:00Z on NQU6:CME, 4 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price carries no labelled trend; stand aside until VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> Price is parked mid-value between 29085 and 29225, sitting essentially on the point of control at 29175, with cumulative delta balanced, the book leaning neutral and options positioning offering no directional edge. The directive's own read is BALANCE with a NEUTRAL stance and conviction marked WAIT, so the correct posture is to stand aside rather than anticipate. A long tilt only becomes live on VALUE_ACCEPT:ABOVE@VAH and a short only on VALUE_ACCEPT:BELOW@VAL, which means the tape must accept value outside the current range before anything is actionable. Front expiry 2026-09-16 carries 0 days to settlement on light volume, so the next scheduled read is the event that matters.

### 4. ES -1.12% starting 2026-09-16 18:05Z

7612.5 to 7527.25 on ESU6, peak 2026-09-16 19:13Z, 62 minute(s) over the p99 threshold, last exceedance 2026-09-16 20:06Z.

Brief 2026-09-16 18:00Z on ESU6:CME, 5 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price carries no labelled trend; stand aside until VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> Price is pinned mid-range between 7604 and 7620 with the point of control at 7612, and both the thirty-minute and hourly reads come back BALANCED and BALANCED — no labelled trend to lean on. Cumulative delta is two-sided with no sustained aggression, so the directive holds BALANCE with a NEUTRAL bias and conviction marked WAIT. The long alternative carries 0.4 and only wakes on VALUE_ACCEPT:ABOVE@VAH, while the short carries 0.25 on VALUE_ACCEPT:BELOW@VAL, so neither side earns risk yet. Stand aside until value accepts beyond the range edge; the next scheduled read lands in roughly an hour, ahead of Federal Funds Rate.

### 5. GC +0.76% starting 2026-09-17 00:54Z

4317.2 to 4350.0 on GCZ6, peak 2026-09-17 01:25Z, 6 minute(s) over the p99 threshold, last exceedance 2026-09-17 01:29Z.

Brief 2026-09-17 00:00Z on GCZ6:COMEX, 54 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price carries no labelled trend; stand aside until VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> Directional evidence is unresolved and price is rotating inside value around 4310, so the directive is to stand aside. Signed volume imbalance shows a modest long drift while cumulative delta trends short, leaving INTERNAL_DISAGREE as the state. Liquidity and options posture are balanced, and WAIT is to wait for acceptance. The long alternative activates on VALUE_ACCEPT:ABOVE@VAH above 4312, while the short alternative activates on VALUE_ACCEPT:BELOW@VAL below 4302.

### 6. GC +0.82% starting 2026-09-17 11:41Z

4377.1 to 4412.9 on GCZ6, peak 2026-09-17 12:22Z, 17 minute(s) over the p99 threshold, last exceedance 2026-09-17 12:29Z.

Brief 2026-09-17 11:00Z on GCZ6:COMEX, 41 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price is drifting up; stand aside until VALUE_ACCEPT:BELOW@VAL fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> Directional evidence is unresolved and price is drifting up, so stand aside until VALUE_ACCEPT:BELOW@VAL fires. The short alternative carries the highest probability but remains inactive, and the long alternative awaits VALUE_ACCEPT:ABOVE@VAH. With flow and options balanced, no lean is warranted.

### 7. ES +0.39% starting 2026-09-17 11:50Z

7623.75 to 7653.25 on ESU6, peak 2026-09-17 12:33Z, 9 minute(s) over the p99 threshold, last exceedance 2026-09-17 12:34Z.

Brief 2026-09-17 11:00Z on ESU6:CME, 50 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price carries no labelled trend; stand aside until VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> Directional evidence remains unresolved with NEUTRAL order flow and balanced two-sided liquidity. Price is rotating around 7618 between 7594 and 7622, so the directive is BALANCE with a NEUTRAL lean and WAIT posture. Stand aside until VALUE_ACCEPT:ABOVE@VAH or VALUE_ACCEPT:BELOW@VAL confirms a break from value. Options positioning implies MEAN_REVERSION, and no squeeze watch is active.

### 8. NQ +0.47% starting 2026-09-17 11:56Z

29301.75 to 29439.5 on NQU6, peak 2026-09-17 12:33Z, 2 minute(s) over the p99 threshold, last exceedance 2026-09-17 12:33Z.

Brief 2026-09-17 11:00Z on NQU6:CME, 56 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price carries no labelled trend; stand aside until VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> The tape is in BALANCE, with both BALANCED and BALANCED unresolved and cumulative flow showing no dominant side. Price is near 29155 between 29210 and 29025, while the book and large prints show two-sided participation. The lean is NEUTRAL, and the appropriate posture is to wait for VALUE_ACCEPT:ABOVE@VAH or VALUE_ACCEPT:BELOW@VAL to resolve the bracket.

### 9. ES -0.34% starting 2026-09-17 13:11Z

7648.5 to 7622.5 on ESU6, peak 2026-09-17 13:45Z, 2 minute(s) over the p99 threshold, last exceedance 2026-09-17 13:45Z.

Brief 2026-09-17 13:00Z on ESU6:CME, 11 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price is trending up; stand aside until VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> Regime is BALANCE with a NEUTRAL lean and WAIT stance. Price is near 7654 but the primary scenario stands aside until VALUE_ACCEPT:ABOVE@VAH; the long alternative needs VALUE_ACCEPT:ABOVE@VAH while the short alternative needs VALUE_ACCEPT:BELOW@VAL. Flow is NEUTRAL and options positioning is MEAN_REVERSION, confirming no immediate directional edge.

### 10. NQ +0.48% starting 2026-09-18 19:40Z

29843.75 to 29985.75 on NQZ6, peak 2026-09-18 20:11Z, 3 minute(s) over the p99 threshold, last exceedance 2026-09-18 20:12Z.

Brief 2026-09-18 19:00Z on NQU6:CME, 40 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

**Contract mismatch: the brief was computed on NQU6:CME while the move happened in NQZ6.** The product was still pinned to the expired U6 contract at this point.

Narrative **rejected** (`numeral`), so the mech brief went out. Its primary read:

> Directional evidence is unresolved and price carries no labelled trend; stand aside until VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside

What the narrator had written for that hour, blocked before delivery:

> Price is rotating around 29495 and has not accepted above 29650 or below 29430, so the tape remains in BALANCE. Two-sided large prints and neutral book liquidity offer no tradable edge, leaving conviction at WAIT. The next trigger is acceptance outside the balance zone, either VALUE_ACCEPT:ABOVE@VAH or VALUE_ACCEPT:BELOW@VAL, with front expiration at 0 days to settlement and volume elevated to 2.61 times its norm.

### 11. NQ +0.68% starting 2026-09-21 13:15Z

30203.0 to 30407.75 on NQZ6, peak 2026-09-21 13:54Z, 23 minute(s) over the p99 threshold, last exceedance 2026-09-21 14:37Z.

Brief 2026-09-21 13:00Z on NQZ6:CME, 15 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Delivered to the trader:

> Price is rotating inside value with no labelled trend, so the primary read is BALANCE and the lean is NEUTRAL while conviction stays WAIT. NEUTRAL pressure and INCONCLUSIVE tape give no directional edge, and the book is steady with no sustained aggressive flow. Stand aside unless value acceptance outside 30270 or 30085 triggers the alternate scenarios. The wait is invalidated by VALUE_ACCEPT:ABOVE@VAH.

### 12. GC -0.66% starting 2026-09-21 13:35Z

4391.2 to 4362.1 on GCZ6, peak 2026-09-21 14:05Z, 1 minute(s) over the p99 threshold, last exceedance 2026-09-21 14:05Z.

Brief 2026-09-21 13:00Z on GCZ6:COMEX, 35 minutes before the move started. Directive BALANCE / NEUTRAL / WAIT, p=0.3.

Delivered to the trader:

> Price is holding near 4397.4 inside value between 4384 and 4407, with flow agreement still INCONCLUSIVE. Until a value acceptance fires above 4407 or below 4384, the directive remains BALANCE with a NEUTRAL lean. There is no directional edge to press while the tape rotates in balance.

## 4. The Fed decision, which is moves 2, 3 and 4

The three biggest moves of the week are one event: GC -1.62%, NQ -1.21% and ES -1.12%, the two
index products starting within 60 seconds of each other at 18:04 and 18:05Z.

`booksmart_data.news_items` holds Federal Funds Rate, the FOMC Statement and the Economic
Projections at **22:00:00+00**, and the Press Conference at 22:30Z. Those stored times are late
by the ET offset, which is the defect already on the register as D575. Taking the four hours off
puts the decision at 18:00Z, and the tape moved at 18:04Z, so the two agree. That last step is an
inference from the known offset rather than a second measurement.

The consequence is visible in the briefs and it is the same for both layers. The ACTION WINDOW
of every mech brief in the two hours around the decision reads `Next scheduled read in ~60 min.`
and carries no CAUTION line, because as far as the calendar was concerned nothing was due. The
narrator, reading the same calendar, wrote into the ES brief five minutes before the decision
that the next read lands in roughly an hour, ahead of Federal Funds Rate. It named the event and
placed it after the next brief.

So at the largest move of the week neither layer was wrong about the tape. Both were blind to a
scheduled, maximum-impact event that was four minutes away, and the cause is upstream of both.

## 5. What this answers, and what it does not

It answers what the briefs were saying into the week's largest moves: stand aside, in 12 cases
out of 12, in both layers, at the floor probability. It does not show the narrative layer being
worse than the mech here. On these 12 the two agree by construction, because the validator
rejects any narrative whose regime differs or whose lean opposes the directive, so the narrative
could only ever have restated WAIT in prose.

The comparison of the two layers on content, where they do differ, is
`docs/narrative-brief-evaluation-2026-09-20.md`.

---

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| p99 of the 30 minute move is 0.6589% GC, 0.3352% ES, 0.4419% NQ over 7,559 / 7,275 / 7,095 minutes | measured | `percentile_cont(0.99)` over `public.minute_bars`, window partitioned by contract, `nbars >= 25` | 2026-09-22 |
| 12 p99 episodes, each preceded by exactly one brief inside the hour | measured | episode grouping with a 31 minute merge, left joined to `staging_mech_directives` on `generated_at` in (move_start - 60 min, move_start] | 2026-09-22 |
| All 12 directives are BALANCE / NEUTRAL / WAIT | measured | the `regime`, `bias`, `conviction` columns of those 12 rows | 2026-09-22 |
| 370 of 402 directives in the window, 92.0%, are NEUTRAL / WAIT | measured | `group by bias, conviction` over the window, the control for the row above | 2026-09-22 |
| The narrative was delivered on 2 of the 12; the base rate is 84 of 402, 20.9% | measured | `narrative_envelope->>'status'` on the same rows and over the window | 2026-09-22 |
| Measuring returns across the ES and NQ roll invents two p99 episodes at 2026-09-18 00:00Z | measured | the same query partitioned by product rather than by contract, which returned them; ESZ6 volume 1,260,294 against ESU6 7,074 on 09-18 | 2026-09-22 |
| Federal Funds Rate, the FOMC Statement and the Economic Projections are stored at 22:00Z on 2026-09-16 | measured | `select title, event_time, impact from booksmart_data.news_items where event_time >= '2026-09-16' and event_time < '2026-09-17 06:00'` | 2026-09-22 |
| The decision therefore landed at 18:00Z, four minutes before the move | mechanism | the stored time less the ET offset of D575; the move start of 18:04Z is the measured half | 2026-09-22 |
| No mech brief around the decision carried a CAUTION line | measured | `substring(digest_text from '## ACTION WINDOW...')` on the six briefs from 16:55 to 18:05Z | 2026-09-22 |
| An accepted narrative cannot carry a regime or lean that differs from the directive | mechanism | `src/booksmart/ai/narrative_validator.py`, the `regime_mismatch` and `lean_contradicts_bias` checks | 2026-09-20 |
| ES and NQ briefs were still computed on the expired U6 contract after the market rolled | observed | `brief_instrument` is `NQU6:CME` on move 10 while the move is in NQZ6 | 2026-09-22 |
