# Tier 2 — Veto Audit

**Purpose:** Address the redundancy between `trader_expert.md`'s GATE 8 (Pre-Trade Red Team) and the orchestrator's `_veto_signal` pass. The veto pass duplicates GATE 3 (framework count), GATE 4b (exhaustion check), GATE 5 (stop-hunt), and GATE 8 (steelman opposite). When the duplication is stricter than the skill's MEDIUM threshold, it silently kills MEDIUM signals that the skill explicitly allows.

## Trigger condition

Invest here **only if** Phase 2 measurement shows `VETOED` is ≥ 20% of attempts that reached the veto pass, OR `VETOED` rate is high and `failed_gate=GATE_8`-style attribution is also high (a strong signal that the model passes the skill's red-team check but the orchestrator's stricter veto rejects).

## Items (pick one, re-measure, then decide)

| Item | Risk | Reversibility |
|---|---|---|
| `veto_criteria_alignment.md` | low | one-line config / prompt edit |
| `veto_ab_experiment.md` | low | feature flag flip |
| `deterministic_checker.md` | medium | replaces LLM call with code |

## Decision tree

```
Phase 2 shows high VETO rate?
├── No → skip Tier 2 entirely
└── Yes
    │
    ├── VETO reasons cluster on "fewer than 3 confirming frameworks"?
    │     └── Yes → veto_criteria_alignment.md (cheapest, highest expected lift)
    │
    ├── VETO reasons are diverse / non-tabulated?
    │     └── Yes → veto_ab_experiment.md (disable and measure delta first)
    │
    └── Want a permanent fix that removes the duplication?
          └── deterministic_checker.md (replace LLM veto with parse + check)
```

## Acceptance criteria for the tier

- Each shipped item is followed by a one-week measurement window using Tier 1 instrumentation.
- VETO rate drops while NO_SIGNAL rate does not rise to compensate (i.e. signals that previously got vetoed now emit, not now NO_SIGNAL).
- Quality (win-rate / RR / time-to-T1) is statistically indistinguishable from pre-change baseline.

## Where the code lives

- Production code: `src/booksmart/ai/orchestrator.py` (the veto path is here)
- Production tests: `tests/ai/test_signal_veto.py`
- Designs / decisions: this folder
- Reports: `signal_lab/tier_2_veto_audit/results/` (gitignored)
