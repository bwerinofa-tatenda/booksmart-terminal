# GC per-signal assembly, 2026-09-05 review

Product GC, 18 constructed signals (414, 415, 416, 418, 420, 421, 422, 443, 463, 471, 473, 474,
478, 479, 480, 482, 485, 489), assembled from the artefacts landed at commit `6b4d46f7`.

<!-- vale Google.Headings = NO -->
<!-- The headings below are structured identifiers (id, code, side, tier, time, classes), not prose. -->

### 414 · 020926ASIA1 · GC SHORT · MEDIUM · 09-02 02:10Z · classes none

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 02:20, roughly ten minutes after entry,
  though the tape's own T1 stamp (03:35) shows the level was eventually reached anyway. MFE/MAE
  +0.33/+2.14 R at 60 min, +1.02/+3.20 R at 240 min. Live: STOP_HIT, agreeing with the tape.
- **Went wrong or right.** The plan never opened any room to work: the stop fired within the
  first ten minutes and the position closed for a full loss, well before the tape's own delayed
  T1 touch.
- **Overestimated.** The SHORT continuation thesis, built on E1 3.0, E3 2.0 and E4 1.0 with
  TRANSITION_ALIGN confirming at +1.0, priced a clean break lower that the tape refuted almost
  immediately: MAE reached 2.14 R by 60 minutes, well past the 1 R stop.
- **Underestimated.** Nothing in the KEY LEVELS list (4350.1 liquidity, 4381.0 VAH, 4374.0 POC,
  4359.0 VAL, 4400.0 call and put walls) sat below T3 at 4308.6, so no further downside level was
  in view; nothing measurable beyond the stop distance itself.
- **Considered.** Trigger LARGE_TRADE:SELL:22 + STACKING_AT_LEVEL:4335.0 + PULLING_AT_LEVEL:4405.0;
  regime CONTINUATION_DOWN, bias SHORT, conviction STRONG, primary_p 0.70, rules_n 0; three of six
  panel dimensions aligned, dominant side SHORT, flow vote SHORT. Of the six findings (vp, lt,
  opt, svi, cd, liq), two (vp and lt) were degraded. Gates H5 and H9 failed; H6 and H7 skipped;
  H10 and H11 passed; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 3.0 + E3 2.0 + E4 1.0 + TRANSITION_ALIGN 1.0 = net 7.0, tier MEDIUM (a
  raw HIGH clamped down because only three of six dimensions aligned); emit=true.

### 415 · 020926ASIA2 · GC SHORT · MEDIUM · 09-02 02:30Z · classes E

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 02:37, seven minutes after entry.
  MFE/MAE +2.35/+1.60 R at 60 min, +3.46/+3.72 R at 240 min. Live: STOP_HIT, agreeing with the
  tape.
- **Went wrong or right.** The plan built some room, MFE reached over 2 R inside the first hour,
  but the position still reversed and closed on a full stop rather than any target.
- **Overestimated.** The same SHORT continuation thesis as 414 (E1 3.0, E3 2.0, E4 1.0) was
  undercut by TRANSITION_ALIGN at -1.0, and the tape's MAE of 3.72 R by 240 minutes shows the
  adverse move outgrew the initial 1 R risk several times over.
- **Underestimated.** The KEY LEVELS list is identical to 414's and none sits below T3 at 4332.2
  on the short side; the tape's own MFE of 2.35 R at 60 minutes shows real room was available
  before the reversal, more than the eventual stop allowed for.
- **Considered.** Trigger LARGE_TRADE:SELL:50 + STACKING_AT_LEVEL:4335.8 + PULLING_AT_LEVEL:4335.8;
  regime CONTINUATION_DOWN, bias SHORT, conviction STRONG, primary_p 0.70, rules_n 0; three of six
  dimensions aligned, dominant side SHORT, flow vote SHORT. Two of six findings (vp and lt) were
  degraded. Gates H5 and H9 failed; H6 and H7 skipped; H10 and H11 passed; recipe H5_NO_RECIPE,
  target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 3.0 + E3 2.0 + E4 1.0 + TRANSITION_ALIGN -1.0 = net 5.0, tier MEDIUM;
  emit=true. Second same-side GC signal in twenty minutes, following 414.

### 416 · 020926ASIA3 · GC SHORT · MEDIUM · 09-02 02:40Z · classes D, E, F-status

- **Outcome.** T1, T2 and T3 all HIT_BEFORE_STOP, at 02:55, 03:06 and 03:24. MFE/MAE +4.21/+0.12 R
  at 60 min, +4.21/+2.19 R at 240 min. Live: STOP_HIT plus all three TARGET_HIT events, agreeing
  with the tape; live status still reads INVALIDATED once the run closed, which is the F-status
  pattern rather than a real disagreement.
- **Went wrong or right.** The plan paid through all three targets inside 44 minutes of entry, a
  clean full win with only 0.12 R of early adverse excursion.
- **Overestimated.** Nothing: the plan paid to T3 well inside the first hour.
- **Underestimated.** Nothing measurable; MAE stayed under 0.2 R for the first 60 minutes, so the
  tape gave the position almost no adverse test before it ran to T3.
- **Considered.** Trigger LARGE_TRADE:BUY:21 + STACKING_AT_LEVEL:4352.6 + PULLING_AT_LEVEL:4340.2,
  a BUY print opposite the SHORT signal side; regime CONTINUATION_DOWN, bias SHORT, conviction
  STRONG, primary_p 0.70, rules_n 0; three of six dimensions aligned, dominant side SHORT, flow
  vote SHORT. Two of six findings (vp and lt) were degraded. Gates H5, H9 and H11 failed; H6 and
  H7 skipped; H10 passed; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 3.0 + E3 2.0 + E4 1.0 + P2 -0.5 + TRANSITION_ALIGN -1.0 = net 4.5,
  tier MEDIUM; emit=true. Third same-side GC signal in thirty minutes, following 414, and 415.

### 418 · 020926ASIA4 · GC LONG · MEDIUM · 09-02 03:10Z · classes none

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 03:34, 24 minutes after entry, though
  the tape's own T1 stamp (05:15) shows the level was eventually reached anyway. MFE/MAE
  +0.54/+1.36 R at 60 min, +2.43/+1.36 R at 240 min. Live: STOP_HIT, agreeing with the tape.
- **Went wrong or right.** The position built modest room, MFE only 0.54 R inside the first hour,
  then reversed and closed on a full stop before any target.
- **Overestimated.** The LONG continuation thesis (E1 1.0, E3 1.5, E4 0.5, TRANSITION_ALIGN +1.0)
  priced a break higher that never developed inside the loss window; the stop distance of 127
  ticks against a 60-minute MAE of only 1.36 R suggests the position had reasonable room rather
  than an unusually tight stop.
- **Underestimated.** None of the KEY LEVELS (4350.2 liquidity resistance, 4378.0 VAH, 4361.0 POC,
  4351.0 VAL, 4400.0 call wall, 4350.0 put wall) sit beyond T3 at 4384.6 on the long side; nothing
  measurable beyond the stop distance itself.
- **Considered.** Trigger LARGE_TRADE:BUY:29 + STACKING_AT_LEVEL:4352.3 + PULLING_AT_LEVEL:4354.3;
  regime CONTINUATION_UP, bias LONG, conviction MODERATE, primary_p 0.60, rules_n 0; two of six
  dimensions aligned, dominant side LONG, flow vote LONG. Two of six findings (vp and lt) were
  degraded. Gates H5, H9 and H11 failed; H6 and H7 skipped; H10 passed; recipe H5_NO_RECIPE,
  target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 1.0 + E3 1.5 + E4 0.5 + TRANSITION_ALIGN 1.0 = net 4.0, tier MEDIUM;
  emit=true.

### 420 · 020926ASIA5 · GC LONG · LOW · 09-02 03:40Z · classes E

- **Outcome.** T1, T2 and T3 all HIT_BEFORE_STOP, at 03:54, 05:15 and 05:30; no stop stamp is
  recorded. MFE/MAE +1.79/+0.66 R at 60 min, +4.36/+0.66 R at 240 min. Live: ACTIVE with all three
  TARGET_HIT events, agreeing with the tape.
- **Went wrong or right.** The plan paid through all three targets by 05:30, under two hours after
  entry, with a maximum adverse excursion of only 0.66 R along the way.
- **Overestimated.** Nothing: the plan paid to T3 within the session.
- **Underestimated.** Nothing measurable; MAE held at 0.66 R across every horizon measured, so
  the position was never seriously tested.
- **Considered.** Trigger LARGE_TRADE:BUY:75 + STACKING_AT_LEVEL:4334.0 + PULLING_AT_LEVEL:4340.0;
  regime CONTINUATION_UP, bias LONG, conviction MODERATE, primary_p 0.60, rules_n 0; two of six
  dimensions aligned, dominant side LONG, flow vote LONG. Two of six findings (vp and lt) were
  degraded. Gates H5, H9 and H11 failed; H6 and H7 skipped; H10 passed; recipe H5_NO_RECIPE,
  target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 1.0 + E3 1.5 + E4 0.5 + P2 -0.5 = net 2.5, tier LOW, sitting exactly
  on the 2.5 floor rather than below it; emit=true. Second same-side GC signal in thirty minutes,
  following 418.

### 421 · 020926LON1 · GC SHORT · MEDIUM · 09-02 09:10Z · classes F-status

- **Outcome.** T1, T2 and T3 all HIT_BEFORE_STOP, at 09:14, 09:23 and 09:27, all within seventeen
  minutes of entry. MFE/MAE +3.73/-0.09 R at 60 min, +3.73/+5.89 R at 240 min. Live: STOP_HIT plus
  all three TARGET_HIT events, agreeing with the tape; live status reads INVALIDATED once a later
  stop touch (11:14) closed the run, the F-status pattern rather than a real disagreement.
- **Went wrong or right.** The plan paid through all three targets inside seventeen minutes, a
  clean full win, and a later, separate stop touch at 11:14 only closed the record after the fact.
- **Overestimated.** Nothing: the plan paid to T3 well inside the first hour.
- **Underestimated.** Nothing measurable in the first 60 minutes; MAE was negative (-0.09 R),
  meaning price never traded back to entry before the run to T3. The 240-minute MAE of 5.89 R
  belongs to the same day's wider swing after the targets had already resolved.
- **Considered.** Trigger LARGE_TRADE:SELL:22 + STACKING_AT_LEVEL:4368.4 + PULLING_AT_LEVEL:4363.0;
  regime CONTINUATION_DOWN, bias SHORT, conviction STRONG, primary_p 0.70, rules_n 0; three of six
  dimensions aligned, dominant side SHORT, flow vote SHORT. One of six findings (vp) was degraded.
  Gates H5 and H9 failed; H6 and H7 skipped; H10 and H11 passed; recipe H5_NO_RECIPE, target
  H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 3.0 + E3 2.0 + E4 1.0 = net 6.0, tier MEDIUM; emit=true.

### 422 · 020926LON2 · GC SHORT · MEDIUM · 09-02 09:30Z · classes E

- **Outcome.** T1 HIT_BEFORE_STOP at 10:06; T2 and T3 STOP_FIRST. Stop touched 11:09. MFE/MAE
  +1.37/+0.73 R at 60 min, +1.37/+10.80 R at 240 min. Live: STOP_HIT plus TARGET_HIT[0], agreeing
  with the tape.
- **Went wrong or right.** The plan paid through T1 within 36 minutes, then gave the gain back and
  reversed hard enough to close on the stop rather than T2 or T3.
- **Overestimated.** The SHORT continuation thesis (E1 3.0, E3 2.0, E4 1.0) paid its first target
  but did not sustain: MAE of 10.80 R by 240 minutes shows the reversal ran far past the
  position's own risk once it turned.
- **Underestimated.** None of the KEY LEVELS (4360.0 liquidity support, 4378.0 VAH, 4370.0 POC,
  4351.0 VAL, 4400.0 call and put walls) sit below T3 at 4340.8 on the short side; the scale of
  the reversal after T1, MAE growing from 0.73 R to 10.80 R between 60 and 240 minutes, is what
  the decision did not price.
- **Considered.** Trigger LARGE_TRADE:SELL:22 + STACKING_AT_LEVEL:4355.0 + PULLING_AT_LEVEL:4360.0;
  regime CONTINUATION_DOWN, bias SHORT, conviction STRONG, primary_p 0.70, rules_n 0; three of six
  dimensions aligned, dominant side SHORT, flow vote SHORT. One of six findings (vp) was degraded.
  Gates H5 and H9 failed; H6 and H7 skipped; H10 and H11 passed; recipe H5_NO_RECIPE, target
  H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 3.0 + E3 2.0 + E4 1.0 = net 6.0, tier MEDIUM; emit=true. Second
  same-side GC signal in twenty minutes, following 421.

### 443 · 030926ASIA1 · GC LONG · MEDIUM · 09-03 02:10Z · classes none

- **Outcome.** T1, T2 and T3 all HIT_BEFORE_STOP, at 02:30, 02:50 and 03:03, all within 53 minutes
  of entry. MFE/MAE +4.05/+0.90 R at 60 min, +7.55/+0.90 R at 240 min. Live: ACTIVE with all three
  TARGET_HIT events, agreeing with the tape.
- **Went wrong or right.** The plan paid through all three targets inside the first hour and kept
  running to 7.55 R by 240 minutes, a clean full win.
- **Overestimated.** Nothing: the plan paid to T3 well inside the first hour.
- **Underestimated.** Nothing measurable; MAE held flat at 0.90 R across every horizon, so the
  position was barely tested on the way up.
- **Considered.** Trigger LARGE_TRADE:BUY:26 + STACKING_AT_LEVEL:4456.8 + PULLING_AT_LEVEL:4452.0;
  regime CONTINUATION_UP, bias LONG, conviction STRONG, primary_p 0.70, rules_n 0; three of six
  dimensions aligned, dominant side LONG, flow vote LONG. Two of six findings (vp and lt) were
  degraded. Gates H5 and H9 failed; H6 and H7 skipped; H10 and H11 passed; recipe H5_NO_RECIPE,
  target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 3.0 + E3 2.0 + E4 1.0 + TRANSITION_ALIGN 1.0 = net 7.0, tier MEDIUM (a
  raw HIGH clamped down because only three of six dimensions aligned, the same clamp as 414);
  emit=true.

### 463 · 030926NY1 · GC LONG · MEDIUM · 09-03 17:10Z · classes D

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 18:31, 81 minutes after entry. MFE/MAE
  +0.90/+0.16 R at 60 min, +0.90/+1.64 R at 240 min. Live: STOP_HIT, agreeing with the tape.
- **Went wrong or right.** The position drifted with almost no early adverse move, MAE only 0.16 R
  at 60 minutes, then reversed and closed on a full stop before reaching T1.
- **Overestimated.** The LONG continuation thesis (E1 2.0, E3 1.5, E4 0.5) never priced the
  opposite-side print in its own trigger: the large trade was a SELL of 20 against a LONG signal,
  and the eventual reversal to the stop is consistent with that mismatch rather than with the
  stated continuation-up regime.
- **Underestimated.** None of the KEY LEVELS (4523.0 VAH, 4472.0 POC, 4427.0 VAL, 4500.0 call
  wall, 4400.0 put wall) sit beyond T3 at 4562.2 on the long side; the slow build to 1.64 R of
  adverse excursion by 240 minutes is what the decision did not price.
- **Considered.** Trigger LARGE_TRADE:SELL:20 + STACKING_AT_LEVEL:4620.0 + PULLING_AT_LEVEL:4534.9,
  a SELL print opposite the LONG signal side; regime CONTINUATION_UP, bias LONG, conviction
  MODERATE, primary_p 0.60, rules_n 0; two of six dimensions aligned, dominant side LONG, flow
  vote LONG. Two of six findings (vp and lt) were degraded. Gates H5, H9 and H11 failed; H6 and H7
  skipped; H10 passed; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 2.0 + E3 1.5 + E4 0.5 = net 4.0, tier MEDIUM; emit=true.

### 471 · 040926LON1 · GC SHORT · LOW · 09-04 07:10Z · classes D

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 07:29, 19 minutes after entry, though
  the tape's own T1 stamp (09:20) shows the level was eventually reached anyway. MFE/MAE
  +0.50/+5.89 R at 60 min, +1.42/+5.89 R at 240 min. Live: STOP_HIT, agreeing with the tape.
- **Went wrong or right.** The position opened little room, MFE only 0.50 R in the first hour,
  and reversed hard enough that MAE reached 5.89 R by 240 minutes on a full stop.
- **Overestimated.** The SHORT thesis was already downgraded a tier by its own conflict note
  (options reading mean-reversion against the flow read); the stop distance of 38 ticks against
  an eventual 5.89 R of adverse excursion shows the move ran far beyond what a 1 R stop was built
  to absorb.
- **Underestimated.** None of the KEY LEVELS (4504.6 liquidity support, 4524.0 VAH, 4520.0 POC,
  4515.0 VAL, 4500.0 call wall, 4400.0 put wall) sit below T3 at 4504.0 on the short side; the
  scale of the reversal, MAE reaching 5.89 R and staying there through 240 minutes, is what the
  WEAK-conviction call did not price.
- **Considered.** Trigger LARGE_TRADE:BUY:20 + STACKING_AT_LEVEL:4504.4 + PULLING_AT_LEVEL:4504.6,
  a BUY print opposite the SHORT signal side; regime CONTINUATION_DOWN, bias SHORT, conviction
  WEAK, primary_p 0.40, rules_n 1; two of six dimensions aligned, dominant side SHORT, flow vote
  SHORT; the brief's own conflict note flagged an options-versus-flow disagreement and downgraded
  conviction one tier. One of six findings (vp) was degraded. Gates H5, H9 and H11 failed; H6 and
  H7 skipped; H10 passed; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 2.0 + E3 1.0 + E4 0.25 + P2 -0.5 = net 2.75, tier LOW; emit=true.

### 473 · 040926LON2 · GC SHORT · LOW · 09-04 07:30Z · classes D, E

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 07:41, eleven minutes after entry,
  though the tape's own T1 stamp (09:15) shows the level was eventually reached anyway. MFE/MAE
  -0.07/+3.96 R at 60 min, +2.09/+3.96 R at 240 min. Live: STOP_HIT, agreeing with the tape.
- **Went wrong or right.** The position never opened favourable room in the first hour, MFE was
  slightly negative, and closed on a full stop within eleven minutes of entry.
- **Overestimated.** The same downgraded SHORT thesis as 471 (the same options-versus-flow
  conflict note) priced a break lower that reversed immediately; a negative 60-minute MFE means
  the tape never even traded through the entry price in the position's favour before the stop.
- **Underestimated.** None of the KEY LEVELS (4504.6, 4524.0 VAH, 4520.0 POC, 4515.0 VAL, 4500.0
  call wall, 4400.0 put wall) sit below T3 at 4505.8 on the short side; per §5's caveats this is
  one of the two rows (with 464) where the negative 60-minute MFE makes the printed entry itself
  doubtful for the forward window.
- **Considered.** Trigger LARGE_TRADE:BUY:20 + STACKING_AT_LEVEL:4516.2 + PULLING_AT_LEVEL:4513.5,
  a BUY print opposite the SHORT signal side; regime CONTINUATION_DOWN, bias SHORT, conviction
  WEAK, primary_p 0.40, rules_n 1; two of six dimensions aligned, dominant side SHORT, flow vote
  SHORT; the same conflict-note downgrade as 471. One of six findings (vp) was degraded. Gates H5,
  H9 and H11 failed; H6 and H7 skipped; H10 passed; recipe H5_NO_RECIPE, target
  H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 2.0 + E3 1.0 + E4 0.25 = net 3.25, tier LOW; emit=true. Second
  same-side GC signal in twenty minutes, following 471.

### 474 · 040926LON3 · GC LONG · LOW · 09-04 08:10Z · classes D

- **Outcome.** T1, T2 and T3 all STOP_FIRST; stop touched 09:11, 61 minutes after entry. MFE/MAE
  +0.38/+0.95 R at 60 min, +0.38/+2.21 R at 240 min. Live: STOP_HIT, agreeing with the tape.
- **Went wrong or right.** The position opened modest room, MFE 0.38 R, then gave it back and
  closed on a full stop within about an hour.
- **Overestimated.** The LONG thesis was priced with only one of six dimensions aligned and WEAK
  conviction (primary_p 0.45); the large trade in its own trigger was a SELL of 20 against the
  LONG side, and the tape's stop-first outcome is consistent with that mismatch.
- **Underestimated.** None of the KEY LEVELS (4525.0 VAH, 4520.0 POC, 4514.0 VAL, 4500.0 call
  wall, 4400.0 put wall) sit beyond T3 at 4551.8 (clamped) on the long side; the slow build to
  2.21 R of adverse excursion by 240 minutes is what the decision did not price.
- **Considered.** Trigger LARGE_TRADE:SELL:20 + STACKING_AT_LEVEL:4528.5 + PULLING_AT_LEVEL:4526.0,
  a SELL print opposite the LONG signal side; regime CONTINUATION_UP, bias LONG, conviction WEAK,
  primary_p 0.45, rules_n 0; one of six dimensions aligned, dominant side LONG, flow vote LONG.
  One of six findings (vp) was degraded. Gates H5, H9 and H11 failed; H6 and H7 skipped; H10
  passed; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 + TRANSITION_ALIGN 1.0 = net 3.25, tier LOW;
  emit=true.

### 478 · 040926NY1 · GC LONG · LOW · 09-04 14:10Z · classes A, C, D, F

- **Outcome.** T1 HIT_BEFORE_STOP at 14:15; T2 HIT_BEFORE_STOP at 15:19 (tape only, per §7.5); T3
  STOP_FIRST. Stop touched 18:02. MFE/MAE +1.57/+0.63 R at 60 min, +2.17/+1.07 R at 240 min. Live:
  STOP_HIT at 14:18:52. Disagrees with the tape on T1 and T2: the bars reach both levels while the
  signal was still live, feed lag per §7.5.
- **Went wrong or right.** The plan paid through T1 quickly and, on the tape's own read, through
  T2 as well, then gave the position back over nearly four hours to a full stop.
- **Overestimated.** The stop distance (115 ticks, no ATR floor available) against a 60-minute MAE
  of only 0.63 R shows the stop was not too tight; what the decision overestimated was the
  continuation itself once the print reversed after T2's tape-only touch.
- **Underestimated.** The feed was 1,010 seconds behind at send, with the exchange already trading
  between the entry and T1 by the time the message went out (entry 4471.3 had also printed 13:55
  to 13:57); the ATR was stale (`atr_points` null) so no volatility floor widened the 115-tick
  stop, and the KEY LEVELS' POC (4516.0) and VAH (4538.0), both beyond T3 at 4505.8, were never
  reached, the tape's MFE topped out at +2.17 R (about 4496.3) short of either.
- **Considered.** Trigger LARGE_TRADE:SELL:20 + STACKING_AT_LEVEL:4485.0 + PULLING_AT_LEVEL:4469.9,
  a SELL print opposite the LONG signal side; regime CONTINUATION_UP, bias LONG, conviction
  MODERATE, primary_p 0.60, rules_n 0; two of six dimensions aligned, dominant side LONG, flow
  vote LONG. Two of six findings (vp and lt) were degraded. Gates H5, H9 and H11 failed; H6 and H7
  skipped; H10 passed; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 2.0 + E3 1.5 + E4 0.5 + P2 -0.5 = net 3.5, tier LOW; emit=true.

### 479 · 040926NY2 · GC LONG · MEDIUM · 09-04 14:20Z · classes A-PAST-T1, C, E, F

- **Outcome.** T1 HIT_BEFORE_STOP at 14:21:58; T2 and T3 also HIT_BEFORE_STOP on the tape, both at
  14:21, though the signal was still live until 14:22:54 (unexplained, per §7.5). A later stop
  touch also appears on the tape at 18:01. MFE/MAE +11.61/-0.14 R at 60 min, +11.64/+1.64 R at 240
  min. Live: STOP_HIT plus TARGET_HIT[0]; disagrees with the tape on T2 and T3.
- **Went wrong or right.** On the tape's own read the plan paid through all three targets within
  about two minutes of entry; live tracking confirmed only the first before recording a stop.
- **Overestimated.** Nothing on the tape's own read: the plan paid to T3 within the first two
  minutes, well inside the first hour.
- **Underestimated.** The feed was 1,181 seconds behind at send, with the exchange already past T1
  (close 4478.7 against entry 4463.6); the ATR was stale (`atr_points` null) so the 28-tick stop
  carried no volatility floor, well below the 28-to-70 tick band GC normally runs when ATR is
  present.
- **Considered.** Trigger LARGE_TRADE:BUY:33 + STACKING_AT_LEVEL:4402.0 + PULLING_AT_LEVEL:4473.4;
  regime CONTINUATION_UP, bias LONG, conviction MODERATE, primary_p 0.60, rules_n 0; two of six
  dimensions aligned, dominant side LONG, flow vote LONG. Two of six findings (vp and lt) were
  degraded. Gates H5, H9 and H11 failed; H6 and H7 skipped; H10 passed; recipe H5_NO_RECIPE,
  target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 2.0 + E3 1.5 + E4 0.5 = net 4.0, tier MEDIUM; emit=true. Second
  same-side GC signal in ten minutes, following 478.

### 480 · 040926NY3 · GC LONG · MEDIUM · 09-04 14:30Z · classes A-PAST-T1, C, E, F

- **Outcome.** T1, T2 and T3 all HIT_BEFORE_STOP on the tape, at 14:31, 14:31 and 14:32, while the
  signal was still live until 14:33:12 (unexplained, per §7.5). Stop touched 14:52. MFE/MAE
  +5.04/+1.81 R at 60 min, +5.04/+2.87 R at 240 min. Live: STOP_HIT; disagrees with the tape on
  all three targets.
- **Went wrong or right.** On the tape's own read the plan paid through all three targets within
  two minutes of entry, then reversed to a stop about twenty minutes later.
- **Overestimated.** Nothing on the tape's own read: the plan paid to T3 well inside the first
  hour.
- **Underestimated.** The feed was 1,329 seconds behind at send, with the exchange already past
  T1; the ATR was stale (`atr_points` null) so the 47-tick stop carried no volatility floor.
- **Considered.** Trigger LARGE_TRADE:BUY:33 + STACKING_AT_LEVEL:4471.2 + PULLING_AT_LEVEL:4463.3;
  regime CONTINUATION_UP, bias LONG, conviction MODERATE, primary_p 0.60, rules_n 0; two of six
  dimensions aligned, dominant side LONG, flow vote LONG. Two of six findings (vp and lt) were
  degraded. Gates H5, H9 and H11 failed; H6 and H7 skipped; H10 passed; recipe H5_NO_RECIPE,
  target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 2.0 + E3 1.5 + E4 0.5 = net 4.0, tier MEDIUM; emit=true. Third
  same-side GC signal in twenty minutes, following 478, and 479.

### 482 · 040926NY4 · GC LONG · MEDIUM · 09-04 14:40Z · classes A-DOA, C, E, F

- **Outcome.** T1 touched live at 14:40:31, inside the generation minute the forward window
  excludes, so the tape reads T1 as not touched; T1, T2 and T3 all STOP_FIRST on the tape. Stop
  touched 14:41, one minute after entry. MFE/MAE +8.11/+9.78 R at 60 min, +8.11/+12.56 R at 240
  min. Live: STOP_HIT plus TARGET_HIT[0]; disagrees with the tape on T1.
- **Went wrong or right.** The exchange was already through the stop before the message was sent;
  the position closed within a minute of the signal existing, live-only confirming that T1 had
  already been touched inside the generation minute itself.
- **Overestimated.** The whole continuation thesis was already moot at send time: the exchange
  close was through the stop (4475.6 against a 4479.8 stop) 1,530 seconds before the signal
  reached the tape.
- **Underestimated.** The feed was 1,530 seconds behind at send; the ATR was stale (`atr_points`
  null) so the resulting 18-tick stop, far below GC's normal 28-to-70 tick floor band, carried no
  volatility floor at all.
- **Considered.** Trigger LARGE_TRADE:BUY:33 + STACKING_AT_LEVEL:4474.6 + PULLING_AT_LEVEL:4474.6;
  regime CONTINUATION_UP, bias LONG, conviction MODERATE, primary_p 0.60, rules_n 0; two of six
  dimensions aligned, dominant side LONG, flow vote LONG. Two of six findings (vp and lt) were
  degraded. Gates H5, H9 and H11 failed; H6 and H7 skipped; H10 passed; recipe H5_NO_RECIPE,
  target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 2.0 + E3 1.5 + E4 0.5 = net 4.0, tier MEDIUM; emit=true. Fourth
  same-side GC signal in thirty minutes, following 478, 479, and 480.

### 485 · 040926NY5 · GC LONG · MEDIUM · 09-04 15:00Z · classes A-DOA, C, E, F

- **Outcome.** T1 touched live at 15:00:55 and T2/T3 at 15:02:10. Both moments sit inside the
  generation minute or just after it, a span the forward window excludes, so the tape reads all
  three as not touched; T1, T2 and T3 all STOP_FIRST on the tape. Stop touched 15:01, one minute after entry. MFE/MAE
  +9.22/+5.61 R at 60 min, +9.22/+11.44 R at 240 min. Live: STOP_HIT plus all three TARGET_HIT
  events; disagrees with the tape on all three targets.
- **Went wrong or right.** The exchange was already through the stop before the message was sent;
  the position closed within a minute of the signal existing, live-only confirming that all three
  targets had already been touched.
- **Overestimated.** The whole continuation thesis was already moot at send time: the exchange
  close was through the stop (4473.0 against a 4477.8 stop) 1,790 seconds before the signal
  reached the tape.
- **Underestimated.** The feed was 1,790 seconds behind at send; the ATR was stale (`atr_points`
  null) so the resulting 18-tick stop, matching 482's, carried no volatility floor at all.
- **Considered.** Trigger LARGE_TRADE:BUY:31 + STACKING_AT_LEVEL:4472.7 + PULLING_AT_LEVEL:4477.7;
  regime CONTINUATION_UP, bias LONG, conviction MODERATE, primary_p 0.60, rules_n 0; two of six
  dimensions aligned, dominant side LONG, flow vote LONG. Two of six findings (vp and lt) were
  degraded. Gates H5, H9 and H11 failed; H6 and H7 skipped; H10 passed; recipe H5_NO_RECIPE,
  target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 2.0 + E3 1.5 + E4 0.5 = net 4.0, tier MEDIUM; emit=true. Fifth
  same-side GC signal in fifty minutes, following 478, 479, 480, and 482.

### 489 · 040926NY6 · GC LONG · MEDIUM · 09-04 17:10Z · classes A-marginal, D

- **Outcome.** T1 HIT_BEFORE_STOP at 17:20; T2 and T3 STOP_FIRST. Stop touched 17:32. MFE/MAE
  +1.17/+2.97 R at 60 min, +1.17/+2.97 R at 240 min. Live: STOP_HIT plus TARGET_HIT[0], agreeing
  with the tape.
- **Went wrong or right.** The plan paid through T1 within ten minutes, then reversed and closed
  on a full stop before T2.
- **Overestimated.** The LONG continuation thesis priced a break higher against a large trade that
  was in fact a SELL of 20; the stop distance of 70 ticks against a 240-minute MAE of 2.97 R shows
  the reversal ran past the initial risk but not by an extreme margin.
- **Underestimated.** The feed was 275 seconds behind at send, under the five-minute threshold
  used for the other lag rows, with the exchange trading between the stop and T1 at that point;
  the KEY LEVELS' resistance level at 4491.0 sits between entry and T2, and the tape's MFE topped
  out at 1.17 R (about 4488.0), just short of it.
- **Considered.** Trigger LARGE_TRADE:SELL:20 + STACKING_AT_LEVEL:4480.0 + PULLING_AT_LEVEL:4482.1,
  a SELL print opposite the LONG signal side; regime CONTINUATION_UP, bias LONG, conviction
  MODERATE, primary_p 0.60, rules_n 0; two of six dimensions aligned, dominant side LONG, flow
  vote LONG. One of six findings (vp) was degraded. Gates H5, H9 and H11 failed; H6 and H7
  skipped; H10 passed; recipe H5_NO_RECIPE, target H9_TARGET_UNSOURCED, stop skipped.
- **Confident because.** E1 2.0 + E3 1.5 + E4 0.5 = net 4.0, tier MEDIUM; emit=true.

<!-- vale Google.Headings = YES -->
