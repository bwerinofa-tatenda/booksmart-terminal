# Emission decision (Plan 1)

Deterministic, code-owned gate at the `generate_signal` choke point. Pure function
`decide_emission` (src/booksmart/signals/emission.py): hard gates first (any FAIL =>
BLOCK), then a signed score; emit iff no gate failed AND `net >= floor`. Enforce mode: the derived tier REPLACES the LLM confidence.

## Hard gates (§1.2 — any FAIL blocks; first failing row = primary reason)
| id | fails when | reason code |
|---|---|---|
| H1 PLAN_COMPLETE | entry/stop None or no targets | H1_PLAN_INCOMPLETE |
| H2 STOP_SANITY | live None; else SHORT stop<=live / LONG stop>=live | H2_STOP_BREACHED / H2_NO_LIVE_PRICE |
| H3 ENTRY_SANITY | live not None and abs(entry-live) > Y | H3_ENTRY_FAR |
| H4 GEOMETRY | stop/entry/T1 mis-ordered; entry~stop; targets non-monotone | H4_GEOMETRY |
| B1 CORROB_OPPOSITION | veto fired AND opposed>=3 AND aligned<=1 | B1_CORROBORATED_OPPOSITION |

H2/H3/H4 record `SKIPPED_NO_PLAN` when H1 failed. B1 cannot fire without a panel.

## Score (§1.3 — all always computed)
| id | value |
|---|---|
| E1 DIMS_NET | panel: 1.0*(aligned-opposed); no panel: signed brief dims (±6) |
| E3 BRIEF_SUPPORT | main +2.0*conv / flip +1.5 / alt +0.5 / ambig -1.0 / oppose -3.0 / none 0 |
| E4 DECLARED_CONF | pre-veto tier if explicit: HIGH +1.0 / MED +0.5 / LOW +0.25 |
| P1 VETO_OPPOSITION | veto fired: -1.5 * mult; mult = {opposed 0:0.33, 1:1.0, 2:2.0}; opposed>=3 -> 2.0 (B1 territory, still records P1); no panel -> 1.0. Not fired -> 0 |
| P2 RISK_REWARD | R>=1 -> 0; 0.6<=R<1 -> -0.5; R<0.6 -> -1.5 (skip if no plan / zero denom) |
Reserved rows (TRANSITION_ALIGN/FRESH_FLOW/STALE_PRICE/UOA_CONFIRM) stay 0.0 in Plan 1.

## Floor, tiers, clamp (§1.4)
`net = E1+E3+E4+P1+P2`. EMIT iff no hard gate failed AND `net >= 2.0`.
tier: `net>=6.5 HIGH; net>=4.0 MEDIUM; else LOW`. Clamp by signal-direction aligned
dims: `<=1 cap LOW; 2..3 cap MEDIUM; >=4 uncapped`; `final_tier = min(tier, cap)`.

## Flag: `features.emission_decision` (per-product profile)
- **legacy** — not computed; byte-identical to pre-Plan-1.
- **shadow** (default) — computed + persisted (attempt `decision_json`, payload
  `emission_decision`); NO behavior change; one `EMISSION-DIVERGENCE` WARNING on
  would-block / tier mismatch.
- **enforce** — veto no longer downgrades confidence (reason still feeds P1);
  BLOCK records a `GATED` attempt and returns None; EMIT sets the code-owned
  `final_tier` + `confidence_explicit` before dedup/broadcast.
