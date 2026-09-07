# Prompt audit, 2026-09-07, second pass

```
STATUS: complete; R1 to R8 and R10 to R12 APPLIED, R9 closed by R4 with no edit of its own
LAST UPDATED: the four Low findings applied; R10 raised to a stale claim on measurement
SCOPE: .claude/agents/*.md (12) + ~/.claude/skills/{design-sync,diagnose,pin-the-defect,trace-to-request}/SKILL.md
REVISION: audited at 91d59dea; skills are untracked, read as on disk (mtimes 08-07 to 09-06)
APPLIED: 7 agent files under .claude/agents/ plus ~/.claude/skills/diagnose/SKILL.md
VERIFIED: yaml.safe_load 12 of 12 OK; vale_changed 0 on changed lines across 7 files;
  residue scan for the seven retired phrases returns nothing; git check-ignore exits 1 on
  docs/trader-manual/reviews/zzz-doctrine-review.md, so R1's new sentence is true
```

Redo of `docs/prompt-audit-2026-09-07.md` on Fable 5.1, token-efficient: 16 files read whole, no
subagents, established facts from the first pass reused rather than re-measured (F1 to F5 applied in
`91d59dea`; F4(a) kept by `tasks/operator-rulings.md:952-959`; YAML 12 of 12 parse).

## Assumptions

| # | assumption | basis |
|---|---|---|
| A1 | The prompt surface is Claude's own: project agent definitions and user-scope skills. The product `skills/` tree prompts DeepSeek, Qwen, Grok and Gemini and is a live bind mount; excluded. | operator, this session |
| A2 | Target model is each agent's own `model:` line (Opus 5, Fable 5.1, Sonnet 5, Haiku 4.5), with Claude Code as the harness. | frontmatter |
| A3 | `~/.claude/skills/graphify/SKILL.md` (885 lines) is the vendored skill of an installed tool and is overwritten on its update; listed, not audited. | header: `trigger: /graphify`, mtime 2026-08-11 |
| A4 | Every file was authored 2026-08-05 to 2026-09-07 for the models it names, so the cruft class here is history accretion and time-sensitive state, not model-version drift. | `git log --diff-filter=A` on `.claude/agents/`; skill mtimes |
| A5 | `AGENTS.md`, `CLAUDE.md` and `tasks/operator-rulings.md` are operator-authored context, not the surface under audit; they are cited as evidence only. | scope |

## Findings

Ordered by confidence. Groups: 1a pressure, 1b API-replaced scaffolds, 1c over-specification,
1d fossils, 2 brittle skill content, 3 tool descriptions, 4 request config.

| id | location | evidence (quoted) | pattern | why obsolete for the target | conf | action |
|---|---|---|---|---|---|---|
| R1 | `.claude/agents/manual-doctrine-reviewer.md:52-53` | `Note that docs/ is gitignored on this project, so say in your report that a matching !docs/... exception is needed for the file to be tracked` | 2, volatile specific that is false | `git check-ignore -v docs/trader-manual/reviews/zzz-doctrine-review.md` returns nothing: `.gitignore:106` is `!docs/trader-manual/`, added `73e1a0c5` on 2026-08-05, nine days before the sentence was written (`d06468ad`, 2026-08-14). False on arrival. Every doctrine review reports a `.gitignore` action nobody needs to take. | High | rewrite |
| R2 | `opus-reviewer.md:24`, `opus-phase-reviewer.md:58`, `manual-doctrine-reviewer.md:31` | `a separate tool on this host and the missing half until 2026-08-31` | 1d, migration-relative phrasing | Tells the model about a past absence of a tool it now has. Nothing in the clause is actionable; the instruction is "fall back to PowerShell", which the sentence already carries. | High | remove clause |
| R3 | `~/.claude/skills/diagnose/SKILL.md:89-92` | `Some probes cannot run: production database reads, deploy scripts, and scheduled-task registration are refused by the permission layer.` | 2, volatile specific refuted in the record | `AGENTS.md:412` "Blocked probes, RE-MEASURED 2026-08-13, and this list was two-thirds wrong": `docker compose exec psql` is NOT blocked (`:415`), `scripts/deploy.ps1` is NOT blocked (`:448`), `schtasks /Query` is not blocked. The skill is global and steers every project toward handing over probes it can run. The durable rule is the one `AGENTS.md` carries: a refusal is unstable, so re-test before repeating "blocked". | High | rewrite |
| R4 | `opus-reviewer.md:20`, `opus-phase-reviewer.md:54`, `manual-doctrine-reviewer.md:31`, `manual-harvester.md:38`, `manual-voice-sweep.md:149-151` | `four review legs, two on 2026-08-28 and two on 2026-08-31` (and the `four agent legs across` variant) | 2, dated measurement in a standing instruction | `AGENTS.md:544` records the fault recurring on 2026-09-07 and rules that "both dated sentences above are records rather than facts and neither may be quoted at anyone". The procedure stays (demonstrated, current failure); the dates are what go. `fable-code-reviewer.md:15` already carries the undated form to converge on. | Medium | rewrite |
| R5 | `opus-reviewer.md:93-94` | `This file said high until 2026-08-14 and the book persistence gate 2 ran a tier below the routing because of it.` | 1d, file archaeology ("this file said") | Same shape as F4(b)/(c), applied in the first pass. The rule ("xhigh, never high") and the mechanism (companion ceiling) stay; the consequence is worth one clause without the file history. | Medium | rewrite |
| R6 | `manual-voice-sweep.md:36-37` | `it replaces an earlier version of this file that told you to keep both in bold` | 1d, file archaeology | The ruling date and the five-sweep measurement are the why and stay. What the file used to say is not something the sweep can act on. | Medium | rewrite |
| R7 | `manual-opener.md:34-37` | `This instruction exists because an earlier version of this file caused a defect, twice over. It said the structure was "usually a numbered list of layers"` | 1d, file archaeology | The evidence (nineteen identical openings, body duplicated into the opening) is a demonstrated failure of this role and stays. The framing as this file's edit history goes. | Medium | rewrite |
| R8 | `manual-doctrine-reviewer.md:27` | `Specialists are currently dark and signals run mechanical-only` | 2, time-sensitive system state | The same sentence tells the reviewer to "verify against the code that the feature exists, is switched on" and then supplies the answer. A prompt read at every dispatch cannot carry "currently". Rewrite as the check, so it is right whatever the state is. | Medium | rewrite |
| R9 | eight agents, the probe block | `Probe your own toolset in your first minute` in 8 of 12 files, three wordings | 1d, patch accretion across files | Drift is already visible (dated in five, undated in three). Six of the eight carry no `Skill` tool, so a shared skill cannot replace the copies. **Closed by R4 rather than by an edit of its own; see "Applied".** | Low | no change |
| R10 | `manual-doctrine-reviewer.md:25` | `(the ATR stop placeholder being the live example)` | 2, time-sensitive specific | **Raised to a stale claim when it was checked at apply time.** The ATR stop is built and calibrated, not a placeholder: `signals/geometry.py:41` sets `ATR_STOP_MULTIPLE = 1.5` and `:46` sets `ATR_STOP_FLOOR_MULTIPLE = 0.5` between a measured 0.42 stopped-out median and a 0.75 winner median under D324, with a nine-reason absence taxonomy at `:56` under D520. The reviewer was being pointed at a settled mechanism as its live example of an unverified one. | Low, raised to High on measurement | rewrite |
| R11 | `~/.claude/skills/pin-the-defect/SKILL.md:9` | `The two tests that most recently failed to catch a real bug` | 2, time-relative anchor | "Most recently" ages; the two examples still teach the pattern. | Low | flag |
| R12 | `manual-opener.md:148` | `it has been produced at this effort level four times` | 2, running tally | The count goes stale; "repeatedly" carries the same weight. | Low | flag |

Counts: group 1a 0, 1b 0, 1c 0, 1d 5 (R2, R5, R6, R7, R9), group 2 7 (R1, R3, R4, R8, R10, R11,
R12), group 3 0, group 4 0. High 3, Medium 5, Low 4.

**The three that matter.** R1 is a false instruction: every doctrine review since 2026-08-14 has
been told to request a `.gitignore` exception for a directory that was already un-ignored. R3 is the
only finding in a global skill, and it repeats the exact list `AGENTS.md` measured as two-thirds
wrong, so it sends the diagnosis to the operator with a probe the agent could have run. R4 and R2
together are the dead-shell block: the procedure is right and stays, and the dates and the
"missing half until" clause are what `AGENTS.md:544` now says not to quote.

## Checked and kept

| location | what was checked | why it stays |
|---|---|---|
| `opus-reviewer.md:38-55` | the ruling box and the LAPSED `<details>` block | `tasks/operator-rulings.md:949` names this file as the ruling's destination and `:952-959` rules the block stays marked LAPSED with its revival condition. F4(a) reversal stands. |
| `opus-reviewer.md:131-132`, `opus-phase-reviewer.md:32` | "That path is un-ignored in this repo" | true: `.gitignore:164` `!docs/*-review.md`, `:165` `!docs/*-gate-*.md`; `git check-ignore -v` names both globs |
| `opus-reviewer.md:3, 90, 98` | Codex `gpt-5.6-sol` pin | `tasks/operator-rulings.md:4379-4381` rules this file keeps it; `:4465` names `gpt-6-astra` as the current Codex model. The roster is the operator's call, so this is a question for them, not an edit. |
| `manual-triage.md:4` | `claude-haiku-4-5-20251001` | the harness lists that id for Haiku 4.5 and the agent loads under it |
| `manual-triage.md`, `manual-harvester.md` | no `effort:` line | Haiku 4.5 has no effort control; Sonnet 5 on its default is right for mechanical extraction |
| all eight probe blocks | the procedure itself | prohibition against a demonstrated, current failure (`AGENTS.md:544`, recurred 2026-09-07) |
| `design-sync`, `manual-voice-sweep`, `manual-opener` | numbered STEP lists | deterministic, script-gated procedures; fragile ops keep exact scripts |
| `manual-opener.md:118-122` | the single epigraph example | format-pinning example |
| `manual-triage.md:12-29` | the KEEP/REJECT lists | the classifier's task definition, not a bullet wall |
| all 12 agents | `MUST|NEVER|ALWAYS|CRITICAL|IMPORTANT` | 0 matches (grep, count mode) |
| `trace-to-request`, `design-sync` | whole file | nothing found |

## Applied

The operator instructed "apply medium and high fixes" after reading the report, then "apply the low
ones too". R1 to R8 and R10 to R12 are applied. **R9 gets no edit of its own, and that is the
finding's correct close rather than a skipped item.** The drift it names is dated-in-five against
undated-in-three, which is exactly what R4 removed; the eight blocks now agree on every substantive
point (two probes, a side effect rather than an `echo` alone, the `PowerShell` fallback, the 5.1
chaining syntax, and the false-clean rationale). What still differs between them is shape, and the
shape is fitted to each file: a heading in four, a numbered step inside a longer procedure in
`manual-voice-sweep.md`, one compact bullet in `fable-designer.md`. Each also carries a
role-specific consequence that has to differ, since the doctrine reviewer loses hunt 7, the
harvester must stop its SQL half, and the voice sweep is disqualified outright. Consolidating those
into one shared text would be churn, and the skill route is unavailable anyway because six of the
eight carry no `Skill` tool.

**R10 was checked before it was rewritten, and the check changed it.** The finding read it as
time-sensitive and said so honestly: not verified this pass. It is worse than that. The parenthetical
calls the ATR stop a placeholder and offers it to the reviewer as the live example of unverified
system behaviour, and the ATR stop is neither: `signals/geometry.py:41` and `:46` carry a stop
multiple and a floor, the floor calibrated between a measured 0.42 ATR median for stopped-out signals
and 0.75 for T3 winners under D324, with a nine-reason taxonomy for why an ATR read produced no
number under D520. So a doctrine reviewer was being sent to a settled mechanism as its example of an
unsettled one. The rewrite drops the example and keeps the rule, and adds the instruction that would
have caught this: read what the code computes before accepting that anything is still a placeholder.

Two departures from the diff as proposed, both recorded here rather than made silently:

- **R4 reached a sixth file.** The diff named `fable-code-reviewer.md:15` as the undated form to
  converge on, and it read `Four review legs ran with a dead Bash tool`. That count is itself a
  running tally which the 2026-09-07 recurrence makes wrong, so leaving it would have finished R4
  with five files saying "more than once" and one saying "four". It now reads the same as the other
  five. One line, no other change to that file.
- **A line number in R1's evidence moved.** The exception is at `.gitignore:106`, not `:105`; adding
  `!docs/prompt-audit-2026-09-07-redo.md` at line 99 for this report shifted it by one. The claim is
  unchanged and was re-confirmed after the edit: `git check-ignore -v
  docs/trader-manual/reviews/zzz-doctrine-review.md` exits 1 and names no rule.

## The hunks

High and Medium only, one finding per hunk, against `91d59dea` for the agents.

**R1** `.claude/agents/manual-doctrine-reviewer.md:51-53`

```diff
-Write to `docs/trader-manual/reviews/<chapter>-doctrine-review.md`. Create the directory if it is not
-there. Note that `docs/` is gitignored on this project, so say in your report that a matching
-`!docs/...` exception is needed for the file to be tracked; do not edit `.gitignore` yourself.
+Write to `docs/trader-manual/reviews/<chapter>-doctrine-review.md`. Create the directory if it is not
+there. That path sits under the `!docs/trader-manual/` exception in `.gitignore`, so it is tracked
+from the moment it is created; do not edit `.gitignore`.
```

**R2** three files, the same clause

```diff
 .claude/agents/opus-reviewer.md:24
-3. A dead `Bash` is not the same as no shell. **Fall back to `PowerShell`**, a separate tool on this host and the missing half until 2026-08-31. PowerShell 5.1 has no `&&`, no `||` and no ternary: chain with `;` and `if ($?) { }`.
+3. A dead `Bash` is not the same as no shell. **Fall back to `PowerShell`**, a separate tool on this host. PowerShell 5.1 has no `&&`, no `||` and no ternary: chain with `;` and `if ($?) { }`.

 .claude/agents/opus-phase-reviewer.md:58
-3. A dead `Bash` is not the same as no shell. **Fall back to `PowerShell`**, which is a separate tool on this host and was the missing half until 2026-08-31. PowerShell 5.1 has no `&&`, no `||` and no ternary: chain with `;` and `if ($?) { }`.
+3. A dead `Bash` is not the same as no shell. **Fall back to `PowerShell`**, which is a separate tool on this host. PowerShell 5.1 has no `&&`, no `||` and no ternary: chain with `;` and `if ($?) { }`.

 .claude/agents/manual-doctrine-reviewer.md:31 (clause only; the dated sentence in the same line is R4)
-and you **fall back to `PowerShell`**, a separate tool on this host and the missing half until 2026-08-31. PowerShell 5.1
+and you **fall back to `PowerShell`**, a separate tool on this host. PowerShell 5.1
```

**R3** `~/.claude/skills/diagnose/SKILL.md:89-92`

```diff
-Some probes cannot run: production database reads, deploy scripts, and scheduled-task registration are
-refused by the permission layer. When the natural probe is blocked, **say so and name the blocked
-command**, then either find a reachable substitute that answers the same question (container logs, an
-`exec` against the app's own code, stored history rather than live state) or hand the command to the
-operator.
+Some probes are refused by the permission layer, and which ones is a property of the host and the
+moment rather than of the command: a refusal has been measured to lift on an identical retry, and a
+wrong database name, a shell path rewrite or a silently no-op shell all look like a refusal from the
+error text alone. Re-test before repeating that a probe is blocked. When one really is, **say so and
+name the blocked command**, then either find a reachable substitute that answers the same question
+(container logs, an `exec` against the app's own code, stored history rather than live state) or hand
+the command to the operator.
```

**R4** five files, converge on the `fable-code-reviewer.md:15` form

```diff
 .claude/agents/opus-reviewer.md:20
-Two probes, because one of them is not conclusive. Measured on this project: **four review legs, two on 2026-08-28 and two on 2026-08-31**, ran with a **dead `Bash` tool** that returned nothing, created no file, and reported exit 0.
+Two probes, because one of them is not conclusive. Measured on this project, more than once: review legs have run with a **dead `Bash` tool** that returned nothing, created no file, and reported exit 0.

 .claude/agents/opus-phase-reviewer.md:54
-**Probe your own toolset in your first minute, and put the result in the status block. TWO probes, because one of them is not conclusive.** Measured on this project: **four review legs, two on 2026-08-28 and two on 2026-08-31**, ran with a **dead `Bash` tool** that returned nothing, created no file and reported exit 0, so not one of them could run a test, a build, a mutation pass or a single `git show`.
+**Probe your own toolset in your first minute, and put the result in the status block. TWO probes, because one of them is not conclusive.** Measured on this project, more than once: review legs have run with a **dead `Bash` tool** that returned nothing, created no file and reported exit 0, so not one of them could run a test, a build, a mutation pass or a single `git show`.

 .claude/agents/manual-doctrine-reviewer.md:31 (sentence at the end of the line)
-Measured on this project: four agent legs across 2026-08-28 and 2026-08-31 ran with a `Bash` tool that returned nothing, created no file, and reported exit 0.
+Measured on this project, more than once: agent legs have run with a `Bash` tool that returned nothing, created no file, and reported exit 0.

 .claude/agents/manual-harvester.md:38 (sentence at the end of the line)
-Measured on this project: four agent legs across 2026-08-28 and 2026-08-31 ran with a `Bash` tool that returned nothing, created no file, and reported exit 0.
+Measured on this project, more than once: agent legs have run with a `Bash` tool that returned nothing, created no file, and reported exit 0.

 .claude/agents/manual-voice-sweep.md:149-151
-   nothing executed, and you **fall back to `PowerShell`**, a separate tool on this host. Measured
-   on this project: four agent legs across 2026-08-28 and 2026-08-31 ran with a `Bash` tool that
-   returned nothing, created no file, and reported exit 0.
+   nothing executed, and you **fall back to `PowerShell`**, a separate tool on this host. Measured
+   on this project, more than once: agent legs have run with a `Bash` tool that returned nothing,
+   created no file, and reported exit 0.

 .claude/agents/fable-code-reviewer.md:15   (the sixth copy; see "Applied" above)
-Measured on this project. Four review legs ran with a **dead `Bash` tool** that returned nothing, created no file, and reported exit 0.
+Measured on this project, more than once. Review legs have run with a **dead `Bash` tool** that returned nothing, created no file, and reported exit 0.
```

**R5** `.claude/agents/opus-reviewer.md:93-94`

```diff
-- **Effort must be `xhigh`, never `high`.** This file said `high` until 2026-08-14 and the book
-  persistence gate 2 ran a tier below the routing because of it. `xhigh` is the companion wrapper's
+- **Effort must be `xhigh`, never `high`.** A gate has already run a tier below its routing on this
+  one flag, and nothing downstream noticed. `xhigh` is the companion wrapper's
```

**R6** `.claude/agents/manual-voice-sweep.md:36-37`

```diff
-**Definitions and evidence labels become italic, not plain.** This is a ruling of 2026-08-10 and it
-replaces an earlier version of this file that told you to keep both in bold. Five sweeps ran under
-that version and all five reported the same thing: bold-led paragraphs would not come below about 15
+**Definitions and evidence labels become italic, not plain.** This is a ruling of 2026-08-10, and it
+followed a measurement. Five sweeps that kept both classes in bold all reported the same thing:
+bold-led paragraphs would not come below about 15
```

**R7** `.claude/agents/manual-opener.md:34-37`

```diff
-**This instruction exists because an earlier version of this file caused a defect, twice over.** It
-said the structure was "usually a numbered list of layers", and every opener obeyed it: all nineteen
-openings of the risk manual arrived with a numbered list and eighteen with exactly four items. Read
-end to end, the manual opened the same way nineteen times.
+**This instruction exists because the numbered-list default produced a defect, twice over.** Told
+that the structure was "usually a numbered list of layers", every opener obeyed: all nineteen
+openings of the risk manual arrived with a numbered list and eighteen with exactly four items. Read
+end to end, the manual opened the same way nineteen times.
```

**R8** `.claude/agents/manual-doctrine-reviewer.md:27`

```diff
-**7. Contradiction with the running system.** Where the manual describes a feature, verify against the code that the feature exists, is switched on, and behaves as described. Specialists are currently dark and signals run mechanical-only; a chapter describing switched-off behaviour as live is a defect. Use Bash and the code to check rather than assuming.
+**7. Contradiction with the running system.** Where the manual describes a feature, verify against the code and the running configuration that the feature exists, is switched on, and behaves as described. Check the AI specialists and the LLM signal path in particular, which have been switched off for long stretches; a chapter describing switched-off behaviour as live is a defect. Use the shell and the code to check rather than assuming.
```

**R9** no edit. See "Applied" above.

**R10** `.claude/agents/manual-doctrine-reviewer.md:25`

```diff
-Where the system's own behaviour is unverified (the ATR stop placeholder being the live example), the manual must say the trader owns that decision. Flag any place it implies otherwise.
+Where the system's own behaviour is unverified, the manual must say the trader owns that decision. Read what the code computes before you accept a chapter's account of it, and before you accept that something is still a placeholder. Flag any place the manual implies otherwise.
```

**R11** `~/.claude/skills/pin-the-defect/SKILL.md:8-9`

```diff
-**A green test is only evidence that the test and the code agree.** The two tests that most recently
-failed to catch a real bug were both written *from the implementation*, inherited its mistake, and then
+**A green test is only evidence that the test and the code agree.** Two tests that failed to catch a
+real bug were both written *from the implementation*, inherited its mistake, and then
```

**R12** `.claude/agents/manual-opener.md:148`

```diff
-failure this role produces most often, and it has been produced at this effort level four times.
+failure this role produces most often, and it has been produced at this effort level repeatedly.
```

## Verification, as run

| check | result |
|---|---|
| `yaml.safe_load` over `.claude/agents/*.md` (the loop in `tasks/prompt-audit-fixes-2026-09-07.md`) | 12 files, 12 OK, 0 FAIL |
| `python scripts/vale_changed.py` | 0 on changed lines, 20 suppressed as pre-existing, across 7 files |
| residue scan for the seven retired phrases across `.claude/agents/*.md` | no hits |
| `git check-ignore -v docs/trader-manual/reviews/zzz-doctrine-review.md` | exit 1, no rule named, so R1's new sentence is true |
| `git diff --stat -- .claude/agents` | High and Medium: 7 files, 21 insertions, 22 deletions. Low: 2 more files touched |
| R10's premise, `grep -n "ATR" src/booksmart/signals/geometry.py` | `ATR_STOP_MULTIPLE = 1.5` at `:41`, `ATR_STOP_FLOOR_MULTIPLE = 0.5` at `:46`, absence taxonomy at `:56`. Not a placeholder. |

No test, build or deploy is touched, and no product code changed, so the suite and ruff are not
instruments here. `.claude/agents/` is project-scoped and loads at the next session start; the two
files under `~/.claude/skills/` are outside the repo, gated by nothing, and load at their next
invocation.
