# Next steps — week of 2026-07-20 → checkpoint review ~Fri 2026-07-24

All soak clocks start at RELAUNCH, not calendar time. Floors are evidence-driven
(operator ruling 2026-07-16): 5-session minimums, no calendar gates.

## 0. Pre-relaunch (weekend / Mon 2026-07-20) — ✅ EXECUTED 2026-07-20 ~01:10 SAST

All items below completed by the backend-relaunch sprint (commits 3e3dff7…a9e96d1,
record in tasks/backend-relaunch-review-log.md): migration 0022 applied to the live DB
(0021→0022), three product processes up (GC live/enforce, ES+NQ observe/shadow, all
construction shadow), Telegram cutover done (profile maps, per-product tokens, env
kill-list), AI_BRIEF_MODE=mech_shadow + all four regime envs flipped (D.6 acknowledged
at the go-gate). Day-1 confirmations: mech_shadow rows landed for ALL THREE products
with brain reference present; GC manual brief sent to the new supergroup; regime_transitions
writable; decision_json columns live. Soak clock (Plan 4 §3.5 + Plan 3 C.3) STARTS NOW.
Remaining operator-side: retire the old GC bot token via BotFather /revoke once the new
topics look right. Watch-items (non-blocking, retrying): FF-calendar 429 on simultaneous
3-process boot; Rithmic history-plant contention on ES/NQ minute-bar backfill.

- [ ] **Telegram cutover** (topology provisioned 2026-07-17): 3 new bot tokens into
      machine-local env files (never committed); `TELEGRAM_GROUP_ID=-1004419477368`;
      thread IDs — Monitoring 1, ES briefs 2 / signals 4, News-all 6, NQ briefs 8 /
      signals 10, GC briefs 12 / signals 14. Retire old GC bot after cutover.
- [ ] **News-ownership ruling** (one line): which single process posts to shared News
      topic 6 (all three products consume the same USD/high-impact FF stream —
      without an owner the same event posts three times).
- [ ] **`.env.prod`: `AI_BRIEF_MODE=mech_shadow`** (Plan 3 flip — mech canonical,
      brain demoted to diff reference).
- [ ] **Profiles**: GC = emission `enforce` (approved) + `archetype_construction: shadow`;
      ES/NQ = observe mode, emission `shadow`, optionally `archetype_construction: shadow`
      (early-soak ruling, OPERATOR-TODO §Plan 4).
- [ ] **Deploy branch tip `0d36f46` + relaunch.** Day-1 confirmations:
      `construction.divergence` lines in GC logs; `staging_mech_directives` rows with
      `brief_mode="mech_shadow"` + populated `brain_*`; Telegram posts landing in the
      new topics.

## 1. During the soak (passive, ~Mon–Fri)

- [ ] GC first-week GATED review (Plan 1 enforce live for the first time; known
      cosmetic: `/signal_stats` doesn't itemize GATED yet).
- [ ] Regime label-frequency sanity read vs CDF parity (~1 week; rolling, non-gating).
- [ ] Optional slotted work per earlier rulings: FX desk build ("during soaks" slot)
      and/or frontend v2 sprint. Both have complete specs; neither touches the spine.

## 2. Checkpoint review (~Fri 2026-07-24, if relaunch happened Mon)

**Plan 4 §3.5 (gates Commit 4):**
- [ ] Floors met? ≥5 complete GC sessions AND ≥30 ACTIVATED shadow signals
      (activation = entry-zone touch; may lag the session floor — wait for it).
- [ ] Run replay: `PYTHONPATH=src python scripts/replay_signal_construction.py
      --since <relaunch-ISO> --output tasks/archetype-construction-replay-report.md`
      with read-only DSN in `BOOKSMART_RO_URL`. FIRST REAL DB RUN — SQL is
      runtime-unproven; check the confirmation list in `tasks/plan4-commit-review-log.md`
      (Commit 3 record-only item 1) before trusting numbers.
- [ ] Five sufficiency checks: 100% nested telemetry; path coverage ≥95%; extrema
      discrepancy >1 tick on ≤5%; every would-enforce block shows its intended reason;
      then WRITTEN APPROVE (or not — no approval = Plan 4 stays shadow, nothing blocks).
- [ ] On APPROVE: remove the GC soak line pre-authoring, then the Commit 4 session —
      Opus xhigh implements, Fable XHIGH per-commit review, Codex `gpt-5.6-sol` xhigh
      whole-plan + Fable xhigh verification. Commit-4 obligations already queued in the
      review log (real-prompt-builder byte-equality tests; §4.2 data-unavailable render pin).

**Plan 3 C.3 checkpoint (gates brain RETIREMENT, same ≥5-session floor):**
- [ ] Review mech-vs-brain diff over the soak (`staging_mech_directives` mech_shadow rows,
      C.1 reference-health/match cells). If satisfied → `AI_BRIEF_MODE=mech` (ends the
      brief-brain LLM spend). Rollback at any point = `shadow`.

**NOT due yet:** ES/NQ emission-enforce checkpoints (≥40 outcome-bearing signals/symbol,
likely 1–2 weeks); ES/NQ construction enforce (blocked until their emission is enforce);
queued planning items (Plan 2 §1.4 amendment + F5 dim-weights; WP10 B/C/D; OIC removal).
