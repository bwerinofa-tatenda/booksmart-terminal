# Frontend v2 — Run Report

Formal log of phase verdicts, council results, arbitrations, and ambiguity rulings for the sprint (per plan §0.4/§5 P11; operator away — rulings recorded here for operator review).

## Pre-P0 — design-authority sync (commit b68c5b3)

- Plan amended through batch 3 (Fable): Regime Monitor + §4.9 historical backfill integration; **custom canvas chart engine decision** (D22 — typed port of the mockup renderer; lightweight-charts removed; Fable's full rationale in session log); mockup = binding appearance authority; base `main@fea679c` in worktree `D:/booksmart-terminal-frontend`; baseline-diff backend gates; council review regime (Fable xhigh per-phase; 30/60/100 councils w/ GPT-5.6-sol; 100% = Fable max + codex REQUIRED).
- pytest baseline @ fea679c: **126 failed / 3389 passed / 27 skipped / 9 errors** (`--continue-on-collection-errors`); full node list: session scratchpad `pytest-baseline-full.txt`. 2 baseline failures live in `tests/websocket/test_outbound_queue.py` (P1 territory — node-by-node diff required).

## P0 — scaffold + design system + kitchen sink

**Implementer:** GREEN on 5 gates (lint / 58 tests / build 244.78 kB / knip / headless both themes; kitchen-sink verified absent from prod bundle).
**Orchestrator line-level checks:** tokens sentinels, D20/D21 pins exact, zero lightweight-charts, no hand-rolled storage, git hygiene — PASS.
**Fable xhigh review:** **APPROVE-WITH-FIXES** — 0 blockers, 0 majors, 7 minor/nit. All 5 gates independently re-run and matched. 5/5 implementer deviations ACCEPTED (incl. `@eslint/js@^9` ERESOLVE pin and the `.tb-right` fidelity-preserving change). Disabled-product redirect ruled CORRECT (D4 "dimmed/OFFLINE" scopes to switcher tiles, P3).
**Fix-cycle 1 (applied):** ModuleCard collapsed-span rule transcribed; rail icon 15px; brand favicon; tsconfig.node strict; DataTable `.ta-r` specificity + test; collapse-key product-route test; Seg letter-spacing aligned to mockup.

### Ambiguity rulings (logged per header stop-and-surface rule)

1. **`.mod.collapsed{grid-column:span 12}` is dead CSS in the mockup itself** — every mockup module carries an inline `span N` that defeats it, so the rendered mockup keeps module width when collapsed. RULING: transcribe the rule (parity with mockup source) and keep it defeated by inline spans (parity with mockup rendering). If full-width collapsed headline rows are ever wanted, drop the inline span while collapsed — operator call, post-sprint.
2. **Rail icon size: plan §3.5 "(rail 18px)" vs mockup-rendered 15px.** Pure appearance conflict → per the operator's binding rule ("final product must look exactly like the mockup"; header: "on appearance conflict the mockup wins") the ORCHESTRATOR RULED **15px**. Fable's dissent (recorded): the plan's parenthetical is a deliberate carve-out, the mockup's 15px is incidental shared-class reuse — 18px would stand under plan-priority. P3's fidelity screenshots will visually validate; trivially reversible if the operator prefers 18px.

## P1 — backend data plane (3 slices)

**Implementer:** COMPLETE — HELLO/subscribe/max_size (1a); 7 new events + serializers + 4 market-hours-gated EventBus loops + DELTA extension (1b); count-based `get_history` dispatcher (22 domains) + `user_settings` migration 0021 + settings actions + `ws_contract.json` (27 events) + 6 §4.7 test modules (1c). Net new pytest failures vs baseline: **0**; 106 new WS tests pass; D27 size caps green.
**Orchestrator line-level checks:** imports clean; git scope = exactly P1 (src/booksmart, alembic, tests, frontend/contract); migration 0021→0020 correct; contract has all 7 new events — PASS.
**Opus 4.8 max review (new per-phase reviewer — Fable conserved):** **APPROVE-WITH-FIXES** — 0 blockers, 1 MAJOR, 3 MINOR, 1 NIT. Independently confirmed: additive-only invariant, `session_cvd` byte-identical, count-based paging per D-H2 (strict `<`, ascending, same-ts group never split, byte-budget keeps ≥1 row), topic filter at the single enqueue point, migration chain, all 7 serializers map to real source types.

**3 sound anchor-drift rulings** (plan §4.3 line-anchors had drifted; implementer verified by symbol): (1) LARGE_TRADE_FT already bus-published — no publish added (correct); (2) no `_killzone_cvd` accumulator exists → see MAJOR fix below; (3) options engine computes everything (correct).

### P1 fix-cycle 1 (applied)
- **[MAJOR] `full_session_cvd` was a silent duplicate of `killzone_cvd`.** The DELTA tracker has one CVD accumulator (`_session_cvd`) reset on EVERY killzone transition — so the wire carried the killzone value under a full-session label (§4.3 requires them distinct; D5 peek renders full as the session sparkline). Mocks (P2) would generate distinct values and mask it; it only surfaces live as a mislabeled number. FIX: added a real `_full_session_cvd` accumulator that survives killzone resets and resets once per trading day at the SYDNEY session open (= CME daily boundary, the trading-day open in the 4-session model). ⚑ **FLAGGED FOR OPERATOR:** confirm the full-session-CVD reset boundary (SYDNEY/CME daily open) matches your intended session-CVD semantics — 1-line change if you want a different boundary (e.g. NY open).

### P1 deferred / accepted (reviewer-concurred)
- **[MINOR] D-H9 stable identity is history-only** (UOA `event_id`, key-level `timestamp` present on history normalizers but not yet on the LIVE serializers). Deferred per P1's additive-only rule (no consumer yet). **TRACKED: before P6 (tape) / P8 (UOA feed), add the matching identity fields additively to the live serializers and lock UOA `event_id` format so live == history**, else hydrate+live double-renders.
- **[MINOR] transient DB error vs end-of-history** — `_load_rows` swallows exceptions → empty page → client reads end-of-history. ACCEPTED as consistent with the count-based tolerant-read contract (D-H2 has no error channel in the reply shape); a transient blip self-heals on reload.
- **[MINOR] pre-existing ruff F841 `shadow_orchestrator` (main.py:2186)** — present at HEAD, NOT introduced by P1 (P1's main.py diff is +104 additive lines elsewhere). Left per the surgical rule; clean separately from P1. Ruff gate holds in the baseline-diff sense (zero new violations from P1).
- **[NIT]** implementer report said "23 history domains" — artifacts are consistently **22** (ws_contract.json + DOMAINS + the parity test). Report misstatement only.

## Pre-P2 — plan-hardening model council (2026-07-12 pm) — commit 42f52d4

Operator-requested extra pass before P2: harden unbuilt phases P2–P11 so implementation is mechanical and reviewers find a clean bill. **Council = Fable 5 max + GPT-5.6-sol ultra** (both independent, read-only).

- **Fable 5 max:** 60 findings (12 BLOCKING, ~30 MAJOR) across P2–P11 + cross-cutting; every finding anchored to the built ws_contract.json / mockup / serializers with paste-ready edit text.
- **GPT-5.6-sol ultra:** codex infra failed 4× on THIS machine (model-at-capacity once; Windows orchestrator_helper STATUS_DLL_INIT_FAILED thrice — C: pagefile-starved at ~0.65GB; the `--dangerously-bypass-approvals-and-sandbox` path was operator-authorized but the helper is used regardless of sandbox mode). GPT's partial runs DID complete full P2–P11 sub-agent audits before dying; **salvaged from codex rollout transcripts** (D:/codex-salvage/) → deduped clean findings. GPT independently corroborated Fable's majors (cross-validation) and added distinct catches (multi-product DataSource keying, leftover cursor-paging prose in §2.3/§4.4, rate-limit-countdown reality, GEX-ladder-history live-only).
- **Synthesis (Opus):** accept all 60 Fable findings + 4 of 5 GPT-distinct (dropped GPT's Intel detail-routes — conflicts with the governing §2.1.1 route table). Fable's edit governs shared locations.
- **Authoring (Fable 5 xhigh):** applied into the plan, 509→631 lines. New anchors §2.1.1/§2.2.1/§3.0/§2.5-additions + sub-slices P3-0 (KILLZONE_UPDATE) / P4a-0 (get_bars before-form). Locked decisions untouched; P0/P1 undisturbed.
- **Verify (Opus):** anchors present, DataSource product-keying in, stale prose purged (cursor/next_cursor now only appear as explicit negatives; §4.4 shows the built {instrument,rows} contract), 7-TF DELTA pinned + 6-TF flagged stale, §5 order line sequences P3-0/P4a-0 correctly. PASS. GPT-verify not possible (codex infra down) — Opus verify substituted; this is a pre-P2 hardening pass, NOT the P11 final council (which still requires codex).

## Pre-P2 — hardening ROUND 2 (2026-07-12 pm → 2026-07-13) — commit 661539e

The GPT-5.6-sol ultra half of the council — thought lost, salvaged only partially before round 1 — actually **completed** (background task b3wqofp87 finished; empty stdout, but the real 1651-line review was written to the 21:04 codex rollout). Recovered in full to `scratchpad/gpt-full-review.md`.

- **Finding:** the complete GPT review **cross-validated** the round-1 plan — the per-phase "Pinned (hardening council)" blocks already covered ~90% of GPT's findings (two independent ultra reviews converging). Per operator ("don't redo everything"), only the genuine **net-new** was integrated.
- **Net-new applied (Fable 5 xhigh, workflow wcthokdhu; surgical, +22 lines net):** (A) model-routing simplification — 30%/60% GPT councils DROPPED, single 100% council (Fable max + GPT xhigh), per-phase Opus 4.8 max review; (B1) ⚑ **D11 UI text-scale** — fixed-px P0 can't scale via root font-size → P3 converts P0 UI-chrome px→rem, appearance-identical at 100% (FLAGGED); (B2) ⚑ **UOA cross-source identity** — new additive backend slice **P8-0** (D-H9 live-event stable id) so P6/P8 dedup is sound (FLAGGED); (C) §4.8 nested-schema runtime guards; §2.5 ChartController hot-path split (applyPriceTick/applyTrade) + 5s price watchdog + product generation token; P10 deploy hardening (atomic dist.next swap, compose-overlay args, pinned Caddy image, CSP/security headers, prod VITE_* stripping); P11 gate robustness (check-no-legacy-client.mjs handling backslash/`cd client`/untracked, ruff precondition, placeholder-body screenshot scope); cross-cutting authority-order + built-component API constraints; P7 external sort control (P0 DataTable headers noninteractive).
- **Fable session-limited on its FINAL changelog message only** — all Edits landed cleanly. **Opus verified:** cursor/next_cursor/truncated count 8=8 vs baseline (no new prose); exactly ONE 100% council (zero 30/60); P8-0 stub well-formed; §T table intact (no truncation); 7-TF DELTA + {instrument,rows} invariants preserved. Committed **661539e** (653 lines). Hardening council DONE.
- **⚑ Two operator ratifications pending (non-blocking; reversible before P3/P8):** (1) D11 px→rem on P0 CSS vs amending D11; (2) UOA slice P8-0 vs waiving D-H9 (source-local dedup only).
