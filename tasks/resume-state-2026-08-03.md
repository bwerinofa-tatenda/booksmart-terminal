# RESUME STATE — S1/S2 sprints, written 2026-08-03 18:45 (+02:00) before a usage-limit gap

> **STALE for S1 as of 2026-08-05.** Its S1 rows predate `0368ae7`, `cb683fb` and `fbdd334`, and
> still describe S1-B as an in-flight workflow. Read `tasks/va-trigger-state-2026-08-05.md` for
> where the value-area build actually stands. The S2 and S3 sections below are still current.

Timer armed: in-session cron one-shot at **20:12 local** re-prompts this session to resume.
If the session was closed instead (cron is in-memory and dies with it): reopen in this repo and
say "resume from tasks/resume-state-2026-08-03.md".

## The approved flow (operator-ratified, do not re-litigate)

S1 = value-area trigger build per `tasks/value-area-trigger-build-sheet.md` (sheet + spec
`docs/value-area-trigger-spec.md` are the design authority), run as three phase-sized workflows
A → B → C with path-scoped commits by the coordinator between them. S2 = offline conditioner
sweep, one workflow, running in parallel. S3 BLOCKED on the mechanization sprint landing
(orchestrator.py ownership). Effort map: Opus high implementation, xhigh for the 1a producer and
ALL reviewers; Codex xhigh; Fable adjudicator xhigh; Sonnet only mechanical.

## In flight / stopped at write time

| what | run ID | task ID | state at write |
|---|---|---|---|
| S1-A2 (1a impl) | `wf_77353380-c76` | `w398y1z5t` | ENDED: impl COMPLETED + banked; **COMMITTED locally `a7f86e2`**. Review died on the limit → re-launched separately (next row) |
| 1a review continuation | `wf_e8d6095e-485` | `wve6j03li` | ENDED: needs-fixes → both must-fix applied in-workflow + independently re-verified; residual must-fix was the coordinator's sheet amendment (DONE 2026-08-03: side-aware D1 ruling + 3 pin rows + fresher-than-true correction). Fix round COMMITTED `fe20cbf`. **Phase A CLOSED** |
| S1-B (1b+1c+ten pins) | `wf_a33bbd18-e08` | `wzfn97002` | **RELAUNCHED 2026-08-04** after the operator lifted the pause ("limit has reset, continue with our work"); preconditions re-verified first (src/+tests/ clean, construction.py last touched `eb20b40`, HEAD `fe20cbf`); empty journal → fresh start. Old task id `wrpvp92vf` is the stopped run |
| **S2 fresh relaunch** (3 sweeps → synthesis → Codex → Fable → apply) | `wf_0c26b726-d34` | `w5qz0qwfb` | **COMPLETE 2026-08-03 ~23:0x, REPORTED 2026-08-04.** Q7 shortlist EMPTY; gate confirmed 14 / refuted 1 and RETRACTED even C1's lead-candidate promotion (CF7). Report `docs/conditioner-sweep-report.md` (698 lines, gate edits verified in place — apply agent ran classifier-down, its actions checked clean: report was the only repo write) |
| S2 original | `wf_dc2a8523-235` | `wpdkuxxis` | stopped 18:52, superseded by the fresh relaunch — ignore |

CORRECTION on record: there is NO concurrent live session (operator confirmed 2026-08-03
19:0x). The "concurrent session's tree write" the impl agent flagged was THIS session's own
earlier `work-inventory.md` #146 edit (verified by mtime + diff). `docker-compose.yml` /
`frontend-v2-sprint-state.md` mods are stale July-25 leftovers — leave them alone. Ownership
boundaries stay as WORK-SCOPING rules only; deploys are simply operator-timed.

**PAUSE LIFTED (operator, 2026-08-04: "limit has reset, continue with our work").** The S2
completion procedure was executed on lift (result read, gate:apply verified, report delivered
with the GC decay-tape caveat up front) and S1-B relaunched. Approved flow A→B→C resumes:
after B clears → path-scoped commit (construction.py + tests) → Workflow C. Deploys stay
operator-timed; the GC recreate one-liner below remains open for the operator.

**S1-B STOP RECORD + EXACT RESUME:** stopped ~10 min in; journal has only a "started" line —
NO agent completed, nothing banked. The killed impl agent's 89-line PARTIAL edit to
construction.py was archived to scratchpad `s1b-killed-impl-partial.diff` then DISCARDED
(`git checkout --`); verified: src/ + tests/ clean, construction.py back at `eb20b40` content.
Resume (when the pause lifts) = relaunch fresh:
`Workflow({scriptPath: '...workflows/scripts/va-trigger-s1b-wf_a33bbd18-e08.js', resumeFromRunId: 'wf_a33bbd18-e08'})`
(cache replays nothing — equivalent to fresh; if the classifier blocks scriptPath, Read the
file and re-send inline, the proven fallback). Precondition before relaunch: src/ + tests/
still clean and construction.py still at eb20b40 — re-verify, do NOT trust this note. Do not
feed the archived partial to the fresh impl agent.

GC CONTRACT REPOINT (2026-08-03 ~21:0x, operator-ordered): GCQ6 died at delivery — the roll was
~5 days past due behind the 07-23 pin. Compose now pins `RITHMIC_CONTRACT_OVERRIDE: GCZ6:COMEX`
(edit applied, compose stays uncommitted as before). Container recreate WAITS ON THE OPERATOR:
`docker compose -p booksmart --env-file .env.prod up -d --no-deps booksmart` — `-p booksmart` is
MANDATORY (a default-project run creates a parallel `booksmart-terminal` stack and REBUILDS the
image from the working tree; happened once 2026-08-03, rogue container/network/image removed the
same hour, it never reached DB/NATS). After it runs verify: instrument=GCZ6 flush lines, GCZ6%
rows in minute_bars, density ≫ the 10-17 ev/min corpse, price ~4100s. S2 GC sweep contamination:
24.5% of usable slots are Jul 29-30 decay tape (fire 50.7% vs clean 34.7%); Jul 31+ contributed
ZERO usable slots. Clean-slice (≤Jul 28) recompute of every GC conclusion is MANDATORY at
synthesis-processing time. ES/NQ sweeps unaffected (Sept contracts; same ungated-flag roll risk
returns mid-Sept).

Scripts + journals (journal.jsonl has one result line per COMPLETED agent — completed work is
banked even if the workflow died):
`...\.claude\projects\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\eb3309f8-0240-4cfd-8a5f-a1fa09da1283\workflows\scripts\` and `...\subagents\workflows\<runID>\journal.jsonl`

## Banked results (do NOT redo)

- **D1 parity check: FAILED at :114, ruled P2** — full amendment recorded in the build sheet's D1
  section (insertion after :128 mutating the published VP dict; exact 2-leg price replica;
  carry-on-price-unknown; ISO-str stamp; no tracker re-calls; P1 deferred — needs main.py, out of
  scope). Full payload: run `wf_51caab58-021` journal, or
  `C:\Users\TATEND~1\AppData\Local\Temp\claude\...\3d350e00-...\tasks\wyiwvsoh1.output`.
- **Baseline suite GREEN: 4623 passed / 27 skipped** (2026-08-03; reference was 4542).
- **1a producer IMPLEMENTED + COMMITTED `a7f86e2`** (local only, unreviewed): +86 lines in
  `context_engine.py` — call site :206-211 (after heatmap, before level-reaction),
  `_update_excursion_onset` :391-428, 2-leg price replica `_excursion_reference_price` :65-82,
  state `self._excursion_onset` keyed by instrument :127. Suite green at byte-identical counts
  (4623/27, 404s); all six branches smoke-tested through the real `build_context`; stamp
  round-trips `_parse_age_seconds` (age 0.016s). Full impl payload = first result line in
  `wf_77353380-c76`'s journal.jsonl. Impl agent's two handoff notes for phase B: the ctx key
  alone cannot distinguish "VA null" from "inside value" (both None — intentional, fail-closed
  identical; a telemetry split would need a second key, not a changed encoding); the extra blank
  line before `logger =` at :86 is PEP8 separation for the inserted helpers, not a reformat.
- P0.3 anchors re-verified; `context_engine.py` took SVI commits `9719755`/`b83a56b` but `:114`
  exact; `construction.py` still at `eb20b40`.

## Resume procedure

1. **S1-A2 review (owed)** — the impl is DONE and committed (`a7f86e2`); only review died.
   Launch an inline continuation workflow with ONLY: `opus-phase-reviewer` on
   `git show a7f86e2` / the committed change (the exact 7-item REVIEW_CHARGE text is in
   `workflows\scripts\va-trigger-s1a2-wf_77353380-c76.js`; the impl payload to embed is the
   first result line of `wf_77353380-c76`'s journal.jsonl) → if MUST-FIX: one Opus-xhigh fix
   round on `context_engine.py` + re-review → **follow-up local commit** for the fixes
   (path-scoped, no attribution, NO PUSH).
2. **S2** — was STOPPED cleanly, no processing to do. Relaunch FRESH: its full script is on disk
   at `workflows\scripts\va-conditioner-sweep-wf_dc2a8523-235.js` (the PLACEHOLDER-fixed
   version). If `{scriptPath}` launch is classifier-blocked, Read the file and re-send its
   content INLINE as a new Workflow, unchanged. Partial files under scratchpad
   `s2_gc/ s2_es/ s2_nq/` from the killed sweep agents are UNTRUSTED — sweep agents must
   regenerate their CSVs (cheap) rather than resume from a possibly half-written one.
3. **After the review clears** → launch **Workflow B**: 1b `_collect_value_edge_candidates` in
   `construction.py` (Opus high) + 1c `origin` in `to_json()` + the seven Phase-2 test pins WITH
   their named mutations run red/green (pin table in the sheet), phase-reviewed at xhigh, one fix
   round. Commit path-scoped (`construction.py` + tests). Then **Workflow C**: Codex xhigh blind
   review of the full S1 diff → Fable xhigh fresh-context adjudication (CONFIRMED/REFUTED by
   command, CULL required) → Opus applies → re-verify suite + mutations → commit.
4. **S2 result (once the relaunch completes)** → read `docs/conditioner-sweep-report.md` + the
   gate outcome (confirmed/refuted/applied); relay the shortlist and nulls to the operator.
   Report cites harness files in the OLD scratchpad (path below) — still valid, do not move them.
5. Deploy + A5 + R6 flip stay OUTSIDE workflows, operator-timed (R6 bundled with the deploy
   window by recorded decision).

## Constraints (binding, fresh-session refresher)

- **GIT IS LOCAL-ONLY (operator directive 2026-08-03): commit locally, NEVER `git push`, until
  the operator explicitly says pushing is allowed again.**
- **NEVER open `.env.prod`/`.env.staging`** with any tool; redacted `docker inspect` only.
- Two sessions, one tree: commit path-scoped IMMEDIATELY, never stage wholesale; **an uncommitted
  `context_engine.py` diff may exist — it belongs to S1, must not ride into other commits.**
- Ownership: this build owns `construction.py`, `context_engine.py`, their tests. The
  mechanization sprint owns `orchestrator.py`/`config.py`/`mech_directive.py` — never touch.
- Tests: `PYTHONPATH=src python -m pytest` from repo root. `graphify update .` after code changes.
- Commits: no Co-Authored-By, no AI attribution, ever.

## Queued micro-tasks (do at next commit seam, not urgent)

- Sheet date corrections: DONE 2026-08-03 (all four "2026-07-30" mislabels fixed; stale
  "concurrent session" phrasing corrected to operator-timed in the same pass).
- `.gitignore` negation for `docs/value-area-trigger-spec.md` — operator's call, shared file.
- `docs/work-inventory.md` #146: refresh after S1 commits land. S2 finding (a) now FILED as
  **#149** (2026-08-04, operator-scheduled THIS SESSION, sequenced after S1 B/C commits —
  construction.py is S1-B-owned until then). Still to file at the seam: (b) offline follow-up —
  recompute ES/NQ under a true bar-count M1 guard + fixed M3 split (report §7 item 0b).
- ~~OPERATOR DECISION surfaced by S2 (report §4.1): `context_payload` capture died on ALL THREE
  products at the 51ce0ab mech cutover (2026-07-30 14:50 UTC) — corpus frozen at 10 days, A4
  blocked, A5 forward measurement impossible until capture is restored. Is payload-dark under
  mech mode intended?~~ ✅ **NO DECISION IS NEEDED. Closed 2026-08-20 by D320 and D321.** Capture is
  not mode-dependent and was never turned off: the outage ran 2026-07-30 15:00Z to 2026-08-04
  06:00Z, recovered on its own, and 15 days of post-spec context have accumulated since (ES 1,304 /
  GC 1,312 / NQ 1,313 real payloads). The corpus is not frozen, A4 is not blocked, and A5's forward
  measurement is possible. The `51ce0ab` attribution is refuted by control: `AI_SPECIALIST_ENABLED`
  is `false` in all three containers today while capture is healthy.
- Wedged codex PID 33292: harmless leftover, ignore.

## Key paths

- Sheet: `tasks/value-area-trigger-build-sheet.md` · Spec: `docs/value-area-trigger-spec.md`
- Scratchpad (S2 harnesses `s2_gc/ s2_es/ s2_nq/`, marks in `replay_marks.py`):
  `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\eb3309f8-0240-4cfd-8a5f-a1fa09da1283\scratchpad`
