# Tower implementation plan, P0 to P7

```
STATUS: in progress, U17 ONLY. The operator paused the plan at 2026-09-27T05:16Z and resumed it at about 05:20Z for U17 alone (`tasks/operator-rulings.md`, "the Tower plan resumes for U17 only"). When U17 is done, set this line to PAUSED after U17, with P5's U18 to U21 next.
LAST UPDATED: 2026-09-27T00:44:18Z (run 5), W156 written (U17's research); no other U17 section yet (no PR344 onward, no PD125 onward, no brief, no `run3-u17` branch). Before that, 2026-09-27T00:27:42Z (run 5), U16 DONE. `tasks/tower-plan/U16-metrics-history.md` is complete (R, G, Orchestrator gates 1 to 17, no placeholder and no planner note; gate 2 filled from the replay). Dry run on scratch branch `run3-u16` (base `d53e099`, R `2da447e`, G `3af8896`, W154); replay in a fresh worktree `scratchpad/u16replay`, branch `run3-u16b` (R `12dae1a`, G `47ab97c`), with the same two trees and every step output equal once masked (W155). Sensitivity checks S1 to S5 on `47ab97c`, all killed, each revert clean (W155). Added this step: PR340 to PR343, W155. No departure. Before that, 2026-09-27T00:20:13Z (run 5), U16's full run read: gate 9 filled (`8475 passed, 2 skipped, 26 deselected`, ruff clean), PR332 to PR339, PD120 marked wrong where it said G adds lines only, protocol step 5's `| U16 | 8 | 8475 |` row, and W154 written; the brief still carries `MEASURE-REPLAY` (gate 2) and its planner note, so it is NOT dispatchable yet, and no replay has run. Before that, 2026-09-27T00:14:57Z (run 5), U16's brief filled from the dry run's outputs: Run steps R and G and Orchestrator gates 1 to 17, except the two markers `MEASURE-REPLAY` (gate 2, the replay's warm-up times) and `MEASURE-PYTEST` (gate 9, the full run still going in the background, `scratchpad/u16a-gates-times.txt`); the planner note is still at the top, so it is NOT dispatchable yet. The frontend gates at `3af8896` are done: tsc 0, titles `added=1`, tower 230, eslint and knip equal to U15's, headless 85. No W154 yet. Before that, 2026-09-27T00:08:56Z (run 5), U16's dry run committed on scratch branch `run3-u16` (base `d53e099`, R `2da447e`, G `3af8896`) by `scratchpad/u16-run.ps1 -tag a` (outputs `scratchpad/u16a-*.txt`); the outputs are not yet read into the brief, which still carries `MEASURE`, and no gate has run. Before that, 2026-09-27T00:06:25Z (run 5), `tasks/tower-plan/U16-metrics-history.md` written with R's and G's edit blocks (R.1 to R.4, G.1 to G.13) and both commit messages; its Run-step expectations and Orchestrator gates are the literal placeholder `MEASURE` and it opens with a do-not-dispatch planner note, so it is NOT dispatchable yet; nothing applied on scratch yet. Before that, 2026-09-27T00:01:48Z (run 5), protocol step 5 revised for PD123 (the relative full-suite rule and the added-tests table U06 to U15; U16's row waits for its dry run), and the full-run gate of briefs U07 and U09 to U15 given one PD123 sentence each (orchestrator gates only, no implementer step changed); no U16 brief yet. Before that, 2026-09-27T00:00:17Z (run 5), U16's Decisions PD115 to PD124 written under `### Metrics history (U16)` and W25's projection marked superseded; protocol step 5 NOT yet revised (PD123 says it is, and its step-5 table doesn't exist yet), no U16 brief yet. Before that, 2026-09-26T23:54:44Z (run 5), U16's pre-dry-run Premises PR317 to PR331 written under `### Metrics history (U16)`; no Decisions, protocol change or brief for U16 yet. Before that, 2026-09-26T23:52:06Z (run 5), W153 written (U16's research); no other U16 section yet. Before that, 2026-09-26T23:18:41Z (run 5), U15 DONE. `tasks/tower-plan/U15-alert-topic.md` is complete (P, R, G, the mutation step M with M1 to M12 and their reverts, Orchestrator gates 1 to 19, no placeholder and no planner note). Run 4's dry-run commits on scratch branch `run3-u15` (base `5d920c4`, P `d118979`, R `e69f727`, G `d53e099`) stand, recorded in W151, because the replay from the final text in a fresh worktree made the same three trees (`run3-u15b`, P `47596cc`, R `40a31da`, G `69b6f0f`; W152): P 116 passed; R 5, 38 and 1 kit failures with the named messages; G 121, 138 and 76 passed; all twelve mutants killed, each revert `lines=0`, the output equal to the dry run's; full pytest `8467 passed, 2 skipped, 26 deselected` and ruff clean in both runs; gates tsc, titles `added=1`, tower 230, lint equal to U14's, knip equal but for one shifted line, headless-tower 85 (W151). Added in run 5: PR306 to PR316, PD114's measured note, gates 3, 11 and 18 of the brief filled, its two `RK4` references corrected to RK13, W151, W152. No departure. Before that, 2026-09-26T23:05:27Z (run 5 started), nothing of run 5's was written yet but this block. **Run 4's unrecorded scratch state, found by run 5**: scratch branch `run3-u15` cut at `5d920c4` holds P `d118979`, R `e69f727` and G `d53e099` (committed 20:12:17Z to 20:14:01Z by `scratchpad/u15-run.ps1 -tag a`), its mutants ran at 20:17:31Z to 20:19:38Z (`scratchpad/u15a-mut-out.txt`, all twelve killed, each revert `lines=0`), and its gates at 20:20:04Z to 20:29:50Z (`scratchpad/u15a-gates-times.txt`); the brief at 20:24:42Z has every expectation filled from those outputs but gate 11. None of it is in W151 yet. Before that, 2026-09-26T20:11:17Z (run 4), `tasks/tower-plan/U15-alert-topic.md` written with P, R, G and M1 to M12's edit blocks and the three commit messages; its Run-step expectations, mutant runs and Orchestrator gates are the literal placeholder `MEASURE`, so it is NOT dispatchable yet; nothing applied on scratch yet. U11's and U13's gate 1 now say G3 was satisfied on 2026-09-26 (PR280); PR304's `pyproject.toml:85` marked wrong (`:87`). Before that, 2026-09-26T20:01:16Z (run 4), U15's Premises PR280 to PR305 and Decisions PD104 to PD114 written under `### Alert topic (U15)`, the unit map's U15 row (gate G3, high-risk), U15 in the Risks paragraph, RK13, W149's constructor claim marked wrong, and W150; no U15 brief yet, and W151 (cited by PD113 for the mutants' measured sets) is not written yet. Before that, 2026-09-26T19:40:26Z (run 4), the operator's rulings of 2026-09-26 recorded: CONTRACT gates G1 to G4 rewritten as satisfied (G3 names U15 and cites PD104, not yet written), the pages paragraph, deliverable 7 and check 7 amended, DECIDED extended. Before that, 2026-09-26T19:38:58Z (run 4), W149 written (U15's research); no other U15 section yet. Before that, 2026-09-26T19:09:19Z (run 4), U14 DONE. `tasks/tower-plan/U14-alerts-history.md` is complete (R, G, Orchestrator gates 1 to 17, no placeholder and no planner note), dry-run on scratch branch `run3-u14` (base `c30bc86`, R `b1c1922`, G `5d920c4`) after a first attempt with no warm-up timed out on vitest and eslint (W147), and replayed from the final text in a fresh worktree with identical trees (`run3-u14b`, R `40ba7e5`, G `000fbd3`): R 5 pytest and 1 kit contract failures with the named messages; G 72 and 75 passed; gates tsc, titles `added=1` (the mock's `monitoring_alerts` row-key case), tower 230, lint the 8-error set equal to U11's, knip equal to U11's, headless-tower 85, full pytest `8457 passed, 2 skipped, 26 deselected`, ruff clean; deploy import `KeyError` before and `at pg product False` on scratch (W147, W148). The replay found two protocol defects, both fixed in the plan: the capped warm-up timed out on both passes in a fresh worktree (protocol step 2 and RK9 revised, PD102), and G.2's pytest was killed as a `TIMEOUT` after printing `72 passed` and didn't recur in seven reruns (protocol step 4's one exception and RK12, PD103). Added this step: PR273 to PR279, PD101's measured note, PD102, PD103, RK9 reworded, RK12, W147, W148. No departure. Before that, 2026-09-26T18:34:31Z (run 4), `tasks/tower-plan/U14-alerts-history.md` written with R's and G's edit blocks and both commit messages; its Run-step expectations and Orchestrator gates are the literal placeholders `MEASURE-R1` to `MEASURE-GATES` and it opens with a do-not-dispatch planner note, so it is NOT dispatchable yet; nothing applied on scratch yet. Before that, 2026-09-26T18:29:18Z (run 4), W146 written (the row sizes, the capture counts, the schema, the mockup's table and main's HEAD); no U14 brief yet. Before that, 2026-09-26T18:25:33Z (run 4), U14's Premises PR265 to PR272 and Decisions PD94 to PD101 written under `### Alerts history (U14)`; no U14 brief yet, and W146 (cited by PR265, PR266 and PR269) was not written yet [since written]. Before that, 2026-09-26T18:09:27Z (run 4), U13's gate 13 corrected in `tasks/tower-plan/U13-alert-write.md`: the freshness check reads the capture's last stamped line and prints `newest_age_s=`, passing at no more than 360, and `alerts=` subtracts `monitoring.alert_no_loop` and `monitoring.alert_schedule_failed`; the 16-to-20 range was already right. Run verbatim from the main tree at 18:08:11Z against a stack stopped since 08:31Z: ages 34600, 34599, 34602 (a fail, as it must be), alerts 20, 17, 16, then `service "timescaledb" is not running`, exit 1. Added: W145, PR261 to PR264, PD93's run-4 note. Before that, 2026-09-26T04:05:11Z, U13 DONE. `tasks/tower-plan/U13-alert-write.md` is complete (P, R, G, the mutation step M with M1 to M14 and their reverts, Orchestrator gates 1 to 14, no placeholder and no planner note), dry-run on scratch branch `run3-u13` (base `0e99fde`, P `956c1f8`, R `a2d005e`, G `c30bc86`) on the first attempt with no brief edit, and replayed from the brief in a worktree with no `frontend/node_modules` and no bytecode with identical trees (`run3-u13b`, P `9439fa4`, R `5f8109e`, G `9304f60`): P 106 passed; R 9 failed 1 passed with the named messages; G 116 passed; all fourteen mutants killed, each revert `lines=0`; full pytest `8453 passed, 2 skipped, 26 deselected`, ruff clean; every edit block of the final text `--check`ed; deploy import `False False` before; gate 13's log counts and query run verbatim before the deploy (W143). Added this step: PR236 to PR246, PR194 and W140 marked wrong (16 to 20 alerts, not 17 to 20), RK5 reworded, PD93's measured note, W143. No departure. Before that, 2026-09-26T03:50:14Z, `tasks/tower-plan/U13-alert-write.md` written with P, R, G and M1 to M14's edit blocks and the three commit messages; its lines marked `MEASURE` and its Orchestrator gates wait for the dry run, and it opens with a do-not-dispatch planner note, so it is NOT dispatchable yet [since filled]. Nothing applied on scratch yet. Before that, U13's Premises PR221 to PR235 and Decisions PD87 to PD93 (stamp not pasted). Before that, 2026-09-26T03:38:41Z, U13's research recorded as W142. Before that, 2026-09-26T03:19:17Z, U12 DONE. `tasks/tower-plan/U12-alerts-table.md` is complete (R, G, the mutation step M with M1 to M6 and their reverts, Orchestrator gates 1 to 16, no placeholder and no planner note), with its proof script `tasks/tower-plan/U12-migration-proof.ps1`; dry-run on scratch branch `run3-u12` (base `56fd822`, R `bc7776f`, G `0e99fde`) after a first run that failed ruff's I001 on R.2 (fixed in the brief; W140's alembic sentence marked wrong), and replayed from the final text in a worktree with no `frontend/node_modules` with identical trees (`run3-u12b`, R `541bf47`, G `bf67969`): R 4 failed 5 passed with the named messages; G 9 passed; all six mutants killed, each revert `lines=0`; full pytest `8443 passed, 2 skipped, 26 deselected`, ruff clean; the proof `PROOF ok` twice (11,689 and 10,223 ms) with its two negative controls failing where named; `upgrade head` refuses a duplicate 0048 and a fork; re-glob 0048 free; live DB `0047` with no table (W141). Added this step: PR206 to PR220, PD80, PD82, PD85 and PD86 revised (PD86's offline SQL superseded by the online proof, and `npm ci` skipped too), RK6 reworded, W141. No departure. Before that, 2026-09-26T03:03:34Z, `tasks/tower-plan/U12-alerts-table.md` written with R, G and M1 to M6's edit blocks and both commit messages; its Run-step expectations, mutant runs and Orchestrator gates are the literal placeholders `MEASURED-R1` to `MEASURED-GATES` and it opens with a do-not-dispatch planner note, so it is NOT dispatchable yet; scratch branch `run3-u12` cut at `56fd822`, nothing applied. Before that, 2026-09-26T02:53:21Z, U12's Premises (PR187 to PR205, the pre-dry-run rows) and Decisions (PD78 to PD86) written; no brief yet, and PD82's and PD86's measured halves (the throwaway-Postgres proof, the warm-up and frontend-unchanged checks) wait for the dry run. Before that, 2026-09-26T02:49:49Z, U12's research recorded as W140. Before that, 2026-09-26T02:25:20Z, U11 DONE. `tasks/tower-plan/U11-ledger-topic.md` is complete (P, R, G, the mutation step M with M1 to M13 and their reverts, Orchestrator gates 1 to 19, no placeholder), dry-run on scratch branch `run3-u11` (base `f86a7f9`, P `a6315b8`, R `0f599fd`, G `56fd822`) and replayed once from the final text with identical trees and identical mutant failures (`run3-u11b`, P `4548f6b`, R `0f3ae9d`, G `9167f59`): P 119 passed; R 5 runner, 37 websocket and 1 kit contract failures with the named messages; G 123, 132 and 74 passed; all thirteen mutants killed, each revert `lines=0`; gates tsc, titles `added=1` (the mock's LEDGER case), tower 230, lint the 8-error set equal to U10's, knip equal to U10's but for one shifted line, headless-tower 85, full pytest `8438 passed, 2 skipped, 26 deselected`, ruff clean, deploy import `False False` before and `True True` after (W138, W139). Added this step: PR162 to PR186, PD69 to PD77, RK4 reworded, W137 to W139. No departure: the design sets no P4 commit count (PD69). Before that, 2026-09-26T02:04:30Z, the U11 brief written with its expectations as placeholders, since filled. Before that, 2026-09-26T01:07:39Z, U11's research recorded as W137; nothing else for U11 is on disk yet (no brief, no PR or PD rows, departure 18 not written, RK4 not reworded). Before that, 2026-09-26T00:39:20Z, U10 DONE. `tasks/tower-plan/U10-ledger-history.md` is complete (R, G, Orchestrator gates 1 to 17, no placeholder), dry-run on scratch branch `run3-u10` (base `321cb00`, R `bdeb93c`, G `f86a7f9`) and replayed twice from the final text with identical trees (`run3-u10b`, `run3-u10c`): R 6 pytest and 1 kit contract failures with the named messages; G 71 and 73 passed; G adds lines only; gates tsc, titles `added=1` (the ledger's row-key case), tower 230, lint the 8-error set, knip equal to U08's, headless-tower 85, full pytest `8429 passed, 2 skipped, 26 deselected`, ruff clean (W135, W136). Added this step: PR129 to PR161, PD61 to PD68, W135, W136. Before that, 2026-09-26T00:36:04Z, U10's Premises, Decisions and W135 written while the gate job ran. Before that, 2026-09-26T00:25:38Z, `tasks/tower-plan/U10-ledger-history.md` written with R and G's edit blocks and commit messages; its Run-step expectations and Orchestrator gates are the literal placeholders `MEASURED-R2` to `MEASURED-GATES` until the dry run fills them, so it is NOT dispatchable yet. Before that, 2026-09-26T00:15:07Z, U10's research recorded as W134. Before that, 2026-09-26T00:05:55Z, U09 DONE. `tasks/tower-plan/U09-mech-directives-wire.md` is complete (R, G, Orchestrator gates 1 to 16, no placeholder), dry-run on scratch branch `run3-u09` (base `908da3b`, R `6822e5a`, G `321cb00`): R 3 pytest and 1 kit contract failures with the named messages; G 88 and 100 passed; the mock's old fields identical on 629 rows; gates tsc, titles IDENTICAL against U08's report, tower 230, lint the 8-error set, knip equal to U08's, headless-tower 85, full pytest `8424 passed, 2 skipped, 26 deselected`, ruff clean (W131 to W133). Added this step: departure 17, PR104 to PR128, PD54 to PD60, RK11 reworded, W131 to W133. Before that, 2026-09-25T23:35:54Z, U08 DONE. `tasks/tower-plan/U08-intel-removal.md` is complete (R, G, H, Orchestrator gates 1 to 19, no placeholder), dry-run on scratch branch `run3-u08` (base `abc7f3f`, R `705c8b1`, G `24ee3d7`, H `908da3b`; H's first commit `dfe0d5f` was redone for the screenshot placement, W129): R 6 failed 14 passed; G's grep four lines; H 85 headless checks, p3 and u3 OK; tsc, titles (`missing=219 added=4`, grouped by the new `tasks/tower-plan/missing-by-file.mjs`), tower 230 passed, lint the 8-error set, knip W20's sets (W126, W128 to W130). The background gate job `bm2z93227` finished (times in scratchpad `u08-gates-times.txt`). Added this step: departures 15 and 16, CONTRACT check 4 amended, RK7 reworded, PR87 to PR103, PD47 to PD53, W122 to W130 (W123 and W125 marked where superseded). Before that, 2026-09-25T23:14:12Z, R and G written and dry-run, CONTRACT departure 15 and check 4 amended. Before that, 2026-09-25T22:52:22Z, U07 DONE. `tasks/tower-plan/U07-intel-redirect.md` is complete (R, G, Orchestrator gates 1 to 9, no placeholder), dry-run on scratch branch `run3-u07` (base `14dac96`, R `8a37d67`, G `abc7f3f`): edge test 4 failed 6 passed at R, 10 passed at G; adapt order measured; N1 to N5 killed; smoke both paths; full run `8423 passed, 2 skipped, 26 deselected`, ruff clean (W117 to W121). Added this step: departure 14 (TO6 as two top-level redirs), PR78 to PR86, PD43 to PD46, RK3 reworded. Before that, 2026-09-25T22:36:47Z, U06 DONE. `tasks/tower-plan/U06-hosting.md` is complete (R, G, Orchestrator gates 1 to 12, no placeholder) and dry-run twice on scratch `towerdry/`: branch `run3-u06` (R `2c0069c`, G `7ffede9`, edge test at `tests/e2e/`, superseded) and branch `run3-u06b` (base `3a80ccd`, R `2ed33fa`, G `ef3199a`, edge test at `tests/integration/`), with the full run at `ef3199a` `8419 passed, 2 skipped, 26 deselected` and ruff clean (W115), and M1 to M6 killed (W110, W115). On disk: this block; CONTRACT (unfrozen; Departures 1-13, 13 added for U06; gates G1-G4; deliverables 1-7, deliverable 3 and check 3 amended for U06); Premises PR1-PR77; Decisions PD1-PD42; Unit map with the protocol (step 5's frontend-gate skip and the batch-end `Dnnn` step added); Risks and escalation RK1-RK11 (RK1 reworded); Working notes W1-W116. Prose fixed in U04, U05 and this plan (W116). In tasks/tower-plan/: check.mjs, titles.mjs, kit-move.mjs, kit-manifest.json, apply-edits.mjs, commit-step.mjs, U00-rules.md, and briefs U01 to U06 (all dry-run on scratch)
TOOLS: run 5 (the xhigh continuation after run 4 died on the account limit): PowerShell answered `git rev-parse HEAD` = 2a46baf943c9f1243d3860360b9ffbba766b44a2 at 2026-09-26T23:03:07Z (Bash not used for it), then 97eae551 at 23:42:36Z and 56dfa1a4606eda0dc670817d86fb1b2859a916bd at 23:49:59Z (15 `(screen)` commits since `2a46baf9` touch `scripts/` and `tests/scripts/` only, W153; `git log --oneline 97eae551..HEAD` over the product paths counts 0), and 64529918b091001e26b491af0f66085c9bc7255a at 23:15:41Z (other sessions' `tasks(...)` commits; `git log --oneline 2a46baf9..HEAD -- src tests frontend alembic scripts deploy config skills services` counts 0). Run 4 (the xhigh continuation after run 3 stopped on the weekly limit): Bash returned empty on `git rev-parse HEAD`; PowerShell answered 507a65cf2e31946c56dd822cec52a731f5b206f2 at 2026-09-26T19:35:44Z (after a6c04d00 at 19:14:36Z and 01c4d6c5ae73f3711d68e9fa632a04a202309559 at 19:24:34Z, all other sessions' `tasks(...)` commits; `git log --oneline f1a84682..HEAD -- src frontend config skills alembic services deploy` counts 0), 543a32df2a96bdab45040cffb318b6fb06f11630 at 2026-09-26T18:03:32Z, 4b31c1d2bca71a6add86e395fee8ceb4d67336d5 at 18:58:46Z and f1a8468253b50390d5caec65f51e9c8caece654a at 19:09:19Z (`git log --oneline 4b31c1d2..HEAD -- src tests frontend alembic scripts deploy config skills` counts 0), 2e95c89cf776dd6cb82aded6ef7ea8c1aab9d2b9 at 18:19:04Z and 82f85c9d8c33d9f3f069ecb3c007b126e97c8e95 at 18:25:33Z (other sessions' commits; `git log --oneline 543a32df..HEAD -- src tests frontend alembic scripts deploy` counts 0) (`543a32df` is another session's `tasks(screen)` commit on top of `c6ae922b`, touching `tasks/combination-ideas-2026-09-24.md`, `tasks/first-screen-2026-09-25.md` and `tasks/operator-rulings.md` only; `git log c6ae922b..HEAD -- src tests frontend alembic scripts deploy` counts 0). Run 1: PowerShell answered `git rev-parse HEAD` = 0eba24bb8aead90fc2bdd22b4c2daa4a5dfead89 at 2026-09-25T16:43Z, 27acda26 at 17:20Z, 6671fc1f at 17:43Z through 19:19Z (docs and task files only between; `git log 0eba24bb..HEAD -- frontend src tests scripts deploy` counts 0); Bash returned empty on the same command (not trusted). Run 2: Bash returned empty again; PowerShell answered 67081e5aeedb860fb7780cb42785c8506aa80c84 at 2026-09-25T20:34:09Z and again at 20:54:21Z. Run 3: Bash returned empty; PowerShell answered a04532e9bb15eae919d69547e75daf9902bb77f6 at 2026-09-25T21:30:06Z
DECIDED: alert row written in MonitoringService._send_monitoring_alert (W24); system_metrics domain requires component and metric_name (W25); LEDGER event GateDecisionLogged in episodes/ledger.py (W27); check runner (W46); layers L0-L5 (W47, counts W57); setup.ts include (W48); tsconfig.kit.json at L0 (W49); ESLint regex boundaries (W50, W64); knip project globs only, no entry list (W51, W92); P1 CSS adapt (W52); Popover stays terminal (W55); apply-edits (W60); guard in P1 (W61); commit-step and docs mode (W62); U03 one dispatch (W66); no kit env.d.ts (W67); title report per project from P1 (W79, W93); top bar found by name (W91); U05's shape (PD25-PD33); U06's shape, two commits, harness file, `$Spas` table, advisory Tower smoke, edge test medium in `tests/integration/`, no frontend gates, Vale R/G comparison (PD34-PD41); `Dnnn` rows the orchestrator's (PD42, W113); U07's shape, TO6 as two top-level redirs (departure 14), four edge-test paths, smoke extended with two redirects and `/gc/chart`, no frontend or Vale gates (PD43-PD46); U08's shape, three commits R/G/H, TOWER link as a plain `<a>` in INTEL's slot, the Intel grep four lines (departure 15), the freeze check as a tree diff with U08 dispatched after batch 1's landing (departure 16), missing titles grouped by file, the moved headless checks after Tower's CASE screenshots, no pytest, ruff or Vale for U08 (PD47-PD53); U09's shape, R the contract with the Python tests, G the code and the mock, the kit's types untouched (departure 17), the guard parametrized, TD9's ten fields only, `rules_fired` passed through as a string, the mock's new fields drawn from nothing, no version bump, headless-tower among the gates, no Python warm-up, the deploy check an import (PD54-PD60); U10's shape, R the contract with the Python fixture and a new test file, G the normalizer, the `DOMAINS` entry, the kit's name and the mock, the stamp `at` shipped as `ts` and used as the cursor, the fifteen stored fields only, `pg` with `optional` keying and `product_stamped`, no `_WIRE_COLUMNS`, `params` or `RETENTION_DAYS` entry, a shared `ledgerFields` and `LEDGER_CASES` in `fixtures/events.ts` for U11 to reuse, no byte-budget, live-parity or mock-consistency test, no version bump, PD60's gates with the title report expected at `added=1` (PD61-PD68); U11's shape, three commits P/R/G plus the mutation step M (P moves the runner's import so R collects), every gate decision published last in `_flush_ledger`'s `try` with no guard, the ledger's own instrument and half-life, the frame built by `gate_decision_to_row_dict` with `at` sent as `ts`, a replay ring of 50 in `_HISTORY_TYPES`, the kit's `LedgerEvent` and the mock's fixture with no `SLOW_EVENTS` or latest-frame change (superseding PD24's LEDGER half), no version bump, thirteen mutants at the observed seams, PD68's gates plus the mutation report, knip against U10's with one shifted line, and the deploy import `True True` (PD69-PD77); U12's shape, two commits R/G plus the mutation step M with no prefactor (R reaches the model inside test bodies), migration `0048_monitoring_alerts.py` on 0047 creating a plain seven-column `monitoring_alerts` (`id`, `at`, `instrument` the root, `severity`, `rule` NOT NULL, `value` nullable DOUBLE PRECISION, `message`) with one index `(instrument, at)` in the migration only, the downgrade one `DROP TABLE`, no `sent_to`, `created_at`, `shared`, threshold, CHECK, hypertable or retention, the tests on `episodes.ddl_reader` plus a chain-head test and the `PREEXISTING_MIGRATION_TABLES` entry, six mutants at the table's shape, and gates with the online migration proof through `env.py`, the re-globs before dispatch and landing, and no frontend gates, Vale, `npm ci` or warm-up (PD78-PD86); U13's shape, three commits P/R/G plus the mutation step M (P threads keyword-only `rule`, `value` and `at` with no defaults through `_safe_alert`, `_deliver_alert` and `_send_monitoring_alert`, and edits one test ACT), the row queued by `_record_alert` on the service's own recorder writer after rendering and before the broadcast, `"monitoring_alerts": MonitoringAlertModel` in `_TABLES`, `instrument` the service's own root, the message the unrendered text, rule names `state_key`, `feed.reconnect_rate`, `indicator.reset` and `options.pipeline_duration_ms`, ten tests in a new file through the service's entry points with the module logger patched, fourteen mutants, and gates with the image import and a rows-at-least-logged-alerts check after the deploy, no frontend gates, Vale, `npm ci` or warm-up (PD87-PD93); U14's shape, two commits R/G in PD61's shape with no prefactor, the stamp `at` shipped as `ts` and used as the cursor, the six stored fields only (no `id`, no `sent_to`), `pg` keyed `product` with no `product_stamped`, `_WIRE_COLUMNS`, `params` or `RETENTION_DAYS` entry and the default cap, a shared `alertFields` and eight `ALERT_CASES` in `fixtures/events.ts` for U15 to reuse, three tests in a new file, no version bump, no mutation routine, PD68's gates against U11's reports with the title report at `added=1`, `npm ci` and the warm-up but no Python warm-up (PD94-PD101); the protocol's warm-up uncapped first, then confirmed through `check.mjs` (PD102); a `TIMEOUT` after a passing summary rerun by the orchestrator and re-dispatched once (PD103); TO12, TO13 and 2.11 rows 7 and 16 ruled as recommended on 2026-09-26 (`tasks/operator-rulings.md`, "2026-09-26, the Tower plan's four open decisions go with my recommendations", `cf75f408`; the operator went with recommendations, D298), so G1 to G4 are satisfied: TO12's edits, and U15's publish with them, go to DeepSeek through Cline as single-concern units with a red test and the batch review before their deploy; TO13's three landing batches on `tower/integration`, P5 in the third; P7 builds nothing here; row 7 binds the automated desk's plan; P5's four briefs (U18 to U21) are written in this plan by run 4, after U15 to U17 (the orchestrator's scope delta of 2026-09-26)
OPEN: 2026-09-27T00:44:18Z, run 5. U17's research is on disk as W156; nothing else for U17 is. Next: PR344 onward under `### Monitor page (U17)`, PD125 onward, the unit-map row, the brief `tasks/tower-plan/U17-monitor-page.md`, its dry run on scratch branch `run3-u17` cut at `3af8896`, its replay; then P5's U18 to U21; then STATUS complete. [Superseded 00:44:18Z: "2026-09-27T00:27:42Z, run 5. U16 is done (W154, W155). Next: U17, the MONITOR page, researched from scratch `towerdry/` at `3af8896` (U16's G): its W note (W156), Premises from PR344 under a new `### Monitor page (U17)` heading, Decisions from PD125, the unit-map row, then the brief `tasks/tower-plan/U17-monitor-page.md` and its dry run on scratch branch `run3-u17` cut at `3af8896`, then its replay; then P5's U18 to U21; then STATUS complete."] [Superseded 00:27:42Z: "2026-09-27T00:25:56Z, run 5. The U16 replay has finished (`all-end` 00:22:58Z): scratch branch `run3-u16b` in worktree `scratchpad/u16replay`, R `12dae1a`, G `47ab97c`; the sensitivity checks S1 to S5 ran there (`scratchpad/u16b-sens.txt`, all five killed, each revert 0 status lines). None of it is written into the plan yet: no W155, no PR340 onward, gate 2 still `MEASURE-REPLAY`, the planner note still at the top of the brief. Next: those four, then U16 DONE; then U17, U18 to U21, STATUS complete."] [Superseded 00:25:56Z: "2026-09-27T00:21:10Z, run 5. RUNNING: the U16 replay, background job `bt1rrwkvh`, `scratchpad/u16-replay.ps1` (worktree `scratchpad/u16replay` on branch `run3-u16b` cut from towerdry's `d53e099`, the main tree's brief copied in, `npm ci`, the uncapped warm-up and `check.mjs` confirmation, then `u16-run.ps1 -tag b`); its log is `scratchpad/u16b-prep-times.txt` and it has finished when that file prints `all-end`. U16's dry run is recorded (W154, PR332 to PR339) and its brief filled but for `MEASURE-REPLAY`. Next: the replay on a fresh worktree `scratchpad/u16replay` (branch `run3-u16b` at `d53e099`) with the sensitivity checks S1 to S5 there (W155), then gate 2 filled and the planner note removed; then U17, U18 to U21, STATUS complete."] [Superseded 00:20:13Z: "2026-09-27T00:14:57Z, run 5. U16's dry run is committed (`run3-u16`, R `2da447e`, G `3af8896`) and its brief filled but for `MEASURE-REPLAY` and `MEASURE-PYTEST`. Next: read `scratchpad/u16a-pytest.txt` when `u16a-gates-times.txt` prints `end`, fill gate 9, write W154 and PR332 onward, add U16's row (+8) to protocol step 5's table, then the replay on a fresh worktree `scratchpad/u16replay` (branch `run3-u16b` at `d53e099`) with the sensitivity checks S1 to S5 there (W155); then U17, U18 to U21, STATUS complete."] [Superseded 00:14:57Z: "2026-09-27T00:06:25Z, run 5. U16's brief is on disk with `MEASURE` placeholders (not dispatchable). Next: its dry run on scratch branch `run3-u16` cut at `d53e099` (`scratchpad/u16-run.ps1 -tag a`, then `u16-gates.ps1`), filling the placeholders (W154), then its replay (W155); then U17, U18 to U21, STATUS complete."] [Superseded 00:06:25Z: "2026-09-27T00:01:48Z, run 5. U16's W153, PR317 to PR331, PD115 to PD124 and protocol step 5's PD123 revision are on disk; there is no U16 brief and no `run3-u16` branch. Next: the brief `tasks/tower-plan/U16-metrics-history.md`, its dry run on scratch branch `run3-u16` cut at `d53e099`, then its replay; then U17, U18 to U21, STATUS complete."] [Superseded 00:00:17Z: "2026-09-26T23:52:06Z, run 5. U16's research is on disk as W153; nothing else for U16 is (no PR317 or PD115 onward, no protocol change, no brief, no `run3-u16` branch), and PD123, which W153 cites, isn't written yet. Next: PR317 onward under `### Metrics history (U16)`, PD115 onward, protocol step 5 made relative (PD123), the brief `tasks/tower-plan/U16-metrics-history.md`, its dry run on scratch branch `run3-u16` cut at `d53e099`, then its replay; then U17, U18 to U21, STATUS complete."] [Superseded 23:52:06Z: "2026-09-26T23:18:41Z, run 5. U15 is done (W151, W152). Next: U16, the `system_metrics` history domain (PD22, W25), researched from scratch `towerdry/` at `d53e099` (U15's G): its W note (W153), Premises from PR317 under a new `### Metrics history (U16)` heading, Decisions from PD115, then the brief `tasks/tower-plan/U16-metrics-history.md` and its dry run on scratch branch `run3-u16` cut at `d53e099`, then its replay; then U17, U18 to U21, STATUS complete."] [Superseded 23:18:41Z: "2026-09-26T23:05:27Z, run 5. Next: W151 from run 4's scratch outputs, U15's gate 11 filled, then the replay W152 in a fresh worktree at `5d920c4`, whose trees decide whether `d118979`, `e69f727` and `d53e099` stand; then U16, U17, U18 to U21, STATUS complete."] [Superseded 23:05:27Z: "2026-09-26T20:11:17Z, run 4. The U15 brief is on disk with `MEASURE` placeholders (not dispatchable). Next: its dry run on scratch branch `run3-u15` cut at `5d920c4`, filling the placeholders (W151), then its replay (W152); then U16, U17, and P5's U18 to U21 (read TO1 and section 4's P5 in `tasks/tower-design-2026-09-11.md` first); then STATUS complete."] [Superseded 20:11:17Z: "2026-09-26T20:01:16Z, run 4. U15's Premises (PR280 to PR305), Decisions (PD104 to PD114), unit-map row, Risks paragraph, RK13 and W150 are on disk; PR51, PR52 and PR177 are marked. No U15 brief yet. Next: the brief `tasks/tower-plan/U15-alert-topic.md` and its dry run on scratch branch `run3-u15` cut at `5d920c4` (W151), then its replay; then U16, U17, and P5's U18 to U21 (read TO1 and section 4's P5 in `tasks/tower-design-2026-09-11.md` first); then STATUS complete."] [Superseded 20:01:16Z: "2026-09-26T19:40:26Z, run 4. The operator's rulings of 2026-09-26 are recorded in the CONTRACT (G1 to G4 satisfied, deliverable 7 and check 7 amended) and in DECIDED; PR280 (the ruling's evidence) and PD104 (cited by G3) are NOT on disk yet, and PR51, PR52 and PR177 are not yet marked expired [since marked]. U15's research is on disk as W149; nothing else for U15 is (no PR or PD rows, no unit-map or Risks change, no brief). Next: PR280 onward under a new `### Alert topic (U15)` heading, Decisions from PD104, the unit-map rows (U15, and U18 to U21 once written), RK13, then the brief `tasks/tower-plan/U15-alert-topic.md` and its dry run on scratch branch `run3-u15` cut at `5d920c4`; then U16, U17, and P5's U18 to U21 (read TO1 and section 4's P5 in `tasks/tower-design-2026-09-11.md` first); then STATUS complete."] [Superseded 19:40:26Z: "2026-09-26T19:38:58Z, run 4. U15's research is on disk as W149; nothing else for U15 is (no PR or PD rows, no G3 amendment, no unit-map or Risks change, no brief). Next: Premises from PR280 under a new `### Alert topic (U15)` heading, Decisions from PD104, the G3 amendment naming U15, the unit-map row and RK13 for a publish on the alert path, then the brief `tasks/tower-plan/U15-alert-topic.md` and its dry run on scratch branch `run3-u15` cut at `5d920c4`; then U16 and U17."] [Superseded 19:38:58Z: "2026-09-26T19:09:19Z, run 4. U14 is done (W147, W148). Next: U15, the MONITORING_ALERT topic, researched from scratch `towerdry/` at `5d920c4` (U14's G): its W note (W149), Premises from PR280 under a new `### Alert topic (U15)` heading, Decisions from PD104, the unit-map row and a Risks row for a publish on the alert path, then the brief `tasks/tower-plan/U15-alert-topic.md` and its dry run on scratch branch `run3-u15` cut at `5d920c4`; then U16 and U17."] [Superseded 19:09:19Z: "2026-09-26T18:25:33Z, run 4. U14's Premises (PR247 to PR272) and Decisions (PD94 to PD101) are on disk; the live stack is stopped (PR264). Next: W146 (the row-size and capture measurements), then the brief `tasks/tower-plan/U14-alerts-history.md` and its dry run on scratch branch `run3-u14` cut at `c30bc86`."] [Superseded 18:25:33Z: "2026-09-26T18:09:27Z, run 4. U13's gate 13 is corrected (W145). On disk from run 3 beyond the superseded line below: PR247 to PR260 under Premises `### Alerts history (U14)`. The live stack is stopped (PR264), so no live read is possible this run. Next: U14's Decisions PD94 onward under Decisions `### Alerts history (U14)` (not yet written), then the brief `tasks/tower-plan/U14-alerts-history.md` and its dry run on scratch branch `run3-u14` cut at `c30bc86`."] [Superseded 18:09:27Z: "2026-09-26T18:07:38Z, run 4 started. Nothing of run 4's is on disk yet. Next: U13's gate 13."] [Superseded 18:07:38Z: "2026-09-26T04:19:09Z: U14's research is recorded as W144; no PR or PD rows and no brief for U14 are on disk yet. Next: PR247 onward under a new `### Alerts history (U14)` Premises heading, PD94 onward under `### Alerts history (U14)` Decisions, then the brief `tasks/tower-plan/U14-alerts-history.md` and its dry run on scratch branch `run3-u14` cut at `c30bc86`."] [Superseded 04:19:09Z: "2026-09-26T04:05:11Z: U13 is done (W143). Next: U14, the `monitoring_alerts` history domain keyed `product`, researched and written from scratch branch `run3-u13` at `c30bc86` (make a new branch `run3-u14` there; scratch holds twelve untracked files, the U04 to U13 briefs, `U12-migration-proof.ps1` and `missing-by-file.mjs`), then U15 (the MONITORING_ALERT topic; PD24's topic half is U15's to decide), U16 (the `system_metrics` domain requiring `component` and `metric_name`, W25), U17 (the MONITOR page, "Sent to" derived from severity)."] [Superseded 04:05:11Z: "2026-09-26T03:50:14Z: U13's research (W142), Premises (PR221 to PR235), Decisions (PD87 to PD93) and the draft brief are on disk; RK5 not reworded, and the dry-run rows (PR236 onward, W143) not written. (The stamp `03:47Z` this line carried before was typed, not pasted, and was later than the clock at the time; this one is pasted.) Next: the dry run on scratch branch `run3-u13` cut at `0e99fde`, with a copy of the brief in `towerdry/tasks/tower-plan/`."] Run 3 order: (5) briefs U14 to U17 (U13 done), each dry-run on scratch `towerdry/` before the next; (6) STATUS complete. [Done at 04:05:11Z, W143: "U13 is next, from scratch branch `run3-u12` at `0e99fde` ... it decides the writer, the rule names at the three `_safe_alert` sites, and the message, from W140's seams."] [Superseded 19:40:26Z: "G3/TO12 is still unruled (PR177), so U11 and every G3 unit stays gated at dispatch." TO12, TO13 and 2.11 rows 7 and 16 were ruled on 2026-09-26 (PR280), so G1 to G4 are satisfied.] Backend units follow PD54's shape and RK11's wording: the red commit carries the contract entry with the Python tests that pin it, the green commit the code and the kit's mock. W103 is an incident to report: a no-op write to the main tree's `frontend/src/theme/uiScale.cssContract.test.ts` (bytes unchanged)
```

## CONTRACT

**FROZEN:** YYYY-MM-DD

Eight phases, P0 to P7, built from `tasks/tower-design-2026-09-11.md` (cited at `0eba24bb`). Unit
ids are dispatch order; the unit map below the Decisions gives each unit's phase, gate, batch and
brief.

### Departures from the design, flagged first

1. **The leg's command cap is 30,000 ms, not 120,000 ms.** The design at `0eba24bb` said 120,000 ms
   in section 6 item 8 (`:716`), the section 8 risk row (`:769`) and F19 (`:168`). The operator's
   ruling of 2026-09-25 moved implementation to Cline, which kills a command at 30,000 ms with no
   flag to raise it. `934c4a12` has since brought the design into line (W56). Every implementer
   command in this plan was timed under 25,000 ms, and everything else is an orchestrator step (W43
   to W45).
2. **TD9 item 3: the alert row is written in `MonitoringService._send_monitoring_alert`, not in
   `TelegramBot.broadcast_monitoring`.** `broadcast_monitoring` receives rendered text with no
   severity or rule id, and seven callers that aren't alerts reach it (start, stop, heartbeat, the
   attempts digest, two `main.py` sites); the threshold path holds rule, value, severity and message
   in `_evaluate_thresholds` (W24).
3. **Section 5.1: `Popover` stays in the terminal.** No kit or Intel file imports it, so it isn't in
   the kit's closure and P5's kit unit leaves it out (W55).
4. **TD3: no separate Tower node tsconfig, and no `paths` in `tsconfig.kit.json`.** Tower's
   `vite.config.ts` joins the existing `tsconfig.node.json` include (four options repeated for one
   file bought nothing), and the kit never imports itself through the alias (W49, W74).
5. **P0's and P1's lint and knip gates are "the baseline set, unchanged", not exit 0.** Both exit 1
   on `0eba24bb` (8 lint errors; knip 1 file, 23 exports, 7 types, 1 hint; W20). The P1 copy
   duplicates four of the lint errors, so lint is 12 errors from P1 until P3 removes the terminal's
   copy (W72).
6. **P1's order is copy, configuration, shell, then adapt**, where the design lists the scaffold
   first. `tsconfig.tower.json` can't exist before a file it includes (TS18003, W33), the shell's
   routes import the copied pages, and a copy commit can be verified blob for blob only when
   nothing else is in it (W71).
7. **TD10's "each walk asserts at least one file" lands in P1**, in the commit that adds Tower's
   root, because P0 edits no assert (TD13, W61).
8. **TO6's redirect is its own commit in P3, landed before the removal**, where section 5.6 puts it
   "in P3's commit". TO12's recommendation makes each Caddyfile edit a single-concern unit, and the
   order is safe: once P2 is confirmed, a redirect to Tower while the terminal still carries Intel
   loses nothing.
9. **Tower v1's rail has no SETTINGS and no tab for an unbuilt page.** TO7 puts SETTINGS at the
   bottom beside TERMINAL; v1 needs no settings page, because the theme and UI scale persist in
   same-origin `localStorage` that the terminal's settings already write (W54), and a tab that
   opens nothing is a defect.
10. **P0's headless gate is "the same pass set", not "headless checks green"** (design `:384`). Seven
    of the twenty headless scripts already fail on an unchanged copy of `0eba24bb`, and each prints
    the same failed assertions before and after P0 (W75). So P0 passes when the 13 that pass keep
    passing and the seven print the same failed-assertion lines. p12's Intel surface moves to
    `headless-tower.mjs` in P1; the other six are a work-inventory row, not a Tower unit.
11. **Headless runs happen in the unit's worktree, by the orchestrating session, not in the main
    tree** (TD12, design `:355`). Each script starts its own Vite server from the `frontend/` it
    sits in, on its own fixed port (`headless-p12.mjs:16-33`), and all twenty ran in a separate copy
    with its own `node_modules` (W75). A run in the main tree would test whatever another session
    has there, not the unit. The rule's point, that the implementer never runs one, stands.
12. **Tower's Vite config defines no `__APP_VERSION__` and reads no `package.json`** (TD3 says "the
    same define as the terminal"). Only the terminal's `SettingsPage.tsx:337` reads it (W32), so in
    Tower the define would be dead configuration (W81).
13. **P2 is two commits, and its Caddy proof runs in a throwaway container** (design `:290`,
    `:296`, `:394`, `:704`). The design's "one commit" is kept for what it protects (F8, `:774`):
    the Caddyfile, compose, `deploy.ps1`, `.gitignore` and `AGENTS.md` changes land together in G.
    A red commit of U06's two tests comes before it, because red before green binds a behaviour
    change, and it changes nothing that runs. "`caddy adapt` in the running image" becomes `caddy
    adapt --validate` in a `--rm` container of the image the live caddy runs (the same digest,
    PR77), which also loads the modules, and never touches the live container (W106, W108, W114).
14. **TO6's redirects are two top-level `redir` lines, not a `route` block** (design `:690-701`).
    The design chose `route` because "Caddy's default directive order puts `route` ahead of every
    `handle`" (`:700-701`); in the pinned image it sorts after them. Adapted beside TD5's block, the
    design's `route` lands after the catch-all `handle`, whose `file_server` answers first, so the
    four Intel paths of U07's edge test answered 200 with the terminal's page (PR78, PR79). Two
    `redir` lines with named `path_regexp` matchers sort before `encode` and every `handle`, in the
    order written, so the specialists rule still runs first (PR80, W117). As in P2 (departure 13),
    U07 is a red commit of its edge test and then the redirect commit, and the proof is `caddy adapt
    --validate` in a throwaway container of the pinned image with the edge test, not `caddy adapt`
    in the running image (`:704`).
15. **P3's Intel grep prints four lines, not two** (design `:387`). The red test TD11 asks for pins
    "no Intel route" by asking the terminal for the two retired paths, and pins the rail by asserting
    INTEL is gone from it; both lines name the word. So `git grep -i intel -- frontend/src
    frontend/packages` prints the two GPU lines and two lines of `frontend/src/app/router.test.tsx`,
    and nothing else (PR87, W126).
16. **The freeze check compares the Intel folder's tree on `main` with `tower/integration`'s, and
    doesn't count commits** (design `:272`). TD14 lands the copy on `main` as a new commit, so the
    design's `<copy-sha>..HEAD` can't see an edit another session landed in the folder before that
    landing, and one in a file P0 doesn't move lands beside P0 without a conflict. `git diff
    --name-only tower/integration main -- frontend/src/features/intel` lists every such edit, before
    or after the copy, once batch 1 has landed, so U08 is dispatched after batch 1's landing and the
    check runs again before batch 2's (PR88 to PR90, W127). CONTRACT check 4's "prints 0" is the
    count of that list.
17. **TD9 item 1 changes the kit's mock, not `types/history.ts`** (design `:325`). That file lists
    the domain names and types a history row as `Record<string, unknown>`, with no column of any
    domain, so the frontend side of the change is the mock's `mech_directives` builder, whose rows
    the kit's contract test holds to the contract's field list key for key (PR104, PR105, W131).

### Tower v1's pages

- **Built by this plan:** CASE (`/tower/:product/case`, P1), SPECS (`/tower/:product/specialists`,
  P1), MONITOR (`/tower/:product/monitor`, P6), and the TERMINAL link at the rail's foot (TO10, P1).
  CASE and SPECS are redesigned in P5 (G1, satisfied 2026-09-26).
- **JOURNAL:** not in this plan. No phase P0 to P7 builds it (W29), and what it scores, its
  checklist and its sizing are 2.11 rows 10, 12 and 13 of `tasks/tower-autodesk-2026-09-23.md`,
  none ruled.
- **CHAT:** not in this plan. 2.10 row 9 puts it after its provider, data and cost are ruled (2.11
  row 11).
- **LIBRARY, PERF and SIGNALS:** the automated desk, not in this plan: 2.11 row 16 was ruled as
  recommended on 2026-09-26 ("the automated desk once n exists"). PERF is P7, which builds nothing
  here (G2).
- **SETTINGS and top-bar prices:** not in v1 (departure 9; prices need PRICE_TICK for inactive
  products, which only the terminal's peek subscribes, W12).

### Gates, each written as the step it becomes

All four gates were satisfied on 2026-09-26, when the operator went with the recommendation on TO12,
TO13 and 2.11 rows 7 and 16 (`tasks/operator-rulings.md`, "2026-09-26, the Tower plan's four open
decisions go with my recommendations", committed at `cf75f408`; D298 applies, since the operator
took recommendations). Each gate below now states what the ruling makes its step. None of them is a
go for product code: dispatch still waits for a go in words once the plan is complete.

- **G1, P5 (U18 to U21): satisfied 2026-09-26.** 2.11 row 16 was ruled as recommended ("the
  discretionary desk and the kit"), so P5's four briefs are written in this plan by run 4, as the
  unit map names them, and U18 to U21 dispatch like every other unit. [Superseded run 4, 2026-09-26:
  "STOP unless 2.11 row 16 is ruled. If it is ruled as recommended, the orchestrator dispatches
  `opus-planner` (one phase) to revise this plan with P5's four briefs ... Any other ruling sends
  the plan back for a revision of P5 itself." The orchestrator's scope delta of 2026-09-26 moved the
  briefs into this run.]
- **G2, P7: satisfied 2026-09-26.** Row 16 was ruled as recommended, so P7 builds nothing in this
  plan: PERF belongs to the automated desk, which follows once n exists (design `:393-394`), and
  gets its own plan then. Row 7 (one performance definition, the offline scorer as the instrument
  of record) binds that plan, not this one.
- **G3, the dispatch of U06, U07, U11, U13 and U15: satisfied 2026-09-26.** TO12 was ruled as
  recommended: the 2026-09-23 routing supersedes the 2026-09-12 split. The Caddyfile, compose and
  `deploy.ps1` edits (U06), the Intel redirect (U07), the publish hook in `_flush_ledger` (U11) and
  the alert write (U13) each go to DeepSeek through Cline as their own single-concern unit with a
  red test, and the batch review runs before the deploy that carries them; `opus-implementer` isn't
  used. U15's publish on the alert path is the same kind of edit and is held to the same terms
  (PD104). [Amended run 4, 2026-09-26: U15 added to the list, and "STOP unless TO12 is ruled"
  replaced by the ruling.]
- **G4, landing on `main`: satisfied 2026-09-26.** TO13 was ruled as recommended: units chain on
  the integration branch `tower/integration` and land on `main` in three batches, each after one
  `opus-code-reviewer` review at `high` over its range: batch 1 is U01 to U06 before the first
  deploy, batch 2 is U07 to U17 before the second, and the sprint close covers the rest, P5
  included. A second blind leg runs only if the operator asks. Building units in worktrees never
  waited for G4.

### Deliverables

1. **P0, the kit (U01 to U03):** the three inversions, P0a's configuration, and the 110 moves of
   `tasks/tower-plan/kit-manifest.json` into `frontend/packages/kit/src/`, one layer per commit,
   with `frontend/DESIGN.md`'s paths moved.
2. **P1, Tower (U04, U05):** the 48 Intel files copied to `frontend/apps/tower/src/case/`; Tower's
   Vite, TypeScript, Vitest, ESLint and knip configuration and its `dev:tower` and `build:tower`
   scripts; its shell with `basename="/tower"`, routes `/:product/case` and `/:product/specialists`,
   `/` to `/gc/case`, the rail and the TERMINAL link; the adapt commits (CASE and SPECS labels and
   links, 20 declarations at `var(--fs6)`, the stylesheet walk's third root and its per-root guard);
   and `frontend/scripts/headless-tower.mjs`.
3. **P2, hosting (U06), a red commit of its two tests, then one commit** (departure 13) holding the
   Caddy Tower block, the compose mount, `deploy.ps1` building, swapping, and rolling back both apps
   and smoking three paths, the two `.gitignore` lines, and the two `AGENTS.md` edits: the
   `frontend/dist` bullet under "Premise traps" and the "Seven paths go live" sentence.
4. **P3, the removal (U07, U08):** the TO6 redirects; the red shell tests; Intel removed from the
   terminal with the TOWER link in its rail slot, the kit comments reworded, and the six headless
   scripts updated.
5. **P4, the backend reads (U09 to U11):** `_WIRE_COLUMNS["mech_directives"]`; the
   `ledger_gate_decisions` history domain; the LEDGER topic published from `_flush_ledger`.
6. **P6, MONITOR (U12 to U17):** the alerts table in the next free migration; its write in
   `_send_monitoring_alert`; the alerts history domain and the MONITORING_ALERT topic; the
   `system_metrics` domain; the MONITOR page.
7. **P5 (U18 to U21):** the kit's new components (section 5.1, without `Popover`), CASE redesigned
   on the LEDGER topic and the `ledger_gate_decisions` domain, SPECS redesigned on
   `mech_directives`, and the `improve-ui` and UI passes, one brief each, written in this plan (G1).
   **P7** builds nothing here (G2). [Amended run 4, 2026-09-26: this read "P5 (U18 to U21) behind
   G1, and P7 behind G2. Their briefs are written by a revision of this plan once the gate opens";
   the ruling of 2026-09-26 opened both gates.]

### Checks that decide done

1. P0: `titles.mjs` against the pre-P0 report prints `IDENTICAL` with `before=2697`; `tsc -b` exits
   0; `npm run lint` prints exactly the 8 baseline errors; `npm run knip` prints exactly the baseline
   sets; each planted boundary failure prints one `no-restricted-imports` error; the 13 headless
   scripts that pass before P0 pass after it, and the seven that fail before it (W75) print the
   same failed-assertion lines after it.
2. P1: the `terminal` and `kit` projects' titles are `IDENTICAL` to the P0 report; the `tower`
   project passes every test; `tsc -b` exits 0; lint prints exactly the 12-error set; knip prints
   exactly the baseline sets; `headless-tower.mjs` prints a nonzero assertion count and `failed=0`;
   `git grep -n -E "font-size: *0\.(5|4375|46875)rem" -- frontend/apps` prints nothing.
3. P2: `caddy adapt --validate` in the pinned image, in a throwaway container, exits 0 (departure
   13); `tests/integration/test_edge_routes.py` prints `6 passed`; after the deploy `/tower/` answers 200 with
   `BookSmart Tower` in its body, `/tower` answers 308 to `/tower/`, and `/tower/gc/case` answers 200
   with the same marker; the operator confirms Tower, a separate tab included.
4. P3: the freeze check prints 0; the suites pass; `git grep -i intel -- frontend/src
   frontend/packages` prints exactly four lines, the two GPU lines and two in
   `frontend/src/app/router.test.tsx` (departure 15); `/gc/intel` answers 308 to `/tower/gc/case`
   and `/nq/intel/specialists` 308 to `/tower/nq/specialists`; lint is back to the 8-error set; the
   operator confirms.
5. P4 and P6's backend: each unit's named pytest files pass, `ruff check --no-cache src scripts
   tests` is clean, both contract suites pass, and the full pytest run passes.
6. P6: the migration carries the number allocated at the freeze and `alembic current` in the
   container prints it after the deploy; the MONITOR page's tests pass and `headless-tower.mjs`
   covers it.
7. G1 to G4 are ruled (all four on 2026-09-26, `cf75f408`), and P7 has built nothing.

### Anti-goals

- No new npm dependency in P0 to P3 (TD3); no Tailwind, shadcn or Motion (TD10); no chart library
  (TD8).
- The two GPU lines (`uploadRange.ts:17`, `uploadRange.test.ts:304`) and
  `bench-heatmap-rederive.mjs` stay untouched (TD11).
- P0 edits no assert (TD13). The terminal's behaviour doesn't change in P0 to P2.
- No `git stash`, no `git cherry-pick` for landing, no junction to `node_modules` (TD14).
- No bare `npm run build`, no `deploy.ps1 -Force`, no edit under `config/` or `skills/`, no `.env*`
  read or write.
- Tower never calls `emission_check` and never recomputes the ledger (F39); `inputs_json` stays off
  the wire (TD9 item 1).
- The alert write can't lose the alert it records: a failure is logged and delivery goes ahead.
- No page, tab or route for JOURNAL, CHAT, LIBRARY, SIGNALS or SETTINGS, and no top-bar prices.
- No edit to `tasks/tower-design-2026-09-11.md` (the coordinator's file).

## Premises

Run 1 and run 2 are this plan's two planner runs, both on 2026-09-25. **measured** means a command
one of them ran, named in the W-note; **mechanism** a `file:line` one of them opened; **observed** a
pattern over the samples named. Rows are numbered PR1 onward, so a row never reads as a phase.
Paths under `frontend/` are at `0eba24bb` unless a row says scratch,
which is `towerdry/` after the units named. The design is cited at `0eba24bb` as the requirement,
never as evidence for a fact about the system. Rows for U05 to U17 are added as each brief is
dry-run.

### The implementer's tools and costs

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR1 | Product paths are unchanged between the plan's base `0eba24bb` and today's HEAD `67081e5a`, apart from `AGENTS.md` | measured | `git log --oneline 0eba24bb..HEAD -- frontend src tests scripts deploy alembic AGENTS.md .gitignore` prints one commit, `7e19b7c2`, touching only `AGENTS.md`; `git status --short` over the same paths prints 0 lines | 2026-09-25 |
| PR2 | `check.mjs` kills its child at 25,000 ms and always ends with a `CHECK` line | mechanism | `tasks/tower-plan/check.mjs:21` (`LIMIT_MS`), `:63-83` (the kill, the TIMEOUT line and the exit line) | 2026-09-25 |
| PR3 | `apply-edits.mjs` refuses a find that occurs other than exactly once, before writing anything | mechanism | `tasks/tower-plan/apply-edits.mjs:14`, `:80`, `:91-92` | 2026-09-25 |
| PR4 | `commit-step.mjs` commits with the hooks and ends with a `COMMIT` line | mechanism | `tasks/tower-plan/commit-step.mjs:43-47` | 2026-09-25 |
| PR5 | A cold first vitest or eslint run in a fresh or idle tree can pass 25,000 ms | measured | W45 (30,324 ms cold), W59 (24,512 ms), W63 (eslint TIMEOUT cold, 2,889 ms rerun), W91 (vitest and eslint TIMEOUT after an idle hour, then 11,170 and 2,512 ms) | 2026-09-25 |
| PR6 | Every implementer command in U01 to U04 finished under 25,000 ms once warm | measured | W63, W64, W68, W91; the longest was U04's second K group at 16,300 ms | 2026-09-25 |
| PR7 | `tsc -b`, the full vitest run, `eslint .` and knip cold are past 25,000 ms, so they are the orchestrator's | measured | W20 (`tsc -b` 25,067 ms, lint 51,774 ms, knip 16,289 ms), W70, W93 (`tsc -b` 29,062 ms, `eslint .` 35,862 ms, terminal and kit vitest 202,697 ms, knip cold 14,067 ms) | 2026-09-25 |
| PR8 | The implementer runs vitest through `node node_modules/vitest/vitest.mjs`, because `npx` adds about 2 s | measured | W45: `npx vitest --version` 2,210 ms | 2026-09-25 |

### Baselines every gate is stated against

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR9 | The frontend suite at the base is 2,697 tests in 200 files, all passing | measured | W9, W59 (`titles.mjs` on the scratch baseline: `before=2697 ... IDENTICAL`) | 2026-09-25 |
| PR10 | `npm run lint` at the base exits 1 with exactly 8 errors in 6 files | measured | W20 (`lint-0925.log`), W70 after P0 | 2026-09-25 |
| PR11 | `npm run knip` at the base exits 1 with 1 file, 23 exports, 7 types, and 1 hint | measured | W20 (`knip-0925.log`), W70 after P0, W92 after U04 | 2026-09-25 |
| PR12 | After U04 lint prints exactly 12 errors: the 8 plus four in the Tower copy | measured | W93: `eslint .` exit 1 with the 12 at the lines named there | 2026-09-25 |
| PR13 | `titles.mjs` keys a test by its full name only: the key holds neither a file path nor a project | mechanism | `tasks/tower-plan/titles.mjs:17` | 2026-09-25 |
| PR14 | So from U04 a whole-suite title report repeats the copied tests' names, and the comparison has to run per project | mechanism | PR13 with W79: the copy repeats the 238 Intel full names | 2026-09-25 |
| PR15 | Vitest 3.2.7 accepts `--project` twice, and the terminal and kit titles after U04 equal P0's | measured | W93: `--project terminal --project kit`, `titles.mjs` printed `before=2697 after=2697 ... IDENTICAL` | 2026-09-25 |
| PR16 | The seven failing headless scripts fail identically before P0, so they are not a Tower regression | measured | W75: logs in scratchpad `headless-pre/` and `headless-p0/`, line for line equal but p-flow's clock stamp | 2026-09-25 |

### The kit (P0)

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR17 | Intel's imports from outside `features/intel` are exactly TD2's 26 seed targets | measured | W3, scratchpad `imports.py` over 489 files | 2026-09-25 |
| PR18 | Four edges from the closure into terminal concerns need cutting first | mechanism | W4: `services/ws/topics.ts:9`, `products/productContext.ts:2`, `theme/uiScale.ts:15`, `store/ui.ts:3` | 2026-09-25 |
| PR19 | The kit is 76 non-test files and 34 tests, 110 moves | measured | W8, W14, W57; `tasks/tower-plan/kit-manifest.json` | 2026-09-25 |
| PR20 | 691 import specifiers in 214 files point into the kit, so the move is a codemod, not hand edits | measured | W8 | 2026-09-25 |
| PR21 | 361 of 489 files are CRLF with `core.autocrlf=true`, so every writer keeps line endings | measured | W10 | 2026-09-25 |
| PR22 | The kit graph has no cycle and is six layers deep once the four edges are cut | measured | W47, scratchpad `layers.py` | 2026-09-25 |
| PR23 | `tsconfig.kit.json` and `tsconfig.tower.json` are load-bearing: a planted type error in an unimported file fails `tsc -b` | measured | W68 (kit, TS2322), W93 (Tower, TS2322 in 24,859 ms) | 2026-09-25 |
| PR24 | Each ESLint boundary direction fails a planted import with its TD2 message | measured | W64, W70 | 2026-09-25 |
| PR25 | The kit needs no env declaration, because vite/client types an undeclared key as `any` | mechanism | W67: `frontend/node_modules/vite/types/importMeta.d.ts:11-14` | 2026-09-25 |
| PR26 | `Popover` is outside the kit's closure, so P5's kit unit leaves it out (a reason not to move it) | measured | W55, scratchpad `kitset.py` | 2026-09-25 |

### Tower (P1)

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR27 | Tower's live topics are KILLZONE_UPDATE, SIGNAL_CREATED, SIGNAL_UPDATED and MARKET_BRIEF, plus HELLO | mechanism | W12: the `subscribe` calls at `useBriefs.ts:112`, `useSpecialistCycles.ts:232`, `useSignalEvents.ts:82`, `useGatedAttempts.ts:94`, `useMarketState.ts:153` | 2026-09-25 |
| PR28 | The terminal's providers carry four terminal concerns, so Tower writes its own (a reason not to reuse them) | mechanism | W13: `app/providers.tsx:5`, `:13-14`, `:101`, `:106`, `:113` | 2026-09-25 |
| PR29 | No Intel file reads `closes`, so Tower provides `closes: {}` | measured | W78: grep `closes` over `features/intel` finds only a test fixture | 2026-09-25 |
| PR30 | Tower needs no SETTINGS page: theme and UI scale persist in same-origin `localStorage` (a reason not to build one) | mechanism | W54: `store/theme.ts:55`, `store/ui.ts:22` | 2026-09-25 |
| PR31 | Only the terminal's settings page reads `__APP_VERSION__` (a reason Tower defines none) | measured | W32 grep | 2026-09-25 |
| PR32 | Top-bar prices need PRICE_TICK for inactive products, which only the terminal's peek subscribes (a reason v1 has none) | mechanism | W12, W29 | 2026-09-25 |
| PR33 | 20 font-size declarations in the copied CSS sit below `--fs6` | mechanism | W52: `intel.css` and `specialists.css` lines named there; `tokens.css:79` | 2026-09-25 |
| PR34 | No test asserts the Intel tab labels, links, strip titles or the specialists redirect, so the adapt breaks no test | measured | W77 grep | 2026-09-25 |
| PR35 | A copied page's ModuleCard `<header>` is a jsdom banner, so Tower's top bar is found by its name | measured | W91: "Found multiple elements with the role banner", then 9 passed with `topBar()` | 2026-09-25 |
| PR36 | knip reaches Tower's entry without an `entry` list, and a list adds two hints (a reason not to add one) | measured | W92 | 2026-09-25 |
| PR37 | Tower builds with base `/tower/` and its `index.html` is titled `BookSmart Tower` | measured | W93: build exit 0 in 2,118 ms; the title and `/tower/assets/` in `apps/tower/dist/index.html` | 2026-09-25 |
| PR38 | The copied pages' 129 + 88 tests and the shell's 9 pass as the `tower` project | measured | W91, W93 (`--project tower`: 226 passed) | 2026-09-25 |
| PR39 | Headless scripts start their own Vite from their own `frontend/` on a fixed port, so they can run in a worktree | mechanism | W82: `headless-p12.mjs:13`, `:16-33` | 2026-09-25 |

### Hosting (P2) and the edge

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR40 | `/tower/` answers 200 today through the terminal's SPA fallback, so a status-code smoke can't tell Tower is served | measured | W38 live edge probe | 2026-09-25 |
| PR41 | Caddy runs without `--watch`, so a Caddyfile edit takes effect only at a caddy recreate or reload | mechanism | W37: the container command, `deploy/docker-compose.caddy.yml` | 2026-09-25 |
| PR42 | Tower's `dist.next` and `dist.rollback` are not ignored today; its `dist` is | measured | W35: `git check-ignore -v` | 2026-09-25 |
| PR43 | `deploy.ps1` builds, swaps, recreates caddy and rolls back the terminal's dist only | mechanism | W36: `scripts/deploy.ps1:310-448`, calls at `:509`, `:583`, `:591`, `:641` | 2026-09-25 |

### The backend (P4, P6)

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR44 | The `mech_directives` domain loads every column, `inputs_json` included, because `_WIRE_COLUMNS` has no key for it | mechanism | W22: `history_api.py:1007-1047`, `:1442-1448` | 2026-09-25 |
| PR45 | A contract entry alone turns both contract suites red, which makes it the red commit | mechanism | W39: `tests/websocket/test_frontend_contract.py:219-221`, `:390-391`; `services/mock/fixtures/contract.test.ts` | 2026-09-25 |
| PR46 | The alert's rule, value, severity and message are all in scope in `_evaluate_thresholds`, and `broadcast_monitoring` sees only rendered text from seven non-alert callers | mechanism | W24: `monitoring/service.py:1198-1265`, `:1291-1295`; `telegram/bot.py:679-688` | 2026-09-25 |
| PR47 | `system_metrics` holds about 200k rows per product per day, so its domain must require a key | measured | W25 | 2026-09-25 |
| PR48 | A publish from `_flush_ledger` needs no seeding check, because `_record` returns early while seeding (a reason not to add one) | mechanism | W27: `episodes/runner.py:646-647`, `:776-777` | 2026-09-25 |
| PR49 | The episodes publish allowlist is compared by equality, so a new publish is red until it's named | mechanism | W27: `tests/episodes/test_episode_runner.py:387-392`, `:475-510` | 2026-09-25 |
| PR50 | The migration chain ends at `0047_narrative_shadow_envelope.py` today | measured | `Get-ChildItem alembic/versions -Filter 004*.py`: 0040 to 0047, the last `0047_narrative_shadow_envelope.py` | 2026-09-25 |

### The gates

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR51 | TO12, TO13, and 2.11 rows 7 and 16 are unruled, so G1 to G4 are closed [EXPIRED 2026-09-26: all four were ruled that day, PR280] | measured | grep `TO12\|TO13\|row 16\|row 7` over `tasks/operator-rulings.md` (8,767 lines, last changed `7e19b7c2`): `:8521`, `:8531-8538` and `:8685` say they wait or stay the operator's; no line rules them | 2026-09-25 |
| PR52 | P5's briefs can't be written today with find text that will still match (a reason not to write them) [SUPERSEDED run 4: G1 is satisfied (PR280), and P5's briefs are written against the dry-run chain's tip, whose find text each dry run checks; the P5 rows say how the UI passes are ordered] | mechanism | W87: the UI passes change P1's files between U05 and P5 (design `:338-339`), and G1 is closed (PR51) | 2026-09-25 |
| PR53 | P7 has no instrument under `src/` to build on (a reason for no P7 unit) | mechanism | W28: `scripts/replay_ledger.py:41`, `:66-72` | 2026-09-25 |

### The adapt (U05)

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR54 | A red test that fails through `queryBy*` and a message prints 75 lines in 5,884 ms, where a failing `getByRole` printed 4,311 lines and once passed 25,000 ms | measured | W96 (scratch `u05-r4.txt`) | 2026-09-25 |
| PR55 | A failing `findBy*` waits 4,000 ms before it throws | mechanism | `packages/kit/src/test/setup.ts:9` (`asyncUtilTimeout: 4000`) on scratch | 2026-09-25 |
| PR56 | Every U05 implementer command finished under 25,000 ms; the longest was G's two-file vitest check at 7,357 ms | measured | W98 | 2026-09-25 |
| PR57 | After U05 the terminal and kit titles equal P0's, and the `tower` project is 24 files and 230 tests, all passing | measured | W101 | 2026-09-25 |
| PR58 | After U05 `eslint .` prints exactly the 12 errors and knip W20's sets | measured | W101 | 2026-09-25 |
| PR59 | The sweep catches a px size in Tower's CSS only through the Tower root, and its guard fails a root that holds no stylesheet | measured | W102 | 2026-09-25 |
| PR60 | `headless-tower.mjs` passes 43 checks with no console error from committed code | measured | W99, W101 | 2026-09-25 |
| PR61 | No other headless script uses port 5230 | measured | W99: grep of `frontend/scripts` for `5[12]nn` | 2026-09-25 |
| PR62 | The two apps sharing Vite's `cacheDir` costs a re-optimize at start and no error (a reason not to give Tower its own) | measured | W100 | 2026-09-25 |

### Hosting (U06)

Scratch here is `towerdry/` branch `run3-u06`: R `2c0069c`, G `7ffede9`, on U05's `be3a108`. After
the edge test moved to `tests/integration/` (W114), the brief was dry-run again on branch
`run3-u06b`: R `2ed33fa`, G `ef3199a`, on `3a80ccd` (scratch base 2, W114). G's five files are
byte-identical between `7ffede9` and `ef3199a` (`git diff --stat 7ffede9 ef3199a -- AGENTS.md
deploy scripts .gitignore` prints nothing), so the rows below measured at `7ffede9` on those files
hold at `ef3199a`.

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR63 | Today's `deploy.ps1` moves only the terminal's build, so U06's swap test is red at R | measured | W105: `u06-r3.txt`, `FF.FF.`, 4 failed, 2 passed | 2026-09-25 |
| PR64 | U06's edge test is red at R and green at G, and leaves no container | measured | W108 at its first path, `tests/e2e/` (superseded by W114): 4 failed, 2 passed at R in a detached worktree; 6 passed at G. W114 at `tests/integration/test_edge_routes.py`: 4 failed, 2 passed at `2ed33fa` (4,176 ms); 6 passed at `ef3199a` (3,621 ms); `docker ps -a --filter name=tower-edge-` empty after each | 2026-09-25 |
| PR65 | The Caddyfile with Tower's block adapts and loads in the pinned image, with `/tower` and `/tower/*` ordered before the `/ws` handles and the catch-all | measured | W108: `caddy adapt --validate` exit 0, route order read from its JSON | 2026-09-25 |
| PR66 | `Build-Spa` builds both apps into their `dist.next` in about a minute, so it is an orchestrator gate | measured | W108: exit 0 in 60,425 ms | 2026-09-25 |
| PR67 | After G both apps' `dist.next` folders are ignored | measured | W108: `git check-ignore -v` names `.gitignore:60` and `:62` | 2026-09-25 |
| PR68 | `Test-TowerEdge` reports three failures on today's live edge and none on a caddy serving Tower | measured | W109 | 2026-09-25 |
| PR69 | Each of six mutations of G (pre-check, restore's `continue`, `redir`, mount, `strip_prefix`, Tower's `try_files`) fails a U06 test | measured | W110 (M1 to M6 at `7ffede9`), W115 (M3 to M6 again at `tests/integration/`, `ef3199a`) | 2026-09-25 |
| PR70 | U06 changes no file under `frontend/`, so protocol step 5's frontend gates are not run for it (a reason not to run them) | measured | `git diff --stat be3a108..7ffede9 -- frontend` and `be3a108..ef3199a` print nothing; the control `be3a108~1..be3a108` prints `2 files changed, 200 insertions(+)` | 2026-09-25 |
| PR71 | G adds no Vale alert to `AGENTS.md` | measured | W111: 3 alerts at R and at G, 0 differences | 2026-09-25 |
| PR72 | Every U06 implementer command finished under 25,000 ms; the longest was the red swap test cold, at 16,489 ms | measured | W105, W108 | 2026-09-25 |
| PR73 | A worktree has no Google Vale style, so U06 compares Vale's alerts at R and G instead of running `vale_changed.py` (a reason for the comparison) | measured | `git check-ignore -v .vale/styles/Google/Headings.yml` prints `.gitignore:300:.vale/styles/Google/` | 2026-09-25 |
| PR74 | `-Rollback` retags every service's image and restores both apps, so rolling back on a Tower smoke failure would revert the healthy backend (a reason the smoke is advisory) | mechanism | `scripts/deploy.ps1:449-488` at scratch `7ffede9`: the `$Services` retag loop, `Restore-SpaDist`, `up -d`, `Recreate-Caddy` | 2026-09-25 |
| PR75 | A large test under `tests/e2e/` in a file outside `LIVE_STACK` fails the default run's suite-size test, so U06's edge test can't live there (a reason for its move) | mechanism | `tests/test_suite_sizes.py:168-186`: every test the default run deselects under `tests/e2e` must be in a `LIVE_STACK` file (`:140-145`) or a `LIVE_STACK_CLASSES` class (`:149-154`). Measured as W114: at `7ffede9` the full run printed `1 failed` on `test_nothing_else_under_e2e_is_deselected` | 2026-09-25 |
| PR76 | With U06 applied, the default full run passes and ruff is clean | measured | W115: `8419 passed, 2 skipped, 26 deselected` in 239.57 s, exit 0; ruff `All checks passed!` | 2026-09-25 |
| PR77 | The live caddy runs the image U06's gates and edge test use, and that image is on this host | measured | `docker inspect booksmart-caddy-1 --format '{{.Config.Image}}'` prints `caddy:2.11.4@sha256:af5fdcd76f2db5e4e974ee92f96ee8c0fc3edb55bd4ba5032547cbf3f65e486d`, status `running`; `docker image inspect` on that name exits 0 | 2026-09-25 |

### Intel redirect (U07)

Scratch here is `towerdry/` branch `run3-u07`: R `8a37d67`, G `abc7f3f`, on `14dac96` (U06's G on
branch `run3-u06c`, W118).

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR78 | In the pinned image, the design's TO6 `route` block placed beside TD5's sorts after the catch-all `handle` | measured | W117: `caddy adapt --validate` exit 0; the `route` is [10], after the `group6` catch-all at [9] | 2026-09-25 |
| PR79 | With the design's block, the edge test's four Intel paths answer 200 with no `Location` | measured | W117: 4 failed, 6 passed, each `200` with Location `''` | 2026-09-25 |
| PR80 | Two top-level `redir` lines with named `path_regexp` matchers sort before `encode` and every `handle`, and keep their written order | measured | W117: adapt at `abc7f3f` puts them at [4] and [5], `encode` at [6]; W119 N1: swapped, the two specialists paths fail (they go to CASE) | 2026-09-25 |
| PR81 | U07's edge test is red at R and green at G, and leaves no container | measured | W118: 4 failed, 6 passed at `8a37d67`; 10 passed at `abc7f3f` in 3,632 ms; W121 for the detached-worktree run | 2026-09-25 |
| PR82 | Each of five mutations of G's Caddy lines (order, slash, subpath, status, a regex too wide) fails a U07 edge test | measured | W119: N1 to N5 killed | 2026-09-25 |
| PR83 | `Test-TowerEdge` with U07 reports five failures on today's live edge, none of them `/gc/chart`, and none on a caddy serving both apps; its `/gc/chart` branch fires on a wrong title | measured | W120 | 2026-09-25 |
| PR84 | U07 changes three files, none under `frontend/` and none prose, so it runs no frontend gates and no Vale comparison (a reason not to run them) | measured | `git diff --name-only 14dac96..abc7f3f` prints `deploy/Caddyfile`, `scripts/deploy.ps1`, `tests/integration/test_edge_routes.py`; `git diff --stat 14dac96..abc7f3f -- frontend` prints nothing; the control `-- deploy` over the same range prints `1 file changed, 8 insertions(+)` | 2026-09-25 |
| PR85 | Every U07 implementer command finished under 25,000 ms; the longest was G's swap test at 3,603 ms | measured | W118 | 2026-09-25 |
| PR86 | With U07 applied, the default full run passes and ruff is clean | measured | W121: `8423 passed, 2 skipped, 26 deselected` in 241.65 s, exit 0; ruff `All checks passed!` | 2026-09-25 |

### Intel removal (U08)

Scratch here is `towerdry/` branch `run3-u08`: R `705c8b1`, G `24ee3d7`, H `908da3b`, on `abc7f3f`
(U07's G). H was first committed as `dfe0d5f` and redone as `908da3b` for the screenshot placement
(W129); `tsc`, the title report and the tower project ran at `dfe0d5f`, whose `src` and `packages`
trees equal `908da3b`'s (H changes only `frontend/scripts` and `frontend/package.json` either way).

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR87 | After U08, `git grep -i -n intel -- frontend/src frontend/packages` prints four lines: `src/app/router.test.tsx:15` and `:48`, and the two GPU lines | measured | W126 at G `24ee3d7`; rerun at `908da3b` prints the same four | 2026-09-25 |
| PR88 | No unit from U04 to U07 changes a file under `frontend/src/features/intel` | measured | W127: `git diff --stat a075eba~1 abc7f3f -- frontend/src/features/intel` prints nothing on scratch; the control over the range holding P0, `b63ffcf~1 abc7f3f`, prints `41 files changed, 138 insertions(+), 681 deletions(-)` | 2026-09-25 |
| PR89 | A commit count from the landed copy (`<landed copy>..main`) misses an Intel edit another session landed on `main` before the copy, and the tree diff against the integration branch lists it (a reason for departure 16) | measured | throwaway repo `freeze-demo-u08b` in the scratchpad: base, then `integ` gets the copy, then `main` edits `intel/b.txt`, then the copy lands on `main` by `format-patch` and `git am` (TD14's shape): `git rev-list --count <landed>..main -- intel` prints `0`; `git diff --name-only integ main -- intel` prints `intel/b.txt` | 2026-09-25 |
| PR90 | `main` has no change under `frontend/src/features/intel` since the plan's base, and batch 1 hasn't landed | measured | at `main` `a04532e9`: `@(git diff --name-only 0eba24bb main -- frontend/src/features/intel).Count` prints `0` (the same count at scratch `abc7f3f 908da3b` prints `48`); the copy-subject filter over `git log main` prints `0`, and over scratch `run3-u08` `1` | 2026-09-25 |
| PR91 | U08's red commit fails 6 of the 20 tests in its three files, each with its own message | measured | W126: `Tests  6 failed \| 14 passed (20)` at `705c8b1` | 2026-09-25 |
| PR92 | `heatmapDevRoute.test.tsx` counts the terminal's sections, so it fails once Intel's entry goes and belongs in the red commit, beside the two shell tests F30 names | mechanism | W122: `frontend/src/features/heatmap/heatmapDevRoute.test.tsx:117` on scratch at `abc7f3f`, `expect(SECTIONS).toHaveLength(6)` | 2026-09-25 |
| PR93 | Every U08 implementer command finished under 25,000 ms once warm; the longest was R's three-file vitest at 9,483 ms | measured | W126, W128, W129 | 2026-09-25 |
| PR94 | On scratch after hours idle, R's vitest command timed out at 25,000 ms, and a first `eslint` over thirteen files took 22,685 ms, so U08's warm-up runs the router test and one lint | measured | W126: `CHECK vitest TIMEOUT after 25000 ms`, then 9,483 ms; the lint split into a terminal and a kit run took 2,083 ms and 1,850 ms | 2026-09-25 |
| PR95 | After U08 the terminal and kit titles against P0's report are `before=2697 after=2482 missing=219 added=4`, the four added being R's router titles | measured | W128: `titles.mjs titles-p0.json titles-u08-tk.json` | 2026-09-25 |
| PR96 | The 219 missing titles are 2 in `src/app/router.test.tsx` and 217 across the 22 test files under `src/features/intel`, and none elsewhere | measured | W128: `missing-by-file.mjs` prints 23 file lines and `MISSING-BY-FILE files=23 missing=219`; against U05's report it prints `files=0 missing=0` | 2026-09-25 |
| PR97 | After U08 `tsc -b` exits 0 and the `tower` project passes 24 files and 230 tests | measured | W128: 12,924 ms; 19,672 ms | 2026-09-25 |
| PR98 | After U08 `eslint .` prints exactly the 8-error set, and knip prints W20's sets | measured | W128 at `dfe0d5f`, W129 at `908da3b`: the eight errors named in W128; knip's output equal line for line | 2026-09-25 |
| PR99 | With H, `headless-tower.mjs` passes 85 checks with no console error, and its CASE screenshots show the page from the top | measured | W129: `TOWER HEADLESS passed=85 failed=0 console-errors=0` in 21,449 ms at `908da3b`; `tower-case-dark.png` read | 2026-09-25 |
| PR100 | With H, `headless-p3.mjs` and `headless-u3.mjs` pass | measured | W128: `P3 HEADLESS OK` in 7,555 ms; `U3 HEADLESS OK` with `measured 4/4 routes` in 8,687 ms | 2026-09-25 |
| PR101 | p9, p13 and p15 each open only `/gc/intel`, so every check they make is an Intel surface | mechanism | W123: `headless-p9.mjs:60`, `headless-p13.mjs:60`, `headless-p15.mjs:60` | 2026-09-25 |
| PR102 | Among `frontend/scripts`, only `headless-p3.mjs` reads the rail's labels (a reason no other script changes for the TOWER link) | measured | W128: grep `rail\|sections` over `frontend/scripts` | 2026-09-25 |
| PR103 | U08 changes 70 paths, all under `frontend/`, none Python and none Markdown, so it runs no pytest, no ruff and no Vale comparison (a reason not to run them) | measured | `git diff --name-only abc7f3f..908da3b` on scratch: 70 paths, 0 outside `frontend/`, 0 under `src tests scripts alembic` (the control `-- frontend/src/app` prints 7), 0 ending `.md` (the same filter over `b63ffcf~1..abc7f3f` prints 40) | 2026-09-25 |

### Mech directives wire (U09)

Scratch here is `towerdry/` branch `run3-u09`: R `6822e5a`, G `321cb00`, on `908da3b` (U08's H).
Database rows were read with the sanctioned `psql` probe from the main tree, read-only; "the table"
is `booksmart_data.staging_mech_directives`.

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR104 | `types/history.ts` lists the history domains and types a row as `Record<string, unknown>`, with no column of any domain, so U09 doesn't edit it (a reason for departure 17) | mechanism | `frontend/packages/kit/src/types/history.ts:17-61` (the names, `mech_directives` at `:50`) and `:69` (`type HistoryRow = Record<string, unknown>`), scratch at `908da3b` | 2026-09-25 |
| PR105 | The kit's contract test holds every mock row's key set equal to the contract's list, so the mock builder is the frontend half of a contract change | mechanism | `frontend/packages/kit/src/services/mock/fixtures/contract.test.ts:72-84`, the equality at `:81` | 2026-09-25 |
| PR106 | The Python contract test asks only that the contract's fields are a subset of the normalizer's keys, and `_f` passes `None` through, so its seven-field `mech_directives` fixture needs no edit | mechanism | `tests/websocket/test_frontend_contract.py:357-361` (fixture), `:394-402` (the subset check); `history_api.py:103-104` (`_f`) | 2026-09-25 |
| PR107 | The table has 33 columns: the seventeen U09 sends, `inputs_json` (text) and `narrative_envelope` (jsonb) among the rest | measured | `information_schema.columns where table_name = 'staging_mech_directives'`: 33 rows; schema `booksmart_data` from `information_schema.tables` | 2026-09-25 |
| PR108 | Over the last 7 days a mech row with the seventeen fields serializes to 1,609 bytes on average (378 rows), against 1,668 for a `staging_market_briefs` row by the same method; `inputs_json` averages 3,662 bytes and `narrative_envelope` 1,586 | measured | `avg(octet_length(json_build_object(<the seventeen>)::text))` over `generated_at > now() - interval '7 days'`, and the same over the briefs normalizer's nine fields (`history_api.py:762-772`) | 2026-09-25 |
| PR109 | A history page is cut by the rows' JSON length against 240 KiB, so a page holds about 152 mech rows after U09 and about 147 briefs rows | mechanism | `history_api.py:92` (`PAGE_BYTE_BUDGET = 240 * 1024`), `:1080-1094` (`len(json.dumps(row, default=str)) + 1` per row); arithmetic 245,760 / 1,609 and / 1,668 on PR108's sizes | 2026-09-25 |
| PR110 | Tower's RANGE read of `mech_directives` therefore reaches at least as many rows as its read of `staging_market_briefs`, both marked `truncated` at the fifth page, so U09 doesn't narrow SPECS' cycle window below the one the briefs already set (a reason not to change Tower's paging) | mechanism | `frontend/apps/tower/src/case/specialists/useSpecialistCycles.ts:57-58` (`MAX_PAGES = 5`, `PAGE_LIMIT = 1000`), `:104-133` (the page walk and `truncated`), `:201` (one flag over all four domains); PR109 | 2026-09-25 |
| PR111 | Each product writes 18 mech rows a day | measured | `count(*)/7.0` by `instrument` over 7 days: `GCZ6:COMEX` 18.0; `ESZ6:CME` 17.57 plus `ESU6:CME` 0.43; `NQZ6:CME` 17.57 plus `NQU6:CME` 0.43 | 2026-09-25 |
| PR112 | Tower's LIVE read of 50 mech rows stays one page after U09 (about 80 KB of 240 KiB) | mechanism | `useSpecialistCycles.ts:63` (`PANEL_LIMIT = 50`), `:178-180`; 50 x 1,609 bytes (PR108) against PR109's budget | 2026-09-25 |
| PR113 | The most common activation per alternative bias is `VALUE_ACCEPT:ABOVE@VAH` for LONG (3,147 of 3,325), `VALUE_ACCEPT:BELOW@VAL` for SHORT (2,668 of 3,304) and `SVI_REGIME:CHOPPY` for NEUTRAL (225 of 225), which the mock's `MECH_ACTIVATIONS` copies | measured | `alt1_*` union `alt2_*`, `row_number() over (partition by b order by count(*) desc)`, top two per bias, over all 3,427 rows (2026-07-19 to 2026-09-25) | 2026-09-25 |
| PR114 | NEUTRAL `WAIT` 0.3 with alternatives LONG 0.4 and SHORT 0.25 is the most common stored tuple (2,467 rows), and LONG `MODERATE` 0.6 with SHORT 0.2 and NEUTRAL 0.15 exists (24 rows), so the mock's two tuples and the test's values are stored shapes | measured | `group by bias, conviction, primary_p, alt1_bias, alt1_p, alt2_bias, alt2_p` over the table | 2026-09-25 |
| PR115 | `rules_fired` is a JSON array in a text column, stored with `—` escaped: `[]` 1,983 rows, `["R6 chop / rotation inside value — BALANCE, WAIT"]` 754 | measured | `left(rules_fired, 90)`, `group by`, top four | 2026-09-25 |
| PR116 | The mock's series builders draw from one seeded stream per product and domain, so a new draw in the mech builder shifts every later row | mechanism | `frontend/packages/kit/src/services/mock/history.ts:823` (`seededStream(product, domain)`), `:27` (`SERIES_LEN = 240`) | 2026-09-25 |
| PR117 | After G the mock's seven old fields are identical on all 629 rows of `gc`, `es` and `nq` (203, 213, 213), and each row has 17 keys where it had 7 | measured | an untracked dump test run before R and after G on scratch, the arrays compared per product: `same=True` three times, `keys-before=7 keys-after=17` (W131) | 2026-09-25 |
| PR118 | U09's red commit fails exactly three pytest tests (85 pass) and one kit contract test (71 pass), each with the message the brief names | measured | W131: `3 failed, 85 passed` at `6822e5a`; `Tests  1 failed \| 71 passed (72)` | 2026-09-25 |
| PR119 | At G the two pytest files pass 88 and the two vitest files pass 100 | measured | W131: `88 passed`; `Tests  100 passed (100)` at `321cb00` | 2026-09-25 |
| PR120 | Every U09 implementer command finished under 25,000 ms; the longest was R's pytest at 9,642 ms | measured | W131 | 2026-09-25 |
| PR121 | After U09 `tsc -b` exits 0, the terminal and kit titles are IDENTICAL to U08's report (2,482), the tower project passes 24 files and 230 tests, `eslint .` prints the 8-error set, and knip's output equals U08's line for line | measured | W132 | 2026-09-25 |
| PR122 | After U09 `headless-tower.mjs` passes 85 checks, the two MECH timeline checks among them | measured | W132: `TOWER HEADLESS passed=85 failed=0 console-errors=0` in 21,626 ms; `ok timeline MECH row marks a disagreement` | 2026-09-25 |
| PR123 | U09 changes four paths and no Markdown file, so it runs no Vale comparison (a reason not to run it) | measured | `git diff --name-status 908da3b HEAD` on scratch at `321cb00`: `M` on `frontend/contract/ws_contract.json`, `frontend/packages/kit/src/services/mock/history.ts`, `src/booksmart/websocket/history_api.py`, `tests/websocket/test_history_specialists.py` | 2026-09-25 |
| PR124 | U09 touches a read path only, the history projection and its normalizer, so it isn't a high-risk surface and carries no mutation routine (a reason not to run one) | mechanism | the four paths of PR123; `_WIRE_COLUMNS` is read only by `_load_rows` to build a `select` (`history_api.py:1442-1448` at `908da3b`), whose rows are then read for the normalizer's attributes and `generated_at`, the domain's cursor (`:971-978`, `:1163`, `:1457-1466`) | 2026-09-25 |
| PR125 | With U09 applied, the default full run passes and ruff is clean | measured | W132: `8424 passed, 2 skipped, 26 deselected` in 258,870 ms, exit 0; ruff `All checks passed!` in 347 ms | 2026-09-26 |
| PR126 | A fresh worktree needs no Python warm-up before U09's commands (a reason not to add one) | measured | W133: R's two-file pytest in a new `git worktree` at `321cb00`, with no `__pycache__` under `src/` or `tests/`, `88 passed` in 6,938 ms | 2026-09-26 |
| PR127 | Before batch 2's deploy the product image has no `mech_directives` entry, and U09's code gives it seventeen columns without `inputs_json`, so the deploy check's `17 False` can only come from the new image | measured | W133: `docker run --rm --entrypoint python booksmart-booksmart -c "<the import>"` against the image created 2026-09-25T16:34:55Z: `KeyError: 'mech_directives'` in 2,410 ms; the same import on scratch at `321cb00`: `17 False` | 2026-09-26 |
| PR128 | The products' WebSocket port 8765 is exposed inside the compose network and not published to the host (a reason the deploy check is an import, not a history request) | measured | `docker ps --format "{{.Names}}\|{{.Ports}}"`: `booksmart-booksmart-1\|8765/tcp`, and the same for `-nq-1` and `-es-1`, with no `0.0.0.0:` mapping; caddy alone publishes 80 and 443 | 2026-09-26 |

### Ledger gate decisions history (U10)

Scratch here is `towerdry/` branch `run3-u10`: R `bdeb93c`, G `f86a7f9`, on `321cb00` (U09's G).
Line numbers are at `f86a7f9` unless a row says otherwise. Database rows were read with the
sanctioned `psql` probe from the main tree, read-only (W134).

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR129 | `ledger_gate_decisions` is a table in schema `public` | measured | W134: `select table_schema, table_name from information_schema.tables where table_name = 'ledger_gate_decisions'` returned `public` | 2026-09-26 |
| PR130 | A `core.models` table in `public` is read through the `pg` session factory, as `pattern_episodes` is, so the domain's store is `pg` | mechanism | `history_api.py:1166-1169` (the pg factory is `core.database.get_pg_session`), `:1030-1040` (`pattern_episodes`, "a core.models table, so the ``pg`` store"); `core/models.py:310-322` (`GateDecisionLogModel`, `__tablename__ = "ledger_gate_decisions"`) | 2026-09-26 |
| PR131 | The ledger stamps the bare contract, and a product's rows span a roll | measured | W134: `group by instrument`: `ESU6` 1,311 (09-02 to 09-18), `ESZ6` 1,095 (09-20 to 09-25), `GCZ6` 1,068, `NQU6` 545, `NQZ6` 429 | 2026-09-26 |
| PR132 | `optional` keying with `product_stamped` matches `<explicit instrument or the process's root>%`, so the default page spans a roll and never reads a sibling product | mechanism | `history_api.py:1395-1399` (`return f"{explicit or self._active_root()}%"`), `:852-855` (the flag's comment), `_active_root` `:1430` | 2026-09-26 |
| PR133 | The table has 17 columns: `id`, `at` (indexed), the fourteen decision fields and `created_at` (not indexed); none is JSON or unbounded structured text | mechanism | `core/models.py:324-350`; `index=True` on `at` only (`:328`) | 2026-09-26 |
| PR134 | The writer stores fifteen keys, `at` and the fourteen decision fields, which are exactly U10's wire fields with `at` renamed `ts` | mechanism | `core/models.py:846-879` (`gate_decision_to_row_dict`) | 2026-09-26 |
| PR135 | `at` is the exchange time the gate decided at, and `created_at` is the wall clock at insert | mechanism | `core/models.py:862` (`"at": decision.at`), `:350` (`created_at` defaults to `datetime.now(timezone.utc)`); `episodes/ledger.py:428` (`emission_check(self, side, at, ...)`) | 2026-09-26 |
| PR136 | The kit coerces `ts` and `timestamp` from ISO to epoch seconds on every history row, whatever the domain's cursor, and the live frame's `normalizeFrame` coerces only those two, so a stamp shipped as `ts` needs no reader to parse it | mechanism | `packages/kit/src/lib/historyRow.ts:22` (`EPOCH_FIELDS = ['ts', 'timestamp']`), `:25-35`; `packages/kit/src/services/ws/protocol.ts:89` | 2026-09-26 |
| PR137 | Every stored row has `enabled=t` (a reason the mock has no disabled case) | measured | W134: over all rows, `enabled=t` for GC 1,068, ES 2,406 and NQ 974 | 2026-09-26 |
| PR138 | Over 7 days the stored rows fall in the five limb combinations the mock cycles (12 groups with the side), and their reasons in the five shapes of `EmissionDecision.reason` bar "emission disabled" | measured | W134 (1,837 rows; the groups and their counts are listed there); `episodes/ledger.py:270-283` (the shapes) | 2026-09-26 |
| PR139 | The stored threshold is 0.36 for GC, 0.4 for ES and 0.32 for NQ, and every row of the last 7 days carries `decay_half_life_s` 3600 and `freshness_window_s` 900 | measured | W134 | 2026-09-26 |
| PR140 | GC's ledger writes about 44.7 rows a day, one every 32 minutes | measured | W134: per day ES 156.4, GC 44.7, NQ 61.3 over 7 days | 2026-09-26 |
| PR141 | `raw_conviction` equals `conviction` on every row whose raw sum is in [0, 1], because conviction is the raw sum clamped to [0, 1] | mechanism | `episodes/ledger.py:447-448` (`conviction = min(1.0, max(0.0, raw))`) | 2026-09-26 |
| PR142 | Every domain's page is cut by the same `_apply_byte_budget`, which keeps a same-stamp group whole, so a ledger page needs no byte-budget test of its own and W134's five duplicate `(instrument, at)` pairs can't be split by the cut (a reason not to test it) | mechanism | `history_api.py:1119-1141` | 2026-09-26 |
| PR143 | The mock's `ROW_BUILDERS` is a full `Record` over the kit's domain names, so a name added without its builder fails `tsc -b` (a reason the kit's name is in G, not R) | mechanism | `packages/kit/src/services/mock/history.ts:267` (`const ROW_BUILDERS: Record<ContractHistoryDomain, RowBuilder>`) | 2026-09-26 |
| PR144 | `server.py`'s `_HISTORY_TYPES` is keyed by live event type, so the live LEDGER frame's mapping belongs to U11 (a reason U10 doesn't touch `server.py`) | mechanism | `server.py:273-297` at `321cb00` (W134) | 2026-09-26 |
| PR145 | No Tower or terminal file reads the domain yet (a reason U10 adds no `params` filter) | measured | `git grep -c ledger_gate_decisions f86a7f9 -- frontend/apps`: no output; control `-- frontend/packages`: `events.ts:1`, `history.ts:4`, `types/history.ts:2` | 2026-09-26 |
| PR146 | `RETENTION_DAYS` lists the ten range-picker domains, not every history domain, and `pattern_episodes` and `mech_directives` are absent from it (a reason U10 adds no entry) | mechanism | `src/booksmart/websocket/hello.py:25-36` | 2026-09-26 |
| PR147 | The contract's `ws_contract` number is pinned at 2 by one Python test and read by the kit as a finite number compared with nothing (a reason not to bump it) | mechanism | `frontend/contract/ws_contract.json:2`; `hello.py:21`, `:76`; `tests/websocket/test_hello.py:102`; `packages/kit/src/types/guards.ts:109-115`; the full reader list from `git grep -n -e WS_CONTRACT_VERSION -e "\.ws_contract" f86a7f9` | 2026-09-26 |
| PR148 | A history domain has been added before without touching the version: `pattern_episodes` came in on 2026-08-26 and the `ws_contract` line last changed on 2026-07-12 | measured | main tree at `a04532e9`: `git log -S pattern_episodes -- frontend/contract/ws_contract.json` prints `dee864fc 2026-08-26 test(p6): pin the pattern-episodes history route`; `git log -G "ws_contract.: "` on the same file prints only `4314b60a 2026-07-12` | 2026-09-26 |
| PR149 | G leaves every existing mock row as it was: each domain draws from its own seeded stream, and G only adds lines | mechanism | `history.ts:840` (`seededStream(product, domain)`); G's staged numstat `75 0` `events.ts`, `17 0` `history.ts`, `3 0` `types/history.ts`, `39 0` `history_api.py` (W135) | 2026-09-26 |
| PR150 | U10's red commit fails exactly six pytest tests (65 pass) and one kit contract test (71 pass), each with the message the brief names | measured | W135 | 2026-09-26 |
| PR151 | At G the two pytest files pass 71 and the kit contract test passes 73 | measured | W135 | 2026-09-26 |
| PR152 | The mock serves 240 ledger rows per product, each with the contract's fifteen keys, 48 of them emits, on the mock's own contracts, with reasons in the ledger's five shapes | measured | W135: an untracked dump test at `f86a7f9` | 2026-09-26 |
| PR153 | Every U10 check command finished under 25,000 ms; the longest was R's pytest at 3,707 ms in a fresh worktree | measured | W135, W136 | 2026-09-26 |
| PR154 | A fresh worktree needs no Python warm-up before U10's commands (a reason not to add one) | measured | W136: R's pytest in a new `git worktree` at `bdeb93c`, 0 `__pycache__` under `src` and `tests`, the same six failures in 3,707 ms | 2026-09-26 |
| PR155 | After U10 `tsc -b` exits 0, the terminal and kit titles gain exactly one (`missing=0 added=1`, the ledger's row-key case), the tower project passes 24 files and 230 tests, `eslint .` prints the 8-error set equal to U09's line for line, and knip's output equals U08's | measured | W136 | 2026-09-26 |
| PR156 | After U10 `headless-tower.mjs` passes 85 checks, the two MECH timeline checks among them | measured | W136 | 2026-09-26 |
| PR157 | U10 changes seven paths and no Markdown file, so it runs no Vale comparison (a reason not to run it) | measured | W136: `git diff --name-only 321cb00 HEAD` on scratch at `f86a7f9` counts 7, `-- '*.md'` prints nothing, `-- '*.json'` prints `frontend/contract/ws_contract.json` | 2026-09-26 |
| PR158 | U10 touches a read path only, so it isn't a high-risk surface and carries no mutation routine (a reason not to run one) | mechanism | the seven paths of PR157; `DOMAINS` is read by `get_history` (`history_api.py:1187`), which selects from the table and writes nothing; PR149's numstat adds lines only | 2026-09-26 |
| PR159 | Before batch 2's deploy the product image has no `ledger_gate_decisions` domain, and U10's code gives it `at pg optional True`, so the deploy check's line can only come from the new image | measured | W136: `docker run --rm --entrypoint python booksmart-booksmart -c "<the import>"` against the image created 2026-09-25T16:34:55Z ended `KeyError: 'ledger_gate_decisions'` in 4,807 ms; the same import on scratch at `f86a7f9` printed `at pg optional True` | 2026-09-26 |
| PR160 | With U10 applied, the default full run passes and ruff is clean | measured | W136: `8429 passed, 2 skipped, 26 deselected, 242 warnings in 251.02s` (258,324 ms by the wrapper), exit 0; ruff `All checks passed!` in 438 ms | 2026-09-26 |
| PR161 | The brief as finally written reproduces U10 exactly: two replays from `321cb00` gave R and G the same trees as the first run | measured | W136: `git rev-parse <sha>^{tree}` gives `4c867347` for R and `0e2d7b41` for G on `run3-u10`, `run3-u10b` and `run3-u10c` | 2026-09-26 |

### Ledger topic (U11)

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR162 | `publish_sync` has no raise that reaches its caller in production, so a `try` around the new publish would be dead code (a reason not to add one) | mechanism | W137: `core/event_bus.py:94-98` catches `RuntimeError` around `get_running_loop()` and `create_task`; `:60-86` runs the handlers inside the scheduled task and catches their exceptions there | 2026-09-26 |
| PR163 | A raise inside the new publish costs neither the stored row nor the arm, because it is the last call in the flush's `try`, whose `except` logs `episodes.ledger_failed` | mechanism | scratch `56fd822`: `runner.py:776-778` (store, arm, publish), `:779-785` (the `except`) | 2026-09-26 |
| PR164 | A runner writes gate rows only once it is subscribed to a bus, so a product with gate rows has a bus in its runner | mechanism | W137: `main.py:2604-2630` subscribes the runner only under `log_enabled`; `runner.py:301-323` is the only place `_event_bus` is set, and an unsubscribed runner receives no event, so it never reaches `_flush_ledger` | 2026-09-26 |
| PR165 | All three products wrote gate rows in the 7 days before 2026-09-26 00:12Z | measured | W134: the per-day counts over those 7 days are ES 156.4, GC 44.7 and NQ 61.3, none zero | 2026-09-26 |
| PR166 | ES logs 156.4 gate decisions a day on average over 7 days, GC 44.7 and NQ 61.3 | measured | W134, per-day counts from the `psql` probe | 2026-09-26 |
| PR167 | EPISODE, the last live topic added, keeps a replay ring of 50 | mechanism | W137: `server.py:274-297` `_HISTORY_TYPES`, ending `"EPISODE": 50` | 2026-09-26 |
| PR168 | A LEDGER frame is written to the replay state file with every other ring, because only `DEPTH_SNAPSHOT` is excluded (a reason for no persistence change) | mechanism | scratch `56fd822`: `server.py:311` `_PERSIST_EXCLUDED_TYPES = frozenset({"DEPTH_SNAPSHOT"})`, read at `:709` and `:752` | 2026-09-26 |
| PR169 | Nothing in the frontend subscribes to LEDGER after U11: the only references are the kit's type, its list, and the mock (a reason not to add it to the mock's `SLOW_EVENTS` or the latest-frame cache) | measured | W139: `git grep -n -e "'LEDGER'" -e '"LEDGER"' -e LedgerEvent -- frontend/src frontend/apps frontend/packages` at `56fd822` prints lines of `types/events.ts`, `mock/fixtures/events.ts` and `mock/history.ts` only; the control `'EPISODE'` prints 35 lines | 2026-09-26 |
| PR170 | EPISODE isn't in the mock's `SLOW_EVENTS` either, so no live topic added since has needed it | mechanism | scratch `f86a7f9`: `packages/kit/src/services/mock/orchestrator.ts:36-58` | 2026-09-26 |
| PR171 | No kit test requires the mock orchestrator to emit every contract event (a reason not to add LEDGER to it) | measured | W139: a grep for `SLOW_EVENTS\|CONTRACT_EVENT_TYPES` over `frontend/` without `node_modules` finds `SLOW_EVENTS` only at `orchestrator.ts:36` and `:118`; the contract test reads `CONTRACT_EVENT_TYPES` and `buildEvent`, not the orchestrator | 2026-09-26 |
| PR172 | The live frame and the stored row are built by one function, so the frame can't carry a field the history row lacks | mechanism | scratch `56fd822`: `serializers.py`'s `serialize_ledger` calls `gate_decision_to_row_dict` (`core/models.py:846-879`) and renames only `at` | 2026-09-26 |
| PR173 | The contract's parametrized case checks that the contract's fields are a subset of a frame's, so an extra key passes it; only an exact-key test catches one | mechanism | `tests/websocket/test_frontend_contract.py:215-218` (`missing = required - actual`) | 2026-09-26 |
| PR174 | U11's red commit fails exactly 5 runner tests (118 pass), 37 websocket tests (95 pass) and 1 kit contract test (72 pass), each with the message the brief names | measured | W138, at `0f599fd` | 2026-09-26 |
| PR175 | At G the runner file passes 123, the four websocket files 132, and the kit contract test 74 | measured | W138, at `56fd822` | 2026-09-26 |
| PR176 | Each of the thirteen mutants fails exactly the tests the brief names, and each revert leaves the tree at G | measured | W138: every mutant `CHECK pytest exit=1` with the named `FAILED` lines, every revert `CHECK clean exit=0 lines=0` | 2026-09-26 |
| PR177 | G3 is still closed: TO12 is unruled [EXPIRED 2026-09-26: TO12 was ruled that day, PR280] | measured | grep `TO12\|TO13` over `tasks/operator-rulings.md` (8,767 lines, last changed `7e19b7c2`): `:8521`, `:8538` and `:8685` say they wait or come back to the operator; no line rules them | 2026-09-26 |
| PR178 | Every U11 implementer command finished under 25,000 ms; the longest single command was R's websocket pytest at 7,413 ms, and the longest mutant end to end 7,403 ms | measured | W138, W139 (the replay's slowest 7,238 ms) | 2026-09-26 |
| PR179 | A fresh worktree needs no Python warm-up before U11's commands (a reason not to add one) | measured | W139: in a new `git worktree` at `0f599fd` with 0 `__pycache__`, R's runner pytest took 6,131 ms and the websocket files 6,922 ms, with the same failures | 2026-09-26 |
| PR180 | After U11 `tsc -b` exits 0, the terminal and kit titles gain exactly one (`added=1`, the mock's LEDGER fixture case), the tower project passes 24 files and 230 tests, and `eslint .` prints the 8-error set equal to U10's line for line | measured | W139 | 2026-09-26 |
| PR181 | After U11 knip's output equals U10's except that `LargeTradeFtEvent`'s line moves from `events.ts:352:18` to `:353:18`, and `LedgerEvent` isn't reported | measured | W139: `Compare-Object` prints those two lines only; `Select-String LedgerEvent` over the output counts 0 | 2026-09-26 |
| PR182 | After U11 `headless-tower.mjs` passes 85 checks | measured | W139 | 2026-09-26 |
| PR183 | U11 changes thirteen paths and no Markdown file, so it runs no Vale comparison (a reason not to run it) | measured | `git diff --name-only f86a7f9 HEAD` on scratch at `56fd822` counts 13, `-- '*.md'` counts 0, `-- '*.json'` prints `frontend/contract/ws_contract.json` | 2026-09-26 |
| PR184 | Before batch 2's deploy the product image has neither the LEDGER topic nor `_publish_gate_decision`, and U11's code has both, so the deploy check's `True True` can only come from the new image | measured | W139: a throwaway `docker run --rm` of the image created 2026-09-25T16:34:55Z printed `False False` in 1,327 ms; scratch at `56fd822` printed `True True` | 2026-09-26 |
| PR185 | With U11 applied, the default full run passes and ruff is clean | measured | W139: `8438 passed, 2 skipped, 26 deselected, 242 warnings in 256.74s` (262,628 ms by the wrapper), exit 0; ruff `All checks passed!` in 535 ms | 2026-09-26 |
| PR186 | The brief as finally written reproduces U11 exactly: a replay from `f86a7f9` gave P, R and G the same trees as the first run and every mutant the same failures | measured | W139: trees `befb50b`, `1ae1b2c` and `ca311cf` on `run3-u11` and `run3-u11b` | 2026-09-26 |

### Alerts table (U12)

Line numbers are at scratch `56fd822` unless a row says otherwise (W140). Database rows were read
with the sanctioned `psql` probe from the main tree, read-only.

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR187 | `_send_monitoring_alert` has exactly two callers, the threshold path and `_deliver_alert`, and `_deliver_alert` is reached only from `_safe_alert`'s three sites | mechanism | a grep for `_send_monitoring_alert\|_deliver_alert\(\|_safe_alert\(` over `src/`: `monitoring/service.py:1253`, `:1299`, `:1283`, and the three sites `:1332`, `:1356`, `:1388` | 2026-09-26 |
| PR188 | On every alert path a severity, a text and the service's instrument are in scope, and on the threshold path a rule name and a reading too | mechanism | `service.py:1204` (`state_key`), `:1213` (`value`), `:1249-1253`; `:1269` (`_safe_alert(self, text, *, severity)`); `:423` | 2026-09-26 |
| PR189 | The indicator-reset alert carries no reading, so a `value` column must admit NULL | mechanism | `service.py:1356` (`self._safe_alert(f"Indicator state reset ({reason})", severity="INFO")`) | 2026-09-26 |
| PR190 | The monitoring service's instrument is the product root and is never `None` | mechanism | `service.py:423` (`self._instrument = instrument or get_active_product().root_symbol`); main tree `src/booksmart/main.py:3574` (`instrument=product_spec.root_symbol`) | 2026-09-26 |
| PR191 | The monitoring service's own rows in `system_metrics` carry the root, not the contract | measured | W140: `system_metrics.instrument` over the last 15 minutes, `ES` 2112, `GC` 1968, `NQ` 2016 rows | 2026-09-26 |
| PR192 | Which Telegram topic an alert reaches is decided by the bot from the severity and the profile's thread map, so the alert path doesn't hold it (a reason for no `sent_to` column) | mechanism | `telegram/bot.py:679-688` | 2026-09-26 |
| PR193 | The threshold path's `now` is the monitoring cycle's wall clock, so a `created_at` column would record the same instant as `at` (a reason not to add one) | mechanism | `service.py:577` (`now = datetime.now(timezone.utc)`), `:623` (`await self._evaluate_thresholds(threshold_snapshot, now)`) | 2026-09-26 |
| PR194 | Each product fired 17 to 20 [WRONG: 16 to 20, since NQ's counts sum to 16; the same captures re-counted at 04:00Z gave GC 20, ES 17, NQ 16, W143] alerts in the ten hours measured, about 40 to 50 a day (a reason for a plain table with no retention) | measured | W140: the three products' full docker-log captures, `monitoring.alert_fired` GC 16, ES 15, NQ 14, plus the `_safe_alert` sites' lines, with the scheduler's lines as the control | 2026-09-26 |
| PR195 | Retention in this schema is set only on hypertables, and 0043's plain table has none | measured | `Select-String add_retention_policy` over `alembic/versions/0*.py`: `0002:58`, `0013:129`, `0016:45`, `0020:65`, `0035:87` only | 2026-09-26 |
| PR196 | A fixed-precision `numeric` value column overflowed at 10^10 and froze every metric write (a reason for `DOUBLE PRECISION`) | mechanism | `alembic/versions/0024_widen_system_metrics_value.py`; `core/models.py:401-405` | 2026-09-26 |
| PR197 | A history domain keyed `product` filters `instrument = <root>` exactly and orders by its stamp, newest first, so an alerts page reads by `(instrument, at)` | mechanism | `websocket/history_api.py:1405-1406`, `:1475-1483`, `:1519` | 2026-09-26 |
| PR198 | A migration index that no model declares already exists, and `core/models.py` declares no composite index anywhere (a reason the new model declares none) | mechanism | `0043_ledger_gate_decisions.py:56-59` against `core/models.py:324-350`; a grep for `__table_args__\|Index\(` over `core/models.py` finds nothing (W140) | 2026-09-26 |
| PR199 | The live database is at revision `0047` and has no `monitoring_alerts` table | measured | W140: `select version_num from alembic_version` returned `0047`; `information_schema.tables` has no `monitoring_alerts` row | 2026-09-26 |
| PR200 | No migration numbered 0048 or 0049 exists on any branch of the main tree | measured | main tree at `a04532e9`: `git log --all --name-only --format='' -- alembic/versions` names `versions/0048` 0 times, `versions/0049` 0 times, the control `versions/0047` 3 times | 2026-09-26 |
| PR201 | The chain has one head today, and a second file declaring revision 0048 on 0047 makes `ScriptDirectory.get_heads()` return two entries, so a head count catches a duplicate number as well as a fork | measured | W140: heads `['0047']` at `56fd822`; `scratchpad/u12-dupchain-a/` gave `['0048', '0048']` with `UserWarning: Revision 0048 is present more than once` | 2026-09-26 |
| PR202 | A new public model fails `test_0005_covers_all_core_model_tables_not_already_migrated` unless `PREEXISTING_MIGRATION_TABLES` names its table | mechanism | `tests/test_core_postgres_migration.py:67-77`, `:11-40` | 2026-09-26 |
| PR203 | `tests.episodes` can't be imported, because site-packages holds a regular `tests` package that shadows the repo's | measured | from scratch's root with `PYTHONPATH=src`: `import tests` resolves to `...\Python312\Lib\site-packages\tests\__init__.py`, and `import tests.episodes.ddl_reader` ends `ModuleNotFoundError: No module named 'tests.episodes'` | 2026-09-26 |
| PR204 | `deploy.ps1` applies `alembic upgrade head` with the new image before any product restarts, and a failure aborts the deploy with the live app untouched | mechanism | `scripts/deploy.ps1:578-589`, `:623-629` at `56fd822` (`:572-575` in the main tree, before U06) | 2026-09-26 |
| PR205 | Nine test modules create the whole metadata on SQLite, and `GateDecisionLogModel`, built from the same column types the new model uses, is already in it | mechanism | W140; `tests/websocket/test_history_ledger_gate_decisions.py:63`; `core/models.py:324-350` | 2026-09-26 |

The rows below were measured by U12's dry runs, replay and proof (W141).

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR206 | From `tests/`, ruff sorts `alembic` as third-party and `booksmart` as first-party, so R.2 separates the two imports with a blank line | measured | W141: the first dry run's R `ruff` exited 1 with I001 on `tests/test_core_postgres_migration.py`; with the blank line, `All checks passed!` in the second dry run and the replay | 2026-09-26 |
| PR207 | R, applied to `56fd822`, fails exactly the four new-file tests with the messages the brief names, and passes the other five | measured | W141: `4 failed, 5 passed` in the dry run, the replay and the cold worktree, the same four `FAILED` lines each time | 2026-09-26 |
| PR208 | G turns R green, and both commits pass the pre-commit hook | measured | W141: `9 passed`; `COMMIT R ok sha=bc7776f files=2`, `COMMIT G ok sha=0e99fde files=2`, and `541bf47`, `bf67969` in the replay | 2026-09-26 |
| PR209 | Each of M1 to M6 fails exactly the tests the brief names, and each revert leaves the tree clean | measured | W141: the same `FAILED` sets in the dry run and the replay; every revert `CHECK clean exit=0 lines=0` | 2026-09-26 |
| PR210 | Through `alembic/env.py` on the pinned Timescale image, 0048 creates the seven columns and two indexes, the table, key, sequence and lookup index count 4 after the upgrade and 0 after the downgrade, and the version returns to 0047 | measured | W141: `PROOF ok ms=11689` and `PROOF ok ms=10223`, `u12-proof-run3.txt` | 2026-09-26 |
| PR211 | The proof fails on a wrong index and on a downgrade that drops nothing | measured | W141: N1 (index on `(at)`) failed at `indexes`; N2 (downgrade `pass`) failed at the second `objects`, which printed `4` | 2026-09-26 |
| PR212 | Through `env.py`, `alembic upgrade` and `downgrade` print nothing on success and `alembic current` prints only `0048 (head)`, so gate 12 can list the proof's whole output | measured | W141: `u12-proof-run3.txt` holds no `upgrade \|` or `downgrade \|` line and one `current \|` line | 2026-09-26 |
| PR213 | `alembic upgrade head` refuses a chain with two heads, both for a duplicate 0048 and for a fork on 0046 | measured | W141: `FAILED: Multiple head revisions are present for given argument 'head'` in `u12-dup-upgrade.txt` and `u12-fork-upgrade.txt` | 2026-09-26 |
| PR214 | U12 runs without `frontend/node_modules` (a reason to skip the protocol's `npm ci` and step 2) | measured | W141: the replay's log `node_modules=False`, every command's exit as the brief names; `Select-String node\|npm\|frontend` over `scripts/hooks/pre-commit` 0 against `python` 15 | 2026-09-26 |
| PR215 | A fresh worktree needs no Python warm-up before U12's commands (a reason not to add one) | measured | W141: R's pytest in `u12-cold-r` 3,178 ms by `check.mjs`, beside a running full suite | 2026-09-26 |
| PR216 | With U12 applied, the default full run passes and ruff is clean | measured | W141: `8443 passed, 2 skipped, 26 deselected, 242 warnings in 258.82s` (264,538 ms); ruff `All checks passed!` in 322 ms | 2026-09-26 |
| PR217 | No migration file numbered 0048 exists in the main tree or its history, and the tree's last migration is 0047 | measured | W141, 03:09:08Z: `versions/0048` 0 against the control `versions/0047` 3; `0048_*` 0 against `0047_*` 1; `ls-tree` last line `0047_narrative_shadow_envelope.py` | 2026-09-26 |
| PR218 | The live database is at `0047` with no `monitoring_alerts` columns and no index on it | measured | W141, 03:12:14Z: the sanctioned `psql -At` printed `0047`, `0` and no index row | 2026-09-26 |
| PR219 | Nothing in the tree runs alembic's autogenerate (a reason not to register 0048's index with `env.py`) | measured | W141: a grep for `autogenerate` over scratch outside `frontend/` matches only `alembic/env.py:22`, a comment | 2026-09-26 |
| PR220 | `env.py`'s `MIGRATION_MANAGED_INDEXES` doesn't name 0043's migration-only lookup index | mechanism | `alembic/env.py:31-36` against `0043_ledger_gate_decisions.py:56-59` | 2026-09-26 |

### Alert write (U13)

Line numbers are at scratch `0e99fde` (U12's G) unless a row says otherwise (W142). Database rows
were read with the sanctioned `psql` probe from the main tree, read-only.

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR221 | `_send_monitoring_alert` renders the alert and then awaits the Telegram send, and its only callers are the threshold path, which awaits it with no `try`, and `_deliver_alert`, which logs a failed send | mechanism | `monitoring/service.py:1291-1295`, `:1253`, `:1297-1301` | 2026-09-26 |
| PR222 | The reconnect and pipeline sites hold the rule's own `now`; the indicator reset holds no time and no reading | mechanism | `service.py:1312`, `:1331-1337`; `:1372`, `:1385-1388`; `:1345-1357` | 2026-09-26 |
| PR223 | Two threshold rules share `bridge.feed_age_seconds`, and only `state_key` tells them apart | mechanism | `service.py:1201-1204`, `:204-234` | 2026-09-26 |
| PR224 | The pipeline alert's gauge and cooldown key are both `options.pipeline_duration_ms` | mechanism | `service.py:1373`, `:1378` | 2026-09-26 |
| PR225 | The reconnect alert fires on the count in its 30-minute window, and the cumulative total is a separate gauge, `feed.reconnects` | mechanism | `service.py:1322` (`if len(self._reconnect_window) < _RECONNECT_RATE_COUNT: return`), `:1314` | 2026-09-26 |
| PR226 | `BatchWriter.add` is synchronous and never awaits, so queuing a row can't delay the send after it | mechanism | `recorder/batch_writer.py:188-225` | 2026-09-26 |
| PR227 | A row queued under a key missing from `_TABLES` is accepted by `add` and lost at the flush as a write error, after about 0.75 s of retries | mechanism | `batch_writer.py:84-115`, `:285-303`, `:311-346`, `:408-409` | 2026-09-26 |
| PR228 | The monitoring service is handed the recorder stack's writer object, which is `None` unless Postgres is ready, the feed is NATS, and the recorder or heatmap store is on | mechanism | `main.py:3562-3575`; `:1891-1906` | 2026-09-26 |
| PR229 | Each of the three live products' monitoring services holds a writer that flushes | measured | W142, 03:33:36Z: `recorder.enabled` 1.0 on 24 rows per product in 15 minutes, `rows_written` rising for ES, GC and NQ | 2026-09-26 |
| PR230 | Without table 0048, each alert row's failure would fire two CRITICAL recorder alerts whose own rows fail in turn, a loop held to one alert per rule per 600 s, and the deploy path never runs the image without the table (a reason for no guard against the loop) | mechanism | `recorder/coverage.py:172-213`; `batch_writer.py:205-208`; `service.py:272-305`, `_COOLDOWN_SECONDS`; scratch `scripts/deploy.ps1:623-636` | 2026-09-26 |
| PR231 | The deployed image has neither the alert write nor the `_TABLES` entry | measured | W142: `docker run --rm --entrypoint python booksmart-booksmart -c "..."` printed `False False`, exit 0, 2,073 ms, image built 2026-09-25T16:34:55Z | 2026-09-26 |
| PR232 | One test line calls `_deliver_alert`, and none calls `_send_monitoring_alert` or `_safe_alert`, so threading parameters through them edits one test line, an ACT | measured | a grep for `_deliver_alert\(\|_send_monitoring_alert\|_safe_alert` over scratch outside `frontend/`: in `tests/` only `test_monitoring.py:916` (the call), `:978` (a docstring) and `:1071` (a test name) | 2026-09-26 |
| PR233 | This repo's structlog caches a logger on first use, so an assertion through `capture_logs` depends on test order (a reason to patch the module's logger instead) | mechanism | `core/logging.py:55` (`cache_logger_on_first_use=True`); the patch precedent `tests/test_monitoring.py:203` | 2026-09-26 |
| PR234 | Ruff selects no `ARG` rule here, so a parameter P threads and doesn't read yet passes the lint | mechanism | `pyproject.toml:93-104`, `:122` | 2026-09-26 |
| PR235 | `tests/test_monitoring.py` passes 106 tests at `0e99fde` | measured | W142: `106 passed in 7.49s`, `CHECK pytest exit=0 ms=9796` | 2026-09-26 |
| PR236 | P changes no behaviour: with it applied, `tests/test_monitoring.py` still passes 106 | measured | W143: `u13a-p2-pytest.txt` `106 passed in 6.25s`, `CHECK pytest exit=0 ms=8690` | 2026-09-26 |
| PR237 | R fails nine of its ten tests on P's code, each for the missing row or write, and passes the no-writer test | measured | W143: `u13a-r2-pytest.txt`, the nine `FAILED` lines U13's Run step R names, `9 failed, 1 passed in 1.40s`; seven `E` lines `expected one monitoring_alerts row, got []`, one `expected one write attempt, got []`, one `assert (0, 0) == (1, 0)` | 2026-09-26 |
| PR238 | G turns R green without breaking the old file: 116 pass | measured | W143: `u13a-g2-pytest.txt` `116 passed in 7.91s`, `CHECK pytest exit=0 ms=10021` | 2026-09-26 |
| PR239 | Each of the fourteen mutants fails exactly the tests U13 names, and each revert restores G byte for byte | measured | W143: every `u13a-m<i>-pytest.txt` exits 1 with the named `FAILED` set (M1 9 of 10, M7 4 of 10, the rest 1 of 10), every `u13a-m<i>-clean.txt` `CHECK clean exit=0 lines=0` | 2026-09-26 |
| PR240 | M7 dies only because the tests' default product differs from the service's: with no `BOOKSMART_PROFILE` and no `RITHMIC_ROOT_SYMBOL`, `_active_product_id()` gives GC, and the tests build the service for ES | mechanism | `service.py:48-54` reads `get_active_product()`; `products/registry.py:44-54` resolves it through the provider; `core/active_instrument.py:713-716` builds that from the environment, and `:234`, `:244` fall to `"GC"` when both are unset; U13's R.1 `_service` passes `instrument="ES"` | 2026-09-26 |
| PR246 | Neither `BOOKSMART_PROFILE` nor `RITHMIC_ROOT_SYMBOL` is set in this host's shell, so M7 dies here | measured | W143: PowerShell `[bool]$env:BOOKSMART_PROFILE` False, `[bool]$env:RITHMIC_ROOT_SYMBOL` False, the control `[bool]$env:PATH` True | 2026-09-26 |
| PR241 | The whole suite passes at U13's G: 8453 passed, ten more than U12's 8443, and ruff is clean | measured | W143: `u13a-full-pytest.txt` `8453 passed, 2 skipped, 26 deselected, 242 warnings in 244.95s`, `exit=0 ms=251239`; `u13a-full-ruff.txt` `All checks passed!`, 462 ms | 2026-09-26 |
| PR242 | U13 runs without `frontend/node_modules` and with no bytecode, every command under 11 s (a reason to skip the protocol's `npm ci` and step 2) | measured | W143: `u13b-times.txt`, `node_modules=False`, slowest P's pytest 10,238 ms | 2026-09-26 |
| PR243 | A replay of the final brief makes the same three trees as the dry run | measured | W143: `rev-parse <sha>^{tree}` for `run3-u13~2..~0` and `run3-u13b~2..~0`, `7f8c4d23...`, `3ba4b011...`, `a3978076...` on both | 2026-09-26 |
| PR244 | The live product logs carry each alert path's line and the recorder's failure line as literal text a capture can count | measured | W143: `docker compose ... logs --no-color` per product at 04:00Z, 206 to 252 ms, newest stamp 04:00:38Z; `alerts=` GC 20, ES 17, NQ 16; `recorder.batch_write_failed table=` 5, 5, 6 | 2026-09-26 |
| PR245 | The image import that gates the deploy still prints `False False` | measured | W143: `docker run --rm --entrypoint python booksmart-booksmart -c "..."`, exit 0, 1,504 ms, image built 2026-09-25T16:34:55Z | 2026-09-26 |
| PR261 | Reading the stamp from a capture's last line prints `none` when that line has no stamp, and the last stamped line doesn't (added in run 4, for gate 13) | measured | W145: a copy of `u13-gatelog-booksmart.txt` with a non-JSON last line, old `none`, new `2026-09-26T04:00:38.839492Z`; the unplanted captures give the same stamp both ways | 2026-09-26 |
| PR262 | The widest gap between consecutive stamped lines in the three products' logs over 16 hours was 300 s, so a freshness limit of exactly 300 s can fail a healthy quiet product | measured | W145: today's captures, 2,235, 4,583 and 3,768 stamped lines, max gap 300 s each, 2, 3 and 0 gaps a fraction over 300 s | 2026-09-26 |
| PR263 | A `_safe_alert` that can't schedule its send logs `monitoring.alert_no_loop` or `monitoring.alert_schedule_failed`, queues no row, and its site still logs its own line (a reason gate 13 subtracts those two) | mechanism | scratch `c30bc86`: `monitoring/service.py:1285-1295`, the site lines at `:1376`, `:1400`, `:1439` after the `_safe_alert` calls | 2026-09-26 |
| PR264 | The live stack has been stopped since about 08:31Z on 2026-09-26, so run 4 can make no live database read | measured | W145: `docker ps -a` at 18:06Z, every container `Exited ... 10 hours ago`; gate 13's `psql` printed `service "timescaledb" is not running` | 2026-09-26 18:06Z |

### Alerts history (U14)

Line numbers are at scratch `c30bc86` (U13's G) unless a row says otherwise (W144).

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR247 | The alert writer stores six columns besides `id`: `at`, `instrument`, `severity`, `rule`, `value`, and `message`, which is the alert's text before the Telegram rendering | mechanism | `monitoring/service.py:1306-1325` (the queued dict, `"message": text`), `:1300-1303` (`format_monitoring_alert` renders into `rendered`, and `_record_alert` gets `text`) | 2026-09-26 |
| PR248 | Every stored alert's `instrument` is its product's root, never a contract | mechanism | `service.py:1317` (`"instrument": self._instrument`); PR190 (`self._instrument` is the root) | 2026-09-26 |
| PR249 | `keying="product"` matches `instrument = <explicit instrument or the process's root>` exactly and replies with that key as `instrument` | mechanism | `websocket/history_api.py:1405-1406`, `:1478-1483` (equality unless the key ends in `%`), `:1235` | 2026-09-26 |
| PR250 | The registry reserves `product_stamped` for `optional` domains whose writer stamps a contract, and `optional` without it adds no instrument filter when none is given | mechanism | `history_api.py:852-855` (the field's comment), `:1394-1400` (`return str(explicit) if explicit else None`), `:1478` (no filter on a `None` key) | 2026-09-26 |
| PR251 | `market_briefs` is an existing `product`-keyed domain, so U14 adds no new keying | mechanism | `history_api.py:957-963` | 2026-09-26 |
| PR252 | The table has one stamp, `at`, set to when the rule fired | mechanism | `core/models.py:415`; `service.py:1254` (threshold `at=now`), `:1373` (reconnect), `:1398` (reset, the wall clock), `:1436` (pipeline) | 2026-09-26 |
| PR253 | A page is cut newest first by `ts_attr` and returned ascending by it, and a failed load is an empty page, not an error | mechanism | `history_api.py:1519`, `:1535`, `:1532-1534` | 2026-09-26 |
| PR254 | In the ten measured hours the fired alerts were `bridge.heartbeat_rtt_ms` WARNING 19 (readings 5073 to 21971), `bridge.feed_age_seconds.warning` WARNING 15 (68 to 137), `bridge.feed_age_seconds` CRITICAL 7 (187 to 224), `event_loop.lag_ms` WARNING 2 (2554 to 7379), `recorder.write_errors` CRITICAL 1 (5) and `recorder.ingest_loss_rows` CRITICAL 1 (2325) | measured | W144: 45 `monitoring.alert_fired` lines parsed from W143's three captures, equal to W143's 16 + 15 + 14 | 2026-09-26 |
| PR255 | The reset alert is INFO with no reading, and its text names the reason | mechanism | `service.py:1394-1398` | 2026-09-26 |
| PR256 | Nothing in the frontend names the domain before U14 (a reason for no `params` filter) | measured | W144: `git grep -c monitoring_alerts c30bc86 -- frontend/apps frontend/src` and `-- frontend/packages frontend/contract` print nothing; the control `ledger_gate_decisions` over `frontend/packages` prints four files | 2026-09-26 |
| PR257 | `RETENTION_DAYS` lists ten range-picker groups and no history domain added since, `ledger_gate_decisions` included (a reason U14 adds no entry) | mechanism | `websocket/hello.py:25-36`; PR146 | 2026-09-26 |
| PR258 | The kit's contract test reads the mock reply's `instrument` only as a string, and the mock already replies with the contract for the one `product` domain it has, `market_briefs` (a reason not to change `resolveInstrument`) | mechanism | `packages/kit/src/services/mock/fixtures/contract.test.ts:78`; `packages/kit/src/services/mock/history.ts:866-873` | 2026-09-26 |
| PR259 | U12 and U13 changed no frontend file, so U11's title report, lint and knip outputs are U14's comparison base | measured | W144: `git diff --name-only 56fd822 c30bc86 -- frontend` counts 0 against 8 paths unfiltered | 2026-09-26 |
| PR260 | Only `test_frontend_contract.py` compares the whole domain set with the contract; no other Python test iterates `DOMAINS` | measured | W144: the grep over `tests/`, whose other hits each name one domain | 2026-09-26 |
| PR265 | A stored alert, as the domain sends it, measures 179 to 419 bytes over the six rules that fired, so a 240 KiB page holds 586 to 1,372 of them (added in run 4) | measured | W146: `scratchpad/u14-rowsize.py` on scratch `c30bc86` with `PYTHONPATH=src`, each rule's template formatted at its highest measured reading: `rules 6 max 419 min 179 rows_per_240KiB_at_max 586 rows_per_240KiB_at_min 1372` | 2026-09-26 |
| PR266 | At PR254's mix the mean row is 244.0 bytes and a page holds 1,007, so the default cap of 1,000 and the byte budget end a page at about the same row (a reason for no cap change) | measured | W146: `scratchpad/u14-rowsize-mix.py`, same tree: `rows 45 mean_bytes 244.0 budget 245760 rows_per_page_at_mean 1007` | 2026-09-26 |
| PR267 | `monitoring_alerts` is created unqualified, as `ledger_gate_decisions` was, so it lives in `public` beside the table U10's `pg` domain reads (a reason for the `pg` store) | mechanism | scratch `c30bc86`: `alembic/versions/0048_monitoring_alerts.py:27` and `0043_ledger_gate_decisions.py:29`, each `CREATE TABLE IF NOT EXISTS <name> (`; `tasks/tower-plan/U12-migration-proof.ps1:53-54` expects `ON public.monitoring_alerts` | 2026-09-26 |
| PR268 | The live alert path holds no `id`: `_record_alert` queues six fields, and the sequence gives the row its `id` when the recorder's flush inserts it (a reason `id` stays off the wire) | mechanism | scratch `c30bc86`: `monitoring/service.py:1313-1322`; `core/models.py:414` (`BigInteger, primary_key=True, autoincrement=True`) | 2026-09-26 |
| PR269 | Beside PR254's 45, the same captures hold one reconnect-rate alert (window 2, total 2), seven indicator resets (reconnect 4, daily 3) and no pipeline alert (a reason the mock has no pipeline case) | measured | W146: `Select-String -SimpleMatch` over W143's three `u13-gatelog-<service>.txt`, GC `reconnect_rate=1 reset=3 pipeline=0`, ES `0 2 0`, NQ `0 2 0`, and GC's line `{"window_count": 2, "total": 2, "event": "monitoring.reconnect_rate_alert", ...}`; the reasons by product in W144 | 2026-09-26 |
| PR270 | Tower's MONITOR mockup lists every product's alerts in one table, each row marked GC, ES, NQ or `shared` (a reason the explicit root is pinned: U17 asks for each product by its root) | mechanism | `git show b3dceb55:docs/tower-mockup.html`, saved as `scratchpad/mockup-b3dceb55.html`: `:1249` (the header `Severity`, `Rule`, `Value`, `Product`, `Fired`, `Sent to`), `:1251-1260` | 2026-09-26 |
| PR271 | The kit's contract test makes one row-key test per name in `CONTRACT_HISTORY_DOMAINS`, so naming the domain adds exactly one test title | mechanism | scratch `c30bc86`: `packages/kit/src/services/mock/fixtures/contract.test.ts:72-84` | 2026-09-26 |
| PR272 | Both `core.models` import blocks U14 edits sort names without regard to case (`SessionCVDModel` before `SVIAlertModel`), so `MonitoringAlertModel` goes between `LiquidityRegimeModel` and `SessionCVDModel` | mechanism | scratch `c30bc86`: `websocket/history_api.py:56-58`; `tests/websocket/test_frontend_contract.py:42-44` | 2026-09-26 |
| PR273 | In a fresh worktree after `npm ci`, the capped warm-up (`check.mjs` vitest and eslint) timed out on both passes, so the old protocol step 2 stops the unit before dispatch | measured | W148: four `CHECK ... TIMEOUT` lines at 25,465 to 25,493 ms | 2026-09-26 |
| PR274 | After one uncapped vitest and eslint run, the capped pair passed well inside the limit | measured | W148: uncapped 21,991 and 3,926 ms; then `check.mjs` 4,255 and 2,497 ms, and 4,049 and 2,673 ms | 2026-09-26 |
| PR275 | U14's brief replays from its final text to the dry run's trees | measured | W148: R `dd0da476...` and G `8f227de3...` in `run3-u14b`, equal to `b1c1922^{tree}` and `5d920c4^{tree}` | 2026-09-26 |
| PR276 | A `check.mjs` pytest can be killed as a `TIMEOUT` after pytest has printed its passing summary | measured | W148: G.2 printed `72 passed, 2 warnings in 5.63s`, then `CHECK pytest TIMEOUT after 25000 ms` | 2026-09-26 |
| PR277 | PR276's linger is intermittent: the same command at the same tree passed in seven reruns | observed | W148: held on the 7 measured, 3,044 to 4,356 ms, three of them in a fresh worktree | 2026-09-26 |
| PR278 | The linger is in the Python process, not in `check.mjs` | mechanism | `tasks/tower-plan/check.mjs:44-48` (`stdio: 'inherit'` for pytest, so no pipe outlives the child), `:72` (`close`) | 2026-09-26 |
| PR279 | U14 needs no Python warm-up (a reason not to add one) | measured | W148: R's pytest with 0 `__pycache__` under `src` and `tests`, `5 failed, 67 passed` in 9,362 ms | 2026-09-26 |

### Alert topic (U15)

Line numbers are at scratch `5d920c4` (U14's G) unless a row says otherwise (W149, W150).

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR280 | TO12, TO13 and autodesk 2.11 rows 7 and 16 were ruled on 2026-09-26 as recommended, so gates G1 to G4 are satisfied | measured | `git grep -n --fixed-strings "the Tower plan's four open decisions go with my recommendations" cf75f408 -- tasks/operator-rulings.md` printed `cf75f408:tasks/operator-rulings.md:8846:## 2026-09-26, the Tower plan's four open decisions go with my recommendations`; the entry, `:8846-8884` at `cf75f408`, read in run 4 | 2026-09-26 |
| PR281 | `_send_monitoring_alert` holds all six of the row's fields before it awaits the send | mechanism | `monitoring/service.py:1297-1304`: `severity`, `text`, `rule`, `value` and `at` are its arguments and `self._instrument` is the service's; `_record_alert` runs at `:1303` and the `await` is `:1304` | 2026-09-26 |
| PR282 | The send can hold its caller for seconds: it waits on the rate limiter, then makes up to three attempts with a wait of up to 10 s between them (a reason the publish goes before it) | mechanism | `telegram/bot.py:679-688` (`broadcast_monitoring` awaits `_send_to_topic`), `:360` (`await self._rate_limiter.acquire`), `:348-398` (three attempts, `min(retry_after or attempt * 2, _MAX_SEND_RETRY_WAIT_S)`), `:45` (`_MAX_SEND_RETRY_WAIT_S = 10`) | 2026-09-26 |
| PR283 | An exception from the send leaves `_send_monitoring_alert` before any line after the `await` runs: the threshold loop awaits it with no `try`, and `_deliver_alert` catches it only in its caller (a reason the publish goes before it) | mechanism | `service.py:1253-1255`, `:1327-1335` | 2026-09-26 |
| PR284 | In observe mode the send returns False without sending, and `_send_monitoring_alert` doesn't read the return, so a published alert means the rule fired, not that Telegram received it | mechanism | `bot.py:330-331`; `service.py:1304` | 2026-09-26 |
| PR285 | `publish_sync` schedules `publish` as a task and returns; its one failure, no running loop, is caught and logged, so it can't raise into `_send_monitoring_alert` or delay it | mechanism | `core/event_bus.py:88-98` | 2026-09-26 |
| PR286 | `publish` runs a synchronous handler inline inside its own task and awaits each coroutine handler's task, logging what a handler raises | mechanism | `event_bus.py:60-86` | 2026-09-26 |
| PR287 | `subscribe` appends with no check for a repeat, so a test that calls `_install_subscriptions` once gets one frame per publish | mechanism | `event_bus.py:41-49` | 2026-09-26 |
| PR288 | The WebSocket server subscribes `_on_event` to each type in `EVENT_TYPES` in `_install_subscriptions`, which `start()` calls; the constructor doesn't, so a test calls it itself (this corrects W149, W150) | mechanism | `websocket/server.py:469-472`, `:479-497` | 2026-09-26 |
| PR289 | `_on_event` serializes, encodes, buffers and broadcasts inside one `try` that logs, so a frame that can't be serialized or encoded is dropped with a log line and no caller sees an error | mechanism | `server.py:1068-1096` | 2026-09-26 |
| PR290 | A type named in `_HISTORY_TYPES` is kept in a ring of that length, and every type but `DEPTH_SNAPSHOT` is persisted across a restart | mechanism | `server.py:279-306`, `:311`; `_buffer_message` `:698-710` (W149) | 2026-09-26 |
| PR291 | `serialize` raises `ValueError("No serializer registered for ...")` for a type with no registered serializer | mechanism | `websocket/serializers.py:62-71` | 2026-09-26 |
| PR292 | `src` builds exactly one `MonitoringService` | measured | `git grep -n --fixed-strings "MonitoringService(" 5d920c4 -- src` printed one line, `main.py:3562` | 2026-09-26 |
| PR293 | That call is in `main()`, where `event_bus` is the bus `WebSocketServer` is given | mechanism | `main.py:2355` (`event_bus = EventBus()`, the one such assignment), `:3125` (`WebSocketServer(`), `:3562-3575`; `main` opens at `:2179` and the next top-level `def` is `run` at `:6752` (W149) | 2026-09-26 |
| PR294 | The service takes no bus today | mechanism | `service.py:400-423` | 2026-09-26 |
| PR295 | `booksmart/monitoring/__init__.py` is one docstring line, so `serializers.py` and `server.py` can import a new `monitoring/events.py` without loading `service.py` and its `telegram` imports | mechanism | W149's read of the file; `service.py:27-38` (its imports) | 2026-09-26 |
| PR296 | U14's history row for an alert is `ts` (ISO), `instrument`, `severity`, `rule`, `value` (a `float` or null) and `message` | mechanism | `websocket/history_api.py:706-720`, `_f` `:105-106`, `_iso` `:113-114` | 2026-09-26 |
| PR297 | Nothing in the frontend or in `src` reads MONITORING_ALERT before U15 (a reason for no version bump and no reader to change) | measured | `git grep -n --fixed-strings "MONITORING_ALERT" 5d920c4 -- frontend/apps frontend/src frontend/packages frontend/contract src` printed one line, the mock's section heading `packages/kit/src/services/mock/fixtures/events.ts:1187`; the control `git grep -c --fixed-strings "'LEDGER'" 5d920c4 -- frontend/packages frontend/apps frontend/src` printed two files | 2026-09-26 |
| PR298 | 18 of the service's 56 `set_gauge` calls pass a value not written as `float(...)` or a float literal | measured | `scratchpad/u15-gauges.py` (an AST walk over `service.py`) printed `TOTAL 56 NOT_FLOAT_WRAPPED 18` with each site's line, key and expression | 2026-09-26 |
| PR299 | Every value an alert can carry is a Python `float` or `None` (a reason for no coercion in the serializer) | mechanism | the threshold value is the gauge as set (`service.py:604`, `:1213`; `monitoring/registry.py:65-75` stores it as given); each of PR298's 18 sites that sets a thresholded key sets a float by its source line: `event_loop.lag_ms` `:593` (`:570` `max(0.0, ...)`, `:473`, `:594`), `process.memory_mb` `:639` (`:637` true division), `feed.connected` `:698` (`:695`, `:697`), `bridge.connected` `:749` (`:748`), `options.connected` `:803`, `db.healthy` `:866` (`:865`), `db.tape_stalled` `:926`, `db.tape_dark_against_peers` `:939`, `db.pgdata_growth_gb_per_day` `:1086` (`:1082`), `db.pgdata_days_to_full` `:1116` (`:389` `9999.0`) and `:1122` (`:1121`); the other twelve set keys no rule reads; the public passthrough `:514` is called only with `float(...)` or a literal for `specialist.*` and `seed.*` keys (`ai/orchestrator.py:2737-2745`, `:2826`, `:3068-3076`, `:3154`; `main.py:6328-6341`); the reconnect and pipeline sites pass `float(...)` (`service.py:1372`, `:1435`) and the reset `None` (`:1397`) | 2026-09-26 |
| PR300 | `EVENT_BUILDERS` is the one map in the frontend typed over every contract event type, so a new type needs one builder there and no other map | measured | `git grep -n -E "Record<(WireEventType\|ContractEventType)\|in keyof WireEventMap\|\] as const satisfies" 5d920c4 -- frontend/packages frontend/apps frontend/src` printed `packages/kit/src/services/mock/fixtures/events.ts:1308` and two unrelated `satisfies` lines in `src/features/flow/regimeTransition.ts` | 2026-09-26 |
| PR301 | `event_bus=event_bus,` appears three times in `main.py` outside the monitoring call, the last after it, so a test that slices the source from `MonitoringService(` to the next `event_bus=event_bus,` still passes with the call's own keyword removed (a reason the wiring test parses the AST) | measured | `git grep -n --fixed-strings "event_bus=event_bus," 5d920c4 -- src/booksmart/main.py` printed `:2400`, `:2916` and `:6623` | 2026-09-26 |
| PR302 | The suite already reads `main.py` through `ast` to pin a wiring | mechanism | `tests/test_flow_absorption.py:725-770` | 2026-09-26 |
| PR303 | The contract's field lists leave out `eventType`, and the kit's contract test makes one fixture test per name in `CONTRACT_EVENT_TYPES` and fails its enumeration test while the contract holds a name the kit lacks | mechanism | `frontend/contract/ws_contract.json:3` ("eventType is implicit, excluded"); `packages/kit/src/services/mock/fixtures/contract.test.ts:33-37`, `:54-62` | 2026-09-26 |
| PR304 | The one-line forms of the two `test_new_events.py` imports U15 widens measure 103 and 111 characters, over the project's line length of 100, and the widened `_events` import in `test_replay_persistence.py` measures 86 | measured | W149: PowerShell `"<line>".Length` printed `103`, `111` and `86`; `pyproject.toml:85` [WRONG: `:87`, at `5d920c4` and on main, re-read in run 4] (`line-length = 100`), which ruff's isort rule `I` (selected at `:96`) wraps a long import at, though `E501` is not selected (`:120`) | 2026-09-26 |
| PR305 | At PR194's corrected rate, 16 to 20 alerts per product in about ten hours, a ring of 50 holds 25 to 31 hours of one product's alerts | observed | held on the 3 products measured over the ten hours of W143's captures (50 / 2.0 and 50 / 1.6 per hour) | 2026-09-26 |
| PR306 | Run 4's scratch commits `d118979`, `e69f727` and `d53e099` were made from the final brief's edit blocks and commit messages (added in run 5) | measured | W151: `git -c core.autocrlf=false diff --no-index -U0` between the scratch copy and the main tree's brief deletes only `MEASURE` lines, none inside a fenced block | 2026-09-26 |
| PR307 | P changes no behaviour: `tests/test_monitoring_alert_write.py` and `tests/test_monitoring.py` still pass 116 | measured | W151: `u15a-p2-pytest.txt` `116 passed in 9.04s`; W152: `u15b-p2-pytest.txt` `116 passed in 11.11s` | 2026-09-26 |
| PR308 | R fails the five publish tests, 38 websocket tests and the kit's enumeration test, each for the missing type, serializer, keyword, ring or topic | measured | W151: `u15a-r2-pytest.txt` `5 failed`, `u15a-r3-pytest.txt` `38 failed, 100 passed, 2 warnings`, `u15a-r4b-vitest.txt` `1 failed \| 74 passed (75)`; W152: the `FAILED` and `E` lines of R.2 and R.3 equal line for line | 2026-09-26 |
| PR309 | G turns R green: 121, 138 and 76 pass | measured | W151 and W152: `u15a-g2`/`u15b-g2` `121 passed`, `g3` `138 passed, 2 warnings`, `g4` `Tests  76 passed (76)` | 2026-09-26 |
| PR310 | Each of the twelve mutants fails exactly the tests U15 names, and each revert restores G byte for byte | measured | W151: `u15a-mut-out.txt`; W152: `u15b-mut-out.txt`, whose `APPLY`, `FAILED`, summary and `CHECK clean` lines equal the dry run's with durations masked (`Compare-Object` printed nothing, 123 lines each) | 2026-09-26 |
| PR311 | A replay of the final brief makes the same three trees as the dry run | measured | W152: `rev-parse` of `run3-u15~2..~0` and `run3-u15b~2..~0` both print `e6154315...`, `7dea1abd...`, `e85a7634...` | 2026-09-26 |
| PR312 | The whole suite passes at U15's G, 8467, ten more than U14's 8457, and ruff is clean | measured | W151: `u15a-pytest.txt` `8467 passed, 2 skipped, 26 deselected, 242 warnings in 361.59s`; `u15a-ruff.txt` `All checks passed!`; W152, the replay: `u15b-pytest.txt` `8467 passed, 2 skipped, 26 deselected, 242 warnings in 323.25s`, `u15b-ruff.txt` `All checks passed!` | 2026-09-26 |
| PR313 | U15's frontend gates print what its brief names: tsc exit 0, one added title, tower 230, eslint equal to U14's, knip differing by one shifted line, headless 85 | measured | W151: `u15a-gates-times.txt` and the files it names | 2026-09-26 |
| PR314 | A fresh worktree needs `npm ci` and PD102's uncapped warm-up before U15's frontend checks pass inside the cap | measured | W151: the dry run's R.4 and G.6 `TIMEOUT` with no warm-up; W152: uncapped 44,318 and 35,464 ms, then `check.mjs` 2,411 and 1,618 ms, and every later command under 14,000 ms | 2026-09-26 |
| PR315 | An image built from `main` before batch 2 lands prints `False False` for gate 18's imports | mechanism | main at `2a46baf9`: `src/booksmart/websocket/server.py:149` (`VALID_TOPICS = frozenset(`), `src/booksmart/monitoring/service.py:397` (`class MonitoringService:`); `git grep -c --fixed-strings MONITORING_ALERT HEAD -- src` and the same for `_publish_alert` exit 1 with no output | 2026-09-26 |
| PR316 | Gate 18's imports print `True True` on U15's G | measured | W152: `u15-deploy-probe.py` piped into `python -` with `PYTHONPATH=src` on scratch at `d53e099`, `True True`, exit 0, 1,473 ms | 2026-09-26 |

### Metrics history (U16)

Read on scratch `towerdry/` at `d53e099` (U15's G) unless the row says otherwise (W153).

| # | Claim | Label | Evidence | When |
|---|---|---|---|---|
| PR317 | `system_metrics`' key is `(time, component, metric_name, instrument)`, and `value` is NOT NULL | mechanism | `core/models.py:395-405`; migration `0020_instrument_keying_news_retention.py:84-91` | 2026-09-26 |
| PR318 | Each product's monitoring service stamps every metric row it writes with its own root | mechanism | `monitoring/service.py:427` (`self._instrument = instrument or get_active_product().root_symbol`), `:1137` | 2026-09-26 |
| PR319 | One series, a fixed `component`, `metric_name` and `instrument`, holds at most one row per stamp, so `_load_rows`' same-stamp group completion adds nothing to a filtered page (a reason U16 adds no group handling) | mechanism | PR317's key; `websocket/history_api.py:1551-1559` | 2026-09-26 |
| PR320 | Every gauge of one collection cycle is stored at one stamp, and cycles run 30 s apart | mechanism | `monitoring/registry.py:76-78` (`flush` takes one `now` for every gauge); `service.py:340` (`_COLLECTION_INTERVAL = 30`) | 2026-09-26 |
| PR321 | No `src` code records a transient point, so every stored metric row is a gauge (the reason the mock builds one row per metric per cycle) | measured | `Grep` for `\.record\(` over scratch `src` found `registry.py:32-33` (the class docstring) and `recorder/capture.py:484` (the coverage tracker's own `record`, another class) | 2026-09-26 |
| PR322 | Labels are set at two sites, and each repeats the table name its key already carries (a reason the domain ships no `labels`) | measured | `Grep` for `labels=` over scratch `src` found `service.py:518` (the public passthrough; no other `src` line passes `labels=`, so no caller gives it one), `:857` (`recorder.flush_ms_{table_key}` with `{"table": table_key}`), `:901` (`db.hypertable_size.{table_name}` with `{"table": table_name}`), `:1139` (the row), and `registry.py:33`, `:60`, `:93` (the docstring and the registry's own plumbing) | 2026-09-26 |
| PR323 | `get_history` can refuse a request before any read, with a code the client receives, and `trades` already refuses that way when either of its two required parameters is missing | mechanism | `history_api.py:76-77` (`str(e)` is the reply's error code), `:1224-1231` | 2026-09-26 |
| PR324 | `product` keying matches the request's explicit instrument, or else the process's root, exactly | mechanism | `history_api.py:1433-1434`, `:1506-1511` | 2026-09-26 |
| PR325 | A domain outside `_WIRE_COLUMNS` selects the whole model; four domains are projected | mechanism | `history_api.py:1084-1144`, `:1539-1545` | 2026-09-26 |
| PR326 | The longest real metric makes a 172-byte wire row, so a 1,000-row page is 172,000 bytes against the 245,760-byte budget (a reason for the default cap) | measured | `python -` on `json.dumps` of `{"ts": "2026-09-25T14:00:00.123456+00:00", "instrument": "GC", "component": "db", "metric_name": "hypertable_size.large_trade_followthroughs", "value": 12345678901234.5678}` plus one, as `_apply_byte_budget` counts (`history_api.py:1157`), printed `row 172 x1000 172000 budget 245760`; `large_trade_followthroughs` is the longest name in `_HYPERTABLE_SIZE_TABLES` (`service.py:361-371`) | 2026-09-26 |
| PR327 | The kit's contract test asks the mock for every domain with no parameters and needs at least one row with exactly the contract's keys (a reason the mock can't refuse a request without `component` and `metric_name`) | mechanism | `packages/kit/src/services/mock/fixtures/contract.test.ts:72-84` | 2026-09-26 |
| PR328 | The mock answers every domain but four options domains with the contract as the reply's `instrument`, including the two `product`-keyed domains it serves, where the backend answers with the root (a reason U16 leaves `resolveInstrument` alone and follows them) | mechanism | `packages/kit/src/services/mock/history.ts:882-889` | 2026-09-26 |
| PR329 | Since `2a46baf9`, `main` gained 15 commits on the product paths, all under `scripts/` and `tests/scripts/`, whose five test files collect 155 tests | measured | from the main tree at `56dfa1a4`: `git log --oneline 2a46baf9..HEAD -- src tests frontend alembic scripts deploy config skills services` counted 15; `git diff --name-only 2a46baf9 HEAD` over the same paths printed `scripts/first_screen.py`, four `scripts/first_screen_*.py` and five `tests/scripts/test_first_screen_*.py`; `python -m pytest <the five> --collect-only -q` printed `155 tests collected in 1.92s` | 2026-09-26 |
| PR330 | None of those test files is on scratch, so every full-suite count the briefs quote is scratch's, and a `tower/integration` cut from today's `main` counts 155 more | measured | `@(git -C <towerdry> ls-files 'tests/scripts/test_first_screen_*.py').Count` printed 0, the same in the main tree 5 | 2026-09-26 |
| PR331 | `tower/integration` doesn't exist yet, so no unit has a measured full-suite count on its real base | measured | `git branch --list 'tower/*'` in the main tree printed nothing | 2026-09-26 |
| PR332 | R fails nine Python tests and the kit's enumeration test, each for the missing domain | measured | W154: `u16a-r2-pytest.txt` nine `FAILED` lines and `9 failed, 69 passed, 2 warnings`; `u16a-r3-vitest.txt` `Tests  1 failed \| 75 passed (76)` on `history domains equal the contract history keys` | 2026-09-27 |
| PR333 | G turns R green: 78 and 77 pass, and ruff and eslint are clean on the files G changes | measured | W154: `u16a-g2-pytest.txt` `78 passed, 2 warnings`; `u16a-g3-vitest.txt` `Tests  77 passed (77)`; `u16a-g4-ruff.txt`, `u16a-g5-eslint.txt` exit 0 (`u16a-times.txt`) | 2026-09-27 |
| PR334 | G removes exactly one line, G.10's comment, and adds the rest | measured | W154: `git diff --numstat 2da447e 3af8896` printed `43 1`, `3 0`, `39 0`; `git diff -U0` on the mock showed one `-` line, `-// cursor) — the real table writes one row PER specialist PER cycle.` | 2026-09-27 |
| PR335 | The removed comment line moves no other domain's mock rows, because each domain draws from its own seeded stream | mechanism | `packages/kit/src/services/mock/history.ts:840` (`seededStream(product, domain)`, PR149); a comment line changes no stream | 2026-09-27 |
| PR336 | The whole suite passes at U16's G, 8475, eight more than U15's 8467, and ruff is clean | measured | W154: `u16a-pytest.txt` `8475 passed, 2 skipped, 26 deselected, 242 warnings in 323.88s`; `u16a-ruff.txt` `All checks passed!` | 2026-09-27 |
| PR337 | U16's frontend gates print what its brief names: tsc exit 0, one added title, tower 230, eslint and knip equal to U15's, headless 85 | measured | W154: `u16a-gates-times.txt` and the files it names; `Compare-Object` of `u15a-eslint.txt` with `u16a-eslint.txt` (53 lines) and of `u15a-knip.txt` with `u16a-knip.txt` (36 lines) each counted 0 differences | 2026-09-27 |
| PR338 | Gate 16's import prints `time pg product False` on U16's G | measured | W154: `u16-deploy-import.py` piped into `python -` with `PYTHONPATH=src` on scratch at `3af8896`, 1,103 ms | 2026-09-27 |
| PR339 | An image built from `main` before batch 2 lands ends gate 16's import with `KeyError: 'system_metrics'` | mechanism | from the main tree at `2f91dfe7`: `git grep -c --fixed-strings system_metrics HEAD -- src/booksmart/websocket/history_api.py` and the same for `SystemMetricModel` each exit 1 with no output; the file's last change is `2026-09-01T18:38:01+02:00`, before the image's 2026-09-25 build; `DOMAINS` is a plain dict (`history_api.py:819` on `main`, `DOMAINS: dict[str, _DomainSpec] = {`), so a missing key raises `KeyError` | 2026-09-27 |
| PR340 | The replay from U16's final text makes the dry run's two trees | measured | W155: `git rev-parse` of `2da447e^{tree}` and `12dae1a^{tree}` both `e068eacfc935c5cde1e38b9c1e9cb52b2c53bb07`; of `3af8896^{tree}` and `47ab97c^{tree}` both `102d7afbf1f8a34ff7157863d4c3ba80144384b7` | 2026-09-27 |
| PR341 | The replay's eleven step outputs equal the dry run's once times, pids, paths, shas and branch names are masked | measured | W155: `scratchpad/cmp-runs.py <sp> u16a u16b <eleven steps>` printed `differing=0` for each of `r1-apply` to `g6-commit` | 2026-09-27 |
| PR342 | In a fresh worktree the uncapped warm-up passes run over 30,000 ms, and every run command then stays under 5,600 ms | measured | W155: `u16b-prep-times.txt` `npm-ci ms=16218`, `warm-vitest ms=32831`, `warm-eslint ms=30638`, `confirm-vitest ms=2504`, `confirm-eslint ms=1602`; `u16b-times.txt` longest `r2-pytest ms=5532` | 2026-09-27 |
| PR343 | Five mutants of G's `history_api.py` (either filter removed, the component check removed, the two checks swapped, the keying `optional`) are each killed by a named test, and each revert is clean | measured | W155: `scratchpad/u16-sens.py` on `47ab97c` (`u16b-sens.txt`): S1 and S2 fail `test_one_series_oldest_first_and_the_cut_on_time`; S3 fails `params0`, `params1` and `params3`; S4 fails `params0`; S5 fails `test_own_root_by_default_and_an_explicit_root_reads_another`; each `reverted status-lines=0` | 2026-09-27 |

## Decisions

Plan-local ids PD1 onward. Each names its rationale, what it rejected, and the notes behind it. The
design's TD and TO decisions stand as the requirement; these are the plan's own. Decisions for U05
to U17 are added as each brief is written.

### How the implementer works

- **PD1. Every edit is a block in the brief, applied by `apply-edits.mjs`** (W60). A weak model
  transcribing 30 edits into CRLF files is the likeliest failure, and the dry run then validates the
  brief itself. Rejected: the model's own edit tool on prose find/replace; a JSON edit file beside
  each brief, a second copy that can drift from the one a reviewer reads.
- **PD2. Every check runs through `check.mjs`** (W46, W88). An empty pass and a killed command look
  the same otherwise, and Cline's shell isn't known in advance. Rejected: raw commands per brief.
- **PD3. Every commit runs through `commit-step.mjs`**, with the message in the brief (W62). A
  multi-line `-m` loses its wrapping and the commit-msg hook refuses a body line past 72. Rejected:
  the model writing `git commit` itself.
- **PD4. One dispatch per unit, and the orchestrator gates each commit afterwards** (W66). Rejected:
  a dispatch per commit, which multiplies the classifier-refusal and start-up risk for no safety a
  STOP doesn't already give.
- **PD5. Units chain on `tower/integration`, one worktree and branch each** (W86). Rejected: merge
  commits there (TD14's `format-patch` skips them); one long worktree for all units.

### The kit (P0)

- **PD6. Three inversions first, then configuration, then six layer moves by codemod** (W15 to W17,
  W47, W57, W58). Rejected: 691 hand edits (PR20); one move commit, which can't be bisected.
- **PD7. The kit keeps each file's path under `packages/kit/src/`, except the four signal files,
  which go to `packages/kit/src/signals/`** (W34), so no kit path says intel.
- **PD8. `tsconfig.kit.json` lands at L0 with `setup.ts` in both includes; no `paths` in it, and no
  kit `env.d.ts`** (W48, W49, W67, Departure 4). Rejected: a kit copy of `ImportMetaEnv`, which can
  drift from the apps' (PR25).
- **PD9. ESLint boundaries are core `no-restricted-imports` regex patterns, one block per root**
  (W50, W64). Rejected: a plugin (a new dependency in P0, an anti-goal).
- **PD10. knip changes only its `project` globs and `paths`** (W51, W92). Rejected: an `entry`
  list (PR36).
- **PD11. The stylesheet sweep gains its roots in P0 and its per-root guard in P1** (W61), so P0
  edits no assert.

### Tower (P1)

- **PD12. The copy is byte for byte into `apps/tower/src/case/`, names kept** (W71, W76). Rejected:
  a `features/intel` mirror (keeps the retired name); sibling `case/` and `specs/` directories and a
  rename in P1, each of which forces edits into the copy commit and loses its hash check.
- **PD13. Tower's order is copy, configuration, red shell test, shell, entry, then the adapt unit**
  (Departure 6).
- **PD14. Tower writes its own providers and product provider, with its four topics for the active
  product only** (W73, W78). Rejected: the terminal's providers (PR28); a kit shell both apps share,
  when they share nothing but the context types.
- **PD15. The rail and top bar follow the mockup's structure; the top bar is named `BookSmart
  Tower`** (W84, W85, W91). Rejected: the terminal's `StatusDot`, which is a terminal file and draws
  a coloured dot.
- **PD16. Tower's Vite config: base `/tower/`, port 5174, the `/ws` proxy, no `define`** (W74, W81,
  Departure 12).
- **PD17. Tower's CSS uses tokens for colour, size, radius, shadow and motion, and `px` for spacing**
  (W83).
- **PD18. The title comparison runs per project from U04: terminal and kit against P0's report,
  and the `tower` project on its own** (W79, W93).
- **PD19. The Tower smoke asserts the `BookSmart Tower` title in the body, not a status code**
  (W38, PR40).
- **PD20. Headless runs are the orchestrator's, in the unit's worktree** (Departure 11, W82).

### The backend (P4, P6)

- **PD21. The alert row is written in `_send_monitoring_alert`, not `broadcast_monitoring`**
  (Departure 2, W24).
- **PD22. The `system_metrics` domain requires `component` and `metric_name`** (W25, PR47).
- **PD23. The LEDGER event is defined in `episodes/ledger.py`, beside `EmissionDecision`** (W27).
- **PD24. LEDGER and MONITORING_ALERT join the mock's `SLOW_EVENTS`** (W40), so a mock page shows
  live rows.

### The adapt (U05)

- **PD25. The copied tab strip stays, relabelled CASE and SPECS, and is named `Page tabs`** (W76).
  Rejected: dropping it for the rail alone, which changes the copied pages' layout before P5
  redesigns them.
- **PD26. Only comments that name a terminal route, label or `App.tsx` change in the copy**; the
  "chart's P4b pins" lineage comments stay (W98, G.3 to G.5). Rejected: a comment sweep of the copy,
  which P5 replaces.
- **PD27. The red test is `apps/tower/src/app/casePages.test.tsx`, and it tests the redirect on
  `SpecialistsPage` directly** (W96). Rejected: testing the redirect through `TowerRoutes`, whose
  own `PageRoute` sends an unknown product to `/gc/case` first, so the page's `Navigate` would never
  run.
- **PD28. Red tests fail through `queryBy*` with a message** (W96, PR54, PR55). Rejected: failing
  `getBy*` or `findBy*` calls (DOM dumps, 4,000 ms waits).
- **PD29. Step S is presentation, exempt from red, and checked by a grep that must print
  `matches=0`** (W77).
- **PD30. Step T's per-root guard sits inside the existing sweep `it`** (W57, W102), so no title
  changes.
- **PD31. `headless-tower.mjs` runs on port 5230 with 43 checks, 4 fusion pips and no `.spc-conf`**
  (W80, W99, PR61). Rejected: reusing p12's 5199, which four other scripts share.
- **PD32. No `cacheDir` of Tower's own** (W100, PR62). Rejected: a separate cache, configuration for
  a cost measured at a few seconds.
- **PD33. From U05 each brief ends with an "Orchestrator gates" section**, the defaults of protocol
  step 5 plus the unit's own; U01 to U04 end with a sentence, and the defaults cover them.

### Hosting (U06)

- **PD34. U06 is two commits: R, its two tests and their harness; G, every product change**
  (departure 13, W105). Rejected: one commit, which leaves the red state out of git history.
- **PD35. The harness that runs one `deploy.ps1` function is a committed file,
  `tests/scripts/deploy_function.ps1`** (W105). The swap test and two orchestrator gates (Build-Spa,
  Test-TowerEdge) all use it. Rejected: making `deploy.ps1` dot-sourceable, a change to a deploy
  path for a test's sake.
- **PD36. Caddy serves Tower with `redir /tower /tower/ 308` and a `handle /tower/*` block holding
  `uri strip_prefix /tower`, placed after the `/ws` handles and before the catch-all**, as TD5
  writes it (W106, PR65). Rejected: `handle_path`, which the design rejects.
- **PD37. `deploy.ps1` loops over a `$Spas` table in `Build-Spa`, `Swap-SpaDist` and
  `Restore-SpaDist`**, the shape `$Services` already has (W106). `Swap-SpaDist` checks every build
  before it moves any; `Restore-SpaDist` skips an app with no previous build and restores the rest.
  Rejected: a copy of each function per app; one per-app swap called twice, which can't check
  every build before the first move.
- **PD38. The Tower smoke is `Test-TowerEdge`, three GETs through the host's `curl.exe` with
  `--resolve` and `-k`, checking Tower's title on two paths and the 308 on `/tower`; it runs after
  the caddy check and is advisory like it** (W107, PR68, PR74). Rejected: a smoke that rolls back
  (the rollback is stack-wide, and TD6 names none); an in-container `wget` (not measured); a port
  parameter (configuration for a test); a terminal path (U07's, RK3).
- **PD39. The edge test is medium, in `tests/integration/`, and skips without Docker or the pinned
  image** (W114, PR75). Rejected: `tests/e2e/` as large, which the suite-size test refuses; adding it
  to `LIVE_STACK`, which takes it out of the default run.
- **PD40. U06 runs no frontend gates; its gates show `frontend/` unchanged, with a control**
  (PR70). Rejected: running tsc, the title report, eslint and knip on a tree they can't differ on.
- **PD41. U06's prose check compares Vale's alerts on `AGENTS.md` at R and at G** (PR73, W111),
  because a worktree has no Google style. Rejected: running `vale_changed.py` in the main tree,
  which lints the main tree's copy, not the unit's.
- **PD42. `Dnnn` rows are the orchestrator's, in the main tree: TD4's stopgap row at U04's copy
  commit, and one row per behaviour-changing phase at its batch's landing** (W113). Rejected: rows
  written by the implementer in a worktree, which would race the main tree's append.

### Intel redirect (U07)

- **PD43. TO6 is two top-level `redir` lines with named `path_regexp` matchers, specialists first,
  after the Tower `handle` and before the catch-all** (departure 14, PR78 to PR80, W117). Rejected:
  the design's `route` block, which sorts after the catch-all and never fires; a `handle` per Intel
  path, whose order among the other handles was not measured.
- **PD44. U07 is two commits: R, four Intel paths in U06's edge test; G, the Caddy lines with the
  smoke's new checks** (W118), the shape of PD34. The four paths are the bare CASE path, a path under it, and
  SPECS without and with its slash, so each arm of both regexes has a path that pins it (PR82).
  Rejected: only CONTRACT check 4's two paths, which leave the subpath and the slash arms unpinned
  (N2 and N3 in W119 are each killed by one path alone).
- **PD45. `Test-TowerEdge` also asks for `/gc/intel` and `/nq/intel/specialists` (308 to their
  Tower pages) and for `/gc/chart` (the terminal's title), and stays advisory** (PD38, PR83). These
  are CONTRACT check 4's two redirects and RK3's terminal check. Rejected: all four Intel paths (the
  edge test covers them before landing, PR81); a second smoke function (a second copy of the curl
  arguments and the failure list).
- **PD46. U07 runs no frontend gates and no Vale comparison, and does run the full pytest and ruff**
  (PR84), because it changes nothing under `frontend/`, no prose file, and adds a Python test
  (protocol step 5).

### Intel removal (U08)

- **PD47. U08 is three commits: R, the red shell tests; G, Intel out of the terminal with the
  TOWER link and the kit comments reworded; H, the headless scripts** (W124, W126, W128). R holds
  `router.test.tsx`, `shellIntegration.test.tsx` and `heatmapDevRoute.test.tsx:117` (PR92), each
  failing through a `queryBy*` or a `not.` assert with its own message (PR91, PD28). H is a test
  commit of its own because it changes no product code and the implementer doesn't run it.
  Rejected: R and G in one commit, which leaves the red state out of git history; the headless
  edits inside G, which mixes a browser-check move into a product change.
- **PD48. The TOWER link is a plain `<a className="rail-btn">` rendered by `Rail.tsx` after the
  section links, with INTEL's `Sparkles` icon, to `/tower/<rail product>/case`** (W124, TO10).
  Rejected: a new icon (a visual choice nobody asked for); a `NavLink` (it routes inside the
  terminal); a `SECTIONS` entry (TOWER isn't a section, and `SectionId`, the topic table and
  `SectionRoute` would each need a case).
- **PD49. U08 runs no pytest, no ruff and no Vale comparison** (PR103): it changes no Python and no
  Markdown file. Its frontend gates run, with the title report's ADDED and MISSING lines named and
  the missing ones grouped by file (PD51).
- **PD50. The freeze check compares trees, `git diff --name-only tower/integration main --
  frontend/src/features/intel`, and U08 is dispatched only after batch 1 has landed; the check runs
  again, against U08's base, before batch 2's landing, beside TD4's trigger** (departure 16, W127,
  PR88 to PR90). Rejected: the design's commit count from the copy sha and W125's from the landed
  copy (PR89: both miss an edit landed before the copy); a two-state check that compares against
  the merge base before batch 1 lands (U08 can't land before batch 1 anyway); gating the dispatch
  on the operator's confirmation of Tower (it would hold U09 to U17 behind a step only the landing
  needs).
- **PD51. `missing-by-file.mjs` groups a title report's missing titles by test file**, because
  `titles.mjs` keys titles by full name alone (PR13) and U08 is the first unit whose title gate
  expects titles to go. The gate names the 23 lines it prints (PR96). Rejected: listing the 219
  MISSING titles in the brief (a 219-line expectation nobody can read against the output); a
  count alone, which can't tell a lost terminal test from a removed Intel one.
- **PD52. p9's, p13's and p15's checks move into `headless-tower.mjs` after its CASE screenshots;
  p12 goes; p3 reads TOWER where it read INTEL; u3 drops `intel` from its routes** (W123, W129,
  PR101, PR102). Rejected: re-pointing the three scripts at Tower (three more servers where TD12
  gives Tower one); running the moved checks before the screenshots (the clicks scroll the page,
  PR99); five labels in p3 (the TOWER link is a `.rail-btn`, so the list would fail).
- **PD53. U08's warm-up adds one run of `src/app/router.test.tsx` and one lint of
  `src/shell/Rail.tsx`, each rerun once on `TIMEOUT`** (PR94). Rejected: splitting R's three test
  files into three commands (the router test alone is the cold cost).

### Mech directives wire (U09)

- **PD54. U09 is two commits. R carries the contract entry and the Python tests that pin it; G
  carries the normalizer, the `_WIRE_COLUMNS` entry and the mock** (PR118, PR119, W131). The
  existing fields test asserted `rules_fired` and `digest_text` absent, so its asserts had to
  change, and a changed assert belongs in the red commit; and only the wire-column guard pins the
  projection, which a contract entry can't. This supersedes RK11's earlier wording ("its red commit
  is the contract entry alone"), which was written before the fields test was read. Rejected: the
  contract entry alone as R (the old test would assert the opposite of the requirement until G,
  and G would then edit an assert); one commit (no red state in git history).
- **PD55. The guard is the existing `test_wire_columns_cover_every_normalized_field`, parametrized
  over `specialist_findings` and `mech_directives`, with a first assert that the domain has an
  entry at all.** Its exact-set check already fails on any selected column the normalizer doesn't
  read, `inputs_json` included. Rejected: a second probe for `mech_directives` (two copies drift);
  a test that captures the SQL statement and looks for `inputs_json` in it (it pins SQLAlchemy's
  rendering, a change detector, and says nothing the exact-set check doesn't).
  `tests/websocket/test_history_pattern_episodes.py:308` carries a separate guard of the same name
  for `pattern_episodes`; U09 leaves it alone.
- **PD56. The ten fields are TD9 item 1's list and nothing more.** `regime`, `invalidation`,
  `squeeze_watch`, `dimensions_aligned`, the `brain_*` columns other than `brain_bias`, and
  `match_regime` and `match_conviction` stay off the wire. SPECS' redesign (U20, behind G1) says
  what else it needs. Rejected: every non-audit column (scope nobody asked for, and each column adds
  bytes to every page, PR108 to PR110).
- **PD57. `rules_fired` goes out as the stored JSON string.** The column is text (PR107, PR115),
  and the other normalizers pass text through; a reader parses it on the client. Rejected:
  `json.loads` on the server (it makes the field an array, and a malformed row would need an error
  path nobody asked for).
- **PD58. The mock derives the ten fields from each row's `bias` and draws nothing from the seeded
  stream,** with the stored shapes of PR113 and PR114, so every field it already built keeps its
  value (PR116, PR117) and headless-tower's MECH checks read the same rows (PR122). Rejected:
  drawing conviction and probabilities from the stream (it shifts every later row); one fixed
  tuple for every row (a directional row would list its own bias as an alternative, a shape the
  backend never sends).
- **PD59. No contract version bump.** Adding fields to a history row is additive, and `975c346a`
  added `last_trade_time` to the `absorption` domain and the ABSORPTION topic with the version
  unchanged (W131).
- **PD60. U09's gates are the protocol's backend set plus `headless-tower.mjs`, the title report is
  compared with U08's, and there is no Vale comparison and no mutation routine** (PR121 to PR124).
  The mock change reaches Tower's MECH row, which only the headless run draws; U08 is the last unit
  that changed the title set. There is no Python warm-up (PR126). At batch 2's deploy one import in
  the running product prints the entry's size (PR127). Rejected: a live history request after the
  deploy (port 8765 isn't published to the host, PR128, so it would go through the public TLS edge
  with a WebSocket client nobody has written; what the deploy alone can get wrong is whether the new
  code is in the image, and the import answers that).

### Ledger gate decisions history (U10)

- **PD61. U10 is two commits, in PD54's shape. R carries the contract entry, the Python contract
  fixture and a new test file; G carries the normalizer, the `DOMAINS` entry, the kit's domain name
  and the mock** (PR143, PR150, PR151). The kit's name goes in G because the mock's `ROW_BUILDERS`
  is a full `Record` over it, so the name without its builder fails `tsc -b`, and the kit's own
  domain-set test is red at R anyway. Rejected: the kit's name in R (the red commit wouldn't
  compile); one commit (no red state in git history); the Python tests in G (R would be red only in
  the kit, and the store, cursor and prefix would have no red run).
- **PD62. The stamp is the column `at`, shipped as `ts`, and `at` is the cursor** (PR133, PR135,
  PR136). `at` is the exchange time the gate decided at and carries the index. Both kit coercions,
  the history row's and the live frame's, read `ts`, so U11's live frame can carry the same name
  and the two shapes match. Rejected: `created_at` as the cursor (the insert's wall clock, later
  than the decision, and not indexed); shipping `at` under its own name (neither coercion reads it,
  so every reader would parse it again, and the live frame would differ from the history row).
- **PD63. The row is the fifteen fields the writer stores, and nothing else** (PR134). Tower shows
  the ledger's own verdict and never recomputes it. Rejected: `id` and `created_at` (the writer's
  bookkeeping, not the decision; `id` would also tie the wire to a sequence).
- **PD64. The domain is `pg`, `optional` keying and `product_stamped`, with no `_WIRE_COLUMNS`
  entry, no `params` filter and no `RETENTION_DAYS` entry** (PR129 to PR133, PR145, PR146).
  `_WIRE_COLUMNS` keeps a JSON or long text column out of a query, and this table has none, so an
  entry would be a second copy of the normalizer's field list to keep in step. Nothing reads the
  domain yet; U19, the CASE redesign that will, is behind G1, and filters are its to ask for.
  Rejected: `keying="futures"` (it resolves `GCQ6:COMEX` and matches no row, the trap
  `history_api.py:1030-1032` records for `pattern_episodes`); the `bd` store (the table is in
  `public`); filters on `side`, `emit` or `reason` (no reader).
- **PD65. The mock's fields come from a shared `ledgerFields` in `fixtures/events.ts`, cycling the
  five stored limb combinations `LEDGER_CASES` by cursor index, one row per 30 minutes** (PR137 to
  PR141, PR149, PR152). U11's live LEDGER frame reuses both, so the history rows and the live frame
  can't drift. Every other value is a stored one: `enabled` true, `raw_conviction` equal to
  `conviction`, the product's stored threshold and the two stored priors. The builder draws from the
  domain's own stream, so no other domain's row moves. Rejected: a builder inline in `history.ts`
  (U11, a high-risk unit, would then open with a move prefactor); an `enabled: false` case (no stored
  row has one); a negative `raw_conviction` (stored on some refused rows, but nothing reads the
  difference, and equal values are the stored shape of every row whose raw sum is in [0, 1]).
- **PD66. U10's tests assert the store on the spec and pin everything else through `get_history`'s
  reply; there is no byte-budget, live-parity or mock-consistency test** (PR142, PR144). The store
  is the one property no page can show, because the fixture gives both factories one engine.
  Rejected: a byte-budget test (the budget is generic and keeps a same-stamp group whole); a
  live-parity test (the live frame is U11's); a test that the mock's reasons follow its limbs (the
  mock is a fixture, and the kit's contract test pins its keys).
- **PD67. No contract version bump** (PR147, PR148). The kit compares the number with nothing, and
  `pattern_episodes` was added with the version unchanged. This is PD59's call for an added domain,
  where PD59 made it for added fields.
- **PD68. U10's gates are PD60's set: the protocol's backend gates plus `headless-tower.mjs`, the
  title report compared with U09's, no Vale comparison, no mutation routine and no Python warm-up**
  (PR153 to PR158, PR160). Tower loads the kit's mock `events.ts` in the browser, which G changed, so the
  headless run is the check that the page still draws. The title report is expected to differ by
  exactly one added title, and `titles.mjs` exits 1 on any difference, so gate 10 names the line.
  At batch 2's deploy one import in the running product prints the domain's spec (PR159).

### Ledger topic (U11)

- **PD69. U11 is three commits and an uncommitted mutation pass: P, the event class alone; R, the
  contract with the Python tests that pin it; G, the publish, the serializer, the server's three
  registrations and the kit; then M** (PR174 to PR176). R's tests import `GateDecisionLogged`
  through `tests/websocket/_events.py` and the runner test, so without P every one of those files
  fails at collection, with an `ImportError` instead of the red the brief names. P changes no
  behaviour: the runner file passes 119, its count before the unit. This is RK11's shape with a
  prefactor in front, and the design sets no commit count for P4, so it isn't a departure.
  Rejected: the class in R (the red commit would carry product code); imports inside the test
  functions (the `_events.py` factory still needs the class at import time, and it would hide the
  dependency).
- **PD70. Every gate decision is published, whatever `emit` says, as the last call in
  `_flush_ledger`'s `try`, with no `try` of its own** (PR162, PR163). The topic is the gate's
  record: in W134's 7 days, 172 of 1,837 decisions emitted, and CASE has to show the refusals too.
  Last, because the frame is the least durable of the three writes, the same reason `_broadcast`
  gives for its own order. Mutants M2, M3, M6 and M7 pin both halves. Rejected: publishing only on
  `emit` (CASE would see 9% of the record); a `try` around the publish (dead code, PR162); the
  publish before the row or the arm (a fault would cost them).
- **PD71. `_publish_gate_decision` takes the ledger as an argument, and the frame carries the
  ledger's instrument and half-life** (M4, M5). The row writer labels the row with the ledger's
  instrument, which after a roll isn't the runner's, and the frame has to match the row (PR172).
  Rejected: reading `self.ledger` inside the method (a second `None` check the flush has already
  made, and a second place the ledger is looked up); the runner's instrument (a frame naming a
  retired contract, which M4 is).
- **PD72. The serializer calls `gate_decision_to_row_dict`, moves `at` to `ts` through
  `_serialize_datetime`, and adds nothing else** (PR172, PR173). So the live frame equals the
  history row of the same decision, which a test pins, and the two kit coercions read `ts` for both
  (PD62). Rejected: a hand-written fifteen-key serializer (a second field list to keep in step);
  keeping `at` beside `ts` (M13; an exact-key test catches it, the contract's subset check doesn't).
- **PD73. LEDGER is a replay ring of 50 in `_HISTORY_TYPES`, not a latest-only type** (PR166 to
  PR168). A reconnecting CASE needs the recent run of decisions, not the last one; 50 is EPISODE's
  ring, and at ES's average of 156.4 a day it holds about 7.7 hours of ES. The frames persist to the
  replay state file with every other ring, which needs no change. Mutants M9 and M10 pin the class.
  Rejected: latest-only (one decision after a reconnect); a larger ring (nothing measured says 50 is
  short, and no reader exists yet to say what it needs).
- **PD74. The kit gains `LedgerEvent`, its list entry, its `WireEventMap` entry and a mock builder
  that reuses U10's `ledgerFields` and `LEDGER_CASES`; the mock orchestrator's `SLOW_EVENTS` and the
  latest-frame cache don't change. This supersedes PD24's LEDGER half** (PR169 to PR171). PD24 put
  LEDGER in `SLOW_EVENTS` "so a mock page shows live rows", and no page reads LEDGER until U19, the
  CASE redesign behind G1; EPISODE isn't in `SLOW_EVENTS` either, and no test asks for it. U19's
  brief adds the entry with its reader. PD24's MONITORING_ALERT half is U15's to decide. Rejected:
  the entry now (a mock emission every three seconds per product that nothing draws).
- **PD75. No contract version bump**: PD67's call, for an added event rather than an added domain
  (PR147).
- **PD76. The mutation routine is thirteen mutants at the seams a reader of the frame observes, each
  reverted by a second apply step, run by the implementer after G and committed nowhere** (PR176).
  They cover the bus check, the two limbs a publish must ignore, the instrument, the half-life, the
  publish's place in the flush (two orders), the server's subscription, ring and topic, and the
  stamp (two shapes). A survivor stops the unit with the tree left mutated. Rejected: `git checkout
  --` as the revert (U00 forbids it); mutating the tests (a test can't choose its own mutant).
- **PD77. U11's gates are PD68's set plus the mutation report, with the title report compared with
  U10's and knip compared with U10's line for line except one shifted line number** (W139). G's
  `CONTRACT_EVENT_TYPES` entry moves `LargeTradeFtEvent`, which knip already lists, from
  `events.ts:352` to `:353`. At batch 2's deploy one import in the running product prints `True
  True`.

### Alerts table (U12)

- **PD78. U12 is two commits and an uncommitted mutation pass: R, the tests; G, migration 0048 and
  `MonitoringAlertModel`; then M.** R's tests reach the model as `models.MonitoringAlertModel`
  inside a test body, so R collects without it and fails with the messages the brief names; no
  prefactor is needed, unlike U11 (PD69). Rejected: importing the model by name at the top of the
  test file (a collection error in place of four named failures); one commit (no red state in git
  history).
- **PD79. `monitoring_alerts` has seven columns: `id BIGSERIAL PRIMARY KEY`, `at TIMESTAMP WITH TIME
  ZONE NOT NULL`, `instrument TEXT NOT NULL`, `severity TEXT NOT NULL`, `rule TEXT NOT NULL`, `value
  DOUBLE PRECISION` (nullable) and `message TEXT NOT NULL`** (PR187 to PR193, PR196). They are
  what MONITOR's table shows bar "Sent to" (W140, the mockup's columns), and every one is in scope
  at every call site, so U13 can fill each NOT NULL column on all four paths: the threshold path
  has the rule's `state_key`, and U13 names a rule at each of the three `_safe_alert` sites.
  `instrument` is the service's root, as `system_metrics` carries it, so a product's alerts span a
  roll. `value` is NULL where an alert has no reading. Rejected: a `sent_to` column (the bot picks
  the topic from the severity after the row is written, PR192, so U17 derives the label from the
  severity); `created_at` (PR193); a threshold column (the rule's template already renders it into
  the message, and no reader asks for it apart); a stored `shared` flag (each product fires its own
  copy of a bridge rule, W140, so the row records the product that fired it, and any `shared` label
  is U17's to draw); the contract in `instrument` (the monitoring rows carry the root, PR191);
  `numeric(p, s)` for `value` (PR196); a CHECK or an enum on `severity` (0043 carries none, and an
  enum would need a migration to add a level); a nullable `rule` (MONITOR's Rule column would have
  rows it can't label).
- **PD80. One index, `ix_monitoring_alerts_lookup ON monitoring_alerts (instrument, at)`, created by
  the migration; the model declares no index** (PR197, PR198). It is the shape U14's domain reads:
  one product's rows newest first. The model's columns are what the tests compare, and an index
  declared there would be a second statement of the migration's. Rejected: an index on `at` alone
  (nothing reads across products by time); `index=True` on the model's `at` (it names
  `ix_monitoring_alerts_at`, which no migration creates); `__table_args__` with an `Index` (the
  file's first, for a declaration nothing reads); adding the index to `env.py`'s
  `MIGRATION_MANAGED_INDEXES` (the set only stops autogenerate from proposing a drop, nothing in the
  tree runs autogenerate, and 0043's lookup index of the same kind isn't in it; PR219, PR220; added
  after the dry run).
- **PD81. A plain table: no hypertable and no retention policy** (PR194, PR195). At 40 to 50 rows a
  day per product the table grows by about 55,000 rows a year across three products. Rejected: a
  hypertable (a partitioned store for rows that arrive tens a day); a retention policy (set only on
  hypertables here, and nothing measured says the rows need to expire).
- **PD82. The downgrade is `DROP TABLE IF EXISTS monitoring_alerts;` alone** (the throwaway-Postgres
  proof shows the index gone with its table: the table, its key, its sequence and the lookup index
  count 4 after the upgrade and 0 after the downgrade, PR210. The first text cited "U12 gate 6"; the
  proof is gate 12 in the written brief). Rejected: 0043's explicit `DROP INDEX` lines (redundant,
  and a test naming them would pin a line whose removal changes nothing).
- **PD83. The number is 0048, the file `alembic/versions/0048_monitoring_alerts.py`, `down_revision`
  0047** (PR199 to PR201). The orchestrator re-globs `alembic/versions` in the worktree and on
  `main` before dispatch and again before batch 2's landing (RK6). A migration numbered 0048 on
  `main` before the dispatch sends U12 back to the planner to renumber; one that lands after it
  stops the landing, and the chain-head test fails the landing's full run too.
- **PD84. The tests: a new file `tests/test_monitoring_alerts_table.py` with four tests on
  `episodes.ddl_reader`, and two edits to `tests/test_core_postgres_migration.py`, the
  `PREEXISTING_MIGRATION_TABLES` entry and a chain-head test** (PR201 to PR203). The four tests pin
  the DDL's seven columns exactly, the model against the DDL, the chain link and the downgrade. The
  column dict is the one whole-object comparison, because the column set is the contract U13
  writes to and U14 reads. The chain-head test asserts one head, because `alembic upgrade head`,
  which the deploy runs, refuses two; it stays true when 0049 lands. Rejected: a copy of
  `ddl_reader` (a second parser to drift, which its own docstring warns against); moving
  `ddl_reader` to `tests/fakes/` (two existing importers change in a high-risk unit's red commit);
  `import tests.episodes.ddl_reader` (PR203); a test against a real database (the default run has
  none; the throwaway-Postgres proof is an orchestrator gate); asserting the head is `0048` (it
  breaks when the next migration lands, a change detector); the tests in
  `tests/test_monitoring.py` (they read a migration and a model, not the service); a `_TABLES`
  entry in `recorder/batch_writer.py` (which writer U13 uses is U13's decision).
- **PD85. The mutation routine is six mutants at the table's observable shape, each reverted by a
  second apply step, run by the implementer after G and committed nowhere**: the DDL's `rule` loses
  NOT NULL, the model's `value` gains it, `down_revision` names 0046, the downgrade drops nothing,
  the model's `__tablename__` is misspelled, and the DDL's `value` becomes `NUMERIC(20, 4)`. The
  index isn't mutated: no suite test reads an index, and gate 12 (the first text said gate 6) reads
  it from the throwaway database; the proof's control N1, the index on `(at)` alone, failed there
  (PR211). All six were killed in the dry run and the replay (PR209). Rejected: mutating the tests
  (a test can't choose its own mutant).
- **PD86. U12's gates: the protocol's backend gates, the throwaway-Postgres proof, the re-globs, and
  the mutation report; no frontend gates, no Vale comparison, no `npm ci` and no warm-up.** G changes
  no file under `frontend/` and no Markdown file (checked with a control, as U06 did, PD40). At
  batch 2's deploy the live database is at 0047 with no `monitoring_alerts` table before, and at
  0048 with the table after (CONTRACT check 6).
  - **Superseded by the dry run, 2026-09-26:** the first text said "The proof applies the offline
    SQL of 0048's upgrade and downgrade to the pinned Timescale image in a `--rm` container and
    reads the columns, the index, the NOT NULL on `rule`, and the version at each end." The proof
    now runs `alembic upgrade head`, `alembic current` and `alembic downgrade 0047` online, through
    `alembic/env.py`, against a `--rm` database of the pinned image stamped at 0047
    (`tasks/tower-plan/U12-migration-proof.ps1`, U12 gate 12). It reads the columns with their
    nullability, both index definitions, a written row, the object count at each end and the
    version. Why: online through `env.py` is the path `deploy.ps1` takes (PR204), which offline SQL
    skips, and counting objects after the downgrade proves the downgrade, where reading the SQL only
    shows its text. It was checked against two planted defects (PR211).
  - **Widened by the dry run:** the first text ruled out only a Python warm-up. The unit also skips
    the protocol's `npm ci` and its step 2, since it ran whole with no `frontend/node_modules`
    (PR214, PR215).

### Alert write (U13)

- **PD87. U13 is three commits and an uncommitted mutation pass: P threads the row's fields to the
  send, R the tests, G the write; then M.** P adds keyword-only `rule`, `value` and `at`, with no
  defaults, to `_safe_alert`, `_deliver_alert` and `_send_monitoring_alert`, and passes them from
  the threshold path and the three `_safe_alert` sites; nothing reads them yet, so no behaviour
  changes (PR234 for the lint). P also edits the ACT of `test_monitoring.py:916`, the one test line
  that calls a changed method (PR232), to pass the three arguments; its asserts at `:918-919` don't
  move. That edit follows a signature, which AGENTS.md reads as arithmetic, not as evidence of a
  change detector. Rejected: threading in G (the green commit then edits a test, and the call-site
  mutants mix with the write's); defaults on the new parameters (a later caller would store a row
  with no rule and no test would notice); no P, R then G (the same test edit lands in G).
- **PD88. The writer is the service's own recorder writer: `self._batch_writer.add(
  "monitoring_alerts", row)`, plus `"monitoring_alerts": MonitoringAlertModel` in `_TABLES`**
  (PR226 to PR229). `add` queues and returns, so the send is never held behind the database; the
  flush's retry, `write_errors` and `on_loss` accounting cover the new table as they cover every
  other. Rejected: an insert through `get_pg_session` awaited in `_send_monitoring_alert` (the
  threshold path awaits the send, so a slow or dead database would delay the alert, RK5);
  `write_immediately` (awaited, the same delay); an insert in a task of its own (a second write
  path beside the recorder's, with its own retry and failure accounting, and `write_errors` blind to
  it); a guard against the missing-table loop (PR230).
- **PD89. The write is a helper, `_record_alert`, called in `_send_monitoring_alert` after
  `format_monitoring_alert` and before the broadcast** (CONTRACT deliverable 6, the anti-goal, RK5;
  PR221). With no writer (`None`) it returns and logs nothing; if `add` raises, it logs
  `monitoring.alert_record_failed` with the rule and the send goes ahead. The row records that the
  alert fired, whether the send that follows succeeds or not. Rejected: writing in `_safe_alert` and
  at the threshold site (two write sites, where deliverable 6 names one); writing after the
  broadcast (a failed send, which raises on the threshold path and is swallowed on the others, would
  lose the row); a `try` around the whole send (changes the threshold path's failure behaviour,
  which nobody asked for); logging a `False` from `add` (the writer already counts a dropped row and
  calls `on_loss`, PR226).
- **PD90. The row: `at`, `instrument` = `self._instrument`, `severity`, `rule`, `value`, and
  `message` = the unrendered text.** The rules and readings:

  | Site | `rule` | `value` | `at` |
  |---|---|---|---|
  | threshold | `state_key`, the rule's `id` where it has one, else its metric key (PR223) | `value`, the reading the template formats | `now`, the cycle's clock |
  | reconnect | `feed.reconnect_rate` | `float(len(self._reconnect_window))`, the count it fired on (PR225) | `now` |
  | indicator reset | `indicator.reset` | `None` (PR222) | `datetime.now(timezone.utc)` at the call |
  | pipeline | `options.pipeline_duration_ms`, the name of its gauge and cooldown key (PR224) | `float(duration_ms)` | `now` |

  Rejected: the rendered message (it carries the product header and HTML, and U17 renders its own);
  `_active_product_id()` for `instrument` (it can return `None`, PR190, which the NOT NULL column
  refuses); `rule=key` on the threshold path (the two feed-age rules would share a name, PR223);
  the cumulative `feed.reconnects` as the reconnect reading (not the number the rule fired on); a
  rule per reset reason such as `indicator.reset.roll` (the reason is in the message, and one call
  site is one rule); taking `at` inside `_record_alert` (a second, later clock than the rule's own).
- **PD91. The tests: a new file `tests/test_monitoring_alert_write.py` with ten tests through the
  service's own entry points**: `_evaluate_thresholds` twice, 121 s apart, as
  `test_monitoring_db_threshold.py:51-52` drives it, and `record_feed_reconnect`,
  `notify_indicator_reset` and `report_pipeline_duration_ms`. A local fake writer records every
  `add` and can be told to raise; the service is built with `instrument="ES"`; one test runs the
  real `BatchWriter` over a fake session factory, so the `_TABLES` entry is seen by the flush, not
  assumed. Exception logs are read by patching the module's logger (PR233). Each row test compares
  the five stored fields other than the message as one dict, and the column test compares the
  row's keys with the model's columns less `id`, the one whole-object comparison, because the key
  set is the contract with U12's table. Rejected: the tests in `tests/test_monitoring.py` (they would
  add to a 1,900-line file, and the new file runs alone in a few seconds for each mutant);
  `structlog.testing.capture_logs` (PR233); asserting the rendered Telegram text (the formatter's
  own tests own it); importing `test_recorder.py`'s fakes (one test module reaching into another's
  private helpers); calling `_record_alert` directly (it tests the helper and not the seam, so a
  mutant that bypassed the helper would slip past).
- **PD92. The mutation routine is fourteen mutants, run by the implementer after G and committed
  nowhere**: no write; the write after the send; the `except` narrowed to `KeyError`; `rule=key`
  on the threshold path; `value=None` at the reconnect site and at the pipeline site; the wall
  clock for `at` on the threshold, reconnect and pipeline paths; `instrument` from
  `_active_product_id()`; the rendered text as the message; no `_TABLES` entry; no `None` check;
  and a fixed severity. Rejected: mutating the tests (a test can't choose its own mutant); mutating
  the rule-name literals (each is compared in the same dict as the reading and the time, and M5,
  M6 and M12 to M14 show that comparison fails on a changed field at every site).
- **PD93. U13's gates: G3 before dispatch; the protocol's backend gates; the mutation report; the
  commit and numstat checks; the image import at the deploy, `False False` before (PR231) and `True
  True` after; after the deploy, rows for each product and no `recorder.batch_write_failed
  table=monitoring_alerts` log line.** No frontend gates and no Vale comparison: G changes no file
  under `frontend/` and no Markdown file. Whether the unit needs `npm ci` or a Python warm-up is
  measured by the dry run. [Measured, W143: neither. The replay ran with no `frontend/node_modules`
  and no bytecode, slowest command 10,238 ms (PR242). The row check after the deploy is an
  inequality, rows at least the logged alerts per product, because a failed send or a rotated log
  can only make rows outnumber lines (U13's gate 13).] [Corrected in run 4, W145: gate 13's
  freshness check is now the age of the capture's last stamped line, computed by the block and
  passing at no more than 360 s (PR261, PR262), and its alert sum leaves out a `_safe_alert` that
  couldn't schedule its send (PR263).]

### Alerts history (U14)

- **PD94. U14 is two commits in PD61's shape. R carries the contract entry, the Python contract
  fixture and a new test file; G carries the normalizer, the `DOMAINS` entry, the kit's domain name
  and the mock** (PR258, PR260, PR271). Seven paths, the same seven files U10 changed but for the
  new test file's name. No prefactor: R's tests reach the model through `booksmart.core.models`,
  which U12 already landed, so R collects. Rejected: the kit's name in R (the mock's `ROW_BUILDERS`
  is a full `Record` over it, so R wouldn't compile, PD61); one commit (no red state in history).
- **PD95. The stamp is the column `at`, shipped as `ts`, and `at` is the cursor** (PR252). It is the
  one stamp the table has, the instant the rule fired, and it leads the lookup index `(instrument,
  at)` U12 built for this read (PD80, PR197). `ts` because both kit coercions read it, as PD62 found
  for the ledger, so U15's live frame can carry the same name. Rejected: shipping `at` under its own
  name (neither coercion reads it).
- **PD96. The row is `ts`, `instrument`, `severity`, `rule`, `value` and `message`, the six fields the
  writer stores, and nothing else** (PR247, PR268). `message` is the unrendered text, so Tower shows
  what the rule said and not Telegram's markup. `value` is `null` where the alert has no reading
  (PR255). Rejected: `id` (the sequence gives it at the flush, so a live frame can't carry it, and
  the history row and the frame would differ); a `sent_to` field (the bot decides the topic, PR192;
  U17 derives "Sent to" from the severity).
- **PD97. The domain is `pg`, keyed `product`, with no `product_stamped`, no `_WIRE_COLUMNS` entry,
  no `params` filter, no `RETENTION_DAYS` entry and the default cap** (PR248 to PR251, PR256,
  PR257, PR265 to PR267, PR270). The writer stamps its product's root, so `product` keying
  matches it exactly: the default page is the process's own product, and an explicit root reads
  another product's alerts from the shared table, which U17's one table across products needs. The
  default cap of 1,000 and the 240 KiB budget end a page at about the same row at the measured mix,
  so a different cap would buy nothing. Rejected: `optional` with `product_stamped` (reserved for
  writers that stamp a contract, PR250; on roots it would only add a `LIKE` for the same rows);
  `optional` alone (a request with no instrument would mix all three products, unlike every other
  domain's default); `futures` (it resolves a contract, which no alert row carries, and without a
  bar repository gives the empty reply); a `severity` filter (no reader, PR256; U17 draws every
  severity); a `_WIRE_COLUMNS` entry (the table has no JSON or long column to keep out, PD64's
  reason).
- **PD98. The mock's fields come from a shared `alertFields` in `fixtures/events.ts`, cycling eight
  cases `ALERT_CASES` by cursor index, one row per 30 minutes** (PR254, PR269, PR194 as corrected).
  The cases are the eight alert kinds the captures hold: the six threshold rules that fired, each
  with its severity, a reading drawn from its measured range and its template's text; the
  reconnect-rate WARNING with window 2; and the INFO reset with no reading and one of the three
  reasons. `instrument` is the product's root. U15's live frame reuses both, as U11 reused U10's.
  The mock's reply `instrument` stays the contract, as it is for `market_briefs` (PR258): U17 reads
  each row's `instrument`, never the reply's. Rejected: a builder inline in `history.ts` (U15 would
  open with a move); a pipeline case (none in the captures, PR269); cases weighted to the measured
  mix (any eight consecutive rows showing every kind is what a page drawn on the mock needs); a
  root branch in `resolveInstrument` for this domain alone (it would leave `market_briefs`
  answering differently, outside U14).
- **PD99. The new file has three tests: the store on the spec; the fields, values, order and cut
  through `get_history`; and the product keying, default and explicit.** The second inserts a
  CRITICAL with a reading, an INFO reset with `value` null, and a later row past `before`, and
  passes the root explicitly, so it doesn't lean on the test environment's product (PR240). The
  third patches `_active_root` to `GC` and asserts the reply's `instrument` as well as the rows'.
  Rejected: U10's separate cursor test (it told `at` from `created_at`, and this table has one
  stamp; the cut is the second test's third row); a byte-budget or cap test (generic code, PD66);
  a mutation routine (a read path, not a high-risk surface, PR158's reasoning).
- **PD100. No contract version bump** (PD67).
- **PD101. U14's gates are PD68's set: the protocol's backend gates plus `headless-tower.mjs`, the
  title report compared with U11's, eslint compared with U11's, knip compared with U11's, no Vale
  comparison, no mutation routine** (PR259). The title report is expected to differ by exactly the
  one added title (PR271). At batch 2's deploy one import in the running product prints the
  domain's spec, and the same import against the current image ends `KeyError` (measured by the
  dry run). Whether the unit needs `npm ci` and the warm-up is measured by the replay. [Measured,
  W148: it needs both, and the warm-up in PD102's uncapped form; no Python warm-up, PR279.]
- **PD102. The protocol's warm-up runs uncapped first, then confirms through `check.mjs`** (PR273,
  PR274). The orchestrator isn't under Cline's 30 s cap, so capping its own warm-up at 25 s only
  kills the run that would warm the tree: the replay's capped pair timed out on both passes, and
  one uncapped run let the pair pass at 4,255 and 2,497 ms. The confirming pair keeps the old
  rule, one rerun and then a stop. This revises protocol step 2 and RK9 for every unit from U14
  on; U08's extra warm-up (PD53) keeps its own capped files, run after this step. Rejected: a third
  capped pass (it may pass or not, W148 doesn't separate why the uncapped run helped); raising
  `check.mjs`'s limit (the implementer's commands must stay inside Cline's 30 s kill, PR2).
- **PD103. A `TIMEOUT` whose tool had already printed the step's Expect is rerun by the
  orchestrator and re-dispatched once** (PR276 to PR278). The implementer still stops on it, as
  U00 says; the orchestrator then reruns the command three times, and if each passes with the
  Expect's lines under 25,000 ms, re-cuts the worktree and dispatches the unit once more. Why:
  one such linger in the thirteen `check.mjs` pytest runs of U14's dry runs, replay and reruns
  (W147, W148) would otherwise cost a planner run for a unit whose code was right. Rejected: letting the implementer judge a timeout with a passing
  summary (it moves a judgement to the weaker model, which U00 exists to prevent); a retry inside
  `check.mjs` (it would hide a real hang that happens every time); finishing the unit by hand
  (protocol step 4 forbids it). This revises protocol step 4 and adds RK12.

### Alert topic (U15)

- **PD104. U15 is a G3 unit under TO12's ruling, and three commits P/R/G plus the mutation step M,
  U11's shape** (PR280). The publish on the alert path goes to DeepSeek through Cline as its own
  single-concern unit with a red test, and batch 2's review runs before the deploy that carries it.
  P adds the event type in a new `monitoring/events.py` and has `_record_alert` queue the row from
  it; it changes no behaviour, and U13's ten tests and `tests/test_monitoring.py` pin that
  unchanged. R carries the contract entry, the Python fixture and the tests that pin it, and
  collects because P made the type importable (PD69's reason for U11's P). G carries the code and
  the kit. Rejected: the type in `core/types.py` (every event of the system shares that module, and
  a monitoring concern gets its own, per AGENTS.md's design principles); the type in `service.py`
  (the serializers and the server would load `service.py` and its `telegram` imports to name it,
  PR295); the type created in R (a source module in the red commit).
- **PD105. The alert is published in `_send_monitoring_alert`, after `_record_alert` and before the
  send, through a new `_publish_alert` that returns when the service has no bus and otherwise calls
  `publish_sync` with no `try`** (PR281 to PR286). The send can wait seconds on the limiter and the
  retries and can raise (PR282, PR283), and `publish_sync` can do neither (PR285), so both
  non-blocking steps run before the one that can wait: record, publish, send. A frame means the rule
  fired, not that Telegram received it (PR284, observe mode); U17 reads it that way. Rejected: the
  publish after the send (a slow Telegram holds the MONITOR page back by the retries, and a raise
  loses the frame; M2 is that mutant); a `try` around `publish_sync` (it has no raise path, the dead
  guard PD70 declined for U11); publishing from `TelegramBot.broadcast_monitoring` (no severity or
  rule there, departure 2); publishing inside `_record_alert` (it returns early when there's no
  writer, so the frame would depend on the recorder).
- **PD106. One object is the row and the frame. `MonitoringAlertFired` is a frozen dataclass of the
  six stored fields; `_record_alert` queues `asdict(alert)`, and the serializer ships `asdict(alert)`
  with `at` popped into `ts`** (PR296). So the frame equals U14's history row of the same alert, and
  the contract lists `ts`, `instrument`, `severity`, `rule`, `value`, `message`, the history domain's
  six. Rejected: a second dict built for the frame (two shapes that can drift; M4 is that mutant);
  `id` or a `sent_to` field (PD96's reasons); the rendered text (Telegram's markup, PD96).
- **PD107. The serializer doesn't coerce `value`** (PR289, PR297 to PR299). Every value an alert can
  carry is already a Python `float` or `None`, JSON has one number type, and a value `json.dumps`
  couldn't encode would drop only that frame with a log line, never the row or the Telegram alert.
  Rejected: `float()` in the serializer to mirror history's `_f` (it changes nothing any sender
  passes, and it makes the frame a second view of the object rather than the object).
- **PD108. MONITORING_ALERT is a replay ring of 50 in `_HISTORY_TYPES`, persisted with every other
  ring** (PR290, PR305). A reconnecting MONITOR page needs the recent alerts, not the newest one; 50
  holds about a day of one product's alerts at the measured rate, and U14's domain serves anything
  older. Mutants M7 and M8 pin the class. Rejected: latest-only (one alert after a reconnect); a
  larger ring (nothing read says 50 is short); leaving it out of the persisted state (a restart would
  blank the page's recent list, and a restored frame already carries `restored_from`).
- **PD109. The topic joins `VALID_TOPICS`; the kit gains `'MONITORING_ALERT'` in
  `CONTRACT_EVENT_TYPES`, a `MonitoringAlertEvent` in `WireEventMap`, and a mock builder
  `buildMonitoringAlert` in `EVENT_BUILDERS` that reuses U14's `ALERT_CASES` and `alertFields`. The
  mock orchestrator's `SLOW_EVENTS` doesn't change. This supersedes PD24's MONITORING_ALERT half,
  as PD74 superseded its LEDGER half** (PR297, PR300, PR303). No page reads MONITORING_ALERT until
  U17, and U17's brief adds the `SLOW_EVENTS` entry with its reader. Rejected: the entry now (a mock
  emission every few seconds per product that nothing draws, PD74's reason).
- **PD110. `event_bus` is the service's last keyword, defaulting to `None`, and `main.py` passes its
  one bus** (PR292 to PR294). Rejected: a required argument (the suite builds the service 18 times in
  16 files without a bus, `git grep -c --fixed-strings "MonitoringService(" 5d920c4 -- tests`, and
  none of them is about the topic); a bus found through a module global (there is none; `main()`'s
  bus is a local).
- **PD111. No contract version bump** (PD67; PR297).
- **PD112. The tests: five in a new `tests/test_monitoring_alert_publish.py` through the service's
  entry points on a real `EventBus`, and the contract entry's pins in four websocket files**: the
  fixture in `test_frontend_contract.py`; the frame's fields, and its equality with U14's history row
  of the same alert, in `test_new_events.py`; the ring through a real publish and replay in
  `test_replay_persistence.py`; the topic in `test_subscriptions.py`. The five are: the published
  alert is the queued row; a failed send still publishes; a held send doesn't hold the alert back;
  without a bus the alert still goes out; and `main.py`'s one `MonitoringService` call passes
  `event_bus=event_bus`, read through `ast` (PR301, PR302). Rejected: slicing `main.py`'s text
  (PR301: the "no bus in main" mutant survived it); starting `main()` (a large test for one keyword);
  a mock bus (ours and cheap to run for real, and the real one also checks what a subscriber
  receives).
- **PD113. The mutation step has twelve mutants**, because the publish is on the alert path, a
  surface this plan flags with U11 and U13: M1 the publish removed; M2 the publish after the send;
  M3 no `None` check; M4 a second object built from the rendered text; M5 `main.py`'s `event_bus`
  keyword removed; M6 the type out of `EVENT_TYPES`; M7 no ring; M8 the type also latest-only; M9 no
  topic; M10 `ts` left a datetime; M11 `at` kept in the frame; M12 the row and the frame built with
  `value=None`. The pytest set for each is U13's `tests/test_monitoring_alert_write.py`, the new
  file, and the four websocket files; each mutant's `FAILED` set is the one the dry run measured
  (W151; this said W150 until run 4 wrote W151, and W150 itself points there).
- **PD114. U15's gates are PD101's set compared with U14's reports, plus the mutation report**:
  the title report at `added=1` (the kit's new fixture test, PR303), eslint and knip against U14's
  saved outputs (knip with the one line a kit type's move shifts), `headless-tower.mjs`, tower's
  project, the full pytest and ruff; and at batch 2's deploy an import in the running product that
  prints `True True`, against `False False` on the current image (measured by the dry run). `npm ci`
  and PD102's warm-up; whether a Python warm-up is needed is measured by the replay. [Measured, W151
  and W152 in run 5: `npm ci` and the uncapped warm-up are needed (PR314); no Python warm-up, since
  the replay started with no bytecode and its slowest Python check, P.2, took 13,796 ms. Gate 18's
  image end rests on mechanism (PR315), because run 5 starts no container.]

### Metrics history (U16)

- **PD115. U16 is two commits in PD94's shape. R carries the contract entry, the Python contract
  fixture and a new test file; G carries the model import, the normalizer, the `DOMAINS` entry, the
  required-parameter check and the filter in `history_api.py`, the kit's domain name and the mock**
  (PR327). Six paths: U14's seven less `fixtures/events.ts`, because no live frame shares the mock's
  rows (PD98 put U14's builder there for U15's frame; no metrics topic exists or is planned). No
  prefactor: R reaches `SystemMetricModel` through `booksmart.core.models`, where it already is.
  Rejected: the kit's name in R (the mock's `ROW_BUILDERS` is a full `Record` over it, so R wouldn't
  compile, PD61); one commit (no red state in history).
- **PD116. The stamp is the column `time`, shipped as `ts`, and `time` is the cursor** (PR317,
  PR320). It is the table's one stamp, the collection cycle's, and it leads the key. `ts` for
  PD95's reason: both kit coercions read it. Rejected: shipping `time` under its own name (neither
  coercion reads it, PD62).
- **PD117. The row is `ts`, `instrument`, `component`, `metric_name` and `value`, and not `labels`**
  (PR322). `value` goes through `_f`, and it is never null (PR317). Rejected: `labels` (the two key
  families that set it repeat their key's table name in it, and every other row stores `{}`); one
  joined `key` field (a reader asked for the two parts separately, and would split it again where
  the registry split it, PR320's `_split_key`).
- **PD118. `params.component` and `params.metric_name` are both required. `get_history` refuses a
  request that lacks either before any read, with `component_required` checked first and then
  `metric_name_required`; a missing, null or empty value counts as lacking. `_load_rows` filters on
  both, exactly** (W25, PD22, PR319, PR320, PR323; W25's volume, 94 distinct metrics and about 200k
  rows per product per day, PR47). This is W25's decision made concrete. Every gauge of a cycle
  shares one stamp, so a page without the pair would be whole cycles of every metric, and the
  group completion keeps each stamp's group whole, so its `limit` would count nothing a reader asked
  for. One series a page is what a chart or a latest-reading cell reads. The check sits beside
  `trades`' in `get_history` and the filter beside the others in `_load_rows`. Rejected: optional
  filters (the page above); `metric_name` alone (`connected` is a metric of `bridge`, `feed` and
  `options`, `service.py:702`, `:753`, `:807`); a list of metrics a request (`limit` would stop
  meaning rows of one series); a shared helper like `_trades_min_volume` (that helper exists so the
  check and the filter can't disagree about what counts as a floor; here the filter reads the value
  the check already found present, and `_load_rows` has one caller, `history_api.py:1242`).
- **PD119. The domain is `pg`, keyed `product`, with no `product_stamped`, no `_WIRE_COLUMNS` entry,
  no `RETENTION_DAYS` entry and the default cap** (PR318, PR324 to PR326). PD97's reasons carry
  over: the writer stamps its root, so `product` keying matches it exactly, and an explicit root
  reads another product's metrics from the one table. No projection, because the one column the
  wire leaves out is `labels`, a few bytes (PR322); this supersedes W25's "projects four columns",
  and the drift guard at `tests/websocket/test_history_specialists.py:547-575` doesn't change. The
  default cap of 1,000 is 8 hours 20 minutes of one series at 30 s, and the longest real metric
  makes a 172,000-byte page (PR326), so the budget never cuts a full page. No `RETENTION_DAYS`
  entry (`websocket/hello.py:25-36`): it bounds a range picker, and no range picker reads metrics
  (PD97 gave `monitoring_alerts` none either). Rejected: a lower cap (nothing measured says 1,000
  is slow on a one-series read); `optional` keying (a request with no instrument would mix three
  products' gauges of the same name).
- **PD120. The kit names the domain, and the mock builds nine series from a table `MOCK_METRICS` in
  `history.ts`, one row per metric per 30 s cursor, stamped with the product's root. `getMockHistory`
  keeps only the asked series when both `component` and `metric_name` are strings, and returns
  every series otherwise** (PR320, PR321, PR327, PR328). Nine rows share a cursor because a cycle
  stores every gauge at one stamp. The nine are `bridge.connected`, `bridge.heartbeat_rtt_ms`,
  `bridge.feed_age_seconds`, `db.pgdata_days_to_full`, `db.tape_dark_against_peers`,
  `options.connected`, `recorder.ingest_loss_rows`, `event_loop.lag_ms` and `process.memory_mb`,
  each drawn on its rule's healthy side except memory (1,050 to 1,650 MB) and pgdata headroom (18
  to 40 days), which cross their WARNING lines (`service.py:128-133`, 1,500 MB; `:386`, `:443-445`,
  21 days) so a page drawn on the mock shows both states. 240 cursors at 30 s are two hours. The
  mock can't refuse a request without the pair, because the kit's contract test asks it for every
  domain with no parameters. The reply's `instrument` stays the contract, as for the other two
  `product`-keyed domains (PR328). G adds lines only, so no other domain's seeded rows move.
  [WRONG, run 5's dry run: G also removes one comment line, G.10's, which it replaces with two
  (PR334); no other domain's rows move all the same, because each domain draws from its own seeded
  stream (PR335).] Rejected: an error from the mock without the pair (the contract test fails); a `fixtures/events.ts`
  builder (PD115); the full 94 metrics (a mock series nobody draws); a root branch in
  `resolveInstrument` (PD98's reason).
- **PD121. The new file `tests/websocket/test_history_system_metrics.py` has four tests, seven
  items: the store on the spec; the two required parameters, four cases parametrized, through a
  `HistoryApi` with no store; one series through `get_history`, with a decoy of the same
  `metric_name` under another component, one of the same component under another name, and one row
  past `before`; and the product keying, default and explicit.** The third asserts the row keys
  against the contract file, the stamps, and the values, so a filter dropped on either column
  fails it. The fourth patches `_active_root` to `GC` and asserts the reply's `instrument` as well
  as the rows'. Rejected: a byte-budget or cap test (generic code, PD66); a group-split test (a
  filtered series has no same-stamp group, PR319); a mutation routine (a read path, not a high-risk
  surface, PD99's reason).
- **PD122. No contract version bump** (PD67).
- **PD123. Protocol step 5's full-suite gate is relative, from U16 on and for every earlier brief
  whose gate names a count** (PR329 to PR331). The briefs' counts are scratch's, whose base lacks
  `main`'s 155 new tests, and `tower/integration` will be cut from a later `main`. So the
  orchestrator records each full run's `passed`, `skipped` and `deselected` in STATUS, and a
  unit's run passes when it prints no `failed` and no `error`, `skipped` and `deselected` equal the
  last recorded run's, and `passed` equals the last recorded `passed` plus the unit's added tests
  in the table in step 5. U06, the first unit with a full run, passes on no `failed` and no `error`
  alone (its brief's gate 8 says so), and its counts become the first recorded. A `tower/integration`
  that takes commits from `main` gets one full run before the next dispatch, recorded the same way.
  The briefs keep their absolute counts as scratch's record. Rejected: rewriting each brief's count
  (the counts would go stale again the next time `main` moves); dropping the count (a lost or
  doubled test would pass unseen).
- **PD124. U16's gates are PD101's set compared with U15's reports: the title report at `added=1`
  (the mock's `system_metrics` row-key case), eslint and knip equal to U15's, `headless-tower.mjs`,
  tower's project, the full pytest by PD123 and ruff; no Vale comparison, no mutation routine; and
  at batch 2's deploy an import in the running product that prints the domain's spec, against a
  `KeyError` on the current image.** `npm ci` and PD102's warm-up; whether a Python warm-up is
  needed is measured by the replay.

## Unit map

One unit is one Cline dispatch in its own worktree, and one brief under `tasks/tower-plan/`. Every
brief starts with `U00-rules.md`. "Batch" is the G4 landing batch; a unit's gate must be open before
its dispatch, and G4 before its batch lands on `main`.

| Unit | Phase | What | Gate | Batch | Brief | High-risk surface |
|---|---|---|---|---|---|---|
| U01 | P0 | three inversions (prefactor x3) | none | 1 | `U01-inversions.md` | no |
| U02 | P0 | P0a: projects, alias, boundaries, knip | none | 1 | `U02-p0a-config.md` | no |
| U03 | P0 | the 110 kit moves, L0 to L5, and DESIGN.md | none | 1 | `U03-kit-move.md` | no |
| U04 | P1 | Tower's copy, configuration, shell, and entry | none | 1 | `U04-tower-scaffold.md` | no |
| U05 | P1 | the adapt commits and `headless-tower.mjs` | none | 1 | `U05-tower-adapt.md` | no |
| U06 | P2 | Caddy block, compose mount, `deploy.ps1`, ignores, AGENTS.md | G3 | 1 | `U06-hosting.md` | yes: a deploy path |
| U07 | P3 | the TO6 Intel redirects in the Caddyfile | G3 | 2 | `U07-intel-redirect.md` | yes: the public edge |
| U08 | P3 | Intel removed from the terminal, TOWER link, headless scripts | none | 2 | `U08-intel-removal.md` | no |
| U09 | P4 | `_WIRE_COLUMNS["mech_directives"]` | none | 2 | `U09-mech-directives-wire.md` | no |
| U10 | P4 | `ledger_gate_decisions` history domain | none | 2 | `U10-ledger-history.md` | no |
| U11 | P4 | LEDGER topic published from `_flush_ledger` | G3 | 2 | `U11-ledger-topic.md` | yes: signal and emission path |
| U12 | P6 | the alerts table migration | none | 2 | `U12-alerts-table.md` | yes: schema migration |
| U13 | P6 | the alert write in `_send_monitoring_alert` | G3 | 2 | `U13-alert-write.md` | yes: persistence on the alert path |
| U14 | P6 | `monitoring_alerts` history domain | none | 2 | `U14-alerts-history.md` | no |
| U15 | P6 | MONITORING_ALERT topic published from `_send_monitoring_alert` | G3 | 2 | `U15-alert-topic.md` | yes: a publish on the alert path |
| U16 | P6 | `system_metrics` history domain | none | 2 | `U16-metrics-history.md` | no |
| U17 | P6 | the MONITOR page | none | 2 | `U17-monitor-page.md` | no |
| U18 to U21 | P5 | kit additions, CASE, SPECS, the UI passes | G1 | 3 | none yet (W87) | no |
| none | P7 | PERF | G2 | 3 | none (G2) | no |

P5's four units, from design `:389` and 5.1 to 5.3 at `0eba24bb`: U18 the kit's new components
(5.1, without `Popover`, Departure 3); U19 CASE redesigned on the LEDGER topic and the
`ledger_gate_decisions` domain; U20 SPECS redesigned on `mech_directives`; U21 the `improve-ui` and
`fixing-accessibility` passes over both. G1 names who writes their briefs.

### The orchestrator's protocol for every unit

1. `git worktree add <path> -b tower/uNN tower/integration` (W86), then `npm ci` in
   `<path>/frontend`. No junction and no copy of another tree's `node_modules` (TD14).
2. Warm the worktree, first uncapped from `<path>/frontend`: `node node_modules/vitest/vitest.mjs
   run src/features/flow/axisR.test.ts` (a terminal file no unit moves or removes; it prints
   `Tests  9 passed (9)`) and `node node_modules/eslint/bin/eslint.js eslint.config.js` (exit 0, no
   output). Then confirm from `<path>`: `node tasks/tower-plan/check.mjs vitest
   src/features/flow/axisR.test.ts` and `node tasks/tower-plan/check.mjs eslint eslint.config.js`
   each end `CHECK <kind> exit=0` (4,255 and 2,497 ms after the uncapped pair, W148). Rerun either
   once if it printed `TIMEOUT`; a second timeout stops the unit (W45, W63, W91, W148). [Revised by
   run 4, PD102: the capped pair alone timed out twice in a fresh worktree, W148.]
3. Log the dispatch in STATUS (report path, the worktree's HEAD sha, the brief, and `git -C <path>
   status --short`), then dispatch: `cline -c <path> -m cline-free/deepseek-v4.1-flash --thinking
   xhigh --auto-approve true "Read tasks/tower-plan/U00-rules.md, then carry out
   tasks/tower-plan/<brief>."`
4. Read the report against the brief. A STOP goes back to the planner with the report; the
   orchestrator never finishes a unit by hand. One exception (PD103): a STOP whose only difference
   is a `CHECK <kind> TIMEOUT` line, where the output above it carries every line the step's
   Expect names. Rerun that command from `<path>` three times; if each ends `CHECK <kind> exit=`
   with the Expect's lines under 25,000 ms, remove the worktree, cut it again from
   `tower/integration` (steps 1 and 2), and dispatch once more. A second STOP of any kind goes back
   to the planner.
5. Run the unit's exit gates, listed at the foot of its brief under "Orchestrator gates" (from U05;
   U01 to U04 end with a sentence and take the defaults here, PD33). For every unit they include,
   from `<path>/frontend`: `node node_modules/typescript/bin/tsc -b` (exit 0);
   the title report (W79, W93) with the ADDED and MISSING lines the brief names; `--project tower`
   passing every test; `node node_modules/eslint/bin/eslint.js .` printing exactly the phase's error
   set (W72); `node scripts/run-knip.mjs` printing exactly W20's sets. A unit whose brief shows
   `frontend/` unchanged, with the control that shows the command reads the range, skips these
   (U06, PD40). A backend unit, and any unit that adds a Python test, adds, from the worktree root:
   `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts
   tests`.

   The full run passes by PD123, whatever absolute count its brief prints (those are scratch's,
   whose base lacks `main`'s newer tests, PR329). It prints no `failed` and no `error`; its
   `skipped` and `deselected` equal the last run recorded in STATUS; and its `passed` equals the
   last recorded `passed` plus the unit's added tests in the table below. Record the three counts
   in STATUS with the unit's sha. U06's run is the first and passes on no `failed` and no `error`
   alone; a `failed` or `error` in it is a test that failed before the units' changes, which is an
   AGENTS.md STOP. A count off by any number goes back to the planner. When `tower/integration`
   takes commits from `main`, one full run follows before the next dispatch, recorded the same way.
   [Added by run 5, PD123.]

   | Unit | Added tests (PD123) | Scratch's `passed`, the brief's record |
   |---|---|---|
   | U06 | the first recorded run | 8419 |
   | U07 | 4 | 8423 |
   | U08 | no full run (PD49) | none |
   | U09 | 1 | 8424 |
   | U10 | 5 | 8429 |
   | U11 | 9 | 8438 |
   | U12 | 5 | 8443 |
   | U13 | 10 | 8453 |
   | U14 | 4 | 8457 |
   | U15 | 10 | 8467 |
   | U16 | 8 | 8475 |

   A unit missing from the table adds no Python test and has no full run. [Revised by run 5: this
   read "U16's row is added by its dry run (W154, not yet written)"; W154 added it.]
6. `git merge-base --is-ancestor tower/integration tower/uNN` exits 0, then
   `git branch -f tower/integration tower/uNN` (W86), and remove the worktree.

At a batch's end: one `opus-code-reviewer` review at `high` over the batch range (G4), its fixes as
one brief to the same route, then TD14's landing, then the deploy that carries the batch
(`scripts/deploy.ps1`, never `-Force`), then the phase's checks from the CONTRACT. Then, in the
main tree, one `Dnnn` row in `docs/work-inventory.md` for each phase in the batch that changes
behaviour (P2 in batch 1; P3, P4 and P6 in batch 2): grep for the highest `**Dnnn**`, take the
next immediately before the `Edit`, and commit the append path-scoped straight away (PD42, W113).
TD4's stopgap row is the one exception: it is written when U04's copy commit lands on
`tower/integration`, and it names the Intel code existing twice from P1 to P3, its owner
`tasks/tower-plan.md`, its removal trigger (the operator confirming Tower live at P2's exit), and
the copy commit's sha (design `:269-271`). The design's
`improve-ui` and `fixing-accessibility` passes (TD10, design `:338-339`) run after U05 and after
U17, before the batch review; their fixes join the batch as one brief. They change the files P5
replaces, which is why P5's briefs wait (W87).

## Risks and escalation

**High-risk surfaces, flagged for literal steps and a closer review:** U06 (a deploy path:
`scripts/deploy.ps1`, the Caddyfile and the compose mount), U07 (the public edge's routing), U11
(the signal and emission path: a publish inside `_flush_ledger`), U12 (a schema migration on the live
Timescale volume), U13 (a persistence write on the alert path), and U15 (a publish on the alert
path, ahead of the Telegram send). U11, U13 and U15 carry the full mutation routine in their
briefs, and U12 its migration's.

| # | Risk | What stops it | Escalation |
|---|---|---|---|
| RK1 | The Caddyfile on `main` goes live at the next caddy recreate by anyone, before Tower's mount exists (PR41) | U06 and U07 land on `main` only in the same sitting as the deploy that carries them; before landing, the orchestrator runs `caddy adapt --validate` in a throwaway container of the pinned image (PR77) and the edge test (U06 gates 4 and 5) | a failed adapt or edge test stops the landing; a failed smoke after the deploy goes to the operator, and `deploy.ps1 -Rollback`, which restores both apps and every image, is the operator's call (PD38, PR74) |
| RK2 | A bare `npm run build` or `npm run build:tower` in the main tree writes a live-served dist | the anti-goal; U00's "never npm"; U06's `AGENTS.md` bullet names `build:tower` beside `build` | none needed: it's a rule |
| RK3 | A wrong redirect regex sends terminal routes to Tower | before landing, U07's edge test asks for `/gc/chart` beside the Intel paths (a regex widened to every path fails it, PR82); after the deploy, `Test-TowerEdge` checks `/gc/chart` carries `BookSmart Terminal` (PD45) | a failed edge test stops the landing; a failed smoke after the deploy goes to the operator, and `deploy.ps1 -Rollback` is the operator's call (PD38, PR74) |
| RK4 | A raise in the LEDGER publish skips the ledger's store or arm | U11 publishes last in `_flush_ledger`'s `try`, after the stored row and the arm, with no guard of its own, because `publish_sync` can't raise to its caller (PR162); a raise there would be logged as `episodes.ledger_failed` by the flush's existing `except` (PR163). Mutants M6 and M7 move the publish ahead of the row and the arm, and the hostile-bus test kills both; U11's brief requires all of M1 to M13 killed (PD76, reworded for U11) | a surviving mutant stops the unit |
| RK5 | The alert write loses or delays the alert it records | U13 queues the row on the recorder's writer, whose `add` is synchronous and never awaits (PR226), after rendering and before delivery; a failed queue is logged as `monitoring.alert_record_failed` and delivery goes ahead, and a failed send still leaves its row (PD89). A missing table would loop CRITICAL recorder alerts, one per rule per 600 s, and the deploy migrates before it starts the image (PR230, U12's gates 14 and 15). Mutants M1 to M14 each fail exactly the named tests (PR239); M7 relies on the shell setting neither `BOOKSMART_PROFILE` nor `RITHMIC_ROOT_SYMBOL` (PR240, PR246), and survives, which stops the unit, if one is set. After the deploy, U13's gate 13 checks every logged alert left a row (reworded for U13 after its dry run) | a surviving mutant stops the unit; a short row count after the deploy goes to `diagnose` before the batch's `Dnnn` row |
| RK6 | Another session takes migration 0048 before the freeze | the number is allocated at the freeze, and U12's brief names the file by that number; the orchestrator re-globs `alembic/versions` before dispatch (U12 gate 2) and before batch 2's landing (gate 13), and the chain-head test fails any second head in the landing's full run, as the deploy's `alembic upgrade head` would (PR213; reworded for U12) | renumber in the brief before dispatch, never after; a second 0048 found at the landing stops the landing and goes to the planner |
| RK7 | Another session edits Intel between `tower/integration`'s cut and U08's landing | the freeze check in the main tree (departure 16, W127): before U08's dispatch, with batch 1 on `main`, `@(git diff --name-only tower/integration main -- frontend/src/features/intel).Count` must print 0, and before batch 2's landing the same count against the sha U08 was cut from | a nonzero count before the dispatch sends U08 back to the planner, and before the landing stops the landing; either way the edit is carried into Tower first (design `:273`) |
| RK8 | The Claude Code classifier refuses a Cline dispatch as an unsafe agent launch | the first leg waits for the operator's probe (ruling of 2026-09-25, 17:00Z) | hand the command to the operator; no fallback route |
| RK9 | A cold vitest or eslint run in a fresh worktree times out a check (PR5), and a capped warm-up can time out on both passes (PR273) | the orchestrator's warm-up, step 2 of the protocol, run uncapped first and then confirmed through `check.mjs` (PD102; reworded for U14) | a second timeout of the confirming pair stops the unit |
| RK12 | A check whose tool has already printed its passing summary is killed as a `TIMEOUT` because the process lingered after it (PR276: once, in the replay of U14's G) | protocol step 4's one exception: the orchestrator reruns the command three times, and if each passes, re-cuts the worktree and dispatches once more (PD103) | a second STOP goes back to the planner |
| RK13 | The alert publish loses or delays the alert it announces | U15 publishes through `publish_sync`, which only schedules the handlers and has no raise path into its caller (PR285), after the row is queued and before the send; with no bus it returns before touching one (PD105). A frame that can't be serialized is dropped inside `_on_event`'s `try` and never reaches the alert (PR289). Mutants M1 to M12 each fail exactly the named tests; M3 (no `None` check) fails U13's threshold tests as well as U15's, which is the proof that a bus-less service still alerts | a surviving mutant stops the unit |
| RK10 | `.env.prod` staged for a recreate fires in a Tower deploy | before each deploy the orchestrator runs AGENTS.md's discriminator: `.env.prod`'s write time against each of the five `env_file` containers' create time | anything staged goes to the operator before the deploy |
| RK11 | A backend unit's contract edit breaks the frontend contract test | each backend brief's red commit carries the contract entry with the Python tests that pin it, so both contract suites are red for that domain alone, and its green commit edits the normalizer and the kit's mock together (PR45, PR105, PD54; reworded for U09, which found the kit's types carry no columns, departure 17) | a red frontend contract test after green stops the unit |

## Working notes

Established this run, each against `0eba24bb` unless it says otherwise. Wrong notes are marked
wrong, never deleted.

- W1. Bash returned empty on `git rev-parse HEAD`; PowerShell returned
  `0eba24bb8aead90fc2bdd22b4c2daa4a5dfead89`. PowerShell is the shell for this run.
- W2. Read in full: `tasks/tower-design-2026-09-11.md` (785 lines), `tasks/tower-autodesk-2026-09-23.md`
  (686), `tasks/tower-inflight-2026-09-25.md` (887), `tasks/operator-rulings.md:8281-8690`.
- W3. Import graph of `frontend/src` built by a read-only script (scratchpad `imports.py`): 489
  `.ts`/`.tsx`/`.css` files. Intel's imports from outside `features/intel` are exactly TD2's seed
  list (26 targets); only `app/App.tsx:10`, `app/SectionRoute.tsx:11` and `app/DetailRoute.tsx:9`
  import Intel from outside.
- W4. TD2's seed set closes over 27 more files. Two edges carry terminal concerns and need an
  inversion: `services/ws/topics.ts:9` and `products/productContext.ts:2` import `SectionId` from
  `app/sections.ts` (F31's per-app table), and `theme/uiScale.ts:15` and `store/ui.ts:3` import
  `UiScalePct` from `types/settings.ts`, which imports `store/chartSettings`, `store/drawings` and
  `store/eventFilters` (the last imports `features/orderflow`). Every other closure file has no
  terminal import: `store/theme`, `store/collapse`, `store/staleness`, `store/ui`, `lib/viewCache`,
  `products/tradingDay`, `types/hello`, `services/auth/login`, `shell/authMessages`,
  `components/Seg` (+css), `components/toastContext`, `features/intel/signalCard`.
- W5. `useProduct().section` is read by `shell/PeekDock.tsx:73` and `shell/ProductSwitcher.tsx:23`,
  both as a plain string (`PeekCardProps.section: string | undefined` at `:96`; a template
  literal at `ProductSwitcher.tsx:37`). So widening the kit's `section` to `string | undefined`
  is type-safe for every reader.
- W6. `ConnectionManager.ts:24` uses only `dedupeTopics` from `topics.ts`; `HeatmapDevPage.tsx:23`
  only `liveHeatRequested`; `providers.tsx:13` and `ProductProvider.tsx:9-14` use
  `activeProductTopics`, `liveHeatRequested`, `PEEK_TOPICS`, `WATCHLIST_TOPICS`.
- W7. Tower needs `parseProductFacts` (`types/guards.ts`) to seed HELLO facts for
  `useSignalFeed(active, facts[active]?.root_symbol)` (`App.tsx:43`); `types/guards.ts` imports only
  kit files (`lib/guard`, `types/events`, `types/hello`), so it joins the kit.
- W8. Final kit closure (scratchpad `kitset.py`, with the four edges of W4 cut): 76 non-test files.
  34 test files import only kit files and move with it, plus `theme/tokens.cssContract.test.ts`
  (no imports, so absent from the graph). 77 test files stay in the terminal and import kit
  files. Outside-to-kit import edges: 691 across 214 files (top targets `products/registry` 72,
  `app/dataSourceContext` 51, `lib/guard` 44, `types/events` 37, `test/shellHarness` 33). A
  hand edit of 691 specifiers is not a weak-model task, so the move is a Node codemod.
- W9. Vitest baseline, full run from `frontend/` on 2026-09-25: 2,697 tests in 200 files, all
  passed, exit 0, 168,738 ms wall. Intel is 238 tests in 24 files. `theme/`: `theme.test` 11,
  `tokens.cssContract` 2, `uiScale.cssContract` 6, `uiScale.test` 5. `app/`: `providers` 2,
  `router` 6, `shellIntegration` 4. Every test file is under `frontend/src`.
- W10. Hooks don't score a TS move: `scripts/comment_budget.py` scores `*.py` only and
  `scripts/test_hygiene.py` only `tests/`. `scripts/check_encoding.py` runs on every staged path:
  mojibake on added lines, and a BOM gained against HEAD. `frontend/src` holds 0 BOM files; 361
  of 489 files are CRLF in the working tree and `core.autocrlf=true`. So the codemod must be
  Node, and must write bytes back unchanged apart from the specifier edits.
- W11. `theme/uiScale.cssContract.test.ts` walks `join(process.cwd(),'src')` and imports `FS_MAP`
  from `features/chart/engine/types` (a terminal file), so it stays in the terminal and gains a
  second root. `theme/tokens.cssContract.test.ts` reads `join(process.cwd(),'src','theme',
  'tokens.css')`; it moves to the kit and reads its neighbour through `import.meta.url`.
  `services/mock/cobParity.test.ts` resolves its serializer path relative to its own file, so
  the move adds two `../`. `services/mock/fixtures/contract.test.ts` and `gatedAttempt.test.ts`
  read `cwd/contract/ws_contract.json`, which the move doesn't change.
- W12. Tower's live topic set, from the `subscribe` calls in `features/intel` and `shell/`:
  MARKET_BRIEF (`useBriefs.ts:112`, `useSpecialistCycles.ts:232`), SIGNAL_UPDATED
  (`useSignalEvents.ts:82`, `useSignalFeed`), SIGNAL_CREATED (`useGatedAttempts.ts:94`,
  `useSignalFeed`), KILLZONE_UPDATE (`useMarketState.ts:153`), and HELLO plus `get_hello` for
  facts. PRICE_TICK is read only by the terminal's `ProductSwitcher` and `PeekDock`.
- W13. `app/providers.tsx` (155 lines) holds `Providers` (theme boot plus toast) and
  `DataSourceProvider`, which reads `isSectionId` from `app/sections` (`:5`, `:58-60`), calls
  `activeProductTopics` (`:113`), wires `heatMailboxes` from `features/heatmap` (`:14`, `:101`)
  and starts `SettingsSync` (`:106`). All four are terminal concerns, so Tower writes its own
  provider rather than importing this one. `app/App.tsx:43` mounts `useSignalFeed` at the
  shell. `main.tsx:1-7` imports the fonts and the two theme stylesheets, then
  `applyStoredTheme()` and `applyStoredUiScale()` before first paint.
- W14. Correction to W8: `services/ws/topics.test.ts` does NOT move with the kit. Its two
  `describe` blocks test `topicsForSection`, `activeProductTopics` and `liveHeatRequested`, which
  are terminal concerns (inversion A below). So 33 test files move, plus
  `theme/tokens.cssContract.test.ts` = 34 files; `topics.test.ts` is renamed to
  `app/sectionTopics.test.ts` and stays in the terminal.
- W15. Inversion A (topics). `services/ws/topics.ts` (116 lines): `:9` imports `SectionId`;
  `BASE_TOPICS` `:20-29`, `SECTION_TOPICS` `:31-58` (intel is `:57`), `topicsForSection`
  `:61-63`, `HEAT_TOPIC` `:72`, `liveHeatRequested` `:87-89`, `activeProductTopics` `:97-103`,
  `WATCHLIST_TOPICS` `:106`, `PEEK_TOPICS` `:109`, `dedupeTopics` `:111-115`. Only
  `ConnectionManager.ts:24` (a kit file) needs `dedupeTopics`. Decision: a new terminal file
  `src/app/sectionTopics.ts` takes everything but `dedupeTopics`; the kit's `topics.ts` keeps
  `dedupeTopics` alone. Importers to repoint: `app/providers.tsx:13`, `products/ProductProvider.tsx:14`,
  `features/heatmap/HeatmapDevPage.tsx:23`.
- W16. Inversion B (section). `products/productContext.ts:2` imports `SectionId` and `:16` types
  `section: SectionId | undefined`. Decision: delete `:2`, type `:16` as `string | undefined`.
  `ProductProvider.tsx:38` computes its own `SectionId` local for `activeProductTopics`, so the
  terminal keeps its narrow type where it matters (W5 lists every reader).
- W17. Inversion C (ui scale). `store/ui.ts:3` imports `UiScalePct` from `types/settings.ts`,
  which defines it at `:35` and uses it at `:38`. Decision: define
  `export type UiScalePct = 90 | 100 | 110;` in `store/ui.ts`; `theme/uiScale.ts:14-15` imports it
  from `../store/ui`; `types/settings.ts:35` becomes a re-export so `settingsSync.ts:55` and
  `SettingsPage.tsx:15` don't change.
- W18. Vitest `projects` probe (scratchpad `vp-probe-7f3a/`, vitest 3.2.7): a project with
  `extends: true` inherits the root `define`, `plugins`, `environment`, `setupFiles`,
  `restoreMocks` and `env`; `process.cwd()` inside a project test is the launch directory; a whole
  run with one project that has no test files exits 0; `--project <empty>` prints "No test files
  found, exiting with code 1".
- W19. Tool versions in `frontend/node_modules` on 2026-09-25: vitest 3.2.7, vite 8.1.4,
  typescript 6.0.3, eslint 9.39.5, typescript-eslint 8.63.0, knip 6.26.0, react-router 7.18.1,
  @vitejs/plugin-react 6.0.3, jsdom 29.1.1, zustand 5.0.14, react 19.2.7.
- W20. Frontend gate baselines on HEAD, run from `frontend/` on 2026-09-25 (scratchpad
  `tsc-0925.log`, `lint-0925.log`, `knip-0925.log`): `npx tsc -b` exit 0 in 25,067 ms;
  `npm run lint` **exit 1 in 51,774 ms with 8 errors in 6 files** (`components/RangePicker.tsx:20`
  react-refresh, `features/chart/MarkerInfoCard.test.tsx:103` unused var,
  `features/chart/MarkerInfoCard.tsx:60` react-refresh, `features/heatmap/chart/useChartHeatmap.ts:121`
  set-state-in-effect, `features/intel/SignalBoard.bias.test.tsx:125,136,137` non-null assertion,
  `features/intel/useSignalRange.ts:117` set-state-in-effect); `npm run knip` **exit 1 in 16,289 ms**
  (1 unused file `scripts/headless-uiscale.mjs`, 23 unused exports, 7 unused exported types, 1
  configuration hint "react-markdown ... Remove from ignoreDependencies"). So lint and knip are
  red before any Tower work; every gate in this plan is stated against these sets, never as
  "exit 0".
- W21. `scripts/hooks/pre-commit` runs no frontend gate: encoding, contract freeze, then ruff,
  comment budget and test hygiene on staged `*.py` only. Lint, tsc, vitest and knip are run by
  hand.
- W22. TD9 item 1, mech_directives wire. `normalize_mech_directive_history`
  (`history_api.py:775-794`) returns seven fields; `DOMAINS["mech_directives"]` is `:961-968`;
  `_WIRE_COLUMNS` (`:1007-1047`) has no `mech_directives` key, so `:1442-1448` falls back to
  `select(model)` and loads every column including `inputs_json` and `narrative_envelope`. The
  drift guard pattern is `tests/websocket/test_history_specialists.py:519-545` (specialist
  findings) and `tests/websocket/test_history_pattern_episodes.py:314-334`.
  `StagingMechDirectiveModel` is `core/booksmart_data_models.py:286-341`.
- W23. MONITOR in the mockup (`docs/tower-mockup.html:1232-1294` at `b3dceb55`): an "Alerts by
  day" panel with a LIVE/1D/3D/1W/1M seg, a stacked severity chart `#monSeverity`, and a table
  Severity, Rule, Value, Product, Fired, Sent to; tiles Cycles today, Defer share, Brief provider,
  Tape vs peers, GC contract, ES and NQ contract; a Components table (Rithmic bridge, Pinned
  contracts, Database, Options, Feed lag, Recorder, Event loop, Memory, Stack-down page). Rule
  names shown are the `_THRESHOLDS` keys (`bridge.feed_age_seconds`, `db.tape_dark_against_peers`,
  `recorder.ingest_loss_rows`).
- W24. Alert seams (`src/booksmart/monitoring/service.py`). The threshold path
  `_evaluate_thresholds` (`:1198-1265`) holds rule id (`:1204`), value (`:1213`), severity and
  message (`:1249-1250`) and calls `_send_monitoring_alert(severity, message)` (`:1253`).
  `_safe_alert` (`:1269-1289`) schedules `_deliver_alert` (`:1297-1301`) for the reconnect rate
  (`:1332`, WARNING), `notify_indicator_reset` (`:1356`, INFO) and the pipeline duration (`:1388`,
  WARNING). `_send_monitoring_alert` (`:1291-1295`) renders and calls `broadcast_monitoring`.
  `TelegramBot.broadcast_monitoring` (`telegram/bot.py:679-688`) is also reached by start/stop
  (`service.py:496`, `:502`), the heartbeat (`:1418`), `signal_attempts_digest.py:39`, and
  `main.py:1175`, `:4204`, none with a severity, and it sees only rendered text. DECISION: the
  alert row is written in `_send_monitoring_alert`, not in `broadcast_monitoring` (a TD9 item 3
  departure; see Departures).
- W25. `system_metrics` shape: time, component, metric_name, instrument (all four the primary key),
  value Numeric(20,4), labels JSONB. A dotted key is two columns. Volume measured in the first
  segment of this run: 94 distinct metrics, about 200k rows per product per day. DECISION: the
  history domain requires `component` and `metric_name` params and projects four columns.
  [Projection superseded by PD119 in run 5: no `_WIRE_COLUMNS` entry, since the only column the
  wire leaves out is `labels` (W153). The required params stand.]
- W26. `history_api.py` keying: `_DomainSpec` `:803-816`; `_resolve_key` `:1315-1358` returns
  `f"{explicit or self._active_root()}%"` for an optional, product-stamped domain; `_load_rows`
  `:1389-1467` applies per-domain params at `:1415-1437` and the wire projection at `:1442-1448`;
  an unknown domain raises `BadRequestError("unknown_domain")`; an empty page ends history.
- W27. LEDGER topic design. `EmissionDecision` (`episodes/ledger.py:243-283`) and `EpisodeArmed`
  (`:286-298`, placed there to avoid an import cycle with `events.py`). `gate_decision_to_row_dict`
  (`core/models.py:846-879`) is the 15-field row. `_flush_ledger` stores then arms
  (`runner.py:776-777`) inside the try at `:744-784`. `_record` returns early while seeding
  (`runner.py:646-647`), so a seeding check on a publish from `_flush_ledger` is dead code. The
  episodes publish allowlist `_SANCTIONED_PUBLISH` (`tests/episodes/test_episode_runner.py:387-392`)
  is compared by equality at `:475-510`, so adding a publish is red until the allowlist names it.
  The EPISODE serializer and normalizer ship the stamp as `ts` (`history_api.py:644-673`).
- W28. P7 evidence. The instrument of record is a host script that runs `docker compose` through
  a subprocess (`scripts/replay_ledger.py:41`, `:66-72`); nothing under `src/` can call it. The
  edge-confirmation round is HELD (`tasks/edge-confirmation-2026-09-23.md:151`).
- W29. v1 pages. The design's P1-P7 carry CASE, SPECS (P1 copy, P5 redesign), MONITOR (P6), PERF
  (P7). JOURNAL, CHAT, LIBRARY, SIGNALS and SETTINGS are in no design phase. Top-bar prices need
  PRICE_TICK for the inactive products, which only the terminal's peek subscribes (W12).
- W30. Correction to W11: `theme/tokens.cssContract.test.ts` moves to the kit and keeps its
  `process.cwd()` style: `:21` becomes `join(process.cwd(), 'packages', 'kit', 'src', 'theme',
  'tokens.css')`. `import.meta.url` also works under vitest (`services/mock/cobParity.test.ts:24`
  uses `dirname(fileURLToPath(import.meta.url))`), but the cwd form is a one-token arrange edit
  and matches the file. Scratchpad `kitset.json` still lists `src/services/ws/topics.test.ts` among
  the tests; W14 overrides it (the file stays, renamed).
- W31. Frontend config files, read in full: `frontend/vite.config.ts` (36 lines: `:1-10` read
  `package.json` for the version; `:13-35` `define __APP_VERSION__`, `plugins [react()]`, the `/ws`
  proxy to `https://localhost` with `ws`, `changeOrigin`, `secure:false`, an `Origin` header; no
  `base`, no `outDir`, no alias). `frontend/vitest.config.ts` (22 lines: `define __APP_VERSION__
  'test'`, `plugins [react()]`, `environment jsdom`, `setupFiles ['./src/test/setup.ts']`,
  `restoreMocks true`, `env {VITE_USE_MOCK:'true'}`). `frontend/tsconfig.json` is
  `{"files":[],"references":[app,node]}`; `tsconfig.app.json` has `include ["src"]` at `:27`,
  `types ["vite/client"]`, `noEmit`, `allowImportingTsExtensions`, `verbatimModuleSyntax`,
  `erasableSyntaxOnly`, strict and `noUnused*`, no `paths`; `tsconfig.node.json` includes only
  `vite.config.ts`. `frontend/eslint.config.js` (31 lines) ignores `['dist', '.artifacts',
  'node_modules']`. `frontend/knip.json` is `{"project": ["src/**/*.{ts,tsx}",
  "scripts/**/*.mjs"], "ignoreDependencies": ["react-markdown"]}` with no `entry` (knip reads
  vite's `index.html` and vitest's config through its plugins).
- W32. `frontend/src/vite-env.d.ts` (20 lines) holds `/// <reference types="vite/client" />`,
  `ImportMetaEnv` with `VITE_USE_MOCK?`, `VITE_WS_URL?`, `VITE_MOCK_DEMO_MODE?`, and
  `declare const __APP_VERSION__: string;`. Kit files read `import.meta.env`
  (`products/registry.ts:31`, `shell/AuthGate.tsx:13`, `services/ws/ConnectionManager.ts:245,247`);
  `__APP_VERSION__` is read only by `SettingsPage.tsx:337` (terminal). DECISION: the kit gets its
  own `packages/kit/src/env.d.ts` with the vite reference and `ImportMetaEnv` (no
  `__APP_VERSION__`); the terminal keeps `src/vite-env.d.ts` unchanged. Two identical
  `interface ImportMetaEnv` declarations merge, so both in one program is legal.
- W33. tsconfig layout. An empty `include` errors (TS18003 "No inputs were found"), so
  `tsconfig.kit.json` can't land before a kit file exists. DECISION: P0a adds only
  `"paths": {"@booksmart/kit/*": ["./packages/kit/src/*"]}` to `tsconfig.app.json` plus the vite
  and vitest aliases; the FIRST move commit (layer 1) adds `frontend/tsconfig.kit.json` and its
  reference in `frontend/tsconfig.json`. The terminal program already pulls kit files in through
  imports, so `tsc -b` checks them either way; `tsconfig.kit.json` makes a kit file nobody
  imports still get checked.
- W34. Kit path mapping. `frontend/src/<p>` goes to `frontend/packages/kit/src/<p>` unchanged,
  except `src/features/intel/{signalCard.ts, useSignalFeed.ts, signalReducer.test.ts,
  useSignalFeed.test.tsx}`, which go to `packages/kit/src/signals/`, so no kit path contains
  "intel" (the P3 exit grep covers `frontend/packages`). Worker construction
  `new URL('./worker.ts', import.meta.url)` in `ConnectionManager.ts` stays valid because
  `worker.ts` moves with it into the same directory.
- W35. Ignore state (`git check-ignore -v`, 2026-09-25): `frontend/apps/tower/dist/x` is ignored by
  `frontend/.gitignore:11` (`dist`); `frontend/apps/tower/dist.next/x` and
  `frontend/apps/tower/dist.rollback/x` are NOT ignored. Root `.gitignore:59-61` name only
  `frontend/dist/`, `frontend/dist.next/`, `frontend/dist.rollback/`. DECISION: P2 adds the two
  Tower lines after `:61`.
- W36. `scripts/deploy.ps1` (719 lines). `$FrontendDir`, `$Dist`, `$DistNext`, `$DistRollback` are
  script-level variables. `Build-Spa` `:310-351` sets `VITE_USE_MOCK=false` and
  `VITE_MOCK_DEMO_MODE=false`, clears `VITE_WS_URL`, runs `npm ci` then
  `npm run build -- --outDir dist.next --emptyOutDir` inside `frontend`, exits 1 on either
  failure, and checks `dist.next/index.html`. `Swap-SpaDist` `:353-382`, `Restore-SpaDist`
  `:384-397`, `Recreate-Caddy` `:399-407`, the `-Rollback` block `:409-448`. Calls: `Build-Spa`
  `:509`, `Swap-SpaDist` `:583`, `Recreate-Caddy` `:591`, `Restore-SpaDist` on health-gate
  failure `:641`. The caddy edge check `:667-703` only warns; the only HTTP probe today is the
  admin-API wget at `:696`.
- W37. `deploy/Caddyfile` (92 lines, tab-indented): site `{$CADDY_DOMAIN}` `:42`, `encode` `:43`,
  `root * /srv/booksmart-ui` `:46`, headers and CSP `:59-65`, `@public` HSTS `:70-71`,
  `handle /ws/gc*|es*|nq*` `:75-83`, catch-all `handle { try_files {path} /index.html;
  file_server }` `:87-90`. The container runs `caddy run --config /etc/caddy/Caddyfile --adapter
  caddyfile` with no `--watch`, so a Caddyfile edit takes effect at a caddy recreate.
  `deploy/docker-compose.caddy.yml` pins `caddy:2.11.4@sha256:af5fdcd7...` and mounts
  `./deploy/Caddyfile:/etc/caddy/Caddyfile:ro` (`:48`) and `./frontend/dist:/srv/booksmart-ui:ro`
  (`:54`).
- W38. Live edge probe, 2026-09-25: `/tower/` answers 200 TODAY through the terminal's SPA
  fallback (`try_files {path} /index.html`). So a status-code smoke can't tell Tower is served.
  DECISION: Tower's `index.html` title is `BookSmart Tower` and the smoke asserts that string in
  the `/tower/` body; the terminal's title is `BookSmart Terminal` (`frontend/index.html`).
  `CADDY_DOMAIN` on this host is `localhost` (name read, value checked, not printed elsewhere).
- W39. Contract-test mechanics. Python requires only a subset: `test_every_contract_event_has_a_fixture`
  (`tests/websocket/test_frontend_contract.py:219-221`) is `set(CONTRACT["events"]) ==
  set(_serializer_event_payloads())`, and `test_every_contract_history_domain_is_registered`
  (`:390-391`) is `set(CONTRACT["history"]) == set(DOMAINS)`. The frontend
  `services/mock/fixtures/contract.test.ts` (182 lines) requires EXACT key equality between each
  mock event or history row and the contract, plus set equality (with a derived length) between
  `CONTRACT_EVENT_TYPES`/`CONTRACT_HISTORY_DOMAINS` and the contract keys. So a contract entry
  alone turns both suites red, which is the red commit.
- W40. EPISODE precedent: red `56fe8899` (contract entry, `make_episode()` in
  `tests/websocket/_events.py`, the `_serializer_event_payloads` line at `:122`, tests in
  `tests/websocket/test_new_events.py`); green `00bc7344` (serializer, `EVENT_TYPES`), `021fbe95`
  (`_HISTORY_TYPES`), `a403a93c` (frontend: `types/events.ts` `CONTRACT_EVENT_TYPES` plus interface
  plus `WireEventMap`, `types/history.ts` `CONTRACT_HISTORY_DOMAINS`, `services/mock/history.ts`
  `CURSOR_FIELD`/`ISO_CURSOR_DOMAINS`/`STEP`/`ROW_BUILDERS`, `services/mock/fixtures/events.ts`
  `EVENT_BUILDERS`). `server.py`: `EVENT_TYPES` `:110-142`, `VALID_TOPICS` `:149-184`,
  `_HISTORY_TYPES` `:274-297`. The mock orchestrator emits by cadence lists
  (`orchestrator.ts:26-58`); EPISODE is in none. DECISION: LEDGER and MONITORING_ALERT join
  `SLOW_EVENTS` so the mock pages show live rows.
- W41. Intel references outside `features/intel` (grep `-i intel` over `frontend/src`, 2026-09-25):
  `app/DetailRoute.tsx:9,13,24`; `app/App.tsx:10,40`; `app/router.test.tsx:15-18,40`;
  `app/shellIntegration.test.tsx:33`; `app/sections.ts:13,102-104`; `app/SectionRoute.tsx:11,32`;
  `store/signals.ts:3,114,115` (comments, kit after P0); `services/ws/topics.ts:57` (moves to
  `app/sectionTopics.ts` in inversion A); `services/mock/history.ts:96,103` (comments, kit);
  `services/datasource/connectionGate.ts:12` (comment, kit); `features/flow/regimeTransition.ts:146`
  (comment); `features/chart/chart.css:449` (comment); and the two GPU lines TD11 keeps,
  `features/heatmap/engine/uploadRange.ts:17` and `uploadRange.test.ts:304`.
- W42. `theme/uiScale.cssContract.test.ts` (214 lines): `:22` imports `FS_MAP` from
  `../features/chart/engine/types`, `:25` `SRC = join(process.cwd(), 'src')`, `EXEMPT` `:28-54`
  keyed `<src-relative path> :: <selector>`, `cssFiles` `:78-84`, `rootTokens` `:109-117` reads
  `join(SRC,'theme','tokens.css')`, the walk `:136-144` uses `relative(SRC, file)`. After P0 the
  kit's CSS (`theme/base.css`, `theme/tokens.css`, the eight component sheets, `LoginScreen.css`)
  sits outside `SRC`, so the test would silently stop scanning it. DECISION: in the move commit
  that carries the CSS, the test gains a root list (`src`, `packages/kit/src`; P1 adds
  `apps/tower/src`), keys EXEMPT by the path relative to `frontend/` (`src/...`,
  `packages/kit/src/theme/base.css :: html`), asserts each root yields at least one `.css` file,
  and reads tokens from the kit. Exact text goes in the brief of the move unit that carries the
  CSS (not written yet at this note).
- W43. Coordinator correction received 2026-09-25 about 17:35Z (operator ruling of 2026-09-25,
  verified by the coordinator at origin/main `7e19b7c2`, pushed after this run started): the
  implementer is still DeepSeek V4.1 Flash, but through the Cline CLI, because opencode Go now
  refuses for funds: `cline -c <worktree> -m cline-free/deepseek-v4.1-flash --thinking xhigh
  --auto-approve true "<one-line prompt pointing at the brief file>"`. Consequences for this plan:
  (1) Cline kills any command its leg starts at 30,000 ms with no flag to raise it, so every
  command a brief hands the implementer must be measured well inside 30 s, and anything that
  can't fit is an ORCHESTRATOR step the brief tells the implementer to stop and report at; (2)
  every dispatch names `-m` (Cline saves the last `-m` as the default); the Go-quota log check is
  gone, and a refused Cline leg goes back to the operator with no fallback; (3) the Claude Code
  classifier may refuse a Cline dispatch as an unsafe agent launch, and the orchestrator then hands
  that command to the operator and never routes around it; (4) design section 6 item 8 and the
  section 8 risk row say 120,000 ms, which this plan departs from (flagged at the top).
- W44. Consequence of W43 on already-measured costs: `npx tsc -b` took 25,067 ms on HEAD (W20),
  too close to 30 s and growing with the kit and Tower, and `npm run lint` took 51,774 ms. Both are
  ORCHESTRATOR steps. The implementer's own checks are file-scoped vitest runs, `npx eslint
  <files>`, file-scoped pytest and ruff, `git`, and the codemod, each measured below.
- W45. Command timings, measured 2026-09-25 on this host from `frontend/` (vitest, eslint) or the
  repo root (pytest, ruff), wall time by `Measure-Command`: `npx vitest run
  src/lib/historyRow.test.ts` cold 30,324 ms, warm 5,634 ms; the same through
  `node node_modules/vitest/vitest.mjs run` 4,376 and 3,659 ms (npx costs about 2 s: `npx vitest
  --version` 2,210 ms); `src/app/router.test.tsx` 14,745 and 13,002 ms (6 tests); three `app/`
  tests together 10,235 ms (12 tests); `services/mock/fixtures/contract.test.ts` 3,155 ms (72);
  `features/intel/specialists` 7,352 ms (6 files, 78); the 34 kit test files together 29,665 ms
  (352 tests, too close to the cap); all of `features/intel` 26,580 ms (24 files, 238, too close);
  `npx eslint` on three files 6,030 and 4,985 ms, empty output on a pass; pytest
  `tests/websocket/test_frontend_contract.py` 7,174 ms (66 passed), `test_new_events.py` 3,440 ms
  (33), `test_history_specialists.py` 8,752 ms (21), `test_history_pattern_episodes.py` 12,183 ms
  (10), `tests/episodes/test_episode_runner.py` 6,728 ms (119), `tests/test_monitoring.py`
  12,076 ms (106); `python -m ruff check --no-cache` on six files 631 ms ("All checks passed!").
  Consequences: the first vitest run in a fresh worktree is cold and can pass 30 s, so the
  orchestrator runs one warm-up vitest and one eslint in each worktree after `npm ci` and before
  dispatch; the implementer runs vitest through `node node_modules/vitest/vitest.mjs`, never
  `npx`; a brief never hands it more than about 12 test files in one vitest command.
- W46. Check runner DECISION: `tasks/tower-plan/check.mjs`, a Node wrapper the implementer runs
  for every check. Why: Cline's shell is not known in advance, eslint and `git grep` print nothing
  on a pass, and a command Cline kills returns nothing. The runner kills its own child at
  25,000 ms, always prints a last line `CHECK <kind> exit=<n> ms=<t>` (or `CHECK <kind> TIMEOUT
  after 25000 ms: STOP and report`), and resolves the repo root from its own path. Kinds: `vitest`
  (files relative to `frontend/`), `eslint` (files relative to `frontend/`), `pytest` (sets
  `PYTHONPATH=src`), `ruff` (adds `--no-cache`), `grep` (`git grep -n -I` plus a `MATCHES <n>`
  line). Rejected: raw commands in each brief, because an empty pass is indistinguishable from a
  killed command (AGENTS.md, the Bash premise trap), and PowerShell and POSIX spellings differ.
- W47. P0 layers, computed by scratchpad `layers.py` over the kit graph with the four W4 edges cut:
  no strongly connected component; depth 0 to 5. `services/ws/worker.ts` is depth 0 by its own
  imports but is constructed by `ConnectionManager.ts` through `new URL('./worker.ts',
  import.meta.url)`, which no import graph sees, so it moves in L3 with `ConnectionManager.ts`.
  `test/setup.ts` has no graph edge (it's named in `vitest.config.ts`) and moves in L0. The layer
  table with every file is the manifest `tasks/tower-plan/kit-manifest.json` (not written yet at
  this note): L0 22 non-test plus 8 tests, L1 18 plus 13, L2 10 plus 4, L3 7 plus 2, L4 6 plus 4,
  L5 5 plus 3; 76 non-test and 34 tests in all. A test moves in the layer where its last kit
  import moves.
- W48. `test/setup.ts` imports `@testing-library/jest-dom/vitest`, which is how the terminal
  program gets the jest-dom matcher types: 30 terminal test files use them. `tsconfig.app.json`
  includes only `src`, so once `setup.ts` moves the terminal program loses those types. DECISION:
  the L0 commit adds `"packages/kit/src/test/setup.ts"` to `tsconfig.app.json`'s `include`. The
  kit program includes the whole kit, setup included.
- W49. DECISION, the L0 commit also adds `frontend/tsconfig.kit.json` (a copy of
  `tsconfig.app.json` with `tsBuildInfoFile ./node_modules/.tmp/tsconfig.kit.tsbuildinfo`,
  `include ["packages/kit/src"]`, and no `paths` because the kit never imports itself through the
  alias) and its reference in `frontend/tsconfig.json`, plus `packages/kit/src/env.d.ts` (W32).
  This supersedes W33's "the FIRST move commit (layer 1)": the first move commit is L0.
- W50. ESLint boundary DECISION (P0a): core `no-restricted-imports` with `patterns: [{ regex,
  message }]` (ESLint 9.39.5 supports `regex`), scoped by `files`: kit files forbid
  `(^|/)(src|apps)/` and the app alias `@booksmart/tower`; terminal files (`src/**`) forbid
  `(^|/)(apps|packages)/`, so the terminal reaches the kit only through `@booksmart/kit/`; Tower
  files (`apps/tower/**`, from P1) forbid `(^|/)(src|packages)/`. The planted failures are the
  orchestrator's, uncommitted, one per forbidden direction.
- W51. knip DECISION (P0a): add `packages/kit/src/**/*.{ts,tsx}` to `project` and
  `"paths": {"@booksmart/kit/*": ["packages/kit/src/*"]}`; P1 adds `apps/tower/src/**/*.{ts,tsx}`
  and Tower's `index.html` entry. knip 6.26's vitest plugin reads inline `test.projects` and each
  project's `include` as entries (`node_modules/knip/dist/plugins/vitest/index.js`), so no explicit
  test entry is needed.
- W52. P1 CSS adapt: the copied `intel.css` has `font-size: 0.5rem` at `:72,73,102,105,109,119,125,
  152,158,163,177` (`:102` and `:152` with `!important`) and `0.4375rem` at `:141,178`;
  `specialists.css` has `0.5rem` at `:28,47,53,60,97` (`:28` and `:47` with `!important`) and
  `0.46875rem` at `:100,103`. That's 20 declarations, all below `--fs6` (`0.53125rem`,
  `tokens.css:79`), so under 5.1's floor each becomes `var(--fs6)`. Their radii are already
  `var(--radius*)` or `50%`.
- W53. `services/mock/cobParity.test.ts:23-26` resolves `serializers.py` four levels up from its own
  directory; in `packages/kit/src/services/mock/` it is six levels below the repo root, so the L2
  commit changes `'../../../../src/booksmart/websocket/serializers.py'` to
  `'../../../../../../src/booksmart/websocket/serializers.py'` (an ARRANGE edit, not an assert).
- W54. SETTINGS isn't needed in v1: the theme persists in `localStorage` under `booksmart.theme`
  (`store/theme.ts:55`) and the UI scale under `booksmart.ui` (`store/ui.ts:22`), both kit stores,
  and Tower is served from the same origin, so a choice made in the terminal's settings reaches
  Tower on its next load.
- W55. Departure found: design 5.1 puts `Popover` in P5's kit unit, but `components/Popover.tsx` is
  not in the kit closure (no kit or Intel file imports it; scratchpad `kitset.py`). DECISION: it
  stays in the terminal, and P5's kit unit leaves it out; its radius and shadow stay a terminal
  Known departure. Listed under Departures.
- W56. The design file changed after this run started: `934c4a12` rewrote sections 1.3, 1.4, 6
  item 8, 7 and 8 to say Cline and 30,000 ms, and F19 now names both caps. So against HEAD the
  120,000 ms text the coordinator asked to flag is gone; the flag stays at the top because the plan
  was dispatched against `0eba24bb`, where it stood. The design's F20 says `tsc -b` takes 17,127 ms;
  this run measured 25,067 ms (W20).
- W57. Corrections. **W47's per-layer counts are WRONG**: they left out the CSS that moves with its
  component and counted L0 as 22. The manifest `tasks/tower-plan/kit-manifest.json` (written, 110
  moves) holds L0 21 non-test plus 8 tests, L1 23 plus 13, L2 12 plus 4, L3 7 plus 2, L4 7 plus 4,
  L5 6 plus 3; a component's `.css` moves in its `.tsx` file's layer. **W42's "key EXEMPT by the
  path relative to `frontend/`" is WRONG and superseded**: the sweep keeps each key relative to
  the root it was found under, so `theme/base.css :: html` still matches once `base.css` sits under
  `packages/kit/src`, EXEMPT (`:28-54`) is unchanged, and no assert changes. The added guard (each
  root yields at least one `.css` file) sits inside the existing sweep `it`, so the test title set
  is unchanged.
- W58. Written this run: `tasks/tower-plan/kit-manifest.json` (from scratchpad `mkmanifest.py`),
  `tasks/tower-plan/kit-move.mjs` (the codemod: TypeScript's parser finds import and export
  declarations, dynamic `import()`, `vi.mock`/`doMock`/`unmock`/`doUnmock`/`importActual`/
  `importMock`, `import('x')` types and `new URL('x', import.meta.url)`; it rewrites only a
  specifier whose importer or target moves, kit to kit relative, terminal to kit
  `@booksmart/kit/<path>`, and dies on kit to app; it edits inside the quotes only so line endings
  and bytes are kept; `verify` resolves every specifier and reports UNRESOLVED and BOUNDARY
  lines), and `tasks/tower-plan/check.mjs` (W46). No kit file imports JSON: the only JSON imports
  under `frontend/src` are `features/chart/GoldenChartPage.tsx:16` and
  `features/chart/engine/ChartEngine.test.ts:21`, both terminal (grep 2026-09-25).
- W59. Scratch dry-run copy: scratchpad `towerdry/` is a git repo (`4d88e9b` base: `frontend/`,
  `src/`, `tests/` copied from HEAD with `node_modules`; `e779816` adds `tests/fixtures/heatmap`).
  The first baseline there exited 1 because `bkh2.test.ts` and `fetchHeatmapHistory.test.ts` read
  `<repo>/tests/fixtures/heatmap/bkh2_golden.bin`, so the frontend suite reads two paths outside
  `frontend/`: `tests/fixtures/heatmap/` and `src/booksmart/websocket/serializers.py` (W53). With
  the fixtures present the baseline passed: `titles.mjs` on the report prints `before=2697
  after=2697 ... not-passed-before=0 ... IDENTICAL`, 123,259 ms wall. A cold single vitest file in
  that fresh copy took 24,512 ms, which confirms W45's warm-up rule.
- W60. DECISION, `tasks/tower-plan/apply-edits.mjs`: every find/replace, create, copy, move and
  delete in a brief is written as a block inside the brief itself, and the implementer applies a
  step with `node tasks/tower-plan/apply-edits.mjs <brief> <step>`. The script checks every find
  occurs exactly once (after matching the file's line endings) before it writes anything, applies
  the step, stages the paths, and ends with one `APPLY` line. Why: 361 of 489 files are CRLF
  (W10) and Cline's replace tool is unmeasured on them; a weak model transcribing 30 edits is the
  likeliest failure; and the dry run then validates the brief itself, not a copy of it. Rejected:
  prose find/replace applied by the model's own edit tool (both risks above), and a JSON edit file
  beside each brief (a second copy of the text a reviewer reads, which can drift from it).
- W61. Supersedes W57's guard: the P0 edit to `theme/uiScale.cssContract.test.ts` changes only the
  roots the sweep walks and where `rootTokens` reads `tokens.css`, and adds no assertion, so P0
  edits no assert (TD13). TD10's "each walk asserts it found at least one file" lands in P1, in
  the commit that adds Tower's root. Without the P0 edit the sweep fails loudly (the four
  `theme/base.css` EXEMPT keys go missing), so nothing passes silently in between.
- W62. DECISION, `tasks/tower-plan/commit-step.mjs <brief> <step>`: the commit message sits in the
  brief under `#### <step> COMMIT` in a message block; the script prints the staged paths, runs
  `git commit -F <temp file>` with the hooks, and ends with `COMMIT <step> ok sha= files=`. Why:
  Cline's shell is not known, a multi-line `-m` loses its wrapping, and `commit_msg_check.py`
  refuses a body line past 72 (`scripts/hooks/commit_msg_check.py:28-31`, `:129-131`).
  `kit-move.mjs` now stages the files it edits, and gained `docs <file>`, which repoints every
  `frontend/<from>` path a document cites (for `frontend/DESIGN.md`), with a lookahead so
  `theme/uiScale.ts` never matches inside `theme/uiScale.cssContract.test.ts`.
- W63. U01 dry run on scratch (2026-09-25, after W59's baseline). Step A: `apply-edits` `--check`
  103 ms, apply 249 ms, `APPLY A ok ops=9 files-written=6 moved=2 deleted=0`; staged R, A and four
  M (git reads the new `topics.ts` as a modify, `sectionTopics.ts` as an add); the five-file vitest
  check `Tests  42 passed (42)` in 10,450 ms; the six-file eslint check TIMED OUT at 25,000 ms cold
  and took 2,889 ms on the rerun (so the orchestrator's warm-up runs eslint as well as vitest); the
  grep printed one match; the commit with hooks took 1,253 ms. Step B: 17 tests in 7,704 ms, eslint
  2,201 ms, committed. Step C: 44 tests in 4,151 ms, eslint 2,309 ms, grep `matches=0`, committed.
  `node node_modules/typescript/bin/tsc -b` after C: exit 0 in 10,153 ms (incremental, with the
  build info copied from the main tree).
- W64. U02 dry run: `APPLY P ok ops=7 files-written=5`; the two-file vitest check printed
  `|terminal|` on each file line and `Tests  11 passed (11)` in 7,794 ms, so `projects` with
  `extends: true` loads; eslint on the four config and source files exit 0 in 2,286 ms. Planted
  failure, uncommitted: `frontend/src/app/zzplant.ts` importing `'../../packages/kit/src/lib/guard'`
  made eslint print `no-restricted-imports` with the TD2 message, exit 1. W50's pattern for an
  `@booksmart/tower` alias is dropped: no such alias exists, so the rule would guard nothing.
- W65. P0a gate on scratch at `75beb1e` (2026-09-25): the full vitest run with `projects` exit 0 in
  136,050 ms, and `titles.mjs titles-before.json titles-p0a.json` printed `before=2697 after=2697
  missing=0 added=0 ... IDENTICAL`, so the project split changes no title (the reporter keys a
  title by file path and name, not by project label). `tsc -b` after P0a: exit 0 in 10,153 ms.
  Briefs written and dry-run so far: `U00-rules.md`, `U01-inversions.md`, `U02-p0a-config.md`;
  helpers `apply-edits.mjs`, `commit-step.mjs`.
- W66. DECISION: U03 is one dispatch for layers L0 to L5 plus step D (DESIGN.md), seven commits.
  The orchestrator then gates each commit (tsc, full suite with titles, lint, knip) by checking out
  its sha in the worktree. Why: the dry run executed every layer end to end, each layer's checks
  run in 3.5 to 10.5 s, and six dispatches would multiply the classifier-refusal and leg-startup
  risk for no extra safety, since a layer's STOP already halts the leg before the next move.
  Rejected: one dispatch per layer (six times the dispatch risk); one commit for the whole move (a
  failing gate could not be bisected to a layer).
- W67. Supersedes W32's and W49's `packages/kit/src/env.d.ts`: the kit gets NO env declaration.
  vite/client declares `ImportMetaEnv extends Record<ImportMetaEnvFallbackKey, any>`
  (`frontend/node_modules/vite/types/importMeta.d.ts:11-14`), so an undeclared key is `any` in the
  kit program and compiles, while every app program (the terminal's `src/vite-env.d.ts`, Tower's
  own in P1) checks the same kit files under its typed keys. The kit reads only `VITE_USE_MOCK`
  and `VITE_WS_URL` (grep `import\.meta\.env\.\w+`, 2026-09-25). Rejected: a kit copy of the
  declaration, a second statement of the env that can drift from the apps'.
- W68. U03 dry run on scratch (2026-09-25, from `aea0ee5` = U01 and U02 plus the tools): every
  layer applied, verified and committed with hooks. Last lines: L0 `moved=29 files-edited=175
  specifiers=295`, L1 `36/179/262`, L2 `16/120/175`, L3 `9/75/113`, L4 `11/79/119`, L5 `9/18/40`,
  each followed by `VERIFY files=465 specifiers=1831 unresolved=0 boundary=0`; `kit-move` apply
  took 4.6 to 6.2 s, a dry run 1.7 to 1.8 s. Commits: L0 209 files (29 R, 1 A, 179 M, hooks
  11,347 ms), L1 192, L2 124, L3 75, L4 81, L5 19, D 1 (`replaced=32`). Per-layer vitest checks
  3,544 to 10,496 ms. `src/app/router.test.tsx` in the L5 check pushed it to 22,939 ms, so it was
  dropped (the orchestrator's full suite covers it). `eslint packages/kit/src` 3.1 to 4.8 s through
  L4 and 10.1 to 12.2 s at L5; from L2 on it prints exactly the baseline RangePicker error. `tsc
  -b` after L0: exit 0 in 11,175 ms; a planted type error in an unimported kit file
  (`packages/kit/src/zzplant.ts`) failed `tsc -b` with TS2322 and passed again once removed, so
  `tsconfig.kit.json` is load-bearing. Vitest prints Node's `--localstorage-file` warning pair on
  each worker; `U00-rules.md` now names it as expected noise.
- W69. Correction to W34's "no kit path contains intel": true of file PATHS after L5, but three kit
  files still mention Intel in comments (`store/signals.ts:3,114,115`,
  `services/mock/history.ts:96,103`, `services/datasource/connectionGate.ts:12`, W41), and the
  design's P3 exit (`tasks/tower-design-2026-09-11.md:387`) greps `frontend/packages` for content.
  So the P3 removal unit rewords those comments; U03 carries no content grep.
- W70. P0 exit gates on scratch at `dcae094` (U03's last commit), 2026-09-25: `tsc -b` exit 0 in
  19,448 ms; the full vitest run exit 0 in 206,167 ms and `titles.mjs` printed `before=2697
  after=2697 missing=0 added=0 duplicates-before=0 duplicates-after=0 not-passed-before=0
  not-passed-after=0 IDENTICAL`; `npm run lint` exit 1 in 29,214 ms with exactly W20's 8 errors,
  RangePicker's now at `packages/kit/src/components/RangePicker.tsx:20:17`; `npm run knip` exit 1
  in 17,811 ms with W20's sets (1 file, 23 exports, 7 types, 1 hint), `LargeTradeFtEvent` now at
  `packages/kit/src/types/events.ts:352:18`. Planted boundary failures, uncommitted and removed:
  `packages/kit/src/plantA.ts` importing `'../../../src/features/intel/format'` and
  `src/plantB.ts` importing `'../packages/kit/src/theme/tokens'` each gave one
  `no-restricted-imports` error with its TD2 message, `CHECK eslint exit=1 ms=2914`. 48 files
  remain under `frontend/src/features/intel` after P0 (24 tests).
- W71. P1 design, from sources read on scratch after P0 (not yet dry-run at this note). Tower's
  CASE and SPECS pages are a byte copy of the 48 files left under `frontend/src/features/intel` to
  `frontend/apps/tower/src/case/` (`features/intel/specialists` to `case/specialists`), so every
  relative import inside the copy still resolves and the copy commit is hash-verifiable. No Intel
  file imports `../` out of `features/intel` after P0 (grep on scratch), and the only route coupling
  is `specialists/IntelTabs.tsx` (links `/${product}/intel` and `/${product}/intel/specialists`)
  and `specialists/SpecialistsPage.tsx:90` (`<Navigate to="/gc/chart" replace />`). The adapt
  commits after the copy: IntelTabs links become `/${product}/case` and `/${product}/specialists`
  labelled CASE and SPECS; SpecialistsPage's redirect becomes `/gc/case`; strip titles `INTEL`
  and `INTEL · SPECIALISTS` become `CASE` and `SPECS`; the 20 declarations of W52 become
  `var(--fs6)`. Rejected: a `features/intel` mirror under Tower (keeps the retired name), and
  sibling `case/` and `specs/` directories (forces import edits inside the copy commit, which
  then can't be verified by hash).
- W72. The copy duplicates four of the eight lint errors (`SignalBoard.bias.test.tsx` x3,
  `useSignalRange.ts` x1), so the lint baseline is 12 from P1 until P3 removes the terminal copy,
  when it returns to 8. The lint set is stated per phase, never as exit 0.
- W73. Tower's shell (DECISION): its own `app/` with `main.tsx`, `TowerApp.tsx` (routes),
  `providers.tsx` (the terminal's DataSourceProvider minus SettingsSync, heat and sections),
  `TowerProductProvider.tsx` (HELLO facts seeded as the terminal does, `closes` set to `{}`,
  `section` from the route), `TowerShell.tsx` (top bar, rail, outlet, `useSignalFeed` mounted),
  and `tower.css` (its own `.shell`, `.main`, `.page`, `.dash`, `.grid`, rail and top-bar rules,
  labels at `var(--fs6)`). The rail follows the mockup's structure (`docs/tower-mockup.html:314-351`
  at `b3dceb55`): a `role="group"` with an `aria-label` per desk, CASE and SPECS NavLinks, and a
  bottom group holding TERMINAL as a plain `<a href="/{product}/chart">` (a full page load into the
  other app). No SETTINGS (W54), no theme toggle, no top-bar prices (W29). Tower's topics are
  `['KILLZONE_UPDATE','SIGNAL_CREATED','SIGNAL_UPDATED','MARKET_BRIEF']` for the active product
  only. Rejected: importing the terminal's providers (W13: four terminal concerns), and a kit
  shell shared by both apps (the two shells share nothing but the context types).
- W74. Tower's configs (DECISION, to be measured on scratch): `apps/tower/vite.config.ts` with
  `root` its own directory, `base: '/tower/'`, `publicDir` pointing at `frontend/public` (only
  `favicon.svg`, 132 bytes), the version read from `frontend/package.json`, the same `define`, the
  same `/ws` proxy, the kit alias, `server.port 5174` with `strictPort`; `apps/tower/index.html`
  titled `BookSmart Tower` (W38); `frontend/tsconfig.tower.json` as a copy of the app options with
  its own build-info file and `include ["apps/tower/src", "packages/kit/src/test/setup.ts"]`,
  referenced from `tsconfig.json`; `tsconfig.node.json`'s `include` gains
  `apps/tower/vite.config.ts` (a small TD3 departure; rejected a separate Tower node tsconfig, a
  second copy of four options for one file); `apps/tower/src/vite-env.d.ts` a byte copy of the
  terminal's. Vitest gains a `tower` project; ESLint gains the Tower boundary block and ignores
  `apps/tower/dist*`; knip gains the Tower glob.
- W75. Headless scripts before and after P0, on scratch, 2026-09-25 (each `node scripts/<name>` from
  `frontend/`, log per script in scratchpad `headless-p0/` and `headless-pre/`). At `dcae094`
  (after U03) 13 of 20 exit 0: check 10,028 ms, g8 6,322, golden 5,527, heatmap 93,189, p13
  23,831, p15 12,158, p3 13,050, p5 26,309, p6 29,278, p8 27,679, p9 20,396, p-overlay 8,748, u3
  16,857. Seven exit 1: p12, p14, p4b, p7, p-flow, u2, uiscale. The same seven run at `4d88e9b`
  (the unchanged copy of HEAD, before P0) also exit 1, and each log is identical line for line to
  its post-P0 log, except p-flow's clock stamp (`AS OF FRI 18:55 UTC` against `19:01 UTC`). So the
  seven are **pre-existing failures, not P0 regressions**: stale selectors (`#m-reactions`, the
  `Chart text size` seg, `.rt-mark`, `.spc-conf`), a count that changed (p12 wants 6 fusion pips;
  `FusionStrip.test.tsx:50` pins 4), and a stamp format (p-flow wants `AS OF HH:MM UTC`, the strip
  now prints `AS OF FRI 18:55 UTC`). DECISION: P0's headless gate is "the same 13 pass, and each of
  the seven prints the same failed-assertion lines as the pre-P0 run". The seven are outside Tower's
  scope except p12, whose Intel surface moves to `headless-tower.mjs` in P1 (W80); the rest are an
  orchestrator work-inventory row, not a Tower unit.
- W76. DECISION, P1 keeps the copied file and symbol names (`IntelPage.tsx`, `IntelTabs.tsx`,
  `intel.css`, the `.spc-*` and `#m-*` ids). Only what a trader sees or navigates changes in P1:
  the tab labels and links, the strip titles, the redirect, and the 20 sizes. P5's redesign
  replaces these pages whole. Rejected: renaming about 20 files and their symbols in P1, which
  changes no behaviour and makes the copy commit's successor a rename diff nobody can review
  against the terminal original.
- W77. No existing test asserts the Intel tab labels, their links, the strip titles or the
  specialists redirect (grep over `features/intel` for `INTEL`, `SPECIALISTS`, `/intel`,
  `Navigate`, 2026-09-25: `SpecialistsPage.test.tsx` mounts at `/gc/intel/specialists` and asserts
  the dashboard's modules only; `IntelPage.summary.test.tsx` asserts summary chips). So P1's
  adapt has nothing to break and its red commit is new tests in `apps/tower/src/app/`. The CSS
  adapt changes only sizes, which AGENTS.md exempts from red-first as pure presentation; a grep
  that must print `matches=0` checks it.
- W78. DECISION, Tower's providers. `apps/tower/src/app/providers.tsx` holds `Providers` (the
  terminal's `ThemeBoot` plus `ToastProvider`, rewritten from `app/providers.tsx:21-41`) and
  `TowerDataSourceProvider` (the terminal's `:49-155` minus the boot section, the heat opt-in,
  `SettingsSync`, and `heatMailboxes`). `TowerProductProvider` resolves `active` from
  `params.product` through `routeProduct`, sets `section` to `params.page`, replaces the active
  product's topics with Tower's four, seeds HELLO facts as `ProductProvider.tsx:86-125` does
  (facts only, no daily closes), and provides `closes: {}`: no Intel file reads `closes` (grep
  `closes` over `features/intel`: only the test fixture `SpecialistsPage.test.tsx:65`). Only the
  active product is connected, so Tower opens one socket. Routes: `/:product/:page` through one
  `PageRoute` that looks the slug up in `apps/tower/src/app/pages.ts` and sends an unknown product
  or page to `/gc/case`; `/` goes to `/gc/case`.
- W79. Correction to W65's parenthesis: `titles.mjs` keys a test by the report's `fullName`
  (ancestor titles plus title, `tasks/tower-plan/titles.mjs:17`), with no file path, which is why
  P0's moves left every key unchanged. So P1's copy repeats 238 full names and a whole-suite
  comparison would print `duplicates-after=238 ... DIFFERENT`. DECISION: from P1 the orchestrator
  makes the title report with `--project terminal --project kit` and compares it with the P0
  report (it must print `IDENTICAL`), and runs `--project tower` as its own pass that must pass
  every test. Whether vitest 3.2.7 accepts `--project` twice is measured at U04's dry run.
- W80. `headless-tower.mjs` carries p12's Intel assertions that pass on the base (26 of 28, W75),
  with routes and labels adapted, restates the fusion pip count as 4 (the count
  `FusionStrip.test.tsx:50` pins), and leaves out "a confidence bar renders", because no file under
  `frontend/src` names `.spc-conf` (grep 2026-09-25). The Intel parts of p3, p9, p13, p15 and u3,
  which pass on the base, join it in P3 when those scripts lose them (TD11).
- W81. Supersedes W74's "the version read from `frontend/package.json`, the same `define`" and its
  "`vite-env.d.ts` a byte copy": Tower's `vite.config.ts` has no `define` and reads no
  `package.json`, because only the terminal's `SettingsPage.tsx:337` reads `__APP_VERSION__` (W32)
  and nothing Tower or the kit compiles would use it. Tower's `apps/tower/src/vite-env.d.ts` is a
  CREATE holding the `vite/client` reference and `ImportMetaEnv` with `VITE_USE_MOCK`,
  `VITE_WS_URL` and `VITE_MOCK_DEMO_MODE`, and no `__APP_VERSION__`. The Vitest root `define` still
  reaches the `tower` project through `extends: true` (W18); it's harmless there. Listed as
  Departure 12.
- W82. Headless scripts start Vite from the `frontend/` they sit in, on a fixed port with
  `--strictPort` (`headless-p12.mjs:16-33`: `HEADLESS_PORT` default 5199, `cwd: root`,
  `VITE_USE_MOCK=true`), and launch Playwright's Chromium from `D:/pw-browsers` (`:13`). So a
  worktree run needs only that worktree's `node_modules`, and two runs collide only on the same
  port. That is the evidence for Departure 11.
- W83. DESIGN.md says "There are no spacing tokens. Spacing is `px` geometry and does not scale"
  (`frontend/DESIGN.md:136-138`), and `tokens.css:79-81` defines only the six font sizes, five
  radii and four motion durations beside the colours. DECISION for Tower's own CSS: every colour,
  font size, radius, shadow and duration is a token (`var(--...)`), and spacing and track sizes are
  `px` as in the terminal's `shell.css`. That is what TD10's "no literal values" can mean here.
- W84. DECISION, Tower's rail per phase, following `docs/tower-mockup.html:329-351` (`b3dceb55`):
  `nav.tw-rail` with `aria-label="Tower pages"`; one `div role="group"` per desk that has a built
  page, with its `aria-label`; a `tw-rhr` hairline between groups; a flex spacer; then an unlabelled
  bottom group with TERMINAL, a plain `<a>` to `/${active}/chart` (a full page load into the other
  app, which is what a same-tab link between two SPAs is). P1's rail is the "Discretionary desk"
  group (CASE, SPECS) and TERMINAL; P6 adds a "Both desks" group holding MONITOR. The rail is
  built from `apps/tower/src/app/pages.ts`, so P6 adds MONITOR by adding one entry.
- W85. DECISION, Tower's top bar: the brand `BOOKSMART · TOWER`, the crumb `<desk> / <LABEL>` of the
  current page, one link per routable product to the same page for that product, and the active
  product's connection state as a word (5.2 item 3: a connected socket takes the ink, a
  disconnected one `--warn`, each with its word). No prices (W29), no theme control (W54), no
  clock. Rejected: the terminal's `StatusDot`, which is a terminal file and a coloured dot.
- W86. DECISION, the integration branch. The orchestrator creates `tower/integration` from `main`
  once, after the plan commit. Each unit's worktree is a new branch `tower/uNN` from
  `tower/integration`. After a unit passes its orchestrator gates, `git merge-base --is-ancestor
  tower/integration tower/uNN` must exit 0, and then `git branch -f tower/integration tower/uNN`
  moves the integration branch forward without a merge commit. After a batch lands on `main`
  through TD14, `git branch -f tower/integration main` restarts it from what landed. Rejected:
  merge commits on the integration branch (TD14 lands a range with `format-patch`, which skips
  merges), and one long worktree for every unit (an interrupted leg would leave half a unit in the
  next unit's tree).
- W87. DECISION, P5's briefs are not written in this revision. G1 is unruled, and the design
  (`:338-339`) sends the `improve-ui` and `fixing-accessibility` passes' fixes to the implementer after
  P1 and after P6, so Tower's CASE and SPECS files will change between now and P5 in ways nothing
  can predict. A brief's find text written today would not match them. The unit map still names
  P5's four units and what each covers, from design `:389` and 5.1 to 5.3.
- W88. DECISION, `check.mjs` gains a `clean` kind: `git status --porcelain --untracked-files=no`,
  each line printed, then `CHECK clean exit=0 lines=<n> ms=<t>`. The mutation steps of U11 and U13
  end with it, so "the mutant was reverted" is a count, not an empty output.
- W89. DECISION, `frontend/package.json` gains `"headless:tower": "node scripts/headless-tower.mjs"`
  beside the other `headless:*` scripts. knip treats a file named by a `package.json` script as an
  entry, which is why the twenty `headless-*.mjs` files aren't reported and
  `scripts/headless-uiscale.mjs`, which has no script, is the one unused file (W20).
- W90. Correction: six design citations in this file were HEAD line numbers (`934c4a12` added three
  lines above section 3), not `0eba24bb`'s. Re-read at `0eba24bb` with `git show` and corrected in
  place: the phase table is `:382-391` (P0 `:384`, P3 `:387`, P5 `:389`), TD12's "main tree"
  sentence `:355`, the row 16 note `:393-394`, the UI passes `:338-339`. Departure 1's `:716`, `:769`
  and `:168` were already `0eba24bb` lines. Design text is quoted from `0eba24bb` throughout.

Run 2 (the second planner, from `e27ca434`; main-tree HEAD `67081e5a` throughout, with only docs
and task files changed since `e27ca434`). Scratch `towerdry/` gained `859bfa0`, the main tree's `U00-rules.md`
and `U03-kit-move.md` (the scratch copies were older), on top of `fe01372`.

- W91. U04 dry run on scratch branch `run2-u04` from `859bfa0`, 2026-09-25. Step C: `apply-edits`
  227 ms, `APPLY C ok ops=48 files-written=48`; every copied blob equals its source blob
  (`git ls-tree` per path, 0 mismatches); commit with hooks 3,649 ms (`a075eba`). Step K:
  `APPLY K ok ops=5 files-written=4`; group 1 (11 files) `Tests  129 passed (129)` in 11,170 to
  15,084 ms warm, and TIMED OUT at 25,000 ms on the first run after the tree sat idle about an hour;
  group 2 (11 files) `Tests  88 passed (88)` in 16,300 ms; eslint on the two configs TIMED OUT cold,
  then 6,257 and 2,512 ms (W45's warm-up rule, again); committed `ffd05a5`. Step R: the red run
  printed `FAIL  |tower| apps/tower/src/app/TowerApp.test.tsx`, `Error: Failed to resolve import
  "./TowerApp" from "apps/tower/src/app/TowerApp.test.tsx". Does the file exist?`, `Test Files  1
  failed (1)`, `Tests  no tests`, exit 1, in 3,700 to 4,800 ms. Step G: the first green run failed
  two tests with "Found multiple elements with the role banner": a copied page's ModuleCard
  `<header>` is a banner in jsdom. Fix, now in the brief: the top bar carries
  `aria-label="BookSmart Tower"` and the test finds the banner by that name (`topBar()`). After it,
  `Tests  9 passed (9)` in about 12,000 ms, eslint on `apps/tower/src/app` exit 0 in 7,400 ms.
  Step E (rerun after W92): eslint 2,811 ms, vitest 9 passed in 7,541 ms, `COMMIT E ok sha=61fd7f6
  files=7`. Vitest prints a `stderr |` block with `[specialists] query failed` in the
  SpecialistsPage copy (`message: 'ws cold start'`, on purpose) and, sometimes, in TowerApp's
  tests (`MockDataSource disposed`, a query landing after unmount); the brief names both as noise.
- W92. Supersedes W51's "and Tower's `index.html` entry" and the first U04 draft's E.6. With
  `"entry": ["src/main.tsx", "apps/tower/src/main.tsx"]` knip printed W20's issue sets but
  `Configuration hints (3)`: the react-markdown hint plus "Remove redundant entry pattern" for both
  entries. Without the `entry` line it printed exactly W20's sets (1 file, 23 exports, 7 types, 1
  hint) and no `apps/tower` file is reported unused, so knip reaches Tower's entry on its own.
  DECISION: E.6 adds only the `apps/tower/src/**/*.{ts,tsx}` project glob. knip took 14,067 ms
  cold and 2,344 to 2,515 ms warm.
- W93. U04's orchestrator gates on scratch (tsc and lint at `a77163f`, the first E commit, whose
  only difference from `61fd7f6` is the `entry` line in `knip.json`; the rest at `61fd7f6`):
  `node node_modules/typescript/bin/tsc -b` exit 0 in 29,062 ms; a planted
  `apps/tower/src/zzplant.ts` type error failed it with TS2322 in 24,859 ms and it passed again once
  removed, so `tsconfig.tower.json` is load-bearing; `eslint .` exit 1 in 35,862 ms with exactly 12
  errors, W20's 8 plus `apps/tower/src/case/SignalBoard.bias.test.tsx:125,136,137` and
  `apps/tower/src/case/useSignalRange.ts:117` (W72); `run-knip.mjs` exit 1 with W20's sets (W92);
  `node node_modules/vite/bin/vite.js build --config apps/tower/vite.config.ts` exit 0 in 2,118 ms,
  and `apps/tower/dist/index.html` holds `<title>BookSmart Tower</title>` with every asset under
  `/tower/assets/`; `vitest run --project terminal --project kit --reporter=json` exit 0 in
  202,697 ms, and `titles.mjs titles-p0.json titles-u04-tk.json` printed `before=2697 after=2697
  missing=0 added=0 duplicates-before=0 duplicates-after=0 not-passed-before=0 not-passed-after=0
  IDENTICAL`, which settles W79: vitest 3.2.7 takes `--project` twice; `--project tower` exit 0 in
  28,206 ms with 226 tests passed (129 + 88 + 9). The build's `apps/tower/dist` is in scratch only.
- W94. The STATUS block sat inside the CONTRACT block. `scripts/contract_freeze.py:37-60` takes the
  block from `## CONTRACT` to the next `#` or `##` heading, fenced lines included, so once the
  block carries a FROZEN date the pre-commit hook would refuse every STATUS update. Moved to the top
  of the file, above `## CONTRACT`.

Run 3 (the third planner: run 2's session, continued from disk after a context compaction).

- W95. PowerShell answered `git rev-parse HEAD` = `a04532e9bb15eae919d69547e75daf9902bb77f6` at
  2026-09-25T21:30:06Z; Bash returned empty on the same command (not trusted). `git log --oneline
  0eba24bb..HEAD -- frontend src tests scripts deploy alembic AGENTS.md .gitignore` still prints only
  `7e19b7c2`, and `git status --short` over those paths counts 0, so PR1 holds at `a04532e9`.
- W96. U05's first red draft asserted with `getByRole` and `findByRole` on the missing "Page tabs"
  navigation. A failing `getByRole` prints every accessible role and the whole DOM, 4,311 lines in
  7,429 ms; two other runs took 20,589 ms and TIMED OUT at 25,000 ms, because each failing `findBy*`
  waits the kit's `asyncUtilTimeout` of 4,000 ms (`packages/kit/src/test/setup.ts:9`) before it
  throws. DECISION, for every red test from U05 on: wait once, with `findBy*`, on something that is
  there (Tower's rail), then look for what is missing with `queryBy*` and fail with a thrown `Error`
  naming it, or with `expect(x, '<what should hold>').not.toBeNull()`. The red run then printed 75
  lines in 5,884 ms (scratch `u05-r4.txt`).
- W97. `U00-rules.md:31-33` makes any line the Expect doesn't name that reports a failure (`×`,
  `FAIL`, `Error`, `error`, `problem`, `failed`) a STOP. A red Vitest run repeats each failure in a
  `Failed Tests N` section (`FAIL  |<project>| ...` headings, `Error:` or `AssertionError:` lines),
  and the copied SpecialistsPage logs a `stderr |` block holding `name: 'Error'`: `message: 'ws cold
  start'` on purpose in its own test, and `message: 'MockDataSource disposed'` sometimes, when a query
  lands after a test unmounted the page. So every Expect from U05 on names these blocks and says which
  may be absent.
- W98. U05 dry run on scratch branch `run2-u05` from `61fd7f6`, 2026-09-25, every step applied from
  the brief by `apply-edits.mjs` and committed with the hooks. R `8759a0a`: the red run of W96. G
  `6d196a2`: `APPLY G ok ops=9`, three files; `casePages` plus `TowerApp` 13 passed in 7,357 ms,
  SpecialistsPage plus `IntelPage.summary` 6 passed in 5,436 ms, eslint on the four files 6,973 ms
  (reruns 6,517 and 2,483 ms). G.4's first find left an orphan docstring line (` * modules; a 1s
  clock advances the brief-age labels.`), so its find now ends on that line and G was redone from
  `8759a0a`. S `fb594e3`: `APPLY S ok ops=21 files-written=2`; `git grep "font-size:
  *0\.(5|4375|46875)rem" frontend/apps` matches=0, and `font-size: var\(--fs6\)` under
  `apps/tower/src/case` matches=25 (the 20 new ones and the 5 intel.css already had). T `321ccd7`:
  `uiScale.cssContract.test.ts` 6 passed in 2,857 ms, eslint 1,941 ms. H `be3a108`: `APPLY H ok
  ops=2 files-written=2`; the applied script equals the scratchpad draft `headless-tower.draft.mjs`
  (`git diff --no-index` exit 0); eslint 1,799 ms; the `package.json` grep matches=1.
- W99. `headless-tower.mjs` (DECISION): p12's structure (`headless-p12.mjs`) on port 5230, which no
  other script takes (grep of `frontend/scripts` for `5[12]nn`: 5188, 5197 to 5199, 5201 to 5204,
  5213 to 5215, 5220, 5221, 5231), started with `vite --config apps/tower/vite.config.ts --port 5230
  --strictPort` and `VITE_USE_MOCK=true`. 43 checks: the shell (root redirect, title, rail, crumb,
  TERMINAL's href), CASE (strip, modules, tabs), SPECS (W80's p12 checks with 4 fusion pips and no
  `.spc-conf`, time-travel, RANGE, the empty state), the tabs both ways, and the product switch.
  First run 42 passed, 1 failed ("TERMINAL follows the product", scratch `u05-h1.txt`): the URL
  changes before the shell re-renders, so the check now waits for
  `.tw-products a[aria-current="page"][href="/tower/es/specialists"]` first. Then `TOWER HEADLESS
  passed=43 failed=0 console-errors=0` in 9,731 ms, and 10,680 ms from the committed `be3a108`.
- W100. Vite's `cacheDir` is `frontend/node_modules/.vite` for both apps, so each re-optimizes its
  dependencies at start after the other ran (the configHash in `_metadata.json` went `99eefd0e` to
  `da940165`). Scratchpad `probe-cachedir.mjs` ran the terminal on 5232 and Tower on 5233 at the same
  time: 0 console or page errors over 4 loads. DECISION: no `cacheDir` change in Tower's
  `vite.config.ts`; the cost is a re-optimize of a few seconds, which the 10,680 ms above includes.
- W101. U05's orchestrator gates on scratch at `be3a108`, 2026-09-25: `tsc -b` exit 0 in 18,495 ms;
  `--project tower` exit 0 in 24,059 ms, `Test Files  24 passed (24)`, `Tests  230 passed (230)`;
  `eslint .` exit 1 in 25,457 ms with exactly W93's 12 errors, none in a file U05 touched;
  `run-knip.mjs` exit 1 in 15,149 ms with W20's sets and no `apps/tower` file and no
  `headless-tower.mjs` among the unused; `headless-tower.mjs` 43/0/0 (W99), and its four PNGs show
  both pages rendered in both themes; the CONTRACT grep `git grep -n -E "font-size:
  *0\.(5|4375|46875)rem" -- frontend/apps` exit 1 with no line; `vitest run --project terminal
  --project kit --reporter=json` exit 0 in 135,878 ms, and `titles.mjs titles-p0.json
  titles-u05-tk.json` printed `before=2697 after=2697 missing=0 added=0 duplicates-before=0
  duplicates-after=0 not-passed-before=0 not-passed-after=0 IDENTICAL`. So T's guard, which sits
  inside an existing `it`, changes no title.
- W102. Mutations of step T's sweep on scratch at `be3a108`, each reverted and `check.mjs clean`
  printing `lines=0` after: a `.zz-mutant { font-size: 10px; }` rule appended to Tower's
  `intel.css` fails the sweep (`+ "case/intel.css :: .zz-mutant"`, exit 1, 2,819 ms); the same plant
  with `CSS_ROOTS = [SRC, KIT_SRC]` passes 6 of 6, so the Tower root is what catches it; with
  `TOWER_SRC` pointed at `packages/kit/src/test`, which exists and holds no stylesheet, the guard
  fails (`stylesheets under packages\kit\src\test: expected 0 to be greater than 0`, 2,481 ms). A
  root that doesn't exist fails earlier, with `ENOENT` from `readdirSync`.
- W103. INCIDENT, this run, 2026-09-25T21:36:26Z. The first attempt at W102's second and third
  mutants used `[IO.File]::ReadAllText`/`WriteAllText` with a relative path after `Set-Location` to
  scratch. .NET resolves a relative path against the process's current directory, which was the
  MAIN tree (`[Environment]::CurrentDirectory` printed it), not PowerShell's location. The
  replacement text isn't in the main tree's file, so the write put the same content back into
  `frontend/src/theme/uiScale.cssContract.test.ts` in the main tree: `git hash-object` on it equals
  `HEAD:` (`c985e848`), `git status` prints nothing for it, and only its mtime moved (to 21:36:26Z).
  No byte changed, but it was a write outside this run's scope. Both mutants were rerun with
  absolute paths (W102). Rule for the rest of this run and for any brief: every `[IO.File]` call
  takes an absolute path.
- W104. CORRECTION to W36: `scripts/deploy.ps1` is 723 lines, not 719 (`(Get-Content).Count` 723
  and 723 LF bytes on the main tree, 2026-09-25; last changed `7cf0ca7f`). W36's line anchors were
  re-read this run and hold. After U06's G it is 775 lines.
- W105. U06 step R (DECISION): the harness that runs one `deploy.ps1` function is a committed file,
  `tests/scripts/deploy_function.ps1`, rather than text the test writes into each tmp tree, because
  two orchestrator gates reuse it (Build-Spa, and Test-TowerEdge on the live edge). It parses
  `deploy.ps1` with `Parser::ParseFile`, dot-sources each function and each assignment that holds
  no command, stops at the first other statement (`if ($Rollback)`), then calls the function
  named. It resolves `-Deploy` to an absolute path first (W103). Rejected: making `deploy.ps1`
  dot-sourceable (a change to a deploy path for a test's sake, and its top level runs the deploy).
  Red from the brief on scratch: `u06-r3.txt`, `FF.FF.`, 4 failed, 2 passed, 4,453 ms, 39 lines
  (cold `u06-r1.txt` 16,489 ms, warm `u06-r2.txt` 4,417 ms, from the drafts); the edge test's
  collection 1,999 ms; ruff 192 ms. R committed through commit-step as `2c0069c`; the hook printed
  ruff's `All checks passed!`.
- W106. U06 step G's shape (DECISIONS). Caddy: `redir /tower /tower/ 308` and `handle /tower/*`
  with `uri strip_prefix /tower`, `root * /srv/tower-ui`, `try_files {path} /index.html`,
  `file_server`, between the `/ws` handles and the catch-all, as TD5 writes it (design `:277-290`).
  Rejected: `handle_path`, which the design rejects so both blocks are one directive. deploy.ps1: a
  `$Spas` table of hashtables, the shape `$Services` already has, looped by `Build-Spa`,
  `Swap-SpaDist` and `Restore-SpaDist`. Rejected: a copy of each function per app (twice the code),
  and one per-app swap called twice (it can't check every build before any app moves).
  `npm run $spa.Script -- --outDir dist.next --emptyOutDir` works inside a function through
  `npm.ps1` (scratchpad `npmprobe/`), and Vite's `--outDir` is relative to the app's root, so
  Tower's lands in `frontend/apps/tower/dist.next`. `Swap-SpaDist` checks every `dist.next` before
  any move, so a missing Tower build leaves the terminal as it was. `Restore-SpaDist` skips an app
  with no rollback (`continue`) and restores the rest: at the first deploy Tower has no previous
  build, and a health-gate rollback then must still restore the terminal (Tower stays on its new
  build, which reads only topics that exist today).
- W107. U06's Tower smoke (DECISIONS). `Test-TowerEdge` asks the host's caddy by name on the
  loopback, `curl.exe -s -k --max-time 10 --resolve <domain>:443:127.0.0.1`, for `/tower/` and
  `/tower/gc/case` (the body must hold `<title>BookSmart Tower</title>`, because `/tower/` answers
  200 today with the terminal's page, PR40) and `/tower` (`%{http_code} %{redirect_url}` must match
  `^308 .*/tower/$`). It runs after the caddy edge check and is advisory like it: a failure prints
  `TOWER SMOKE FAILED: ...` and the deploy goes on. Rejected: a blocking smoke that rolls back,
  because `-Rollback` is stack-wide (images and both apps) and TD6 names no rollback on a smoke
  failure (design `:304-305`); the operator decides (U06 gate 12). Rejected: an in-container
  `wget` like the caddy check's, because the host's `curl.exe` reaches the site by its name and was
  measured on both paths, and the in-container form was not measured. Rejected: a port parameter
  for testability (configuration nobody asked for; the pass path was measured through a
  text-substituted copy, W109). Rejected: a terminal path in this smoke; U07 adds it (RK3), and U06
  gate 11 checks `/` once by hand.
- W108. U06 G measured on scratch, 2026-09-25. G re-applied from the brief on `2c0069c`:
  twelve `OP` lines, `APPLY G ok ops=12 files-written=5 moved=0 deleted=0`; medium 6 passed (3,871
  and 4,147 ms); greps 33 to 49 ms; commit-step `7ffede9`, `5 files changed, 126 insertions(+), 60
  deletions(-)`, hook silent (no Python staged). Edge test at G 6 passed (5,283 ms staged, 3,742 ms
  committed), no `tower-edge-` container left. (The edge test ran here from `tests/e2e/` with `-m
  large`; that path is superseded by W114, which re-measured it at `tests/integration/`.) At R in a detached worktree (`git worktree add
  --detach`), 4 failed, 2 passed, 5,503 ms including the add and remove. `caddy validate` exit 0
  (813 and 829 ms, `Valid configuration`); `caddy adapt --validate` exit 0 in 709 ms, and its JSON
  puts the `/tower` `static_response` before `encode` and the `/tower/*` subroute before `/ws/es*`,
  `/ws/gc*`, `/ws/nq*` and the catch-all. Build-Spa through the harness: exit 0 in 60,425 ms
  (`npm ci` 25 s; Tower's Vite build 609 ms), `SPA build PASSED (frontend/dist.next and
  frontend/apps/tower/dist.next present).`, scratchpad `u06-buildspa.txt`; Tower's `dist.next`
  `index.html` holds the title and `/tower/assets/`; `git check-ignore -v` puts the two folders
  under `.gitignore:60` and `:62`; the main tree had no `dist.next` before or after.
  `.gitignore` is CRLF (571 CR, 571 LF), so a grep anchored with `$` found nothing (exit 1,
  matches=0): no brief anchors `$` in a grep over a CRLF file.
- W109. U06 smoke measured, 2026-09-25. Fail path on the live edge (GET only; `booksmart-caddy-1`
  `Up 6 hours`, publishing 80 and 443): three lines, `/tower/ did not serve Tower's page`,
  `/tower/gc/case did not serve Tower's page`, `/tower answered '200 ', not a 308 to /tower/`, 450
  ms. Control: the live `/tower/` body is 484 characters holding `<title>BookSmart
  Terminal</title>`. Pass path (scratchpad `u06-smoke-pass.ps1`): a throwaway caddy with
  `CADDY_DOMAIN=localhost` on `127.0.0.1:59975` to 443, the scratch Caddyfile, and the two real
  `dist.next` builds; the function's text taken from `deploy.ps1` with only the port substituted:
  0 failures in 117 ms, `/tower` answering `308 https://localhost:59975/tower/`, nothing left.
- W110. U06 mutations on scratch at `7ffede9` (scratchpad `u06-mutate.ps1`: exact-text mutation of
  the committed file, one pytest run, then `git checkout --`, safe because the fix is committed;
  status empty after each). M1 the swap's pre-check disabled (`if ($false) {`): 2 failed,
  `missing[terminal]` and `missing[tower]`. M2 restore's `continue` made `return`: 1 failed,
  `restore...[terminal]`. M3 the `redir` removed: `test_bare_tower_redirects_to_its_slash` fails.
  M4 the Tower mount removed: 3 failed (both Tower routes and the asset). M5 `uri strip_prefix`
  removed: the asset test fails. M6 Tower's `try_files` removed: `/tower/gc/case` fails. All six
  killed. (M3 to M6 ran the edge test from `tests/e2e/` with `-m large`; W115 reruns them at
  `tests/integration/`.)
- W111. U06 prose. Vale on `AGENTS.md` at R and at G (the main tree's `.vale.ini`, `--output
  line`): 3 alerts each, at `1:3`, `79:243`, `262:4`, 0 differences, so G adds none. The worktree
  can't run `vale_changed.py` as is: `.vale/styles/Google/` is ignored (`.gitignore:300`) and
  comes from `vale sync`. On the brief itself, `vale_changed.py` reports `Google.Headings` on the
  machine-read `#### X.n KIND` headings and on `Run step X` (U05 has 9 of the same; `apply-edits`
  reads those headings, so they stay), and one Oxford comma, fixed. U04 has one Oxford comma on a
  changed line (`:251`) and U05 five (`:10`, `:27`, `:138`, `:650`, `:651`). (All fixed in W116.)
- W112. Scratch for the backend units. The first full pytest on scratch at `7ffede9` errored at
  collection (24 errors, `ValueError: no session profile declares ...`, `u06-fullsuite.txt`) and
  ruff printed 3 I001 in files that import `signal_lab` (`u06-ruff.txt`), because scratch lacked
  `config/`, `skills/` and `signal_lab/`. The three (with `data/`) were extracted from `git archive a04532e9` into scratch, untracked; nothing
  was written under the main tree's `config/` or `skills/`.
- W113. Record placement (DECISION). The implementer never edits `docs/work-inventory.md`. The
  orchestrator allocates each `Dnnn` in the main tree, taking the next number immediately before
  the edit and committing the append path-scoped straight away (AGENTS.md, D241): at U04's copy
  commit, TD4's stopgap row (Intel exists twice; owner this plan; removal trigger the operator's
  confirmation at P2's exit; the copy sha), which the design asks for at that commit (design
  `:269-271`); and at each batch's landing, one row per phase in it that changes behaviour: P2
  (U06), P3 (U07, U08), P4 (U09 to U11) and P6 (U12 to U17). P0 and P1 change no runtime
  behaviour. The migration's number is RK6's, not a `Dnnn`. What the trader receives changes in P2
  and P3, which the design already decided.
- W114. U06's edge test moved from `tests/e2e/` to `tests/integration/` (DECISION; supersedes the
  path in W105, W108 and W110). The full run at `7ffede9` (`u06-fullsuite2.txt`, after W112's
  extraction) printed `1 failed, 8412 passed, 2 skipped, 32 deselected` in 241 s; ruff clean. The
  one failure was U06's: `tests/test_suite_sizes.py::TestTheDefaultRunExcludesLarge::
  test_nothing_else_under_e2e_is_deselected`, because a large test under `tests/e2e/` in a file
  outside `LIVE_STACK` is deselected by the default `-m "not large"` and the arm refuses that
  (`tests/test_suite_sizes.py:168-186`, PR75). The test now lives at
  `tests/integration/test_edge_routes.py`, medium by directory (300 s budget), so the default run
  collects it, and it skips when there is no Docker engine or when the pinned image isn't on the
  host (`docker image inspect` exit 1), because it never pulls. Rejected: adding it to
  `LIVE_STACK` (it needs no running stack, and the default gate would then never route a request
  through Tower's block); an explicit `@pytest.mark.medium` in `tests/e2e/` (the directory would
  then say large while the test says medium, and the e2e suite is what `-m large` is for).
  Scratch base 2: branch `run3-u06b` from `a0386aa`, with `config/`, `skills/` and `signal_lab/`
  from `git archive a04532e9` committed as `3a80ccd` (`--no-verify`, scratch only), so the backend
  units' dry runs start from a committed tree. The brief was re-applied from its file: R through
  commit-step `2ed33fa` (swap test red 4 failed, 2 passed, 3,678 ms; collect-only 6 tests, 1,903
  ms; ruff 104 ms; `3 files changed, 266 insertions(+)`, three `create mode 100644` lines); the
  edge test at R 4 failed, 2 passed, 4,176 ms. G through `apply-edits` and commit-step `ef3199a`
  (`APPLY G ok ops=12 files-written=5`; swap test 6 passed, 3,692 ms; greps 34 to 37 ms; `5 files
  changed, 126 insertions(+), 60 deletions(-)`); the edge test at G 6 passed, 3,621 ms; no
  `tower-edge-` container after either run.
- W115. U06 at `ef3199a`, 2026-09-25. Full run (`u06-fullsuite3.txt`): `8419 passed, 2 skipped, 26
  deselected, 242 warnings in 239.57s`, pytest exit 0, 245,714 ms with start-up; ruff `All checks
  passed!` in 393 ms (`u06-ruff3.txt`). Against W114's run at `7ffede9` (`1 failed, 8412 passed, 2
  skipped, 32 deselected`), the suite-size arm now passes and the six edge tests moved from
  deselected to passed (8412 + 1 + 6 = 8419; 32 - 6 = 26). M3 to M6 rerun at
  `tests/integration/test_edge_routes.py` with no marker (`u06-mutate.ps1`): M3 `redir` made a
  comment, `test_bare_tower_redirects_to_its_slash` fails (1 failed, 5 passed); M4 Tower's mount
  made a comment, both Tower routes and the asset test fail (3 failed, 3 passed); M5 `uri
  strip_prefix /tower` made a comment, the asset test fails (1 failed); M6 Tower's `try_files` made
  a comment (the find anchored on the `root * /srv/tower-ui` line above it, because the catch-all
  has the same `try_files` line), `[/tower/gc/case-tower]` fails (1 failed). Each reverted, `git
  status` empty, no `tower-edge-` container after. M1 and M2 touch only `deploy.ps1` and the swap
  test, which didn't move, so W110's results for them stand.
- W116. Prose, 2026-09-25. `python scripts/vale_changed.py` from the main tree (vale on `PATH`
  from `%APPDATA%\npm`, 913 ms) printed, besides headings, the Oxford-comma alerts in U04 (`:13`,
  `:144`, `:251`) and U05 (`:10`, `:27`, `:138`, `:650`, `:651`), seven in this plan on lines run 3
  changed, one `BookSmart.EnDash` in U06 (a code span broken across a line so a line began with
  `-- frontend`), `Google.Spacing` on the bare word `Google.Headings`, and `Google.LyHyphens` on a
  bare `apply-edits`. All fixed in wording only (commas added; U04 `:251` and plan PR13, PD15 and
  the run 2 note reworded, being clauses, not lists; the U06 span unbroken; the two names put in
  backticks). No line inside a `find`, `replace`, `file` or `message` block changed, so no dry run
  is affected. Rerun: `vale_changed: 26 on changed lines`, every one a `Google.Headings` alert on a
  heading holding an id or a product name (`Hosting (U06)`, `Run step R`, `#### R.1 CREATE ...`,
  `Tower`), which stay: `apply-edits` and `commit-step` read the `####` headings, and the others
  name ids. The plan's other Oxford-comma alerts are on lines committed before run 3 (`:30`,
  `:950`, `:985`, `:1072`), so forward-only adoption leaves them.
- W117. TO6 in Caddy (DECISION; departure 14). The design's block (`:690-696`) is a `route` holding
  the two `path_regexp` matchers and their `redir`s, justified by "Caddy's default directive order
  puts `route` ahead of every `handle`" (`:700-701`). Measured in the pinned image, 2026-09-25: with
  that block beside TD5's (after the Tower `handle`, before the catch-all; scratchpad
  `u07-design\Caddyfile`), `caddy adapt --validate` exits 0 and lists the site's routes as [0]
  `vars`, [1] and [2] `headers`, [3] `/tower` `static_response`, [4] `encode`, [5] to [9] the
  `group6` handles (`/tower/*`, `/ws/es*`, `/ws/gc*`, `/ws/nq*`, the catch-all, whose subroute ends
  in `rewrite`, `file_server`), and [10] the `route`. The edge test with the design's block printed
  4 failed, 6 passed: each Intel path answered 200 with Location `''`, the terminal's page. So
  `route` sorts after `handle`, and the catch-all's `file_server` answers before the redirects run.
  Two top-level `redir` lines with the same named matchers adapt (at `abc7f3f`, exit 0, 781 ms,
  scratchpad `u07-adapt-g.json`) to [3] `/tower`, [4] `intelSpecs`, [5] `intel`, [6] `encode`, [7]
  `/tower/*`, [8] to [10] the `/ws` handles, [11] the catch-all: every `redir` before `encode` and
  every `handle`, in the order written (N1 in W119 shows the written order is kept: swapped, the
  specialists paths go to CASE). Rejected: the design's `route` (never fires); a `handle` per
  Intel path (its order inside `group6` among path and named matchers was not measured, and two
  lines do it); one regex with a conditional target (Caddy has none). Placement: after the Tower
  `handle` and before the SPA fallback comment, where the design puts it ("beside TD5's Tower
  block", `:702`); a first placement straight after `redir /tower /tower/ 308` read as though it
  belonged to the Tower block, so it moved. Caddy sorts the directives, so the placement is for the
  reader only.
- W118. U07 dry run on scratch, 2026-09-25: branch `run3-u07` from `run3-u06c` at `14dac96`
  (`run3-u06b` with U06's R.3 hygiene comment corrected to `# hygiene: waits for the container this
  test started`: base `3a80ccd`, R `7d2d09d`, G `14dac96`). R from the brief: `APPLY R ok ops=3
  files-written=1`; collect-only 10 tests, 1,983 ms; ruff 116 ms; commit-step `8a37d67`, `1 file
  changed, 19 insertions(+), 2 deletions(-)` (the brief first said 20; corrected), 1,131 ms. The
  edge test at R: 4 failed, 6 passed, the four `test_intel_routes_redirect_to_tower` ids, each 200
  with Location `''`. G from the brief: `APPLY G ok ops=4 files-written=2`; swap test 6 passed,
  3,603 ms; grep `intel` over the Caddyfile `:98` to `:101`, matches=4, 39 ms; grep `intel|gc/chart`
  over `deploy.ps1` at `:446`, `:447`, `:449`, `:450`, `:453`, `:455`, `:765`, matches=7, 36 ms;
  commit-step `abc7f3f`, `2 files changed, 24 insertions(+), 5 deletions(-)`, hook silent (no
  Python staged), 689 ms. The edge test at G: 10 passed, 3,632 ms.
- W119. U07 mutations at `abc7f3f` (scratchpad `u06-mutate.ps1`, exact text in `deploy/Caddyfile`,
  one run of `tests/integration/test_edge_routes.py`, then `git checkout --`; status empty and HEAD
  `abc7f3f` after all five; no `tower-edge-` container). N1 the two matcher and `redir` pairs
  swapped: 2 failed, `[/nq/intel/specialists-...]` and `[/gc/intel/specialists/-...]` (they went to
  CASE). N2 `specialists/?$` made `specialists$`: 1 failed, `[/gc/intel/specialists/-...]`. N3
  `intel(/.*)?$` made `intel/?$`: 1 failed, `[/es/intel/briefs-...]`. N4 CASE's `308` made `302`: 2
  failed, `[/gc/intel-...]` and `[/es/intel/briefs-...]`. N5 the CASE regex widened to
  `^/(gc|es|nq)/(.*)?$` (RK3's wrong regex): 1 failed, `test_each_route_serves_its_own_app[/gc/chart-terminal]`.
  All five killed, 1.88 to 2.06 s each. N2 and N3 are each killed by one path alone (the slash and
  the subpath), so those two paths aren't redundant; the other two are CONTRACT check 4's.
- W120. U07's smoke measured, 2026-09-25. `Test-TowerEdge` at `abc7f3f` through
  `tests/scripts/deploy_function.ps1`, `CADDY_DOMAIN=localhost`, against the live edge (GETs only):
  five lines in 531 ms, `/tower/ did not serve Tower's page`, `/tower/gc/case did not serve Tower's
  page`, `/tower answered '200 ', not a 308 to /tower/`, `/gc/intel answered '200 ', not a 308 to
  /tower/gc/case`, `/nq/intel/specialists answered '200 ', not a 308 to /tower/nq/specialists`; no
  `/gc/chart` line, because the live edge serves the terminal there. Pass path (scratchpad
  `u06-smoke-pass.ps1`, the function's text with only the port substituted): a throwaway caddy on
  `127.0.0.1:59977` with the scratch Caddyfile and title stand-ins (`u07-standin\terminal` and
  `\tower`, each an `index.html` with its app's `<title>`): 0 failures in 207 ms, `/tower` answering
  `308 https://localhost:59977/tower/`. With the terminal stand-in's title changed, the same run
  printed `/gc/chart did not serve the terminal's page`, so that branch can fire.
- W121. U07's orchestrator gates measured at `abc7f3f`, 2026-09-25. Full run (`u07-fullsuite.txt`):
  `8423 passed, 2 skipped, 26 deselected, 242 warnings in 241.65s`, exit 0, 247,596 ms with
  start-up; ruff `All checks passed!` (`u07-ruff.txt`). Against W115 (8419), the four new edge tests
  are the difference. The red run in a detached worktree at `8a37d67` (`git worktree add --detach`,
  pytest, `git worktree remove`): `4 failed, 6 passed in 1.81s`, the four
  `test_intel_routes_redirect_to_tower` ids, each message `<path> answered 200 with Location '',
  not a 308 to <target>`, 5,980 ms in all. At G: `10 passed in 1.70s`, 3,523 ms. No `tower-edge-`
  container and no extra worktree after. `caddy adapt --validate` at G: W117. The changed paths and
  the frontend control: PR84.
- W122. U08's scope on scratch at `abc7f3f`, 2026-09-25/26. `git ls-files frontend/src/features/intel`
  lists 48 files, 22 of them tests (F26's 52 and 24 less P0's moves to the kit); `git rev-list
  --count a075eba..HEAD -- frontend/src/features/intel` prints 0 (`a075eba` is the copy commit,
  `chore(tower): copy the intel pages into apps/tower`). A case-insensitive grep for `intel` over
  `frontend/`, leaving out `node_modules`, `dist`, `.artifacts`, `apps` and `src/features/intel`,
  finds: `src/app/sections.ts:13`, `:102-104`; `sectionTopics.ts:58`; `SectionRoute.tsx:11`, `:32`;
  `DetailRoute.tsx:9`, `:13` (comment), `:24`; `App.tsx:40` (comment); `router.test.tsx:15-18`,
  `:40`; `shellIntegration.test.tsx:33`; `packages/kit/src/store/signals.ts:3`, `:114-115`;
  `packages/kit/src/services/mock/history.ts:96`, `:103`;
  `packages/kit/src/services/datasource/connectionGate.ts:12` (all three comments);
  `src/features/chart/chart.css:449` and `src/features/flow/regimeTransition.ts:146` (comments);
  the two GPU lines; `scripts/headless-p9.mjs`, `p12`, `p13`, `p15`, `p3.mjs:93-94`,
  `u3.mjs:47`, `:49`; and `bench-heatmap-rederive.mjs:40` (an anti-goal). F30 names two shell
  tests, and a grep for `SECTIONS` over `src` finds a third assert that counts the sections:
  `features/heatmap/heatmapDevRoute.test.tsx:117`, `expect(SECTIONS).toHaveLength(6)`, which fails
  once Intel's entry goes, so the red commit carries it too. The count "six" also sits in
  `sections.ts:11`, `shell/Rail.tsx:5` ("6 sections"), `shellIntegration.test.tsx:31` and
  `router.test.tsx:16`, `:37`. `package.json:23`, `:24`, `:26`, `:28` name the four Intel scripts,
  and `headless-tower.mjs:20` names `headless-p12.mjs` in a comment. The strip dot u3 measures is
  drawn by the kit's `packages/kit/src/components/SummaryStrip.css:24`, which both apps load.
- W123. U08's headless scripts (DECISION, TD11's rules applied script by script; supersedes W80's
  last sentence for p3 and u3). p9, p13 and p15 each load only `/gc/intel`
  (`headless-p9.mjs:60`, `headless-p13.mjs:60`, `headless-p15.mjs:60`), so every check they make
  is an Intel surface: the checks move into `headless-tower.mjs` on `/tower/gc/case`, after its
  CASE checks and before its CASE screenshots (WRONG on the placement: after the screenshots, W129),
  and the three files go with their `package.json`
  scripts. p9's strip title and its two module-presence checks are already in
  `headless-tower.mjs:110-112` as CASE's, so they don't move twice. p12's checks moved in U05 (W80,
  W99), so p12 goes with its script, and `headless-tower.mjs:20`'s pointer to it is reworded. p3's
  rail list (`headless-p3.mjs:92-95`) reads `.rail-btn span`, which the TOWER link also carries, so
  INTEL's entry is dropped and TOWER is the sixth label (TD11: an entry in a label list is dropped;
  TO10: TOWER takes INTEL's slot). u3's `ROUTES` loses `intel` (`headless-u3.mjs:49`) and its
  comment is rewritten: the rule it measures is the kit's, and four terminal routes still load it.
  Rejected: re-pointing p9, p13 and p15 at Tower (three more scripts on Tower's server, where TD12
  gives Tower one); porting u3's measurement to Tower (a fifth sample of the same kit rule, and
  Tower has no `.stat-dot` for u3's ring comparison, W85); five labels in p3 (the TOWER link is a
  `.rail-btn`, so the list would fail).
- W124. The terminal's TOWER link and U08's red tests (DECISION). `Rail.tsx` renders the link after
  the section NavLinks and before the `gap` div, as `<a className="rail-btn"
  href={`/tower/${product}/case`}>` holding the `Sparkles` icon INTEL used and a `TOWER` label. So
  the slot keeps INTEL's place and look (TO10); a plain `<a>` is a full page load into the other
  app, as Tower's TERMINAL link is (W84); and `product` is the rail's own route product.
  `Sparkles` moves from the import in `sections.ts` to the one in `Rail.tsx`. Rejected: a new icon
  (a visual choice nobody asked for, which the UI passes may raise); a `NavLink` (it routes inside
  the terminal); a `SECTIONS` entry (TOWER isn't a section, and `SectionId`, the topic table and
  `SectionRoute` would each need a case for it). The red tests: `router.test.tsx` replaces the
  Intel section test with an `it.each` over `/gc/intel` and `/gc/intel/specialists`, each
  expecting the chart page (`#chartbar`), which pins both route removals; replaces the six-label
  test with five labels, no INTEL, and a TOWER link to `/tower/gc/case`; and adds a test at
  `/es/flow` expecting `/tower/es/case`, which pins the product in the link.
  `shellIntegration.test.tsx` asserts the same five labels, no INTEL, and the TOWER link.
  `heatmapDevRoute.test.tsx:117` expects 5. Each missing thing fails through `queryBy*` or a
  `not.` assert with a short message (W96).
- W125. The freeze check runs in the main tree against `main` (DECISION; RK7, design `:264`).
  Other sessions commit to `main`, never to `tower/integration`, and TD14 lands U04's copy on
  `main` as a new commit carrying the same message, so the integration branch's copy sha can't see
  their changes. Before U08's dispatch the orchestrator finds the landed copy on `main` by its
  subject, which must match exactly one commit, and `git rev-list --count <that sha>..main --
  frontend/src/features/intel` must print 0. Rejected: running it on `tower/integration`, where it
  prints 0 by construction, because no Tower unit touches `features/intel`.
- W126. U08's R and G dry-run on scratch branch `run3-u08`, 2026-09-26 (host clock), from `abc7f3f`.
  R (`705c8b1`): the three test files print `Tests  6 failed | 14 passed (20)` in 9,483 ms warm, and
  each failure carries its own message (W124). The first run of the same command printed `CHECK
  vitest TIMEOUT after 25000 ms`, after hours with no terminal-project run on scratch; the router
  test imports every terminal page. The first `eslint` over thirteen files took 22,685 ms, and the
  same files split into a terminal run and a kit run then took 2,083 ms and 1,850 ms; `chart.css`
  is outside ESLint's configuration (`File ignored because no matching configuration was
  supplied`), so it isn't linted. So U08's pre-dispatch warm-up adds one run of
  `src/app/router.test.tsx` and one `eslint` of `src/shell/Rail.tsx`, each rerun once on `TIMEOUT`.
  G (`24ee3d7`): `APPLY G ok ops=69 files-written=11 moved=0 deleted=48`; the three files print
  `20 passed`, `sectionTopics.test.ts` and `providers.test.tsx` `11 passed`, both lint runs are
  clean; `git grep -i -n intel -- frontend/src frontend/packages` prints four lines:
  `router.test.tsx:15` and `:48` and the two GPU lines. The design's check (`:387`, "only the two
  GPU lines") can't hold beside its own red test (`:350`, "no Intel route"): a test that pins a
  route's absence names the route. Departure 15 makes the check four lines. Rejected: spelling the
  paths without the word (`'/gc/' + 'int' + 'el'`), which hides the thing the test is about from
  every reader and every grep; and dropping the rail's INTEL assert, which keeps the second line
  out but leaves TO10's "takes the INTEL slot" pinned only indirectly.
- W127. The freeze check is a tree comparison, not a commit count (DECISION; supersedes W125's
  command, keeps its reason for running against `main`; departure 16). The design's form
  (`:272`, `git rev-list --count <copy-sha>..HEAD -- frontend/src/features/intel`) and W125's
  reading of it (the landed copy's sha on `main`) both miss an edit another session lands in the
  Intel folder between `tower/integration`'s cut and batch 1's landing: on `main` that commit sits
  before the landed copy, so `<landed copy>..main` never lists it, and if it touches a file P0
  doesn't move, TD14's `git apply` lands P0 beside it without complaint. The check that sees both
  windows compares trees: `git diff --name-only tower/integration main --
  frontend/src/features/intel` lists nothing once batch 1 has landed, because TD14 lands the same
  blobs, and no unit from U04 to U07 touches the folder. Measured on scratch: `git diff --stat
  a075eba~1 abc7f3f -- frontend/src/features/intel` (the copy's parent against U07's G) prints
  nothing, exit 0; the control over the range that holds P0, `b63ffcf~1 abc7f3f`, prints `41 files
  changed, 138 insertions(+), 681 deletions(-)`, so the command does read the folder; and
  `abc7f3f dfe0d5f` prints `48 files changed, 7631 deletions(-)`. On `main` today `git diff --stat
  0eba24bb main -- frontend/src/features/intel` prints nothing: no session has touched the folder
  since the plan's base. Before batch 1 lands, the same comparison lists P0's 41 files, so U08 is
  dispatched only once batch 1 is on `main`, found by the copy's subject (`chore(tower): copy the
  intel pages into apps/tower`, exactly one commit; `git log main` matches 0 today and `run3-u08`
  on scratch matches 1, `a075eba`). The check runs again before batch 2's landing against the sha
  U08 was cut from, because an edit made after the dispatch would be deleted by U08's patch or
  left behind by it. TD4's removal trigger, the operator confirming Tower live (CONTRACT check 3),
  is also checked before batch 2's landing: building U08 in a worktree changes nothing live, and
  the removal reaches `main` only at that landing. Rejected: a two-state check that compares
  against the merge base before batch 1 lands and against `tower/integration` after (more logic,
  and U08 can't land before batch 1 in any case); gating the dispatch on the operator's
  confirmation (it holds U09 to U17 behind a step only the landing needs).
- W128. U08's step H and its orchestrator gates, dry-run on scratch branch `run3-u08` at H
  `dfe0d5f`, 2026-09-25 UTC. The H find blocks were checked against `headless-tower.mjs:1-5`, `:20`
  and `:114-115`, `headless-p3.mjs:93-94`, `headless-u3.mjs:47-49` and `package.json:23-28` at
  `24ee3d7`; `apply-edits --check` printed `APPLY H CHECK ok ops=10 files-written=4`. The ported
  checks are p9's 18 less the three `headless-tower.mjs:110-112` already makes (strip title, two
  module-presence checks), p13's 15 and p15's 12, 42 in all beside U05's 43, with p9's live
  `.dash` check last so the
  expansions sit between its two reads. Apply 261 ms; `eslint` of the three scripts 1,580 ms,
  clean; the leftover grep `headless-p(9|12|13|15)\b|headless:p(9|12|13|15)\b` over `frontend`
  prints `matches=0` (at `24ee3d7`: five lines, `package.json:23`, `:24`, `:26`, `:28` and
  `headless-tower.mjs:20`); commit-step 827 ms, `8 files changed, 117 insertions(+), 584
  deletions(-)`. The first commit-step failed with `no message block`, because the brief's block
  was fenced without `message`; fixed in the brief. Gates (`u08-gates.ps1`, times in
  `u08-gates-times.txt`): `tsc -b` exit 0 in 12,924 ms; terminal and kit JSON report exit 0 in
  87,975 ms; `titles.mjs titles-p0.json titles-u08-tk.json` exit 1, `before=2697 after=2482
  missing=219 added=4 ... DIFFERENT`, the four ADDED being R's router titles; the new
  `missing-by-file.mjs` groups the 219 as 2 in `src/app/router.test.tsx` and 217 across the 22
  test files of `src/features/intel` (all 22 of them: `git ls-tree` at `abc7f3f` lists 22), and
  against `titles-u05-tk.json` it prints `files=0 missing=0`; `--project tower` `24 passed`, `230
  passed` in 19,672 ms; `eslint .` exit 1 in 18,413 ms with exactly 8 errors, W20's four outside
  Intel (`packages/kit/src/components/RangePicker.tsx:20`, `src/features/chart/MarkerInfoCard.test.tsx:103`,
  `src/features/chart/MarkerInfoCard.tsx:60`, `src/features/heatmap/chart/useChartHeatmap.ts:121`)
  and Tower's four (`apps/tower/src/case/SignalBoard.bias.test.tsx:125`, `:136`, `:137`,
  `apps/tower/src/case/useSignalRange.ts:117`); knip exit 1 in 14,417 ms, its 36 item names equal
  to `knip-0925.log`'s (W20); `headless-tower.mjs` `passed=85 failed=0 console-errors=0` in
  22,857 ms; `headless-p3.mjs` `P3 HEADLESS OK` in 7,555 ms with the TOWER label list;
  `headless-u3.mjs` `U3 HEADLESS OK` with `measured 4/4 routes` in 8,687 ms. U08 changes 70 paths,
  all under `frontend/`; `git diff --name-only abc7f3f..dfe0d5f -- src tests scripts alembic`
  prints nothing, and its control `-- frontend/src/app` prints seven paths. Only `headless-p3.mjs`
  reads the rail's labels among the scripts (grep `rail|sections` over `frontend/scripts`).
- W129. The moved checks go after Tower's CASE screenshots, not before them (DECISION; corrects
  W123's placement). With the block before `screenshots(page, 'case')` (H at `dfe0d5f`), the
  run passed 85, but `tower-case-dark.png` showed the page scrolled to the last card's Placement
  section with the briefs off screen, because Playwright scrolls to each element it clicks; the
  SPECS screenshots were unaffected. With the block after the screenshots and a one-line comment
  saying why (H redone at `908da3b` from `24ee3d7`: apply 315 ms, lint 1,721 ms, commit 843 ms,
  `118 insertions(+), 584 deletions(-)`), the run printed 85 `ok` lines, no `FAIL`, `TOWER
  HEADLESS passed=85 failed=0 console-errors=0` in 21,449 ms, and `tower-case-dark.png` shows
  CASE from the top: the briefs list and reader, and the board's three columns. At `908da3b`
  `eslint .` printed the same 8 errors (18,308 ms) and knip's output equals `dfe0d5f`'s line for
  line (2,698 ms warm). Rejected: scrolling back to the top before the screenshots (it needs the
  scroll container's name, and the screenshots would then show expanded panels the UI passes
  don't start from).
- W130. The freeze check's miss, measured, 2026-09-25 UTC (PR89). In a throwaway repo in the
  scratchpad (`freeze-demo-u08b`): a base commit with `intel/a.txt` and `intel/b.txt`; branch
  `integ` adds `tower/a.txt` as `chore(tower): copy`; `main` then edits `intel/b.txt`; the copy
  lands on `main` by `git format-patch -1 integ` and `git am`, TD14's shape. `git rev-list --count
  <landed copy>..main -- intel` prints `0`, and `git diff --name-only integ main -- intel` prints
  `intel/b.txt`. At the same time: `git grep -i -n intel -- frontend/src frontend/packages` on
  scratch at `908da3b` prints the four lines of PR87; `git diff --name-only abc7f3f..908da3b`
  lists 70 paths, none outside `frontend/`, none under `src tests scripts alembic` (control
  `frontend/src/app`: 7), none ending `.md` (the same filter over `b63ffcf~1..abc7f3f`: 40); on
  `main` at `a04532e9`, `git diff --name-only 0eba24bb main -- frontend/src/features/intel` lists
  nothing and the copy subject matches 0 commits. U08's rows are PR87 to PR103 and PD47 to PD53.
- W131. U09's R and G dry-run on scratch branch `run3-u09` from `908da3b`, 2026-09-25 UTC. Before
  R, an untracked dump test (`frontend/packages/kit/src/services/mock/zzMechDump.test.ts`) wrote
  the seven old fields of every mock `mech_directives` row for `gc`, `es` and `nq` at `limit: 1000`
  to `scratchpad/u09-mech-before.json` (59,891 bytes; 203, 213 and 213 rows; 7 keys; 2,739 ms).
  `apply-edits.mjs ... R --check` and `G --check` both printed `ok` before anything was written.
  R: `APPLY R ok ops=6 files-written=2`; the two-file pytest printed the three `FAILED` lines the
  brief names, `3 failed, 85 passed` in 9,642 ms (the first pytest of the session), with the three
  messages quoted in the brief; the kit contract test printed `× every mock history domain matches
  the contract row keys (exact) > mech_directives` and `Tests  1 failed | 71 passed (72)` in 2,315
  ms; ruff clean in 191 ms; committed `6822e5a` (`2 files changed, 46 insertions(+), 16
  deletions(-)`, hook clean). G: `APPLY G ok ops=5 files-written=2`; pytest `88 passed` in 5,892 ms;
  vitest over the contract test and Tower's `specialistCycle.test.ts` (which reads the mock's
  `mech_directives` rows at `:187`) `Tests  100 passed (100)` in 2,508 ms; ruff 133 ms and eslint
  1,663 ms clean; committed `321cb00` (`2 files changed, 69 insertions(+), 10 deletions(-)`). The
  dump after G, compared per product as arrays: `same=True` for all three, keys 7 to 17. The dump
  file was removed with `git clean -f --`, and `git status --short` then listed only the untracked
  briefs. Database reads (the Premises rows PR107 to PR115) ran from the main tree between 23:55Z
  and 23:59Z. `git show 975c346a -- frontend/contract/ws_contract.json` changes two field lists
  and no version line (PD59). Rejected in this run, with reasons in PD54 to PD58: R as the contract
  entry alone, a SQL-capture test, columns beyond TD9's list, parsing `rules_fired` on the server,
  and rng draws in the mock.
- W132. U09's orchestrator gates on scratch at `321cb00`, one background job (`brfn5tjb4`,
  `scratchpad/u09-gates.ps1`), 2026-09-25T23:55:55Z to 2026-09-26T00:03:06Z: `tsc -b` exit 0 in
  12,512 ms; the terminal and kit JSON report `titles-u09-tk.json` in 91,426 ms, and `titles.mjs
  titles-u08-tk.json titles-u09-tk.json` printed `TITLES before=2482 after=2482 missing=0 added=0
  ... IDENTICAL` in 132 ms; `--project tower` `24 passed` files and `230 passed` tests in 23,521 ms;
  `eslint .` exit 1 with `8 problems (8 errors, 0 warnings)` at U08's eight places in 18,067 ms;
  knip exit 1 in 4,177 ms with output equal to U08's line for line (`Compare-Object` over the two
  files: 0 lines); `headless-tower.mjs` exit 0 in 21,626 ms, `TOWER HEADLESS passed=85 failed=0
  console-errors=0`, with `ok timeline rows run FUSION, DIRECTIVE, MECH` and `ok timeline MECH row
  marks a disagreement`; the full pytest `8424 passed, 2 skipped, 26 deselected, 242 warnings in
  252.31s` (258,870 ms by the wrapper); ruff `All checks passed!` in 347 ms. On the same tree the
  gate commands 4 to 6 of the brief printed what they name: the two subjects, R's and G's two paths
  each, `4`, nothing for `'*.md'`, and `frontend/contract/ws_contract.json` for `'*.json'`.
- W133. Python's cold cost, 2026-09-26 UTC. With `PYTHONPYCACHEPREFIX` pointed at an empty
  scratchpad folder, which leaves the standard library and site-packages without bytecode as well
  as the repo, R's two-file pytest printed `CHECK pytest TIMEOUT after 25000 ms`, and its rerun took
  16,510 ms. That state follows a Python reinstall, not a new worktree. In a real new worktree
  (`git worktree add --detach` at `321cb00`, `__pycache__` count 0 under `src` and `tests`) the same
  command printed `88 passed` in 6,938 ms, so U09's brief adds no Python warm-up (PR126); the
  worktree was removed with `git worktree remove --force`. The deploy check's two ends (PR127): the
  import in a throwaway `docker run --rm` of `booksmart-booksmart` (created 2026-09-25T16:34:55Z)
  ended `KeyError: 'mech_directives'` in 2,410 ms, and on scratch printed `17 False`. No running
  container was touched.
- W134. U10's research, 2026-09-26 UTC. Database, with the sanctioned `psql` probe from the main
  tree, read-only, 00:12Z to 00:14Z: `information_schema.tables` puts `ledger_gate_decisions` in
  `public`. `group by instrument`: `ESU6` 1,311 (09-02 to 09-18), `ESZ6` 1,095 (09-20 to 09-25),
  `GCZ6` 1,068 (09-01 to 09-25), `NQU6` 545, `NQZ6` 429, so the stamp is the bare contract. Over 7
  days (1,837 rows): every row `enabled=t`; the limbs fall in 12 groups, the largest `LONG` and
  `SHORT` with `conviction_met=f` and no fresh confirmation (501 and 415), then below threshold with
  one (347, 289), then emitting (`SHORT` 131, `LONG` 41), then met with nothing fresh (69, 14), then
  met and already armed (18, 7); `fresh_type` null 999, `LOADING_AGGRESSIVE` 652, `BREAK_ACCEPT` 135,
  `FLOW_ABSORPTION` 29, `LEVEL_RESOLUTION` 10, `STOP_RUN_RECLAIM` 6, `LOADING_PASSIVE` 6; conviction
  0.000 to 0.880, raw -0.236 to 0.880, `fresh_age_s` 0.0 to 894.0; the reason shapes (digits
  masked) are the five of `EmissionDecision.reason` bar "emission disabled"; per day ES 156.4, GC
  44.7, NQ 61.3. Over all rows: `threshold` is 0.36 for GC (1,068), 0.4 for ES (2,406) and 0.32 for
  NQ (974), all `enabled=t`, with `decay_half_life_s` 3600 and `freshness_window_s` 900 over 7 days.
  `(instrument, at)` groups: 4,438 of one row and 5 of two. The fifteen wire fields average 413.1
  bytes by `json_build_object`, the longest `reason` 78. Code, at scratch `321cb00`:
  `GateDecisionLogModel` (`core/models.py:310-350`, 17 columns, `at` indexed at `:328`, no JSON
  and no unbounded text column); `gate_decision_to_row_dict` (`:846-879`, 15 keys); `EmissionDecision`
  and its `reason` (`episodes/ledger.py:242-283`) and `emission_check` (`:428-468`);
  `history_api.py`: `_DomainSpec` `:813-826`, `DOMAINS["pattern_episodes"]` `:1001-1011`,
  `_WIRE_COLUMNS` `:1014-1077`, the unknown-domain raise `:1146-1150`, `_resolve_key`'s optional
  product-stamped prefix `:1355-1360`, `_load_rows`' projection `:1469-1478` and `select(model)`
  otherwise; `server.py:273-297` `_HISTORY_TYPES` is keyed by live event type, so it is U11's and
  not U10's; `packages/kit/src/services/ws/protocol.ts:89` and `lib/historyRow.ts:22`, `:29-35` (the
  two coercions); the kit contract test's domain-set arm `contract.test.ts:48-51` and row-key arm
  `:72-84`; the Python contract arms `test_frontend_contract.py:390-402` and fixtures `:230-387`;
  the mock's `CURSOR_FIELD` `:34-66`, `ISO_CURSOR_DOMAINS` `:127-152`, `STEP` `:164-180`,
  `ROW_BUILDERS` `:257` (a full `Record`, so a new name without a builder fails `tsc`), the
  `pattern_episodes` builder `:808-812` and `getSeries` `:819-843`; `fixtures/events.ts`
  `instrumentOf` `:89-91` (`MOCK_PRODUCT_FACTS` contracts `GCQ6`, `ESU6`, `NQU6` at `:47`, `:59`,
  `:71`) and `episodeFields` `:1046-1071`; `scripts/comment_budget.py:71-80` tokenizes Python only.
- W135. U10's dry run on scratch `towerdry/`, branch `run3-u10` cut at `321cb00`, 2026-09-26 UTC,
  every command from the brief as written. R: `APPLY R ok ops=4 files-written=3`. The two-file
  pytest was red with `6 failed, 65 passed` in 3,307 ms: `test_domain_reads_the_pg_store` on
  `AssertionError: ledger_gate_decisions is not a history domain`; the other three new tests on
  `booksmart.websocket.history_api.BadRequestError: unknown_domain`;
  `test_every_contract_history_domain_is_registered` on `Extra items in the left set:
  'ledger_gate_decisions'`; and `test_every_history_normalizer_emits_contract_fields[ledger_gate_decisions]`
  on `KeyError: 'ledger_gate_decisions'`. The kit contract test failed `× contract enumerations
  match ws_contract.json > history domains equal the contract history keys` (a 28-name set against
  29, the diff line `-   "ledger_gate_decisions",`), `Tests  1 failed | 71 passed (72)` in 2,570 ms.
  Ruff clean in 126 ms. Committed `bdeb93c` (`3 files changed, 154 insertions(+), 1 deletion(-)`,
  `create mode 100644 tests/websocket/test_history_ledger_gate_decisions.py`, hook clean). G:
  `APPLY G ok ops=11 files-written=4`; pytest `71 passed, 2 warnings` in 3,420 ms; the kit contract
  test `Tests  73 passed (73)` in 2,388 ms; ruff 100 ms and eslint over the three kit files 1,860 ms
  clean; the staged numstat added lines only (`75 0` `events.ts`, `17 0` `history.ts`, `3 0`
  `types/history.ts`, `39 0` `history_api.py`); committed `f86a7f9` (`4 files changed, 134
  insertions(+)`). A dump test, untracked, run once at `f86a7f9` in 2,409 ms and removed with `git
  clean -f --`, printed for each of `gc`, `es` and `nq`: 240 rows, 15 keys on every row, 48 emits,
  instruments `GCQ6`, `ESU6`, `NQU6`, `ts` from 2026-05-23T20:56:40.000Z to 2026-05-28T20:26:40.000Z,
  and reasons such as `LOADING_AGGRESSIVE at 2026-05-28T18:19:00+00:00 has already armed LONG`, `no
  confirming episode within 900s`, `conviction 0.67 confirmed by BREAK_ACCEPT` and `conviction 0.13
  below 0.40`. Rejected in this run, with reasons in PD61 to PD67: the kit's name in R, `created_at`
  as the cursor, `id` and `created_at` on the wire, a `_WIRE_COLUMNS` entry, `params` filters, a
  builder inline in `history.ts`, a disabled mock case, a byte-budget test, a live-parity test, and
  a version bump. `WS_CONTRACT_VERSION` was found at `hello.py:21` while checking PD59's premise:
  the contract's `"ws_contract": 2` is the version PD59 means, and PD59 stands (PR147, PR148).
- W136. U10's orchestrator gates and replays, 2026-09-26 UTC. The gate job (`bkxvqeuqe`,
  `scratchpad/u10-gates.ps1`, U09's script with the `u10` names) ran at `f86a7f9` from 00:28:59Z to
  00:36:19Z: `tsc -b` exit 0 in 13,350 ms; the terminal and kit JSON report `titles-u10-tk.json` in
  100,875 ms, and `titles.mjs titles-u09-tk.json titles-u10-tk.json` exit 1 in 152 ms with `ADDED
  every mock history domain matches the contract row keys (exact) ledger_gate_decisions` and
  `TITLES before=2482 after=2483 missing=0 added=1 ... DIFFERENT`; `--project tower` `24 passed`
  files and `230 passed` tests in 20,999 ms; `eslint .` exit 1 with `8 problems (8 errors, 0
  warnings)` in 19,080 ms, its output equal to U09's line for line (`Compare-Object`: 0 lines);
  knip exit 1 in 4,066 ms, equal to U08's (0 lines); `headless-tower.mjs` exit 0 in 22,789 ms,
  `TOWER HEADLESS passed=85 failed=0 console-errors=0`; the full pytest `8429 passed, 2 skipped, 26
  deselected, 242 warnings in 251.02s` (258,324 ms), which is U09's 8424 plus the four new tests and
  the contract guard's new case; ruff clean in 438 ms. On the same tree the brief's gate commands 4
  to 6 printed the two subjects, R's three paths and G's four, `7`, nothing for `'*.md'`, and
  `frontend/contract/ws_contract.json` for `'*.json'`; gate 8's numstat printed the four `N 0`
  lines. A new `git worktree add --detach` at `bdeb93c`, with 0 `__pycache__` under `src` and
  `tests`, ran R's pytest to the same six failures in 3,707 ms, so there is no Python warm-up
  (PR154); the worktree was removed with `git worktree remove --force`. The deploy check's two
  ends (PR159): the image `booksmart-booksmart` was created 2026-09-25T16:34:55Z, and a throwaway
  `docker run --rm --entrypoint python` of it ended `KeyError: 'ledger_gate_decisions'` in 4,807
  ms; on scratch at `f86a7f9` the import printed `at pg optional True`. No running container was
  touched. The brief's placeholders were then filled from two replays run by
  `scratchpad/u10-redo.ps1`, each on a new branch cut at `321cb00`: `run3-u10b` (R `cbb93c2`, G
  `17593d5`) with the brief before its placeholders were filled, and `run3-u10c` (R `18d5035`, G
  `14c426f`) with the final brief. Both printed the lines the brief now quotes (`6 failed, 65
  passed, 2 warnings`, `Tests  1 failed | 71 passed (72)`, `71 passed, 2 warnings`, `Tests  73
  passed (73)`, the `STAGED` and `COMMIT` lines), and every command finished under 3,400 ms, the
  commits at 1,224 to 1,370 ms. Their trees equal `run3-u10`'s (PR161). Scratch was switched back
  to `run3-u10` at `f86a7f9`, clean apart from the untracked briefs; U11 is cut from there.
- W137. U11's research, 2026-09-26 UTC, every file read on scratch at `f86a7f9`. The ledger
  (`src/booksmart/episodes/ledger.py`): imports `:21-30`; `EvidenceContribution` `:205-239`
  (frozen: `at`, `weight`, `episode_type`, `side`, `verdict`, `level_price`); `EmissionDecision`
  `:242-283` with its `reason` property in five shapes; `EpisodeArmed` `:286-298`, the frozen event
  `_arm` publishes, defined here to avoid an import cycle with `events.py`; `BiasLedger.__init__
  (instrument, config=None)` `:318`. The runner (`episodes/runner.py`): imports `:85-87`;
  `subscribe` `:301-323` is the only place `self._event_bus` is set; `_record` `:646-660` returns
  early while `runtime_flags.SEEDING_ACTIVE`, so nothing reaches `_flush_ledger` during a seed;
  `_broadcast` `:662-677` is an unguarded `publish_sync` ("Last of the three, because it is the
  least durable"); `_flush_ledger` `:726-784`, whose try ends `self._store_gate_decision(decision)`
  `:776` and `self._arm(self.ledger.instrument, decision, line)` `:777`, and whose except logs
  `episodes.ledger_failed` `:778-784`; `_store_gate_decision` `:786-811` guards itself
  (`episodes.gate_record_failed`); `_arm` `:813-828`, the file's end, publishes `EpisodeArmed`
  only when `decision.emit` and a bus is held, unguarded. The bus (`core/event_bus.py`):
  `publish_sync` `:88-98` wraps `get_running_loop()` and `create_task(self.publish(event))` in a
  `try` that catches `RuntimeError` and logs a warning; `publish` `:60-86` catches a sync
  handler's exception and awaits the async ones, catching theirs. So `publish_sync` has no raise
  that reaches its caller in production, and a guard around the new publish would be dead code.
  `main.py:2604-2630` builds the runner with `ledger=bias_ledger` always, and calls
  `episode_runner.subscribe(event_bus)` only under `bias_ledger.config.log_enabled`; an
  unsubscribed runner receives no event and writes no gate row, so W134's rows through 2026-09-25
  for all three products put a bus in every product's runner, and LEDGER frames flow once the code
  is deployed. The wire (`websocket/serializers.py`): imports `:8-43` (`to_local` `:16`,
  `EpisodeEvent` `:37`); `register` `:50`; `serialize` `:60-69` raises `ValueError(f"No serializer
  registered for {event_type.__name__}")`; `_serialize_datetime` `:81-85` returns `isoformat()`;
  `serialize_episode` `:1093-1110` ends the file. `websocket/server.py`: imports `:25-56`
  (`EpisodeEvent` `:45`); `EVENT_TYPES` `:110-142`, ending with EPISODE's three-line comment and
  `EpisodeEvent,`; `VALID_TOPICS` `:149-184` (`"EPISODE"` `:177`, `"NEWS_STATE"` `:178`);
  `_LATEST_ONLY_TYPES` `:250-271`; `_HISTORY_TYPES` `:274-297`, ending `"EPISODE": 50`;
  `_install_subscriptions` `:460-463` subscribes `_on_event` to every type in `EVENT_TYPES`;
  `_buffer_message` `:689-701` keeps a frame only when its type is in one of the two classes, and
  drops it silently otherwise; `_on_event` `:1059-1087` serializes, buffers and broadcasts, catching
  everything. `core/models.py:846-879` `gate_decision_to_row_dict(decision, *, instrument,
  decay_half_life_s)` returns the fifteen stored keys with the stamp as `"at"`, and `store.py:14`
  imports it; U10's `normalize_gate_decision_history` (`history_api.py:677-702`) sends the same
  fifteen with `ts=_iso(row.at)` and `_f()` on the floats. The contract
  (`frontend/contract/ws_contract.json`): `"ws_contract": 2`, 31 events, `"EPISODE"` `:34` then
  `"NEWS_STATE"` `:35`. Tests: `test_frontend_contract.py` builds one payload per event in
  `_serializer_event_payloads()` `:84-140` (EPISODE `:123`), parametrizes over
  `sorted(CONTRACT["events"])` `:205-217` and compares the key sets in
  `test_every_contract_event_has_a_fixture` `:220-222`; `tests/websocket/_events.py` `TS` `:48`,
  `make_episode` `:353-380` last; `test_new_events.py` EPISODE section `:567-625`;
  `test_subscriptions.py` `_make_server` `:18`, `_wire_client` `:29`, `test_episode_topic_is_registered`
  `:154-180`, `_capture_reply` `:183-187`; `test_replay_persistence.py` `_server` `:25`, `_FakeWS`
  `:36`, `_register` `:50`, `_replayed` `:57`, `_replayed_types` `:61`, the last test `:418-441`;
  `tests/episodes/test_episode_runner.py` `_runner` `:97-119`, `_SANCTIONED_PUBLISH` `:387-392`
  (holding `_broadcast` and `_arm`), compared by equality with every `publish`/`publish_sync` call
  under `episodes/` at `:475-510`, `_BusSpy` `:2671-2684`, `_ArmedSpy` `:2858-2865`,
  `_arming_runner(*, threshold, enabled)` `:2868-2885`, the arm tests `:2888-2991`, the gate-row
  section `:3305-3468` with `_ArmHostileBus(EventBus)` `:3396-3408`, which overrides `publish_sync`
  to raise on `EpisodeArmed`. The kit: `packages/kit/src/types/events.ts` `CONTRACT_EVENT_TYPES`
  `:24-56`, `EpisodeEvent` `:490-526` (`ts: string`, `@public`), `WireEventMap` `:551-583`;
  `services/mock/fixtures/events.ts` `MOCK_LIVE_BASE_S` `:1081`, `buildEpisode` `:1092-1100`,
  U10's LEDGER section `:1102-1175` (`LEDGER_CASES` exported, `ledgerFields(product, gate, rng,
  atS)` the fourteen non-`ts` fields), `EVENT_BUILDERS` `:1207-1239`; `services/mock/orchestrator.ts`
  `SLOW_EVENTS` `:36-58`, and `rng()` `:83-91` seeds one stream per product and event, so a new
  event moves no other event's draws; `services/ws/latestFrameCache.ts:28-41` lists the latest-only
  types, and LEDGER, a ring, isn't one of them. `services/mock/fixtures/contract.test.ts` holds the
  event-set arm `:34-37` and the per-event key loop `:54-62`. U00's rules forbid `git checkout --`,
  `git restore`, `git reset` and `git stash`, and `apply-edits.mjs` accepts a step id such as `M1`
  and stages what it writes, so a mutation's revert is a second apply step with find and replace
  swapped, and `check.mjs clean` counts `lines=0` once the index is back at HEAD.
- W138. U11's dry run on scratch `towerdry/`, branch `run3-u11` cut at `f86a7f9`, 2026-09-26 UTC,
  every command from the brief as written, the brief copied untracked into
  `towerdry/tasks/tower-plan/`. `--check` passed for P (1 op), R (14 ops, 7 files), G (15 ops, 5
  files) and each of M1 to M13 against G. P: applied in 111 ms; the runner file `119 passed` in
  4,978 ms, the count before the unit; ruff 197 ms; committed `a6315b8` (`1 file changed, 14
  insertions(+)`, the hook clean). R: `APPLY R ok ops=14 files-written=7`; the runner file `5
  failed, 118 passed` in 4,971 ms, the allowlist test on `Right contains one more item:
  ('runner.py', '_publish_gate_decision', 'publish_sync')`, three new tests on `ValueError: not
  enough values to unpack (expected 1, got 0)` and the hostile-bus test on `assert False` from its
  `any(...)`, so its `(row,)` and `(armed,)` lines had already passed; the four websocket files `37
  failed, 95 passed, 2 warnings` in 7,413 ms, 35 on `ValueError: No serializer registered for
  GateDecisionLogged` (all 32 parametrized contract cases, because `_serializer_event_payloads()`
  builds every fixture in one call, plus the fixture-set test and the two frame tests), the replay
  test on `assert [] == ['LEDGER', 'LEDGER']` and the subscription test on a reply with `'unknown':
  ['LEDGER']` and `'error': 'unknown_topic'`; the two warnings are `websockets` deprecations
  raised by the import at `server.py:23` and by `websockets/legacy/__init__.py:6`, which no unit
  touches; the kit contract test `Tests  1 failed | 72 passed (73)` in 3,386 ms, `event types equal
  the contract event keys` with the diff line `-   "LEDGER",`; ruff 122 ms; committed `0f599fd`
  (`7 files changed, 210 insertions(+), 3 deletions(-)`: the contract's `NEWS_STATE` line gains a
  comma, and two import lines grow; the hook, test hygiene included, clean). G: `APPLY G ok ops=15
  files-written=5`; the runner file `123 passed` in 4,372 ms; the websocket files `132 passed, 2
  warnings` in 6,154 ms; the kit contract test `Tests  74 passed (74)` in 2,527 ms; ruff 119 ms and
  eslint over the two kit files 2,403 ms clean; committed `56fd822` (`5 files changed, 82
  insertions(+), 1 deletion(-)`, the deletion the runner's import line that G.1 replaces; the
  comment-budget gate clean). M: the first run of the loop script `scratchpad/u11-mut.ps1` passed
  the test paths as `@scope`, which PowerShell unrolled from a one-element array into a string, so
  pytest got `t` and exited 4 with M1 applied; the script stopped there, M1R was applied by hand
  and `check.mjs clean` printed `lines=0`, and the script was fixed to pass `$scope`. That was the
  script's fault, not the brief's, and the brief's commands pass paths literally. The rerun killed
  all thirteen, every revert ending `CHECK clean exit=0 lines=0`, the slowest mutant 7,403 ms
  end to end and the slowest pytest 7,024 ms. M1 (no bus check) is killed by three tests that
  exist before U11, `test_a_stub_ledger_is_not_silently_taking_the_failure_path`,
  `test_a_runner_that_was_never_subscribed_arms_nothing_and_does_not_fault` and
  `test_a_refused_gate_row_is_not_reported_as_a_ledger_failure`: a runner with no bus now raises
  `AttributeError` on `None` inside the flush's try, which logs `episodes.ledger_failed`, and all
  three assert that log is absent. M2 and M3 (publish only on `emit`, only on `enabled`) are killed
  by the three spy tests; M4 by the instrument test alone; M5 by the half-life test alone; M6 and
  M7 (the publish first, and between the row and the arm) by the hostile-bus test alone; M8, M9
  and M10 (no subscription, no ring, latest-only) by the replay test alone; M11 by the subscription
  test alone; M12 and M13 (the stamp as a `datetime`, the stamp under both names) by the two frame
  tests and the replay test. The parametrized contract case doesn't catch M13 because it checks
  that the contract's fields are a subset of the frame's (`test_frontend_contract.py:215-218`);
  `test_ledger_frame_is_the_stored_row_under_the_contract_names` compares the key sets exactly.
- W139. U11's orchestrator gates, greps and replay, 2026-09-26 UTC. The gate job (`bz32ih20r`,
  `scratchpad/u11-gates.ps1`, U10's script with the `u11` names) ran at `56fd822` from 02:09:51Z to
  02:17:16Z: `tsc -b` exit 0 in 14,325 ms; the terminal and kit JSON report `titles-u11-tk.json` in
  100,230 ms, and `titles.mjs titles-u10-tk.json titles-u11-tk.json` exit 1 in 139 ms with `ADDED
  every mock event fixture matches the contract top-level keys (exact) LEDGER` and `TITLES
  before=2483 after=2484 missing=0 added=1 ... DIFFERENT`; against U09's report the same command
  prints the two ADDED lines, U10's `ledger_gate_decisions` case and this one, with `before=2482
  after=2484 added=2`; `--project tower` `24 passed` files and `230 passed` tests in 21,143 ms;
  `eslint .` exit 1 with `8 problems (8 errors, 0 warnings)` in 20,225 ms, equal to U10's line for
  line (`Compare-Object`: 0 lines); knip exit 1 in 3,672 ms, and `Compare-Object` against U10's
  output prints exactly two lines, `<= LargeTradeFtEvent  interface
  packages/kit/src/types/events.ts:352:18` and `=> ... :353:18`, because G adds `'LEDGER',` to
  `CONTRACT_EVENT_TYPES` above that interface; `LedgerEvent` appears nowhere in knip's output, so
  the new type is reached through `WireEventMap`; `headless-tower.mjs` exit 0 in 21,942 ms, `TOWER
  HEADLESS passed=85 failed=0 console-errors=0`; the full pytest `8438 passed, 2 skipped, 26
  deselected, 242 warnings in 256.74s` (262,628 ms), which is U10's 8429 plus nine: four new tests
  in the runner file (119 at P, 123 at G; R's fifth failure is the allowlist test, which existed
  before), and in the websocket files the contract's new parametrized LEDGER case, the two frame
  tests, the replay test and the subscription test; ruff `All checks passed!` in 535 ms. A new
  `git worktree add --detach` at R `0f599fd`, with 0 `__pycache__` under `src` and `tests`, ran R's
  runner pytest in 6,131 ms and the four websocket files in 6,922 ms to the same failures, so there
  is no Python warm-up; the worktree was removed with `git worktree remove --force`. The deploy
  check's two ends: the image `booksmart-booksmart` was created 2026-09-25T16:34:55.918892341Z; a
  throwaway `docker run --rm --entrypoint python` of it printed `False` in 1,800 ms for `'LEDGER' in
  VALID_TOPICS` alone, and `False False` in 1,327 ms for the brief's two-part import; on scratch at
  `56fd822` the same import printed `True True`. No running container was touched. The greps, at
  `56fd822`: `git grep -n -e "'LEDGER'" -e '"LEDGER"' -e LedgerEvent -- frontend/src frontend/apps
  frontend/packages` prints only `packages/kit/src/types/events.ts:56`, `:555`, `:556` and `:611`,
  `services/mock/fixtures/events.ts` lines in `:1102-1249`, and `services/mock/history.ts:16`,
  `:170`, `:189`, `:823` and `:827` (U10's history domain); the control `'EPISODE'` prints 35 lines,
  so the command finds a subscribed topic when one exists. A search for `SLOW_EVENTS` over
  `frontend/` without `node_modules` finds `orchestrator.ts:36` and `:118` only. The header of
  `orchestrator.ts:2` says the mock emits EVERY contract event type, which was already untrue before
  U11 (EPISODE and NEWS_STATE aren't in `SLOW_EVENTS`); pre-existing, mentioned and not touched. The
  replay: `scratchpad/u11-redo.ps1 b` on a new branch `run3-u11b` cut at `f86a7f9`, from 02:19:24Z
  to 02:21:27Z, ran P, R, G and M1 to M13 from the final brief: commits `4548f6b`, `0f3ae9d` and
  `9167f59`, whose trees (`befb50b`, `1ae1b2c`, `ca311cf`) equal `run3-u11`'s; every red message
  the brief names printed again (35 `No serializer registered for GateDecisionLogged` failures, each
  printed twice by `--tb=line`, 37 `FAILED` lines, the three unpack errors, the allowlist line, the
  kit diff line `-   "LEDGER",`); each mutant failed the same set as in W138 and each revert ended
  `lines=0`; the slowest command was G's websocket pytest at 7,238 ms and the commits took 1,169,
  2,051 and 1,447 ms. Scratch was switched back to `run3-u11` at `56fd822`, clean apart from the
  untracked briefs and `missing-by-file.mjs`; U12 is cut from there.
- W140. U12's research, 2026-09-26 UTC, at scratch `56fd822` unless a line says the main tree.
  The alert seams: `MonitoringService._send_monitoring_alert(severity, text)`
  (`monitoring/service.py:1291-1295`) has exactly two callers, `_evaluate_thresholds` (`:1253`) and
  `_deliver_alert` (`:1299`), and `_deliver_alert` is reached only through `_safe_alert` (`:1283`)
  from three sites: the reconnect rate (`:1332`, WARNING, a count in scope), the indicator reset
  (`:1356`, INFO, no reading at all) and the pipeline duration (`:1388`, WARNING, `duration_ms` in
  scope). In the threshold path the rule is `state_key = rule.get("id", key)` (`:1204`), the value
  `snapshot.get(key)` (`:1213`), the message the rule's template (`:1250`), and `now` is the cycle's
  wall clock, `datetime.now(timezone.utc)` at `:577` passed in at `:623`. The service's instrument
  is `self._instrument = instrument or get_active_product().root_symbol` (`:423`), never `None`,
  and `main.py:3574` passes `instrument=product_spec.root_symbol`; `_active_product_id()` (`:48-54`)
  can return `None` and is used only for the rendered text. The bot's routing
  (`telegram/bot.py:679-688`) sends a CRITICAL to `monitoring_critical_thread_id` when one is set
  and everything else to the monitoring topic, so which topic an alert went to is a function of its
  severity and the profile, not a fact the alert path holds. The mockup's MONITOR table
  (`docs/tower-mockup.html:1249`) shows Severity, Rule, Value, Product, Fired and Sent to, and
  marks some rows `shared`; its design note (`:1234`) says a row belongs to one product unless
  marked shared. The live rates, from full captures of each product's docker log
  (`scratchpad/u12-logall-<container>.txt`, each from the container's start at 16:35:33Z on
  2026-09-25 to about 02:35:38Z on 2026-09-26, the newest stamp checked near now): GC 16
  `monitoring.alert_fired`, 1 `monitoring.reconnect_rate_alert`, 3 `monitoring.indicator_reset`, 0
  `monitoring.pipeline_duration_alert` and 0 `monitoring.alert_send_failed`; ES 15, 0, 2, 0, 0; NQ
  14, 0, 2, 0, 0. The control, the scheduler's own lines in the same captures, counts 426, 478 and
  476, so the captures are whole. That is 17 to 20 [WRONG: 16 to 20; NQ's 14 + 0 + 2 + 0 is 16,
  W143] alerts per product in ten hours, about 40 to 50
  a day. The fired keys were `bridge.heartbeat_rtt_ms` (WARNING), `bridge.feed_age_seconds.warning`
  (WARNING), `bridge.feed_age_seconds` (CRITICAL), `event_loop.lag_ms` (WARNING), and on ES
  `recorder.write_errors` and `recorder.ingest_loss_rows` (CRITICAL); each product fires its own
  copy of a bridge rule. The migration chain: `alembic` 1.18.4; `ScriptDirectory` over
  `alembic/versions` gives heads `['0047']` and 47 revisions in 773 ms; in the main tree at
  `a04532e9`, `git log --all --name-only --format='' -- alembic/versions` names a `versions/0048`
  path 0 times and `versions/0049` 0 times, and the control `versions/0047` 3 times. `alembic/env.py:26` sets `target_metadata =
  Base.metadata` and `:22` mentions autogenerate; `core/models.py` carries no `__table_args__` and
  no `Index(`, and `GateDecisionLogModel` declares only `index=True` on `at` (`:328`), whose default
  name `ix_ledger_gate_decisions_at` is the one 0043 creates, while 0043's `(instrument, side, at)`
  lookup index (`0043:56-59`) is in no model. Offline SQL works: `python -m alembic upgrade
  0042:0043 --sql` exited 0 in 1,121 ms and printed `BEGIN;`, the DDL, `UPDATE alembic_version SET
  version_num='0043' WHERE alembic_version.version_num = '0042';` and `COMMIT;`
  (`scratchpad/u12-probe-sql.txt`). `scripts/deploy.ps1:572-575` runs `alembic upgrade head` and
  aborts the deploy on a failure. Retention exists only on hypertables (0002, 0013, 0016, 0020,
  0035); 0043's plain table has none. `system_metrics.value` is `Numeric(20, 4)` because
  `numeric(14,4)` overflowed at 10^10 on 2026-07-24 and froze every metric write (0024,
  `core/models.py:401-405`). The live database, main tree, read-only `psql`: `alembic_version` is
  `0047`; `information_schema.tables` has no `monitoring_alerts`; `system_metrics.instrument` over
  the last 15 minutes is `ES` 2112, `GC` 1968, `NQ` 2016 rows, so the monitoring rows carry the
  root; `ledger_gate_decisions.instrument` carries `ESZ6`, `GCZ6`, `NQZ6`, the contract. The test
  mechanics: `tests/episodes/ddl_reader.py` holds `VERSIONS`, `created_columns` (which raises
  `AssertionError("no migration creates <table>")`), `shipped_columns`, `model_columns`, `reverses`
  (the names a `downgrade` DROPs) and `chain_link`; `tests/` has no `__init__.py` and
  `tests/episodes/` has one, so pytest's prepend mode puts `tests/` on `sys.path` and `from
  episodes.ddl_reader import ...` resolves from a file at `tests/`; `import tests.episodes...`
  fails because site-packages holds a regular `tests` package; ruff files `episodes` as third-party
  and `alembic` and `booksmart` as first-party [WRONG for `alembic` from `tests/`, where ruff sorts
  it as third-party, as W141's first dry run measured]. `tests/test_core_postgres_migration.py:67-77`
  compares 0005's table list with every public model table not in `PREEXISTING_MIGRATION_TABLES`
  (`:11-40`), so a new public model fails it unless that set names the table. Nine test modules
  run `Base.metadata.create_all` over the whole metadata on SQLite (`test_settings_actions.py:22`
  and eight `tests/websocket/test_history_*.py`, `test_history_ledger_gate_decisions.py:63` among
  them), so a new model joins every one of those schemas; three more pass a filtered table list. Nothing under `tests/` loads `ScriptDirectory`. A
  duplicate number, measured in `scratchpad/u12-dupchain-a/` (the 47 migrations plus two files
  both declaring revision `0048` on `0047`): `ScriptDirectory(...).get_heads()` returned `['0048',
  '0048']`, `walk_revisions` 48, with `UserWarning: Revision 0048 is present more than once`, exit
  0 in 1,093 ms; so a head count catches a second 0048 as well as a fork. The pinned image
  `timescale/timescaledb:2.26.1-pg16` (`docker-compose.yml:332`) is on the host, and scratch's
  `core.hooksPath` is `scripts/hooks`, so a dry-run commit runs the pre-commit gates.
- W141. U12's dry runs, replay, proof and gates, 2026-09-26 UTC, on scratch `towerdry/` branch
  `run3-u12` cut at `56fd822`; outputs in `scratchpad/u12-*.txt`, `u12b-*.txt` and
  `u12first-times.txt`. **W140's "ruff files ... `alembic` ... as first-party" is WRONG for
  `tests/`**: the first dry run (03:04:02Z) applied R, got the four named failures, and then R's
  `ruff` exited 1 with I001 on `tests/test_core_postgres_migration.py`, because from `tests/` ruff
  sorts `alembic` as third-party beside `episodes` and `booksmart` as first-party, so `from
  alembic.script import ScriptDirectory` needs a blank line before `from booksmart.core import
  models`. Inside `alembic/` it is first-party: `env.py:8-11` keeps `from alembic import context`
  in a block of its own after `sqlalchemy`'s. R's and G's commits both failed at the pre-commit hook
  (`r4` and `g4` exit 1), while the six mutants on the uncommitted tree failed as predicted. R.2's
  replacement text was fixed in the brief, scratch reset with `git reset -q --hard HEAD`, and the
  second dry run (03:05:09Z, `u12-times.txt`) passed end to end: R `bc7776f` (`4 failed, 5 passed`
  with the four named messages, ruff clean, hook passed), G `0e99fde` (`9 passed`, ruff clean, hook
  passed), and M1 to M6 each failing exactly the tests the brief names (M1 the columns and model
  tests, 2 failed 7 passed; M2 the model test, 1 and 8; M3 the chain-link and chain-head tests, 2
  and 7; M4 the downgrade test, 1 and 8; M5 `test_0005_covers_all_core_model_tables_not_already_migrated`
  alone, 1 and 8; M6 the columns and model tests, 2 and 7), each revert `CHECK clean exit=0
  lines=0`. Times: R's pytest 2,788 ms, R's commit 1,533, G's pytest 2,794, G's commit 1,161, each
  mutant's pytest 2,657 to 2,969. **The replay** (03:11:13Z, `u12b-times.txt`) ran the final brief
  text in a new worktree at `56fd822` on branch `run3-u12b`, with no `frontend/node_modules` (the
  log's `node_modules=False`): R `541bf47` and G `bf67969` have the same trees as the dry run's (R
  `ea7a47b4083422eb7d9b55ec628ab1d60e1847ac`, G `3a4778f6e339c62d688dba870d3c2c8c82dc6be5`), every
  mutant failed the same set, and the slowest command was R's pytest at 3,544 ms. A second new
  worktree, `u12-cold-r` at `56fd822` with R applied and no bytecode, ran R's pytest to the same
  four failures in 3,178 ms by `check.mjs` (3,273 by the wrapper) while the full suite ran beside
  it, and ruff in 146 ms. `scripts/hooks/pre-commit` (90 lines) names `node`, `npm` or `frontend` 0
  times and `python` 15 times, and the helpers ran with no `node_modules`, so U12 needs no `npm ci`
  and no warm-up. **The full gates** at `0e99fde` (03:06:02Z to 03:10:27Z,
  `u12-gates-times.txt`): `8443 passed, 2 skipped, 26 deselected, 242 warnings in 258.82s` (264,538
  ms by the wrapper), five more than U11's 8438 (the four new tests and the chain-head test); ruff
  `All checks passed!` in 322 ms. **The proof**, `tasks/tower-plan/U12-migration-proof.ps1`: its
  first version printed the values without comparing them, so it proved nothing and was rewritten
  to compare every result with its expected lines before any run was counted. Against `towerdry` at
  `0e99fde` it printed `PROOF ok ms=11689` (11,911 ms wall), and again at 03:15Z `PROOF ok
  ms=10223` (10,448 ms wall) with exactly the eighteen lines U12's gate 12 lists
  (`u12-proof-run3.txt`); `alembic upgrade` and `downgrade` print nothing through `env.py`, and
  `current` prints only `0048 (head)`. `docker ps -a --filter "name=u12-proof" -q` counted 0 after
  each run. Two planted defects in a worktree `u12-neg`: N1, the index on `(at)` alone, failed at
  `indexes`; N2, a downgrade of `pass`, failed at the second `objects` check, which printed `4`
  again. In the same worktree, a duplicate `0048_dup.py` made `python -m alembic upgrade head --sql`
  exit -1 with `UserWarning: Revision 0048 is present more than once` and `FAILED: Multiple head
  revisions are present for given argument 'head'; please specify a specific target revision,
  '<branchname>@head' to narrow to a specific head, or 'heads' for all heads` (1,194 ms,
  `u12-dup-upgrade.txt`), and M3's fork on `0046` printed the same `FAILED` line (1,140 ms,
  `u12-fork-upgrade.txt`); so the deploy's `alembic upgrade head` refuses both, and the chain-head
  test catches both first. **The re-glob**, main tree at `a04532e9`, 03:09:08Z: `versions/0048` 0,
  `versions/0049` 0 and the control `versions/0047` 3 in `git log --all --name-only`;
  `Get-ChildItem alembic\versions -Filter '0048_*'` 0 against the control `0047_*` 1; `git ls-tree
  --name-only HEAD alembic/versions/` ends at `alembic/versions/0047_narrative_shadow_envelope.py`.
  **The live database**, sanctioned read-only `psql -At` at 03:12:14Z: `alembic_version` `0047`,
  `monitoring_alerts` columns `0`, no index rows, exit 0 in 296 ms. **Autogenerate**: a grep for
  `autogenerate` over scratch outside `frontend/` finds only the comment at `alembic/env.py:22`, so
  nothing in the tree runs it; `env.py:31-36`'s `MIGRATION_MANAGED_INDEXES` names four indexes,
  and 0043's `ix_ledger_gate_decisions_lookup` (`0043:56-59`), a migration-only index of the same
  kind as 0048's, isn't among them. **The final brief**, 03:15Z: copied to scratch; on a new
  worktree at `56fd822`, `apply-edits R --check` printed `APPLY R CHECK ok ops=4 files-written=2
  (nothing written)` and G `APPLY G CHECK ok ops=2 files-written=2 (nothing written)`; on `0e99fde`,
  M1 to M6 each `CHECK ok ops=1`; the worktree was removed with `git worktree remove --force`, as
  were `u12-cold-r`, `u12-neg` and `u12-replay` before it. Scratch is left on `run3-u12` at
  `0e99fde`, clean apart from eleven untracked files (the U04 to U12 briefs,
  `U12-migration-proof.ps1` and `missing-by-file.mjs`).
- W142. U13's research, 2026-09-26 UTC, every file read on scratch at `0e99fde` (U12's G) unless a
  line says otherwise. **The send.** `MonitoringService._send_monitoring_alert(severity, text)`
  (`monitoring/service.py:1291-1295`) renders with `format_monitoring_alert(severity, text,
  instrument=_active_product_id())` and awaits `self._bot.broadcast_monitoring(rendered,
  severity=severity)`. Its callers are the threshold path (`:1253`, awaited in
  `_evaluate_thresholds` with no `try`) and `_deliver_alert` (`:1299`, which logs
  `monitoring.alert_send_failed` on any exception); `_deliver_alert` is scheduled as a task only by
  `_safe_alert` (`:1283`). **What each site holds.** Threshold (`:1249-1253`): `severity`,
  `message` (the rule's template, `:1250`), `state_key = rule.get("id", key)` (`:1204`), `value =
  snapshot.get(key)` (`:1213`, a float: the snapshot is built from `MetricPoint.value` at `:604`),
  and `now`, the cycle's wall clock (`:577`, passed at `:623`). For a `delta_gt` rule `value` is
  the cumulative gauge, which is also what its template formats (`:272-282`). Reconnect
  (`:1331-1337`): WARNING, `now` in scope (`:1312`), the window's count `len(self._reconnect_window)`
  in the text. Indicator reset (`:1356`): INFO, no reading and no `now`. Pipeline (`:1385-1388`):
  WARNING, `now` (`:1372`) and `duration_ms`, whose gauge (`:1373`) and cooldown key (`:1378`) are
  both named `options.pipeline_duration_ms`. **The writer.** The service keeps `batch_writer` as
  `self._batch_writer` (`:419`); `main.py:3562-3575` passes it the recorder stack's writer object,
  and `_collect_recorder_metric` (`:807-829`) publishes `recorder.enabled` as 1.0 and
  `recorder.rows_written` only when that object isn't `None`. Live, sanctioned read-only `psql` from
  the main tree at 03:33:36Z: over the last 15 minutes each of `ES`, `GC` and `NQ` has 24
  `recorder.enabled` rows, all 1.0, and `rows_written` rising (ES 2470700 to 2471849, GC 441757 to
  442905, NQ 2791605 to 2792755), so every product's monitoring service holds a writer that flushes;
  `write_errors` sat flat at 5, 5 and 6. `BatchWriter.add` (`recorder/batch_writer.py:211-225`) is
  synchronous: it appends under a lock and returns `False` on a full queue after calling `on_loss`,
  and never awaits. `flush_once` (`:276-309`) catches per table, adds 1 to `write_errors` and calls
  `on_loss(..., kind="flush_failure")`; `_write_with_retry` (`:311-346`) makes four attempts with
  real sleeps of 0.05, 0.2 and 0.5 s between them; `_write_insert` (`:408-409`) looks the model up
  as `_TABLES[table_key]`, so a key missing from `_TABLES` (`:84-115`) is accepted by `add` and
  lost at the flush as a write error. `_session_scope` (`:517-529`) enters the injected factory's
  return value as an async context manager, which `tests/test_recorder.py:46-68`'s
  `_FakeSessionFactory` satisfies. **The loop a missing table would make.** `coverage.on_loss`
  (`recorder/coverage.py:172-213`) records one generic ingest-loss event for a table it can't map,
  the writer counts its `rows_lost` into `ingest_loss_rows` (`batch_writer.py:205-208`), and
  `recorder.write_errors` and `recorder.ingest_loss_rows` are CRITICAL rules at `delta_gt 0` with
  `sustain 0` (`service.py:272-305`). So if the image ran against a database without 0048, each
  alert row would fail, fire those two CRITICALs, and queue two more rows that fail in turn,
  bounded by each rule's 600 s cooldown (`_COOLDOWN_SECONDS`). `deploy.ps1` applies `alembic
  upgrade head` before `up -d` and aborts if it fails (scratch `scripts/deploy.ps1:623-636`), so the
  deploy path never runs the image without the table. **The deployed image**, built
  2026-09-25T16:34:55Z: a throwaway `docker run --rm --entrypoint python booksmart-booksmart -c
  "...print(hasattr(MonitoringService, '_record_alert'), 'monitoring_alerts' in _TABLES)"` printed
  `False False`, exit 0 in 2,073 ms, and left no exited container. **The tests.** At `0e99fde`
  `tests/test_monitoring.py` gives `106 passed` (9,796 ms by `check.mjs`). Its `:916` is the only
  test line that calls `_deliver_alert`, and no test calls `_send_monitoring_alert` or
  `_safe_alert` (a grep over `tests/`). `tests/test_monitoring_db_threshold.py:51-52` drives
  `_evaluate_thresholds` twice, 121 s apart, as the threshold path's ACT; `_drain_alerts`
  (`test_monitoring.py:976-980`) yields three times for `_safe_alert`'s tasks; the clock is patched
  as `patch("booksmart.monitoring.service.datetime")` (`:872`, `:899`), the logger as
  `_SERVICE_LOGGER = "booksmart.monitoring.service.logger"` (`:203`). `core/logging.py:55` sets
  `cache_logger_on_first_use=True`, so an assertion through `structlog.testing.capture_logs` depends
  on whether the module's logger was used first; patching the logger doesn't. Other constructions
  with a writer (`tests/test_tape_persistence_guard.py:153-215`, writers with no `add`) call only
  `_collect_recorder_metric` or pass `batch_writer=None` to the threshold path (`:236`). Ruff here
  selects no `ARG` family (`pyproject.toml:93-104`, and `:122` says why), so a parameter P threads
  and doesn't read yet fails no lint. `MonitoringAlertModel` (`core/models.py:409-423`) has the
  seven columns U12 shipped.
- W143. U13's dry run, replay and gates, 2026-09-26 UTC, on scratch `towerdry/` branch `run3-u13`
  cut at `0e99fde`; outputs in `scratchpad/u13a-*.txt` and `u13b-*.txt`, run by
  `scratchpad/u13-replay.ps1 -tag <a|b> -root <worktree>` (P, R and G each as apply, pytest, ruff,
  commit, stopping at a failed commit; then M1 to M14 each as apply, pytest `--tb=no`, revert,
  clean). **The dry run** (03:51:01Z to 03:52:26Z, `u13a-times.txt`) passed end to end on the
  first attempt, with no brief edit: P `956c1f8` (`106 passed`, 8,690 ms by `check.mjs`; ruff clean;
  hook passed; `2 files changed, 42 insertions(+), 9 deletions(-)`), R `a2d005e` (`9 failed, 1
  passed in 1.40s`, the nine named `FAILED` lines, seven `E` lines `AssertionError: expected one
  monitoring_alerts row, got []`, the failing-write test's `expected one write attempt, got []`, the
  recorder test's `assert (0, 0) == (1, 0)`; the no-writer test passes; the failed-send test prints
  a captured `monitoring.alert_send_failed` traceback ending `RuntimeError: telegram down`, which is
  its planted fault; `1 file changed, 224 insertions(+)`), G `c30bc86` (`116 passed in 7.91s`,
  10,021 ms; `2 files changed, 24 insertions(+)`). M1 to M14 each failed exactly the named set: M1
  the nine (9 failed, 1 passed), M2 the failed-send test, M3 the failing-write test, M4 and M6 the
  threshold test, M5 and M13 the reconnect test, M7 the threshold, reconnect, reset and pipeline
  tests (4 failed, 6 passed), M8 the text-not-rendered test, M9 the recorder test, M10 the
  no-writer test, M11 the reset test, M12 and M14 the pipeline test; each revert `APPLY M<i>R ok`
  and each clean check `CHECK clean exit=0 lines=0`. Mutant pytests took 3,413 to 4,443 ms (M9's
  includes the writer's 0.75 s of retries). Numstat: `<base>..P` `35 8 service.py` and `7 1
  tests/test_monitoring.py`, the one deletion there the ACT line `await
  svc._deliver_alert("Feed reconnect rate high", severity="CRITICAL")`; `P..R` `224 0`; `R..G` `22
  0 service.py` and `2 0 batch_writer.py`. P's eight `service.py` deletions are the lines it replaced:
  the threshold call, the three signatures, the `create_task` line, `_deliver_alert`'s send, and the
  reset and pipeline `_safe_alert` calls (the reconnect call was multi-line and only gained lines).
  The range touches four paths, none under `frontend/` and none Markdown, and the `'*.py'` control
  prints the four. **The full gates** at `c30bc86` (background, finished about 03:55Z): `8453
  passed, 2 skipped, 26 deselected, 242 warnings in 244.95s` (251,239 ms by the wrapper), ten more
  than U12's 8443; ruff `All checks passed!` in 462 ms. **The replay** (03:58:00Z to 03:59:25Z,
  `u13b-times.txt`) ran the brief (hash `4278...6978`, whose edit blocks are the final ones) in a
  new worktree `u13b-wt` at `0e99fde` on branch `run3-u13b`, with `node_modules=False` and no
  `__pycache__` under `src/` or `tests/`: commits `9439fa4`, `5f8109e`, `9304f60`, with the same
  trees as the dry run's (P `7f8c4d235316c18a5eed86b3c952749869da65f0`, R
  `3ba4b01190be8a16e841f5e82af4c1127a2b0367`, G `a39780764b0c905f3211e1ee1a5cf7221b3de324`), and
  every pytest's `FAILED` lines, summary counts and clean checks equal to the dry run's (31 files
  compared with the durations masked; the one difference was the local-time stamp on R's captured
  `monitoring.alert_send_failed` line). Times cold: P's pytest 10,238 ms (the slowest), G's 9,993,
  R's 4,485, the commits 1,065 to 1,429, the mutants 3,232 to 4,362; so U13 needs no `npm ci` and no
  warm-up. The worktree was removed with `git worktree remove --force`. **The final brief** (after
  the gates were written, hash `5C2C...9771`): copied to scratch; in a detached worktree at
  `0e99fde`, `apply-edits P --check` printed `APPLY P CHECK ok ops=8 files-written=2 (nothing
  written)` and R `ops=1 files-written=1`; at `956c1f8`, G `ops=3 files-written=2`; on scratch at
  `c30bc86`, M1 to M14 each `CHECK ok ops=1 files-written=1`; the worktree was removed. **M7's
  kill** rests on the tests' default product: with neither `BOOKSMART_PROFILE` nor
  `RITHMIC_ROOT_SYMBOL` set, the active-instrument provider falls to `GC`
  (`core/active_instrument.py:234`, `:244`, `:713-716`), while the tests build the service for `ES`;
  this host's PowerShell has neither set (`[bool]` False for both, `PATH` True as the control).
  **The deploy gates, measured before the deploy.** The image import (`docker run --rm --entrypoint
  python booksmart-booksmart -c "..."`) printed `False False`, exit 0, 1,504 ms, against the image
  built 2026-09-25T16:34:55Z, leaving no exited container; on scratch at `c30bc86` the same import
  printed `True True`. U13's gate 13 ran verbatim from the main tree at 04:02Z in 1,142 ms:
  `booksmart newest=2026-09-26T04:00:38.839492Z alerts=20 write_failed=0 record_failed=0`, ES 17,
  NQ 16, each `newest=` 04:00:38Z (the scheduler's five-minute job, 90 s before the run), then
  `ERROR:  relation "monitoring_alerts" does not exist`, exit 1, as expected before 0048. An earlier
  capture at 04:00:40Z (`u13-gatelog-<service>.txt`, 206 to 252 ms each, 2,029, 4,321 and 3,534
  lines) counted `monitoring.alert_fired` 16, 15, 14, `reconnect_rate_alert` 1, 0, 0,
  `indicator_reset` 3, 2, 2, `pipeline_duration_alert` 0, 0, 0, `alert_no_loop` 0, and the
  recorder's failure line for other tables as the literal `"event": "recorder.batch_write_failed
  table=bbo_quotes rows=104"` 5, 5 and 6 times (the `write_errors` 5, 5, 6 W142 read), so the
  gate's `table=monitoring_alerts` pattern counts a real line format. These are W140's counts:
  no alert fired between 02:35Z and 04:00Z on a Saturday. **PR194 was wrong by one**: NQ's
  14 + 0 + 2 + 0 is 16, so the ten-hour range is 16 to 20, not 17 to 20; marked in PR194 and W140.
  Scratch is left on `run3-u13` at `c30bc86`, clean apart from twelve untracked files (the U04 to
  U13 briefs, `U12-migration-proof.ps1` and `missing-by-file.mjs`), counted by `git status
  --porcelain --untracked-files=all`.
- W144. U14's research, 2026-09-26 UTC (04:14Z to 04:19Z), on scratch `towerdry/` at `c30bc86`
  (U13's G; `git rev-parse HEAD` printed `c30bc8677c6854f91129697a5e7887f7293b2f6e`). Line numbers
  are at that sha. **The history seam.** `get_history` (`websocket/history_api.py:1185-1235`)
  resolves the key through `_resolve_key`; for `keying="product"` that is `return str(explicit or
  self._active_root())` (`:1405-1406`), never `None`, so the empty-page branch at `:1209-1212`
  can't fire for it. `_load_rows` filters `key_col == key` unless the key ends in `%` (`:1478-1483`),
  orders by the spec's `ts_attr` descending with the limit (`:1519`), keeps a same-stamp boundary
  group whole (`:1523-1531`), returns `[]` on any load exception (`:1532-1534`) and sorts ascending
  by `ts_attr` (`:1535`). The reply's `instrument` is `(key or "").rstrip("%")` (`:1235`).
  `_active_root` is a static method reading the active-instrument provider (`:1429-1433`).
  `_DomainSpec` (`:842-855`) says `product_stamped` is for `optional` domains "whose
  ``instrument`` the writer stamps with a contract". The one existing `product` domain is
  `market_briefs` (`:957-963`). `DOMAINS` ends with `ledger_gate_decisions` (`:1041-1051`);
  `normalize_gate_decision_history` is `:677-702`, followed by `normalize_market_brief_summary`
  at `:705`; `_f` and `_iso` are `:104-105` and `:112-113`. `DEFAULT_LIMIT = 1000` (`:81`),
  `PAGE_BYTE_BUDGET = 240 * 1024` (`:93`). The `booksmart.core.models` import block (`:44-64`)
  is alphabetical and has `LiquidityRegimeModel,` then `SessionCVDModel,` (`:56-57`), the slot for
  `MonitoringAlertModel,`. **The table and its writer.** `MonitoringAlertModel`
  (`core/models.py:409-423`): `id` BigInteger autoincrement, `at`, `instrument`, `severity`,
  `rule`, `value` DOUBLE PRECISION nullable, `message`; the same `id` type as
  `GateDecisionLogModel` (`:324`), whose rows U10's tests insert on SQLite. `_record_alert`
  (`monitoring/service.py:1306-1325`) queues `at`, `instrument=self._instrument`, `severity`,
  `rule`, `value` and `message=text`, where `text` is the string before
  `format_monitoring_alert` renders it for Telegram (`:1300-1303`). The rule table's five rules that
  fired live (`service.py:184-282`): `bridge.heartbeat_rtt_ms` WARNING gt 5000;
  `bridge.feed_age_seconds` CRITICAL gt 180; its WARNING tier, id
  `bridge.feed_age_seconds.warning`, gt 60 with ceiling 180; `event_loop.lag_ms` WARNING gt 2000;
  `recorder.write_errors` CRITICAL delta_gt 0; each template formats `{value:.0f}`. The reset site
  stores `rule="indicator.reset"`, `value=None`, INFO, text `Indicator state reset ({reason})`
  (`:1394-1398`). **What fired.** Re-tallied this run from the three `u13-gatelog-<service>.txt`
  captures of W143 (PowerShell `Select-String -SimpleMatch 'monitoring.alert_fired'`, then a regex
  on `"key": "...", "severity": "...", "message": "..."`): 45 lines parsed, matching W143's 16 +
  15 + 14. By key and severity, with the reading each message quotes: `bridge.heartbeat_rtt_ms`
  WARNING 19 (5073 to 21971), `bridge.feed_age_seconds.warning` WARNING 15 (68 to 137),
  `bridge.feed_age_seconds` CRITICAL 7 (187 to 224), `event_loop.lag_ms` WARNING 2 (2554 to 7379),
  `recorder.write_errors` CRITICAL 1 (5), `recorder.ingest_loss_rows` CRITICAL 1 (2325). The
  log's field is `key` and carries the state key (the warning tier logs
  `bridge.feed_age_seconds.warning`); an earlier regex on `"rule":` in this run matched nothing
  for that reason, not for want of lines. The `indicator_reset` lines in the same captures: GC
  reconnect 2 and daily 1, ES reconnect 1 and daily 1, NQ reconnect 1 and daily 1. **Retention.**
  `websocket/hello.py:25-36` lists ten range-picker groups (`bars`, `volume_profile`, `delta`,
  `svi`, `events`, `hedging`, `uoa`, `level_reactions`, `signal_events`, `options_strikes`); no
  history domain added since, `ledger_gate_decisions` included, has an entry. **The contract and
  its tests.** `frontend/contract/ws_contract.json:69` is the last history entry
  (`ledger_gate_decisions`, no trailing comma), `:70` closes `history`. In
  `tests/websocket/test_frontend_contract.py` the `core.models` import block (`:30-50`) has
  `LiquidityRegimeModel,` then `SessionCVDModel,` (`:42-43`); the fixture dict ends with the
  `ledger_gate_decisions` entry (`:389-396`); `:399-400` compares the contract's history keys with
  `DOMAINS`, and `:403-411` is the parametrized normalizer check, whose `DOMAINS[domain]` raises
  `KeyError` for a contract domain the backend lacks. No other Python test iterates `DOMAINS`
  (a grep for `in DOMAINS\|DOMAINS\)\|DOMAINS\.items\|DOMAINS\.keys` over `tests/`: every other hit
  names its own domain). **The kit.** `types/history.ts:59-62` ends the domain list with the
  ledger's two comment lines and name. The mock (`services/mock/history.ts`): the `fixtures/events`
  import block `:13-22` (`EPISODE_SHAPES,` first); `CURSOR_FIELD` `:36-70`, ending with the
  ledger's comment and `ledger_gate_decisions: 'ts',`; `ISO_CURSOR_DOMAINS` `:131-157`, ending
  `'ledger_gate_decisions',`; `LEDGER_STEP` and its two-line doc comment `:168-170`; `STEP`
  `:173-190`, ending `ledger_gate_decisions: LEDGER_STEP,`; the ledger builder closes
  `ROW_BUILDERS` at `:823-830`; `getSeries` (`:836-860`) draws from `seededStream(product,
  domain)` and overwrites each row's cursor field with the cursor; `resolveInstrument`
  (`:866-873`) gives the contract for every domain but the four options families, `market_briefs`
  included. `fixtures/events.ts`: `facts` `:79-81`, `instrumentOf` (the contract) `:89-91`, the
  prng import `:13` (`pick, randFloat, randInt, roundTo, roundToTick, type Rng`), the LEDGER section
  `:1102-1185`, and `/* -- NEWS_STATE (the news store's window) ---...*/` at `:1187`, U10's
  insertion anchor. `prng.ts:35-37`: `randInt` is inclusive at both ends. The kit's contract test
  (`services/mock/fixtures/contract.test.ts`) compares the domain set with the contract's
  (`:48-51`) and, per domain, `getMockHistory(domain, 'gc', { limit: 5 })`'s reply keys with
  `{instrument, rows}`, `reply.instrument` only as a string, and every row's keys with the
  contract's list (`:72-84`). **Readers and the comparison base.** `git grep -c monitoring_alerts
  c30bc86 -- frontend/apps frontend/src` and `-- frontend/packages frontend/contract` print
  nothing, against the control `git grep -c ledger_gate_decisions c30bc86 -- frontend/packages`
  (`events.ts:1`, `history.ts:4`, `types/events.ts:1`, `types/history.ts:2`). `git diff
  --name-only 56fd822 c30bc86 -- frontend` counts 0 against 8 paths unfiltered, so U12 and U13
  changed no frontend file and U11's gate outputs are the base for U14's: scratch holds
  `titles-u11-tk.json` (853,318 bytes), `u11-eslint.txt`, `u11-knip.txt` and
  `u11-headless-tower.txt`. U11's knip output lists `LargeTradeFtEvent` at
  `packages/kit/src/types/events.ts:353:18`, a file U14 doesn't touch.
- W145. U13's gate 13 checked against W143, run 4, 2026-09-26 18:05Z to 18:10Z, from the main tree
  at `543a32df`, read-only. **The range** is already right in the brief: gate 13 says "16 to 20
  alerts in ten hours, PR194 as corrected", and no `17 to 20` is left in `tasks/tower-plan/`
  (a grep; the plan's two are the marked-wrong PR194 and W140). **The newest-line extraction had
  two defects.** (1) It read the stamp from the capture's last line (`Get-Content -Tail 1`), so a
  last line with no stamp prints `newest=none` although the capture is fresh: on a copy of W143's
  `u13-gatelog-booksmart.txt` with `Traceback (most recent call last):` appended, the old
  extraction printed `none` and `Select-String ... | Select-Object -Last 1` printed
  `2026-09-26T04:00:38.839492Z`; on the three unplanted captures both extractions print the same
  stamp (04:00:38.839492Z, .824729Z, .829495Z), 81 s before 04:02:00Z. No capture line lacked a
  stamp at 04:00Z (2,029, 4,321 and 3,534 lines, every one with `"timestamp": "`), so the defect
  is latent. (2) Its pass rule, "no more than five minutes old", sat on the logs' own cadence and
  was left to the reader to compute: over today's full captures (2,235, 4,583 and 3,768 stamped
  lines from 2026-09-25T16:35:33Z to 08:31:31Z) the widest gap between consecutive stamps is 300 s
  on all three, with 2, 3 and 0 gaps a fraction over 300 s and no stamp going backwards by more
  than a second, so a gate run just before the scheduler's job could fail a healthy product. The
  block now takes the last stamped line, prints `newest_age_s=` computed against the host's UTC
  clock, and passes at no more than 360. **The alert sum** counted the site line of a
  `_safe_alert` that couldn't schedule its send (`service.py:1285-1295` at `c30bc86`: the site's
  own line at `:1376`, `:1400` or `:1439` comes after `_safe_alert` returns, and
  `monitoring.alert_no_loop` or `monitoring.alert_schedule_failed` means no row was queued), which
  would read as a lost row; the block now subtracts those two counts. Both counted 0 in W143's
  captures and in today's. A grep over `src/` for the eight counted keys finds each logged at one
  site only, and none is a prefix of another event name. **The run** (18:08:11Z, 1,915 ms,
  `scratchpad/u13-gate13-v2.ps1` holds the block): `newest_age_s=` 34600, 34599 and 34602, alerts
  20, 17 and 16, `write_failed=0 record_failed=0`, then `service "timescaledb" is not running`,
  exit 1. The old block at 18:05:57Z printed `newest=` 08:31:31Z, 08:31:33Z and 08:31:30Z and the
  same counts. **The live stack is stopped**: `docker ps -a` at 18:06Z lists every product,
  caddy, nats, timescaledb, watchdog and the bridge as `Exited ... 10 hours ago`, the databases and
  products with code 0, so run 4 can make no live `psql` read; rows measured earlier keep their
  dates. The alert counts equal W143's, so no alert fired between 04:00Z and the stop.
- W146. U14's measurements, run 4, 2026-09-26 18:15Z to 18:25Z, on scratch `towerdry/` at `c30bc86`
  with `PYTHONPATH=src`, read-only. **Row size.** `scratchpad/u14-rowsize.py` imports
  `_THRESHOLDS`, formats each of the six fired rules' templates at its highest measured reading
  (PR254), builds the row the domain will send (`ts` a microsecond ISO stamp, `instrument` `GC`,
  `severity`, `rule`, `value` as a float, `message`) and sizes it as `_apply_byte_budget` does,
  `len(json.dumps(row, default=str)) + 1`: `bridge.heartbeat_rtt_ms` 188, `bridge.feed_age_seconds`
  325, `bridge.feed_age_seconds.warning` 269, `event_loop.lag_ms` 179, `recorder.write_errors` 323,
  `recorder.ingest_loss_rows` 419; last line `rules 6 max 419 min 179 rows_per_240KiB_at_max 586
  rows_per_240KiB_at_min 1372`. `scratchpad/u14-rowsize-mix.py` weights the same rows by PR254's
  counts and reads `PAGE_BYTE_BUDGET` from `history_api`: `rows 45 mean_bytes 244.0 budget 245760
  rows_per_page_at_mean 1007`, exit 0. (A first attempt ran the script inline through PowerShell's
  `python -c` and lost its inner double quotes, a SyntaxError; a script file fixed it.) **The other
  alert kinds.** `Select-String -SimpleMatch` over W143's three captures counts
  `monitoring.reconnect_rate_alert`, `monitoring.indicator_reset` and
  `monitoring.pipeline_duration_alert`: GC 1, 3 and 0; ES 0, 2 and 0; NQ 0, 2 and 0, beside
  `monitoring.alert_fired` 16, 15 and 14. GC's one reconnect-rate line is `{"window_count": 2,
  "total": 2, "event": "monitoring.reconnect_rate_alert", ...}` at 2026-09-25T18:49:16Z. So the
  captures hold eight alert kinds: the six threshold rules, the reconnect rate and the reset. **The
  table's schema.** `0048_monitoring_alerts.py:27` and `0043_ledger_gate_decisions.py:29` both read
  `CREATE TABLE IF NOT EXISTS <name> (` with no schema; U12's proof expects the index text `ON
  public.monitoring_alerts`. **The mockup's table** (`scratchpad/mockup-b3dceb55.html`, from `git
  show b3dceb55:docs/tower-mockup.html`, 208,763 bytes): `:1249` heads the columns `Severity`,
  `Rule`, `Value`, `Product`, `Fired`, `Sent to`, and the ten rows at `:1251-1260` carry GC, ES, NQ
  and `shared` in one list; the chart `#monSeverity` (`:1246`) stacks CRITICAL and WARNING per day.
  **Main tree.** HEAD moved to `2e95c89c` and then `82f85c9d` (other sessions' `tasks(screen)`
  commits); `git log --oneline 543a32df..HEAD -- src tests frontend alembic scripts deploy` counts
  0, so nothing under the product paths moved on `main` during run 4.
- W147. U14's dry run and gates, run 4, 2026-09-26 UTC, on scratch `towerdry/` with a copy of the
  brief in `towerdry/tasks/tower-plan/` (untracked there). The runner is `scratchpad/u14-run.ps1`,
  which runs every command of Run steps R and G through `cmd /c` and logs each exit and time.
  **Attempt a** (18:34:57Z to 18:36:37Z), branch `run3-u14` cut at `c30bc86` (since renamed
  `run3-u14a`, head `019a901`), no warm-up after hours with no frontend run on scratch: every
  Python, apply and commit command passed (R's pytest 7,314 ms, G's 6,411), but R's vitest, G's
  vitest and G's eslint printed `CHECK ... TIMEOUT` (25,528, 25,588 and 25,752 ms). **Warm-up**:
  the protocol's two checks from the root, first pass `TIMEOUT` both (25,481 and 25,536 ms),
  second pass `exit=0` (4,322 and 14,174 ms). **Attempt b** (18:38:20Z to 18:39:01Z), `run3-u14`
  cut again at `c30bc86`: R.1 `APPLY R ok` 285 ms; R.2 the five `FAILED` lines named in the brief
  and `5 failed, 67 passed` (9,625 ms); R.3 `Tests  1 failed | 73 passed (74)` with the title
  `history domains equal the contract history keys` and the diff line `-   "monitoring_alerts",`
  (5,761 ms); R.4 ruff clean (270 ms); R.5 `COMMIT R ok`, `3 files changed, 138 insertions(+), 1
  deletion(-)`, sha `b1c1922` (2,450 ms). G.1 221 ms; G.2 `72 passed` (6,539 ms); G.3 `75 passed
  (75)` (4,611 ms); G.4 ruff clean (308 ms); G.5 `CHECK eslint exit=0` with no problem line
  (7,786 ms); G.6 `COMMIT G ok`, `4 files changed, 138 insertions(+)`, sha `5d920c4` (2,228 ms).
  **Gates** at `5d920c4` (`scratchpad/u14-gates.ps1`, 18:39:28Z to 18:55:49Z): tsc exit 0
  (43,797 ms); the terminal and kit title report exit 0 (174,833 ms), and `titles.mjs` against
  U11's `titles-u11-tk.json` exit 1 with the two lines the brief's gate 11 quotes (201 ms); tower
  `Test Files  24 passed (24)`, `Tests  230 passed (230)` (45,241 ms); eslint exit 1, `8 problems
  (8 errors, 0 warnings)`, and `Compare-Object` against U11's saved output printed nothing
  (56,315 ms); knip exit 1, `Compare-Object` against U11's printed nothing (35,070 ms); headless
  `TOWER HEADLESS passed=85 failed=0 console-errors=0`, exit 0 (38,714 ms); full pytest `8457
  passed, 2 skipped, 26 deselected, 242 warnings in 573.14s` (586,004 ms by the wrapper); ruff
  `All checks passed!` (450 ms). Each gate ran 1.7 to 9.5 times as long as U11's same gate (U11's
  brief, gates 11 to 17). **The deploy check's two ends**: the brief's gate 16 import in a
  throwaway `docker run --rm --entrypoint python booksmart-booksmart` (image created
  2026-09-25T16:34:55Z) ended `KeyError: 'monitoring_alerts'`, exit 1, 3,886 ms; the same import on
  scratch at `5d920c4` printed `at pg product False`. No running container was touched.
- W148. U14's replay from the final text, run 4, 2026-09-26 UTC. `git worktree add
  scratchpad/u14replay -b run3-u14b c30bc86` from `towerdry/` (18:56:34Z), `frontend/node_modules`
  absent before `npm ci`, 0 `__pycache__` under `src` and `tests`; `npm ci` exit 0 in 42,145 ms
  (`added 383 packages`). The brief copied in, its SHA-256 equal to the main tree's
  (`B69C0EB0...`). **The warm-up, as protocol step 2 then read**: pass 1 vitest `TIMEOUT` 25,493 ms
  and eslint `TIMEOUT` 25,466 ms; pass 2 vitest `TIMEOUT` 25,465 ms and eslint `TIMEOUT` 25,483 ms.
  The old step 2 stops the unit there. CPU load at 19:01Z read 41% (`Win32_Processor`
  `LoadPercentage`), with 3,815 MB of 16,075 MB free. One uncapped run from `frontend/`: `node
  node_modules/vitest/vitest.mjs run src/features/flow/axisR.test.ts` `Tests  9 passed (9)` in
  21,991 ms (`setup 9.76s`, `environment 10.22s`), and `node node_modules/eslint/bin/eslint.js
  eslint.config.js` exit 0, no output, 3,926 ms. Then the capped pair twice: 4,255 and 2,497 ms,
  4,049 and 2,673 ms. Vitest wrote `node_modules/.vite/vitest/<hash>/results.json` only when a run
  completed (19:02:05Z), which is the one on-disk trace of a finished run; a killed run leaves none.
  Which of the two helped (the finished run or the reads the killed runs had already made) isn't
  separated, and PD102 doesn't need it separated. **The run** (`u14-run.ps1 -tag c`, 19:03:19Z to
  19:04:18Z): R.1 204 ms; R.2 the same five failures, `5 failed, 67 passed` (9,362 ms, the cold
  Python time); R.3 `1 failed | 73 passed (74)`, same title and diff line (4,861 ms); R.4 267 ms;
  R.5 `3 files changed, 138 insertions(+), 1 deletion(-)`, `40ba7e5`; G.1 228 ms; **G.2 printed
  `72 passed, 2 warnings in 5.63s` and then `CHECK pytest TIMEOUT after 25000 ms`** (31,898 ms
  by the runner, the kill included); G.3 `75 passed (75)` (3,487 ms); G.4 192 ms; G.5 `CHECK
  eslint exit=0` (4,170 ms); G.6 `4 files changed, 138 insertions(+)`, `000fbd3`. **Trees**: R's
  `dd0da47652ddef2c73b155611f411174103f9498` and G's `8f227de3470f973ff61ad0d8cd3cea97e7070b57`,
  equal to `b1c1922`'s and `5d920c4`'s. Gates 4 to 8 on the replay printed what the brief names
  (two subjects; R's three and G's four paths; `7`; nothing; the contract path; `91 0`, `16 0`,
  `3 0`, `28 0`). **The G.2 timeout**: pytest had finished and the process lingered past 25 s.
  G.2 rerun four times at the replay's G: 3,044 to 3,293 ms, each `72 passed`. In a second fresh
  worktree at `40ba7e5` (`u14g2`, 0 bytecode for the new code), `APPLY G ok ops=11
  files-written=4` and G.2 three times: 4,356, 3,610 and 3,573 ms, the index tree
  `8f227de3...`. Not reproduced in seven runs. Ruled out: an exit hook in the code (`atexit`,
  `pytest_unconfigure` and `pytest_sessionfinish` have no match under `src/`, `tests/**/conftest.py`
  or `pyproject.toml`; no thread, executor or engine in the two test files, their conftests or
  `history_api.py`), and cold bytecode (the fresh `u14g2` run took 4,356 ms). `check.mjs` inherits
  the child's stdio, so its `close` is the child's exit (`check.mjs:44-48`, `:72`); the linger was
  in the Python process. The tests themselves took 5.63 s against 1.05 to 1.84 s in the reruns, so
  the host was slow at that moment; the cause is not found. PD103 is the response. Both worktrees
  removed: `git worktree remove --force` unregistered `u14replay` but failed `Filename too long`
  under `node_modules`, and `rmdir /s /q "\\?\<long path>"` removed it (6,658 ms).
- W149. U15's research, run 4, 2026-09-26 UTC, from scratch `towerdry/` at `5d920c4` (U14's G;
  every line number below is at that tree). **The alert path**: `_send_monitoring_alert`
  (`monitoring/service.py:1297-1304`) renders the text, calls `_record_alert` (`:1306-1325`, which
  queues the six-field dict on the batch writer inside its own `try`), then awaits
  `self._bot.broadcast_monitoring`. It has two callers: the threshold loop awaits it with no `try`
  (`:1253-1255`), and `_deliver_alert` (`:1327-1335`) wraps it and logs
  `monitoring.alert_send_failed`; `_safe_alert` (`:1271-1295`) schedules `_deliver_alert` from
  `record_feed_reconnect` (`:1366-1374`), `notify_indicator_reset` (`:1393-1399`, `value=None`,
  `at=datetime.now(timezone.utc)`, so a test needs no clock) and `report_pipeline_duration_ms`
  (`:1431-1437`). **The send's duration**: `broadcast_monitoring` (`telegram/bot.py:679-688`)
  calls `_send_to_topic` (`:305-417`), which acquires the rate limiter (`:360`) and makes up to
  three attempts, waiting `min(retry_after or attempt*2, _MAX_SEND_RETRY_WAIT_S)` between them
  (`:45` sets 10, `:348-398`); in observe mode it returns False before sending (`:330-331`), and
  `_send_monitoring_alert` doesn't read the return. So a publish placed after the `await` waits for
  every retry and the limiter, and a send that raises skips it. **The bus**: `publish_sync`
  (`core/event_bus.py:88-98`) takes the running loop and `create_task`s `publish`, catching the one
  `RuntimeError` of no running loop and logging a warning; `publish` (`:60-86`) runs every handler
  inside that task and logs a handler's exception there. The call returns before any handler runs
  and has no raise path into its caller (PR162 held the same for U11). **The WebSocket side**:
  `_install_subscriptions` (`websocket/server.py:469-472`) subscribes `_on_event` to each of
  `EVENT_TYPES`, and runs from the constructor (`:497`) [WRONG: `:497` is inside `start()`
  (`:479-497`); the constructor subscribes nothing, which is why the tests call it, W150];
  `_on_event` (`:1068-1096`) serializes,
  dumps, buffers and broadcasts inside one `try` that logs; `_buffer_message` (`:698-710`) keeps a
  type named in `_HISTORY_TYPES` (`:302-306`, ending `"LEDGER": 50`) in a ring, a latest-only type
  in `_latest_events`, and keeps nothing for any other type; `_PERSIST_EXCLUDED_TYPES` (`:311`) is
  `{"DEPTH_SNAPSHOT"}` alone, so a ring is persisted across a restart; `serialize`
  (`websocket/serializers.py:62-71`) raises `ValueError` for an unregistered type. **The wiring**:
  `event_bus = EventBus()` at `main.py:2355` is the one plain assignment in `main()` (the other
  two buses are `shadow_event_bus` `:3311` and `specialist_event_bus` `:3397`); `WebSocketServer(`
  takes it at `:3125`; the only `MonitoringService(` call is at `:3562-3575`, in `main()`'s own
  scope (`main` opens at `:2179`, the next top-level `def` is `run` at `:6752`), and the service
  takes no bus today (`service.py:400-423`). `booksmart/monitoring/__init__.py` is one docstring
  line, so a new `monitoring/events.py` imports into `serializers.py` and `server.py` without
  loading `service.py` and its `telegram` imports. **The shape to match**: U14's
  `normalize_monitoring_alert_history` (`websocket/history_api.py:706-720`) returns `ts` (ISO),
  `instrument`, `severity`, `rule`, `value` and `message`, and `MonitoringAlertModel`
  (`core/models.py:409-423`) holds those six and `id`. **The pattern**: U11's LEDGER builds the
  frame from the row writer's own function and pops `at` into `ts` (`serializers.py:1115-1124`),
  pinned by `tests/websocket/test_new_events.py:631-661` and
  `tests/websocket/test_replay_persistence.py:444-464`, whose replay test calls
  `server._install_subscriptions()` again and `await`s `server._event_bus.publish(...)`. **The
  kit**: `CONTRACT_EVENT_TYPES` ends `'LEDGER',` (`packages/kit/src/types/events.ts:56-57`),
  `LedgerEvent` is at `:547-572`, `WireEventMap` ends at `:611-612`; in the mock,
  `EVENT_BUILDERS` ends at `services/mock/fixtures/events.ts:1339-1341`, and U14's `ALERT_CASES`
  (`:1215-1266`) and `alertFields` (`:1269-1276`) are there for U15 to reuse; `SLOW_EVENTS` is at
  `services/mock/orchestrator.ts:36`, emitted at `:118-142`. **The values**: the threshold
  snapshot is `{component.metric_name: p.value}` (`service.py:604`) with no coercion in
  `MetricsRegistry.set_gauge` (`monitoring/registry.py:65-75`), the reconnect and pipeline sites
  pass `float(...)` (`:1372`, `:1435`), and the reset passes `None`; a value `json.dumps` can't
  encode would raise inside `_on_event`'s `try`, dropping that frame with a log line and never the
  alert. **Import lengths**: one-line forms of the two test imports U15 widens measure 103
  (`from booksmart.core.models import GateDecisionLogModel, MonitoringAlertModel,
  gate_decision_to_row_dict`) and 111 characters, over ruff's 100, so both are wrapped (PowerShell
  `"<line>".Length` printed `103` and `111`; the widened `_events` import in
  `test_replay_persistence.py` printed `86` and stays on one line).
- W150. U15's decisions, run 4, 2026-09-26 UTC, same tree as W149. **A correction**: W149 said
  `_install_subscriptions` runs from the constructor; it runs from `start()` (`server.py:479-497`),
  so a test that wants frames buffered calls it itself, as U11's replay test does (PR288). **The
  values**: `scratchpad/u15-gauges.py`, an AST walk over `service.py` that prints each `set_gauge`
  call whose value is neither `float(...)` nor a float literal, printed `TOTAL 56
  NOT_FLOAT_WRAPPED 18`. Read site by site, every one of the 18 that sets a key a threshold rule
  reads sets a float (PR299 lists them); the rest set keys no rule reads (`process.cpu_pct`,
  `recorder.enabled`, `recorder.decode_errors`, the three tape and bar ages), and the public
  passthrough is called only with floats for `specialist.*` and `seed.*`. Hence PD107, no
  coercion. **The send**: `_send_to_topic` catches every exception from `send_message` itself and
  returns False (`bot.py:363-407`), so what can raise out of it is the limiter or `split_message`;
  the tests model a raise as the bot's mock raising, which reaches the same line. **The wiring
  test**: the first draft sliced `main.py`'s text from `MonitoringService(` to the next
  `event_bus=event_bus,`; with the call's keyword removed the slice runs on to `:6623` and still
  finds one (PR301), so the test now walks the AST for `ast.Call` nodes named `MonitoringService`
  and reads the call's own keywords (PR302 is the suite's precedent). **The readers**: `git grep`
  finds MONITORING_ALERT only in the mock's section heading, against two files for `'LEDGER'`
  (PR297), and `EVENT_BUILDERS` is the one `Record<ContractEventType, ...>` (PR300). **The main
  tree** moved to `dc5db1eb` (another session's `tasks(screen)` commit); `git log --oneline
  3b522d13..HEAD -- src tests frontend alembic scripts deploy config skills services` printed
  nothing, so scratch's `5d920c4` still carries the product tree U15 is written against. The
  mutants' `FAILED` sets are measured by the dry run and recorded in W151.
- W151. U15's dry run, mutants and gates, run by run 4 on 2026-09-26 and recorded by run 5 from the
  files run 4 left in the scratchpad (run 4 died before writing this note). **The audit.** Scratch
  `towerdry/` was on branch `run3-u15` at `d53e099` with a clean tracked tree (`git status
  --porcelain --untracked-files=all` lists only the fourteen untracked brief and tool copies).
  `git log` shows P `d118979` (20:12:17Z), R `e69f727` (20:12:54Z) and G `d53e099` (20:14:01Z) on
  `5d920c4`. The brief copy in `towerdry/tasks/tower-plan/` (written 20:11:05Z, 34,254 bytes) is
  the version with `MEASURE` placeholders; `git -c core.autocrlf=false diff --no-index -U0` against
  the main tree's brief (20:24:42Z, 61,633 bytes) deletes only lines that read `MEASURE` or
  `Expect: MEASURE` and the summary's "MEASURE websocket" sentence, none inside a fenced block, so
  every edit block and commit message run 4 applied is the final text's. The four tools in
  `towerdry/tasks/tower-plan/` equal the main tree's once line endings are normalized
  (`apply-edits.mjs`, `check.mjs`, `commit-step.mjs`, `titles.mjs`). **The run**
  (`scratchpad/u15-run.ps1 -tag a`, 20:12:04Z to 20:14:03Z, `u15a-times.txt`, `node_modules`
  present, no warm-up): P.1 `APPLY P ok ops=4 files-written=2` (172 ms); P.2 `116 passed`
  (11,885 ms); P.3 ruff clean; P.4 `COMMIT P ok sha=d118979 files=2`, `2 files changed, 32
  insertions(+), 16 deletions(-)`, `create mode 100644 src/booksmart/monitoring/events.py`. R.1
  `APPLY R ok ops=13 files-written=7`; R.2 the five named `FAILED` lines, `5 failed in 0.84s`, four
  `E   TypeError: MonitoringService.__init__() got an unexpected keyword argument 'event_bus'` and
  one `E   AssertionError: MonitoringService keywords: {'bot': 'bot', 'registry':
  'metrics_registry', ...}` with no `event_bus` key (2,952 ms); R.3 38 `FAILED` lines, `38 failed,
  100 passed, 2 warnings in 5.19s` (7,806 ms); R.4 `CHECK vitest TIMEOUT` (25,324 ms); R.5 ruff
  clean; R.6 `COMMIT R ok sha=e69f727 files=7`, `7 files changed, 225 insertions(+), 4
  deletions(-)`. G.1 `APPLY G ok ops=16 files-written=6`; G.2 `121 passed` (12,830 ms); G.3 `138
  passed, 2 warnings` (7,406 ms); G.4 `Tests  76 passed (76)` (18,574 ms); G.5 ruff clean; G.6
  `CHECK eslint TIMEOUT` (25,302 ms); G.7 `COMMIT G ok sha=d53e099 files=6`, `6 files changed, 59
  insertions(+)`. **The two timeouts** were the cold frontend: after an uncapped vitest run of the
  kit contract file (`u15a-warm-vitest.txt`, `Tests  76 passed (76)`, Duration 2.03s) and an
  uncapped eslint (`u15a-warm-eslint.txt`, empty), R's vitest was rerun at R's tree
  (`u15a-r4b-vitest.txt`: `Tests  1 failed | 74 passed (75)`, the failing title `contract
  enumerations match ws_contract.json > event types equal the contract event keys` and the diff
  line `-   "MONITORING_ALERT",`, 2,986 ms) and G's pair at G (`u15a-g4b-vitest.txt` `76 passed`
  2,572 ms; `u15a-g6b-eslint.txt` `CHECK eslint exit=0` 1,922 ms). The brief's gate 3 quoted
  uncapped times of 2,974 and 3,936 ms and capped 3,099 and 2,016 ms that no saved file carries;
  the replay (W152) measures its own. **The mutants** (`scratchpad/u15-mut.ps1 -tag a`, 20:17:31Z
  to 20:19:38Z, `u15a-mut-out.txt`): each of M1 to M12 printed `APPLY M<i> ok ops=1
  files-written=1`, `CHECK pytest exit=1` with exactly the `FAILED` set the brief names (M1 3, M2
  2, M3 7, M4 1, M5 1, M6 1, M7 1, M8 1, M9 1, M10 3, M11 3, M12 3; passed counts 150, 151, 146,
  152 and so on, each with `2 warnings`), `APPLY M<i>R ok`, and `CHECK clean exit=0 lines=0`; each
  test command took 9,478 to 11,786 ms. **The gates** (`scratchpad/u15-gates.ps1 -tag a` at
  `d53e099`, 20:20:04Z to 20:29:50Z, `u15a-gates-times.txt`): tsc exit 0, empty output (18,056
  ms); terminal and kit title report exit 0 (106,194 ms), and `titles.mjs` against U14's replay
  report `titles-u14b-tk.json` exit 1 with `ADDED every mock event fixture matches the contract
  top-level keys (exact) MONITORING_ALERT` and `TITLES before=2485 after=2486 missing=0 added=1
  ... DIFFERENT` (168 ms); tower `Test Files  24 passed (24)`, `Tests  230 passed (230)` (25,165
  ms); eslint exit 1, `8 problems (8 errors, 0 warnings)`, `Compare-Object` against
  `u14b-eslint.txt` printed nothing (23,867 ms); knip exit 1, `Compare-Object` against
  `u14b-knip.txt` printed exactly `LargeTradeFtEvent  interface
  packages/kit/src/types/events.ts:354:18` `=>` and the same at `:353:18` `<=` (15,832 ms);
  headless `TOWER HEADLESS passed=85 failed=0 console-errors=0` (24,532 ms); full pytest `8467
  passed, 2 skipped, 26 deselected, 242 warnings in 361.59s (0:06:01)`, exit 0 (371,082 ms); ruff
  `All checks passed!` (975 ms). **The deploy check.** `scratchpad/u15-deploy-probe.py` holds gate
  18's two imports; run 4's `True True` on scratch and `False False` against the image have no
  saved output. Run 5 doesn't start a container (the stack is stopped and the orchestrator's
  instruction for this run forbids starting any), so the image end rests on mechanism:
  `docker image inspect booksmart-booksmart` gives `Created 2026-09-25T16:34:55.918892341Z`, and
  `git grep -c --fixed-strings MONITORING_ALERT HEAD -- src` and the same for `_publish_alert` in
  the main tree at `2a46baf9` exit 1 with no output (the control `'"LEDGER"'` prints five files),
  so no tree the image could have been built from carries U15's code. **Decision on run 4's
  commits**: they stand as U15's dry run, because every block they were made from is the final
  text's; the replay in W152 is the proof that the final text makes the same three trees.
- W152. U15's replay from the final text, run 5, 2026-09-26 UTC. A fresh worktree
  `scratchpad/u15replay` on branch `run3-u15b`, cut from `5d920c4` at 23:07:21Z, with no
  `node_modules` and 0 `__pycache__` directories under `src` and `tests`. The brief and the four
  tools were copied in from the main tree (the brief's edit blocks are the ones W151 audited; run 5
  later changed only gates 3, 11 and 18 and two `RK4` references, all outside fenced blocks).
  **Protocol steps 1 and 2**: `npm ci` exit 0 (25,831 ms, `u15b-npmci.txt`); the uncapped warm-up,
  vitest `src/features/flow/axisR.test.ts` `Tests  9 passed (9)` (44,318 ms) and eslint
  `eslint.config.js` exit 0, no output (35,464 ms); then `check.mjs` vitest `CHECK vitest exit=0`
  (2,411 ms) and eslint `CHECK eslint exit=0` (1,618 ms). **The run** (`u15-run.ps1 -tag b`,
  23:09:32Z to 23:10:35Z, `u15b-times.txt`): P.1 309 ms; P.2 `116 passed` (13,796 ms, the slowest
  Python check, with no bytecode); P commit `47596cc`. R.2 the five named `FAILED` lines (3,236
  ms); R.3 `38 failed, 100 passed, 2 warnings` (8,792 ms); R.4 `Tests  1 failed | 74 passed (75)`
  with the title and the diff line `-   "MONITORING_ALERT",` (2,985 ms); R commit `40a31da`. G.2
  `121 passed` (12,000 ms); G.3 `138 passed` (7,430 ms); G.4 `Tests  76 passed (76)` (2,926 ms);
  G.6 `CHECK eslint exit=0` (4,738 ms); G commit `69b6f0f`. The `FAILED` and `E` lines of R.2 and
  R.3 equal the dry run's (`Compare-Object` printed nothing). **The trees**: `git rev-parse` over
  `run3-u15~2..~0` and `run3-u15b~2..~0` prints `e615431518b574f0c85addcfca368f9d7700a41f`,
  `7dea1abd1bc694a5d22c8c92db729f3962b5166a` and `e85a763484517bdcaad18d794cd0e7995bddcbf2` for
  both, so the replay's three commits hold the dry run's three trees. **The mutants**
  (`u15-mut.ps1 -tag b`, `u15b-mut-out.txt`): all twelve killed with the named `FAILED` sets, each
  revert `CHECK clean exit=0 lines=0`; with the durations masked, the 123 compared lines equal the
  dry run's (`Compare-Object` printed nothing); each test command took 6,678 to 7,583 ms. **The
  backend gates** from the worktree root (background job, 23:12Z to 23:18Z,
  `u15b-full-times.txt`): `PYTHONPATH=src python -m pytest tests -q` ends `8467 passed, 2 skipped,
  26 deselected, 242 warnings in 323.25s (0:05:23)`, exit 0 (330,897 ms); `python -m ruff check
  --no-cache src scripts tests` prints `All checks passed!` (711 ms). The replay's frontend gates
  weren't rerun: its trees equal the dry run's, whose gates W151 records. **Result**: U15 is done;
  its dry-run commits stand (W151), and its brief has no placeholder left.
- W153. U16's research, run 5, 2026-09-26 UTC, read on scratch `towerdry/` at `d53e099` (U15's G)
  unless it says otherwise. **The table.** Migration `0002_add_system_metrics.py:24-61` creates
  `system_metrics` (`time`, `component`, `metric_name`, `value`, `labels` JSONB), makes it a
  hypertable on `time`, compresses it with `compress_segmentby = 'component, metric_name'` after
  one day, and drops chunks after 90 days. Migration 0020 (`:84-91`) adds `instrument` and makes the
  key `(time, component, metric_name, instrument)`; 0024 widens `value`. The model is
  `core/models.py:392-406`: four key columns, `value` `Numeric(20, 4)` NOT NULL, `labels` JSONB
  defaulting to `{}`. **The writer.** `MonitoringService._metric_row` (`monitoring/service.py:1132-1140`)
  stamps `instrument=self._instrument`, the service's root, and `labels=point.labels or {}`. The
  registry splits a key at its first dot into `component` and `metric_name`
  (`monitoring/registry.py:102-107`), and `flush` gives every gauge one `now` (`:76-78`), so one
  collection cycle writes every gauge at one stamp; the cycle is 30 s (`service.py:340`,
  `_COLLECTION_INTERVAL = 30`). Labels are set at two sites only, `recorder.flush_ms_{table}`
  (`:857`, `{"table": table_key}`) and `db.hypertable_size.{table}` (`:901`,
  `{"table": table_name}`), and each repeats a table name the key already carries. **The history
  dispatcher.** `get_history` (`websocket/history_api.py:1213-1259`) rejects an unknown domain with
  `unknown_domain` (`:1216-1217`), and `trades` is the precedent for a domain with required
  parameters: `since_required` and `min_volume_required` raised before any read (`:1224-1231`).
  `product` keying returns the explicit instrument or the process's root, matched exactly
  (`:1433-1434`, `:1506-1511`). `_load_rows` reads `params = msg.get("params") or {}` (`:1512`) and
  adds per-domain filters (`:1513-1534`); its same-timestamp group completion (`:1551-1559`) can't
  fire for one series, which holds one row per stamp once `component`, `metric_name` and
  `instrument` are fixed (the key). `_WIRE_COLUMNS` (`:1084-1144`) projects four domains whose rows
  carry an unbounded or unused column; a domain outside it selects the whole model (`:1539-1545`).
  The page budget is 240 KiB (`:94`), trimmed oldest-first (`:1147-1169`), and the default cap
  1,000 rows (`:82`, `:868`). JSONB compiles on SQLite through `core/booksmart_data.py:55`, which the
  history tests' fixture imports, so a `SystemMetricModel` row can be stored in their in-memory
  store; no test stores one today (`Grep` for `SystemMetricModel` over `tests/` finds only
  `test_monitoring.py:1785-1801` and `test_migration_0020.py:77-82`, both reading the model's
  columns). **Decision against a projection**: W25 said the domain "projects four columns". It
  doesn't need to: the only column the normalizer drops is `labels`, which is `{}` on every row but
  two families' and then a one-key dict repeating the key, so selecting it costs a few bytes a row.
  That supersedes W25's projection; U16 adds no `_WIRE_COLUMNS` entry, and the drift guard at
  `tests/websocket/test_history_specialists.py:547-575` doesn't change. **The kit.** The contract
  test calls `getMockHistory(domain, 'gc', { limit: 5 })` with no params for every domain and needs
  the row keys to equal the contract's and at least one row (`packages/kit/src/services/mock/fixtures/contract.test.ts:72-84`),
  so the mock can't refuse a request without `component` and `metric_name`. `getSeries` accepts an
  array from a builder and stamps each row with the cursor (`services/mock/history.ts:852-876`), as
  `specialist_findings` uses it; `getMockHistory` applies `signal_attempts`' `outcome` filter
  before the cut (`:918-921`); `MockDataSource`'s `get_history` handler spreads the request's
  `params` into the mock's bag (`services/datasource/MockDataSource.ts:177-196`). The mock's reply
  `instrument` is the contract for every domain but four options domains (`history.ts:882-889`),
  so the two `product`-keyed domains already in the mock, `market_briefs` and `monitoring_alerts`,
  answer with the contract where the backend answers with the root; U16 follows them and leaves
  `resolveInstrument` alone. ESLint has no `camelcase` or `naming-convention` rule
  (`Grep` over `frontend/eslint.config.js` finds neither), but the builder names no snake-case
  variable anyway. **Main moved** (from the main tree, 2026-09-26T23:5xZ): HEAD `56dfa1a4`;
  `git log --oneline 2a46baf9..HEAD -- src tests frontend alembic scripts deploy config skills
  services` counts 15, all `(screen)` commits, and `git diff --name-only 2a46baf9 HEAD` over the
  same paths prints five files under `scripts/` and five under `tests/scripts/`
  (`test_first_screen_{arms,data,features,scoring,stats}.py`), which collect `155 tests collected
  in 1.92s`. So a full pytest on a `tower/integration` cut from today's `main` counts 155 more than
  the same unit on scratch, whose base is `0eba24bb`'s line: every brief's absolute full-suite count
  is scratch's record, and protocol step 5 can't compare against it. PD123 makes the gate relative.
- W154. U16's dry run, run 5, 2026-09-27 UTC. Scratch branch `run3-u16` cut at `d53e099` (U15's
  G) in `towerdry/`, which was warm from U15's runs, with the brief's edit blocks and commit
  messages as they stand in the main tree. `scratchpad/u16-run.ps1 -tag a` ran the brief's R and G
  commands in order, each through `check.mjs` as the implementer would, from 00:08:25Z to 00:08:47Z
  (`u16a-times.txt`): R.1 apply 162 ms; R.2 pytest exit 1 in 4,768 ms with nine `FAILED` lines,
  `AssertionError: system_metrics is not a history domain`, four `BadRequestError: unknown_domain`
  blocks each followed by `AssertionError:` with `- unknown_domain` and `+ component_required` (the
  third `+ metric_name_required`), two plain `unknown_domain`, `Extra items in the left set:` with
  `'system_metrics'`, and `KeyError: 'system_metrics'`, then `9 failed, 69 passed, 2 warnings`;
  R.3 vitest exit 1 in 2,827 ms, `Tests  1 failed | 75 passed (76)` on `history domains equal the
  contract history keys` with the diff line `-   "system_metrics",`; R.4 ruff 227 ms; R.5 commit
  `2da447e`, `3 files changed, 144 insertions(+), 1 deletion(-)`. G.1 apply 175 ms, thirteen OP
  lines; G.2 `78 passed, 2 warnings` in 3,629 ms; G.3 `Tests  77 passed (77)` in 2,937 ms; G.4 ruff
  205 ms; G.5 eslint 3,512 ms; G.6 commit `3af8896`, `3 files changed, 85 insertions(+), 1
  deletion(-)`. Every command finished under 5,000 ms. The brief's Run-step expectations were then
  copied from these files. **The numstat**: `git diff --numstat 2da447e 3af8896` printed `43 1`
  (the mock), `3 0` (`types/history.ts`) and `39 0` (`history_api.py`). The one removed line is
  G.10's find text, a comment line G.10 replaces with two; PD120's "G adds lines only" was wrong
  and is marked. It moves no other domain's rows: each mock domain draws from `seededStream(product,
  domain)` (PR149). **The gates** (`scratchpad/u16-gates.ps1`, 00:09:25Z to 00:18:28Z,
  `u16a-gates-times.txt`): tsc exit 0 in 19,773 ms; the terminal and kit title report 100,068 ms,
  and `titles.mjs` against U15's `titles-u15-tk.json` exit 1 with the two lines gate 11 quotes, the
  one ADDED title being the kit's `system_metrics` row-key case; tower `24 passed`, `230 passed` in
  20,308 ms; eslint exit 1, 53 lines, and knip exit 1, 36 lines, each equal line for line to U15's
  (`Compare-Object` counted 0 each); `headless-tower.mjs` `TOWER HEADLESS passed=85 failed=0
  console-errors=0` in 25,553 ms; the full pytest `8475 passed, 2 skipped, 26 deselected, 242
  warnings in 323.88s` (332,425 ms by the clock), U15's 8467 plus the eight PD123 counts (the new
  file's seven items and the contract guard's `system_metrics` case); ruff `All checks passed!`.
  **The deploy import**: `scratchpad/u16-deploy-import.py`, gate 16's `-c` text as a file, piped
  into `python -` with `PYTHONPATH=src` at `3af8896`, printed `time pg product False` (1,103 ms).
  The image side is by mechanism (PR339); the live stack is stopped, and no container was touched.
  Protocol step 5's table gains `| U16 | 8 | 8475 |`. Still to run: the replay (W155), whose
  warm-up times fill gate 2.
- W155. U16's replay and its sensitivity checks, run 5, 2026-09-27 UTC. `scratchpad/u16-replay.ps1`
  (00:21:10Z to 00:22:58Z) made a fresh worktree `scratchpad/u16replay` on branch `run3-u16b` from
  towerdry's `d53e099`, copied in the main tree's brief (`git hash-object` of both
  `97d796f6fd6ec9e8300c7294060d5a537239b72f`, the text with the planner note and `MEASURE-REPLAY`
  still in it; the two lines removed since carry no command), and found no `frontend/node_modules`
  and no `__pycache__` under `src`. `npm ci` 16,218 ms; the uncapped warm-up vitest (`Tests  9 passed
  (9)`) 32,831 ms and eslint (exit 0) 30,638 ms, both over the cap as PD102 expects; the `check.mjs`
  confirmation 2,504 and 1,602 ms. Then `u16-run.ps1 -tag b` ran the brief's eleven commands
  (`u16b-times.txt`, every one under 5,600 ms, the longest R.2's pytest at 5,532 ms): R `12dae1a`,
  G `47ab97c`. **The trees equal the dry run's**: `12dae1a^{tree}` and `2da447e^{tree}` are both
  `e068eacf...`, `47ab97c^{tree}` and `3af8896^{tree}` both `102d7afb...`. **The outputs equal the
  dry run's**: `scratchpad/cmp-runs.py`, masking times, pids, worktree paths, shas and the branch
  name, printed `differing=0` for all eleven step files. So `2da447e` and `3af8896` stand, and gate
  2 is filled from these times. **The sensitivity checks** (`scratchpad/u16-sens.py`, on `47ab97c`,
  each an exact replacement in `history_api.py` matched once, then pytest on the new test file, then
  `git checkout --` and `git status --porcelain --untracked-files=no`; `u16b-sens.txt`): S1, the
  component filter line removed, fails `test_one_series_oldest_first_and_the_cut_on_time` (1 failed,
  6 passed); S2, the metric_name filter line removed, fails the same test; S3, the component check
  removed, fails `params0`, `params1` and `params3` (3 failed); S4, the two checks swapped, fails
  `params0` only, since the empty-component case has its `metric_name` and so still reaches the
  component check; S5, `keying="optional"`, fails
  `test_own_root_by_default_and_an_explicit_root_reads_another`. Each revert left 0 status lines. The
  first attempt matched nothing: the file is CRLF, and the script now converts its needles when the
  file is. U16 has no mutation routine (PD124); these five are the plan's own check that its tests
  see the guards, not a gate.
- W156. U17's research, run 5, 2026-09-27 UTC, read on scratch `towerdry/` at `3af8896` (U16's G).
  **The design.** MONITOR is rail position 8, "Shared, the last tab", at `/:product/monitor` (design
  5.4); W84 already decided that P6 adds a "Both desks" group holding it, and the rail is built from
  `apps/tower/src/app/pages.ts:16-19` (`PAGES`, two entries, desk `Discretionary desk`), grouped by
  desk in `TowerShell.tsx:11` and `:42-61` with a hairline `tw-rhr` between groups (`:44`). The
  mockup's MONITOR (`scratchpad/mockup-b3dceb55.html:1231-1294`) has the desk "Both desks", an
  h1 "Monitor", an "Alerts by day" panel with RANGE LIVE/1D/3D/1W/1M and an SVG chart, an alerts
  table (Severity as a chip `crit` or `warnline`, Rule, Value, Product GC/ES/NQ/shared, Fired as
  `09-24 19:42Z`, Sent to `topic 24088` or `topic 1`, CRITICAL rows first), six kpi tiles, and a
  Components table (Component, State, Reading, Note), with the note "CRITICALs lead because they
  are the ones that went to the operator's phone". TO3 fills a CRITICAL with `--warn`, outlines a
  WARNING in `--warn`, and both carry the word; `--fsd3` lands only in P5; TD8 allows no chart
  library. CONTRACT check 6 asks that the MONITOR page's tests pass and `headless-tower.mjs` covers
  it; U16's gate 17 says no page reads `system_metrics` until U17; PD109 says U17's brief adds the
  `SLOW_EVENTS` entry with its reader; PD96 says there is no `sent_to` and U17 derives it from the
  severity; PD97 says an explicit root reads another product's alerts; PD98 kept the mock reply's
  contract `instrument` and left U17 to read each row's `instrument`. **Where an alert goes.**
  `telegram/bot.py:679-688` sends a CRITICAL to `monitoring_critical_thread_id` when set and
  everything else to `monitoring_thread_id`; `config/profiles/{gc,es-draft,nq-draft}.yaml:17-18`
  hold `monitoring: 1` and `monitoring_critical: 24088`, and all three are tracked (`git ls-files`
  on scratch lists them). **The backend request.** `get_history` (`websocket/history_api.py:1239-1298`)
  requires `params.component` and `params.metric_name` for `system_metrics` (`:1259-1266`) and
  answers `{"instrument": (key or "").rstrip("%"), "rows": ...}`; `_resolve_key` (`:1447-1490`)
  reads `explicit = msg.get("instrument")` and, for `product` keying, uses
  `str(explicit or self._active_root())`. The kit's request frame is
  `JSON.stringify({ ...(params ?? {}), action, reqId })` (`packages/kit/src/services/ws/protocol.ts:46`),
  so a top-level `instrument` in the request's params reaches `msg.get("instrument")`. Only login is
  rate-limited; there is no per-request limiter. **The mock.** `MockDataSource.handle('get_history')`
  (`services/datasource/MockDataSource.ts:177-196`) spreads the nested `params.params` and adds
  `before`, `since` and `limit` into `getMockHistory(domain, product, ...)`; it ignores a top-level
  `instrument`. `getMockHistory` (`services/mock/history.ts:938-974`) answers with
  `resolveInstrument` (`:916-923`), the root only for `hedging`, `options_snapshots`,
  `options_strikes` and `uoa` and the contract otherwise; `getSeries` (`:886-910`) caches per
  `${domain}:${product}` seeded by `seededStream(product, domain)`. `ROW_BUILDERS.monitoring_alerts`
  (`:866-869`) cycles `ALERT_CASES` by `Math.round((HISTORY_ANCHOR_S - ts)/ALERT_STEP) % 8`, and
  `system_metrics` (`:872-879`) returns the nine `MOCK_METRICS` (`:191-201`) per 30 s cursor with
  the root as `instrument`. `HISTORY_ANCHOR_S = 1_780_000_000` is a fixed past time, so a
  `since = now - 24h` request returns no mock row. `services/mock/orchestrator.ts`: `SLOW_EVENTS`
  (`:36-58`) ends at `'REGIME_TRANSITION',` and its two-line P14 comment; `emitSlow` runs every
  3,000 ms (1,200 in demo) for gc, nq and es, each `{product, event}` on its own rng, so an added
  event moves no other stream; `buildMonitoringAlert` stamps `MOCK_LIVE_BASE_S + 3600 +
  randInt(rng, 0, 3600)` with `MOCK_LIVE_BASE_S = 1_780_000_000`, so a live frame is newer than
  every history row. The orchestrator runs in the terminal (`frontend/src/app/providers.tsx:81`) and
  in Tower (`apps/tower/src/app/providers.tsx:49`). `MonitoringAlertEvent`
  (`packages/kit/src/types/events.ts:575-590`) is `{eventType, ts: string, instrument, severity,
  rule, value: number | null, message}` and is in `CONTRACT_EVENT_TYPES` (`:57`). **Tower's
  topics.** `TowerProductProvider.tsx:13` subscribes the active product only to
  `TOWER_TOPICS = ['KILLZONE_UPDATE', 'SIGNAL_CREATED', 'SIGNAL_UPDATED', 'MARKET_BRIEF']` through
  `replaceTopics` (`:30-32`). **The headless check** (`frontend/scripts/headless-tower.mjs`, 307
  lines, 85 checks) expects the rail `CASE,SPECS,TERMINAL` (`:106`) and the page tabs `CASE,SPECS`
  (`:115`), ends with the product switch (`:289-295`), and lists its checks in its header comment
  (`:1-7`). **Three data paths were weighed.** (A) One connection a product: rejected, because a
  client that never subscribed receives every topic (`websocket/server.py:153`, `:414`), so two
  extra connections would carry two products' whole feed for one table. (C) The active product
  only: rejected, because it contradicts the mockup's Product column, PD97 and PR270. (B) Every
  request on the active product's connection with a top-level `instrument` naming each enabled
  product's root: chosen. It is correct against the backend by the two mechanisms above, and the mock
  gains the matching branch. No current `get_history` caller passes a top-level `instrument`
  (`Grep` over `frontend/` finds it only in `get_bars`, `useChartHistory.ts:91` and `:182`, and the
  heatmap action, `fetchHeatmapHistory.ts:143`), so the branch changes no existing request.

