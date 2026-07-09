# Emission Rate Regression

**Status:** not_started · gated on completion of the first Phase 3 item.

## Problem

Skill edits compose unpredictably. The May 2026 audit identified roughly 12 conjunctive gates compounding to a structurally low joint pass rate. Any single tightening edit — added wording, new "if uncertain → NO_SIGNAL" line, additional veto criterion — can quietly collapse emission rate. Today there is no automated assertion that emission rate stays in a healthy band.

## Scope

Build a regression test that runs the LLM signal stage against a frozen corpus of saved context dumps and asserts emission rate stays within a configurable target band. The test runs on every PR that touches the skills, prompt builder, or orchestrator.

## Components

### 1. Frozen corpus

- 30 context dumps captured during real production runs across a mix of conditions:
  - 6 LON1 in-killzone contexts (BULLISH macro)
  - 6 LON1 in-killzone contexts (BEARISH macro)
  - 6 NY1/NY2 in-killzone contexts (mixed)
  - 6 ASIA quiet contexts (low activity)
  - 6 calendar-event-adjacent contexts (CPI / FOMC / NFP minus 30 min)
- Stored as JSON files under `signal_lab/tier_5_discipline/corpus/` with a manifest noting each dump's intended outcome class (likely-emit / likely-no-signal / borderline).
- Pinned by file hash in the manifest; corpus changes require explicit re-baselining.

### 2. Target band

- Default band: **15%–40% EMITTED** across the 30 dumps.
- Configurable in the test file with explicit justification in this README.
- Sub-bands per dump class (e.g. ASIA-quiet ≤ 10% emit is OK; LON in-killzone aligned with macro ≥ 30% emit expected).

### 3. Test runner

- New: `tests/ai/test_emission_rate_regression.py` — pytest test that:
  - Loads each context dump from the corpus
  - Invokes `PromptBuilder.build_signal_prompt(...)`
  - Calls the LLM via a **deterministic stub** in CI (sees actual prompt, returns canned outputs for the 30 dumps based on the manifest) OR via a real provider when run locally with `RUN_REGRESSION_LIVE=1`
  - Computes the emission rate and asserts it falls within the band
  - On failure, prints which dumps moved across the EMIT/NO_SIGNAL boundary versus the recorded baseline

### 4. Baseline management

- A baseline JSON (`signal_lab/tier_5_discipline/baseline.json`) records the last-known-good outcome for each dump.
- Re-baselining is an explicit operator action: when intentionally loosening a gate, run the regression locally, review the diff, then commit the new baseline alongside the skill change.

## Files touched

- New: `tests/ai/test_emission_rate_regression.py`
- New: `signal_lab/tier_5_discipline/corpus/manifest.json` + 30 dump JSON files
- New: `signal_lab/tier_5_discipline/baseline.json`
- New: `signal_lab/tier_5_discipline/REBASELINE.md` — operator runbook for the rare cases when a baseline change is justified
- Modified: `pyproject.toml` — mark the regression test as a non-default suite (run on selective PRs, not every pytest invocation)

## Tests

The regression IS the test. Meta-tests for the harness:

- `test_regression_loads_corpus` — manifest parses, all dumps load
- `test_regression_stub_responses_have_baselines` — every dump has a baseline entry
- `test_regression_failure_diagnostic` — on a forced mismatch, the diff message lists the dump IDs that moved

## Definition of Done

1. Corpus of 30 dumps lives under `signal_lab/tier_5_discipline/corpus/`.
2. `test_emission_rate_regression.py` runs and passes against the current skills.
3. CI runs the regression on PRs that modify `skills/**`, `src/booksmart/ai/orchestrator.py`, or `src/booksmart/ai/prompt_builder.py`.
4. Operator runbook for re-baselining is written and reviewed.
5. One intentional skill tightening / loosening is performed and the regression correctly catches it (smoke test of the discipline mechanism itself).

## Dependencies

- Tier 1 (`attempt_counter` and `gate_attribution`) for collecting corpus dumps with rich metadata.
- At least one Phase 3 item shipped (so we have a known-good emission rate to baseline against).

## Risk

- Frozen corpus drifts away from current market conditions. Mitigation: refresh the corpus every quarter, with explicit re-baselining as part of the refresh.
- Stubbed LLM responses in CI may diverge from live model behaviour. Mitigation: the live-mode toggle (`RUN_REGRESSION_LIVE=1`) is run manually before merging significant changes.
- Test runtime: 30 LLM calls is slow. Mitigation: parallelise inside the test; budget under 10 minutes for the live mode.

## Status notes

_Update this section as work progresses._
