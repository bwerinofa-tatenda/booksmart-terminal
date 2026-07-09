# Tier 3 — Skill Softening

**Purpose:** Surgical edits to `skills/trader_expert.md` that reduce over-emission of NO_SIGNAL without lowering quality. Every item targets a specific failure mode identified in the May 2026 audit.

## Trigger condition

Invest here **only if** Phase 2 measurement shows NO_SIGNAL ≥ 70% of in-killzone attempts, **and** the gate histogram from `gate_attribution` clusters on the gates targeted below.

## Items (pick one per measurement window)

| Item | Targets | Effort | Reversibility |
|---|---|---|---|
| `uncertainty_defaults.md` | GATE 4b "when uncertain → NO_SIGNAL" wording | S | revert the skill diff |
| `low_tier_activation.md` | Activates the LOW confidence tier the parser already supports | M | revert the skill diff + small parser change |
| `gate_6_targets.md` | GATE 6 "no Liquidity Targets → NO_SIGNAL" | S | revert the skill diff |
| `gate_3_medium.md` | GATE 3 MEDIUM "dynamics confirming" hard requirement | S | revert the skill diff |

## Decision tree

```
Phase 2 gate histogram shows…
├── GATE_4b dominates → uncertainty_defaults.md
├── PERSISTENCE + GATE_3 dominate → low_tier_activation.md (gives the model
│       a softer landing than NO_SIGNAL)
├── GATE_6 dominates → gate_6_targets.md
├── GATE_3 with "dynamics absent" mentioned → gate_3_medium.md
└── Mixed, no clear dominant gate → low_tier_activation.md first (most
        broadly useful release valve)
```

## Sequencing rule

**Ship one item, measure for one week, then decide on the next.** Skill edits compose unpredictably; running them in parallel makes attribution impossible.

## Acceptance criteria for the tier

Each shipped item must:

1. Move emission rate toward the 15–40% target band by ≥ 3 percentage points (measured over ≥ 5 trading days).
2. Not produce a measurable drop in win-rate / RR of emitted signals (manual review).
3. Pass `tests/ai/test_micro_skill_contract.py` (all required tokens preserved).
4. Add an entry in `signal_lab/tier_5_discipline/emission_rate_regression.md` so the change can't silently regress.

## Where the code lives

- Production code: `skills/trader_expert.md`, plus parser changes for `low_tier_activation` only
- Production tests: `tests/ai/test_micro_skill_contract.py`, `tests/ai/test_signal_post_processing.py`, new test files per item
- Designs / decisions: this folder
- Reports: `signal_lab/tier_3_skill_softening/results/` (gitignored)
