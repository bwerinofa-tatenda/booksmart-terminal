# Build sheet — Plan 4/4 (signal redesign): archetype-owned construction + stop/target placement quality

**Status:** LOCKED (planned 2026-07-13)
**Revision:** 2026-07-14 — Fable 5 max adversarial review + hardening: stale R7 references corrected (Plan 3's R7 is RESOLVED and carries the literal `R7_RESOLUTION:` marker this sheet's preflight greps); ruff-baseline bootstrap + H8 field-binding notes added; verbatim doctrine/code anchors inlined at the prompt/observer seams. All recipes, predicates, weights, thresholds, and parameters unchanged.
**Revision:** 2026-07-17 — operator rulings closing two Commit-1 review items: §1.9 P3 `NOT_ASSESSABLE` amendment (F7 — the sheet was silent on P3's value when stop quality is unmeasurable) and §1.12 data-unavailable blessing + render rule (F3 scope extension — `required_stop: float | None`) with a matching Commit 4 test obligation in §4.2. No other recipe, predicate, weight, threshold, or parameter changed.
**Anchor protocol:** every "Doctrine (verbatim)" and "Current code (verbatim)" block below must match its source file byte-exactly. Line numbers are orientation only — LOCATE BY MATCHING THE QUOTED TEXT. If a quoted block is not found exactly once in the named file, STOP-ON-GAP: report the file + section, do not improvise.
**Planner:** GPT-5.6-sol xhigh (design authority — every recipe, predicate, weight, threshold, mode interaction, and parameter below is decided; do not redesign). Reviewed by Fable 5 max 2026-07-14.
**Intended implementer:** Opus 4.8 xhigh. Execute literally. STOP-ON-GAP: if a cited shape differs, a required predecessor is absent, or two instructions cannot both hold, STOP and report; never improvise.
**Scope:** 4 numbered commits. Add a pure construction module, six deterministic machine-event recipes, placement rows inside Plan 1's single emission decision, a measurement-only price-path observer, a read-only replay/report, and a per-product legacy → shadow → enforce rollout. GC is the first and only activation cohort. No new market-data connection, LLM call, signal path, or persistence table.
**Series:** Plan 4 of 4. Implementation REQUIRES the final merged shapes of Plans 1–3, not merely their build sheets.
**Rollout ruling (2026-07-15, operator):** UNCHANGED by the go-live decision for the ladder + Plans 1/2 — this sheet's embedded sequence stands exactly as written (Commit 3 → operator adds GC `archetype_construction: shadow` while Plan 1 is already enforce → `construction.divergence` evidence review → Commit 4 → separate enforce checkpoint). Do not compress or skip the embedded shadow step; going straight to enforce here would require a planning session, not a deploy-time flip. The mandatory preflight in §0.1 currently FAILS on branch `symbol-agnostic` for one reason only: none of Plans 1–3's implementation files exists yet (Plan 3's R7 contradiction was RESOLVED 2026-07-13/14 and its sheet now carries the `R7_RESOLUTION:` marker, so that preflight line passes). This sheet may be reviewed/merged as a plan; implementation MUST NOT begin until the whole preflight is green.
**Test invocation (always):** `PYTHONPATH=src python -m pytest`. Bare pytest can import the sibling repo and is forbidden. Gate every commit on zero NET-NEW failures versus `tasks/baseline-tests.txt`.

---

## §0 Established facts (verified 2026-07-13 — re-read cites)

### §0.1 Series dependency state and mandatory implementation preflight

- Plan 1 defines the one intended decision layer, H4 GEOMETRY, P2 RISK_REWARD, full-evaluation gate/component registries, per-product `legacy|shadow|enforce`, and the GATED return path: `tasks/emission-gates-score-build-sheet.md:33-114`, `:143-218`, `:248-274`.
- Plan 2 owns `TRANSITION_ALIGN` and is the only plan allowed to replace that reserved zero row: `tasks/regime-transitions-build-sheet.md:89-111`, `:226-247`. Plan 4 must preserve the post-Plan-2 value.
- Plan 3 owns the specialist/brief-brain path; its R7 contradiction is RESOLVED (marker `R7_RESOLUTION:` in `tasks/mech-directive-build-sheet.md` §1.2 — R7 is a WEAK-conviction cap + CONTINUATION block, not WAIT-class). Plan 4 does not edit that path.
- Verified current-tree state: `src/booksmart/signals/emission.py`, `src/booksmart/signals/regime_transitions.py`, and `src/booksmart/ai/mech_directive.py` are absent. The three sheets are present but are not substitutes for merged code.

Before Commit 1, run this exact preflight from Git Bash:

```bash
test -f src/booksmart/signals/emission.py                                      # expected: exit 0 (Plan 1 final code exists)
grep -q "H4_GEOMETRY" src/booksmart/signals/emission.py                        # expected: exit 0
grep -Eq "['\"]P2['\"]" src/booksmart/signals/emission.py                      # expected: exit 0 (component id exists)
grep -q "RISK_REWARD" src/booksmart/signals/emission.py                         # expected: exit 0 (P2 predicate is named/documented)
grep -q "OUTCOME_GATED" src/booksmart/signals/attempts.py                       # expected: exit 0 (Plan 1 enforce path exists)
grep -q "TRANSITION_ALIGN" src/booksmart/signals/emission.py                    # expected: exit 0 (Plan 2 row is live/preserved)
test -f src/booksmart/signals/regime_transitions.py                             # expected: exit 0 (Plan 2 final code exists)
test -f src/booksmart/ai/mech_directive.py                                      # expected: exit 0 (Plan 3 final code exists)
grep -q "R7_RESOLUTION:" tasks/mech-directive-build-sheet.md                    # expected: exit 0 (operator resolved Plan 3's locked contradiction)
grep -q "brief_mode" src/booksmart/config.py                                    # expected: exit 0 (Plan 3 final mode seam exists)
git ls-files --error-unmatch tasks/emission-gates-score-build-sheet.md tasks/regime-transitions-build-sheet.md tasks/mech-directive-build-sheet.md  # expected: prints all 3 paths
```

**STOP-IF:** any command fails; `TRANSITION_ALIGN` is still a reserved zero; Plan 1's gate/component names differ; Plan 1 is not enforcing through its one GATED return; or Plan 3 lacks an explicit `R7_RESOLUTION:` marker. Do not create a local emission fallback and do not waive Plan 2/3 silently. Only the operator may issue a written waiver.

### §0.2 Current prompt doctrine and parser

- The micro read is trigger-first; Map levels (POC/VAH/VAL, book levels, walls) locate entry/stop/targets but do not vote direction: `skills/gc/trader_expert.md:83-109`.
- LOW requires the trigger's own reversal as stop, maximum 5 ticks for GC, and T1+T2; MEDIUM/HIGH have no numeric stop cap in doctrine: `skills/gc/trader_expert.md:152-176`. ES/NQ parallel caps are 2/12 ticks: `skills/es/trader_expert.md:152-176`, `skills/nq/trader_expert.md:152-176`.
- Stop-side void handling is currently prose-only: widen to the void edge or NO SIGNAL: `skills/gc/trader_expert.md:380-386`.
- Stop-hunt checks and deterministic target sourcing/tiering/front-running: Contract-2 tokens are at `skills/gc/trader_expert.md:838-872`; the Output Format is at `:874-904`. The two GATEs H8/H9/H10/H11 mechanize — **doctrine (verbatim, skills/gc/trader_expert.md:447-486):**

```
GATE 5 — STOP HUNT AWARENESS
- If your entry sits within 5 ticks of a heatmap key level with high
  persistence_pct, ask: is that level the stop-hunt magnet?
- A large resting block (`block_flag`) on the OPPOSITE side of your trade at
  a level just beyond your proposed stop = the trade IS the stop-hunt. NO
  SIGNAL or invert thesis. (Corroborate with the tape proxy / persistence_8h;
  a fresh block on a thin book is the strongest tell.)
- A poke-and-reclaim through a level on a volume spike that snaps back
  (spring / upthrust) is the CRB Balance→Reversal handoff — fade the failed
  breakout back into the range, do not chase the poke.

GATE 6 — TARGET SOURCING
- T1, T2, T3 must each cite a `Liquidity Targets` row, a Volume-Profile
  level (POC / VAH / VAL / HVN / naked prior-day level), or an options
  call/put wall. State the source explicitly.
- Targets pulled from intuition or round numbers are invalid.
- If no Liquidity Targets / VP level / wall exists in the proposed
  direction: NO SIGNAL.
- TIER PREFERENCE. Targets now arrive pre-ranked by tier on the
  `<liquidity_targets>` rows. Prefer the highest tier available in the path:
    - **tier:A** (block-backed) — a large resting order sits at the level
      (live COB block or `block_flag`); the strongest target-grade evidence.
    - **tier:B** — persistent resting liquidity, no single block.
    - **tier:C** — structure-only (VP levels POC/VAH/VAL/HVN/PDH/PDL/session high/low, options walls).
  When a Tier-A level exists between entry and the would-be default target
  (or modestly beyond it), it takes the target slot; B outranks C the same
  way. Tier-C remains fully valid when no A/B level exists in the path — the
  current source system is untouched in that case. State the **tier AND the
  source** for every target. A `conf` (confluence) tag = a block sitting on
  VP structure = the strongest case of all; call it out.
- PLACEMENT. Never place a target ON a wall — joining the back of the
  wall's queue does not fill before the bounce, and price routinely stalls
  in front of large visible liquidity. Use the pre-computed `place:` price on
  the row (front-run: 2 ticks in front, 3 for a strong block) instead of the
  raw level price.
- NEAR-BAND. A target row flagged `t1ok` may claim T1 even when nearer than
  $10 (it cleared the >=30-tick floor). A row without `t1ok` may NOT be T1.
- LADDER. Provide T1..Tn (typically 3-5). When a near-band block claims T1,
  EXTEND the ladder so the medium/far magnets stay covered — do NOT truncate
  to three when more qualified magnets remain in the path.
```
- S1 is a defended reversal, S3 the strongest failed-break reversal, S2 break-and-accept continuation, and S4/S5/S6 are non-entry outcomes: `skills/gc/trader_expert.md:724-752`. Three-State and D/E context remains doctrine, not a new Plan-4 classifier: `:502-634`.
- The parser structures only type, confidence, entry midpoint, stop, and target dicts; it does not parse STATE, recipe, stop reason, or invalidations: `src/booksmart/ai/orchestrator.py:2548-2658`. Target `source` is an untrusted free-form annotation; tier alone is regex-extracted.

### §0.3 Machine events and construction inputs

- Level-reaction labels and wake set: `src/booksmart/indicators/liquidity/level_reaction.py:41-85`. Only Tier-A S1/S2/S3 wake, with debounce: `:155-176`.
- Tier-A/B, naked Tier-C, and flag-gated VAH/VAL tracking are built at `level_reaction.py:225-352`. The value reject is the pure Tier-C size-independent path, confidence 0.6: `:591-638`.
- S1 is confidence 0.8: `level_reaction.py:699-718`; S3 is 0.85: `:762-783`; S2 can be accepted (0.75/0.9) OR ambiguous (0.5) and is still labelled S2: `:785-806`. Plan 4 must reject the ambiguous S2 path as a recipe.
- `last_confirmation` is one global slot and can be overwritten by S4/S5/S6; per-level last scenario/timestamp remains in `tracked`: `level_reaction.py:1076-1106`, `:1143-1193`. Recipe extraction must read and deduplicate BOTH surfaces.
- `LevelReactionEvent` includes price, role, tier, confidence, evidence, source tags, and horizon provenance: `src/booksmart/core/types.py:515-546`.
- Context assembly exposes volume profile, absorption, ranked targets, level reactions, options, and hedging pressure at `src/booksmart/ai/context_engine.py:70-161`.
- Ranked targets retain the raw row and add tier/placement metadata without dropping rows: `src/booksmart/indicators/liquidity/tiering.py:147-213`. On ranking failure or missing COB mid, context falls back to raw targets with no guaranteed tier/placement keys: `context_engine.py:121-136`.
- Volume profile exposes POC/VA edges/HVNs/LVNs/prior levels: `src/booksmart/indicators/volume_profile/tracker.py:216-263`. LVNs are point valleys between adjacent accepted peaks (POC/HVNs), not intervals: `src/booksmart/indicators/volume_profile/analytics.py:124-169`.
- Absorption-at-level rows include role, zone, persistence, baseline age, and `level_outcome`: `src/booksmart/indicators/liquidity/heatmap.py:491-622`. `level_outcome` is exactly `HELD|BROKEN|UNKNOWN`; UNKNOWN is non-qualifying. `defender_type` is only an MBP concentration proxy and is never a hard predicate.

### §0.4 Target and lifecycle realities

- The prompt renders only the first eight heatmap target rows, even though the ranker keeps all: `src/booksmart/ai/prompt_builder.py:1489-1525`. LVNs render at `:1700-1708`, absorption at `:1735-1772`, and level reaction at `:1898-1954`.
- Existing target clamping uses a GC fallback `tick=0.10` and `zone_width_ticks=20` when row metadata is absent: `src/booksmart/ai/orchestrator.py:2660-2700`. That geometry is wrong for ES/NQ; Commit 4 fixes it only on Plan-4 enforce calls and preserves legacy/shadow byte behavior.
- One trade price per exchange-second already reaches `check_signal_levels`: `src/booksmart/main.py:5004-5009`. Stop wins a same-print tie, target hits persist `hit/hit_at`, and no price path is retained: `orchestrator.py:2753-2856`.
- A final target hit does not change `status` from ACTIVE; the active-position selector treats a fully-hit ladder as closed elsewhere: `orchestrator.py:969-991`, `:2811-2839`. The measurement observer therefore owns a separate `TARGET_LADDER_COMPLETE` terminal without changing production lifecycle semantics.
- `SignalUpdated` has no sampled price/MFE/MAE fields: `src/booksmart/core/types.py:561-569`. `signal_events` likewise has no price/path columns: `src/booksmart/core/booksmart_data_models.py:399-418`; the signal payload is JSONB and can carry measurement telemetry without a migration: `:50-75`.
- `REVERSED` is a live lifecycle update even though it is omitted from the dataclass comment: `orchestrator.py:1049-1060`, `src/booksmart/signals/outcomes.py:27-34`.

### §0.5 Corrected evidence drift (binding)

1. Ranked target rows DO retain clustering `score`; it is merely not rendered to the micro. Tier remains the model-visible preference. Do not use raw score in Plan 4.
2. Absorption has `UNKNOWN`; never coerce it to HELD/BROKEN.
3. The price seam exists once per exchange-second; add an observer there, not a second feed subscription.
4. Existing clamp geometry has a GC-only fallback; every Plan-4 calculation uses the active product table below.
5. Ranked metadata is not guaranteed because context has a raw fallback; enforce must surface unavailable placement metadata rather than invent A/B placement.
6. MFE/MAE needs entry activation because the parser currently discards zone bounds; midpoint-from-emission is not a true fill.

---

## 1. Locked design (implementer makes ZERO design calls)

### 1.1 The four design tensions — final rulings

| tension | locked ruling |
|---|---|
| Prompt-side vs code-side | BOTH, with code owning safety. Existing `trader_expert.md` doctrine is sufficient and is not edited. In enforce only, code renders a deterministic `<construction_recipes>` menu into the existing micro prompt; after parsing, Plan 1's decision enforces the recipe/placement rows. Shadow never injects the menu, so emitted text/plans remain unchanged. |
| MFE/MAE gap | IN SCOPE. Add a measurement-only observer at the existing once-per-second level-cross seam. It activates on an observed entry-zone touch/cross, measures MFE/MAE from the observed activation price, persists only telemetry in the existing signal payload, and never affects emission, status, hits, confidence, or Telegram. |
| Archetype recipes | SIX deterministic recipes, selected from fresh machine events independently of the proposed side. No event means no recipe; no recipe means H5 fails in enforce. POC/VAH/VAL are story labels/magnets only when a qualifying machine event occurred there. |
| Symbol agnosticism | One locked GC/ES/NQ table; no GC fallback. Runtime heatmap/template values must equal the table whenever Plan 4 is shadow/enforce or startup fails. GC alone enters shadow/enforce first; ES/NQ stay legacy until a separate operator checkpoint. |

### 1.2 One decision, not two

New pure module:

```python
build_construction_menu(ctx: dict, now: datetime, params: ConstructionParams) -> ConstructionMenu
assess_construction(
    signal: dict,
    menu: ConstructionMenu,
    live_price: float | None,
    params: ConstructionParams,
    *,
    require_declaration: bool,
) -> ConstructionAssessment
```

`ConstructionAssessment` is an input adapter for Plan 1, not an emit/block decision. It carries primitive statuses, canonical recipe/stop/target evidence, and the two penalty values. Only `decide_emission(...)` decides; Commit 2 adds H5–H11 and P3–P4 to its existing registries and JSON.

Plan 1's H1–H4, B1, E1/E3/E4, P1/P2, floor 2.0, tier thresholds 4.0/6.5, and alignment clamp remain byte-for-byte unchanged. H4 continues to own coarse direction/monotonic geometry. P2 continues to own T1 reward/risk:

```
counterfactual_net = post_Plan2_existing_net + P3_STOP_QUALITY + P4_TARGET_TIER_QUALITY
```

`TRANSITION_ALIGN` retains Plan 2's live value. `FRESH_FLOW`, `STALE_PRICE`, and `UOA_CONFIRM` remain whatever the merged predecessors ship; Plan 4 does not repurpose or zero them.

### 1.3 Per-product mode and cross-mode matrix

Add `features.archetype_construction: str = "legacy"` in `FeaturesConfig`, accepted values `legacy|shadow|enforce`. No profile YAML is changed at merge.

| Plan 1 `emission_decision` | Plan 4 construction | behavior |
|---|---|---|
| legacy | legacy | current behavior; Plan 4 skipped |
| shadow | legacy | Plan 1 shadow only |
| enforce | legacy | Plan 1 enforce only |
| shadow | shadow | Plan 4 rows/counterfactual recorded; neither plan blocks |
| enforce | shadow | Plan 1 base rows enforce; Plan 4 rows remain observational and cannot alter net/tier/emit |
| enforce | enforce | H5–H11 and P3–P4 join the ONE Plan-1 decision; the existing Plan-1 GATED path blocks |
| legacy | shadow/enforce | invalid configuration — startup error |
| shadow | enforce | invalid configuration — startup error |

In `legacy`, H5–H11 serialize as `SKIPPED_DISABLED`, P3/P4 are 0, and no menu/path payload is created. In `shadow`, gates serialize their true PASS/FAIL/SKIP, but `primary_reason`, behavioral `net`, `final_tier`, and `emit` ignore them; JSON adds `construction_would_block`, `construction_primary_reason`, `counterfactual_net`, and `counterfactual_tier`. In `enforce`, counterfactual equals behavioral.

The matrix is the final post-Commit-4 contract. Commits 2–3 MUST reject `archetype_construction=enforce` at startup with `Plan4 enforce unavailable before operator checkpoint`; Commit 4 removes that temporary rejection only after §3.5 APPROVE. This makes an intermediate deployment shadow-capable but impossible to enforce accidentally.

Mode is read once per `generate_signal` call. The profile parser rejects invalid combinations; the orchestrator never silently downgrades enforce to shadow.

### 1.4 Candidate normalization and anti-confirmation selection

Freshness for every recipe event is `0 <= age_seconds <= 660` (one 600-second signal slot plus 60 seconds). Future timestamps more than 5 seconds ahead are invalid. Collect candidates from `level_reaction.last_confirmation`, every `tracked[*].last_scenario`, and `absorption_at_levels`; deduplicate by `(scenario, anchor_price, timestamp)`.

Resolve the menu's live reference inside the pure module, with product-safe precedence: positive `ctx.delta.last_price`; then positive `ctx.large_trades.last_seen_trade_price`; then nearest numeric heatmap key reconstructed as `price_zone - distance_ticks*tick` when `above_price`, else `price_zone + distance_ticks*tick`, using `params.tick` (never the existing GC-only helper fallback). If no positive reference exists, return `MENU_DATA_UNAVAILABLE` with no offered candidates; shadow records it and enforce H5 fails `H5_RECIPE_DATA_UNAVAILABLE`.

Qualifiers:

- S1: Tier A, confidence >= 0.80.
- S3: Tier A, confidence >= 0.85, `break_extreme_price` present and numeric.
- S2: Tier A, confidence >= 0.75, `evidence.path in {"eaten", "pulled"}`; ambiguous confidence 0.5 is not a recipe.
- VALUE_REJECT: confidence >= 0.60, source tag exactly `vah` or `val`.
- Absorption HELD/BROKEN: `level_outcome` exact, role support/resistance, `level_persistence_pct >= 0.50`, `baseline_age_seconds` present and <= 90, event fresh. UNKNOWN and missing baseline are ignored. `defender_type` is telemetry only.

For each candidate derive direction from role, never from the proposed signal:

- reversal families S1/S3/VALUE_REJECT/HELD: support → LONG; resistance → SHORT.
- continuation families S2/BROKEN: resistance → LONG; support → SHORT.

Before prompting, retain all normalized candidates in telemetry, but offer at most three per derived direction. Within each direction sort by `(abs(anchor-live_reference) ascending, event timestamp descending, priority ascending)` and take three; this cap is applied separately, so an opposite-direction event is never pruned by same-direction volume.

Post-parse, consider only offered candidates, then filter for numeric entry and `abs(entry-anchor)/tick <= entry_anchor_max_ticks`; DO NOT filter by proposed side. Select exactly one by:

```
(entry_distance_ticks ascending, event timestamp descending, priority ascending)
priority = S3, S1, S2, VALUE_REJECT, HELD, BROKEN
```

Then H5 compares the selected candidate to the proposed side/topology. No fallback to a more convenient same-side event is allowed. LONG entry must be at/above the anchor (one-tick slop); SHORT at/below it. `abs(entry-live) <= entry_live_tolerance_ticks` is also required so the existing ACTIVE lifecycle is not asked to monitor a distant resting order. Selection and declaration both operate on this same offered set; an ID omitted by the cap can never be declared or selected.

Story label comes from the candidate's own source tags or the nearest ranked row within one tick, with precedence: `VALUE_EDGE` for `vah|val|prior_vah|prior_val`; `POC` for `poc|prior_poc`; else `DEFENDED_LEVEL`. Proximity without a qualifying event is never called a bounce.

### 1.5 The six deterministic recipes

Definitions: `away(LONG, p, n) = p - n*tick`; `away(SHORT, p, n) = p + n*tick`. The basic stop boundary is `away(direction, stop_reference, stop_buffer_ticks)`. A stop may be farther away, subject to H7/H8/P2/P3 and the LOW cap.

| recipe id | qualifying event / story | stop_reference | target template |
|---|---|---|---|
| `S3_TRAP_REVERSAL` | Tier-A S3; support LONG / resistance SHORT. Story modifier may be POC or VALUE_EDGE. | observed `break_extreme_price`, then buffer farther from entry | reversal ladder. If VALUE_EDGE, include directional POC when eligible; if POC, include the same-direction VA edge when eligible; otherwise qualified magnets in the trade path |
| `S1_DEFENDED_REVERSAL` | Tier-A S1; support LONG / resistance SHORT | defended level anchor, then buffer | same reversal ladder rules as S3 |
| `VP_EDGE_REJECT_ROTATION` | pure Tier-C VALUE_REJECT at VAL → LONG or VAH → SHORT | rejected edge, then buffer outside value | POC is mandatory when it lies in direction, meets T1 floor, and is not beyond the farthest proposed target; opposite VA edge may follow |
| `ABSORPTION_HELD_REVERSAL` | qualified HELD at support → LONG / resistance → SHORT | `level_price_zone`, then buffer | rotate toward the first eligible value magnet when it lies in path; then other qualified magnets |
| `S2_BREAK_ACCEPT_CONTINUATION` | qualified, non-ambiguous Tier-A S2; resistance → LONG / support → SHORT | role-flipped broken level, then buffer on old side | next qualified magnets beyond the break; never the broken anchor itself |
| `ABSORPTION_BROKEN_CONTINUATION` | qualified BROKEN; resistance → LONG / support → SHORT | broken level, then buffer on old side | next qualified magnets beyond the break; never the broken anchor itself |

Recipe-ladder terms are exact:

- Signed path distance is `price-entry` for LONG and `entry-price` for SHORT. A magnet is **in path** iff signed distance is >1 tick and <= the signed distance of the farthest proposed target.
- `directional POC` means POC above a VAL-long entry or below a VAH-short entry. `same-direction VA edge` means VAH for LONG and VAL for SHORT. `first eligible value magnet` means the nearest positive-distance member of `{POC, VAH, VAL}` after canonical dedupe.
- A VP-edge POC is mandatory only when it is in path and its entry distance is >= `min_t1_ticks`; a POC-story VA edge and HELD first-value magnet are mandatory whenever in path. S3/S1 with `DEFENDED_LEVEL` and both continuation recipes have no extra mandatory story magnet beyond sourced, monotonic targets.
- Prompt suggestions use the anchor as provisional entry, sort all positive-distance canonical magnets nearest-first, take five, and force an otherwise-eligible mandatory story magnet into slot five before re-sorting. Post-parse validation recomputes everything from the parsed entry and proposed farthest target; the prompt list is never proof.

Commit 1 enriches level-reaction telemetry without changing scenario classification:

- add `break_extreme_price` to per-interaction state; seed on BREAK_TEST entry; update max for an upside break/min for downside; clear on interaction reset;
- include it in S3 event evidence;
- retain `last_scenario_evidence` per tracked level;
- expose `source_tags`, `zone_width_ticks`, and copied terminal evidence in tracked state and every `last_confirmation`.

If S3 lacks the new extreme in shadow, report `H5_RECIPE_DATA_UNAVAILABLE`; in enforce it fails. Do not fall back to the level and falsely claim the stop is beyond the trap.

### 1.6 Canonical target catalogue

Build canonical magnets from these sources only:

1. Ranked heatmap row: A/B canonical price = `placement_price` (required); C canonical price = `price_zone`. Preserve `tier`, `confluence`, `qualifies_t1`, source tags, and raw level.
2. Volume profile Tier C: session/developing POC; session/developing VAH/VAL; HVNs; session high/low; prior-day POC/VAH/VAL/high/low; naked prior POCs.
3. Fresh options Tier C: read `ctx.options.call_wall_strike` / `put_wall_strike` only when `_freshness_meta.options.coverage_complete is True` and the wall is numeric and >0. Canonical LONG call-wall target = wall minus normal front-run ticks; SHORT put-wall target = wall plus normal front-run ticks. Zero-gamma is not a target.

Direction-filter strictly beyond entry. Deduplicate canonical prices within one target-match tick; choose A over B over C, then confluence true, then source order above. The proposed ladder must be strictly increasing in signed path distance; tier never reorders physical targets. Do not trust LLM annotations as proof. After matching, stamp code-owned `matched_source`, `matched_tier`, `matched_raw_price`, and `matched_placement_price` into decision telemetry; do not overwrite the target price.

Raw/unranked fallback rows cannot masquerade as A/B. If an A/B-annotated target lacks ranked placement metadata, H9 fails `H9_RANKING_UNAVAILABLE`.

### 1.7 Void geometry (structured proxy; no invented edge)

Use sorted accepted peaks `{POC + HVN prices}`. For each LVN point, find its immediately adjacent lower/upper peaks; that pair is the only permitted void interval. If fewer than two peaks exist or an LVN has no bounding pair, its geometry is unavailable.

For every known interval intersected by the segment from anchor to proposed stop:

- LONG passes only when stop is at/below `lower_peak - stop_buffer*tick`.
- SHORT passes only when stop is at/above `upper_peak + stop_buffer*tick`.

If there are no LVNs: PASS (`NO_VOID`). If LVNs exist but none has boundable geometry on the stop segment: `SKIPPED_NO_VOID_GEOMETRY`, not an invented PASS or FAIL. H7 fails only for a known intersected interval that the stop does not clear.

### 1.8 Plan-1 hard-gate additions (exact ordering and predicates)

Gate order becomes H1, H2, H3, H4, H5–H11, B1. H1–H4/B1 predicates and reason codes do not change. When H1 fails, H5–H11 record `SKIPPED_NO_PLAN`. All rows are still evaluated; primary reason is the first ENFORCED failure in table order.

| id | name | FAIL predicate | reason code(s) |
|---|---|---|---|
| H5 | ARCHETYPE_RECIPE | no qualifying selected recipe; selected recipe's direction differs; entry is on wrong anchor side; entry-anchor exceeds product grid; entry-live exceeds tolerance; enforce declaration missing/mismatched by id or >1 tick | `H5_NO_RECIPE`, `H5_RECIPE_DIRECTION`, `H5_ENTRY_TOPOLOGY`, `H5_ENTRY_NOT_LIVE`, `H5_RECIPE_DATA_UNAVAILABLE`, `H5_DECLARATION_MISMATCH` |
| H6 | STOP_ANCHOR | LONG stop > basic stop boundary; SHORT stop < boundary | `H6_STOP_NOT_BEHIND_ANCHOR` |
| H7 | STOP_VOID | known intersected void interval not cleared per §1.7 | `H7_STOP_INSIDE_VOID` (unavailable geometry SKIPS) |
| H8 | STOP_HUNT | BOTH: (a) a stop-side heatmap key (`price_zone < entry` LONG; `> entry` SHORT) with persistence >=0.50 lies within `stop_hunt_entry_ticks` of entry; and (b) an exact COB row has `far_unverified is False`, age >=60s, size >= product block minimum, role-coherent side (`BID` LONG; `ASK` SHORT), lies strictly beyond stop (`price < stop` LONG; `> stop` SHORT), and is within `stop_hunt_beyond_ticks` of stop. A block between entry and stop is defense, not a hunt. | `H8_STOP_HUNT_MAGNET` |
| H9 | TARGET_SOURCED | any target lacks a unique canonical match within 1 tick; an A/B target is not at `placement_price`; an options wall is not front-run; two targets resolve to one magnet; ranked A/B metadata is unavailable | `H9_TARGET_UNSOURCED`, `H9_TARGET_NOT_FRONT_RUN`, `H9_DUPLICATE_MAGNET`, `H9_RANKING_UNAVAILABLE` |
| H10 | T1_QUALIFIED | `abs(T1-entry)/tick < min_t1_ticks`; additionally an A/B T1 row has `qualifies_t1 is not True` | `H10_T1_TOO_NEAR` |
| H11 | RECIPE_LADDER | recipe's mandatory story magnet from §1.5 is eligible/in path but omitted; OR counterfactual/enforced final tier LOW has <2 targets or risk > LOW cap; OR MEDIUM/HIGH has <3 targets | `H11_STORY_MAGNET_OMITTED`, `H11_TOO_FEW_TARGETS`, `H11_LOW_STOP_TOO_WIDE` |

H11 is evaluated after counterfactual tier calculation but remains ordered after H10 for primary-reason selection. For a base net below floor, compute tier-if-emitted exactly as Plan 1 already does, then H11; both score and H11 failures are recorded.

**H8 field binding (Commit 1 preflight):** verify the COB-row key names H8 reads (`far_unverified`, age, size, side, price) against the actual `ctx["cob_blocks"]` payload shape at implementation time — the ranked-target rows carry `block_far_unverified` (tiering.py:204-210) and the COB rows may name fields differently. Bind the verified names into `ConstructionParams`/the adapter as constants; STOP-ON-GAP if any required H8 field has no source key.

### 1.9 Score additions (penalty-only; placement never rescues weak direction)

| id | exact value | range |
|---|---|---|
| `P3_STOP_QUALITY` | invalid H6/H7 → -1.0; else let `required` be the basic boundary extended through every known intersected void. Stop outward distance from `required` <= `stop_slack_ticks` → 0.0; farther → -0.5 | -1.0..0 |
| `P4_TARGET_TIER_QUALITY` | start T1 A=0, B=-0.25, C=-0.50; add -0.50 if an A magnet in [entry,farthest target] is omitted, else -0.25 if B omitted and no A omitted; add -0.25 only when a declared non-null tier contradicts canonical tier; floor at -1.0 | -1.0..0 |

Shadow: these are recorded but excluded from behavioral net/tier. Enforce: add them to the existing post-Plan-2 net; floor/tier bands/clamp remain unchanged. This prevents excellent placement from manufacturing evidence.

**P3_NOT_ASSESSABLE (operator ruling 2026-07-17, closes Commit-1 review F7):** the `-1.0` value applies only to an ASSESSED-and-invalid stop — H6 FAIL or `H7_STOP_INSIDE_VOID`. When stop quality is unmeasurable — no recipe selected (any H5 failure, including `H5_RECIPE_DATA_UNAVAILABLE`), no numeric stop, or H6/H7 `SKIPPED` — P3 is **NOT_ASSESSABLE**: the pure module returns `None` (`p3: float | None`), serialization records `p3: null`, and the §1.2 `counterfactual_net` formula treats a `None` P3 as ABSENT (the sum simply has no P3 term — it is not coerced to `0.0` or `-1.0`). Commit 2's decision JSON must make unassessable placements countable for §3.5 checkpoint evidence (the `p3: null` serialization suffices; do not add a fabricated numeric). Rationale: an H5 failure is already fully recorded by its own gate row; folding it into the stop-quality penalty double-counts one cause and corrupts the checkpoint's placement-quality evidence. §1.3's legacy rule ("P3/P4 are 0" when construction never runs) and P4's definition are unchanged. Penalty-only invariant intact: a `None` P3 adds nothing to any net.

### 1.10 Locked product parameters

Common: event freshness 660s; future skew 5s; absorption persistence 0.50; baseline max age 90s; Tier-A block minimum age 60s; topology slop 1 tick; target match 1 tick; menu max 3 recipes/direction; rendered target suggestions max 5; path flush 60s; entry activation timeout 3600s; measurement horizon 3600s.

| parameter | GC | ES | NQ | source to cross-check |
|---|---:|---:|---:|---|
| tick | 0.10 | 0.25 | 0.25 | `products/{gc,es,nq}.py:36/58/56` |
| level grid / entry-anchor max | 20t | 16t | 60t | each `trader_expert.md:50` |
| entry-live tolerance | 5t | 2t | 12t | GC `:843`; ES/NQ `:847` |
| LOW risk cap | 5t | 2t | 12t | each `:160` |
| stop buffer / slack | 2t / 2t | 1t / 1t | 4t / 4t | normal front-run doctrine |
| stop-hunt entry / beyond-stop | 5t / 5t | 2t / 2t | 12t / 12t | each GATE 5 |
| T1 minimum | 30t | 10t | 75t | GC `:483`; ES/NQ `:485` |
| wall front-run normal/strong | 2t/3t | 1t/2t | 4t/6t | GC `:480`; ES/NQ `:482` |
| block minimum | 20 | 2000 | 50 | templates/defaults + each skill's liquidity section |

`LOCKED_PRODUCT_PARAMS` is a module constant, not environment configuration. When construction is shadow/enforce, compare active ProductSpec tick and active HeatmapConfig grid/T1/front-run/block fields to the table. Any mismatch or unknown product raises a startup configuration error; never use GC defaults.

### 1.11 Measurement-only price-path observer

New pure module `src/booksmart/signals/path_metrics.py`, class `SignalPathSampler`. No event subscription and no feed change. `main.py` passes `event.exchange_timestamp` as an optional timestamp to the existing `check_signal_levels` call; the orchestrator samples before stop-first logic.

In shadow/enforce only, re-parse the raw `Entry Zone` into normalized `entry_zone_low/high` (single price → equal bounds; reversed bounds → min/max). Legacy never adds these keys. State stored under `signal["placement_path"]`:

```
version, state=PENDING_ENTRY|ACTIVE|TERMINAL,
emitted_at, emission_price, entry_zone_low, entry_zone_high,
activation_at, activation_price,
last_sample_at, last_sample_price, sample_count,
min_price/min_at, max_price/max_at,
mfe_points/mfe_ticks, mae_points/mae_ticks,
planned_risk_points/planned_risk_ticks, t1_reward_points/t1_reward_ticks,
target_crosses[{index, planned_price, first_cross_at, first_cross_price}],
terminal_at, terminal_price, terminal_reason
```

Activation is the first sample inside the inclusive zone OR the first segment from prior sample to current that crosses it. Activation price is current price if inside; otherwise the first zone boundary encountered from the prior price. MFE/MAE starts at activation, never at the LLM midpoint:

- LONG MFE = max(0, max_price - activation); MAE = max(0, activation - min_price).
- SHORT MFE = max(0, activation - min_price); MAE = max(0, max_price - activation).

Terminal precedence:

1. STOP_HIT on the current print (wins ties, matching production).
2. TARGET_LADDER_COMPLETE when the final target first crosses.
3. INVALIDATION or REVERSED (use last sampled price when the update has no price).
4. HORIZON_60M after activation.
5. ENTRY_NOT_TOUCHED when still pending at 60 minutes.

If a stop is hit while PENDING_ENTRY and neither the current sample nor the prior-to-current segment proves an entry-zone touch, terminal reason is still `STOP_HIT`, activation/MFE/MAE remain null, and the report classifies it as `pre_entry_stop`. Never infer a fill through an unobserved gap.

The observer never changes signal `status`, target `hit`, confidence, decision, or events. It marks payload telemetry dirty. Persist through existing `update_signal_payload`: immediately on activation/target cross/terminal and from one 60-second `placement_path_flush_loop` for ordinary extrema changes. Rehydration resumes non-terminal payload state. Do not add a table or ALTER.

### 1.12 Enforce-only prompt menu and declaration

Shadow computes the menu after context assembly but does NOT add it to the LLM prompt. Enforce adds this exact data section through `prompt_builder.py`:

```
<construction_recipes mode="enforce">
  {ID} dir:{LONG|SHORT} story:{VALUE_EDGE|POC|DEFENDED_LEVEL}
  anchor:{price} event:{scenario} age:{seconds}s conf:{confidence}
  stop:{operator}{required_price} targets:{canonical suggestions, up to 5}
</construction_recipes>
```

The Task block adds: `Choose exactly one listed recipe. Emit "Construction Recipe: ID @ price" immediately before Entry Zone. Use only its stop side and canonical target prices. If none fits, NO SIGNAL: GATE_3.`

Parse declaration only in the construction adapter with regex anchored to that line. Enforce H5 requires exact ID and anchor within one tick of the independently-selected candidate. Shadow records declaration if voluntarily present but does not require it. No `skills/*/trader_expert.md` file changes in this plan.

**Data-unavailable candidates (operator blessing 2026-07-17, closes Commit-1 review F3 scope question):** Commit 1's normalized candidate carries `required_stop: float | None`, `None` exactly when `data_unavailable` (an otherwise-qualifying S3 lacking `break_extreme_price`) — publishing an anchor-derived stop for such a candidate would be the §0.5-forbidden "fall back to the level". The enforce menu must NEVER render a stop for a data-unavailable candidate: such candidates are excluded from the rendered `<construction_recipes>` section entirely (no line, hence no ID and no stop). They still occupy their offered slot for §1.4 independent selection — when one wins selection, enforce H5 fails `H5_RECIPE_DATA_UNAVAILABLE` (GATED) exactly as §0.5 mandates, whether or not the LLM declared some other listed recipe. They remain in `menu.candidates` telemetry throughout.

---

## COMMIT 1 — pure recipes, canonical magnets, and reaction provenance

**Message:** `signals: deterministic archetype construction and placement assessment`

### 1.1 NEW `src/booksmart/signals/construction.py`

Implement §§1.2, 1.4–1.7, 1.9–1.10 exactly. Frozen dataclasses:

- `ConstructionParams`;
- `MachineRecipeCandidate`;
- `CanonicalMagnet`;
- `ConstructionMenu`;
- `ConstructionAssessment` with `to_json()`.

Module is pure/total: no orchestrator/main/config imports, I/O, DB, clock reads, or mutation of caller dicts. All malformed/None shapes become explicit unavailable/skip statuses; never raise.

### 1.2 Level-reaction provenance

Edit only `src/booksmart/indicators/liquidity/level_reaction.py` as §1.5 specifies. Scenario selection, confidences, wake set, debounce, and prompt rendering remain unchanged. Extra evidence must be copied on output.

### 1.3 Tests

NEW `tests/signals/test_signal_construction.py`:

1. all six recipe IDs, both directions, exact qualifier boundaries;
2. ambiguous S2, absorption UNKNOWN/stale baseline/low persistence excluded;
3. global + tracked collection and dedupe; S4/S5/S6 overwrite cannot hide a tracked S1;
4. independent candidate selection proves a nearer opposite event cannot be skipped for a convenient same-side event;
5. POC/VA-edge/generic story precedence;
6. S3 missing extreme → unavailable, never anchor fallback;
7. canonical catalogue/dedupe, A/B placement, options front-run/freshness, raw-rank fallback;
8. known void pass/fail and unavailable geometry skip;
9. stop-hunt truth table, including “block between entry/stop is defense”;
10. exact GC/ES/NQ table and mismatch rejection;
11. P3/P4 boundary vectors.

Extend existing level-reaction tests for upside/downside extreme capture, reset, copied evidence, and unchanged scenario/wake results.

### 1.4 Commit 1 gate

```bash
PYTHONPATH=src python -m pytest tests/signals/test_signal_construction.py tests/test_level_reaction.py -q  # expected: fully green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_plan4_1.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_plan4_1.txt                    # expected: MUST print nothing
grep -n "booksmart.ai.orchestrator\|booksmart.main" src/booksmart/signals/construction.py  # expected: MUST print nothing
grep -n "break_extreme_price" src/booksmart/indicators/liquidity/level_reaction.py   # expected: >=3 matches
python -m ruff check src/booksmart/signals/construction.py tests/signals/test_signal_construction.py  # expected: success
```

**STOP-IF (Commit 1):** any recipe needs a qualifier/value changed to pass; S3 extreme cannot be captured without changing scenario semantics; a malformed context raises; or any product needs a GC fallback.

---

## COMMIT 2 — Plan-1 slots + per-product shadow wiring

**Message:** `signals: construction gates and placement penalties in emission shadow`

### 2.1 Extend the existing Plan-1 decision only

Add assessment primitives to `EmissionInputs`; add H5–H11/P3–P4 and counterfactual JSON exactly as §§1.2, 1.3, 1.8, 1.9. Preserve Plan 2's `TRANSITION_ALIGN`. Do not add a second `if assessment.block: return` in orchestrator; only Plan 1's existing `decision.emit` enforce branch can block.

### 2.2 Config/wiring

- `FeaturesConfig.archetype_construction = "legacy"`, accepted-key/value/cross-mode validation per §1.3.
- Add the temporary Commits-2/3 startup rejection for `enforce` specified in §1.3; `legacy` and `shadow` are the only runnable construction modes before checkpoint approval.
- Thread mode through every orchestrator construction seam exactly as Plan 1 threads `emission_decision_mode`.
- In `generate_signal`, build one menu from the same `ctx` used by the prompt. Legacy skips. Shadow assesses the unchanged parsed output, nests assessment in `emission_decision`, persists via existing payload/attempt `decision_json`, and logs stable event `construction.divergence` when counterfactual block/tier differs.
- Shadow must not set `ctx["construction_recipes"]`, mutate entry/stop/targets/confidence, alter veto/dedup, or add keys to legacy payloads.
- Store code-owned recipe identity/provenance in decision JSON so outcome analysis does not rely on the currently-null `level_reactions.signal_id`.

### 2.3 Tests

- Extend Plan-1 pure tests: legacy exact existing vectors; shadow true gate failures with unchanged behavioral net/tier/emit; enforce counterfactual math; H11 post-tier cases; P3/P4 cannot increase net; `TRANSITION_ALIGN` preserved.
- NEW `tests/signals/test_construction_wiring.py`: legacy payload equality; shadow prompt byte equality; nested decision persistence; no block/tier mutation; mode combination rejection; pre-Commit-4 enforce startup rejection; product mismatch rejection.
- Assert no profile YAML contains the new key at merge.

### 2.4 Commit 2 gate

```bash
PYTHONPATH=src python -m pytest tests/signals/test_emission_decision.py tests/signals/test_construction_wiring.py -q  # expected: fully green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_plan4_2.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_plan4_2.txt                    # expected: MUST print nothing
grep -rn "archetype_construction:" config/profiles                                  # expected: MUST print nothing
grep -n "TRANSITION_ALIGN" src/booksmart/signals/emission.py                        # expected: row remains live
grep -rn "construction.divergence" src/booksmart                                    # expected: exactly the shadow log site(s)
python -m ruff check src/booksmart/signals/emission.py src/booksmart/signals/construction.py tests/signals  # expected: success
```

**STOP-IF (Commit 2):** Plan 1/2 merged shapes differ; shadow changes prompt or emitted payload fields other than nested telemetry; any Plan-4 gate blocks outside Plan 1; invalid cross-modes start; or a profile ships the new key.

---

## COMMIT 3 — measurement-only path observer + read-only replay

**Message:** `signals: observe entry activation and placement MFE/MAE without trading effects`

### 3.1 NEW `src/booksmart/signals/path_metrics.py`

Implement §1.11 exactly. Pure state transitions and serialization; no repository/EventBus import. Unit tests pin segment-cross activation, both directions, exact MFE/MAE, stop-first tie, all terminal reasons, target crosses, rehydration, and None/malformed totality.

### 3.2 Wiring/persistence

- In shadow/enforce only, derive entry-zone bounds from raw response without changing the legacy parser/payload.
- Pass exchange timestamp at the existing once-per-second seam; sample before stop-first checks. **The seam — current code (verbatim, main.py:5004-5009):**

```python
                        # Cross active signals against the latest print for
                        # TARGET_HIT / STOP_HIT, throttled to once per trade second.
                        second = int(event.exchange_timestamp.timestamp())
                        if second != last_signal_level_second:
                            await orchestrator.check_signal_levels(active_instrument, event.price)
                            last_signal_level_second = second
```
- Add `placement_path_flush_loop` at 60 seconds. It calls existing payload persistence only for dirty paths; terminal/activation/target-cross persist immediately. No DB schema/table/migration.
- INVALIDATION/REVERSED terminal hooks call the observer with last sample; they do not alter existing event behavior.
- Rehydration resumes only non-terminal observer state. Fully-hit production signals may remain ACTIVE, but observer stays terminal.

### 3.3 NEW read-only replay

`scripts/replay_signal_construction.py` uses only the `BOOKSMART_RO_URL` env (the operator supplies a read-only DSN for it); the script must refuse to start under any other connection env — no fallback to whatever read-write DSN the application itself uses. Open a transaction, execute `SET TRANSACTION READ ONLY`, query signals/attempts/events and raw `trades`, and always roll back. No DDL/DML path exists.

CLI is fixed:

```bash
PYTHONPATH=src python scripts/replay_signal_construction.py --since 2026-07-13T00:00:00Z --output tasks/archetype-construction-replay-report.md
```

It replays entry-zone activation and once-per-second last-trade samples from raw trades, compares replay vs payload sampler, and reports:

- sessions, emitted/shadow decisions, recipe counts, construction primary reasons;
- activation/no-touch/pre-entry-stop counts;
- planned risk/T1 ticks, P2 R, MFE/MAE points/ticks/R;
- T1/final-target/stop/invalidated/reversed/horizon outcomes by recipe;
- T1 capture ratio `T1 distance / max(MFE, tick)`;
- sampler coverage and count of replay-vs-payload extrema discrepancies >1 tick;
- explicit limitations: sampled hypothetical signals are not fills; one-second sampling can miss sub-second extrema; no causal profitability claim.

Add `tests/fixtures/signal_construction_paths.json` and `tests/scripts/test_replay_signal_construction.py`; fixture mode is read-only and writes only the requested report path.

### 3.4 Commit 3 gate

```bash
PYTHONPATH=src python -m pytest tests/signals/test_path_metrics.py tests/scripts/test_replay_signal_construction.py -q  # expected: fully green
PYTHONPATH=src python scripts/replay_signal_construction.py --fixture tests/fixtures/signal_construction_paths.json --output /tmp/plan4-replay.md  # expected: report written, zero DB access
grep -c "MFE\|MAE\|activation\|STOP_HIT" /tmp/plan4-replay.md                       # expected: >=4
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_plan4_3.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_plan4_3.txt                    # expected: MUST print nothing
grep -rn "subscribe.*Trade\|rithmic" src/booksmart/signals/path_metrics.py           # expected: MUST print nothing
python -m ruff check src/booksmart/signals/path_metrics.py scripts/replay_signal_construction.py tests/signals/test_path_metrics.py tests/scripts/test_replay_signal_construction.py  # expected: success
```

**STOP-IF (Commit 3):** observer changes production status/hits/events; adds a feed subscription; writes outside signal payload telemetry; cannot distinguish entry activation; replay accepts `DATABASE_URL`; raw trade coverage is absent; or replay and live extrema differ >1 tick for >5% of covered signals.

### 3.5 OPERATOR CHECKPOINT (HARD STOP before Commit 4)

After Commit 3 is deployed, the operator adds exactly `archetype_construction: shadow` to the active GC profile while Plan 1 remains enforce, restarts, and confirms `construction.divergence` appears. This is an operational soak edit, not a committed profile default; one-line emergency rollback is `archetype_construction: legacy` (or remove the line) plus restart. Before Commit 4 is authored, remove the soak line and verify the profile diff is clean; the collected DB/log evidence remains.

Operator then generates and reviews `tasks/archetype-construction-replay-report.md`, shadow `construction.divergence` logs, and payload path samples. Commit 4 may proceed only after ALL data sufficiency checks:

1. GC only, at least 5 complete trading sessions and 30 activated shadow signals.
2. 100% of shadow decisions carry nested construction telemetry.
3. Placement-path coverage >=95%; replay-vs-payload extrema discrepancy >1 tick on <=5% of covered signals.
4. Every would-enforce signal with an unsourced target, wrong-side stop, ambiguous S2, UNKNOWN absorption, or missing S3 extreme is visibly blocked by the intended reason.
5. Operator issues explicit written APPROVE. Any weight, threshold, recipe, or criterion change returns to planning; implementer does not tune.

No approval means Plan 4 remains shadow. This is not a blocker to merge Commits 1–3 because default remains legacy.

---

## COMMIT 4 — enforce through Plan 1 + enforce-only prompt menu

**Message:** `signals: enforce archetype-owned placement through the emission decision`

### 4.1 Enforce activation

- Remove only the temporary pre-checkpoint `enforce` startup rejection; retain every cross-mode/product validation.
- Activate H5–H11/P3–P4 only when construction mode is enforce; Plan 1's existing GATED branch remains the sole blocker.
- Add enforce-only prompt section/declaration per §1.12. NO additional LLM call.
- Assess after the existing target clamp. In enforce calls only, pass active product tick and grid to `_clamp_targets_to_blocks`; keep its 0.10/20 default path for legacy/shadow byte compatibility. Validator uses product params regardless.
- Stamp canonical recipe/matches/path-plan metadata before persistence. Do not rewrite stop/targets to make a failing plan pass.

### 4.2 Tests

- Enforce missing/mismatched declaration → H5/GATED; correct declaration passes to remaining gates.
- All H5–H11 isolated through real `generate_signal`; no signal store, active map, event, or Telegram on block.
- Enforce menu present and shadow/legacy absent byte-for-byte.
- Product tick clamp vectors: GC/ES/NQ exact half-bin/placement behavior; legacy/shadow remain current behavior.
- Enforce emitted signal uses Plan-1 final tier and existing dedup/LOW broadcast semantics.
- `TRANSITION_ALIGN` survives; Plan 2 transition never directly emits.
- Data-unavailable render rule (§1.12, 2026-07-17): pin a vector where a data-unavailable S3 sits in the offered set — the rendered enforce menu contains neither its ID nor any stop derived from its anchor, it still wins §1.4 independent selection when nearest, and enforce H5 reports `H5_RECIPE_DATA_UNAVAILABLE`/GATED.

### 4.3 Operator handoff (no activation committed)

Append to `tasks/OPERATOR-TODO.md`:

- GC shadow: add one line to the active GC profile: `archetype_construction: shadow` while Plan 1 is enforce.
- After §3.5 approval, GC enforce: change that one line to `archetype_construction: enforce`.
- One-line rollback: change `enforce` back to `shadow`; Plan 1 base enforcement remains active, Plan 4 becomes observational immediately after operator restart.
- ES/NQ remain `legacy`/absent. Their separate activation requires product-specific shadow samples and operator approval; no value reuse from GC.
- ES/NQ early-soak option (operator ruling 2026-07-17, ALREADY appended to `tasks/OPERATOR-TODO.md` that day — Commit 4 must NOT duplicate it): at or after the §3.5 relaunch the operator may add `archetype_construction: shadow` to the ES/NQ profiles (valid against their shadow emission per §1.3) to begin accumulating the product-specific evidence their separate activation requires. Their enforce remains blocked by the §1.3 matrix until ES/NQ emission is enforce, plus their own evidence review and approval.

No profile or environment file is edited by Commit 4. Relaunch is operator-only.

### 4.4 Commit 4 gate

```bash
PYTHONPATH=src python -m pytest tests/signals/test_construction_wiring.py tests/signals/test_emission_decision.py tests/signals/test_signal_construction.py -q  # expected: fully green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_plan4_4.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_plan4_4.txt                    # expected: MUST print nothing
grep -rn "archetype_construction: enforce" config/profiles .env.example              # expected: MUST print nothing
grep -n "<construction_recipes" src/booksmart/ai/prompt_builder.py                   # expected: enforce-only formatter exists
grep -n "tick = 0.10" src/booksmart/ai/orchestrator.py                               # expected: legacy-compatible fallback remains; enforce call passes product tick
grep -rn "OUTCOME_GATED" src/booksmart/ai/orchestrator.py                            # expected: Plan-1 path reused; no Plan-4 outcome
python -m ruff check src scripts tests                                                # expected: success or zero NET-NEW findings versus tasks/baseline-ruff.txt
```

**STOP-IF (Commit 4):** operator checkpoint is not approved; any profile ships shadow/enforce; Plan 4 introduces another block return/outcome; prompt menu appears outside enforce; clamp fix changes legacy/shadow; a target/stop is auto-rewritten to pass; or ES/NQ activates.

---

## Gate (all commits)

After EACH commit:

1. targeted tests are fully green;
2. full-suite failure/error lines have zero additions versus `tasks/baseline-tests.txt` using that commit's `comm -13` block;
3. `PYTHONPATH=src python -c "import booksmart; print(booksmart.__file__)"` resolves inside this repo's `src/booksmart`;
4. `python -m ruff check src scripts tests` is run and output shown (ruff is a configured dev dependency — pyproject.toml:45, `[tool.ruff]` :56). Before Commit 1, create `tasks/baseline-ruff.txt` on YOUR machine if absent by capturing the current full `ruff check src scripts tests` output; thereafter zero NET-NEW findings are required against it;
5. `git diff --check` is clean;
6. only files named by the current commit plus `tasks/OPERATOR-TODO.md`/the replay report are touched;
7. no `skills/`, specialist, brief-brain, regime-transition, Rithmic bridge, BaseFeed/BaseOptionsFeed, cadence, or Telegram-delivery file changes appear.

If a test was already failing but is absent from `tasks/baseline-tests.txt`, STOP per project rules and report it; do not update the baseline inside this plan.

## Deferrals honored

- Plan 3: specialists, fusion, mechanical directive, brief brain, cadence, and unresolved R7 are untouched.
- Plan 2: detector, transition event/state, advisories, and `TRANSITION_ALIGN` ownership are untouched.
- Plan 1: no H1–H4/B1/E/P redesign, floor/tier/clamp change, veto change, new outcome, or parallel emission path; only H5–H11/P3–P4 and nested telemetry slots are added.
- No `skills/*/trader_expert.md` edit; current symbol-parallel doctrine remains source text and code is the enforcer.
- No production lifecycle fix for fully-hit ACTIVE signals, no conditional-order/fill engine, and no trailing stop. Observer terminal state is measurement-only.
- No new void detector; only the locked POC/HVN-bounded LVN proxy is used, and unavailable geometry skips.
- No new DB table/migration, feed subscription, Python Rithmic client, specialist call, LLM call, Telegram surface, or frontend change.
- No ES/NQ activation and no empirical retuning. GC shadow evidence can trigger a new planning session, never an implementer adjustment.

## Post-plan note

A directional micro signal is construction-valid only when code can point to one fresh machine event, derive its direction without consulting the proposed side, place the stop beyond that event's invalidation geometry, and match every target to a live canonical magnet. Prompt prose may explain the story; it may never manufacture it. If a future change lets an ambiguous S2, UNKNOWN absorption, unsourced target, wrong-side stop, or missing recipe pass Plan 1's enforce decision, that change is wrong until a new locked planning session says otherwise.
