# NQ per-signal blocks, 2026-09-05 weekly signal review

Product NQ, 20 constructed signals (424, 439, 440, 441, 442, 444, 445, 446, 447, 452, 461, 464, 465, 466, 468, 469, 472, 486, 487, 488), assembled from artefacts at commit 6b4d46f7.

<!-- The block headings below are structured identifiers, not prose sentences. -->
<!-- vale Google.Headings = NO -->

### 424 · 020926LON1 · NQ SHORT · LOW · 09-02 10:10Z · classes B, D

- **Outcome.** T1, T2 and T3 all raced STOP_FIRST; the stop touched 09-02 11:14. MFE/MAE ran 0.51/0.86 R at 60 min to 0.51/6.77 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event, agreeing with the tape.
- **Went wrong or right.** The signal never reached 1R in its favor before the stop cleared it; the adverse excursion then kept widening to 6.77 R by the end of the tape.
- **Overestimated.** The net of 2.25 and a WEAK, 1-dimension conviction were not enough evidence for the CONTINUATION_DOWN thesis; price never touched T1.
- **Underestimated.** Nothing measurable beyond the growing MAE; none of the brief's KEY LEVELS (29130.0 VAH, 29070.0 POC, 29045.0 VAL, 29213.3 call_wall, 29113.3 put_wall) sit on the short side of entry at all, so none lie beyond T3.
- **Considered.** Trigger LARGE_TRADE:BUY:16 + STACKING_AT_LEVEL:28930.0, opposite the SHORT signal (class D). Directive CONTINUATION_DOWN/SHORT/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both SHORT. Findings: svi SHORT/DRIFT_SHORT, liq NEUTRAL/BREAKOUT, cd/lt/vp/opt neutral, 2 of 6 degraded. Gates H5, H9, and H11 failed (no recipe, unsourced target, no ladder); H6 and H7 were skipped; construction stayed SKIPPED throughout.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow.

### 439 · 020926NY1 · NQ SHORT · MEDIUM · 09-02 15:10Z · classes D

- **Outcome.** T1, T2 and T3 all raced STOP_FIRST; the stop touched 09-02 15:28. MFE/MAE ran 0.34/1.06 R at 60 min to 1.53/5.68 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event, agreeing with the tape.
- **Went wrong or right.** The plan never reached T1 before the stop; the dossier's own target list still shows T1 as `hit: false` even though `scores.md` carries a t1_at stamp of 09-03 05:20, because that stamp is a plain first touch taken well after the stop had already fired.
- **Overestimated.** A net of 4.0 at MEDIUM conviction still failed to clear 1R before the stop; the thesis was priced stronger than the tape paid.
- **Underestimated.** Nothing measurable beyond the MAE growth to 5.68 R; none of the brief's KEY LEVELS (29089.5 liquidity SUPPORT, 29140.0 VAH, 29055.0 POC, 29030.0 VAL, 29331.5 call_wall, 29056.5 put_wall) sit beyond T3 (28999.25) on the short side.
- **Considered.** Trigger LARGE_TRADE:BUY:15 + STACKING_AT_LEVEL:29089.5 + PULLING_AT_LEVEL:29474.25, opposite the SHORT signal (class D). Directive CONTINUATION_DOWN/SHORT/MODERATE at primary_p 0.60, 0 rules, 2 dimensions aligned, dominant side, and flow vote both SHORT. Findings: cd SHORT/UNREWARDED, liq SHORT/BREAKOUT, svi SHORT/DRIFT_SHORT, lt/vp/opt neutral, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 2.0 + E3 1.5 + E4 0.5 = net 4.0, tier MEDIUM; emit=true.

### 440 · 020926NY2 · NQ SHORT · MEDIUM · 09-02 15:30Z · classes D, E

- **Outcome.** T1 and T2 raced HIT_BEFORE_STOP (T1 at 15:39, T2 at 15:50), T3 raced STOP_FIRST; the stop touched 09-03 03:56. MFE/MAE ran 2.04/-0.11 R at 60 min to 3.81/9.65 R at 1440 min. Live status is INVALIDATED on STOP_HIT plus both target-hit events, agreeing with the tape.
- **Went wrong or right.** The plan paid to 2R before turning; T3 never came before the eventual stop, roughly 12 hours later.
- **Overestimated.** Nothing: the plan paid to T2 within 20 minutes, in line with the net priced.
- **Underestimated.** Beyond T3 (29103.0) the brief listed 29089.5 as a liquidity SUPPORT level; the whole-window MFE of 3.81 R (about 131 points) cleared it, though T3 itself raced STOP_FIRST so this later excursion is not confirmed as happening ahead of the eventual stop.
- **Considered.** Trigger LARGE_TRADE:BUY:46 + STACKING_AT_LEVEL:29212.0 + PULLING_AT_LEVEL:29062.75, opposite the SHORT signal (class D). Directive CONTINUATION_DOWN/SHORT/MODERATE at primary_p 0.60, 0 rules, 2 dimensions aligned, dominant side, and flow vote both SHORT. Findings match 439's set, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 2.0 + E3 1.5 + E4 0.5 = net 4.0, tier MEDIUM; emit=true; second same-side signal in 20 minutes (439 at 15:10).

### 441 · 020926NY3 · NQ LONG · LOW · 09-02 20:10Z · classes B

- **Outcome.** T1, T2 and T3 all raced STOP_FIRST; the stop touched 09-02 20:15, five minutes after generation. MFE/MAE ran 0.33/2.99 R at 60 min to 19.26/6.20 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event, agreeing with the tape.
- **Went wrong or right.** The stop cleared almost immediately; the dossier's own T1 stays `hit: false` even though `scores.md` shows a t1_at stamp of 09-03 03:18, a plain touch recorded long after the stop had already fired.
- **Overestimated.** The net of 2.25 priced a continuation that the tape rejected within minutes; the stop distance of 20 points looks tight against a 60-min MAE of nearly 3 R.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29195.0 VAH, 29150.0 POC, 29080.0 VAL, 29199.6 call_wall, 29149.6 put_wall) sit beyond T3 (29259.0) on the long side.
- **Considered.** Trigger LARGE_TRADE:BUY:25 + STACKING_AT_LEVEL:29280.0 + PULLING_AT_LEVEL:29209.25, same side as the LONG signal. Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings: cd LONG/UNREWARDED, svi LONG/TRENDING_LONG, vp/opt/lt/liq neutral, 1 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow.

### 442 · 020926NY4 · NQ LONG · LOW · 09-02 20:40Z · classes B, D, E

- **Outcome.** T1 and T2 raced HIT_BEFORE_STOP (T1 at 22:14, T2 03:41 the next day), T3 raced STOP_FIRST; the stop touched 09-03 05:19. MFE/MAE ran 0.27/0.36 R at 60 min to 10.91/1.99 R at 1440 min. Live status is INVALIDATED on STOP_HIT plus both target-hit events, agreeing with the tape.
- **Went wrong or right.** The plan paid to 2R before the eventual stop, roughly nine hours later; T3 never came.
- **Overestimated.** Nothing: the plan paid to T2, in line with the priced net.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29195.0 VAH, 29150.0 POC, 29080.0 VAL, 29199.6 call_wall, 29149.6 put_wall) sit beyond T3 (29272.0) on the long side.
- **Considered.** No trigger is recorded for this signal at all, the special no-large-trade case (class D). Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings match 441's set, 1 of 6 degraded. T1's mechanical placement (29193.0) was clamped to 29187.5 against a ranked-tier level match, but recipe, target, and stop status still show H5_NO_RECIPE, H9_TARGET_UNSOURCED, and SKIPPED. Gates H5, H9, and H11 failed; H6 and H7 were skipped.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 + P2 -0.5 = net 1.75, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; second same-side signal in 30 minutes (441 at 20:10).

### 444 · 030926ASIA1 · NQ LONG · LOW · 09-03 05:20Z · classes B, D

- **Outcome.** T1, T2 and T3 all raced STOP_FIRST; the stop touched 09-03 05:23, three minutes after generation. MFE/MAE ran 3.59/1.35 R at 60 min to 20.50/1.35 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event, agreeing with the tape.
- **Went wrong or right.** The stop cleared within minutes of generation; the dossier's own T1 stays `hit: false` even though `scores.md` carries a t1_at stamp of 09-03 05:34, a plain touch recorded after the stop.
- **Overestimated.** The net of 2.25 priced a continuation that failed almost immediately, despite the MAE staying flat at 1.35 R across every horizon.
- **Underestimated.** Beyond T3 (29188.0) the brief listed 29205.0 as VAH and 29199.6 as the call wall; the whole-window MFE of 20.50 R (about 533 points) runs far past both, though T3 itself raced STOP_FIRST so this later run was not captured as a plan outcome.
- **Considered.** Trigger LARGE_TRADE:SELL:100 + STACKING_AT_LEVEL:29297.25 + PULLING_AT_LEVEL:28955.75, opposite the LONG signal (class D). Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings: svi LONG/DRIFT_LONG, lt/cd/liq/vp/opt neutral, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow.

### 445 · 030926ASIA2 · NQ LONG · LOW · 09-03 05:30Z · classes B, E

- **Outcome.** T1, T2 and T3 all raced HIT_BEFORE_STOP (05:34, 05:39, 05:49), with no stop ever touched. MFE/MAE ran 4.96/0.29 R at 60 min to 26.95/0.29 R at 1440 min. Live status is ACTIVE with all three target-hit events, agreeing with the tape.
- **Went wrong or right.** The plan paid clean to T3 within 20 minutes of generation, with MAE never exceeding 0.29 R at any horizon.
- **Overestimated.** Nothing: the plan paid to T3 with room to spare.
- **Underestimated.** Beyond T3 (29164.0) the brief listed 29180.0 POC, 29199.6 call_wall and 29205.0 VAH; with no stop ever touched, the whole-window MFE of 26.95 R (about 539 points) ran through all three.
- **Considered.** Trigger LARGE_TRADE:BUY:15 + STACKING_AT_LEVEL:29115.0 + PULLING_AT_LEVEL:29115.0, same side as the LONG signal. Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings match 444's set, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED despite the clean win.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; second same-side signal in 10 minutes (444 at 05:20).

### 446 · 030926ASIA3 · NQ LONG · LOW · 09-03 05:50Z · classes B, D, E, F-status

- **Outcome.** T1, T2 and T3 all raced HIT_BEFORE_STOP (07:04, 07:42, 08:04), and the stop then touched 09-03 09:58, about two hours after T3. MFE/MAE ran 0.95/0.24 R at 60 min to 13.34/1.93 R at 1440 min. Live status is INVALIDATED on STOP_HIT plus all three target-hit events, with no disagreement flagged against the tape.
- **Went wrong or right.** The plan paid clean to T3 in just over two hours before the position was eventually stopped out on the pullback.
- **Overestimated.** Nothing: the plan paid to T3 first.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29205.0 VAH, 29180.0 POC, 29150.0 VAL, 29199.6 call_wall, 29149.6 put_wall) sit beyond T3 (29276.0) on the long side.
- **Considered.** Trigger LARGE_TRADE:SELL:16 + STACKING_AT_LEVEL:29397.25 + PULLING_AT_LEVEL:29367.75, opposite the LONG signal (class D). Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings match 444's set, 2 of 6 degraded. T1's placement matched a ranked tier-C HVN level at 29205.0, but recipe, target and stop status still show H5_NO_RECIPE, H9_TARGET_UNSOURCED, and SKIPPED. This is one of the F-status rows: a T3-before-stop tape verdict paired with an INVALIDATED live status, with no lag disagreement recorded for it in the tape-versus-live table.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; third same-side signal in 30 minutes (444 at 05:20, 445 at 05:30).

### 447 · 030926LON1 · NQ SHORT · LOW · 09-03 10:10Z · classes B, D

- **Outcome.** T1, T2 and T3 all raced STOP_FIRST; the stop touched 09-03 11:18. MFE/MAE ran 0.96/0.73 R at 60 min to 1.08/13.78 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event, agreeing with the tape.
- **Went wrong or right.** The plan never reached 1R before the stop; the dossier's own T1 stays `hit: false` even though `scores.md` carries a t1_at stamp of 09-03 11:49, a plain touch recorded after the stop.
- **Overestimated.** The net of 2.25 priced a SHORT continuation the tape never paid; MAE widened to nearly 14 R by day's end.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29235.0 VAH, 29180.0 POC, 29150.0 VAL, 29199.6 call_wall, 29149.6 put_wall) sit beyond T3 (29027.0) on the short side.
- **Considered.** Trigger LARGE_TRADE:BUY:15 + STACKING_AT_LEVEL:29186.75, opposite the SHORT signal (class D). Directive CONTINUATION_DOWN/SHORT/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both SHORT. Findings: svi SHORT/DRIFT_SHORT, vp/cd/liq/opt/lt neutral, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow.

### 452 · 030926NY1 · NQ LONG · LOW · 09-03 13:10Z · classes B, D

- **Outcome.** T1, T2 and T3 all raced HIT_BEFORE_STOP (13:14, 13:30, 13:45), with no stop ever touched. MFE/MAE ran 5.78/0.29 R at 60 min to 17.12/0.29 R at 1440 min. Live status is ACTIVE with all three target-hit events, agreeing with the tape.
- **Went wrong or right.** The plan paid clean to T3 within 36 minutes, with MAE never exceeding 0.29 R.
- **Overestimated.** Nothing: the plan paid to T3 with room to spare.
- **Underestimated.** None of the brief's KEY LEVELS (29220.0 VAH, 29180.0 POC, 29120.0 VAL, 29199.6 call_wall, 29149.6 put_wall) sit beyond T3 (29295.0) on the long side, yet with no stop ever touched the whole-window MFE of 17.12 R (about 497 points) still carried roughly 200 points past the highest of them.
- **Considered.** Trigger LARGE_TRADE:SELL:49 + STACKING_AT_LEVEL:29220.5 + PULLING_AT_LEVEL:29220.5, opposite the LONG signal (class D). Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings: svi LONG/DRIFT_LONG, cd/vp/lt/opt/liq neutral, 3 of 6 degraded, the most of any signal in this set. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED despite the clean win.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow.

### 461 · 030926NY2 · NQ LONG · LOW · 09-03 13:50Z · classes A, B, D, E

- **Outcome.** T1 raced HIT_BEFORE_STOP at 13:55; T2 and T3 raced STOP_FIRST; the stop touched 09-03 14:00. MFE/MAE ran 1.22/2.21 R at 60 min to 9.65/2.21 R at 1440 min. Live status is INVALIDATED on STOP_HIT plus the T1 target-hit event, agreeing with the tape.
- **Went wrong or right.** The plan paid to 1R inside five minutes, then reversed and stopped before T2.
- **Overestimated.** Nothing: the plan paid to T1 first.
- **Underestimated.** The signal was sent 340 seconds behind the feed, and by send time the exchange was already trading between the stop and T1, so the entry itself was stale before the message went out.
- **Considered.** Trigger LARGE_TRADE:SELL:17 + STACKING_AT_LEVEL:29270.75 + PULLING_AT_LEVEL:29278.0, opposite the LONG signal (class D). Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings: svi LONG/DRIFT_LONG, cd/vp/lt/opt/liq neutral, 3 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; second same-side signal in 40 minutes (452 at 13:10).

### 464 · 030926NY3 · NQ LONG · LOW · 09-03 19:10Z · classes B

- **Outcome.** T1, T2 and T3 all raced STOP_FIRST; the stop touched 09-03 19:14, four minutes after generation. MFE/MAE ran -0.25/2.34 R at 60 min to 7.08/4.19 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event, agreeing with the tape.
- **Went wrong or right.** The 60-minute MFE is negative, which `scores.md`'s own conventions flag: the printed entry of 29556.0 was not traded through in the forward window, so the fill this row assumes is doubtful.
- **Overestimated.** The net of 2.25 priced a continuation on a fill that the tape itself calls into question.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29555.0 VAH, 29530.0 POC, 29230.0 VAL, 29537.7 call_wall/put_wall) sit beyond T3 (29618.94) on the long side.
- **Considered.** Trigger LARGE_TRADE:BUY:20 + STACKING_AT_LEVEL:29540.0 + PULLING_AT_LEVEL:29588.25, same side as the LONG signal. Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings: cd LONG/UNREWARDED, svi LONG/DRIFT_LONG, opt/liq/vp/lt neutral, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow.

### 465 · 030926NY4 · NQ LONG · LOW · 09-03 19:30Z · classes B, E

- **Outcome.** T1, T2 and T3 all raced STOP_FIRST; the stop touched 09-03 22:01. MFE/MAE ran 0.17/0.59 R at 60 min to 3.95/1.48 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event, agreeing with the tape.
- **Went wrong or right.** The plan never reached 1R before the roughly two-and-a-half hour stop.
- **Overestimated.** The net of 2.25 priced a LONG continuation against a UOA bias that read BEARISH at full confidence (1.0); the tape sided with the options flow, not the mechanical signal.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29555.0 VAH, 29530.0 POC, 29230.0 VAL, 29537.7 call_wall/put_wall) sit beyond T3 (29663.0) on the long side.
- **Considered.** Trigger LARGE_TRADE:BUY:20 + STACKING_AT_LEVEL:29541.25 + PULLING_AT_LEVEL:29540.0, same side as the LONG signal. Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings match 464's set, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; second same-side signal in 20 minutes (464 at 19:10).

### 466 · 040926ASIA1 · NQ LONG · LOW · 09-04 06:10Z · classes B, D

- **Outcome.** T1, T2 and T3 all raced STOP_FIRST; the stop touched 09-04 06:32, 22 minutes after generation. MFE/MAE ran 1.36/5.29 R at 60 min to 7.14/15.38 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event, agreeing with the tape.
- **Went wrong or right.** The plan never reached 1R before the stop, and the adverse move kept building afterward to over 15 R by day's end.
- **Overestimated.** The stop sat only 10.5 points (42 ticks) away, far tighter than the MAE the tape went on to produce, already 5.29 R (about 55 points) inside the first 60 minutes.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29575.0 VAH, 29540.0 POC, 29490.0 VAL, 29536.0 call_wall, 29486.0 put_wall) sit beyond T3 (29669.25) on the long side.
- **Considered.** Trigger LARGE_TRADE:SELL:21 + STACKING_AT_LEVEL:29546.5 + PULLING_AT_LEVEL:29546.5, opposite the LONG signal (class D). Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings: svi LONG/DRIFT_LONG, lt/opt/cd/liq/vp neutral, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow.

### 468 · 040926ASIA2 · NQ LONG · LOW · 09-04 06:40Z · classes B, D, E

- **Outcome.** T1, T2 and T3 all raced STOP_FIRST; the stop touched 09-04 06:52, 12 minutes after generation. MFE/MAE ran 2.68/1.54 R at 60 min to 6.03/7.68 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event, agreeing with the tape.
- **Went wrong or right.** The plan never reached 1R before the stop, despite a UOA bias that read BULLISH at full confidence in support of the LONG signal.
- **Overestimated.** The net of 2.25, backed by a supportive UOA read, still failed inside 12 minutes.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29575.0 VAH, 29540.0 POC, 29490.0 VAL, 29536.0 call_wall, 29486.0 put_wall) sit beyond T3 (29653.75) on the long side.
- **Considered.** Trigger LARGE_TRADE:SELL:40, opposite the LONG signal (class D); no stacking or pulling level is named. Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings match 466's set, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; second same-side signal in 30 minutes (466 at 06:10).

### 469 · 040926LON1 · NQ LONG · LOW · 09-04 07:00Z · classes B, D, E, F-status

- **Outcome.** T1, T2 and T3 all raced HIT_BEFORE_STOP (07:04, 07:11, 07:14), and the stop then touched 09-04 12:30, over five hours after T3. MFE/MAE ran 6.39/-0.16 R at 60 min to 10.02/8.53 R at 1440 min. Live status is INVALIDATED on STOP_HIT plus all three target-hit events, with no disagreement flagged against the tape.
- **Went wrong or right.** The plan paid clean to T3 within 14 minutes, well ahead of the eventual stop hours later.
- **Overestimated.** Nothing: the plan paid to T3 first.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29575.0 VAH, 29540.0 POC, 29490.0 VAL, 29536.0 call_wall, 29486.0 put_wall) sit beyond T3 (29621.0) on the long side.
- **Considered.** Trigger LARGE_TRADE:SELL:40, opposite the LONG signal (class D). Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings match 466's set, 2 of 6 degraded. This is one of the F-status rows: a T3-before-stop tape verdict paired with an INVALIDATED live status, with no lag disagreement recorded for it in the tape-versus-live table. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED despite the clean win.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; third same-side signal in 50 minutes (466 at 06:10, 468 at 06:40).

### 472 · 040926LON2 · NQ LONG · LOW · 09-04 07:20Z · classes B, D, E, F-status

- **Outcome.** T1, T2 and T3 all raced HIT_BEFORE_STOP (07:30, 07:43, 08:03), and the stop then touched 09-04 12:30, over four hours after T3. MFE/MAE ran 4.02/0.60 R at 60 min to 6.73/11.46 R at 1440 min. Live status is INVALIDATED on STOP_HIT plus all three target-hit events, with no disagreement flagged against the tape.
- **Went wrong or right.** The plan paid clean to T3 within 43 minutes, well ahead of the eventual stop hours later, and with a UOA bias reading BULLISH at full confidence in support of the LONG signal.
- **Overestimated.** Nothing: the plan paid to T3 first.
- **Underestimated.** Nothing measurable beyond the MAE; none of the brief's KEY LEVELS (29595.0 VAH, 29540.0 POC, 29490.0 VAL, 29536.0 call_wall, 29486.0 put_wall) sit beyond T3 (29661.75) on the long side.
- **Considered.** Trigger LARGE_TRADE:SELL:40 + STACKING_AT_LEVEL:29577.5, opposite the LONG signal (class D). Directive CONTINUATION_UP/LONG/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both LONG. Findings match 466's set, 2 of 6 degraded. This is one of the F-status rows: a T3-before-stop tape verdict paired with an INVALIDATED live status, with no lag disagreement recorded for it. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED despite the clean win.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; third same-side signal in 40 minutes (468 at 06:40, 469 at 07:00).

### 486 · 040926NY1 · NQ SHORT · LOW · 09-04 15:10Z · classes A-PAST-T1, C, D, F

- **Outcome.** The dossier's own targets all show `hit: false`, but the tape races T1, T2 and T3 all HIT_BEFORE_STOP; the live stop fired 09-04 15:10:26, 26 seconds after send, and the bars only reach that level at 15:11, so the two artefacts disagree on all three targets. MFE/MAE ran 8.36/-2.45 R at 60 min to 9.27/2.34 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event alone, and `scores.md` flags the row as not agreeing with the tape.
- **Went wrong or right.** By send time the exchange was already trading past T1, below the entry, so the plan was stale before it existed; the live tracker then stopped it out within half a minute.
- **Overestimated.** The TRANSITION_ALIGN component contributed a full point to net; the tape shows the position stopped before that read had any chance to prove out.
- **Underestimated.** The signal was sent 1,984 seconds (about 33 minutes) behind the feed, with the exchange already past T1 (close 29520 against an entry of 29570) at send. `atr_points` and `stop_floor_ticks` are both null, so the volatility floor failed open, leaving a 44-tick (11-point) stop that the already-stale price cleared almost immediately.
- **Considered.** Trigger SVI_REGIME:TRENDING_SHORT + STACKING_AT_LEVEL:29550.0, with no large-trade component at all. Directive CONTINUATION_DOWN/SHORT/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both SHORT. Findings: svi SHORT/TRENDING_SHORT, cd SHORT/UNREWARDED, liq/vp/lt/opt neutral, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 + TRANSITION_ALIGN 1.0 = net 3.25, tier LOW; emit=true.

### 487 · 040926NY2 · NQ SHORT · LOW · 09-04 15:30Z · classes A-PAST-T1, B, C, E, F

- **Outcome.** The dossier's own targets all show `hit: false`, but the tape races T1, T2 and T3 all HIT_BEFORE_STOP; the live stop fired 09-04 15:30:05, and the bars only reach each level at 15:31, so the two artefacts disagree on all three targets. MFE/MAE ran 11.47/9.06 R at 60 min to 13.82/16.24 R at 1440 min. Live status is INVALIDATED on a STOP_HIT event alone, and `scores.md` flags the row as not agreeing with the tape.
- **Went wrong or right.** The 4.25-point stop was cleared within seconds of send, on a print that was itself close to 40 minutes stale.
- **Overestimated.** The net of 2.25 assumed a live stop distance the feed lag had already made unreliable; a 17-tick stop leaves almost no room against a stream running nearly 40 minutes behind.
- **Underestimated.** The signal was sent 2,364 seconds (about 39 minutes) behind the feed, with the exchange already past T1 at send. `atr_points` and `stop_floor_ticks` are both null, so the volatility floor failed open, leaving a 17-tick (4.25-point) stop, the tightest of this set, stopped out on a print from about 14:51.
- **Considered.** Trigger SVI_REGIME:TRENDING_SHORT + LARGE_TRADE:SELL:16 + STACKING_AT_LEVEL:29550.0, same side as the SHORT signal. Directive CONTINUATION_DOWN/SHORT/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both SHORT. Findings match 486's set, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; second same-side signal in 20 minutes (486 at 15:10).

### 488 · 040926NY3 · NQ SHORT · LOW · 09-04 15:40Z · classes A-PAST-T1, B, C, D, E, F

- **Outcome.** T1 raced HIT_BEFORE_STOP at 15:44 in both artefacts; T2 raced HIT_BEFORE_STOP on the tape but the dossier shows `hit: false`, with the tape reaching it at 15:48 while the live signal stayed open until 16:04:06, a disagreement the register calls unexplained rather than lag; T3 raced STOP_FIRST. The stop touched 09-04 16:08. MFE/MAE ran 3.29/5.20 R at 60 min to 5.15/7.32 R at 1440 min. Live status is INVALIDATED on STOP_HIT plus the T1 target-hit event, and `scores.md` flags the row as not agreeing with the tape.
- **Went wrong or right.** T1 paid inside four minutes; T2's disagreement leaves it unclear whether the plan reached 2R before the eventual stop.
- **Overestimated.** Nothing: the plan paid to T1 first, in line with the priced net.
- **Underestimated.** The signal was sent 2,485 seconds (about 41 minutes) behind the feed, with the exchange already past T1 at send. `atr_points` and `stop_floor_ticks` are both null, so the volatility floor failed open, leaving a 41-tick (10.25-point) stop.
- **Considered.** Trigger SVI_REGIME:TRENDING_SHORT + LARGE_TRADE:BUY:20 + STACKING_AT_LEVEL:29627.25, opposite the SHORT signal (class D). Directive CONTINUATION_DOWN/SHORT/WEAK at primary_p 0.45, 0 rules, 1 dimension aligned, dominant side, and flow vote both SHORT. Findings match 486's set, 2 of 6 degraded. Gates H5, H9, and H11 failed; H6 and H7 were skipped; construction stayed SKIPPED.
- **Confident because.** E1 1.0 + E3 1.0 + E4 0.25 = net 2.25, tier LOW; emit=false SCORE_BELOW_FLOOR, sent under shadow; third same-side signal in 30 minutes (486 at 15:10, 487 at 15:30).

<!-- vale Google.Headings = YES -->
