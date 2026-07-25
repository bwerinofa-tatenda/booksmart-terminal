# Build sheet — Plan 3/4 (signal redesign): mechanical directive synthesizer + shadow-diff harness

**Status:** LOCKED (planned 2026-07-13, Fable max; evidence verified same day against branch `symbol-agnostic`)
**Revision:** 2026-07-14 — hardening pass (Fable max): the doctrine this sheet mechanizes is now QUOTED VERBATIM beside each mechanization (a simple-model implementer never opens the skill file to interpret); R7 resolution carries the literal `R7_RESOLUTION:` marker Plan 4's preflight greps for; all locked values unchanged. Review chain: Opus 4.8 max adversarial review (1 blocker, 3 majors — all fixed and verified), independent GPT-5.6-sol second review pending.
**Revision:** 2026-07-16 — `mech_shadow` amendment (Fable xhigh, operator ruling 2026-07-16): adds a fourth mode inverting the shadow roles — mech canonical, brain LLM demoted to a `cache=False` reference call feeding the B.3 diff. Touches §1.9, B.2, B.3, C.1, C.3, D.1, D.3, D.4, STOP-IF(D) + both header rulings. All §1 synthesizer tables/values UNCHANGED. Reviewed by Opus 4.8 max (different family) before lock.
**Revision:** 2026-07-17 — whole-plan-review operator rulings (F4/F5/F6 from `tasks/plan3-codex-findings.md`): R5 equidistant-wall tie ⇒ NO FIRE (R5_TIE_RESOLUTION below, code+test changed); §1.8 fixed evidence order BLESSED for v1 (|vote-weight| ordering queued as a planning amendment — see plan2-council-report planning item 4); `value_reject_active` CONST-False binding BLESSED for v1 (precondition note in §1.6). No other §1 values changed.
**Anchor protocol:** every "Doctrine (verbatim)" and "Current code (verbatim)" block below must match its source file byte-exactly. Line numbers are orientation only — LOCATE BY MATCHING THE QUOTED TEXT. If a quoted block is not found exactly once in the named file, STOP-ON-GAP: report the file + section, do not improvise.
**Planner:** Fable 5 (design authority — every table/value below is decided; do not redesign)
**Intended implementer:** Opus 4.8 xhigh. Execute literally, STOP-ON-GAP.
**Scope ruling (binding):** this sheet replaces the **BRAIN brief LLM call on the specialist-fused bias cycle** (`deepseek-v4-pro`, hourly) with pure code, diffed against the brain (diff direction per §1.9 mode) until the brain is retired; shared non-bias callers remain brain-only per §1.9/D.1. The 6 specialist LLM calls are **NOT touched** — (a) a controlled directive comparison requires a stable panel input; (b) the operator is deliberately undecided on mechanizing trajectory reads; their fate is a FUTURE planning decision taken on this sheet's shadow evidence. No prompt/skills edits. No cadence changes (the hourly clock stays; event-driven cadence is a later planning act on this sheet's evidence).
**Series:** Plan 3 of 4 per memory `signal-redesign-exploration`. REQUIRES Plan 2 Commit B merged (`DeltaTracker.get_regime_ladder` — used for prior-trend state; the detector loop may stay dark, only the accessor is needed). STOP-ON-GAP if absent.
**Rollout ruling (2026-07-15, operator) — SUPERSEDED 2026-07-16:** the 2026-07-15 ruling shipped this plan shadow at relaunch (brain canonical, mech diffed). The operator inverted it on 2026-07-16: **at relaunch `AI_BRIEF_MODE=mech_shadow`** — the mech directive is canonical from day one (it authors what the bias tracker, signal loop, and Telegram consume) and the brain LLM runs as the shadowed reference feeding the B.3 diff. Rationale: Plan 1's emission gates now bound the damage of any single bad directive; mech is deterministic/auditable where the LLM demonstrably was not (July 8); the diff evidence is symmetric, so it accumulates from day one either way. The Commit-C checkpoint (≥5 sessions of live diff + replay report) now gates the **brain-retirement flip** (`mech_shadow` → `mech`, ending the LLM spend), not mech cutover. Rollback at any point = `shadow` (brain resumes canonical; synthesizer keeps logging). Committed default stays `shadow` — `mech_shadow` is an operator deploy-time env edit, never a committed default.
**Test invocation (always):** `PYTHONPATH=src python -m pytest`; gate on zero NET-NEW failures vs `tasks/baseline-tests.txt`.

---

## 0. Established facts (verified 2026-07-13 — re-read cites before editing)

- The specialist→fusion→brain flow is the SOLE production bias path (ai/specialists/runtime.py:68-74). Live cycle `_build_specialist_bias_cycle` orchestrator.py:1723-1904: build_context :1744 → `generate_panel` :1751 (6 LLM specialists) → `fuse_panel` :1776-1781 → `render_panel_block` :1809 → **BRAIN** `generate_brief_result` :1815-1821 (def :1590; prompt `build_brief_prompt` prompt_builder.py:468-581; LLM `_generate_brief_text_with_fallback` orchestrator.py:705-733, provider/model `brief_provider="deepseek"`/`brief_model="deepseek-v4-pro"` config.py:219-220, effort `high` :236, temp 0.35 / max_tokens 8192) → `parse_brief_directive` :1681 → `validate_directive` :1838 (ai/specialists/fusion.py:551-596, one-repair-then-fail, checks ONLY dimensions_aligned vs `fusion.dimensions_for_bias(brain_bias)`) → `save_staging_market_brief` :1871-1882 → snapshot :1887. Shadow variant `generate_specialist_shadow_cycle` :1932-2224 (same stages, paired control/specialist signals via `_run_paired_shadow_signal` :2226).
- Brain cadence: hourly per product (main.py:271, job "hourly_market_brief" :2895, H_OPEN :2913-2923); staleness backstop `brief_refresh_safety_minutes=45` config.py:289.
- The brain authors: `regime, bias, conviction, primary_p, invalidation, alternatives, squeeze_watch` + 5 prose sections (PRIMARY HYPOTHESIS / ALTERNATIVE HYPOTHESES / KEY EVIDENCE / KEY LEVELS & TRIGGERS / ACTION WINDOW — market_macro.md:278-300). Only `dimensions_aligned` is code-validated today. The digest shown to humans = brief minus directive block (`compress_brief_to_digest` briefs/formatting.py:67-78, regex :12-15).
- Rule tables to mechanize live in `skills/gc/market_macro.md` (conviction table :112-121; 8 conflict rules :123-142; probability construction :331-345 + qualifier bands :347-350; directive schema :227-238 + consistency rules :241-248; Contract-2 grammar :257-274; alternatives :283-285/:306; squeeze_watch :250-255 (+180-min runtime TTL); invalidation construction :209-217; regime vocabulary :791-819). ES/NQ files identical structure, Contract sections shifted +5 lines.
- `FusionPanel` (ai/specialists/fusion.py:136-178): flow_vote (FlowVote: direction/vote/agreement∈{COHERENT,INTERNAL_DISAGREE,INCONCLUSIVE,WARMING,EMERGING}/quality incl. `EXHAUSTION(svi_absorbing)`), dim_votes over keys {liquidity→BOOK-LIQUIDITY, options→OPTIONS/GAMMA, large_trades→LARGE-PRINTS, volume_profile→VOLUME-PROFILE}, long/short_alignment_score, `dominant_side`∈{LONG,SHORT,TIE,NONE}, `dimensions_for_bias(bias)→int`. Dominant-side tally: `dimensions_aligned = floor(max(long_score, short_score))` (ai/specialists/fusion.py:386-399); co-located VP+book weight 1.5 (`fuse_shared_level` :293-319, grid default 2.0).
- `Finding` (ai/specialists/contract.py:123-145): `specialist_key, bias, state, trajectory, confidence, one_line, report, primary_level, primary_level_role, degraded, ...`. STATE enums (ai/specialists/contract.py:96-108): svi TRENDING_LONG/TRENDING_SHORT/DRIFT_LONG/DRIFT_SHORT/ABSORBING/CHOPPY/NEUTRAL; cumulative_delta TRENDING/DIVERGENT/UNREWARDED/BALANCED; liquidity CONTINUATION/ABSORPTION_WALL/BREAKOUT/TWO_SIDED; volume_profile CONTINUATION/REVERSAL/BALANCE; large_trades CONTINUATION/ABSORBED/CLIMAX/TWO_SIDED/NEUTRAL; options CONTINUATION/REVERSAL/BALANCE. `SpecialistPanel` ai/specialists/runtime.py:150-178 (`findings: dict[str, Finding]`, panel_id, cycle_id).
- Directive parser `parse_brief_directive` signals/bias_tracker.py:293-380: requires regime/bias/conviction/primary_p present else `malformed=True`; alternatives via `_ALT_LINE_RE` (`bias: … ; p: … ; activation: …`).
- Staging substrate: `StagingMarketBriefModel` booksmart_data_models.py:227-243 already stores `dimensions_aligned` (brain) vs `code_dimensions_aligned` (fusion) side-by-side + `directive_ok/directive_repaired`; findings/fusion rows :175-224 with cycle_id/panel_id lineage; writers repository.py:454-590/:771-806; GO/NO-GO digest `summarize_staging_specialist_findings` repository.py:809 + `monitoring/specialist_findings_digest.py`. NOT FOUND: any brief-vs-brief diff script (this sheet adds it).
- Calendar is the only exogenous feed in the brief prompt (`<calendar>` prompt_builder.py:1866-1893, ≤5 events: event_name/country/minutes_until/impact/forecast/previous/actual; no news_items injection).
- Ladder state accessor (Plan 2 Commit B): `DeltaTracker.get_regime_ladder(instrument)` → per-window {price_regime, vol_regime, returns_points, range_points, window_fill_pct} for 15m/30m/1h, independent of the dark prompt flags.
- Hard deferrals (never do): no specialist replacement, no cadence change, no changes to validate_directive/parse_brief_directive, no VALUE_REJECT emission unless the detector-active flag is present in ctx (grammar constraint market_macro.md:268), no per-brief token persistence work.

---

## 1. Locked design — the synthesizer (implementer makes ZERO decisions)

New pure module `src/booksmart/ai/mech_directive.py`:

```
synthesize_directive(inputs: SynthInputs, params: SynthParams, carry: SqueezeCarry | None) -> MechDirective
```

`MechDirective` carries every directive field + `rules_fired: list[str]` + `digest_text: str` + `directive_block: str` (the exact `<brief_directive>` text, emitted through ONE renderer so tests can round-trip it through `parse_brief_directive`).

**Doctrine — the exact block shape the renderer must emit, and its consistency rules (verbatim, skills/gc/market_macro.md:226-248):**

```
<brief_directive>
regime: <CONTINUATION_UP|CONTINUATION_DOWN|REVERSAL_TOP|REVERSAL_BOTTOM|BALANCE|COILING>
bias: <LONG|SHORT|NEUTRAL>
conviction: <STRONG|MODERATE|WEAK|WAIT>
primary_p: <0.00-1.00>
dimensions_aligned: <int 0-6, independent dimensions agreeing AFTER collapsing the flow duo>
invalidation: <ONE trigger in Contract-2 grammar — what kills the primary hypothesis>
squeeze_watch: <LONG|SHORT|NONE>
alternatives:
- bias: <LONG|SHORT|NEUTRAL> ; p: <0.00-1.00> ; activation: <ONE trigger in Contract-2 grammar>
- bias: <...> ; p: <...> ; activation: <...>
</brief_directive>
```

```
Rules (the block is parsed deterministically and stripped before the human digest, so the shape must be exact):
- `regime` / `bias` / `conviction` MUST be consistent with the PRIMARY HYPOTHESIS section.
- **BALANCE or COILING regime ⇒ `bias: NEUTRAL` and `conviction: WAIT` (or `WEAK`).**
- `CONTINUATION_UP` / `REVERSAL_BOTTOM` ⇒ `bias: LONG`; `CONTINUATION_DOWN` / `REVERSAL_TOP` ⇒ `bias: SHORT`.
- `primary_p` MUST equal the PRIMARY HYPOTHESIS probability.
- `alternatives` mirror the ALTERNATIVE HYPOTHESES (same probabilities, same order). Each `activation` trigger is the observable that would **promote that alternative** (i.e. flip the bias toward it).
- `invalidation` is the single observable that kills the primary hypothesis (it equals the strongest ALTERNATIVE's activation when that alternative is the inversion of the primary).
- Every trigger (invalidation + each activation) MUST be a single token from the Contract-2 grammar.
```

### 1.1 SynthInputs (distilled by an adapter in Commit B; the module never touches ctx directly)

From fusion: `dominant_side, long_dims, short_dims, flow_agreement, flow_direction, flow_quality`. From findings (per key, None when absent/degraded): `bias, state, primary_level, primary_level_role, one_line, confidence`. From ctx (KEYMAP-bound, §B.1): `price` (current_price_from_context), `vah, val, poc` (volume_profile state), `svi_pressure_price_divergence: bool`, `absorption_events` (side, price, role, age_seconds, outcome∈{HELD,BROKEN}; R1/R2 filter on outcome), `sweep_events` (age_seconds, price), `options_regime` (MOMENTUM|MEAN_REVERSION|None), `call_wall, put_wall`, `value_reject_active: bool`, `calendar_next` (name, minutes_until, impact). From ladder: `trend_1h, trend_30m` (price_regime labels), `vol_30m`. Constants: `tick_size, level_grid` (per product). Concepts are LOCKED; exact ctx key names are bound at B.1 preflight into a `KEYMAP` dict with STOP-ON-GAP for any concept lacking a source key.

### 1.2 Conflict rules R1–R8 (mechanizations of market_macro.md:123-142; each returns fired/not + note)

**Doctrine (verbatim, skills/gc/market_macro.md:123-142) — the R1–R8 table below is the locked mechanization of exactly this text; where a rule's prose is soft ("near price", "well outside"), the table's numeric predicate is the binding interpretation:**

```
## Conflict & WAIT Rules (CRB 0.4 — when PRIMARY = Balance/WAIT)

When **any** rule fires, the PRIMARY HYPOTHESIS is **Balance / WAIT** (regime BALANCE or COILING, bias NEUTRAL, conviction WAIT/WEAK):

1. **Flow vs absorption (highest priority).** Flow long (SVI TRENDING_LONG) AND `absorption_at_levels HELD` at a `role=="resistance"` near price → buyers absorbed at resistance. WAIT. (Mirror for shorts at support.)
2. **Flow vs book defense.** Flow long (SVI TRENDING_LONG) AND liquidity STACKING `at_key_level` with
   `role=="resistance"` above price. WAIT until it pulls or breaks — unless that stacked
   defense is being EATEN (sweeps/BROKEN printing into it while price holds gains): a
   consumed wall is squeeze fuel, not defense — evaluate archetype D. Suspended inside
   archetype D.
3. **Price–delta / pressure divergence.** Price makes a new extreme while Delta (`returns_points` vs `delta`) does not, OR SVI `pressure_price_divergence==True` / `flow_regime==ABSORBING`. WAIT / flag reversal risk.
4. **Internal flow disagreement.** SVI dir and Delta sign don't agree → flow vote 0; if nothing else carries it to ≥2, WAIT.
   Suspended inside archetype D — a squeeze runs without fresh initiative, so internal flow
   disagreement there is expected; D's preconditions replace this rule.
5. **Options fade regime.** `regime==MEAN_REVERSION` (GEX>0) AND flow points away from
   the nearer wall → downgrade one conviction tier (STRONG→MODERATE, MODERATE→WEAK);
   never force WAIT on this rule alone. Archetype D requires `regime==MOMENTUM` outright.
6. **Chop / no-trend.** SVI `flow_regime==CHOPPY` or liquidity `regime==RANGE` with low-score levels bracketing price, OR price rotating inside the value area [`value_area_low`, `value_area_high`] around the `poc` → balance. WAIT.
7. **Sweep into emptiness.** A `SweepEvent` with no corresponding liquidity removal and no large-print follow-through → trapped-trader fakeout risk. Require book confirmation before voting the break.
8. **Overextension from value.** Price has run well outside the value area into a low-volume single-print zone with no fresh value building (no new HVN, `poc` not migrating) → late/exhausted. WAIT / fade-to-value, don't chase.
```

(Deliberate mechanization deltas, decided at planning: R2 reads the liquidity finding's ABSORPTION_WALL state instead of raw STACKING dynamics — the specialist already classifies stacked defense; R6 drops the doctrine's liquidity-`RANGE` clause (the CHOPPY + inside-value predicates cover it with data the distiller carries); R7's "require book confirmation" is expressed as the WEAK-cap + CONTINUATION block per the R7_RESOLUTION below; the doctrine's blanket "any rule fires ⇒ WAIT" is qualified by that same resolution — R5 and R7 are modifiers, not WAIT-class, exactly as their own rule text specifies.)

Let `near = 3 * level_grid` (GC $6). `flow_long = flow_direction==LONG and flow_agreement==COHERENT`; mirror for short. `archetype_d = (carry is not None and carry.direction == flow_direction) and options_regime == "MOMENTUM"`.

Before evaluating any conflict rule, compute the reversal gate from the same inputs used by §1.3:

```
dir = dominant_side
REV = {svi ABSORBING, cumulative_delta DIVERGENT,
       large_trades ∈ {ABSORBED, CLIMAX}, liquidity ABSORPTION_WALL}
PT = trend_1h if trend_1h in {DRIFT_UP,TRENDING_UP,DRIFT_DOWN,TRENDING_DOWN} else trend_30m if trend_30m in {DRIFT_UP,TRENDING_UP,DRIFT_DOWN,TRENDING_DOWN} else None
PT_opposes_dir = (dir==LONG and PT in {DRIFT_DOWN,TRENDING_DOWN}) or (dir==SHORT and PT in {DRIFT_UP,TRENDING_UP})
reversal_candidate = (dir in {LONG,SHORT}) and (|REV| >= 1) and PT_opposes_dir
```

| id | fires when | outcome |
|---|---|---|
| R1 flow-vs-absorption (highest priority) | flow_long AND any absorption_event(HELD, role=="resistance", price within near ABOVE price, age ≤ 1800s); mirror short/support | WAIT-class |
| R2 flow-vs-book-defense | flow_long AND liquidity finding state==ABSORPTION_WALL with primary_level_role=="resistance" and primary_level > price within near — UNLESS eaten: any absorption_event(BROKEN) or sweep_event at that level (±level_grid) with age ≤ 900s. SUSPENDED when archetype_d. Mirror short | WAIT-class |
| R3 price-delta divergence | svi_pressure_price_divergence OR svi finding state==ABSORBING OR cumulative_delta finding state==DIVERGENT | WAIT-class + reversal-risk flag |
| R4 internal flow disagreement | flow_agreement==INTERNAL_DISAGREE AND dims_for(dominant_side) < 2. SUSPENDED when archetype_d | WAIT-class |
| R5 options fade | options_regime=="MEAN_REVERSION" AND (flow_direction==LONG and call_wall is not None and price < call_wall) is FALSE-side… precisely: flow points AWAY from the nearer wall — nearer wall = whichever of call_wall/put_wall is closer to price; fires when flow_direction==LONG and nearer wall is put_wall, or SHORT and nearer is call_wall | downgrade conviction ONE tier (never WAIT alone) |
| R6 chop / no-trend | svi finding state==CHOPPY OR (vah and val present AND val ≤ price ≤ vah AND abs(price − poc) ≤ 0.25*(vah−val)) | WAIT-class (BALANCE) |
| R7 sweep into emptiness | any sweep_event age ≤ 600s AND large_trades finding state ∈ {NEUTRAL, TWO_SIDED, ABSORBED, None} AND liquidity finding state==BREAKOUT | conviction cap WEAK + regime may not be CONTINUATION_* |
| R8 overextension from value | vah/val present AND (price > vah + (vah−val) OR price < val − (vah−val)) AND volume_profile finding state != CONTINUATION | WAIT-class (fade-risk flag) |

When `reversal_candidate` is True, R3 and R8 are **SUSPENDED**: still evaluate their raw conditions and, when either raw condition fires, record `"R3/R8 suspended (reversal candidate)"` in `rules_fired`, but do not let that hit contribute WAIT-class. R1, R2, R4, R5, R6, and R7 retain their table outcomes; the gate suspends nothing else. R6 needs no suspension because its inside-value precondition (`val ≤ price ≤ vah`) is incompatible with a reversal from overextension beyond value.

**R5_TIE_RESOLUTION: resolved (2026-07-17, operator) — exact equidistance ⇒ R5 does not fire.** When `abs(put_wall − price) == abs(call_wall − price)` exactly, there is no nearer wall: R5's premise (flow fighting the pin gradient toward the nearer wall) is undefined, so R5 fires for NEITHER direction. Supersedes the implementer-chosen call-nearer tie flagged as whole-plan finding F4.

**R7_RESOLUTION: resolved (2026-07-13, planner) — R7 is NOT WAIT-class.** R7's sole effect is the §1.4 conviction cap (WEAK) plus a `CONTINUATION_*` block; it never contributes a WAIT-class hit and is never suspended by `reversal_candidate` (a failed sweep into emptiness stays a WEAK-conviction caution even on a reversal candidate). The "any rule → Balance/WAIT" doctrine (market_macro.md:125) governs only the WAIT-class rules R1/R2/R3/R4/R6/R8; R5 (tier-downgrade) and R7 (WEAK-cap) are explicitly excluded. FIX 2 is complete — the R3/R8 suspension above plus this R7 clarification fully determine the gate.

An unsuspended WAIT-class hit ⇒ regime ∈ {BALANCE, COILING}, bias NEUTRAL, conviction WAIT (market_macro.md:125). Every fired or suspended rule id + its one-line note goes into `rules_fired`.

### 1.3 Regime selection (market_macro.md:791-819), evaluated only when NO unsuspended WAIT-class rule fired

**Doctrine (verbatim, skills/gc/market_macro.md:791-819) — the numbered selection cascade below is the locked mechanization of this vocabulary:**

```
## Regime Vocabulary (for hypothesis phrasing)

The PRIMARY HYPOTHESIS is **one of three CRB states**. Pick exactly one as the
backbone, and map the participant-intent label under it. Balance/Coiling is a
first-class choice, not a fallback.

- **CONTINUATION (Part 1, trend)** — initiative flow keeps arriving one side and
  the book yields. SVI TRENDING_*, persistence_lag1 > ~0.15, no divergence;
  delta expanding with price, CVD at
  new highs; resistance/support breaking and not reclaimed; price **accepted**
  beyond the value-area edge with POC migrating. Intent: **distributing** (into
  the break). Directive regime: `CONTINUATION_UP` / `CONTINUATION_DOWN`.
- **REVERSAL (Part 2, mean reversion)** — control transfers from initiative
  aggressors to passive responsive size, visible in flow before price.
  `absorption_at_levels HELD` at a defended level, SVI ABSORBING /
  `pressure_price_divergence`, delta–price divergence, failed sweep
  (spring/upthrust), climax print with no follow-through, price **rejected** at
  the value-area edge / a naked prior-day level and rotating back to POC.
  Intent: **defending / accumulating / trapping / exhausting**. Directive
  regime: `REVERSAL_TOP` / `REVERSAL_BOTTOM`.
- **BALANCE / COILING (Part 3, wait)** — two-sided rotational auction with no
  resolution (Balance), or balance narrowing toward a breakout (Coiling). SVI
  CHOPPY/NEUTRAL (Balance) or edging to DRIFT_* (Coiling);
  delta flat / oscillating; VOLUME_DELTA absorption at BOTH edges; liquidity
  RANGE (Balance) or BREAKOUT_IMMINENT/TRANSITIONAL (Coiling), two-sided
  stacking; price rotating inside [VAL, VAH] around the POC. **Action: WAIT —
  fade extremes back toward the POC only; no breakout trade until acceptance
  outside the bracket.** Directive regime: `BALANCE` / `COILING`, bias NEUTRAL,
  conviction WAIT/WEAK.
```

`dir`, `REV`, `PT`, `PT_opposes_dir`, and `reversal_candidate` are computed before R1–R8 exactly as §1.2 specifies. TIE/NONE takes the BALANCE path. `REV` counts findings whose state matches; `PT` is `trend_1h` if ∈ {DRIFT_UP,TRENDING_UP,DRIFT_DOWN,TRENDING_DOWN}, else `trend_30m` under the same filter, else None.

1. `reversal_candidate` is exactly this step's precondition: **REVERSAL_TOP** iff dir==SHORT AND PT ∈ {DRIFT_UP, TRENDING_UP} AND |REV| ≥ 1; **REVERSAL_BOTTOM** mirror (dir==LONG, PT down, |REV| ≥ 1). Therefore a candidate selects REVERSAL unless another unsuspended WAIT-class rule fired; raw R3/R8 hits alone cannot preempt it.
2. else **CONTINUATION_UP** iff dir==LONG AND flow_agreement==COHERENT AND svi finding state ∈ {TRENDING_LONG, DRIFT_LONG} AND R3 not fired. **CONTINUATION_DOWN** mirror.
3. else **COILING** iff vol_30m=="QUIET" AND (vah/val present AND val ≤ price ≤ vah) AND svi finding state ∈ {NEUTRAL, DRIFT_LONG, DRIFT_SHORT}.
4. else **BALANCE**.

COILING and BALANCE both yield NEUTRAL/WAIT/N=0, so their TIE/NONE routing is cosmetic.

Consistency (market_macro.md:242-247) is then structural: CONTINUATION_UP/REVERSAL_BOTTOM ⇒ bias LONG; CONTINUATION_DOWN/REVERSAL_TOP ⇒ bias SHORT; BALANCE/COILING ⇒ bias NEUTRAL + conviction WAIT (or WEAK when N==1 lean exists — use WAIT always in v1 for determinism).

### 1.4 Conviction (market_macro.md:112-121) then R5/R7 modifiers

**Doctrine (verbatim, skills/gc/market_macro.md:112-121):**

```
**Step 3 — conviction tiers** (N = independent dimensions agreeing after Step 1):

| Tier | Rule | Brief conviction | directive `conviction` |
|---|---|---|---|
| **STRONG** | ≥3 independent dims agree AND absorption-at-level not contradicting | high conviction | `STRONG` |
| **MODERATE** | exactly 2 dims agree, no active conflict | lean / working bias | `MODERATE` |
| **WEAK** | 1 dim only (e.g. flow alone) | watching, unconfirmed | `WEAK` |
| **WAIT / BALANCE** | any conflict rule fires, or net vote ≈ 0 | balanced / two-sided, stand aside | `WAIT` |

`dimensions_aligned` in the directive = N (this count, AFTER collapsing the flow duo, 0–6).
```

`N = fusion.dimensions_for_bias(bias)` (0 for NEUTRAL). STRONG: N≥3 AND R1 not fired; MODERATE: N==2 AND no unsuspended WAIT-class rule fired; WEAK: N==1; WAIT: an unsuspended WAIT-class rule fired or N==0. Then: R5 fired → one-tier downgrade (STRONG→MODERATE→WEAK; WAIT unchanged); R7 fired → cap at WEAK. `dimensions_aligned = N` by construction (no repair loop possible — the synthesizer cannot disagree with fusion; validate_directive becomes an identity check in mech mode).

### 1.5 primary_p + alternatives (replaces the LLM condition-scoring theater of :331-345 with its calibration bands :347-350 — the bands are the contract, the "condition listing" was pseudo-mechanical)

**Doctrine (verbatim, skills/gc/market_macro.md:331-350) — the code block below this quote replaces steps 1–4 with a direct derivation; steps 5–8 and the qualifier bands are preserved exactly:**

```
## Probability Construction

Probability assignment is mechanical, not vibes-based:

1. List 3-5 conditions that would have to be true for PRIMARY.
2. List 2-3 conditions for each alternative.
3. Score each condition's current observability:
   - 1.0 = clearly true
   - 0.5 = partial / noisy
   - 0.0 = absent
4. Each hypothesis raw score = sum / count of its conditions.
5. Normalise so PRIMARY + ALTERNATIVES ≤ 0.95. Residual is "unknown / regime change".
6. Round each to nearest 0.05.
7. The lowest-scoring scenario must be at least 0.05 (markets surprise).
8. `primary_p` in the directive MUST equal the PRIMARY probability, and the directive's alternative `p` values MUST equal the ALTERNATIVE probabilities.

Confidence qualifier mapping (PRIMARY is the qualifier's anchor; it also drives the directive `conviction` via the tier table):
- HIGH:   PRIMARY >= 0.65 AND ≥3 independent dimensions agree AND blind-spot is minor (data fresh, coverage complete) → conviction STRONG.
- MEDIUM: PRIMARY 0.45-0.65 OR exactly 2 dimensions agree OR blind-spot is structural (options absent, SVI warming, SVI freshness="stale") → conviction MODERATE.
  <!-- Amended 2026-07-25: was `bucket_duration_seconds > 600`. The code-owned volume-clock
       ceiling moved to 1800s and gained an update-age arm, so this sheet must NOT restate a
       number — `freshness` is the single authority. `mech_directive.py` cites this sheet as its
       spec source, so a stale threshold here becomes a stale threshold there. -->

- LOW:    PRIMARY < 0.45 OR a conflict rule fired (Balance/WAIT) OR critical data missing / stale → conviction WEAK or WAIT.
```

```
base_p: STRONG 0.65, MODERATE 0.55, WEAK 0.40, WAIT 0.30
+0.05 if flow_agreement == COHERENT; +0.05 if N >= 4; −0.05 if R5 or R7 fired
clamp [0.30, 0.75]; round to nearest 0.05  → primary_p
```

Exactly 2 alternatives. **Alt1 = the trap/inversion of primary** (market_macro.md:284): primary bias LONG → alt1 bias SHORT (and vice versa); primary NEUTRAL (BALANCE/COILING) → alt1 = breakout in dominant lean direction (dominant_side if not TIE/NONE, else LONG). **Alt2**: directional primary → alt2 bias NEUTRAL (back-to-balance); NEUTRAL primary → alt2 = breakout opposite to alt1. p allocation: `rem = 0.95 − primary_p`; `alt1_p = round05(rem * 0.6)`, `alt2_p = rem − alt1_p`. For all reachable `primary_p`, the two-alt split already satisfies sum ≤ 0.95 and each ≥ 0.05; no transfer needed (:306, :344).

### 1.6 Invalidation + activations (Contract-2 tokens only; every @price rounded to tick; VALUE_* only with value_reject_active for VALUE_REJECT — never emitted otherwise)

**BLESSED BINDING (operator, 2026-07-17, whole-plan finding F6):** `value_reject_active` is bound `CONST False` in the B.1 KEYMAP — the detector-active fact is orchestrator-owned (`_value_reject_detector_active`), not a ctx key, and the locked distiller signature cannot reach it. This is inert in v1: NO row of this section's selection tables ever chooses a `VALUE_REJECT` token (invalidations/activations draw only on ABSORPTION_*, PRICE_CLOSE, DELTA_FLIP, SVI_REGIME, VALUE_ACCEPT), and the never-emit invariant is test-pinned. **PRECONDITION:** any future planning session that adds `VALUE_REJECT` to these selection tables MUST simultaneously replace the CONST-False binding with the real orchestrator flag — do not ship one without the other.

**Doctrine (verbatim, skills/gc/market_macro.md:209-216) — the invalidation-construction principles the selection table implements:**

```
## Invalidation Triggers (CRB 0.5 — a read is never final)

A read is revised as new events arrive. Each ALTERNATIVE's "Invalidates primary if" line — and the directive's `invalidation` / each `activation` — must be ONE of these event-driven triggers, expressed in the Contract-2 grammar so the runtime can evaluate it:
- **HELD → BROKEN flip** (the #1 kill switch for a defense/reversal read): a level premised on `absorption_at_levels HELD` later registers BROKEN with follow-through → `ABSORPTION_BROKEN@<price>[#role]` (often paired with `SWEEP:IMPACT@<price>` / `SWEEP:RATIO@<price>`). Mirror: a continuation read dies when the broken level re-holds → `ABSORPTION_HELD@<price>[#role]`.
- **SVI regime change:** `SVI_REGIME:<...>` (TRENDING_→ABSORBING/CHOPPY cancels a flow read), `SVI_DIVERGENCE`, or `SVI_PERSISTENCE:LT<x>` (flow stops self-reinforcing).
- **Liquidity pull:** `PULLING@<price>[#role]` at the level the lean rested on cancels it; `STACKING@<price>[#role]` reinforces.
- **Large-print fade:** absence of follow-through; an opposite-side `LARGE_TRADE:<BUY|SELL>` into the entry level.
- **Value-acceptance flip** (the balance→continuation / continuation-failure handoff): a balance/reversal read premised on the value-area edge holding is cancelled when price **accepts** outside the VA (fresh prints build a new HVN, `poc` migrates that way) → `VALUE_ACCEPT:<ABOVE|BELOW>@<VAH|VAL>` (or `PRICE_CLOSE:<ABOVE|BELOW>@<price>`); conversely a continuation read dies on rejection back inside the VA.
```

**Doctrine (verbatim, skills/gc/market_macro.md:259-274) — the COMPLETE Contract-2 token grammar; the synthesizer may emit ONLY tokens from this list, in exactly these shapes:**

```
Every trigger in the directive is ONE token of the form `TYPE[:VALUE][@PRICE][#ROLE]`. Use **only** these TYPEs. Current price is reconstructed from the nearest heatmap key level (tick size 0.10, exactly as the prompt builder does); `@price` matches within **5 ticks ($0.50)**.

- `SVI_REGIME:<TRENDING_LONG|TRENDING_SHORT|ABSORBING|CHOPPY|DRIFT_LONG|DRIFT_SHORT|NEUTRAL>` — `ctx['svi']['flow_regime']` equals VALUE.
- `SVI_PERSISTENCE:<LT|GT><x>` — e.g. `SVI_PERSISTENCE:LT0.10` → `ctx['svi']['persistence_lag1']` below/above x.
- `SVI_DIVERGENCE` — `ctx['svi']['pressure_price_divergence']` is true.
- `DELTA_FLIP:<LONG|SHORT>` — majority of `ctx['delta']['timeframes'][*]['delta']` turn that sign.
- `ABSORPTION_BROKEN@<price>[#role]` — an entry in `ctx['absorption_at_levels']` with outcome BROKEN within ~5 ticks of price (role optional: support/resistance).
- `ABSORPTION_HELD@<price>[#role]` — `ctx['absorption_at_levels']` outcome HELD near price.
- `SWEEP:<IMPACT|RATIO>@<price>` — `ctx['absorption_sweeps']` with that detection_method near price.
- `VALUE_ACCEPT:<ABOVE|BELOW>@<VAH|VAL|price>` — reconstructed price accepted beyond the `ctx['volume_profile']` value-area edge.
- `VALUE_REJECT:<ABOVE|BELOW>@<VAH|VAL>` — a fresh `VALUE_REJECT_CONFIRMED` level-reaction terminal at the value-area edge (`ABOVE`→VAH/resistance, `BELOW`→VAL/support) within the recency window; the value edge was tested and rejected back inside the VA. The `@VAH/@VAL` alias is documentary — matched on the confirmation's role, not on a numeric price. (Use for reversal-zone activations/invalidations that VALUE_ACCEPT is the mirror of.) AVAILABLE ONLY when the data carries `<detectors value_reject="ACTIVE"/>`; when that fact is absent the detector is not running and this terminal can NEVER fire — do not arm an activation or invalidation on it (choose a different Contract-2 trigger).
- `PRICE_CLOSE:<ABOVE|BELOW>@<price>` — reconstructed current price beyond price.
- `STACKING@<price>[#role]` / `PULLING@<price>[#role]` — `ctx['heatmap_dynamics']` active_stacking / active_pulling with `at_key_level` near price.
- `LARGE_TRADE:<BUY|SELL>` — a recent `ctx['large_trades']['recent_alerts']` entry on that side.
```

Priority-ordered selection per primary regime (first row whose inputs exist):

| primary | invalidation |
|---|---|
| CONTINUATION_UP | `ABSORPTION_BROKEN@{support}#support` where support = liquidity finding primary_level with role support below price; else `PRICE_CLOSE:BELOW@{val}`; else `DELTA_FLIP:SHORT` |
| CONTINUATION_DOWN | mirror (resistance / `PRICE_CLOSE:ABOVE@{vah}` / `DELTA_FLIP:LONG`) |
| REVERSAL_TOP | `PRICE_CLOSE:ABOVE@{lvl}` where lvl = max(liquidity, volume_profile finding primary_level above price); else `SVI_REGIME:TRENDING_LONG` |
| REVERSAL_BOTTOM | mirror (`PRICE_CLOSE:BELOW@{lvl}` / `SVI_REGIME:TRENDING_SHORT`) |
| BALANCE / COILING | `VALUE_ACCEPT:ABOVE@VAH` if dominant lean LONG or none; `VALUE_ACCEPT:BELOW@VAL` if lean SHORT |

Activations: **alt1 activation = the primary invalidation token** (consistency rule market_macro.md:246-247 satisfied by construction). alt2 activation: alt2 NEUTRAL → `SVI_REGIME:CHOPPY`; alt2 breakout LONG → `VALUE_ACCEPT:ABOVE@VAH` (fallback `PRICE_CLOSE:ABOVE@{vah or price+2*level_grid}`); breakout SHORT mirror with BELOW/VAL.

### 1.7 squeeze_watch (market_macro.md:250-255; incoming state owned by BiasStatusTracker, 180-min TTL as today)

**Doctrine (verbatim, skills/gc/market_macro.md:250-255):**

```
`squeeze_watch` — arm LONG when squeeze-up preconditions are at least partially in place
(prior down-trend + exhaustion or trap evidence); SHORT for the mirror; NONE otherwise.
An armed watch carries forward across refreshes until an invalidation fires or it is
superseded by the opposite direction — re-state it every refresh while the setup lives;
do NOT silently drop it to NONE inside a BALANCE re-assertion. The runtime also enforces
carry-forward with a 180-minute TTL.
```

The incoming `SqueezeCarry` is sourced from `orchestrator._current_squeeze_watch()` (orchestrator.py:1572-1588), which reads the standing `BiasStatusTracker` state. Arm LONG when PT ∈ {DRIFT_DOWN, TRENDING_DOWN} AND (large_trades state ∈ {ABSORBED, CLIMAX} OR svi state==ABSORBING); SHORT mirror. New arm supersedes opposite; else carry forward the incoming value unchanged (re-state it — an omitted squeeze_watch silently disarms, :362-363); NONE when nothing is armed. The synthesizer computes arm/supersede/NONE from that incoming value and emits `squeeze_watch`; `BiasStatusTracker` then ingests the directive and remains the sole owner of carry, 180-minute TTL, and disarm on a confirmed opposing bias flip (signals/bias_tracker.py:1010-1064).

### 1.8 Templated digest (five sections, pure format strings — no LLM in the specialist bias brief path after cutover)

- `## PRIMARY HYPOTHESIS` — use the exact sentence for the selected regime from this 6-entry template table, then append `Confidence: {STRONG→High|MODERATE→Medium|WEAK→Low|WAIT→Stand-aside} · Probability: {primary_p:.2f}`:

  | regime | exact sentence template |
  |---|---|
  | CONTINUATION_UP | `"Initiative buying continues to arrive and the book is yielding; expect continuation higher while {invalidation} does not fire."` |
  | CONTINUATION_DOWN | `"Initiative selling continues to arrive and the book is yielding; expect continuation lower while {invalidation} does not fire."` |
  | REVERSAL_TOP | `"Buying is exhausted against the prior uptrend and sellers have taken control; expect a reversal lower while {invalidation} does not fire."` |
  | REVERSAL_BOTTOM | `"Selling is exhausted against the prior downtrend and buyers have taken control; expect a reversal higher while {invalidation} does not fire."` |
  | BALANCE | `"Directional evidence is unresolved and price remains balanced; stand aside until {invalidation} fires."` |
  | COILING | `"Volatility is compressed inside value without directional control; stand aside until {invalidation} fires."` |

- `## ALTERNATIVE HYPOTHESES` — one line per alt: `"- {bias} — P: {p:.2f} — Activates on: {activation}"`.
- `## KEY EVIDENCE` — up to 5 bullets: `"- [{DIM-KEY}] {finding.one_line}"` from non-degraded findings, ordered flow first then dims by |vote weight|; plus one bullet per fired rule: `"- [CONFLICT {id}] {note}"`. **BLESSED DEVIATION (operator, 2026-07-17, whole-plan finding F5):** v1 ships the fixed `_EVIDENCE_ORDER` (svi, cumulative_delta, liquidity, options, large_trades, volume_profile) because §1.1's SynthInputs deliberately carries no fusion dim-vote weights — the |vote-weight| ordering is unimplementable as specced. Cosmetic surface only (digest bullet order + which finding drops when all 6 qualify); threading `dim_votes` weights through §1.1 is QUEUED as an additive planning amendment riding the same session as Plan 2's §1.4 item (plan2-council-report planning item 4).
- `## KEY LEVELS & TRIGGERS` — bullets for each finding primary_level (`"- {level:.1f} ({key}, {role})"`) + VAH/POC/VAL + call/put walls when present.
- `## ACTION WINDOW` — `"Next scheduled read in ~60 min."` + only when `calendar_next is not None` AND `calendar_next.minutes_until ≤ 60`: `"CAUTION: {name} ({impact}) in {minutes_until} min — expect volatility, stand down into the print."`.

The exact six sentences above and the section templates are module constants; the implementer authors no prose. No market data beyond SynthInputs-derived fields may appear.

### 1.9 Modes (env, global — brief generation is not per-product-flagged today)

`AIConfig.brief_mode: str = "shadow"` (env `AI_BRIEF_MODE`) ∈ {`"llm"`, `"shadow"`, `"mech_shadow"`, `"mech"`}, threaded to the bias-path specialist orchestrator constructed at main.py:2272 (currently named `specialist_shadow_orchestrator`) and to any isolated specialist shadow orchestrator that owns `generate_specialist_shadow_cycle`:
- **llm**: the cycle method does not build a `MechDirective`; `generate_brief_result` is called without `mech_override`, byte-identical to today.
- **shadow** (default at merge): the cycle method builds a `MechDirective` from the same fusion/panel/ctx/ladder and persists the diff row, but calls `generate_brief_result` without `mech_override`; the brain remains canonical and behavior is unchanged.
- **mech_shadow** (relaunch mode per the 2026-07-16 ruling): canonical behavior IDENTICAL to **mech** — the cycle method builds the `MechDirective`, passes it as `mech_override`, and every downstream consumer (bias tracker, signal loop, Telegram briefs, staging brief persistence, snapshot) receives the synthesizer's brief. Additionally, at that cycle method's single B.3 persistence site, the cycle makes ONE extra reference call: `generate_brief_result` with an argument list byte-identical to that method's canonical call **minus `mech_override`** (the live cycle includes `previous_daily`; the shadow cycle does not — mirror each method's own canonical call exactly; both pass `cache=False`). The `cache=False` contract (generate_brief_result docstring) keeps the reference result out of `_latest_canonical_brief` and away from the prod bias tracker — the brain runs purely as the shadowed reference.
  **BINDING RULE (canonical-leak guard — mandatory).** Bind the reference result to a FRESH local named `reference_result`. The canonical result local (`brief_result` in the live cycle, and `brief_result`/`shadow_brief_text`/`shadow_parsed` in both cycles) MUST NEVER be reassigned from the reference call — the object returned in `SpecialistBiasCycleBuild.brief_result` stays the mech-override result (mech `.content`, its `.fallback_alert`, provider `"mech"`, zero tokens), because `main.py`'s `_publish_market_brief_result` broadcasts that object's `.content` AND `.fallback_alert` to Telegram. Reusing the `brief_result` name for the reference call is the split-brain bug this rule forbids (brain prose/alert on the wire, mech directive in the tracker). Read ONLY `reference_result.parsed_brief` (→ B.3 `brain_regime/bias/conviction/primary_p` + `brain_malformed`) and `reference_result.content` (→ `brain_text`); touch nothing else on it.
  The reference call gets NO `validate_directive` and NO repair reprompt (a malformed reference directive is recorded via `brain_malformed`, not repaired — it is retirement evidence). **Failure isolation:** wrap ONLY the reference call + the `reference_result` field extraction in try/except; on any failure (exception or None result) log WARNING `MECH-SHADOW reference brain call failed` and set the local `brain_*` values to None. There is exactly ONE `save_staging_mech_directive` call for every mode (the sheet's "single B.3 persistence site"); in mech_shadow it runs AFTER that try/except with whatever `brain_*` locals resulted (all None on failure). No branch of the reference path may touch, reassign, or early-return from the canonical cycle. LLM cost = one brain call per cycle (same as shadow mode's happy path; strictly cheaper worst-case since no repair round-trip); latency saving arrives only at the `mech` flip.
- **mech**: the cycle method builds the `MechDirective` and passes it as `mech_override`; that explicit override skips the brain LLM, returns `digest_text + "\n\n" + directive_block`, and uses the normal parser. `validate_directive` remains a safe first-pass identity check because `N == fusion.dimensions_for_bias(bias)`. Everything downstream (bias tracker, signal loop, Telegram briefs) consumes it unchanged. No reference call, no B.3 `brain_*` population — the brain LLM is retired from the bias path.

**Safety invariant:** mech substitution activates ONLY through a non-None `mech_override`, and ONLY `_build_specialist_bias_cycle` and `generate_specialist_shadow_cycle` produce that override (in `mech` and `mech_shadow`). The `mech_shadow` reference call NEVER passes `mech_override` and NEVER passes `cache=True`. The raw-hourly `generate_market_brief` caller (main.py:2761-2782; call :2779), WebSocket caller (websocket/server.py:865), and cache-warm caller (orchestrator.py:780) remain brain-only regardless of the global flag.

### 1.10 Worked example — acceptance vector (encode in Commit A tests)

July 8 ~17:00Z panel state (from the dissection): findings — svi state DRIFT_LONG bias LONG + cumulative_delta bias LONG fuse to ONE coherent LONG flow vote; options bias LONG (put wall ratcheting); large_trades state ABSORBED bias LONG; volume_profile state REVERSAL; all other dimensions non-voting. Therefore `side_tally[+1] = flow(1.0) + options(1.0) + large_trades(1.0) = 3.0` and `N(LONG) = dimensions_aligned = floor(3.0) = 3`. Ladder `trend_1h = TRENDING_DOWN` (the day's selloff), `vol_30m = ELEVATED`; value inputs are present with `price = val − 1.2·(vah−val)`, so price is overextended BELOW value; there is no HELD absorption-at-resistance against longs (R1 does not fire), and no other unsuspended WAIT-class rule fires. `REV = {large_trades ABSORBED}` ≥ 1 and prior trend opposes LONG, so `reversal_candidate=True`. R8's raw condition fires because volume_profile is REVERSAL, but R8 is recorded as suspended by the reversal-candidate gate and contributes no WAIT-class outcome. Result: **REVERSAL_BOTTOM, bias LONG, conviction STRONG (N≥3), primary_p = 0.65+0.05(COHERENT)+0.05·[N≥4] = 0.70**, alt1 SHORT (inversion, activation = primary invalidation), alt2 NEUTRAL. The production brain's directive that hour kept the SHORT frame — sig 233 SHORT fired at 17:12 and stopped in 1.5s. The mech directive flips the book LONG an hour earlier than any human noticed. This vector is the point of the whole plan and regression-tests the §1.2 reversal-candidate gate.

---

## COMMIT A — pure synthesizer + tests

**Message:** `ai: mechanical directive synthesizer (pure, shadow-ready)`

### A.1 NEW FILE `src/booksmart/ai/mech_directive.py` — §1.1–§1.8 exactly. Pure and TOTAL (any None/missing input degrades per table; never raises). Single renderer `render_directive_block(d) -> str` producing the schema of market_macro.md:227-238.
### A.2 NEW FILE `tests/ai/test_mech_directive.py`:
- closed-loop: for a grid of ≥ 20 synthesized cases, `parse_brief_directive(render_directive_block(...))` yields `malformed=False`, bias/conviction/p round-trip exactly;
- consistency invariants on every case: regime↔bias mapping; p sum ≤ 0.95; each p ≥ 0.05; primary_p ∈ [0.30, 0.75] step 0.05; alt1 activation == invalidation token; exactly 2 alternatives; dimensions_aligned == N;
- each rule R1–R8: one firing and one non-firing vector (incl. R2 eaten-defense suspension under archetype_d, R5 nearer-wall logic both sides, R7 cap);
- reversal-candidate gate: one case where `reversal_candidate=True` and R8's raw condition holds yet R8 is recorded suspended and REVERSAL_BOTTOM results; one case where `reversal_candidate=True` but R1 fires → WAIT, proving the R3/R8 suspension does not override a genuine conflict;
- regime selection: all 6 regimes reachable + REVERSAL requires PT and |REV|≥1 + precedence (reversal checked before continuation);
- §1.10 July-8 vector verbatim, explicitly asserting `dimensions_aligned == N == 3` and `primary_p == 0.70`;
- squeeze arm/carry/supersede/NONE;
- VALUE_REJECT never emitted (grep-level test on renderer output across the grid).
### A.3 Commit A gate
```bash
PYTHONPATH=src python -m pytest tests/ai/test_mech_directive.py -q                   # fully green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_a3.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_a3.txt                       # MUST print nothing
grep -n "import booksmart.ai.orchestrator\|from booksmart.ai import orchestrator" src/booksmart/ai/mech_directive.py  # MUST print nothing
```
**STOP-IF (Commit A):** the July-8 vector cannot produce REVERSAL_BOTTOM without changing a §1 table — report, do not tune.

---

## COMMIT B — distiller + shadow wiring + persistence

**Message:** `ai: mech directive in shadow alongside the brain (staging_mech_directives)`

### B.1 Distiller `build_synth_inputs(ctx, fusion, panel, ladder, product) -> SynthInputs` (in mech_directive.py or a sibling `mech_inputs.py`): binds §1.1 concepts to verbatim ctx keys. PREFLIGHT (recorded as a `KEYMAP` constant with the verified key path per concept): volume_profile VAH/VAL/POC keys; svi divergence flag key; absorption/sweep event list keys (liquidity-owned payload, registry.py:250-267); hedging regime + wall keys; value_reject detector flag; calendar entry keys (prompt_builder.py:1866-1893 names). STOP-ON-GAP per concept ONLY if no key exists — a missing OPTIONAL concept (e.g. walls absent) is None, not a gap.
### B.2 Build in BOTH cycle variants, where fusion + panel + ctx + ladder coexist

Add the `brief_mode` `__init__` kwarg seam to `AIOrchestrator` (same pattern as `flow_emerging_enabled`) and thread it to the bias-path specialist orchestrator constructed at main.py:2272 (currently named `specialist_shadow_orchestrator`) and to any isolated specialist shadow orchestrator that owns `generate_specialist_shadow_cycle`. In `_build_specialist_bias_cycle` (fusion orchestrator.py:1776-1781; brief call :1815-1821) and `generate_specialist_shadow_cycle` (fusion :2017-2022; brief call :2060-2062), obtain the ladder with `self.context.delta_tracker.get_regime_ladder(instrument)`, then run `build_synth_inputs` + `synthesize_directive` in the cycle method before its `generate_brief_result` call.

**STOP-ON-GAP (await safety):** verify `get_regime_ladder` is sync at integration (Plan 2 defines it sync); if Plan 2 shipped it async, await it — an un-awaited coroutine subscripted in `build_synth_inputs` is the Plan-2-class bug.

Source the synthesizer's incoming `SqueezeCarry` from `_current_squeeze_watch()`; do not create any parallel orchestrator carry. The synthesizer emits `squeeze_watch` in the directive, and the existing bias tracker ingests that directive and remains the owner of carry, supersession, 180-minute TTL, and opposing-flip disarm.

Per cycle method, branch exactly:
- `brief_mode == "llm"`: do not build a `MechDirective`; call `generate_brief_result` without `mech_override`; persist no B.3 row.
- `brief_mode == "shadow"`: build the `MechDirective`, call `generate_brief_result` without `mech_override` so the brain stays canonical, then persist the B.3 diff row against that brain result.
- `brief_mode == "mech_shadow"`: build the `MechDirective`, pass it as `mech_override` to that method's canonical `generate_brief_result` call (canonical flow identical to `mech`), then before the single B.3 save make the §1.9 reference call (same args minus `mech_override`, `cache=False`) under §1.9's failure-isolation structure (try/except guards ONLY the reference call + `brain_*` extraction; the one `save_staging_mech_directive` call runs after it, taking NULL `brain_*` on failure) and persist the row with `brief_mode="mech_shadow"`. Reachable only after D.1 lands the `mech_override` kwarg — implemented in Commit D alongside `mech`.
- `brief_mode == "mech"`: build the `MechDirective`, pass it as `mech_override` to that method's `generate_brief_result` call, then persist the B.3 row with `brief_mode="mech"` (`brain_*` NULL by design — no reference call; the synthesizer keeps logging after retirement). The brain call is skipped only by the explicit override branch defined in D.1.

**Commit-B intermediate state (mech/mech_shadow are inert-but-safe until D).** The `mech_override` kwarg on `generate_brief_result` does not exist until D.1, so the two `mech*` branches above cannot be built at Commit B. At the Commit-B tree state, the branch logic wires `llm` and `shadow` exactly as specified and routes BOTH `mech` and `mech_shadow` to the `shadow` branch (build the MechDirective, persist the diff row `brief_mode="shadow"`, brain canonical, no override) — an inert, brain-canonical fallback, never an unhandled mode or a raise. `AIConfig.brief_mode` validates/accepts all four values from Commit B (so the env is forward-declarable), but a relaunch with `mech`/`mech_shadow` set only takes real effect once Commit D lands the override seam. B.4 therefore exercises only `llm`/`shadow` at Commit B; the `mech`/`mech_shadow` end-to-end tests live in D.3.
### B.3 New model `StagingMechDirectiveModel` → `staging_mech_directives` (booksmart_data_models.py, staging section): `id` PK, `created_at`, `cycle_id`, `panel_id`, `instrument`, `brief_mode` String (the EFFECTIVE mode this row was written under — `"shadow"` | `"mech_shadow"` | `"mech"`; disambiguates a `mech_shadow` reference-failure row [NULL `brain_*` = failure signal] from a `mech`-mode row [NULL `brain_*` = expected, brain retired], so C.1 can scope reference-health to rows that imply a brain read — REQUIRED, not nullable), `regime`, `bias`, `conviction`, `primary_p` Float, `dimensions_aligned` Int, `invalidation` Text, `squeeze_watch`, `alt1_bias/alt1_p/alt1_activation`, `alt2_bias/alt2_p/alt2_activation`, `rules_fired` Text(JSON), `digest_text` Text, `brain_regime/brain_bias/brain_conviction/brain_primary_p` (nullable; in `shadow` parsed from the canonical brain result same cycle, in `mech_shadow` from the §1.9 reference call, NULL on reference failure and always NULL in `mech`), `brain_malformed` Bool nullable (the reference/canonical brain directive's `parsed.malformed` — never repaired), `brain_text` Text nullable (`mech_shadow` ONLY: the reference call's full `result.content`, so divergent cycles can be reviewed with the brain's prose; NULL in `shadow` — the canonical brain brief is already persisted via save_staging_market_brief, do not duplicate it), `match_bias/match_regime/match_conviction` Bool nullable, `generated_at`. Writer in signals/repository.py (house pattern :771-806). OPERATOR-TODO: prod CREATE TABLE DDL.
### B.4 Tests `tests/ai/test_mech_directive_wiring.py` (recording-provider pattern of tests/ai/test_signal_veto.py:23-64): shadow mode → brain brief unchanged AND a staging_mech_directives row exists with match flags computed; llm mode → no row; distiller totality (empty ctx → SynthInputs of Nones, no raise).
### B.5 Commit B gate
```bash
PYTHONPATH=src python -m pytest tests/ai/ -q
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_b3.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_b3.txt                       # MUST print nothing
grep -n "AI_BRIEF_MODE" src/booksmart/config.py                                      # env documented, default shadow
```
**STOP-IF (Commit B):** any KEYMAP concept with no source key AND no None-degradation path; or shadow mode alters any byte of the brain brief or its persistence.

---

## COMMIT C — diff harness + operator checkpoint

**Message:** `monitoring: mech-vs-brain directive diff metrics + replay`

### C.1 `summarize_mech_directive_diff(since)` in signals/repository.py: over staging_mech_directives — cycles, bias match rate, regime match rate, conviction exact/±1-tier rates, mean |Δprimary_p|, WAIT-agreement (both WAIT / brain-only WAIT / mech-only WAIT counts — the safety-relevant cell), rule-fire histogram, plus reference-health rates computed over `brief_mode == "mech_shadow"` rows ONLY (a NULL `brain_regime` there is a reference-call failure; `brain_malformed` true is a brain that produced an ungrammatical directive — both are brain-retirement evidence, count them, don't hide them). Match-rate/Δp/WAIT-agreement cells compute over EVERY row with `brain_*` populated regardless of `brief_mode` — the mech-vs-brain comparison is the same cell whether the brain was canonical (`shadow` rows) or the reference (`mech_shadow` rows); post-relaunch the `mech_shadow` rows ARE the retirement-checkpoint evidence. `mech`-mode rows (brain retired, `brain_*` NULL by design) are excluded from both cell families but still feed the rule-fire histogram. Filter on the stored `brief_mode` column, never infer mode from NULL brain fields. Extend `monitoring/specialist_findings_digest.py` with a MECH DIRECTIVE section (same 24h cadence/thread).
### C.2 `scripts/replay_mech_directive.py` (read-only): reconstruct SynthInputs from historical staging findings/fusion rows where possible (panel fields persist; ctx-only concepts → None with a stated coverage %) and diff vs stored staging briefs; emit `tasks/mech-directive-replay-report.md` including the July-8 17:00Z cycle row if staging data exists for it, plus the limitation paragraph (ctx-only inputs absent historically → rules R1/R2/R6/R8 partially evaluable; the live shadow soak is authoritative).
**Replay scope (mandatory, per the 2026-07-16 inversion):** the `save_staging_market_brief` staging-brief store holds the BRAIN brief only in `brief_mode ∈ {llm, shadow}` history; once `mech_shadow` is live it holds the MECH brief, so diffing reconstructed-mech vs stored-staging-brief over mech_shadow-era rows is mech-vs-mech (spurious ~100% agreement — meaningless). The replay MUST restrict its brain comparison to brain-era staging rows (pre-relaunch, or rows the operator scopes as brain-authored); state this window in the report. The authoritative LIVE forward diff under mech_shadow is NOT this replay — it is `staging_mech_directives.brain_*`/`brain_text` (the reference brain) vs the same row's mech directive fields, summarized by C.1.
### C.3 Interpretation aids for the checkpoint (guidance, NOT auto-gates): bias match ≥ 85% on cycles where brain is non-WAIT; mech-only-WAIT rate ≤ 15%; brain-only-WAIT cycles individually reviewed (each is either a mech miss or a brain hallucination — the two July-8 failure classes; in `mech_shadow` review them against `brain_text`).
**OPERATOR CHECKPOINT (HARD STOP — reframed by the 2026-07-16 ruling):** ≥ 5 sessions of live `mech_shadow` diff + replay report reviewed. The decision is now the **brain-retirement flip** (`mech_shadow` → `mech`): approve retirement, hold `mech_shadow` longer, or bounce the §1 tables to a planning session (with rollback to `shadow` — brain resumes canonical — if mech itself is in question). Implementer never adjusts §1 tables.

### C.4 Commit C gate
```bash
python scripts/replay_mech_directive.py --dry-run                                    # row counts, zero writes
PYTHONPATH=src python -m pytest tests/ai/ -q; test -f tasks/mech-directive-replay-report.md
```

---

## COMMIT D — cutover path (ships default shadow)

**Message:** `ai: AI_BRIEF_MODE mech + mech_shadow — synthesizer canonical, brain skipped or demoted to diff reference`

### D.1 Explicit cycle-produced override; no global-mode branch in the shared entry point

Add kwarg `mech_override: "MechDirective | None" = None` to `generate_brief_result` (orchestrator.py:1590). When it is non-None, skip `_generate_brief_text_with_fallback`; construct content exactly as `mech_override.digest_text + "\n\n" + mech_override.directive_block`; parse via the normal `parse_brief_directive` path (NOT a bypass — the same parser proves the rendered block is grammatical, reusing the same None→malformed `ParsedBrief` fallback stanza); set `result.parsed_brief`, set `prompt_tokens=0`, `completion_tokens=0`, `cached_tokens=0`, and `total_tokens=0`; stamp provider/model `"mech"/"mech-directive-v1"`; leave `fallback_alert` unset (no fallback machinery ran). When `mech_override is None`, run the brain path exactly as today. Do not synthesize inside `generate_brief_result` and do not branch there on `self._brief_mode`: it receives only a rendered `specialist_panel: str` plus ctx and is shared by non-bias callers.

**Override-branch position (pinned 2026-07-16):** the override branch executes at the VERY TOP of the method's existing `try` block and RETURNS there — before the `if ctx is None` context build, the UOA summary read (`get_recent_events`), `_current_squeeze_watch()`, the cross-context `render()`, `build_brief_prompt`, and `_strip_analysis_block`. None of that work runs on the override path (the content is fully determined by `mech_override`; the reads are pure but wasted — in `mech` mode they would be pure latency every cycle forever). The early return also skips the `if cache:` stanza: per the §1.9 safety invariant both override-producing call sites pass `cache=False`, so the stanza would be a no-op — note this with a comment at the branch, not a runtime guard.

`_build_specialist_bias_cycle` and `generate_specialist_shadow_cycle` are the only producers of `mech_override`: in `brief_mode=="mech"` or `"mech_shadow"` they build and pass it (in `mech_shadow` the additional §1.9 reference call NEVER carries it); in `"shadow"` they build/persist it but omit the kwarg; in `"llm"` they do not build it. **Safety invariant:** mech substitution activates ONLY through this explicit override, so raw-hourly, WebSocket, cache-warm, and every other direct caller without an override remain brain-only regardless of `AI_BRIEF_MODE`.

### D.2 validate_directive call sites (:1838 and shadow analogue): leave the call in place in `mech` AND `mech_shadow` mode (both run the identical canonical path over the mech directive; the mech_shadow reference brain call is NOT validated per §1.9). It returns `ok=True` on the first pass by construction (`N == fusion.dimensions_for_bias(bias)`), so it is a safe tautological identity/logging check and no reprompt path is reachable. A mismatch is a synthesizer bug and is pinned by tests; do not change `validate_directive` internals.
### D.3 Tests: mech mode end-to-end — cycle produces a snapshot whose parsed_brief is the synthesizer's; bias tracker consumes it (evaluate() on a mech directive with alternatives + invalidation triggers); signal loop path unaffected structurally; raw-hourly/WebSocket/cache-warm calls without `mech_override` remain brain-only even when the global flag is mech; llm/shadow modes byte-identical to pre-D behavior; mech mode's B.3 row carries `brief_mode="mech"` with `brain_*` NULL (expected — excluded from C.1 reference-health and match cells). mech_shadow end-to-end (recording-provider pattern): (a) canonical snapshot's parsed_brief is the synthesizer's — byte-identical to the same cycle run in `mech`; **(a2) the RETURNED `SpecialistBiasCycleBuild.brief_result` (the object main.py broadcasts) carries the MECH content, provider `"mech"`, zero tokens, and the mech-path `.fallback_alert` — NOT the recording provider's scripted brain content/alert (this is the canonical-leak guard; it fails if an implementer rebinds `brief_result` to the reference call);** (b) exactly ONE staging_mech_directives row with `brief_mode="mech_shadow"` and `brain_*` populated from the recording provider's scripted brief, `brain_text` set, match flags computed; (c) exactly ONE LLM brain call per cycle (provider call count == 1 — proves the canonical path made none); (d) reference-call failure (provider raises): canonical snapshot AND the returned `brief_result` AND staging brief persistence all unaffected, row persisted with `brain_*` NULL and `brief_mode="mech_shadow"`; (e) the reference call's recorded kwargs carry `cache=False` and no `mech_override`; (f) override-branch position (D.1 pin): with a counting UOA-signal-provider stub injected, one `mech`-mode cycle records ZERO `get_recent_events` calls (the canonical override call does no context work) and one `mech_shadow` cycle records EXACTLY ONE (the reference call's own — proving the canonical override call contributed none).
### D.4 OPERATOR-TODO (per the 2026-07-16 ruling): relaunch flip = `AI_BRIEF_MODE=mech_shadow` in `.env.prod` (mech canonical, brain shadowed reference — operator deploy-time edit, committed default stays `shadow`); brain-retirement flip = `mech` after C.3 checkpoint approval (ends the brief-brain LLM spend); rollback at any point = `shadow` (brain resumes canonical; synthesizer keeps logging). `.env.example` documents all four values.
### D.5 Commit D gate
```bash
PYTHONPATH=src python -m pytest tests/ai/ tests/test_bias_tracker_stateful.py -q     # green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_d3.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_d3.txt                       # MUST print nothing
grep -n 'brief_mode.*=.*"shadow"' src/booksmart/config.py                            # default MUST be shadow at merge
```
**STOP-IF (Commit D):** mech or mech_shadow mode requires touching parse_brief_directive/bias_tracker; or `llm`/`shadow` mode shows any behavioral drift; or mech_shadow's canonical outputs differ in ANY way from mech mode's given identical inputs (the reference call must be observationally invisible to the canonical cycle).

## Gate (all commits)
Zero net-new failures vs baseline. Untouched: skills/, specialists, runtime.py, fuse_panel, parse_brief_directive, validate_directive internals, brief cadence.

## Deferrals honored
Specialist mechanization (future plan, decided on this shadow evidence). Event-driven cadence (future plan). Optional LLM prose polish (reserved; digest ships templated). News beyond calendar. Per-brief token persistence.

## Post-plan note
The July-8 17:00Z REVERSAL_BOTTOM vector (§1.10) is canonical: any future table change that stops producing it needs a planning session with new evidence.
