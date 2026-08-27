# Signal-Pipeline Anticipatory Sprint — Per-Phase Go-Live Review Guide

**Branch:** `sprint/anticipatory-signal-pipeline` · **Base:** `074374a` · **Head:** `8b57349`
**Worktree:** `C:/Users/Tatenda Bwerinofa/Projects/booksmart-sprint`
**Plan of record:** `docs/archive/signal-pipeline-anticipatory-sprint-plan.md` (consolidated build-ready plan, 2026-07-01)
**Sprint size:** 12 commits · 29 files · **+3768 / −67** lines · 7 phases + 1 branch-review pass
**Purpose of this doc:** a reviewer's map for the go-live decision. Each phase has **Files touched · What it implements · Decisions applied · Env flag + dark behavior · Test coverage · Go-live scrutiny points.** Everything ships **dark by default**; read the scrutiny points before flipping any flag.

---

## ⚠️ OPEN ITEM (read first) — Decision-8 EMERGING A/B logging is INCOMPLETE

The Decision-8 "rich A/B logging" for the EMERGING flow state is **partial**, and this is a known, accepted gap — **not a blocker** because the whole EMERGING path is shadow-only and dark by default.

- **What is persisted at event time:** only (a) an `advisory: true` marker written into the existing `staging_fusion_panels.flow_vote` JSON blob (no migration), and (b) a greppable `logger.info("EMERGING flow advisory (P3): …")` breadcrumb. That is the entire synchronous write.
- **What is NOT persisted:** the follow-through outcome (`FOLLOWED_THROUGH` / `REVERSED` / `PENDING`) and the resulting-signal link are **derive-on-read** via `repository.reconstruct_emerging_ab_outcomes()` (added late, in the branch-review commit `8b57349` — *not* the original P3 `aec692a`). It walks the ledger forward from each EMERGING row to the earliest later `COHERENT` row to classify follow-through, and joins the EMERGING row's own `cycle_id` to `staging_signals` for the "resulting signal."
- **Why the resulting-signal join is usually `None`:** an EMERGING lean is by construction a `vote=0` non-counting state where the flow trio has **not** cohered, so that same cycle almost never emits a counted signal — `_resulting_signal_code(db, cycle_id)` therefore usually returns `None`. It also joins on the *EMERGING* cycle, not the later *COHERENT* follow-through cycle, so even the conceptual "signal this lean produced" is not what the join returns.
- **Net:** the decision-8 outcome is *reconstructable offline* but not *logged*. Fine for a shadow A/B readout; flagged here so nobody mistakes the breadcrumb for a complete A/B ledger. **Non-blocking; leave as an open follow-up.**

---

## 🔴 THE HEADLINE: "byte-identical until flipped" was DELIBERATELY reversed (Decision 7) — and prod is DOWN

The plan's stated **non-negotiable** was: every phase golden-hash frozen, **no regen**, prod prompt byte-identical until a flag flips. During the sprint that invariant was **intentionally abandoned for the JUDGMENT text**, per **Decision 7 (promote judgment into `trader_expert.md`)**, on the explicit grounds that **production is currently down**, so there is no live prompt to keep stable. This is the single most important thing for a reviewer to internalize:

**System prompts are NO LONGER byte-identical to pre-sprint, and the change is ALWAYS ON (not flag-gated):**

| Golden hash | Changed vs pre-sprint? | Cause | Always-on or fixture-only? |
|---|---|---|---|
| `_GOLDEN_SIGNAL_SYS` (micro system = `trader_expert.md`) | **YES** | Phase A (framework 1b price-regime), P5 (reversal-against-position discipline), P3 (EMERGING interpretation) | **ALWAYS ON** — skill loaded every micro call, no flag gates it |
| `_GOLDEN_BRIEF_SYS` (macro system = `market_macro.md`) | **YES** | P4-fix (`VALUE_REJECT:<ABOVE\|BELOW>@<VAH\|VAL>` added to Contract-2 grammar) | **ALWAYS ON** — skill loaded every macro call |
| `_GOLDEN_BRIEF_USR` (macro user) | hash changed, but **dark-mode render unchanged** | golden **test fixture** enriched to carry price-regime + VALUE_REJECT facts | **fixture-only** — dark-flag prod user prompt is still byte-identical |
| `_GOLDEN_SIGNAL_USR` (micro user) | hash changed, but **dark-mode render unchanged** | same fixture enrichment (stack line + `flow_regime` render) | **fixture-only** — dark-flag prod user prompt is still byte-identical |

**Two consequences a reviewer must not miss:**

1. **The two SYSTEM prompts changed unconditionally.** When prod restarts, every micro call carries the new `trader_expert.md` (price-regime MTF reading + reversal-against-position discipline + EMERGING interpretation) and every macro call carries the new `market_macro.md` grammar — **regardless of whether any `AI_*` flag is on.** Each addition is authored to be self-inert when its fact is absent (e.g. framework 1b says *"present ONLY when the classifier is live (absent ⇒ skip this framework)"*; the VALUE_REJECT token stays unused unless the reject machinery arms it), but the instruction tokens are physically present in every prompt, so **some behavioral drift with all flags dark is possible.** This is the primary go-live exposure.
2. **`tests/ai/test_prod_orchestrator_unchanged.py` no longer means "identical to pre-sprint."** Its four hashes were deliberately re-pinned per phase; branch-review Finding 1 rewrote the stale *"pre-sprint bytes"* docstrings to state the regen provenance. A green run now proves "unchanged vs the **post-sprint** baseline," **not** "unchanged vs before the sprint." Do not read green here as "prod prompt is untouched."

> Note the internal inconsistency by design: **P2 (HuntDirective) and P5's `<active_position>` FACT block** were kept as flag-gated *dynamic* blocks (Decision 11 — dark ⇒ byte-identical, no regen), while **the JUDGMENT prose** for the same features was promoted permanently into the skill (Decision 7 — always-on, deliberate regen). So the sprint runs *both* strategies at once: dynamic facts, static judgment.

---

## Commit / phase / flag overview

| Order | Commit | Phase | New env flag (dark default) | Skill edit? | Golden regen? |
|---|---|---|---|---|---|
| 1 | `6b104ba` | CC1 DirectionalWatch | none (read-only) | no | no |
| 2 | `b64d011` | A PRICE-REGIME | `AI_PRICE_REGIME_ENABLED` (+ co-req `BARS_LOOKBACK_HOURS=25`) | **yes** `trader_expert.md` | **yes** SIGNAL_SYS + USR fixtures |
| 3 | `73c7277` | P1 ARMED_SETUP | `AI_ARMED_SETUP_ENABLED`, `AI_ARMED_SETUP_MIN_P=0.55` | no | no |
| 4 | `f0851a6` | P2 HuntDirective | `AI_HUNT_DIRECTIVE_ENABLED` | no | no |
| 5 | `23e311d` (+`2ed44fc`,`aa9906c`) | P4 VALUE_REJECT | `AI_VALUE_REJECT_ENABLED` | **yes** `market_macro.md` (fix) | **yes** BRIEF_SYS + USR fixtures (fix) |
| 6 | `5f0e407` | P5 reversal surfacing | `AI_REVERSAL_SURFACING_ENABLED` | **yes** `trader_expert.md` | **yes** SIGNAL_SYS |
| 7 | `aec692a` (+`2021407`,`1e4b059`) | P3 EMERGING | `AI_FLOW_EMERGING_ENABLED` | **yes** `trader_expert.md` | **yes** SIGNAL_SYS |
| 8 | `8b57349` | Branch-review fixes | — | no | re-verified |

All flags live on `AIConfig` (`config.py`, `env_prefix="AI_"`) and default `False`. **No DB migrations** anywhere — all new state rides existing `Text`/JSON columns.

---

## Phase 0 / CC1 — DirectionalWatch primitive (`6b104ba`)

**Files touched:** `signals/bias_tracker.py` (+56); `tests/signals/__init__.py` (new), `tests/signals/test_directional_watch.py` (+188).

**What it implements:** a frozen `DirectionalWatch{direction, source_trigger, armed_at, ttl}` dataclass plus a read-only accessor `BiasStatusTracker.current_directional_watch(now=None)` that projects the existing private `_squeeze_watch_*` state into it, returning `None` when unarmed or past `SQUEEZE_WATCH_TTL_MINUTES` (180). Pure additive read projection so P1 and P2 consume one primitive instead of reaching into squeeze internals.

**Decisions applied:** foundation only. Additive/behavior-preserving: `BiasStatus` shape frozen, `_squeeze_watch_*` field names frozen (orchestrator reads them directly), `evaluate()` control flow untouched, emits nothing.

**Env flag + dark behavior:** **none** — read-only refactor, prod byte-identity guaranteed by construction (no prompt/emit surface touched).

**Test coverage:** 12 tests — arm LONG/SHORT, TTL boundary (`>` strict: a watch exactly at TTL is still live) + expiry, opposing-flip disarm, explicit-`NONE`-while-armed carry, read-only non-mutation, frozen immutability.

**Go-live scrutiny points:**
- TTL math must mirror `orchestrator._current_squeeze_watch` **exactly** (strict `>`, not `>=`) — the accessor and the orchestrator's own read must agree at the boundary or an armed watch could be seen live by one and dead by the other. The boundary test covers this; confirm it stays green.
- The accessor is deliberately **non-mutating** — the real TTL disarm still happens inside `evaluate()`/`_with_squeeze_exposure` on the next cycle. Nothing here should ever be allowed to clear watch state.

---

## Phase A / PRICE-REGIME — delta-returns MTF displacement classifier (`b64d011`)

**Files touched:** `indicators/delta/price_regime.py` (**new**, +60); `indicators/delta/tracker.py` (+66); `ai/prompt_builder.py` (+29); `ai/orchestrator.py`; `config.py` (+7); `main.py` (+1); **`skills/trader_expert.md` (+10)**; `tests/indicators/test_price_regime.py` (+257), `tests/ai/test_price_regime_prompt.py` (+104), `tests/ai/test_prod_orchestrator_unchanged.py` (regen).

**What it implements:** a per-window PRICE/DISPLACEMENT regime axis. `classify_price_regime(returns_points, window_name)` maps net `returns_points` to `BALANCED` / `DRIFT_{UP|DOWN}` / `TRENDING_{UP|DOWN}` via a per-window drift/trend ladder (`PRICE_REGIME_THRESHOLDS`: 30m/1h 20/40 · 4h/8h 30/60 · 12h 40/80 · 24h 60/120), returning `None` off-ladder (5m/10m/15m) or when returns are absent. `DeltaTracker` gains a `price_regime_enabled` flag and a `RETURNS_ONLY_TIMEFRAMES={12h,24h}` constant **deliberately not in `TIMEFRAMES`** (no deque, no cumulative delta — returns-only). `_compute_state(include_price_regime=…)` is driven `True` **only from `get_state`**, never from `_emit_delta_update`, so `DeltaUpdate`/DB metrics are byte-identical. The `<delta>` prompt section renders a "Price regime (displacement axis)" stack line between the Returns and Timeframes lines only when ≥1 window is tagged, and strips the `price_regime` key + returns-only rows from the Timeframes JSON dump.

**Decisions applied:**
- **#7 (promote judgment into `trader_expert.md`) — APPLIED HERE, diverging from the plan's Decision 11.** The MTF shape-reading rules (ALIGNED / DIVERGENT / NESTED / PROFIT-TAKING / BALANCE-AFTER-TREND) were promoted **permanently** into the skill as "### 1b. Price Regime," **not** a flag-gated block. `_GOLDEN_SIGNAL_SYS` was deliberately regenerated. This is always-on prose (see headline).
- Decision 10 (orthogonal axes): price axis uses `price_regime`/UP-DOWN, kept distinct from SVI `flow_regime`/LONG-SHORT; the skill explicitly says never to merge them.
- Decisions 12/13 (provisional thresholds; 12h/24h returns-only, context-path-only).

**Env flag + dark behavior:** `AI_PRICE_REGIME_ENABLED` (default `False`). Dark ⇒ no classification, no 12h/24h rows, no stack line, no user-prompt change. **Co-requisite at flip:** `BARS_LOOKBACK_HOURS=25` for 24h coverage (else 24h renders `n/a` gracefully). Note the always-on skill framework 1b is present even when dark, but self-guards ("absent ⇒ skip this framework").

**Test coverage:** classifier boundary cases per window (19.9→BALANCED, 20→DRIFT, 40→TRENDING, signs), `None`/off-ladder → `None`; tracker flag on/off with `_emit_delta_update`/`DeltaUpdate` identity asserted both ways; prompt stack-line render + Timeframes-JSON-strip; golden re-pinned (SIGNAL_SYS from the skill; BRIEF_USR/SIGNAL_USR from the fixture carrying a tagged tf).

**Go-live scrutiny points:**
- **The always-on `trader_expert.md` framework 1b** (see headline) — this is the first of three skill promotions and the reason `SIGNAL_SYS` differs from pre-sprint. Confirm the self-guard ("skip when the line is absent") actually holds when the flag is dark; the fact-render is flag-gated but the judgment prose is not.
- **Returns-only isolation:** the entire premise that DB/event-bus metrics stay identical rests on `include_price_regime` never being `True` on the `_emit_delta_update` path. The identity test is the tripwire — verify it exercises both the emit path and the get_state path.

---

## Phase 1 / P1 — ARMED_SETUP advisory (`73c7277`)

**Files touched:** `ai/orchestrator.py` (+99); `telegram/formatters.py` (+49); `main.py` (+17); `config.py` (+6); `tests/ai/test_armed_setup.py` (+242), `tests/test_telegram_formatters.py` (+41).

**What it implements:** on a fresh `DirectionalWatch` arm-edge, `_maybe_stash_armed_setup` stashes one **non-executable** Telegram advisory payload (watched direction + `source_trigger`, `primary_p`, primary bias, each `Alt` as an "IF activation → flips bias p=…" line, `invalidation`), drained by the main loop via `consume_pending_armed_setup()` after `generate_signal` and broadcast to the briefs thread (=3). De-dup is a scalar `_last_emitted_armed_watch_at` compared against `watch.armed_at` (re-arm = new `armed_at` = new advisory; also absorbs a watch carried mid-TTL across restarts). Alt/invalidation tokens are normalized back to canonical Contract-2 vocabulary via `bias_tracker._trigger_token`.

**Decisions applied:** gate is `primary_p ≥ AI_ARMED_SETUP_MIN_P` (0.55), no per-alt floor; Telegram-only, in-memory, no table. **Notable correction vs plan:** the prod discriminator is `self._specialist_runtime is None`, **not** the plan's `macro_brief_override is None` — the plan's v1 gate predates the specialist-always-on promotion and would have suppressed *every* prod emission (the sole live loop calls `generate_signal` *with* a `macro_brief_override`). The stash is wrapped in a defensive `try/except` so an advisory failure never aborts signal generation.

**Env flag + dark behavior:** `AI_ARMED_SETUP_ENABLED` (default `False`), `AI_ARMED_SETUP_MIN_P=0.55`. Dark ⇒ payload never stashed. No prompt surface touched (golden green, no regen).

**Test coverage:** flag on + arming with `primary_p ≥ floor` ⇒ one arm-edge payload; same `armed_at` next cycle ⇒ `None`; flag off / below floor / shadow (`_specialist_runtime` set) ⇒ `None`; formatter renders the non-executable title + conditional map.

**Go-live scrutiny points:**
- **Prod-discriminator correctness:** the `_specialist_runtime is None` gate is the *only* thing preventing the disconnected specialist shadow from double-emitting the advisory to operators. Confirm the live signal loop's orchestrator has `_specialist_runtime is None` and the shadow does not — this replaced the plan's documented gate, so it is worth an explicit eyes-on.
- **Non-executable framing:** the card must be unmistakably "ARMED SETUP — WATCHING {DIR} / Not a trade signal." Confirm the formatter copy so operators never read an arm-edge advisory as an entry.

---

## Phase 2 / P2 — HuntDirective (`f0851a6`)

**Files touched:** `ai/orchestrator.py` (+79); `ai/prompt_builder.py` (+11); `config.py` (+7); `main.py` (+1); `tests/ai/test_hunt_directive.py` (+270).

**What it implements:** when a `DirectionalWatch` is armed LONG/SHORT within TTL, `_maybe_build_hunt_directive` renders a static `<hunt_directive direction="…">` priming block that `build_signal_prompt` splices between `<bias_status>` and `<macro_brief>`. The block tells the micro to actively score the armed-direction entry, report preconditions met/missing, and permits a **LOW-tier emission in the armed direction only** on a single durable dimension with a named trigger anchor — while explicitly holding GATE 1/4/4b/5/6/7 unchanged and disarming on an opposing terminal or a bias flip.

**Decisions applied:** **Decision 11 preserved** — this is a *dynamic* flag-gated block via the conditional-kwargs idiom; `trader_expert.md` untouched; goldens **not** regenerated (empty kwarg ⇒ prompt byte-identical). The render references the skill's existing "## LOW Tier Emission Profile" and GATE sections by name rather than duplicating them. Defensive `try/except` so the priming block never aborts signal generation.

**Env flag + dark behavior:** `AI_HUNT_DIRECTIVE_ENABLED` (default `False`). Dark ⇒ `""` ⇒ no kwarg ⇒ signal prompt byte-identical. Prompt-only mutation, so no `_specialist_runtime` discriminator needed — the flag gate suffices.

**Test coverage:** splice byte-identity (default & `hunt_directive=""`) + placement between `<bias_status>` and `<macro_brief>`; rendered LONG/SHORT content (armed direction, preconditions, "gates unchanged," "opposing terminal/flip disarms"); arming matrix (dark/unarmed/armed/past-TTL/opposing-flip); e2e forward+omit through `generate_signal`.

**Go-live scrutiny points:**
- **Confirmation-bias containment:** the hunt is armed-direction-only, TTL-bounded (≤180 min), disarms on opposing flip, keeps all GATEs in force, and ceilings at LOW tier. Confirm the block copy actually says "output NO SIGNAL; never force the armed side" and that the disarm-on-opposing-terminal language is present — this is the guardrail against the hunt suppressing a legitimate reversal.
- Because this one *is* dynamic (unlike Phase A/P5 judgment), verify the conditional-kwarg idiom leaks no kwarg when dark — the golden test is the tripwire.

---

## Phase 3 / P4 — VALUE_REJECT + ephemeral VAH/VAL value levels (`23e311d` + `2ed44fc` + `aa9906c`)

**Files touched:** `indicators/liquidity/level_reaction.py` (+120, then fixes); `signals/bias_tracker.py` (+39); `signals/trigger.py` (+2); `main.py` (+14); `config.py` (+9); **`skills/market_macro.md` (+1, in fix `2ed44fc`)**; `ai/prompt_builder.py` (+7, fix); `tests/indicators/test_value_reject.py` (+321), `tests/signals/test_value_reject_bias.py` (+167), `tests/test_level_reaction.py` (+25).

**What it implements:** VAH/VAL as an ephemeral value-level class in the level-reaction monitor. A third tracking pass admits `tier=="C"` `vah`/`val` rows (distance-filtered/capped like the naked pass), force-evicts drifted value keys mid-interaction (price absent from the current cycle's value bins), and routes the size-independent naked hold/break path via `_is_value_level` to two new terminals: `VALUE_REJECT_CONFIRMED` (hold/reject) and `VALUE_BREAK` (break). `VALUE_REJECT_CONFIRMED` populates `_last_confirmation` (carrying `flow_regime` + evidence); `VALUE_BREAK` is excluded alongside the naked pair. `bias_tracker` maps a `VALUE_REJECT:<ABOVE|BELOW>@<VAH|VAL>` trigger to the terminal (role-aware: ABOVE→resistance, BELOW→support, 300s recency, `@VAH/@VAL` alias ignored) and makes `_eval_value_accept` yield to a fresh reject at the same edge. Both terminals are excluded from the Telegram key-levels broadcast and `_WAKE_SCENARIOS` (backend-only, still persisted).
- **Fix `2ed44fc`:** clears stale `block_size_at_track` when a confluence level refreshes to a pure Tier-C value edge (so `_is_naked` routes correctly); adds the `VALUE_REJECT` token to `market_macro.md` Contract-2 grammar (**this is the always-on macro-system change** → BRIEF_SYS regen); renders `last_confirmation.flow_regime` on the `<level_reaction>` line.
- **Fix `aa9906c`:** scopes `flow_regime`+evidence in `last_confirmation` to the `VALUE_REJECT_CONFIRMED` terminal **only** — a real leak fix so S1–S6 / absorption confirmations stay byte-identical (no `flow_regime` key ⇒ no `regime:` render), restoring the dark-default contract.

**Decisions applied:**
- **#6 (relaxed regime → fact) — APPLIED.** The v1-locked SVI-regime *suppression* of the reject was **dropped**; `level_reaction` now emits `VALUE_REJECT_CONFIRMED` **whenever it fires, irrespective of SVI regime**, and attaches `self._flow_regime` to the terminal payload as context. Judgment (reversal vs continuation) is left to the macro (which arms the trigger) and the micro (which weighs it). The code got *simpler* (suppression branch removed).
- Decision 4/5 (match rules; `VALUE_BREAK` is data-collection-only, excluded from `last_confirmation`). No migration (`level_reactions.scenario` is `Column(Text)`).

**Env flag + dark behavior:** `AI_VALUE_REJECT_ENABLED` (default `False`), threaded into `LevelReactionMonitor`. Dark ⇒ no value-tracking pass, no terminal, `last_confirmation` never carries them, the trigger never fires. **But** the `market_macro.md` grammar token is always-on (present even when dark; the brief model simply won't emit it unless armed).

**Test coverage:** flag on ⇒ VAH approach + flow-flip + retreat ⇒ `VALUE_REJECT_CONFIRMED` in `last_confirmation` with `flow_regime` context; break ⇒ `VALUE_BREAK`, not stored; **regime independence** (fires the same under `TRENDING_LONG` / `DRIFT_SHORT` / `NEUTRAL`); drift-eviction (single live key); bias-tracker role-match + recency + mutual-exclusion with `VALUE_ACCEPT`; confluence→pure-value downgrade regression; the `aa9906c` non-value-confirmation test locking that S1 carries neither `flow_regime` nor evidence.

**Go-live scrutiny points:**
- **The `flow_regime` leak fix (`aa9906c`) is the load-bearing one for dark-default safety.** Before it, a non-empty SVI regime would have stamped `flow_regime` onto *non-value* S1–S6 confirmations, changing the `<level_reaction>` render even with the flag off. Confirm the scoping is terminal-specific and the regression test drives an S1 under a non-empty regime.
- **`market_macro.md` grammar is always-on** (BRIEF_SYS changed) — the macro model can now legally emit a `VALUE_REJECT` trigger even with the flag dark; the reject just never confirms downstream. Confirm that an emitted-but-unarmed `VALUE_REJECT` trigger degrades harmlessly (no confirmation, no `last_confirmation`).

---

## Phase 4 / P5 — Reversal-against-active-position surfacing (`5f0e407`)

**Files touched:** `ai/orchestrator.py` (+~150); `ai/prompt_builder.py`; `telegram/formatters.py`; `config.py`; **`skills/trader_expert.md`** ("## Reversal Against an Active Position"); `main.py`; `signals/repository.py` (`_persist_signal_mutation` used); `tests/ai/test_reversal_surfacing.py` (+386), formatter prefix tests.

**What it implements (facts vs judgment split):**
- **CODE (facts):** `_select_active_position(instrument)` picks the most-recent **ACTIVE** LONG/SHORT signal on the instrument **with ≥1 unhit target** (a fully-hit or target-less ladder = closed position ⇒ excluded); `_signal_recency_key` gives a UTC-safe emission-time sort (malformed/naive timestamps floor to `datetime.min` UTC). `_maybe_build_active_position` renders a compact `<active_position side=… entry=… stop=… targets_hit="k/n" next_target=…>` FACT block via the `PromptBuilder._format_active_position` staticmethod, injected through the conditional-kwargs idiom (after `<hunt_directive>`, before `<macro_brief>`). After parse, if an active_position was injected **and** the emitted `signal_type` opposes the active side, the code deterministically sets `signal['reversal_against_position']=True`; `format_signal` then prefixes the Telegram card `REVERSAL {type} SIGNAL`.
- **JUDGMENT (prompt):** the reversal-bar discipline (surface an opposing setup only on a confirmed structural rejection / flow reversal against the position + a named tight-invalidation anchor; a soft single confirmer = WAIT; the reversal stop is the reversal bar, not the active stop; decision support — never auto-close, never hard-block).

**Decisions applied:**
- **#5 (new-opposite-signal-invalidates-prior) — APPLIED (beyond the written plan).** On a labeled reversal emission, `_invalidate_opposing_active_signals(instrument, new_side, now)` sets each prior opposite-side ACTIVE signal `status="INVALIDATED"`, **persists** it (via `_persist_signal_mutation`, so a restart won't rehydrate it ACTIVE and resume crossing levels), and **publishes a `SignalUpdated(update_type="REVERSED")` event** (reusing the existing update broadcast + its LOW-tier gate).
- **#7 (promote judgment into `trader_expert.md`) — APPLIED.** The reversal discipline prose is in the skill (always-on); `_GOLDEN_SIGNAL_SYS` deliberately regenerated. The `<active_position>` **FACT** block, by contrast, stays dynamic/flag-gated (Decision 11).

**Env flag + dark behavior:** `AI_REVERSAL_SURFACING_ENABLED` (default `False`), threaded into the prod orchestrator only (shadows dark). Dark ⇒ no `active_position` kwarg, `reversal_against_position` never set, formatter prefix unchanged, no invalidation. Prompt-only + label mutation ⇒ flag gate alone suffices (no `_specialist_runtime` discriminator). Skill prose is always-on regardless.

**Test coverage:** `_format_active_position(None)` ⇒ `""`; byte-identity with empty kwarg; one `<active_position>` element carrying `targets_hit="1/3"`/`next_target=T2`; emitted SHORT vs active LONG ⇒ `reversal_against_position=True` **and** prior LONG invalidated + REVERSED surfaced; emitted LONG (add) ⇒ flag unset; empty `_active_signals` ⇒ no block/label; formatter prefix on/off.

**Go-live scrutiny points (HIGH PRIORITY):**
- **`_invalidate_opposing_active_signals` does NOT close the trader's real position — confirm this reading.** It mutates BookSmart's **internal signal-ledger record** (`status="INVALIDATED"`, persisted) and emits a `REVERSED` surfacing event. It sends **no broker order, no exit, no auto-close** — the docstring states *"Never auto-manages price."* This is consistent with the decision-support framing: the effect is (a) BookSmart stops tracking/target-checking the invalidated signal and won't rehydrate it ACTIVE on restart, and (b) the operator is *notified* via REVERSED. **The trader's actual position is untouched and must be managed manually.** The word "INVALIDATED" is about the signal record, not the position — verify no code path turns this into an execution. This is the #1 thing to eyeball before flipping the flag.
- **Selection semantics under mixed-side coexistence:** "the position" = single most-recent ACTIVE with an unhit target. If multiple ACTIVE signals of mixed side can legitimately coexist, confirm that invalidating *all* prior opposite-side ACTIVE signals (the loop invalidates every match, not just the selected one) is the intended bookkeeping.

---

## Phase 5 / P3 — EMERGING flow advisory (`aec692a` + `2021407` + `1e4b059`)

**Files touched:** `ai/specialists/fusion.py` (+~40, then branch-review rewrite); `ai/orchestrator.py` (flag + both `fuse_panel` sites); `signals/repository.py` (advisory marker + breadcrumb); `config.py`; **`skills/trader_expert.md`** (EMERGING interpretation); `tests/ai/test_fusion_alignment.py` (+77), `tests/ai/test_fusion_emerging_logging.py` (+197), `tests/ai/test_fusion_flow_collapse.py` (+193).

**What it implements:** `fuse_flow_vote(findings, *, emerging_enabled=False)` refines **only** the terminal `INCONCLUSIVE` fall-through: a partially-agreeing trio (≥1 present directional leg, none opposing, ≥1 NEUTRAL/absent leg) becomes an advisory `agreement="EMERGING"`, `direction`=lean, **`vote=0` (non-counting)** — **unless** exhausted, where `_flow_quality` flagging HERDING/FADING/SVI-ABSORBING suppresses it back to INCONCLUSIVE (a late lean, not an early one). `render_panel_block` adds `advisory="true"` on the `<flow_vote>` for EMERGING only (vote stays `+0`). `fuse_panel` threads the flag; the orchestrator wires it into **both shadow `fuse_panel` sites** only (prod never calls `fuse_panel`). Decision-8 logging rides the existing `flow_vote` JSON blob (`advisory:true` marker) + a breadcrumb.

**Decisions applied:**
- **#8 (A/B logging) — PARTIAL (see top OPEN ITEM).** Only the marker + breadcrumb persist; follow-through + resulting-signal are derive-on-read and usually incomplete.
- **#7 (promote judgment into `trader_expert.md`) — APPLIED.** EMERGING interpretation (non-counting advisory lean, LOW-tier support-only, bias direction-check, exhaustion pre-filtered) is in the skill (always-on); `_GOLDEN_SIGNAL_SYS` regenerated. BRIEF_SYS/BRIEF_USR/SIGNAL_USR verified byte-identical (the skill is micro-system only).

**Env flag + dark behavior:** `AI_FLOW_EMERGING_ENABLED` (default `False`), threaded into the specialist orchestrator only. Dark ⇒ INCONCLUSIVE exactly as pre-P3 ⇒ shadow + prod byte-identical. **Shadow-only** even when on (prod counts flow dimensions in the skill prompt with `specialist_panel=''`; only the shadow runs `fuse_panel`).

**Test coverage:** flag off vs on parity for COHERENT/INTERNAL_DISAGREE/WARMING/all-NEUTRAL; EMERGING direction/`vote=0`; exhaustion suppression; `advisory="true"` render for EMERGING only; both `fuse_panel` sites identical; advisory-marker persistence; branch-review added the lone-leg reclassification tests.

**Go-live scrutiny points:**
- **The EMERGING flag-flip DOES move shadow `dimensions_aligned` for the lone-leg case** — the one deliberate exception to the plan's "identical flag-on/off for every case." See the branch-review section below; this is the subtle behavioral change to understand before reading any A/B result.
- Because `vote=0` is the entire safety argument, confirm no path lets EMERGING increment `side_tally`/`dimensions_aligned` in the *counted* ledger. The parity tests are the tripwire; the lone-leg case is the exception you must expect.

---

## Branch-review fixes (`8b57349`) — GPT-5.5 findings across CC1/A/P1/P2/P5

**Files touched:** `ai/specialists/fusion.py` (89 lines reworked); `signals/repository.py` (+90); `tests/ai/test_fusion_emerging_logging.py` (+88); `tests/ai/test_fusion_flow_collapse.py` (44 rewritten); `tests/ai/test_prod_orchestrator_unchanged.py` (+18).

**What it implements (4 findings):**
- **Finding 3 (P3 / Decision 7) — the lone-leg reclassification.** A **lone directional flow leg with its siblings ABSENT** now returns `EMERGING vote=0` when the flag is on (matching the promoted skill contract: *"one leg directional while the others are still NEUTRAL or absent"*). **Flag-off stays `COHERENT vote=+1` (byte-identical pre-P3).** This is the **one deliberate case where the flag moves shadow `dimensions_aligned`** (flag-off: COHERENT counts +1; flag-on: EMERGING counts 0). Prod is unaffected (`fuse_panel` is shadow-only). The affected `test_fusion_flow_collapse.py` case was **rewritten** to assert the new tradeoff rather than codify the old COHERENT behavior.
- **Finding 4 (P3 / Decision 8) — `reconstruct_emerging_ab_outcomes()`.** Added the concrete (offline, derive-on-read) A/B artifact — see the top OPEN ITEM for why it is still partial.
- **Finding 1 (honesty) — golden docstrings.** Under LOCKED Decision 7, the skill edits + regenerated hashes STAND; the stale *"pre-sprint bytes"* docstrings in the golden guard were rewritten to state the deliberate per-phase regen provenance. The 4 pinned hashes were recomputed in-image and confirmed to match the live render.
- **Finding 2 (P5 reversal) — retained by design.** `_invalidate_opposing_active_signals` kept per LOCKED Decision 5 (signal-ledger hygiene + REVERSED surfacing, **never a position auto-close**); no code change.

**Go-live scrutiny points:**
- **This commit is where the EMERGING lone-leg `dimensions_aligned` change actually lands.** If you compare shadow alignment counts before/after enabling `AI_FLOW_EMERGING_ENABLED`, expect the lone-leg-absent case to drop from +1 to 0. That is intended, not a regression — but it means the flag is not purely additive in the shadow.
- **Finding 1 confirms the golden test's semantics changed** — a green `test_prod_orchestrator_unchanged.py` now means "matches the deliberately-regenerated post-sprint baseline," not "matches pre-sprint." Anyone gating go-live on this test must know that.

---

## Consolidated go-live scrutiny checklist

1. **Always-on skill text (Decision 7).** `trader_expert.md` (SIGNAL_SYS) and `market_macro.md` (BRIEF_SYS) differ from pre-sprint and load on **every** call regardless of flags. Read the three `trader_expert.md` additions (framework 1b, reversal-against-position, EMERGING) and the one `market_macro.md` grammar token, and accept the possibility of dark-flag behavioral drift. Justified only because **prod is down**.
2. **P5 `_invalidate_opposing_active_signals` (Decision 5).** Confirm it invalidates the **signal-ledger record** + emits **REVERSED**, and sends **no broker close** — the trader's real position is untouched and manually managed. Verify no execution path hangs off `status="INVALIDATED"` or the `REVERSED` event.
3. **EMERGING lone-leg `dimensions_aligned` flip (Decision 7 / branch-review Finding 3).** Enabling `AI_FLOW_EMERGING_ENABLED` reclassifies the lone-directional-leg-with-absent-siblings case from COHERENT(+1) to EMERGING(0) in the **shadow** count. Expected, but not purely additive.
4. **Decision-8 A/B logging is incomplete (OPEN ITEM).** Non-blocking, shadow-only/dark; resulting-signal join usually `None`; follow-through derive-on-read only.
5. **Golden test re-semantics (branch-review Finding 1).** Green ≠ "identical to pre-sprint." It means "identical to the post-sprint re-pinned baseline."
6. **P1 prod discriminator correction.** `_specialist_runtime is None` (not the plan's `macro_brief_override is None`) is the only guard against shadow double-emit of the ARMED_SETUP advisory.
7. **Co-req at Phase-A flip:** set `BARS_LOOKBACK_HOURS=25` or 24h price-regime reads `n/a`.
8. **No migrations** — all new state rides existing `Text`/JSON columns; safe to enable/disable flags without schema work.
