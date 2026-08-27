# Build sheet — Plan 1/4 (signal redesign): deterministic emission gates + score-owned confidence

**Status:** LOCKED (planned 2026-07-13, Fable max; evidence verified same day against branch `symbol-agnostic`)
**Revision:** 2026-07-14 — hardening pass (Fable max): verbatim current-code anchors inlined at every edit site + §1.3b value rationale; all locked values, gates, and commit protocols unchanged. Review chain: Opus 4.8 max adversarial review (2 blockers, 4 majors — all fixed 2026-07-13), independent GPT-5.6-sol second review pending.
**Revision:** 2026-07-25 (S42b, OPERATOR BAND RULING) — **`floor` 2.0 -> 2.5**, approved by the operator under §A.4 and shipped WITH the rekey below, only because of it. The 2.0 floor was validated by the Commit-C replay running with `conv_mult` pinned at its 0.5 default. Measured A/B over 248 persisted signals, multiplier swapped and nothing else: EMIT **82 -> 106 (+29%)**, MEDIUM tier 21 -> 43, 24 BLOCK->EMIT flips. 2.5 holds the historical EMIT count flat (83). This DECOUPLES two decisions the rekey alone would have coupled: "conviction should affect the score" (yes) and "emit 29% more signals" (separate, unasked, and the only outcome evidence on the newly-admitted cohort is 2 STOP_HIT / 1 TARGET_HIT, n=3). `tier_medium` 4.0 and `tier_high` 6.5 are UNCHANGED — so the 4 live GC enforce emissions still re-tier MEDIUM -> HIGH at net 6.505, which the operator accepted. Frontend `EMISSION_FLOOR` (`frontend/src/features/intel/decision.ts:20`) moved in lockstep; a test pins the two together and fired when only one moved.
**Revision:** 2026-07-25 (S42) — `conv_mult` REKEYED `HIGH/MEDIUM/LOW` → `STRONG/MODERATE/WEAK` in **§1.3 and §1.7** (§1.3b never carried the keys; §1.7's acceptance-vector table did, and was missed on the first pass — caught in review. Its three affected rows now read `MODERATE`/`MODERATE`/`STRONG`; every printed expected number is unchanged. The `marginal` vector is untouched: it takes E3's FLIPPED branch, so `conv_mult` never applies, and its "declared MEDIUM" is `declared_confidence`, a different field). **The three multiplier VALUES (1.0 / 0.75 / 0.5) are unchanged; this is a key rename only, not a rescore.** Reason: this sheet was written against an older naming for the brief's conviction, and the mech-directive sheet's §1.4 tier table (`tasks/mech-directive-build-sheet.md:192`, mirrored in `skills/*/market_macro.md`) subsequently fixed the emitted token as `STRONG|MODERATE|WEAK|WAIT`. That rename never propagated here, so the keys intersected the real vocabulary NOWHERE and `.get(..., 0.5)` returned the default on every cycle — a STRONG brief scored identically to a WEAK one. Measured live before the fix: 466 directive rows, **zero** HIGH/MEDIUM/LOW between both producers (mech 307 WAIT / 4 WEAK / 3 MODERATE / 1 STRONG; brain 122 / 18 / 10 / 2), and E3 = exactly 1.0 (= 2.0 × the 0.5 default) on 6 of 7 scored GC attempts. The four §1.7 acceptance vectors still pass with **every expected number unchanged** — but note precisely what that does and does not prove. It proves the multiplier *values* are untouched; it is NOT proof that production behaviour is unchanged, because the vectors' input tokens were renamed in the same pass as the dict keys, which is value-preserving by construction. **The production delta is real and measured: net +1.0 on an aligned STRONG brief, +0.5 on an aligned MODERATE, 0.0 on WEAK/WAIT.** On GC (`emission_decision: enforce`) that loosens three things in the same direction — signals can cross the 2.0 EMIT floor, cross 4.0 into MEDIUM (which lifts the LOW-broadcast suppression, so more Telegram sends), and rank higher in `_CONFIDENCE_RANK` so the duplicate-suppression window dedups less. `WAIT` is deliberately NOT a key: a WAIT directive carries bias NEUTRAL, so E3's aligned branch is unreachable for it. **Do NOT similarly rekey `declared_conf`** — that is the SIGNAL's declared confidence and is genuinely HIGH/MEDIUM/LOW (4,907 live rows). The two adjacent look-alike constants are what hid this for the life of the module.
**Anchor protocol:** every "Current code (verbatim)" block below must match the file byte-exactly (whitespace included). Line numbers are orientation only — LOCATE BY MATCHING THE QUOTED TEXT. If a quoted block is not found exactly once in the named file, STOP-ON-GAP: report the file + section, do not improvise.
**Planner:** Fable 5 (design authority — every table/value below is decided; do not redesign)
**Intended implementer:** Opus 4.8 xhigh. Execute literally, STOP-ON-GAP: if a cite doesn't match, a shape differs, or an instruction is ambiguous, STOP and report — do not improvise.
**Scope:** 4 commits (A–D). New pure module `src/booksmart/signals/emission.py`; wiring in `generate_signal`; shadow → enforce rollout behind a per-product profile flag. NO changes to prompts/skills, NO bridge changes, NO new LLM calls.
**Series:** Plan 1 of 4 per memory `signal-redesign-exploration` (2: ladder+transitions, 3: mechanical directive, 4: archetype construction). Reserved extension points below are for those plans — do not implement them.
**Rollout ruling (2026-07-15, operator):** GC flips `features.emission_decision: enforce` AT RELAUNCH — no live shadow soak precedes enforcement. The Commit-C replay report is the pre-flip evidence at the operator checkpoint; post-flip monitoring = GATED outcomes + `decision_json` telemetry (shadow's EMISSION-DIVERGENCE lines never fire in enforce). Committed defaults are UNCHANGED (code default `shadow`, no profile ships `enforce` — the D.5 gate still applies verbatim); the flip is an operator deploy-time edit of the runtime GC profile. Rollback unchanged: one YAML line back to `shadow`. ES/NQ unaffected — they stay shadow/legacy per their own checkpoints.
**Test invocation (always):** `PYTHONPATH=src python -m pytest` (bare pytest imports the wrong sibling repo). Baseline is NOT green — gate on zero NET-NEW failures vs `tasks/baseline-tests.txt` (create in Step 0 if absent).

---

## 0. Established facts (verified 2026-07-13 against the tree — re-read cites before editing)

- Prod signal loop: `specialist_live_signal_loop()` `src/booksmart/main.py:4358`, 600s slots (`config.py:251`), calls `orchestrator.generate_signal(...)` at `main.py:4417` with `specialist_panel=` a RENDERED STRING and `macro_brief_override=(snapshot.brief_text, snapshot.parsed_brief)`.
- `generate_signal` `src/booksmart/ai/orchestrator.py:1069`. Parse at L1252 (`_parse_signal_response` L2548, `_extract_trade_plan` L2589 — best-effort, never raises; truncated output ⇒ `entry_price=None, stop_loss=None, targets=[]` and the signal STILL EMITS; `format_signal` just omits the rows, `formatters.py:563-567`). Micro call `max_tokens=6144` (L1232-1244) so truncation is real (July 8 sig 232).
- Veto PRESENT, downgrade-only: `_VETO_DOWNGRADE` L108-110, call L1266-1284 (sets `veto_downgrade_reason`, mutates `signal["confidence"]` at ~L1276, never blocks), `_veto_signal` L2425-2504 (fail-open).
- Only checks between parse and emit: NO_SIGNAL early-return L1296; veto downgrade; duplicate suppression `_should_suppress_directional_signal` L1350 (def L1530, uses `_CONFIDENCE_RANK` L111 + `signal_dedup_window_minutes` `config.py:261`); LOW-tier broadcast withhold `main.py:4472` (def `main.py:292`, keys on `confidence == "LOW"` AND `confidence_explicit`). NO plan-completeness, NO stop-sanity, NO geometry, NO score anywhere.
- **Choke point: `orchestrator.py` ~L1311** — after the NO_SIGNAL return (L1296-1310), before the store/stamp block (L1312). In scope: `signal` (dict), `sig_type`, `veto_downgrade_reason`, `ctx`, `parsed_brief` (ParsedBrief), `bias_status` (BiasStatus), `signal_trigger`, `instrument`, `micro_result`. `emitted_at` is created later (L1349).
- `FusionPanel` dataclass `src/booksmart/ai/specialists/fusion.py:136-178`: `dim_votes`, `dimensions_aligned` (int, floor at fusion.py:399), `long_alignment_score`/`short_alignment_score`, properties `long_dimensions_aligned` L156 / `short_dimensions_aligned` L160, method `dimensions_for_bias(bias)` L171 (returns int), `panel_id` L152. **The object does NOT reach `generate_signal` today.** Snapshot topology (verified by review 2026-07-13): `SpecialistBiasSnapshot` (orchestrator.py:239-246) is constructed in EXACTLY ONE place — orchestrator.py:1887 inside `_build_specialist_bias_cycle` (fusion local in scope). The shadow cycle `generate_specialist_shadow_cycle` (orchestrator.py:1932, fuse at 2017/2052) builds NO snapshot; it calls `_run_paired_shadow_signal` (def :2226, no snapshot param) at :2157 and :2179 with the cycle's `fusion` local in scope. `main.py:418` sits in `_shadow_loop_once` (main.py:390-418) which has NO snapshot/panel and NO caller in src/ (test-only).
- `parsed_brief` can be None at the choke point (non-specialist paths: `_ensure_canonical_brief` returns `("", None)` and the signal proceeds — orchestrator.py:735-748). `BiasStatus.new_bias` carries the flipped-to bias directly (field bias_tracker.py:158; set `BiasStatus("FLIPPED", best_alt.bias, ...)` at :763). Parsed target dicts carry a `"price"` field (orchestrator.py:2648-2654). The veto mutates `signal["confidence"]` at :1276 BEFORE the choke point. `VALID_OUTCOMES` tuple attempts.py:41-46; `_validate_outcome` raises on unknown outcome BEFORE insert (attempts.py:81-87, called at :152) and `_record_attempt_safely` swallows it — an unregistered outcome is silently dropped.
- `ParsedBrief` `src/booksmart/signals/bias_tracker.py:122-140`: `regime, bias, conviction, primary_p, dimensions_aligned, invalidation, alternatives (Alt: bias/p/activation), malformed, squeeze_watch`. `BiasStatus` values {HOLDS, FLIPPED, INVALIDATED_AMBIGUOUS} (bias_tracker.py:147); the fired trigger string is what gets recorded as `bias_fired_trigger` on attempts.
- Live price accessor: `current_price_from_context(ctx)` `src/booksmart/signals/bias_tracker.py:388` → bare `float | None` (no timestamp; prefers `ctx["delta"]["last_price"]`, then large-trades last price, then heatmap reconstruction).
- Trader contract (skills/{es,gc,nq}/trader_expert.md): entry is ALWAYS a zone parsed to midpoint (orchestrator.py:2613-2623); NO conditional/resting-entry grammar exists; targets "typically 3-5" monotone along the path, tier-annotated. The COMPLETE output format the parser consumes — **verbatim, skills/gc/trader_expert.md:874-904** (this is the contract H1/H4/H5 validate against; the ES/NQ files carry the same block at es:878-908):

```
## Output Format

SIGNAL TYPE: LONG / SHORT / NO SIGNAL
CONFIDENCE: HIGH / MEDIUM / LOW

STATE: CONTINUATION / REVERSAL  (the CRB read this signal expresses)
PERSISTENCE EVIDENCE: [quote the most durable supporting read — cite its window_seconds and window_fill_pct, and why it is durable (corroborated across windows / confirmed by price), not merely the longest window]
RED-TEAM SUMMARY: [one sentence on the strongest case AGAINST this signal]

Entry Zone: [price] - [price]
Stop Loss: [price] ([reason — reference key level or void edge])
Targets:
  T1: [price] (tier:[A|B|C], [source: heatmap target / VP level / options wall / void edge])
  T2: [price] (tier:..., [source])
  ... (Tn: continue while qualified magnets remain in the path; typically 3-5)

Micro Confirmation:
- [Dimension 1 name]: [specific data point and reading]
- [Dimension 2 name]: [specific data point and reading]
- [Dimension 3 name]: [specific data point and reading]
- Dimension count: [N independent dimensions agree → STRONG/MODERATE/LOW]
- Pattern persistence: [duration observed]

Macro Alignment: [brief statement referencing <macro_directive> bias, <bias_status>, and the upstream regime]

Invalidation if:
- [specific measurable condition 1 — must match Invalidation Vocabulary template + Contract-2 token]
- [specific measurable condition 2 — must match Invalidation Vocabulary template + Contract-2 token]
- [specific measurable condition 3 — must match Invalidation Vocabulary template + Contract-2 token]
```

- Parsed target dict shape — **current code (verbatim, orchestrator.py:2645-2656,** inside `_extract_trade_plan`'s target loop**)** — `targets[0]["price"]` is the T1 accessor the gates use:

```python
            targets.append(
                (
                    index,
                    {
                        "label": f"T{index}",
                        "price": price,
                        "hit": False,
                        "source": annotation,
                        "tier": tier,
                    },
                )
            )
```
- Persistence: signals table = `BdSignalModel` `src/booksmart/core/booksmart_data_models.py:50-75` (whole dict in `payload` JSONB; INSERT via `save_signal` `src/booksmart/signals/repository.py:29-48`, called from `main.py:4458`). Attempts = `SignalAttemptModel` booksmart_data_models.py:98-132 (has `outcome`, `failed_gate`, `veto_reason`, `confidence`, `suppressed_duplicate`; `context_payload` is zlib LargeBinary, NOT JSON). Staging mirrors: `StagingSignalModel` L78, `StagingSignalAttemptModel` L135. Outcomes in `src/booksmart/signals/attempts.py` (~L36-44): EMITTED / NO_SIGNAL / VETOED (defined, unused on current path) / PIPELINE_ERROR. INSERT via `record_attempt` attempts.py:122 (never raises), wrapped by `_record_attempt_safely` orchestrator.py:1456.
- Config tiers: global env-driven `AIConfig` (`config.py`, e.g. `broadcast_low_signals` L249); per-product feature flags `FeaturesConfig` `src/booksmart/products/profiles.py:101-112` (`.instance` is a PROPERTY on a SessionProfile OBJECT held as a main.py local — `profile.instance.features.uoa` main.py:1953; there is NO global profile accessor and the orchestrator holds NO profile reference; unknown YAML keys rejected at products/profiles.py:151-155, so the new key must be added to the accepted set); per-product numerics `ProductSpec` frozen dataclass `src/booksmart/products/base.py:521-549` (access `registry.get_active_product().tick_size`, registry.py:44; gc.py constructs by keyword — a new defaulted field is clean).
- Test conventions: no central factories — hand-rolled local fakes per file (e.g. `tests/ai/test_signal_veto.py:23-64` builds a real `AIOrchestrator` with `_RecordingProvider`/stubs; `tests/ai/test_fusion_alignment.py:23-43` local `_f()`/`_panel()`); DB tests use `bd_session` (in-memory SQLite, create_all) `tests/conftest.py:36-56`; no pytest markers.
- Hard deferrals (never do in this sheet): no regime-transition detection, no reward_check re-derivation, no changes to the veto prompt or any skills file, no new Telegram surfaces, no alembic/migration framework introduction, no touching the shadow-pipeline cadence.

---

## 1. Locked design (the implementer makes ZERO decisions in this section)

### 1.1 Model

One decision point at the choke point, computed by a pure function:

```
decide_emission(inputs: EmissionInputs, params: EmissionParams) -> EmissionDecision
```

Two layers, evaluated in full (no short-circuit — every gate and component is always computed and recorded):

1. **HARD GATES** — validity/safety booleans. Any failure ⇒ decision is BLOCK regardless of score. No evidence overrides a hard gate.
2. **SCORE** — one signed axis: `net = Σ evidence components + Σ penalty components` (penalties are negative). Emit iff `net ≥ floor` AND no hard gate failed. Confidence tier is derived from `net` and then clamped by signal-direction dimension alignment. In enforce mode the tier REPLACES the LLM-declared confidence (declared confidence becomes a small score input, not the output).

Rationale (one line, for the record): this implements the operator ruling that soft concerns must dent confidence proportionally to evidence instead of one failed check blocking everything, while true invalidity (no plan, breached stop) can never be outvoted.

### 1.2 Hard gates (exact predicates)

Definitions used below: `entry = signal["entry_price"]` (zone midpoint, float|None), `stop = signal["stop_loss"]` (float|None), `targets = signal["targets"]` (list, possibly empty; T1 = `targets[0]["price"]` — shape verified, orchestrator.py:2648-2654), `live = current_price_from_context(ctx)` (float|None), `tick = registry.get_active_product().tick_size`, `Y = registry.get_active_product().emission_entry_distance_pts` (new field, §1.6). Opposite of LONG is SHORT and vice versa.

| id | name | predicate (gate FAILS when...) | reason code |
|---|---|---|---|
| H1 | PLAN_COMPLETE | `entry is None or stop is None or len(targets) == 0` | `H1_PLAN_INCOMPLETE` |
| H2 | STOP_SANITY | `live is None` → `H2_NO_LIVE_PRICE`; else SHORT and `stop <= live` → fail; LONG and `stop >= live` → fail | `H2_STOP_BREACHED` / `H2_NO_LIVE_PRICE` |
| H3 | ENTRY_SANITY | `live is not None and abs(entry - live) > Y` | `H3_ENTRY_FAR` |
| H4 | GEOMETRY | SHORT: NOT (`stop > entry > T1`); LONG: NOT (`stop < entry < T1`); or `abs(entry - stop) < tick`; or targets after T1 not (non-strictly) monotone in the trade direction (ties allowed — the front-run clamp at orchestrator.py:1257 may equalize adjacent targets) | `H4_GEOMETRY` |
| B1 | CORROBORATED_OPPOSITION | `veto_fired AND opposed_dims >= 3 AND aligned_dims <= 1` (dims per §1.3 E1; if `fusion_panel is None`, B1 CANNOT fire) | `B1_CORROBORATED_OPPOSITION` |

Notes (binding): H2/H3 evaluate only when their inputs exist — if H1 already failed, H2–H4 record `SKIPPED_NO_PLAN` rather than pass/fail. H2's `live is None` failure is a distinct reason code so telemetry separates feed problems from breached stops. There is deliberately NO staleness clock on `live` in v1 (the accessor carries no timestamp — fact §0); a reserved gate row `STALE_PRICE` exists in the registry for Plan 2, which brings a real clock. Primary blocked reason = first failing row in table order; ALL failures are recorded.

### 1.3 Score components (exact values)

Inputs: `panel = fusion_panel` (FusionPanel|None, threaded per Commit B), `aligned_dims = int(panel.dimensions_for_bias(sig_type))`, `opposed_dims = int(panel.dimensions_for_bias(opposite))` when panel is not None. `conv_mult = {"STRONG": 1.0, "MODERATE": 0.75, "WEAK": 0.5}.get(parsed_brief.conviction, 0.5)` (rekeyed 2026-07-25, S42 — see the Revision header; values unchanged).

| id | component | value | range |
|---|---|---|---|
| E1 | DIMS_NET | panel present: `1.0 * (aligned_dims - opposed_dims)`. Panel None (fallback): `+parsed_brief.dimensions_aligned` if `parsed_brief.bias == sig_type`, `-parsed_brief.dimensions_aligned` if opposite, `0.0` if bias is None; `opposed_dims` treated as 0 and `aligned_dims` as that same signed count floored at 0 for clamp/B1 purposes | ≈ −6..+6 |
| E3 | BRIEF_SUPPORT | exactly one of: brief bias == sig_type → `+2.0 * conv_mult`; `bias_status.status == "FLIPPED" and bias_status.new_bias == sig_type` → `+1.5` (new_bias is a direct BiasStatus field, bias_tracker.py:158/:763 — no Alt matching); an Alt with `alt.bias == sig_type` exists (unactivated) → `+0.5`; `bias_status.status == "INVALIDATED_AMBIGUOUS"` or `parsed_brief.malformed` → `−1.0`; brief bias == opposite → `−3.0`; brief bias None OR parsed_brief is None → `0.0`. Evaluate in THIS order, first match wins | −3.0..+2.0 |
| E4 | DECLARED_CONF | reads `signal["declared_confidence"]` — the PRE-VETO parsed tier, stamped at B.2 (the veto mutates `confidence` before the choke point; using the mutated value would make shadow ≠ enforce and double-count the veto with P1). `confidence_explicit` truthy: HIGH `+1.0` / MEDIUM `+0.5` / LOW `+0.25`; not explicit → `0.0` | 0..+1.0 |
| P1 | VETO_OPPOSITION | `veto_fired` (i.e. `veto_downgrade_reason is not None`): `−1.5 × mult` where mult = {opposed_dims 0: 0.33, 1: 1.0, 2: 2.0}; opposed_dims ≥ 3 → B1 territory, still record P1 at mult 2.0; panel None → mult 1.0. Not fired → `0.0` | −3.0..0 |
| P2 | RISK_REWARD | `R = abs(entry - T1) / abs(entry - stop)` (only when H1 passed AND `abs(entry - stop) >= tick`; else 0.0 and SKIPPED — no division by zero). `R >= 1.0` → 0.0; `0.6 <= R < 1.0` → `−0.5`; `R < 0.6` → `−1.5` | −1.5..0 |
| — | RESERVED rows | `TRANSITION_ALIGN` reads `EmissionInputs.aligned_onset_direction`; it remains `0.0` while that field is None (always None in Plan 1). `FRESH_FLOW`, `STALE_PRICE` (gate), and `UOA_CONFIRM` are registry names reserved for Plans 3–4. Plan 1 computes every reserved row as 0.0; do NOT activate them here | 0 |

reward_check is deliberately NOT a component: the panel's flow/CVD dimensions already carry delta evidence inside E1; adding it would double-count (decided 2026-07-13).

### 1.3b Why these gates and values (rationale — non-normative; the tables above govern)

- **H1/H5-class (plan completeness / parse integrity)** exist because the parser is best-effort by design (orchestrator.py:2589 never raises) — that is the July-8 sig-232 hole verbatim. No evidence strength excuses a signal without a plan, so this is a hard gate, not a penalty.
- **H2 (stop sanity)** is sig-233 verbatim: a stop already on the wrong side of the live price is not a risk plan, it is an already-lost trade. `H2_NO_LIVE_PRICE` is a separate reason code so feed outages are distinguishable from breached stops in telemetry. There is deliberately no staleness clock in v1 — the price accessor carries no timestamp (§0), and inventing one here would be guesswork; Plan 2's detector brings a real clock (reserved `STALE_PRICE`).
- **E1 is the primary axis and is counted against the SIGNAL direction, not the brief bias** — the whole July-8 lesson is that the fusion ledger flipped LONG while the narrative stayed SHORT; alignment must be measured against what the trader actually proposes. Weight 1.0/dim makes E1 span ±6, dominating every other component by design: code-owned evidence outranks LLM self-assessment.
- **E3's first-match ordering** (main bias → confirmed flip → unactivated alternative → ambiguous → opposed) encodes decreasing directive support. The FLIPPED branch pays +1.5 (not the full +2.0) because a flip is newer and less proven than a standing bias; an unactivated alternative pays +0.5 because the directive itself hedged that way; trading against a brief that named the direction NOWHERE costs −3.0, which forces E1 ≥ ~+4 to reach the floor — exactly the "machine layers must have flipped first" behavior.
- **`conv_mult` omits WAIT on purpose, and the reason is narrower than it looks.** WAIT lands on the `.get()` default of 0.5, which is numerically identical to WEAK, so it is inert without a branch, and "hardening" it by adding WAIT changes nothing. The mech synthesizer does not pair WAIT with a directional bias today, but that is not self-evident and is NOT proved by "WAIT ⇒ n == 0 ⇒ BALANCE": `n` is computed AFTER regime/bias selection (`mech_directive.py:531`), so a directional regime with n == 0 would yield (LONG, WAIT) directly. It holds only via a lemma in ANOTHER module — `fusion.py` side tallies are sums of weights ∈ {1.0, 1.5}, so any non-zero side score is ≥ 1.0 and `floor()` ≥ 1. Add one fractional dimension weight there and this quietly becomes false. It is in no case a system invariant: `parse_brief_directive` does no cross-field validation, so an LLM-authored directive CAN emit `conviction: WAIT` with `bias: LONG`, and such a brief is inert by design rather than by impossibility.
- **Do not cite `signal_attempts.confidence` as evidence about E4's input.** In enforce mode that column is the CODE-owned output tier, not the declared input tier E4 reads. It is the same look-alike-column mistake as S42's, one table over.
- **E4 (declared confidence) is small on purpose** (max +1.0): it is the least trustworthy input in the system — an LLM grading itself. It reads the PRE-veto stamp so shadow and enforce compute identical nets (the veto mutates confidence before the choke point; using the mutated value would double-count the veto with P1).
- **P1's corroboration multiplier** exists because "the opposite case is stronger" is the veto's DEFAULT verdict — 78% of veto texts say it (measured over 337 attempts, May–Jul 2026). Uncorroborated opposition is therefore near-noise (×0.33); opposition the fusion panel actually agrees with scales up (×2.0) and at ≥3 opposed dims escalates to the hard block B1. This is the operator's "veto needs market awareness" made mechanical.
- **Floor 2.0 / tiers 4.0/6.5 / clamp** were chosen so a typical well-supported signal (4 aligned dims, brief agrees, HIGH declared) nets ≈ +6–7 (HIGH boundary), a marginal one ≈ +1–2 (blocked or LOW), and HIGH is unreachable without ≥4 aligned dims regardless of net — HIGH must be rare and evidence-backed. These are v1 values validated by the Commit-C replay (pre-flip) and, per the 2026-07-15 rollout ruling, by live GATED/`decision_json` telemetry after the relaunch flip (no shadow-soak precondition); the OPERATOR approves or bounces them to a planning session. The implementer never tunes them (A.4 STOP-IF).

### 1.4 Floor, tiers, clamp (exact values)

```
net = E1 + E3 + E4 + P1 + P2
EMIT  iff  (no hard gate failed) AND (net >= 2.5)
tier(net):  net >= 6.5 → HIGH;  net >= 4.0 → MEDIUM;  else LOW
clamp by aligned_dims (signal-direction):  <= 1 → cap LOW;  2..3 → cap MEDIUM;  >= 4 → uncapped
final_tier = min(tier(net), cap)   # order LOW < MEDIUM < HIGH
```

Design property (for the record, verifiable in tests): a signal against a brief that names NEITHER the signal direction as bias NOR as an alternative (E3 = −3.0) can only reach the 2.0 floor when E1 ≥ ~+4 — the fusion ledger must have already swung behind it. (When the brief lists the direction as an unactivated alternative, E3 is +0.5 by the first-match ordering and the bar is proportionally lower — deliberate: the directive itself hedged that way.) That is the July 8 lesson encoded.

### 1.5 Modes (per-product profile flag, threaded to the orchestrator at construction)

`features.emission_decision: str` ∈ {`"legacy"`, `"shadow"`, `"enforce"`} — new `FeaturesConfig` field, default **`"shadow"`**. The orchestrator cannot read the profile (no global accessor — §0): `AIOrchestrator.__init__` gains `emission_decision_mode: str = "legacy"` (param default legacy so direct/test constructions stay byte-identical), stored as `self._emission_mode`; main.py passes the profile value at EVERY AIOrchestrator construction site (the same seam that already passes `ai_config.bias_flip_confirmation_cycles` — main.py:2157/2208/2294 region; this includes the shadow orchestrator at main.py:~2272).

**Current code (verbatim) — the constructor seam (main.py, prod orchestrator construction; add the new kwarg alongside these):**

```python
        signal_veto_enabled=ai_config.signal_veto_enabled,
        signal_dedup_window_minutes=ai_config.signal_dedup_window_minutes,
        bias_flip_confirmation_cycles=ai_config.bias_flip_confirmation_cycles,
        armed_setup_enabled=ai_config.armed_setup_enabled,
```

- **legacy**: decision NOT computed. Behavior byte-identical to today.
- **shadow**: decision computed + persisted (attempt `decision_json`, payload `emission_decision`); NO behavioral change — veto still mutates confidence, everything still emits as today. Log one WARNING line `EMISSION-DIVERGENCE ...` whenever `would_block` is true OR `final_tier != signal["confidence"]` (greppable soak evidence).
- **enforce**: (a) the veto confidence mutation at ~L1276 is SKIPPED (veto reason still captured for P1); (b) BLOCK decisions record attempt outcome `GATED` and return None (no store, no `_active_signals`, no event, no Telegram); (c) on EMIT, `signal["confidence"] = final_tier` and `signal["confidence_explicit"] = True` BEFORE duplicate-suppression (so `_CONFIDENCE_RANK` and the LOW-broadcast gate operate on the code-owned tier); everything downstream unchanged.

The flag is read once per `generate_signal` call. Shadow/staging pipeline calls (`main.py:418`, `orchestrator.py:2267`) use the same flag — they get breakdowns too.

### 1.6 New config surface (exact)

- `ProductSpec.emission_entry_distance_pts: float` (products/base.py) — GC `10.0` (= 5m drift rung, gc_regime_cdf.json); ES and NQ: set to their 5m drift rung when their regime CDFs are produced; until then use placeholder `9999.0` (H3 effectively off) and note it in OPERATOR-TODO.
- `FeaturesConfig.emission_decision: str = "shadow"` (src/booksmart/products/profiles.py) + `_parse_features` accepted-key set + value validation (reject anything outside the 3-value set). Existing YAMLs lack the key → default applies (verified safe).
- All weights/floor/bands live as `EmissionParams` dataclass defaults in code (§1.3/§1.4 values) — deliberately NOT config: tuning is a planning-session act, never an implementer/operator knob.

### 1.7 Worked examples — these are acceptance test vectors (Commit A tests MUST encode all four)

| case | inputs | expected |
|---|---|---|
| sig 232 (Jul 8 15:33Z, truncated) | SHORT, entry/stop/targets all None, brief bias SHORT conv ? (use MODERATE), veto not fired, panel aligned 3 / opposed 1 | H1 fails (H2–H4 SKIPPED_NO_PLAN); BLOCK, primary `H1_PLAN_INCOMPLETE`; net still computed (P2 skipped) |
| sig 233 (Jul 8 17:12Z) | SHORT, entry 4080.0, stop 4076.10, T1 4055.0, live 4081.5, veto FIRED, panel aligned(SHORT) 0 / opposed 5, brief bias SHORT conv MODERATE, declared HIGH explicit (pre-veto) | gates exactly: H1 PASS, H2 FAIL (SHORT stop 4076.10 <= live 4081.5 → BREACHED), H3 PASS (|4080−4081.5| ≤ 10), H4 FAIL (SHORT requires stop > entry; 4076.10 < 4080), B1 FAIL (veto + opposed 5 + aligned 0); E1 −5.0, E3 +1.5, E4 +1.0, P1 −3.0, P2 0.0 → net −5.5 < 2.0. BLOCK, primary `H2_STOP_BREACHED` (first failing row in table order) |
| strong pass | LONG, plan complete, live sane (entry within Y, stop below live), R 1.8, panel aligned 5 / opposed 0, brief bias LONG conv STRONG, declared HIGH explicit, veto not fired | all gates pass; E1 +5, E3 +2.0, E4 +1.0 → net 8.0 → HIGH; clamp uncapped (aligned 5) → EMIT HIGH |
| marginal | SHORT, plan complete, R 0.7, panel aligned 2 / opposed 1, brief bias LONG (opposed) BUT bias_status FLIPPED onto SHORT via matching Alt, declared MEDIUM explicit, veto fired, opposed_dims 1 | E1 +1, E3 +1.5, E4 +0.5, P1 −1.5, P2 −0.5 → net 1.0 < 2.0 → BLOCK (score), primary `SCORE_BELOW_FLOOR`; tier-if-emitted LOW |

(`SCORE_BELOW_FLOOR` is the reason code when all hard gates pass but net < floor.)

---

## COMMIT A — pure decision module + unit tests

**Message:** `signals: pure emission-decision module (hard gates + score), no wiring`

### A.1 NEW FILE `src/booksmart/signals/emission.py`
Implement exactly §1.2–§1.4 and §1.7. Shapes (binding):

```python
@dataclass(frozen=True)
class EmissionInputs:
    sig_type: str                      # "LONG" | "SHORT" (never NO_SIGNAL here)
    entry: float | None
    stop: float | None
    targets: list[float]               # extracted T-prices in order; adapter owns dict->float
    declared_confidence: str           # "HIGH"|"MEDIUM"|"LOW"
    confidence_explicit: bool
    live_price: float | None
    tick_size: float
    entry_distance_pts: float
    brief_bias: str | None
    brief_conviction: str | None
    brief_dimensions_aligned: int | None
    brief_malformed: bool
    alt_biases: list[str]              # Alt.bias values ([] when parsed_brief is None)
    flipped_to_bias: str | None        # = bias_status.new_bias when status == FLIPPED, else None
    bias_status: str                   # HOLDS|FLIPPED|INVALIDATED_AMBIGUOUS
    veto_reason: str | None
    panel_aligned: int | None          # dims for sig_type; None when panel absent
    panel_opposed: int | None
    aligned_onset_direction: str | None = None  # reserved for Plan 2; always None in Plan 1

@dataclass(frozen=True)
class EmissionDecision:
    emit: bool
    final_tier: str                    # tier the signal would carry
    net: float
    gates: dict[str, str]              # gate id -> "PASS"|"FAIL"|"SKIPPED_NO_PLAN"
    components: dict[str, float]       # component id -> value (reserved rows present at 0.0)
    primary_reason: str | None         # first failure code or SCORE_BELOW_FLOOR; None when emit
    mode: str                          # stamped by caller
    def to_json(self) -> dict: ...     # plain-serializable
```

Also define `@dataclass(frozen=True) class EmissionParams` holding every §1.3/§1.4 number as a defaulted field: `w_dim=1.0`, `brief_support_main=2.0`, `conv_mult` mapping, `brief_support_flipped=1.5`, `brief_support_alt=0.5`, `brief_ambiguous=-1.0`, `brief_oppose=-3.0`, `declared_conf` mapping, `veto_base=-1.5`, `veto_corrob_mult={0:0.33,1:1.0,2:2.0}`, `rr_soft=-0.5`, `rr_bad=-1.5`, `rr_soft_threshold=0.6`, `rr_ok_threshold=1.0`, `floor=2.5`, `tier_medium=4.0`, `tier_high=6.5`, `clamp_low_max_aligned=1`, `clamp_medium_max_aligned=3`, `b1_min_opposed=3`, `b1_max_aligned=1`.

`decide_emission` is pure AND total: no imports from orchestrator/main/config, no I/O, no datetime, and it must never raise for any combination of None/empty inputs (every Optional degrades to the specified 0.0/SKIPPED/fallback — the adapter and the module are both total functions; a crash here would drop a signal that would otherwise emit, violating shadow inertness). The E1 panel-None fallback, E3 first-match ordering (incl. parsed-brief-None → 0.0), B1 panel-None impossibility, P2 zero-denominator SKIP, and SKIPPED semantics are all as §1.2/§1.3 — copy the tables into the module docstring.

### A.2 NEW FILE `tests/signals/test_emission_decision.py`
Table-driven over §1.7's four vectors (exact expected nets/reasons/tiers as printed) plus: each hard gate in isolation (both sides LONG/SHORT for H2/H4); E3 first-match ordering (FLIPPED beats unactivated-alt beats oppose); clamp caps (net 8.0 with aligned 1 → LOW; aligned 3 → MEDIUM); P1 multiplier at opposed 0/1/2; floats: no NaN for any None-heavy input; reserved rows present at 0.0. Local helpers only (house style — no conftest changes).

### A.3 `src/booksmart/products/base.py` — add `emission_entry_distance_pts: float = 9999.0` to `ProductSpec` (base.py:521-549 region); set `10.0` in the GC product module (find the GC `ProductSpec(...)` construction; ES/NQ untouched → inherit 9999.0). STOP-ON-GAP if ProductSpec construction sites don't accept a new defaulted field cleanly.

### A.4 Commit A gate
```bash
PYTHONPATH=src python -m pytest tests/signals/test_emission_decision.py -q          # fully green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_a.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_a.txt                        # MUST print nothing
grep -n "import booksmart.ai" src/booksmart/signals/emission.py                     # MUST print nothing (purity)
```
**STOP-IF (Commit A):** any §1.7 vector needs a value changed to pass — that is a design contradiction, report it; do not adjust the table.

---

## COMMIT B — thread the panel + shadow wiring + persistence

**Message:** `signals: emission decision in shadow mode (panel threading, decision_json, divergence log)`

### B.1 Thread `FusionPanel` into `generate_signal` (single-snapshot topology per §0)

**Current code (verbatim) — the three anchor sites.** The ONE snapshot construction (attach `fusion_panel=fusion` here; the `fusion` local exists in this scope):

```python
        return SpecialistBiasCycleBuild(
            snapshot=SpecialistBiasSnapshot(
                cycle_id=cycle_id,
                panel_id=panel.panel_id,
                source_killzone=source_killzone,
                generated_at=datetime.now(timezone.utc),
                panel_block=panel_block,
                brief_text=shadow_brief_text,
                parsed_brief=shadow_parsed,
            ),
```

The prod call site (main.py — add `fusion_panel=snapshot.fusion_panel`):

```python
                signal = await orchestrator.generate_signal(
                    active_instrument,
                    specialist_panel=_panel_block_with_age(snapshot, now),
                    macro_brief_override=(snapshot.brief_text, snapshot.parsed_brief),
                    ctx_override=live_ctx,
                )
```

The two shadow-cycle call sites (orchestrator.py, inside `generate_specialist_shadow_cycle` — pass the cycle's `fusion` local through the new `_run_paired_shadow_signal` param at BOTH; first the control stream):

```python
                _, control_ok = await self._run_paired_shadow_signal(
                    instrument,
                    cycle_id=cycle_id,
                    panel_id=panel.panel_id,
                    stream="control",
                    macro_brief_override=control_brief,
                    specialist_panel="",
                    ctx_override=dict(ctx),
                )
```

then the specialist stream:

```python
                _, specialist_ok = await self._run_paired_shadow_signal(
                    instrument,
                    cycle_id=cycle_id,
                    panel_id=panel.panel_id,
                    stream="specialist",
                    macro_brief_override=(shadow_brief_text, shadow_parsed),
```
- Add field `fusion_panel: "FusionPanel | None" = None` to `SpecialistBiasSnapshot` (orchestrator.py:239-246); attach `fusion_panel=fusion` at the ONE construction site, orchestrator.py:1887 (`_build_specialist_bias_cycle`, fusion local in scope).
- Add kwarg `fusion_panel: "FusionPanel | None" = None` to `generate_signal` (orchestrator.py:1069).
- Prod path: `main.py:4417` passes `fusion_panel=snapshot.fusion_panel` (snapshot from `get_live_specialist_bias()` at main.py:4382).
- Shadow-cycle path (NO snapshot exists): add param `fusion_panel: "FusionPanel | None" = None` to `_run_paired_shadow_signal` (orchestrator.py:2226) which forwards it to its `generate_signal` call (:2267); pass the cycle's `fusion` local at BOTH call sites inside `generate_specialist_shadow_cycle` (orchestrator.py:2157 and :2179). Prod vs shadow streams never share a panel object.
- `main.py:418` (`_shadow_loop_once` — test-only, no panel in scope): leave untouched; the kwarg defaults to None.

### B.2 Adapter + decision at the choke point (orchestrator.py ~L1311)

**Current code (verbatim) — the exact region every B.2/D.2 instruction anchors to.** Parse + clamp (the `declared_confidence` stamp goes immediately AFTER this block):

```python
            # 4. Parse
            signal = self._parse_signal_response(response_text, ctx)

            # 4-clamp. Front-run placement: pull any target sitting at/beyond a
            # Tier-A/B block to its placement price (spec 1.4). LONG/SHORT with
            # parsed targets only; never raises.
            if signal.get("signal_type") in ("LONG", "SHORT") and signal.get("targets"):
                self._clamp_targets_to_blocks(signal, ctx)
```

The veto block (D.2 guards the `signal["confidence"] = downgraded_confidence` line with `mode != "enforce"`; the `veto_downgrade_reason` assignment above it is untouched — P1 needs it):

```python
            sig_type = signal.get("signal_type", "")
            veto_downgrade_reason: str | None = None
            if self._signal_veto_enabled and sig_type in ("LONG", "SHORT"):
                veto_result = await self._veto_signal(
                    response_text, sig_type, signal.get("confidence")
                )
                if veto_result is not None:
                    original_confidence = str(signal.get("confidence") or "LOW").upper()
                    downgraded_confidence = _VETO_DOWNGRADE.get(
                        original_confidence, "LOW"
                    )
                    signal["confidence"] = downgraded_confidence
                    veto_downgrade_reason = veto_result
```

The NO_SIGNAL early-return and the store boundary (THE CHOKE POINT is between `return None` and `# 5. Store` — build EmissionInputs and call `decide_emission` exactly there):

```python
            if signal.get("signal_type") == "NO_SIGNAL":
                logger.info("AI analysis: NO SIGNAL for %s", instrument)
                await self._record_attempt_safely(
                    instrument=instrument,
                    outcome=signal_attempts.OUTCOME_NO_SIGNAL,
                    ctx=ctx,
                    signal=signal,
                    macro_result=macro_result,
                    micro_provider=response_provider,
                    micro_model=response_model,
                    latency_ms=_elapsed_ms(start_perf),
                    trigger=signal_trigger,
                    bias_status=bias_status,
                )
                return None

            # 5. Store
```

The duplicate-suppression entry (enforce mode must set `signal["confidence"] = decision.final_tier` BEFORE this line executes):

```python
            emitted_at = datetime.now(timezone.utc)
            if self._should_suppress_directional_signal(signal, emitted_at):
```

- Immediately after the parse/target-clamp block (after :1257, BEFORE the veto block at :1266) stamp `signal["declared_confidence"] = signal["confidence"]` — the pre-veto tier E4 reads (§1.3).
- Build `EmissionInputs` from locals (§0 choke-point list): `targets=[t["price"] for t in signal["targets"]]`; `flipped_to_bias = bias_status.new_bias if bias_status.status == "FLIPPED" else None`; every `parsed_brief.*` read None-guarded (`parsed_brief` may be None — §0; None → brief fields None/[], E3 → 0.0); `live_price = current_price_from_context(ctx)`; product numbers via `registry.get_active_product()`.
- Mode = `self._emission_mode` (constructor-threaded, §1.5); `"legacy"` → skip entirely (zero new calls). Compute `decision = decide_emission(...)`; stamp `decision.mode`. The adapter itself must be total (wrap extraction defensively): a crash converting inputs would drop an otherwise-emitted signal via the outer try at :1439 → PIPELINE_ERROR, violating shadow inertness.

### B.3 Shadow behavior (this commit ships shadow-only; enforce branch is Commit D)
- Stamp `signal["emission_decision"] = decision.to_json()` (rides into payload JSONB via `save_signal` — no schema change needed on signals).
- WARNING log `EMISSION-DIVERGENCE instrument=%s would_block=%s primary=%s tier=%s declared=%s net=%.2f` when `not decision.emit or decision.final_tier != signal["confidence"]`.

### B.4 `decision_json` on attempts
- Add nullable `decision_json: Text` column to `SignalAttemptModel` AND `StagingSignalAttemptModel` (booksmart_data_models.py:98-132/135 region). Tests' `bd_session` create_all picks it up automatically.
- Extend `record_attempt` (attempts.py:122) with `decision_json: str | None = None` passthrough; thread through `_record_attempt_safely` (orchestrator.py:1456). Populate on the EMITTED attempt (L1418-1431 region) and the suppressed-duplicate attempt (L1351-1364) with `json.dumps(decision.to_json())` when a decision was computed.
- OPERATOR-TODO entry (see B.6): prod ALTER TABLE statements for both attempts tables (prod is DARK; additive nullable column; runs at next bring-up).

### B.5 Tests `tests/signals/test_emission_wiring.py`
House pattern of `tests/ai/test_signal_veto.py:23-64` (real `AIOrchestrator` + `_RecordingProvider` returning a canned directional signal text): (1) shadow mode: signal emits unchanged, payload carries `emission_decision`, divergence WARNING fires on a would-block fixture (caplog); (2) legacy mode: no `emission_decision` key, no log; (3) snapshot threading: panel object arrives inside `generate_signal` (assert via decision components E1 ≠ fallback path); (4) attempts row carries `decision_json` (bd_session).

### B.6 `tasks/OPERATOR-TODO.md` — append dated §: prod ALTERs (`ALTER TABLE booksmart_data.signal_attempts ADD COLUMN decision_json text;` + staging analogue), note ES/NQ `emission_entry_distance_pts` placeholder, note flag default shadow. **Takes effect at next process launch — relaunch is operator-only.**

### B.7 Commit B gate
```bash
PYTHONPATH=src python -m pytest tests/signals/ tests/ai/ -q                          # fully green for new files; zero net-new elsewhere
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_b.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_b.txt                        # MUST print nothing
grep -c "fusion_panel=" src/booksmart/main.py                                        # MUST print exactly 1 (the :4417 site only)
grep -n "declared_confidence" src/booksmart/ai/orchestrator.py | head -3             # stamp present before the veto block
```
**STOP-IF (Commit B):** the orchestrator constructor seam (main.py:2157/2208/2294 region) doesn't exist as described; or FeaturesConfig extension breaks profile YAML loading for existing profiles; or the shadow-cycle `fusion` local is not in scope at orchestrator.py:2157/:2179.
**Known incoming drift (2026-07-15, authorized):** the frontend sprint (main-based branch, P11 ruff gate) appends `# noqa: F841` to the `shadow_orchestrator = AIOrchestrator(` line — the construction itself is PRESERVED (it is the `signal_shadow_enabled`-gated call site this commit wires). If that call site's anchor mismatches on that single trailing comment post-merge, re-match ignoring it; any other mismatch is STOP-ON-GAP as usual.

---

## COMMIT C — replay harness + operator checkpoint

**Message:** `scripts: emission-decision replay over historical signals/attempts`

### C.1 NEW FILE `scripts/replay_emission_decision.py`
Read-only over prod DB (psycopg or docker-exec psql CSV, either is fine; NO writes). For every historical `signals` row (payload has entry/stop/targets/confidence) + joinable attempts: run the PURE module with what's reconstructible and report per-row: gates H1/H4/P2 exactly; H2/H3 only when a live-price proxy exists (join nearest `minute_bars` close ≤ generated_at, ±90s tolerance; else mark `NO_PRICE_PROXY`); E1 via the panel-None fallback (historical rows have no per-direction dims — state this limitation in the report header); E3/E4 from payload/attempt columns. Output: `tasks/emission-replay-report.md` — summary table (would-block count by reason, tier distribution, tier vs 60m outcome where outcomes exist) + explicit rows for signals 232 and 233 (July 8) + the §1.7 expected verdicts alongside.
Limitations paragraph is MANDATORY: historical E1 is approximate; the authoritative calibration is the live shadow soak, not this replay.

### C.2 Commit C gate
```bash
python scripts/replay_emission_decision.py --dry-run     # prints row count + zero writes
test -f tasks/emission-replay-report.md && grep -c "232\|233" tasks/emission-replay-report.md   # >= 2
```
**STOP-IF (Commit C):** the report shows sig 232 or 233 would EMIT — that contradicts §1.7; report immediately, do not tune anything.

**OPERATOR CHECKPOINT (HARD STOP):** operator reads `tasks/emission-replay-report.md`, then either approves Commit D enforcement rollout or bounces the weights back to a PLANNING session. (Per the 2026-07-15 rollout ruling there is no live shadow-soak precondition — the replay report is the pre-flip evidence; any EMISSION-DIVERGENCE lines from dev/test runs are supplementary only.) The implementer never adjusts §1.3/§1.4 values.

---

## COMMIT D — enforce mode

**Message:** `signals: enforce mode for emission decision (code-owned tier, GATED outcome)`

### D.1 `src/booksmart/signals/attempts.py` — add `OUTCOME_GATED = "GATED"` beside the existing constants AND add it to `VALID_OUTCOMES` — `_validate_outcome` raises on unregistered outcomes BEFORE insert and `_record_attempt_safely` swallows the error, so omitting this silently drops every GATED row. Check `summarize()` (attempts.py:217/:233) — if its outcome histogram or any existing test asserts a fixed outcome set, extend the assertion.

**Current code (verbatim, attempts.py:36-46 and :81-87) — both blocks to extend:**

```python
OUTCOME_EMITTED = "EMITTED"
OUTCOME_NO_SIGNAL = "NO_SIGNAL"
OUTCOME_VETOED = "VETOED"
OUTCOME_PIPELINE_ERROR = "PIPELINE_ERROR"

VALID_OUTCOMES: tuple[str, ...] = (
    OUTCOME_EMITTED,
    OUTCOME_NO_SIGNAL,
    OUTCOME_VETOED,
    OUTCOME_PIPELINE_ERROR,
)
```

```python
def _validate_outcome(outcome: str) -> str:
    if outcome not in VALID_OUTCOMES:
        raise ValueError(
            f"Invalid signal-attempt outcome {outcome!r}; "
            f"expected one of {VALID_OUTCOMES}"
        )
    return outcome
```

### D.2 Enforce branch at the choke point (orchestrator.py, same site as B.2), exactly §1.5:
- veto mutation skip: guard the `signal["confidence"] = _VETO_DOWNGRADE[...]` line (~L1276) with `mode != "enforce"` (reason capture above it unchanged);
- BLOCK path: set `signal["failed_gate"] = decision.primary_reason`, then call `_record_attempt_safely` exactly as the existing NO_SIGNAL path does (verbatim NO_SIGNAL call block quoted in B.2 above) with `outcome=OUTCOME_GATED` and the B.4-threaded `decision_json=json.dumps(decision.to_json())`; one WARNING log; `return None`. (`signal["confidence"]` is un-mutated in enforce — the veto skip — so the recorded confidence is the declared tier.) It derives the columns from the signal dict — **current code (verbatim, `_record_attempt_safely`, orchestrator.py:1456-1483):**

```python
    async def _record_attempt_safely(
        self,
        *,
        instrument: str,
        outcome: str,
        ctx: dict | None,
        signal: dict | None,
        macro_result: BriefGenerationResult | None,
        micro_provider: str | None,
        micro_model: str | None,
        veto_reason: str | None = None,
        error_class: str | None = None,
        latency_ms: int | None = None,
        trigger: str | None = None,
        bias_status: BiasStatus | None = None,
        suppressed_duplicate: bool | None = None,
    ) -> None:
        """Best-effort persistence of an attempt row. Never raises."""
        try:
            signal = signal or {}
            attempt_id = await self._repo.record_attempt(
                instrument=instrument,
                outcome=outcome,
                context=ctx,
                signal_id=signal.get("id"),
                signal_type=signal.get("signal_type"),
                confidence=signal.get("confidence"),
                failed_gate=signal.get("failed_gate"),
```

(B.4 adds the `decision_json: str | None = None` passthrough to this signature and to `record_attempt`.)
- EMIT path: `signal["confidence"] = decision.final_tier; signal["confidence_explicit"] = True` BEFORE L1350 duplicate-suppression.

### D.3 Tests extend `tests/signals/test_emission_wiring.py`: enforce+blocked → returns None, GATED attempt with `failed_gate` set, nothing in `_active_signals`, no event published; enforce+emitted → confidence == final_tier, explicit True, dedup ranks on new tier; enforce → veto no longer mutates confidence (recording provider forces a veto).

### D.4 Docs: append a short §"Emission decision (Plan 1)" to `docs/signal-generation-pipeline.html`'s markdown sibling if one exists, else a new `docs/emission-decision.md` (≤ 40 lines: tables §1.2–§1.4 verbatim + flag semantics). Update OPERATOR-TODO: enforcement flip = edit `config/profiles/gc*.yaml` `features.emission_decision: enforce` (operator-only; per the 2026-07-15 ruling this happens AT RELAUNCH, with Commit-C replay approval as the precondition — no live shadow soak first). Rollback = flip back to `shadow` (one YAML line; no code path removed).

### D.5 Commit D gate
```bash
PYTHONPATH=src python -m pytest tests/signals/test_emission_wiring.py tests/signals/test_emission_decision.py -q   # fully green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_d.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_d.txt                        # MUST print nothing
grep -rn "OUTCOME_GATED" src/booksmart/ | wc -l                                      # >= 2 (constant + use)
grep -rn "enforce" config/profiles/*.yaml                                            # MUST print nothing (no profile ships enforcing; flag default is shadow via code)
```
**STOP-IF (Commit D):** any profile ships with `enforce`; or the veto-mutation guard changes shadow/legacy behavior (test 3 in B.5 must still pass byte-identically).

---

## Gate (all commits)
Zero net-new test failures vs `tasks/baseline-tests.txt` after every commit (commands above). No commit touches: skills/, prompts, `_veto_signal` body, bridge, shadow-pipeline cadence, formatters (format_signal untouched — tier rides the existing confidence field).

## Deferrals honored
Transition detection, STALE_PRICE clock, FRESH_FLOW/TRANSITION_ALIGN/UOA_CONFIRM components, reward_check structuring, veto-prompt changes, mechanical directive — Plans 2–4. OIC removal untouched. ES/NQ H3 stays disarmed (placeholder Y) until their CDFs exist.

## Post-plan note
The two July 8 signals are the canonical regression vectors; if any future change makes either emit, that change is wrong by definition until a planning session says otherwise.
