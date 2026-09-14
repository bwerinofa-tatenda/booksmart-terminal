# NQ per-signal assembly, 2026-09-13 review

Product NQ, 20 constructed signals (490, 491, 492, 493, 500, 501, 507, 509, 513, 514, 515, 516,
517, 518, 519, 526, 527, 528, 529, 532), assembled from the pages committed at `780af280`
(`scores.md`, `capture.md`) and `9d464c0d` (`dossier-index.md`).

**Stopped 2026-09-14 at 8 of 20 blocks** (490 to 509), by operator ruling: the window's image
carried only one of the 09-05 review's fixes, so the remaining 12 ids were not assembled. See
`tasks/signal-review-2026-09-13.md` STATUS.

<!-- vale Google.Headings = NO -->
<!-- The headings below are structured identifiers (id, code, side, tier, time), not prose. -->

### 490 · 080926ASIA1 · NQ LONG · LOW · 09-08 05:10Z

- **Outcome.** T1, T2, and T3 all STOP_FIRST; `stop_at` 05:11, `t1_at` 05:20 (after the stop).
  MFE/MAE 6.19/21.57 R at 60 minutes, 6.19/42.48 R at 240 minutes, 6.19/52.57 R at 1440 minutes.
  Live status INVALIDATED with STOP_HIT at 05:10:07, and the tape agrees. This signal resolved live
  inside its own generation minute, STOP_HIT at +7 seconds, so the tape's forward window starts the
  next minute and cannot confirm or refute that resolution. `complete = no` (the 1440-minute
  window) is the scorer's wall-clock artifact, not missing tape.
- **Went wrong or right.** The stop fired one minute after generation, before any target touch; T1
  was touched at 05:20, nine minutes after the stop. No bar preceded the stop, so no pre-stop
  excursion is measured. Last target reached: none, last T R -1.00, beyond R not applicable. The
  whole-day MFE_R (unconditional) reached 6.19 R.
- **Overestimated.** The net of 2.25 and tier LOW priced a signal that resolved STOP_FIRST on T1,
  T2, and T3 alike. Stop distance is R 5.25 points; MAE_R at 60 minutes is 21.57, far past 1.00 R,
  so the stop was reached inside the first hour.
- **Underestimated.** T3 is priced at 4.95 R after the clamp against a whole-day MFE_R of 6.19 R, a
  gap of 1.24 R. No candidate reached past T3 before the stop (0
  candidates, 0 past T3, 0 hit). The T3 rung was clamped from a raw 29730.00 (raw R 5.57) to
  29726.75 (clamped R 4.95); the raw price's own race was also STOP_FIRST, so the clamp cost
  nothing measured. The dossier's KEY LEVELS section carries no lines for this signal, so none sat
  beyond T3.
- **Considered.** Trigger STACKING_AT_LEVEL:29500.25 + PULLING_AT_LEVEL:29471.25; regime
  CONTINUATION_UP, bias LONG, conviction WEAK, primary_p 0.45, rules_n 0; one of six dimensions
  aligned, dominant side LONG, flow vote LONG. Findings cd:NEUTRAL/BALANCED, svi:LONG/DRIFT_LONG,
  liq:NEUTRAL/BREAKOUT, vp:NEUTRAL/BALANCE, lt:NEUTRAL/NEUTRAL, opt:NEUTRAL/BALANCE; two of six
  (volume_profile, options) were degraded: volume_profile on developing_va_unimplemented and
  options on no_own_input. Gates H5, H9, H11 failed; H6, H7 skipped; recipe H5_NO_RECIPE, target
  H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.00 + E3 1.00 + E4 0.25 = 2.25, the printed net; with P4 -0.50 added
  the sum is 1.75, the digest's `counterfactual_net`. Final tier LOW; digest `mode` shadow, `emit`
  False, `primary_reason` SCORE_BELOW_FLOOR, `counterfactual_tier` LOW,
  `construction_primary_reason` H5_NO_RECIPE, `stop_cap_exceeded` True, `low_stop_too_wide` True.

### 491 · 080926ASIA2 · NQ LONG · LOW · 09-08 05:20Z

- **Outcome.** T1, T2, and T3 all STOP_FIRST; `stop_at` 05:25, no `t1_at` printed. MFE/MAE
  1.48/14.17 R at 60 minutes, 1.48/19.81 R at 240 minutes, 1.48/24.23 R at 1440 minutes. Live status
  INVALIDATED with STOP_HIT at 05:25:58, inside the tape's `stop_at` minute, and the tape agrees.
  `complete = no` (the 1440-minute window) is the scorer's wall-clock artifact, not missing tape.
- **Went wrong or right.** The stop fired five minutes after generation, before any target touch.
  Last target reached: none, last T R -1.00, beyond R 2.48 (MFE_R to stop 1.48, reached 05:22). The
  whole-day MFE_R stayed at 1.48 R, the same as the to-stop figure.
- **Overestimated.** The net of 2.25 and tier LOW priced a signal that resolved STOP_FIRST on T1,
  T2, and T3 alike. Stop distance is R 12.00 points; MAE_R at 60 minutes is 14.17, far past 1.00 R,
  so the stop was reached inside the first hour.
- **Underestimated.** T3 is priced at 3.56 R against a whole-day MFE_R of only 1.48 R; the tape did
  not exceed the pricing here, nothing measured. No candidate reached past T3 before the stop (0
  candidates, 0 past T3, 0 hit). The dossier's KEY LEVELS section carries no lines for this signal,
  so none sat beyond T3.
- **Considered.** Trigger LARGE_TRADE:BUY:15 + STACKING_AT_LEVEL:29500.25 +
  PULLING_AT_LEVEL:29471.25; regime CONTINUATION_UP, bias LONG, conviction WEAK, primary_p 0.45,
  rules_n 0; one of six dimensions aligned, dominant side LONG, flow vote LONG. Findings
  cd:NEUTRAL/BALANCED, svi:LONG/DRIFT_LONG, liq:NEUTRAL/BREAKOUT, vp:NEUTRAL/BALANCE,
  lt:NEUTRAL/NEUTRAL, opt:NEUTRAL/BALANCE; two of six (volume_profile, options) were degraded:
  volume_profile on developing_va_unimplemented and options on no_own_input. Gates H5, H9, H11
  failed; H6, H7 skipped; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.00 + E3 1.00 + E4 0.25 = 2.25, the printed net; with P4 -0.50 added
  the sum is 1.75, the digest's `counterfactual_net`. Final tier LOW; digest `mode` shadow, `emit`
  False, `primary_reason` SCORE_BELOW_FLOOR, `counterfactual_tier` LOW,
  `construction_primary_reason` H5_NO_RECIPE, `stop_cap_exceeded` True, `low_stop_too_wide` True.

### 492 · 080926ASIA3 · NQ LONG · LOW · 09-08 05:40Z

- **Outcome.** T1, T2, and T3 all STOP_FIRST; `stop_at` 05:41, no `t1_at` printed. MFE/MAE
  -0.65/4.56 R at 60 minutes, -0.65/6.78 R at 240 minutes, 0.07/8.52 R at 1440 minutes. Live status
  INVALIDATED with STOP_HIT at 05:42:07, about a minute after the tape's `stop_at`, and the tape
  agrees. Entry never reached forward on this row (`scores.md` §5; the 60-minute MFE_R is
  negative), so the printed fill is doubtful. `complete = no` (the 1440-minute window) is the
  scorer's wall-clock artifact, not missing tape.
- **Went wrong or right.** The stop fired one minute after generation, before any target touch. No
  bar preceded the stop, so no pre-stop excursion is measured. Last target reached: none, last T R
  -1.00. The whole-day MFE_R was 0.07, essentially flat.
- **Overestimated.** The net of 2.25 and tier LOW priced a signal that resolved STOP_FIRST on T1,
  T2, and T3 alike. Stop distance is R 30.50 points; MAE_R at 60 minutes is 4.56, well past 1.00 R,
  so the stop was reached inside the first hour.
- **Underestimated.** T3 is priced at 3.00 R against a whole-day MFE_R of 0.07 R; the tape did not
  exceed the pricing here, nothing measured. One candidate is on record but none reached past T3
  before the stop (1 candidate, 0 past T3, 0 hit). The dossier's KEY LEVELS section carries no
  lines for this signal, so none sat beyond T3.
- **Considered.** Trigger LARGE_TRADE:BUY:25 + STACKING_AT_LEVEL:29550.25 +
  PULLING_AT_LEVEL:29441.75; regime CONTINUATION_UP, bias LONG, conviction WEAK, primary_p 0.45,
  rules_n 0; one of six dimensions aligned, dominant side LONG, flow vote LONG. Findings
  cd:NEUTRAL/BALANCED, svi:LONG/DRIFT_LONG, liq:NEUTRAL/BREAKOUT, vp:NEUTRAL/BALANCE,
  lt:NEUTRAL/NEUTRAL, opt:NEUTRAL/BALANCE; two of six (volume_profile, options) were degraded:
  volume_profile on developing_va_unimplemented and options on no_own_input. Gates H5, H9, H11
  failed; H6, H7 skipped; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.00 + E3 1.00 + E4 0.25 = 2.25, the printed net; with P4 -0.75 added
  the sum is 1.50, the digest's `counterfactual_net`. Final tier LOW; digest `mode` shadow, `emit`
  False, `primary_reason` SCORE_BELOW_FLOOR, `counterfactual_tier` LOW,
  `construction_primary_reason` H5_NO_RECIPE, `stop_cap_exceeded` True, `low_stop_too_wide` True.

### 493 · 080926ASIA4 · NQ LONG · LOW · 09-08 06:00Z

- **Outcome.** T1, T2, and T3 all STOP_FIRST; `stop_at` 06:01, `t1_at` 07:06 (after the stop).
  MFE/MAE 6.50/43.33 R at 60 minutes, 18.83/88.50 R at 240 minutes, 50.67/123.83 R at 1440 minutes.
  Live status INVALIDATED with STOP_HIT at 06:00:23, and the tape agrees. R here is 1.50 points, a
  six-tick stop, so every R figure quoted on this row is inflated relative to the points distance.
  This signal also resolved live inside its own generation minute, STOP_HIT at +23 seconds, so the
  tape's forward window starts the next minute and cannot confirm or refute that resolution.
  `complete = no` (the 1440-minute window) is the scorer's wall-clock artifact, not missing tape.
- **Went wrong or right.** The stop fired under one minute after generation. No bar preceded the
  stop, so no pre-stop excursion is measured. Last target reached: none, last T R -1.00. The
  whole-day MFE_R reached 50.67, a figure inflated by the 1.50-point stop rather than an unusually
  large move in points.
- **Overestimated.** The net of 2.25 and tier LOW priced a signal that resolved STOP_FIRST on T1,
  T2, and T3 alike. Stop distance is R 1.50 points (a six-tick stop); MAE_R at 60 minutes is 43.33,
  far past 1.00 R, so the stop was reached inside the first hour, though the tight stop distance
  itself inflates this R figure.
- **Underestimated.** T3 is priced at 14.50 R (21.75 points) against a whole-day MFE_R of 50.67 R, a
  gap of 36.17 R, again a figure inflated by the 1.50-point stop. capture.md records 4 candidates,
  all 4 past T3, with 0 hit before the stop. The dossier's KEY LEVELS section carries no lines for
  this signal, so none sat beyond T3.
- **Considered.** Trigger LARGE_TRADE:BUY:25 + STACKING_AT_LEVEL:29889.0 +
  PULLING_AT_LEVEL:29679.75; regime CONTINUATION_UP, bias LONG, conviction WEAK, primary_p 0.45,
  rules_n 0; one of six dimensions aligned, dominant side LONG, flow vote LONG. Findings
  cd:NEUTRAL/BALANCED, svi:LONG/DRIFT_LONG, liq:NEUTRAL/BREAKOUT, vp:NEUTRAL/BALANCE,
  lt:NEUTRAL/NEUTRAL, opt:NEUTRAL/BALANCE; two of six (volume_profile, options) were degraded:
  volume_profile on developing_va_unimplemented and options on no_own_input. Gates H5 and H9
  failed; H11 is not in the failed list on this row, which carries `low_stop_too_wide` False; H6
  and H7 skipped; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.00 + E3 1.00 + E4 0.25 = 2.25, the printed net; with P4 -0.50 added
  the sum is 1.75, the digest's `counterfactual_net`. Final tier LOW; digest `mode` shadow, `emit`
  False, `primary_reason` SCORE_BELOW_FLOOR, `counterfactual_tier` LOW,
  `construction_primary_reason` H5_NO_RECIPE, `stop_cap_exceeded` False, `low_stop_too_wide` False
  (`risk_ticks` 6 against `stop_cap_ticks` 12).

### 500 · 080926NY1 · NQ SHORT · LOW · 09-08 17:10Z

- **Outcome.** T1, T2, and T3 all STOP_FIRST; `stop_at` 17:11, `t1_at` 18:48 (after the stop).
  MFE/MAE -0.04/1.35 R at 60 minutes, 2.55/1.35 R at 240 minutes, 7.17/1.36 R at 1440 minutes. Live
  status INVALIDATED with STOP_HIT at 17:31:14, 20 minutes after the tape's `stop_at`, and the tape
  agrees. Entry never reached forward on this row (`scores.md` §5; the 60-minute MFE_R is
  negative), so the printed fill is doubtful. `complete = no` (the 1440-minute window) is the
  scorer's wall-clock artifact, not missing tape; `scores.json` also marks the 240-minute window
  incomplete on this row.
- **Went wrong or right.** The stop fired one minute after generation, well before the later target
  touch. No bar preceded the stop, so no pre-stop excursion is measured. Last target reached: none,
  last T R -1.00. The whole-day MFE_R reached 7.17.
- **Overestimated.** The net of 2.25 and tier LOW priced a signal that resolved STOP_FIRST on T1,
  T2, and T3 alike. Stop distance is R 35.25 points; MAE_R at 60 minutes is 1.35, past 1.00 R, so
  the stop was reached inside the first hour.
- **Underestimated.** T3 is priced at 3.00 R against a whole-day MFE_R of 7.17 R, a gap of 4.17 R.
  capture.md records 7 candidates, 3 past T3, with 0 hit before the stop. The dossier's KEY LEVELS
  section lists VAH 29660.0, POC 29610.0, VAL 29550.0, call_wall 29599.1, and put_wall 29599.1; for
  this SHORT, beyond T3 (29480.00) means a lower price, and none of the five lines sit below it, so
  none sat beyond T3.
- **Considered.** Trigger LARGE_TRADE:BUY:16; regime CONTINUATION_DOWN, bias SHORT, conviction
  WEAK, primary_p 0.45, rules_n 0; one of six dimensions aligned, dominant side SHORT, flow vote
  SHORT. Findings cd:SHORT/UNREWARDED, liq:NEUTRAL/BREAKOUT, vp:NEUTRAL/BALANCE,
  lt:NEUTRAL/TWO_SIDED, opt:NEUTRAL/BALANCE, svi:SHORT/DRIFT_SHORT; two of six (volume_profile,
  options) were degraded: volume_profile on developing_va_unimplemented and options on
  hedging_data_stale. Gates H5, H9, H11 failed; H6, H7 skipped; recipe H5_NO_RECIPE, target
  H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.00 + E3 1.00 + E4 0.25 = 2.25, the printed net; with P4 -0.75 added
  the sum is 1.50, the digest's `counterfactual_net`. Final tier LOW; digest `mode` shadow, `emit`
  False, `primary_reason` SCORE_BELOW_FLOOR, `counterfactual_tier` LOW,
  `construction_primary_reason` H5_NO_RECIPE, `stop_cap_exceeded` True, `low_stop_too_wide` True.

### 501 · 080926NY2 · NQ SHORT · LOW · 09-08 17:40Z

- **Outcome.** T1, T2, and T3 all HIT_BEFORE_STOP; no `stop_at` printed, `t1_at` 18:00. MFE/MAE
  1.24/-0.26 R at 60 minutes, 3.55/-0.26 R at 240 minutes, 8.05/0.25 R at 1440 minutes. Live status
  CLOSED with TARGET_HIT[0] at 18:41:54, [1] at 19:07:39, and [2] at 20:30:14, 42, 20, and 40
  minutes after the tape's touches at 18:00, 18:48, and 19:50; the tape agrees. `complete = no`
  (the 1440-minute window) is the scorer's wall-clock artifact, not missing tape; `scores.json` also
  marks the 240-minute window incomplete on this row.
- **Went wrong or right.** T1 was reached at 18:00, 20 minutes after generation, and the last target
  reached is T3, with no stop touch forward (stopped=no).
  MFE_R to stop is 8.05 (reached 09-09 12:16), beyond R 5.05, beyond ATR 3.48. The whole-day MFE_R
  is also 8.05, the same as the to-stop figure since the stop was never touched forward.
- **Overestimated.** The verdict is HIT_BEFORE_STOP on T1, T2, and T3 alike (net 2.25, tier LOW), a
  win on all three rungs, so nothing measured against the verdict. Stop distance is R 36.25 points;
  MAE_R at 60 minutes is -0.26, negative: for this SHORT the tape's high never traded back up to the
  entry inside the first hour, well below 1.00 R, so nothing measured on the stop-distance
  comparison either.
- **Underestimated.** T3 is priced at 3.00 R against a whole-day MFE_R of 8.05 R, a gap of 5.05 R.
  capture.md §6 names two candidates past T3 that the tape reached before the stop, both hit: 3 ATR
  at 29466.77 (4.36 R, last T R 3.00, first touch 09-09 09:48) and prior cash low at 29468.00
  (4.32 R, first touch 09-09 09:47), matching the 2 of 2 past-T3 hits in §1. No KEY LEVELS line from
  the dossier's macro brief sat beyond T3 at 29516.00: the section lists VAH 29660.0, POC 29610.0,
  VAL 29550.0, call_wall 29599.1, and put_wall 29599.1, all of which sit above (not beyond, for a
  SHORT) the T3 price.
- **Considered.** Trigger LARGE_TRADE:SELL:16; regime CONTINUATION_DOWN, bias SHORT, conviction
  WEAK, primary_p 0.45, rules_n 0; one of six dimensions aligned, dominant side SHORT, flow vote
  SHORT. Findings cd:SHORT/UNREWARDED, liq:NEUTRAL/BREAKOUT, vp:NEUTRAL/BALANCE,
  lt:NEUTRAL/TWO_SIDED, opt:NEUTRAL/BALANCE, svi:SHORT/DRIFT_SHORT; two of six (volume_profile,
  options) were degraded: volume_profile on developing_va_unimplemented and options on
  hedging_data_stale. Gates H5, H9, H11 failed; H6, H7 skipped; recipe H5_NO_RECIPE, target
  H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 1.00 + E3 1.00 + E4 0.25 = 2.25, the printed net; with P4 -0.75 added
  the sum is 1.50, the digest's `counterfactual_net`. Final tier LOW; digest `mode` shadow, `emit`
  False, `primary_reason` SCORE_BELOW_FLOOR, `counterfactual_tier` LOW,
  `construction_primary_reason` H5_NO_RECIPE, `stop_cap_exceeded` True, `low_stop_too_wide` True.

### 507 · 090926NY1 · NQ LONG · LOW · 09-09 14:10Z

- **Outcome.** T1, T2, and T3 are all printed HIT_BEFORE_STOP in scores.md's tape-based table;
  `stop_at` 14:18, `t1_at` 14:11. MFE/MAE 3.20/5.09 R at 60 minutes, 3.20/9.06 R at 240 minutes,
  3.20/27.04 R at 1440 minutes. Live status INVALIDATED, with TARGET_HIT[0] at 14:11:48,
  TARGET_HIT[1] at 14:12:00, and STOP_HIT at 14:29:00, 11 minutes after the tape's `stop_at`; no
  TARGET_HIT[2] is recorded. The tape and live record disagree on T3: the tape reads touched, live
  reads not touched, and the printed reason (`scores.md` §4) is "unexplained". `complete = no` (the
  1440-minute window) is the scorer's wall-clock artifact, not missing tape.
- **Went wrong or right.** On the tape T1, T2, and T3 were all touched at 14:11, the minute after
  generation, and the stop at 14:18, seven minutes later; live recorded only the T1 and T2 touches
  before its STOP_HIT at 14:29:00. Last target per capture.md: T3, last T R 3.07, beyond R 0.13
  (MFE_R to stop 3.20, reached 14:11). The whole-day MFE_R is also 3.20, the same as the to-stop
  figure.
- **Overestimated.** The tape verdict is HIT_BEFORE_STOP on T1, T2, and T3 alike (net 3.25, tier
  LOW), a win on all three rungs, so nothing measured against the verdict. Stop distance is R 17.50
  points; MAE_R at 60 minutes is 5.09, past 1.00 R, so the tape's adverse excursion reached the
  stop distance within the hour, at the tape's `stop_at` of 14:18.
- **Underestimated.** T3 is priced at 3.07 R against a whole-day MFE_R of 3.20 R, a small gap of
  0.13 R. capture.md §1 shows 5 candidates, all 5 past T3, with 0 hit before the stop. §7 records
  the T2 rung clamped from a raw 29552.75 to 29549.00 (raw R 2.07 against clamped R 1.86); the raw
  price's own race was HIT_BEFORE_STOP (first touch 09-09 14:11), so the clamp gave up 0.21 R of
  measured room on T2. Two KEY LEVELS lines from the dossier's macro brief sat beyond T3 at
  29570.25: VAH 29625.0 and POC 29595.0.
- **Considered.** Trigger LARGE_TRADE:SELL:15 + STACKING_AT_LEVEL:29714.0 +
  PULLING_AT_LEVEL:29499.75; regime CONTINUATION_UP, bias LONG, conviction WEAK, primary_p 0.40,
  rules_n 1; two of six dimensions aligned, dominant side LONG, flow vote LONG. Findings
  vp:NEUTRAL/BALANCE, svi:LONG/DRIFT_LONG, cd:NEUTRAL/BALANCED, liq:NEUTRAL/TWO_SIDED,
  lt:NEUTRAL/NEUTRAL, opt:LONG/BALANCE; two of six (volume_profile, large_trades) were degraded:
  volume_profile on developing_va_unimplemented and large_trades on absorption_at_levels_absent.
  Gates H5, H9, H11 failed; H6, H7 skipped; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop
  SKIPPED.
- **Confident because.** E1 2.00 + E3 1.00 + E4 0.25 = 3.25, the printed net; with P4 -0.50 added
  the sum is 2.75, the digest's `counterfactual_net`. Final tier LOW; digest `mode` shadow, `emit`
  True, `primary_reason` null, `counterfactual_tier` LOW, `construction_primary_reason`
  H5_NO_RECIPE, `stop_cap_exceeded` True, `low_stop_too_wide` True.

### 509 · 090926NY2 · NQ LONG · LOW · 09-09 14:30Z

- **Outcome.** T1, T2, and T3 all STOP_FIRST; `stop_at` 15:09, no `t1_at` printed. MFE/MAE
  0.99/2.45 R at 60 minutes, 0.99/2.45 R at 240 minutes, 0.99/7.74 R at 1440 minutes. Live status
  INVALIDATED with STOP_HIT at 15:18:06, 9 minutes after the tape's `stop_at`, and the tape agrees.
  `complete = no` (the 1440-minute window) is the scorer's wall-clock artifact, not missing tape.
- **Went wrong or right.** The stop fired 39 minutes after generation, before any target touch.
  MFE_R to stop is 0.99 (reached 15:00), beyond R 1.99. The whole-day MFE_R is also 0.99, the same
  as the to-stop figure.
- **Overestimated.** The net of 3.25 and tier LOW priced a signal that resolved STOP_FIRST on T1,
  T2, and T3 alike. Stop distance is R 59.50 points; MAE_R at 60 minutes is 2.45, past 1.00 R, so
  the stop was reached inside the first hour.
- **Underestimated.** T3 is priced at 3.00 R against a whole-day MFE_R of 0.99 R; the tape did not
  exceed the pricing here, nothing measured. capture.md records 9 candidates, 2 past T3, with 0 hit
  before the stop. The dossier's KEY LEVELS section lists VAH 29625.0, POC 29595.0, VAL 29435.0,
  call_wall 29192.4, and put_wall 29417.4, all below T3 at 29682.00, so none sat beyond T3.
- **Considered.** Trigger LARGE_TRADE:BUY:27 + PULLING_AT_LEVEL:29544.75; regime CONTINUATION_UP,
  bias LONG, conviction WEAK, primary_p 0.40, rules_n 1; two of six dimensions aligned, dominant
  side LONG, flow vote LONG. Findings vp:NEUTRAL/BALANCE, svi:LONG/DRIFT_LONG, cd:NEUTRAL/BALANCED,
  liq:NEUTRAL/TWO_SIDED, lt:NEUTRAL/NEUTRAL, opt:LONG/BALANCE; two of six (volume_profile,
  large_trades) were degraded: volume_profile on developing_va_unimplemented and large_trades on
  absorption_at_levels_absent. Gates H5, H9, H11 failed; H6, H7 skipped; recipe H5_NO_RECIPE,
  target H9_TARGET_UNSOURCED, stop SKIPPED.
- **Confident because.** E1 2.00 + E3 1.00 + E4 0.25 = 3.25, the printed net; with P4 -0.75 added
  the sum is 2.50, the digest's `counterfactual_net`. Final tier LOW; digest `mode` shadow, `emit`
  True, `primary_reason` null, `counterfactual_tier` LOW, `construction_primary_reason`
  H5_NO_RECIPE, `stop_cap_exceeded` True, `low_stop_too_wide` True.
