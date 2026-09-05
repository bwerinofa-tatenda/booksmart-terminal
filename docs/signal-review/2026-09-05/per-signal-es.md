# Per-signal review, ES, 2026-09-05

Signals 423, 425, 426, 427, 451, 459, 470; source artefacts at commit `6b4d46f7`.

<!-- vale Google.Headings = NO -->
The block headings below are id, code, product, side, tier, timestamp, and
class list, not prose, so sentence-style capitalization does not apply to
them.

### 423 · 020926LON1 · ES SHORT · LOW · 09-02 10:10Z · classes B

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 09-02 11:09, T1 never reached. MFE/MAE 0.34/1.00 R at 60 min, 0.34/8.34 R at 1440 min. Live: INVALIDATED, STOP_HIT, agrees with the tape.
- **Went wrong or right.** The plan never traded toward T1 (7612.75); price moved only 0.34 R in its favor before the stop fired 59 minutes after generation, then kept moving against the short side to 8.34 R by the next day.
- **Overestimated.** The SHORT continuation thesis: E1 and E3 both priced continuation down, but MFE capped at 0.34 R against a 1 R first target, and MAE grew to 8.34 R by 1440 minutes, well past the 8.75 point stop.
- **Underestimated.** The size of the reversal after the stop: MAE grew from 1.00 R at 60 minutes to 8.34 R at 1440 minutes, over eight times the original stop distance, nothing in the decision priced that scale of continuation against the short.
- **Considered.** Trigger `LARGE_TRADE:SELL:25 + STACKING_AT_LEVEL:7800.0 + PULLING_AT_LEVEL:7800.0`; directive regime CONTINUATION_DOWN, bias SHORT, conviction WEAK, 0 rules; panel 1 dimension aligned, dominant side SHORT, flow vote SHORT. Findings: liq NEUTRAL/TWO_SIDED, vp NEUTRAL/BALANCE (degraded), lt NEUTRAL/TWO_SIDED, opt NEUTRAL/BALANCE, svi SHORT/DRIFT_SHORT, cd NEUTRAL/BALANCED. Gates failed H5, H9, H11; skipped H6, H7; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; `emit=false SCORE_BELOW_FLOOR, sent under shadow`.

### 425 · 020926LON2 · ES SHORT · LOW · 09-02 11:20Z · classes B

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 09-02 11:33, 13 minutes after generation. MFE/MAE 0.10/3.10 R at 60 min, 0.10/8.00 R at 1440 min. Live: INVALIDATED, STOP_HIT, agrees with the tape.
- **Went wrong or right.** The plan barely moved in its favor, 0.10 R at every horizon, before stopping 13 minutes after generation, and the adverse move kept building to 8.00 R by the next day.
- **Overestimated.** The SHORT continuation thesis: E1 and E3 both priced continuation down against a 1 R first target at 7624.75, but the tape delivered only 0.10 R of favorable movement before the stop.
- **Underestimated.** The size and speed of the reversal: MAE was already 3.10 R at 60 minutes and reached 8.00 R by 1440 minutes, none of which the decision priced.
- **Considered.** Trigger `LARGE_TRADE:SELL:27 + STACKING_AT_LEVEL:7800.0 + PULLING_AT_LEVEL:7800.0`; directive regime CONTINUATION_DOWN, bias SHORT, conviction WEAK, 0 rules; panel 1 dimension aligned, dominant side SHORT, flow vote SHORT. Findings: opt NEUTRAL/BALANCE, lt NEUTRAL/TWO_SIDED, vp NEUTRAL/BALANCE (degraded), liq NEUTRAL/TWO_SIDED, cd NEUTRAL/BALANCED, svi SHORT/DRIFT_SHORT. Gates failed H5, H9, H11; skipped H6, H7; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; `emit=false SCORE_BELOW_FLOOR, sent under shadow`.

### 426 · 020926LON3 · ES SHORT · LOW · 09-02 11:40Z · classes B, D, E, F

- **Outcome.** T1 HIT_BEFORE_STOP at 11:43, T2 and T3 STOP_FIRST; stop touched 11:59. MFE/MAE 1.00/4.87 R at 60 min, 1.00/14.40 R at 1440 min. Live: INVALIDATED, STOP_HIT; disagrees with the tape on T1 (§7.5: the 11:43 bar low is exactly T1, and the live tracker samples one print per exchange second, so a single-print touch can pass between samples, not a lag effect, feed age was 4 s).
- **Went wrong or right.** The plan paid to T1 (7636.75) 3 minutes after generation, then reversed and stopped at 11:59, 19 minutes after generation, with MAE growing to 14.40 R by the next day.
- **Overestimated.** The continuation-down thesis: E1 and E3 priced it despite the signal's own trigger being an 80-lot BUY print, opposite the SHORT side; the 3.75 point stop was inside the first hour's MAE of 4.87 R, far too tight for the volatility that followed.
- **Underestimated.** The reversal the trigger itself already carried: `LARGE_TRADE:BUY:80` foreshadowed exactly the move that produced the 14.40 R adverse excursion by 1440 minutes, and nothing in net priced that contradiction.
- **Considered.** Trigger `LARGE_TRADE:BUY:80`; directive regime CONTINUATION_DOWN, bias SHORT, conviction WEAK, 0 rules; panel 1 dimension aligned, dominant side SHORT, flow vote SHORT. Findings: opt NEUTRAL/BALANCE, lt NEUTRAL/TWO_SIDED, vp NEUTRAL/BALANCE (degraded), liq NEUTRAL/TWO_SIDED, cd NEUTRAL/BALANCED, svi SHORT/DRIFT_SHORT. Gates failed H5, H9, H11; skipped H6, H7; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; `emit=false SCORE_BELOW_FLOOR, sent under shadow`; re-emission, second same-side ES signal in 20 minutes (425 at 11:20).

### 427 · 020926LON4 · ES SHORT · LOW · 09-02 12:00Z · classes B, E

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 12:14. MFE/MAE 1.27/2.27 R at 60 min, 1.27/8.77 R at 1440 min. Live: INVALIDATED, STOP_HIT, agrees with the tape.
- **Went wrong or right.** The plan stopped 14 minutes after generation at 12:14; price then touched the T1 level (7640.75) at 12:53, after the stop had already fired, and MAE kept growing to 8.77 R by the next day.
- **Overestimated.** The continuation-down thesis: E1 and E3 priced it, but the 5.50 point stop sat well inside the first hour's MAE of 2.27 R, more than four times the stop distance.
- **Underestimated.** The scale and duration of the reversal: MAE reached 8.77 R by 1440 minutes, and the tape only touched the mechanical T1 level after the position was already stopped out.
- **Considered.** Trigger `LARGE_TRADE:SELL:31`; directive regime CONTINUATION_DOWN, bias SHORT, conviction WEAK, 0 rules; panel 1 dimension aligned, dominant side SHORT, flow vote SHORT. Findings: opt NEUTRAL/BALANCE, lt NEUTRAL/TWO_SIDED, vp NEUTRAL/BALANCE (degraded), liq NEUTRAL/TWO_SIDED, cd NEUTRAL/BALANCED, svi SHORT/DRIFT_SHORT. Gates failed H5, H9, H11; skipped H6, H7; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; `emit=false SCORE_BELOW_FLOOR, sent under shadow`; re-emission, third same-side ES signal in 40 minutes (425 at 11:20, 426 at 11:40, 427 at 12:00).

### 451 · 030926NY1 · ES LONG · LOW · 09-03 13:10Z · classes B, D

- **Outcome.** T1, T2 and T3 all HIT_BEFORE_STOP, at 13:12, 13:16 and 13:30; stop never touched. MFE/MAE 7.18/-0.12 R at 60 min, 16.59/-0.12 R at 1440 min. Live: ACTIVE, TARGET_HIT on all three targets, agrees with the tape.
- **Went wrong or right.** The plan paid to T3 (7707.75) within 20 minutes of generation, well inside the first hour, and MFE kept growing to 16.59 R by the next day with no adverse excursion recorded at any horizon.
- **Overestimated.** Nothing: the plan paid to T3 inside the first hour, and the negative MAE means price never traded back down to the 7696.00 entry.
- **Underestimated.** The size of the continuation: the brief's call_wall/put_wall level at 7711.2, only 3.58 R beyond entry against T3's 2.76 R, was well inside the 14.94 R MFE reached by 240 minutes, so the tape cleared it by a wide margin nothing in the decision priced.
- **Considered.** Trigger `LARGE_TRADE:SELL:85`, opposite the LONG side; directive regime CONTINUATION_UP, bias LONG, conviction WEAK, 0 rules; panel 1 dimension aligned, dominant side LONG, flow vote LONG. Findings: svi LONG/DRIFT_LONG, opt NEUTRAL/BALANCE, lt NEUTRAL/TWO_SIDED, vp NEUTRAL/BALANCE (degraded), liq NEUTRAL/BREAKOUT, cd LONG/TRENDING. Gates failed H5, H9, H11; skipped H6, H7; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; `emit=false SCORE_BELOW_FLOOR, sent under shadow`.

### 459 · 030926NY2 · ES LONG · LOW · 09-03 13:40Z · classes A-PAST-T1, E

- **Outcome.** T1 HIT_BEFORE_STOP, T2 HIT_BEFORE_STOP, T3 STOP_FIRST; stop touched 14:01, live status INVALIDATED (STOP_HIT, TARGET_HIT[0], TARGET_HIT[1]). The artefacts disagree on the T1 timestamp: `scores.md` puts the tape's first touch at 13:41, one minute after generation, while the dossier's live `hit_at` reads 13:44:52. MFE/MAE 2.35/2.85 R at 60 min, 10.35/2.95 R at 1440 min.
- **Went wrong or right.** The plan paid to T1 and T2 within its first minutes, then reversed and stopped at 14:01, 21 minutes after generation, before MFE kept building to 10.35 R by the next day.
- **Overestimated.** Not the direction: the LONG-aligned E1/E3 plus TRANSITION_ALIGN called the eventual move correctly, but the mechanical ladder assumed a smooth run to T3 (7729.75), and the tape round-tripped to the stop before resuming higher.
- **Underestimated.** The feed age at send: §7.1 records 298 seconds of lag, and by send the exchange close (7720.25) was already past T1 (7719.75), so part of the plan's first-target move had already happened before the signal reached the tape.
- **Considered.** Trigger `LARGE_TRADE:BUY:32 + STACKING_AT_LEVEL:7713.0 + PULLING_AT_LEVEL:7713.0`; directive regime CONTINUATION_UP, bias LONG, conviction WEAK, 0 rules; panel 1 dimension aligned, dominant side LONG, flow vote LONG. Findings: svi LONG/DRIFT_LONG, opt NEUTRAL/BALANCE, lt NEUTRAL/TWO_SIDED, vp NEUTRAL/BALANCE (degraded), liq NEUTRAL/BREAKOUT, cd LONG/TRENDING. Gates failed H5, H9, H11; skipped H6, H7; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 + TRANSITION_ALIGN 1.0 = net 3.25, tier LOW; `emit=true`; re-emission, second same-side ES signal in 30 minutes (451 at 13:10).

### 470 · 040926LON1 · ES LONG · LOW · 09-04 07:10Z · classes B, D

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 12:30, over 5 hours after generation, and T1 was never reached. MFE/MAE 0.62/0.11 R at 60 min, 0.73/4.92 R at 1440 min. Live: INVALIDATED, STOP_HIT, agrees with the tape.
- **Went wrong or right.** The plan sat close to flat for over five hours, MFE never exceeding 0.73 R, before the stop finally fired at 12:30 and MAE grew to 4.92 R by the next day.
- **Overestimated.** The continuation-up thesis: E1 and E3 priced it against a trigger that was itself a 32-lot SELL, opposite the LONG side; MFE peaked at 0.73 R across the whole holding period, short of the 1 R needed to reach T1 (7766.50).
- **Underestimated.** The scale of the reversal after the stop: MAE reached 4.92 R by 1440 minutes, up from 0.19 R at 240 minutes, nothing in the decision priced a move that size against the long.
- **Considered.** Trigger `LARGE_TRADE:SELL:32`, opposite the LONG side; directive regime CONTINUATION_UP, bias LONG, conviction WEAK, 0 rules; panel 1 dimension aligned, dominant side LONG, flow vote LONG. Findings: opt NEUTRAL/BALANCE, lt NEUTRAL/NEUTRAL (degraded, "a large print is live with nothing to judge it against"), vp NEUTRAL/BALANCE (degraded), liq NEUTRAL/TWO_SIDED, cd NEUTRAL/BALANCED, svi LONG/DRIFT_LONG. Gates failed H5, H9, H11; skipped H6, H7; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; `emit=false SCORE_BELOW_FLOOR, sent under shadow`.
<!-- vale Google.Headings = YES -->
