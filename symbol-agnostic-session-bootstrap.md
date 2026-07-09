# Symbol-Agnostic Implementation — Session Bootstrap (Portable)

**Purpose:** this file replaces the operator's local Claude Code memory, global policies, and cross-session context — none of which exist on the machine that opens this file. Read it in full before touching any code. It governs three phases, in strict order:

1. Remove the buy/sell program suite entirely (backend/pipeline only — see phase 1 scope note).
2. Redo `docs/symbol-agnostic-implementation-plan.md` to reflect that removal.
3. Implement the (updated) plan.

**Freshness:** authored 2026-07-09 from the operator's Claude Code memory plus the state of `docs/symbol-agnostic-implementation-plan.md` on branch `sprint/booksmart-data` at that time. Memory content is point-in-time — verify file:line citations against current code before trusting them as fact; re-sweep rather than trusting any file list below as exhaustive.

## 0. Standing operating policy (apply for the whole engagement)

- Commit messages: clean, human-authored. No `Co-Authored-By` tags, no "Generated with Claude Code" or any AI-attribution footer.
- State assumptions explicitly; if multiple interpretations exist, surface them rather than silently picking one. If something is genuinely unclear, stop and ask rather than guess.
- Minimum code that solves the problem — no speculative abstraction, no unrequested flexibility, no error handling for impossible cases.
- Touch only what the task requires. Don't refactor or "clean up" adjacent code. If unrelated dead code turns up, mention it — don't delete it. Every changed line should trace to one of the three phases below.
- For multi-step work, state a brief plan with a verify step per step before starting.
- Audit discipline (if any step here is later reframed as "audit the work"): present findings only, ask before implementing fixes, adversarially verify each finding before reporting it, prefer small edits, reread a file immediately after each meaningful patch, and stop hard on any patch/apply warning rather than pushing through it.

## 1. Mandatory execution constraint: Fable max plans and reviews

Correction 2026-07-09: the earlier memory saying Fable will not be available at implementation time was wrong. Correct workflow: Fable at max effort is the planner/readiness reviewer at the start of the workflow, and Fable at max effort returns as the read-only reviewer after each phase. Plans are still written at implementation-grade depth with every decision pre-locked, and anything not written down remains a stop-on-gap rather than an invitation to improvise. Treat the plan and this file as the complete design authority. Concretely:

1. Prose is copied verbatim from source docs — never authored, never paraphrased.
2. Config values are transcribed — never re-derived or "corrected".
3. **Stop-on-contradiction:** reality mismatch (an OLD string doesn't match, a referenced line moved, a gate fails unexpectedly) → STOP, surface it, no improvised fixes.
4. **Stop-on-gap:** a needed decision that's absent (not contradicted — simply missing) from the plan or this file → STOP, surface the specific question. Never fill a gap with judgment.
5. Gates are the arbiter — golden snapshot + byte-identity + suite + ruff (+ the buysell-removal grep gate in phase 1) close a step, not reviewer judgment.
6. Review: every non-trivial diff gets an adversarial read-only review by Fable at max effort checking the diff against the written source text — not a general-purpose implementer and never a fixer. Mandatory for phase 1's removal diff and phase 2's plan-redo diff (both are new work this file introduces). For phase 3, follow the plan's own cadence exactly: mandatory for WP1 and WP7b, recommended for the rest (plan §"Execution & model routing" rule 7) — this file does not tighten that.
7. Operator checkpoints: after phase 1 is gate-green, after phase 2's redo is reviewed, at the plan's own checkpoints in phase 3 (after WP3, before GC relaunch, before any `mode: live` flip). Pause for the operator at each.

## 2. Project facts not derivable from the repo

### Calibration methodology
The operator's method for porting BookSmart config values to a new symbol: every GC value was set by observation, so express it as a normalized quantity against a market statistic (ADV-fraction, RTH-rate, ATR-fraction, price-fraction, or percentile-of-tape), then re-derive from the target symbol's own statistic — raw copying GC values to ES/NQ produces confidently wrong signals. The reusable recipe for symbols beyond GC/ES/NQ is `docs/calibration-guide.md`; ES and NQ are already fully worked in `docs/es-calibration-plan.md` / `docs/nq-calibration-plan.md`. Options config uses the same six families as the order-flow indicators even though the options *source* is bespoke per symbol. Measured GC anchors (2026-07-06, from production DB): ADV ≈ 115k, ATR(14) ≈ $120 (2.9%), avg print 1.63, `threshold_contracts=20` = p99.75 of prints (5.3% of volume), reward delta floors = p95 of |net delta| per timeframe, spread 5.2 ticks, RTH share 46%. Gold price ~4,187 as of 2026-07-03 — the repo's `reference_price=3400` default is stale (the plan's own Δ3 fixes this in WP8).

### Shared-spine topology
Locked 2026-07-06/07: one Rithmic bridge, one NATS, ONE shared TimescaleDB `booksmart` (instrument-keyed — per-product DBs were considered and withdrawn), three per-product processes with bulkhead rules (plan appendix A.5). `BOOKSMART_PROFILE` is mandatory; `for_gold()`/`for_es()`/`for_nq()` presets are deleted once `gc-default.yaml` is golden-proven. Telegram: one supergroup, per-product bot tokens, delivery maps are whitelists (an indicator category absent from the map is suppressed at the send choke point, not broadcast — the DB is the operator's console). News is DB-backed with insert-wins dedup arbitration. Retention: 90d raw tick tables, `delta_metrics` extended to ≥120d. Full detail is in the plan itself (decisions 11–16); this paragraph is a pointer, not a substitute.

### Production data location — do not assume connectivity
Production TimescaleDB lives at `D:/booksmart-data/pgdata` on the operator's OTHER (primary) machine, started via `docker compose up -d timescaledb` from a sibling `booksmart` checkout there — **not on this machine**. Prod has been dark since the data sprint, pending relaunch. Nothing in phases 1–3 should assume live DB connectivity from this machine; every gate runs against synthetic/fixture/`observe`-mode data. If any step seems to need live prod access, that is a stop-on-gap (§1 rule 4) — surface it, don't assume a path or credential exists here.

## 3. Task order — strict sequence

### Phase 1 — Remove the buy/sell program suite entirely

**Scope: backend/pipeline only** (operator decision, this session, 2026-07-09). The React client is untouched — this matches the symbol-agnostic plan's own decision 5, which puts all client-side work out of scope (the plan's own de-golding excludes `client/`; treat buy/sell removal the same way). Do not edit anything under `client/`.

**What "the suite" is:** `src/booksmart/indicators/buysell_program/` (`config.py` — `BuySellConfig.for_gold()`, `detection_manager.py`, `bocpd.py`, `__init__.py`) plus every integration point: config wiring, the Telegram delivery thread + formatter, the AI specialist (registry/runtime/contract/fusion/adapters/history), signal triggers, DB persistence (`program_detections` — the plan's WP5 persistence audit lists it as an already-persisted broadcast category), tests, the skills file, specialist docs, README, `.env.example`.

**Known touch points as of 2026-07-09** (one repo sweep at the time this file was written — re-sweep live, do not treat this as exhaustive):

- *Core suite — delete outright:* `src/booksmart/indicators/buysell_program/{config,detection_manager,bocpd,__init__}.py`, `tests/test_buysell_program.py`, `skills/specialists/buysell_program.md`, `docs/specialists/buysell-program.md`.
- *Wiring — edit to remove references, don't delete the file:* `src/booksmart/main.py`, `src/booksmart/config.py`, `src/booksmart/telegram/{bot.py,formatters.py}`, `src/booksmart/ai/{orchestrator.py,prompt_builder.py,context_engine.py}`, `src/booksmart/ai/specialists/{registry.py,runtime.py,contract.py,fusion.py,adapters.py,history.py}`, `src/booksmart/signals/trigger.py`, `src/booksmart/core/{types.py,models.py}`, `docs/specialists/_index.md`, `docs/specialists/_cross_indicator_matrix.md`, `.env.example`, `README.md`.
- *Tests likely needing edits (trim buysell fixtures/assertions, not necessarily the whole file):* `tests/test_indicator_persistence.py`, `tests/test_replay_seeder.py`, `tests/test_telegram_formatters.py`, `tests/test_telegram_bot.py`, `tests/test_specialist_scenarios.py`, `tests/ai/test_specialist_{shadow_lineage,fusion_emerging_logging,history,registry,panel,degrade,contract,assembler,fusion_flow_collapse,fusion_alignment}.py`, `tests/ai/test_prompt_dimensions_directive.py`, `tests/ai/test_directive_validation.py`, `tests/ai/test_micro_skill_contract.py`, `tests/integration/{test_feed_parity.py,test_replay.py,conftest.py}`, `scripts/{replay_session.py,specialist_scenarios.py,audit_pipeline.py}`.
- *DB migration:* `program_detections` (and any buysell-specific columns). Do **not** edit `alembic/versions/0016_retention_honesty_compression.py` or any other already-applied migration. If the table needs dropping, that's a new forward migration — assign it to a work package in the redone plan (phase 2), don't add it ad hoc in phase 1.
- *Leave untouched — historical/dated records, not living docs:* `docs/booksmart-data-sprint-plan.md`, `docs/large-trade-alert-sprint-plan.md`, `docs/bridge-options-storage-improvement-plan.md`, `docs/sprint-specialist-runtime.md`, `docs/sprint-eval-harness-extension.md`, `docs/frontend-spec/*.md`, `docs/market-brief-pipeline.html`, `docs/signal-generation-pipeline.html`. `BookSmart Architecture.drawio` — only touch it if it's confirmed to be a live reference diagram rather than a dated snapshot; check before editing.
- *Explicitly out of scope:* everything under `client/` (e.g. `client/src/features/chart/primitives/VolumeProfile.tsx`, `volumeProfileMath.ts`, `client/src/services/mocks/fixtures/MarketBriefGenerator.ts`) — leave as-is.

**Methodology** (mirror the plan's own WP0 sweep pattern — enumerate, don't guess):

1. `rg -il 'buysell|buy.?sell|BuySell' src scripts tests skills alembic .env.example README.md AGENTS.md` (`config/` doesn't exist yet — it's created in Phase 3 — and `docs/` is intentionally excluded here: the plan itself is Phase 2's job, and the specific specialist-catalog docs named below are handled explicitly, not via a generic docs sweep). This enumeration is the authoritative file list, not the bullets above — but **not every hit is the program**: generic order-flow terminology ("buy/sell volume" in the delta tracker, CVD, SVI, and volume-profile code/tests/skills) is unrelated and must NOT be touched. Only edit/remove a hit that references the `buysell_program` module, `BuySellConfig`, `load_buysell_config`, the `program_detections` table, or its Telegram/specialist/skill wiring.
2. Also update `AGENTS.md`'s indicator-subdirectory listing (currently names `buysell_program` as one of seven subdirectories, five of which carry `for_gold()` classmethods) and the specialist-catalog docs (`docs/specialists/_index.md`, `docs/specialists/_cross_indicator_matrix.md`, `docs/specialists/buysell-program.md`) to drop the retired specialist. If a catalog doc's prose needs rewording rather than deletion (e.g. a vote-count description that assumed the buysell specialist) and no verbatim replacement text exists, that specific wording is a stop-on-gap (§1 rule 4) — don't improvise it, but don't let it block the rest of the removal either.
3. Remove or edit each confirmed hit. Small edits; reread the file immediately after each meaningful patch (§0's procedural discipline). Never push through a patch/apply warning — stop, reread, reapply with exact current context.
4. Gate: `python -m pytest tests -q` and `python -m ruff check src scripts tests` both green; a final `rg -i 'buysell|program_detection' src scripts tests skills AGENTS.md` returns **zero** hits. (Narrower than step 1 on purpose — this pattern only matches the program-specific compound token and the DB table, so it can't false-positive on generic "buy/sell" terminology the way a `buy.?sell` pattern would.)
5. `graphify update .` if `graphify-out/` exists in this checkout.
6. Adversarial review (§1 rule 6) of the full diff before calling phase 1 done.
7. Operator checkpoint. Only then move to phase 2.

### Phase 2 — Redo the plan

Update `docs/symbol-agnostic-implementation-plan.md` **in place** — it is already a living, revision-stamped document (see its existing "Revision 2026-07-07 (operator)" header line); add a new revision line in the same convention rather than silently rewriting history. Goal: internal consistency with a codebase that no longer has the buy/sell suite.

Known spots referencing it as of 2026-07-09 (re-verify live, line numbers will drift once phase 1's own edits and this phase's are applied):

- Context section (~line 13): "buy/sell programs" in the pipeline description — drop or rephrase.
- Appendix A.2 (`config/templates/gc-default.yaml`, block starts ~line 265): the entire `buysell:` config block — remove.
- Appendix A.3 (`config/profiles/gc.yaml`, ~line 411): `buysell: 1033` Telegram thread mapping — remove.
- WP0's golden-snapshot class list ("the 6 factory-backed `load_*_config()` outputs"): `BuySellConfig` is one of the six (transcribed from `buysell_program/config.py:135` per A.2's own annotation) — the snapshot scope shrinks by one; update the count and any explicit enumeration.
- WP2's template schema and WP5's persistence audit (`program_detections` is listed there as an already-persisted broadcast category) — reconcile both against the removal.
- Any Telegram topology counts (decision 13 / appendix A.6) that assumed a `buysell` topic among the 16 — recount.
- Companion docs (`docs/calibration-guide.md`, `docs/prompt-pack.md`, `docs/es-calibration-plan.md`, `docs/nq-calibration-plan.md`) — sweep the same way if they reference buysell/program config; the implementation plan is the doc of record, but companions must stay consistent with it.

This is a **plan-maintenance edit, not a redesign** — the goal is internal consistency after subtraction, not new decisions. If reconciling a section requires a judgment call beyond "remove what no longer applies" (e.g. whether a work package's `[S]/[M]/[L]` size estimate should change), that is a stop-on-gap (§1 rule 4): surface it, don't decide it silently.

Gate: adversarial review (§1 rule 6) of the plan diff against (a) the pre-removal plan text and (b) phase 1's actual code diff — confirming nothing beyond buysell content was touched and nothing buysell-related survives. Operator checkpoint before phase 3.

### Phase 3 — Symbol-agnostic implementation

Follow `docs/symbol-agnostic-implementation-plan.md` (post-redo) exactly as written. Its own "Execution & model routing" section (rules 1–9) already fully specifies implementer model, review cadence, stop-on-gap/stop-on-contradiction, and operator checkpoints — §1 above restates the same doctrine so it survives even without this file. Nothing here overrides the plan's own work-package order or gates.

## 4. Model routing recommendation

Corrected routing: **Fable at max effort plans/checks readiness at the start of the workflow and performs the read-only review after each phase; Opus 4.8 xhigh implements.** The implementer still needs enough judgment to *recognize* gaps rather than fill them, and review remains independent, read-only, and checked against the written plan text.

Apply the **same routing to phases 1 and 2**: removal touches 30+ files across indicators, telegram, AI specialists, signals, DB, and tests (real blast radius, not mechanical find-replace), and the plan redo is design-adjacent editing, not transcription — both call for Fable max review after the phase.

**Token discipline:** delegate mechanical discovery and simple non-complex tasks to simpler models like Haiku and Sonnet before opening source (for example: Haiku file-surface, Sonnet wiring/consumption). Read each in-scope estimate/config section only, and never re-derive intent the plan/memories already record.
