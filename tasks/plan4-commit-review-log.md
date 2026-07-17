# Plan 4 — per-commit review log

Cadence: Opus 4.8 xhigh implements; Fable 5 adversarial review after each commit — high for Commits 1–2, xhigh for Commits 3–4 (operator rulings 2026-07-17); whole-plan Codex `gpt-5.6-sol` xhigh review (Fable xhigh verifying) after Commit 4. This log records verdicts and every record-only item so the whole-plan review inherits them.

## Commit 1 — 3db0b8b `signals: deterministic archetype construction and placement assessment`

**Verdict: NEEDS-FIXES** → applied in cd3bc67 (H7 interval-based void intersection, H9 magnet-identity duplicates, S3 data-unavailable visibility + `required_stop: float | None`, nearest-SATISFYING POC mandate, caret-anchored declaration regex, coverage vectors). Non-vacuity proven (16 new vectors fail pre-fix).

Follow-on operator rulings (2026-07-17): sheet amendment 338d903 (§1.9 P3 NOT_ASSESSABLE; §1.12 data-unavailable blessing + render rule; §4.2 obligation) and code eb20b40 (`_p3` → `None` for unmeasurable states; `-1.0` reserved for assessed-and-invalid H6 FAIL / H7_STOP_INSIDE_VOID; `SKIPPED_NO_VOID_GEOMETRY` with H6 PASS still grades).

Recorded sheet tensions (acknowledged in cd3bc67 body, no code change): (5) entry-anchor-exceeds-grid folds into `H5_NO_RECIPE` (§1.4 pre-selection filter vs §1.8 distinct sub-reason — behavior identical); (8) mixed void geometry returns PASS when a cleared known interval coexists with an unboundable on-segment LVN (defensible §1.7 reading).

## Commit 2 — 4396a29 `signals: construction gates and placement penalties in emission shadow`

**Verdict: CLEAN** (Fable high, empirical probes; 64 targeted + 251 tests/signals green for the reviewer). No fixes required. Record-only:

1. **MINOR, pre-existing ruff drift (not this commit):** `tests/signals/test_emission_wiring.py:23` `F401 pytest imported but unused` — introduced at cbcee94 (Plan 2), absent from `tasks/baseline-ruff.txt` (which holds exactly one F841). Any gate/reviewer running ruff over `tests/signals` sees it; it is NOT Plan-4 net-new. Left untouched per surgical-changes rule.
2. **COMMIT 4 OBLIGATION:** Commit 2's shadow-prompt byte-equality pin runs under a stub prompt builder (constants, ignores kwargs); it is backstopped by the `construction_recipes`-absent-from-ctx assertion and by the menu being built after the LLM call (injection structurally impossible today). Commit 4's byte-equality tests MUST use a real prompt builder.
3. **Corrected forward-hazard claim:** the Commit 2 implementer reported `raw_response` reaches the choke point too late for Commit 4's enforce declaration. Empirically FALSE in the safe direction — `_parse_signal_response` seeds `raw_response` at parse time (orchestrator.py:3174), before the choke point; shadow already records voluntary declarations per §1.12, and Commit 4 needs no reordering.
4. Typing drift only: `EmissionDecision.components` annotated `dict[str, float]` but carries `P3: None` when NOT_ASSESSABLE; serialization is correct (`"P3": null`).
5. `decide_emission` does not clamp P3/P4 to <=0; the penalty-only range is owned by the pure adapter and its Commit-1 tests. Sheet does not mandate a clamp; recorded.

## Commit 3 — 776d2a5 `signals: observe entry activation and placement MFE/MAE without trading effects`

**Verdict: NEEDS-FIXES** (Fable xhigh, empirical probes) → applied in b2d158c (41 targeted green; 7 new pins fail pre-fix; zero net-new). Observer core, orchestrator/main wiring, no-trading-effects invariant, legacy byte-identity, and RO-refusal all verified CLEAN; the defects were concentrated in the replay's DB mode, which computes the §3.5 metrics:

- F1 MAJOR: DB trade window truncated (emission+4260s) vs the live sampler's possible span; fixed to emission + activation_timeout 3600 + horizon 3600 + 660 slack = **emission+7860s**.
- F2 MAJOR: replay ignored REVERSED/INVALIDATION terminals (kept sampling past the live path's freeze → false >1-tick discrepancies; reversed/invalidated outcome columns structurally zero). Fixed: payload `terminal_at/terminal_reason` authoritative, `signal_events` (INVALIDATION/REVERSED) queried per §3.3 as anchor fallback.
- F3 MAJOR: coverage vacuous (pathless signals dropped pre-denominator → 100% by construction). Fixed: pathless eligible emissions stay in the §3.5 #3 denominator, excluded only from extrema comparison.
- F4 MINOR: horizon-triggering print folded into MFE/MAE. Fixed: half-open measurement window — measure iff elapsed < 3600s; the boundary sample terminalises without being measured (same discipline for ENTRY_NOT_TOUCHED).
- F5 MINOR: DB decision counts hardcoded "emitted". Fixed: shadow-only attempts (outcome <> EMITTED, decision_json present) counted in Decisions/recipe/reason sections.
- Cleanup: dead `placement.get("_tick")` lookup removed.

All 8 implementer latitude points ENDORSED by the reviewer (planned_risk/t1_reward basis forced by P2's registry R definition; per-call stop/signal_type correct for rehydration; reparse mirror exact; REVERSED-only wiring verified against all in-tree producers; trade-driven terminal detection the only sheet-consistent option; fixture-only DB testing per sheet; None emission_price safe; P2 R from geometry faithful).

Record-only (whole-plan review + §3.5 operator should know):
1. **DB-mode SQL is runtime-unproven** (fixture-only test coverage per the sheet). The first real `--since` run at §3.5 must confirm: signals↔signal_attempts join on signal_code, decision_json shape (`construction.selected_recipe_id`, `construction_primary_reason`, `components.P2`), signal_events INVALIDATION/REVERSED rows with parseable ts matching payload terminal_at, shadow-only query dedupe, trades coverage across the 7860s window.
2. `check_confirmation` (orchestrator.py:~3216) is an uncalled INVALIDATION producer; if ever re-wired it would strand a non-terminal placement_path (status→INVALIDATED stops sampling without terminalising the observer).
3. Replay `--tick` defaults to GC 0.10 — fine while §3.5 is GC-only; symbol-agnostic hazard if ES/NQ replay is ever run without `--tick`.
4. Sheet §3.3 says "last-trade samples" but the live seam keeps the FIRST print per exchange-second; replay mirrors the seam (endorsed as the correct reading — fidelity to the code the sheet quotes verbatim).
5. Restart-gap: a rehydrated `last_sample_price` (≤60s stale) can form an activation-inferring segment across the restart's unobserved trades; conservative boundary price; sheet silent on restart-sized gaps.
6. Fix-agent interpretation calls (reviewed as sound): shadow-with-path signals count eligible for coverage; NO_SIGNAL attempts carrying decision_json count in Decisions (recipe/reason bucket NONE); INVALIDATION replay path shares REVERSED's mechanism but only REVERSED has a dedicated fixture vector.
6. Defensible ambiguity readings (recorded, not fixes): blanket pre-checkpoint enforce rejection is evaluated before the cross-mode rank check (both cells still error; rank check survives Commit 4's removal of the blanket line); H11 LOW-tier tie (<2 targets AND stop > LOW cap) resolves to `H11_TOO_FEW_TARGETS` per listing order; H11 serializes `PASS` when no recipe is selected but tier-count sub-predicates pass (no skip token defined; H5 carries the failure); with H1 failed and construction active, `counterfactual_net` still includes P3/P4 per §1.2's unconditional formula (counterfactual primary reason is H1, so checkpoint evidence is not distorted).
