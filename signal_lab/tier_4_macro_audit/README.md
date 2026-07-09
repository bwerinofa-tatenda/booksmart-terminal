# Tier 4 — Macro Audit

**Purpose:** Audit the macro→micro confidence handoff. The macro skill's strict probability construction (PRIMARY + ALTERNATIVES sum to ≤ 0.95 with the lowest ≥ 0.05) makes macro HIGH (`PRIMARY >= 0.65`) materially hard to reach. The micro skill's GATE 1 then says "If macro is NEUTRAL, only HIGH micro setups proceed" — which compounds: macro usually returns MEDIUM, GATE 1 then demands HIGH micro, very few setups qualify.

## Trigger condition

Invest here **only if** Phase 2 measurement shows `failed_gate=GATE_1` is the dominant bin of the NO_SIGNAL histogram, OR the gate histogram shows GATE 1 rejecting MEDIUM micro setups paired with NEUTRAL/MEDIUM macro briefs.

## Items

| Item | Effort |
|---|---|
| `gate_1_macro_neutral.md` | S — single GATE 1 wording edit |

## Decision tree

```
Phase 2 shows GATE_1 dominant?
├── No → skip Tier 4 entirely
└── Yes
    └── gate_1_macro_neutral.md (loosen GATE 1 for MEDIUM macro)
```

## Acceptance criteria for the tier

- After shipping `gate_1_macro_neutral.md`, the `GATE_1` bin shrinks by ≥ 40% over a 5-day measurement.
- MEDIUM micro signals paired with MEDIUM macro brief now emit instead of being NO_SIGNAL-ed.
- Quality (manual review) of the newly-emitted MEDIUM-MEDIUM pairs is within ±5% win-rate of MEDIUM-HIGH pairs.

## Where the code lives

- Production code: `skills/trader_expert.md` GATE 1 wording
- Production tests: `tests/ai/test_micro_skill_contract.py`
- Designs: this folder
- Reports: `signal_lab/tier_4_macro_audit/results/` (gitignored)
