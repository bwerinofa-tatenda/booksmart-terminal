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
6. Defensible ambiguity readings (recorded, not fixes): blanket pre-checkpoint enforce rejection is evaluated before the cross-mode rank check (both cells still error; rank check survives Commit 4's removal of the blanket line); H11 LOW-tier tie (<2 targets AND stop > LOW cap) resolves to `H11_TOO_FEW_TARGETS` per listing order; H11 serializes `PASS` when no recipe is selected but tier-count sub-predicates pass (no skip token defined; H5 carries the failure); with H1 failed and construction active, `counterfactual_net` still includes P3/P4 per §1.2's unconditional formula (counterfactual primary reason is H1, so checkpoint evidence is not distorted).
