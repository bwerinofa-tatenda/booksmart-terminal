# Phase 1 — dimension feasibility audit: can each specialist STATE be computed from ctx?

**Status:** DELIVERED 2026-08-04. This is the Phase 1 gate of `docs/mech-sprint-implementation-plan.md`.
**No production code was written.** Every load-bearing claim below cites a `file:line` read this session.
Anything not verified against source is marked **UNVERIFIED** in those words.

**Environment constraint:** the Docker engine is wedged (plan §Phase 0 EXECUTION STATUS), so **no DB query
was possible**. Every verdict below is a *source* verdict — "the field exists and the discriminator is
computable from it". Claims about how often a field is *populated in production* are marked UNVERIFIED.

---

## 0. Executive answer

| question | answer |
|---|---|
| How many of the 5 folded dimensions can produce a **non-degraded Finding** mechanically? | **5 of 5** |
| How many can produce their **full STATE enum**? | **2 of 5** fully (`flow`, `liquidity`); 3 partial |
| Does Decision B's hard-stop fire (≥2 folded dimensions uncomputable)? | **No.** Phase 2 is feasible as designed. |
| Biggest single finding | `svi` is not a classification problem at all — the STATE enum **is** `ctx["svi"]["flow_regime"]`, already computed deterministically in `indicators/svi/tracker.py:471-537`. |
| Biggest single risk | `volume_profile` CONTINUATION and REVERSAL are **not computable in the current prod config** — the fields its doctrine mandates are hard-disabled. |

Three findings materially change the plan; they are in §9.

---

## 1. What the decision path actually consumes from a Finding

Before ruling on STATEs, this is what the six LLM calls contribute downstream. Verified:

| consumer | reads | site |
|---|---|---|
| R1–R8 conflict rules, reversal gate, regime cascade | `finding.state` via `_fstate()` | `ai/mech_directive.py:362-366`, `:437-443`, `:467-599`, `:797-849` |
| R2 wall geometry, invalidation selection | `finding.primary_level` / `primary_level_role` via `_flevel()`/`_frole()` | `ai/mech_directive.py:368-378`, `:498-499`, `:715-717` |
| **the dimension VOTE** (`long_dims`/`short_dims` → conviction) | **`finding.bias`**, *not* `state` | `ai/specialists/fusion.py:88-96`, `:363`, `:375-379` |
| `## KEY EVIDENCE` prose | `(key, state)` + `bias` + `trajectory` | `ai/mech_directive.py:89-176`, `:179-197` |

⚠ **The audit brief and the plan both scope Phase 1 to STATE. That is not sufficient.**
`dimensions_aligned` — which sets conviction at `mech_directive.py:670-679` (`n≥3` STRONG, `n==2`
MODERATE, `n==1` WEAK, `n==0` WAIT) — is computed from `finding.bias`, a field that is *orthogonal to
STATE* in four of the six enums (`liquidity` CONTINUATION/BREAKOUT, `volume_profile`
CONTINUATION/REVERSAL, `options` all three, and `cumulative_delta` TRENDING all carry no direction in
the label; `mech_directive.py:118`, `:159-165` say so explicitly). A Phase 2 classifier that emits STATE
but leaves `bias=None` produces `_bias_sign()==0` for every dimension → `n==0` → **conviction WAIT on
every cycle**. Each per-key section below therefore also states the `bias` discriminator.
`trajectory` is likewise required by the evidence templates (`mech_directive.py:194-197`) — it falls
back to `"steady"` on an unmapped value, so it is safe to leave unset, but not free.

**Panel roster** is the 6 keys at `ai/specialists/registry.py:29-36`.
**Enums** at `ai/specialists/contract.py:96-108`; **per-key DEFER/neutral state** at `:113-120`.
`_fstate()` returns `None` for a missing *or* degraded Finding (`mech_directive.py:362-366`) — the
"missing is safe, wrong is not" property the brief relies on.

---

## 2. `svi` — 7 states — **COMPUTABLE (all 7)**

### Context handed to it
Own-input gate `ctx["svi"]` (`registry.py:228`), populated at `context_engine.py:140-141` from
`SVITracker.get_current_state` (`indicators/svi/tracker.py:539-596`). Fields include
`flow_regime`, `instant_regime`, `signed_pressure_short/long`, `snr`, `sign_flip_rate`,
`persistence_lag1`, `run_length`, `lead_corr_k`, `pressure_price_divergence`, `buckets_completed`,
`bucket_duration_seconds`, `last_update_timestamp`.

### The decisive fact
`FLOW_REGIMES` (`tracker.py:24-32`) is
`{WARMING_UP, TRENDING_LONG, TRENDING_SHORT, DRIFT_LONG, DRIFT_SHORT, ABSORBING, CHOPPY, NEUTRAL}`
— i.e. **exactly `STATE_ENUMS["svi"]` plus `WARMING_UP`**. `_classify_regime` (`tracker.py:471-537`)
already selects among them deterministically, and the published value passes a confirmation hysteresis
(2 closes to escalate / 3 default, `indicators/svi/config.py:55-59`).

**The mechanical `svi` classifier is an identity map, not a re-derivation.**

| STATE | mechanical discriminator | ctx field(s) | verdict |
|---|---|---|---|
| TRENDING_LONG | `flow_regime == "TRENDING_LONG"` (`tracker.py:511-518`: `weighted_short > 0.13` ∧ `snr > 0.40` ∧ snr-aligned ∧ `buckets ≥ 20`) | `svi.flow_regime` | computable |
| TRENDING_SHORT | mirror (`tracker.py:520-527`) | `svi.flow_regime` | computable |
| DRIFT_LONG | `flow_regime == "DRIFT_LONG"` (`:511,519` directional-but-sub-trend, or `:529-536` coherent low-pressure `|snr| ≥ 1.0`) | `svi.flow_regime` | computable |
| DRIFT_SHORT | mirror | `svi.flow_regime` | computable |
| ABSORBING | `flow_regime == "ABSORBING"` (`:492-498`: `pressure_price_divergence` ∧ `buckets ≥ snr_window(30)` ∧ `\|spl_short\| > 0.05` ∧ short/long aligned) | `svi.flow_regime`, `svi.pressure_price_divergence` | computable |
| CHOPPY | `flow_regime == "CHOPPY"` (`:502-507`: `\|spl_short\| < 0.05` ∧ `buckets ≥ 20` ∧ (`flip > 0.55` ∨ `lag1 < -0.15`)) | `svi.flow_regime` | computable |
| NEUTRAL | `flow_regime == "NEUTRAL"` (`:537` residual) | `svi.flow_regime` | computable |
| *(not a STATE)* WARMING_UP | `flow_regime == "WARMING_UP"` ⇒ emit **no Finding** (or degraded) — it is not in the enum | `svi.flow_regime` | correct-by-construction |

**`bias`**: `LONG` for `{TRENDING_LONG, DRIFT_LONG}`, `SHORT` for `{TRENDING_SHORT, DRIFT_SHORT}`,
`NEUTRAL` for `{ABSORBING, CHOPPY, NEUTRAL}`. This matters — `_select_regime` (`mech_directive.py:820-835`)
requires `svi_state ∈ {TRENDING_LONG, DRIFT_LONG}` for `CONTINUATION_UP` at all.
**`primary_level`**: none. The `svi` contract emits no `PRIMARY_LEVEL` (`skills/specialists/svi.md:154-167`).

### The warm-up question (brief item 1) — answered

The literal has drifted. It is now **`context_engine.py:543`**: `warmup_complete = buckets >= 20`
(the plan cites `:455`). It is consumed at `context_engine.py:584-590` → `_freshness_meta["svi"]["warmup"]`
→ `runtime.py:558-585` `_svi_defer_class` → `runtime.py:489-493`, which **overwrites the SVI Finding with a
degraded WARMING defer regardless of what the model emitted**. The config-reading siblings are
`indicators/svi/tracker.py:480` (`chop_trend_ok = total >= cfg.warm_up_buckets`) and
`backfill/seeder.py:544`, both on `config.warm_up_buckets` (`indicators/svi/config.py:35`, default 20).

**A mechanical `svi` classifier PARTIALLY escapes the warm-up constraint:**

- **Escapes** the runtime gate. `runtime.py:489-493` lives in `SpecialistRuntime`, which Phase 6 removes.
  A `classify_svi(ctx)` reading `flow_regime` directly is not subject to it.
- **Inherits** the tracker's own tiering, which is *not* a literal — `tracker.py:477-480` +
  `config.py:30,35,36`: `WARMING_UP` below `directional_min_buckets = 5`; CHOPPY/TRENDING_* unreachable
  below `warm_up_buckets = 20`; ABSORBING unreachable below `snr_window = 30`.

**Net effect: mechanization recovers exactly the `buckets ∈ [5, 20)` band**, where the tracker already
publishes a legitimate `NEUTRAL`/`DRIFT_LONG`/`DRIFT_SHORT` but `context_engine.py:543` forces the whole
Finding degraded. It recovers nothing in `[0, 5)`.

**How much of the measured `warmup ×353` sits in `[5,20)` vs `[0,5)` is UNVERIFIED — it needs a DB check**
against `svi_metrics.buckets_completed` joined to `staging_specialist_findings.failure_class`. The prior is
unfavourable: `context_engine.py:552-553` records that ES is *99.1% warmup-gated because of 100 tracker
resets in 5 days*, and a reset zeroes the counter (`tracker.py:626`), so a large share of the 353 will be
in `[0,5)`. **Do not plan on mechanization fixing `svi` availability.** It fixes `svi` *reliability*
(no timeouts, no 402s, no prose-parse failures) and recovers a bounded warm-up band.

The second arm of the gate, `stale_clock` (`runtime.py:582-584`, threshold `_SVI_STALL_SECONDS = 1800` at
`context_engine.py:31`), is a **data-quality** judgement, not an LLM artefact. Phase 2 should keep it —
`ctx["svi"]` can be arbitrarily stale and `flow_regime` will not say so.

---

## 3. `cumulative_delta` — 4 states — **COMPUTABLE (all 4), one aggregation rule to design**

### Context handed to it
Own-input gate `ctx["delta"]` (`registry.py:229`), populated at `context_engine.py:132-133` from
`DeltaTracker._compute_state` (`indicators/delta/tracker.py:386-455`): `timeframes[name]` rows carrying
`delta`, `buy_volume`, `sell_volume`, `imbalance`, `delta_rate`, `trade_count`, `returns_points`,
`returns_pct`, `window_fill_pct`, `window_seconds`, and (when enabled) `price_regime`, `range_points`,
`vol_regime`; plus `session_cvd` and `last_price`.

### The decisive fact
The spec's own axis-R verdict (`skills/specialists/cumulative_delta.md:29-33`) is **already implemented
deterministically**: `PromptBuilder._format_reward_check` (`ai/prompt_builder.py:2011-2063`) emits
`REWARDED` / `UNREWARDED(side)` / `DIVERGENT(side)` per timeframe, against per-TF floors
(`prompt_builder.py:224-227`) that **are** product-scoped — `products/templates.py:412-416` clears and
re-populates both dicts per product. The specialists already receive this exact line as a cross-input
(`ai/specialists/adapters.py:213-239`).

| STATE | mechanical discriminator | ctx field(s) | verdict |
|---|---|---|---|
| DIVERGENT | any qualifying TF verdict is `DIVERGENT` — `sign(delta) ≠ sign(returns_points)` with `\|delta\| ≥ REWARD_DELTA_FLOOR[tf]` (`prompt_builder.py:2049-2056`) | `delta.timeframes[*].delta`, `.returns_points`, `.window_fill_pct` | computable |
| TRENDING | qualifying TFs agree `REWARDED` (same sign ∧ `\|returns_points\| ≥ REWARD_RETURNS_FLOOR_POINTS[tf]`, `:2053-2054`) with no DIVERGENT | same | computable *(see aggregation note)* |
| UNREWARDED | qualifying TFs are `UNREWARDED` — right sign, below the returns floor, or exactly flat (`:2057-2060`) — with no DIVERGENT | same | computable *(see aggregation note)* |
| BALANCED | **no** TF yields a verdict *because* `\|delta\| < floor` or `window_fill_pct < 0.5` (`:2037-2045`) — i.e. genuinely small two-sided flow | same | computable |

**`bias`**: the sign of the highest-weight qualifying TF's `delta` when the state is directional
(TRENDING/UNREWARDED/DIVERGENT); `NEUTRAL` for BALANCED. Note the spec's own inversion rule
(`cumulative_delta.md:102-105`): on DIVERGENT, the *actionable* bias eases toward NEUTRAL rather than
following the delta sign. That is a design decision Phase 2 must make explicitly, not inherit.
**`primary_level`**: none — the contract emits no `PRIMARY_LEVEL` (`cumulative_delta.md:109-120`), and the
spec forbids it from naming levels (`:49-51`, `:80`).

### Two subtleties that must not be glossed

1. **The aggregation rule does not exist in code.** `_format_reward_check` produces a *per-timeframe list*;
   the collapse to ONE state is what the LLM was doing. Phase 2 must author it: which TFs count, what
   precedence when 5m says DIVERGENT and 1h says REWARDED. This is a **new design decision**, not a
   transcription — flag it in the Phase 2 build sheet and defend it on its own merits, not on LLM parity.
   ✅ **RULED, and shipped as `classify_cumulative_delta`.** Recorded here 2026-08-26 because the
   rule existed only as a comment in `ai/mech_dimensions.py` while this line still read "not yet
   ruled", so the record and the code disagreed about whether a live classifier had been decided.
   Three clauses, in precedence order:
   1. **DIVERGENT dominates**, whatever the other timeframes say. It is the reversal-gate counter
      (`mech_directive.py`, `rev_count`) and the strongest single statement the axis can make:
      aggression met price moving the other way.
   2. **Otherwise the majority of qualifying timeframes.** More `REWARDED` than `UNREWARDED` gives
      TRENDING, else UNREWARDED. **A TIE resolves to UNREWARDED**, which is the weaker of the two
      claims ("aggressors right, price hasn't paid yet"). Ties are broken toward the weaker claim
      everywhere in this classifier, on the same reasoning as clause 3 and as the DIVERGENT bias
      ruling below: a mechanical dimension votes live, so an unforced directional assertion is the
      expensive error and abstention is the cheap one.
   3. **No qualifying verdict at all splits two ways**, per subtlety 2 below: at least one timeframe
      that was a COMPLETE read and failed only the delta floor gives BALANCED; anything else defers.

   **The DIVERGENT bias is NEUTRAL, not the flip.** This settles the question raised under **`bias`**
   above. The spec says the actionable bias "eases toward NEUTRAL or flips"
   (`cumulative_delta.md:101-105`) without saying which, and choosing "flips" would assert a reversal
   direction off a single unrewarded window. It costs nothing in the decision path, which reads
   `state` and not `bias` for this purpose. What it does carry is that a DIVERGENT delta leg
   collapses the flow vote to INCONCLUSIVE through `_COUNTER_STATES` in `specialists/fusion.py`, and
   that is the honest reading of "svi says trend, delta says the trend is not being paid". ⚠️ Since
   F1 a present leg publishing NEUTRAL **abstains** and the sibling carries the vote alone, so what
   collapses the panel is the STATE being in `_COUNTER_STATES`, not the bias being NEUTRAL. DIVERGENT
   is in that set, so this dimension's outcome is unchanged; do not restate the older rule.
2. **`BALANCED` must not swallow "no data".** `_format_reward_check` skips a TF when
   `returns_points is None` (`:2040-2042`), which the spec explicitly says must **not** read as balance
   (`cumulative_delta.md:92-94`: "Never treat `returns_points = n/a` as flat-zero"). The two causes are
   distinguishable in ctx (`returns_points is None` vs `abs(delta) < floor`), so Phase 2 must split them:
   below-floor ⇒ `BALANCED`; returns unavailable ⇒ **no Finding**. Conflating them would manufacture a
   false BALANCED on every stale-bar window.

---

## 4. `liquidity` — 4 states — **COMPUTABLE (all 4), availability-gated**

### Context handed to it
Own-payload set (`registry.py:253-263`): `heatmap_key_levels`, `heatmap_targets`,
`heatmap_targets_ranked`, `heatmap_dynamics`, `heatmap_removed_levels`, `cob_blocks`, `level_reaction`,
`absorption_sweeps`, `absorption_at_levels` — all populated at `context_engine.py:150-210`.

Shapes verified:
- `heatmap_key_levels[*]`: `price_zone`, `above_price`, `role`, `score`, `avg_volume`, `persistence_pct`,
  `persistence_8h`, `level_type`, `trend`, `block_flag`, `largest_resting_age_s`
  (`indicators/liquidity/clustering.py:522-548`) + `distance_ticks`, `distance_category` added by
  `_enrich_distances` (`clustering.py:877-884`).
- `heatmap_dynamics`: `regime`, `regime_confidence`, `resting_depth_ratio`, `near_resting_depth_ratio`,
  `active_stacking[]`, `active_pulling[]` (`indicators/liquidity/dynamics.py:567-580`). Regime labels:
  `RANGE / UPTREND / DOWNTREND / BREAKOUT_IMMINENT / TRANSITIONAL / UNKNOWN` (`dynamics.py:454-472`).
- `absorption_at_levels[*]`: `level_outcome` ∈ `{HELD, BROKEN, UNKNOWN}`, `level_swept`, `level_role`,
  `level_price_zone`, `side`, `displacement_ticks`, `distance_to_level_ticks`, `defender_type`,
  `timestamp` (`indicators/liquidity/heatmap.py:604-638`). `level_outcome` is itself already a
  deterministic classifier (`heatmap.py:605-610`).
- `absorption_sweeps[*]`: `price_level`, `side`, `detection_method` ∈ `{IMPACT, RATIO}`, `displacement_ticks`,
  `outcome` (always `"BROKEN"`, `absorption/detector.py:513`), `timestamp` (`detector.py:666-680`).
- `level_reaction.tracked[*]`: `price`, `role`, `tier`, `state`, `scenario`, `test_count`, `evidence`,
  `distance_ticks` (`indicators/liquidity/level_reaction.py:1153-1177`). Terminal labels
  `S1_CONFIRMED … S6_PHANTOM`, `NAKED_HOLD/BREAK`, `VALUE_REJECT_CONFIRMED/VALUE_BREAK`
  (`level_reaction.py:42-64`). The monitor **is** wired into `ContextEngine` in prod (`main.py:2543-2553`).
- `heatmap_targets_ranked[*]`: adds `tier` ∈ `{A, B, C}`, `tier_strong`, `placement_price`
  (`indicators/liquidity/tiering.py:103-125`, `:204-210`).

| STATE | mechanical discriminator | ctx field(s) | verdict |
|---|---|---|---|
| ABSORPTION_WALL | a recent `absorption_at_levels` entry with `level_outcome == "HELD"` at a role-correct level within the near band, corroborated by `level_reaction.tracked[*].scenario == "S1_CONFIRMED"` or `test_count ≥ 2` | `absorption_at_levels.level_outcome/level_role/level_price_zone/timestamp`, `level_reaction.tracked[*]` | computable |
| BREAKOUT | *prospective* break — `heatmap_dynamics.regime == "BREAKOUT_IMMINENT"` (`dynamics.py:463-465`), or `active_pulling` ahead of price ∧ `active_stacking` behind (doctrine 4, `liquidity.md:~117`) | `heatmap_dynamics.regime`, `.active_pulling`, `.active_stacking` | computable |
| CONTINUATION | *realized* break — a `absorption_sweeps` entry within the freshness window, or `absorption_at_levels.level_outcome == "BROKEN"` with `level_swept`, **plus** a tier-A target open ahead in the break direction | `absorption_sweeps`, `absorption_at_levels`, `heatmap_targets_ranked[*].tier` | computable *(boundary risk, below)* |
| TWO_SIDED | `heatmap_regime.regime == "RANGE"`, no fresh sweep, no HELD/BROKEN terminal, stacking on both sides | `heatmap_regime.regime`, `heatmap_dynamics.active_stacking`, `absorption_*` empty | computable *(also the DEFER state, `contract.py:117`)* |

**`bias`**: from the driving level's `role`/`above_price` (`clustering.py:877-884`) relative to price —
a defended SUPPORT ⇒ LONG, a defended RESISTANCE ⇒ SHORT, inverted for a break. The spec forbids
deriving direction from `resting_depth_ratio` (`liquidity.md:~36-46`, "never derive a directional call
from it") — that prohibition must be carried into the classifier.
**`primary_level` / `primary_level_role`**: `level_price_zone` of the driving `absorption_at_levels`
entry, else the max-`score` `heatmap_key_levels` entry inside the near band; role from `above_price`
(`RESISTANCE` when True, `SUPPORT` when False), **never** from bid/ask. This feeds R2
(`mech_directive.py:498-528`) and invalidation selection (`:709-719`), so it is load-bearing.

### Two subtleties

1. **CONTINUATION vs BREAKOUT is a design boundary, not a transcription.** Both describe "a level gives
   way". The only authority for the split is the evidence prose — CONTINUATION = "Resting liquidity
   supports continuation" vs BREAKOUT = "Stacking and pulling point to a break"
   (`mech_directive.py:119-127`) — i.e. **realized vs prospective**. This is load-bearing: R7
   (`mech_directive.py:580-588`) fires only on `_fstate(liq) == "BREAKOUT"` and caps conviction at WEAK
   (`:688-694`). Getting the boundary backwards silently changes conviction on live signals. Phase 2 must
   ship this discriminator with an explicit mutation check.
2. **`absorption_at_levels` is conditionally present.** `context_engine.py:161-167` only sets it when
   `context["absorption"]` is non-empty. On a quiet tape, ABSORPTION_WALL loses its primary discriminator
   and the classifier correctly falls to TWO_SIDED — which is a *neutral* state contributing nothing to
   `long_dims`/`short_dims`. This is honest behaviour, not a defect, but it means BOOK-LIQUIDITY will be
   a non-voting dimension whenever the tape is quiet. ~~**How often that is, in production, is
   UNVERIFIED — it needs a DB check** on `signal_attempts.context_payload`.~~ ✅ **CHECKED
   2026-08-20, D322, and it inverts the sentence above.** Over all 3,929 stored payloads from
   2026-08-04 to 2026-08-20, `absorption_at_levels` is non-empty on **9.1% of ES slots, 9.5% of GC
   and 2.4% of NQ**, so BOOK-LIQUIDITY is non-voting **90.9% / 90.5% / 97.6%** of the time. That is
   not the quiet tape; it is the normal state, on slots the system chose to evaluate. 🔑 **Two
   filters sit in series and only the first is described here.** Presence tracks non-empty
   `context["absorption"]` exactly, as stated (188 / 284 / 138 on ES / GC / NQ). Of the slots where
   the key is present, only **63% / 44% / 22%** carry a row, and gold produces the most raw
   absorption of the three while converting the least of it. **The mechanism and the "honest
   behaviour, not a defect" verdict both stand; only the frequency was wrong.** What it changes is
   Phase 2's premise, since a dimension that abstains nine times in ten contributes almost nothing to
   `long_dims`/`short_dims`. Ledger 2.33.
3. **The STATE precedence order, ruled and shipped as `classify_liquidity`.** Recorded here
   2026-08-26, for the same reason as section 3's clause 1: it lived only as a comment in
   `ai/mech_dimensions.py`. The table above says which discriminator selects each state; it does not
   say which wins when two fire at once, and they can.
   1. **ABSORPTION_WALL**, first because it is the only liquidity STATE the decision path reads
      **twice**: the reversal-gate counter and R2's wall geometry, both in `mech_directive.py`.
   2. **CONTINUATION**, a realized break.
   3. **BREAKOUT**, a prospective one. Subtlety 1 above owns that boundary and its R7 cost.
   4. **TWO_SIDED**, the residual, and the key's DEFER member.

   The `resting_depth_ratio` prohibition is carried in structurally rather than by convention: no
   bias is ever read from a depth ratio, and a bare `BREAKOUT_IMMINENT` regime with no
   stacking/pulling geometry publishes bias NEUTRAL rather than inventing a side. ⚠️ Nor is NEUTRAL
   in `_IMPLICATION_BIAS`, and that absence is load-bearing: membership of that dict is the test
   every caller applies, so leaving NEUTRAL out is what makes a far stack or a far pull abstain.
   Adding it would give F16's two abstaining states a direction, which is what F16 removed
   (`tasks/f16-five-state-2026-08-13.md`).

---

## 5. `volume_profile` — 3 states — **NOT COMPUTABLE as configured (1 of 3)**

### Context handed to it
Own-input gate `ctx["volume_profile"]` (`registry.py:231`), populated at `context_engine.py:143-144`
from `VolumeProfileTracker.get_state` (`indicators/volume_profile/tracker.py:216-263`):
`poc`, `poc_volume`, `poc_delta`, `value_area_high/low`, `value_area_pct`,
`developing_value_area_low/high`, `developing_poc`, `developing_coverage_minutes`,
`session_high/low`, `high_volume_nodes`, `low_volume_nodes`, `prior_day`, `naked_prior_pocs`,
plus `excursion_started_at` stamped by `context_engine.py:430`.

### The blocking fact
`developing_va_enabled: bool = False` (`indicators/volume_profile/config.py:22`), gated at
`tracker.py:320` and `:407`, so **`developing_value_area_low/high`, `developing_poc` and
`developing_coverage_minutes` are all `None` on every read**. That this is the prod state is written into
the specialist's own prompt (`skills/specialists/volume_profile.md:68-79`: "the developing window is
DISABLED by default… on EVERY read in current prod, your doctrine-mandated primary vote source…
returns ALL-None") and independently corroborated by `ai/specialists/adapters.py:713`.

The spec's doctrine is unambiguous (`volume_profile.md:59-66`): the live vote **must** be read off the
developing VA, and the session VA is *context only* — "The session VA widens through the day, so by the
afternoon nearly every move falls 'inside value' — that manufactures false Balance."

| STATE | mechanical discriminator (per spec) | ctx field(s) | verdict |
|---|---|---|---|
| CONTINUATION | acceptance beyond developing VAH/VAL, developing POC migrating toward the break, fresh HVN forming out there (`volume_profile.md:47-49`) | `developing_value_area_high/low`, `developing_poc` — **all None** | **NOT COMPUTABLE** |
| REVERSAL | probe outside the developing VA edge that fails, rotating back through POC (`volume_profile.md:49-50`) | same — **all None** | **NOT COMPUTABLE** |
| BALANCE | `value_area_low ≤ price ≤ value_area_high` (session VA, populated) | `volume_profile.value_area_low/high`, `current_price_from_context` | computable *(spec-downgraded to WEAK; also the DEFER state, `contract.py:118`)* |

**`bias`**: NEUTRAL for BALANCE. Under the developing-VA path it would be the acceptance side.
**`primary_level`**: `developing_poc` or the developing VA edge per the contract
(`volume_profile.md:102-103`) — **also None today**. The session `poc` is available and is what
`_select_invalidation` would fall back on (`mech_directive.py:717`), but publishing the session POC as
`primary_level` changes the VP↔book co-location math (`fusion.py:293-319`, the 1.5 weight) against a
level the spec says is context, not a vote.

### Why no proxy is offered

`excursion_started_at` (`context_engine.py:380-430`) gives the *duration* price has been outside the
session value area, and duration-outside is superficially an acceptance proxy. **It is not offered as a
discriminator, deliberately.** It has no calibration, no spec basis, and it drives R8 directly —
`mech_directive.py:590-599` fires R8 (WAIT, fade-to-value) only when `_fstate(vp) != "CONTINUATION"`, so
an invented CONTINUATION would *suppress* a WAIT on a live directional call. That is precisely the
"wrong label is worse than a missing one" failure the brief names.

### The remedy, and its cost

`developing_va_enabled` is overridable — `config.py:773` and `products/templates.py:135` both carry the
field, and the prompt names the env var `VOLUME_PROFILE_DEVELOPING_VA_ENABLED`. Enabling it would make
all three states computable. **Whether the developing-window code path produces correct values in
production is UNVERIFIED** — it has been dark by default, so it has no operating record. Recommend a
Phase-1.5 task: enable it on ONE product, shadow-observe `developing_*` for ≥5 sessions, then rule.
Until that lands, **plan for `volume_profile` to be a permanent BALANCE / non-voting dimension.**

---

## 6. `large_trades` — 5 states — **PARTIAL (4 of 5)**

### Context handed to it
Own-input gate `ctx["large_trades"]` (`registry.py:232`), populated at `context_engine.py:146-147`
from `LargeTradeTracker.get_state` (`indicators/large_trades/tracker.py:145-192`):
`threshold_contracts`, `trades_seen`, `alerts_fired`, `followthroughs_fired`, `recent_alerts[]`,
`last_alert_age_seconds`, `last_seen_trade_volume/side/price`, `active_followthrough_windows[]`,
`recent_followthroughs[]`.

| STATE | mechanical discriminator | ctx field(s) | verdict |
|---|---|---|---|
| NEUTRAL | `recent_alerts` empty — no qualifying print. Matches the evidence template verbatim (`mech_directive.py:156-158`) | `large_trades.recent_alerts` | computable *(also DEFER state, `contract.py:118`)* |
| CONTINUATION | the latest alert has a matching entry in `recent_followthroughs` **and** the level it drove into BROKE (`absorption_at_levels.level_outcome == "BROKEN"` within grid of the print price) | `recent_alerts`, `recent_followthroughs`, `absorption_at_levels` | computable |
| ABSORBED | latest alert's price matches an `absorption_at_levels` entry with `level_outcome == "HELD"` and an opposing `level_role` | `recent_alerts[*].price`, `absorption_at_levels` | **partial** — `absorption_at_levels` is conditionally present (`context_engine.py:161-167`); ~~absent it, ABSORBED collapses into NEUTRAL~~ ⚠️ **AMENDED, see "The DEFER/NEUTRAL split" below: it must DEFER, not collapse** |
| TWO_SIDED | `recent_alerts` contains both BUY and SELL sides in the window with no net follow-through | `recent_alerts[*].side`, `recent_followthroughs` | computable |
| CLIMAX | *"a climactic same-side volume spike late in a one-way push"* | — | **NOT COMPUTABLE** |

**`bias`**: the aggressor `side` of the driving print for CONTINUATION; **inverted** for ABSORBED and
CLIMAX (`large_trades.md:79-81`, `:91-96` — the print's side is the losing side); NEUTRAL otherwise.
**`primary_level`**: none — the contract emits no `PRIMARY_LEVEL` (`large_trades.md:152-164`).

### Why CLIMAX is not computable

"Climactic" is a statement about a *distribution*, and no distribution reaches ctx. The spec says so
itself (`large_trades.md:122-125`): *"Never trust raw size without a session baseline. The 20-lot
threshold is ABSOLUTE… The tracker does not self-normalize"*, and `recent_alerts` is capped at the last
10 (`large_trades.md:24-25`) — 10 samples of *already threshold-crossing* prints is a truncated tail,
not a session distribution. A percentile computed off it would fire arbitrarily and would be
uncalibrated across GC/ES/NQ, whose `threshold_contracts` differ.

**What it costs:** CLIMAX is one of the four reversal-gate counters
(`mech_directive.py:441`: `_fstate(large) in {"ABSORBED", "CLIMAX"}` ⇒ `rev_count += 1`). Losing it means
a large-print climax can no longer, on its own, raise `rev_count` — but ABSORBED still can, from the same
key, and the other three counters (`svi` ABSORBING, `delta` DIVERGENT, `liq` ABSORPTION_WALL) are
unaffected. Since `reversal_candidate` needs only `rev_count ≥ 1` (`mech_directive.py:447-449`), the
practical loss is **the subset of reversals whose ONLY evidence was a print climax**. It is also
*conservative*: a missing CLIMAX means fewer reversal regimes, not wrong ones. CLIMAX also
appears in `_squeeze_watch` (`mech_directive.py:747-752`), which arms the archetype-D carry. **Checked:
no additional cost** — `_squeeze_watch` (`mech_directive.py:941-962`) tests
`large_state in {"ABSORBED", "CLIMAX"} or svi_state == "ABSORBING"` as one disjunction (`:955`), so
ABSORBED (same key, computable) and `svi` ABSORBING (computable) both still arm it.

**Recoverable later, not in Phase 2.** A persisted session print-size distribution exists in
`booksmart-data`, but reading it is I/O, and Phase 2 specifies "pure functions, no I/O"
(plan §Phase 2). Correct sequencing is: ship CLIMAX-less in Phase 2, and if the reversal-rate delta
measured in Phase 7 justifies it, add a baseline feed as a follow-on.

### The `DEFER`/`NEUTRAL` split, which amends the `ABSORBED` row above

Recorded here 2026-08-26, out of a comment in `ai/mech_dimensions.py`, where it was the only copy and
where it contradicted this section. **The table said ABSORBED "collapses into NEUTRAL" when
`absorption_at_levels` is absent. It must not, and `classify_large_trades` does not.**
`DEFER_STATE["large_trades"]` **is** `"NEUTRAL"`, and NEUTRAL's evidence line asserts "No qualifying
large prints, so this dimension carries no directional signal" (`mech_directive.py`), which is a
MEASUREMENT. Publishing it while the input needed to adjudicate a live print was missing states
something false, and on `state` alone it is indistinguishable from the genuine reading. So:

* NEUTRAL is emitted **only** for an empty `recent_alerts`, which is a real measurement with
  nothing to adjudicate.
* An unadjudicable print **DEFERS**, degraded, with its own `failure_class`.

This is the same defect as `svi`'s, one key over: see A3 and T23 in `docs/work-inventory.md`.

### The STATE precedence order, ruled and shipped as `classify_large_trades`

Also recorded here 2026-08-26 out of that comment. The table says which discriminator selects each
state, not which wins when two fire.

1. **CONTINUATION**: a fired follow-through AND the opposing level BROKE. The spec makes the fired
   follow-through mandatory ("Trigger-grade ONLY with a fired follow-through"); a broken level
   without one is volume that did not continue.
2. **ABSORBED**: the opposing level HELD. Above TWO_SIDED because it is the more specific read of
   the SAME latest print, and it is the arm that feeds the reversal gate.
3. **TWO_SIDED**: both aggressor sides among the recent prints, no follow-through fired for any.
   Needs no absorption input, so it still fires on the many cycles where the book cross-reference is
   absent, which per section 4 subtlety 2 is most of them.
4. **NEUTRAL**: no qualifying print at all, per the split above.

---

## 7. `options` — 3 states — **PARTIAL on states (2 of 3); vote fully computable; zero decision-path cost**

### Context handed to it
Own-payload set (`registry.py:266`): `hedging_pressure`, `options`, `options_0dte`, populated at
`context_engine.py:212-224` (`options_0dte` built at `:465-491`).
`hedging_pressure` shape (`options/engine.py:895-910`): `score`, `direction`, `regime`,
`regime_intensity`, `gex_regime_score`, `wall_gravity`, `zero_gamma_score`, `pc_trend_score`,
`oi_shift_score`, `oi_coverage`, `gex_basis`, `call_wall_strike`, `put_wall_strike`, `narrative`.

`regime` is deterministic: `MEAN_REVERSION` when `total_gex >= 0`, else `MOMENTUM`
(`engine.py:801-807`). `wall_gravity` is deterministic and, in MOMENTUM, is exactly the cleared-wall
indicator: `+1.0` above the call wall, `-1.0` below the put wall, `0.0` between (`engine.py:825-829`).

| STATE | mechanical discriminator | ctx field(s) | verdict |
|---|---|---|---|
| CONTINUATION | `regime == "MOMENTUM"` ∧ `abs(wall_gravity) == 1.0` — literally the spec's own definition (`options.md:65-67`) | `hedging_pressure.regime`, `.wall_gravity` | computable |
| BALANCE | `regime == "MEAN_REVERSION"` ∧ spot in-band (`wall_gravity` from the in-band branch, `engine.py:817-822`), residual | `hedging_pressure.regime`, `.wall_gravity` | computable *(also DEFER state, `contract.py:119`)* |
| REVERSAL | — | — | **NOT COMPUTABLE as specified** |

**`bias`**: fully computable and already deterministic — `hedging_pressure.direction`
(`engine.py:864-874`): `STRONG_BULLISH`/`BULLISH` ⇒ LONG, `STRONG_BEARISH`/`BEARISH` ⇒ SHORT,
`NEUTRAL` ⇒ NEUTRAL. **The OPTIONS/GAMMA vote is 100% mechanical today.**
**`primary_level`**: none in the contract (`options.md:151-165`), and the walls already reach the
directive independently via `inputs.call_wall`/`put_wall` (`mech_inputs.py:198-203`).

### Why REVERSAL has no discriminator

The spec collapses two states into one condition: *"REVERSAL / BALANCE: in MEAN_REVERSION (GEX>0), spot
is in-band between walls; the nearer wall is a magnet/fade-point"* (`options.md:68-69`). **One condition,
two labels.** There is no field, threshold or rule anywhere in `src/` that separates them. Any split I
could propose — e.g. `|wall_gravity|` high ⇒ REVERSAL, near 0 ⇒ BALANCE — would be my invention, and the
brief forbids inventing a proxy. Recommend Phase 2 emits **BALANCE for the whole MEAN_REVERSION in-band
branch** and does not attempt REVERSAL.

### Why this is nearly free

**`mech_directive` never reads the options STATE.** Confirmed two ways: (a) `grep` for `_fstate(` in
`mech_directive.py` returns `svi`, `delta`, `liq`, `large`, `vp` only — never `options`; (b) the module
says so at `mech_directive.py:409-413`: *"alone among the six dimensions, options reaches synthesis
PRE-DERIVED as `inputs.options_regime`… so `findings["options"]` carries nothing the rules need."*
`options_regime` comes straight from `ctx['hedging_pressure']['regime']` (`mech_inputs.py:74`, `:197`) and
drives R5 (`:545`) and the archetype-D gate (`:427-431`) — all already mechanical.

The only consumer of the options STATE is the evidence prose (`mech_directive.py:166-175`). So the cost
of a missing REVERSAL is **one sentence of nuance in the brief, and nothing in the decision path.**
That is a categorically smaller cost than `volume_profile`'s gap and should be scored as such.

### Two guards `classify_options` ships, and neither is decorative

Recorded here 2026-08-26, out of a comment in `ai/mech_dimensions.py`. Both look redundant against
the STATE table above, and both stop a real inversion. Do not simplify either one away.

1. **`regime == MOMENTUM` is REQUIRED for CONTINUATION**, and is not implied by
   `abs(wall_gravity) == 1.0`. The MEAN_REVERSION in-band formula `(call_dist - put_dist) /
   total_dist` **also** reaches ±1.0, exactly when spot sits ON one of the walls, because the other
   distance is then 0 and the ratio saturates. Dropping the regime conjunct publishes CONTINUATION
   for a long-gamma book pinned to its put wall, which is the opposite read.
2. **A forced `wall_gravity` of 0.0 is not a measurement.** The engine gates the whole computation
   on `call_wall > 0 and put_wall > 0 and spot > 0` and falls through to `wall_gravity = 0.0` when
   any arm fails, which is byte-identical to a genuine "spot between walls". The classifier
   reproduces that guard instead of reading the zero as balance: both wall arms from
   `hedging_pressure` itself, the spot arm from `ctx["options"]["spot_price"]` when the snapshot is
   present. Snapshot and hedging payload are assigned together from one pipeline run, so they cannot
   describe different spots. **This is the DEFER-versus-computed-BALANCE disambiguation for this
   key**: `DEFER_STATE["options"]` IS `"BALANCE"`, so `state` alone can never carry it and only
   `degraded` plus `failure_class` can.

---

## 8. Summary verdict table

### Per key (6 specialists)

| key | states computable | verdict | note |
|---|---|---|---|
| `svi` | 7 / 7 | **computable** | identity on `flow_regime`; classifier already exists |
| `cumulative_delta` | 4 / 4 | **computable** | per-TF primitive exists; the *collapse* rule is new design |
| `liquidity` | 4 / 4 | **computable** | CONTINUATION↔BREAKOUT boundary is a design call; event-gated |
| `volume_profile` | 1 / 3 | **not computable** | `developing_va_enabled=False` kills the two informative states |
| `large_trades` | 4 / 5 | **partial** | CLIMAX needs a session size distribution that is not on ctx |
| `options` | 2 / 3 | **partial** | REVERSAL undiscriminated; **vote fully computable**; state is decision-path-inert |

### Per folded dimension (the 5 that Decision B counts)

`svi` + `cumulative_delta` collapse to ONE flow vote in `fusion.py:38-40` / `:181-277`; the other four
are `_DIM_OF_KEY` (`fusion.py:45-50`).

| # | dimension | produces a **non-degraded Finding**? | produces a **directional vote**? | full STATE enum? |
|---|---|---|---|---|
| 1 | FLOW (`svi` + `cumulative_delta`) | ✅ yes (past warm-up) | ✅ yes | ✅ yes |
| 2 | BOOK-LIQUIDITY (`liquidity`) | ✅ yes (TWO_SIDED floor) | ✅ yes, when events present | ✅ yes |
| 3 | OPTIONS/GAMMA (`options`) | ✅ yes | ✅ yes (`hedging_pressure.direction`) | ⚠ 2/3 — inert |
| 4 | LARGE-PRINTS (`large_trades`) | ✅ yes (NEUTRAL floor) | ✅ yes, when a print+follow-through fires | ⚠ 4/5 |
| 5 | VOLUME-PROFILE (`volume_profile`) | ✅ yes (BALANCE floor) | ❌ **no — permanently NEUTRAL** | ❌ 1/3 |

---

## 9. The Decision B check, stated explicitly

**Question:** how many of the five folded dimensions are fully computable? **If ≥2 are not, the sprint
needs re-scoping.**

**Answer: the hard stop does NOT fire. Phase 2 is feasible as designed.** But the plan's framing of
Decision B does not match the code, and the honest picture needs three separate statements:

### (a) Panel completeness — the thing Decision B is actually about — is achieved: 5 of 5

Every one of the five dimensions produces a **non-degraded `Finding`** on every cycle where its own-input
ctx key exists, because every enum has a well-defined residual/neutral member that is the DEFER state
(`contract.py:113-120`) and is computable: `svi` NEUTRAL, `cumulative_delta` BALANCED, `liquidity`
TWO_SIDED, `volume_profile` BALANCE, `large_trades` NEUTRAL, `options` BALANCE. **`_fstate()` will not
return `None` for any dimension.** The "permanently BALANCE because the panel is incomplete" failure mode
does not occur.

### (b) ⚠ The plan's stated mechanism for Decision B is wrong, and the real constraint is different

The plan says (§Decision B): *"a directional regime is effectively unreachable below 5 evidence lines…
One degraded dimension forces BALANCE."* **No such rule exists in `mech_directive.py`.** What the code does:

- `n = _dims_for_side(bias)`; conviction is `n≥3` STRONG / `n==2` MODERATE / `n==1` WEAK / `n==0` WAIT
  (`mech_directive.py:670-679`). A degraded dimension reduces `n` by one — it does **not** force BALANCE.
- The regime cascade `_select_regime` (`mech_directive.py:797-849`) does not read a dimension count at
  all. `CONTINUATION_UP` requires `dominant == "LONG"` ∧ `flow_agreement == "COHERENT"` ∧
  **`svi_state ∈ {TRENDING_LONG, DRIFT_LONG}`** ∧ `not r3_raw` (`:822-828`). `REVERSAL_*` requires
  `rev_count ≥ 1` plus an opposing price trend (`:814-818`, `:447-449`).

**The real single point of failure is `svi`, not the panel count.** No `svi` state ⇒ no `CONTINUATION_*`
regime is reachable at all, whatever the other four dimensions say. And `svi` is the *most* computable
dimension in the audit — its enum is literally already computed at `indicators/svi/tracker.py:471-537`.
**This is good news for the sprint and it should replace the plan's Decision B reasoning.**

Corollary for Phase 2 ordering (Decision E asks Phase 1 to fix it): **`svi` first** — highest tractability
(identity map) and it is the gating input for every directional regime. Then `cumulative_delta`
(completes the flow vote), then `options` (vote already mechanical), then `liquidity`, then
`large_trades`, then `volume_profile` (blocked on the config ruling).

### (c) The real cost is conviction headroom, and it is one dimension

`volume_profile` cannot produce a directional bias under the current config, so it contributes 0 to
`long_dims`/`short_dims` permanently. Maximum reachable `n` drops from 5 (VP can carry 1.5,
`fusion.py:349-357`) to **4**. Since STRONG needs only `n ≥ 3` (`mech_directive.py:674`), **STRONG remains
reachable** — it just requires all four of FLOW, BOOK-LIQUIDITY, OPTIONS and LARGE-PRINTS to align
instead of any three of five. That is a real tightening and it should be measured in Phase 7 against the
3.7% emission baseline, not assumed harmless.

**Ruling: proceed to Phase 2.** Do not escalate. But treat `volume_profile` as a **known-degraded
dimension with a known remedy** (§5) rather than as a solved one, and correct the plan's Decision B text.

---

## 10. Every STATE with no assigned discriminator

Complete list. Three states, in two dimensions.

| key | STATE | why | what it costs |
|---|---|---|---|
| `volume_profile` | **CONTINUATION** | `developing_value_area_high/low` and `developing_poc` are `None` because `developing_va_enabled = False` (`indicators/volume_profile/config.py:22`, gated `tracker.py:320`, `:407`). The session VA is spec-forbidden as a vote source (`skills/specialists/volume_profile.md:59-66`). | VP can never vote. Max `dimensions_aligned` drops 5→4. **Also inverts R8**: `mech_directive.py:597` fires R8 (WAIT) when `_fstate(vp) != "CONTINUATION"`, so a permanently-non-CONTINUATION VP makes R8 fire on **every** overextension — more WAITs than today, not fewer. Conservative, but it will show up as a measurable emission drag. |
| `volume_profile` | **REVERSAL** | same root cause | Loses the value-rejection reversal path. `rev_count` is unaffected (VP is not one of its four counters, `mech_directive.py:437-443`), so the loss is confined to VP's own vote and its evidence line. |
| `large_trades` | **CLIMAX** | needs a session print-size distribution to call a spike "climactic"; ctx carries only the last 10 already-threshold-crossing alerts (`indicators/large_trades/tracker.py:176`), and the spec forbids reading raw size without a baseline (`skills/specialists/large_trades.md:122-125`) | Removes one of four `rev_count` counters (`mech_directive.py:441`). ABSORBED still fires from the same key, and `rev_count ≥ 1` suffices (`:447-449`), so the loss is reversals whose *only* evidence was a print climax. Conservative (fewer reversals, not wrong ones). **No** extra cost in `_squeeze_watch` — `mech_directive.py:955` disjuncts CLIMAX with ABSORBED and `svi` ABSORBING, both computable. |

**Assigned but flagged** (discriminator exists; the specific rule is a *new design decision*, not a
transcription from code or spec, and must be defended and mutation-checked on its own merits):

- `cumulative_delta` TRENDING / UNREWARDED — the per-TF→single-state **collapse rule** does not exist
  anywhere today (§3, subtlety 1).
- `liquidity` CONTINUATION vs BREAKOUT — the realized/prospective boundary exists only in the evidence
  prose (`mech_directive.py:119-127`) and directly gates R7 (§4, subtlety 1).
- `options` REVERSAL — deliberately **not** assigned; recommend folding the whole MEAN_REVERSION in-band
  branch to BALANCE (§7).

---

## 11. Things the plan needs changed

1. **Phase 2's function signature is under-specified.** `classify_<key>(ctx, ladder, now) -> Finding`
   must populate **`bias`** as well as `state`, or `dimensions_aligned` is 0 and conviction is WAIT on
   every cycle (`fusion.py:88-96`, `mech_directive.py:670-673`). The plan says "`state` drawn from
   `STATE_ENUMS[key]`, `primary_level` where the key emits one" and does not mention `bias`. Every
   per-key section above states the `bias` discriminator. `trajectory` is also read
   (`mech_directive.py:194-197`) but degrades safely to `"steady"`.

2. **Decision B's mechanism should be rewritten.** "One degraded dimension forces BALANCE" is not in the
   code (§9b). The true constraint is `svi`-gating of `_select_regime`, plus a conviction ladder that
   degrades one tier per lost dimension. This is a *more favourable* finding than the plan assumed, and
   it changes the Phase 2 ordering to `svi`-first.

3. **The warm-up line number has drifted to `context_engine.py:543`** (plan says `:455`), and the answer
   to the plan's question is *partial escape*: the mechanical classifier escapes the runtime gate
   (`runtime.py:489-493`) but inherits the tracker's config-driven tiering
   (`indicators/svi/tracker.py:477-480`). Recovery is bounded to `buckets ∈ [5, 20)`. **Do not book
   mechanization as a fix for `svi` availability.**

4. **Phase 2's "no I/O, pure functions" constraint is what makes CLIMAX uncomputable**, not a missing
   field. If the Phase 7 measurement shows the reversal rate suffering, the fix is a baseline feed, which
   is I/O — a follow-on, not a Phase 2 amendment.

5. **`_evidence_sentence` coverage confirmed as the plan assumed.** All 26 `(key, STATE)` pairs are
   present in `_EVIDENCE_SENTENCE` (`mech_directive.py:89-176`) with a DEFER-state fallback
   (`:191-193`), so a mechanical `Finding` with a valid STATE, `bias` and `trajectory` renders evidence
   without any LLM prose. The plan's "verify this holds" is **verified**.

## 12. Everything that needs a DB check before Phase 2 closes

Marked UNVERIFIED above; all blocked on the wedged Docker engine.

- Distribution of `svi` warm-up degradations across `buckets ∈ [0,5)` vs `[5,20)` — determines how much
  availability mechanizing `svi` actually recovers (§2).
- Population rate of `absorption_at_levels` on live contexts — determines how often `liquidity` and
  `large_trades` can leave their neutral floors (§4, §6).
- Whether `developing_*` fields compute correctly once `VOLUME_PROFILE_DEVELOPING_VA_ENABLED=true`, on a
  single product, over ≥5 sessions (§5).
- Per-product breakdown of everything above. `staging_specialist_findings` has **no instrument column**
  (bug-register S12), so any blended figure silently averages GC/ES/NQ, whose SVI usability ranged
  2.2% (ES) to 57.9% (GC). Scope per product via `signal_attempts` or the number is meaningless.
