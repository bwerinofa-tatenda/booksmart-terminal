# Veto A/B Experiment

**Status:** not_started

## Problem

We do not actually know how much signal volume the veto pass costs. The veto can be disabled today via `AI_SIGNAL_VETO_ENABLED=false` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:152`), but we have never run a controlled comparison.

If the veto kills, say, 8% of attempts and 6 of those 8% would have been bad signals, removing it would degrade quality. If it kills 8% and 7 of those would have been fine, removing it would unlock real volume. Without the experiment we are guessing.

## Scope

Run a side-by-side experiment over one trading week with veto disabled, using Tier 1 instrumentation to capture before/after metrics. Decide based on data whether to keep the veto, align it (`veto_criteria_alignment.md`), or replace it (`deterministic_checker.md`).

## Experiment design

- **Period:** 5 consecutive trading days (Mon–Fri), one full week minimum.
- **Treatment:** set `AI_SIGNAL_VETO_ENABLED=false` in the staging environment.
- **Control:** the prior week's production data captured by Tier 1, same instrument, same killzone profile.
- **Sample size guardrail:** require at least 30 attempts in each arm before drawing conclusions.
- **Quality metric:** manual win-rate / RR review of all emitted signals (no automated quality model exists yet).

## Pre-conditions

- Tier 1 instrumentation (`attempt_counter` + `gate_attribution`) must be shipping data already; otherwise the experiment has no measurement instrument.
- The staging environment must be running the same skill bundle as production for the control week. No skill changes mid-experiment.

## Files touched

This experiment is **operational, not a code change**. The deliverables are in this folder:

- New: `signal_lab/tier_2_veto_audit/results/veto_ab_setup.md` — experiment design, who/when/how
- New: `signal_lab/tier_2_veto_audit/results/veto_ab_results.md` — raw numbers, gate histogram diff, quality review
- New: `signal_lab/tier_2_veto_audit/results/veto_ab_decision.md` — keep / align / replace

## Tests

No tests needed (it's an experiment, not a feature). The Tier 1 instrumentation tests must already pass.

## Definition of Done

1. Five trading days of data captured in both arms.
2. Results document compares EMITTED rate, gate histogram, NO_SIGNAL → EMITTED migration count, and a manual quality review of all newly-emitted signals.
3. Decision document recommends one of: keep veto as-is, ship `veto_criteria_alignment.md`, ship `deterministic_checker.md`, or do nothing (veto adds value).
4. Decision is recorded in `IMPLEMENTATION_PLAN.md` status board.

## Risk

- Disabling the veto in staging while sharing live data with production is fine because `signals` is staging-local. But: if the operator confuses staging vs prod and ships staging signals to the live Telegram group, that's a real risk. Mitigate by routing staging Telegram to a separate test thread or disabling broadcasts in the experimental run.
- One week is short for some regimes. Don't run during a major calendar event week (FOMC, NFP), since the regime won't be comparable across arms.

## Dependencies

- Tier 1 (`attempt_counter` + `gate_attribution`) must be live before the experiment starts.

## Status notes

_Update this section as work progresses._
