# From the signal accuracy diagnosis session

For `tasks/tower-autodesk-2026-09-23.md`, against `main` at `028df6e5`. Labels: **measured**,
**mechanism**, **observed**. **CONTEXT-ONLY** means it exists only in my session.

## 1. State and queue

- **Done.** Round one found no panel state that calls the side better than a coin (D595,
  `tasks/dimension-edge-results.md`). In round two, 15 state, rule and geometry cells passed
  discovery and 0 passed the holdout, against 1.05 expected by chance (D597,
  `tasks/state-expectancy-results.md`). **measured**
- **Next.** The confirmation round, `tasks/edge-confirmation-2026-09-23.md`, frozen at `d31bbc98`. It
  scores the 15 fixed candidates only on sessions starting 2026-09-24, with verdicts at 16 and 32
  sessions (projected for the 2026-10-17 and 2026-11-07 reviews) against a Bonferroni bar over
  15 × 2. Its build waits on the Go quota, and nothing is running.
- **Held for a go in words:** items 2 to 4, and feed lag (§4).
- **Operator statements not on disk:** none that I know of. The target is
  `tasks/operator-rulings.md:8002`.

## 2. Triggers against what is screened

| Trigger | Status |
|---|---|
| Any panel state as context | Screened in both rounds. No side edge, and no bracket edge that held; 14 of the 15 discovery passes were momentum rules. **measured** |
| Breakout | `liquidity` BREAKOUT, candidates 10 and 11: +0.200 and +0.231 R in discovery, then −0.120 and +0.065 R in the holdout. **measured** |
| Large trades, continuation or reversal | No directional `large_trades` state cleared z0 2.0 in discovery, taken with or against its bias. TWO_SIDED under momentum passed discovery and failed the holdout (candidates 8 and 9). **measured** |
| Rewarded delta | `cumulative_delta` TRENDING, with or against: no discovery pass. A single 10m or 15m trigger is untested but screenable, because `public.delta_metrics` holds every timeframe (`tasks/signal-diagnosis-2026-09-20.md:75-78`). |
| UOA | Only the `options` states are screened (candidate 13: +0.330 R, then −0.267 R). The alerts in `booksmart_data.uoa_alerts` are untested. |
| Value area fade | Not screenable yet: every non-degraded `volume_profile` row predates the mech switch (`signal-diagnosis-2026-09-20.md:112-114`). It belongs to the VP upgrade. |
| Absorption | `svi` ABSORBING fired on 1 of 426 panels (`:68`). `public.absorption_events` is untested. |
| Loading, sweeps, reactions | Untested. None of them is a panel state. |

**What the data can detect:**

- Holdout SE per candidate: 0.065 to 0.186 R over 6 to 8 sessions
  (`edge-confirmation-2026-09-23.md`, Premises row 8). **measured**
- Scaled by √sessions, a pass is a coin flip at a true edge of 0.15 to 0.40 R at 16 sessions and
  0.10 to 0.26 R at 32 (row 11). **mechanism**
- Momentum made +0.148 R on discovery days and −0.038 R on the interleaved holdout days (D597).
  **measured**. So variance is day-level: sessions, not trades, set the error. **mechanism**
- 98 of 164 condition-rules had no eligible geometry (`state-expectancy-results.md:92`). **measured**

**The measurement design I would insist on** (round two's scorer, `scripts/score_state_expectancy.py`,
already does most of it):

1. Freeze each setup's definition, side and geometry before seeing any outcome.
2. Score on `minute_bars` from the emission minute, never the live tracker. A minute touching both
   stop and target is a loss. Report R after a 2-tick cost.
3. Beat random minutes within ±60 minutes and plain momentum, both at the same geometry.
4. Cluster the SE by session; require 30 trades over 5 sessions.
5. Discover on interleaved sessions, hold out the rest, confirm on future sessions only.
6. Correct across setups × looks. **A Perf tab shows interim numbers with no pass mark until a
   pre-registered look**, or the desk selects on noise.
7. Split the history at every deploy that changes a setup's inputs.

## 3. "Rewarded" delta in code

- `axis_r_verdict` (`src/booksmart/indicators/delta/reward.py:91-130`) marks a timeframe REWARDED
  when delta and the return share a sign and the return clears the returns floor (`:125`),
  DIVERGENT on opposite signs, and UNREWARDED otherwise. It returns None below 50% window fill.
  Gold's floors: 10m at 400 delta and 10 points, 15m at 500 and 12.5 (`:34-37`). **mechanism**
- `classify_cumulative_delta` (`src/booksmart/ai/mech_dimensions.py:309-377`) collapses the
  timeframes into one state. **mechanism**

**Known problems:**

- **A prompt-budget filter decides the state.** The classifier parses the prompt renderer's line,
  which drops every timeframe under the p95 delta floor, so the state read BALANCED on 369 of 426
  panels (`signal-diagnosis-2026-09-20.md:61-68`). **measured**
- **One DIVERGENT timeframe beats any number of REWARDED ones**, with a NEUTRAL bias
  (`mech_dimensions.py:351-358`). **mechanism**
- **A tie between REWARDED and UNREWARDED resolves to UNREWARDED** (`>` at `:362`). A tie in the
  majority sign gives NEUTRAL (`:300-306`). **mechanism**
- **REWARDED is momentum by construction**: price has already moved the floor in delta's
  direction. As a trigger it has to beat the momentum control. **mechanism**
- **History is an upper bound.** `window_fill_pct` is persisted nowhere
  (`signal-diagnosis-2026-09-20.md:79-81`). **measured**

## 4. Pipeline changes queued

| Change | Where | Effect on a setup design |
|---|---|---|
| Divergence gate, item 2 with item 4's delta half | `tasks/divergence-gate-2026-09-22.md`, frozen, held | Divergence would fire on 16 of 31 continuation panels, not 2 (`signal-diagnosis-2026-09-20.md:85-89`). Rewrites any delta trigger. |
| Panel unblind, item 4's panel half | `tasks/panel-unblind-2026-09-22.md`, frozen, held | No behaviour change; it adds the `failure_class` counts a degraded filter needs. |
| Geometry and the H4 tolerance, item 3 | `tasks/plan-geometry-2026-09-22.md`, held | Changes stops and which signals survive, so per-setup R needs an era split. |
| Break-and-accept stops voting | `tasks/operator-rulings.md:7368` | Touches the breakout trigger. |
| VP upgrade | VP session | Gates the value area fade. |
| Candles, rev 2 pending | `tasks/operator-rulings.md:7110`, `:7616` | Adds a voter and a denier to the panel. |
| Feed lag | `tasks/feed-lag-2026-09-22.md`, held | Fixes born-decided signals. |

## 5. Pitfalls

- **Born-decided signals.** All 15 stale-entry rows had a feed age of 145 to 2,483 s
  (`signal-diagnosis-2026-09-20.md:185-188`). **measured**
- **Dying contract and degraded rows.** Round two dropped 763 and 2,396 findings of 6,486
  (`state-expectancy-results.md:82-83`). SVI is degraded on 212 of 426 panels
  (`signal-diagnosis-2026-09-20.md:99-101`). **measured**
- **ES costs** take 0.100 R per trade at a 0.67 T3 stop, against 0.033 R on GC (D597). **measured**
- **Momentum inside the trigger.** A trigger that fires after a move must beat momentum, not zero.
  **mechanism**
- **Inputs not persisted.** `raw` is `null` on the `cumulative_delta` rows (`:73-74`), so a setup
  must store its trigger inputs with the signal. **measured**
- **H4's float boundary** refuses entries at the 2048, 4096 and 8192 binade edges (`:195-197`).
  **measured**
- ~~**Daylight time ends 2026-11-01.** The scorer keys sessions on a fixed 2-hour shift
  (`score_state_expectancy.py:62`). **mechanism**~~ **Refuted 2026-09-24, not a pitfall.** The
  +2 h key puts the day boundary at 22:00 UTC, which is the Globex reopen under daylight time and
  inside the 17:00 to 18:00 ET break under standard time. Walking every open minute from 10-12 to
  11-21 through `MarketHoursSpec.is_open` for GC, ES and NQ, the key never splits an open stretch
  (0 splits in about 41,000 steps each), while a +1 h key splits 14 times per product. **measured**

## 6. The seam

**Screen first.** Each setup is a condition over stored rows (`staging_specialist_findings`,
`delta_metrics`, `absorption_events`, `uoa_alerts`, `minute_bars`), so round two's `score_population`
(`score_state_expectancy.py:423`) scores it with no product change and no go.

**The product seam** is the mech directive: `_build_mech_panel` (`src/booksmart/ai/orchestrator.py:2560-2588`)
classifies the panel, then `ai/mech_directive.py` picks the regime branch (CONTINUATION at
`:885-893`). Context, positioning and trigger map onto panel bias, regime and branch condition, so a
setup label belongs where the branch is picked. **mechanism.** Not checked: whether the signal record
can carry the label.

**My judgement:** attach a setup only after it clears the screen. Two rounds suggest most won't.
