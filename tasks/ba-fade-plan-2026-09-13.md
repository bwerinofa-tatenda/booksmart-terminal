# Break-accept fade in the ledger, and replay thresholds off the templates

**OWNER:** booksmart-terminal-9d (session 3411b5a9)
**STATUS:** CLOSED 2026-09-14. Landed on main at `0afe7886`, not deployed; it ships with the next deploy from main. Legs R1, G1, R2, G2 and F1 committed; checks 1 to 8 pass; the full suite passed on the merge with main.
**LAST UPDATED:** 2026-09-14T16:13:02Z

**DONE**
- `eb219191` (main): the operator's approval of the two trader-facing texts is in `tasks/operator-rulings.md`, the D565 row records the answer and clears both landing gates, and DE-70 holds the forward check and the market-state split.
- `87e7950a`: this plan, CONTRACT frozen.
- `291d4811`: leg R1, red. Both test files match §Leg R1 exactly; re-run by the dispatcher in PowerShell: `3 failed, 20 passed`, the ES assert reads `{'ES': 0.88} != {'ES': 0.4}`, both other failures are `AttributeError` naming `template_path_by_product`, and ruff `--no-cache` is clean on both files.
- `fc6ceb8f`: leg G1, green. Re-run by the dispatcher: `23 passed`, ruff `--no-cache` clean on both scripts and both test files, and `_parse_thresholds(None)` returns `{'ES': 0.4, 'GC': 0.36, 'NQ': 0.32}`. No `SHIPPED_THRESHOLDS` or `TEMPLATES` reference is left under `src`, `scripts` or `tests`. §Leg G1 step 3 asks for one blank line and then two between `PSQL` and `EPISODES_SQL`; the implementer left one, which is the spacing the file had before the deleted block, and ruff accepts it.
- `bdb48d9d`: leg R2, red, implemented by Muse Spark 1.3 on opencode at xhigh (run 06:17:35Z to 06:20:49Z, exit 0, transcript `opencode_r2.log`). The diff matches §Leg R2 block for block, and only the seven test files changed. Re-run by the dispatcher in PowerShell: `7 failed, 62 passed` (ledger), `3 failed, 40 passed` (config), `1 failed, 117 passed` (runner), `2 failed, 40 passed` (emission), `8 failed, 22 passed` (both replay scripts), `1 failed, 87 passed` (formatters), so 22 failures, each for the reason the Expected red table names; every named guard passes; ruff `--no-cache` clean on the seven files.
- `7770a8fc`: leg G2, green, implemented by Muse Spark 1.3 on opencode at xhigh (run 06:39:36Z to 06:44:06Z, exit 0, transcript `opencode_g2.log`). Muse ran only the commands the brief allows and touched only the eleven files. One copying fault, corrected by the dispatcher before the commit: both `AND (p.side = g.side OR p.episode_type = 'BREAK_ACCEPT')` lines in `scripts/replay_episode_dedup.py` came back indented 16 spaces instead of the plan's 15. After that the `src`, `scripts` and `tests` trees equal the dry-run commit `3a62c5c0` exactly, so the per-file gates recorded for that tree in the dry-run bullet under NEXT hold for it, and check 2 covers them again. Both hooks passed.
- Checks on `7770a8fc`, run by the dispatcher in PowerShell.

  | Check | Result |
  |---|---|
  | 2. Full suite | `8159 passed, 1 skipped, 26 deselected`, 06:46:27Z to 06:50:18Z, exit 0 (`g2_suite.log`) |
  | 3. Ruff `--no-cache src scripts tests` | `All checks passed!` |
  | 4. Appendix A | 3774 episodes, 3762 anchors each; shipped met 754, emit 496; `ba_flip_promoted` and `fade_on` both met 779, emit 514; `differing anchors: 0 length delta: 0` (`g2_appA.txt`). The smoke exits 0 and its header ends `fade promoted BREAK_ACCEPT True` (`g2_smoke.txt`; its counts differ from the dry run's, and the episode table grew from 3769 to 3774 rows in between) |
  | 5. Appendix B | 255 lines, 0 differences from `dedup_before.txt` and 0 from the dry run (`g2_dedup.txt`) |
  | 6. Mutation table | 25 of 25 KILLED by the named tests, porcelain empty, 10:01:59Z to 10:04:08Z (`g2_mutants_real.txt`); per-mutant counts equal the dry run's |
  | 7. Close-out review | ship, one minor F1 (`docs/ba-fade-review.md`), fixed at `7fc74824` below |
  | 8. `vale_changed.py --base 42ea6729` on this plan | 2 alerts, both on the `## Muse briefs, for legs R2 and G2` heading: sentence-style capitalization, which reads the leg names R2 and G2 as capitalized words, and an Oxford-comma false positive. The heading is now `## Muse briefs for the last two legs`, and `§Muse briefs` still finds it. Run with `VALE_STYLES_PATH` set to the main tree's `.vale\styles`, because the worktree has no synced Google package |
- `7fc74824`: the F1 fix, the review's own test `test_a_template_that_omits_the_fade_key_keeps_the_fade_on`, implemented by Muse Spark 1.3 on opencode at xhigh (run 15:46:30Z to 15:47:24Z, exit 0, transcript `opencode_f1.log`). Checked by the dispatcher in PowerShell: the diff is 8 added lines in `tests/episodes/test_ledger_config.py` only; `f1_compare.py` finds the six lines byte-equal to `docs/ba-fade-review.md` lines 103 to 108, no tabs, and two blank lines either side; the file runs `44 passed`, the named test `1 passed`, ruff `--no-cache` clean. Mutant N11 (`EpisodesTemplate.fade_promoted_break_accept` defaulting to False, a 1-line diff) applied in the throwaway worktree `mut-f1` at `6d867d11` with the new test copied in: `1 failed, 43 passed`, the failure is the new test with `assert False is True`, and the worktree is removed (`f1_mutant.txt`). Both hooks passed.
- `41f43178`: the ruling to land with the next deploy. The merge with main `22efa96c` is `f158cecb`, and on it `land_suite.ps1` ran `8228 passed, 1 skipped, 26 deselected` from 16:07:26Z to 16:11:39Z, exit 0, then ruff `--no-cache src scripts tests` `All checks passed!`, exit 0 (`land_stamps.txt`, `land_suite.log`, `land_ruff.txt`). Vale on this plan: 0 alerts on changed lines.
- `0afe7886` (main): main moved to `4513a784` during the suite by three commits under `tasks/` only, so that is merged on top; `git diff --name-only f158cecb 0afe7886` names four `tasks/` files and no code, so the suite result stands. Pushed to `main` and to `ba-fade-promoted`.
- The commit that adds this line: the red and green shas into D565 and D566 in `docs/work-inventory.md`, and this plan closed.

**NEXT**
- Nothing in this plan. The fade ships with the next deploy from main; the operator wants one redeploy after all sessions finish (DECIDED). The forward check and the market-state split are DE-70.
- **LAND NOW, ship with the next deploy** (DECIDED, 16:06Z; done, see DONE `0afe7886`). c5 reported its deploy finished (image 15:53:45Z, containers started 15:54:20Z, main `3f0f4818`), so this lands after it. A first merge of `3f0f4818` was committed locally as `4ff3c138` and dropped unpushed with `git reset --keep`, because main moved to `22efa96c` (two commits, `tasks/` files only). The merge is redone on top of the commit that adds this line, and the full suite and ruff then run in the background through `land_suite.ps1` in the scratchpad: log `land_suite.log`, ruff `land_ruff.txt`, stamps and exit codes `land_stamps.txt`. What it left behind: those three files. Steps, in order, from this worktree: `git fetch origin`; `git merge -F <msgfile> origin/main` as a commit; confirm no pytest is running on the host, then `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests` on the merge commit; `vale_changed.py --base 42ea6729` on this plan; `git push origin HEAD:main`, then `git -C <main tree> merge --ff-only origin/main` if its working copy allows; append the red and green shas to D565 (`bdb48d9d`, `7770a8fc`, F1 `7fc74824`) and D566 (`291d4811`, `fc6ceb8f`) in `docs/work-inventory.md` on main, committed path-scoped; mark this plan closed. Q1 and Q2 stay DE-70. No deploy from this session.
- **The Muse F1 leg returned and is committed** (DONE, `7fc74824`). Muse Spark 1.3 on opencode at `--variant xhigh`, dispatched from `6d867d11`, on top of `a6d94715`, at 15:46:30Z. Brief `brief_f1_muse.txt` in the scratchpad: the GLM brief plus a read step, a way to derive the new `write_text` string from the test above it, and a note that check 1 catches an escaping mistake, so no byte check is needed and at most two retries of that one line are allowed; 0 shell-sensitive characters, counted. Transcript `opencode_f1.log`, stamps `opencode_f1_stamps.txt`. Scope and on-return steps are the F1 bullets below, and the landing still waits for c5's deploy. What it left behind: `git -C <worktree> status --porcelain` and the transcript's tail.
- **The GLM F1 leg died.** Run 15:19:08Z to 15:43:13Z, exit 1 (`cline_f1_stamps.txt`). The transcript `cline_f1.log` ends on `hook dispatch failed: session.hook requires a valid hook event payload` and then `The socket connection was closed unexpectedly`, the same shape as the first R2 run. The 50 lines before those errors are GLM reasoning about how its edit tool encodes the two backslash-n sequences, and it never edited: porcelain was empty and HEAD `a6d94715` afterwards.
- **Parked, superseded by the LAND bullet above.** At 15:07Z peer c5 relayed the operator: weekly usage is at 93%, so finish or park what is in flight, commit and push it, and start nothing new. The F1 leg below had not been launched, so it was not, and no suite ran. This branch was pushed to `origin/ba-fade-promoted` and is not on main. The `combo` worktree was removed at 15:08Z. Two things for the resume. First, c5 has an operator ruling to deploy from main later on 2026-09-14; landing this branch puts the fade on the live emission path at the next deploy, so it lands only after that deploy has run, and the landing sha is then reported to the operator as shipping on the deploy after it. Second, main moved to `c42e1466` with task files only, so the combined-suite evidence below still describes the code, but the landing re-runs the suite on its own merge commit as written. The resume runs the bullet below from "Dispatched to GLM", with the brief at `brief_f1.txt` in session 3411b5a9's scratchpad; if the scratchpad is gone, the brief is F1's test text in `docs/ba-fade-review.md` placed after `test_the_template_can_turn_the_fade_off`, plus that file's pytest (44 passed) and ruff `--no-cache`. The 9d row in `tasks/usage-close-2026-09-14.md` was not edited, because that file carried another session's uncommitted edits at 15:08Z.
- **The GLM F1 dispatch, sent out at the operator's instruction after the park** (DECIDED). Dispatched from the commit that adds this line, on top of `692ea142`, at about 15:20Z. The brief `brief_f1.txt` was rewritten before this dispatch: it no longer carries the test text, because that text holds double quotes and PowerShell 5.1 strips embedded double quotes from a native argument. It points the implementer at lines 103 to 108 of `docs/ba-fade-review.md` instead, and it holds no double quote, dollar sign, backtick, apostrophe, parenthesis or shell operator (counted: 0 of each), which is the shape the R1 and G1 briefs used. Everything else below stands, except that the landing waits for c5's deploy, as the bullet above says. What it left behind: `git -C <worktree> status --porcelain`, `cline_f1.log` and `cline_f1_stamps.txt`.
- **F1 fix leg, as first logged.** Review round 1 (check 7) returned **ship**: no blocker, no major, one minor F1, open questions Q1 and Q2 (`docs/ba-fade-review.md`, committed with this bullet). F1: no test pins the fade's default through `load_episodes_config(load_template(...))`, the path production takes, so mutant N11 (`EpisodesTemplate.fade_promoted_break_accept` defaulting to False) survived 494 tests. The fix is the review's own test, no source change, inside deliverable 2, so it lands in this close (autonomous-fix ruling). Dispatched to GLM 5.3 Flash through Cline at xhigh, `-m z-ai/glm-5.3-flash` named, straight after this commit; brief `brief_f1.txt` in the scratchpad, transcript `cline_f1.log`, stamps `cline_f1_stamps.txt`. Scope: one insertion after `test_the_template_can_turn_the_fade_off` in `tests/episodes/test_ledger_config.py`; the leg runs that file's pytest (expect 44 passed) and ruff on it, and never commits. What it left behind: `git status --porcelain` plus the transcript's tail. If Cline refuses GLM on its limit, the same brief goes to Muse on opencode at xhigh. On return: diff equals the review's text; re-run the file's pytest and ruff; apply N11 in a throwaway worktree and confirm the new test is what fails; commit `test(episodes): pin the fade default through a template`; merge `origin/main` into the branch as a commit; take one full-suite slot (check for a running pytest first; 7b and c5 are live); vale on the plan and the report; push `HEAD:main`, fast-forward local main; D565 and D566 shas into `docs/work-inventory.md` on main; this session's row in `tasks/usage-close-2026-09-14.md`; remove `combo`. Q1 and Q2 need a faded arm that exists only after a deploy, so they join DE-70 rather than blocking. No deploy.
- The close-out review leg (`opus-reviewer` at max, single leg under D15, dispatched 10:09Z over `87e7950a..7770a8fc`) wrote checkpoint 4 at 11:05:32Z and died on the account session limit (HTTP 429) before its last edit. Its only OUTSTANDING items were cleanup checks, which the dispatcher ran at 15:03Z (porcelain shows only the report; no `rev-mut` worktree), and STATUS was flipped to complete with a note saying so. It was not resumed or re-dispatched: its verdict and findings were already on disk.
- **COMBINED TREE GREEN** (`combo_stamps.txt`: head `668db153`, merge head `81f79d43`): full suite `8180 passed, 1 skipped, 26 deselected` from 10:49:55Z to 10:55:17Z, exit 0; ruff `--no-cache src scripts tests` `All checks passed!`, exit 0. Appendices A and B re-run on that tree too, because three of this branch's scripts import `episode_outcomes`, which 7b changed: A (`combo_appA.txt`, every module loaded from `combo`) reads 3800 episodes and 3788 anchors, shipped met 754 and emit 496, `ba_flip_promoted` and `fade_on` both met 783 and emit 518, `fade_on == ba_flip_promoted, anchor for anchor: True`, `differing anchors: 0 length delta: 0`; B (`combo_dedup.txt`) is 255 lines with 0 differences from `dedup_before.txt`. The `combo` worktree stays until the review returns, then is removed.
- 7b landed first: `origin/main` is `81f79d43` (code at `61ecb9fb`, `71212a7f`, `b65771ff`, `8aef2cbf`, `3aff7d72`; its suite on `3aff7d72` was `8146 passed, 1 skipped, 26 deselected`), touching only the eight files named below and none of this branch's. So this branch lands second and runs the combined suite. It runs in a throwaway worktree `combo` in the scratchpad, detached at the commit that adds this bullet, with `git merge --no-commit --no-ff origin/main` applied, so the review leg's working copy does not move under it. Started in the background at about 10:50Z, when the only pytest on the host was the review leg's file-scoped run: `PYTHONPATH=src python -m pytest tests -q` and then ruff `--no-cache src scripts tests`, output to `combo_suite.log` and `combo_ruff.txt` in the scratchpad, with start and end stamps and exit codes in `combo_stamps.txt`. What it left behind: those three files. On return, if both pass and the review needs no fix, repeat the same merge on the branch as a commit, push `HEAD:main` and fast-forward local main; otherwise the fix commits get one more combined suite.
- Merge order: peer 7b lands three commits on main at about 11:45Z (`scripts/score_week_{capture,reversal,signals}.py`, `src/booksmart/research/episode_outcomes.py` and their tests; branch `script-fixes-2026-09-14`). No file is shared with this branch, but `scripts/replay_ledger.py`, `score_ledger_output.py` and `replay_episode_dedup.py` import `episode_outcomes`, so whichever lands second runs the full suite on the combined tree. Told 7b at 10:10Z, with the host claim (one full suite at about 12:00Z) and ETA 12:30Z. 7b's answer, recorded at `68c11bf7` in `tasks/usage-close-2026-09-14.md` on main: one full suite at a time, in the order c5 about 11:45Z, 7b when c5's ends, this plan about 12:00Z, c5 about 12:40Z. Before starting a suite, confirm none is running with `Get-CimInstance Win32_Process -Filter "name='python.exe'" | Where-Object { $_.CommandLine -match 'pytest' }`. 7b says by 11:40Z whether its landing makes 12:00Z; if not, 7b lands on top of this branch. If 7b is on main first: merge main into this branch, run the full suite on the merge commit, then fast-forward main and push. If this branch goes first: run the suite on the branch merged with the then-current main, fast-forward and push.
- Throwaway worktree `dry-g2` removed at 10:10Z (`git worktree list` no longer shows it).
- Pre-dispatch dry run of §G2 exact texts, by the dispatcher, so a copying fault in the plan cannot reach Muse. `g2_apply.py` in the scratchpad parses the section and counts each BEFORE in its file at `bdb48d9d`: 33 of 33 match (8b twice, as stated). Applied in a throwaway worktree `dry-g2` in the scratchpad: `69 passed` (ledger), `43 passed` (config), `118 passed` (runner), `42 passed` (emission), `30 passed` (both replay scripts), `88 passed` (formatters), `7 passed` (bias keys), ruff `--no-cache` clean on the eleven files, so all 22 R2 failures turn green. Committed there as `3a62c5c0` with `msg_g2.txt`, and both hooks passed. That commit is unreachable and exists only to produce `g2_expected.diff` (422 lines). Every `EpisodeEmission(` construction site and both ledger fakes are covered by the eleven files. Checks 4 and 5 on the dry tree, through copies of the Appendix A scripts pointed at it (`*_dry.py`): 3769 episodes, `fade_on == ba_flip_promoted, anchor for anchor: True`, `differing anchors: 0 length delta: 0`; the smoke exits 0 and its header ends `fade promoted BREAK_ACCEPT True`; Appendix B returns 255 lines with 0 differences from `dedup_before.txt`. Checks 2 and 3 on the dry tree: `8159 passed, 1 skipped, 26 deselected` (06:34:07Z to 06:38:30Z, exit 0), and ruff `--no-cache src scripts tests` prints `All checks passed!`. So on Muse's return the only open question is whether its diff equals `g2_expected.diff`; checks 2 to 5 are still re-run on the real commit.
- D484 probes at the G2 dispatch: Bash did nothing both times (`probe_g2_4d91e7.txt` and, at 06:39Z, `probe_g2b_8f3a61.txt` never appeared; `wc -l` printed nothing); PowerShell read HEAD as `bdb48d9d`.
- The first R2 run, dispatched 2026-09-14T05:30Z, died at about 05:45Z before editing anything (porcelain empty): cline exit 1, `error: Response stream ended without a finish reason`, after a `hook dispatch failed` line. Its transcript is `cline_r2.log`. Peer c5's GLM leg had died at 05:43Z on `Daily free model limit reached ... Try again in 3h 42m`, so if the retry fails on that message, the leg waits for the reset or the operator picks another implementer.
- R2 returned and is committed (DONE, `bdb48d9d`). It was dispatched about 06:18Z from `e6a529ed`.
- The retry, dispatched 2026-09-14T05:46Z from `0d6354d9`, died at once before editing anything (porcelain empty): `Daily free model limit reached ... Try again in 3h 39m`, so GLM 5.3 Flash is out until about 09:26Z, per account. Transcript `cline_r2b.log`. Cline Muse then refused on a credit balance of $-0.21 (05:58Z), and the operator moved the route to opencode (DECIDED).
- D484 probe at the R2 opencode dispatch: Bash did nothing again (`probe_r2c_5b8e31.txt` never appeared); PowerShell read HEAD as `a469d886`.
- Host hold from peer c5, received about 2026-09-14T05:40Z, released by c5 about 05:58Z (its suite: 8156 passed, 1 skipped, 26 deselected). Full suites are free again.
- D484 probe at the R2 dispatch: Bash still did nothing (`probe_r2_7c1e.txt` never appeared); PowerShell read HEAD as `fc6ceb8f`.
- D484 probe at the R1 dispatch: Bash accepted the command and did nothing (the probe file `probe_r1_q4k9.txt` never appeared, and `git rev-parse HEAD` printed nothing). PowerShell returned `87e7950a79d45dc185368ba965f5a42ea595bb8e`. So this session runs every gate through PowerShell.

**DECIDED**
- D1 to D17 in §Decisions. Not to be re-argued on a resume.
- 2026-09-14, operator ruling on a recommendation of mine (D298, so the texts stay mine): a faded card's Telegram header reads `EPISODE BREAK ACCEPT FADE`, the ledger and narrative marker reads `(LONG, counted for SHORT)`, the fade ships labelled FADE, and the trader manual is left alone until the forward check. Recorded in `tasks/operator-rulings.md` at `eb219191`.
- The market-state check before merge was offered and not asked for, so it is DE-70 and does not gate this plan.
- 2026-09-14, operator ruling: with GLM 5.3 Flash at its daily limit, legs R2 and G2 go to Muse Spark 1.3 at max effort through Cline ("we can use muse spark 1.3 at max effort from cline"). The brief and the checks are unchanged. Recorded in `tasks/operator-rulings.md`.
- 2026-09-14, operator ruling, superseding the one above: Cline refused Muse on credits, and the operator answered "opencode free Muse" here and ruled the same project-wide to peer c5. R2 and G2 run on `opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`, with the fuller Muse brief in §Muse briefs; the plan's legs and checks are unchanged. Register entry "the GLM-limit fallback runs Muse through opencode, not Cline", `f00ed9e3` on main.
- 2026-09-14, operator instruction given to peer 7b at 06:47Z and relayed here by 7b: finish all important work before weekly usage reaches 90%, with nothing left lingering. Per 7b's schedule, this plan is on the FINISH list: landed and pushed by 13:00Z or parked with this block current, and nothing of this session's running or uncommitted at 14:00Z (at once if 87% is announced or the operator says stop). At most one review leg per item, no Fable leg, no council. 7b named `tasks/operator-rulings.md` and `tasks/usage-close-2026-09-14.md` as its records; at 10:07Z neither held it on main, so this line is the record here.
- 2026-09-14, after the 93% park, operator instruction in this session: "yes send out F1". I read its scope as the F1 leg, its checks on return, its commit, and a push of this branch. The landing still waits for c5's deploy, which is my recommendation and stays mine: that is the order the park bullet under NEXT gives. This line is the record, because at 15:08Z `tasks/operator-rulings.md` on main carried another session's uncommitted edits.
- 2026-09-14, after the GLM F1 leg died on Cline's transport, operator instruction in this session, on a recommendation of mine that stays mine: "yes do it, send to muse spark". F1 goes to Muse Spark 1.3 on opencode at `--variant xhigh`.
- 2026-09-14 about 16:05Z, operator ruling in this session, on a recommendation of mine that stays mine (landing after c5's deploy): "we will land it with the next deploy, ensure its committed and pushed(if ready for that)". So the fade lands on main once the suite passes on the merge commit, no second deploy runs today, and it ships with the next deploy from main. No deploy from this session.
- 2026-09-14 about 16:10Z, operator instruction relayed by peer booksmart-terminal-13: weekly usage is at 99%, so mission-critical work only; each session replies "done" to 13 with the commits that must ship; the operator wants ONE redeploy after all sessions finish, and no session deploys on its own; until then nobody restarts or recreates `rithmic-bridge`, `booksmart-es` or `booksmart-nq`, because a live unsubscribe of 3,663 CME option BBO symbols is holding feed traffic down (`tasks/feed-latency-regression-2026-09-14.md`). This plan finished its landing, which was already running, and started nothing new.
- 2026-09-14 about 16:19Z, after the landing, operator confirmation in this session: "yes I want the fade live on the next deploy, unless you recommend differently". I recommended no change (D298, so it stays mine): the gate measured shipped emits at -0.41 T3 with-side at 60 min against -0.00 with the fade; the post hoc risk and the forward check are DE-70, and one product reverts with one template line and a restart once the image carries the field.

**OPEN**
- Whether the fade holds forward, and whether it holds in every `confirmed_regime`: DE-70. Not a blocker for this plan.

## CONTRACT

**FROZEN:** 2026-09-14

Deliverables.

1. D566, legs R1 then G1. `scripts/replay_ledger.py` reads its default per-product thresholds off the templates the session profiles name, through `template_path_by_product()`, and a `--thresholds` override keeps the products it does not name. `scripts/score_ledger_output.py` reads its configs the same way and its hand-typed template map is deleted.
2. D565 (a), in G2. `LedgerConfig` gains `fade_promoted_break_accept: bool = True`, validated as a bool with the two breakers, and `EpisodesTemplate` gains the matching optional field so a template can switch the fade off. No YAML is written.
3. D565 (b), in G2. `BiasLedger.filing_side(event)` is the single definition of the case an episode files against: the opposite case for a PROMOTED BREAK_ACCEPT while the flag is on, the episode's own side otherwise, and an unknown side passes through unchanged so `_case` still refuses it. `observe` prunes, files and queues the changelog entry on that case, and the contribution keeps the episode's own side. The changelog marks a contribution whose side differs from the case as `(LONG, counted for SHORT)`.
4. D565 (c), in G2. The runner marks the case `filing_side` names for the flush; `episodes.ledger_failed` keeps the episode's own side.
5. D565 (d), in G2. `EpisodeEmission` gains a required `confirming_side`, set from the fresh confirmation; the narrative carries the same marker when it differs from the emission's side; the payload gains `confirming_side`; the Telegram header gains ` FADE` when a payload's `confirming_side` is present and differs from its `signal_type`. A payload without the key renders exactly as today.
6. D565 (e), in G2. `replay_ledger.replay` evaluates the case `filing_side` names; the verdict race bets through `bet_side`, and the report header prints the flag. `score_ledger_output` pins the fade off in every regime so each regime keeps the definition it was scored under, and evaluates `filing_side(seen)`. `replay_episode_dedup`'s ARMS_SQL joins a BREAK_ACCEPT confirmation on either side.

Checks that decide done.

1. R1 and R2 are each committed alone, before their green, and fail as named in §Legs: R1 with 3 failures, R2 with 22.
2. The full suite, `PYTHONPATH=src python -m pytest tests -q`, reports no failure on the G2 commit.
3. `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`.
4. Appendix A on the G2 tree prints `differing anchors: 0 length delta: 0`, and its replay smoke exits 0.
5. Appendix B on the G2 tree prints output identical to the pre-change baseline `dedup_before.txt`.
6. Every mutant in §Mutation table is applied, killed by the test named, and reverted, and `git status --porcelain` is empty afterwards.
7. `docs/ba-fade-review.md` holds the review report with every blocker fixed, and review stopped at two rounds.
8. `python scripts/vale_changed.py` is run over the changed prose files and its alerts are dealt with.

Anti-goals.

- No YAML edit, no migration, no deploy, no restart, no `.env` change.
- The WebSocket passthrough keys, the gate row, and the frontend stay unchanged. The formatter changes only by the FADE suffix.
- INVALIDATED and EXPIRED semantics, the weights, the thresholds, the half-life and the scorer REGIMES stay unchanged. No new CLI flag and no `config.py` edit.
- The implementer never commits, never stages, and never edits an assert the leg section does not quote.
- No trader-manual edit.
- No merge while a freeze is announced; freeze messages are re-checked immediately before the merge.

## Premises

Line numbers are against `42ea6729`, the branch point. Read on 2026-09-14 unless the row says otherwise.

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | The replay's default ES threshold is 0.88 | mechanism | `scripts/replay_ledger.py:46` | 2026-09-14 |
| P2 | The live ES template threshold is 0.40; GC 0.36 and NQ 0.32 | mechanism | `config/templates/es-draft.yaml:186`, `gc-default.yaml:152`, `nq-draft.yaml:194` | 2026-09-14 |
| P3 | P1 and P2 disagree only on ES, so the R1 override control passes before G1 | mechanism | P1 and P2 read together | 2026-09-14 |
| P4 | The scorer names its templates by hand | mechanism | `scripts/score_ledger_output.py:54`, `:94-98` | 2026-09-14 |
| P5 | `template_path_by_product()` reads the product-to-template map off the session profiles, uncached | mechanism | `src/booksmart/products/templates.py:410-430` | 2026-09-14 |
| P6 | `observe` files on `event.side`: prune `:336`, case `:337`, contribution side `:342`, changelog queue `:347` and `:356` | mechanism | `src/booksmart/episodes/ledger.py:331-356` | 2026-09-14 |
| P7 | Only a strictly positive contribution confirms, so only a PROMOTED BREAK_ACCEPT can confirm a case other than its own side | mechanism | `ledger.py:473-477`, `:514-527` | 2026-09-14 |
| P8 | EXPIRED files nothing; INVALIDATED files `-base * invalidated_fraction` on its own side | mechanism | `ledger.py:522-527` | 2026-09-14 |
| P9 | `_case` raises `KeyError("unknown ledger side ...")` on a side outside LONG and SHORT | mechanism | `ledger.py:529-537` | 2026-09-14 |
| P10 | `_prune` scans only the side it is given | mechanism | `ledger.py:539-558` | 2026-09-14 |
| P11 | The changelog's pending list is read per side and each term is rendered by `_describe` | mechanism | `ledger.py:380-381`, `:486-491` | 2026-09-14 |
| P12 | The two breakers are refused unless a bool, in one loop | mechanism | `ledger.py:134-143` | 2026-09-14 |
| P13 | `load_episodes_config` builds `LedgerConfig` over every dataclass field, so a new field needs no `config.py` edit | mechanism | `src/booksmart/config.py:714-721` | 2026-09-14 |
| P14 | `load_template` rejects an unknown key inside a section, and `EpisodesTemplate` has no fade field today | mechanism | `templates.py:366-371`, `:243-256` | 2026-09-14 |
| P15 | The runner marks `event.side` pending after a contained `observe` | mechanism | `src/booksmart/episodes/runner.py:711-723` | 2026-09-14 |
| P16 | The live ledger is built from the template config at startup, so the default-on fade is live on the first deploy that carries it | mechanism | `src/booksmart/main.py:2604-2606` | 2026-09-14 |
| P17 | `EpisodeEmission` is constructed in `build` and in two tests only | measured | Grep `EpisodeEmission\(` over `src`, `scripts`, `tests`: `episode_emission.py:181`, `tests/signals/test_episode_emission.py:956`, `tests/websocket/test_signal_bias_keys.py:32` | 2026-09-14 |
| P18 | The payload and the narrative are built in `to_signal` and `reasoning` | mechanism | `src/booksmart/signals/episode_emission.py:72-111` | 2026-09-14 |
| P19 | `confirming_side` does not reach the WebSocket, because the passthrough is an allowlist that does not name it | mechanism | `src/booksmart/websocket/serializers.py:386-399` | 2026-09-14 |
| P20 | The dashboard card shows `bias_reasoning`, so the narrative marker reaches it with no frontend change | mechanism | `frontend/src/features/intel/signalCard.ts:58` | 2026-09-14 |
| P21 | The episode header's pattern name comes from `episode_type` | mechanism | `src/booksmart/telegram/formatters.py:555-559` | 2026-09-14 |
| P22 | The replay touches `event.side` and the verdict race flips only INVALIDATED | mechanism | `scripts/replay_ledger.py:186-189`, `:352-364` | 2026-09-14 |
| P23 | The scorer touches `seen.side` | mechanism | `scripts/score_ledger_output.py:126` | 2026-09-14 |
| P24 | ARMS_SQL joins the confirming episode on `p.side = g.side` twice | mechanism | `scripts/replay_episode_dedup.py:61`, `:68` | 2026-09-14 |
| P25 | Tests driving a PROMOTED BREAK_ACCEPT through a real ledger and asserting its own side: `test_ledger.py:290`, `:674`; `test_episode_runner.py:3134`, `:3191`; the replay fixture | measured | Grep `BREAK_ACCEPT` over `tests`, each hit read: 42 hits in 14 files; the rest are detector, research, dedup-arm, INVALIDATED, or constructor uses | 2026-09-14 |
| P26 | The fade flag on the prototype replays `ba_flip_promoted` anchor for anchor over the stored rows: 0 differing, delta 0; over 3,662 anchors the fade meets conviction 779 times and emits 514 times, where shipped does so 754 and 496 times | measured | Appendix A on the G2 prototype | 2026-09-13 |
| P27 | The absolute counts in P26 move once the market reopens, so only the zero delta is a check | observed | market open since 2026-09-13 22:00Z | 2026-09-14 |
| P28 | Every leg test file runs under 7 s wall, inside Cline's 30 s command cap | measured | file-scoped pytest per file, slowest 6.4 s | 2026-09-14 |
| P29 | The suite baseline is 8107 passed, 1 skipped, 26 deselected | measured | `suite_step0_1f569b2f.txt` in the session scratchpad, run at `1f569b2f` | 2026-09-13 |
| P30 | `EpisodeArmed`, `_ArmedSpy`, `_arming_runner`, `_episode_at`, `_ts`, `capture_logs` are available to new runner tests | mechanism | `tests/episodes/test_episode_runner.py:2852-2871`, `:2980-3000`, `:3142-3171` | 2026-09-14 |
| P31 | Both runner spies lack `filing_side`, and an AttributeError inside `_feed_ledger`'s try would be logged as `ledger_failed` and drop the side | mechanism | `test_episode_runner.py:2316-2357`, `runner.py:711-720` | 2026-09-14 |

## Decisions

| # | Decision | Why |
|---|---|---|
| D1 | `filing_side` on `BiasLedger` is the single definition, used by `observe`, the runner, and both scripts | Four readers of one rule drift unless they call one function |
| D2 | The contribution keeps the episode's own side | The marker and the payload need the side that actually printed on the tape; the case already says which side it counts for |
| D3 | An unknown side passes through `filing_side` unchanged | `_case` owns that refusal (P9); a ternary would silently file BUY as LONG |
| D4 | The flag defaults on, is bool-validated, and has a template field for revert only; no YAML ships | A template key ahead of its image crash-loops (P14); the field lets a revert be a YAML edit after this image is live |
| D5 | Marker `(LONG, counted for SHORT)` | Operator ruling 2026-09-14 on my recommendation |
| D6 | The runner marks `filing_side`; `ledger_failed` keeps `event.side` | The flush must evaluate the case that moved; the failure line reports the episode as the detector sent it |
| D7 | `confirming_side` is a required field | P17 shows two constructors outside `build`; a default would hide a missing value |
| D8 | The payload gains `confirming_side`; the WebSocket passthrough is not widened | The formatter needs it (D16); the dashboard reads the narrative (P20), and widening the wire is not asked for |
| D9 | The scorer pins the fade off and evaluates `filing_side(seen)` | Each regime keeps the definition it was scored under, and `ba_flip_promoted` then stands for the live fade (P26) |
| D10 | `replay_ledger` uses `filing_side`, a tested `bet_side`, and prints the flag in its header | The race must bet the side the ledger files for, and a report must say which definition produced it |
| D11 | ARMS_SQL joins a BREAK_ACCEPT confirmation on either side | After the deploy a faded arm's `g.side` is opposite the episode row's side |
| D12 | D566 reads through `template_path_by_product()`; the scorer's half-life print stays | The profiles are the only mapping (P5) |
| D13 | The five test swaps from BREAK_ACCEPT to FLOW_ABSORPTION are assert edits for a behaviour change and go in R2 | Those tests pin type-agnostic ledger behaviour and pass before and after with the swap |
| D14 | Order R1, G1, R2, G2; spy and constructor edits go in G2 | They are arrange edits that only the green change makes necessary |
| D15 | One `opus-reviewer` leg at max at close; review stops at two rounds | The change reaches the live emission path |
| D16 | Telegram header gains ` FADE` when `confirming_side` is present and differs from `signal_type`; old payloads unchanged; dashboard untouched | Operator ruling 2026-09-14 on my recommendation |
| D17 | c5's progress-file ruling is not adopted for these one-step legs; this plan's NEXT logs each dispatch | Each leg is one Cline run with one file-scoped check |

## Legs

Every leg runs from the worktree root, `C:\Users\Tatenda Bwerinofa\Projects\booksmart-ba-fade`, with `PYTHONPATH=src`. The implementer edits only the files its leg names, never commits or stages, and runs only the leg's verification commands, each of which finishes inside 30 s (P28).

### Leg R1: pin the replay thresholds to the templates (tests only)

**File 1: `tests/scripts/test_replay_ledger.py`.**

Replace the three `booksmart` import lines (24-26) with exactly:

```python
from booksmart.config import load_episodes_config
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import BiasLedger, LedgerConfig
from booksmart.products.registry import get_product
from booksmart.products.templates import load_product_template
from booksmart.research.episode_outcomes import Bar
```

Append at the end of the file, after `test_run_level_collapses_each_cluster_to_its_majority`, with two blank lines before each function:

```python
def _template_threshold(product):
    template = load_product_template(get_product(product))
    return load_episodes_config(template).conviction_threshold


def test_the_default_thresholds_are_the_templates():
    got = R._parse_thresholds(None)
    assert got == {p: _template_threshold(p) for p in ("GC", "ES", "NQ")}


def test_the_thresholds_are_read_off_whatever_the_profiles_name(tmp_path, monkeypatch):
    template = tmp_path / "probe.yaml"
    template.write_text("episodes:\n  conviction_threshold: 0.77\n", encoding="utf-8")
    monkeypatch.setattr(R, "template_path_by_product", lambda: {"GC": template})
    got = R._parse_thresholds(None)
    assert got == {"GC": 0.77}


def test_a_threshold_override_keeps_the_products_it_does_not_name():
    got = R._parse_thresholds("es=0.5")
    assert got == {**{p: _template_threshold(p) for p in ("GC", "ES", "NQ")}, "ES": 0.5}
```

**File 2: `tests/scripts/test_score_ledger_output.py`, new.** Exactly:

```python
"""The ledger-output scorer's own tests.

Loaded by path and registered in ``sys.modules`` before exec, following
``test_replay_ledger.py`` next door.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "score_ledger_output.py"
_spec = importlib.util.spec_from_file_location("score_ledger_output", _SCRIPT)
assert _spec and _spec.loader
S = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = S
_spec.loader.exec_module(S)


def test_the_configs_come_from_the_profiles_templates(tmp_path, monkeypatch):
    template = tmp_path / "probe.yaml"
    template.write_text("episodes:\n  conviction_threshold: 0.77\n", encoding="utf-8")
    monkeypatch.setattr(S, "template_path_by_product", lambda: {"GC": template})
    configs = S.shipped_configs()
    assert list(configs) == ["GC"]
    assert configs["GC"].conviction_threshold == 0.77
```

**Verification (the implementer runs these):**

- `python -m pytest tests/scripts/test_replay_ledger.py tests/scripts/test_score_ledger_output.py -q`
- `python -m ruff check --no-cache tests/scripts/test_replay_ledger.py tests/scripts/test_score_ledger_output.py`

**Expected red:** `3 failed, 20 passed` (19 existing items, measured with `--collect-only` at `42ea6729`, plus four new).

| Test | Must fail with |
|---|---|
| `test_the_default_thresholds_are_the_templates` | an assert showing `'ES': 0.88` against `'ES': 0.4` |
| `test_the_thresholds_are_read_off_whatever_the_profiles_name` | `AttributeError` naming `template_path_by_product` |
| `test_the_configs_come_from_the_profiles_templates` | `AttributeError` naming `template_path_by_product` |

`test_a_threshold_override_keeps_the_products_it_does_not_name` passes (P3). Commit subject: `test(scripts): pin the replay thresholds to the templates`.

### Leg G1: read replay thresholds off the templates

**File 1: `scripts/replay_ledger.py`.**

1. Insert `from booksmart.config import load_episodes_config  # noqa: E402` as the line before `from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict  # noqa: E402`.
2. Insert `from booksmart.products.templates import load_template, template_path_by_product  # noqa: E402` between the `booksmart.killzones.scheduler` import and the `booksmart.research.episode_outcomes` import.
3. Delete the three comment lines starting `# The live per-product thresholds as measured on 2026-08-31 (D465).`, the line `SHIPPED_THRESHOLDS = {"GC": 0.36, "ES": 0.88, "NQ": 0.32}`, and the one blank line after it, so `PSQL` is followed by one blank line and then `EPISODES_SQL`. Keep two blank lines between the `PSQL` list and `EPISODES_SQL` as ruff wants.
4. Replace the whole `_parse_thresholds` function with:

```python
def _parse_thresholds(raw: str | None) -> dict[str, float]:
    out = {
        product: load_episodes_config(load_template(path)).conviction_threshold
        for product, path in template_path_by_product().items()
    }
    if not raw:
        return out
    for pair in raw.split(","):
        product, _, value = pair.partition("=")
        out[product.strip().upper()] = float(value)
    return out
```

**File 2: `scripts/score_ledger_output.py`.**

1. `from booksmart.products.templates import load_template  # noqa: E402` becomes `from booksmart.products.templates import load_template, template_path_by_product  # noqa: E402`.
2. Delete the line `TEMPLATES = {"GC": "gc-default.yaml", "ES": "es-draft.yaml", "NQ": "nq-draft.yaml"}` and the blank line after it.
3. Replace `shipped_configs` with:

```python
def shipped_configs() -> dict[str, LedgerConfig]:
    return {
        product: load_episodes_config(load_template(path))
        for product, path in template_path_by_product().items()
    }
```

**Verification:** the two pytest and ruff commands from R1 on the same two test files, plus `python -m ruff check --no-cache scripts/replay_ledger.py scripts/score_ledger_output.py`. **Expected:** `23 passed`, and ruff clean. Commit subject: `fix(scripts): read replay thresholds off the templates`.

### Leg R2: pin the promoted break-accept fade (tests only)

**File 1: `tests/episodes/test_ledger.py`.**

Swaps, each `"BREAK_ACCEPT"` to `"FLOW_ABSORPTION"`:

- In `test_a_reported_contribution_is_not_listed_twice`: `ledger.observe(_event(episode_type="BREAK_ACCEPT"))` and `assert line.count("BREAK_ACCEPT") == 1`.
- In `test_the_confirmation_named_is_the_freshest_one`: `ledger.observe(_event(episode_type="BREAK_ACCEPT", resolved_at=later))`, `assert decision.fresh_confirmation.episode_type == "BREAK_ACCEPT"` and `assert decision.reason.endswith("confirmed by BREAK_ACCEPT")`.

Append at the end of the file:

```python
# --- D565: a PROMOTED BREAK_ACCEPT files against the opposite case ---


@pytest.mark.parametrize(("side", "opposite"), [("LONG", "SHORT"), ("SHORT", "LONG")])
def test_a_promoted_break_accept_files_against_the_opposite_case(side, opposite):
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event(side, episode_type="BREAK_ACCEPT"))
    assert ledger.score(opposite, T0) == pytest.approx(0.10)
    assert ledger.score(side, T0) == 0.0


def test_the_fade_prunes_the_case_it_files_into():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("SHORT"))
    late = T0 + 5 * HALF_LIFE
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT", resolved_at=late))
    assert ledger.score("SHORT", late) == pytest.approx(0.10)


def test_a_fade_does_not_coerce_an_unknown_side_into_a_case():
    ledger = BiasLedger("GCZ6")
    with pytest.raises(KeyError, match="unknown ledger side"):
        ledger.observe(_event("BUY", episode_type="BREAK_ACCEPT"))


def test_the_changelog_marks_a_faded_contribution():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT"))
    line = ledger.changelog("SHORT", T0)
    assert line is not None
    assert "BREAK_ACCEPT PROMOTED (LONG, counted for SHORT) at 3400 (+0.10)" in line


def test_a_faded_contribution_stays_off_its_own_sides_changelog():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("LONG"))
    ledger.changelog("LONG", T0)
    later = T0 + HALF_LIFE
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT", resolved_at=later))
    line = ledger.changelog("LONG", later)
    assert line is not None
    assert "BREAK_ACCEPT" not in line


def test_a_faded_break_accept_confirms_the_case_it_files_into():
    ledger = BiasLedger("GCZ6")
    _stack(ledger, 6, side="SHORT")
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT", resolved_at=later))
    decision = ledger.emission_check("SHORT", later, enabled=True)
    assert decision.emit
    assert decision.fresh_confirmation.episode_type == "BREAK_ACCEPT"
    assert decision.fresh_confirmation.side == "LONG"


def test_the_fade_switched_off_files_on_the_episodes_own_side():
    ledger = BiasLedger("GCZ6", LedgerConfig(fade_promoted_break_accept=False))
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT"))
    assert ledger.score("LONG", T0) == pytest.approx(0.10)
    assert ledger.score("SHORT", T0) == 0.0


@pytest.mark.parametrize(
    "episode_type",
    [
        "FLOW_ABSORPTION",
        "LOADING_AGGRESSIVE",
        "LOADING_PASSIVE",
        "LEVEL_RESOLUTION",
        "STOP_RUN_RECLAIM",
    ],
)
def test_no_other_promoted_episode_is_faded(episode_type):
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("LONG", episode_type=episode_type))
    assert ledger.score("LONG", T0) == pytest.approx(ledger.config.weight_for(episode_type))
    assert ledger.score("SHORT", T0) == 0.0


def test_an_invalidated_break_accept_still_counts_against_its_own_case():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event("LONG"))
    invalidated = _event(
        "LONG", episode_type="BREAK_ACCEPT", verdict=EpisodeVerdict.INVALIDATED
    )
    ledger.observe(invalidated)
    assert ledger.score("LONG", T0) == pytest.approx(0.05)
    assert ledger.score("SHORT", T0) == 0.0
```

**File 2: `tests/episodes/test_ledger_config.py`.**

1. The one line `@pytest.mark.parametrize("field", ["emission_enabled", "log_enabled"])` becomes exactly these three lines:

```python
@pytest.mark.parametrize(
    "field", ["emission_enabled", "log_enabled", "fade_promoted_break_accept"]
)
```
2. Rename `test_a_breaker_value_that_is_not_a_bool_is_refused` to `test_a_flag_value_that_is_not_a_bool_is_refused`, and its first docstring line `The YAML foot-gun, and it is specific to these two fields being bools.` becomes `The YAML foot-gun, and it is specific to these fields being bools.` The body is unchanged.
3. Insert directly after that test:

```python
def test_the_fade_defaults_on():
    assert load_episodes_config(None).fade_promoted_break_accept is True


def test_the_template_can_turn_the_fade_off(tmp_path):
    path = tmp_path / "fade-off.yaml"
    path.write_text(
        "episodes:\n  fade_promoted_break_accept: false\n  conviction_threshold: 0.75\n",
        encoding="utf-8",
    )
    config = load_episodes_config(load_template(path))
    assert config.fade_promoted_break_accept is False
    assert config.conviction_threshold == 0.75
```

**File 3: `tests/episodes/test_episode_runner.py`.**

Swaps, each `"BREAK_ACCEPT"` to `"FLOW_ABSORPTION"`:

- In `test_the_cycle_is_evaluated_at_its_newest_resolution`: `_episode_at("BREAK_ACCEPT", EpisodeVerdict.PROMOTED, late),`.
- In `test_both_sides_moved_in_one_cycle_are_both_evaluated`: `_episode_at("BREAK_ACCEPT", EpisodeVerdict.PROMOTED, at, side="SHORT"),`.

Do NOT change `_episode_at("BREAK_ACCEPT", EpisodeVerdict.INVALIDATED, ...)` anywhere.

Insert directly after `test_both_sides_moved_in_one_cycle_are_both_evaluated`:

```python
async def test_a_promoted_break_accept_is_evaluated_on_the_case_it_fades():
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, _ = _arming_runner(threshold=0.04, enabled=True)
    runner.subscribe(bus)
    at = _ts("2026-08-27T10:00:30+00:00")

    with capture_logs() as logs:
        runner._record([_episode_at("BREAK_ACCEPT", EpisodeVerdict.PROMOTED, at)])
        await asyncio.sleep(0)

    checks = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert [c["side"] for c in checks] == ["SHORT"]
    (armed,) = spy.seen
    assert armed.decision.side == "SHORT"
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []


async def test_an_expired_break_accept_is_evaluated_on_its_own_side():
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, _ = _arming_runner(threshold=0.04, enabled=True)
    runner.subscribe(bus)
    at = _ts("2026-08-27T10:00:30+00:00")

    with capture_logs() as logs:
        runner._record([_episode_at("BREAK_ACCEPT", EpisodeVerdict.EXPIRED, at)])
        await asyncio.sleep(0)

    checks = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert [c["side"] for c in checks] == ["LONG"]
    assert spy.seen == []
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []
```

**File 4: `tests/signals/test_episode_emission.py`.** Append at the end of the file:

```python
def _faded_emission():
    ledger = BiasLedger("GCZ6")
    for _ in range(6):
        ledger.observe(_event("SHORT", resolved_at=T0))
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT", resolved_at=later))
    decision = ledger.emission_check("SHORT", later, enabled=True)
    return EpisodeEmitter("GCZ6").build(decision)


def test_a_faded_confirmation_is_named_in_the_narrative():
    emission = _faded_emission()
    assert emission.side == "SHORT"
    assert emission.confirming_side == "LONG"
    assert "(LONG, counted for SHORT)" in emission.reasoning


def test_the_payload_names_the_side_that_confirmed():
    payload = _faded_emission().to_signal()
    assert payload["signal_type"] == "SHORT"
    assert payload["confirming_side"] == "LONG"
```

**File 5: `tests/scripts/test_replay_ledger.py`.**

1. In `_drive_by_hand`, the two lines `if event.side not in sides:` and `sides.append(event.side)` become:

```python
            side = ledger.filing_side(event)
            if side not in sides:
                sides.append(side)
```

2. In `test_replay_conviction_matches_hand_computed_decay`, the five assertions become exactly:

```python
    assert got[(GC, "LONG", T0)] == pytest.approx(0.08)
    assert got[(GC, "SHORT", T0)] == pytest.approx(0.15)
    assert got[(NQ, "LONG", T0 + timedelta(seconds=300))] == pytest.approx(0.10)
    assert got[(GC, "LONG", T0 + HALF)] == pytest.approx(
        0.08 * 0.5**0.5 - 0.05, abs=1e-12
    )
    assert got[(GC, "LONG", T0 + FULL)] == pytest.approx(
        0.08 * 0.5 - 0.05 * 0.5**0.5, abs=1e-12
    )
```

3. Append at the end of the file:

```python
@pytest.mark.parametrize(
    ("episode_type", "verdict", "fade", "expected"),
    [
        ("BREAK_ACCEPT", EpisodeVerdict.PROMOTED, True, "SHORT"),
        ("BREAK_ACCEPT", EpisodeVerdict.INVALIDATED, True, "SHORT"),
        ("FLOW_ABSORPTION", EpisodeVerdict.PROMOTED, True, "LONG"),
        ("BREAK_ACCEPT", EpisodeVerdict.EXPIRED, True, "LONG"),
        ("BREAK_ACCEPT", EpisodeVerdict.PROMOTED, False, "LONG"),
    ],
)
def test_the_race_bets_the_side_the_ledger_files_for(episode_type, verdict, fade, expected):
    ledger = BiasLedger(GC, LedgerConfig(fade_promoted_break_accept=fade))
    assert R.bet_side(ledger, _event(episode_type, "LONG", verdict, T0)) == expected
```

**File 6: `tests/scripts/test_score_ledger_output.py`.** Replace the whole file with:

```python
"""The ledger-output scorer's own tests.

Loaded by path and registered in ``sys.modules`` before exec, following
``test_replay_ledger.py`` next door.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import LedgerConfig

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "score_ledger_output.py"
_spec = importlib.util.spec_from_file_location("score_ledger_output", _SCRIPT)
assert _spec and _spec.loader
S = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = S
_spec.loader.exec_module(S)

GC = "GCZ6"
T0 = datetime(2026, 9, 1, 12, 0, tzinfo=timezone.utc)


def _event(episode_type, side, verdict, at, instrument=GC):
    return EpisodeEvent(
        episode_type=episode_type,
        instrument=instrument,
        side=side,
        level_price=3400.0,
        verdict=verdict,
        opened_at=at - timedelta(minutes=5),
        resolved_at=at,
        session_bucket="RTH",
        instant_regime="BALANCED",
        confirmed_regime="BALANCED",
    )


def test_the_configs_come_from_the_profiles_templates(tmp_path, monkeypatch):
    template = tmp_path / "probe.yaml"
    template.write_text("episodes:\n  conviction_threshold: 0.77\n", encoding="utf-8")
    monkeypatch.setattr(S, "template_path_by_product", lambda: {"GC": template})
    configs = S.shipped_configs()
    assert list(configs) == ["GC"]
    assert configs["GC"].conviction_threshold == 0.77


def test_the_shipped_regime_files_a_promoted_break_accept_on_its_own_side():
    events = [_event("BREAK_ACCEPT", "LONG", EpisodeVerdict.PROMOTED, T0)]
    configs = S.shipped_configs()
    (anchor,) = S.replay_regime(events, lambda event: event, configs)
    assert anchor.side == "LONG"
    assert anchor.conviction == pytest.approx(configs["GC"].weight_for("BREAK_ACCEPT"))


def test_the_fade_flag_replays_what_the_flip_transform_scored():
    events = [
        _event("STOP_RUN_RECLAIM", "SHORT", EpisodeVerdict.PROMOTED, T0),
        _event("BREAK_ACCEPT", "LONG", EpisodeVerdict.PROMOTED, T0 + timedelta(seconds=60)),
        _event("BREAK_ACCEPT", "SHORT", EpisodeVerdict.INVALIDATED, T0 + timedelta(seconds=120)),
        _event("BREAK_ACCEPT", "LONG", EpisodeVerdict.EXPIRED, T0 + timedelta(seconds=180)),
    ]
    faded = {"GC": LedgerConfig(conviction_threshold=0.05, fade_promoted_break_accept=True)}
    flipped = {"GC": LedgerConfig(conviction_threshold=0.05, fade_promoted_break_accept=False)}
    got = S.replay_regime(events, lambda event: event, faded)
    flipped_got = S.replay_regime(events, S._flip_promoted_break_accept, flipped)
    assert [a.side for a in got] == ["SHORT", "SHORT", "SHORT", "LONG"]
    assert got == flipped_got
```

**File 7: `tests/test_telegram_formatters.py`.** Insert directly after `test_format_signal_episode_emission_header_survives_a_missing_type`:

```python
def test_format_signal_episode_emission_header_names_a_faded_confirmation():
    faded = {
        **_episode_signal(),
        "signal_type": "SHORT",
        "episode_type": "BREAK_ACCEPT",
        "confirming_side": "LONG",
    }
    text = _message_text(format_signal(faded))
    assert "<b>EPISODE BREAK ACCEPT FADE EP250826NY1 - SHORT GCZ6</b>" in text


def test_format_signal_episode_emission_header_has_no_fade_on_its_own_side():
    same = {**_episode_signal(), "confirming_side": "LONG"}
    text = _message_text(format_signal(same))
    assert "<b>EPISODE STOP RUN RECLAIM EP250826NY1 - LONG GCZ6</b>" in text
```

**Verification (the implementer runs each file separately):**

- `python -m pytest tests/episodes/test_ledger.py -q`
- `python -m pytest tests/episodes/test_ledger_config.py -q`
- `python -m pytest tests/episodes/test_episode_runner.py -q`
- `python -m pytest tests/signals/test_episode_emission.py -q`
- `python -m pytest tests/scripts/test_replay_ledger.py tests/scripts/test_score_ledger_output.py -q`
- `python -m pytest tests/test_telegram_formatters.py -q`
- `python -m ruff check --no-cache` over the seven files.

**Expected red: 22 failures, and nothing else fails.**

| File | Failing test | Must fail with |
|---|---|---|
| test_ledger | `test_a_promoted_break_accept_files_against_the_opposite_case[LONG-SHORT]`, `[SHORT-LONG]` | assert on the opposite score, 0.0 against 0.10 |
| test_ledger | `test_the_fade_prunes_the_case_it_files_into` | assert, about 0.0031 against 0.10 |
| test_ledger | `test_the_changelog_marks_a_faded_contribution` | `line is not None` fails |
| test_ledger | `test_a_faded_contribution_stays_off_its_own_sides_changelog` | `BREAK_ACCEPT` found in the long line |
| test_ledger | `test_a_faded_break_accept_confirms_the_case_it_files_into` | `decision.emit` is False |
| test_ledger | `test_the_fade_switched_off_files_on_the_episodes_own_side` | `TypeError` on the unknown keyword |
| test_ledger_config | `test_a_flag_value_that_is_not_a_bool_is_refused[fade_promoted_break_accept]` | `TypeError` instead of `ValueError` |
| test_ledger_config | `test_the_fade_defaults_on` | `AttributeError` |
| test_ledger_config | `test_the_template_can_turn_the_fade_off` | `TemplateError` on the unknown key |
| runner | `test_a_promoted_break_accept_is_evaluated_on_the_case_it_fades` | checks `['LONG']` against `['SHORT']` |
| emission | `test_a_faded_confirmation_is_named_in_the_narrative`, `test_the_payload_names_the_side_that_confirmed` | `ValueError: emission_check did not arm` from `build` |
| test_replay_ledger | `test_replay_agrees_with_a_hand_driven_ledger` | `AttributeError` naming `filing_side` |
| test_replay_ledger | `test_replay_conviction_matches_hand_computed_decay` | assert, 0.18 against 0.08 |
| test_replay_ledger | `test_the_race_bets_the_side_the_ledger_files_for`, all 5 | `TypeError` on the unknown keyword |
| test_score_ledger_output | `test_the_fade_flag_replays_what_the_flip_transform_scored` | `TypeError` on the unknown keyword |
| test_telegram_formatters | `test_format_signal_episode_emission_header_names_a_faded_confirmation` | header without FADE |

Guards that pass at R2: `test_a_fade_does_not_coerce_an_unknown_side_into_a_case`, `test_no_other_promoted_episode_is_faded` (5), `test_an_invalidated_break_accept_still_counts_against_its_own_case`, `test_an_expired_break_accept_is_evaluated_on_its_own_side`, `test_the_shipped_regime_files_a_promoted_break_accept_on_its_own_side`, `test_format_signal_episode_emission_header_has_no_fade_on_its_own_side`, and every swap. Commit subject: `test(episodes): pin the promoted break-accept fade`.

### Leg G2: fade a promoted break-accept in the ledger

**File 1: `src/booksmart/episodes/ledger.py`.**

1. After the line `    log_enabled: bool = True` in `LedgerConfig`, insert a blank line, then:

```python
    # A PROMOTED BREAK_ACCEPT files against the opposite case (D565).
    fade_promoted_break_accept: bool = True
```

2. In `__post_init__`, `for field_name in ("emission_enabled", "log_enabled"):` becomes `for field_name in ("emission_enabled", "log_enabled", "fade_promoted_break_accept"):`, and the message line `f"the breaker reads as thrown and is not; these are the "` becomes `f"a flag written as off is read as on; these are the "`.
3. Append to the `EvidenceContribution` docstring, as a new paragraph before its closing quotes:

```text
    `side` is the episode's own, which is not always the case holding it: a
    PROMOTED BREAK_ACCEPT files against the opposite case (D565).
```

4. Insert directly before `def observe`:

```python
    def filing_side(self, event: EpisodeEvent) -> str:
        """The case ``observe`` files this episode against."""
        if (
            self.config.fade_promoted_break_accept
            and event.episode_type == "BREAK_ACCEPT"
            and event.verdict is EpisodeVerdict.PROMOTED
        ):
            return {"LONG": "SHORT", "SHORT": "LONG"}.get(event.side, event.side)
        return event.side

```

5. In `observe`: the docstring becomes `"""File a resolved episode's evidence against the case ``filing_side`` names."""`; insert `side = self.filing_side(event)` on the line after `return`; then `self._prune(event.side, event.resolved_at)` becomes `self._prune(side, event.resolved_at)`, `case = self._case(event.side)` becomes `case = self._case(side)`, `pending = self._unreported[event.side]` becomes `pending = self._unreported[side]`, and `self._unreported[event.side] = [c for c in pending if id(c) in held]` becomes `self._unreported[side] = [c for c in pending if id(c) in held]`. KEEP `side=event.side,` inside the `EvidenceContribution(...)` call.
6. In `changelog`, `terms = [self._describe(c) for c in pending]` becomes `terms = [self._describe(c, side) for c in pending]`.
7. Replace `_describe` with:

```python
    @staticmethod
    def _describe(contribution: EvidenceContribution, side: str) -> str:
        faded = ""
        if contribution.side != side:
            faded = f" ({contribution.side}, counted for {side})"
        return (
            f"{contribution.episode_type} {contribution.verdict.value}{faded} "
            f"at {contribution.level_price:g} ({contribution.weight:+.2f})"
        )
```

**File 2: `src/booksmart/episodes/runner.py`, `_feed_ledger`.**

1. The docstring's last two lines `The stamp kept per side is the NEWEST resolution seen in the cycle,` and `which is the instant the case is being asked about.` become `The side marked is the case ``filing_side`` names (D565), stamped with` and `the NEWEST resolution seen in the cycle, the instant it is asked about.`
2. Inside the `try`, after `self.ledger.observe(event)`, add `side = self.ledger.filing_side(event)`.
3. `seen = self._ledger_pending.get(event.side)` becomes `seen = self._ledger_pending.get(side)`, and `self._ledger_pending[event.side] = event.resolved_at` becomes `self._ledger_pending[side] = event.resolved_at`. The `logger.exception` call keeps `side=event.side`.

**File 3: `src/booksmart/signals/episode_emission.py`.**

1. In `EpisodeEmission`, add `confirming_side: str` on the line after `confirming_verdict: str`.
2. In `reasoning`, before `lines.append(`, insert:

```python
        faded = ""
        if self.confirming_side != self.side:
            faded = f" ({self.confirming_side}, counted for {self.side})"
```

   and `f"Confirmed by {self.confirming_type} {self.confirming_verdict} "` becomes `f"Confirmed by {self.confirming_type} {self.confirming_verdict}{faded} "`.
3. In `to_signal`, add `"confirming_side": self.confirming_side,` on the line after `"confirming_at": self.confirming_at.isoformat(),`.
4. In `build`, add `confirming_side=fresh.side,` on the line after `confirming_verdict=fresh.verdict.value,`.

**File 4: `src/booksmart/products/templates.py`, `EpisodesTemplate`.**

1. Replace the docstring paragraph starting `Schema-only on arrival:` and ending `rebuild (D386's precedent).` with:

```text
    Every shipped template carries an ``episodes:`` block now, so the hazard is
    per KEY: ``_section`` rejects an unknown key and ``config/`` is a live bind
    mount, so a key written ahead of the image that declares its field
    crash-loops every process started afterwards. Code ships first; the YAML
    follows the rebuild (D386's precedent).
```

2. After `log_enabled: bool | None = None`, add `fade_promoted_break_accept: bool | None = None`.

**File 5: `src/booksmart/telegram/formatters.py`, `format_signal`.** After the line `pattern = str(signal.get("episode_type") or "").replace("_", " ").strip()`, insert:

```python
        if signal.get("confirming_side") not in (None, signal_type):
            # A confirmation from the other side is a faded break (D565).
            pattern = f"{pattern} FADE".strip()
```

**File 6: `scripts/replay_ledger.py`.**

1. In the `replay` docstring, the paragraph `A side is evaluated whenever an episode of that side resolves, EXPIRED included: ``observe`` files nothing for one, but the runner marks the side pending regardless, so the evaluation happens either way.` becomes, wrapped at the same width, `The side evaluated is the one ``filing_side`` names, whenever an episode resolves, EXPIRED included: ``observe`` files nothing for one, but the runner marks that side pending regardless, so the evaluation happens either way.`
2. In `replay`, the loop body becomes:

```python
        for event in group:
            ledger.observe(event)
            side = ledger.filing_side(event)
            if side not in touched:
                touched.append(side)
```

3. Insert directly before `def _report_verdict_races`:

```python
def bet_side(ledger: BiasLedger, event: EpisodeEvent) -> str:
    """The side the ledger's contribution for this episode argues for."""
    side = ledger.filing_side(event)
    if event.verdict is EpisodeVerdict.INVALIDATED:
        return {"LONG": "SHORT", "SHORT": "LONG"}[side]
    return side

```

4. In `_report_verdict_races`: add the parameter `config: LedgerConfig,` after `bars: dict[str, list[Bar]],`; after the line printing `INVALIDATED is raced on the OPPOSITE side, which is what the ledger bets` add

```python
    if config.fade_promoted_break_accept:
        print("PROMOTED BREAK_ACCEPT is raced on the OPPOSITE side too, where it files")
    ledger = BiasLedger("verdict-races", config)
```

   delete the line `other = {"LONG": "SHORT", "SHORT": "LONG"}`, and replace the two-line `side = (other[event.side] ... else event.side)` assignment with `side = bet_side(ledger, event)`.
5. In `main`, the header print's last line `f"invalidated fraction {config.invalidated_fraction}")` becomes `f"invalidated fraction {config.invalidated_fraction}, "` followed by a new line `f"fade promoted BREAK_ACCEPT {config.fade_promoted_break_accept}")`, and `_report_verdict_races(events, bars, args.horizon_min, args.gap_min)` becomes `_report_verdict_races(events, bars, config, args.horizon_min, args.gap_min)`.

**File 7: `scripts/score_ledger_output.py`.**

1. Replace `shipped_configs` with:

```python
def shipped_configs() -> dict[str, LedgerConfig]:
    # Fade off: each regime keeps the definition it was scored under, and
    # ba_flip_promoted stands for the live fade (D565).
    return {
        product: replace(
            load_episodes_config(load_template(path)), fade_promoted_break_accept=False
        )
        for product, path in template_path_by_product().items()
    }
```

2. In `replay_regime`, `side = event.side if seen is None else seen.side` becomes `side = event.side if seen is None else ledger.filing_side(seen)`.
3. In `main`, after the line printing `emit = conviction met AND a fresh unspent confirmation; the session cap is downstream`, add `print("the D565 fade is off in every regime; ba_flip_promoted reproduces it")`.

**File 8: `scripts/replay_episode_dedup.py`.** Above `ARMS_SQL`, after the comment line `# PROMOTED only: ...`, add `# A faded BREAK_ACCEPT confirms the opposite case (D565), so its side is not joined.`. In ARMS_SQL, both lines `AND p.side = g.side` become `AND (p.side = g.side OR p.episode_type = 'BREAK_ACCEPT')`, keeping their indentation.

**File 9, arrange only: `tests/episodes/test_episode_runner.py`.** In both `_SpyLedger` and `_OrderSpyLedger`, between `observe` and `changelog`, add:

```python
    def filing_side(self, event: object) -> str:
        return event.side

```

**File 10, arrange only: `tests/signals/test_episode_emission.py`.** In `_emission()`, add `confirming_side="LONG",` on the line after `confirming_verdict="PROMOTED",`.

**File 11, arrange only: `tests/websocket/test_signal_bias_keys.py`.** In `_emission_payload()`, add `confirming_side="SHORT",` on the line after `confirming_verdict="RESOLVED_BREAK",`.

**Verification (the implementer runs each separately):** the six R2 pytest commands, plus `python -m pytest tests/websocket/test_signal_bias_keys.py -q`, plus `python -m ruff check --no-cache` over the eleven files. **Expected:** every one passes. The dispatching session then runs checks 2 to 6. Commit subject: `feat(episodes): fade a promoted break-accept in the ledger`.

## Mutation table

Each mutant is applied to the G2 tree, the named test file is run, the mutant is reverted, and `git status --porcelain` is checked empty. Mutate at the seam the test observes.

| # | Mutant | Killed by |
|---|---|---|
| M1 | `filing_side` drops the verdict condition | `test_an_invalidated_break_accept_still_counts_against_its_own_case`, `test_an_expired_break_accept_is_evaluated_on_its_own_side`, `test_the_race_bets_the_side_the_ledger_files_for[...INVALIDATED...]` and `[...EXPIRED...]` |
| M2 | `filing_side` drops the type condition | `test_no_other_promoted_episode_is_faded` |
| M3 | `filing_side` returns `"SHORT" if event.side == "LONG" else "LONG"` | `test_a_fade_does_not_coerce_an_unknown_side_into_a_case` |
| M4 | the runner marks `event.side` | `test_a_promoted_break_accept_is_evaluated_on_the_case_it_fades` |
| M5 | `replay` touches `event.side` | `test_replay_conviction_matches_hand_computed_decay`, `test_replay_agrees_with_a_hand_driven_ledger` |
| M6 | `_describe` never adds the marker | `test_the_changelog_marks_a_faded_contribution` |
| M7 | `_describe` always adds the marker | `test_the_changelog_reproduces_the_worked_examples_arithmetic` |
| M8 | `reasoning` never adds the marker | `test_a_faded_confirmation_is_named_in_the_narrative` |
| M9 | `reasoning` always adds the marker | `test_the_narrative_keeps_the_changelog_and_the_confirmation` |
| M10 | `to_signal` drops `confirming_side` | `test_the_payload_names_the_side_that_confirmed` |
| M11 | the scorer's `replay_regime` touches `seen.side` | `test_the_fade_flag_replays_what_the_flip_transform_scored` |
| M12 | `shipped_configs` drops the `replace(..., fade_promoted_break_accept=False)` | `test_the_shipped_regime_files_a_promoted_break_accept_on_its_own_side` |
| M13 | `_parse_thresholds` builds `out` from a literal `{"GC": 0.36, "ES": 0.40, "NQ": 0.32}` | `test_the_thresholds_are_read_off_whatever_the_profiles_name` |
| M14 | `shipped_configs` restores the hand-typed template map | `test_the_configs_come_from_the_profiles_templates` |
| M15 | the contribution is filed with `side=side` | `test_a_faded_break_accept_confirms_the_case_it_files_into`, `test_the_changelog_marks_a_faded_contribution` |
| M16 | `pending = self._unreported[event.side]` alone | `test_a_faded_contribution_stays_off_its_own_sides_changelog` |
| M17 | `self._unreported[event.side] = [...]` alone | `test_a_faded_contribution_stays_off_its_own_sides_changelog` |
| M18 | `self._prune(event.side, ...)` | `test_the_fade_prunes_the_case_it_files_into` |
| M19 | `_parse_thresholds` starts `out` empty when `raw` is given | `test_a_threshold_override_keeps_the_products_it_does_not_name` |
| M20 | the bool loop drops `fade_promoted_break_accept` | `test_a_flag_value_that_is_not_a_bool_is_refused[fade_promoted_break_accept]` |
| M21 | `EpisodesTemplate` drops `fade_promoted_break_accept` | `test_the_template_can_turn_the_fade_off` |
| M22 | the formatter's FADE suffix is removed | `test_format_signal_episode_emission_header_names_a_faded_confirmation` |
| M23 | the formatter adds FADE whenever `confirming_side` is truthy | `test_format_signal_episode_emission_header_has_no_fade_on_its_own_side` |
| M24 | the formatter tests `not in (signal_type,)`, dropping the None exclusion | `test_format_signal_episode_emission_names_the_pattern_in_its_header` |
| M25 | `LedgerConfig` default flips to False | `test_the_fade_defaults_on` |

## Appendix A: fade equivalence over the stored rows

`fade_equivalence.py` in the session scratchpad. It puts the worktree's `src` and root on `sys.path`, imports `scripts.replay_ledger as rl`, sets `rl.ROOT` to the main tree so psql runs where the env file lives, imports `scripts.score_ledger_output as so`, and replays the stored episodes three ways: `shipped` (identity, fade pinned off), `ba_flip_promoted` (the flip transform, fade pinned off) and `fade_on` (identity, fade on). It prints the per-regime counts, then `differing anchors: N length delta: M`. Pass is `0` and `0`; the absolute counts drift with the tape (P27).

Run from the main tree: `$env:PYTHONPATH="src"; python <scratchpad>\fade_equivalence.py`.

The replay smoke, `replay_smoke.py` in the scratchpad, sets up the same paths and `rl.ROOT`, then calls `sys.exit(rl.main(["--since", "2026-09-07"]))`. Pass is exit 0 with a header line ending `fade promoted BREAK_ACCEPT True`.

## Appendix B: the dedup replay is unchanged on historic rows

`dedup_run.py <tree>` in the scratchpad inserts `<tree>/src` and `<tree>` into `sys.path`, imports `scripts.replay_episode_dedup as d`, sets `d.ROOT` to the main tree, and calls `sys.exit(d.main([]))`, which uses the script's default 2026-09-02 to 2026-09-05 window. Every armed row in that window predates the fade, so the OR in ARMS_SQL must change nothing. Run it on the G2 worktree and compare with `dedup_before.txt`, captured before any change: `Compare-Object (Get-Content before) (Get-Content after)` returns nothing.

## Cline briefs

**D484 probe, before every dispatch.** Mint a value, write it through Bash to a uniquely named scratchpad file, read the content back through PowerShell and compare; then run `git -C <worktree> rev-parse HEAD` in PowerShell, whose empty output is impossible. Re-probe after any empty return from a command whose pass is empty.

**Command**, from PowerShell, with the brief in a single-quoted here-string:

```powershell
$brief = @'
<brief text>
'@
cline -c "C:\Users\Tatenda Bwerinofa\Projects\booksmart-ba-fade" -m z-ai/glm-5.3-flash --thinking xhigh --auto-approve true $brief
```

**Brief text, with LEG replaced by R1, G1, R2 or G2:**

```text
You are the implementer for one leg of a plan in this worktree.
Read tasks/ba-fade-plan-2026-09-13.md in full first.
Then do exactly what the section titled Leg LEG says, and nothing else.
Edit only the files that section names. Match the given code exactly.
Do not commit and do not stage anything.
Do not change any assert that the section does not quote.
Set PYTHONPATH to src for every Python command.
Run only the verification commands that section lists, one at a time.
Every command must finish within 30 seconds; never run the whole test suite.
If a result differs from what the section expects, stop and report it.
Finish by listing each file you changed and the last line of each pytest run.
```

For R1 and R2, the brief adds the line `The tests in this leg are expected to fail; do not make them pass.`

## Muse briefs for the last two legs

GLM's daily limit refused R2, so R2 and G2 run on Muse Spark 1.3 through opencode at `--variant xhigh` (DECIDED, operator ruling in `tasks/operator-rulings.md` at `f00ed9e3`). Muse gets more handholding, so its brief names the files, the anti-goals and the stop conditions that the GLM brief left to the plan. `--variant max` exits 0 and silently does nothing, so write `xhigh`.

**Command**, from PowerShell, output to the scratchpad, with `r2` or `g2` for the leg:

```powershell
$brief = Get-Content <scratchpad>\brief_r2.txt -Raw
opencode run --dir "C:\Users\Tatenda Bwerinofa\Projects\booksmart-ba-fade" -m opencode/muse-spark-1.3-contributor-free --variant xhigh $brief 2>&1 | Out-File -Encoding utf8 <scratchpad>\opencode_r2.log
```

**R2 brief text:**

```text
You are the implementer for one leg of a plan in this worktree. Read tasks/ba-fade-plan-2026-09-13.md in full first. Then do exactly what the section titled Leg R2 says, and nothing else.
Edit only these seven files: tests/episodes/test_ledger.py, tests/episodes/test_ledger_config.py, tests/episodes/test_episode_runner.py, tests/signals/test_episode_emission.py, tests/scripts/test_replay_ledger.py, tests/scripts/test_score_ledger_output.py, tests/test_telegram_formatters.py. Never edit anything under src, scripts, config, skills or tasks.
Copy each code block character for character, with its indentation, at the place the section names: the end of the file, or directly after the named test. For a swap, change only the text BREAK_ACCEPT to FLOW_ABSORPTION on the lines the section quotes, inside the test it names, and nowhere else.
Do not add, remove or reorder any import: every name the new tests use already exists in its file. Do not rename, reformat or tidy anything the section does not name. Do not run ruff with --fix, and do not run any formatter.
Do not commit and do not stage anything. Do not change any assert that the section does not quote.
Set PYTHONPATH to src for every Python command. Run only the verification commands the section lists, one at a time. Write ruff as python -m ruff check --no-cache followed by the seven file paths. Every command must finish within 30 seconds; never run the whole test suite.
The tests in this leg are expected to fail; do not make them pass. The table under Expected red names 22 failures and the reason each must fail with, and every other test in the seven files must pass.
Stop and report, without fixing anything, if a test fails for a reason the table does not name (for example NameError, ImportError, SyntaxError or a fixture error), if a test outside the table fails, or if ruff reports an error.
Finish by listing each file you changed, the last line of each pytest run, and the ruff output.
```

**G2 brief text:**

```text
You are the implementer for one leg of a plan in this worktree. Read tasks/ba-fade-plan-2026-09-13.md in full first. Then make exactly the edits in the section titled G2 exact texts, which carries the before and after text of every edit that the section titled Leg G2 describes, and nothing else.
Edit only these eleven files: src/booksmart/episodes/ledger.py, src/booksmart/episodes/runner.py, src/booksmart/signals/episode_emission.py, src/booksmart/products/templates.py, src/booksmart/telegram/formatters.py, scripts/replay_ledger.py, scripts/score_ledger_output.py, scripts/replay_episode_dedup.py, tests/episodes/test_episode_runner.py, tests/signals/test_episode_emission.py, tests/websocket/test_signal_bias_keys.py. Never edit any other file, and never edit anything under config, skills or tasks.
For each edit, find the BEFORE text exactly as quoted, including its indentation, and replace it with the AFTER text character for character. Every BEFORE text occurs exactly once in its file, except the one the section says occurs twice. If a BEFORE text is not found, or is found a different number of times, stop and report which one; do not edit a nearby match instead.
In the three test files, add only the lines the section gives. Never change, add or delete an assert, and never edit a test function.
Do not add, remove or reorder any import: every name the new code uses is already imported in its file. Do not rename, reformat, rewrap or tidy anything the section does not name, and leave every other comment and docstring exactly as it is. Do not run ruff with --fix, and do not run any formatter.
Do not write any YAML, do not add a CLI flag, and do not commit or stage anything.
Set PYTHONPATH to src for every Python command. Run only these commands, one at a time: python -m pytest tests/episodes/test_ledger.py -q, then python -m pytest tests/episodes/test_ledger_config.py -q, then python -m pytest tests/episodes/test_episode_runner.py -q, then python -m pytest tests/signals/test_episode_emission.py -q, then python -m pytest tests/scripts/test_replay_ledger.py tests/scripts/test_score_ledger_output.py -q, then python -m pytest tests/test_telegram_formatters.py -q, then python -m pytest tests/websocket/test_signal_bias_keys.py -q, then python -m ruff check --no-cache followed by the eleven file paths. Every command must finish within 30 seconds; never run the whole test suite.
Every one of those runs must pass. If a test fails or ruff reports an error, you may compare your edits against the section once and correct a copying mistake. If it still fails, stop and report the test name and its failure. Never change a test to make it pass.
Finish by listing each file you changed, the last line of each pytest run, and the ruff output.
```

### G2 exact texts

The before and after text for every edit in §Leg G2, checked against `bdb48d9d`. Each BEFORE occurs once in its file, except 8b, which occurs twice.

**1a. `src/booksmart/episodes/ledger.py`.** BEFORE:

```python
    emission_enabled: bool = False
    log_enabled: bool = True

    def __post_init__(self) -> None:
```

AFTER:

```python
    emission_enabled: bool = False
    log_enabled: bool = True

    # A PROMOTED BREAK_ACCEPT files against the opposite case (D565).
    fade_promoted_break_accept: bool = True

    def __post_init__(self) -> None:
```

**1b.** BEFORE:

```python
        for field_name in ("emission_enabled", "log_enabled"):
```

AFTER:

```python
        for field_name in ("emission_enabled", "log_enabled", "fade_promoted_break_accept"):
```

**1c.** BEFORE:

```python
                    f"the breaker reads as thrown and is not; these are the "
```

AFTER:

```python
                    f"a flag written as off is read as on; these are the "
```

**1d.** BEFORE:

```python
    armed and failed is evidence against the long case and is not, by itself, a
    reason to be short.
    """
```

AFTER:

```python
    armed and failed is evidence against the long case and is not, by itself, a
    reason to be short.

    `side` is the episode's own, which is not always the case holding it: a
    PROMOTED BREAK_ACCEPT files against the opposite case (D565).
    """
```

**1e.** BEFORE:

```python
    def observe(self, event: EpisodeEvent) -> None:
        """File a resolved episode's evidence against its own case."""
        weight = self._signed_weight(event)
        if weight is None:
            return
        self._prune(event.side, event.resolved_at)
        case = self._case(event.side)
```

AFTER:

```python
    def filing_side(self, event: EpisodeEvent) -> str:
        """The case ``observe`` files this episode against."""
        if (
            self.config.fade_promoted_break_accept
            and event.episode_type == "BREAK_ACCEPT"
            and event.verdict is EpisodeVerdict.PROMOTED
        ):
            return {"LONG": "SHORT", "SHORT": "LONG"}.get(event.side, event.side)
        return event.side

    def observe(self, event: EpisodeEvent) -> None:
        """File a resolved episode's evidence against the case ``filing_side`` names."""
        weight = self._signed_weight(event)
        if weight is None:
            return
        side = self.filing_side(event)
        self._prune(side, event.resolved_at)
        case = self._case(side)
```

The line `            side=event.side,` inside the `EvidenceContribution(...)` call that follows stays exactly as it is.

**1f.** BEFORE:

```python
        pending = self._unreported[event.side]
```

AFTER:

```python
        pending = self._unreported[side]
```

**1g.** BEFORE:

```python
        self._unreported[event.side] = [c for c in pending if id(c) in held]
```

AFTER:

```python
        self._unreported[side] = [c for c in pending if id(c) in held]
```

**1h.** BEFORE:

```python
        terms = [self._describe(c) for c in pending]
```

AFTER:

```python
        terms = [self._describe(c, side) for c in pending]
```

**1i.** BEFORE:

```python
    @staticmethod
    def _describe(contribution: EvidenceContribution) -> str:
        return (
            f"{contribution.episode_type} {contribution.verdict.value} "
            f"at {contribution.level_price:g} ({contribution.weight:+.2f})"
        )
```

AFTER:

```python
    @staticmethod
    def _describe(contribution: EvidenceContribution, side: str) -> str:
        faded = ""
        if contribution.side != side:
            faded = f" ({contribution.side}, counted for {side})"
        return (
            f"{contribution.episode_type} {contribution.verdict.value}{faded} "
            f"at {contribution.level_price:g} ({contribution.weight:+.2f})"
        )
```

**2a. `src/booksmart/episodes/runner.py`.** BEFORE:

```python
        The stamp kept per side is the NEWEST resolution seen in the cycle,
        which is the instant the case is being asked about.
        """
```

AFTER:

```python
        The side marked is the case ``filing_side`` names (D565), stamped with
        the NEWEST resolution seen in the cycle, the instant it is asked about.
        """
```

**2b.** BEFORE:

```python
        try:
            self.ledger.observe(event)
        except Exception:
```

AFTER:

```python
        try:
            self.ledger.observe(event)
            side = self.ledger.filing_side(event)
        except Exception:
```

The `logger.exception(...)` call below it keeps `side=event.side,` unchanged.

**2c.** BEFORE:

```python
        seen = self._ledger_pending.get(event.side)
        if seen is None or event.resolved_at > seen:
            self._ledger_pending[event.side] = event.resolved_at
```

AFTER:

```python
        seen = self._ledger_pending.get(side)
        if seen is None or event.resolved_at > seen:
            self._ledger_pending[side] = event.resolved_at
```

**3a. `src/booksmart/signals/episode_emission.py`.** BEFORE:

```python
    confirming_verdict: str
```

AFTER:

```python
    confirming_verdict: str
    confirming_side: str
```

**3b.** BEFORE:

```python
        lines = [self.changelog] if self.changelog else []
        lines.append(
            f"Confirmed by {self.confirming_type} {self.confirming_verdict} "
```

AFTER:

```python
        lines = [self.changelog] if self.changelog else []
        faded = ""
        if self.confirming_side != self.side:
            faded = f" ({self.confirming_side}, counted for {self.side})"
        lines.append(
            f"Confirmed by {self.confirming_type} {self.confirming_verdict}{faded} "
```

**3c.** BEFORE:

```python
            "confirming_at": self.confirming_at.isoformat(),
```

AFTER:

```python
            "confirming_at": self.confirming_at.isoformat(),
            "confirming_side": self.confirming_side,
```

**3d.** BEFORE:

```python
            confirming_verdict=fresh.verdict.value,
```

AFTER:

```python
            confirming_verdict=fresh.verdict.value,
            confirming_side=fresh.side,
```

**4a. `src/booksmart/products/templates.py`.** BEFORE:

```text
    Schema-only on arrival: no shipped template carries an ``episodes:`` block,
    and ``tests/episodes/test_ledger_config.py`` pins that. Adding one before
    the image that parses it is deployed crash-loops every process started
    afterwards, because ``load_template`` rejects an unknown SECTION and
    ``config/`` is a live bind mount. Code ships first; the YAML follows the
    rebuild (D386's precedent).
```

AFTER:

```text
    Every shipped template carries an ``episodes:`` block now, so the hazard is
    per KEY: ``_section`` rejects an unknown key and ``config/`` is a live bind
    mount, so a key written ahead of the image that declares its field
    crash-loops every process started afterwards. Code ships first; the YAML
    follows the rebuild (D386's precedent).
```

**4b.** BEFORE:

```python
    log_enabled: bool | None = None
```

AFTER:

```python
    log_enabled: bool | None = None
    fade_promoted_break_accept: bool | None = None
```

**5. `src/booksmart/telegram/formatters.py`.** BEFORE:

```python
        pattern = str(signal.get("episode_type") or "").replace("_", " ").strip()
        prefix = f"EPISODE {pattern}" if pattern else "EPISODE"
```

AFTER:

```python
        pattern = str(signal.get("episode_type") or "").replace("_", " ").strip()
        if signal.get("confirming_side") not in (None, signal_type):
            # A confirmation from the other side is a faded break (D565).
            pattern = f"{pattern} FADE".strip()
        prefix = f"EPISODE {pattern}" if pattern else "EPISODE"
```

**6a. `scripts/replay_ledger.py`.** BEFORE:

```text
    A side is evaluated whenever an episode of that side resolves, EXPIRED
    included: ``observe`` files nothing for one, but the runner marks the side
    pending regardless, so the evaluation happens either way.
```

AFTER:

```text
    The side evaluated is the one ``filing_side`` names, whenever an episode
    resolves, EXPIRED included: ``observe`` files nothing for one, but the
    runner marks that side pending regardless, so the evaluation happens
    either way.
```

**6b.** BEFORE:

```python
            ledger.observe(event)
            if event.side not in touched:
                touched.append(event.side)
```

AFTER:

```python
            ledger.observe(event)
            side = ledger.filing_side(event)
            if side not in touched:
                touched.append(side)
```

**6c.** BEFORE:

```python
def _report_verdict_races(
    events: Sequence[EpisodeEvent],
    bars: dict[str, list[Bar]],
    horizon_min: int,
    gap_min: int,
) -> None:
    print("\n=== first-touch race per verdict class, on the ledger's bet side ===")
    print("INVALIDATED is raced on the OPPOSITE side, which is what the ledger bets")
    other = {"LONG": "SHORT", "SHORT": "LONG"}
```

AFTER, where the two blank lines between the functions are part of the text:

```python
def bet_side(ledger: BiasLedger, event: EpisodeEvent) -> str:
    """The side the ledger's contribution for this episode argues for."""
    side = ledger.filing_side(event)
    if event.verdict is EpisodeVerdict.INVALIDATED:
        return {"LONG": "SHORT", "SHORT": "LONG"}[side]
    return side


def _report_verdict_races(
    events: Sequence[EpisodeEvent],
    bars: dict[str, list[Bar]],
    config: LedgerConfig,
    horizon_min: int,
    gap_min: int,
) -> None:
    print("\n=== first-touch race per verdict class, on the ledger's bet side ===")
    print("INVALIDATED is raced on the OPPOSITE side, which is what the ledger bets")
    if config.fade_promoted_break_accept:
        print("PROMOTED BREAK_ACCEPT is raced on the OPPOSITE side too, where it files")
    ledger = BiasLedger("verdict-races", config)
```

**6d.** BEFORE:

```python
                side = (other[event.side]
                        if verdict is EpisodeVerdict.INVALIDATED else event.side)
```

AFTER:

```python
                side = bet_side(ledger, event)
```

**6e.** BEFORE:

```python
          f"invalidated fraction {config.invalidated_fraction}")

    _report_distribution(anchors)
    _report_session_reach(anchors, thresholds)
    _report_verdict_races(events, bars, args.horizon_min, args.gap_min)
```

AFTER:

```python
          f"invalidated fraction {config.invalidated_fraction}, "
          f"fade promoted BREAK_ACCEPT {config.fade_promoted_break_accept}")

    _report_distribution(anchors)
    _report_session_reach(anchors, thresholds)
    _report_verdict_races(events, bars, config, args.horizon_min, args.gap_min)
```

**7a. `scripts/score_ledger_output.py`.** BEFORE:

```python
def shipped_configs() -> dict[str, LedgerConfig]:
    return {
        product: load_episodes_config(load_template(path))
        for product, path in template_path_by_product().items()
    }
```

AFTER:

```python
def shipped_configs() -> dict[str, LedgerConfig]:
    # Fade off: each regime keeps the definition it was scored under, and
    # ba_flip_promoted stands for the live fade (D565).
    return {
        product: replace(
            load_episodes_config(load_template(path)), fade_promoted_break_accept=False
        )
        for product, path in template_path_by_product().items()
    }
```

**7b.** BEFORE:

```python
            side = event.side if seen is None else seen.side
```

AFTER:

```python
            side = event.side if seen is None else ledger.filing_side(seen)
```

**7c.** BEFORE:

```python
    print("emit = conviction met AND a fresh unspent confirmation; the session cap is downstream")
```

AFTER:

```python
    print("emit = conviction met AND a fresh unspent confirmation; the session cap is downstream")
    print("the D565 fade is off in every regime; ba_flip_promoted reproduces it")
```

**8a. `scripts/replay_episode_dedup.py`.** BEFORE:

```python
# PROMOTED only: `_fresh_confirmation` admits strictly positive contributions.
ARMS_SQL = """
```

AFTER:

```python
# PROMOTED only: `_fresh_confirmation` admits strictly positive contributions.
# A faded BREAK_ACCEPT confirms the opposite case (D565), so its side is not joined.
ARMS_SQL = """
```

**8b. This BEFORE occurs TWICE in ARMS_SQL; replace both.** BEFORE, indented 15 spaces:

```text
               AND p.side = g.side
```

AFTER, indented 15 spaces:

```text
               AND (p.side = g.side OR p.episode_type = 'BREAK_ACCEPT')
```

**9a. `tests/episodes/test_episode_runner.py`, in `_SpyLedger`.** BEFORE:

```python
        self.observed.append(event)

    def changelog(self, side: str, at: datetime) -> str | None:
```

AFTER:

```python
        self.observed.append(event)

    def filing_side(self, event: object) -> str:
        return event.side

    def changelog(self, side: str, at: datetime) -> str | None:
```

**9b. Same file, in `_OrderSpyLedger`.** BEFORE:

```python
        self.rows_at_observe.append(len(self._writer.calls))

    def changelog(self, side: str, at: datetime) -> str | None:
```

AFTER:

```python
        self.rows_at_observe.append(len(self._writer.calls))

    def filing_side(self, event: object) -> str:
        return event.side

    def changelog(self, side: str, at: datetime) -> str | None:
```

**10. `tests/signals/test_episode_emission.py`, in `_emission()`.** BEFORE:

```python
        confirming_verdict="PROMOTED",
```

AFTER:

```python
        confirming_verdict="PROMOTED",
        confirming_side="LONG",
```

**11. `tests/websocket/test_signal_bias_keys.py`, in `_emission_payload()`.** BEFORE:

```python
        confirming_verdict="RESOLVED_BREAK",
```

AFTER:

```python
        confirming_verdict="RESOLVED_BREAK",
        confirming_side="SHORT",
```

## Risks

| # | Risk | Handling |
|---|---|---|
| K1 | The fade is live on the first deploy after merge (P16); on the stored rows it adds about 18 emits and flips the side of every BREAK_ACCEPT-confirmed emit | Accepted by the 2026-09-14 approval; DE-70 carries the forward check and the switch-off rule; a revert is a template key once this image is live (D4) |
| K2 | Historic payloads lack `confirming_side` | The formatter's None exclusion keeps their header; a query reads `COALESCE(payload->>'confirming_side', signal_type)` |
| K3 | The evidence for the fade is post hoc and blind to market state | DE-70 part 2 |
| K4 | ARMS_SQL's OR could join an opposite-side BREAK_ACCEPT resolving at the same instant as a same-side one | Appendix B shows no change on the historic window; `level_n` counts any such tie |
| K5 | A spy or constructor outside the files named in G2 lacks the new member | P17 and P31 are exhaustive greps; check 2 is the full suite |
