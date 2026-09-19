# Week 38 signal replay

Written 2026-09-19. Covers the signals emitted Monday, September 14, through Friday, September 18,
2026.

The operator asked two questions on 2026-09-19:

1. Risk $10 on every signal emitted this week and take 30% of the position off at T1, 30% at T2
   and 40% at T3. Where does the week end?
2. The same, but take only the signals emitted inside their product's week-37 slots.

Both answers were published as pages, private to the operator's account. An offline copy of each
sits beside this file:

| Question | Page | Offline copy |
|---|---|---|
| All signals | <https://claude.ai/artifact/6ddWaNJGdijvcnyoH95gFB> | `all-signals.html` |
| Slot signals only | <https://claude.ai/artifact/CZ5Be6fVGhH1oxXF1zNgng> | `slot-signals.html` |

## Results

| | All 38 | Slots only | Skipped by the filter |
|---|---:|---:|---:|
| Trades | 38 | 17 | 21 |
| Net P&L | −$49.44 (−4.94R) | −$84.50 (−8.45R) | +$35.06 (+3.51R) |
| Return on risk | −13.0% | −49.7% | +16.7% |
| Win rate | 26.3% (10 of 38) | 17.6% (3 of 17) | 33.3% (7 of 21) |
| Profit factor | 0.80 | 0.37 | 1.30 |
| Average win / average loss | +$20.06 / −$8.93 | +$16.50 / −$9.57 | +$21.58 / −$8.29 |
| Payoff ratio | 2.25 | 1.72 | 2.60 |
| Breakeven win rate | 30.8% | 36.7% | 27.7% |
| Expectancy per trade | −$1.30 | −$4.97 | +$1.67 |
| Largest win | +$57.88 (#559 NQ LONG) | +$23.50 (#551 ES SHORT) | +$57.88 (#559 NQ LONG) |
| Max drawdown | −$91.13 | −$105.50 | −$42.43 |
| Longest losing run | 6 trades | 7 trades | 5 trades |
| T1 / T2 / T3 reached | 15 / 10 / 7 | 4 / 3 / 2 | 11 / 7 / 5 |
| Stopped before T1 / after T1 | 23 / 8 | 13 / 2 | 10 / 6 |
| Doubtful fills | 6 | 3 | 3 |
| Net without doubtful fills | −$20.37 (32 trades) | −$54.50 (14 trades) | +$34.13 (18 trades) |

What the numbers say:

- Taking every signal lost $49.44 on $380 risked. Winners paid well when they came (a payoff of
  2.25, so the breakeven win rate is 30.8%), but only 26.3% of trades finished positive.
- LONGs made money and SHORTs lost it. The slot filter didn't change that.
- The slot filter made the week worse. The 17 trades it kept lost $84.50, and the 21 it skipped
  made $35.06.
- Neither sample is big enough to act on. See the caveats.

## Breakdown

| | All 38: trades | All 38: net | Slots only: trades | Slots only: net |
|---|---:|---:|---:|---:|
| GC | 21 | −$41.39 | 7 | −$33.00 |
| ES | 4 | +$8.07 | 3 | +$3.50 |
| NQ | 13 | −$16.12 | 7 | −$55.00 |
| LONG | 12 | +$71.49 | 2 | +$11.00 |
| SHORT | 26 | −$120.93 | 15 | −$95.50 |
| Mon 14 | 20 | −$32.05 | 10 | −$51.50 |
| Tue 15 | 4 | −$13.00 | 0 | $0.00 |
| Wed 16 | 7 | −$33.00 | 5 | −$44.00 |
| Thu 17 | 4 | −$3.07 | 1 | −$10.00 |
| Fri 18 | 3 | +$31.69 | 1 | +$21.00 |

## Method

**Sample.** Every row in `booksmart_data.signals` with `generated_at` at or after 2026-09-14
00:00 UTC and before 2026-09-19 00:00 UTC: 53 rows. The 15 EP emissions (`signal_code` starting `EP`) are left out
because their payload carries no entry, stop or targets, so a $10 risk can't be sized on them. That
leaves 38 constructed signals. Each has an entry, a stop and three targets, so the replay dropped
none.

**Geometry.** Entry, stop and targets come from the signal payload (`entry_price`, `stop_loss`,
`targets[].price`) exactly as printed. R is the distance from entry to stop, in points. The targets
aren't always at 1R, 2R and 3R; the trade log gives each ladder in R.

**Tape.** 1-minute bars from `public.minute_bars`, which keys each contract without the exchange
suffix (`GCZ6`, `ESU6`, `NQU6`). The replay starts at the first full minute after the one that holds
`generated_at`, because the order of events inside the signal's own minute can't be known.

**Fill.** Filled at the printed entry the moment the signal was emitted. No slippage or commission
is charged. The replay also records whether any later bar traded through the entry. Six never did
(#545, #550, #554, #560, #577 and #585), so those fills are doubtful. The results table gives the net
without them.

**Exits.** The bars are checked in order. A LONG reaches a target when a bar's high touches it and
is stopped when a bar's low touches the stop; a SHORT is the mirror image. The position closes 30%
at T1, 30% at T2 and 40% at T3. The stop stays where it was printed for the whole trade and never
moves to breakeven. If one bar reached a target and the stop together, the stop would count; no bar
did. A leg still open when the tape ends would be marked at the last close; none was.

On a 1R, 2R, 3R ladder that gives four possible results: a stop before T1 is −1R (−$10), T1 then
the stop is −0.4R (−$4), T1 and T2 then the stop is +0.5R (+$5), and all three targets is +2.1R
(+$21).

**Sizing.** $10 per R, so every full stop costs exactly $10 whatever the instrument. A trade's P&L
is $10 times the sum, over its three legs, of the leg's share times the R it closed at. That needs
fractional contracts: one micro gold contract on an 8-point stop already risks $80.

**Metrics.**

- A trade is a win when its net P&L is above zero, so T1 then the stop counts as a loss.
- Profit factor is gross profit divided by gross loss. Payoff ratio is the average win divided by
  the average loss. Breakeven win rate is 1 / (1 + payoff). Expectancy is net P&L divided by the
  number of trades.
- Equity is realised P&L only, and steps at the minute each leg closes. Max drawdown is the largest
  fall from the running peak, which starts at $0.
- The longest losing run counts trades in the order they were emitted.

**Slot filter.** A signal's slot is its UTC emission time rounded down to :00 or :30. The signal is
taken when that slot is in its own product's list in `tasks/signal-week-37/parts/slots.json`, so a
GC signal at 00:30 UTC counts while an ES signal at the same time doesn't. Each product has 15
slots, and each slot is the half hour that starts at the time shown:

| Product | Start of each half hour, UTC (local) |
|---|---|
| GC | 00:00 (02:00), 00:30 (02:30), 01:00 (03:00), 01:30 (03:30), 02:30 (04:30), 05:30 (07:30), 11:30 (13:30), 12:00 (14:00), 12:30 (14:30), 13:00 (15:00), 13:30 (15:30), 14:00 (16:00), 14:30 (16:30), 15:00 (17:00), 23:30 (01:30) |
| ES | 12:00 (14:00), 12:30 (14:30), 13:00 (15:00), 13:30 (15:30), 14:00 (16:00), 14:30 (16:30), 15:00 (17:00), 15:30 (17:30), 16:00 (18:00), 16:30 (18:30), 17:00 (19:00), 17:30 (19:30), 18:30 (20:30), 19:00 (21:00), 19:30 (21:30) |
| NQ | 00:00 (02:00), 00:30 (02:30), 12:00 (14:00), 12:30 (14:30), 13:00 (15:00), 13:30 (15:30), 14:00 (16:00), 14:30 (16:30), 15:00 (17:00), 15:30 (17:30), 16:00 (18:00), 16:30 (18:30), 19:00 (21:00), 19:30 (21:30), 23:30 (01:30) |

The week-37 slot study (*Forty-Six Half Hours*) chose those slots for how far price moves in the
hour after each one opens, measured over June 1 through September 8, 2026, ignoring direction. They
were never selected for signal results. So this replay tests whether the signals did better in the
busiest half hours, not a filter tuned for signals.

**Cross-check.** For all 38 trades, the replay's outcome matches the status the live tracker stored:
every CLOSED signal reached T3 in the replay, and every INVALIDATED signal hit its stop.

## Caveats

- One week gives 38 trades, and 17 with the filter. That is far too few to judge the signals or the
  slots.
- ES and NQ emitted constructed signals on Monday only. Their U6 contracts expired on Friday,
  September 18, which is why their tape ends at 13:29 UTC that day. Every ES and NQ trade had closed
  before then.
- The fills are optimistic: no slippage, no commission, and six of them are doubtful.
- A real account can't size fractional contracts at $10 of risk.

## Reproduce

This needs the `timescaledb` container running. From the repo root, in PowerShell:

```powershell
$env:PYTHONPATH = "src"
python tasks/signal-week-38-replay/sim_week.py <dir>/sim.json
python tasks/signal-week-38-replay/metrics.py <dir>/sim.json <dir>/metrics.json
python tasks/signal-week-38-replay/metrics.py <dir>/sim.json <dir>/metrics-slots.json tasks/signal-week-37/parts/slots.json
```

`sim_week.py` reads the signals and bars through `scripts/score_week_signals.py` and writes one
record per trade, with each leg's exit. `metrics.py` scores a set of those trades. Given the slots
file, it scores the in-slot trades and reports the skipped ones as well. Run again from this
directory on 2026-09-19, both outputs matched the published pages exactly.

## Trade log

Times are UTC. Targets are given in R. The path is the order the tape reached each level. A
doubtful fill never traded back through the entry after the signal's minute.

| # | Emitted (UTC) | Slot | Taken | Product | Side | Entry | Stop | R (pts) | Targets (R) | Path | Net R | P&L | Fill |
|---:|---|---|---|---|---|---:|---:|---:|---|---|---:|---:|---|
| 539 | Mon 14 02:10 | 02:00 | no | GC | LONG | 4393.80 | 4385.80 | 8.00 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 540 | Mon 14 08:10 | 08:00 | no | ES | SHORT | 7613.25 | 7620.25 | 7.00 | 1.00 / 1.86 / 3.00 | T1 → T2 → stop | +0.46R | +$4.57 |  |
| 541 | Mon 14 12:10 | 12:00 | yes | NQ | SHORT | 28909.50 | 28931.00 | 21.50 | 0.59 / 2.00 / 2.95 | stop | −1.00R | −$10.00 |  |
| 542 | Mon 14 12:30 | 12:30 | yes | NQ | SHORT | 28941.50 | 28985.50 | 44.00 | 1.00 / 2.00 / 3.00 | T1 → T2 → stop | +0.50R | +$5.00 |  |
| 543 | Mon 14 14:00 | 14:00 | yes | NQ | SHORT | 29034.50 | 29071.00 | 36.50 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 545 | Mon 14 15:10 | 15:00 | yes | NQ | SHORT | 29000.75 | 29041.00 | 40.25 | 1.00 / 1.98 / 3.00 | stop | −1.00R | −$10.00 | doubtful |
| 546 | Mon 14 15:20 | 15:00 | yes | NQ | SHORT | 29054.50 | 29091.00 | 36.50 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 548 | Mon 14 15:50 | 15:30 | yes | NQ | SHORT | 29196.75 | 29281.00 | 84.25 | 0.96 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 549 | Mon 14 17:10 | 17:00 | yes | ES | SHORT | 7642.00 | 7644.25 | 2.25 | 1.11 / 2.11 / 3.11 | stop | −1.00R | −$10.00 |  |
| 550 | Mon 14 17:20 | 17:00 | yes | ES | SHORT | 7636.50 | 7637.76 | 1.26 | 1.98 / 2.98 / 3.98 | stop | −1.00R | −$10.00 | doubtful |
| 551 | Mon 14 17:40 | 17:30 | yes | ES | SHORT | 7644.25 | 7646.25 | 2.00 | 1.25 / 2.25 / 3.25 | T1 → T2 → T3 | +2.35R | +$23.50 |  |
| 552 | Mon 14 17:40 | 17:30 | no | NQ | SHORT | 29280.25 | 29286.00 | 5.75 | 3.26 / 4.26 / 5.26 | stop | −1.00R | −$10.00 |  |
| 553 | Mon 14 18:00 | 18:00 | no | NQ | SHORT | 29280.50 | 29301.00 | 20.50 | 1.00 / 2.00 / 3.00 | T1 → T2 → T3 | +2.10R | +$21.00 |  |
| 554 | Mon 14 18:10 | 18:00 | no | NQ | LONG | 29285.50 | 29284.00 | 1.50 | 12.50 / 13.50 / 14.50 | stop | −1.00R | −$10.00 | doubtful |
| 555 | Mon 14 18:30 | 18:30 | no | NQ | LONG | 29261.00 | 29259.00 | 2.00 | 9.38 / 10.38 / 11.38 | stop | −1.00R | −$10.00 |  |
| 556 | Mon 14 18:50 | 18:30 | no | NQ | LONG | 29271.50 | 29259.00 | 12.50 | 1.50 / 2.50 / 3.50 | stop | −1.00R | −$10.00 |  |
| 557 | Mon 14 19:10 | 19:00 | yes | NQ | LONG | 29235.25 | 29174.00 | 61.25 | 1.00 / 1.94 / 3.00 | stop | −1.00R | −$10.00 |  |
| 559 | Mon 14 20:00 | 20:00 | no | NQ | LONG | 29153.00 | 29149.00 | 4.00 | 4.69 / 5.69 / 6.69 | T1 → T2 → T3 | +5.79R | +$57.88 |  |
| 560 | Mon 14 20:10 | 20:00 | no | GC | SHORT | 4326.50 | 4332.20 | 5.70 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 | doubtful |
| 561 | Mon 14 20:30 | 20:30 | no | GC | SHORT | 4337.50 | 4346.20 | 8.70 | 1.00 / 2.00 / 3.00 | T1 → stop | −0.40R | −$4.00 |  |
| 562 | Tue 15 06:20 | 06:00 | no | GC | SHORT | 4330.00 | 4333.20 | 3.20 | 1.00 / 2.00 / 3.00 | T1 → stop | −0.40R | −$4.00 |  |
| 566 | Tue 15 16:10 | 16:00 | no | GC | SHORT | 4330.70 | 4338.20 | 7.50 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 567 | Tue 15 17:00 | 17:00 | no | GC | SHORT | 4335.60 | 4340.20 | 4.60 | 1.00 / 2.00 / 3.00 | T1 → stop | −0.40R | −$4.00 |  |
| 568 | Tue 15 23:20 | 23:00 | no | GC | SHORT | 4326.90 | 4331.20 | 4.30 | 1.00 / 2.00 / 3.00 | T1 → T2 → stop | +0.50R | +$5.00 |  |
| 569 | Wed 16 01:50 | 01:30 | yes | GC | SHORT | 4327.40 | 4332.20 | 4.80 | 1.00 / 2.00 / 3.00 | T1 → stop | −0.40R | −$4.00 |  |
| 570 | Wed 16 03:10 | 03:00 | no | GC | LONG | 4367.40 | 4357.90 | 9.50 | 1.00 / 2.00 / 3.00 | T1 → T2 → T3 | +2.10R | +$21.00 |  |
| 571 | Wed 16 04:10 | 04:00 | no | GC | SHORT | 4367.10 | 4376.20 | 9.10 | 1.00 / 2.00 / 2.96 | stop | −1.00R | −$10.00 |  |
| 577 | Wed 16 14:10 | 14:00 | yes | GC | SHORT | 4371.20 | 4376.20 | 5.00 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 | doubtful |
| 578 | Wed 16 14:20 | 14:00 | yes | GC | SHORT | 4374.20 | 4380.20 | 6.00 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 579 | Wed 16 14:40 | 14:30 | yes | GC | SHORT | 4382.70 | 4388.20 | 5.50 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 580 | Wed 16 14:50 | 14:30 | yes | GC | SHORT | 4392.40 | 4400.20 | 7.80 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 584 | Thu 17 02:10 | 02:00 | no | GC | LONG | 4325.40 | 4316.80 | 8.60 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 585 | Thu 17 03:00 | 03:00 | no | GC | LONG | 4315.20 | 4306.80 | 8.40 | 1.00 / 1.98 / 3.00 | T1 → T2 → T3 | +2.09R | +$20.93 | doubtful |
| 586 | Thu 17 09:10 | 09:00 | no | GC | SHORT | 4354.00 | 4360.20 | 6.20 | 1.00 / 2.00 / 3.00 | T1 → stop | −0.40R | −$4.00 |  |
| 587 | Thu 17 13:10 | 13:00 | yes | GC | SHORT | 4406.60 | 4413.30 | 6.70 | 0.96 / 1.85 / 3.00 | stop | −1.00R | −$10.00 |  |
| 588 | Fri 18 04:10 | 04:00 | no | GC | LONG | 4398.30 | 4391.80 | 6.50 | 1.00 / 2.00 / 3.00 | stop | −1.00R | −$10.00 |  |
| 589 | Fri 18 04:30 | 04:30 | no | GC | LONG | 4396.90 | 4391.80 | 5.10 | 1.00 / 2.00 / 2.92 | T1 → T2 → T3 | +2.07R | +$20.69 |  |
| 590 | Fri 18 05:40 | 05:30 | yes | GC | LONG | 4412.30 | 4407.80 | 4.50 | 1.00 / 2.00 / 3.00 | T1 → T2 → T3 | +2.10R | +$21.00 |  |
