# Plan 2 (regime transitions) — two-model council report

Date: 2026-07-16. Scope: complete Plan 2 diff `a1d3bd9..cbcee94` (commits `1a21c2f` A, `3523516` B, `4cbaf57` C, `cbcee94` D) against the LOCKED authority `tasks/regime-transitions-build-sheet.md`.

Members: **Codex gpt-5.6-sol xhigh** (full diff, independent) + **five Fable 5 reviewers** (per-commit A/D xhigh, B/C high, whole-plan cross-commit member xhigh). **Fable 5 xhigh consolidator** merged both sets. Fix commits: `f518ec7` (Codex set), plus the consolidation-fix commit referenced below.

## Verdict: SOUND-WITH-FIXES

The one blocker (un-awaited `EventBus.publish` — coroutine discarded, no subscriber would ever run live) and three majors were fixed in `f518ec7` and independently re-verified at HEAD by the Fable set. Every remaining finding was minor. Both members' clean-area sweeps agree on the load-bearing invariants: single subscriber, dark-default byte-safety, §1.2/§1.8 shape fidelity, send-matrix and rate-limit exactness, and the sanctioned §D.2 emission edit.

## Canonical findings (merged, deduped)

| id | sources | severity | disposition |
|---|---|---|---|
| F1 | Codex 1 | BLOCKER | FIXED f518ec7 — detector awaits `EventBus.publish`; test/replay stubs made async |
| F2 | Codex 2, Fable council 1, commit-B 1 | MAJOR | PLANNING — instrument stamp bound at construction survives contract rolls; OPERATOR-TODO "restart after rolls" is the accepted interim |
| F3 | Codex 3 | MAJOR | FIXED f518ec7 — NOT A SIGNAL second line on ESCALATION/VOL_SHIFT (sheet one-liner verbatim as line 1) |
| F4 | Codex 4 | MAJOR | FIXED f518ec7 — replay §D.6 expectation requires ELEVATED+ vol |
| F5 | Codex 5 | MINOR | FIXED f518ec7 — replay 90-min pre-day warmup (ladder-only, never evaluates) |
| F6 | Codex 6 | MINOR | FIXED f518ec7 — K=1 confirms on the first differing minute; K=3 byte-unchanged |
| F7 | Fable commit-A 1 | MINOR | FIXED (consolidation commit) — ladder-getter EXCEPTION minutes now accrue NO-READ so a ≥2K exception outage triggers the gap reseed like a None-label outage (locked rule applied to a sheet-unenumerated path; no sheet value/predicate changed) |
| F8 | Fable council 2, commit-D 1 | MINOR | FIXED (consolidation commit) — emission.py normative docstring synced: net formula includes TRANSITION_ALIGN (LIVE per §1.5); `aligned_onset_direction` comment updated |
| F9 | Fable council 3b, commit-A 2 | MINOR | FIXED (consolidation commit) — C3 test now feeds missing-`flow_regime` dict + unknown-label vectors |
| F10 | Fable commit-A 3 | MINOR | FIXED (consolidation commit) — SHORT-side positive C3/C4 vectors added (ALIGNED SHORT ONSET ×2 flows, SHORT alt-bias, ALIGNED SHORT REVERSAL) — the side the red-team base rates say carries the edge |
| F11 | Fable commit-A 4 | MINOR | FIXED (consolidation commit) — VOL-axis NO-READ freeze pinned on 30m (pending survives a price-None minute) |
| F12 | Fable commit-C 3 | MINOR | FIXED (consolidation commit) — send-matrix truth table now pins REVERSAL+WATCH accept and ESCALATION 1h accept |
| F13 | Fable council 3a | MINOR | FIXED (consolidation commit, partial by design) — real-chain test: real detector → real EventBus → closure-mirror handler → note; pins awaited publish, exact-type dispatch, §C.3/§D.2 call order. Residual: the main.py closure body itself is guarded by the single-subscription grep gate |
| F14 | Fable commit-C 1 + Codex open item | MINOR | PLANNING — marks-only Flow/Brief is the correct minimal deviation but lossy (advisory strength + `conjunction_json` auditability) |
| F15 | Fable council 4 + Codex open item | MINOR | CHECKPOINT — July-8 reversal decomposes (FADE → opposite ONSET through a K-confirmed BALANCED interregnum); `kind="REVERSAL"` will rarely fire live |
| F16 | Fable commit-C 2 | MINOR (process) | RESOLVED — working-tree `tasks/baseline-tests.txt` clobber restored from HEAD |

## Planning / checkpoint items (operator-facing)

1. **F2 → planning session.** Amend §1.1 so the detector's `instrument` follows contract rolls (live getter or re-stamp on `_on_instrument_change`)? Until ruled: restart after rolls (documented in OPERATOR-TODO).
2. **F14 → planning session.** Bless marks-only permanently, or amend §1.2/§1.4 additively with `flow_regime` + brief-match-source strings so advisories and persisted `conjunction_json` become strength-auditable? **Council recommendation: ship marks-only at relaunch as-is; queue the additive amendment.** Not a relaunch blocker.
3. **F15 → ≥5-session checkpoint.** Both members agree zero direct REVERSALs on July 8 is faithful-to-sheet behavior, and the operational goal survives: §1.5 arms TRANSITION_ALIGN from ONSET too, so live ALIGNED grading of the 16:47/16:54 LONG onsets would have applied −1.0 against the doomed 17:12 sig-233 SHORT. **Council recommendation: formally accept FADE→opposite-ONSET as the reversal signature, expect REVERSAL advisories to be rare, and take an ONSET→REVERSAL lookback upgrade only if checkpoint evidence shows the framing is actually missed (Plan-3+ planning act).**
4. **Plan-3 F5 → same planning session as item 2 (operator, 2026-07-17).** Amend Plan 3 §1.1 to thread fusion `dim_votes` |vote| weights into SynthInputs and restore §1.8's weight-ordered KEY EVIDENCE (v1 ships the blessed fixed `_EVIDENCE_ORDER` — cosmetic digest surface only; see the mech sheet's §1.8 blessed-deviation note and `tasks/plan3-codex-findings.md` F5). Staging does not persist dim votes, so the replay keeps fixed order either way.
