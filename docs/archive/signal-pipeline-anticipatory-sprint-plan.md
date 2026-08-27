<!-- Provenance: consolidated post-council build plan, 2026-07-01. Supersedes docs/archive/signal-pipeline-anticipatory-sprint-plan.md build order. Backend + Telegram only. Discovery-grounded (v1 40 pts + Zone D/E manifests, planner-verified 2026-07-01). -->

# BookSmart Signal-Pipeline Anticipatory Redesign — Consolidated Build-Ready Sprint Plan

**Sources of record:** `docs/archive/signal-pipeline-design-council-2026-06-30.md` (rationale) · `docs/archive/signal-pipeline-anticipatory-sprint-plan.md` (v1 anchors/build-prompts — reused verbatim where unchanged) · memory `reference_drift_trend_return_thresholds` (drift/trend ladder, MTF nesting).
**Build order (re-sequenced, dependency-correct):** CC1 → PRICE-REGIME → P1 → P2 → P4 → P5 → P3. PRICE-REGIME moves early because P4's regime context, P5's reversal read, and balance-after-trend all consume it.
**Non-negotiable:** backend + Telegram only; every phase `AIConfig` `AI_`-flag-gated DARK by default; prod byte-identical until flipped (golden-hash `tests/ai/test_prod_orchestrator_unchanged.py` green with **no regen** every phase); verify + auto-commit per phase; **no DB migration** (all new state rides existing `Text`/JSON payload columns — called out per phase).

---

## Executive summary

| Phase | Goal | Key files | Flag (dark default) | Migration? | Acceptance check |
|---|---|---|---|---|---|
| **0 / CC1** DirectionalWatch | Read-only `DirectionalWatch{direction,source_trigger,armed_at,ttl}` P1+P2 consume; `squeeze_watch` stays archetype-D | `signals/bias_tracker.py` | none (read-only refactor) | No | Squeeze/bias tests green; `_format_bias_status` bytes unchanged; new `current_directional_watch()` tests pass; golden hashes frozen |
| **A / PRICE-REGIME** MTF displacement classifier | 12h/24h returns-only windows + per-window `price_regime` (BALANCED/DRIFT_/TRENDING_ · UP/DOWN) surfaced as a fact stack to macro+micro; MTF judgment via flag-gated micro block | `indicators/delta/price_regime.py` (new), `indicators/delta/tracker.py`, `ai/prompt_builder.py`, `ai/orchestrator.py`, `config.py` | `AI_PRICE_REGIME_ENABLED` | No | Flag off ⇒ `get_state`/`DeltaUpdate`/prompts byte-identical, golden frozen no-regen; flag on ⇒ classifier + stack line + 12h/24h returns present; classifier unit tests pass |
| **1 / P1** ARMED_SETUP | Non-executable arm-time Telegram advisory from `ParsedBrief.alternatives` + watch | `ai/orchestrator.py`, `telegram/formatters.py`, `main.py`, `config.py` | `AI_ARMED_SETUP_ENABLED` (+`AI_ARMED_SETUP_MIN_P`=0.55) | No | Flag on ⇒ one advisory per arm-edge to briefs thread; off ⇒ nothing; GATE 3–8 untouched; golden frozen |
| **2 / P2** HuntDirective | `<hunt_directive>` block priming armed-direction hunting; lower bar (LOW-tier) armed-dir only | `ai/prompt_builder.py`, `ai/orchestrator.py`, `config.py` | `AI_HUNT_DIRECTIVE_ENABLED` | No | Flag off ⇒ signal prompt byte-identical (golden frozen); on ⇒ block present; GATE 4/4b/5 unchanged; opposing-flip disarm holds |
| **3 / P4** VALUE_REJECT (decision-6 RELAXED) | VAH/VAL as reversal zones → `VALUE_REJECT_CONFIRMED` terminal feeding bias; **no code regime-gate** — emit fact + surface regime string | `indicators/liquidity/level_reaction.py`, `signals/bias_tracker.py`, `main.py`, `config.py` | `AI_VALUE_REJECT_ENABLED` | No (`level_reactions.scenario` is `Column(Text)`) | Flag on ⇒ reject terminal fires irrespective of SVI regime, carries `flow_regime` context, populates `last_confirmation`, mutually-excl. w/ ACCEPT, drift-evicted; off ⇒ inert; golden frozen |
| **4 / P5** Reversal-against-position surfacing | While a position is live (last TP not hit), surface + LABEL an opposing setup iff it clears the REVERSAL BAR; never auto-close, never hard-block | `ai/orchestrator.py`, `ai/prompt_builder.py`, `telegram/formatters.py`, `config.py` | `AI_REVERSAL_SURFACING_ENABLED` | No (rides `signals` payload JSON) | Flag off ⇒ no `<active_position>`, no label, golden frozen; on ⇒ block injected, opposing emission tagged `reversal_against_position`, Telegram prefix set |
| **5 / P3** EMERGING advisory (decision-7/8) | Advisory non-counting flow state in shadow panel; leading-leg lean, LOW-tier, `vote=0`, + exhaustion filter + rich logging | `ai/specialists/fusion.py`, `ai/orchestrator.py`, `config.py` | `AI_FLOW_EMERGING_ENABLED` | No | Golden green **before+after, no regen**; EMERGING `vote=0`; suppressed when `_flow_quality` HERDING/FADING/ABSORBING; `dimensions_aligned` unchanged |

**Deferred (out of this sprint):** promote EMERGING to *counted* ⇒ CC2 dual-surface edit (`fusion.py` + `trader_expert.md:44-55` + `_dimensions_legend`) + deliberate golden-hash regen. Promoting Phase-A/P5 judgment into `trader_expert.md` permanently (with deliberate golden regen) is a separate skill-consolidation follow-up — this sprint keeps the skill byte-frozen (see Decision 11).

---

## Context

The pipeline is already anticipatory at the brief layer (`ParsedBrief.primary_p` + `invalidation` + `alternatives{bias,p,activation}` + `squeeze_watch` @180-min TTL). Today that anticipation is consumed only as a HOLDS/FLIPPED validator into micro GATE 1, and emission waits on heavy confirmation. The thesis is **surface and re-point, not rebuild**.

**Governing principle (applies throughout):** CODE owns FACTS/STATE (deterministic, mechanical — compute + inject); PROMPT owns JUDGMENT/WEIGHING (ambiguous, context-dependent — the micro/skill reasons over injected facts). This is exactly how GATE 1 already works (code computes `bias_status`; the skill decides WAIT). We do **not** hard-code ambiguous reversal/continuation rules — we surface facts and let the skill judge.

**Framing:** BookSmart is **DECISION SUPPORT** — it never auto-manages positions; the trader decides. P5 surfaces and labels an opposing setup but never auto-closes, never hard-blocks. Every phase ships DARK and is shadow-safe.

---

## Decisions — LOCKED (2026-07-01)

Carried from v1 (1–5 planned defaults; 6 RELAXED; 7–8 refined) plus new locked design (9–13).

1. **ARMED_SETUP thread — A.** `briefs_thread_id` (=3) via `broadcast_brief_alert`.
2. **ARMED_SETUP gate — A.** `primary_p ≥ AI_ARMED_SETUP_MIN_P` (default **0.55**); no per-alternative floor.
3. **ARMED_SETUP persistence — A.** Telegram-only, in-memory `_pending_armed_setup`; no table.
4. **VALUE_REJECT match — A.** Scenario + role-from-`ABOVE/BELOW` + 300s recency; `@VAH/@VAL` documentary (no numeric price match).
5. **VALUE_BREAK — A.** Data-collection-only terminal, excluded from `last_confirmation`.
6. **VALUE_REJECT regime gate — RELAXED to fact + prompt judgment (replaces v1's locked SVI-regime suppression).** P4 does **not** hard-code SVI-regime suppression of the reject trigger. `level_reaction` emits `VALUE_REJECT_CONFIRMED` as a FACT whenever the value-level hold/reject fires, and **surfaces `self._flow_regime` as a context string on the terminal payload** (mirroring the existing payloads at `level_reaction.py:584/658/712/1088`). The macro directive (which arms the trigger) and the micro (which weighs it) do the judging. P4's `level_reaction` code gets **simpler** (drop the regime-gate suppression branch). The trend-exhaustion-at-VAH reversal is **no longer deferred** — it is context the AI weighs (reversal vs continuation) under the decision-support + reversal-criteria model.
7. **EMERGING — A + exhaustion filter (decision 7).** Structural (≥1 present directional leg, none opposing, not fully coherent) **AND NOT** flagged exhausted by `_flow_quality` (`HERDING`/`FADING`/SVI `ABSORBING`, hook at `fusion.py:216-233`). `vote=0`, LOW-tier, advisory.
8. **P3 A/B metric — A + rich logging (decision 8).** Log each EMERGING event to `staging_fusion_panel` with direction, timestamp, subsequent COHERENT follow-through, and a link to any resulting signal.
9. **Drift/trend magnitude — LOCKED design (price/displacement axis).** Based on delta-suite price **returns** (absolute points): per-window classification into `balanced` / `DRIFT` / `TRENDING` + direction. GC-calibrated (1pt = $1); per-instrument in `ProductSpec` under multi-symbol later; config shaped so the threshold *source* can later become vol-relative (ATR / % of price) without rework.
10. **Orthogonal axes + naming — LOCKED.** The return-based **PRICE / DISPLACEMENT** regime is a NEW axis, ORTHOGONAL to and NAMED DISTINCTLY from the SVI **FLOW** `flow_regime`. To prevent conflating shared DRIFT/TRENDING labels: **price axis uses `price_regime` with UP/DOWN direction** (`BALANCED`, `DRIFT_UP`, `DRIFT_DOWN`, `TRENDING_UP`, `TRENDING_DOWN`); **flow axis keeps `flow_regime` with LONG/SHORT** (`WARMING_UP/NEUTRAL/CHOPPY/DRIFT_LONG/DRIFT_SHORT/TRENDING_LONG/TRENDING_SHORT`). Both surfaced; never merged.
11. **Judgment injection — LOCKED (byte-identity over static-skill-edit).** Phase-A MTF reasoning and P5 reversal-bar discipline are delivered as **flag-gated prompt blocks (conditional-kwarg idiom, mirroring `specialist_panel`/`hunt_directive`)**, NOT static edits to `trader_expert.md`. Rationale: a static skill edit changes the always-loaded micro system prompt, breaking `_GOLDEN_SIGNAL_SYS` and violating "byte-identical until flipped." The flag-gated block puts the judgment in the prompt only when the fact is present (dark when off). The injected guidance is authored in the skill's voice and **references** existing skill sections by name (cross-window flow logic `trader_expert.md:612-619`; LOW Tier Emission Profile `144-167`; Archetype E `~579-591`) to minimize duplicated prose. Permanent promotion into `trader_expert.md` (with deliberate golden regen) is a deferred follow-up.
12. **TF ladder + per-window thresholds — LOCKED (PROVISIONAL magnitudes, calibrate later).** Price-regime classified on **six** windows only: short **30m/1h**, mid **4h/8h**, long **12h/24h (returns-only)**. `5m/10m/15m` are excluded from the regime axis (too noisy for a displacement read). Per-window scaled thresholds (drift/trend, points): **30m 20/40 · 1h 20/40 · 4h 30/60 · 8h 30/60 · 12h 40/80 · 24h 60/120**. `|ret| < drift` = BALANCED; `drift ≤ |ret| < trend` = DRIFT_(UP|DOWN); `|ret| ≥ trend` = TRENDING_(UP|DOWN); direction from sign of `returns_points`.
13. **12h/24h are RETURNS-ONLY, context-path-only — LOCKED.** No cumulative delta at 12/24h (per-trade aggressor sign is unrecoverable from bars ⇒ restart-fragile). They are computed in the **`get_state()` context path only** (gated), NOT in `_emit_delta_update`/`DeltaUpdate`, so the event bus, delta DB metrics, and every non-AI consumer are byte-identical regardless of the flag. Consequently `TIMEFRAMES` (`tracker.py:104-112`), `_DELTA_TIMEFRAME_SECONDS` (`main.py:37-45`), `_delta_backfill_needed` (`main.py:3790-3795`), and the reward-floor tables (`prompt_builder.py:117-120`) are **NOT** edited — eliminating the divergence/backfill/reward-skip risks the manifest flagged.

---

## Phase 0 / CC1 — DirectionalWatch primitive

**(a) Goal.** One read-only `DirectionalWatch{direction, source_trigger, armed_at, ttl}` P1 and P2 both consume, backed by existing squeeze-watch state, zero change to any emitted output. `squeeze_watch` stays its archetype-D specialization.

**(b) Edit surfaces (verified).**
- `signals/bias_tracker.py:99-117` — `BiasStatus` dataclass. **Do NOT change** (`squeeze_watch`, `squeeze_watch_armed_minutes` feed `_format_bias_status`; changing them breaks prod bytes).
- `signals/bias_tracker.py:892-952` — watch state block (`_ingest_squeeze_directive` 892-914, `_disarm_on_opposing_flip` 916-928, `_with_squeeze_exposure` 930-947 TTL at 938, `_clear_squeeze_watch` 949-952). **Keep field names** `_squeeze_watch_dir`/`_squeeze_watch_armed_at`/`_squeeze_watch_source` — `orchestrator.py:1195` reads them directly.
- `signals/bias_tracker.py:36` — `SQUEEZE_WATCH_TTL_MINUTES = 180` (the `ttl`).
- **Add:** frozen `DirectionalWatch` dataclass near `bias_tracker.py:48-96`; `current_directional_watch(self, now=None) -> DirectionalWatch | None` accessor on `BiasStatusTracker` applying the same TTL expiry semantics as `orchestrator._current_squeeze_watch` (`orchestrator.py:1199-1201`).

**(c) BUILD PROMPT.** Add a frozen `DirectionalWatch` dataclass (direction, source_trigger, armed_at, ttl) and a read-only `current_directional_watch()` accessor on `BiasStatusTracker` that projects the existing `_squeeze_watch_*` state into it, returning `None` when unarmed or past TTL (mirror the TTL math in `orchestrator._current_squeeze_watch`). Additive, behavior-preserving: do not rename internal `_squeeze_watch_*` fields, do not alter `BiasStatus` fields, do not change `evaluate()` control flow, do not emit anything. Arm/carry/opposing-disarm/TTL semantics stay exactly as they are; you only add a generic read projection for P1/P2.

**(d) Flag / config.** None. Read-only accessor, nothing to gate; prod byte-identity guaranteed by construction.

**(e) Acceptance / verification.** New unit tests in `tests/signals/` (locate existing with `Glob tests/**/*bias*`): arming `squeeze_watch:LONG` ⇒ `current_directional_watch()` returns `direction="LONG"`, non-None `source_trigger`/`armed_at`, `ttl=180`; past-TTL ⇒ `None`; opposing confirmed flip ⇒ `None`; explicit `NONE`-while-armed ⇒ still armed. Existing bias_tracker squeeze/TTL/opposing-flip tests green unchanged. `tests/ai/test_prod_orchestrator_unchanged.py` green, **no regen**. Then verify + commit.

**(f) Risks + guardrail.** Over-eager rename couples accessor to squeeze internals, breaking `orchestrator.py:1195`'s direct read. Guardrail: field names + `BiasStatus` shape frozen; parity test + squeeze suite are the tripwire.

---

## Phase A / PRICE-REGIME — delta-returns MTF displacement classifier

**(a) Goal.** Add a per-window PRICE/DISPLACEMENT regime axis: classify each ladder window's net `returns_points` into `BALANCED`/`DRIFT_(UP|DOWN)`/`TRENDING_(UP|DOWN)` via per-window scaled thresholds (Decision 12), extend the returns suite with **12h/24h returns-only** windows (Decision 13), and surface the per-window regime **stack** as a fact to macro + micro context, orthogonal to and named distinctly from SVI `flow_regime` (Decision 10). MTF interpretation is skill judgment injected via a flag-gated micro block (Decision 11).

**CODE vs PROMPT split (explicit).**
- **CODE (facts, deterministic):** the per-window threshold ladder + `classify_price_regime()`; classifying 30m/1h/4h/8h returns; computing 12h/24h returns-only; assembling the regime stack; rendering the stack line + 12h/24h returns in `<delta>`. All mechanical.
- **PROMPT (judgment, ambiguous):** MTF shape reading — **ALIGNED** (all TFs same dir) = continuation; **DIVERGENT** (short-TF trends/drifts while long-TF flat) = short push inside a larger balance → near a range extreme → possible **REVERSAL** (fade); **NESTED** (short-TF flat, long-TF trends) = pause → continuation; **PROFIT-TAKING** (a 4-8h trend OPPOSING the 12/24h trend) = likely pullback/retracement, NOT a reversal unless reversal criteria fire AND the larger-TF trend is itself weakening (12/24h magnitude shrinking / value migrating); **BALANCE-AFTER-TREND** (trend stalls anywhere, not just at levels: prior window hit ≥trend then returns collapse < drift) = "consider reversal OR continuation," never auto-conclude. This EXTENDS the skill's existing FLOW cross-window logic (`trader_expert.md:612-619`) to the price axis. No hard-coded reversal/continuation rule.

**(b) Edit surfaces (verified 2026-07-01).**
- **New:** `src/booksmart/indicators/delta/price_regime.py` — module-level `PRICE_REGIME_THRESHOLDS` dict (Decision 12 ladder, config-shaped) + `classify_price_regime(returns_points, window_name) -> str | None` (returns `None` for `returns_points is None` or a window absent from the ladder). Pure function, testable in isolation. (Sibling to `core.types.classify_horizon`, imported by tracker at `tracker.py:20`.)
- `indicators/delta/tracker.py:104-112` `TIMEFRAMES` — **NOT edited** (12h/24h are returns-only, Decision 13).
- `indicators/delta/tracker.py:124-155` `__init__` — add `price_regime_enabled: bool = False` constructor param; store it. Add a module-level `RETURNS_ONLY_TIMEFRAMES = {"12h": 43200, "24h": 86400}` (no `_TimeframeState`, no deque).
- `indicators/delta/tracker.py:239-283` `_compute_state` — add keyword `include_price_regime: bool = False`. When True: (i) for each of 30m/1h/4h/8h add `price_regime = classify_price_regime(returns_points, name)` to `timeframes[name]`; (ii) after the main loop, for each `RETURNS_ONLY_TIMEFRAMES` entry call `self._returns_provider.get_returns(seconds)` (provider already handles arbitrary windows — `feeds/bars/returns.py:36-68`) and append a returns-only `timeframes[name]` carrying `returns_points/returns_pct/window_seconds/price_regime` only (no delta/buy/sell). When False: byte-identical to today.
- `indicators/delta/tracker.py:307-323` `get_state` — call `_compute_state(instrument, include_price_regime=self._price_regime_enabled)`. (`_emit_delta_update` at 285-305 keeps calling `_compute_state()` with the default False ⇒ `DeltaUpdate`/DB untouched — shadow-safe.)
- `ai/prompt_builder.py:869-881` `_format_context_sections` delta body — between the `Returns:` line (871) and the `Timeframes:` JSON (872) insert a **regime stack line** (e.g. `- Price regime (displacement axis; distinct from SVI flow_regime): 30m=TRENDING_UP | 1h=DRIFT_UP | 4h=BALANCED | 8h=TRENDING_DOWN | 12h=TRENDING_DOWN | 24h=TRENDING_DOWN`) built ONLY when ≥1 timeframe carries a non-None `price_regime`; otherwise render nothing (byte-identical). The existing `Returns:` loop (857-868) auto-includes 12h/24h. Keep the per-window JSON dump shape unchanged (exclude the returns-only rows and the `price_regime` key from the dumped `tfs_rendered`). REWARD floor tables (117-120) **NOT** edited.
- `ai/prompt_builder.py:190-231` `build_signal_prompt` — add keyword-only `price_regime_guidance: str = ""` (micro judgment block), spliced into `macro_section`/user assembly empty-safe (empty ⇒ today's bytes). Passed via the conditional-kwarg idiom.
- `ai/orchestrator.py:840-849` — mirror the `specialist_panel` conditional-kwargs pattern: when `ai_cfg.price_regime_enabled`, build the static `<price_regime_guidance>` block string (the MTF reading rules above) and pass it; else pass no kwarg (prod byte-identical).
- `ai/context_engine.py:79-80` — **no change** (calls `get_state`, now conditionally enriched).
- `main.py:1318-1321` DeltaTracker construction — thread `price_regime_enabled=ai_cfg.price_regime_enabled`.
- `config.py:195-261` `AIConfig` — add `price_regime_enabled: bool = False  # env: AI_PRICE_REGIME_ENABLED`.
- **`feeds/bars/config.py:16` `lookback_hours` — NOT edited.** 12h returns (720 bars) warm at the default 16h. 24h returns (1440 bars) need `BarSeries.maxlen ≥ 1440`; document that flipping `AI_PRICE_REGIME_ENABLED` should be accompanied by `BARS_LOOKBACK_HOURS=25`. Until then 24h renders `n/a` gracefully (`bars/returns.py` returns `None` below coverage). Locate the seed path at `main.py:5027-5040` for context only.

**(c) BUILD PROMPT.** Create `indicators/delta/price_regime.py` with a config-shaped per-window threshold ladder (Decision 12) and `classify_price_regime(returns_points, window_name)` returning `BALANCED`/`DRIFT_UP`/`DRIFT_DOWN`/`TRENDING_UP`/`TRENDING_DOWN` (or None when returns are absent or the window is not in the ladder), direction from the sign of `returns_points`. Give `DeltaTracker` a `price_regime_enabled` constructor flag and a `RETURNS_ONLY_TIMEFRAMES = {"12h":43200,"24h":86400}` constant that is deliberately NOT added to `TIMEFRAMES` (no deque, no cumulative delta). Add an `include_price_regime` keyword to `_compute_state`, driven True only from `get_state` (never from `_emit_delta_update`), that (i) tags 30m/1h/4h/8h with `price_regime` and (ii) appends 12h/24h returns-only rows from the injected `returns_provider`. In `_format_context_sections`, render a compact price-regime stack line inside `<delta>` between the Returns and Timeframes lines only when a `price_regime` field is present, keeping the existing Timeframes JSON shape unchanged. Add a keyword-only `price_regime_guidance` to `build_signal_prompt`, spliced empty-safe; in the orchestrator, build the static MTF-reading block and pass it via the conditional-kwargs idiom only when `AI_PRICE_REGIME_ENABLED`. Thread the flag into DeltaTracker construction and add the `AIConfig` field. Do not edit `TIMEFRAMES`, `_DELTA_TIMEFRAME_SECONDS`, `_delta_backfill_needed`, the reward-floor tables, `bars/config.py`, `context_engine`, `DeltaUpdate`, or `trader_expert.md`. When the flag is off, `get_state`, `DeltaUpdate`, the DB metrics path, and both prompts are byte-identical.

**(d) Flag / config.** `AIConfig.price_regime_enabled: bool = False` (`AI_PRICE_REGIME_ENABLED`), threaded into DeltaTracker. Co-requisite at flip: `BARS_LOOKBACK_HOURS=25` for 24h coverage. Dark by default ⇒ no classification, no 12h/24h, no stack line, no guidance block.

**(e) Acceptance / verification.**
- `tests/indicators/` classifier unit tests: each window's boundary cases (e.g. 30m 19.9→BALANCED, 20→DRIFT_UP, 40→TRENDING_UP, −40→TRENDING_DOWN; 24h 60/120), `None` returns ⇒ `None`, non-ladder window (5m) ⇒ `None`.
- Tracker tests: flag off ⇒ `get_state()` timeframes carry no `price_regime` key and no 12h/24h rows (byte-identical dict); flag on ⇒ 30m/1h/4h/8h carry `price_regime`, 12h/24h returns-only rows present with `price_regime` and no delta keys; `_emit_delta_update`/`DeltaUpdate.timeframes` identical in both cases.
- Prompt-builder tests: flag off ⇒ `<delta>` byte-identical (no stack line); flag on ⇒ stack line rendered once between Returns and Timeframes, Timeframes JSON shape unchanged; `build_signal_prompt` with `price_regime_guidance=""` byte-identical, with a value the block appears once.
- `tests/ai/test_prod_orchestrator_unchanged.py` green **before + after, no golden regen** (proves both macro brief and micro signal prompts unchanged with the flag dark).
- Verify + commit.

**(f) Risks + guardrail.** (1) 24h returns cold until `BARS_LOOKBACK_HOURS≥25` — graceful `n/a`; documented co-req. (2) Returns-only rows leaking delta semantics — guardrail: computed only in the `get_state` path, delta keys omitted, `DeltaUpdate` untouched (test asserts identity). (3) Conflating price vs flow DRIFT/TRENDING — guardrail: distinct `price_regime`/UP-DOWN vs `flow_regime`/LONG-SHORT naming (Decision 10), stack line labeled "displacement axis." (4) Kwarg leak breaking byte-identity — conditional-kwargs idiom + golden hashes.

---

## Phase 1 / P1 — ARMED_SETUP advisory

**(a) Goal.** At the arm-edge of a `DirectionalWatch`, emit one non-executable Telegram advisory built from `ParsedBrief.alternatives` (each `Alt.activation`+`p`), `primary_p`, `invalidation`, and the armed watch direction. Additive — no gate changes.

**(b) Edit surfaces (verified, v1 §P1).**
- `ai/orchestrator.py:814-826` — after `bias_status = ...evaluate(...)` and the `ctx["bias"]` stamp; `parsed_brief` and the watch both in scope.
- `ai/orchestrator.py:792,832` — gate emission on `macro_brief_override is None` **and** `self._specialist_runtime is None` (prod-only; prevents shadow double-emit).
- Mirror `_pending_brief_refresh` (832-833) / `_consume_pending_macro_fallback()` (797): add `self._pending_armed_setup` + `consume_pending_armed_setup()`.
- `telegram/formatters.py:1109-1131` — `format_brief_fallback_alert` field-card pattern; **add** `format_armed_setup_advisory(...)` after 1131.
- `telegram/bot.py:644-645` — reuse `broadcast_brief_alert(text)` → `briefs_thread_id` (=3).
- `main.py:4293-4302` — right after `signal = await orchestrator.generate_signal(...)` and **before** the `if signal is None:` continue: consume + emit (emits on the NO_SIGNAL path too).
- `config.py:207,261` — add fields in the `broadcast_low_signals` style.

**(c) BUILD PROMPT.** On the prod signal path only (`macro_brief_override is None` and `self._specialist_runtime is None`), after bias evaluation, read `current_directional_watch()` and detect an arm-edge by comparing its `armed_at` against a per-stream `_last_emitted_armed_watch_at`; on a new edge, and only when `AI_ARMED_SETUP_ENABLED` and `parsed_brief.primary_p is not None and ≥ AI_ARMED_SETUP_MIN_P`, build an armed-setup payload (watched direction + `source_trigger`, `primary_p`, primary bias, each `Alt` as "IF {activation} → flips {bias} p={p}", `invalidation` as "thesis dies IF …") onto `self._pending_armed_setup`, then update the stored `armed_at`. Add `consume_pending_armed_setup()` (mirror `_consume_pending_macro_fallback`). In `main.py`, immediately after `generate_signal` and before the None-check, consume and, if present, format via `format_armed_setup_advisory` and send with `bot.broadcast_brief_alert`. The card must be unmistakably non-executable ("ARMED SETUP — WATCHING {DIR}", "Not a trade signal — watching for activation", then the conditional map). Do not touch `broadcast_signal`, `format_signal`, the LOW-signal gate, GATE 3–8, or `trader_expert.md`. Emit exactly once per arm-edge (re-arm = new `armed_at`).

**(d) Flag / config.** `AIConfig.armed_setup_enabled: bool = False` (`AI_ARMED_SETUP_ENABLED`); `AIConfig.armed_setup_min_p: float = 0.55` (`AI_ARMED_SETUP_MIN_P`). Briefs thread (=3). Dark ⇒ payload never stashed.

**(e) Acceptance / verification.** Orchestrator test: flag on + directive arming with `primary_p ≥ floor` ⇒ one arm-edge ⇒ `consume_pending_armed_setup()` returns payload (direction, `primary_p`, alternatives, invalidation); same `armed_at` next cycle ⇒ `None`; flag off ⇒ `None`; below floor ⇒ `None`; shadow/`macro_brief_override` path ⇒ `None`. Formatter test: renders non-executable title + conditional lines. `tests/ai/test_prod_orchestrator_unchanged.py` green, no regen. Verify + commit.

**(f) Risks + guardrail.** Re-emit storm (watch carried mid-TTL/restart) → dedup on `armed_at` identity per stream. Shadow double-emit → `self._specialist_runtime is None` gate + only `main.py:4293` consumes. Telegram noise → `primary_p` floor + arm-edge-only + non-executable labeling.

---

## Phase 2 / P2 — HuntDirective

**(a) Goal.** Inject `<hunt_directive>` into the signal prompt when a `DirectionalWatch` is armed, instructing the micro to score the bias-aligned entry each cycle and report met/missing preconditions, permitting a **lower entry bar (LOW-tier) in the armed direction only** while keeping GATE 1/4/4b/5/6/7 fully in force. Opposing-flip disarm + opposite-terminal override hold.

**(b) Edit surfaces (verified, v1 §P2).**
- `ai/prompt_builder.py:162-169` `build_signal_prompt` signature — **add** `hunt_directive: str = ""`.
- `ai/prompt_builder.py:226-227` macro-section f-string — insert `{hunt_directive}` between `{bias_status_block}` and `<macro_brief>`; a populated block must end `\n\n` (empty ⇒ byte-identical).
- `ai/orchestrator.py:840-848` — mirror the `specialist_panel` conditional-kwargs idiom (`hunt_kwargs = {"hunt_directive": ...} if hunt_directive else {}`).
- `ai/orchestrator.py:1186-1202` — `current_directional_watch()` is the armed-direction source.
- `signals/bias_tracker.py:916-928` — `_disarm_on_opposing_flip` (no edit; the guarantee the block vanishes on opposing flip).
- `config.py:261` — add flag.

**(c) BUILD PROMPT.** Add keyword-only `hunt_directive: str = ""` to `build_signal_prompt`, splice into the macro-section between bias-status and `<macro_brief>` so empty reproduces today's bytes. In the orchestrator, when `AI_HUNT_DIRECTIVE_ENABLED` and the current `DirectionalWatch` is armed LONG/SHORT, compose `<hunt_directive direction="{DIR}">` instructing the micro to: actively score the {DIR}-aligned entry this cycle; report preconditions met vs missing; permit a LOW-tier emission in {DIR} on a single durable dimension with a named trigger anchor per the skill's existing LOW Tier Emission Profile; and hold GATE 1/4/4b/5/6/7 unchanged. State that an opposing terminal confirmation or a bias flip against {DIR} overrides and disarms the hunt. Pass only via the conditional-kwargs idiom. Do not edit `trader_expert.md`; do not add/change any GATE.

**(d) Flag / config.** `AIConfig.hunt_directive_enabled: bool = False` (`AI_HUNT_DIRECTIVE_ENABLED`). Dark ⇒ no kwarg ⇒ prompt byte-identical.

**(e) Acceptance / verification.** PromptBuilder test: default and `hunt_directive=""` byte-identical; non-empty ⇒ block appears once between `<bias_status>` and `<macro_brief>` with armed direction + preconditions + "gates unchanged" + "opposing terminal/flip disarms" language. `tests/ai/test_prod_orchestrator_unchanged.py` green, **no regen**. Bias test: opposing confirmed flip ⇒ next cycle no block. Assert `skills/` unchanged this commit. Verify + commit.

**(f) Risks + guardrail.** Confirmation bias/suppressing reversals → armed-direction-only, TTL-bounded (≤180min), opposing-flip disarm, gates unchanged, LOW-tier ceiling. Kwarg leak → conditional-kwargs idiom + `_RecordingPromptBuilder` + golden hashes.

---

## Phase 3 / P4 — VALUE_REJECT + ephemeral value levels (decision-6 RELAXED)

**(a) Goal.** Register VAH/VAL as an ephemeral value-level class in the level-reaction monitor, route through the size-independent naked path, emit a new `VALUE_REJECT_CONFIRMED` terminal that **does** populate `last_confirmation`, wire a `VALUE_REJECT:ABOVE@VAH / BELOW@VAL` trigger mutually exclusive with `VALUE_ACCEPT`, evict drifted value keys on recompute, and — per Decision 6 — **surface the SVI regime as a context fact on the terminal instead of hard-coding a regime-gate suppression.**

**(b) Edit surfaces (verified, v1 §P4 + decision-6 delta).**
- `indicators/liquidity/level_reaction.py:41-71` — add `VALUE_REJECT_CONFIRMED` and `VALUE_BREAK` constants; add both to `_TERMINAL_STATES` (59-70); **do NOT** add to `_WAKE_SCENARIOS` (71) (dark-safe: no new Telegram wake).
- `:222-285` `_update_tracked_levels` — add a third pass after the naked pass collecting `tier=="C"` rows whose `sources` intersect `frozenset({"vah","val"})`, distance-filtered + capped like the naked pass (reuse `_MAX_NAKED_TRACKED_PER_SIDE`); gate the whole pass on the value-reject flag. Eviction loop (278-285): add a drift guard — any tracked level whose `source_tags` intersect `{vah,val}` and whose `price_zone` is not in the current cycle's value bins is force-evicted even mid-interaction.
- `:433-440` `_is_naked` — value levels already route naked (`resting_volume=0`).
- `:508-548` (`_naked_test_step` HOLD 530-548) and `:636-662` (`_break_step` naked) — add `_is_value_level(lvl)` (any tag in `{vah,val}`); when true emit `VALUE_REJECT_CONFIRMED` instead of `NAKED_HOLD` on the hold/reject path and `VALUE_BREAK` instead of `NAKED_BREAK` on the break path. **DECISION-6 CHANGE: DROP the regime-gate suppression branch entirely.** Emit `VALUE_REJECT_CONFIRMED` whenever the value-level reject fires, and **include `self._flow_regime` (185/198/831) in the terminal payload** (mirroring the existing payloads at 584/658/712/1088) so the SVI regime travels as context.
- `:985-1002` `_enter` NAKED exclusion (994) — extend the excluded tuple to `(NAKED_HOLD, NAKED_BREAK, VALUE_BREAK)`; `VALUE_REJECT_CONFIRMED` deliberately NOT excluded ⇒ flows into `_last_confirmation`.
- `signals/bias_tracker.py:39-43` `_LEVEL_REACTION_SCENARIOS` — add `"VALUE_REJECT": "VALUE_REJECT_CONFIRMED"`.
- `signals/bias_tracker.py:576-599` `_eval_level_reaction` — match `VALUE_REJECT` on `scenario == "VALUE_REJECT_CONFIRMED"` + 300s recency + role-from-direction (`ABOVE→resistance`, `BELOW→support`), ignoring the non-numeric `@VAH/@VAL` alias.
- `signals/bias_tracker.py:521-536` `_eval_value_accept` — mutual-exclusion: return False when `last_confirmation` carries a fresh `VALUE_REJECT_CONFIRMED` at the matching edge (reject wins).
- `main.py:4000-4027` — no loop edit beyond passing the flag to the monitor ctor; VAH/VAL already arrive `tier="C"`, `sources=["vah"]/["val"]`.
- `main.py:1334` `LevelReactionMonitor(...)` + `main.py:3736` `on_level_reaction` broadcast-exclusion — extend the exclusion to also skip `VALUE_REJECT_CONFIRMED` and `VALUE_BREAK` (backend-only; still persisted for calibration).
- `config.py:261` — add flag.

**(c) BUILD PROMPT.** Gate all P4 behavior on `AI_VALUE_REJECT_ENABLED` passed into `LevelReactionMonitor`. Add `VALUE_REJECT_CONFIRMED` and `VALUE_BREAK` terminals. Add a third tracking pass for `tier=="C"` `vah`/`val` rows (distance-filtered/capped like naked) and force-evict previously-tracked value levels whose price is absent from the current cycle's value bins. Reuse the size-independent naked path; via `_is_value_level`, emit `VALUE_REJECT_CONFIRMED` on the hold/reject and `VALUE_BREAK` on the break. **Do NOT regime-gate the reject: emit it whenever it fires and attach `self._flow_regime` to the terminal payload as context** — the macro directive (which arms the trigger) and the micro (which weighs reversal-vs-continuation) do the judging. Let `VALUE_REJECT_CONFIRMED` populate `_last_confirmation` (exclude only `VALUE_BREAK` alongside the naked terminals). Map the `VALUE_REJECT` trigger to the terminal (scenario + recency + role-from-`ABOVE/BELOW`, ignore the `@VAH/@VAL` alias), and make `_eval_value_accept` yield to a fresh reject. Exclude both new terminals from the Telegram key-levels broadcast and `_WAKE_SCENARIOS`. Flag off ⇒ no value pass, no terminal, `last_confirmation` never carries them, the trigger never fires.

**(d) Flag / config.** `AIConfig.value_reject_enabled: bool = False` (`AI_VALUE_REJECT_ENABLED`), threaded into `LevelReactionMonitor` (`main.py:1334`). Dark ⇒ inert.

**(e) Acceptance / verification.** `tests/indicators/` + `tests/signals/`:
- Flag on: a `tier=C` VAH approached, flow-flips, price retreats ⇒ `VALUE_REJECT_CONFIRMED` in `get_state()["last_confirmation"]` (scenario/role/price + **`flow_regime` context present**); a break ⇒ `VALUE_BREAK`, `last_confirmation` not set to it.
- **Decision-6 regime independence:** the reject fires the same whether SVI is `TRENDING_LONG`, `DRIFT_SHORT`, or `NEUTRAL` (no suppression); the terminal carries the differing `flow_regime` string.
- Drift: tracked VAH at X, then VAH at X±N ⇒ old key evicted mid-interaction, single live key.
- `bias_tracker`: `VALUE_REJECT:ABOVE@VAH` fires only on a fresh reject at a `resistance` value level within 300s; concurrent `VALUE_ACCEPT:ABOVE@VAH` returns False when reject is fresh.
- Flag off: no value tracking; existing naked/S1-S6 tests unchanged.
- `tests/ai/test_prod_orchestrator_unchanged.py` green (no prompt surface touched). Verify + commit.

**(f) Risks + guardrail.** VAH/VAL drift orphans → force-evict-on-absence. Widened Tier-C guard admits `poc`/`hvn` → exact `frozenset({"vah","val"})`. Reject+accept co-fire → `_eval_value_accept` yields to fresh reject. **Migration: NONE** (`signals/level_reactions.py` `scenario` is `Column(Text)`; new scenario strings need no schema change).

---

## Phase 4 / P5 — Reversal-against-active-position surfacing

**(a) Goal.** DECISION SUPPORT: while a position is active (LAST TP not hit), surface an OPPOSING setup iff it clears the REVERSAL BAR, clearly LABELED as opposing the active trade; the trader decides. NEVER auto-close, NEVER hard-block. A weak opposing lean = WAIT (no noise). Uses Phase-A price-regime/MTF + balance + profit-taking context as reversal evidence.

**CODE vs PROMPT split (explicit).**
- **CODE (facts, deterministic):** read `get_active_signals()` filtered by instrument → most-recent ACTIVE = the active position; derive `last_tp_not_hit` (`next((t for t in targets if not t.get('hit')), None)`) + ladder progress; assemble a compact `<active_position>` fact block; inject it (flag-gated conditional kwarg). After parse, **mechanically LABEL** the emitted signal as reversal iff an active_position was injected AND `signal_type` opposes the active side (`signal['reversal_against_position']=True`). Telegram prefix reads that flag. These are all mechanical.
- **PROMPT (judgment, ambiguous):** the REVERSAL BAR discipline — surface an opposing setup ONLY if it clears a confirmed structural rejection or flow reversal AGAINST the position (VALUE_REJECT/S1 at a key level, absorption HELD against you, SVI flips TRENDING/DRIFT opposite, delta flip, program termination) + a named tight-invalidation anchor; a soft single confirmer opposing a live position = WAIT; the reversal stop is the REVERSAL BAR, NOT the active signal's stop (the position may already be partway to target); never auto-close, never hard-block. This is the same shape as the existing LOW-tier reversal-anchor (`trader_expert.md:144-167`) and Archetype E (`~579-591`), referenced by name.

**(b) Edit surfaces (verified, Zone E manifest 2026-07-01).**
- `ai/orchestrator.py:361` `_active_signals` — the in-memory registry (keyed by signal id; dicts carry `targets[*].hit`, `stop_loss`, `entry_price`, `status`, `signal_type`, `instrument`).
- `ai/orchestrator.py:2313-2314` `get_active_signals()` — filter source (ACTIVE only).
- `ai/orchestrator.py:2198-2221` — targets parsed as `{label,price,hit,source,tier}`; `last_tp_not_hit` is NOT a stored field — derive at inject time (first unhit). `check_signal_levels` (2316-2407) is the sole place `hit` flips (do not derive inside it — hot feed loop).
- `ai/orchestrator.py:843-849` — active-signal state is **confirmed absent** from `build_signal_prompt` today; add the injection here. Before the build call, when `AI_REVERSAL_SURFACING_ENABLED`, compute the active_position block for `instrument`; pass via the `specialist_panel`-style conditional-kwargs idiom.
- `ai/orchestrator.py:990-997` — after parse/veto/dedup and before/around `self._active_signals[signal['id']] = signal` (997): set `signal['reversal_against_position']=True` when an active_position was injected and `signal_type` opposes its side (deterministic label).
- `ai/prompt_builder.py:221-231` — insert the `<active_position>` block immediately after `{bias_status_block}` and before `<macro_brief>` (mirrors `_format_bias_status`: empty string ⇒ omitted ⇒ prod byte-identical). New keyword `active_position: str = ""` on `build_signal_prompt`.
- `ai/prompt_builder.py:246-252` — user-prompt assembly consumes the expanded `macro_section`.
- `ai/prompt_builder.py:1999-2021` `_format_bias_status` — **template** for a new `@staticmethod _format_active_position(active_signal: dict | None) -> str` (empty string when None; compact single XML element with side/entry/stop/`targets_hit`/`next_target` + the static reversal-bar discipline text).
- `signals/repository.py:136-182` `load_active_signals` / `:85-122` `update_signal_payload` — **no change** (`payload` is `Text`/JSON at `18-31`; `targets[*].hit` already persisted; `reversal_against_position` rides the same blob).
- `telegram/formatters.py:560-614` `format_signal` — extend the `prefix` logic (575): when `signal.get('reversal_against_position')`, `prefix = f'REVERSAL {signal_type} SIGNAL'` (else current). `format_signal_update` (618-631) needs no change.
- `config.py:261` — add flag.
- `skills/trader_expert.md` — **NOT edited** (judgment injected via the flag-gated block per Decision 11; references LOW Tier Emission Profile `144-167` and Archetype E `~579-591` by name).

**(c) BUILD PROMPT.** Gate on `AI_REVERSAL_SURFACING_ENABLED`. In `build_signal_prompt`, add a keyword-only `active_position: str = ""` and a `@staticmethod _format_active_position(active_signal)` modeled on `_format_bias_status`: empty string when None (prod byte-identical), else one compact `<active_position side=… entry=… stop=… targets_hit="k/n" next_target=…>` element whose inner text states the reversal-bar discipline — surface an OPPOSING setup only if it clears a confirmed structural rejection or flow reversal against the position plus a named tight-invalidation anchor; a soft single confirmer = WAIT; the reversal stop is the reversal bar (not the active signal's stop); this is decision support — never auto-close, never hard-block; weigh Phase-A price-regime/balance/profit-taking as reversal evidence; obey the LOW Tier Emission Profile. Splice it after the bias-status block and before `<macro_brief>`. In `generate_signal`, when the flag is on, call `get_active_signals()`, filter to `instrument`, take the most-recent ACTIVE as the active position, derive `last_tp_not_hit` (first unhit target) + ladder progress, render the block, and pass it via the conditional-kwargs idiom (guard empty `_active_signals` → no block). After the signal parses, set `signal['reversal_against_position']=True` iff an active_position was injected and the emitted `signal_type` opposes the active side. In `format_signal`, extend the prefix to a `REVERSAL {type} SIGNAL` tag when that flag is set. Do not add any GATE (context-only advisory, not a hard block); do not edit `trader_expert.md`, `repository.py`, or `check_signal_levels`.

**(d) Flag / config.** `AIConfig.reversal_surfacing_enabled: bool = False` (`AI_REVERSAL_SURFACING_ENABLED`). Dark ⇒ no `active_position` kwarg, `reversal_against_position` never set, formatter unchanged.

**(e) Acceptance / verification.**
- PromptBuilder test: `_format_active_position(None)` ⇒ `""`; `build_signal_prompt` with `active_position=""` byte-identical; with a value, one `<active_position>` element between `<bias_status>` and `<macro_brief>` carrying side/entry/stop/targets_hit/next_target + reversal-bar text.
- Orchestrator test: flag on + one ACTIVE LONG for the instrument with T1 hit, T2/T3 unhit ⇒ block reflects `targets_hit="1/3"`, `next_target=T2`; an emitted SHORT ⇒ `signal['reversal_against_position']=True`; an emitted LONG (add) ⇒ flag unset; empty `_active_signals` ⇒ no block, no label; flag off ⇒ no block, no label.
- Formatter test: `reversal_against_position` ⇒ `REVERSAL SHORT SIGNAL` prefix; absent ⇒ current prefix.
- `tests/ai/test_prod_orchestrator_unchanged.py` green, **no regen**. **Migration: NONE** (payload JSON). Verify + commit.

**(f) Risks + guardrail.** (1) Cold-boot: `_active_signals` empty between `check_signal_levels` and `generate_signal` → injection guards empty registry; `rehydrate_active_signals` runs at startup first. (2) Hot-loop cost → derive `last_tp_not_hit` at prompt-build time, never inside `check_signal_levels`. (3) Prompt length → one compact XML element, not prose. (4) Reversal stop ≠ active stop (position may be partway to target) → the block explicitly states the reversal stop is the reversal bar. (5) Label staleness if the active signal stops out before delivery → low risk (sub-second lag); label reflects generation-time state. (6) Over-firing NO_SIGNAL → context-only advisory, no hard gate (Decision: not a GATE 1 extension).

---

## Phase 5 / P3 — EMERGING advisory (LAST, most gated; decisions 7 + 8)

**(a) Goal.** Add an `EMERGING` flow-agreement state in the shadow fusion panel: one strongly-directional present leg, others NEUTRAL/absent/warming, none opposing, **AND NOT** exhausted per `_flow_quality` ⇒ `direction=LONG/SHORT`, **`vote=0` (advisory, non-counting)**, `agreement="EMERGING"`. Surfaces the earliest leading-leg lean to the shadow brain without moving `dimensions_aligned`. Rich A/B logging (decision 8).

**(b) CC2 dual-surface reality (mandatory read).** Prod counts flow dimensions **in the skill prompt** (`trader_expert.md:44-55` + `prompt_builder._dimensions_legend`) with `specialist_panel=''`; only the shadow orchestrator runs `fuse_panel` (`orchestrator.py:1364`, `:1599`). Because advisory `EMERGING` carries `vote=0`, the *counted* dimension is unchanged on **both** surfaces automatically — touching only `fusion.py` (shadow) keeps `test_prod_orchestrator_unchanged.py` green with **no regen**. The dual-surface edit + deliberate golden regen is required **only at promotion** (deferred).

**(c) Edit surfaces (verified, v1 §P3 + decision-7 hook).**
- `ai/specialists/fusion.py:91-103` `FlowVote` — add `EMERGING` to the `agreement` docstring enum (no field changes).
- `ai/specialists/fusion.py:167-213` `fuse_flow_vote` — add keyword `emerging_enabled: bool = False`; when False, byte-identical to today. When True, after the COHERENT (206-208) and INTERNAL_DISAGREE (210-211) checks, the remaining "≥1 directional present sign, no opposing, ≥1 NEUTRAL/absent leg" case becomes `EMERGING` with `direction`=shared non-zero sign and `vote=0` — **UNLESS decision-7 exhaustion applies**: if `_flow_quality(findings)` (216-233) is `HERDING`/`FADING`/SVI `ABSORBING`, fall through to INCONCLUSIVE (an exhausted lean is late, not early). Pure-NEUTRAL stays INCONCLUSIVE.
- `ai/specialists/fusion.py:316-329` `side_tally`/`dimensions_aligned` — **no edit** (`vote=0` never increments; the integer floor + `validate_directive` untouched).
- `ai/specialists/fusion.py:355-358` `<flow_vote>` render — when `agreement=="EMERGING"` add `advisory="true"` (keep `direction`/`vote="+0"`).
- `ai/orchestrator.py:1364, :1599` — thread `emerging_enabled` into `fuse_flow_vote` (via `fuse_panel`) at both shadow sites; prod never calls `fuse_panel`.
- Decision 8 logging — extend the existing `staging_fusion_panel` write with direction + timestamp + subsequent-COHERENT + resulting-signal link (locate the staging write near the shadow `fuse_panel` sites; no schema change if the row already carries a JSON/Text payload — else append to the existing payload blob, **no migration**).
- `config.py:261` — add flag.

**(d) BUILD PROMPT.** Add `emerging_enabled: bool = False` to `fuse_flow_vote`; when True, after the coherent-unanimity and opposing-sign checks, if ≥1 present healthy leg is directional, none oppose, ≥1 leg is NEUTRAL/absent, AND `_flow_quality` is not HERDING/FADING/ABSORBING, return a FlowVote with the leading direction, `vote=0`, `agreement="EMERGING"`; otherwise fall through to INCONCLUSIVE exactly as today. Render `advisory="true"` on `<flow_vote>` for EMERGING. Do not touch `side_tally`, `dimensions_aligned`, `validate_directive`, `<fusion>`, `_COLLINEARITY_LEGEND`, `_dimensions_legend`, or `trader_expert.md`. Thread `AI_FLOW_EMERGING_ENABLED` into both `fuse_panel` sites; log each EMERGING event to `staging_fusion_panel` with direction, timestamp, follow-through-to-COHERENT, and any resulting-signal link. Flag off ⇒ today's output exactly.

**(e) Flag / config.** `AIConfig.flow_emerging_enabled: bool = False` (`AI_FLOW_EMERGING_ENABLED`). Dark ⇒ INCONCLUSIVE ⇒ shadow + prod byte-identical.

**(f) Acceptance / verification.** `tests/ai/test_prod_orchestrator_unchanged.py` green **before AND after, no golden regen** (load-bearing). `fusion.py` unit tests: flag off ⇒ one-directional-leg + one-NEUTRAL ⇒ INCONCLUSIVE `vote=0`; flag on same inputs ⇒ EMERGING `direction`/`vote=0`; **exhaustion**: flag on but `_flow_quality` HERDING/FADING/ABSORBING ⇒ INCONCLUSIVE (suppressed); opposing legs ⇒ INTERNAL_DISAGREE; all-NEUTRAL ⇒ INCONCLUSIVE; COHERENT unchanged; assert `dimensions_aligned` identical flag-off vs flag-on for every case; `render_panel_block` emits `advisory="true"` only for EMERGING; both `fuse_panel` sites produce EMERGING identically. Verify + commit.

**(g) Risks + guardrail.** Single leg loosens the filter → `vote=0` non-counting + exhaustion filter + dark flag + shadow-only. Silent prod divergence (CC2) → golden green-no-regen tripwire; dual-surface edit deferred to promotion.

---

## Risk table

| Risk | Phase | Mitigation / guardrail |
|---|---|---|
| Rename couples accessor to squeeze internals; breaks `orchestrator:1195` | CC1 | Freeze `_squeeze_watch_*` + `BiasStatus`; additive accessor; parity test + squeeze suite |
| 24h returns cold (BarSeries maxlen 960 < 1440) | A | `BARS_LOOKBACK_HOURS=25` co-req at flip; graceful `n/a`; 12h works at 16h |
| Returns-only rows leak delta semantics into `DeltaUpdate`/DB | A | Computed only in `get_state` path; delta keys omitted; `DeltaUpdate` identity asserted |
| Price vs flow DRIFT/TRENDING conflation | A | Distinct `price_regime`/UP-DOWN vs `flow_regime`/LONG-SHORT; stack labeled "displacement axis" |
| ARMED_SETUP re-emit storm / shadow double-emit | P1 | Dedup on `armed_at`; `self._specialist_runtime is None` gate; only `main.py:4293` consumes |
| Kwarg leak breaks prod byte-identity | A/P2/P5 | Conditional-kwargs idiom + `_RecordingPromptBuilder` + golden hashes |
| Hunt becomes confirmation bias | P2 | Armed-dir-only, TTL-bounded, opposing-flip disarm, gates unchanged, LOW-tier ceiling |
| VAH/VAL drift orphans; Tier-C over-admits | P4 | Force-evict-on-absence; exact `frozenset({"vah","val"})` |
| Reject fires against operator intent (no code gate) | P4 | By design (Decision 6) — regime surfaced as context; macro arms, micro weighs |
| Cold-boot empty `_active_signals`; hot-loop derivation cost | P5 | Guard empty registry; `rehydrate_active_signals` first; derive at build time only |
| Reversal stop inside already-hit ladder | P5 | Block states reversal stop = reversal bar, not active stop |
| Over-firing NO_SIGNAL from reversal context | P5 | Context-only advisory, not a GATE |
| Single leg loosens noise filter; CC2 silent divergence | P3 | `vote=0` non-counting + exhaustion filter; golden green-no-regen tripwire |

## Files / env / rules touched

**Backend/code:** `signals/bias_tracker.py` (CC1, P4) · `indicators/delta/price_regime.py` **(new, A)** · `indicators/delta/tracker.py` (A) · `ai/prompt_builder.py` (A, P2, P5) · `ai/orchestrator.py` (A, P1, P2, P5, P3) · `ai/specialists/fusion.py` (P3) · `indicators/liquidity/level_reaction.py` (P4) · `telegram/formatters.py` (P1, P5) · `main.py` (A ctor, P1 emit, P4 ctor + broadcast exclusion) · `config.py` (all phases). **Unchanged (verified):** `ai/context_engine.py`, `feeds/bars/config.py`, `feeds/bars/returns.py`, `signals/repository.py`, `skills/trader_expert.md`, `skills/specialists/cumulative_delta.md`, `tracker.TIMEFRAMES`, `main._DELTA_TIMEFRAME_SECONDS`, `_delta_backfill_needed`, reward-floor tables.
**New tests:** `tests/indicators/` (A classifier + tracker, P4 monitor) · `tests/signals/` (CC1, P4 bias) · `tests/ai/` (P1 orchestrator, P2 prompt, P5 orchestrator/prompt/formatter, P3 fusion); `tests/ai/test_prod_orchestrator_unchanged.py` re-run every phase (green, no regen).
**Env flags (all `AIConfig`, `env_prefix="AI_"`, dark default):** `AI_PRICE_REGIME_ENABLED`, `AI_ARMED_SETUP_ENABLED`, `AI_ARMED_SETUP_MIN_P` (0.55), `AI_HUNT_DIRECTIVE_ENABLED`, `AI_VALUE_REJECT_ENABLED`, `AI_REVERSAL_SURFACING_ENABLED`, `AI_FLOW_EMERGING_ENABLED`. Co-req at Phase-A flip: `BARS_LOOKBACK_HOURS=25`. CC1 has no flag.
**Rules/skills:** none edited this sprint (Decision 11). `trader_expert.md` + `_dimensions_legend` edited only at the deferred P3 CC2 promotion.
**Migrations:** NONE. `level_reactions.scenario` is `Column(Text)`; P5/P3 new fields ride existing JSON/Text payload blobs. Verify + auto-commit per phase.

## Decisions still to confirm

1. **Per-window threshold magnitudes (Decision 12) are PROVISIONAL** — calibrate from real per-window `|return|` distributions (backfill `minute_bars`, set drift/trend ≈ ~60th/~80th pct per window). Current seed: 30m/1h 20/40 · 4h/8h 30/60 · 12h 40/80 · 24h 60/120.
2. **Vol-relative source later** — config is shaped for it; migrating the threshold *source* to ATR / % of price (and per-instrument `ProductSpec` under multi-symbol) is deferred, no rework expected.
3. **Regime TF set** — locked to 30m/1h/4h/8h/12h/24h; `5m/10m/15m` excluded from the regime axis (confirm you do not also want a noisy sub-30m regime read).
4. **Price-regime direction labels** — locked to UP/DOWN (`price_regime`) vs flow LONG/SHORT (`flow_regime`); confirm the naming.
5. **P5 active-position selection** — most-recent ACTIVE signal for the instrument is treated as "the position"; confirm behavior when multiple ACTIVE signals of mixed side coexist.
6. **P5 reversal labeling** — `reversal_against_position` (bool) set deterministically when the emitted side opposes the injected active side; confirm the Telegram prefix wording (`REVERSAL {type} SIGNAL`).
7. **Phase-A/P5 judgment placement** — this sprint injects judgment via flag-gated blocks and keeps `trader_expert.md` byte-frozen (Decision 11); confirm you do not instead want the reasoning promoted into `trader_expert.md` now with a deliberate golden-hash regen.
8. **`BARS_LOOKBACK_HOURS=25` at Phase-A flip** — confirm the operator sets it (vs raising the default, which this plan deliberately avoids to keep prod dark).