# Priority order of the open plans, week of 2026-09-28

- **STATUS:** delivered 2026-09-25. A recommendation of mine (D298); nothing here starts work, and
  every row still needs its own go in words (ruling 2026-09-22).
- **Ruling it serves:** `tasks/operator-rulings.md`, 2026-09-25, "the week's priority is
  discretionary profitability".
- **Source:** the in-flight sweep `tasks/tower-inflight-2026-09-25.md` (sections 3, 4.1, 4.4 and 6)
  plus the STATUS blocks of the plan files named below. Every figure is **observed** in the plan the
  row names unless marked. Size is my estimate from each plan's deliverables.

## How it is ordered

1. A wrong or late read costs on every trade, so data freshness and correctness come first.
2. Then what makes the tools you use now easier to read.
3. Then new setups and edge research, which can't be built and measured inside one week. The
   signal side has no measured edge yet (edge screen round two: 15 discovery passes, 0 promoted), so
   a change to the signal stack ranks below a change to the data under your own reads.

## The order

| # | Plan | Kind | What changes for you | Why this position | Needs from you | Size | Takes effect on |
|---|---|---|---|---|---|---|---|
| 1 | D581 and the ledger filing direction: `tasks/ba-vote-off-2026-09-22.md`; the fix is `tasks/tower-autodesk-2026-09-23.md` 2.11 row 19 | Correctness | The bias ledger stops filing a confirmed absorption for the absorbed side and a held level for the trend it held against; BREAK_ACCEPT filing returns (option a) | Production has run arm (b) since 09-23 09:48Z without a decision, and (b) scored -0.30 T3 (z -3.0) against (a)'s -0.01 in replay. The wrong-side filing feeds the bias you read every cycle. One replay scores both, and both fixes are small | Answers to C1 and Q1, then a go | S | (a): the template key at the next process start (a `config/` deploy, ordering check first), or a rebuild. Filing fix: a rebuild |
| 2 | Feed lag, D592 and D594: `tasks/plan-shutdown-feed-order-2026-09-22.md`, `tasks/plan-bbo-sampling-2026-09-22.md` | Stability | A restart stops leaving the old process's option subscriptions on the bridge; the recorder keeps every BBO price change but only one size-only row a second | The slow platform of 09-22 was feed lag. One census found 269 orphaned GC option symbols carrying about 141 of 425 option msg/s (cleared by hand on 09-23). Both plans are small. The lag's state after 09-23 isn't recorded, so re-run `tasks/feed-latency-runbook.md` at Monday's RTH peak alongside (read-only) | A go (both contracts undated) | S + S | D592: a rebuild. D594: a rebuild, then `RECORDER_BBO_SIZE_SAMPLE_MS` in compose and a recreate |
| 3 | Feed-age emission gate: prompt refresh A6 (`tasks/ai-prompt-refresh-2026-09-06.md`) and plan-geometry escalation 4 (`tasks/plan-geometry-2026-09-22.md`) | Stability | No signal emits while the bridge's feed is stale | 11 signals went out while the bridge feed was 140 to 2,484 s stale. The gate that ships reads the Python-side tick age, which read 0.01 to 0.2 s while the tape ran late (08-31). At 60 s the gate would have held back 32 of 141 signals. You ruled A6 first on 09-07; no plan was written | The threshold, then a plan (opus-planner, high) and a go | S to M | A rebuild |
| 4 | Options fixes, package A: `tasks/options-fixes-a-2026-09-18.md` | Correctness | GC option roots map to their underlying future from the calendar, and a missing monthly root reports degraded instead of passing silently; OTM gets its own label; the zero-gamma marker sits on the right ladder row; times read in Harare time | A1 feeds GC's options regime and walls, the levels a gold read leans on most. Plan complete at revision 3 after two review rounds | Freeze, then a go | M | A deploy (image and frontend) |
| 5 | Options fixes, package B: `tasks/options-fixes-b-2026-09-19.md` | Correctness | DTE counts trading days; P/C shows a dash, not a false 1.00; an empty 0DTE bucket shows its reason instead of gauges built on nothing; two dead labels go; NET GEX shows its change; the GEX weighting moves total GEX, the regime, and the walls on all three products | Stops the options card showing numbers with nothing under them. Behind A because it is larger and carries migration 0048. Ship A and B in one deploy | Freeze, then a go | M to L | A deploy with a migration |
| 6 | Plan geometry: `tasks/plan-geometry-2026-09-22.md` | Correctness | The stop floor becomes max(0.5 x ATR, min T1 ticks), so it never fails open; stops get wider and more signals emit | If you take a signal's levels as your plan, a stop that fails open loses on a correct read. Frozen and ready. Below the data rows because the signals have no measured edge yet | Your call on wider stops, then a go | M | A rebuild |
| 7 | Panel unblind: `tasks/panel-unblind-2026-09-22.md` | Stability | The flow panel says STALE_CLOCK instead of WARMING when its clock is stale; the 24h digest names each degraded class | Tells you when the flow read is blind rather than starting up. No vote or emission change. Frozen and small | A go | S | A rebuild |
| 8 | Divergence gate: `tasks/divergence-gate-2026-09-22.md` | Signal quality | A continuation whose delta disagrees with price (5m to 1h) emits one conviction tier lower | Stops the platform overstating conviction where flow disagrees. Ready and frozen, but its support is a replay count (panels flagged move from 2 of 31 toward 16), not a measured edge | A go | S to M | A rebuild |
| 9 | Placement path: `tasks/placement-path-parse-plan.md`, with the tracker-intra-second F1 fix | Usability | Mech cards show their Placement section, and a signal's path moves from PENDING_ENTRY to ACTIVE or TERMINAL within 60 minutes | You see on the card whether the entry filled and how it resolved, and PERF gets a mech population. It doesn't change what you read before entry | A go (never dispatched) | M | A rebuild |
| 10 | Range presets in market time: `tasks/range-presets-market-time-2026-09-21.md` | Usability | Every date-range preset counts sessions (1, 3, 5, 21, 63) and ends at the last close | Review screens stop counting closed hours as a day. No effect on live reads; 11 files import the picker | D-RP1 to D-RP3, then a go | M | A deploy (frontend and HELLO) |
| 11 | Resting column window and cap: `tasks/resting-column-window-and-cap-plan.md` | Usability | Retires the resting column's display cap and window as selectors | A one-function change to the order-book column you read live; planned 08-31 and never built. The gear default is yours and doesn't block | A go | S | A rebuild |
| 12 | Edge confirmation round: `tasks/edge-confirmation-2026-09-23.md` | Edge | A read-only script scores the 15 discovery candidates on fresh sessions; its looks fall at 16 and 32 sessions | The only route in flight to a setup with a proven edge. Cheap, and the 10-03 interim needs the script. Nothing reaches your trading this week: look 1 is projected for 10-17 | Lift the 09-24 no-build hold | S | Nothing ships; a host script |
| 13 | BOOK-1 route A, FAILED_AUCTION episodes: `tasks/book1-screen-2026-09-24.md` section 8 | Edge | A new episode type for failed auctions at the prior RTH (GC: the pit window), overnight and prior-week references, promoted on the reclaim | The setup closest to discretionary practice, and the census passed its value check on ES (2.54 a session). But the ES fade-side move was negative in 6 of the last 7 weeks, there is no holdout, and it needs its own multi-phase plan | A go on route A, then a plan; the card text and geometry are yours | L | A deploy, image before the template key |
| 14 | Tower, the discretionary desk: `tasks/tower-design-2026-09-11.md` | Usability | The redesigned desk | The largest usability gain, but the design has no plan and eight phases (P0 to P7), so no build reaches your screen this week. The plan can be written in parallel | The effort level and a go for the plan | L | A later sprint |
| 15 | VP upgrade, layers 1 and 2: `tasks/vp-upgrade-implementation-2026-09-22.md` | Edge research | Research code toward the volume_profile card, which defers on every row today | Layers 1 and 2 change nothing you see; the visible layers (3 and F8b) need further plans and gos | Freeze, then a go | M | Nothing ships |
| 16 | Candlestick specialist: `tasks/candlestick-specialist-plan.md` | Signal | A seventh specialist that votes on the 30m lean and denies a signal against a controlling 15m candle (H12) | Large, and it adds a vote to a stack with no measured edge, reading candles already on your chart. H12's deny is the part worth having; its replay is inside the plan | A go to resume from A2 | L | A rebuild |

**Batching (my recommendation).** Rows 1, 2 and 7 are small and ready: one batch, one review, one
deploy in the weekend closure (Friday 21:00Z to Sunday 22:00Z). Rows 3 to 6 are the second batch
once you've made their decisions.

## Parked for this week

- **Options REVERSAL** (`tasks/options-reversal-2026-09-24.md`): Phase 3 not before about 11-06.
- **Quarterly roll, phases B and C** (`tasks/platform-freeze-fix-plan-2026-09-18.md`): the first
  alert fires about 11-20, and GC must be rolled by hand out of GCZ6 before about 11-25.
- **Combination screens and the strategy library** (`tasks/combination-ideas-2026-09-24.md`,
  `docs/strategy-library.md`): ideas only; the first screen (132 tests) is research.
- **AI prompt refresh, batches B and C**: `skills/` prose for the brief, while the narrative is off
  (D587).
- **ATR null at reopen** (`tasks/atr-null-daytime-2026-09-11.md`): ATR figures are blank for 3 h 45
  min after the 22:00Z reopen; it matters only if you trade the Asian session.
- **Heatmap continuity** (`tasks/heatmap-continuity-2026-09-07.md`): HC1 held at its gate, HC2
  accepted with fixes; not re-assessed here.
- **D563 autoheal alerting**: pinned by you on 09-14.
- **CVD badge, D386's template half**: ES and NQ read GC's floor of 200; a `config/` edit that
  touches ES and NQ only.
- **WebSocket `generate_brief` F1 and F2**: **measured** 2026-09-25 (Grep over `frontend/src`): the
  only sender is `MockDataSource.ts`, so no live client can trigger it until Tower's CHAT exists.
