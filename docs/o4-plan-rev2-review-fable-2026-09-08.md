# O4 plan rev 2 review, Fable leg, 2026-09-08

STATUS: complete
LAST UPDATED: all findings written; cull recorded; verdict issued
TOOLS: Bash is DEAD for this session (side-effect probe `bashprobe-o4rev2-a7f3e9.txt` absent per PowerShell `Test-Path`; `git rev-parse HEAD` and `wc -l` both returned empty). PowerShell works (`git rev-parse HEAD` = c0510fbf). Read/Grep/Glob work. Every command below ran through PowerShell.
CHECKED: plan `tasks/o4-reemission-split-plan.md` identical at 532d8516 and HEAD c0510fbf (3,139 lines). Adjudication, Codex leg, Fable leg and revision brief read in that order. Every §4 code block and anchor checked against the tree (main.py, orchestrator.py, signals/repository.py, core/booksmart_data.py, booksmart_data_models.py, config.py, websocket/serializers.py, tests/conftest.py, tests/test_broadcast_gates.py, tests/ai/test_mech_candidate.py, tests/test_config_golden_snapshot.py, tests/fixtures/golden_config_gc.json, tests/websocket/test_signal_bias_keys.py, tests/test_specialist_live_runtime.py, scripts/sql/signal_directive_lag.sql, scripts/reemission_split.py, scripts/hooks/pre-commit, scripts/hooks/commit-msg, scripts/deploy.ps1, .gitignore). Three experiments run: pytest collection-error behaviour, the commit-msg hook over every `**Commit:**` block, five read-only SQL probes on the live `booksmart_data` schema. §2 premises audited on the rows the findings turn on; §2Z quarantine checked for leaks.
CONFIRMED: 5 blockers, 6 majors, 8 minors, listed below.
OUTSTANDING: nothing. Two open questions are listed at the end; neither is a finding.

**Verdict: REJECT as written.** Five defects stop a literal implementer with no legal exit, and three of the five are mechanically refuted premises (a hook that refuses the plan's own commit messages, a pytest summary line that cannot occur, a mutant that no written test can kill). All are cheap to fix and none touches the design; a rev 3 that fixes B1 to B5 and M1 to M6 would be ACCEPT-WITH-FIXES territory for the minors.

**Cull: 18 raw, 19 verified after two splits and two merges (5 blockers, 6 majors, 8 minors), 8 refuted.** Refuted findings are kept below with the reason.

---

## Blockers

### B1. §0.7 says every §4 commit message "already passes" the commit-msg hook. Five of the seven are refused.

**Location:** `tasks/o4-reemission-split-plan.md` §0.7 (line 239, "Every message in §4 is written out and already passes it"); the `**Commit:**` blocks at plan lines 1341, 1460, 1885, 2296, 2520.

**Concrete failure.** Ran `python scripts/hooks/commit_msg_check.py` over every fenced block that follows a `**Commit:**` line, extracted verbatim from the plan:

```
block 1 at plan line 1341: 'refactor(signals): extract the live delivery leg'    longest body line=74: REFUSED  rule 6: body line(s) [1, 2, 3] run past 72
block 2 at plan line 1460: 'test(signals): pin the rule out of generate_signal'   longest body line=75: REFUSED  rule 6: body line(s) [1, 3]
block 3 at plan line 1786: 'test(signals): add the failing re-emission plumbing tests'                       OK
block 4 at plan line 1885: 'feat(signals): classify a mech re-emission cohort'    longest body line=75: REFUSED  rule 6: body line(s) [1, 2]
block 5 at plan line 2227: 'test(signals): add the failing first-loop delivery tests'                         OK
block 6 at plan line 2296: 'feat(signals): withhold a first-loop re-emission'     longest body line=76: REFUSED  rule 6: body line(s) [1, 2, 3]
block 7 at plan line 2520: 'feat(scripts): read the rule verdict beside the sql'  longest body line=74: REFUSED  rule 6: body line(s) [1, 3]
blocks 7, refused 5
```

The step 10 message (not preceded by `**Commit:**`, checked separately) passes. The very first commit of the task, step 1, is refused. §0.4 rule 8 hands the implementer an exact message, §0.7 asserts it passes, and the hook says otherwise; rewrapping is a judgement the plan told the implementer not to make, and `--no-verify` is forbidden. A weak implementer here either thrashes or rewrites the message.

**Fix.** Rewrap the five bodies at 72 columns, then add to §0.7 the command that proves it, run once per message: `python scripts/hooks/commit_msg_check.py <file-holding-the-message>` with expected output empty and exit 0. Do not restate "already passes" without that command having been run on the final text.

### B2. Step 3's expected red cannot occur: pytest aborts on collection errors and runs nothing.

**Location:** plan lines 1758-1784 (step 3 Verify and "Expected red"), the summary line at 1778: "**The summary line to expect is `2 failed, <n> passed, 2 errors`.**"

**Concrete failure.** The verify runs four files in one command; two of them (`tests/signals/test_reemission.py`, `tests/signals/test_reemission_repository.py`) fail at import, which the table correctly calls collection errors. Pytest's default on a collection error is to abort the whole session. Measured on this tree with a two-file probe (one file importing `booksmart.signals.reemission_does_not_exist`, one file with one failing and one passing test), `python -m pytest <both files> -c pyproject.toml --rootdir . -q`:

```
ERROR ... ModuleNotFoundError: No module named 'booksmart.signals.reemission_does_not_exist'
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 2.45s
---exit 2
```

No `failed`, no `passed`; the failing and passing tests in the other file never ran. So at step 3 the implementer sees `Interrupted: 2 errors during collection` and `2 errors in N s`, four of the six tabulated rows are unobservable (the `AttributeError` row, the `AssertionError` row and both "passes already" controls), and S4 ("a red test fails for a reason other than the one tabulated: fix the test, not the plan") sends it to edit tests that are correct.

**Fix.** Either split the verify into two commands with two expected lines (`python -m pytest tests/signals/test_reemission.py tests/signals/test_reemission_repository.py -q` expecting `2 errors`; then `python -m pytest tests/websocket/test_reemission_keys.py tests/test_config_golden_snapshot.py -q` expecting `2 failed, <n> passed`), or add `--continue-on-collection-errors` to the one command and state the summary as `2 failed, <n> passed, 2 errors` under that flag. State which.

### B3. M8 cannot be killed by any test the plan writes, so step 7 ends in S5 with no exit.

**Location:** mutant table plan line 1162 (`M8 | get_tracked_signal returns None unconditionally | T4 arm 1`); T4 at plan lines 1903-1935; step 6d at 2284; O4-7's call site at 961-967.

**Concrete failure.** Every T4 arm calls `_signal_update_broadcast_suppressed(event, ..., tracked_signal={...})` with the dict passed directly. Nothing in T4 constructs an orchestrator or calls `get_tracked_signal`. T1 calls `_persist_and_deliver_live_signal` and `_build_mech_candidate`, not `on_signal_update`. Grep over the plan's test code for `get_tracked_signal(`: the only call is inside the shipped `on_signal_update` snippet. So with M8 applied, T4 arm 1 still passes, M8 survives, S5 fires, and S5's instruction is "report the mutant; do not weaken it". There is no legal continuation.

The same gap is a real hole, not only a mutation-table error: **no test pins step 6d**. Skip 6d entirely (never pass `tracked_signal=` from `on_signal_update`) and the whole suite stays green, while the lifecycle gate, which is ruling 3, does nothing in production.

**Fix.** Add one arm that drives the wiring: build an `AIOrchestrator` via the `_orchestrator()` harness (or a `SimpleNamespace` with `get_tracked_signal`), arrange `orch._active_signals["s1"] = {"reemission_suppressed": True}` (private arrange is permitted by §0.2 gate 4), publish a `SignalUpdated(signal_id="s1", ...)` through the real `on_signal_update` with a recording bot, and assert the bot recorded nothing. That kills M8 and pins 6d. Change M8's "killed by" to that arm.

### B4. §1 success criterion 5 requires a wire frame that O4-6 says cannot carry the key.

**Location:** §1 criterion 5, plan lines 285-286 ("the `SIGNAL_CREATED` WebSocket frame for it carries `reemission_class`"); O4-6 at 860-867 ("It does **not** mark the live `SIGNAL_CREATED` frame in practice, because that frame is serialized at publish time (P4) before the keys exist").

**Concrete failure.** Verified against the tree: `serialize_signal_generated` (`websocket/serializers.py:399-441`) reads `_PASSTHROUGH_KEYS` off `event.full_signal` when the `SignalGenerated` handler runs, and that publish is at `orchestrator.py:1768-1776`, inside `generate_signal`, before `_mark_reemission` exists in the call sequence. So for a live signal the frame has no `reemission_class`. Criterion 5 is therefore unsatisfiable as a done-condition, and §1 is the list the implementer closes against. T8's live arm is only satisfiable because the test hand-builds a `SignalGenerated` whose `full_signal` already carries the keys, which is not what production publishes.

**Fix.** Rewrite criterion 5 to what is actually true and tested: "the history `normalize_signal_full` reply for it carries the three keys; the live `SIGNAL_CREATED` frame does not, by O4-6, and T8's live arm pins the serializer, not the production timing." Or drop the live half of criterion 5.

### B5. Step 7's M1 describes a code path that does not exist in rev 2, and applying anything like it violates §0.5.

**Location:** mutant table line 1153: `M1 | insert return None before orchestrator.py:1765 on the suppression path (the cooldown copy) | T1: failed_gate is not MECH_POSITION_OPEN`; §0.5 lines 208-210 ("do not edit `generate_signal`, the cooldown block, or any `SignalUpdated(` construction site"); §1 criterion 2.

**Concrete failure.** Rev 2 moved the rule out of `generate_signal` (O4-1). There is no "suppression path" inside `generate_signal` to insert a `return None` on; M1 is rev 1's mutant carried over. A literal implementer has three options and each fails: an unconditional `return None` before `:1765` kills T1 at `assert signal is not None` (line 2173), not at the `MECH_POSITION_OPEN` assert, so criterion 2 ("M1 killed through the seam") is not met; a mech-only conditional return needs the implementer to invent the condition, which is a decision; and any of them edits `generate_signal`, which §0.5 forbids in absolute terms and §0.4 says is "a defect in the plan and goes to §0.6 STOP". M1b (`del self._active_signals[...]` after `:1765`) is well defined and does kill T1 at the right assert, but it too edits `generate_signal`.

**Fix.** Delete M1, keep M1b, and add one sentence to §0.5 or step 7: "the mutants in step 7 are temporary edits, reverted with `git checkout --`, and are exempt from §0.5 for the duration of the pass." Amend criterion 2 to name M1b.

---

## Majors

### M1. Step 5's expected red names the wrong first-failing assert, and S4 then sends the implementer to edit correct tests.

**Location:** plan lines 2215-2225; T1 asserts at 2191-2200; T3 arms at 2030-2100.

**Concrete failure.** At step 5's red, `_persist_and_deliver_live_signal` exists (step 1) and returns `"delivered"` for a HIGH signal with `broadcast_low_signals=True`. T1's first assert is `assert outcome == "withheld_first_loop"` (line 2191), so pytest prints `AssertionError: assert 'delivered' == 'withheld_first_loop'` and never reaches the "recorder is empty" assert the table names, nor the `MECH_POSITION_OPEN` assert the table says "already passes" (it is unobservable at red; pytest stops at the first failure). In `test_live_delivery.py`: arm 1 and arm 6 fail on `outcome ==` first, not on the recorder; arms 2, 3 and 5 fail with `KeyError: 'reemission_class'` on `payload["reemission_class"]`, which is an error, not "the persisted payload has no `reemission_*` key"; arm 4 (`test_a_non_mech_signal_is_never_marked`) **passes at red** and the table does not say so. Under S4 every one of these is "a reason other than the one tabulated".

**Fix.** Rewrite the table per arm: T1 fails on `assert outcome == "withheld_first_loop"` with `'delivered' == 'withheld_first_loop'`; T3 arms 1 and 6 likewise; arms 2, 3, 5 with `KeyError: 'reemission_class'`; arm 4 passes and is the non-mech control; the five T4 arms with the `TypeError` (that row is correct). Delete the sentence about the `MECH_POSITION_OPEN` assert "passing at red".

### M2. Step 1 leaves the loop-scope `save_signal` import unused, the pre-commit hook refuses the first commit, and step 1's verify runs no ruff.

**Location:** step 1a/1b (plan lines 1245-1309), verify at 1313-1323; `src/booksmart/main.py:5670` and `:5805`.

**Concrete failure.** `from .signals.repository import save_signal as _save_signal` sits at `main.py:5670` inside the loop coroutine and its only use is `:5805`, which is inside the 29-line block step 1b replaces (grep: exactly two hits, `:5670` and `:5805`). Step 1a re-imports it function-locally inside the new function; nothing deletes `:5670`. Ruff `F` is selected (`pyproject.toml:95`), so the hook's ruff gate refuses the commit with F401. Step 1's verify (five commands) does not run ruff, so the implementer first meets this at `git commit`. §0.2 row 2 says `ruff check --fix` and re-stage, which does resolve it, but only after the "same statements, same order" commit message has become untrue and the implementer has had to work out which import ruff removed and why. Note the extracted text also keeps `logger.info(... id=%d ...)` with `signal_id` undefined when `_save_signal` raises, exactly as today; that is faithful and not a finding.

**Fix.** Add step 1c: delete the line `from .signals.repository import save_signal as _save_signal` at the top of the loop coroutine (locate with `Select-String -Path src\booksmart\main.py -Pattern "import save_signal as _save_signal"`, expected two hits before, one after). Add `python -m ruff check --no-cache src/booksmart/main.py` to step 1's verify with expected `All checks passed!`.

### M3. §2 rows cite rev 1 numbers under §2 numbering, which is exactly what §2Z says must not happen.

**Location:** P86 (plan line 440): evidence "P30 (71 `first` rows) and P40 (176 rows in the population)". §2's P30 is `on_signal_update` at `main.py:5041-5049` (cited as such at line 957) and §2's P40 is a serializer claim; the 71/176 counts are rev 1's P30/P40. §5.3 (line 2740) cites P69 for "598 to 601 s"; §2's P69 is the derived-bound row and carries no such figure (rev 1's P32 does, and §2Z says P32's measurement stands). §0.6 item 4 (line 228) cites "P1 and P2" for the single-insert claim; §2's P2 is that claim, P1 is the insert-precedes-return claim, so this one is right; the pre-compaction note that it cited P2 for P9 was my error and is withdrawn.

**Concrete failure.** P86 is the calibration share that S11's 30-50% band is built on. Its evidence resolves, under §2 numbering, to a Telegram handler and a serializer. §2Z line 477 says "do not cite it: its `Pnn` numbers collide with §2's". The table therefore fails its own quarantine rule on the one derived number that drives a STOP.

**Fix.** Give the 71 and 176 their own §2 rows with the leg's command as evidence (or cite `2Z-P30`, `2Z-P40` explicitly with the `2Z-` prefix everywhere a rev 1 number is meant), and fix the §5.3 P69 citation the same way.

### M4. P70 is labelled measured for a `run_start` definition that rev 2's own T0 arm 7 contradicts.

**Location:** P70 (line 419): "The in-process `run_start` definition in O4-4 agrees with the SQL's on every row | measured (rev 1 leg 3, not re-run here) | `agree.sql` 176/176". O4-4 code at 745-753; T0 arm 7 (step 3) pins "returns None when the whole scan is one bias"; `scripts/sql/signal_directive_lag.sql:15` (`bias IS DISTINCT FROM prev_bias` with `LAG`, so an instrument's **first** row is a run start).

**Concrete failure.** The SQL treats the first directive row of an instrument as a flip; O4-4's walk returns `None` (class `unknown`, delivered) when it reaches the end of the rows without a bias change. Those two definitions disagree on every signal that falls in an instrument's first bias run. Rev 1 leg 3's `agree.sql` measured rev 1's definition. Measured on the live store today (read-only, five probes, output in "What I verified"): 185 mech signals; 0 with no directive; 0 where rev 2's walk returns `None`; 0 beyond the 500-row scan (longest same-bias run is 257 rows); 0 signals inside any instrument's first run; and all four instruments' first rows are `NEUTRAL`. So exposure today is zero, and the label is still wrong: what was measured is not what ships. The exposure is the September roll: `ESU6:CME` and `NQU6:CME` are still writing directives (17 rows each in the last three days, last at 2026-09-08 20:00Z); when `ESZ6`/`NQZ6` start, their first rows are written by the same synthesizer, and if the first run is `LONG` or `SHORT` and a signal fires inside it, the rule says `unknown` (delivered) while the SQL says `first`, and step 13's "disagreements expected 0" fires on a definitional difference rather than a fault.

**Fix.** One of two, and the planner picks: (a) make the walk match the SQL, by returning `_as_utc(run_start)` after the loop when `len(rows) < _DIRECTIVE_RUN_SCAN_LIMIT` (the scan was exhaustive, so the earliest row is the instrument's first and therefore a run start), keeping `None` only when the limit bound, and rewrite T0 arm 7 to pin that; or (b) keep the fail-open `None`, relabel P70 as "measured for rev 1's definition; rev 2 differs on an instrument's first run, exposure 0 of 185 today", and tell step 13 to exclude rows whose run is the instrument's first from the disagreement count. Either way, P70's label changes.

### M5. §5.4 gives no rollback command, route 2 leaves the suite red, and the latency is minutes on the fast route.

**Location:** §5.4 (plan lines 2767-2787); O4-9 (1044-1048); step 11a.

**Concrete failure, stated plainly as the task asked.** Rollback cannot act faster than a container recreate, and the plan is right to say so. What it does not say:

- **Route 1 latency** is: the operator makes the `.env.prod` edit (the implementer is forbidden to), then the D340 discriminator (three commands), then a recreate of the three product services, then three process boots with `rehydrate_active_signals`, NATS reconnect and SVI warm-up, and NQ's options dimension stays dark until its next poll window. From decision to effect that is minutes if nothing refuses, longer under the classifier's unstable refusal of compose commands (AGENTS.md records a `restart` refused twice inside one turn). **No command is given for the recreate.** The literal reader will reach for `docker compose restart`, which does not re-read `env_file` and therefore does nothing to the flag; only a recreate (`docker compose --env-file .env.prod -p booksmart up -d --force-recreate booksmart booksmart-es booksmart-nq`; confirm service names with `docker compose -p booksmart ps --services`) picks it up. The plan must name the recreate command and say in one sentence that `restart` is the trap.
- **Route 2** (`git revert` of the step 6 commit alone) leaves T1, T3's withheld arms and T4's five arms red, because step 5's tests are committed separately and are not reverted. The pre-commit hook does not run pytest, so the revert commits, and every later task then hits S2 on a red suite that this plan created. Route 2 has to revert step 5 as well (or say "revert steps 5 and 6 together, in that order") and say what `deploy.ps1` does to a tree with an uncommitted revert (`deploy.ps1:466` aborts on a dirty tree without `-Force`).
- Both routes still classify and stamp `reemission_class` (O4-9), which is right and worth keeping; what the flag-off route does to already-tracked withheld signals (their pings stay withheld because the dict still says `True`) is unstated and should be, since it is the one behaviour a reader would call a bug during a rollback.

**Fix.** Write §5.4 as two numbered command sequences with expected outputs, the way every §4 step is written, including the `restart`-versus-recreate sentence and the step-5 revert.

### M6. The plan never says where the implementer's worktree branch goes before step 11, or who runs steps 11 to 13.

**Location:** STATUS `NEXT` (lines 101-106: "dispatches ... in its own worktree"); §0.1 item 4; step 11 (2592-2627); step 13 (2662-2689).

**Concrete failure.** Steps 1 to 10 commit on a worktree branch. Step 11 runs `.\scripts\deploy.ps1`, which builds the image from whatever tree it is run in and gates on that tree being clean. Nothing says: merge or fast-forward to `main` first; run the deploy from the main working tree; or hand steps 11 to 13 back to the orchestrating session. A literal implementer deploys from its worktree branch, so production runs commits that `main` does not carry, and the AGENTS.md deploy-manifest derivation run against `main` reports nothing shipped. Step 13 (the weekly review, D506) is not an implementer action at all and reads as one.

**Fix.** Add a step 10b: "hand back to the orchestrating session, which fast-forwards `main` (`git merge --ff-only <branch>` from the main tree; expected `Fast-forward`) and runs steps 11 and 12 from `main`; step 13 belongs to the weekly review." Or state the opposite explicitly.

---

## Minors

- **m1. §5.3 "sub-second window" is unmeasured and probably wrong when the armed-setup drain fires.** Between the insert at `orchestrator.py:1765` and `_mark_reemission` the loop awaits: the `SignalGenerated` publish and its handlers (`:1768-1776`), `_record_attempt_safely` (`:1790-1808`), then in `main.py` the ARMED_SETUP drain with `await bot.broadcast_brief_alert(...)` (`:5775-5784`), `_broadcast_macro_fallback_alert_if_needed` (`:5793-5797`), and the directive read itself. Two of those are Telegram round trips. The direction claim (R9) holds, see "What the plan gets right"; the size claim should say "the window contains up to two Telegram sends and two DB round trips and is not measured", or be measured.
- **m2. Step 8's `run_start` diff counts every LEFT-join-added row as a difference.** `$map[$_.id] -ne $_.run_start` (plan line 2497): for a row the old inner join dropped, `$map[$_.id]` is `$null` and the new `run_start` is `''`, and `$null -ne ''` is `True` in PowerShell, so S6 fires on rows that are supposed to appear. Zero such rows exist today (probe: 0 unattachable signals), so it is latent. Fix: `Where-Object { $map.ContainsKey($_.id) -and $map[$_.id] -ne $_.run_start }`.
- **m3. §4's header says the STATUS block is updated "in the same commit as the step it describes"; step 1's verify expects `git diff --stat` to name `main.py` "and nothing else", and step 10 expects "only `docs/work-inventory.md` and `tasks/o4-reemission-split-plan.md`".** Both expectations are false the moment the header is obeyed. Say which wins (path-scoped commits with the plan file added to each step's path list is the obvious answer, and then each expected `--stat` names two files).
- **m4. §0.6 lists seven STOPs and §5.2 lists S1 to S11.** §0.6 is the list the implementer "re-reads before every step"; it omits S1 (falsifier band), S6 (run_start diff), S10 (all-unknown) and S11 (share band), which are the step-specific ones. Make §0.6 point at §5.2 or merge them.
- **m5. T1 is called medium (step 5c) but no marker is written.** `tests/ai/test_mech_candidate.py` carries no `pytestmark` and no size marker (grep: none), so T1 runs as small with a 30 s budget. §0.3 says "`bd_session` is a database, so any test using it is medium and must say so. This plan marks them for you." T1 uses `_init_bd`, which stands up the same store. Add `@pytest.mark.medium` to T1 or drop the "medium" label.
- **m6. Step 5c's "copy the current call shape from the neighbouring tests rather than adapting this text" is a decision without a command** (rule 7). Give the `Select-String` that shows the current signatures and say "if the output differs from the three shapes quoted, STOP under S7".
- **m7. Two verifies have no expected output.** Step 9's `python scripts/vale_changed.py` (what does clean look like, and is a non-zero alert count a STOP?). Step 11's verify inspects `booksmart-booksmart-1` only while expecting "a fresh `Created` on all three product containers".
- **m8. W2.2 cites the hook gates at `pre-commit:46` and `:58`; P84 has `:54` and `:68`.** P84 is correct against the file (`check_encoding.py` at `:54`, ruff at `:68`, `comment_budget.py` at `:78`, `test_hygiene.py` at `:83`). Fix W2.2.

---

## Refuted during verification (kept, with the reason)

1. *T0's `StagingMechDirectiveModel(...)` constructor omits a NOT NULL column.* Refuted: `booksmart_data_models.py:286-337` has NOT NULL only on `created_at`, `brief_mode`, `generated_at`; all three are supplied.
2. *`bd_session`'s in-memory SQLite is per-connection, so `directive_run_start` sees no rows.* Refuted: `init_booksmart_data` uses `StaticPool` (`core/booksmart_data.py:97`).
3. *The golden-fixture insertion point is wrong.* Refuted: `_serialize` uses `sort_keys=True` (`test_config_golden_snapshot.py:184`); `suppress_first_loop_delivery` sorts between `specialist_timeout_seconds` (fixture `:52`) and `value_reject_enabled` (`:53`).
4. *T3 arm 5's monkeypatch target is wrong.* Refuted: `_mark_reemission` imports `directive_run_start` function-locally, so `booksmart.signals.repository.directive_run_start` is resolved at call time and the patch lands.
5. *T1's signal is not `ai_provider == "mech"`, so `_mark_reemission` returns early.* Refuted: the mech path builds `BriefGenerationResult(... provider="mech")` at `orchestrator.py:1395-1397` and `signal["ai_provider"] = micro_result.provider` at `:1694`.
6. *R9's direction claim fails when a terminal signal is dropped from `_active_signals` before the ping handler runs, so `get_tracked_signal` returns `None` and a withheld signal's terminal ping is delivered.* Refuted: grep over `orchestrator.py` for `_active_signals` shows no `del`, `pop` or `clear` anywhere; entries persist until restart, and a restart rehydrates ACTIVE rows with their persisted marker (`:4153-4194`). The "no longer tracked" case is only a post-restart terminal signal, which `check_signal_levels` no longer iterates.
7. *Step 1's function-local import block trips I001.* Refuted: it is a single import.
8. *The run-start definitional divergence (M4) is a present defect.* Refuted as present: the live probe shows 0 of 185 rows exposed. Retained as M4 on the premise-label axis and the roll exposure.

Pre-compaction candidate (13), "no test pins `on_signal_update`'s wiring", merged into B3. Candidates (7) and (8) merged into B5. Candidate (5) and (15) merged into M4.

---

## What the plan gets right, so the caller does not rewrite it

- **The design.** Delivery-leg extraction at a module-level seam; the rule out of `generate_signal` with T5 as a tripwire; `_active_signals` insert (`:1765`) preceding `return signal` (`:1814`) on the single path, so `MECH_POSITION_OPEN` still keys on a withheld signal; tracked-dict read at ping time instead of an event field. All anchors for these resolve exactly (P1, P2, P4, P5, P7, P8, P9, P17, P22, P26 checked line-for-line).
- **R9's direction claim holds.** The dict inserted at `:1765` is the same object returned at `:1814` and mutated in place by `_mark_reemission`; `SignalUpdated.signal_id` at all three publish sites is `signal.get("id")`, the `_active_signals` key; the marker is only ever set, never cleared; a rehydrated payload carries the persisted value. A ping can be over-delivered inside the window and can never be over-withheld. Only the window's size is unmeasured (m1).
- **Step 4's plumbing compiles against the tree.** `repository.py` already imports every name O4-4 uses; `_as_utc` is needed and correctly placed; `bd_degraded(func: str)` matches; `config.py`'s `env_prefix "AI_"` binds `AI_SUPPRESS_FIRST_LOOP_DELIVERY`; `_PASSTHROUGH_KEYS` is a tuple read by both full normalizers and not by `normalize_signal_summary`, so R6 and T8's control are right; `_scrub_env` exists for T6.
- **T4's keyword-only default keeps the five existing `test_broadcast_gates.py` arms untouched**, as claimed.
- **T7's AST shape matches the file**: exactly two `event_bus.subscribe(SignalUpdated, <Name>)` calls in `main.py` (`:1660`, `:5107`), `_persist_signal_event` is an `async def` closure, and it does not name the gate.
- **Step 0c's falsifier and step 8's exact re-run** are the right instrument for O4-2, and the `[603, 663)` over-cover is correctly argued as the safe direction.
- **The four pre-commit gates and their line numbers (P84) are correct**, and the §0.2 remedies are the right ones.
- **The live schema facts hold**: `booksmart_data.signals.payload` is JSON, `staging_mech_directives` has the columns the walk reads, and the 500-row scan limit never binds on any measured run (longest 257).

---

## Open questions (neither confirmed nor refuted)

1. Whether the operator wants the walk to match the SQL on an instrument's first run (M4 option a) or the fail-open `None` (option b). It is a product decision about what a rolled contract's first signal does, so it goes to the operator.
2. Whether `docker compose -p booksmart ps --services` names the product services `booksmart`, `booksmart-es`, `booksmart-nq`. AGENTS.md's restart example uses `booksmart-es`; I did not run compose against the stack.

---

## What I verified, and how

Toolset: D484 preflight. Bash side-effect probe absent (`Test-Path` False on a uniquely named file), `git rev-parse HEAD` empty through Bash; PowerShell `git rev-parse HEAD` returned `c0510fbf`. Everything below is PowerShell or the Read/Grep tools.

- `git diff --stat 532d8516 HEAD -- tasks/o4-reemission-split-plan.md`: empty; the plan is identical at the reviewed sha and HEAD; 3,139 lines.
- **Commit-msg hook** over every `**Commit:**` block extracted verbatim from the plan (`scratchpad/check_plan_commit_msgs.py`): 7 blocks, 5 refused on rule 6 (output under B1).
- **Pytest collection behaviour**: two probe files outside the repo run with `-c pyproject.toml --rootdir .`; result `Interrupted: 1 error during collection`, `1 error in 2.45s`, exit 2, no test in the second file ran (B2).
- **Live DB, read-only, five probes** through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart` (no `.env.prod` content was read or printed): Q1 first directive row per instrument is `NEUTRAL` for all four instruments; Q2 `NQU6:CME`, `ESU6:CME`, `GCZ6:COMEX` each wrote 17 rows in the last 3 days, last at 2026-09-08 20:00Z; Q3 over mech signals `rows_ 185 | no_directive 0 | walk_returns_none 0 | beyond_scan_limit 0`; Q4 longest same-bias run `NQU6 NEUTRAL 257 rows`; Q5 `signals_in_first_run 0` (M4, m2).
- **Grep evidence**: `_save_signal` in `main.py` exactly `:5670` (import) and `:5805` (use) (M2); `_active_signals` in `orchestrator.py` has no `del`/`pop`/`clear` (refuted 6); `SignalUpdated(` construction sites exactly three in `src/`; `get_tracked_signal(` appears in the plan only in the shipped `on_signal_update` snippet (B3); `pytestmark`/size markers absent from `tests/ai/test_mech_candidate.py` (m5); `[tool.ruff.lint] select` includes `F` (M2).
- **Read against the tree**: every file named in CHECKED above, at the identifiers the plan anchors on.
- **Not run**: the full test suite and ruff over the tree (the plan's step 0 does that and nothing here depends on it); `docker compose config` (forbidden, and unnecessary); any edit or mutant application (read-only review).
