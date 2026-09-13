# Why work here does not converge

OWNER: booksmart-terminal-d4 (session 01)
**STATUS:** DONE. RULED 2026-09-12 (D564). Every check that decides done passed, the phase
review closed after round 2 with a Pass and no blocker, and its three findings are rows.
Deliverables: 1 `46a975ec`, fixed by `850f3cd6`; 2 `30340d22`, extended by `e937ff01`; 3
`3b109d0c` and `1c33aec4`, reworded by `344e25b0` and `37d60bee`; 4 `199409f2`, reworded by
`344e25b0`; 5 `5e846507`; 6 `cecad2c0` (round 1) and `0d75ee9a` (round 2).
**LAST UPDATED:** 2026-09-13
**DONE:**
- `dd863c57` the diagnosis, kept whole in the Diagnosis section at the foot of this file.
- `5e846507` deliverable 5: D564 and DE-63 in `docs/work-inventory.md`, and the entry in
  `tasks/operator-rulings.md`.
- `96e2e595` the contract, the premises, the plan, and the embedded files, with the dress
  rehearsal's fixes folded in. It is `<plan-commit>` in every step below.
- `30340d22` the red test and `46a975ec` the gate and hook, landed by step 4.6 from the leg's
  `70f414e0` and `8b4af96f`. The leg ran as Cline session `1789291528857_38h8p` on
  `z-ai/glm-5.3-flash` from `2026-09-13T09:25:25Z` and exited 0 at `09:53:24Z`. Every check in
  `<wt>\docs\contract-freeze-leg-report.md` reads PASS and the report ends with DONE.
- Step 4 verified `46a975ec` in `<sp>\cf-verify`. The mutant pass printed 28 passed at baseline,
  KILLED for M1 to M17, no SURVIVED, and 28 passed after restore. The full suite printed
  `8107 passed, 1 skipped, 26 deselected, 242 warnings in 226.73s`, and ruff printed
  `All checks passed!`. `cf-proto` and `cf-sim` are removed.
- `4a0fc95e` step 5. Appending ` Probe.` to the last anti-goal made the commit exit 1 with the
  expected `contract_freeze:` line and stage nothing, and after the revert the same commit landed.
- Step 6: `3b109d0c` the `AGENTS.md` rule, `199409f2` the three agent files, and `1c33aec4` the
  vocabulary entry with its style guide note. Each of the four files contains its text as it stood
  in `96e2e595`. The Vale control on this file now prints `0`, and
  `python scripts/vale_changed.py -- docs/style-guide.md` printed `0 on changed lines`.
- `1adc6696` the partial round 1 report. The first reviewer, dispatched at `2026-09-13T10:14:30Z`,
  stopped on a rate limit after its last write at `10:26:40Z`, with `STATUS: in progress` and F1 to
  F5 verified: F1 to F4 are test and gate fixes for the GLM brief, F5 is doctrine wording.
- `cecad2c0` the round 1 report, complete: fix-first, no blocker, F1 to F8. The second reviewer,
  dispatched at `2026-09-13T14:02:30Z`, finished it, removed its `cfr1-wt` worktree, and left no
  `<sp>\cfr1*` path.
- `cef5bf6e` DE-64 for F7 and DE-65 for F6's `STATUS` note; `856db637` DE-66 for F8.
- `37d60bee` F6: `(?-i)CONTRACT` in `accept.txt` and one style guide sentence saying why.
- `344e25b0` F5: the `AGENTS.md` bullet and both planners now say the gate does not score a deleted
  or re-created plan or an automatic merge. So three of step 6's four texts no longer match
  `96e2e595`, by design; the `fix=` blocks in `## Round 1 fixes` carry them.
- The commit adding `## Round 1 fixes` is `<fix-commit>`. Its drafts were rehearsed in
  `<sp>\cf-fix1` (rows 41 to 47), and its fences and checker were measured over the finished
  section (rows 48 and 55).
- `bdc7fd64` the `## Round 1 fixes` section, which is `<fix-commit>`. Step A items 1 to 6 ran:
  worktree `<fx>` on branch `contract-freeze-fix` at `bdc7fd64`, clean; extractor `579` bytes,
  `655022ab`; commit limit 33.7 GB, 24.5 GB committed, 3,215 MB available; the four live peers
  told the host claim still stands.
- `e937ff01` the round 1 red test and `850f3cd6` the fixed gate, landed by step E item 6 from the
  leg's `831a37b0` and `0e5429bd`. The leg, Cline session `1789310643668_oso7u`, exited 0, and
  every check in `<fx>\docs\contract-freeze-fix-report.md` reads PASS, ending DONE. Items 2 to 5
  printed `0`, `2 files changed, 67 insertions(+), 14 deletions(-)`, both blob ids, and a clean
  path status; item 7 printed the same ids at HEAD.
- Step E verified `850f3cd6` in `<sp>\cf-verify-fix`. The mutant pass printed
  `cf-mutants.py 4199 bytes 0 CR`, hash `beb2ae3c`, BASELINE `46 passed`, KILLED for M1 to M27, no
  SURVIVED, and RESTORED `exit=0 46 passed`. The full suite printed
  `8125 passed, 1 skipped, 26 deselected, 242 warnings in 219.48s`, and ruff printed
  `All checks passed!`.
- While round 2 runs, at `7c9bdc9f`: the Step F checker printed `True` on a line for each of the
  five files (`fix` for `AGENTS.md`, both planners and the style guide, `text` for
  `fable-plan-reviewer`), and the CONTRACT's Vale control printed `0`. Step 8 item 2 is done:
  `cf-verify`, `cf-fix1` and `booksmart-contract-freeze` are removed and `contract-freeze-leg` is
  deleted. `cf-verify-fix`, `<fx>` and `contract-freeze-fix` stay until round 2 returns.
- `f28aaa7a` the partial round 2 report. The first round 2 reviewer, dispatched at about
  `2026-09-13T15:01Z`, stopped on a usage limit at about `15:11Z` with `STATUS: in progress`, R1
  and R2 written, both non-blocking, and S4 refuted. Its commit waited out 7b's deploy freeze,
  which lifted at `19:22:15Z`.
- `0d75ee9a` the round 2 report, complete: Pass, 0 blockers, R1 to R3 non-blocking. The second
  round 2 reviewer finished it from `f28aaa7a`, deleted its 15 probe branches, removed `cfr2-wt`,
  and left no `<sp>\cfr2*` path.
- `9485af05` DE-67 for R1, DE-68 for R2 and DE-69 for R3, each with the report's trigger.
- Step 8 at `9485af05`. The Step F checker printed `True` for each of the four files, on a `fix`
  line for `AGENTS.md` and both planners and a `text` line for `fable-plan-reviewer`, plus
  `fix docs/style-guide.md True`. The Vale control printed `0`, against 3 alerts in all. The
  suite, ruff and mutant checks are the Step E run above; no commit after `850f3cd6` touches the
  gate, the hook or the test file. `cf-verify-fix` and `<fx>` are removed, `contract-freeze-fix`
  is deleted, and no `<sp>\cf-*` path is left.
**NEXT:** none. The push and the report to the operator follow this commit.
**DECIDED:**
- The operator went with options 1 and 3 as I recommended them, on 2026-09-12 (D564, recorded
  per D298). Option 2 folds into option 1, with no backlog file. Option 4, the sweep, is not
  taken, on the operator's forward-only rulings at `tasks/operator-rulings.md:542` and `:552`.
- A block freezes on a `**FROZEN:**` line carrying a real date. The `YYYY-MM-DD` placeholder
  freezes nothing, and the caller dates it once the plan is settled.
- The hatch is a NEW `**AMENDED:** Dnnn <reason>` line in the same commit. Its number is never
  looked up, so like `# budget:` the exception is visible rather than verified.
- Markers may be bold, plain, or bulleted. The block is compared by words and ends at the next
  level-one or level-two heading outside a fence, so a `###` subsection stays inside it.
- Only modified and renamed `.md` rows are scored, a rename by its old path. A deleted, or
  deleted and re-created, file is not scored.
- The phrase is "checks that decide done". The register entry at
  `tasks/operator-rulings.md:6061` keeps its wording.
- Every committed byte of code comes out of this file through an extractor and is checked
  against a blob id. The extractor is bootstrapped from this file too, so a cold resume needs
  nothing outside the repo.
- The mutant pass and the full suite are run by this session, not by the leg, because Cline
  kills any command at 30 s.
- Leg commands are shell-agnostic, because Cline's shell on this host is unmeasured.
- Red and green land on main in one PowerShell call that checks all three paths out first and
  reuses the leg's messages with `-C`, so the tree never holds the test without the gate.
- No plan review, council, or Fable leg. The phase review stops at two rounds.
- The block was dated before the dress rehearsal ended, and it enters git for the first time in
  the commit that adds it. So the Vale pass before that commit could still change it without an
  AMENDED line: it added the vocabulary entry to deliverable 3 with its check, and three Oxford
  commas. From that commit on, only a ruling changes it.
- `CONTRACT` goes in the vocabulary rather than in backticks. The style guide's fix for an
  identifier in a heading is a code span, and a backticked heading is not a block to the gate, so
  following the guide would switch the freeze off with no error (Premises rows 36 to 38).
- Round 1 triage is the table in `## Round 1 fixes`. F1 to F4 go to one batched GLM leg. F5 and
  F6 were fixed by this session and their wording is quoted to the operator in the close. F7, F8
  and F6's `STATUS` note are rows, because the contract's checks name none of them.
- The reviewer's two open questions. F7's backtick case stays in DE-64: DECIDED above already
  answered backticks by prevention, and no check names detection. No gate beyond round 2, because
  deliverable 6 names one review pass of at most two rounds and no finding is a blocker.
- The round 1 fences sit above `## Embedded files`, so the extractor's first match takes them and
  the originals stay as the record of what landed first.
- Round 1 wording goes in `fix=` blocks rather than replacing the `text=` blocks, so the close
  check prints `True` on one line per file.
- The fix leg may start while nothing else runs, and round 2 reads the red and green shas plus
  `37d60bee` and `344e25b0`, with its report at `docs/contract-freeze-round-2-review.md`.
- Round 2 found no blocker, so nothing more lands in this task. R1 and R2 are code and wait on
  their triggers; R3 is wording, so it goes to the operator.
**OPEN:**
- The F5 wording, for the operator (DE-69). The `AGENTS.md` bullet and both planners name a
  deleted or re-created plan and an automatic merge as the routes the freeze doesn't refuse.
  `git cherry-pick`, `git rebase` and `git revert` also land an edit to a frozen block with no
  hook run. Whether the text names them, and whether a plan's close runs
  `--range <dating-sha>..HEAD` (DE-66 option b, the only candidate that sees every route), is the
  operator's call.

## CONTRACT

**FROZEN:** 2026-09-13

Written before implementation. From the FROZEN line on, these words change only through a
new AMENDED line naming a Dnnn in the same commit (D564).

**Deliverables**

1. The gate and its hook wiring land on main in one commit, as `scripts/contract_freeze.py`
   blob `6275ad9f12b9fd38a4a424be573a2eeea53dab8a` (mode 100644) and `scripts/hooks/pre-commit`
   blob `1d868a5e4dec4c201d713c244c444fe157b91f19` (mode 100755). A fix from the step 7 review
   lands as a further commit held to the same checks.
2. The test file lands on main alone and first, as the red commit, as
   `tests/scripts/test_contract_freeze.py` blob `3da8baf30ffc9734393422fd494d4325d957b63b`.
   Each of mutants M1 to M17 is applied to the landed files, killed, and reverted.
3. `AGENTS.md` carries the rule in the step 6 text, and `CONTRACT` joins the BookSmart Vale
   vocabulary with its `docs/style-guide.md` entry, so a plan's `## CONTRACT` heading raises no
   `Google.Headings` alert and nobody backticks it out of the gate's sight.
4. `opus-planner` and `fable-planner` open their plan shape with the contract block, and
   `fable-plan-reviewer` audits it under axis 3, in the step 6 text.
5. D564, DE-63 and the register entry. Done in `5e846507`.
6. One `opus-phase-reviewer` pass over deliverables 1 to 4, its report tracked at
   `docs/contract-freeze-phase-review.md`, at most two rounds.

**Checks that decide done**

- In a clean worktree at this task's last commit touching `scripts/` or `tests/`, run by this
  session: `PYTHONPATH=src python -m pytest tests -q` passes and
  `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`.
- `cf-mutants.py`, embedded below, run against that worktree, prints KILLED for each of M1 to
  M17 and a passing RESTORED line.
- On main after deliverable 1 lands, a `git commit --only` of an edit inside this block is
  refused with lines starting `contract_freeze:`, and the next commit, editing only the STATUS
  lines above the block, lands.
- At HEAD, `AGENTS.md` and the three agent files contain the step 6 text as it stood in the
  commit that dated this block's FROZEN line, or as a step 7 fix changed it.
- In the main tree at HEAD,
  `(& "$env:APPDATA\npm\vale.exe" --output=line tasks/work-convergence-2026-09-12.md | Select-String -SimpleMatch "Google.Headings:'CONTRACT'" | Measure-Object).Count`
  prints `0`.
- The review report reads `STATUS: complete`, and every blocker in it is fixed or ruled.

**Anti-goals**

- No sweep and no retrofit: no existing plan gets a block.
- No lookup of an AMENDED line's Dnnn, and no scoring of a deleted or re-created file.
- No round counter in code, and no new backlog file.
- Nothing under `src/`, `config/`, `skills/` or `frontend/`, and no edit to `~/.claude/CLAUDE.md`.
- No change to the hook beyond the gate call, its comment, and the header that names the gates.
- No hand-typed code in the leg: every committed byte comes out of this file through
  `docs/cf_extract.py`, and a blob id that does not match stops the leg.
- No plan review, council, or Fable leg.

## Premises

`<sp>` below is the running session's scratchpad directory. The dress rehearsal ran this plan as
committed at `7f09cb12` on top of `24ec0cda`, before the fixes it found: `<sp>\cf-dress` on branch
`contract-freeze-leg` played the leg for steps 1 to 3, `<sp>\cf-land` on branch
`contract-freeze-land` played main for steps 4 to 6, and `<sp>\cf-verify` ran step 4's mutant
pass. All three are removed and both branches deleted before this block is committed.

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | No tracked Markdown file at HEAD has a line starting `## CONTRACT` | measured | `git grep -c -e "^## CONTRACT" HEAD -- ":(icase)*.md"` exits 1 with no output at `97d36fa6`; the control `^## Premises` matches 9 files of 754 | 2026-09-13 |
| 2 | So the gate refuses nothing on any existing plan when it lands | mechanism | `verdict` returns None unless HEAD's block is frozen (`scripts/contract_freeze.py:78-80`), and row 1 finds no block | 2026-09-13 |
| 3 | The full suite passed with the three files on disk in the prototype worktree | measured | `PYTHONPATH=src python -m pytest tests -q` in `<sp>\cf-proto` at `5e846507`: `8074 passed, 1 skipped, 26 deselected, 242 warnings in 218.73s`, exit 0, written 00:03:52Z (`<sp>\cf-suite.txt:143`); one docstring was reworded afterwards | 2026-09-13 |
| 4 | The test file passes against the gate | measured | `python -m pytest tests/scripts/test_contract_freeze.py -q` in `<sp>\cf-sim` at `8ffe12fa`: `28 passed in 3.46s` | 2026-09-13 |
| 5 | The test file alone fails at collection, for the stated reason | measured | the same command at `bb90bbb2`: exit 2, `FileNotFoundError`, `1 error in 0.32s` | 2026-09-13 |
| 6 | All 17 mutants are killed and the restore passes | measured | the embedded harness, blob `7fdc2bfc`, run as step 4 item 10 runs it, `python "<sp>\cf-verify\cf-mutants.py" <sp>\cf-verify` at `f6288492` in the rehearsal: `BASELINE exit=0 28 passed`, M1 to M17 each `KILLED`, no `SURVIVED`, `RESTORED exit=0 28 passed in 3.26s`, and `git status --porcelain` showed only the untracked harness afterwards. The earlier harness, blob `fff9d5a2`, gave the same verdicts on LF files in `<sp>\cf-sim` at `8ffe12fa` (`<sp>\cf-mutants-2.txt:1-51`) | 2026-09-13 |
| 7 | The mutant pass takes about 100 s | measured | a stopwatch around the row 6 command: 101,089 ms. The `fff9d5a2` run in `<sp>\cf-sim` took 98 s (`<sp>\cf-mutants-2.txt:1` reads `start 2026-09-13T00:10:56Z`; the file was last written 00:12:34Z) | 2026-09-13 |
| 8 | Cline kills a command its `run_commands` tool starts at 30 s | mechanism | `@cline/core/dist/extensions/tools/types.d.ts:225` `@default 30000` on `:227` `bashTimeoutMs?: number;`, an option only an SDK embedder can set | 2026-09-13 |
| 9 | The CLI has no flag that raises it | measured | `cline --help` captured to `<sp>\cline-help.txt`: the only line mentioning a timeout is `:32` `-t, --timeout <seconds>`, the session timeout | 2026-09-13 |
| 10 | `cline` on this host is a PowerShell shim, so the brief is passed as a single-quoted here-string | measured | `(Get-Command cline).Source` returns `C:\Users\Tatenda Bwerinofa\AppData\Roaming\npm\cline.ps1` | 2026-09-13 |
| 11 | Every leg command in steps 1 to 3 finishes well inside 30 s | measured | each step 1 to 3 command run in `<sp>\cf-dress` under a PowerShell stopwatch: the slowest were 1e at 8,882 ms, 3d at 8,627 ms and 3c at 6,968 ms, then 2b at 2,075 ms; the two commits took 948 ms and 995 ms with their hooks, and every other command under 100 ms | 2026-09-13 |
| 12 | Both rehearsal commits passed the repo's `pre-commit` and `commit-msg` hooks | measured | `bb90bbb2` and `8ffe12fa` exist in `<sp>\cf-sim`, committed without `--no-verify` under `core.hooksPath=scripts/hooks` | 2026-09-13 |
| 13 | The three files' blob ids and modes | measured | `git ls-tree 8ffe12fa -- scripts/contract_freeze.py scripts/hooks/pre-commit tests/scripts/test_contract_freeze.py`: `100644 6275ad9f…`, `100755 1d868a5e…`, `100644 3da8baf3…` | 2026-09-13 |
| 14 | The whole change is 3 files, 439 insertions, and 3 deletions | measured | `git diff --shortstat 5e846507 8ffe12fa` | 2026-09-13 |
| 15 | A relative `core.hooksPath` resolves inside each worktree, so a commit there runs that worktree's hook | measured | in `<sp>\cf-land`, after the step 4 landing put the gated hook on disk there, step 5's probe commit exited 1 in 370 ms with `contract_freeze: tasks/work-convergence-2026-09-12.md: changes the frozen ## CONTRACT block and adds no AMENDED line`, while the main tree's `scripts/hooks/pre-commit` still had no gate call | 2026-09-13 |
| 16 | The hook is stored with LF endings whatever `core.autocrlf` says | measured | `git check-attr eol text -- scripts/hooks/pre-commit`: `eol: lf`, `text: set` | 2026-09-13 |
| 17 | A checkout on this host writes this plan with CRLF endings | measured | the `<sp>\cf-dress` checkout of this plan held 1,151 CR bytes. The mechanism: `git config --get core.autocrlf` is `true`, and `git check-attr` leaves this plan's `eol` and `text` unspecified | 2026-09-13 |
| 18 | The extractor writes LF bytes from a CRLF copy of this plan | measured | in `<sp>\cf-dress`, over that CRLF checkout, 1d, 2a and 3a printed `0 CR` for all four files, and 1d, 2a and 3b printed the four blob ids that rows 13 and 27 name | 2026-09-13 |
| 19 | The leg's extractor, preflight file and report stay out of git, and the review report can be tracked | measured | `git check-ignore -v -n`: `.gitignore:93:docs/*` for `docs/cf_extract.py`, `docs/cf-preflight-4h8x.txt` and `docs/contract-freeze-leg-report.md`; `.gitignore:225:!docs/*-review.md` for `docs/contract-freeze-phase-review.md`; no rule for the gate or the test file | 2026-09-13 |
| 20 | Nothing on main since `5e846507` touches the task's code paths, `AGENTS.md` or `.claude/agents` | measured | `git rev-list --count 5e846507..HEAD -- scripts/hooks/pre-commit scripts/check_encoding.py scripts/contract_freeze.py tests/scripts tests/conftest.py pyproject.toml` is `0`, and `0` for `AGENTS.md .claude/agents`, at `97d36fa6`. Re-measured before landing | 2026-09-13 |
| 21 | Cline's last-used provider is `cline`, with `z-ai/glm-5.3-flash` configured | measured | grep of two keys in `~/.cline/data/settings/providers.json`: `:3` `"lastUsedProvider": "cline"`, `:29` `"model": "z-ai/glm-5.3-flash"`. Step 0 still passes `-m` (`cline --help:26`) and checks the session file | 2026-09-13 |
| 22 | The leg's pytest commands pass with `PYTHONPATH` unset | measured | in `<sp>\cf-dress` after `Remove-Item Env:PYTHONPATH`, which printed `PYTHONPATH=[]`: 1e `78 passed in 6.75s`, 2b exit 2 with `FileNotFoundError` and `1 error in 0.35s`, 3c `28 passed in 4.26s`, 3d `78 passed in 6.21s` | 2026-09-13 |
| 23 | The test file cannot share a working tree with a missing gate | mechanism | `tests/scripts/test_contract_freeze.py:32` loads the gate at import (`cf = _load("contract_freeze")`), and row 5 is the result; so step 4 puts all three paths on disk before the red commit | 2026-09-13 |
| 24 | A leg commit whose blob ids match row 13 carries exactly the bytes rows 3 to 6 verified, which is why the leg needs no plan review | mechanism | a blob id is the SHA-1 of the content and its length, as `git hash-object` computes it | 2026-09-13 |
| 25 | Each step 6 edit has one anchor in its file | measured | Grep: `AGENTS.md:26` `- **Multi-step work carries a progress log, written as it goes.**`; `.claude/agents/opus-planner.md:83` `1. **Goal & success criteria**`; `fable-planner.md:88` `1. **Goal and success criteria**`; `fable-plan-reviewer.md:19` `3. **Missing acceptance criteria.**`; one match each | 2026-09-13 |
| 26 | Deliverable 5 is in the tree | measured | `docs/work-inventory.md:592` `**D564**`, `:798` DE-63; `tasks/operator-rulings.md:6061` `## 2026-09-12, plans get a frozen contract and review rounds cap at two` | 2026-09-13 |
| 27 | Each embedded file comes out of this plan with its blob id in both an LF and a CRLF copy | measured | `python <sp>\cf-extract-check.py` over this file as committed: it bootstraps the extractor as step 0 does into an LF copy and a CRLF copy of the plan, extracts all five targets, and prints PASS for each in both, as `655022ab`, `3da8baf3`, `6275ad9f`, `1d868a5e` and `7fdc2bfc` at 579, 10,974, 5,780, 4,522 and 3,416 bytes; it also parses the CONTRACT block with the gate itself (frozen, one FROZEN line, no AMENDED line, ends at `## Premises`) | 2026-09-13 |
| 28 | The step 6 texts add no Vale alert | measured | bare `vale --output=line` on each file in `<sp>\cf-land`, before and after its edit: `AGENTS.md` 8 and 8, `opus-planner.md` 3 and 3, `fable-planner.md` 0 and 0, `fable-plan-reviewer.md` 2 and 2, with no alert differing; `vale_changed.py` agreed, `0 on changed lines`, for both commits. None of the three agent files answered `E201:yaml:` | 2026-09-13 |
| 29 | The step 6 item 7 checker passes on the edits and fails without them | measured | in `<sp>\cf-land`: `$dating` came back `7f09cb12`, the only `-S` match; the checker printed four `True` at `49663552`, after both `docs(agents)` commits, and four `False` with `HEAD~2:` (`697650b1`) in place of `HEAD:` | 2026-09-13 |
| 30 | A `git commit --only` refused by a hook stages nothing | measured | in `<sp>\cf-land` after step 5's refusal: `git diff --cached --stat` printed nothing, porcelain still read ` M`, and there was no `index.lock`; the STATUS-only commit then landed as `697650b1` with one insertion and one deletion | 2026-09-13 |
| 31 | The step 4 landing block lands the red commit alone and first, with the leg's messages, and leaves a clean tree | measured | in `<sp>\cf-land` at `7f09cb12`: exit 0 in 2,466 ms; `c061e304` `1 file changed, 274 insertions(+)`, then `f6288492` `2 files changed, 165 insertions(+), 3 deletions(-)`, each hook printing `All checks passed!` and each body the leg's; `git ls-tree HEAD` matched row 13, and porcelain printed only the branch line | 2026-09-13 |
| 32 | A fresh worktree checkout on this host writes the gate with CRLF endings | measured | `<sp>\cf-verify` at `f6288492`: `scripts/contract_freeze.py` held 155 CR bytes | 2026-09-13 |
| 33 | So a harness matching raw bytes cannot apply M13, whose pattern spans a line end | measured | harness `fff9d5a2` in that worktree killed M1 to M12, then stopped with `M13: expected 1 match in contract_freeze.py, found 0`, no RESTORED line, and a clean tree. M13's pattern is `cf-mutants.py:29`, embedded below; the harness now reads CRLF as LF before matching (`cf-mutants.py:58`) and still restores the original bytes, which is row 6's run | 2026-09-13 |
| 34 | `git add` on this host warns that LF will be replaced by CRLF, and exits 0 | measured | 2c and 3f in `<sp>\cf-dress` each printed `warning: in the working copy of '<path>', LF will be replaced by CRLF the next time Git touches it`, exit 0 | 2026-09-13 |
| 35 | Vale's Google package is absent from a fresh worktree, so step 6 lints in the main tree | measured | `python scripts/vale_changed.py -- AGENTS.md` in `<sp>\cf-land` exited 2 with `style 'Google' does not exist on StylesPath`; `.gitignore:297` ignores `.vale/styles/Google/`, and the main tree's `.vale/styles` holds `Google` | 2026-09-13 |
| 36 | Under the committed vocabulary `## CONTRACT` raises `Google.Headings`, and a `CONTRACT` entry clears it | measured | `vale --output=line probe.md` in `<sp>\vale-probe`, holding copies of `.vale` and `.vale.ini` and a file carrying `## CONTRACT`, `## STATUS` and `` ## `CONTRACT` ``: one alert, `probe.md:3:4:Google.Headings:'CONTRACT' should use sentence-style capitalization.`, and none for the other two headings. With `CONTRACT` appended to the copy's `accept.txt`, no alert. `vale_changed.py` over this plan raised the same alert at `:48:4`, and step 6 item 8's count printed `1` in the main tree and `0` over a copy of this plan under the probe's vocabulary | 2026-09-13 |
| 37 | A backticked heading is not a block to the gate | measured | `contract_block` from `<sp>\cf-proto\scripts\contract_freeze.py` on a frozen block under `## CONTRACT` returns a block, and an edit gets `changes the frozen ## CONTRACT block and adds no AMENDED line`; under `` ## `CONTRACT` `` it returns `None` and the same edit gets verdict `None`. The heading must match `HEADING` in full (`contract_freeze.py:23`, `:56`) | 2026-09-13 |
| 38 | The style guide's fix for an identifier in a heading is a code span | mechanism | `docs/style-guide.md:286-290`, "Wrap the identifier in a code span. Vale ignores the `code` scope by default" | 2026-09-13 |
| 39 | `cline` 3.0.61 refuses an explicit `--timeout 0` | measured | The step 0.5 dispatch with `--timeout 0` printed `error: invalid timeout "0" (expected integer >= 1)` and exited 1 three seconds after starting, and no new directory appeared under `~/.cline/data/sessions`; `cline --version` prints `3.0.61` | 2026-09-13 |
| 40 | Leaving `--timeout` out gives no timeout | mechanism | `cline --help` reads `-t, --timeout <seconds>  Optional timeout in seconds (default: 0 for no timeout)` | 2026-09-13 |

## Plan

Steps 1 to 3 are the leg's, run from the root of its worktree. Every other step is this
session's, in PowerShell from the main tree unless the step says otherwise. `<plan-commit>` is the
commit that added the CONTRACT block, and `<wt>` is
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze`.

### Step 0 (this session): worktree, extractor, dispatch

1. `git worktree add -b contract-freeze-leg "C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze" <plan-commit>`
2. `git -C <wt> rev-parse HEAD` prints `<plan-commit>`, and `git -C <wt> status --porcelain --branch`
   prints only `## contract-freeze-leg`.
3. Bootstrap the extractor out of this file. Expect `579`, then
   `655022ab87d7971fc207def0fdac01209f8cba72`:

   ```powershell
   $wt = "C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze"
   python -c "import pathlib; w=pathlib.Path(r'$wt'); t=(w/'tasks/work-convergence-2026-09-12.md').read_bytes().replace(bytes([13,10]),bytes([10])); o=b' file=docs/cf_extract.py'+bytes([10]); s=t.index(o)+len(o); e=t.index(bytes([10])+b'~~~'+bytes([10]),s)+1; (w/'docs/cf_extract.py').write_bytes(t[s:e]); print(len(t[s:e]))"
   git hash-object "$wt\docs\cf_extract.py"
   ```

4. Read `Get-Counter '\Memory\Commit Limit'` and `'\Memory\Committed Bytes'`. Claim the host: run
   `ListAgents`, then send each live peer one message saying a Cline leg is starting in `<wt>` and
   asking them to hold docker builds and full suites until this file logs it finished. Do not
   wait for replies.
5. Dispatch in the background, the brief below as `$brief`, with `'@` at column 0:

   ```powershell
   $brief = @'
   You are the implementer for one task in this git worktree. Read tasks/work-convergence-2026-09-12.md and carry out its Plan steps 1, 2 and 3 exactly as written there, in order, and nothing else. Every file you commit comes out of that plan through docs/cf_extract.py; never type or edit code yourself. After every command, compare its output with the expected output the step gives. Expected output names the lines that must appear, and other lines are not a mismatch, such as a hook line reading All checks passed or a git add warning that LF will be replaced by CRLF. On any mismatch, stop, write what you ran and what came back into the report, and end the task. Write the report to docs/contract-freeze-leg-report.md as you go: after each numbered check, append the command, its full output and PASS or MISMATCH. Do not wait until the end to write it. Stay inside this worktree. The main working tree at C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal, every other worktree, and every other session report are off limits: do not read or write them. Never run git add -A, git stash, git push, git commit --no-verify, git reset, git checkout of a branch, docker, npm, or any deploy script. Any command you run is killed at 30 seconds; a timeout is a mismatch to report, not a pass. Step 1 is a preflight: if the side effect file is missing or its content differs, or a command whose output cannot be empty returns empty, run it once more, and if it is still wrong, stop and report. When step 3 is done, append DONE and the output of git log --oneline -3 to the report.
   '@
   cline -c "C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze" -m z-ai/glm-5.3-flash --thinking xhigh --auto-approve true $brief
   ```

   The brief carries no double quote, dollar sign, backtick, apostrophe, parenthesis, or shell
   operator, so no shell between here and the model can rewrite it. The command sets no
   `--timeout`: `cline` 3.0.61 rejects `--timeout 0`, and leaving the flag out gives its default,
   which is no timeout (Premises rows 39 and 40).
6. Grep the newest `~/.cline/data/sessions/<id>/<id>.json` for `"model"`; it names
   `z-ai/glm-5.3-flash`.
7. In the same turn, log the dispatch in the STATUS block: the report path
   `<wt>\docs\contract-freeze-leg-report.md`, the base `<plan-commit>`, the scope (steps 1 to 3),
   the check `Get-ChildItem "<wt>\docs\contract-freeze-leg-report.md"; git -C "<wt>" log --oneline -3`,
   and the background capture path. Commit it with
   `git commit --only -m "tasks(freeze): log the leg dispatch" -- tasks/work-convergence-2026-09-12.md`.
8. Poll from the foreground, never with a background watcher beside the leg. If the leg dies,
   read the capture and tell a memory kill from a 429 before calling it anything, then
   re-dispatch fresh rather than resuming.

### Step 1 (leg): preflight and baseline

After each check, append its command, its full output, and PASS or MISMATCH to
`docs/contract-freeze-leg-report.md` before running the next.

- **1a.** `git rev-parse HEAD` prints a 40-character hexadecimal id.
- **1b.** `git config --file docs/cf-preflight-4h8x.txt probe.token leg-4h8x-contract`, then
  `git config --file docs/cf-preflight-4h8x.txt --get probe.token` prints `leg-4h8x-contract`.
  Then open `docs/cf-preflight-4h8x.txt` with your file-reading tool: it contains
  `token = leg-4h8x-contract`. If either answer is empty or different, run both commands once
  more, and stop if it is still wrong.
- **1c.** `git status --porcelain --branch` prints exactly one line, `## contract-freeze-leg`.
- **1d.** `python docs/cf_extract.py docs/cf_extract.py` prints `docs/cf_extract.py 579 bytes 0 CR`,
  and `git hash-object docs/cf_extract.py` prints `655022ab87d7971fc207def0fdac01209f8cba72`.
- **1e.** `python -m pytest tests/scripts/test_test_hygiene.py tests/scripts/test_check_encoding.py -q`
  ends with a line starting `78 passed`.

### Step 2 (leg): the red commit

- **2a.** `python docs/cf_extract.py tests/scripts/test_contract_freeze.py` prints
  `tests/scripts/test_contract_freeze.py 10974 bytes 0 CR`, and
  `git hash-object tests/scripts/test_contract_freeze.py` prints
  `3da8baf30ffc9734393422fd494d4325d957b63b`.
- **2b.** `python -m pytest tests/scripts/test_contract_freeze.py -q` exits nonzero, and its
  output contains `FileNotFoundError` and `1 error`. That failure is the expected result.
- **2c.** `git add tests/scripts/test_contract_freeze.py`. It may print a warning that LF will be
  replaced by CRLF (Premises row 34); that is not a mismatch.
- **2d.** `git commit -m "tests(freeze): pin the contract freeze before the gate exists" -m "A frozen CONTRACT block in a plan changes only by ruling (D564)." -m "Red: collection fails because scripts/contract_freeze.py is missing."`
  prints `1 file changed, 274 insertions(+)`.
- **2e.** `git log --oneline -1` shows `tests(freeze): pin the contract freeze before the gate exists`.

### Step 3 (leg): the green commit

- **3a.** `python docs/cf_extract.py scripts/contract_freeze.py scripts/hooks/pre-commit` prints
  `scripts/contract_freeze.py 5780 bytes 0 CR` and `scripts/hooks/pre-commit 4522 bytes 0 CR`.
- **3b.** `git hash-object scripts/contract_freeze.py scripts/hooks/pre-commit` prints
  `6275ad9f12b9fd38a4a424be573a2eeea53dab8a`, then `1d868a5e4dec4c201d713c244c444fe157b91f19`.
- **3c.** `python -m pytest tests/scripts/test_contract_freeze.py -q` ends with a line starting
  `28 passed`.
- **3d.** The 1e command again ends with a line starting `78 passed`.
- **3e.** `python -m ruff check --no-cache scripts/contract_freeze.py tests/scripts/test_contract_freeze.py`
  prints `All checks passed!`.
- **3f.** `git add scripts/contract_freeze.py scripts/hooks/pre-commit`. It may print a warning that
  LF will be replaced by CRLF (Premises row 34); that is not a mismatch.
- **3g.** `git ls-files -s scripts/contract_freeze.py scripts/hooks/pre-commit` prints
  `100644 6275ad9f12b9fd38a4a424be573a2eeea53dab8a 0` and
  `100755 1d868a5e4dec4c201d713c244c444fe157b91f19 0`, each followed by its path.
- **3h.** `git commit -m "hooks(freeze): refuse a commit that edits a frozen contract" -m "A plan's CONTRACT block freezes once it carries a dated FROZEN line." -m "The gate refuses a commit that changes or removes a frozen block." -m "A new AMENDED line naming a Dnnn in the same commit lets it through." -m "It runs above the hook's Python-only exit, because a plan is Markdown." -m "Ruling D564."`
  prints `2 files changed, 165 insertions(+), 3 deletions(-)`.
- **3i.** `git log --oneline -3` shows the green subject, the red subject and the plan commit, in
  that order, and `git status --porcelain --branch` prints only `## contract-freeze-leg`.
- **3j.** Append `DONE` and the output of `git log --oneline -3` to the report.

**Rules for the leg, repeated in the brief.** Stop at the first mismatch and report it; a command
killed at 30 s is a mismatch. Expected output names the lines that must appear, so a line it does
not name (a hook's `All checks passed!`, a `git add` line-ending warning) is not a mismatch. Never
`git add -A`, `git stash`, `git reset`, `git push`, `git commit --no-verify`, a branch checkout,
docker, npm, or a deploy script. Stay inside the worktree. Type no code: every committed file comes out of `docs/cf_extract.py`.

### Step 4 (this session): verify the leg and land it

1. Read `<wt>\docs\contract-freeze-leg-report.md` and the background capture. Every check reads
   PASS and the report ends with `DONE`. On a MISMATCH, read what came back, remove the leg
   worktree and branch, fix the cause below the CONTRACT block, and start step 0 again from the
   commit that fixes it, reading that commit wherever these steps say `<plan-commit>`.
2. On main, `git rev-list --count <plan-commit>..HEAD -- scripts/hooks/pre-commit scripts/check_encoding.py scripts/contract_freeze.py tests/scripts/test_contract_freeze.py`
   prints `0`. Anything else stops the landing, because the hook blob would revert a peer's
   change, and the CONTRACT block then needs an AMENDED line before anything lands.
3. `git diff --shortstat <plan-commit> contract-freeze-leg` prints
   `3 files changed, 439 insertions(+), 3 deletions(-)`.
4. `git ls-tree contract-freeze-leg -- tests/scripts/test_contract_freeze.py scripts/contract_freeze.py scripts/hooks/pre-commit`
   prints the ids and modes that deliverables 1 and 2 name.
5. `git status --porcelain --branch -- tests/scripts/test_contract_freeze.py scripts/contract_freeze.py scripts/hooks/pre-commit`
   prints only the branch line.
6. Land both commits in one PowerShell call, so the main tree never holds the test without the
   gate while the red commit still lands alone and first:

   ```powershell
   $red = git rev-parse contract-freeze-leg~1
   $green = git rev-parse contract-freeze-leg
   git checkout $green -- tests/scripts/test_contract_freeze.py scripts/contract_freeze.py scripts/hooks/pre-commit
   if ($LASTEXITCODE -eq 0) { git commit --only -C $red -- tests/scripts/test_contract_freeze.py }
   if ($LASTEXITCODE -eq 0) { git commit --only -C $green -- scripts/contract_freeze.py scripts/hooks/pre-commit }
   git log --oneline -3
   ```

   A hook refusal leaves the paths staged and on disk. If the red commit was refused, nothing
   landed: run `git restore --staged -- tests/scripts/test_contract_freeze.py scripts/contract_freeze.py scripts/hooks/pre-commit`
   and `git checkout HEAD -- scripts/hooks/pre-commit`, delete the two new files, and diagnose.
   If the green commit was refused after the red one landed, fix it and land the green paths in
   the same turn, because until then a peer's full suite errors at collection.
7. `git ls-tree HEAD -- tests/scripts/test_contract_freeze.py scripts/contract_freeze.py scripts/hooks/pre-commit`
   prints the ids and modes that deliverables 1 and 2 name, and `git log --oneline -3` shows the
   green subject above the red one.
8. Remove the scratchpad worktrees `cf-proto` and `cf-sim`, found with `git worktree list`, with
   `git worktree remove --force <path>`.
9. `git worktree add --detach "<sp>\cf-verify" <green>`, where `<green>` is the landed green sha
   on main.
10. The mutant pass, with a 300 s timeout. Never extract into the main tree:

    ```powershell
    $v = "<sp>\cf-verify"
    Copy-Item "C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze\docs\cf_extract.py" "$v\docs\cf_extract.py"
    Push-Location $v; python docs/cf_extract.py cf-mutants.py; Pop-Location
    git hash-object "$v\cf-mutants.py"
    python "$v\cf-mutants.py" $v
    ```

    The extractor prints `cf-mutants.py 3416 bytes 0 CR`, the hash is
    `7fdc2bfc902bb85e57eb989933878df2cd9289b5`, and the harness prints a BASELINE line with
    `28 passed`, `KILLED` for each of M1 to M17, no `SURVIVED`, and a RESTORED line with `exit=0`
    and `28 passed`.
11. Read the memory counters, then the full suite and lint in `cf-verify`, with a 600 s timeout:

    ```powershell
    Push-Location "<sp>\cf-verify"; $env:PYTHONPATH = "src"; python -m pytest tests -q; python -m ruff check --no-cache src scripts tests; Pop-Location
    ```

    The summary line names no `failed` and no `error`, and ruff prints `All checks passed!`. A
    failing test outside `tests/scripts/test_contract_freeze.py` is a STOP condition: run it at
    `<plan-commit>` before anything else, and ask.
12. Edit the STATUS block with the red and green shas and the results of items 10 and 11. Do not
    commit it: step 5 commits it as the control.

### Step 5 (this session): the live probe

1. `git status --porcelain --branch -- tasks/work-convergence-2026-09-12.md` prints the branch
   line and ` M tasks/work-convergence-2026-09-12.md`: the STATUS edit, unstaged.
2. With Edit, append ` Probe.` to the last anti-goal in the CONTRACT block. Put the anti-goal
   above it in `old_string` too, because the last anti-goal's sentence also sits in DECIDED.
3. `git commit --only -m "tasks(freeze): log the landed gate" -- tasks/work-convergence-2026-09-12.md`
   is refused, and its output carries
   `contract_freeze: tasks/work-convergence-2026-09-12.md: changes the frozen ## CONTRACT block and adds no AMENDED line`.
4. Revert the anti-goal with Edit. The item 1 command prints the same two lines again, so the
   refusal staged nothing.
5. The item 3 command again. It lands, and `git log --oneline -1` shows
   `tasks(freeze): log the landed gate`.

### Step 6 (this session): the rule and the planner shapes

1. `git status --porcelain --branch -- AGENTS.md .claude/agents` prints only the branch line. A
   peer's uncommitted hunk in any of those files holds this step until the peer commits it; never
   commit around it.
2. Read `AGENTS.md` at the anchor, then Edit in the `text=AGENTS.md` block below as its own line,
   directly above the line starting `- **Multi-step work carries a progress log, written as it goes.**`.
3. `python scripts/vale_changed.py -- AGENTS.md`. The dress rehearsal ran Vale on these exact
   lines, so an alert here means the Vale rules moved since; the text still lands as written and
   the alert becomes a `docs/work-inventory.md` row.
4. `git commit --only -m "docs(agents): add the frozen contract rule" -- AGENTS.md`
5. Read each agent file at its anchor, then Edit:
   - `.claude/agents/opus-planner.md`: replace the line
     `1. **Goal & success criteria**: what "done and verified" means.` with its block below.
   - `.claude/agents/fable-planner.md`: replace the line
     `1. **Goal and success criteria**: what "done and verified" means, as a binary check.` with its
     block below.
   - `.claude/agents/fable-plan-reviewer.md`: keep the line starting
     `3. **Missing acceptance criteria.**`, and add a blank line and its block below after it.

   Then `python scripts/vale_changed.py -- .claude/agents/opus-planner.md .claude/agents/fable-planner.md .claude/agents/fable-plan-reviewer.md`.
   A file answering `E201:yaml:` was not linted, which AGENTS.md records as expected.
6. `git commit --only -m "docs(agents): put the contract in the planner shapes" -- .claude/agents/opus-planner.md .claude/agents/fable-planner.md .claude/agents/fable-plan-reviewer.md`
7. Check all four texts against the commit that dated the FROZEN line. It prints four lines, each
   ending `True`:

   ```powershell
   $dating = git log -S"**FROZEN:** 2026-09-13" --format=%H -- tasks/work-convergence-2026-09-12.md | Select-Object -Last 1
   python -c "import re,subprocess,sys; show=lambda ref: subprocess.run(['git','show',ref],capture_output=True,check=True).stdout.replace(bytes([13,10]),bytes([10])).decode(); plan=show(sys.argv[1]+':tasks/work-convergence-2026-09-12.md'); [print(path, text in show('HEAD:'+path)) for path, text in re.findall(r'~~~markdown text=(\S+)\n(.*?)\n~~~\n', plan, re.S)]" $dating
   ```

8. The vocabulary, for deliverable 3. `git status --porcelain --branch -- .vale/styles/config/vocabularies docs/style-guide.md`
   prints only the branch line. Then the control, which prints `1`:

   ```powershell
   (& "$env:APPDATA\npm\vale.exe" --output=line tasks/work-convergence-2026-09-12.md | Select-String -SimpleMatch "Google.Headings:'CONTRACT'" | Measure-Object).Count
   ```

   Read `.vale/styles/config/vocabularies/BookSmart/accept.txt` and Edit in `CONTRACT` as a new
   last line, below `NQ`. Read `docs/style-guide.md` at the line
   `  two products for the next session to rediscover.`, which closes the list of kept terms, and
   Edit in the `style=docs/style-guide.md` block below directly after that line. The control
   command now prints `0`, and `python scripts/vale_changed.py -- docs/style-guide.md` reports
   `0 on changed lines` (Premises row 36).
9. `git commit --only -m "tooling(vale): accept contract in the vocabulary" -- .vale/styles/config/vocabularies/BookSmart/accept.txt docs/style-guide.md`
10. Log the three commits in STATUS and commit with
    `git commit --only -m "tasks(freeze): log the rule and the planner shapes" -- tasks/work-convergence-2026-09-12.md`.

The style guide entry, exact:

~~~markdown style=docs/style-guide.md
- **"CONTRACT"**, added 2026-09-13. D564 opens every new plan with a `## CONTRACT` block, so like
  `STATUS` it is a standing structural heading, and `Google.Headings` flags it in each one.
  **Backticks would be worse than the alert here.** `scripts/contract_freeze.py` finds the block by
  its bare heading, so `` ## `CONTRACT` `` passes Vale and freezes nothing, and a plan whose author
  followed the section above would lose its freeze with no error. Same control as `STATUS`: with the
  term absent the probe raises the alert, and with it present the alert clears.
~~~

The four texts, exact:

~~~markdown text=AGENTS.md
- **A plan's `## CONTRACT` block freezes, and review stops at two rounds. Operator ruling 2026-09-12, on a recommendation of mine the operator took (D564).** A plan opens with a `## CONTRACT` block written before implementation: the numbered deliverables, the checks that decide done, and the anti-goals. It freezes when it carries `**FROZEN:** YYYY-MM-DD` with a real date. From then on `scripts/contract_freeze.py`, run by `scripts/hooks/pre-commit`, refuses a commit that changes the block's words or removes it, so what is learned later goes below the block or into `docs/work-inventory.md` and cannot change what done means. **The only way to change a frozen block is a ruling:** the same commit adds `**AMENDED:** Dnnn <reason>` inside the block. The gate checks that the line is new and never looks the number up, so like `# budget:` the exception is visible rather than verified. **Review stops at two rounds.** From round three a non-blocking finding becomes a `docs/work-inventory.md` row with a trigger; a blocker still blocks. **This bounds the autonomous-fix bullet above rather than reversing it:** a bug inside the contract, including anything its checks need, is fixed in the task, and a finding outside it is a row with a trigger. Forward-only: no existing plan gets a block, and nothing already written is a work list. **Why:** a plan here was spec, progress log, findings register and correction record at once, three of those append-only by rule, with nothing bounding the deliverables; a task file that closed took a median of 3 commits while the open tail reached 62 to 180. Whether this worked is DE-63.
~~~

~~~markdown text=.claude/agents/opus-planner.md
1. **Contract**: the plan opens with a `## CONTRACT` block holding the numbered deliverables, the checks that decide done, and the anti-goals. Write its `**FROZEN:** YYYY-MM-DD` line with the placeholder left in; the caller dates it once the plan is settled, before the first implementation commit. Once dated, the block changes only through a new `**AMENDED:** Dnnn <reason>` line in the same commit, and `scripts/hooks/pre-commit` refuses anything else (D564).
~~~

~~~markdown text=.claude/agents/fable-planner.md
1. **Contract**: the plan opens with a `## CONTRACT` block holding the numbered deliverables, the checks that decide done written as binary checks, and the anti-goals. Leave its `**FROZEN:** YYYY-MM-DD` line as the placeholder; the caller dates it once the plan is settled, before the first implementation commit. Once dated, the block changes only through a new `**AMENDED:** Dnnn <reason>` line in the same commit, and `scripts/hooks/pre-commit` refuses anything else (D564).
~~~

~~~markdown text=.claude/agents/fable-plan-reviewer.md
   **The plan opens with a `## CONTRACT` block, and it is where this axis is audited (D564).** Every deliverable carries a check somebody could run; every step serves a deliverable the block names; the anti-goals name what a literal reader would otherwise build. **A plan with no block is a blocker unless it predates D564, and so is a step doing work no deliverable names**, because once the block is dated what it leaves out cannot be required later without a ruling.
~~~

### Step 7 (this session): the phase review, at most two rounds

1. Dispatch `opus-phase-reviewer` in the background. Its brief: deliverables 1 to 4 against the
   CONTRACT block, at the red, green and two `docs(agents)` shas; the report written as it goes to
   `docs/contract-freeze-phase-review.md`, which `.gitignore:225` already un-ignores, opening
   `STATUS: in progress` and closing `STATUS: complete`; the D484 three-part preflight first;
   round 1 of at most 2; every other session's paths, reports and worktrees off limits; findings,
   not edits.
2. In the same turn, log the dispatch in STATUS: the report path, the sha it reads, the scope, and
   `Get-ChildItem docs\contract-freeze-phase-review.md`. Commit it.
3. When it returns, and before anything else, `git add docs/contract-freeze-phase-review.md` and
   `git commit --only -m "docs(freeze): record the phase review" -- docs/contract-freeze-phase-review.md`.
4. Sort the findings. A blocker, or a finding that a deliverable fails its own check, is fixed in
   this task. A code fix is embedded below the block with its new blob id and goes to one batched
   GLM brief in a fresh leg worktree, landed and verified as steps 1 to 4 do it. A prose fix to
   deliverable 3 or 4 is mine, and it comes back to the operator in the close. A finding outside
   the contract becomes a `docs/work-inventory.md` row with a trigger. Round 2 reviews the fixes
   only, and after it a non-blocking finding is a row while a blocker still blocks.
5. Log the close of each round in STATUS and commit it.

### Step 8 (this session): close

1. Run each line of **Checks that decide done** and read its output against the line.
2. `git worktree remove --force "<sp>\cf-verify"`, then
   `git worktree remove --force "C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze"`,
   then `git branch -D contract-freeze-leg`.
3. Set STATUS to `DONE` with each deliverable's sha, and commit it.
4. Read memory `feedback-commit-and-push-each-task` and push if it says to.
5. Report to the operator, quoting the step 6 wording, because it is doctrine a human reads.

## Round 1 fixes

Written 2026-09-13 under step 7 item 4, from `docs/contract-freeze-phase-review.md` as committed
in `cecad2c0`: round 1 of 2, fix-first, no blocker. All of it sits below the CONTRACT block, so none of it changes what done
means. `<fix-commit>` is the commit that adds this section, `<fx>` is
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze-fix`, and `<sp>` is this
session's scratchpad directory.

The three fences in this section sit above `## Embedded files`, and `docs/cf_extract.py` copies
out the first fence that names its target, so from `<fix-commit>` on it extracts these copies of
the test file, the gate, and the harness. The originals further down stay as the record of what
landed first. The extractor and the hook are not re-embedded and extract as before.

### Triage

| Finding | Where it goes | What lands |
|---|---|---|
| F1 [major]: a same-length, date, swap or repeated-word edit is unpinned | the GLM leg, red commit | four refusing arms, which kill M18 and M19 |
| F2 [minor]: tilde fences, nested fences, `# ` headings and the full heading match are unpinned | the GLM leg, red commit | the fence arms run over five fences, plus a level-one heading arm and a `## CONTRACT notes` arm |
| F3 [minor]: an edited AMENDED line licenses any change | the GLM leg: red arms, then the gate | an AMENDED line is appended, never edited, so every earlier one must survive the commit |
| F4 [minor]: a four-backtick fence is closed by three backticks | the GLM leg: red arms, then the gate | a fence closes only on a bare run of its own character at least as long as the one that opened it, the CommonMark rule |
| F5 [minor]: "refuses anything else" overstates | this session, `344e25b0` | the `fix=` texts at the end of this section, quoted to the operator in the close |
| F6 [minor]: the bare `CONTRACT` entry flags sentence-case headings | this session, `37d60bee` | `(?-i)CONTRACT` in `accept.txt`, and the style guide sentence in the `fix=` text, quoted to the operator in the close |
| F6's note: `STATUS` has the same width | DE-65, `cef5bf6e` | a row with a trigger, because nothing in the contract names `STATUS` |
| F7 [minor]: a heading form the gate does not see carries a dated FROZEN line silently | DE-64, `cef5bf6e` | a row with a trigger, because the review placed it outside the contract |
| F8 [minor]: a merge that git commits on its own is not scored | DE-66, `856db637` | a row with a trigger, because no deliverable names merges and the anti-goal bounds the hook edit to `pre-commit` |

### Round 1 premises

Rows continue the numbering of the Premises table. `<sp>\cf-fix1` is a detached worktree
rehearsing the leg: `780af280` is its base, `dba43c69` the red commit and `72d01c27` the green one.

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 41 | The red arms fail against the landed gate, four of them, and for F3 and F4 | measured | `python -m pytest tests/scripts/test_contract_freeze.py -q` in `<sp>\cf-fix1` with the new test file and the gate as landed: `4 failed, 42 passed in 3.57s`, the four FAILED lines step C item 2 names | 2026-09-13 |
| 42 | The fixed gate passes every arm | measured | the same command at `72d01c27`: `46 passed` | 2026-09-13 |
| 43 | The preflight suite still passes, and ruff is clean on both files | measured | at `72d01c27`: `78 passed` for the step 1e command; `python -m ruff check --no-cache` on the two files printed `All checks passed!`, and `python -m ruff format --check` printed `2 files already formatted` | 2026-09-13 |
| 44 | All 27 mutants are killed and the restore passes | measured | the harness in this section, blob `beb2ae3c`, as `python <sp>\cf-fix1\cf-mutants.py <sp>\cf-fix1` at `72d01c27`: `BASELINE exit=0 46 passed in 3.62s`, M1 to M27 each `KILLED`, no `SURVIVED`, `RESTORED exit=0 46 passed in 3.71s`, in 166,017 ms, and `git status --porcelain` then showed only the untracked harness (`<sp>\cf-fix1-mutants.txt`) | 2026-09-13 |
| 45 | The red commit, the green commit and the whole change have these sizes | measured | `git diff --shortstat` over `780af280 dba43c69`: `1 file changed, 54 insertions(+), 4 deletions(-)`; over `dba43c69 72d01c27`: `1 file changed, 13 insertions(+), 10 deletions(-)`; over `780af280 72d01c27`: `2 files changed, 67 insertions(+), 14 deletions(-)` | 2026-09-13 |
| 46 | Nothing on main since that base touches the files the leg changes or runs | measured | `git rev-list --count 780af280..HEAD -- scripts/contract_freeze.py tests/scripts/test_contract_freeze.py scripts/hooks/pre-commit tests/scripts/test_test_hygiene.py tests/scripts/test_check_encoding.py` printed `0` at `344e25b0`, and `git ls-tree HEAD` still shows the ids deliverables 1 and 2 name. Re-measured before landing | 2026-09-13 |
| 47 | Both commit messages pass the `commit-msg` gate | measured | `python scripts/hooks/commit_msg_check.py` exited 0 on `<sp>\cf-msg-red.txt` and `<sp>\cf-msg-green.txt`, which hold the step C and step D messages as their `-m` paragraphs write them | 2026-09-13 |
| 48 | Each fence in this section extracts with its blob id from an LF and a CRLF copy of this plan | measured | `python <sp>\cf-extract-check2.py` wrote this plan as an LF copy and a CRLF copy, sliced the extractor out of each the way step 0 item 3 does, and ran `python docs/cf_extract.py` over five targets. In both copies each printed `0 CR` and hashed to its id: the test file `ba1b0cc5` at 13482 bytes, the gate `b4918bf0` at 6073, the harness `beb2ae3c` at 4199, the extractor `655022ab` at 579 and the hook `1d868a5e` at 4522. The landed gate and the round 1 gate both return no verdict for the plan at `344e25b0` against this one, and the block still ends at `## Premises` | 2026-09-13 |
| 49 | The fix leg's report and preflight file stay out of git, and the round 2 report can be tracked | measured | `git check-ignore -v -n`: `.gitignore:93:docs/*` for `docs/contract-freeze-fix-report.md` and `docs/cf-preflight-7k3p.txt`; `.gitignore:225:!docs/*-review.md` for `docs/contract-freeze-round-2-review.md` | 2026-09-13 |
| 50 | The drafts' worktree runs the repo hooks | measured | `git -C <sp>\cf-fix1 config core.hooksPath` prints `scripts/hooks`, which resolves inside that worktree (row 15) | 2026-09-13 |
| 51 | Under the bare `CONTRACT` entry, sentence-case headings using the word raise `Google.Headings`, and `(?-i)CONTRACT` clears them while keeping both controls | measured | `vale --output=line --config .vale.ini <sp>\cf-vale-probe.md` from the main tree, over five headings: with `CONTRACT`, `Contract roll handling`, `The front-month contract`, `The Frozen CONTRACT Block Is Here` and `A Heading That Is Wrongly Capitalized Everywhere` raised and `## CONTRACT` did not; with `(?-i)CONTRACT`, only the last two raised | 2026-09-13 |
| 52 | With `(?-i)CONTRACT` the deliverable 3 check still prints `0`, over a run that linted the file | measured | the check command in the main tree printed `0`, and the same Vale run without the filter printed 1 line, so the count is not an empty run | 2026-09-13 |
| 53 | A deleted or re-created plan file is not scored | mechanism | the gate lists rows with `"--diff-filter=MR"` (M6 pins it), so a `D` or `A` row never reaches `verdict`; DECIDED and anti-goal 2 say the same | 2026-09-13 |
| 54 | A merge that git commits on its own runs no gate | mechanism | `githooks.html:587-592` in Git 2.43.0: an automatic merge commit invokes `pre-merge-commit`, not `pre-commit`, and `Get-ChildItem scripts/hooks` lists only `commit-msg`, `commit_msg_check.py` and `pre-commit` | 2026-09-13 |
| 55 | Each of the four files carries its step 6 text or its round 1 text | measured | the step F item 4 command, reading the plan from the working copy instead of `HEAD:`, printed `text AGENTS.md False`, `text .claude/agents/opus-planner.md False`, `text .claude/agents/fable-planner.md False` and `text .claude/agents/fable-plan-reviewer.md True`, then `True` on the `fix` line for `AGENTS.md`, both planners and `docs/style-guide.md`. The three `False` lines are the F5 edit, which the `fix=` texts carry | 2026-09-13 |

### Step A (this session): worktree, extractor, dispatch

1. `git worktree add -b contract-freeze-fix "C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze-fix" <fix-commit>`
2. `git -C <fx> rev-parse HEAD` prints `<fix-commit>`, and `git -C <fx> status --porcelain --branch`
   prints only `## contract-freeze-fix`.
3. Bootstrap the extractor with the step 0 item 3 commands, with `$wt` set to `<fx>`. Expect `579`,
   then `655022ab87d7971fc207def0fdac01209f8cba72`.
4. Read the two memory counters, run `ListAgents`, and send each live peer one message saying a
   second Cline leg is starting in `<fx>` and the host claim still stands. Do not wait for replies.
5. Dispatch in the background, the brief below as `$brief`, with `'@` at column 0:

   ```powershell
   $brief = @'
   You are the implementer for one task in this git worktree. Read tasks/work-convergence-2026-09-12.md and carry out Step B, Step C and Step D in its section headed Round 1 fixes, exactly as written there, in order, and nothing else. Every file you commit comes out of that plan through docs/cf_extract.py; never type or edit code yourself. After every command, compare its output with the expected output the step gives. Expected output names the lines that must appear, and other lines are not a mismatch, such as a hook line reading All checks passed or a git add warning that LF will be replaced by CRLF. On any mismatch, stop, write what you ran and what came back into the report, and end the task. Write the report to docs/contract-freeze-fix-report.md as you go: after each numbered check, append the command, its full output and PASS or MISMATCH. Do not wait until the end to write it. Stay inside this worktree. The main working tree at C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal, every other worktree, and every other session report are off limits: do not read or write them. Never run git add -A, git stash, git push, git commit --no-verify, git reset, git checkout of a branch, docker, npm, or any deploy script. Any command you run is killed at 30 seconds; a timeout is a mismatch to report, not a pass. Step B is a preflight: if the side effect file is missing or its content differs, or a command whose output cannot be empty returns empty, run it once more, and if it is still wrong, stop and report. When Step D is done, append DONE and the output of git log --oneline -3 to the report.
   '@
   cline -c "C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze-fix" -m z-ai/glm-5.3-flash --thinking xhigh --auto-approve true $brief
   ```

6. Grep the newest `~/.cline/data/sessions/<id>/<id>.json` for `"model"`; it names
   `z-ai/glm-5.3-flash`.
7. In the same turn, log the dispatch in the STATUS block: the report path
   `<fx>\docs\contract-freeze-fix-report.md`, the base `<fix-commit>`, the scope (steps B to D),
   the check `Get-ChildItem "<fx>\docs\contract-freeze-fix-report.md"; git -C "<fx>" log --oneline -3`,
   and the background capture path. Commit it with
   `git commit --only -m "tasks(freeze): log the fix leg dispatch" -- tasks/work-convergence-2026-09-12.md`.
8. Poll as step 0 item 8 does.

### Step B (leg): preflight and baseline

After each check, append its command, its full output, and PASS or MISMATCH to
`docs/contract-freeze-fix-report.md` before running the next.

- **Ba.** `git rev-parse HEAD` prints a 40-character hexadecimal id.
- **Bb.** `git config --file docs/cf-preflight-7k3p.txt probe.token fix-7k3p-contract`, then
  `git config --file docs/cf-preflight-7k3p.txt --get probe.token` prints `fix-7k3p-contract`.
  Then open `docs/cf-preflight-7k3p.txt` with your file-reading tool: it contains
  `token = fix-7k3p-contract`. If either answer is empty or different, run both commands once
  more, and stop if it is still wrong.
- **Bc.** `git status --porcelain --branch` prints exactly one line, `## contract-freeze-fix`.
- **Bd.** `python docs/cf_extract.py docs/cf_extract.py` prints `docs/cf_extract.py 579 bytes 0 CR`,
  and `git hash-object docs/cf_extract.py` prints `655022ab87d7971fc207def0fdac01209f8cba72`.
- **Be.** `python -m pytest tests/scripts/test_test_hygiene.py tests/scripts/test_check_encoding.py -q`
  ends with a line starting `78 passed`.
- **Bf.** `python -m pytest tests/scripts/test_contract_freeze.py -q` ends with a line starting
  `28 passed`.

### Step C (leg): the red commit

- **Ca.** `python docs/cf_extract.py tests/scripts/test_contract_freeze.py` prints
  `tests/scripts/test_contract_freeze.py 13482 bytes 0 CR`, and
  `git hash-object tests/scripts/test_contract_freeze.py` prints
  `ba1b0cc5f9c9b75009bb2373c0704e9bd68004fe`.
- **Cb.** `python -m pytest tests/scripts/test_contract_freeze.py -q` exits nonzero, its last line
  starts `4 failed, 42 passed`, and it prints four lines starting with these four texts. That
  failure is the expected result.
  - `FAILED tests/scripts/test_contract_freeze.py::TestTheAmendmentHatch::test_editing_an_old_amended_line_licenses_nothing[full-stop]`
  - `FAILED tests/scripts/test_contract_freeze.py::TestTheAmendmentHatch::test_editing_an_old_amended_line_licenses_nothing[unbolded]`
  - `FAILED tests/scripts/test_contract_freeze.py::TestWhereTheBlockEnds::test_a_comment_in_a_fenced_command_does_not_end_the_block[long-holding-short]`
  - `FAILED tests/scripts/test_contract_freeze.py::TestWhereTheBlockEnds::test_a_comment_in_a_fenced_command_does_not_end_the_block[info-string-closes-nothing]`
- **Cc.** `git add tests/scripts/test_contract_freeze.py`. It may print a warning that LF will be
  replaced by CRLF (Premises row 34); that is not a mismatch.
- **Cd.** `git commit -m "tests(freeze): pin the phase review findings before the fix" -m "Round 1 found an edited AMENDED line licensing any change, F3." -m "It also found a long fence closed by a shorter inner one, F4." -m "Red: the four arms for those fail against the landed gate." -m "The other new arms pin comparison and fence rules, F1 and F2."`
  prints `1 file changed, 54 insertions(+), 4 deletions(-)`.
- **Ce.** `git log --oneline -1` shows `tests(freeze): pin the phase review findings before the fix`.

### Step D (leg): the green commit

- **Da.** `python docs/cf_extract.py scripts/contract_freeze.py` prints
  `scripts/contract_freeze.py 6073 bytes 0 CR`, and `git hash-object scripts/contract_freeze.py`
  prints `b4918bf0f7d19102537404e83e0965511b48e23b`.
- **Db.** `python -m pytest tests/scripts/test_contract_freeze.py -q` ends with a line starting
  `46 passed`.
- **Dc.** The Be command again ends with a line starting `78 passed`.
- **Dd.** `python -m ruff check --no-cache scripts/contract_freeze.py tests/scripts/test_contract_freeze.py`
  prints `All checks passed!`, and
  `python -m ruff format --check scripts/contract_freeze.py tests/scripts/test_contract_freeze.py`
  prints `2 files already formatted`.
- **De.** `git add scripts/contract_freeze.py`. The same warning may appear; that is not a mismatch.
- **Df.** `git ls-files -s scripts/contract_freeze.py tests/scripts/test_contract_freeze.py` prints
  `100644 b4918bf0f7d19102537404e83e0965511b48e23b 0` and
  `100644 ba1b0cc5f9c9b75009bb2373c0704e9bd68004fe 0`, each followed by its path.
- **Dg.** `git commit -m "hooks(freeze): fix the two gate defects the phase review found" -m "AMENDED lines are append-only now: an edited one licenses nothing." -m "A fence closes only on its own character, no shorter and bare." -m "That is the CommonMark rule. Findings F3 and F4, ruling D564."`
  prints `1 file changed, 13 insertions(+), 10 deletions(-)`.
- **Dh.** `git log --oneline -3` shows the green subject, the red subject, and then the commit this
  worktree started from, in that order, and `git status --porcelain --branch` prints only
  `## contract-freeze-fix`.
- **Di.** Append `DONE` and the output of `git log --oneline -3` to the report.

The rules for the leg are the ones under step 3, and the brief repeats them.

### Step E (this session): verify the leg and land it

1. Read `<fx>\docs\contract-freeze-fix-report.md` and the background capture. Every check reads
   PASS and the report ends with `DONE`. On a MISMATCH, handle it as step 4 item 1 does, reading
   `<fix-commit>` where that item says `<plan-commit>`.
2. On main, `git rev-list --count <fix-commit>..HEAD -- scripts/contract_freeze.py tests/scripts/test_contract_freeze.py`
   prints `0`. Anything else stops the landing, because the leg's blobs would revert a peer's change.
3. `git diff --shortstat <fix-commit> contract-freeze-fix` prints
   `2 files changed, 67 insertions(+), 14 deletions(-)`.
4. `git ls-tree contract-freeze-fix -- scripts/contract_freeze.py tests/scripts/test_contract_freeze.py`
   prints `100644 blob b4918bf0f7d19102537404e83e0965511b48e23b` and
   `100644 blob ba1b0cc5f9c9b75009bb2373c0704e9bd68004fe`, each followed by its path.
5. `git status --porcelain --branch -- scripts/contract_freeze.py tests/scripts/test_contract_freeze.py`
   prints only the branch line.
6. Land both commits in one PowerShell call. The red commit lands alone and first, with the fixed
   gate already on disk, so a peer's run in the main tree never sees the four red arms fail:

   ```powershell
   $red = git rev-parse contract-freeze-fix~1
   $green = git rev-parse contract-freeze-fix
   git checkout $green -- tests/scripts/test_contract_freeze.py scripts/contract_freeze.py
   if ($LASTEXITCODE -eq 0) { git commit --only -C $red -- tests/scripts/test_contract_freeze.py }
   if ($LASTEXITCODE -eq 0) { git commit --only -C $green -- scripts/contract_freeze.py }
   git log --oneline -3
   ```

   If the red commit was refused, nothing landed: run
   `git checkout HEAD -- tests/scripts/test_contract_freeze.py scripts/contract_freeze.py`, which
   puts the index and both files back, and diagnose. If the green commit was refused after the red
   one landed, fix it and land the gate in the same turn.
7. `git ls-tree HEAD -- scripts/contract_freeze.py tests/scripts/test_contract_freeze.py` prints the
   item 4 ids, and `git log --oneline -3` shows the green subject above the red one.
8. `git worktree add --detach "<sp>\cf-verify-fix" <green>`, where `<green>` is the landed green sha
   on main.
9. The mutant pass, with a 600 s timeout. Never extract into the main tree:

   ```powershell
   $v = "<sp>\cf-verify-fix"
   Copy-Item "C:\Users\Tatenda Bwerinofa\Projects\booksmart-contract-freeze-fix\docs\cf_extract.py" "$v\docs\cf_extract.py"
   Push-Location $v; python docs/cf_extract.py cf-mutants.py; Pop-Location
   git hash-object "$v\cf-mutants.py"
   python "$v\cf-mutants.py" $v
   ```

   The extractor prints `cf-mutants.py 4199 bytes 0 CR`, the hash is
   `beb2ae3c9269ffda7d28d7135e3accfeda2e4a24`, and the harness prints a BASELINE line with
   `46 passed`, `KILLED` for each of M1 to M27, no `SURVIVED`, and a RESTORED line with `exit=0`
   and `46 passed`. That covers the CONTRACT's M1 to M17 check.
10. Read the memory counters, then run the step 4 item 11 command in `<sp>\cf-verify-fix`, with a
    600 s timeout. The summary line names no `failed` and no `error`, and ruff prints
    `All checks passed!`. A failing test outside `tests/scripts/test_contract_freeze.py` is a STOP
    condition: run it at `<fix-commit>` before anything else, and ask.
11. Log the red and green shas and the results of items 9 and 10 in STATUS, and commit with
    `git commit --only -m "tasks(freeze): log the landed round 1 fixes" -- tasks/work-convergence-2026-09-12.md`.

### Step F (this session): round 2, then the close

1. Dispatch `opus-phase-reviewer` in the background for round 2 of 2. Its brief: the step E red and
   green shas, `37d60bee` and `344e25b0`, against the CONTRACT block and this section, and nothing
   else; the report written as it goes to `docs/contract-freeze-round-2-review.md` (row 49),
   opening `STATUS: in progress` and closing `STATUS: complete`; the D484 three-part preflight
   first; scratch named `<sp>\cfr2-*`, listed on a `SCRATCH:` line and removed before it closes;
   every other session's paths, reports and worktrees off limits; findings, not edits.
2. In the same turn, log the dispatch in STATUS: the report path, the shas it reads, the scope, and
   `Get-ChildItem docs\contract-freeze-round-2-review.md`. Commit it.
3. When it returns, and before anything else, commit the report with
   `git commit --only -m "docs(freeze): record the round 2 review" -- docs/contract-freeze-round-2-review.md`
   after a `git add`. Round 2 is the last round: a blocker is fixed in this task, and every other
   finding becomes a `docs/work-inventory.md` row with a trigger.
4. Close with step 8, changed in three places. For the check on the four texts, run the command
   below: each of the four files prints `True` on a `text` line or a `fix` line. Item 2 also
   removes `<sp>\cf-verify-fix`, `<fx>` and `<sp>\cf-fix1` with `git worktree remove --force`,
   deletes the branch `contract-freeze-fix`, and deletes this session's `<sp>\cf-*` files. Item 5
   also quotes the `fix=` texts below, because they are wording a human reads.

   ```powershell
   python -c "import re,subprocess; show=lambda ref: subprocess.run(['git','show',ref],capture_output=True,check=True).stdout.replace(bytes([13,10]),bytes([10])).decode(); plan=show('HEAD:tasks/work-convergence-2026-09-12.md'); [print(kind, path, text in show('HEAD:'+path)) for kind, path, text in re.findall(r'~~~markdown (text|fix)=(\S+)\n(.*?)\n~~~\n', plan, re.S)]"
   ```

   Row 55 is what it printed over this section before `<fix-commit>`.

### The round 1 wording, as landed

F5 changed one line in each of three files at `344e25b0`, and F6 extended the style guide bullet at
`37d60bee`. Each block is the whole line or bullet as it now stands.

~~~markdown fix=AGENTS.md
- **A plan's `## CONTRACT` block freezes, and review stops at two rounds. Operator ruling 2026-09-12, on a recommendation of mine the operator took (D564).** A plan opens with a `## CONTRACT` block written before implementation: the numbered deliverables, the checks that decide done, and the anti-goals. It freezes when it carries `**FROZEN:** YYYY-MM-DD` with a real date. From then on `scripts/contract_freeze.py`, run by `scripts/hooks/pre-commit`, refuses a commit that changes the block's words or removes it, so what is learned later goes below the block or into `docs/work-inventory.md` and cannot change what done means. The gate does not score a plan file that is deleted or re-created, and a merge that git commits on its own runs no pre-commit hook, so neither is refused. **The only way to change a frozen block is a ruling:** the same commit adds `**AMENDED:** Dnnn <reason>` inside the block. The gate checks that the line is new and never looks the number up, so like `# budget:` the exception is visible rather than verified. **Review stops at two rounds.** From round three a non-blocking finding becomes a `docs/work-inventory.md` row with a trigger; a blocker still blocks. **This bounds the autonomous-fix bullet above rather than reversing it:** a bug inside the contract, including anything its checks need, is fixed in the task, and a finding outside it is a row with a trigger. Forward-only: no existing plan gets a block, and nothing already written is a work list. **Why:** a plan here was spec, progress log, findings register and correction record at once, three of those append-only by rule, with nothing bounding the deliverables; a task file that closed took a median of 3 commits while the open tail reached 62 to 180. Whether this worked is DE-63.
~~~

~~~markdown fix=.claude/agents/opus-planner.md
1. **Contract**: the plan opens with a `## CONTRACT` block holding the numbered deliverables, the checks that decide done, and the anti-goals. Write its `**FROZEN:** YYYY-MM-DD` line with the placeholder left in; the caller dates it once the plan is settled, before the first implementation commit. Once dated, the block changes only through a new `**AMENDED:** Dnnn <reason>` line in the same commit, and `scripts/hooks/pre-commit` refuses any other edit to it. The hook does not score a deleted or re-created plan file, and a merge that git commits on its own never runs it (D564).
~~~

~~~markdown fix=.claude/agents/fable-planner.md
1. **Contract**: the plan opens with a `## CONTRACT` block holding the numbered deliverables, the checks that decide done written as binary checks, and the anti-goals. Leave its `**FROZEN:** YYYY-MM-DD` line as the placeholder; the caller dates it once the plan is settled, before the first implementation commit. Once dated, the block changes only through a new `**AMENDED:** Dnnn <reason>` line in the same commit, and `scripts/hooks/pre-commit` refuses any other edit to it. The hook does not score a deleted or re-created plan file, and a merge that git commits on its own never runs it (D564).
~~~

~~~markdown fix=docs/style-guide.md
- **"CONTRACT"**, added 2026-09-13. D564 opens every new plan with a `## CONTRACT` block, so like
  `STATUS` it is a standing structural heading, and `Google.Headings` flags it in each one.
  **Backticks would be worse than the alert here.** `scripts/contract_freeze.py` finds the block by
  its bare heading, so `` ## `CONTRACT` `` passes Vale and freezes nothing, and a plan whose author
  followed the section above would lose its freeze with no error. Same control as `STATUS`: with the
  term absent the probe raises the alert, and with it present the alert clears.
  **The entry is written `(?-i)CONTRACT`, case-sensitive, and a bare `CONTRACT` was too wide.**
  Vale matches a bare entry against a heading in any case and then asks for the entry's own case,
  so the bare form made `Google.Headings` flag sentence-cased headings that use the word, such as
  `## Contract roll handling` and `## The front-month contract`. Measured 2026-09-13: with `(?-i)`, those
  clear, `## CONTRACT` still clears, and `## The Frozen CONTRACT Block Is Here` still raises.
  `STATUS` has the same width, and DE-65 holds that one.
~~~

### What each new mutant breaks, and the test that kills it

Measured in `<sp>\cf-fix1` at `72d01c27` (row 44). M1 to M17 break what the table under the
originals says, and their kills are unchanged except M2, which now fails six tests: the fenced
comment arm for all five fences, and `test_a_contract_heading_inside_a_fence_is_not_a_block`.

| Mutant | What it breaks | Killed by |
|---|---|---|
| M18 | Blocks are compared by word count | `test_an_edit_keeping_the_length_or_the_vocabulary_is_refused[same-length]`, `[frozen-date]`, `[swapped-lines]` |
| M19 | Blocks are compared by the set of their words | `test_an_edit_keeping_the_length_or_the_vocabulary_is_refused[repeated-word]`, `[swapped-lines]` |
| M20 | A tilde fence is not a fence | `test_a_comment_in_a_fenced_command_does_not_end_the_block[tilde]` |
| M21 | A long enough marker closes a fence whatever its character | `test_the_block_still_ends_after_a_fence_closes[tilde-holding-backtick]` |
| M22 | A marker of the same character closes a fence however short | `test_the_block_still_ends_after_a_fence_closes[long-holding-short]` |
| M23 | A marker carrying an info string closes a fence | `test_a_comment_in_a_fenced_command_does_not_end_the_block[info-string-closes-nothing]` |
| M24 | Editing an old AMENDED line licenses the change | `test_editing_an_old_amended_line_licenses_nothing[full-stop]`, `[unbolded]` |
| M25 | A new AMENDED line licenses a change only in a block that had none | `test_a_second_amended_line_licenses_the_change` |
| M26 | A level-one heading no longer ends the block | `test_a_level_one_heading_ends_the_block` |
| M27 | A heading that only starts with `CONTRACT` opens a block | `test_a_heading_that_only_starts_with_contract_is_not_a_block` |

### The test file, blob ba1b0cc5f9c9b75009bb2373c0704e9bd68004fe, 13482 bytes

~~~python file=tests/scripts/test_contract_freeze.py
"""Pin the contract freeze: a frozen ## CONTRACT block changes only by ruling.

The gate reads the block from HEAD and from the commit, compares their words,
and refuses a change or a removal that adds no AMENDED line. Ruling: D564.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = _ROOT / "scripts"


def _load(name: str):
    if str(_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(_SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


cf = _load("contract_freeze")

FENCE = "`" * 3
TILDE = "~" * 3
DELIVERABLES = ("1. The gate.", "2. Its tests.")
RULED = "**AMENDED:** D999 the operator ruled it in"
FENCED = {
    "backtick": (FENCE + "sh", "# from the repo root", FENCE),
    "tilde": (TILDE + "sh", "# from the repo root", TILDE),
    "tilde-holding-backtick": (TILDE + "md", FENCE + "sh", "# from the repo root", FENCE, TILDE),
    "long-holding-short": ("`" * 4 + "md", FENCE + "sh", "# from the repo root", FENCE, "`" * 4),
    "info-string-closes-nothing": (FENCE + "md", FENCE + "sh", "# from the repo root", FENCE),
}


def _plan(*contract: str, frozen: str = "**FROZEN:** 2026-09-13", below: str = "Notes.") -> str:
    rows = ["# A plan", "", "STATUS: in progress", "", "## CONTRACT", ""]
    if frozen:
        rows += [frozen, ""]
    rows += [*contract, "", "## Plan", "", below]
    return "\n".join(rows) + "\n"


class TestWhatTheFreezeRefuses:
    def test_an_unfrozen_block_may_change(self):
        head = _plan(*DELIVERABLES, frozen="")
        new = _plan(*DELIVERABLES, "3. One more thing.", frozen="")
        assert cf.verdict(head, new) is None

    def test_a_change_to_a_frozen_block_is_refused(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_removing_a_frozen_block_is_refused(self):
        head = _plan(*DELIVERABLES)
        new = "# A plan\n\nSTATUS: in progress\n\n## Plan\n\nNotes.\n"
        assert cf.verdict(head, new) == cf.REMOVED

    def test_deleting_the_frozen_line_is_a_change(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, frozen="")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_freezing_an_unfrozen_block_passes(self):
        head = _plan(*DELIVERABLES, frozen="")
        new = _plan(*DELIVERABLES)
        assert cf.verdict(head, new) is None


class TestTheAmendmentHatch:
    @pytest.mark.parametrize(
        "amended",
        [RULED, "- AMENDED: D999 the operator ruled it in"],
        ids=["bold", "bullet"],
    )
    def test_a_new_amended_line_licenses_the_change(self, amended):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, "3. One more thing.", amended)
        assert cf.verdict(head, new) is None

    def test_an_amended_line_already_in_head_licenses_nothing_further(self):
        head = _plan(*DELIVERABLES, RULED)
        new = _plan(*DELIVERABLES, RULED, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_an_amended_line_without_a_ruling_number_licenses_nothing(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, "3. One more thing.", "**AMENDED:** it seemed small")
        assert cf.verdict(head, new) == cf.CHANGED

    @pytest.mark.parametrize(
        "edited", [RULED + ".", RULED.replace("**", "")], ids=["full-stop", "unbolded"]
    )
    def test_editing_an_old_amended_line_licenses_nothing(self, edited):
        head = _plan(*DELIVERABLES, RULED)
        new = _plan(*DELIVERABLES, edited, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_a_second_amended_line_licenses_the_change(self):
        head = _plan(*DELIVERABLES, RULED)
        new = _plan(*DELIVERABLES, RULED, "3. One more thing.", "**AMENDED:** D1000 ruled again")
        assert cf.verdict(head, new) is None


class TestWhereTheBlockEnds:
    def test_edits_outside_the_block_pass(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, below="Notes, and a finding for later.")
        new = new.replace("STATUS: in progress", "STATUS: DONE")
        assert cf.verdict(head, new) is None

    def test_a_level_three_heading_stays_inside_the_block(self):
        head = _plan("### Deliverables", *DELIVERABLES)
        new = _plan("### Deliverables", *DELIVERABLES, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    @pytest.mark.parametrize("fenced", list(FENCED.values()), ids=list(FENCED))
    def test_a_comment_in_a_fenced_command_does_not_end_the_block(self, fenced):
        head = _plan(*fenced, *DELIVERABLES)
        new = _plan(*fenced, *DELIVERABLES, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    @pytest.mark.parametrize("fenced", list(FENCED.values()), ids=list(FENCED))
    def test_the_block_still_ends_after_a_fence_closes(self, fenced):
        head = _plan(*fenced, *DELIVERABLES)
        new = _plan(*fenced, *DELIVERABLES, below="Notes, and a finding for later.")
        assert cf.verdict(head, new) is None

    def test_a_level_one_heading_ends_the_block(self):
        head = _plan(*DELIVERABLES).replace("## Plan", "# Appendix")
        new = head.replace("Notes.", "Notes, and a finding for later.")
        assert cf.verdict(head, new) is None

    def test_a_heading_that_only_starts_with_contract_is_not_a_block(self):
        head = _plan(*DELIVERABLES).replace("## CONTRACT", "## CONTRACT notes")
        new = head.replace("2. Its tests.", "2. Its docs.")
        assert cf.verdict(head, new) is None

    def test_a_contract_heading_inside_a_fence_is_not_a_block(self):
        example = [FENCE, "## CONTRACT", "", "**FROZEN:** 2026-09-13", "", "1. Example.", FENCE]
        head = "\n".join(["# A plan", "", *example, ""])
        new = head.replace("1. Example.", "1. Another example.")
        assert cf.verdict(head, new) is None


class TestTheComparisonIsByWords:
    @pytest.mark.parametrize(
        "reflow",
        [
            lambda text: text.replace("\n", "\r\n"),
            lambda text: text.replace("1. The gate.", "1. The\ngate."),
            lambda text: text.replace("1. The gate.", "1.  The   gate."),
            lambda text: text.replace("2. Its tests.", "\n\n2. Its tests."),
        ],
        ids=["crlf", "rewrap", "spaces", "blank-lines"],
    )
    def test_layout_is_not_an_edit(self, reflow):
        head = _plan(*DELIVERABLES)
        assert cf.verdict(head, reflow(head)) is None

    @pytest.mark.parametrize(
        ("head", "new"),
        [
            (_plan(*DELIVERABLES), _plan("1. The gate.", "2. Its docs.")),
            (_plan(*DELIVERABLES), _plan(*DELIVERABLES, frozen="**FROZEN:** 2026-09-14")),
            (_plan(*DELIVERABLES), _plan("2. Its tests.", "1. The gate.")),
            (_plan("1. No sweep.", "2. No retrofit."), _plan("1. No sweep.", "2. retrofit.")),
        ],
        ids=["same-length", "frozen-date", "swapped-lines", "repeated-word"],
    )
    def test_an_edit_keeping_the_length_or_the_vocabulary_is_refused(self, head, new):
        assert cf.verdict(head, new) == cf.CHANGED


class TestWhatFreezesABlock:
    def test_the_date_placeholder_does_not_freeze(self):
        placeholder = "**FROZEN:** YYYY-MM-DD"
        head = _plan(*DELIVERABLES, frozen=placeholder)
        new = _plan(*DELIVERABLES, "3. One more thing.", frozen=placeholder)
        assert cf.verdict(head, new) is None

    @pytest.mark.parametrize(
        "marker",
        ["**FROZEN:** 2026-09-13", "FROZEN: 2026-09-13", "- **FROZEN:** 2026-09-13"],
        ids=["bold", "plain", "bullet"],
    )
    def test_a_dated_frozen_line_freezes(self, marker):
        head = _plan(*DELIVERABLES, frozen=marker)
        new = _plan(*DELIVERABLES, "3. One more thing.", frozen=marker)
        assert cf.verdict(head, new) == cf.CHANGED


def _git(repo: Path, *args: str, check: bool = True, env=None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "user.email=t@e.st", "-c", "user.name=t", *args],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def _write(repo: Path, name: str, text: str) -> None:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def _repo(tmp_path: Path, files: dict[str, str]) -> Path:
    _git(tmp_path, "init", "-q")
    for name, text in files.items():
        _write(tmp_path, name, text)
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "seed")
    return tmp_path


def _run_gate(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(_SCRIPTS / "contract_freeze.py"), *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


PLAN = "tasks/plan.md"


@pytest.mark.medium
class TestTheGateAgainstARepository:
    def test_a_staged_edit_to_a_frozen_block_is_refused(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        _write(repo, PLAN, _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "add", PLAN)
        result = _run_gate(repo)
        assert result.returncode == 1, result.stderr
        assert f"{PLAN}: {cf.CHANGED}" in result.stderr

    def test_a_staged_edit_outside_the_block_passes(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        _write(repo, PLAN, _plan(*DELIVERABLES, below="Notes, and a finding for later."))
        _git(repo, "add", PLAN)
        result = _run_gate(repo)
        assert result.returncode == 0, result.stderr

    def test_a_renamed_plan_is_scored_against_its_old_path(self, tmp_path):
        # Enough lines that the edit stays above git's 50% similarity threshold,
        # or git reports a delete plus an add and the rename path never runs.
        notes = "\n".join(f"Note {i}." for i in range(40))
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES, below=notes)})
        _git(repo, "mv", PLAN, "tasks/renamed.md")
        _write(repo, "tasks/renamed.md", _plan(*DELIVERABLES, "3. One more thing.", below=notes))
        _git(repo, "add", "tasks/renamed.md")
        status = _git(repo, "diff", "--cached", "--name-status").stdout
        assert status.startswith("R"), f"git did not call this a rename: {status!r}"
        result = _run_gate(repo)
        assert result.returncode == 1, result.stderr
        assert f"tasks/renamed.md: {cf.CHANGED}" in result.stderr

    def test_the_row_after_a_rename_is_still_scored(self, tmp_path):
        frozen = _plan(*DELIVERABLES)
        repo = _repo(tmp_path, {"tasks/a.md": "An old note.\n", "tasks/c.md": frozen})
        _git(repo, "mv", "tasks/a.md", "tasks/b.md")
        _write(repo, "tasks/c.md", _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "add", "tasks/c.md")
        status = _git(repo, "diff", "--cached", "--name-status").stdout
        assert status.startswith("R"), f"the rename is not the first row: {status!r}"
        result = _run_gate(repo)
        assert result.returncode == 1, result.stderr
        assert f"tasks/c.md: {cf.CHANGED}" in result.stderr

    def test_a_committed_range_is_scored(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        _write(repo, PLAN, _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "commit", "-qam", "edit")
        result = _run_gate(repo, "--range", "HEAD~1..HEAD")
        assert result.returncode == 1, result.stderr
        assert f"{PLAN}: {cf.CHANGED}" in result.stderr

    def test_a_contract_outside_markdown_is_not_scored(self, tmp_path):
        repo = _repo(tmp_path, {"notes.txt": _plan(*DELIVERABLES)})
        _write(repo, "notes.txt", _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "add", "notes.txt")
        result = _run_gate(repo)
        assert result.returncode == 0, result.stderr


@pytest.mark.medium
class TestTheHook:
    def test_a_plan_only_commit_is_refused_and_one_outside_the_block_lands(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        for name in ("hooks/pre-commit", "check_encoding.py", "contract_freeze.py"):
            (repo / "scripts" / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(_SCRIPTS / name, repo / "scripts" / name)
        path = f"{Path(sys.executable).parent}{os.pathsep}{os.environ.get('PATH', '')}"
        env = {**os.environ, "PATH": path}
        hooked = ("-c", "core.hooksPath=scripts/hooks", "commit", "-qm", "edit", "--", PLAN)

        _write(repo, PLAN, _plan(*DELIVERABLES, "3. One more thing."))
        refused = _git(repo, *hooked, check=False, env=env)
        assert refused.returncode != 0, "the hook let a frozen contract edit through"
        assert "contract_freeze:" in refused.stderr

        _write(repo, PLAN, _plan(*DELIVERABLES).replace("in progress", "DONE"))
        landed = _git(repo, *hooked, check=False, env=env)
        assert landed.returncode == 0, landed.stderr
~~~

### The gate, blob b4918bf0f7d19102537404e83e0965511b48e23b, 6073 bytes

~~~python file=scripts/contract_freeze.py
"""Refuse a commit that edits a frozen ## CONTRACT block in a Markdown file.

A plan opens with a ## CONTRACT block: the deliverables, the checks that decide
done and the anti-goals. Once the block carries a FROZEN line with a real
date, what done means is fixed. A commit that changes the block's words, or
removes the block, is refused unless the same commit adds a new AMENDED line
naming the Dnnn that ruled the change and leaves every earlier AMENDED line as
it was. Edits anywhere else in the file pass.

Scores staged modifications and renames of Markdown paths, or a commit range
with --range base..head. A file deleted, or deleted and re-created, is not
scored, and an AMENDED line's Dnnn is never looked up. Ruling: D564.
"""

from __future__ import annotations

import argparse
import re
import sys

# The git plumbing is check_encoding's; both scripts run from the same hook.
from check_encoding import GitFailed, blob, git_output, parse_range

HEADING = re.compile(r"## CONTRACT\s*")
END = re.compile(r"#{1,2} ")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
# A bullet may lead either marker: plans write their lines as lists, and a
# marker the gate cannot see would freeze nothing and say nothing.
FROZEN = re.compile(r"\s*(?:[-*+]\s+)?\*{0,2}FROZEN:\*{0,2} \d{4}-\d{2}-\d{2}")
AMENDED = re.compile(r"\s*(?:[-*+]\s+)?\*{0,2}AMENDED:\*{0,2} D\d+ +\S")
DIFF = ("--name-status", "-M", "--diff-filter=MR", "-z")

CHANGED = "changes the frozen ## CONTRACT block and adds no AMENDED line"
REMOVED = "removes the frozen ## CONTRACT block"


def contract_block(text: str) -> list[str] | None:
    """The lines of the first ## CONTRACT block outside a code fence, or None.

    The block runs to the next level-one or level-two heading, so a ###
    subsection stays inside it and a # comment in a fenced command ends nothing.
    A fence closes as CommonMark closes one: the same character, at least as
    many of it, and nothing after them.
    """
    lines = text.splitlines()
    fence = None
    start = None
    for index, line in enumerate(lines):
        marker = FENCE.match(line)
        if fence is not None:
            if marker and marker.group(1).startswith(fence) and not marker.group(2).strip():
                fence = None
        elif marker:
            fence = marker.group(1)
        elif start is None:
            if HEADING.fullmatch(line):
                start = index
        elif END.match(line):
            return lines[start:index]
    return None if start is None else lines[start:]


def frozen(block: list[str] | None) -> bool:
    return block is not None and any(FROZEN.match(line) for line in block)


def amendments(block: list[str]) -> set[str]:
    return {line.strip() for line in block if AMENDED.match(line)}


def words(block: list[str]) -> list[str]:
    """The block's words, so a rewrap or a line-ending change is not an edit."""
    return " ".join(block).split()


def verdict(head_text: str, new_text: str) -> str | None:
    """Why the new text breaks the head text's freeze, or None when it does not."""
    old = contract_block(head_text)
    if not frozen(old):
        return None
    new = contract_block(new_text)
    if new is None:
        return REMOVED
    if words(new) == words(old):
        return None
    # Amendments are appended, never edited: an edited old line is not a ruling.
    if amendments(old) <= amendments(new) and amendments(new) - amendments(old):
        return None
    return CHANGED


def changed_pairs(raw: bytes) -> list[tuple[str, str]]:
    """(old path, new path) for each row of `git diff --name-status -z`."""
    fields = raw.decode("utf-8", errors="replace").split("\0")
    pairs: list[tuple[str, str]] = []
    index = 0
    while index < len(fields) and fields[index]:
        if fields[index][0] in "RC":
            pairs.append((fields[index + 1], fields[index + 2]))
            index += 3
        else:
            pairs.append((fields[index + 1], fields[index + 1]))
            index += 2
    return pairs


def findings(rev_range: str | None = None) -> list[str]:
    """Every reason to refuse, as printable lines."""
    if rev_range:
        base, head = parse_range(rev_range)
        args = ["diff", *DIFF, base, head]
    else:
        base, head = "HEAD", ""
        args = ["diff", "--cached", *DIFF]

    out: list[str] = []
    for old_path, new_path in changed_pairs(git_output(args)):
        # The freeze lives in the old blob, and a rename's old path is the only
        # one the base revision holds.
        if not old_path.lower().endswith(".md"):
            continue
        before = blob(base, old_path)
        if before is None:
            continue
        after = blob(head, new_path) or b""
        reason = verdict(
            before.decode("utf-8", errors="replace"), after.decode("utf-8", errors="replace")
        )
        if reason:
            out.append(f"{new_path}: {reason}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Refuse an edit to a frozen plan contract.")
    parser.add_argument("--range", dest="rev_range", help="score a commit range, base..head")
    args = parser.parse_args()

    try:
        problems = findings(args.rev_range)
    except (ValueError, GitFailed) as exc:
        parser.error(str(exc))
    if not problems:
        return 0
    print("contract_freeze: refusing the commit.", file=sys.stderr)
    for line in problems:
        print(f"contract_freeze: {line}", file=sys.stderr)
    print(file=sys.stderr)
    print("contract_freeze: what done means was fixed when the block froze. Put", file=sys.stderr)
    print("contract_freeze: new material outside the block, or rule the change", file=sys.stderr)
    print("contract_freeze: and add `**AMENDED:** Dnnn <reason>` inside it, with", file=sys.stderr)
    print("contract_freeze: the Dnnn row in docs/work-inventory.md. See D564.", file=sys.stderr)
    print("contract_freeze: --no-verify is not the answer.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
~~~

### The mutant harness, blob beb2ae3c9269ffda7d28d7135e3accfeda2e4a24, 4199 bytes

Run by this session in step E, never by the leg. M18 to M27 are the round 1 mutants; `CLOSES` and
`KEPT` name the two expressions the gate fix added.

~~~python file=cf-mutants.py
"""Apply each contract_freeze mutant, run the test file, report the failures, restore."""

import os
import re
import subprocess
import sys
from pathlib import Path

WT = Path(sys.argv[1])
GATE = WT / "scripts" / "contract_freeze.py"
HOOK = WT / "scripts" / "hooks" / "pre-commit"
TESTS = "tests/scripts/test_contract_freeze.py"
HOOK_LINE = b"python scripts/contract_freeze.py || exit 1\n"
EXIT_LINE = b'[ -z "$files" ] && exit 0\n'
CLOSES = b"marker.group(1).startswith(fence)"
KEPT = b"amendments(old) <= amendments(new)"

MUTANTS = {
    "M1": [(GATE, rb'END = re.compile(r"#{1,2} ")', rb'END = re.compile(r"#{1,3} ")')],
    "M2": [(GATE, b"marker = FENCE.match(line)", b"marker = None")],
    "M3": [(GATE, b"    if not frozen(old):", b"    if not frozen(contract_block(new_text)):")],
    "M4": [(GATE, b"amendments(new) - amendments(old)", b"amendments(new)")],
    "M5": [(GATE, b"words(new) == words(old)", b"new == old")],
    "M6": [(GATE, b'"--diff-filter=MR"', b'"--diff-filter=M"')],
    "M7": [(GATE, b"before = blob(base, old_path)", b"before = blob(base, new_path)")],
    "M8": [(GATE, b'base, head = "HEAD", ""', b'base, head = "HEAD", "HEAD"')],
    "M9": [(HOOK, HOOK_LINE, b""), (HOOK, EXIT_LINE, EXIT_LINE + HOOK_LINE)],
    "M10": [(GATE, rb' \d{4}-\d{2}-\d{2}")', rb' \S+")')],
    "M11": [(GATE, b"        return REMOVED", b"        return None")],
    "M12": [(GATE, b"after = blob(head, new_path)", b"after = blob(base, new_path)")],
    "M13": [(GATE, b'        if not old_path.lower().endswith(".md"):\n            continue\n', b"")],
    "M14": [(GATE, rb'AMENDED:\*{0,2} D\d+ +\S")', rb'AMENDED:\*{0,2}")')],
    "M15": [(GATE, rb'r"\s*(?:[-*+]\s+)?\*{0,2}FROZEN', rb'r"\s*\*{0,2}FROZEN')],
    "M16": [(GATE, rb'r"\s*(?:[-*+]\s+)?\*{0,2}AMENDED', rb'r"\s*\*{0,2}AMENDED')],
    "M17": [(GATE, b"            index += 3", b"            index += 2")],
    "M18": [(GATE, b"words(new) == words(old)", b"len(words(new)) == len(words(old))")],
    "M19": [(GATE, b"words(new) == words(old)", b"set(words(new)) == set(words(old))")],
    "M20": [(GATE, rb'(`{3,}|~{3,})(.*)")', rb'(`{3,})(.*)")')],
    "M21": [(GATE, CLOSES, b"len(marker.group(1)) >= len(fence)")],
    "M22": [(GATE, CLOSES, b"marker.group(1)[0] == fence[0]")],
    "M23": [(GATE, b" and not marker.group(2).strip()", b"")],
    "M24": [(GATE, KEPT + b" and ", b"")],
    "M25": [(GATE, KEPT, b"not amendments(old)")],
    "M26": [(GATE, rb'END = re.compile(r"#{1,2} ")', rb'END = re.compile(r"#{2} ")')],
    "M27": [(GATE, b"HEADING.fullmatch(line)", b"HEADING.match(line)")],
}


def run() -> tuple[int, list[str], str]:
    env = {**os.environ, "PYTHONPATH": "src"}
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", TESTS, "-q", "-rfE", "-p", "no:cacheprovider"],
        cwd=WT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    failed = sorted(
        m.group(2) for m in re.finditer(r"^(FAILED|ERROR) \S+::(\S+)", proc.stdout, re.M)
    )
    tail = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "<no output>"
    return proc.returncode, failed, tail


def main() -> None:
    names = sys.argv[2:] or list(MUTANTS)
    code, failed, tail = run()
    print(f"BASELINE exit={code} {tail} failed={failed}")
    for name in names:
        originals = {path: path.read_bytes() for path, _, _ in MUTANTS[name]}
        try:
            for path, old, new in MUTANTS[name]:
                current = path.read_bytes().replace(b"\r\n", b"\n")
                count = current.count(old)
                if count != 1:
                    raise SystemExit(f"{name}: expected 1 match in {path.name}, found {count}")
                path.write_bytes(current.replace(old, new))
            code, failed, tail = run()
            verdict = "KILLED" if failed else "SURVIVED"
            print(f"{name} {verdict} exit={code} {tail}")
            for test in failed:
                print(f"    {test}")
        finally:
            for path, data in originals.items():
                path.write_bytes(data)
    code, failed, tail = run()
    print(f"RESTORED exit={code} {tail} failed={failed}")


if __name__ == "__main__":
    main()
~~~

## Embedded files

Each fence below names its target after `file=` on the opening line and closes on a line that is
exactly `~~~`. `docs/cf_extract.py` copies the lines between the two out byte for byte, with CRLF
read as LF, so a checkout's line endings do not change a blob id. No embedded file has a line that
is exactly `~~~`.

### The extractor, blob 655022ab87d7971fc207def0fdac01209f8cba72, 579 bytes

~~~python file=docs/cf_extract.py
"""Copy a file embedded in the plan out byte for byte: python docs/cf_extract.py <path>..."""

import pathlib
import sys

PLAN = pathlib.Path("tasks/work-convergence-2026-09-12.md")
LF = bytes([10])
CRLF = bytes([13, 10])
FENCE = b"~~~"

text = PLAN.read_bytes().replace(CRLF, LF)
for target in sys.argv[1:]:
    opener = b" file=" + target.encode() + LF
    start = text.index(opener) + len(opener)
    end = text.index(LF + FENCE + LF, start) + 1
    data = text[start:end]
    pathlib.Path(target).write_bytes(data)
    print(target, len(data), "bytes", data.count(13), "CR")
~~~

### The test file, blob 3da8baf30ffc9734393422fd494d4325d957b63b, 10974 bytes

~~~python file=tests/scripts/test_contract_freeze.py
"""Pin the contract freeze: a frozen ## CONTRACT block changes only by ruling.

The gate reads the block from HEAD and from the commit, compares their words,
and refuses a change or a removal that adds no AMENDED line. Ruling: D564.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = _ROOT / "scripts"


def _load(name: str):
    if str(_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(_SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


cf = _load("contract_freeze")

FENCE = "`" * 3
DELIVERABLES = ("1. The gate.", "2. Its tests.")
RULED = "**AMENDED:** D999 the operator ruled it in"


def _plan(*contract: str, frozen: str = "**FROZEN:** 2026-09-13", below: str = "Notes.") -> str:
    rows = ["# A plan", "", "STATUS: in progress", "", "## CONTRACT", ""]
    if frozen:
        rows += [frozen, ""]
    rows += [*contract, "", "## Plan", "", below]
    return "\n".join(rows) + "\n"


class TestWhatTheFreezeRefuses:
    def test_an_unfrozen_block_may_change(self):
        head = _plan(*DELIVERABLES, frozen="")
        new = _plan(*DELIVERABLES, "3. One more thing.", frozen="")
        assert cf.verdict(head, new) is None

    def test_a_change_to_a_frozen_block_is_refused(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_removing_a_frozen_block_is_refused(self):
        head = _plan(*DELIVERABLES)
        new = "# A plan\n\nSTATUS: in progress\n\n## Plan\n\nNotes.\n"
        assert cf.verdict(head, new) == cf.REMOVED

    def test_deleting_the_frozen_line_is_a_change(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, frozen="")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_freezing_an_unfrozen_block_passes(self):
        head = _plan(*DELIVERABLES, frozen="")
        new = _plan(*DELIVERABLES)
        assert cf.verdict(head, new) is None


class TestTheAmendmentHatch:
    @pytest.mark.parametrize(
        "amended",
        [RULED, "- AMENDED: D999 the operator ruled it in"],
        ids=["bold", "bullet"],
    )
    def test_a_new_amended_line_licenses_the_change(self, amended):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, "3. One more thing.", amended)
        assert cf.verdict(head, new) is None

    def test_an_amended_line_already_in_head_licenses_nothing_further(self):
        head = _plan(*DELIVERABLES, RULED)
        new = _plan(*DELIVERABLES, RULED, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_an_amended_line_without_a_ruling_number_licenses_nothing(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, "3. One more thing.", "**AMENDED:** it seemed small")
        assert cf.verdict(head, new) == cf.CHANGED


class TestWhereTheBlockEnds:
    def test_edits_outside_the_block_pass(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, below="Notes, and a finding for later.")
        new = new.replace("STATUS: in progress", "STATUS: DONE")
        assert cf.verdict(head, new) is None

    def test_a_level_three_heading_stays_inside_the_block(self):
        head = _plan("### Deliverables", *DELIVERABLES)
        new = _plan("### Deliverables", *DELIVERABLES, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_a_comment_in_a_fenced_command_does_not_end_the_block(self):
        command = (FENCE + "sh", "# from the repo root", "python -m pytest tests -q", FENCE)
        head = _plan(*command, *DELIVERABLES)
        new = _plan(*command, *DELIVERABLES, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_a_contract_heading_inside_a_fence_is_not_a_block(self):
        example = [FENCE, "## CONTRACT", "", "**FROZEN:** 2026-09-13", "", "1. Example.", FENCE]
        head = "\n".join(["# A plan", "", *example, ""])
        new = head.replace("1. Example.", "1. Another example.")
        assert cf.verdict(head, new) is None


class TestTheComparisonIsByWords:
    @pytest.mark.parametrize(
        "reflow",
        [
            lambda text: text.replace("\n", "\r\n"),
            lambda text: text.replace("1. The gate.", "1. The\ngate."),
            lambda text: text.replace("1. The gate.", "1.  The   gate."),
            lambda text: text.replace("2. Its tests.", "\n\n2. Its tests."),
        ],
        ids=["crlf", "rewrap", "spaces", "blank-lines"],
    )
    def test_layout_is_not_an_edit(self, reflow):
        head = _plan(*DELIVERABLES)
        assert cf.verdict(head, reflow(head)) is None


class TestWhatFreezesABlock:
    def test_the_date_placeholder_does_not_freeze(self):
        placeholder = "**FROZEN:** YYYY-MM-DD"
        head = _plan(*DELIVERABLES, frozen=placeholder)
        new = _plan(*DELIVERABLES, "3. One more thing.", frozen=placeholder)
        assert cf.verdict(head, new) is None

    @pytest.mark.parametrize(
        "marker",
        ["**FROZEN:** 2026-09-13", "FROZEN: 2026-09-13", "- **FROZEN:** 2026-09-13"],
        ids=["bold", "plain", "bullet"],
    )
    def test_a_dated_frozen_line_freezes(self, marker):
        head = _plan(*DELIVERABLES, frozen=marker)
        new = _plan(*DELIVERABLES, "3. One more thing.", frozen=marker)
        assert cf.verdict(head, new) == cf.CHANGED


def _git(repo: Path, *args: str, check: bool = True, env=None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "user.email=t@e.st", "-c", "user.name=t", *args],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def _write(repo: Path, name: str, text: str) -> None:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def _repo(tmp_path: Path, files: dict[str, str]) -> Path:
    _git(tmp_path, "init", "-q")
    for name, text in files.items():
        _write(tmp_path, name, text)
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "seed")
    return tmp_path


def _run_gate(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(_SCRIPTS / "contract_freeze.py"), *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


PLAN = "tasks/plan.md"


@pytest.mark.medium
class TestTheGateAgainstARepository:
    def test_a_staged_edit_to_a_frozen_block_is_refused(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        _write(repo, PLAN, _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "add", PLAN)
        result = _run_gate(repo)
        assert result.returncode == 1, result.stderr
        assert f"{PLAN}: {cf.CHANGED}" in result.stderr

    def test_a_staged_edit_outside_the_block_passes(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        _write(repo, PLAN, _plan(*DELIVERABLES, below="Notes, and a finding for later."))
        _git(repo, "add", PLAN)
        result = _run_gate(repo)
        assert result.returncode == 0, result.stderr

    def test_a_renamed_plan_is_scored_against_its_old_path(self, tmp_path):
        # Enough lines that the edit stays above git's 50% similarity threshold,
        # or git reports a delete plus an add and the rename path never runs.
        notes = "\n".join(f"Note {i}." for i in range(40))
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES, below=notes)})
        _git(repo, "mv", PLAN, "tasks/renamed.md")
        _write(repo, "tasks/renamed.md", _plan(*DELIVERABLES, "3. One more thing.", below=notes))
        _git(repo, "add", "tasks/renamed.md")
        status = _git(repo, "diff", "--cached", "--name-status").stdout
        assert status.startswith("R"), f"git did not call this a rename: {status!r}"
        result = _run_gate(repo)
        assert result.returncode == 1, result.stderr
        assert f"tasks/renamed.md: {cf.CHANGED}" in result.stderr

    def test_the_row_after_a_rename_is_still_scored(self, tmp_path):
        frozen = _plan(*DELIVERABLES)
        repo = _repo(tmp_path, {"tasks/a.md": "An old note.\n", "tasks/c.md": frozen})
        _git(repo, "mv", "tasks/a.md", "tasks/b.md")
        _write(repo, "tasks/c.md", _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "add", "tasks/c.md")
        status = _git(repo, "diff", "--cached", "--name-status").stdout
        assert status.startswith("R"), f"the rename is not the first row: {status!r}"
        result = _run_gate(repo)
        assert result.returncode == 1, result.stderr
        assert f"tasks/c.md: {cf.CHANGED}" in result.stderr

    def test_a_committed_range_is_scored(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        _write(repo, PLAN, _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "commit", "-qam", "edit")
        result = _run_gate(repo, "--range", "HEAD~1..HEAD")
        assert result.returncode == 1, result.stderr
        assert f"{PLAN}: {cf.CHANGED}" in result.stderr

    def test_a_contract_outside_markdown_is_not_scored(self, tmp_path):
        repo = _repo(tmp_path, {"notes.txt": _plan(*DELIVERABLES)})
        _write(repo, "notes.txt", _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "add", "notes.txt")
        result = _run_gate(repo)
        assert result.returncode == 0, result.stderr


@pytest.mark.medium
class TestTheHook:
    def test_a_plan_only_commit_is_refused_and_one_outside_the_block_lands(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        for name in ("hooks/pre-commit", "check_encoding.py", "contract_freeze.py"):
            (repo / "scripts" / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(_SCRIPTS / name, repo / "scripts" / name)
        path = f"{Path(sys.executable).parent}{os.pathsep}{os.environ.get('PATH', '')}"
        env = {**os.environ, "PATH": path}
        hooked = ("-c", "core.hooksPath=scripts/hooks", "commit", "-qm", "edit", "--", PLAN)

        _write(repo, PLAN, _plan(*DELIVERABLES, "3. One more thing."))
        refused = _git(repo, *hooked, check=False, env=env)
        assert refused.returncode != 0, "the hook let a frozen contract edit through"
        assert "contract_freeze:" in refused.stderr

        _write(repo, PLAN, _plan(*DELIVERABLES).replace("in progress", "DONE"))
        landed = _git(repo, *hooked, check=False, env=env)
        assert landed.returncode == 0, landed.stderr
~~~

### The gate, blob 6275ad9f12b9fd38a4a424be573a2eeea53dab8a, 5780 bytes

~~~python file=scripts/contract_freeze.py
"""Refuse a commit that edits a frozen ## CONTRACT block in a Markdown file.

A plan opens with a ## CONTRACT block: the deliverables, the checks that decide
done and the anti-goals. Once the block carries a FROZEN line with a real
date, what done means is fixed. A commit that changes the block's words, or
removes the block, is refused unless the same commit adds a new AMENDED line
naming the Dnnn that ruled the change. Edits anywhere else in the file pass.

Scores staged modifications and renames of Markdown paths, or a commit range
with --range base..head. A file deleted, or deleted and re-created, is not
scored, and an AMENDED line's Dnnn is never looked up. Ruling: D564.
"""

from __future__ import annotations

import argparse
import re
import sys

# The git plumbing is check_encoding's; both scripts run from the same hook.
from check_encoding import GitFailed, blob, git_output, parse_range

HEADING = re.compile(r"## CONTRACT\s*")
END = re.compile(r"#{1,2} ")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
# A bullet may lead either marker: plans write their lines as lists, and a
# marker the gate cannot see would freeze nothing and say nothing.
FROZEN = re.compile(r"\s*(?:[-*+]\s+)?\*{0,2}FROZEN:\*{0,2} \d{4}-\d{2}-\d{2}")
AMENDED = re.compile(r"\s*(?:[-*+]\s+)?\*{0,2}AMENDED:\*{0,2} D\d+ +\S")
DIFF = ("--name-status", "-M", "--diff-filter=MR", "-z")

CHANGED = "changes the frozen ## CONTRACT block and adds no AMENDED line"
REMOVED = "removes the frozen ## CONTRACT block"


def contract_block(text: str) -> list[str] | None:
    """The lines of the first ## CONTRACT block outside a code fence, or None.

    The block runs to the next level-one or level-two heading, so a ###
    subsection stays inside it and a # comment in a fenced command ends nothing.
    """
    lines = text.splitlines()
    fence = None
    start = None
    for index, line in enumerate(lines):
        marker = FENCE.match(line)
        if marker:
            char = marker.group(1)[0]
            if fence is None:
                fence = char
            elif fence == char:
                fence = None
        elif fence is not None:
            continue
        elif start is None:
            if HEADING.fullmatch(line):
                start = index
        elif END.match(line):
            return lines[start:index]
    return None if start is None else lines[start:]


def frozen(block: list[str] | None) -> bool:
    return block is not None and any(FROZEN.match(line) for line in block)


def amendments(block: list[str]) -> set[str]:
    return {line.strip() for line in block if AMENDED.match(line)}


def words(block: list[str]) -> list[str]:
    """The block's words, so a rewrap or a line-ending change is not an edit."""
    return " ".join(block).split()


def verdict(head_text: str, new_text: str) -> str | None:
    """Why the new text breaks the head text's freeze, or None when it does not."""
    old = contract_block(head_text)
    if not frozen(old):
        return None
    new = contract_block(new_text)
    if new is None:
        return REMOVED
    if words(new) == words(old) or amendments(new) - amendments(old):
        return None
    return CHANGED


def changed_pairs(raw: bytes) -> list[tuple[str, str]]:
    """(old path, new path) for each row of `git diff --name-status -z`."""
    fields = raw.decode("utf-8", errors="replace").split("\0")
    pairs: list[tuple[str, str]] = []
    index = 0
    while index < len(fields) and fields[index]:
        if fields[index][0] in "RC":
            pairs.append((fields[index + 1], fields[index + 2]))
            index += 3
        else:
            pairs.append((fields[index + 1], fields[index + 1]))
            index += 2
    return pairs


def findings(rev_range: str | None = None) -> list[str]:
    """Every reason to refuse, as printable lines."""
    if rev_range:
        base, head = parse_range(rev_range)
        args = ["diff", *DIFF, base, head]
    else:
        base, head = "HEAD", ""
        args = ["diff", "--cached", *DIFF]

    out: list[str] = []
    for old_path, new_path in changed_pairs(git_output(args)):
        # The freeze lives in the old blob, and a rename's old path is the only
        # one the base revision holds.
        if not old_path.lower().endswith(".md"):
            continue
        before = blob(base, old_path)
        if before is None:
            continue
        after = blob(head, new_path) or b""
        reason = verdict(
            before.decode("utf-8", errors="replace"), after.decode("utf-8", errors="replace")
        )
        if reason:
            out.append(f"{new_path}: {reason}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Refuse an edit to a frozen plan contract.")
    parser.add_argument("--range", dest="rev_range", help="score a commit range, base..head")
    args = parser.parse_args()

    try:
        problems = findings(args.rev_range)
    except (ValueError, GitFailed) as exc:
        parser.error(str(exc))
    if not problems:
        return 0
    print("contract_freeze: refusing the commit.", file=sys.stderr)
    for line in problems:
        print(f"contract_freeze: {line}", file=sys.stderr)
    print(file=sys.stderr)
    print("contract_freeze: what done means was fixed when the block froze. Put", file=sys.stderr)
    print("contract_freeze: new material outside the block, or rule the change", file=sys.stderr)
    print("contract_freeze: and add `**AMENDED:** Dnnn <reason>` inside it, with", file=sys.stderr)
    print("contract_freeze: the Dnnn row in docs/work-inventory.md. See D564.", file=sys.stderr)
    print("contract_freeze: --no-verify is not the answer.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
~~~

### The hook, blob 1d868a5e4dec4c201d713c244c444fe157b91f19, 4522 bytes

~~~sh file=scripts/hooks/pre-commit
#!/bin/sh
# Refuse a commit that introduces encoding damage, edits a frozen plan
# contract, whose staged Python fails ruff, or that adds more commentary or
# test rot than the budgets allow. Five gates, in that order, and the order is
# load-bearing: see below.
#
# Why this exists: AGENTS.md has always required `ruff check src scripts tests`
# before a commit, and on 2026-08-05 two committed test files were found with
# unsorted imports (I001) anyway. The rule was not missing, it was unenforced.
# An agent adding one import line in the wrong place is the exact failure mode,
# so the check moved from a habit to a gate.
#
# Install (once per clone, the hook directory is tracked so nothing is copied):
#
#     git config core.hooksPath scripts/hooks
#
# Scope: STAGED Python paths only, never the whole tree. Two sessions share this
# working tree, so a whole-tree check would fail on the other session's
# in-progress edits and block commits that are themselves clean.
#
# Known imprecision, accepted: ruff reads the WORKING TREE content of those
# paths, not the staged content. Checking the staged bytes needs a stash or a
# temp checkout, and stashing would take the other session's work with it.
# A partially staged file can therefore be judged on lines that are not in the
# commit. Rare, and it errs toward reporting more rather than less.
#
# This hook checks and refuses; it does not `--fix`. Auto-fixing after staging
# either drops the fix from the commit or re-stages files behind the other
# session's back.

set -e

# ENCODING GATE. Runs FIRST, and over every staged path rather than Python
# alone, which is why it sits above the Python-only early exit below. That exit
# returns 0 as soon as no .py file is staged, so an encoding check placed after
# it would be skipped entirely by a commit touching markdown, YAML or
# PowerShell. Both recorded incidents happened to hit .py files; nothing about
# the failure is specific to Python.
#
# Why it exists: twice a tracked file has been read as cp1252 and written back
# as UTF-8, turning every non-ASCII character into a multi-character run.
# 63370a2 did it to mech_dimensions.py; 1ab935cc did it to monitoring/
# service.py, taking 25 em dashes, 439 box-drawing rules and 3 arrows across 37
# lines, three of which are Telegram alert templates. Every gate in place was
# blind to both, because the damage lands in comments, docstrings and strings
# nothing asserts on: the suite stays green and ruff stays clean.
if [ ! -f scripts/check_encoding.py ]; then
    echo "pre-commit: scripts/check_encoding.py is missing." >&2
    echo "pre-commit: without it the encoding gate silently passes, which is" >&2
    echo "pre-commit: exactly what it exists to stop. Restore it rather than" >&2
    echo "pre-commit: committing past it." >&2
    exit 1
fi

python scripts/check_encoding.py || exit 1

# CONTRACT FREEZE, above the Python-only exit for the same reason as the
# encoding gate: a plan is Markdown, so below that exit it would never run on
# the one kind of commit it exists for. Refuses an edit to a frozen ## CONTRACT
# block in a staged Markdown file (D564).
python scripts/contract_freeze.py || exit 1

# R is in the filter because a rename plus an edit is neither A nor M, so ACM
# skipped ruff entirely on any file moved in the same commit that changed it.
files=$(git diff --cached --name-only --diff-filter=ACMR -z -- '*.py' | tr '\0' '\n')
[ -z "$files" ] && exit 0

if ! python -m ruff --version >/dev/null 2>&1; then
    echo "pre-commit: ruff is not importable by this python." >&2
    echo "pre-commit: install the dev extras (pip install -e \".[dev]\") or the" >&2
    echo "pre-commit: check silently passes, which is what this hook exists to stop." >&2
    exit 1
fi

if ! printf '%s\n' "$files" | xargs -d '\n' python -m ruff check; then
    echo >&2
    echo "pre-commit: staged Python failed ruff. Fix it, do not bypass:" >&2
    echo "pre-commit:   python -m ruff check --fix <the files above>" >&2
    echo "pre-commit: then re-stage. --no-verify is not the answer." >&2
    exit 1
fi

# COMMENT BUDGET, after the two correctness gates because it is about volume.
# It scores the staged blobs itself, over added lines only.
python scripts/comment_budget.py || exit 1

# TEST HYGIENE, last and narrowest: added lines under tests/ only. No timed
# sleep, no assert on private state. Calibrated over the 30 commits to
# 2234ba3a, where it fires on 2 and both are true positives (D497).
python scripts/test_hygiene.py || exit 1
~~~

### The mutant harness, blob 7fdc2bfc902bb85e57eb989933878df2cd9289b5, 3416 bytes

Run by this session in step 4, never by the leg: the whole pass took about 100 s. It reads each
target with CRLF folded to LF before matching, because a fresh worktree checks the gate out CRLF
and M13's pattern spans a line end (Premises rows 32 and 33); the restore writes the original bytes.

~~~python file=cf-mutants.py
"""Apply each contract_freeze mutant, run the test file, report the failures, restore."""

import os
import re
import subprocess
import sys
from pathlib import Path

WT = Path(sys.argv[1])
GATE = WT / "scripts" / "contract_freeze.py"
HOOK = WT / "scripts" / "hooks" / "pre-commit"
TESTS = "tests/scripts/test_contract_freeze.py"
HOOK_LINE = b"python scripts/contract_freeze.py || exit 1\n"
EXIT_LINE = b'[ -z "$files" ] && exit 0\n'

MUTANTS = {
    "M1": [(GATE, rb'END = re.compile(r"#{1,2} ")', rb'END = re.compile(r"#{1,3} ")')],
    "M2": [(GATE, b"marker = FENCE.match(line)", b"marker = None")],
    "M3": [(GATE, b"    if not frozen(old):", b"    if not frozen(contract_block(new_text)):")],
    "M4": [(GATE, b"amendments(new) - amendments(old)", b"amendments(new)")],
    "M5": [(GATE, b"words(new) == words(old)", b"new == old")],
    "M6": [(GATE, b'"--diff-filter=MR"', b'"--diff-filter=M"')],
    "M7": [(GATE, b"before = blob(base, old_path)", b"before = blob(base, new_path)")],
    "M8": [(GATE, b'base, head = "HEAD", ""', b'base, head = "HEAD", "HEAD"')],
    "M9": [(HOOK, HOOK_LINE, b""), (HOOK, EXIT_LINE, EXIT_LINE + HOOK_LINE)],
    "M10": [(GATE, rb' \d{4}-\d{2}-\d{2}")', rb' \S+")')],
    "M11": [(GATE, b"        return REMOVED", b"        return None")],
    "M12": [(GATE, b"after = blob(head, new_path)", b"after = blob(base, new_path)")],
    "M13": [(GATE, b'        if not old_path.lower().endswith(".md"):\n            continue\n', b"")],
    "M14": [(GATE, rb'AMENDED:\*{0,2} D\d+ +\S")', rb'AMENDED:\*{0,2}")')],
    "M15": [(GATE, rb'r"\s*(?:[-*+]\s+)?\*{0,2}FROZEN', rb'r"\s*\*{0,2}FROZEN')],
    "M16": [(GATE, rb'r"\s*(?:[-*+]\s+)?\*{0,2}AMENDED', rb'r"\s*\*{0,2}AMENDED')],
    "M17": [(GATE, b"            index += 3", b"            index += 2")],
}


def run() -> tuple[int, list[str], str]:
    env = {**os.environ, "PYTHONPATH": "src"}
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", TESTS, "-q", "-rfE", "-p", "no:cacheprovider"],
        cwd=WT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    failed = sorted(
        m.group(2) for m in re.finditer(r"^(FAILED|ERROR) \S+::(\S+)", proc.stdout, re.M)
    )
    tail = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "<no output>"
    return proc.returncode, failed, tail


def main() -> None:
    names = sys.argv[2:] or list(MUTANTS)
    code, failed, tail = run()
    print(f"BASELINE exit={code} {tail} failed={failed}")
    for name in names:
        originals = {path: path.read_bytes() for path, _, _ in MUTANTS[name]}
        try:
            for path, old, new in MUTANTS[name]:
                current = path.read_bytes().replace(b"\r\n", b"\n")
                count = current.count(old)
                if count != 1:
                    raise SystemExit(f"{name}: expected 1 match in {path.name}, found {count}")
                path.write_bytes(current.replace(old, new))
            code, failed, tail = run()
            verdict = "KILLED" if failed else "SURVIVED"
            print(f"{name} {verdict} exit={code} {tail}")
            for test in failed:
                print(f"    {test}")
        finally:
            for path, data in originals.items():
                path.write_bytes(data)
    code, failed, tail = run()
    print(f"RESTORED exit={code} {tail} failed={failed}")


if __name__ == "__main__":
    main()
~~~

### What each mutant breaks, and the test that kills it

Measured in the rehearsal worktree at `8ffe12fa`: 17 KILLED, none SURVIVED, and RESTORED at
`28 passed`.

| Mutant | What it breaks | Killed by |
|---|---|---|
| M1 | `END` matches a level-three heading, so a `###` subsection ends the block | `test_a_level_three_heading_stays_inside_the_block` |
| M2 | Fence tracking is off | `test_a_comment_in_a_fenced_command_does_not_end_the_block`, `test_a_contract_heading_inside_a_fence_is_not_a_block` |
| M3 | The freeze is read from the new text, not from HEAD | `test_deleting_the_frozen_line_is_a_change`, `test_freezing_an_unfrozen_block_passes`, `test_removing_a_frozen_block_is_refused` |
| M4 | Any AMENDED line licenses the change, including one already in HEAD | `test_an_amended_line_already_in_head_licenses_nothing_further` |
| M5 | Lines are compared exactly rather than by words | `test_layout_is_not_an_edit[blank-lines]`, `[rewrap]`, `[spaces]`. The `[crlf]` case survives by design, because `splitlines` already drops the CR |
| M6 | Renames are dropped from the diff filter | `test_a_renamed_plan_is_scored_against_its_old_path` |
| M7 | The old blob is read by the new path | `test_a_renamed_plan_is_scored_against_its_old_path` |
| M8 | The staged side is read from HEAD | `test_a_plan_only_commit_is_refused_and_one_outside_the_block_lands`, `test_a_renamed_plan_is_scored_against_its_old_path`, `test_a_staged_edit_to_a_frozen_block_is_refused`, `test_the_row_after_a_rename_is_still_scored` |
| M9 | The hook calls the gate below the Python-only exit | `test_a_plan_only_commit_is_refused_and_one_outside_the_block_lands` |
| M10 | The date placeholder freezes | `test_the_date_placeholder_does_not_freeze` |
| M11 | Removing a frozen block passes | `test_removing_a_frozen_block_is_refused` |
| M12 | The new blob is read from the base | `test_a_committed_range_is_scored`, `test_a_plan_only_commit_is_refused_and_one_outside_the_block_lands`, `test_a_renamed_plan_is_scored_against_its_old_path`, `test_a_staged_edit_to_a_frozen_block_is_refused`, `test_the_row_after_a_rename_is_still_scored` |
| M13 | A path outside Markdown is scored | `test_a_contract_outside_markdown_is_not_scored` |
| M14 | An AMENDED line without a Dnnn licenses the change | `test_an_amended_line_without_a_ruling_number_licenses_nothing` |
| M15 | A bulleted FROZEN line goes unseen | `test_a_dated_frozen_line_freezes[bullet]` |
| M16 | A bulleted AMENDED line goes unseen | `test_a_new_amended_line_licenses_the_change[bullet]` |
| M17 | The row after a rename is misparsed | `test_the_row_after_a_rename_is_still_scored` |

## Diagnosis (2026-09-12)

The operator's report, 2026-09-12: *"the changes from the last review took an entire
week to implement. There is something inefficient about how we implement changes in
this project. The work seems continual and doesn't end, like with every completed task
there are new tasks that extend the sprint."*

### Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| 1,476 commits landed in the 14 days to 2026-09-12, with zero idle days except 09-03 | measured | `git log --since=2026-08-29 --format='%cI'` bucketed by day | 2026-09-12 |
| 63% of those commits are `tasks` (624) or `docs` (305); 13% are `fix` (121) or `feat` (77) | measured | same range, subject prefix grouped | 2026-09-12 |
| `tasks/` was touched 949 times against `src/` 172, a 5.5:1 ratio | measured | `git log --name-only` grouped by top-level directory | 2026-09-12 |
| 215 new task/doc files were created in the window against 7 new `src` files, 31:1 | measured | `git log --diff-filter=A --name-only` | 2026-09-12 |
| The four mandated ledgers alone are 322 commits, 22% of everything | measured | per-file commit counts: work-inventory 142, operator-rulings 77, lessons 61, market-dynamics 42 | 2026-09-12 |
| A task file that closes has a median of 3 commits and 242 lines; one that has not closed has 6 and 338 | measured | STATUS parsed from the head of every `tasks/*.md`, n=34 closed, n=81 open | 2026-09-12 |
| The tail is a different regime, not a longer version of the same one: 8,608 lines / 180 commits, 7,885 / 147, 7,021 / 62 | measured | same census, sorted by line count | 2026-09-12 |
| Four of eight active plans carry zero completion criteria, `o4-reemission-split-plan.md` (7,021 lines) among them | measured | grep for `completion criteri\|definition of done\|DONE WHEN\|acceptance criteri\|CLOSES WHEN` | 2026-09-12 |
| 106 not-closed task files have been untouched for 7+ days, the oldest since 2026-07-10; only 41 are active | measured | last commit date per file against a 7-day cut | 2026-09-12 |
| One plan went six review rounds: `o4-rev3` through `o4-rev6` exist as separate brief files | observed | `tasks/o4-rev{3,4,5,6}-review-brief.md` on disk | 2026-09-12 |
| `AGENTS.md` already requires a committed completion checklist, and nothing enforces it | mechanism | "Finish it, don't hand it back": *"State the completion criteria and the verification command before starting... a narrative close always grows a tail"* | 2026-09-12 |
| `scripts/hooks/pre-commit` exists, is tracked, is staged-scoped and already refuses commits | measured | 4,172 bytes, runs the encoding gate then ruff over staged Python | 2026-09-12 |

### The hypothesis that was refuted

**Work is blocked and serialised, so the week is spent waiting.** This was the leading
candidate, because `src/` carries an orphaned hold and several items are stalled behind
it. It is wrong. There are no idle days in the window and 1,476 commits landed, so the
week is spent working. Recorded here so nobody re-opens it: throughput is not the
problem and adding capacity will not help.

### Root cause

**A plan file here is four documents wearing one hat, and three of the four are
append-only by rule.** It is at once the spec, the progress log (`AGENTS.md` STATUS
block ruling), the review-findings register (the gate-report ruling), and the correction
record (the lessons and rulings durability rules).

So the container that holds the spec can never close, and the spec has no visible
boundary inside it. There is no line in any of these files that says *these N
deliverables and no more*. Every finding, correction and cross-reference lands in the
same document and reads as in scope. That is what the operator is describing as *no,
one more thing*, and it is structural rather than a lapse of discipline.

The size census is the proof. A task that ends is three commits. A task whose spec never
froze reaches 180. Those are not the same distribution stretched.

**Why this stayed invisible: every individual rule is correct and each one closed a real,
measured failure.** The gate-report rule exists because two reviews were lost to a
compaction. The STATUS rule exists because resumes were re-deriving committed work. The
premises table exists because four earlier rules failed to stop unevidenced claims. None
of them is wrong. The cost only appears in aggregate, and no single commit is where it
shows up.

### The fix, as options

The recommendation is **option 1**, with option 3 as a number rather than a system.
Options 2 and 4 are consequences, not separate programs.

**Option 1, freeze the contract.** Every plan opens with a `## CONTRACT` block written
before implementation starts: the numbered deliverables, the one verification command,
and the anti-goals. Once that plan's first implementation commit lands, those lines are
immutable, enforced by a gate in `scripts/hooks/pre-commit` shaped like the existing
ones. Everything learned afterwards goes below the block or into a new file and cannot
change what done means. Breaking a freeze stays possible, but only as an explicit
operator ruling with a `Dnnn`, so it is visible and rare instead of silent and constant.
This is the option that answers the operator's actual request, because it makes the close
a binary check rather than a judgement.

**Option 2, findings cannot extend the plan they reviewed.** A finding becomes either a
fix inside the existing contract or a row in one backlog file with a trigger. Never a new
section, never an automatically spawned plan. Largely falls out of option 1, since a
frozen contract leaves a finding nowhere else to go.

**Option 3, cap review rounds at two.** Round three onward, non-blocking findings go to
the backlog by default. Blockers still block. The evidence is the six-round `o4` series
and the operator's own week.

**Option 4, declare the graveyard.** One sweep over the 106 stale files: each becomes
CLOSED, SUPERSEDED, or one backlog row. A one-time cost that retires 106 latent
resurfacing items. Not started, because 106 files is exactly the kind of sprawl that
should not begin unasked.

### The risk in this proposal, stated plainly

A new process rule to cure process overhead is itself process overhead, and that is the
way this fix fails. The test it has to pass: it must net remove commits, not add a
ceremony on top of the existing ones. Option 1 adds one block per plan and one gate
script, and removes the open-ended append. If a later measurement shows the record share
above 63% rather than below it, the fix did not work and should be withdrawn rather than
extended.
