# Adversarial Review — Specialist-Live Promotion (branch `specialist-runtime`)

Date: 2026-06-25
Reviewer: adversarial pass, max thinking effort, read-only.
Scope: the go-live sprint that promotes the specialist-fused workflow onto the
production brief + signal path. Commits under review:
`f5e5b35` (foundations) → `2af5cc9` (nits) → `399b617` (cross-review) →
`df7c363` (adapters) → `08f3edc` (runtime fixes) → `fd5ce79` (live wiring).
Source plans: `docs/specialist-live-workflow-plan.md`, `docs/archive/sprint-specialist-runtime.md`,
`docs/specialists/specialist-runtime-fixes-2026-06-22.md` (now at
`docs/archive/specialist-runtime-fixes-2026-06-22.md`).

Intent: the operator wants to **go live** after this review.

---

## Verdict

**Fix-first → resolved (2026-06-25).** The architecture is sound and the core
orchestrator methods are well-covered. The original review flagged five go-live
hygiene items (one stale red test, a dead "fatal probe in live mode" guard,
stale operator docs, a `:free` specialist slug default, and missing closure-level
integration tests). **Four of the five have now been fixed; the fifth (integration
test coverage of the `main.py` loop closures) is the remaining recommendation.**
See the Resolution log below for what changed.

---

## Resolution log (2026-06-25)

| # | Finding | Status | Change |
|---|---------|--------|--------|
| 1 | Probe fatal-in-live is dead code | **FIXED** | `main.py` startup probe now treats the return value as authoritative: `probe_model()` returning `False` raises `RuntimeError` in live mode; shadow mode keeps warn-and-degrade. |
| 2 | Stale red `evidence_only` test | **FIXED** | `tests/test_prompt_builder_render_fields.py` signal- AND brief-panel tests now assert the prompt_builder's SIX-dimension legend (`3. ABSORPTION-AT-LEVEL` / `Rows play roles`) is SUPPRESSED on the panel path while still present on the empty-panel prod path. **Self-review refinement:** the first cut asserted on `FLOW (collinear -> ONE vote)`, but that string is ALSO emitted by the fusion panel's own legitimate five-dimension legend (`fusion.py:_COLLINEARITY_LEGEND`), so the assertion was vacuous against a real panel — corrected to the unique six-dim discriminator. |
| 3 | `.env.example` / README diverge | **FIXED** | `.env.example` micro→Qwen + veto pinned + a dedicated specialist-live section + the uncomment-to-go-live deploy snippet; README AI block + architecture diagram updated. |
| 4 | `:free` specialist slug default | **FIXED** | `config.py` specialist primary restored to the paid `nvidia/nemotron-3-super-120b-a12b` with a paid `deepseek/deepseek-v4-flash` fallback (the council-rejected `:free` variants are no longer the default). |
| 5 | Missing loop/dispatcher integration tests | **OPEN** | The orchestrator methods are covered; the `main.py` closures (`specialist_live_signal_loop`, `legacy_killzone_shadow_loop`, `generate_killzone_bias_brief`) still lack contract tests. Recommended before relying on the loop wiring. |
| 6 | Production attempts lack lineage columns | **ACCEPTED** | Not changed — lineage is recoverable via the `context_payload` blob and AGENTS.md marks the `signal_attempts` schema intentionally limited. Documented in `.env.example`. |

Original findings preserved verbatim below for the audit trail.

---

## Findings

### [major] `src/booksmart/ai/specialists/runtime.py:218-262` + `src/booksmart/main.py:1816-1822` — the "fatal probe in live mode" guard is dead code

**Problem.** The plan (§5.8) and the acceptance criteria state: *"In live mode, a
specialist model startup probe failure is fatal."* `main.py` implements this as:

```python
try:
    await _specialist_probe_runtime.probe_model()
except Exception:
    if ai_config.specialist_live:
        raise
    logger.warning("Specialist startup probe raised", exc_info=True)
```

But `SpecialistRuntime.probe_model()` (runtime.py:246-252) **catches every
exception and returns `False`** — it is documented "never raises" and the runtime's
own test `test_startup_probe_false_on_a_dead_slug` asserts it returns `False` on a
404/raise. Therefore the `except Exception` branch in `main.py` can never execute:
a dead/unreachable/mis-spelled specialist slug at startup returns `False`, the
`raise` never fires, and the process starts normally.

**Why it's wrong.** In live mode the specialist panel is the *sole votable ledger*
and the *sole source of the production bias brief*. If the specialist model is
unreachable at startup (rate-limited `:free` slug, bad slug, provider outage),
every killzone cycle will DEFER all 8 findings, fuse to a near-empty panel, and
either fail the brief (no live snapshot → the 10-min loop skips every slot →
**production goes silent**) or emit a degenerate directive. The operator gets no
hard stop, only a `WARNING` log line that is easy to miss on a busy startup. The
"fatal" guarantee the plan promised does not exist.

**Suggested fix.** Make the return value authoritative in live mode:

```python
if _specialist_probe_runtime is not None:
    try:
        probe_ok = await _specialist_probe_runtime.probe_model()
    except Exception:
        probe_ok = False
        if not ai_config.specialist_live:
            logger.warning("Specialist startup probe raised", exc_info=True)
    if ai_config.specialist_live and not probe_ok:
        raise RuntimeError(
            "Specialist startup probe FAILED in live mode — refusing to start "
            "with an unreachable specialist model (the fused brief is the sole "
            "production bias source). Fix AI_SPECIALIST_MODEL/provider or disable "
            "AI_SPECIALIST_LIVE."
        )
```

Shadow mode keeps the warn-and-degrade behaviour.

---

### [major] `tests/test_prompt_builder_render_fields.py:1456` — stale red test committed on `main` (full suite is not green)

**Problem.** `test_signal_prompt_injects_panel_and_relabels_evidence_only` fails at
HEAD (`fd5ce79`). It asserts the raw dimensions legend
(`"FLOW (collinear -> ONE vote)"`) is still present when a specialist panel is
injected. But commit `08f3edc` intentionally suppressed that legend on the
panel-present path (`_format_context_sections(..., include_dimensions_legend=not specialist_panel)`,
prompt_builder.py:187-190 / 619-621) — this is the documented F4 fix in
`specialist-runtime-fixes-2026-06-22.md` decision 4: *"When `specialist_panel` is
present: `_format_context_sections(...)` suppresses the legacy six-dimension legend."*

**Why it's wrong.** The code does the intended (new) thing; the test still asserts
the old thing. I verified the test **passed at `2af5cc9`** (the commit before
`08f3edc`) and **fails at `08f3edc` and at HEAD** — so this is a regression
introduced by the runtime-fixes commit, not a pre-existing failure. AGENTS.md
requires a clean `python -m pytest tests -q` before commit; shipping `main` with a
known red test violates that and risks the deploy.ps1 crash-loop/auto-rollback gate
(if the deploy harness gates on test-green) or simply masks future regressions in
this exact area.

**Suggested fix.** Update the assertion to match the new contract: when a panel is
present the legend is suppressed (it lives only inside `<evidence_only>`-adjacent
panel guidance, not as the standalone `<dimensions>` legend). Add the inverse
assertion that the legend IS still emitted on the empty-panel (prod) path, which is
the byte-identity guarantee that actually matters.

---

### [major] `.env.example:95-111` and `README.md` — operator-facing docs/defaults diverge from the live deploy

**Problem.** Plan §6 (`.env.example` and `README.md`) and §5.9 explicitly required
documenting the Qwen micro model, the pinned veto model, `AI_SIGNAL_INTERVAL_SECONDS`,
and the `AI_SPECIALIST_LIVE` / `AI_SPECIALIST_ENABLED` mode flags. None of this was
done. Verified at HEAD:

- `.env.example:95` still says `AI_MICRO_PROVIDER=deepseek`
- `.env.example:96` still says `AI_MICRO_MODEL=deepseek-v4-pro`
- `.env.example:110-111` still says `AI_VETO_PROVIDER=` / `AI_VETO_MODEL=` (empty)
- No `AI_SIGNAL_INTERVAL_SECONDS`, no `AI_SPECIALIST_LIVE`, no `AI_SPECIALIST_ENABLED`
  anywhere in `.env.example` or `README.md`
- `README.md:126/312` still advertises `AI_MICRO_MODEL=deepseek-v4-pro` and
  `(micro: deepseek-v4-pro)`

**Why it's wrong.** The code defaults were silently changed (`config.py:146-147`
micro → `openrouter` / `qwen/qwen3.7-plus`; `:159-160` veto pinned to
`deepseek-v4-pro`). An operator copying `.env.example` to bootstrap a live deploy
gets the *old* DeepSeek micro model and an *empty* veto (which now inherits the
*code* default, not the old empty→inherit-micro behaviour — so the divergence is
subtle and dangerous). The deploy snippet in plan §5.9 was never landed anywhere an
operator can find it. This is exactly the class of silent config drift the plan
tried to prevent.

**Suggested fix.** Land the plan §5.9 deployment snippet in `.env.example` (commented,
clearly labelled "specialist-live deploy") and update the README AI-configuration
block + architecture diagram micro label. Do not write the operator's `.env` — just
make the example authoritative.

---

### [major] `src/booksmart/config.py:208-210` — specialist model default reverted to `:free` variants for a production deploy

**Problem.** The council-approved plan (`sprint-specialist-runtime.md`, Council note
#10) explicitly rejected the `:free` slug: *"`:free` is the Venice-blocked variant"*,
and chose the **paid** route `nvidia/nemotron-3-super-120b-a12b` (no `:free`) as the
specialist default — because free-tier models on OpenRouter are rate-limited/blocked
under load. The current code default is:

```python
specialist_model: str = "deepseek/deepseek-v4-flash:free"
specialist_fallback_models: str = "nvidia/nemotron-3-super-120b-a12b:free"
```

Both the primary and the fallback are `:free` variants.

**Why it's wrong.** In live mode the specialist fan-out is 8 calls × ~14
killzones/day = ~112 specialist calls/day, each on a panel that feeds the *sole*
production bias. Free-tier rate limits (and the documented Venice blocking) make
this the single most likely runtime failure mode for a first live day. Combined with
finding #1 (a dead probe is non-fatal), a rate-limited `:free` slug at the open can
silently DEFER the whole panel and either stall production or emit a degenerate
directive. The slug is swappable in `.env`, so this is not a hard blocker — but
shipping a `:free` default for a money-path contradicts the council decision and
inverts the failure mode the council specifically guarded against.

**Suggested fix.** Restore the paid default `nvidia/nemotron-3-super-120b-a12b` (and
a paid fallback) as the code default, OR at minimum document in `.env.example` that a
live deploy MUST override both to paid slugs. This is a one-line config change with no
code impact (the startup probe will surface a bad slug immediately — *if* finding #1 is
also fixed so the probe is actually fatal).

---

### [major] `tests/` — the live-loop / dispatcher integration seams are untested

**Problem.** Plan §7 mandated three integration test files that do not exist at HEAD:
`tests/test_specialist_live_signal_loop.py`, `tests/test_legacy_signal_shadow.py`,
`tests/ai/test_specialist_live_bias.py`. The only live-mode coverage present is:
- `tests/test_specialist_live_runtime.py` — pure helpers only
  (`_next_utc_interval_boundary`, `_live_specialist_bias_is_current`);
- `tests/test_config_specialist_live.py` — config defaults;
- `tests/ai/test_specialist_live_flag.py` — the startup-guard helper;
- `tests/ai/test_specialist_shadow_lineage.py` — `generate_specialist_live_bias`
  (the orchestrator method) is well-covered (complete-audit-without-paired-signals,
  repaired-brief content, bias-resolved code count).

What is **not** exercised anywhere: the `main.py` closures themselves —
`specialist_live_signal_loop` (emit → `save_signal` *production* path → LOW-tier gate
→ `bot.broadcast_signal`), `legacy_killzone_shadow_loop` (the no-AI / no-dependency
contract), and `generate_killzone_bias_brief` (the live-vs-legacy dispatch and the
invalidate-then-install ordering).

**Why it's wrong.** The riskiest go-live behaviour lives in those closures: that a
live signal lands in `signals` (not `staging_signals`), that the LOW-tier broadcast
gate is preserved, that a failed killzone cycle leaves no usable snapshot, and that the
legacy observer truly touches no orchestrator/provider/repository/EventBus/Telegram.
None of that is asserted. The orchestrator-method coverage reduces but does not
eliminate this risk — the wiring (which orchestrator, which save fn, which thread) is
exactly what a closure-capture bug would silently break.

**Suggested fix.** Add at least the contract-level tests from plan §7: a mocked
`specialist_live_signal_loop` iteration proving (a) a current snapshot → one
`generate_signal` call with the matching panel/brief override + production
`save_signal`; (b) absent/malformed/prior-session snapshot → zero AI calls; (c)
market-closed slot → zero AI calls; and a `legacy_killzone_shadow_loop` test with
mocks that **fail** if any AI/persistence/EventBus/Telegram method is touched.

---

### [minor] `src/booksmart/main.py:3936-3967` — production `signal_attempts` rows carry no specialist lineage columns

**Problem.** The live loop stamps `signal["specialist_cycle_id"]`,
`signal["specialist_panel_id"]`, `signal["specialist_source_killzone"]`, and
`signal["specialist_bias_generated_at"]` onto the signal dict **after**
`generate_signal` returns. `generate_signal` has already written its
`signal_attempts` row (via `_record_attempt_safely`) before these fields exist, and
the production `SignalAttemptModel` (`signals/attempts.py:60-101`) has no
`cycle_id`/`panel_id`/`specialist_*` columns anyway.

**Why it's wrong (mildly).** The specialist lineage is recoverable — the full signal
dict (with lineage) is stored as JSON `payload` in the `signals` table, and the
`cycle_id`/`panel_id` are also inside the gzipped `context_payload` blob (via
`ctx["specialist_bias"]`). So this is an observability rough-edge, not a data-loss
bug. Worth noting because it means you cannot `JOIN signal_attempts → staging_fusion_panels`
for production signals the way you can for staging — G4-style calibration joins will
be staging-only.

**Suggested fix.** None required for go-live (AGENTS.md says the `signal_attempts`
schema limitations are intentionally unfixed). Document the limitation in the live
deploy notes so the operator knows production-attempt lineage lives in
`context_payload`, not a dedicated column.

---

## What I verified

**Read & traced (source):**
- `config.py` — micro→Qwen + veto-pinning defaults, `signal_interval_seconds`,
  `specialist_live` flag, no `model_validator` (startup guard is in `main.py`).
- `ai/orchestrator.py` — `SpecialistBiasSnapshot`, `install/invalidate/get` accessors,
  `_build_specialist_bias_cycle`, `generate_specialist_live_bias`,
  `generate_signal(macro_brief_override=...)` override path, `_pending_brief_refresh`
  suppression when override supplied, `_should_suppress_directional_signal` dedup,
  `_active_bias_tracker` selection, `cache=False` keeping prod's
  `_latest_canonical_brief` untouched.
- `main.py` — task-selection table (4728-4763), `specialist_live_signal_loop`
  scheduling + currency gating, `legacy_killzone_shadow_loop`, `generate_killzone_bias_brief`
  dispatcher (invalidate → generate → publish → install), `_publish_market_brief_result`,
  `_next_utc_interval_boundary`, `_live_specialist_bias_is_current`,
  `_current_gc_session_open`, manual/weekly briefs bypass the dispatcher.
- `signals/repository.py` — `cycle_mode` column, `mark_specialist_cycle_complete`,
  `save_staging_fusion_panel`, digest/lineage reads (legacy NULL → `shadow_compare`).
- `ai/specialists/runtime.py` — `probe_model` never-raises, fallback-model plumbing.
- `ai/specialists/fusion.py` — `fuse_flow_vote`, `FusionPanel.dominant_side` /
  `dimensions_for_bias` (TIE→0), `validate_directive` (one repair then fail),
  bias-resolved code count.
- `ai/prompt_builder.py` — `<evidence_only>` relabel + legend suppression gated on
  `specialist_panel`; empty-panel path byte-identical.

**Decision audit (`specialist-runtime-fixes-2026-06-22.md`):** F1 (bias-resolved
count), F4 (legend/evidence_only), F5 (disagreement vs inconclusive labels) all land
correctly in code and are covered by `test_specialist_shadow_lineage.py` +
`test_directive_validation.py`. F2 (instrumentation, not redesign) and F3 (left
untouched) match the doc. The doc's "adversarial follow-up" TIE→0 fix is real and
verified in `dimensions_for_bias`. No decision in the doc is contradicted by the code.

**External:** confirmed `qwen/qwen3.7-plus` is a valid live OpenRouter slug
(https://openrouter.ai/qwen/qwen3.7-plus).

**Tests / builds run:**
- `tests/test_config_specialist_live.py tests/ai/test_specialist_live_flag.py tests/test_specialist_live_runtime.py` → **11 passed**.
- `tests/ai tests/test_signal*.py tests/test_scheduler.py tests/test_killzone_scheduler.py` → **660 passed**.
- `python -m ruff check` on all touched files → **All checks passed**.
- `python -m pytest tests -q` (full) → **3 failed, 3390 passed, 27 skipped**.
  - `test_signal_prompt_injects_panel_and_relabels_evidence_only` → **sprint regression** (finding #2); verified pass at `2af5cc9`, fail at `08f3edc`/HEAD.
  - `test_gex_buckets::test_all_bucket_equals_standalone_chain_result` and
    `test_options_provider_scheduling::test_run_stream_throttles_second_snapshot` →
    **pre-existing**, fail at the pre-specialist baseline `5af6631` too (unrelated to
    this sprint; reported per AGENTS.md, not counted against the sprint).

**Could not verify:** live behavior against a real Rithmic feed / real OpenRouter
calls (no credentials in this environment); the in-process interaction of the
free-tier specialist slug under real rate-limiting (finding #4 is a config-judgment
call backed by the council note, not something I can reproduce offline).

---

## Second-pass classification (real / not real / overstated)

1. **Probe fatal-in-live is dead code** — **REAL.** Confirmed by reading
   `probe_model` + its own asserting test. Not overstated: in live mode the specialist
   brief is the sole bias source, so a silent dead-probe start is a genuine
   production-stall risk.
2. **Stale red `evidence_only` test** — **REAL.** Bisected across `2af5cc9` → `08f3edc`.
   Not overstated: it is a committed red test on the default branch.
3. **`.env.example` / README not updated** — **REAL.** Verified line-by-line. Not
   overstated: the divergence is exactly the silent-config-drift the plan §6 targeted.
4. **`:free` specialist default** — **REAL** as a config choice; severity is a judgment
   call. Mitigated by `.env` override, so "major" not "blocker." The council note is
   explicit that this was considered and rejected.
5. **Missing live-loop/dispatcher integration tests** — **REAL, but slightly overstated
   at first pass.** The orchestrator *methods* (`generate_specialist_live_bias`) are
   well-covered; only the `main.py` closure wiring is untested. Downgraded from
   "blocker" to "major-for-confidence."
6. **Production attempts lack lineage columns** — **REAL but minor/acceptable.** Lineage
   is recoverable via `context_payload`; AGENTS.md marks the schema intentionally
   limited. Not a go-live blocker.
7. *(Self-refuted during the pass, not listed above):* I initially suspected the live
   loop might double-fire or mis-handle the dedup clock across the 10-min boundary.
   Traced `_should_suppress_directional_signal` (uses `>=`, so a 600s-elapsed repeat is
   correctly *not* suppressed) and the `next_due` advancement (missed slots are skipped,
   no overlap) — **not a bug.** I also suspected manual/weekly briefs might clobber the
   live snapshot; they call `generate_market_brief` directly and never
   `install_live_specialist_bias` — **not a bug.**

---

## Recommended go-live sequence

1. Fix finding #2 (update the stale test assertion) so `pytest tests -q` is green
   modulo the two known pre-existing options failures.
2. Fix finding #1 (make a failed probe fatal in live mode) — this is the real safety net.
3. Fix finding #4 (paid specialist slug default) — or document the `.env` override as
   mandatory in the deploy snippet.
4. Land finding #3 (`.env.example` + README) using the plan §5.9 snippet.
5. Add the closure-contract tests from finding #5 (at minimum the
   `legacy_killzone_shadow_loop` no-dependency mock test and one
   `specialist_live_signal_loop` happy-path-with-production-save test).
6. Then flip `AI_SPECIALIST_LIVE=true` on a single midweek session and watch the
   startup logs for the probe-OK line + the first live bias install before trusting it.
