# O4 re-emission split — implementer report (2026-09-09)

## STATUS

- STATUS: preflight done, plan not yet read
- LAST UPDATED: 2026-09-09T23:40Z (host UTC+2; see command output timestamps)
- BRANCH: o4-reemission-split
- WORKTREE: C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4
- BASE COMMIT: 402216be16caf67dbff18521d610eb5b84bd9311
- DONE: (none yet — preflight only)
- NEXT: read tasks/o4-reemission-split-plan.md §0 whole, then §1, then §4 steps 0–10b (brief §1 order; §§2–3 only on citation)
- DECIDED: shell = PowerShell via default.bash tool (brief §4 mandates PowerShell, not Git Bash)
- OPEN: none

## Preflight (brief §4, three parts, lead with part 2)

Ran BEFORE any other work, in this order per brief (part 2 first):

Part 2 — can I read what it said (empty output is impossible):

Command:

```powershell
git log --oneline -1; echo "---"; git rev-parse HEAD; echo "---"; git rev-parse --abbrev-ref HEAD; echo "---"; git rev-parse --show-toplevel
```

Output (pasted):

```text
402216be tasks(o4): bump the revision header and brief the implementer
---
402216be16caf67dbff18521d610eb5b84bd9311
---
o4-reemission-split
---
C:/Users/Tatenda Bwerinofa/Projects/booksmart-o4
```

Result: PASS — non-empty on all four lines. Branch is o4-reemission-split, toplevel is this worktree (not the primary tree).

Part 1 — did it run (uniquely named file, content minted this turn, content read back):

Command:

```powershell
$token = "preflight-20260909-$([Guid]::NewGuid().ToString('N').Substring(0,8))"; $path = "C:\Users\TATEND~1\AppData\Local\Temp\opencode\$token.txt"; $content = "minted-$token-$(Get-Date -Format o)"; Set-Content -LiteralPath $path -Value $content -NoNewline; Get-Content -LiteralPath $path; Write-Output "PATH=$path"
```

Output (pasted):

```text
minted-preflight-20260909-b5eb5061-2026-09-09T23:40:00.8241142+02:00
PATH=C:\Users\TATEND~1\AppData\Local\Temp\opencode\preflight-20260909-b5eb5061.txt
```

Result: PASS — file name unique this turn (preflight-20260909-b5eb5061.txt, not the poisoned bashprobe.txt name), content read back matches minted token.

Part 3 — is it still true:

Command:

```powershell
git log --oneline -1; echo "PREFLIGHT-OK"
```

Output (pasted):

```text
402216be tasks(o4): bump the revision header and brief the implementer
PREFLIGHT-OK
```

Result: PASS — still non-empty. No empty-from-a-command-whose-pass-is-empty observed, so no shell switch. All further commands run from PowerShell per brief §4.

Refusals so far: none (attempt count 0).

## Plan read (brief §1 order)

Read `tasks/o4-reemission-split-plan.md` rev 7 in brief order, from the working copy at base
`402216be`:

- §0 whole (lines 1319–1604): six env facts (§0.1), four pre-commit gates (§0.2: encoding, ruff,
  comment_budget 3/15/50%, test_hygiene), test sizes (§0.3: unmarked=small 30s, `bd_session`=medium),
  ten rules (§0.4), do-not-touch list (§0.5: base feeds, bridge, `.env*`, alembic, config/skills,
  frontend, autoheal/pg_backup/Caddyfile, orchestrator.py except one accessor, golden fixture
  regen, no existing-assert edits), fifteen stops S1–S15 (§0.6, re-read before every step),
  commit discipline (§0.7: eight messages, §0.7 gate command), block-run record (§0.8, RB1–RB7).
- §1 (lines 1605–1677): D517 record-and-not-send; scope ruling 4 (Telegram only, dashboard keeps
  showing); six done-criteria incl. red-ahead-of-green order, 17 mutants, step-8 `run_start` + band
  `[603.0,660.0)` falsifier, post-deploy row checks, weekly-review zero-disagreement + 30–50% band.
- §4 steps 0–10b (lines 2651–4952): step 0 no-commit gate; 1 prefactor; 2 tripwires; 3 Red A
  (two-command verify, exits 2 and 1); 4 green A plumbing; 5 Red B (13 failed expected, T1/T1b/T9,
  P101 six-test count); 6 green B rule (+6a accessor, 6d wiring); 7 mutation no-commit (17 rows,
  node-id resolution rules, exit table 0/1/2/4); 8 analysis scripts (LEFT joins, rule_agreement,
  RB6 guards); 9 full gates (vale_changed first number 0); 10 Dnnn via max (never tail); 10b handover
  (eight commits steps 1,2,3,4,5,6,8,10; empty porcelain).
- §§2–3 NOT read cover to cover per brief; O4-n/Pnn entries opened only on citation when the step
  needs them (4b→O4-4, 6a/6b/6d→O4-7, 6b→O4-5, 7→O4-13).

STATUS-block convention for this implementation: per §4 preamble, each step commit also carries the
plan file with `IMPL-DONE` (step shas) and `IMPL-NEXT` lines appended inside the STATUS fence just
before its closing fence, leaving the review record untouched. Order per step: change → verify →
STATUS+report → commit both together.

## Step 0: baseline and the bound falsifier, no commit

Re-read §0.6 before this step: S1 (band non-empty), S2 (pre-existing red) are the ones that can fire
here.

0a — tree green (S2 check):

Command: `git log --oneline -1; $env:PYTHONPATH="src"; python -m pytest tests -q` then
`git log --oneline -1; python -m ruff check --no-cache src scripts tests`

Output (pasted tails):

```text
7814 passed, 1 skipped, 26 deselected, 242 warnings in 253.87s (0:04:13)
```

```text
402216be tasks(o4): bump the revision header and brief the implementer
All checks passed!
```

Result: PASS, no failures. Matches §0.8 b02 shape (7814/1/26). **S2 does not fire.**

0b — baseline CSV:

First attempt per plan text failed (pasted):

```text
couldn't find env file: C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4\.env.prod
couldn't find env file: C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4\.env.prod
rows_before = 0
```

Cause (measured, not inferred): `Test-Path` returns `False` for
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4\.env.prod` and `True` for
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\.env.prod`; the worktree carries no
gitignored `.env.prod`, and the 0-byte `$env:TEMP\lag-before.csv` confirmed nothing ran. Deviation
taken (brief §8 permits exactly this contact: the file passed opaquely to compose, never opened,
never copied, nothing printed): ran both compose lines from this worktree with an absolute
`--env-file` to the primary tree's file, so the `cp` source (`scripts/sql/signal_directive_lag.sql`)
and compose project are this worktree's own:

Command: `docker compose --env-file "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\.env.prod" -p booksmart cp scripts/sql/signal_directive_lag.sql timescaledb:/tmp/lag.sql`

Output (pasted — the RB4 red-render success shape):

```text
booksmart-timescaledb-1 Copying scripts/sql/signal_directive_lag.sql to booksmart-timescaledb-1:/tmp/lag.sql
booksmart-timescaledb-1 Copied scripts/sql/signal_directive_lag.sql to booksmart-timescaledb-1:/tmp/lag.sql
cp_exit = 0
```

Command: `docker compose --env-file "..." -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -f /tmp/lag.sql > "$env:TEMP\lag-before.csv"; Write-Output ("rows_before = " + @(Import-Csv "$env:TEMP\lag-before.csv").Count)`

Output (pasted):

```text
rows_before = 192
```

Result: PASS (>= 176; equals §0.8 b03's 192). Step 9 will diff against `$env:TEMP\lag-before.csv`
(192 rows); step 8 must use the same absolute `--env-file` form.

0c — falsifier (S1 check):

Command and output (pasted):

```text
has_mins_since_flip = True
falsifier_band_rows = 0
```

(no rows listed). Result: PASS. **S1 does not fire.** No commit (step heading says so); no plan-file
STATUS edit either — IMPL-DONE accumulation starts at step 1's commit.

Refusals so far: none (attempt count 0).

## Step 1. Prefactor: extract the delivery leg. Touches no test file.

Re-read §0.6 before this step: live stops S3 (assert edit), S7 (anchor), S8/S13 (scope), S12
(peer change to the four named functions — checked before steps 1, 5, 6), S14 (message refused).

Anchors (by the step's greps, never line numbers):

```text
src\booksmart\main.py:5799:                signal["specialist_live"] = True
def _low_tier_broadcast_suppressed at main.py:805 (plan §0.8 b05's "2 hits" = these two
patterns' one hit each)
def _signal_update_broadcast_suppressed at main.py:822
import save_signal as _save_signal: exactly 1 before the step, at main.py:5670 (P90)
```

Read all three regions whole before editing: the 29-line block is file lines 5799–5827
(5827-5799+1 = 29, `signal["specialist_live"] = True` through `await bot.broadcast_signal(signal)`,
`if/else` shape); `_low_tier`/`_signal_update` at 805–832 match the quoted texts (P88 conjunction
at 816–819 present, so no S12 fire); loop import at 5669–5670. S7/S12/S8/S13 clear.

Edits (1a new module-level function below `_signal_update_broadcast_suppressed`, typed as written
with guard clause + returns; 1b replaced the 29 lines with the single call; 1c deleted the loop's
8-space import, keeping 1a's 12-space one):

Verify output (pasted):

```text
src/booksmart/main.py | 82 ++++++++++++++++++++++++++++++++-------------------
 1 file changed, 52 insertions(+), 30 deletions(-)
specialist_live_true = 1
delivery_fn = 2
save_signal_import = 1
save_signal_total = 2
defs 1 calls 1
All checks passed!
7814 passed, 1 skipped, 26 deselected, 242 warnings in 203.49s (0:03:23)
```

Every value is the expected one; suite count identical to step 0a; no existing assert touched, so
**S3 does not fire**. Plan STATUS updated with IMPL-DONE (placeholder sha) + IMPL-NEXT before the
commit, per §4 order (change → verify → STATUS → commit); the `git diff --stat` above was taken at
verify time as required.

Commit (pasted):

```text
[o4-reemission-split 3d9511b7] refactor(signals): extract the live delivery leg
 2 files changed, 58 insertions(+), 32 deletions(-)
commit_exit = 0
```

`git status --porcelain` after: empty. **Step 1 sha = `3d9511b7`.** The plan file's
`IMPL-DONE: step 1 <sha-step-1>` placeholder is filled with this sha in step 2's commit (this
file's own convention: a commit cannot carry its own sha).

Commit-message transmission lesson (not S14): the first attempt passed the whole body as one `-m`
line and the hook refused it (`rule 6: wrap the body at 72; body line(s) [1] run past it`); the
plan's wrapped text checked with `python scripts\hooks\commit_msg_check.py` exits 0, so the refusal
was my flattening, not the message. Standing fix from here on: write each message to
`$env:TEMP\o4msg-stepN.txt` via `[System.IO.File]::WriteAllLines`, check it, commit with `git
commit -F`. Pre-commit ruff printed `All checks passed!` on the way through.

Refusals so far: none against the plan (one self-caused message-format refusal, recovered same
turn; attempt count on plan commands 0).

## Step 2: tripwires T5 and T7, which pass immediately by design

Re-read §0.6: append-only, no assert touched — S3/S7 clear by construction.

Mirror read first (brief §5): `_generate_signal_calls_in_main` at
`tests/test_specialist_live_runtime.py:355` (function-local `import ast, inspect`,
`import booksmart.main as main_module`, `ast.parse(inspect.getsource(...))`, `ast.walk` + `assert
len(...) == 1`) and the file tail (line 802, `assert calls[0].lineno < ...`). Appended the plan's
three tests verbatim at end of file; their shape matches the file's own idiom.

Verify output (pasted): `39 passed in 2.46s` (36 pre-existing + 3 new; the 40 at step 7 = 36 + 3
here + T9 at 5e).

Commit (pasted):

```text
[o4-reemission-split 783010a6] test(signals): pin the rule out of generate_signal
 2 files changed, 85 insertions(+), 2 deletions(-)
commit_exit = 0
```

Porcelain after: empty. **Step 2 sha = `783010a6`.** Plan IMPL-DONE now carries step 1's real sha
(`3d9511b7`); step 2's placeholder fills in step 3's commit.

Refusals so far: none against the plan.

## Step 3. Red A: the tests that fail on a symbol that does not exist yet.

Re-read §0.6: live stops S4 (wrong-reason red), S7 (anchors).

Mirrors read first: `bd_session` idiom in `tests/signals/test_emission_wiring.py:143-144`
(`async with bd_session.get_bd_session() as db:` — plan's 3b text uses exactly this);
`tests/test_config_golden_snapshot.py:227-278` (chdir+scrub+in-body import shape — plan's 3c
matches); `tests/websocket/test_signal_bias_keys.py` whole (123 lines — plan's 3d copies
`_live_frame`/`_history_frame` exactly, adds the summary control). Pre-checks by grep:
`StagingMechDirectiveModel` exists (`booksmart_data_models.py:286`), `normalize_signal_summary`
+ both normalizers + `_PASSTHROUGH_KEYS` exist (`serializers.py:386,429,537,555,561`),
`get_latest_signal` exists (`repository.py:118`); and all three step-4 symbols absent
(`src/booksmart/signals/*reemission*` = 0 files, `directive_run_start` = 0 hits,
`suppress_first_loop_delivery` = 0 hits). So command 2 must collect and command 1 must not.

Wrote 3a + 3b (new, via Write) and 3d (new) exactly as given; appended 3c at end of file.

Command 1 output (pasted tail):

```text
ERROR tests/signals/test_reemission.py
ERROR tests/signals/test_reemission_repository.py
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!
2 errors in 0.64s
pytest_exit = 2
```

Tracebacks end in `ModuleNotFoundError: No module named 'booksmart.signals.reemission'` and
`ImportError: cannot import name '_DIRECTIVE_RUN_SCAN_LIMIT' from
'booksmart.signals.repository'`. Note: the plan's table names `directive_run_start` for the
second file; the observed name is the FIRST missing symbol in the import tuple the plan itself
wrote (`_DIRECTIVE_RUN_SCAN_LIMIT`, line 8 of the new file). Same error class, same cause
(step-4b symbols do not exist), deterministic from import order — recorded as the tabulated
reason, not S4.

Command 2 output (pasted tail):

```text
FAILED tests/websocket/test_reemission_keys.py::test_both_full_paths_forward_every_reemission_value_verbatim
FAILED tests/test_config_golden_snapshot.py::test_suppress_first_loop_delivery_defaults_on_and_binds_from_env
2 failed, 6 passed in 1.30s
pytest_exit = 1
```

With `AttributeError: 'AIConfig' object has no attribute 'suppress_first_loop_delivery'` on the
first assert, and the wire diff `None` left vs `'first'`/`301.5`/`True` right (`.get`, not
`KeyError`) — both exactly tabulated; both controls green. **S4 does not fire.**

Commit (pasted):

```text
[o4-reemission-split 1565b5be] test(signals): add the failing re-emission plumbing tests
 5 files changed, 252 insertions(+), 2 deletions(-)
 create mode 100644 tests/signals/test_reemission.py
 create mode 100644 tests/signals/test_reemission_repository.py
 create mode 100644 tests/websocket/test_reemission_keys.py
commit_exit = 0
```

Porcelain after: empty. **Step 3 sha = `1565b5be`.** Step 2's placeholder fills in step 4's commit.

Line-ending standing rules (measured this step): repo `.py`/`.md` are CRLF
(`test_signal_bias_keys.py` 123/123, `main.py` 6713/6713); the Write tool mints pure LF. New
files are normalized to CRLF before `git add` (all three: CRLF==LFtotal after). Edited files keep
the tool's LF insert lines (ASCII-only, gate 1 passed twice) — do NOT whole-file rewrite
post-commit: it manufactures a phantom `M` (porcelain v2 shows identical HEAD/index hashes
`c5a8e337`, empty diff) that only a `git checkout --` clears. No content was at risk at any point
(hash-object == blob throughout).

Refusals so far: none against the plan.

## Step 4: green A, the plumbing

Re-read §0.6: live stops S7 (anchors). S12's check list names steps 1, 5, 6 — step 4 not
included, but 4b lands beside `save_signal`; anchors verified by grep anyway.

Opened §3 O4-4 (plan lines 2143–2272, cited by 4b — the only §§2–3 read so far) and all five
target regions before writing: `repository.py` imports already carry `datetime/timezone`
(`:8`), `select` (`:11`), `bd_ready/bd_degraded/get_bd_session` (`:13`),
`StagingMechDirectiveModel` (`:20`) — no import edit, as O4-4 says; `get_latest_signal` ends
`:155`, insert below it; `broadcast_low_signals` at `config.py:221`; fixture keys at
`golden_config_gc.json:52-53` (`specialist_timeout_seconds` < `suppress_...` < `value_...`,
sorted order kept); `_PASSTHROUGH_KEYS` at `serializers.py:386`; provenance file tracked
(`check_ignore_exit = 1`, `ignore_rules = 0`, `tracked_by_git = 1` — the good case, no
`.gitignore` edit) with entries 1–7 under AUTHORIZED MOVES, so the new entry 8 went below 7,
above `### Scope`, in the entries' voice with no em dash.

Edits 4a–4f applied as written (4d by hand, not regenerated; 4e entry 8 names D517, not the
unallocated step-10 number).

Verify output (pasted tail): `7835 passed, 1 skipped, 26 deselected, 242 warnings in
261.14s` — exactly 7814 + 3 (step 2) + 18 (step 3: 5+9+1+3). Then `All checks passed!`.

DEVIATION (one line, sanctioned, measured both directions): 4b carries a `# budget:` pragma
above `directive_run_start` (file line 168):
`# budget: the second Returns paragraph states the discriminator the final three lines implement.`
Why: O4-4's docstring is 21 lines, all added; gate 3 caps a docstring at 15. Proven with the
gate itself on staged content — without the pragma:
`comment_budget: src/booksmart/signals/repository.py:169: this change adds 21 lines to a
docstring, cap 15` at exit 1; with it, exit 0 (`budget_restored_exit = 0`, `hygiene_exit = 0`).
The function body and docstring stay byte-identical to O4-4; the skeleton alone
(summary+Args+first Returns paragraph) is already 16 lines, so the cap cannot be met by
shortening without deleting the rev-3-item-1 rationale O4-4 forbids simplifying. §0.2 names
exactly this pragma for a genuine exception, and the gate's own help text concurs. Step 10's
Dnnn row will carry O4-4's contract as well.

Commit (pasted):

```text
[o4-reemission-split c0fbfcbd] feat(signals): classify a mech re-emission cohort
 7 files changed, 113 insertions(+), 6 deletions(-)
 create mode 100644 src/booksmart/signals/reemission.py
commit_exit = 0
```

Porcelain after: empty. **Step 4 sha = `c0fbfcbd`.** Step 3's placeholder fills in step 5's commit.

Refusals so far: none against the plan (gate-3 conflict resolved via the sanctioned pragma,
proven with the gate's own output).

## Step 5. Red B: the tests that fail on behaviour.

Re-read §0.6: S4, S7, and S12 (mandatory check before step 5). S12: P88's conjunction
re-verified by the step's own grep at `main.py:816-819` (two-line `return`, unchanged since
the step-1 read); P25 branch order read whole at step 1 (`:828-832`); `save_signal` untouched
by my branch (steps 1–4 diff touches none of the four). `git log main..HEAD` holds only my
five commits — peers cannot land on this branch. **S12 clear, no peer drift.**

Mirrors read first: `tests/test_broadcast_gates.py` whole (45 lines; six existing tests at
11/17/22/27/32/37 per P101; existing `_signal_update_broadcast_suppressed(ev,
broadcast_low=False)` positional shape, so the new `tracked_signal=` kwarg is additive);
`get_signal_by_code` exists (`repository.py:403` — 5b collects); `test_mech_candidate.py`
helpers `_orchestrator()` (`:65`), `_brief` kwargs (`:111`), `_ctx()` (`:142`), `_init_bd`
(`:156-158`), generate_signal call shape (`:177-184`), private-arrange precedent
`o._active_signals["s1"] = ...` (`:517`) with `MECH_POSITION_OPEN` assert (`:521-522`), and
`_build_mech_candidate(self, parsed_brief, context, bias_status=None, *, instrument="")`
(`orchestrator.py:3478-3485`) — T1's call matches exactly. `import pytest`/`asyncio` already
in the file (fixture `:156`, parametrize `:220`, `asyncio.run` `:177`).

Wrote 5a (appended below line 45, six existing tests untouched), 5b (new, `pytestmark =
pytest.mark.medium`), 5c (T1, function-level `@pytest.mark.medium`, no module marker) + 5d
(T1b, unmarked small — one declared size in the file, no double-size raise) appended at end
of file in order, 5e (T9, appended after step-2 tests). New file CRLF-normalized before staging.

Verify output (pasted): `13 failed, 75 passed in 5.86s`, no errors, exit 1. Row-by-row against
the table: five gate arms `TypeError: ... unexpected keyword argument 'tracked_signal'`;
T3-1 `assert 'delivered' == 'withheld_first_loop'` on its first assert; T3-2/T3-3/T3-5/T3-6
`KeyError: 'reemission_class'` on the third assert with the first asserts passing (T3-6's
first two pass through the existing LOW gate); T1 same AssertionError on its first assert;
T1b `AttributeError: 'AIOrchestrator' object has no attribute 'get_tracked_signal'`; T9
`found 0`. T3-4 control green. 5+5+1+1+1 = 13. **S4 does not fire.**

Commit (pasted):

```text
[o4-reemission-split cb73ac38] test(signals): add the failing first-loop delivery tests
 5 files changed, 353 insertions(+), 3 deletions(-)
 create mode 100644 tests/test_live_delivery.py
commit_exit = 0
```

Porcelain after: empty. **Step 5 sha = `cb73ac38`.** Step 4's placeholder fills in step 6's commit.

Refusals so far: none against the plan.

## Step 6: green B, the rule

Re-read §0.6: S7, S12 (same as step 5 — branch holds only my six commits, quoted texts
match; clear).

Opened §3 O4-7 (plan lines 2379–2470, cited by 6a/6b-third/6d — second §§2–3 read) plus
O4-9's flag paragraph for context. Anchors by grep: `get_active_signals` at
`orchestrator.py:3933` (O4-7's number exact); `_low_tier` `:805`, `_signal_update` `:822`;
`on_signal_update` at `main.py:5086` (O4-7 said 5041–5049, drifted +45 — grep, never the
number); `orchestrator = AIOrchestrator(` bound at `:3206` in `main()` scope (O4-7 said
`:3161`); `SignalUpdated.signal_id` required (`types.py:834`).

Edits: 6a accessor after `get_active_signals` (O4-7 text verbatim); 6b `_first_loop_...`
below `_low_tier`, `_mark_reemission` below that (step-6 complete text, function-local
imports per the file's `.signals.*` convention), `_signal_update_...` replaced ENTIRELY
(O4-7 text — the old docstring's LOW-gate-only reasoning does not survive); 6c delivery leg
replaced with the complete text (verified beforehand the file matched step-1a exactly, so
the only differences are the three the plan names, in the placements its table justifies);
6d call site gains `tracked_signal=orchestrator.get_tracked_signal(event.signal_id)` (O4-7
text). No new deviation. New docstrings 1/1/1/7 lines — no budget contact.

Verify output (pasted tail): `7849 passed, 1 skipped, 26 deselected, 242 warnings in
256.94s` — exactly 7835 + 14 Red-B arms (5+6+1+1+1). Then `All checks passed!`.

Commit (pasted):

```text
[o4-reemission-split d2a8087b] feat(signals): withhold a first-loop re-emission
 3 files changed, 64 insertions(+), 9 deletions(-)
commit_exit = 0
```

Porcelain after: empty. **Step 6 sha = `d2a8087b`.** Step 5's placeholder fills in step 8's
commit (step 7 writes none).

Refusals so far: none against the plan.

## Step 7: mutation pass, no commit

Pre-conditions (pasted): `d2a8087b feat(signals): withhold a first-loop re-emission` then
porcelain empty. Fix committed, so `git checkout --` restores the fix.

7a — arm counts (all measured with the step's own `--collect-only` block, `PYTHONPATH=src` on
the command):

| file | result | plan expects |
|---|---|---|
| `tests/signals/test_reemission_repository.py` (T0, new) | 9 arms | 9 |
| `tests/signals/test_reemission.py` (T2, new) | 5 arms | 5 |
| `tests/test_live_delivery.py` (T3, new) | 6 arms | 6 |
| `tests/test_broadcast_gates.py` (T4 extend) | `broadcast_total = 11` | 11 (6 + 5) |
| `tests/ai/test_mech_candidate.py` (T1+T1b extend) | `mech_candidate_total = 31` | 31 (29 + 2) |
| `tests/test_specialist_live_runtime.py` (T9 extend) | `specialist_live_total = 40` | 40 (36 + 3 + 1) |

Ordinals used only against the three new files (T0/T2/T3); extends resolved by test name
per the step's table. Arm order confirmed: T2 arm 1 = 659.999 s (M3), arm 2 = 660.0 s (M3b);
T3 arm 1 = first-loop (M2, M10), arm 3 = flag-off (M5), arm 4 = non-mech (M7), arm 5 =
failed-read (M6); T0 arm 3 = earlier-at (M4), arms 1/5/7 (M4b), arm 9 = filled-limit (M4c).
**No S5 on the counts.**

7b/7c — seventeen mutants, each applied, killed, reverted (table below; every run carries
`$env:PYTHONPATH="src"` on the command per the step's warning):

| id | file:line mutated | node id run | pytest_exit | dying test + assertion |
|---|---|---|---|---|
| M1 | `orchestrator.py:1765` insert `return None` before the `_active_signals` insert | `tests/ai/test_mech_candidate.py::test_a_withheld_first_loop_signal_still_blocks_the_next_slot` | 1 | T1 fails at `assert signal is not None` ("the producer made no signal") — head never tracked; revert `dirty_files = 0` |
| M1b | `orchestrator.py:1765` append `del self._active_signals[signal["id"]]` after the insert | same T1 node | 1 | T1 fails at `failed_gate == "MECH_POSITION_OPEN"` (`None ==`), outcome withheld + recorder empty above it — the cell's mechanism verbatim; revert `dirty_files = 0` |
| M2 | | | | |
| M2 | | | | |
| M2 | `main.py` early `return "withheld_first_loop"` after `_mark_reemission`, before `try:`/`_save_signal` | `tests/test_live_delivery.py::test_a_first_loop_signal_is_saved_and_not_sent` (T3 arm 1) | 1 | outcome + recorder asserts pass, `_persisted` fails "signal T3-1 was not persisted" (`get_signal_by_code` → None); revert `dirty_files = 0` |
| M3 | | | | |
| M3 | `reemission.py` `FIRST_LOOP_SECONDS = 600.0` | `tests/signals/test_reemission.py::test_a_signal_just_inside_the_bound_is_the_first_of_its_run` (T2 arm 1) | 1 | `assert 'repeat' == 'first'`; revert `dirty_files = 0` |
| M3b | | | | |
| M3b | `reemission.py` `<=` for `<` | `tests/signals/test_reemission.py::test_a_signal_exactly_on_the_bound_is_a_repeat` (T2 arm 2) | 1 | `assert 'first' == 'repeat'`; revert `dirty_files = 0` |
| M4 | | | | |
| M4 | `repository.py` filter `<= at` → `<= datetime.now(timezone.utc)` | `tests/signals/test_reemission_repository.py::test_an_earlier_at_reads_the_run_that_was_in_force_then` (T0 arm 3) | 1 | returns the +20 m run (`8:20`) instead of +10 m (`8:00` + 600 s); revert `dirty_files = 0` |
| M4b | | | | |
| M4b | final `return _as_utc(run_start)` → `return None` (rev-2 text) | T0 arms 1 + 5 + 7, all three node ids in one run | 1 | `3 failed`: `None ==` the expected run start in each; revert `dirty_files = 0` |
| M4c | | | | |
| M4c | delete the `len(rows) == _DIRECTIVE_RUN_SCAN_LIMIT` guard | `tests/signals/test_reemission_repository.py::test_a_scan_that_fills_the_limit_cannot_be_classified` (T0 arm 9) | 1 | guesses the oldest row instead of `None`; revert `dirty_files = 0` |
| M5 | | | | |
| M5 | `_first_loop_broadcast_suppressed` drops the `suppress_first_loop` escape | `tests/test_live_delivery.py::test_the_flag_off_delivers_a_first_loop_signal_but_still_marks_it` (T3 arm 3) | 1 | `assert 'withheld_first_loop' == 'delivered'`; revert `dirty_files = 0` |
| M6 | | | | |
| M6 | `_mark_reemission` `except` sets `cls = "first"` (fail closed) | `tests/test_live_delivery.py::test_a_failed_directive_read_fails_open` (T3 arm 5) | 1 | `assert 'withheld_first_loop' == 'delivered'` with the `reemission classify failed id=T3-5` log firing; revert `dirty_files = 0` |
| M7 | | | | |
| M7 | `_mark_reemission` drops the `ai_provider != "mech"` guard | `tests/test_live_delivery.py::test_a_non_mech_signal_is_never_marked` (T3 arm 4, the control) | 1 | control fails on its first assert (`'withheld_first_loop' == 'delivered'`); revert `dirty_files = 0` |
| M8 | | | | |
| M8 | `get_tracked_signal` returns `None` unconditionally | `tests/ai/test_mech_candidate.py::test_the_orchestrators_accessor_is_what_withholds_a_lifecycle_ping` (T1b) | 1 | `assert False is True` with `tracked_signal=None` from the gutted accessor; revert `dirty_files = 0` |
| M8b | | | | |
| M8b | delete `tracked_signal=orchestrator.get_tracked_signal(event.signal_id)` from the `on_signal_update` call | `tests/test_specialist_live_runtime.py::test_the_lifecycle_gate_is_wired_to_the_orchestrators_accessor` (T9) | 1 | `found 0`; revert `dirty_files = 0` |
| M9 | | | | |
| M9b | | | | |
| M10 | | | | |
| M11 | | | | |
