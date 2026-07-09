# Signal Lab — Implementation Plan

**Status:** drafted · phases gated by Phase 2 measurement
**Last updated:** 2026-05-16

## Goal

Eliminate over-stringency in the BookSmart signal pipeline **without** lowering signal quality. Success is defined empirically: emission rate inside an active killzone moves into a target band (proposed **15–40%** of attempts) while win-rate / risk-reward of emitted signals does not degrade.

## Guiding principles

1. **Measure before tuning.** Every change is justified by a number from Phase 2.
2. **One change at a time, then re-measure.** Multi-change rollouts hide which lever moved the metric.
3. **Skill > orchestrator.** Prefer rewording a gate in the skill over adding/removing a Python check — easier to reason about, fewer test changes.
4. **Regress before release.** Every shipped change adds at least one assertion in `tier_5_discipline/`.
5. **No silent stringency.** If a gate gets tighter, its emission-rate impact is recorded in `IMPLEMENTATION_PLAN.md`.

## Phase 0 — Setup (this PR)

Create the Signal Lab folder hierarchy, write per-tier and per-item specs, draft the master plan.

- **Status:** ✅ done
- **DoD:** Folder hierarchy exists with README in every folder; `IMPLEMENTATION_PLAN.md` exists at the top.

## Phase 1 — Instrument (Tier 1)

Add structured observability so we can answer "is the pipeline too stringent?" with numbers, not narrative.

| Item | Folder | Effort | Dependencies |
|---|---|---|---|
| Structured signal-attempt counter | `tier_1_measure/attempt_counter/` | M | none |
| NO_SIGNAL gate-attribution contract | `tier_1_measure/gate_attribution/` | S | counter |
| Offline replay harness | `tier_1_measure/replay_harness/` | M | none (can start in parallel) |

**DoD:**
- Every call to `orchestrator.generate_signal()` records an attempt row with outcome (`EMITTED` / `NO_SIGNAL` / `VETOED` / `PIPELINE_ERROR`), killzone, instrument, timestamp, and (for `NO_SIGNAL`) the failing gate string.
- `signal_lab/tier_1_measure/replay_harness/run_replay.py` can take a date range, pull all `raw_response` payloads from `signals` SQLite, and emit a summary CSV (outcome breakdown + gate histogram).
- New contract test asserts the model output, when it says NO SIGNAL, matches the required `NO SIGNAL: GATE_<N>(_b)? — <reason>` shape.
- No production behavior change beyond logging — emission rate unchanged.

## Phase 2 — Measure (≥ 5 trading days, ≥ 2 killzones per day)

Let Phase 1 instrumentation run live. Pull Tier 1 numbers daily. Decision criteria:

| Observation | Direction to invest |
|---|---|
| `NO_SIGNAL` ≥ 70% of in-killzone attempts, and gate histogram dominated by GATE 4b / persistence rule / GATE 3 | Tier 3 (skill softening) |
| `VETOED` ≥ 20% of attempts that reached the veto pass | Tier 2 (veto alignment) |
| `NO_SIGNAL` rate dominated by GATE 1 (macro adverse / NEUTRAL) | Tier 4 (macro audit) |
| `EMITTED` already in the 15–40% target band with healthy quality | **Stop** — pipeline is correctly cautious; no further tuning |
| `NO_SIGNAL` driven by GATE 6 (no targets in direction) | Tier 3 item `gate_6_targets` |

**DoD:**
- `signal_lab/tier_1_measure/results/phase_2_measurement.md` exists with: total attempts, outcome breakdown, gate histogram, per-killzone breakdown, recommended tier(s) to invest in.

## Phase 3 — Tune (one tier at a time, gated by Phase 2 results)

### 3a — Tier 2 (veto audit) — only if `VETOED` ≥ 20%

| Item | Effort | Sub-options |
|---|---|---|
| Veto criteria alignment | S | Change "3+ confirming frameworks" → "2+ for MEDIUM, 3+ for HIGH" |
| Veto A/B experiment | S | Disable `signal_veto_enabled` on a staging branch for one trading week, compare emission rate and downstream quality |
| Deterministic checker | M | Replace LLM veto with deterministic parse-and-check; cheaper, auditable, ablatable |

**Pick at most one** in a given iteration, re-measure, then decide.

### 3b — Tier 3 (skill softening) — only if NO_SIGNAL gate histogram justifies

| Item | Effort | Targets which gate |
|---|---|---|
| Uncertainty defaults | S | GATE 4b "when uncertain → NO_SIGNAL" → "when uncertain → MEDIUM with exhaustion-watch invalidation" |
| LOW-tier activation | M | Add LOW emit profile (half-size, tighter stop, no T3 required); parser already supports it |
| GATE 6 target sourcing | S | Allow ATR-projected / prior-swing / round-number for T2/T3 when no heatmap target exists |
| GATE 3 MEDIUM | S | Demote "dynamics confirming" from hard requirement to soft warning |

**Each item ships with a one-week measurement window** before the next is enabled.

### 3c — Tier 4 (macro audit) — only if GATE 1 dominates NO_SIGNAL histogram

| Item | Effort |
|---|---|
| GATE 1 macro NEUTRAL handling | S | Allow MEDIUM macro + MEDIUM micro to emit (currently NEUTRAL macro forces HIGH micro) |

**DoD per item:** emission-rate delta is recorded in the item's `results/` folder; quality regression (win-rate / RR) is not detected over the measurement window.

## Phase 4 — Regress (Tier 5)

Lock the gains. Every shipped Phase 3 change adds an entry in `tier_5_discipline/emission_rate_regression.md` and a corresponding test asserting that the offline replay emission rate stays in the target band.

**DoD:**
- `tests/ai/test_emission_rate_regression.py` exists and runs against a frozen corpus of context dumps.
- Test fails if emission rate falls below the band or rises above it.
- CI / pre-merge runs the regression on changes to `skills/*.md`, `src/booksmart/ai/orchestrator.py`, or `src/booksmart/ai/prompt_builder.py`.

## Phase ordering rationale

- Phase 1 → 2 is non-negotiable: without numbers, every choice in Phase 3 is a guess.
- Phase 3 sub-phases are independent; pick the one with strongest empirical justification first.
- Phase 4 lags Phase 3 by one item at a time — each change earns its own regression test.

## Risk register

| Risk | Mitigation |
|---|---|
| Instrumentation itself perturbs the pipeline (e.g. extra LLM call for gate attribution) | Make gate attribution a **parse** of the model's existing output, not a second LLM call. |
| Replay harness uses stale context that no longer reflects current indicator state | Treat replay as **relative** comparison (skill A vs skill B on the same corpus), not an absolute predictor. |
| Loosening uncertainty defaults increases bad-signal rate | Always pair softening with a *more specific* invalidation template, not a removal of the check. |
| Tier 3 items combine in unexpected ways | One item per week; re-measure each time. |
| Operators forget Signal Lab exists and add a new gate directly in the skill without measuring | `tier_5_discipline/` regression test catches emission-rate collapse on any skill PR. |
| Signal Lab folder not copied into Docker image | Offline tooling intentionally runs from the host against persisted SQLite — designed around the copy gap, not despite it. |

## Root Cause 0 — Expired Contract Subscription (GCM6)

**Discovered:** 2026-05-28

The signal lab's investigation into gate strictness missed a simpler upstream cause: the system was subscribed to **GCM6:COMEX** (Gold June 2026), which had already expired.

| Date | Event |
|---|---|
| 2026-04-23 | Roll window opened (5 biz days before first notice) |
| 2026-04-30 | GCM6 First Notice Date |
| 2026-05-27 | GCM6 Last Trade Date (contract expired) |
| 2026-05-28 | Issue discovered — system still on GCM6; front month is **GCQ6:COMEX** |

**Why auto-roll didn't fire:** Both `.env.prod` and `.env.staging` hardcode `NATS_INSTRUMENTS=GCM6:COMEX` and `RITHMIC_INSTRUMENTS=GCM6:COMEX`. In production (`FEED_MODE=nats`), the calendar-based `_periodic_roll_check` is disabled — only the bridge-driven path (Rithmic template 116 push) can trigger a roll. If the bridge didn't push a front-month update before `get_active_instrument()` was called synchronously at startup, the provider falls through to Tier 4 (env vars) and returns the stale GCM6.

**Impact on signal emission:** With an expired contract, market data volume drops to near-zero. All indicators (delta, absorption, programs, SVI, heatmap, large trades) are starved of data. The context engine builds thin/empty contexts. The AI models see insufficient evidence and default to `NO_SIGNAL`. This **masquerades as gate strictness** but is actually upstream data starvation.

**Resolution:** Update env files (`GCM6` → `GCQ6`), add explicit `RITHMIC_FRONT_MONTH_TRACK=GC:COMEX` to prod/staging, restart the system + bridge. Once data flows on the correct contract, re-measure emission rates before proceeding with any Phase 3 gate tuning.

**Implication for Phase 2:** Any measurement data collected while subscribed to the expired GCM6 contract is invalid and must be discarded. Phase 2 restarts from a clean baseline on GCQ6.

## Where to start

**Phase 1, item `replay_harness`.** Three reasons:
1. It runs purely offline against already-persisted data — zero risk to live system.
2. It can be built in a few hours and produces an immediate answer to "is this actually too stringent?"
3. Its output directly determines whether Phase 3 happens at all.

If after running it the emission rate is already in the 15–40% target band with healthy quality, the audit's conclusion changes from "loosen gates" to "ship as-is and continue measuring." That's a legitimate outcome.

## Status board

| Phase | Tier / Item | Status |
|---|---|---|
| 0 — Setup | folder hierarchy + docs | ✅ done |
| 1 — Instrument | attempt_counter | ✅ shipped — see `src/booksmart/signals/attempts.py` |
| 1 — Instrument | gate_attribution | ✅ shipped — see `src/booksmart/ai/orchestrator.py::_extract_failed_gate` |
| 1 — Instrument | replay_harness | ✅ shipped — see `signal_lab/tier_1_measure/replay_harness/` |
| 2 — Measure | live data collection | ⬜ blocked on Phase 1 |
| 3a — Veto audit | (TBD by Phase 2) | ⬜ gated |
| 3b — Skill softening | (TBD by Phase 2) | ⬜ gated |
| 3c — Macro audit | (TBD by Phase 2) | ⬜ gated |
| 4 — Regress | emission_rate_regression | ⬜ gated on Phase 3 |
