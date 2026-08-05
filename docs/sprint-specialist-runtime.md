# Sprint — Specialist Runtime + Brain Fusion (flag-gated SHADOW)

> Final, build-ready plan. Passed a two-model council (Opus 4.8 design + GPT-5.5 adversarial
> review). Every GPT-5.5 claim below was re-verified against current code before adoption; the
> "Council notes" section records each ADOPT/REJECT with the file:line evidence and the final call
> on every hard fork.

---

## 1. SUMMARY

**Goal.** Add a flag-gated runtime that invokes the 9 indicator specialists as bounded AI calls over
each suite's session evolution + its *designed* cross-inputs, parses each against the uniform
contract with an empty/degenerate guard, fuses the 9 findings into one **code-owned votable ledger**
(flow trio collapsed deterministically to ONE vote; Flow Analyst contributes only quality), and runs
the whole specialist-fused brain **dark, end-to-end, on an isolated shadow path** before any prod
consumption.

**Approach.** A new `src/booksmart/ai/specialists/` package (registry + typed adapters + contract
parser + bounded runtime + deterministic fusion) feeds a rendered `<specialist_panel>` into an
**isolated shadow brief + shadow signal** pipeline that mirrors the proven shadow-staging mechanism
but with its **own** brief cache and `staging_market_briefs` table (the existing shadow orchestrator
reads prod's brief and cannot host a fused brain). Two flags gate it: `AI_SPECIALIST_ENABLED`
(shadow-only build) and `AI_SPECIALIST_LIVE` (prod consumption).

**Net-new vs reuse.** *Reuse:* `_generate_text_with_fallback` call-site (fallbacks + cost telemetry),
`OpenRouterProvider`/`AI_` config pattern, `_load_skill` prompt loader, `_strip_analysis_block`, the
shadow-staging infra (master flag, own `EventBus`, `SignalRepoBinding`, staging repository pattern,
`create_briefs_tables()` SQLite path), and `context_engine.build_context()` as the cross-input
source. *Net-new:* the specialists package, **typed per-specialist adapters** (cross-inputs are
predicates/joins, not static `ctx` paths), a **typed `FusionPanel` with `alignment_score: float`**
from which `dimensions_aligned = floor(...)` is derived and **validated against the LLM directive**,
nine **tracked runtime prompts under `skills/specialists/`** (design docs in `docs/` are gitignored
and absent from the Docker image), and an **isolated shadow brief cache + `staging_market_briefs`
table** with `cycle_id`/`panel_id` linkage across all staging rows.

---

## 2. PLAN

### Phase 0 — Foundations: tracked prompts, identity resolution, eval coverage, contract model

Pure groundwork. No runtime wiring. **Three of these are Phase-0 prerequisites that the original
design wrongly deferred** (absorption identity collision, eval coverage gap, Docker-invisible
prompts).

**0.1 — Move specialist system prompts to a tracked, Docker-visible location.**
- `docs/*` is gitignored (`.gitignore:48`) and **not** copied into the image (`Dockerfile:15-18`
  copies `src/`, `alembic/`, `skills/` only). The design docs under `docs/specialists/*.md` cannot be
  read at runtime in any deployed container.
- All nine specs delimit their prompt with a `## 1. SYSTEM PROMPT` **markdown header** (verified:
  `svi.md:9`, `cumulative-delta.md:17`, `volume-profile.md:11`, `flow-analyst.md:9`,
  `large-trades.md:31`, `options.md:13`, `absorption.md:10`, `buysell-program.md:11`,
  `liquidity.md:30`) — **none** use a ```` ```SYSTEM PROMPT ```` code fence. A fence parser would
  fail; a header parser would be brittle across nine hand-edited docs.
- **Action:** extract each prompt into its own tracked file `skills/specialists/<key>.md` (whole-file
  = the system prompt, exactly like `skills/market_macro.md`). Load via the **existing** `_load_skill`
  mechanism (`prompt_builder.py:94` `SKILLS_DIR`, `:134` `_load_skill`), which already reads
  `skills/<name>.md` and is Docker-visible. **No fence/header parser is built.** The `docs/specialists/*.md`
  files remain the human design source of record; the `skills/specialists/*.md` files are the
  runtime artefact.
- → **verify:** `tests/ai/test_specialist_prompts.py` — `load_specialist_prompt(key)` returns a
  non-empty string for all 9 keys; a unit test asserts each file is > 500 chars (no empty/garbage
  ship); a path test asserts the loader resolves under `SKILLS_DIR` (Docker-copied), never under
  `docs/`.

**0.2 — Resolve the absorption ↔ liquidity identity collision.**
- `absorption.md:328` literally emits `SPECIALIST: liquidity`; the spec text (`absorption.md:316-326`)
  states the absorption read "is delivered inside the **liquidity** specialist contract" and shares
  liquidity's eval scenarios (`_index.md` roster). Running both as independent specialist keys would
  produce two findings keyed `liquidity` — a silent collision.
- **Decision (final call, FORK-adjacent):** **merge absorption into the liquidity specialist as its
  decisive sub-stream.** The roster is **8 specialist keys**, not 9: `liquidity` owns book + heatmap +
  dynamics + targets + **absorption_at_levels** (exactly as `absorption.md` already declares). The
  brain's BOOK-LIQUIDITY dimension (#2) is one vote regardless. Absorption's HELD/BROKEN/REJECTED
  outcomes map onto the liquidity STATE set per `absorption.md:316-326`.
- Throughout this document, "the 9 specialists" is corrected to **the 8 specialists** (svi,
  cumulative_delta, buysell_program, liquidity[+absorption], volume_profile, large_trades, options,
  flow_analyst).
- → **verify:** `tests/ai/test_specialist_registry.py` — `SPECIALISTS` has exactly 8 keys; no two
  emit the same `SPECIALIST:` contract label; the liquidity prompt's body contains the absorption
  sub-stream instructions.

**0.3 — Close the eval-coverage gap (Phase-0 prerequisite, not a later gate).**
- `scripts/specialist_scenarios.py` only defines scenarios for **four** keys: `svi`,
  `cumulative_delta`, `buysell_program`, `liquidity` (verified: `SVI_STATES`/`DELTA_STATES`/
  `PROGRAM_STATES`/`LIQ_STATES` at lines 84-87; no VP/large-trades/options/flow-analyst scenarios).
- **Action:** add minimal contract-shape scenarios (≥3 rows each, mirroring the existing 6-row
  pattern) for `volume_profile`, `large_trades`, `options`, `flow_analyst`, with a `STATE` enum per
  key (transcribed from each spec + `_index.md`). These need not be exhaustive quality scenarios —
  their job is to (a) pin each key's STATE enum and (b) prove the parser round-trips that key's
  contract. Full quality benchmarking stays out of scope.
- → **verify:** `tests/ai/test_specialist_scenarios_coverage.py` — every key in `SPECIALISTS` has at
  least one scenario and a defined STATE enum; `parse_specialist` round-trips a well-formed sample
  for each.

**0.4 — Promote the contract parser + Finding model into the package.**
- Move `parse_specialist` + the contract regexes from `scripts/specialist_scenarios.py` into
  `src/booksmart/ai/specialists/contract.py` (re-import back into the script so the eval harness and
  runtime share **one** parser — no duplication). The current parser (`specialist_scenarios.py:427`)
  extracts `bias/state/trajectory/confidence/report` and sets
  `well_formed = all(bias, state, trajectory present)`; it has **no price field**.
- Add `@dataclass(frozen=True) Finding(specialist_key, bias, state, trajectory, confidence, one_line,
  report, primary_level, primary_level_role, degraded, missing_cross_inputs, retry_count,
  failure_class, raw)`. **Extend the contract with `PRIMARY_LEVEL` (float|null) and
  `PRIMARY_LEVEL_ROLE` (SUPPORT|RESISTANCE|null)** — required by FORK 1's shared-level math (see 0.5).
- Add `STATE_ENUMS: dict[key, set[str]]` and validate STATE against the key's enum; out-of-enum STATE
  → degenerate. `parse_finding(key, text) -> Finding | None` (None = empty/degenerate).
- → **verify:** `tests/ai/test_specialist_contract.py` — well-formed parse per key incl. the new
  `PRIMARY_LEVEL`/`PRIMARY_LEVEL_ROLE` fields; empty string → None; out-of-enum STATE → degenerate;
  the moved regexes still satisfy any test importing `parse_specialist` from the script path.

**0.5 — Decide the shared-level (VP↔book ~1.5) representation now.**
- `bias_tracker.py:270` parses `dimensions_aligned` via `int(dims_raw)` (field type
  `int | None`, `:91`); `int("1.5")` raises → `None`. A fractional vote **cannot** round-trip through
  the existing `<brief_directive>` integer field. The prompt itself instructs the count is taken
  "AFTER collapsing the flow trio" (`prompt_builder.py:291`).
- **Decision (final call, FORK 1):** keep the 1.5 rule but make it **code-owned and integer-safe**.
  The runtime derives `alignment_score: float` in the `FusionPanel` (VP+book co-located ⇒ +1.5 to the
  aligned tally rather than +2). The **directive field stays an integer**: `dimensions_aligned =
  floor(alignment_score)`. The fractional precision lives in `FusionPanel.alignment_score`
  (persisted), the brain/bias_tracker integer contract is unchanged. The shared-level decision needs
  `PRIMARY_LEVEL` (0.4) + the existing `$2.0`/20-tick grid (`HeatmapConfig` tick + the prompt_builder
  price reconstruction).
- → **verify:** covered by Phase 4 fusion tests (floor mapping + co-location detection).

---

### Phase 1 — Per-specialist call + empty/degenerate guard (no outer-retry wrapper)

- `SpecialistRuntime._invoke_one(key, system, user) -> Finding`: calls
  `orchestrator._generate_text_with_fallback(..., generation_type=f"Specialist:{key}",
  primary_provider=specialist_provider, primary_model=specialist_model, temperature=0.2,
  max_tokens=2048, reasoning_effort=specialist_reasoning_effort)`; strips `<analysis>`;
  `parse_finding`.
- **Do NOT add an outer retry wrapper.** `_generate_text_with_fallback` **already** retries the
  primary `PRIMARY_RETRIES = 2` times (`orchestrator.py:206`, loop `range(1 + self.PRIMARY_RETRIES)`
  at `:339`) before fallbacks. An outer single-retry would compound to **6** primary requests. Instead
  **thread a `max_attempts` parameter through `_generate_text_with_fallback`** (default keeps current
  behavior; specialists pass a small value) so the retry budget is explicit and bounded in one place.
- **Empty/degenerate guard (the engine-independent protection the eval memory demands):** if
  `parse_finding` returns None OR output is empty/whitespace OR a reasoning-loop heuristic fires
  (response length at the cap with no `=== READ ===` marker), the call is treated as a degraded
  outcome. Because the *provider* layer already retries, the guard's response is **not** another LLM
  call — it returns a typed **DEFER `Finding`** (`bias=NEUTRAL, state=<key's NEUTRAL-equivalent>,
  trajectory=STABLE, confidence=0.0, degraded=True, failure_class=<empty|loop|parse|timeout>,
  one_line="insufficient evidence (<class>)"`). Record `retry_count` (from the provider layer) and
  `failure_class` on the row.
- **Timeout:** `AI_SPECIALIST_TIMEOUT_SECONDS=110` (just under the provider's `httpx` 120s timeout at
  `providers.py:417`); a wall-clock timeout → DEFER finding, never raises.
- → **verify:** `tests/ai/test_specialist_runtime_guard.py` with a fake provider returning (a) empty
  ⇒ DEFER with `failure_class=empty`; (b) reasoning-loop ⇒ DEFER `failure_class=loop`; (c) good output
  ⇒ finding. Assert **no outer retry** is issued (provider-layer attempts only), the call never
  raises, and `failure_class`/`retry_count` are stamped.

---

### Phase 2 — Registry + typed cross-input adapters + collinearity machine-check

The original "static `CROSS_INPUTS[ctx_path]` table" is insufficient: several cross-inputs are
**predicates/joins**, and Flow Analyst is **not in `ctx`** at all
(`context_engine.py` has no flow_analyst reference; `FlowAnalystRuntime` has no `get_state` — only a
`_live_context` deque, `runtime.py:242`).

**2.1 — Registry.**
- `registry.py`: `SPECIALISTS` (the 8 keys); `load_specialist_prompt(key)` (delegates to
  `_load_skill("specialists/<key>")`, cached); `CROSS_INPUT_SPEC` per key — an ordered list of
  `(adapter_name, label, verb, guard)` entries transcribed from each spec's §2(b) + the matrix, where
  `verb ∈ {CONTEXTUALIZE, CORROBORATE, COLLINEARITY-GUARD}` and `guard ∈ {None, COLLINEARITY}`.

**2.2 — Typed adapters (net-new, the real cross-input plumbing).**
Each adapter returns `CrossInput{available: bool, data: str|None, as_of: float|None,
missing_reason: str|None}`. Build the set the matrix actually needs:
- `FlowRewardAdapter` — CVD `reward_check`/sign for SVI X3 and VP #2 (these *are* in `ctx`, verified
  `svi_flow_regime` and delta render today).
- `WallCoincidenceAdapter` — does a liquidity wall strike coincide with an options wall / VP edge
  (level join over the `$2.0`/20-tick grid).
- `AbsorptionAtLevelAdapter` — signed volume / absorption at a *specific tested level* (level+time
  join), now sourced from the merged liquidity suite.
- `LargePrintAtLevelAdapter` — large print at/just beyond the VP edge (level+direction join).
- `FlowAnalystStateAdapter` — reads `FlowAnalystRuntime._live_context` (`runtime.py:242`) for the
  instrument and normalizes the latest regime snapshot; this is the **only** adapter that reaches
  outside `ctx`, because flow_analyst was never plumbed into `context_engine`.
- Adapters needing only static `ctx` fields (e.g. options #1 reading `program.regime`) are thin
  wrappers over the existing dict; they still go through the `CrossInput` shape so the assembler is
  uniform.
- **Degrade rule:** missing **own** input ⇒ deterministic DEFER **without** an LLM call (cost +
  correctness). Missing **cross** input ⇒ adapter returns `available=False` and the assembler injects
  a `<missing_cross_input name=... reason=... />` marker; the specialist's shipped prompt already
  instructs "degrade to own-fields-only and flag the missing cross-read."

**2.3 — Matrix machine-check.**
- Encode `_cross_indicator_matrix.md`'s allowed/excluded cells as a test fixture. `CROSS_INPUT_SPEC`
  for each key must list **only** allowed (`✓`/`(c)`) sources. **Do not wire `(g)` gap cells**
  (target-only, e.g. Absorption←SVI/DLT/VP, Liquidity←OPT — these are not active today and the specs
  say degrade to own-fields). Asserted invariants: SVI excludes program **and** FA; cumulative_delta's
  SVI/program inputs carry `guard=COLLINEARITY`; flow_analyst takes direction from **CVD only** (one
  sibling); no key admits an excluded collinear sibling.
- → **verify:** `tests/ai/test_specialist_assembler.py` — prompt loads for all 8; a present
  cross-input renders under the correct verb; an absent one renders `<missing_cross_input>` with a
  reason; `FlowAnalystStateAdapter` normalizes a seeded `_live_context`; missing own input yields a
  no-call DEFER; `assert_matrix_consistency()` passes (the matrix is now a machine-checked contract).

---

### Phase 3 — Bounded runtime: semaphore fan-out, full-input cache key, panel cache, evolution buffer

- `SpecialistRuntime.generate_panel(ctx) -> SpecialistPanel`: for each key, append the current
  rendered evolution block to its in-memory ring buffer (cap 6, matching the eval harness's 6-row
  scenarios — makes "session evolution" real with **zero** new persistence).
- **Cache key (fixes stale-cross-input bug):** hash the **concatenation of own evolution block + all
  resolved cross-inputs + model slug + prompt-version hash + instrument + session**. The on-change
  short-circuit reuses the cached finding only when *all* of these are unchanged and the finding is
  fresher than `AI_SPECIALIST_REFRESH_SECONDS`. (Original hashed own-fields-only, so a `reward_check`
  flip from DIVERGENT→ALIGNED would not invalidate the SVI/VP finding.)
- **Bounded concurrency (fixes unbounded `gather`):** issue scheduled calls through an
  `asyncio.Semaphore(AI_SPECIALIST_CONCURRENCY)` (default **3**), each wrapped in
  `asyncio.wait_for(timeout=AI_SPECIALIST_TIMEOUT_SECONDS=110)`, collected with
  `asyncio.gather(return_exceptions=True)`. A timeout/exception ⇒ DEFER finding for that key; the
  panel never blocks.
- Assemble `SpecialistPanel{findings: dict[key, Finding], generated_at, cycle_id, panel_id}` (UUID
  `panel_id`, `cycle_id` from the generating loop). Cache as `self._latest_specialist_panel`.
- **Generation site:** the panel is generated **inside the isolated shadow brief path** (Phase 6),
  gated by `AI_SPECIALIST_ENABLED` + a staleness check vs `AI_SPECIALIST_REFRESH_SECONDS` — **not**
  inside `_ensure_canonical_brief` on the existing shadow orchestrator (that orchestrator reads prod's
  brief and never generates; see FORK 4 / Phase 6).
- → **verify:** `tests/ai/test_specialist_panel.py` — 8 fan-out via a fake provider yields 8 findings;
  a **cross-input change** with unchanged own-fields **does** re-issue the call (cache key includes
  cross-inputs); an unchanged full key issues **0** calls; concurrency never exceeds the semaphore
  bound (assert via an instrumented fake); one timing-out specialist yields a DEFER finding and the
  other 7 succeed; panel cached + reused within the interval.

---

### Phase 4 — Deterministic fusion + the votable ledger (FORK 1) + evidence-only raw sections (FORK 3)

- `fusion.fuse_panel(panel, ctx) -> FusionPanel` produces the **single code-owned votable ledger**:
  - `fuse_flow_vote(panel) -> FlowVote{direction, vote∈{-1,0,+1}, agreement∈{COHERENT,
    INTERNAL_DISAGREE, INCONCLUSIVE, WARMING}, quality}`. **Direction rule (matches current doctrine, not
    2-of-3):** vote is non-zero **only if all present flow legs agree** on `CURRENT_BIAS`; **any**
    opposing non-zero signs ⇒ `vote=0, INTERNAL_DISAGREE`; a flat/mixed-flat or
    degraded non-SVI leg ⇒ `vote=0, INCONCLUSIVE`. A warming SVI ⇒
    `agreement=WARMING, vote=0` (mirrors
    "flow only if SVI past WARMING_UP"). `quality` is set from **flow_analyst** (SPLITTING strengthens
    durability; HERDING/FADING flag exhaustion) and SVI ABSORBING/divergence — **flow_analyst never
    contributes a vote**, only `quality`. This is the structural guarantee FA is a quality descriptor.
  - `fuse_shared_level(vp_finding, liq_finding, ctx) -> weight∈{1.0, 1.5}` using the new
    `PRIMARY_LEVEL` fields + the `$2.0`/20-tick grid; co-located ⇒ VP weight 1.5.
  - `FusionPanel{flow_vote, dim_votes: dict[dim, DimVote], alignment_score: float,
    dimensions_aligned: int = floor(alignment_score), panel_id}`. `alignment_score` sums the
    aligned dimensions with the shared-level weight applied (VP+book co-located contributes 1.5);
    DEFER/degraded findings contribute 0 and are excluded.
- `fusion.render_panel_block(fusion_panel, panel) -> str` emits `<specialist_panel>` with:
  `<flow_vote>` (collapsed, single), `<flow_detail>` (the 3 raw flow findings, labelled "ONE vote —
  ALREADY collapsed; do not re-count"), votable `<dim .../>` rows for the non-flow dimensions
  (volume_profile carrying `vote_weight`), the code-derived `dimensions_aligned` and
  `alignment_score`, plus the existing collinearity legend text verbatim.
- **Suppress the raw-section double-count path (FORK 3 blocker).** `_format_context_sections`
  (`prompt_builder.py:488`) is one monolithic raw render shared by `build_signal_prompt` **and**
  `build_brief_prompt`; it already contains every votable dimension. When a specialist panel is
  present, **relabel those raw sections `<evidence_only>`** with a one-line directive: "These raw
  sections are for citation and trigger construction ONLY — NOT for dimension voting. The
  `<specialist_panel>` is the sole votable ledger; the flow trio is ALREADY collapsed to
  `<flow_vote>`." This is gated by the `specialist_panel` arg being non-empty, so prod (empty) is
  byte-identical.
- **Directive validation (FORK 1, the missing enforcement).** After the shadow brain emits its
  `<brief_directive>`, the runtime parses `dimensions_aligned` and compares it to the code-owned
  `FusionPanel.dimensions_aligned`. On mismatch: **one repair attempt** (re-prompt with the
  code-owned count stated), then **fail the brief** (persist the failure, no silent acceptance). This
  makes "flow is never three votes" a *validated* invariant, not a prompt-adherence hope.
- `prompt_builder.build_brief_prompt` + `build_signal_prompt` gain optional `specialist_panel: str =
  ""`; non-empty ⇒ inject the panel + flip raw sections to `<evidence_only>`; empty ⇒ **byte-identical**
  to today.
- → **verify:** `tests/ai/test_fusion_flow_collapse.py` — all-LONG flow legs ⇒ `vote=+1,
  COHERENT` exactly once; opposing signs ⇒ `vote=0, INTERNAL_DISAGREE`;
  flat/mixed-flat or degraded non-SVI legs ⇒ `vote=0, INCONCLUSIVE`; FA changes only
  `quality`, never vote magnitude; warming SVI ⇒ `vote=0, WARMING`. `tests/ai/test_fusion_alignment.py`
  — VP+book co-located ⇒ `alignment_score` includes 1.5 and `dimensions_aligned = floor(...)`;
  degraded finding contributes 0. `tests/ai/test_directive_validation.py` — a brain directive
  disagreeing with the code count triggers exactly one repair then failure.
  `tests/test_prompt_builder_render_fields.py` extended — `specialist_panel=""` ⇒ byte-identical to
  today; non-empty ⇒ panel present, raw sections relabelled `<evidence_only>`.

---

### Phase 5 — Per-specialist failure / staleness / warmup doctrine

- DEFER on empty/loop/timeout: Phase 1/3. **Missing own input ⇒ no-call DEFER:** Phase 2 (e.g. options
  outage ⇒ options specialist DEFERs without a call). Add: the assembler stamps each evolution block
  with the suite's existing freshness/warmup meta (reuse `_freshness_meta`); a warming/stale suite's
  shipped prompt DEFERs (doctrine lives in the `.md`, no code change).
- Fusion treats a DEFER/degraded finding as vote 0 (excluded from `alignment_score`); `fuse_flow_vote`
  treats warming SVI as `WARMING ⇒ flow vote 0`.
- → **verify:** `tests/ai/test_specialist_degrade.py` — options absent ⇒ options DEFER + **0** calls;
  warming SVI ⇒ flow vote 0; degraded finding contributes 0 to `alignment_score`.

---

### Phase 6 — Isolated shadow pipeline + staging persistence with full lineage (FORK 4)

**This phase replaces the original single-orchestrator approach, which could not work:** the existing
shadow orchestrator is constructed `external_brief_cache=True, brief_source=orchestrator`
(`main.py:1629-1631`) and **reads prod's `_latest_canonical_brief` without generating its own brief**
(`orchestrator.py:537`, enforced by `tests/ai/test_shadow_brief_cache.py:113-147`). Attaching
specialists to its `_ensure_canonical_brief` would yield no fused macro directive — only the micro
prompt would see a panel atop prod's raw-data directive. So the fused brain needs its **own** brief
generation, isolated from prod's cache.

**Four dark stages, each independently shippable/verifiable, before any prod consumption:**

**Stage 6a — Findings-only persistence.**
- `signals/repository.py`: `StagingSpecialistFindingModel` (cols: `panel_id`, `cycle_id`,
  `specialist_key`, `bias`, `state`, `trajectory`, `confidence`, `one_line`, `report`,
  `primary_level`, `primary_level_role`, `degraded`, `failure_class`, `retry_count`,
  `missing_cross_inputs`, `latency_ms`, `provider`, `model`, `generated_at`, `raw`) +
  `save_staging_specialist_findings(panel)` + `ensure_staging_specialist_columns()`, created via the
  `create_briefs_tables()` SQLite path (mirrors `StagingSignalModel`, `repository.py:227-373`). No
  Postgres/alembic.
- → **verify:** seeded panel persists 8 rows; `create_briefs_tables()` idempotent; flag off ⇒ no
  writes.

**Stage 6b — Fusion-only panel persistence + invariant tests.**
- Persist the `FusionPanel` (`panel_id`, `alignment_score`, `dimensions_aligned`, `flow_vote` JSON) to
  a `staging_fusion_panels` table. No brief yet.
- → **verify:** the flow-collapse + alignment invariants (Phase 4) assert against persisted panels;
  G2's structural assertion (flow counted once) is queryable here.

**Stage 6c — Isolated shadow canonical brief.**
- Add `staging_market_briefs` (**does not exist today** — verified) with `panel_id`/`cycle_id`
  columns, and a **separate** shadow brief cache (`_latest_shadow_canonical_brief`) that is **not**
  the prod cache. Construct a brief-generating shadow path (either a second orchestrator with
  `external_brief_cache=False` + specialist panel injected, or a dedicated shadow-brief coroutine) so
  the **fused macro directive** is actually generated and persisted. Directive validation (Phase 4)
  runs here.
- → **verify:** the isolated shadow brief generates + persists with a fused directive whose
  `dimensions_aligned` equals the code-owned count; prod's `_latest_canonical_brief` is **never**
  touched.

**Stage 6d — Paired control/specialist shadow signals.**
- Per cycle, generate **two** shadow signals on the same `cycle_id`: a **control** signal from the
  production raw-data directive and a **specialist** signal from the fused shadow brief. Persist both
  to `staging_signals`/`staging_signal_attempts` with `cycle_id` **and** `panel_id` columns added, so
  every signal/attempt joins back to its findings and panel. This is what makes G4 (decision-quality
  comparison) computable.
- `main.py`: wire all of this **only** inside the existing `if ai_config.signal_shadow_enabled:` block
  **and** under `ai_config.specialist_enabled`. The **prod** `orchestrator` (`main.py:1560`) is
  constructed with `specialist_runtime=None` and no panel ⇒ **byte-identical**.
- **Do NOT add a `SpecialistPanelGenerated` event this sprint.** The shadow `EventBus` is isolated
  (`main.py:1604`) and the WebSocket/monitoring services subscribe to the **prod** bus only — the
  event would dispatch to zero subscribers. Persistence + direct gauges (Phase 7) cover observability.
- → **verify:** `tests/ai/test_prod_orchestrator_unchanged.py` extended — prod orchestrator
  (no `specialist_runtime`, empty panel) produces **byte-identical** brief + signal prompts vs main.
  An integration-style test: a shadow cycle persists 8 findings + 1 fusion panel + 1 shadow brief + 2
  paired signals, all sharing `cycle_id`/`panel_id`; the lineage join
  (`panel → findings → brief → attempts → signals`) returns a connected row set. Flag off ⇒ no rows,
  no event.

---

### Phase 7 — Observability + GO/NO-GO instrumentation

- `monitoring/service.py` gauges (reuse `set_gauge`): `specialist.calls`, `specialist.degraded`,
  `specialist.retry`, `specialist.panel_latency_ms`, `specialist.directive_repair`, per-key
  `specialist.confidence.<key>`. Gauges are **direct calls from the runtime** (no event needed).
- A `specialist_findings_digest` (mirroring `signal_attempts_digest`) reads
  `staging_specialist_findings` + `staging_fusion_panels` for the GO/NO-GO panel.
- Optional staging-thread post of the panel summary, guarded by a thread-id-0 check (like the existing
  flow-analyst post).
- → **verify:** gauges published on a panel generation; digest summarizes a seeded findings table;
  the lineage join powers a paired control-vs-specialist comparison row.

**GO/NO-GO gates** (measured from staging tables, shadow-only, before `AI_SPECIALIST_LIVE`):
- **G1 (well-formedness):** ≥95% non-degraded findings over a full session (the empty/loop guard
  rarely fires ⇒ the paid route is stable, the free-engine failure mode is absent). NO-GO if < 90%.
- **G2 (flow non-double-count, structural):** 100% — every shadow brief's `dimensions_aligned` equals
  `FusionPanel.dimensions_aligned` (the directive-validation invariant, queryable via the lineage
  join). Any failure ⇒ NO-GO.
- **G3 (latency):** p95 panel latency ≤ **45s** AND p95 panel+brief ≤ **90s** (well inside the 300s
  pre-killzone lead budget) AND **zero** added p95 latency on the 60s signal loop (panel is
  cache-read).
- **G4 (decision quality, now computable via the paired design):** over ≥3 CLEAN sessions, the
  **specialist** signal stream shows **no worse** gate-discipline than the **control** stream on the
  same `cycle_id`s (compare `staging_signal_attempts.failed_gate` distributions joined by `cycle_id`)
  AND a manual spot-check confirms `<flow_vote>` agreement labels match the raw flow trio (the panel
  is not manufacturing flow conviction).
- **Migration to live:** only on all gates green, set `AI_SPECIALIST_LIVE=True` (wires the panel +
  fused brief into prod consumption) as a separate deliberate deploy; rollback = flip either flag.

---

### Net-new vs reuse (consolidated)

**REUSE (no behavior change):** `_generate_text_with_fallback` (single specialist call-site,
`generation_type="Specialist:<key>"`, fallbacks + token/cost telemetry; **`max_attempts` threaded
through**) · `OpenRouterProvider`/`ProviderManager`/`AI_` env pattern · `_load_skill` +
`SKILLS_DIR` (loads `skills/specialists/<key>.md`) · `_strip_analysis_block` ·
`context_engine.build_context()` (cross-input source for all adapters except flow_analyst) ·
shadow-staging infra (master flag, `SignalRepoBinding`, own `EventBus`, `create_briefs_tables()`
SQLite pattern, `StagingSignalModel`-style repository) · the existing `<dimensions>` collinearity
legend.

**NET-NEW (minimal):** `src/booksmart/ai/specialists/` (`registry.py`, `contract.py`, `adapters.py`,
`runtime.py`, `fusion.py`) · `skills/specialists/<key>.md` × 8 (tracked runtime prompts) · typed
cross-input adapters · `FusionPanel` with `alignment_score` + directive validation · `Finding` with
`PRIMARY_LEVEL`/`PRIMARY_LEVEL_ROLE` · STATE enums + eval scenarios for the 4 uncovered keys ·
`staging_specialist_findings` + `staging_fusion_panels` + `staging_market_briefs` tables · `cycle_id`/
`panel_id` columns on `staging_signals`/`staging_signal_attempts` · isolated shadow brief cache ·
`<specialist_panel>`/`<flow_vote>`/`<flow_detail>`/`<evidence_only>` prompt blocks · `AI_SPECIALIST_*`
config.

### Downstream consumption (every new capability has a named consumer)

| Capability | Consumer |
| --- | --- |
| `Finding` (per specialist) | `fuse_panel` → `FusionPanel`; persisted to `staging_specialist_findings` (digest + GO/NO-GO) |
| `FlowVote` (collapsed) | rendered `<flow_vote>` → shadow brief directive `dimensions_aligned` → `bias_tracker.parse_brief_directive` → GATE 1 |
| `FlowVote.quality` (FA+SVI) | shadow brief as durability/exhaustion qualifier (archetype-E language) |
| `alignment_score` / `dimensions_aligned` | shadow brief directive (int); validated against the LLM directive; persisted to `staging_fusion_panels` |
| shared-level `vote_weight=1.5` | `alignment_score` confluence math (code-owned) |
| typed adapters (`CrossInput`) | the assembler only |
| `CROSS_INPUT_SPEC` | the assembler + the matrix machine-check test |
| `_latest_specialist_panel` | the **isolated shadow** brief + shadow signal prompts (behind the flag) |
| isolated shadow brief | the paired **specialist** shadow signal (Stage 6d) |
| paired control/specialist signals | `staging_signals`/`staging_signal_attempts` (G4 comparison via `cycle_id` join) |
| gauges | monitoring digest (direct calls; no event) |

### Key files (absolute)

- **Build (new):** `C:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\ai\specialists\`
  (`registry.py`, `contract.py`, `adapters.py`, `runtime.py`, `fusion.py`);
  `C:\Users\Tatenda Bwerinofa\Projects\booksmart\skills\specialists\<key>.md` (8 tracked prompts).
- **Touch:** `...\src\booksmart\ai\orchestrator.py` (thread `max_attempts` through
  `_generate_text_with_fallback`; optional `specialist_runtime` ctor arg), `...\ai\prompt_builder.py`
  (`build_brief_prompt`/`build_signal_prompt` optional `specialist_panel`; `<evidence_only>` relabel),
  `...\config.py` (`AI_SPECIALIST_*`), `...\main.py` (1560 prod ctor `specialist_runtime=None`; 1604+
  shadow block wires the isolated shadow brief + runtime under flag), `...\signals\repository.py`
  (findings/fusion/brief staging models + `cycle_id`/`panel_id` columns), `...\signals\bias_tracker.py`
  (unchanged contract; the int field is preserved by the `floor` mapping),
  `...\core\database.py`/`create_briefs_tables()` path.
- **Reuse-as-source:** `...\scripts\specialist_scenarios.py` (`parse_specialist`/`_contract`, plus the
  4 new keys' scenarios), `...\docs\specialists\*.md` (human design source; prompts copied to
  `skills/specialists/`), `...\docs\specialists\_cross_indicator_matrix.md` (machine-checked fixture),
  `...\src\booksmart\ai\context_engine.py` (adapter source),
  `...\src\booksmart\indicators\flow_analyst\runtime.py` (`_live_context` for `FlowAnalystStateAdapter`).
- **Load-bearing behavior to mirror / respect:** `main.py:1593-1637` (shadow orchestrator),
  `main.py:3422` (event-driven + safety-timer brief refresh — the real backstop, **not** a 15-min
  rebuild), `orchestrator.py:206/339` (`PRIMARY_RETRIES=2`), `orchestrator.py:537` +
  `tests/ai/test_shadow_brief_cache.py:113-147` (shadow reads prod brief — the FORK-4 constraint),
  `providers.py:417` (120s timeout), `bias_tracker.py:270` (int parse), `prompt_builder.py:488`
  (monolithic raw render), `killzones/scheduler.py:46-60` (**14 killzones**).

---

## 3. COUNCIL NOTES

GPT-5.5's review was re-verified against current code before adoption. Verdict on the review itself:
**substantially correct** — 11 of 12 issues confirmed verbatim against code; all 4 hard forks
correctly re-decided. My original design had four genuinely broken premises (runtime-load from
`docs/`, shadow `external_brief_cache`, a fenced-prompt parser, "all cross-inputs already in `ctx`")
plus several wrong constants. Adopted in full where confirmed.

### Hard forks — final decisions

- **FORK 1 (fusion contract).** **Code-owned `FusionPanel` with `alignment_score: float`;
  `dimensions_aligned = floor(alignment_score)` (integer-safe for `bias_tracker`); flow collapsed by
  `fuse_flow_vote` (any disagreement → 0, not 2-of-3); FA contributes `quality` only; the `Finding`
  contract is extended with `PRIMARY_LEVEL`/`PRIMARY_LEVEL_ROLE` so the 1.5 weight is computable; the
  runtime VALIDATES the LLM directive against the code count (one repair, then fail).** Adopted from
  GPT-5.5; the 1.5-keep-via-floor is my refinement (keeps the rule rather than dropping it, while
  honoring the int contract).
- **FORK 2 (cost/latency/scheduling).** **Per-pre-killzone cadence over the 14 real killzones (base
  126 calls/day, cut by the full-input short-circuit); `asyncio.Semaphore(3)` (not unbounded
  `gather`); `AI_SPECIALIST_TIMEOUT_SECONDS=110`; `max_attempts` threaded through
  `_generate_text_with_fallback` (no compounding outer retry); cache key = full own+cross digest +
  model + prompt version; p95 panel ≤45s, panel+brief ≤90s.** Adopted from GPT-5.5.
- **FORK 3 (brain consumption + cross-input assembly).** **Rendered panel as transport (kept), but
  raw indicator sections relabelled `<evidence_only>` when the panel is present (the panel is the sole
  votable ledger); cross-inputs via typed adapters returning `{available, data, as_of,
  missing_reason}` — including a `FlowAnalystStateAdapter` over `_live_context` — NOT a static
  `ctx_path` table.** Adopted from GPT-5.5.
- **FORK 4 (shadow rollout).** **Isolated shadow brief with its OWN cache + new `staging_market_briefs`
  table (the existing shadow orchestrator reads prod's brief and cannot host a fused brain); four dark
  stages (findings → fusion panel → isolated shadow brief → paired control/specialist signals) with
  `cycle_id`/`panel_id` lineage across all staging rows; `AI_SPECIALIST_LIVE` flips prod consumption;
  NO `SpecialistPanelGenerated` event this sprint.** Adopted from GPT-5.5.

### Issues — ADOPTED

1. **Shadow `external_brief_cache` blocks a fused brief (blocker).** ADOPTED. Verified
   `main.py:1629-1631` (`external_brief_cache=True, brief_source=orchestrator`), `orchestrator.py:537`
   (reads prod's `_latest_canonical_brief`, never generates), `test_shadow_brief_cache.py:113-147`
   (asserts exactly this). My single-orchestrator design was structurally incapable of producing a
   fused macro directive. → Phase 6c isolated shadow brief.
2. **Prompts loaded from gitignored / non-Docker `docs/` (blocker).** ADOPTED. Verified
   `.gitignore:48` (`docs/*`), `Dockerfile:15-18` (copies `src/`/`alembic/`/`skills/`, not `docs/`).
   *Refinement:* GPT-5.5 said two specs "do not fence their prompt at all" implying a parse failure —
   in fact **all nine** use a `## 1. SYSTEM PROMPT` markdown header, **none** use a ```` ```SYSTEM ````
   fence, so the right fix is "ship no fence parser; move whole-file prompts to `skills/specialists/`
   and load via the existing `_load_skill`." Same conclusion, corrected mechanism. → Phase 0.1.
3. **Absorption identity collision `SPECIALIST: liquidity` (blocker).** ADOPTED. Verified
   `absorption.md:328` emits `SPECIALIST: liquidity` and `:316-326` says it ships inside the liquidity
   contract. → Phase 0.2 merge absorption into liquidity; **roster is 8 keys, not 9**.
4. **Shared-level 1.5 unimplementable with the current contract (blocker).** ADOPTED. Verified
   `parse_specialist` (`specialist_scenarios.py:427`) has no price field; `bias_tracker.py:270` does
   `int(dims_raw)` (`int("1.5")` raises). → Phase 0.4 contract extension + Phase 0.5/4 `floor`
   mapping.
5. **"All fields already in `ctx`" false for Flow Analyst / FlowAbsorption / UOA (major).** ADOPTED.
   Verified `context_engine.py` has no flow_analyst reference; `FlowAnalystRuntime` has no `get_state`
   (only `_live_context`, `runtime.py:242`). → Phase 2 typed adapters incl. `FlowAnalystStateAdapter`.
6. **Raw sections remain votable → double-count path (major).** ADOPTED. Verified
   `_format_context_sections` (`prompt_builder.py:488`) is one monolithic votable render shared by
   brief + signal prompts. → Phase 4 `<evidence_only>` relabel.
7. **Cadence arithmetic wrong (14 killzones) (major).** ADOPTED. Verified
   `killzones/scheduler.py:46-60` = 14 killzones (ASIA1-3, LON1-4, NY1-7); the "15-min safety rebuild"
   rebuilds scheduler jobs, and the real brief backstop is the event/safety-timer path at
   `main.py:3422`. → FORK 2 / Phase 3 cost envelope corrected.
8. **Timeout 120s + compounding retry (major).** ADOPTED. Verified `providers.py:417` (120s) and
   `PRIMARY_RETRIES=2` (`orchestrator.py:206/339`). → `AI_SPECIALIST_TIMEOUT_SECONDS=110`,
   `max_attempts` threaded through, no outer wrapper (Phase 1).
9. **Hash-only-own-fields cache misses cross-input changes (major).** ADOPTED. → Phase 3 full
   own+cross+model+prompt-version cache key.
10. **Wrong OpenRouter slug (minor).** ADOPTED. Default `AI_SPECIALIST_MODEL` set to
    `nvidia/nemotron-3-super-120b-a12b` (paid route); `:free` is the Venice-blocked variant (per
    memory). Plus a startup 1-token probe before the first panel. (Note: not independently
    re-verified against the live OpenRouter catalogue — it is a config-only value, swappable in `.env`
    with no code change; the startup probe surfaces a 404 immediately.)
11. **Missing control/specialist lineage (minor).** ADOPTED. → `cycle_id`/`panel_id` columns across
    all staging rows + the paired control/specialist design (Phase 6d) so G4 is computable.
12. **`SpecialistPanelGenerated` has no shadow subscriber (nit).** ADOPTED. The event is **not** added
    this sprint; observability is persistence + direct gauge calls. → Phase 6d / Phase 7.

### Issues — REJECTED / refined (kept my approach, with reason)

- **None rejected outright.** Every issue survived refutation against code. The **only** correction in
  the other direction is the mechanism of issue #2: GPT-5.5's "two specs don't fence their prompt"
  understates the problem — *no* spec uses a code fence; all use markdown headers — so I ship **no
  parser at all** and instead make `skills/specialists/<key>.md` a whole-file prompt. This strengthens
  the fix rather than rejecting it.
- **Scope guard retained (not a GPT-5.5 point, restated to bound the build):** matrix `(g)` gap cells
  (e.g. Absorption←SVI/DLT/VP, Liquidity←OPT) are **target-only** and stay unwired; the specs already
  say degrade to own-fields. Surfacing them is a later feature request, explicitly out of scope, so
  the implementer does not wire speculative collinear edges.
