# Go-live fixes — IMPLEMENTATION PLAN (signal pipeline)

<!-- Derived from docs/archive/signal-pipeline-go-live-improvements.md (3-model council wf_6543d0d2-f15,
     2026-07-02). Authored 2026-07-02 for execution by Opus 4.8 (xhigh) workflow agents.
     ALL design and architectural decisions are made HERE — do not re-litigate them.
     Every code anchor below was verified against the worktree source on 2026-07-02. -->

## 0. Ground rules (read first, apply to every phase)

- **Target**: worktree `C:/Users/Tatenda Bwerinofa/Projects/booksmart-sprint`, branch
  `sprint/anticipatory-signal-pipeline` (base commit `8b57349`). ALL edits land there.
  The orientation docs (`docs/signal-pipeline-*.md`) live in the MAIN repo
  (`C:/Users/Tatenda Bwerinofa/Projects/booksmart/docs/`) — read-only context.
- **NON-NEGOTIABLE INVARIANT — decision support**: the engine only SURFACES and LABELS
  intelligence. Nothing you write may auto-close, auto-manage, size, exit, or act on a
  trader's position. P5's invalidation touches the SIGNAL RECORD only, never a position.
- **No DB migrations.** Nothing below adds a column or table. If an edit seems to need
  one, you have misread the plan — stop and re-read.
- **Byte-identity discipline**: `tests/ai/test_prod_orchestrator_unchanged.py` pins
  SHA-256 goldens of the EMPTY-PANEL (dark) brief/signal prompts. Code phases (1–5, 7)
  must keep all four goldens green untouched. Phase 6 (the prompt batch) deliberately
  re-pins `_GOLDEN_BRIEF_SYS` and `_GOLDEN_SIGNAL_SYS`; `_GOLDEN_BRIEF_USR` and
  `_GOLDEN_SIGNAL_USR` must come out UNCHANGED (all new user-prompt content is
  flag-gated dark). If a USR hash moves in phase 6, a dark leak occurred — stop and fix.
- **Run tests** from the worktree root with the project venv python:
  `python -m pytest tests -q` (full) / `python -m pytest <file> -q` (targeted), and
  `ruff check .` after each phase.
  **CRITICAL (verified during Phase 1)**: the shared venv carries an editable
  `booksmart` install pointing at the MAIN repo's `src` — pytest run bare from the
  worktree imports the WRONG tree. Force the worktree onto the path first
  (Windows Python pathsep is `;` in every shell):
  `PYTHONPATH="<worktree>/src;<worktree>"` — and VERIFY before trusting any run:
  `python -c "import booksmart, inspect; print(inspect.getfile(booksmart))"` must
  print a path under `booksmart-sprint`. NEVER modify the venv's editable pointer.
  Known-red allowance: ~6 pre-existing replay reds (fixture artifact, documented in the
  sprint review guide). Anything else red is yours.
- **Commit after each phase** once its verify block passes (auto-commit, no asking).
  Message format: short imperative subject + informational point-form body. NO
  AI-attribution lines, no `Co-Authored-By`, no process narration. Suggested subjects
  are given per phase.
- **Surgical edits only**: match surrounding style; do not reformat, do not "improve"
  adjacent code; every changed line must trace to a phase item below.
- **EXPLICITLY OUT OF SCOPE** (do not do, even though you will notice them):
  - The orphaned event-driven brief-refresh (`_maybe_refresh_canonical_brief`,
    main.py:4013, only called from the dead `signal_generation_loop`). Documented gap;
    a future sprint decides whether specialist-brief refresh-on-flip gets wired.
  - The `COMPLETED` signal-status transition at the last TARGET_HIT (E2 root-cause
    option). Rejected for this pass — the predicate mirror (Phase 2, E2) fully removes
    the mislabel.
  - `.env` / `.env.prod` cleanup of stale `AI_FLOW_ANALYST_*` /
    `TELEGRAM_FLOW_ANALYST_THREAD_ID` vars (deploy-time task; pydantic ignores extras).
  - Any change to the veto (downgrade-only is deliberate), the `_PANEL_SYSTEM_ADDENDUM`
    override, or `signals/trigger.py`'s own 300s constants (they serve the telemetry
    string, not the bias flip).

## 0b. Resolved decisions (the forks — final, do not reopen)

1. **A1 scope = all four momentary types** (`S1_REVERSAL`, `S2_BREAK`, `S3_TRAP`,
   `VALUE_REJECT`): fire-on-edge (streak requirement 1) because each is already
   multi-step-confirmed inside `LevelReactionMonitor`. Latching triggers keep 3 cycles.
2. **A1 timing = recency widening** (`_LEVEL_REACTION_RECENT_SECONDS` 300 → 660 in
   bias_tracker only). NO off-cycle wake, no loop restructuring.
3. **D1 = episode marker** (`episode_at` set on first-arm/flip only; `armed_at` keeps
   refreshing as the TTL clock). Additive — not a locked-decision change.
4. **E2 = predicate mirror only** (skip fully-hit/target-less ladders in
   `_invalidate_opposing_active_signals`).
5. **F2 = both**: fix the reconstruct join to the COHERENT follow-through `cycle_id`
   AND schedule `specialist_shadow_loop` behind `AI_SIGNAL_SHADOW_ENABLED` (there is no
   separate `specialist_enabled` flag — the runtime is always constructed).
   `signal_shadow_loop` / `legacy_killzone_shadow_loop` stay unscheduled.
6. **F3 = reduced form, included**: `generated_at` attribute on the rendered panel +
   `<panel_age minutes="N"/>` appended by the live loop + ONE tempering sentence in
   trader_expert.md. No "weigh raw legs over the fused vote" language anywhere.
7. **DP1 included** (macro price-regime doctrine block — verbatim in Phase 6).
8. **DP2 included as an offline calibration script + documented go-live gate**
   (`scripts/calibrate_price_regime.py`). Threshold VALUES in
   `price_regime.py` are NOT changed in this pass.
9. **DP3 included**: new flag `AI_FLOW_EMERGING_COUNTS_LONE_LEG` (default False). The
   lone-leg demotion (COHERENT+1 → EMERGING/vote-0) requires BOTH flags; the advisory
   render alone (present-NEUTRAL-sibling case, which never counted anyway) needs only
   `AI_FLOW_EMERGING_ENABLED`.
10. **A3 threading**: new orchestrator ctor param `value_reject_detector_active`
    (default False), fed from `ai_config.value_reject_enabled` at the prod and
    specialist orchestrator constructions; rendered as `<detectors
    value_reject="ACTIVE"/>` in the brief user prompt via the conditional-kwarg idiom.
11. **FA removal is total** (Phase 1): package, prompt, spec doc, scripts, test suite,
    config, telegram, monitoring, specialist-layer wiring. `indicators/concentration/`
    is KEPT (verified shared dependency of buysell_program + large_trades; it
    *reimplements* burst semantics and does not import flow_analyst). The
    clusterer comment is reworded so the final grep is token-clean.
    NOTE (verified): `skills/specialists/{svi,liquidity,cumulative_delta}.md` contain
    NO flow_analyst cross-references — the council's claim there was wrong; no edit.

Recommended execution: one workflow agent per phase, sequentially (each phase leaves
the tree green + committed). Phases 2–5 could run as one agent if preferred; Phase 1
and Phase 6 must each be their own agent.

---

## PHASE 1 — Flow-Analyst removal (findings B1 + B2)

Goal: no `flow_analyst` / `FlowAnalyst` / `FLOW_ANALYST` token anywhere under `src/`,
`skills/`, `tests/`, `scripts/`, `docs/specialists/` in the worktree; roster becomes 7;
suite green.

### 1.1 `src/booksmart/ai/specialists/registry.py`

- Docstring line 1: `the canonical 8-key roster` → `the canonical 7-key roster`.
  Lines 8-9: replace `Absorption is NOT a standalone key — it ships inside the
  liquidity contract as its decisive sub-stream, so the roster is 8 keys and every key
  emits a UNIQUE` with the same sentence ending `…the roster is 7 keys and every key
  emits a UNIQUE`.
- The `SPECIALISTS` comment (lines 26-28): `# The 8 specialist keys.` → `# The 7
  specialist keys.` (keep the rest of the comment).
- `SPECIALISTS` tuple: delete the line `    "flow_analyst",`.
- Comment above `_SPECIALIST_LABELS` (line ~42): `the label equals the key for all 8`
  → `for all 7`.
- `CrossInputSpec.source` docstring (line ~110): `one of the matrix legend codes:
  SVI/DLT/PRG/LIQ/ABS/OPT/LGT/VP/FA/BAR` → drop `FA/`.
- `CROSS_INPUT_SPEC`: delete the whole `"flow_analyst": (…)` entry INCLUDING its
  two leading comment lines (`# Flow Analyst (sub-Dim 1) — …` / `# Direction from CVD
  ALONE …`) — the entry spans the `DeltaDirectionAdapter` spec through the
  `LiquidityLevelAdapter` artifact-guard spec and its closing `),`.
- `OWN_INPUT`: delete `    "flow_analyst": "FlowAnalystStateAdapter",` and rewrite the
  block comment above it — replace the sentences `For 7 keys it is a static ``ctx``
  key; flow_analyst is NOT in ctx (never plumbed into context_engine), so its own
  state is sourced from the FlowAnalystStateAdapter over
  FlowAnalystRuntime._live_context.` with `Each key's gate is a static ``ctx`` key.`
  (keep the surrounding sentences).
- `OWN_PAYLOAD_KEYS`: delete the `"flow_analyst": (),` entry and its comment lines
  (`# flow_analyst is not in ctx; the runtime injects…`). Also delete the paragraph in
  the big block comment above that starts `flow_analyst is NOT in ctx — its own state
  is the FlowAnalystStateAdapter render` (3 lines, through `…documents that).`).
- `_MATRIX_ALLOWED_SOURCES`: delete the `# Flow Analyst: …` comment line and the
  `"flow_analyst": frozenset({…}),` entry.
- `assert_matrix_consistency`:
  - Docstring bullets: change `* SVI excludes BOTH program (PRG) and flow_analyst
    (FA);` → `* SVI excludes program (PRG) (the trio-collapse guard);` and DELETE the
    bullet `* flow_analyst takes direction from CVD (DLT) only and excludes SVI/PRG;`.
  - Body: in the SVI section keep the PRG assert, DELETE the line
    `assert "FA" not in svi_sources, "SVI must exclude flow_analyst (trio guard)"`
    and change the section comment `# SVI excludes program AND flow_analyst (the
    trio-collapse guard).` → `# SVI excludes program (the trio-collapse guard).`
  - DELETE the entire trailing flow_analyst block (comment `# flow_analyst: direction
    from CVD only; excludes SVI and PRG.` through the final
    `assert all(s.source == "DLT" …)` — the last ~13 lines of the function).

### 1.2 `src/booksmart/ai/specialists/contract.py`

- `STATE_ENUMS`: delete `    "flow_analyst": frozenset({"SPLITTING", "HERDING",
  "MIXED", "INDETERMINATE"}),`.
- `DEFER_STATE`: delete `    "flow_analyst": "INDETERMINATE",`.

### 1.3 `src/booksmart/ai/specialists/adapters.py`

- Module docstring: delete the final paragraph (`` ``FlowAnalystStateAdapter`` is the
  ONLY adapter that reaches outside ``ctx`` … ``context_engine``. ``).
- Delete `DeltaDirectionAdapter` (whole function, ~lines 272-285).
- Delete `_fa_snapshot` and `FlowAnalystStateAdapter` (whole functions, ~lines
  674-797, from the `def _fa_snapshot(` line through the
  `return CrossInput.present("flow_analyst " + " ".join(bits), as_of=as_of_s)` line).
- `ADAPTERS` dict: delete the `"DeltaDirectionAdapter": DeltaDirectionAdapter,` and
  `"FlowAnalystStateAdapter": FlowAnalystStateAdapter,` entries, and shorten the
  comment above the dict to:
  `# Registry of adapter-name → callable. The assembler resolves CROSS_INPUT_SPEC`
  `# entries through this table.`
- `_resolve`: change signature to
  `def _resolve(spec: CrossInputSpec, ctx: dict, *, key: str, instrument) -> CrossInput:`
  and remove `flow_analyst_runtime=flow_analyst_runtime,` from the `fn(…)` call.
  In the big comment inside, delete the parenthetical mentioning
  FlowAnalystStateAdapter if present (keep the facet/source/consumer explanation).
- `_own_input_present`: change to
  ```python
  def _own_input_present(key: str, ctx: dict) -> bool:
      """True when the key's OWN evolution input is available (a non-empty ctx slice)."""
      return _nonempty(ctx.get(OWN_INPUT[key]))
  ```
- `assemble_cross_inputs`: drop the `flow_analyst_runtime=None` keyword param; update
  its `_own_input_present(key, ctx, …)` call to `_own_input_present(key, ctx)` and its
  `_resolve(spec, ctx, key=key, flow_analyst_runtime=…, instrument=instr)` call to
  `_resolve(spec, ctx, key=key, instrument=instr)`. Keep the `instrument` threading.

### 1.4 `src/booksmart/ai/specialists/runtime.py`

- Imports: `from booksmart.ai.specialists.adapters import (FlowAnalystStateAdapter,
  assemble_cross_inputs,)` → `from booksmart.ai.specialists.adapters import
  assemble_cross_inputs`.
- Module docstring: `fans the 8 keys out` → `fans the 7 keys out`.
- Delete the `_FA_STATE_CTX_KEY` constant and its 4-line comment (lines ~94-97).
- `_FRESHNESS_META_KEY` comment: delete the trailing sentence `; flow_analyst is NOT
  in the freshness meta (its state comes from the FlowAnalystStateAdapter / live
  context), so it is absent here` (keep `The map is specialist key → freshness-meta
  key.`).
- `SpecialistPanel` docstring: `the panel ALWAYS carries all 8 keys` → `all 7 keys`.
- Ctor: delete the `self._flow_analyst_runtime = getattr(ai_config,
  "flow_analyst_runtime", None)` assignment AND its 3-line comment (`# Optional
  flow_analyst runtime … which is the correct degrade.`).
- `generate_panel`:
  - Docstring: `Fan the 8 specialists out` → `Fan the 7 specialists out`; `The panel
    ALWAYS carries all 8 keys.` → `all 7 keys.`
  - Delete the FA injection: the 5-line comment block starting `# flow_analyst's OWN
    state lives OUTSIDE ctx …` and the line
    `ctx[_FA_STATE_CTX_KEY] = self._resolve_flow_analyst_state(ctx, instrument)`.
  - In the `assemble_cross_inputs(key, ctx, flow_analyst_runtime=self._flow_analyst_runtime,
    instrument=instrument,)` call, drop the `flow_analyst_runtime` kwarg.
- Delete `_resolve_flow_analyst_state` (whole method).
- `_own_payload`: delete the `if key == "flow_analyst": return [(_FA_STATE_CTX_KEY,
  ctx.get(_FA_STATE_CTX_KEY))]` branch and the docstring paragraph about flow_analyst
  (from `For flow_analyst — whose own state is NOT in ctx` through `…digest.`).
- `_state_digest` docstring: drop `(flow_analyst reads its injected adapter render,
  not repr(None))` from the final sentence.
- `_freshness_digest` docstring: drop `flow_analyst is not in the freshness meta, so
  it contributes "".`
- `_render_evolution_block` docstring: drop the line `flow_analyst (not in ctx)
  renders only its single injected adapter pair.`

### 1.5 `src/booksmart/ai/specialists/fusion.py` (FA-specific lines ONLY — the
"PROD is unaffected" rewrites happen in Phase 4)

- Module docstring: `collapses the 8 specialist findings` → `collapses the 7
  specialist findings`; rewrite the quality sentence
  `` ``quality`` is a descriptor set from flow_analyst (SPLITTING strengthens
  durability; HERDING / FADING flag exhaustion) and SVI ABSORBING/divergence —
  flow_analyst NEVER contributes a vote, only quality. `` →
  `` ``quality`` is a descriptor set from SVI (ABSORBING/divergence flag exhaustion) —
  it NEVER contributes a vote. ``
- `_FLOW_LEGS` comment: drop `flow_analyst is a quality descriptor only (never a
  vote).` (keep the ONE-vote sentence).
- `FlowVote` docstring: `` ``quality`` is the flow_analyst + SVI durability/exhaustion
  descriptor (never a vote). `` → `` ``quality`` is the SVI durability/exhaustion
  descriptor (never a vote). ``
- `fuse_flow_vote` docstring: change `(``_flow_quality`` flags HERDING / FADING / SVI
  ABSORBING, a late lean not an early one)` → `(``_flow_quality`` flags SVI ABSORBING,
  a late lean not an early one)`; delete the sentence `flow_analyst is read for
  ``quality`` ONLY.`
- The EMERGING inline comment (~line 263): `(``_flow_quality`` flags HERDING / FADING
  / SVI ABSORBING — a late lean, not early)` → `(``_flow_quality`` flags SVI ABSORBING
  — a late lean, not early)`.
- Replace `_flow_quality` entirely with:
  ```python
  def _flow_quality(findings: dict[str, Finding]) -> str:
      """Durability / exhaustion descriptor from SVI.

      SVI ABSORBING flags exhaustion. This is a label only — it NEVER changes the
      vote.
      """
      bits: list[str] = []
      svi = findings.get("svi")
      if svi is not None and not svi.degraded and svi.state == "ABSORBING":
          bits.append("EXHAUSTION(svi_absorbing)")
      return " ".join(bits) if bits else "NONE"
  ```
  (Behavior-neutral today: the FA branch only ever fired when a non-degraded FA
  finding existed, and FA always DEFERs with the runtime dark.)
- `render_panel_block`: delete the FA quality row — the comment line
  `# flow_analyst rides in <flow_detail> as a quality contributor (NOT a vote).` and
  the `fa = findings.get("flow_analyst")` block through its closing `)` (the
  `<quality key="flow_analyst" …/>` append).

### 1.6 `src/booksmart/main.py`

- Delete lines ~1386-1409: the `# ── 6a-bis. Flow Analyst …` comment block, the
  `flow_analyst = None` / `if ai_config.flow_analyst_enabled:` construction including
  the `from decimal import Decimal`, `from .indicators.concentration.config import
  ConcentrationConfig`, `from .indicators.flow_analyst.config import
  FlowAnalystConfig`, `from .indicators.flow_analyst.runtime import
  FlowAnalystRuntime` imports and the `FlowAnalystRuntime(…)` call.
- `_on_instrument_change` (~1478): delete
  `if flow_analyst is not None:\n                flow_analyst.reset_session()`.
- Specialist runtime shim (~1859-1870): comment `# Runtime config shim:
  SpecialistRuntime reads ai_config.specialist_* plus\n    # the optional
  flow_analyst_runtime (the only adapter outside ctx).` → `# Runtime config shim:
  SpecialistRuntime reads ai_config.specialist_*.`; delete
  `        flow_analyst_runtime=flow_analyst,` from `_spec_runtime_cfg`.
- Bot construction (~1960): delete
  `        flow_analyst_thread_id=tg_config.flow_analyst_thread_id,`.
- (~1974-1975): delete `    if flow_analyst is not None:\n        flow_analyst.bot = bot`.
- (~1996-1997): delete the monitoring-injection pair.
- `reset_delta_session` (~3069-3070): delete the reset pair.
- Feed-teardown reset (~4603-4604): delete the reset pair.
- Trade fan-out (~5052-5053): delete
  `                        if flow_analyst is not None:\n                            await flow_analyst.on_trade(event)`.
- After all edits: `grep -n "flow_analyst" src/booksmart/main.py` must return nothing.

### 1.7 `src/booksmart/config.py`

- Delete the AIConfig block (lines ~245-252): the 4 comment lines starting `# Flow
  Analyst (order-flow regime) activation.` and the 4 fields `flow_analyst_enabled`,
  `flow_analyst_telegram_enabled`, `flow_analyst_confirmation_snapshots`,
  `flow_analyst_min_alert_interval_seconds`.
- Delete the TelegramConfig field + its 2 comment lines (~343-345):
  `flow_analyst_thread_id: int = 0`.

### 1.8 `src/booksmart/telegram/bot.py`

Read the file around lines 55-95 and 610-630 first. Delete: the
`flow_analyst_thread_id: int = 0,` ctor parameter, the
`self.flow_analyst_thread_id = flow_analyst_thread_id` assignment, and the whole
`async def broadcast_flow_analyst(…)` method (~618-624, including its docstring and
the thread-id guard).

### 1.9 `src/booksmart/telegram/formatters.py`

Delete the Flow-Analyst section at the end of the file: the section comment block
(starting `# The runtime pre-renders every value into a string …`, ~line 1558) and the
three functions `format_flow_analyst_transition`, `format_flow_analyst_session_start`,
`format_flow_analyst_first_regime` (through end of file, ~1565-1627). If a
`# ── Flow Analyst …` banner comment precedes the block, remove it too.

### 1.10 `src/booksmart/monitoring/service.py`

Delete the three FA alarm-rule dicts and their leading comment (lines ~99-125):
`flow_analyst.zero_candidates_when_open`, `flow_analyst.warmup_overrun`,
`flow_analyst.ingest_latency_us`. Keep the list syntactically valid.

### 1.11 Deletions (git rm)

```
git rm -r src/booksmart/indicators/flow_analyst
git rm skills/specialists/flow_analyst.md
git rm -r tests/flow_analyst
git rm scripts/calibrate_flow_analyst.py scripts/flow_analyst_coverage.py \
       scripts/flow_analyst_soak.py scripts/replay_flow_analyst.py
git rm docs/specialists/flow-analyst.md
```

### 1.12 `src/booksmart/indicators/concentration/clusterer.py`

Reword the class docstring sentence (~line 45-46) so the grep comes out token-clean:
`Reimplements the open/extend/close semantics of the dormant
``flow_analyst/assigner/burst_cluster.py`` on the live float path:` →
`Reimplements the open/extend/close burst semantics (originally prototyped in the
retired order-flow-regime package) on the live float path:`

### 1.13 `docs/specialists/_cross_indicator_matrix.md` and `_index.md`

- Matrix: remove the `FA` legend line, the `FA` column from the header row and every
  row's FA cell, the whole `**Flow Analyst** (sub-Dim 1)` consumer row, the
  `**Flow Analyst ↔ all**` reciprocity row, and rewrite the trio-collapse notes that
  enumerate `{SVI, Delta, Program, FA}` → `{SVI, Delta, Program}` / drop `and FA` /
  drop the `**Flow Analyst** is sign-agnostic…` bullet. Keep everything else intact.
- `_index.md`: remove the flow-analyst entry/row if present.

### 1.14 Eval harness + tests

- `scripts/specialist_scenarios.py` (13 refs): remove the `flow_analyst` roster
  entries, its STATE map entry, and the FA scenario definitions (every scenario whose
  key starts `flow_analyst`). Keep scenario count assertions consistent (see test
  below).
- `scripts/eval_specialists.py` (1 ref): remove the flow_analyst roster mention.
- `tests/test_specialist_scenarios.py`: remove `"flow_analyst": FLOW_STATES,`
  (line ~46), `"flow_analyst"` from the roster tuple (~58), the
  `if scenario.startswith("flow_analyst"): return "flow_analyst"` branch (~84-85),
  the `_FLOW_SCENARIOS` list + any tests iterating it (~238), and the
  `flow_analyst_exhaustion` test (~252-253). Update any total-scenario-count
  assertion to the new count.
- `tests/ai/` specialist tests — update each to the 7-key roster (remove FA fixtures,
  FA-specific test functions, and any `== 8` roster-size assertions → `7`):
  `test_specialist_registry.py`, `test_specialist_contract.py`,
  `test_specialist_assembler.py` (28 refs — FA adapter tests get deleted),
  `test_specialist_panel.py` (18 refs), `test_specialist_degrade.py`,
  `test_specialist_shadow_lineage.py`, `test_fusion_flow_collapse.py` (9 refs — FA
  quality-descriptor tests: delete the FA-driven ones, KEEP/adjust any SVI-ABSORBING
  exhaustion tests). Also check `tests/test_specialist_live_runtime.py` and
  `tests/test_config_specialist_live.py` for FA/roster references.
- `tests/test_config_env_aliases.py` / `tests/test_monitoring.py` /
  `tests/test_telegram_*.py`: grep for `flow_analyst` and remove any references
  (none were found in the audit sweep, but verify).

### 1.15 Phase-1 verify + commit

```
grep -rniE "flow_analyst|flowanalyst" src skills tests scripts docs/specialists   # → NO hits
python -m pytest tests -q          # green (minus the known ~6 replay reds)
ruff check .   # clean on all Phase-1-touched files; 3 PRE-EXISTING F401s in
               # tests/ai/test_reversal_surfacing.py (datetime, timezone) and
               # tests/indicators/test_value_reject.py (TEST) are accepted branch
               # lint debt until Phase 2 removes them (item 2.5b) — NOT a Phase-1
               # finding.
python -m pytest tests/ai/test_specialist_registry.py tests/ai/test_fusion_flow_collapse.py -q
```
Commit subject: `Remove flow-analyst: package, wiring, specialist roster 8->7`
Body bullets: package+prompt+spec+scripts+tests deleted; registry/contract/adapters/
runtime/fusion FA seams removed; config/telegram/monitoring surface removed;
concentration kept (shared dep); matrix doc updated.

---

## PHASE 2 — Bias-flip mechanics + level-reaction + ARMED_SETUP + reversal bookkeeping
(findings A1, A2, E2, D1, D2 — pure code, no prompt files)

### 2.1 A1 — momentary terminals fire on-edge; recency 660
`src/booksmart/signals/bias_tracker.py`

1. Replace lines 31-32:
   ```python
   # Level-reaction confirmation recency window (matches signals.trigger).
   _LEVEL_REACTION_RECENT_SECONDS = 300.0
   ```
   with:
   ```python
   # Level-reaction confirmation recency window for BIAS-FLIP evaluation. Widened to
   # cover one full signal cadence (AI_SIGNAL_INTERVAL_SECONDS=600) + margin so a
   # momentary terminal confirmed just after slot N is still fresh at slot N+1 —
   # at 300s it lapsed before the next 600s cycle and the flip could never confirm.
   # signals.trigger keeps its own 300s constant (telemetry string only).
   _LEVEL_REACTION_RECENT_SECONDS = 660.0
   ```
2. Below `_LEVEL_REACTION_SCENARIOS` (after line 44) add:
   ```python
   # Trigger TYPEs that are MOMENTARY terminals: already multi-step-confirmed inside
   # LevelReactionMonitor and visible only for the recency window above. They fire
   # the bias flip on their false→true EDGE (streak requirement 1) — the 3-cycle
   # streak is for LATCHING conditions (e.g. PRICE_CLOSE) and is unreachable for a
   # terminal whose recency lapses between 600s cycles.
   _MOMENTARY_TYPES = frozenset(_LEVEL_REACTION_SCENARIOS)
   ```
3. `_TokenState`: add field `momentary: bool = False` (after `fired: bool = False`)
   and extend the docstring with one sentence: `` ``momentary`` marks a
   level-reaction terminal token (fires on-edge, streak requirement 1). ``
4. `_prime` — replace the dict comprehension:
   ```python
   self._token_state = {
       token: _TokenState(
           prev=evaluate_trigger(trigger, ctx),
           momentary=trigger.type in _MOMENTARY_TYPES,
       )
       for token, trigger in self._tracked_triggers(parsed)
   }
   ```
5. The defensive branch in `evaluate` (`if state is None:` at ~865-867):
   ```python
   self._token_state[token] = _TokenState(
       prev=fired_now, momentary=trigger.type in _MOMENTARY_TYPES
   )
   ```
6. `_advance` — replace the fire check block (from `state.prev = True` through the
   `elif not state.fired and state.streak > 0:` debug log) with:
   ```python
   state.prev = True
   required = 1 if state.momentary else self._confirmation_cycles
   if not state.fired and state.streak >= required:
       state.fired = True
       logger.info(
           "BiasStatusTracker: fired %s after %d cycles", token, state.streak
       )
   elif not state.fired and state.streak > 0:
       logger.debug(
           "BiasStatusTracker: %s streak=%d/%d",
           token,
           state.streak,
           required,
       )
   ```
   (Do NOT touch the born-true latch logic above it — a terminal already true at
   directive prime must still never fire.)

Tests — add to `tests/test_bias_tracker_stateful.py` (reuse its existing directive/ctx
helpers; the shapes below are authoritative):

```python
def _directive(invalidation="PRICE_CLOSE:BELOW@2300",
               alt="VALUE_REJECT:ABOVE@VAH"):
    return (
        "<brief_directive>\nregime: CONTINUATION_UP\nbias: LONG\n"
        "conviction: MODERATE\nprimary_p: 0.60\ndimensions_aligned: 2\n"
        f"invalidation: {invalidation}\nsqueeze_watch: NONE\nalternatives:\n"
        f"- bias: SHORT ; p: 0.25 ; activation: {alt}\n</brief_directive>"
    )

def _ctx_confirmation(scenario, *, age_s=10.0, role="resistance", price=2352.0):
    ts = (datetime.now(timezone.utc) - timedelta(seconds=age_s)).isoformat()
    return {"level_reaction": {"last_confirmation": {
        "scenario": scenario, "timestamp": ts, "role": role, "price": price}}}
```

- `test_momentary_value_reject_flips_on_first_fresh_cycle`: prime with
  `parse_brief_directive(_directive())` and `ctx={}` (evaluate once → HOLDS), then
  evaluate with `_ctx_confirmation("VALUE_REJECT_CONFIRMED")` → assert
  `status == "FLIPPED"` and `new_bias == "SHORT"` on THAT evaluation (one cycle).
- `test_momentary_s1_flips_on_first_fresh_cycle`: same with
  `alt="S1_REVERSAL@2352"` and `_ctx_confirmation("S1_CONFIRMED", price=2352.0)`.
- `test_momentary_stale_confirmation_does_not_fire`: prime, then evaluate with
  `_ctx_confirmation("VALUE_REJECT_CONFIRMED", age_s=700.0)` → `HOLDS`.
- `test_latching_trigger_still_needs_three_cycles`: prime with invalidation
  `PRICE_CLOSE:BELOW@2300` + a ctx whose reconstructed price is 2290 only from the
  second evaluation on → assert HOLDS on evaluations 2 and 3 (streak 1, 2), non-HOLDS
  on evaluation 4 (streak 3).
- `test_momentary_true_at_prime_never_fires`: prime WITH the fresh confirmation ctx
  already present → subsequent evaluations with the same fresh ctx stay HOLDS
  (born-true suppression preserved; the confirmation must lapse and re-fire to flip).
- In `tests/signals/test_value_reject_bias.py`: update any test that asserted the
  3-cycle behavior for VALUE_REJECT to the new one-cycle contract (read the file; the
  P4 tests there drive `_eval_level_reaction` freshness — the 660 window changes the
  boundary: any `> 300`-stale assertions must move to `> 660`).

### 2.2 A2 — drift guard spares confluence blocks
`src/booksmart/indicators/liquidity/level_reaction.py` (~lines 333-344)

Replace the guard condition:
```python
            if (
                self._value_reject_enabled
                and self._level_has_value_tag(lvl)
                and price_zone not in value_bins
            ):
```
with:
```python
            if (
                self._value_reject_enabled
                and lvl.tier == "C"
                and lvl.block_size_at_track == 0
                and self._level_has_value_tag(lvl)
                and price_zone not in value_bins
            ):
```
and extend the comment above it with one line:
`# Restricted to PURE Tier-C value edges: a Tier-A/B confluence block that also`
`# carries a vah/val tag keeps the mid-interaction retention below (the block`
`# being consumed IS the evidence; the migrating edge is not).`

Tests — extend `tests/test_level_reaction.py` (reuse the existing P4 value-edge test
fixtures/driving idiom in that file):
- `test_drift_guard_spares_tier_a_confluence_block_mid_interaction`: flag on; track a
  Tier-A row whose `sources` include a value tag and
  `largest_resting_level > 0`; drive it into a non-TRACKING interaction state; next
  `_update_tracked_levels` call with the row absent and no value bin at that zone →
  the level REMAINS tracked.
- `test_drift_guard_evicts_pure_value_edge`: same setup but Tier-C, size 0 → evicted
  (this asserts the pre-existing behavior still holds).

### 2.3 E2 — reversal invalidation skips closed ladders
`src/booksmart/ai/orchestrator.py`, `_invalidate_opposing_active_signals` (~line 984)

After the `if prior.get("signal_type") != opposite: continue` check, insert:
```python
            if not any(
                isinstance(t, dict) and not t.get("hit")
                for t in (prior.get("targets") or [])
            ):
                # Fully-hit or target-less ladder = a CLOSED position record
                # (mirrors _select_active_position) — a completed trade must not
                # be relabelled INVALIDATED/REVERSED by a later opposing emit.
                continue
```
Also append one sentence to the method docstring: `Signals with no unhit target
(fully-hit or target-less ladders) are skipped — they are closed records, mirroring
``_select_active_position``.`

Tests — extend `tests/ai/test_reversal_surfacing.py` (follow its existing seeding
idiom for `_active_signals` + captured `SignalUpdated` events):
- `test_fully_hit_opposite_ladder_not_invalidated`: ACTIVE LONG with all targets
  `hit: True` + a SHORT reversal emit → LONG stays `ACTIVE`, no `REVERSED` event.
- `test_unhit_opposite_ladder_still_invalidated`: ACTIVE LONG with one unhit target →
  INVALIDATED + one REVERSED event (existing behavior pinned).

### 2.4 D1 — ARMED_SETUP dedup on the arm EPISODE
`src/booksmart/signals/bias_tracker.py`:
1. In `__init__`, after `self._squeeze_watch_source: str | None = None` add:
   ```python
   # Arm-EPISODE marker (P1 dedup): set on FIRST arm or a direction FLIP only —
   # NEVER refreshed by a same-direction re-state (armed_at stays the TTL clock).
   self._squeeze_watch_episode_at: datetime | None = None
   ```
2. In `_ingest_squeeze_directive`, inside the `if want in ("LONG", "SHORT"):` branch,
   after the `reason` if/else and before `self._squeeze_watch_dir = want`, add:
   ```python
   if prev_dir is None or prev_dir != want:
       self._squeeze_watch_episode_at = now
   ```
   and extend the docstring bullet: `- ``LONG``/``SHORT`` arms or re-arms (refreshing
   ``armed_at``); flipping direction re-arms with the new direction (the opposite
   re-arm rule). ``episode_at`` moves ONLY on first-arm/flip, so a persistent watch
   re-stated across hourly briefs stays ONE episode.`
3. `_clear_squeeze_watch`: add `self._squeeze_watch_episode_at = None`.
4. `DirectionalWatch`: add field `episode_at: datetime` after `armed_at: datetime`,
   with docstring line: `` ``episode_at`` is the UTC first-arm/flip timestamp of the
   current arm EPISODE (stable across same-direction re-states; the P1 dedup key). ``
5. `current_directional_watch`: pass
   `episode_at=self._squeeze_watch_episode_at or armed_at,` in the constructor call.

`src/booksmart/ai/orchestrator.py`:
6. Rename the field at ~line 387: `self._last_emitted_armed_watch_at: datetime | None
   = None` → `self._last_emitted_armed_watch_episode_at: datetime | None = None`, and
   update the comment above it (`a scalar last-emitted armed_at dedups re-emits` →
   `a scalar last-emitted episode_at dedups re-emits across brief refreshes /
   restarts`).
7. `_maybe_stash_armed_setup` (~794, ~800): dedup on the episode —
   `if watch is None or watch.episode_at == self._last_emitted_armed_watch_episode_at:`
   and `self._last_emitted_armed_watch_episode_at = watch.episode_at`. Update the
   docstring sentence `Emits exactly once per arm-edge (re-arm ⇒ new ``armed_at`` ⇒
   new advisory); the ``armed_at`` dedup also absorbs a watch carried mid-TTL across
   restarts.` → `Emits exactly once per arm EPISODE (first arm or direction flip ⇒ new
   ``episode_at`` ⇒ new advisory; a same-direction hourly re-state refreshes only the
   TTL clock and does NOT re-emit).`

Behavioral doc note (comment only, no logic): the P2 hunt "≤180 min" TTL bound means
≤180 min after the macro last re-stated the watch — unchanged behavior, now honest.

Tests:
- `tests/signals/test_directional_watch.py`: extend the projection test to assert
  `episode_at` is populated and STABLE across a same-direction re-arm (two
  `_ingest_squeeze_directive` calls with different `now`, same direction ⇒ same
  `episode_at`, newer `armed_at`), and MOVES on a LONG→SHORT flip.
- `tests/ai/test_armed_setup.py`: (a) arm LONG, stash, then re-state LONG via a new
  directive prime ⇒ `consume_pending_armed_setup()` returns None the second time;
  (b) flip to SHORT ⇒ a new advisory; (c) disarm (TTL/opposing flip) then re-arm ⇒ a
  new advisory. Update any existing test that relied on re-emit-per-refresh.

### 2.5 D2 — concise "Armed by" descriptor
`src/booksmart/ai/orchestrator.py`, `_build_armed_setup_payload` (~line 822):
```python
"source_trigger": watch.source_trigger,
```
→
```python
# Concise descriptor for the card; the raw arming directive stays available on
# DirectionalWatch.source_trigger for any future consumer.
"source_trigger": f"squeeze_watch:{watch.direction}",
```
Tests: in `tests/ai/test_armed_setup.py` assert
`payload["source_trigger"] == "squeeze_watch:LONG"` and
`"<brief_directive" not in payload["source_trigger"]`. In
`tests/test_telegram_formatters.py` (or wherever `format_armed_setup_advisory` is
tested) assert the rendered card contains `squeeze_watch:LONG` and no directive XML.

### 2.5b Pre-existing lint debt (required so the global ruff gate is clean from here on)

Remove the three pre-existing F401 unused imports left on the branch by the sprint
build (documented + accepted during Phase 1):
- `tests/ai/test_reversal_surfacing.py`: unused `datetime`, `timezone` imports (this
  phase extends the file anyway — check whether your new E2 tests now USE them before
  deleting).
- `tests/indicators/test_value_reject.py`: unused `TEST` import.
After this item, `ruff check .` must be GLOBALLY clean and stays a hard gate for
every later phase.

### 2.6 Phase-2 verify + commit

```
python -m pytest tests/test_bias_tracker.py tests/test_bias_tracker_stateful.py \
    tests/signals -q
python -m pytest tests/test_level_reaction.py tests/ai/test_reversal_surfacing.py \
    tests/ai/test_armed_setup.py tests/ai/test_hunt_directive.py -q
python -m pytest tests/ai/test_prod_orchestrator_unchanged.py -q   # goldens untouched
python -m pytest tests -q ; ruff check .
```
Commit subject: `Bias-flip terminals fire on-edge; ARMED_SETUP episode dedup; reversal bookkeeping fixes`
Body: momentary S1/S2/S3/VALUE_REJECT fire on first fresh cycle (recency 300->660);
drift guard spares Tier-A/B confluence blocks; fully-hit ladders exempt from reversal
invalidation; ARMED_SETUP dedups per arm-episode; card "Armed by" now concise.

---

## PHASE 3 — Reversal visibility + Decision-8 A/B (findings E1, F2)

### 3.1 E1 — LOW-gate exemptions via testable helpers
`src/booksmart/main.py` — add two MODULE-LEVEL functions next to
`_live_specialist_bias_is_current` (~line 290):

```python
def _low_tier_broadcast_suppressed(signal: dict, broadcast_low: bool) -> bool:
    """True when a LOW-tier signal's Telegram broadcast should be withheld.

    A reversal-against-position emission is EXEMPT: P5 is decision-support
    surfacing and must reach the operator even at LOW tier (the common tier for a
    reversal-bar emission).
    """
    if broadcast_low:
        return False
    if signal.get("reversal_against_position"):
        return False
    return (
        str(signal.get("confidence", "")).upper() == "LOW"
        and bool(signal.get("confidence_explicit"))
    )


def _signal_update_broadcast_suppressed(event, broadcast_low: bool) -> bool:
    """True when a SignalUpdated Telegram ping should be withheld (LOW gate).

    REVERSED updates are EXEMPT: the P5 invalidation ping must be delivered even
    when the underlying signal's own broadcast was LOW-gated.
    """
    if broadcast_low:
        return False
    if str(getattr(event, "update_type", "") or "").upper() == "REVERSED":
        return False
    return str(getattr(event, "confidence", "") or "").upper() == "LOW"
```

Then replace the two inline gates:
- `on_signal_update` (~3518-3530): replace the `if (str(getattr(event, "confidence",
  …)) == "LOW" and not ai_config.broadcast_low_signals): return` block with
  ```python
        if _signal_update_broadcast_suppressed(event, ai_config.broadcast_low_signals):
            return
  ```
  (keep the explanatory comment, appending: `REVERSED passes through — see helper.`)
- `specialist_live_signal_loop` (~4316-4326): replace the `if (str(signal.get(…)) ==
  "LOW" and signal.get("confidence_explicit") and not
  ai_config.broadcast_low_signals):` condition with
  ```python
                if _low_tier_broadcast_suppressed(
                    signal, ai_config.broadcast_low_signals
                ):
  ```
  (log line + else-broadcast unchanged).
- Do NOT touch the LOW gate at ~4171 (dead `signal_generation_loop`).

Tests — new file `tests/test_broadcast_gates.py`:
```python
from types import SimpleNamespace
from booksmart.main import (
    _low_tier_broadcast_suppressed,
    _signal_update_broadcast_suppressed,
)

def test_low_reversal_signal_not_suppressed():
    sig = {"confidence": "LOW", "confidence_explicit": True,
           "reversal_against_position": True}
    assert _low_tier_broadcast_suppressed(sig, broadcast_low=False) is False

def test_low_non_reversal_signal_suppressed():
    sig = {"confidence": "LOW", "confidence_explicit": True}
    assert _low_tier_broadcast_suppressed(sig, broadcast_low=False) is True

def test_low_signal_passes_when_flag_on():
    sig = {"confidence": "LOW", "confidence_explicit": True}
    assert _low_tier_broadcast_suppressed(sig, broadcast_low=True) is False

def test_reversed_update_not_suppressed():
    ev = SimpleNamespace(update_type="REVERSED", confidence="LOW")
    assert _signal_update_broadcast_suppressed(ev, broadcast_low=False) is False

def test_low_target_hit_update_suppressed():
    ev = SimpleNamespace(update_type="TARGET_HIT", confidence="LOW")
    assert _signal_update_broadcast_suppressed(ev, broadcast_low=False) is True
```
(If importing `booksmart.main` at module scope has side effects that break collection,
follow the import idiom the existing main-wiring tests use —
`tests/test_main_snapshot_scheduling.py` shows the pattern.)

### 3.2 F2a — reconstruct joins the COHERENT follow-through cycle
`src/booksmart/signals/repository.py`, `reconstruct_emerging_ab_outcomes` (~634-699):

In the forward walk, capture the coherent row's cycle:
```python
                direction = fv.get("direction")
                follow_through = "PENDING"
                coherent_panel_id = None
                coherent_cycle_id = None
                for later_r, later_fv in parsed[i + 1:]:
                    if later_fv.get("agreement") == "COHERENT":
                        coherent_panel_id = later_r.panel_id
                        coherent_cycle_id = later_r.cycle_id
                        follow_through = (
                            "FOLLOWED_THROUGH"
                            if later_fv.get("direction") == direction
                            else "REVERSED"
                        )
                        break
```
and change the outcome dict:
```python
                outcomes.append(
                    {
                        "panel_id": r.panel_id,
                        "cycle_id": r.cycle_id,
                        "direction": direction,
                        "generated_at": r.generated_at,
                        "follow_through": follow_through,
                        "coherent_panel_id": coherent_panel_id,
                        "coherent_cycle_id": coherent_cycle_id,
                        # The signal the lean PRODUCED: an EMERGING cycle is vote=0
                        # (non-counting) so its own cycle rarely emits — the
                        # follow-through COHERENT cycle is the producing one.
                        "resulting_signal_code": _resulting_signal_code(
                            db, coherent_cycle_id
                        ),
                        # Any signal on the EMERGING cycle itself (non-flow-driven).
                        "emerging_cycle_signal_code": _resulting_signal_code(
                            db, r.cycle_id
                        ),
                    }
                )
```
Update the function docstring's resulting-signal sentence: `The resulting-signal link
is the row's ``cycle_id`` joined to ``staging_signals``.` → `The resulting-signal link
joins the COHERENT follow-through row's ``cycle_id`` to ``staging_signals``
(``resulting_signal_code``); the EMERGING row's own cycle is also joined
(``emerging_cycle_signal_code``) for completeness.` Make the matching one-line fix in
`save_staging_fusion_panel`'s docstring (`…``cycle_id`` (the join key to any resulting
signal)` → `…``cycle_id`` (joined via the COHERENT follow-through cycle by the
reconstructor)`).
Note `_resulting_signal_code(db, None)` must return None — verify the existing
function guards `cycle_id is None` (it filters by equality; add an early
`if not cycle_id: return None` if absent).

Test — extend `tests/ai/test_fusion_emerging_logging.py` (it already exercises
`save_staging_fusion_panel` against the test SQLite session; follow its fixture):
- `test_reconstruct_joins_resulting_signal_on_coherent_cycle`: persist an EMERGING
  panel row (cycle A), then a COHERENT same-direction row (cycle B), then a staging
  signal row carrying cycle_id B (insert via the same repo helper the existing tests
  use, e.g. `save_staging_signal` with `cycle_id=B` — read how staging signals get
  their cycle_id stamped in that test file / `test_specialist_shadow_lineage.py`).
  Assert the outcome row has `follow_through == "FOLLOWED_THROUGH"`,
  `coherent_cycle_id == B`, `resulting_signal_code` NON-null, and
  `emerging_cycle_signal_code is None`.

### 3.3 F2b — schedule the specialist shadow A/B loop
`src/booksmart/main.py` (~5125-5131). Replace:
```python
    # Single specialist-fed signal loop (the sole path). The legacy 60s loop and
    # the three shadow loops (signal_shadow_loop, specialist_shadow_loop,
    # legacy_killzone_shadow_loop) are DISCONNECTED (shadow code retained).
    signal_task = asyncio.create_task(specialist_live_signal_loop())
    shadow_signal_task = None
    specialist_shadow_task = None
    legacy_shadow_task = None
```
with:
```python
    # Single specialist-fed signal loop (the sole path). The legacy 60s loop, the
    # plain staging shadow (signal_shadow_loop), and legacy_killzone_shadow_loop
    # remain DISCONNECTED (shadow code retained). specialist_shadow_loop — the
    # Decision-8 A/B control arm (paired control/specialist signals per pre-killzone
    # cycle onto the staging tables/thread) — IS schedulable behind the shadow
    # master flag; without it AI_SIGNAL_SHADOW_ENABLED built the orchestrator but
    # nothing ever ran, so Decision-8 had no evidence path.
    signal_task = asyncio.create_task(specialist_live_signal_loop())
    shadow_signal_task = None
    specialist_shadow_task = None
    if ai_config.signal_shadow_enabled:
        specialist_shadow_task = asyncio.create_task(specialist_shadow_loop())
        logger.info(
            "Specialist shadow A/B loop scheduled (AI_SIGNAL_SHADOW_ENABLED on)"
        )
    legacy_shadow_task = None
```
(The shutdown block at ~5164-5169 already cancels a non-None task — unchanged.)

### 3.4 Phase-3 verify + commit

```
python -m pytest tests/test_broadcast_gates.py tests/ai/test_fusion_emerging_logging.py \
    tests/test_signal_shadow_loop.py tests/ai/test_specialist_shadow_schedule.py -q
python -m pytest tests -q ; ruff check .
```
Commit subject: `Reversal surfacing reaches Telegram; Decision-8 A/B loop scheduled + join fixed`
Body: LOW gate exempts reversal emissions + REVERSED updates (module-level testable
helpers); reconstruct_emerging_ab_outcomes joins resulting signal on the COHERENT
follow-through cycle; specialist_shadow_loop scheduled behind AI_SIGNAL_SHADOW_ENABLED.

---

## PHASE 4 — EMERGING truth + staged rollout + panel age (findings F1, DP3, F3-code)

### 4.1 DP3 — the counting sub-flag
`src/booksmart/config.py` — REPLACE the whole `flow_emerging_enabled` comment+field
block (~297-305) with:
```python
    # EMERGING flow advisory (Phase 5 / P3): an ADVISORY, NON-COUNTING flow state in
    # the fusion panel. When one flow leg leads directionally while another PRESENT
    # leg is NEUTRAL (none opposing) AND the lean is not exhausted (not SVI
    # ABSORBING), fuse_flow_vote emits agreement="EMERGING" with vote=0, rendered
    # advisory="true". WARNING — this is a PRODUCTION flag, not shadow-only: under
    # the promoted specialist architecture fuse_panel feeds the SOLE live bias path
    # (the hourly fused brief AND the panel injected into every 10-min micro
    # prompt), so flipping it changes the live prompt surface. It does NOT change
    # counted dimensions_aligned by itself (see flow_emerging_counts_lone_leg).
    flow_emerging_enabled: bool = False  # env: AI_FLOW_EMERGING_ENABLED

    # EMERGING lone-leg COUNTING split (go-live DP3): gates the ONE counting change —
    # demoting a LONE present directional leg (siblings ABSENT) from a counted
    # COHERENT +1 to the vote-0 EMERGING lean. Requires flow_emerging_enabled (alone
    # it is inert). Keep OFF to ship the advisory render dark-safe; flip ONLY after
    # the Decision-8 A/B evidence (reconstruct_emerging_ab_outcomes) supports it.
    flow_emerging_counts_lone_leg: bool = False  # env: AI_FLOW_EMERGING_COUNTS_LONE_LEG
```

### 4.2 fusion.py — flag split + honest docstrings
`src/booksmart/ai/specialists/fusion.py`:
1. `fuse_flow_vote` signature:
   ```python
   def fuse_flow_vote(
       findings: dict[str, Finding],
       *,
       emerging_enabled: bool = False,
       emerging_counts_lone_leg: bool = False,
   ) -> FlowVote:
   ```
2. Line ~248: `lone_leading_leg = emerging_enabled and len(non_zero) == 1` →
   ```python
   lone_leading_leg = (
       emerging_enabled and emerging_counts_lone_leg and len(non_zero) == 1
   )
   ```
3. REPLACE the docstring paragraph that begins `` ``emerging_enabled`` (Phase 5 / P3,
   dark by default) surfaces the EARLIEST flow lean …`` through `…byte-identical to
   its pre-P3 behaviour.` with:
   ```
   ``emerging_enabled`` (Phase 5 / P3) surfaces the EARLIEST flow lean as an ADVISORY
   ``EMERGING`` state (``direction`` = the leading leg's sign, ``vote=0``): EXACTLY ONE
   present directional leg, none opposing, the other legs NEUTRAL *or absent* — the
   model-facing contract in ``trader_expert.md`` — UNLESS the lean is already exhausted
   (``_flow_quality`` flags SVI ABSORBING), which falls through to INCONCLUSIVE.
   Pure-NEUTRAL present legs stay INCONCLUSIVE. EMERGING always carries ``vote=0``.

   ``emerging_counts_lone_leg`` gates the ONE counting change: a LONE present
   directional leg whose siblings are ABSENT is counted COHERENT (``vote=+/-1``) unless
   BOTH flags are on, in which case it is demoted to the ``vote=0`` EMERGING lean (the
   leading leg is early evidence, not a confirmed vote). With the count flag OFF the
   counted ledger is byte-identical to pre-P3 in every case — the render flag alone
   only reclassifies the (never-counting) present-NEUTRAL-sibling case from
   INCONCLUSIVE to the advisory EMERGING. NOTE: under the promoted specialist
   architecture ``fuse_panel`` feeds the SOLE production bias path — these flags are
   LIVE production behavior, not a shadow experiment. Both off ⇒ byte-identical
   pre-P3. The flags never touch INTERNAL_DISAGREE / WARMING nor genuine >=2-leg
   COHERENT agreement.
   ```
4. REPLACE the long inline `# DECISION-7 (P3): …` comment block (~234-244) with:
   ```python
   # DECISION-7 (P3) + go-live DP3: a LONE present directional leg
   # (len(non_zero) == 1, siblings NEUTRAL or ABSENT) is the EARLIEST lean. It is
   # demoted from a counted COHERENT vote to the advisory vote-0 EMERGING ONLY when
   # BOTH flags are on — the ONE case where flags change counted
   # dimensions_aligned, and it is LIVE production behavior (fuse_panel feeds the
   # sole bias path). Count flag OFF ⇒ counted ledger byte-identical to pre-P3.
   ```
5. `fuse_panel`: signature gains the same kwarg and threads it:
   ```python
   def fuse_panel(
       panel,
       *,
       emerging_enabled: bool = False,
       emerging_counts_lone_leg: bool = False,
   ) -> FusionPanel:
       …
       flow_vote = fuse_flow_vote(
           findings,
           emerging_enabled=emerging_enabled,
           emerging_counts_lone_leg=emerging_counts_lone_leg,
       )
   ```
6. Module docstring: in the opening summary replace `(or, under the dark-by-default
   ``emerging_enabled`` flag, an ADVISORY ``vote=0, EMERGING`` lean when one leg
   leads, at least one OTHER PRESENT leg is NEUTRAL, none oppose, and the lean is
   unexhausted — a LONE present directional leg with both siblings ABSENT stays
   COHERENT, never EMERGING)` with `(or, under the ``emerging_enabled`` flag, an
   ADVISORY ``vote=0, EMERGING`` lean when one leg leads, none oppose, and the lean is
   unexhausted; the LONE-leg counting demotion additionally requires
   ``emerging_counts_lone_leg`` — see ``fuse_flow_vote``)`.

### 4.3 F3-code — panel `generated_at` + `<panel_age>` injection
`src/booksmart/ai/specialists/fusion.py`:
1. Add import at top: `from datetime import datetime, timezone` (below `import math`).
2. `render_panel_block` — replace the first body line
   `lines: list[str] = ['<specialist_panel id="%s">' % fusion.panel_id]` with:
   ```python
   # Stamp the panel's generation time so downstream consumers (the 10-min micro
   # slots reuse one panel for up to ~75 min) can read its age. panel.generated_at
   # is the fan-out wall-clock epoch (seconds); absent on older fixtures ⇒ no attr.
   generated_at = getattr(panel, "generated_at", None)
   gen_attr = ""
   if isinstance(generated_at, (int, float)):
       gen_attr = ' generated_at="%s"' % datetime.fromtimestamp(
           generated_at, tz=timezone.utc
       ).isoformat(timespec="seconds")
   lines: list[str] = [
       '<specialist_panel id="%s"%s>' % (fusion.panel_id, gen_attr)
   ]
   ```
   and add to the docstring: `The block opens with a ``generated_at`` attribute (UTC
   ISO) when the panel carries its generation epoch.`
3. `src/booksmart/main.py` — add a module-level helper next to
   `_live_specialist_bias_is_current`:
   ```python
   def _panel_block_with_age(snapshot, now: datetime) -> str:
       """The snapshot's panel block plus a <panel_age minutes="N"/> line.

       The hourly panel is reused for every 10-min slot inside its TTL; the age
       line lets the micro temper an aged advisory cue (trader_expert.md) without
       any change to the counting contract.
       """
       age_min = int(
           max(0.0, (now - snapshot.generated_at).total_seconds()) // 60
       )
       return f'{snapshot.panel_block}\n<panel_age minutes="{age_min}"/>'
   ```
   and in `specialist_live_signal_loop` change the generate_signal call (~4254-4258):
   `specialist_panel=snapshot.panel_block,` →
   `specialist_panel=_panel_block_with_age(snapshot, now),`.
   (The hourly BRIEF path keeps the bare `panel_block` — age ≈ 0 there.)

### 4.4 F1 — stale-claim rewrites (comments only)
- `src/booksmart/ai/orchestrator.py` ctor comment (~405-411): replace the whole
  `# P3 EMERGING flow advisory (dark by default). …` block with:
  ```python
        # P3 EMERGING flow advisory. fuse_panel runs on the SPECIALIST orchestrator,
        # which under the promoted architecture is the SOLE production bias path
        # (fused hourly brief + panel_block injected into every live micro prompt) —
        # so this flag is a LIVE production behavior change, NOT shadow-only. It
        # alters the panel RENDER (advisory EMERGING rows); the counted
        # dimensions_aligned changes only when flow_emerging_counts_lone_leg is ALSO
        # on (the lone-leg demotion). Dark by default; flip with A/B evidence.
        self._flow_emerging_enabled = flow_emerging_enabled
        self._flow_emerging_counts_lone_leg = flow_emerging_counts_lone_leg
  ```
- Orchestrator ctor signature: add `flow_emerging_counts_lone_leg: bool = False,`
  directly after the existing `flow_emerging_enabled: bool = False,` parameter
  (find both in the `__init__` signature).
- Both `fuse_panel` call sites (~1724 and ~1960):
  `fusion = fuse_panel(panel, emerging_enabled=self._flow_emerging_enabled)` →
  ```python
        fusion = fuse_panel(
            panel,
            emerging_enabled=self._flow_emerging_enabled,
            emerging_counts_lone_leg=self._flow_emerging_counts_lone_leg,
        )
  ```
- `src/booksmart/main.py` specialist orchestrator construction (~1901-1904): replace
  the comment + kwarg:
  ```python
        # P3 EMERGING advisory lives in fuse_panel, which ONLY this specialist
        # orchestrator runs — and this orchestrator IS the sole production bias
        # path, so these are live production flags (see config.py). Threaded here
        # alone; the prod/raw and shadow-compare orchestrators never fuse a panel.
        flow_emerging_enabled=ai_config.flow_emerging_enabled,
        flow_emerging_counts_lone_leg=ai_config.flow_emerging_counts_lone_leg,
  ```

### 4.5 Phase-4 tests

Extend `tests/ai/test_fusion_flow_collapse.py`:
- `test_lone_leg_counts_when_count_flag_off`: findings = one directional svi leg,
  cvd/program ABSENT; `fuse_flow_vote(f, emerging_enabled=True)` ⇒ agreement
  `COHERENT`, vote ±1 (render flag alone changes nothing counted).
- `test_lone_leg_demoted_when_both_flags_on`: same findings,
  `emerging_enabled=True, emerging_counts_lone_leg=True` ⇒ `EMERGING`, vote 0.
- `test_count_flag_alone_is_inert`: `emerging_counts_lone_leg=True` only ⇒ `COHERENT`.
- `test_present_neutral_sibling_renders_emerging_under_render_flag`: directional svi +
  present-NEUTRAL cvd; `emerging_enabled=True` (count off) ⇒ `EMERGING` vote 0 (and
  pre-P3/flag-off ⇒ `INCONCLUSIVE` vote 0 — no counting difference).
- Keep/adjust existing EMERGING tests to the new kwargs (any test that asserted the
  lone-leg demotion under `emerging_enabled` alone now passes both flags).

Extend `tests/ai/test_specialist_panel.py` (or wherever `render_panel_block` is
asserted): panel with `generated_at=1750000000.0` renders
`<specialist_panel id="…" generated_at="2025-06-15T…+00:00">` (assert the attribute is
present and parses); a panel object without the attribute renders the legacy opening
tag.

New in `tests/test_broadcast_gates.py` or a small main-helper test:
`_panel_block_with_age(SimpleNamespace(panel_block="<specialist_panel id=\"x\">…",
generated_at=now - timedelta(minutes=25)), now)` ends with
`<panel_age minutes="25"/>`.

### 4.6 Phase-4 verify + commit

```
python -m pytest tests/ai/test_fusion_flow_collapse.py tests/ai/test_fusion_alignment.py \
    tests/ai/test_specialist_panel.py tests/ai/test_fusion_emerging_logging.py \
    tests/test_config_shadow.py tests/test_config_specialist_live.py -q
python -m pytest tests/ai/test_prod_orchestrator_unchanged.py -q   # goldens untouched
python -m pytest tests -q ; ruff check .
```
Commit subject: `EMERGING is a live flag: honest docs, lone-leg counting split, panel age stamp`
Body: AI_FLOW_EMERGING_COUNTS_LONE_LEG gates the one counting change (both-flags
required); stale "prod never runs fuse_panel" claims rewritten; panel renders
generated_at; live loop appends <panel_age> per 10-min slot.

---

## PHASE 5 — VALUE_REJECT detector fact (finding A3, code half)

### 5.1 `src/booksmart/ai/orchestrator.py`
- Ctor signature: add `value_reject_detector_active: bool = False,` after
  `reversal_surfacing_enabled: bool = False,` (locate both in `__init__`).
- Ctor body, after the `self._reversal_surfacing_enabled = …` assignment:
  ```python
        # A3 (go-live): feature-fact for the macro grammar. When the VALUE_REJECT
        # detector is live (AI_VALUE_REJECT_ENABLED) the brief prompt carries a
        # <detectors value_reject="ACTIVE"/> line; market_macro.md conditions its
        # VALUE_REJECT trigger on that fact, so a dark detector can never be armed
        # as an activation/invalidation that would then never fire.
        self._value_reject_detector_active = value_reject_detector_active
  ```
- `generate_brief_result` (~1583-1592): after the `brief_panel_kwargs` assignment add
  ```python
            # A3: conditional kwarg ⇒ dark brief USER render byte-identical.
            brief_detector_kwargs = (
                {"value_reject_detector_active": True}
                if self._value_reject_detector_active
                else {}
            )
  ```
  and add `**brief_detector_kwargs,` to the `self.prompts.build_brief_prompt(…)` call
  (after `**brief_panel_kwargs,`).

### 5.2 `src/booksmart/ai/prompt_builder.py`
- `build_brief_prompt` signature: add `value_reject_detector_active: bool = False,`
  after `squeeze_watch_armed_minutes: int = 0,`, and a docstring arg line:
  `value_reject_detector_active: True renders a <detectors value_reject="ACTIVE"/>
  feature-fact line (the macro grammar conditions its VALUE_REJECT trigger on it);
  False (prod dark default) renders nothing — byte-identical.`
- Body: after the `squeeze_section` block (~341-347) add:
  ```python
        # VALUE_REJECT detector feature-fact (A3) — omitted entirely when inactive.
        detector_section = ""
        if value_reject_detector_active:
            detector_section = '<detectors value_reject="ACTIVE"/>\n'
  ```
  and in the `user = f"""…` template change the line `{squeeze_section}` to
  `{squeeze_section}{detector_section}`.

### 5.3 `src/booksmart/main.py`
- Prod orchestrator construction (~1777): after
  `reversal_surfacing_enabled=ai_config.reversal_surfacing_enabled,` add
  `value_reject_detector_active=ai_config.value_reject_enabled,`.
- Specialist orchestrator construction (~1905, before `repo_binding=…`): add
  `value_reject_detector_active=ai_config.value_reject_enabled,`.
- (The plain shadow orchestrator at ~1799 reads prod's brief cache and never
  generates — leave it defaulted False.)

### 5.4 Tests — new `tests/ai/test_value_reject_detector_fact.py`
- Flag-off render: `PromptBuilder().build_brief_prompt(ctx)` contains no `<detectors`;
  explicit `value_reject_detector_active=False` identical to default.
- Flag-on render: `value_reject_detector_active=True` ⇒ `'<detectors
  value_reject="ACTIVE"/>'` present exactly once, positioned before the UOA/data
  sections (assert it appears after the frame and before `<dimensions`).
- Orchestrator threading (mirror `test_prod_brief_call_passes_no_specialist_panel_kwarg`
  in test_prod_orchestrator_unchanged.py): default ctor ⇒ recording builder receives
  NO `value_reject_detector_active` kwarg; ctor with
  `value_reject_detector_active=True` ⇒ kwarg True received.

### 5.5 Phase-5 verify + commit

```
python -m pytest tests/ai/test_value_reject_detector_fact.py \
    tests/ai/test_prod_orchestrator_unchanged.py -q     # goldens still green (dark)
python -m pytest tests -q ; ruff check .
```
Commit subject: `Brief prompt carries VALUE_REJECT detector feature-fact when live`
Body: orchestrator threads AI_VALUE_REJECT_ENABLED as value_reject_detector_active;
<detectors value_reject="ACTIVE"/> rendered only when on; dark render byte-identical.

---

## PHASE 6 — PROMPT BATCH + golden re-pin (C1, C2, DP1, A3-prompt, B-residue, F3-sentence)

All skill-file edits land in ONE phase, then the two SYS goldens are re-pinned ONCE.
Use the wording below VERBATIM (whitespace-exact where shown).

### 6.1 `skills/trader_expert.md`

**(a) B-residue — line 69.** Replace the whole bullet:
```
- **Exhaustion is already filtered out for you.** If flow were HERDING/FADING or SVI were ABSORBING the code would suppress EMERGING (a late lean, not an early one), so `advisory="true"` means the lean is *fresh* — a reason to start hunting the direction, not to fire.
```
with:
```
- **Exhaustion is already filtered out for you.** If SVI were ABSORBING the code would suppress EMERGING (a late lean, not an early one), so `advisory="true"` means the lean is *not exhausted* — a reason to start hunting the direction, not to fire.
```

**(b) F3 tempering — insert a NEW bullet immediately after the bullet above:**
```
- **Temper an aged cue.** The panel is generated hourly and reused across the 10-minute slots — read its age from the `<specialist_panel generated_at="...">` attribute and the `<panel_age minutes="N"/>` line when present. An EMERGING "start hunting" cue older than ~20 minutes should be re-confirmed against the live flow legs in `<evidence_only>` before you begin hunting. This tempers the ADVISORY cue only — the counting contract is unchanged and the panel remains the sole votable ledger.
```

**(c) C2 — line 981.** Replace:
```
- **Session boundaries:** CME resets at 23:00 UTC (SVI/Delta/Volume-Profile reset at the 21:00/22:00 UTC boundary, DST-aware — read near-zero cumulative / empty value as a reset artefact, not balance)
```
with:
```
- **Session boundaries:** SVI/Delta/Volume-Profile reset at the CME session close — 21:00 UTC (summer/DST) / 22:00 UTC (winter), DST-aware; the new Globex session opens an hour later (22:00/23:00 UTC). Read near-zero cumulative / empty value right after the reset as a reset artefact, not balance
```
(Line 234 is already correct — do not touch it.)

### 6.2 `skills/market_macro.md`

**(a) C2 — line 779.** Replace:
```
- **Session boundary:** CME resets at 23:00 UTC; SVI / Delta / Volume-Profile reset there — immediately after, cumulative state is ~0 and must not be read as "neutral flow".
```
with:
```
- **Session boundary:** SVI / Delta / Volume-Profile reset at the CME session close — 21:00 UTC (summer/DST) / 22:00 UTC (winter), DST-aware; the new Globex session opens an hour later (22:00/23:00 UTC). Immediately after the reset, cumulative state is ~0 by construction and must not be read as "neutral flow" or "balanced value" — treat early-session cumulatives and the young value area as provisional until enough has accumulated.
```

**(b) A3 — the VALUE_REJECT grammar line (~277).** Append to the end of the existing
line (same bullet, after `…VALUE_ACCEPT is the mirror of.)`):
```
 AVAILABLE ONLY when the data carries `<detectors value_reject="ACTIVE"/>`; when that fact is absent the detector is not running and this terminal can NEVER fire — do not arm an activation or invalidation on it (choose a different Contract-2 trigger).
```

**(c) C1 — `squeeze_watch: NONE` in all five exemplars.** In each of the five
`<brief_directive>` blocks inside the `<exemplar …>` sections (`defended_range`,
`cascade_prone`, `pre_event`, `balance`, `insufficient_data`), insert a new line
`squeeze_watch: NONE` immediately after the `invalidation: …` line (matching the
Contract-1 field order at line ~241). Five insertions total.

**(d) C1 — new ARMED exemplar.** Insert the following block immediately after the
closing `</exemplar>` of the `insufficient_data` exemplar and before the
`## Cognitive Frameworks` header:

```
<exemplar regime="squeeze_watch_armed">
<brief_directive>
regime: REVERSAL_BOTTOM
bias: LONG
conviction: MODERATE
primary_p: 0.50
dimensions_aligned: 2
invalidation: PRICE_CLOSE:BELOW@2318
squeeze_watch: LONG
alternatives:
- bias: SHORT ; p: 0.30 ; activation: VALUE_ACCEPT:BELOW@VAL
- bias: NEUTRAL ; p: 0.15 ; activation: SVI_REGIME:CHOPPY
</brief_directive>

## PRIMARY HYPOTHESIS
Late sellers exhausting into 2320 after a 28-point down run (REVERSAL / squeeze watch armed): sell aggression is no longer being rewarded while passive bids absorb at the low — archetype-D preconditions partially in place, watching for the trap to complete.
Confidence: MEDIUM · Probability: 0.50

## ALTERNATIVE HYPOTHESES
- CONTINUATION lower: value accepts below the VAL and the down-trend resumes — P: 0.30 — Invalidates primary if: price accepts below value_area_low (VALUE_ACCEPT:BELOW@VAL)
- BALANCE: the down-move dies but no squeeze fuel builds — SVI decays to chop — P: 0.15 — Invalidates primary if: SVI flow_regime prints CHOPPY (SVI_REGIME:CHOPPY)

## KEY EVIDENCE
- 30m returns -28 pts on -9,400 delta but 5m returns +1.2 on -1,800 delta → sell aggression no longer rewarded (axis R against the old trend) → supports A
- 3 HELD absorptions at 2320 on the bid + a large SELL print absorbed with no follow-through → absorption-at-level trap forming → supports A
- PROGRAM:SELL decaying (ofi_zscore 2.4 → 0.8 after 55 min) → prior-trend exhaustion, flow × absorption two-dim base → supports A
- Negative GEX (-31K, MOMENTUM) with put wall 2315 below → squeeze fuel if the reclaim fires → supports A

## KEY LEVELS & TRIGGERS
- 2320.00 — support (heatmap, 3 HELD absorptions + large resting block) — the trap floor; BROKEN here activates B
- 2326.00 — reclaim level (prior VAL edge) — close above completes the squeeze trigger
- 2315.00 — put wall (options) — cascade target if B activates

## ACTION WINDOW
Watch 2320 absorption and the 2326 reclaim in the next 30-60 min: a HELD-then-reclaim above 2326 confirms the squeeze-up; acceptance below the VAL kills it.
</exemplar>
```

**(e) C1 — self-audit item (h).** After the `(g) …` self-audit line (~370) add:
```
(h) **The `squeeze_watch:` line is PRESENT in the directive** — LONG, SHORT, or NONE, never omitted (an omitted field parses as NONE downstream and silently disarms the anticipatory watch).
```

**(f) DP1 — macro price-regime doctrine.** Two edits:
1. Framework 1 returns bullet (~558): change `(5m, 15m, 30m, 1h, 4h)` to
   `(5m, 15m, 30m, 1h, 4h; plus 12h/24h returns-only rows when present)`.
2. Insert the following block after the end of framework 1 (after the line
   `   continuation, reversal, or balance.` at ~576) and before `2. PARTICIPANT MAP`:

```
1b. PRICE REGIME — MTF displacement shape (context for framework 1; NOT a vote)
   - Read from: the "Price regime (displacement axis)" line in `<delta>` — present
     ONLY when the displacement classifier is live. Absent ⇒ skip this framework
     entirely. It labels each window BALANCED / DRIFT_{UP|DOWN} / TRENDING_{UP|DOWN}
     from net returns_points: short 30m/1h, mid 4h/8h, long 12h/24h (the 12h/24h
     rows are returns-only).
   - This is the PRICE / DISPLACEMENT axis (UP/DOWN) — orthogonal to and named
     distinctly from the SVI flow_regime (LONG/SHORT). NEVER merge them and NEVER
     count displacement in the flow tally: displacement is where price has
     travelled; flow is who is leaning. They can legitimately disagree —
     TRENDING_UP price on SHORT-leaning flow is the squeeze/absorption tell
     (evaluate archetype D), not a contradiction to resolve away.
   - Read the SHAPE across windows and weigh it into the CRB state:
     * ALIGNED (all windows one direction) → CONTINUATION context; do not fade it
       without a genuine REVERSAL trigger (level + absorbed flow + exhaustion).
     * DIVERGENT (short-TF DRIFT_/TRENDING_ inside a long-TF BALANCED) → a push
       inside a larger balance ⇒ likely near a range extreme ⇒ REVERSAL / fade
       risk back toward value; confirm with the reversal criteria before arming.
     * NESTED (short-TF BALANCED inside a long-TF TRENDING_) → pause/pullback
       nested in a live trend ⇒ CONTINUATION context on resumption.
     * PROFIT-TAKING (a 4-8h TRENDING_ OPPOSING the 12/24h TRENDING_) →
       retracement: archetype E territory, NOT a reversal unless the reversal
       criteria fire AND the 12/24h trend itself is weakening.
     * BALANCE-AFTER-TREND (a window recently TRENDING_ then collapsed to
       BALANCED — the trend stalled anywhere) → consider REVERSAL OR CONTINUATION;
       resolve with confirmers (HELD absorption at the extreme + no fresh value
       acceptance leans REVERSAL/squeeze; value holding + delta re-expanding
       with-trend leans CONTINUATION).
   - ARCHETYPE-D DUTY: a 12/24h TRENDING_ window is direct evidence of the "prior
     strong trend" precondition — when exhaustion or trap evidence is also
     forming, evaluate archetype D and ARM `squeeze_watch` accordingly.
```

### 6.3 Golden re-pin (`tests/ai/test_prod_orchestrator_unchanged.py`)

1. Run `python -m pytest tests/ai/test_prod_orchestrator_unchanged.py -q`. Expect
   EXACTLY the SYS-hash assertions to fail (both BRIEF and SIGNAL system prompts
   changed). Read the actual hashes from the failure output.
2. **HARD CHECK**: `_GOLDEN_BRIEF_USR` and `_GOLDEN_SIGNAL_USR` assertions must NOT
   have failed. If either did, a prompt edit leaked into the dark USER render — find
   and fix it (nothing in this phase touches prompt_builder or context rendering).
3. Update `_GOLDEN_BRIEF_SYS` and `_GOLDEN_SIGNAL_SYS` to the new hashes.
4. Replace the provenance comment block above the constants (the `# Regenerated
   2026-07-01 …` paragraph) with:
   ```python
   # Regenerated 2026-07-02 (go-live prompt batch): BRIEF_SYS moved — market_macro.md
   # gained squeeze_watch lines in all exemplars + a squeeze_watch_armed exemplar +
   # self-audit (h) (C1), the corrected 21:00/22:00 UTC session-reset doctrine (C2),
   # the VALUE_REJECT detector-fact availability clause (A3), and the 1b price-regime
   # displacement doctrine (DP1). SIGNAL_SYS moved — trader_expert.md's EMERGING text
   # now cites SVI-ABSORBING only (flow-analyst removed), gained the panel-age
   # tempering bullet (F3), and carries the corrected session-reset line (C2).
   # BRIEF_USR / SIGNAL_USR are UNCHANGED: every new user-prompt surface in this pass
   # (<detectors …>, <panel_age …>, generated_at) is flag-gated or panel-path-only and
   # never renders in the empty-panel dark prompts. Prior provenance: P3/P4/P5/Phase-A
   # regen 2026-07-01 (EMERGING skill text, reversal section, price-regime 1b,
   # VALUE_REJECT grammar + flow_regime renders).
   ```
5. Re-run the file → fully green.

### 6.4 Skill-contract tests

Run `python -m pytest tests/ai/test_macro_skill_contract.py
tests/ai/test_micro_skill_contract.py tests/ai/test_specialist_prompts.py -q`. These
pin skill content (sections/exemplars/phrases). Update ONLY assertions that pin
strings this phase changed (e.g. an exemplar-count or squeeze_watch assertion, the
old 23:00 text, the old EMERGING HERDING/FADING sentence). Add one new assertion to
the macro contract test: every `<brief_directive>` block inside `<exemplar` sections
contains a `squeeze_watch:` line.

### 6.5 Phase-6 verify + commit

```
python -m pytest tests/ai -q
python -m pytest tests -q ; ruff check .
grep -n "23:00" skills/market_macro.md skills/trader_expert.md
#   → only the two rewritten lines' "(22:00/23:00 UTC)" open-hour parentheticals
grep -c "squeeze_watch" skills/market_macro.md   # increased by 7 (5 NONE + armed exemplar block + audit h)
```
Commit subject: `Prompt batch: squeeze_watch exemplars, reset-time truth, macro price-regime doctrine, detector fact`
Body: all five exemplars + new armed archetype-D exemplar demonstrate squeeze_watch;
self-audit (h); session reset corrected to 21:00/22:00 UTC (open 22:00/23:00);
VALUE_REJECT grammar conditioned on <detectors> fact; market_macro gains 1b
displacement doctrine; trader_expert EMERGING SVI-only + panel-age tempering;
BRIEF_SYS/SIGNAL_SYS goldens re-pinned, USR goldens verified unmoved.

---

## PHASE 7 — Price-regime calibration gate (DP2)

New file `scripts/calibrate_price_regime.py` — an OFFLINE analysis tool (never runs in
prod; mirrors the conventions of `scripts/backfill_minute_bars.py` for DB access and
of the retired calibrate scripts for report style):

- CLI: `--start YYYY-MM-DD --end YYYY-MM-DD --instrument GC [--dsn …]` (dsn/env
  fallback exactly as `backfill_minute_bars.py` resolves its connection; support
  `--csv PATH` as an alternative input: columns `ts,open,high,low,close` minute bars,
  so it can run against an export when the DB is unreachable).
- For each ladder window in `PRICE_REGIME_THRESHOLDS` (30m, 1h, 4h, 8h, 12h, 24h):
  compute the rolling net return `close[t] - close[t - window]` in points over all
  minute stamps with full window coverage; report per-window `|return|` percentiles
  (p50/p60/p70/p80/p90) — overall AND bucketed by session (ASIA 00-06 UTC, LONDON
  06-12, NY 12-21, per-bucket by the window's END stamp).
- Print a table comparing the current ladder (import
  `booksmart.indicators.delta.price_regime.PRICE_REGIME_THRESHOLDS`) against the
  suggested `drift = p60`, `trend = p80` per window, plus the session spread (max/min
  per-session p60 ratio) as the vol-seasonality indicator.
- Exit code 0 always; pure stdout report; no writes anywhere.
- Add `tests/test_calibrate_price_regime.py`: feed a small synthetic bar CSV
  (deterministic ramp + flat segments) through the CSV path and assert the computed
  30m percentiles match hand-computed values and that the report names every ladder
  window.

Document the GATE in the plan-tracking doc (main repo
`docs/archive/signal-pipeline-go-live-improvements.md` already carries DP2 — no code): DO NOT
flip `AI_PRICE_REGIME_ENABLED` until this script has been run over ≥2 weeks of
recorded minute_bars and the ladder either validated or re-cut from its output
(values would then be edited in `price_regime.py` as a separate, trivially-reviewed
commit). Also honor the existing co-req: `BARS_LOOKBACK_HOURS=25` at flip.

Verify + commit:
```
python -m pytest tests/test_calibrate_price_regime.py -q ; ruff check .
```
Commit subject: `Add offline price-regime threshold calibration script (go-live gate)`

---

## PHASE 8 — Final sweep

1. `python -m pytest tests -q` — green except the known ~6 replay fixture reds
   (unchanged set; list them in the commit body if any remain).
2. `ruff check .` clean.
3. Greps (all must be clean):
   - `grep -rniE "flow_analyst|flowanalyst" src skills tests scripts docs/specialists` → none
   - `grep -rn "prod never runs fuse_panel\|PROD is unaffected" src` → none
   - `grep -rn "resets at 23:00" skills` → none
4. `python -m pytest tests/ai/test_prod_orchestrator_unchanged.py -q` green.
5. Confirm dark defaults one last time in `src/booksmart/config.py`: every
   `AI_ARMED_SETUP / AI_HUNT_DIRECTIVE / AI_VALUE_REJECT / AI_REVERSAL_SURFACING /
   AI_PRICE_REGIME / AI_FLOW_EMERGING*` flag defaults False;
   `AI_BROADCAST_LOW_SIGNALS` False; `AI_SIGNAL_SHADOW_ENABLED` False.
6. Final commit if anything moved in this phase; do NOT push, do NOT merge — the
   branch awaits the user's merge-with-specialist-runtime-WIP + go-live sequencing.

## Appendix — go-live flag sequencing (operator notes, NOT build work)

- The A1 fix activates always-on S1/S2/S3/VALUE_REJECT bias flips the moment it
  deploys (no flag) — the user accepted this scope; VALUE_REJECT additionally needs
  `AI_VALUE_REJECT_ENABLED` for its terminal to exist at all.
- EMERGING rollout: `AI_FLOW_EMERGING_ENABLED` first (advisory render, counting
  unchanged) → gather A/B via `AI_SIGNAL_SHADOW_ENABLED` +
  `reconstruct_emerging_ab_outcomes()` → only then consider
  `AI_FLOW_EMERGING_COUNTS_LONE_LEG`.
- `AI_PRICE_REGIME_ENABLED` stays dark until the Phase-7 calibration gate passes
  (`BARS_LOOKBACK_HOURS=25` co-req at flip).
- P5 visibility: `AI_REVERSAL_SURFACING_ENABLED` alone now produces Telegram output
  (E1) — `AI_BROADCAST_LOW_SIGNALS` no longer needs to ride along.
- Stale `AI_FLOW_ANALYST_*` / `TELEGRAM_FLOW_ANALYST_THREAD_ID` lines in
  `.env`/`.env.prod`/`.env.staging` are inert after Phase 1; delete them at the next
  deploy touch.
