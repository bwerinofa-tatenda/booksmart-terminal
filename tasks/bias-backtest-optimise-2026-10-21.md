# Bias backtest: optimising the base case on GC + NQ (2026-10-21)

**STATUS:** study extended to session 2026-10-21 on the live runs; late stored runs replaced (D653)
**LAST UPDATED:** 2026-10-21 14:00Z (extend_probe; D653 data fix)

**DONE:**
- Dashboard reverted to the seven-case page (index v7, trades v6, verdicts v5),
  https://claude.ai/artifact/VJ8NfGvtqXwaK6bzusSho2.
- Probes, run on `scripts/bias_backtest.py` at main and the replay
  `D:/booksmart-data/research/bias_replay_2026-10-19.jsonl` (21 sessions, 09-21 to 10-19, split at
  `REPLAY_DISCOVERY_LAST` = 2026-10-02). Scripts and their outputs are in
  `tasks/bias-backtest-optimise-2026-10-21/`, committed with this file, the ES ruling and ledger 8.80
  in 1901b29c. Run one with
  `$env:PYTHONPATH="src;scripts"; $env:PYTHONIOENCODING="utf-8"; python tasks/bias-backtest-optimise-2026-10-21/<name>.py`.
  - `optimise_probe.py`: durations, the path before the first half exits, breakeven before TP1,
    a time stop, loss limits through the engine, add legs by TP1 state, 1R in dollars.
  - `cluster_probe.py`: with no limit, a trade's result by the losses before it in the session.
  - `plateau_probe.py`: the two halves compared, R by session, a session-shuffle control.
  - `plateau_side_probe.py`: each half by side and by the session's net move, and the bias's own
    60-minute forward move by half.

- The reply of 2026-10-21 as a doc, with the next steps, at the operator's request:
  https://claude.ai/artifact/99DnnG9M3WsoTHBt17cBa7 ("Bias backtest: optimisation review").

- The operator's go, "proceed with all steps", recorded in `tasks/operator-rulings.md` under
  2026-10-21 with the brief `tasks/bias-backtest-cases3-planner-brief-2026-10-21.md`.

- The cases plan `tasks/bias-backtest-cases3-plan-2026-10-21.md`, frozen 2026-10-21; the planner
  stopped on the session limit after writing every section, and I closed its STATUS.

- Implementation, Steps 1.1 to 3.3, fast-forwarded to main at 9f58b319 (report
  `tasks/bias-backtest-cases3-impl-report-2026-10-21.md`). Full suite 9878 passed, 1 skipped;
  ruff clean. Worktree removed.
- D652 and the parent CONTRACT's `**AMENDED:**` line; the in-sample run
  `tasks/bias-backtest-cases3-results-2026-10-21.md` (C4 the only candidate, control holds, no
  edge; numbers in D652).
- Dashboard Part C: cases C1 to C5 added (index v8, trades v7, verdicts v6), exported with the
  scratch `export.py` reading `an.cases`.
- Forward replay launched 2026-10-21 05:48Z at main 36c40e8a (plan step C-4): `bias_replay.py
  --oldest 2026-10-20 --newest 2026-10-20 --products GC NQ --budget-usd 5 --concurrency 4`, 91 marks.
  The only commit on the prompt paths since 10-18 is 68429179, an error-handling fix, so no prompt
  change is mixed in.
- `confidence_probe.py` (operator question, 2026-10-21): HIGH-confidence biases don't do better.
  HIGH is 21 of 1,213 LONG/SHORT runs and 2 of 243 C1 trades; LOW trades averaged +0.226R (t
  +1.69), MEDIUM +0.078R (t +1.38), both near zero in the holdout. Output in `confidence_probe.md`.
- `leak_probe.py` (operator question, 2026-10-21, "are we still leaking alpha" after the limit fires
  in Asia): no. The C1 limit fires in 41 of 42 product-sessions (Asia 20, London 19, US 2). The
  trades it skips, with the limit reset at London and US, lose: London 116 at -0.085R, US 159 at
  -0.070R, -20.9R in all, negative in both halves. Output in `leak_probe.md`.
- `london_probe.py` (operator question, 2026-10-21, "include the first half of the London session"):
  in the 20 product-sessions whose limit fired in Asia, a fresh 3 / -3R budget from 03:00 NY adds
  nothing. New entries until 06:15 NY: 39 trades at -0.010R (t -0.07), account +29.5R against
  +29.9R, max drawdown 7.7% to 11.6%. Until 05:00 +0.8R, until 07:15 -5.7R, all of London -7.2R.
  Cut-offs chosen after seeing the data. Output in `london_probe.md`.
- `sizing_probe.py` (operator question, 2026-10-21, size -1 micro after a loss and +1 after a win, per
  product): no rule beats flat 2 micros on return per drawdown. Flat +32.8% at 7.7% max drawdown;
  step (1 after a loss, 3 after a win) reset each session +36.7% at 10.0%, carried +31.0% at 10.5%;
  cumulative ladder reset +36.9% at 15.9%, carried +43.3% at 32.3% (up to 13 micros). The gain is
  the first half: trades after a win averaged +0.361R and after a loss +0.113R to 10-02, then
  +0.045R and -0.044R after. Every rule but step-carried loses more than flat after 10-02. Output in
  `sizing_probe.md`.
- `regime_probe.py` (operator question, 2026-10-21, "what can we do to improve October"): four
  fill-time filters named before the numbers. Only one is positive in both halves: trades against
  the previous session's net move (+25.6R / +5.3R, against +5.2R / -5.9R with it). Re-simulated
  as an entry filter: 218 trades, +28.4R, after 10-02 +3.3R against C1's -0.7R, return +35.6% at
  6.9% max drawdown (C1 +32.8% at 7.7%). The October drag is NQ in Asia, -10.6R on 45 trades
  after 10-02; GC Asia held (+7.9R / +5.9R). Low ATR beat high ATR in both halves, by less. Named
  as candidates on 2026-10-21, before any new session is read: K1 "only against the prior
  session", K2 "no NQ entries in Asia". Output in `regime_probe.md`.
- K1 by phase (operator question, 2026-10-21): London 69 trades +0.306R (t +2.26), +13.4R / +7.7R;
  New York 33 trades -1.3R (+2.2R / -3.5R); Asia 116 trades +8.6R (+9.5R / -0.9R). K1's rules,
  the result and the phase table added to the review doc
  https://claude.ai/artifact/99DnnG9M3WsoTHBt17cBa7 as "Trading against the previous session".
- `framing_probe.py` (operator question, 2026-10-21, "find the most optimal for asia framing and
  london framing", and how C1 and C1 with adds do under it): each of Asia and London takes C1, K1 or
  off for new positions, US off, chosen once on C1 as the highest total R to 10-02. Chosen: Asia C1,
  London K1, US off. On C1 232 trades, +39.1R (+34.1R / +5.0R), +0.169R (t +2.86), +44.6% at 6.2%
  max drawdown; with add-ons 206 trades, +32.1R (+33.6R / -1.4R), 10.6% drawdown; on C2 223 trades,
  +42.0R (+36.7R / +5.3R), +52.9% at 8.1%. NQ in Asia still loses after 10-02 (-10.6R on C1). K1 was
  named after October was seen, so the framing is a candidate only. K1 everywhere reads 219 trades
  and +30.0R here against regime_probe's 218 and +28.4R, because this probe takes the session from
  the fill bar and regime_probe from the signal's end. Output in `framing_probe.md`. Added to the
  dashboard as cases F1 (C1), F2 (C1 with add-ons) and F3 (C2): index v13, trades v9, verdicts v8.
- `drawdown_probe.py` (operator question, 2026-10-21, "whats causing the draw downs in f3"): seven
  falls of 3% or more. The deepest, 8.1% from 09-28 to 10-01, is runs of full 1R stops on single
  2-micro positions in the first hours of Asia on both products, the same trades F1 takes (F1 -$916
  on those signals, F3 -$1,174). Adds lose almost nothing themselves (2 losers of 36, -$17), but
  they cut the runner: in the 10-13 to 10-19 fall F3 lost $1,113 where F1 lost $121 on the same
  signals. Output in `drawdown_probe.md`.
- D653 (operator, 2026-10-21): the 502 stored 30m runs that fired about 29 minutes late (10-14
  to 10-19) were replaced in place with the on-mark replay's answers, after a copy into
  `research.outlook_runs_late_backup_20261021`; script `fix_late_runs.py`, b98b8d7b.
- `extend_probe.py` (operator, 2026-10-21, "extend the study to today"): replay runs through session
  10-19, live runs from 2026-10-19 21:30Z. Sessions to 10-19 reproduce exactly for all six cases.
  The live and forward-replay answers for 10-20 agree on 34 of 46 GC marks and 35 of 45 NQ, and
  F1 on 10-20 reads +0.4R on the live runs against -2.7R on the replay. New sessions on F1: 10-20
  +0.4R, 10-21 -3.7R, all 19 trades in Asia. Whole run to 10-21: F1 251 trades +35.8R, +0.143R (t
  +2.41), +40.0% at 8.0%; F3 242 trades +37.7R, +46.4% at 10.7%. Output in `extend_probe.md`.
- Entry and bias-formation ideas (operator question, 2026-10-21), as a doc with a recommended order:
  https://claude.ai/artifact/AnV2CArhh1FnMDrRuZp1CJ ("30m bias: entry and bias-formation ideas").

**NEXT:** no more forward replays: the live runs are on the mark from session 2026-10-20 (D647),
and the operator asked for the study to read them (`tasks/operator-rulings.md`, 2026-10-21). Re-run
`extend_probe.py` after each session closes (22:00Z) to extend it. The forward reading (plan step
C-5) waits for 11 sessions after 10-19, about 2026-11-03.

**DECIDED:**
- ES leaves the bias strategy (operator, 2026-10-21, `tasks/operator-rulings.md`). Every number here
  is GC + NQ, 2 micros a position, $10,000 start.
- Nothing here is an edge test: every figure is in-sample on the same 21 sessions, and the second
  half is the replay's holdout. A change goes forward only as a pre-named case, read by half and
  then on sessions after 10-19.
- Breakeven before TP1, a time stop, and a looser or per-phase loss limit are rejected on these
  numbers (sections 2 and 3).

- No dynamic loss limit is built: no shape was given, and keeping 3 / -3R was my recommendation,
  which the operator went with in the go. C5, the no-bias control, is in the plan.

**OPEN:**
- The bias-formation option in `tasks/bias-formation-2026-10-21.md`, still the operator's pick.
- Whether steps 1 to 3 of the ideas doc's order (B1 and B2, then E3, E1 and E4, then B4 and B5 on
  years of bars) run now or after the forward sessions; asked in a comment on the doc.

## 1. The base case and how long trades last

Base, GC + NQ: 243 trades, +$3,284, +32.8%, max drawdown 7.7%, +29.9R. First half +30.6R (127
trades), second half -0.7R (116).

| Measure (minutes, fill to exit) | n | Mode | p25 | Median | p75 |
| --- | --- | --- | --- | --- | --- |
| Winners, whole position | 118 | 10 to 20 (16) | 24 | 44 | 72 |
| Losers, whole position | 125 | 10 to 20 (29) | 10 | 21 | 37 |
| Fill to TP1 | 105 | 10 to 20 (23) | 12 | 28 | 40 |
| Fill to full stop | 93 | 10 to 20 (28) | 10 | 19 | 32 |

TP1 fills within 60 minutes in 92 of 105; a full stop within 60 minutes in 88 of 93.

## 2. Exits: breakeven before TP1, a time stop, a structure stop

Stop 1.5 ATR, TP1 2 ATR (1.33R), TP2 3 ATR (2R). Breakeven is armed today after TP1, on the runner.

Path before the first half exits: 60 of 93 full stops first reached +0.25R, 38 reached +0.5R, 18
reached +0.75R, 4 reached +1R. Of the 105 TP1 winners, 56 first went -0.25R against, 29 went -0.5R,
13 went -0.75R.

Breakeven armed at +X R before TP1, an estimate on the same trades:

| Trigger | Trades changed | Stops turned to scratch | TP1 winners turned to scratch | Delta R | First half | Second half |
| --- | --- | --- | --- | --- | --- | --- |
| +0.5R | 91 | 38 | 33 | -1.8 | -6.8 | +5.0 |
| +0.75R | 52 | 18 | 21 | -10.0 | -10.0 | +0.0 |
| +1.0R | 23 | 4 | 9 | -7.7 | -5.7 | -2.0 |

Time stop, exit at the open N minutes after the fill if TP1 hasn't filled:

| N | Trades cut | Their actual R | R if cut | Delta R | First half | Second half |
| --- | --- | --- | --- | --- | --- | --- |
| 30 | 101 | +28.9 | +22.6 | -6.3 | -13.8 | +7.5 |
| 60 | 29 | +9.6 | +7.3 | -2.3 | -1.7 | -0.6 |
| 90 | 10 | +4.3 | +2.4 | -1.9 | -1.8 | -0.2 |
| 120 | 5 | +3.2 | +1.3 | -1.9 | -1.7 | -0.2 |

Both lose pooled. The two that help the second half (+0.5R, 30 minutes) cost more in the first, so
neither is a consistent lever.

Structure stop, the two 5-minute signal candles' extreme plus 1 tick: from entry it is p25 0.61R,
median 0.88R, p75 1.11R of today's stop. 12 of the 105 TP1 winners went beyond it first (they would
have been stopped), and in 53 of the 93 full stops it was tighter than 1.5 ATR (they would have lost
less). Not run through the engine; that is case C3.

## 3. Loss limits

Through the engine, per product:

| Limit | Trades | Net $ | Return | Max DD | Total R | First half R | Second half R |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 losses / -3R a session (base) | 243 | +3,284 | +32.8% | 7.7% | +29.9 | +30.6 | -0.7 |
| 2 / -2R a session | 147 | +545 | +5.4% | 16.1% | +2.3 | +6.3 | -4.0 |
| 3 / -3R per phase (Asia, London, US) | 517 | -535 | -5.4% | 33.2% | +7.4 | +24.5 | -17.2 |
| 2 / -2R per phase | 391 | -1,314 | -13.1% | 27.0% | -4.5 | +7.8 | -12.3 |
| No limit | 633 | -3,592 | -35.9% | 46.7% | -14.1 | +6.7 | -20.8 |

With no limit, fills by phase: Asia 237 trades +8.7R (+13.5 / -4.8), London 191 trades +1.2R
(+11.9 / -10.7), US 205 trades -24.1R (-18.8 / -5.3).

With no limit, by the product's losses earlier in the same session (`cluster_probe.md`, t clustered by
session):

| Losses before it | n | Mean R | t | Total R | First half mean | Second half mean |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 73 | -0.073 | -0.48 | -5.3 | +0.045 | -0.195 |
| 1 | 73 | +0.082 | +0.64 | +6.0 | +0.129 | +0.038 |
| 2 | 96 | +0.288 | +2.70 | +27.6 | +0.449 | +0.079 |
| 3 or more | 391 | -0.108 | -1.96 | -42.4 | -0.134 | -0.087 |

Reading: the limit works as a chop filter. Trades after a third loss lose in both halves, and the
extra trades a looser or per-phase limit lets in fall mostly in London and the US, which lose. The
limit also sits on a sharp peak: 2 / -2R earns +2.3R against +29.9R, and the gap is the 96 trades
taken after exactly two losses, a cell that shrank from +0.449R to +0.079R a trade in the second
half. So 3 / -3R stays the pre-named rule and is not tuned. The loss streak and the session's running
R showed no pattern.

## 4. Add-ons and sizing

The add-ons case, its add legs alone, by whether the first entry had already filled TP1:

| When the add filled | Adds | Net $ | R | First half R | Second half R |
| --- | --- | --- | --- | --- | --- |
| After TP1 (first entry's runner at breakeven) | 29 | +2,119 | +12.2 | +10.1 | +2.0 |
| Before TP1 | 54 | -606 | -5.6 | -1.5 | -4.2 |

In that case an add also moves the shared stop to the new entry's stop and disarms the older
entry's breakeven, unless `never_loosen` is set.

1R in dollars at 2 micros: GC median $111 (p25 93, p75 138, range 33 to 408), NQ median $118
(p25 92, p75 148, range 52 to 280). The same trades at a constant $121 risk each (the mean 1R,
fractional size allowed): +36.2%, max drawdown 7.7%. Not split by half.

Prop sizing: the risk manual's R is 0.2% of equity, against about 1.2% here. Scaled to 0.2%, the
same trades give about +6% with about a 1.3% drawdown, and on a $10,000 account that is $20 a trade,
below one micro at a typical stop. A day where both products hit -3R at today's size is about -$700,
over a 3% daily loss limit.

## 5. Why the equity curve flattens after 10-02

10-02 is `REPLAY_DISCOVERY_LAST`, so the flat part is the replay's holdout. The 10-20 report already
had it with ES included: base +0.177R a trade in discovery, -0.026R in the holdout, +0.077R pooled
with clustered t 1.70, so no edge by its fixed bar (`tasks/bias-backtest-2026-10-19-results.md`). The rules were fixed before that run, so this is not a
tuning artefact.

| Product | Half | Trades | Win % | TP1 % | Full stop % | Mean win R | Mean loss R | Total R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GC | first | 60 | 52 | 47 | 35 | +1.23 | -0.89 | +12.4 |
| GC | second | 65 | 49 | 46 | 40 | +1.17 | -0.92 | +6.8 |
| NQ | first | 67 | 55 | 48 | 31 | +1.19 | -0.86 | +18.1 |
| NQ | second | 51 | 35 | 29 | 49 | +1.14 | -0.85 | -7.5 |

- **NQ's hit rate collapsed; win and loss sizes didn't change.** NQ longs in the second half: 20
  trades, 20% won, -10.1R. NQ trades against the session's net move (hindsight, a diagnostic only):
  21 trades, 14% won, -11.5R.
- **The first half was lumpy.** 09-22 (+3.0R), 09-25 (+8.5R) and 09-28 (+9.5R) made +21.5R of its
  +30.6R; the other seven sessions made +9.1R. The second half's sessions ran -3.5R to +4.8R.
- **GC's first half came from shorts**: +17.7R on 32 shorts, -5.3R on 28 longs. Its second half was
  even across sides (+3.7 / +3.1).
- **The bias itself got worse at being right.** Its 60-minute forward move in the bias direction:
  GC -0.063 ATR (first half, 269 runs) to -0.292 (298), NQ -0.034 (260) to -0.165 (289). It was
  negative in both halves, so the bias alone never showed a forward edge; the profit came from the
  trade layer (trigger, exits, limit) in the sessions that ran.
- **Not chance alone, by one control.** Shuffling whole sessions between the halves (20,000 times,
  seed 20261021) gives a gap of at least +31.2R in 1.3% of shuffles. With 21 sessions it can't tell
  a change in the market from a lucky early stretch.
- **Market shape doesn't explain it.** Share of the session range kept at the close: GC 0.47 to
  0.42, NQ 0.43 to 0.49. NQ got slightly trendier while its trades got worse. Median ranges: GC 72.9
  to 59.9 points, NQ 454.8 to 478.4.
- The daily limit was hit in 19 of 20 product-sessions in the first half and 22 of 22 in the second.

## 6. Proposed next: a cases plan

Pre-named, GC + NQ, each read pooled, by half, and by time of day (ruling 2026-09-24), then on
sessions after 10-19 as they are replayed:

- **C1**: the base case on GC + NQ.
- **C2**: adds only after the first entry's TP1, older stops never loosen.
- **C3**: structure stop (two-candle extreme plus 1 tick, floor 8 ticks, cap 1.5 ATR) with constant
  dollar risk.
- **C4**: C2 and C3 together.

Offered, not run (no unrequested control arm): the no-bias control. It takes the same trigger and
management on either side with no bias, and says what the bias is worth in R.
