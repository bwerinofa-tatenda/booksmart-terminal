# Replay Harness

**Status:** shipped · **Priority:** highest — this is the recommended starting point in `IMPLEMENTATION_PLAN.md`.

**Status notes:** Host-only tooling in `signal_lab/tier_1_measure/replay_harness/`. Stub-by-default; set `RUN_REPLAY_LIVE=1` for live LLM calls. CLI entry point: `run_replay.py`. Tests in `tests/test_replay_*.py`.

## Problem

We need to A/B test skill / orchestrator changes against a fixed corpus of historical context dumps **without** waiting for a trading week and **without** touching live. Today every saved signal carries its `raw_response` payload (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\ai\orchestrator.py:454`), and SignalModel has `payload` JSON for the full signal context (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\signals\repository.py:22-39`). We have several days/weeks of these already.

## Scope

Build an offline driver that:

1. Loads persisted signal rows over a date range from `D:/booksmart-data/booksmart.sqlite` (host path).
2. Reconstructs the **prompt context** for each (using the saved `payload` JSON).
3. Re-invokes the micro LLM (or a swappable model) with the same prompt.
4. Records the **fresh outcome** (EMITTED / NO_SIGNAL / VETOED, plus gate attribution) and compares against the recorded historical outcome.
5. Outputs a CSV + Markdown summary report of emission-rate, veto-rate, and gate-distribution deltas.

The harness is the empirical instrument behind Phase 2.

## Files

- New: `signal_lab/tier_1_measure/replay_harness/run_replay.py` — host-side CLI driver
- New: `signal_lab/tier_1_measure/replay_harness/loaders.py` — pull historical attempts from SQLite
- New: `signal_lab/tier_1_measure/replay_harness/runner.py` — orchestrator-style execution against a target skill bundle
- New: `signal_lab/tier_1_measure/replay_harness/report.py` — render CSV + Markdown comparison
- New: `signal_lab/tier_1_measure/replay_harness/configs/` — YAML / JSON profiles (skill commit hash, model, temperature)
- New: `signal_lab/tier_1_measure/replay_harness/fixtures/` — small sample fixture for unit-testing the harness

## CLI shape

```powershell
python signal_lab\tier_1_measure\replay_harness\run_replay.py `
    --since 2026-05-01 --until 2026-05-14 `
    --skill-bundle path/to/skills_branch_A `
    --label baseline `
    --output signal_lab\tier_1_measure\results\baseline.csv

python signal_lab\tier_1_measure\replay_harness\run_replay.py `
    --since 2026-05-01 --until 2026-05-14 `
    --skill-bundle path/to/skills_branch_B `
    --label softened_4b `
    --output signal_lab\tier_1_measure\results\softened_4b.csv

python signal_lab\tier_1_measure\replay_harness\report.py `
    --compare baseline.csv softened_4b.csv `
    --output signal_lab\tier_1_measure\results\softened_4b_report.md
```

## Output report shape

A Markdown report with:

| Metric | baseline | softened_4b | Δ |
|---|---|---|---|
| Total attempts | 142 | 142 | – |
| EMITTED | 11 (7.7%) | 28 (19.7%) | +12.0pp |
| NO_SIGNAL | 118 (83.1%) | 99 (69.7%) | -13.4pp |
| VETOED | 13 (9.2%) | 15 (10.6%) | +1.4pp |

Plus a gate-histogram diff and a list of "newly emitted" attempts (with timestamps so they can be eyeballed against price action).

## Tests

- `tests/signal_lab/test_replay_loader.py` — loader round-trip on a fixture SQLite snapshot
- `tests/signal_lab/test_replay_report.py` — report renders correctly for a known input pair
- `tests/signal_lab/test_replay_runner_stubbed.py` — runner uses a stubbed LLM provider so we don't burn tokens in CI

## Definition of Done

1. Running the CLI on a 14-day window produces a baseline.csv with one row per historical attempt.
2. The same CLI with a swapped skill bundle produces a comparable CSV.
3. `report.py` outputs a Markdown comparison that highlights emission-rate delta with a confidence interval (e.g. binomial 95% CI).
4. Unit tests pass against fixture data.
5. The first real-data run on the last 14 days is committed to `results/phase_2_measurement.md` (allow-listed in `signal_lab/.gitignore`).

## Caveats and design constraints

- **Replay is relative, not absolute.** Indicator state at replay time differs from indicator state when the row was originally created. Use the harness to compare *two skill versions on the same corpus*, not to predict future signal quality.
- **Token cost.** A 14-day run might re-invoke the LLM ~150-300 times. Set up a rate limit and a token-budget warning. Default to `deepseek-v4-flash` (cheaper, broadly equivalent for this purpose) unless overridden.
- **Host-only.** This script runs from the operator's Windows host against the SQLite file. It is **not** designed to run inside the container. (`AGENTS.md`: scripts/repo-root folders are not copied into the image.)
- **No mutations.** The harness reads from production SQLite; it never writes. Outputs go only to `signal_lab/.../results/`.

## Dependencies

- Independent. Can start immediately.

## Status notes

_Update this section as work progresses._
