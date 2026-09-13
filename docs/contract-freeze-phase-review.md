# Contract freeze (D564) phase review, round 1

```
STATUS: in progress
LAST UPDATED: mutant pass (11 review mutants), 24 live git probes and in-memory seam checks written up; Vale probes not yet run
TOOLS: Bash DEAD (side-effect file cfr1-probe-bash-q7z4k9.txt absent on Read; `git rev-parse HEAD` returned empty). PowerShell WORKS (file cfr1-probe-ps-m3x8w2.txt read back with its token; `git log --oneline -1` printed 1f569b2f). All commands in this review run through PowerShell. Review worktree: <sp>\cfr1-wt, detached at 1f569b2f.
CHECKED: blob ids and modes; hook diff against its anti-goal; step 6 texts at HEAD against 96e2e595; plain/-a/--only/--amend/partial-stage/CRLF/space+non-ASCII path/subdirectory/merge commits through the real hook; delete and re-create; FROZEN date and heading edits; 11 seam mutants
CONFIRMED: F1 (major, tests), F2 (minor, tests), F3 (minor, gate), F4 (minor, gate), F5 (minor, prose)
OUTSTANDING: Vale probes (Vale.Terms on lowercase "contract", wrongly capitalized heading, backticked heading); size and resilience notes; ruff and the test file in the main tree; verdict and cull
```

Subject: `scripts/contract_freeze.py`, `scripts/hooks/pre-commit`, `tests/scripts/test_contract_freeze.py`, the `AGENTS.md` rule, the Vale vocabulary entry and style guide note, and the three planner agent definitions, reviewed against `tasks/work-convergence-2026-09-12.md` at `1f569b2f`.

## Findings

### F1 [major] tests/scripts/test_contract_freeze.py:47-152@1f569b2f: no arm changes the block's words without changing their count or their set. Inside the contract (deliverable 2, fixable under step 7).

- **Problem.** The gate's central claim is "a commit that changes the block's words is refused". Every refusing arm in the file changes the word COUNT (an added deliverable, a deleted FROZEN line, a removed block). So two mutants of the comparison at `scripts/contract_freeze.py:84` survive all 28 tests:
  - R1 `words(new) == words(old)` to `len(words(new)) == len(words(old))`: SURVIVED, `28 passed in 3.51s`.
  - R2 the same to `set(words(new)) == set(words(old))`: SURVIVED, `28 passed in 3.59s`.
- **Why it matters.** Both mutants let through exactly the edits a freeze exists for. Measured in memory against the gate at `1f569b2f` (`<sp>\cfr1-seam.py`): the original returns `changes…` and R1 returns `None` for "1. The gate passes." reworded to "1. The gate fails.", and for `**FROZEN:** 2026-09-13` moved to `2026-09-14`; R2 returns `None` for "3. No retrofit." becoming "3. retrofit." (an inverted anti-goal, since "No" survives elsewhere in the block), and both return `None` for two deliverable lines swapped. The code is correct today, so this is a sensitivity gap, not a shipped defect: nothing would notice a regression to either comparison.
- **Fix.** Add refusing arms to `TestTheComparisonIsByWords` (or a sibling class) with independent literal inputs: a same-length substitution (`"2. Its tests."` to `"2. Its docs."`), a FROZEN date moved by one day, a dropped repeated word, and the two deliverable lines swapped, each asserting `cf.verdict(head, new) == cf.CHANGED`. Then apply R1 and R2 and confirm each is killed by those arms. New blob id in the plan, same checks as deliverable 2.

### F2 [minor] tests/scripts/test_contract_freeze.py:96-118@1f569b2f: the fence and heading rules the DECIDED list names are pinned only for backtick fences and level-two headings. Inside the contract (deliverable 2).

- **Problem.** Four more mutants survive all 28 tests:
  - R3 drop `~{3,}` from `FENCE` (`contract_freeze.py:25`): SURVIVED. Seam effect, in memory: a `~~~` fence holding `# from the repo root` inside a frozen block, then an edit below it, goes from `changes…` to `None`.
  - R4 `elif fence == char:` to `else:` (`:51`), so any fence character closes any fence: SURVIVED. Seam effect: a `~~~markdown` fence holding a ```` ``` ```` fence holding a `# ` line, which is this plan's own embedding style, goes from `changes…` to `None`.
  - R5 `END` from `#{1,2} ` to `#{2} ` (`:24`), so a level-one heading no longer ends the block: SURVIVED. Seam effect: an edit under a `# Appendix` that follows the block goes from `None` to `changes…`, an over-refusal.
  - R6 `HEADING.fullmatch` to `HEADING.match` (`:56`): SURVIVED. Seam effect: `## CONTRACT notes` becomes a frozen block.
- **Why it matters.** DECIDED says the block "ends at the next level-one or level-two heading outside a fence", and this repo embeds files in `~~~` fences holding backtick fences. The tilde half and the level-one half of that sentence have no arm.
- **Fix.** Parametrize `test_a_comment_in_a_fenced_command_does_not_end_the_block` over a backtick fence, a tilde fence, and a tilde fence holding a backtick fence; add an arm where `# Appendix` follows the block and an edit under it returns `None`; add an arm where `## CONTRACT notes` is not a block. Kill R3 to R6 with them.

### F3 [minor] scripts/contract_freeze.py:67-68,84@1f569b2f: editing an existing AMENDED line licenses any change to the block. Inside the contract (deliverable 1, DECIDED semantics).

- **Problem.** `amendments()` is a set of whole stripped lines, and the hatch is `amendments(new) - amendments(old)`. An existing `**AMENDED:** D570 the operator ruled it in` edited by one character, or merely un-bolded, is a line not in HEAD's set, so it licenses the commit.
- **Evidence.** Live, through the real hook in a throwaway repo with `core.autocrlf=true`: P7a (existing AMENDED line gains a full stop, plus a new deliverable) `exit=0 LANDED`; P7b (existing AMENDED line loses its bold markers, plus a new deliverable) `exit=0 LANDED`. Mutant R11 (require `amendments(old) <= amendments(new)` as well) passes all 28 tests, so nothing pins this either way.
- **Why it is wrong.** DECIDED line 35 says the hatch is a NEW `**AMENDED:** Dnnn <reason>` line, and `AGENTS.md` says "The gate checks that the line is new". An edited old line is not a new line, and a typo fix to a previous amendment is precisely the edit that arrives bundled with other changes.
- **Fix.** At `:84`, license only when every HEAD AMENDED line survives verbatim and at least one line is added: `amendments(old) <= amendments(new) and amendments(new) - amendments(old)`. This makes AMENDED lines append-only, which is a coding call within the ruled semantics. Pin it with the P7a shape as a refusing arm, and kill R-original with it.

### F4 [minor] scripts/contract_freeze.py:45-54@1f569b2f: a fence opened with four backticks is closed by an inner three-backtick line, so the block is cut short and edits below the cut pass. Inside the contract (deliverable 1).

- **Problem.** The closing rule is "same character", not "same character and at least as long, with no info string" (CommonMark). Inside a ```` ````text ```` fence, the inner ```` ```sh ```` line closes the gate's fence, the following `# ` comment line ends the block, and every deliverable below it is outside the gate's sight.
- **Evidence.** Live P8a: frozen block holding ```` ````markdown ```` / ```` ```sh ```` / `# from the repo root` / ```` ``` ```` / ```` ```` ````, then a new deliverable below: `exit=0 LANDED`. Control P8b, the same with `~~~` as the outer fence: `exit=1 REFUSED`. In memory the original gate returns `None` for the first shape.
- **Why it is realistic here.** Four-backtick fences holding three-backtick fences are an authoring pattern in this repo: `tasks/d548-fable-leg-brief-2026-09-10.md:37-115` opens ```` ````text ```` and holds ```` ``` ```` at `:57` and `:72`; 14 such openers sit in 5 tracked Markdown files. It only bites when the nested fence is above or inside the block, which is why this is minor.
- **Fix.** Track the opening fence's character and length; close only on a line of the same character, at least that length, carrying nothing but trailing whitespace (`FENCE_CLOSE = re.compile(r" {0,3}(`{3,}|~{3,})\s*$")`, compared by `len`). Pin it with the P8a shape as a refusing arm.

### F5 [minor] .claude/agents/opus-planner.md, .claude/agents/fable-planner.md (Output shape item 1) and AGENTS.md (the D564 bullet)@1f569b2f: the doctrine says the hook "refuses anything else", and the code, by ruling, does not. Inside the contract (deliverables 3 and 4; a prose fix, which comes back to the operator).

- **Problem.** Both planner texts end "the block changes only through a new `**AMENDED:** Dnnn <reason>` line in the same commit, and `scripts/hooks/pre-commit` refuses anything else". `AGENTS.md` says the gate "refuses a commit that changes the block's words or removes it".
- **Evidence.** Live, through the real hook: P14a `git rm` of the plan `LANDED`, then P14b re-creating it with an edited block `LANDED`; P15 deleting the file and `commit -a` `LANDED`; P6a a `git merge` that auto-commits a side branch's block edit `LANDED` (there is no `pre-merge-commit` hook in `scripts/hooks`, which holds only `commit-msg`, `commit_msg_check.py` and `pre-commit`); plus F3 and F4. The first three are the ruled anti-goal "no scoring of a deleted or re-created file", so the code is right and the sentence overstates it.
- **Why it matters.** A reader who takes "refuses anything else" literally believes deletion and re-creation are also blocked, which is the one route the ruling deliberately leaves open; a doctrine sentence should not be falsifiable by the gate it describes.
- **Fix (wording is the operator's).** Qualify rather than widen: for example "…and `scripts/hooks/pre-commit` refuses any other edit to it; a deleted or re-created plan file is not scored (D564)". The same qualifier fits the `AGENTS.md` sentence after "or removes it".

## Checked and clean

- **Blob ids and modes.** `git ls-tree 1f569b2f` prints `100644 6275ad9f` for the gate, `100755 1d868a5e` for the hook and `100644 3da8baf3` for the test file, which are the ids and modes deliverables 1 and 2 name.
- **Commit shapes.** `30340d22` touches only the test file (274 insertions); `46a975ec` touches only the gate and the hook (165 insertions, 3 deletions). Red landed alone and first.
- **Hook anti-goal.** `git diff 46a975ec~1 46a975ec -- scripts/hooks/pre-commit` changes the header sentence (four gates to five, naming the freeze), adds one four-line comment and the single line `python scripts/contract_freeze.py || exit 1`. Nothing else moved. The call sits above the Python-only `exit 0`, and the only earlier exits are `exit 1` paths, so no earlier path skips it. A missing gate file makes `python` exit 2, which `|| exit 1` turns into a refusal, so it fails closed.
- **Step 6 texts.** Plan step 6 item 7's checker, widened to include the `style=` block, run in the review worktree against `$dating = 96e2e595`: `docs/style-guide.md True`, `AGENTS.md True`, `.claude/agents/opus-planner.md True`, `.claude/agents/fable-planner.md True`, `.claude/agents/fable-plan-reviewer.md True`.
- **Live git probes, all through the real hook** (`<sp>\cfr1-probes.py`: throwaway repos with the gate, `check_encoding.py`, the hook and `.gitattributes` taken from `1f569b2f` blobs, `core.autocrlf=true`, `core.hooksPath=scripts/hooks`; every repo removed, `CLEANED []`). Each line is the probe's printed verdict.
  - P1 plain `git add` then `git commit` of a block edit: `exit=1 REFUSED` with `contract_freeze: tasks/plan.md: changes the frozen ## CONTRACT block and adds no AMENDED line`.
  - P2 `git commit -a`: `exit=1 REFUSED`. P3 `git commit --only`: `exit=1 REFUSED`. P17 `--only` from the `tasks/` subdirectory with a relative path: `exit=1 REFUSED`.
  - P4a whole file rewritten with CRLF plus a STATUS edit: `exit=0 LANDED`. P4b CRLF plus a block edit: `exit=1 REFUSED`.
  - P5a and P5b, path `tasks/my plan été.md`, `-a` and `--only`: both `exit=1 REFUSED`, and the message names the path intact.
  - P6b `merge --no-commit --no-ff` then `git commit`: `exit=1 REFUSED`.
  - P10 `--amend` of a clean commit with a block edit: `exit=1 REFUSED`.
  - P11a block edit staged, working copy reverted: `exit=1 REFUSED`. P11b STATUS edit staged, block edit left unstaged: `exit=0 LANDED`. So the gate scores the index, not the working tree, which is the right half for a partial stage.
  - P12 FROZEN date moved: `exit=1 REFUSED`. P13b FROZEN date back to the placeholder: `exit=1 REFUSED`. P13 heading renamed to `## Contract`: `exit=1 REFUSED` with `removes the frozen ## CONTRACT block`.
  - P16 an edit under a `# Appendix` heading that follows the block: `exit=0 LANDED`.
- **Mutants killed at the seam.** R9 (the hook's gate line `|| exit 1` to `|| true`): KILLED by `test_a_plan_only_commit_is_refused_and_one_outside_the_block_lands`. R10 (`return REMOVED` to `return CHANGED`): KILLED by `test_removing_a_frozen_block_is_refused`. R12 (exit 2 instead of 1): KILLED by four repository tests. `RESTORED exit=0 28 passed in 3.36s`, and `git status --porcelain --branch` in the worktree printed only `## HEAD (no branch)` before the probes.
