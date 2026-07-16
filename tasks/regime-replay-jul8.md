
# Regime-transition replay — 2026-07-08 (GCQ6)

Generated: 2026-07-16T10:56:33.489495+00:00
Source (READ-ONLY): public.minute_bars — 1465 bars; detector K=3, cooldown 600s, real GC thresholds.

## Limitations (read first)

- **C3/C4 are not reconstructable from minute bars** (no SVI stream, no brief snapshots offline): every ONSET/REVERSAL grades **MUTE by construction**. Kind / labels / vol / magnitude are the evidence here; grades are live-only telemetry.
- Bar-derived returns/range approximate the live providers (close-to-close vs anchor bar within 5-min tolerance; high-low over the window). Label flips at rung boundaries may differ by a minute vs live.
- Evaluation runs on every bar minute (no market-hours gate offline).

## §D.6 expectation (operator judges at checkpoint)

A PRICE `REVERSAL` whose new label points UP (direction LONG), with ELEVATED+ vol, SHOULD appear in the **15:45–17:15 UTC** span (the machine-visible July-8 reversal window from the dissection). Its absence is a planning finding, not an implementer failure.

## Confirmed-transition timeline

| time (UTC) | axis | window | transition | kind | direction | vol | magnitude | grade |
|---|---|---|---|---|---|---|---|---|
| 00:40 | PRICE | 15m | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 17.3 | MUTE |
| 00:41 | PRICE | 30m | BALANCED → DRIFT_UP | ONSET | LONG | QUIET | 24.5 | MUTE |
| 00:42 | PRICE | 1h | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 21.8 | MUTE |
| 00:43 | VOL | 1h | QUIET → ELEVATED | VOL_SHIFT | — | — | 30.2 | — |
| 00:52 | PRICE | 30m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 14.3 | — |
| 00:54 | PRICE | 15m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | -1.6 | — |
| 00:54 | PRICE | 1h | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | ELEVATED | 19.2 | — |
| 01:02 | VOL | 1h | ELEVATED → QUIET | VOL_SHIFT | — | — | 28.9 | — |
| 01:07 | PRICE | 15m | BALANCED → DRIFT_DOWN | ONSET | SHORT | ELEVATED | -16.4 | MUTE |
| 01:13 | PRICE | 15m | DRIFT_DOWN → BALANCED | FLAP_RESOLVE | — | ELEVATED | -7.7 | — |
| 01:40 | VOL | 1h | QUIET → ELEVATED | VOL_SHIFT | — | — | 30.3 | — |
| 01:41 | PRICE | 1h | BALANCED → DRIFT_DOWN | ONSET | SHORT | ELEVATED | -23.2 | MUTE |
| 01:47 | VOL | 1h | ELEVATED → QUIET | VOL_SHIFT | — | — | 29.2 | — |
| 01:48 | PRICE | 1h | DRIFT_DOWN → BALANCED | FLAP_RESOLVE | — | QUIET | -14.1 | — |
| 01:52 | PRICE | 15m | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 10.4 | MUTE |
| 01:57 | PRICE | 15m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 5.6 | — |
| 02:40 | PRICE | 1h | BALANCED → DRIFT_UP | ONSET | LONG | QUIET | 20.3 | MUTE |
| 02:43 | PRICE | 1h | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 14.2 | — |
| 03:11 | PRICE | 15m | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 11.1 | MUTE |
| 03:18 | PRICE | 15m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | -0.3 | — |
| 08:20 | PRICE | 15m | BALANCED → TRENDING_DOWN | ONSET | SHORT | EXPANDED | -28.6 | MUTE |
| 08:20 | PRICE | 30m | BALANCED → TRENDING_DOWN | ONSET | SHORT | EXPANDED | -36.3 | MUTE |
| 08:20 | PRICE | 1h | BALANCED → DRIFT_DOWN | ONSET | SHORT | EXPANDED | -27.6 | MUTE |
| 08:21 | VOL | 1h | QUIET → EXPANDED | VOL_SHIFT | — | — | 47.7 | — |
| 08:23 | VOL | 30m | QUIET → ELEVATED | VOL_SHIFT | — | — | 41.6 | — |
| 08:26 | PRICE | 1h | DRIFT_DOWN → TRENDING_DOWN | ESCALATION | — | EXPANDED | -30.6 | — |
| 08:35 | PRICE | 15m | TRENDING_DOWN → BALANCED | FADE | — | ELEVATED | -5.6 | — |
| 08:38 | PRICE | 15m | BALANCED → DRIFT_DOWN | ONSET | SHORT | ELEVATED | -14.9 | MUTE |
| 08:38 | VOL | 30m | ELEVATED → EXPANDED | VOL_SHIFT | — | — | 52.1 | — |
| 08:43 | PRICE | 15m | DRIFT_DOWN → TRENDING_DOWN | ESCALATION | — | EXPANDED | -25.3 | — |
| 08:50 | VOL | 30m | EXPANDED → ELEVATED | VOL_SHIFT | — | — | 36.9 | — |
| 08:51 | PRICE | 15m | TRENDING_DOWN → DRIFT_DOWN | FADE | — | ELEVATED | -10.5 | — |
| 08:52 | PRICE | 30m | TRENDING_DOWN → DRIFT_DOWN | FADE | — | ELEVATED | -28.6 | — |
| 08:55 | PRICE | 15m | DRIFT_DOWN → BALANCED | FLAP_RESOLVE | — | ELEVATED | -4.4 | — |
| 08:59 | PRICE | 30m | DRIFT_DOWN → TRENDING_DOWN | ESCALATION | — | ELEVATED | -37.6 | — |
| 09:01 | PRICE | 15m | BALANCED → DRIFT_DOWN | ONSET | SHORT | ELEVATED | -15.5 | MUTE |
| 09:05 | PRICE | 30m | TRENDING_DOWN → DRIFT_DOWN | FADE | — | ELEVATED | -27.8 | — |
| 09:08 | VOL | 30m | ELEVATED → QUIET | VOL_SHIFT | — | — | 26.1 | — |
| 09:11 | PRICE | 30m | DRIFT_DOWN → BALANCED | FLAP_RESOLVE | — | QUIET | -12.1 | — |
| 09:13 | PRICE | 15m | DRIFT_DOWN → BALANCED | FLAP_RESOLVE | — | QUIET | -3.7 | — |
| 09:23 | VOL | 1h | EXPANDED → ELEVATED | VOL_SHIFT | — | — | 42.4 | — |
| 09:35 | PRICE | 1h | TRENDING_DOWN → DRIFT_DOWN | FADE | — | ELEVATED | -26.5 | — |
| 09:38 | VOL | 1h | ELEVATED → QUIET | VOL_SHIFT | — | — | 26.6 | — |
| 09:41 | PRICE | 1h | DRIFT_DOWN → BALANCED | FLAP_RESOLVE | — | QUIET | -12.0 | — |
| 09:46 | VOL | 1h | QUIET → ELEVATED | VOL_SHIFT | — | — | 32.2 | — |
| 09:51 | VOL | 1h | ELEVATED → QUIET | VOL_SHIFT | — | — | 24.9 | — |
| 11:49 | VOL | 30m | QUIET → ELEVATED | VOL_SHIFT | — | — | 31.5 | — |
| 11:49 | VOL | 1h | QUIET → ELEVATED | VOL_SHIFT | — | — | 31.5 | — |
| 11:51 | PRICE | 15m | BALANCED → DRIFT_UP | ONSET | LONG | EXPANDED | 14.5 | MUTE |
| 12:01 | PRICE | 15m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | -7.7 | — |
| 12:08 | PRICE | 30m | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 22.1 | MUTE |
| 12:12 | PRICE | 1h | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 23.4 | MUTE |
| 12:13 | VOL | 30m | ELEVATED → QUIET | VOL_SHIFT | — | — | 28.6 | — |
| 12:16 | PRICE | 30m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 3.2 | — |
| 12:20 | PRICE | 15m | BALANCED → DRIFT_UP | ONSET | LONG | QUIET | 10.2 | MUTE |
| 12:23 | PRICE | 15m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 2.6 | — |
| 12:26 | PRICE | 1h | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | ELEVATED | 19.5 | — |
| 12:34 | PRICE | 1h | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 23.8 | MUTE |
| 12:46 | PRICE | 1h | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 11.5 | — |
| 12:46 | VOL | 1h | ELEVATED → QUIET | VOL_SHIFT | — | — | 21.1 | — |
| 12:52 | PRICE | 1h | BALANCED → DRIFT_UP | ONSET | LONG | QUIET | 25.8 | MUTE |
| 12:53 | PRICE | 15m | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 14.2 | MUTE |
| 12:59 | PRICE | 15m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | -1.8 | — |
| 12:59 | PRICE | 1h | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 14.3 | — |
| 14:17 | PRICE | 15m | BALANCED → DRIFT_DOWN | ONSET | SHORT | ELEVATED | -15.2 | MUTE |
| 14:23 | PRICE | 15m | DRIFT_DOWN → BALANCED | FLAP_RESOLVE | — | QUIET | -1.1 | — |
| 14:35 | PRICE | 1h | BALANCED → DRIFT_DOWN | ONSET | SHORT | QUIET | -22.5 | MUTE |
| 14:39 | PRICE | 15m | BALANCED → DRIFT_DOWN | ONSET | SHORT | ELEVATED | -14.3 | MUTE |
| 14:39 | VOL | 1h | QUIET → ELEVATED | VOL_SHIFT | — | — | 35.7 | — |
| 14:42 | PRICE | 1h | DRIFT_DOWN → TRENDING_DOWN | ESCALATION | — | ELEVATED | -30.1 | — |
| 14:46 | PRICE | 15m | DRIFT_DOWN → TRENDING_DOWN | ESCALATION | — | ELEVATED | -21.6 | — |
| 14:47 | VOL | 30m | QUIET → ELEVATED | VOL_SHIFT | — | — | 31.3 | — |
| 14:50 | PRICE | 15m | TRENDING_DOWN → DRIFT_DOWN | FADE | — | ELEVATED | -19.7 | — |
| 14:54 | PRICE | 15m | DRIFT_DOWN → BALANCED | FLAP_RESOLVE | — | ELEVATED | -0.8 | — |
| 14:54 | PRICE | 1h | TRENDING_DOWN → DRIFT_DOWN | FADE | — | ELEVATED | -24.0 | — |
| 15:01 | VOL | 30m | ELEVATED → QUIET | VOL_SHIFT | — | — | 26.0 | — |
| 15:24 | PRICE | 15m | BALANCED → DRIFT_DOWN | ONSET | SHORT | ELEVATED | -12.3 | MUTE |
| 15:24 | PRICE | 1h | DRIFT_DOWN → TRENDING_DOWN | ESCALATION | — | ELEVATED | -31.4 | — |
| 15:29 | PRICE | 15m | DRIFT_DOWN → BALANCED | FLAP_RESOLVE | — | QUIET | -5.1 | — |
| 15:39 | VOL | 1h | ELEVATED → QUIET | VOL_SHIFT | — | — | 27.7 | — |
| 15:40 | PRICE | 1h | TRENDING_DOWN → BALANCED | FADE | — | QUIET | -13.9 | — |
| 16:33 | PRICE | 1h | BALANCED → DRIFT_UP | ONSET | LONG | QUIET | 20.2 | MUTE |
| 16:36 | PRICE | 1h | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 11.2 | — |
| 16:45 | PRICE | 1h | BALANCED → DRIFT_UP | ONSET | LONG | QUIET | 23.7 | MUTE |
| 16:47 | PRICE | 15m | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 11.4 | MUTE |
| 16:54 | PRICE | 15m | DRIFT_UP → TRENDING_UP | ESCALATION | — | ELEVATED | 21.1 | — |
| 16:54 | PRICE | 30m | BALANCED → DRIFT_UP | ONSET | LONG | QUIET | 20.9 | MUTE |
| 16:54 | VOL | 1h | QUIET → ELEVATED | VOL_SHIFT | — | — | 32.4 | — |
| 16:57 | PRICE | 15m | TRENDING_UP → DRIFT_UP | FADE | — | ELEVATED | 15.2 | — |
| 17:02 | PRICE | 15m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 4.1 | — |
| 17:03 | PRICE | 30m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 16.2 | — |
| 17:06 | VOL | 1h | ELEVATED → QUIET | VOL_SHIFT | — | — | 28.2 | — |
| 17:09 | PRICE | 30m | BALANCED → DRIFT_UP | ONSET | LONG | QUIET | 26.7 | MUTE |
| 17:10 | VOL | 1h | QUIET → ELEVATED | VOL_SHIFT | — | — | 31.2 | — |
| 17:13 | PRICE | 30m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 16.5 | — |
| 17:27 | PRICE | 1h | DRIFT_UP → TRENDING_UP | ESCALATION | — | ELEVATED | 31.9 | — |
| 17:34 | PRICE | 1h | TRENDING_UP → DRIFT_UP | FADE | — | ELEVATED | 28.8 | — |
| 17:39 | PRICE | 1h | DRIFT_UP → TRENDING_UP | ESCALATION | — | ELEVATED | 31.2 | — |
| 17:44 | VOL | 1h | ELEVATED → QUIET | VOL_SHIFT | — | — | 24.4 | — |
| 17:46 | PRICE | 1h | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 13.4 | — |
| 18:48 | PRICE | 15m | BALANCED → DRIFT_UP | ONSET | LONG | ELEVATED | 17.0 | MUTE |
| 18:58 | PRICE | 15m | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | ELEVATED | 7.5 | — |
| 19:10 | PRICE | 1h | BALANCED → DRIFT_UP | ONSET | LONG | QUIET | 21.2 | MUTE |
| 19:13 | PRICE | 1h | DRIFT_UP → BALANCED | FLAP_RESOLVE | — | QUIET | 12.8 | — |

## §D.6 expectation check

**0 PRICE REVERSAL→LONG event(s) inside 15:45–17:15 UTC** — ABSENT. Per the sheet this is a planning finding, not an implementer failure; take it to the checkpoint.

## Implementer reading (2026-07-16, post-council rerun — for the checkpoint, not a redesign)

The July-8 reversal IS machine-visible in this timeline, but DECOMPOSED rather
than a single REVERSAL event: 15:24 the 1h axis ESCALATES into TRENDING_DOWN
(-31.4 pts; sig 232 fired 15:33 at the selloff's tick-bottom); the 1h downtrend
FADEs to BALANCED at 15:40; 16:33/16:45 the 1h axis ONSETs LONG (+20.2/+23.7);
16:47 the 15m axis ONSETs LONG at ELEVATED vol (+11.4 vs the 10 rung); 16:54
the 15m axis ESCALATES to TRENDING_UP (+21.1) while 30m ONSETs LONG — all
15+ minutes before the 17:12 sig-233 SHORT that stopped out in 1.5s. The §1.2
kind map only yields a direct REVERSAL when the confirmed label flips
directional→opposite without K confirmed minutes of BALANCED between; July 8's
rotation carried a ~50-min balanced interregnum, so it renders as FADE + ONSET.
PLANNING QUESTION for the checkpoint: accept FADE→opposite-ONSET as the
reversal signature (all events persisted; the ONSETs carry direction), or have
a future planning session add a lookback that upgrades an ONSET to REVERSAL
when a recent opposite directional label preceded the BALANCED gap? Grades here
are MUTE by construction (C3/C4 not reconstructable offline) — live grading of
the 16:47 onset would have had real SVI flow plus a brief that per the
dissection had already flipped LONG. This rerun includes the council fixes
(90-min pre-day warmup, ELEVATED+ vol required by the expectation check,
async-publish blocker fixed in the detector itself).
