STATUS: in progress, RUN 3 launched 2026-09-13T09:03Z
LAST UPDATED: run 3 second write: scratch extractions and worktree verified against their commits (CHECKED run 3 item 1); priority 2 not yet written
TOOLS (run 3): Bash is DEAD in this leg. Probe: `echo probe-r3-q7k2m9 > <scratchpad>/bashprobe-r3-q7k2m9.txt; echo probe-r3-stdout-x4v8; git rev-parse HEAD` returned empty stdout (impossible for `echo` plus `rev-parse`), and PowerShell `Test-Path` on the uniquely named file returned ABSENT. PowerShell works: `Write-Output ps-probe-r3-h5n1` came back and `git rev-parse HEAD` returned `44cb9179c01a197911e9a1b4b174b237d9db5e9c`. Read/Write/Grep/Glob work. Every gate and every mutant in run 3 goes through PowerShell.
TOOLS (run 2, kept as written): Bash is DEAD in this leg too, re-probed twice. Run 2 first probe: `echo probe-q7k3m9-opus-r2 > <scratchpad>/bashprobe-q7k3m9-r2.txt; git rev-parse HEAD` returned empty stdout (impossible for rev-parse) and PowerShell `Test-Path` on the uniquely named file returned ABSENT. Re-probes after the context resumed: `bashprobe-r2b-5h8w.txt` ABSENT with empty rev-parse, then `bashprobe-r2c-9q4t.txt` ABSENT with empty rev-parse. So nothing executes through Bash. PowerShell works: `git rev-parse HEAD` returned `95d4be72...` at start and `24ec0cda...` later (other sessions committed tasks files; the subject stays `0de67d95`). Read/Write/Grep/Glob work. Every gate and every mutant in this run goes through PowerShell.
LEGS: opus run 2 (single strong leg at max, D252 shape): died on HTTP 429 at about 06:06Z after priority 1, report committed at `44cb9179`. opus run 3 (this leg, single strong leg at max, D252 shape): in progress from priority 2. codex: not dispatched by brief (Codex gone since 2026-09-12). fable: not dispatched by brief (operator asked before any fable leg).
CHECKED (run 3): (1) `scratchpad/r3/verify_trees.py` hashes every file as a git blob, raw and CRLF-to-LF, against `git ls-tree -r <commit> -- src tests config skills pyproject.toml`. `tree_0de67d95` against `0de67d95`: 690 tracked, 690 same, 0 diff, 0 missing, 1 extra (`tests/ai/test_zz_p1_probe.py`, run 2's probe). `tree_50253eaa` against `50253eaa`: 686 same, 0 diff, 0 missing, 1 extra (the same probe file). `wt-step10` against `0de67d95`: 690 same, 0 diff, 0 missing, 0 extra, so worktree line numbers equal `0de67d95` lines. (2) `git diff 50253eaa 0de67d95` for src and tests saved as `scratchpad/r3/range-src.diff` and `range-tests.diff` and read.
CHECKED (run 2, kept as written): (1) scratch worktree `wt-step10` HEAD `cabc93f9`, porcelain empty at start and again after the resume; all 14 subject files (src + tests in the range) blob-hash SAME as `0de67d95`, the 15 files that differ are docs/tasks/AGENTS.md/two deleted scripts only, so worktree line numbers equal `0de67d95` lines. (2) `git diff 50253eaa..0de67d95` read in full. (3) plan steps 10, 11, 3.10, 3.11, DECIDED (v) and (ix) read at `0de67d95`. (4) step 8-9 review F1/F2 and `deploy-live-gap.md` read. (5) priority 1, section below.
CONFIRMED: none yet
REFUTED: none yet
OUTSTANDING: priority 2 (driven date-boundary probes of the ledger and `_calendar_facts` through the real engine path in `tree_0de67d95`: H2.1 stale-while-fresh across 00:00Z, H2.2 fresh-while-stale for NQ after its poll window, H2.6 midnight stamp on real settle representations), then priorities 3 to 6.

# Review: mech-calendar steps 10 and 11 plus the rev89 fixes, range 50253eaa..0de67d95 (run 2, continued by run 3)

Subject: ten commits on `main`, `b18031ce` to `0de67d95`. Every line is cited against `0de67d95`
through `git show 0de67d95:<path>`.
Plan: `tasks/mech-calendar-plan-2026-09-08.md` at `0de67d95`, steps 10 (line 3101) and 11 (line 3352),
DECIDED at line 564.
Shape: single strong leg at max. No Codex leg and no Fable leg, by the brief.

Verdict: pending.

## Priority 1: flag-off live path

### Enumeration (analytic: grep plus reading at `0de67d95`)

- `BriefGenerationResult(` is constructed at `ai/orchestrator.py:865` (fallback chain success),
  `:993` (pending macro fallback, provider `""`), `:1410` (the micro result inside `generate_signal`,
  provider `"mech"`, which is not a brief result and is never passed to `directive_producer`) and
  `:2257` (the mech branch). `dataclasses.replace(reply, ...)` at `:2406` is the narrative result,
  flag on only.
- `directive` is written at `:2266` (mech result) and `:2407` (narrative result) and nowhere else.
  Its only reader is `directive_producer` (`:327-329`), called once, at `:2840`.
- No provider is registered under the name `"mech"` (`main.py:3162-3180`: claude, deepseek, grok,
  gemini, openrouter, alibaba). So with the flag off, the old rule's `provider == "mech"` held exactly
  for the mech branch result, which is exactly where `directive is not None` holds now.
- A repair keeps provider and directive and sets `directive_repaired`, so both rules give `llm`.
- On the live signal path `generate_signal(macro_brief_override=...)` sets `macro_result = None`
  (`:1318-1320`), so `signal["macro_provider"]` does not read a brief result there.

### Driven differential (measured)

Probe `scratchpad/p1/test_zz_p1_probe.py`, run unchanged in `git archive` extractions of both
endpoints (`tree_50253eaa`, `tree_0de67d95`), through `tests/ai/test_mech_directive_wiring.py`'s
harness. 10 passed, exit 0, in both trees. Scenarios: the specialist bias cycle in `mech`,
`mech_shadow`, `shadow` and `llm`; `mech` with a repair returning the same text and with one returning
brain text; `mech` with the directive build failing; the shadow cycle in `mech` and `mech_shadow`; and
every `GRID` case through `generate_brief_result(mech_override=...)`. Each dump holds the producer, the
snapshot text and parsed brief, the brief result fields, the persisted brief and mech rows, the shadow
canonical brief, and the old rule evaluated on this tree's own result.

`scratchpad/p1/jdiff.py` (structural, expands embedded JSON) over the two dump sets: zero differences
except `has_directive_field` (the new field exists) and `inputs_json.calendar_facts.as_of_et` (the
run's wall clock). Producer at both ends: `mech` (mech), `mech` (mech_shadow), `llm` (shadow), `llm`
(llm), `llm` (both repairs), `llm` (build failed). The old rule equals the producer in every scenario.

Limitation, stated at the claim: the harness ctx carries no options expiration ledger, so this probe
does not exercise the rev89 calendar paths. Priority 2 covers them. rev89 intends to change the digest
EXPIRY line and `inputs_json` when a ledger is present.

Result: no production-reachable flag-off difference found in producer, `mech_produced`'s input,
delivered brief text or persisted rows, outside the intended rev89 calendar change.
