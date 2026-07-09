# Tier 5 — Discipline

**Purpose:** Lock in the gains from Tiers 2–4 with continuous emission-rate regression tests. Without these, any future skill PR can silently tighten a gate, halve emission rate, and nobody notices until the operator wonders why no signals fire for three days.

## Trigger condition

Always invest here **after** the first Phase 3 item ships. The first regression baseline is set at the first emission-rate measurement after that change.

## Items

| Item | Effort |
|---|---|
| `emission_rate_regression.md` | M — frozen corpus + automated test |

## Acceptance criteria for the tier

- A frozen corpus of saved context dumps lives under version control (or pinned hash).
- A test runs the LLM stage against the corpus and asserts emission rate stays within a target band.
- Test is invoked on PRs that touch `skills/*.md`, `src/booksmart/ai/orchestrator.py`, or `src/booksmart/ai/prompt_builder.py`.
- A failure produces an actionable diagnostic (which contexts moved from EMITTED to NO_SIGNAL or vice versa).

## Where the code lives

- Production tests: `tests/ai/test_emission_rate_regression.py`
- Frozen corpus: `signal_lab/tier_5_discipline/corpus/` (committed; small enough to live in repo)
- Reports: `signal_lab/tier_5_discipline/results/` (gitignored)
- Designs: this folder
