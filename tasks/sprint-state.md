# Symbol-Agnostic BookSmart — Orchestration State

**Owner note:** This file is the resume anchor for the auto-timer (fires ~06:22 +0200, 2026-07-10).
Keep it updated after every phase. Prioritize QUALITY over speed.

## 🔑 RESUME CHECKLIST (read FIRST on any resume) — updated 2026-07-10 13:44
1. **Work in flight?** Check /workflows + `find src/booksmart -name '*.py' -newermt '6 minutes ago'` + newest transcript mtime in `subagents/workflows/wf_d0509d9a-c14/agent-*.jsonl` + `git log`. If a workflow/agent is actively running → DO NOTHING, let it finish.
2. **If stopped/dead:** (a) clean the interrupted WP: `cd repo && git checkout -- src tests config skills 2>/dev/null; git clean -fd src config skills 2>/dev/null` (preserves tasks/ docs/). (b) Resume: `Workflow({scriptPath: "<scratchpad>/impl-wp1c-wp9.js", resumeFromRunId: "wf_d0509d9a-c14"})` — completed WPs replay from cache; interrupted WP re-runs. Script is the CORRECTED one (WP4 Fable-design; WP7b two-source, NO snapshot-UOA; WP8 probed symbology). Durable copy: tasks/impl-wp1c-wp9.js.
3. **If resumeFromRunId FAILS (session died → cache gone):** git has committed WPs (git log). Re-launch the script FRESH but FIRST edit its WPS array to drop already-committed WPs (start at the first uncommitted WP). Never re-run committed WPs on top of their commits.
4. **After WP9 + final gates green:** COUNCIL review = **Fable 5 max + GPT-5.6 Sol xhigh** (GPT via codex plugin), briefed on tasks/reconciled-plan.md + this state + tasks/replan-recon.json + tasks/replan-critique.json + ~/.claude memories. Apply supported fixes. THEN CronList → CronDelete fb897637 and STOP.
5. **DEFERRED (operator only — never autonomous):** Telegram ids/tokens; mode:live flip; GC relaunch; migration-0020-vs-prod (D:/booksmart-data); live ES/NQ soak; flip features.uoa true. See tasks/OPERATOR-TODO.md.

## Crons (session-only, die if the Claude session is killed)
- Recurring hedge **fb897637** ("16,46 * * * *") — DELETE when sprint complete.
- One-shots: 06:22 ✓fired · 11:21 ✓fired · **16:22 e34f9732 (pending)**.

## Durable artifacts (git-committed → survive session death)
- tasks/reconciled-plan.md (FINAL spine, authority) — 61d94e0.
- Checkpoint 5037295: tasks/sprint-state.md, tasks/impl-wp1c-wp9.js, tasks/wp7b-correction.md, tasks/replan-recon.json, tasks/replan-critique.json, scripts/probe_esnq_options.py.
- tasks/OPERATOR-TODO.md · tasks/baseline-tests.txt · docs/es-nq-options-symbology-probe.md (gitignored, on disk).

## WP progress (git log = source of truth)
- COMMITTED: Pre-WP0 (b660fc5,61d94e0) · WP0 (ce4bac2,1cc884a) · WP1a (a113808) · WP1b (304e8f5) · WP1c (a012fcd) · WP1d (04689da) · WP2 (4bedcee,bef39ef,2787a9c) · WP3 (526dd4b) · checkpoint (5037295).
- COMMITTED through **WP7b** (all gate-green): WP4 (3e43d7e,1156396,f679cdd — skills fork {gc,es,nq} + personas/specialists) · WP5 (1906298 — instrument-keying + news_items store + OD-2 retention, migration 0020 AUTHORED not run) · WP6 (1a82334 — synthetic Δ2) · WP7 (d6a4649 — per-chat rate limiter) · WP7b (e8bd75b,bf1d12d — CBOE analytics adapter + CME UOA tap, CORRECTED two-source, probed symbology, premium fix). Task w1vx5jd6f / runId wf_d0509d9a-c14.
- **WP7c IN PROGRESS** (gflows dealer-flow port — additive, GC-safe).
- REMAINING: WP7c → WP7d → WP8 → WP9.

## Goal
Implement `booksmart/docs/symbol-agnostic-implementation-plan.md` (dated 2026-07-05), RE-PLANNED by
Fable (max effort) to account for project changes, IMPLEMENTED by Opus 4.8 (high), REVIEWED by Fable
(max) after each phase. Simpler transcription-only sub-tasks may use Sonnet/Haiku for token efficiency.

## Model routing (operator-directed — REVISED 2026-07-10 mid-sprint)
- PLAN / RE-PLAN: Fable @ max effort — DONE (reconciled-plan.md).
- IMPLEMENT: **Opus 4.8 @ XHIGH** (operator raised from high). Run straight through to WP9, implementer discipline maintained.
- **NO per-WP reviews** (they looped + burned tokens — operator killed the WP1a reviewer). Drop them.
- **ONE end-of-sprint COUNCIL review** after WP9: **Fable 5 @ max + GPT-5.6 Sol @ xhigh** (GPT via codex plugin).
  Council MUST be briefed on this sprint's notes/memories: tasks/reconciled-plan.md, this state file,
  scratchpad/replan-recon.json, scratchpad/replan-critique.json, and ~/.claude memory (MEMORY.md + relevant files).
- **PROMPTS designed by FABLE xhigh; CODE by Opus 4.8 xhigh** (operator, 2026-07-10 ~10:30). The workflow script now runs a
  Fable-xhigh prompt-DESIGN stage before WP4's Opus code stage (writes ES/NQ skills + tokenization + ProductProse to
  scratchpad/prompt-artifacts/); WP4-impl (Opus) and WP8 (Opus) CONSUME those staged artifacts (do not author prose). GC prompt
  content stays byte-identical (golden hash guard). Script edits verified `node --check` OK; WP1c-WP3 prompts unchanged (cache-safe).
- Cheap transcription (pure YAML/docs, no code paths): Sonnet or Haiku (implementer may delegate).

## ⚠️ ES/NQ OPTIONS DESIGN CORRECTION (operator, 2026-07-10 ~11:30)
CBOE index chains (SPX/NDX snapshots) = options ANALYTICS ONLY (GEX/hedging/greeks/walls). **UOA for ES/NQ = CME**
(options-on-futures, real trade prints → genuine BLOCK/SHORT-DATED/VOLUME-SPIKE). REMOVE: CBOE trade-inference (the
UOASnapshotAdapter path) + any "CBOE is the sole options source" assumption. GC options path UNCHANGED (Rithmic both).
- Design DONE (Fable) → scratchpad/wp7b-correction.md. Two slices: (i) CBOE analytics feed (no UOA arm, gate stays OIC-only); (ii) CME UOA tap = 2nd engine-less NatsOptionsFeed reusing the GC UOA pipeline, behind features.uoa (drafts false). WP1c follow-up (uoa_source field) folds INTO WP7b — do NOT reopen WP1c. Premium *100 hardcode fix (ES 50/NQ 20). Symbology injection + capture parse-gate.
- APPLYING: delegate agent a6657b0ca4bb421ca RUNNING → applies B.1-B.5 to tasks/reconciled-plan.md (§4 Options, new §5.7, WP7b/WP7c/WP8 rows) + B.6.1 to docs/prompt-pack.md + B.6.2 to calibration docs (UOA capability/values). NOT touching src/ or OPERATOR-TODO.
- Workflow script EDITED (node --check OK): WP7b read+focus corrected (no snapshot-UOA; two-slice + CME tap); WP4 design gets UOA-posture note. WP7c/WP8 reinforcement skipped — the plan/doc corrections + agents reading corrected plan cover them.
- SEQUENCING: running workflow (wi0yzeet7, 11:22 script) has WP4-Fable-design but not the newest WP7b/UOA edits — FINE: WP4's UOA posture comes from the delegate's corrected prompt-pack (delegate ~done before WP4 design runs). WP7b needs the corrected script → the workflow will die (limit) before WP7b (~6 WPs away) and I resume with the corrected script; if it survives, stop+resume before WP7b.
- Operator flags (5, from correction §E): §H cross-source-enrichment note lands via WP7b/WP8 operator_flags.

## ES/NQ UOA — RATIFICATIONS + LIVE PROBE DONE (operator, 2026-07-10 ~11:40)
- RATIFIED: UOA premium ladders (ES $100K/$2M, NQ $150K/$3M) + adv seeds (ES 500/NQ 50) + dimension weights 45/35/20. (No longer "pending operator ratification"; docs carry the values, marked ratified.)
- LIVE PROBE DONE (scripts/probe_esnq_options.py; bridge stopped→probe→restarted, bridge healthy again):
  **ENTITLEMENT CONFIRMED** for CME ES/NQ options. Symbology captured → **docs/es-nq-options-symbology-probe.md**.
  ES roots: ES(monthly) EW(EOM) EW1-4(Fri weeklies) E1A-E5D(dailies A=Mon..D=Thu) MES(micro). NQ roots: NQ MNQ QN1-4.
  Grammar: {root}{monthCode}{yearDigit} {C|P}{strike}. GetInstrumentByUnderlying=0 (use SearchSymbols/direct subscribe).
  Raw: scratchpad/esnq_probe_results.json + probe_run.log.
- CONSEQUENCE: WP8's uoa_source symbology uses the REAL probed roots (not DRAFT). features.uoa STAYS false — flipping it +
  live soak is still the operator's activation (hard stop 4); the probe cleared the symbology/entitlement blocker.
- TODO (safe point / WP9): update tasks/OPERATOR-TODO.md — probe DONE, entitlement CONFIRMED, ratifications done;
  remaining operator items = flip features.uoa + live soak (hard stop 4), bridge symbol-count headroom.

## ⚠️ CRITICAL RESUME NOTE (WP4 routing)
The RUNNING workflow we8t2lw5w loaded the OLD script (WP4 = single Opus). The edited script (WP4 = Fable design + Opus impl)
takes effect only on the NEXT resume. **Before the current workflow COMMITS WP4, stop it (TaskStop we8t2lw5w) and resume with the
EDITED script:** Workflow({scriptPath: ".../scratchpad/impl-wp1c-wp9.js", resumeFromRunId: "wf_d0509d9a-c14"}). WP1c-WP3 replay from
cache (prompts unchanged); WP4 then runs Fable-design→Opus-impl. If the workflow dies naturally before WP4, just resume with the
edited script. Watch the WP3→WP4 boundary. (WP1d/WP2/WP3 are code — fine to let them finish on the old script first.)
- Extra one-shot timer 5e99962e @ 11:21 (operator-requested), in addition to recurring fb897637.

## Timer / usage hedge
- ONE-SHOT cron f6bd8750 (06:22) FIRED as designed after the 06:20 session-limit reset → resumed work. Auto-deleted.
- NOW: RECURRING cron **fb897637** ("16,46 * * * *", every 30 min, idempotent; replaced 9becb1d7 after routing change) is the ongoing hedge.
  It resumes the WP1c→WP9 workflow (resumeFromRunId) from this state file when idle; SELF-DELETES once the sprint is complete.
- Session usage limit reset was 06:20 Africa/Harare (=+0200). Windows appear ~a few hours; expect multiple.
- If the whole Claude session is killed, crons die (in-memory) — user leaving terminal running.

## Key findings (recon 2026-07-10 03:13)
- Two repos: `booksmart-terminal` (cwd, remote booksmart-terminal.git, branch remove-buysell-program,
  buysell being deleted, NO products/config yet) vs `booksmart` (remote booksmart.git, branch
  sprint/killzone-removal, buysell still present).
- Companion docs present in BOTH repos.
- Plan predates: (a) buysell-program removal (terminal), (b) killzone removal (booksmart).

## RESOLVED DECISIONS (operator, kickoff)
1. Target repo: **booksmart-terminal** (cwd). Implement HERE.
2. Reconciliation posture: **Adapt to actual code + flag genuine product calls at WP boundaries** (don't block now, don't guess silently).

## Reconciliation facts (verified 2026-07-10)
- Plan doc + all companions present in terminal docs/.
- buysell-program: fully removed from src (no dangling refs). DROP buysell template section, BuySellConfig snapshot, buysell delivery thread, detection_manager.py ConcentrationConfig site.
- killzones: scheduler.py + killzones.pine exist; Python KILLZONES dict GONE from src. Plan's configure_killzones mutator + bot.py:22 bind are STALE → reconcile (drop killzone config surface); flag if ambiguous.
- for_gold present on absorption/large_trades/liquidity/svi/volume_profile; for_es/for_nq dead (absorption/liquidity/svi). Retirement (decision 12) still applies.
- TEST GATE: `PYTHONPATH=src python -m pytest` (bare pytest imports sibling booksmart repo). Baseline NOT green (~140 fail / 8 collection errors). Gate = NO net-new failures vs baseline, NOT green.
- Fable AVAILABLE → per-phase review = Fable-max (supersedes plan no-Fable clause). Implementer = Opus 4.8 HIGH.
- prod DARK; alembic head ~0017 (verify); delta_metrics 30d→≥120d (WP5); migrations in dark window.
- Baseline test capture: scratchpad/baseline-tests.txt (background run).

## Deferral (operator-dependent, do NOT block on these)
- Telegram: supergroup id, per-asset topic ids, 3 bot tokens, monitoring group id (A.6).
  Strategy: build code + GC parity profile with existing real values; ES/NQ use placeholder ids +
  mode: observe (never broadcasts). Collect every operator-needed value into OPERATOR-TODO.md.
- No `mode: live` flip, no GC relaunch — those wait for operator (plan's checkpoints).

## Active workflow
- Re-plan (spine) workflow: task w1v7qxnmu / runId wf_3284a4df-b2b
  scriptPath: C:\Users\Tatenda Bwerinofa\.claude\projects\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\d7dbed1f-805a-42eb-bc65-7f0cecd00051\workflows\scripts\symagnostic-replan-spine-wf_3284a4df-b2b.js
- Runbooks workflow wdxnp3dqz FAILED (all 17 agents hit session limit, 0 cached). ABANDONED (see pivot).
- PIVOT (06:22): not re-running the 16-runbook mega-workflow. Instead: (1) finalize spine via single Fable-max
  Agent a1f998901490af3b9 (RUNNING, background) -> write tasks/reconciled-plan.md; (2) implement WP-by-WP directly
  as Opus-high, with a targeted Fable-max runbook + Fable-max review per WP. More token-efficient; real code each window.
- tasks/OPERATOR-TODO.md WRITTEN (scaffold; append per-WP flags as I go).
- Implementation workflow runId(s): TBD (starts after finalize spine lands)

## Implementation order (post-runbooks)
WP0 -> WP1a -> WP1b -> WP1c -> WP1d -> WP2 -> WP3 (review record, non-blocking) -> {WP4,WP5,WP6,WP7,WP7b} -> {WP7c,WP7d} -> WP8 -> WP9.
Each WP: Opus-high implement -> gate (baseline-diff/ruff/golden/graphify) -> Fable-max review -> apply supported fixes.
HARD STOPS (operator only): mode:live flip, GC relaunch, migration 0020 vs prod (D:/booksmart-data), live ES/NQ soak.

## Test baseline
- Collection interrupts on bare run: 8 collection errors (killzone/signals/scheduler tests referencing removed symbols):
  tests/ai/test_specialist_shadow_schedule.py, tests/test_killzone_scheduler.py, tests/test_main_snapshot_scheduling.py,
  tests/test_scheduler.py, tests/test_serializers.py, tests/test_signal_generation_loop.py, tests/test_signal_shadow_loop.py, tests/test_signal_wake.py
- MUST run gates with `--continue-on-collection-errors`. Full baseline: scratchpad/baseline-tests-full.txt (task btrax1f79).
- BASELINE (2026-07-10, current working tree): 129 failed, 3048 passed, 27 skipped, 9 collection errors (~7min).
  Frozen node-id list: scratchpad/baseline-failures.txt (138 lines). GATE = post-WP failing set MINUS this baseline == empty (no net-new).
  Gate cmd: `PYTHONPATH=src python -m pytest tests -q -p no:cacheprovider -o addopts="" --continue-on-collection-errors -rfE`

## Re-plan artifacts (scratchpad/)
- replan-spine.md (39.7KB draft spine), replan-critique.json (verdict needs-revision, 11 gaps), replan-recon.json (8 groups).
- Spine critique BLOCKER/MAJORs + my rulings folded into workflow-2 finalize step. Key rulings:
  * killzones: DROP template section/mutator/snapshot; 4-band UTC classifier stays; ES §5 remap = NON-GOAL (no code target).
  * retention: migration 0020 raises bbo/mbp→90d, delta_metrics→120d; LEAVES trades/options_trades at 730d (irreversible shrink deferred to operator dark-window checkpoint). Migration AUTHORED+tested now, NOT run vs prod.
  * WP3 guard keys on chat_id only. WP0 re-pins 4 _GOLDEN_ hashes AND strips them from baseline same commit. Δ1 excluded from golden fixture. ES/NQ §9 minus killzones AND buysell.
  * after-WP3 = non-blocking review record. Hard stops = live-flip / GC relaunch / migration-vs-prod / live ES-NQ soak only.
- Migration is 0020 (0018=drop-killzone, 0019=drop-program-detections exist; re-verify `alembic heads` before authoring).

## Implementation status (branch symbol-agnostic)
- Pre-WP0 DONE: b660fc5 (buysell removal) + 61d94e0 (baselines + reconciled-plan.md + OPERATOR-TODO.md).
  Authoritative plan = tasks/reconciled-plan.md. Baseline = tasks/baseline-tests.txt (138 ids). ruff baseline = 1 F841.
- Per-WP pattern: background Opus impl agent (edits+gate+commit+report) -> I review report -> Fable-max review agent (mandatory WP1a/b/c/d,WP7b) -> apply supported fixes -> next.
- WP0: DONE. Commits ce4bac2 (golden test + fixture, 33 keys, +5 swept configs) + 1cc884a (hash re-pin + strip 3 baseline ids). Gate green (net-new empty, golden byte-stable, ruff clean, graphify). Baseline now 135 ids. Env isolation verified (_scrub_env + chdir).
- WP1a: DONE + REVIEWED (commit a113808). Fable review was killed by user mid-way but had confirmed month-map dict-identity + registry clean; I verified no-silent-GC-fallback (registry raises loud KeyError; provider root="GC" default is intended compat). Accepted.
- REVIEW-SPEED LESSON: future Fable reviews must NOT re-run the full ~7min baseline suite (impl gate already covers it) — focus on logic + targeted tests only.
- WP1b: DONE + ACCEPTED (commit 304e8f5). Full market-hours migration; net-new 0 (135==135); golden+ruff unchanged; get_market_status contradiction resolved via plan (dead, not ported); +holiday_names field justified for byte-identity; shim deleted; CME_HOLIDAYS re-export. No per-WP review (new routing).
- WP1c→WP9: RUNNING as ONE sequential xhigh workflow.
    **ACTIVE WORKFLOW: task wi0yzeet7 / runId wf_d0509d9a-c14** (resumed 11:22 after WP2 hit the 11:20 limit; NOW on the EDITED script with WP4 Fable-design stage; WP1c/WP1d replay from cache, WP2 re-runs fresh)
    scriptPath: C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\d7dbed1f-805a-42eb-bc65-7f0cecd00051\scratchpad\impl-wp1c-wp9.js
    **RESUME ON LIMIT/DEATH:** (1) FIRST clean the interrupted WP's uncommitted edits so the re-run starts from the last clean commit:
      `cd repo && git checkout -- src tests config skills 2>/dev/null; git clean -fd src config skills 2>/dev/null` (preserves tasks/ + docs/ + untracked scratchpad).
      Then (2) Workflow({scriptPath: <above>, resumeFromRunId: "wf_d0509d9a-c14"}) — completed WPs replay from cache; the interrupted WP re-runs on a clean tree.
    PROGRESS (workflow WPs committed): WP1c a012fcd · WP1d 04689da · [WP2..WP9 pending].
    Halts on any stop-on-gap or net-new>0; on halt I read the workflow result, fix the blocker, and resume.
- AFTER WP9 completes: convene COUNCIL review (Fable 5 max + GPT-5.6 Sol xhigh via codex plugin), briefed on reconciled-plan.md + state + recon/critique JSON + memories. Then, if all clean + gates green, CronDelete 9becb1d7 and STOP.
- LIVENESS TIP: to check a running agent/workflow, use `find src/booksmart -name '*.py' -newermt "6 minutes ago"` (source mtimes), NOT the transcript output-file mtime (which stays stale/0 until completion).

## Progress log
- 03:13 — kickoff; recon done; timer set (cron f6bd8750 @ 06:22); operator answered (repo=terminal, posture=adapt+flag).
- 03:1x — launched re-plan spine workflow (w1v7qxnmu) + full baseline capture (btrax1f79).
- ~03:50 — baseline: 129F/3048P/9E (138 node-ids frozen). Re-plan wf done (Fable works in workflows). Critique=needs-revision, 11 gaps captured.
- ~03:50 — launching workflow-2 (finalize spine + 16 per-WP runbooks + per-runbook verify).
