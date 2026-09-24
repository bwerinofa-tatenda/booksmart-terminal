STATUS: complete
LAST UPDATED: 2026-09-24T07:34Z all sections, reverse check and summary written; citations re-verified after (HEAD moved to 793a64ca meanwhile, reviewed paths unchanged)
TOOLS: Bash answered (`git rev-parse HEAD` printed 7c74a44096add73e4ad79eeef18d4fa938c3fbb5); PowerShell not needed. No `Edit` tool in this leg's toolset, so each section was added by rewriting the file with `Write`.
RANGE: 659f7a1f..83bea73a plus the three out-of-repo files below
DONE: preflight, A, B, C, D, E, reverse-direction check, summary
NEXT: none

# Coverage review: instruction trim of 2026-09-24

Revisions: "before A" is `27bb0365:docs/archive/agents-md-2026-09-24.md` and "after A" is
`83bea73a:AGENTS.md`. For `AGENTS.md`, `docs/archive/` and `.claude/agents/`, the working copy and
HEAD `7c74a440` are byte-identical to 83bea73a: `git diff --stat 83bea73a HEAD` and
`git diff --stat HEAD` over those paths both printed nothing (**measured**).

**Headline: no blocker.** Nothing in the after files states a wrong command, path or number. Every
number in the after `AGENTS.md` (87 distinct numbers) appears in the archive, and of 374 distinct backticked
tokens, 342 match verbatim; the other 32 match once the backticks are dropped or line wraps are joined, apart from the intended new names
(`opus-designer`, `opus-planner-xhigh`, `fable-designer`, the archive path, the placeholder `!docs/...`) and one placeholder rename (`<c>` to `<container>`, which the archive also uses) (**measured**, by a script looping `grep -qF` over each token). The same check on the
global file turned up only the intended additions (`2026-08-26`, `2026-09-24`, `xhigh`, `sed -i`,
the `.bak` path). The findings below are lost or weakened clauses, all minor, and one
agent-loading fact that this review's own system prompt measures.

## Preflight (measured)

- `git rev-parse HEAD` -> `7c74a44096add73e4ad79eeef18d4fa938c3fbb5`.
- The archive is verbatim. `cmp` of `git show e5001b50:AGENTS.md` against
  `git show 27bb0365:docs/archive/agents-md-2026-09-24.md` printed `IDENTICAL`, and `wc -l` gives
  1,062 lines for each. The brief's 1,063 counts the final line differently.
  `git show 659f7a1f:AGENTS.md` is the same bytes, and `git diff --stat 27bb0365 83bea73a --
  docs/archive/...` is empty.
- SHA256 values, all three matching the brief: `CLAUDE.md.bak-2026-09-24` `a079861d...749ef`,
  `CLAUDE.md` `108f0cf6...0087c`, and `pin-the-defect/SKILL.md` `13d87aca...be2a1`.

## A. AGENTS.md (archive, 1,062 lines) against AGENTS.md at 83bea73a (272 lines)

Line references: `ar:N` is a line in the archive and `ag:N` is a line in AGENTS.md at 83bea73a.

**Kept counts** (**analytic**, counted per operative clause while reading):

| Section | Kept |
|---|---|
| Agent operating rules | about 52 |
| Skills that bind (diagnose, pin-the-defect, trace-to-request, writing, premise traps, where requests live, red before green) | about 60 |
| Design principles | 7 of 7 bullets; clauses lost, see A7 |
| Architecture realities | about 22 |
| Commands | 13 of 13 command lines, plus 5 warnings |
| Conventions | about 30 |
| Test layout quirks | 11 |
| STOP conditions | 6 of 6, identical text |

The intended changes are present and are not findings:

- 1 and 2 at `ag:33-36`.
- 3 at `ag:28`.
- 4 at `ag:53`.
- 5 at `ag:93`: the three-part probe at `ar:632-636` is replaced by leading with a check whose
  empty output is impossible.
- 6 at `ag:15` and `ag:62`.
- 7 at `ag:50`.

### A1. Lost: the D217 exception to "D195 to D218 resolve in the sprint file" (minor)

- **Before**, `ar:1014-1018`: "**D217 is the worked example**: `docs/work-inventory.md` and this
  file both cite it for the OIC removal, while the sprint file's `**D217**` row is about
  live-trades skip log strings and that file mentions OIC nowhere. The OIC removal has no `Dnnn`
  row at all".
- **After**, `ag:241`: "D195 to D218 have rows only there, so a citation to one of those resolves
  in that file (D431)". Meanwhile `ag:126` still reads "`oic` is gone (D217)".
- **Why it is operative:** the after file now sends a reader who looks up the D217 at `ag:126` to
  an unrelated row in the sprint file.
- **Measured:** `grep -n "\*\*D217\*\*" docs/tape-svi-sprint-2026-08-06.md` returns
  `734:| **D217** | **The two live-trades skip sites keep DIFFERENT log reasons...`.
  `docs/work-inventory.md` has no `**D217**` row, only citations such as
  `1236: ... 2026-08-13, D217**, b54d0b8 + 7b55170`.
- **Restore**, appended to `ag:241`: "One exception: D217 as cited for the OIC removal (Architecture
  realities) has no row in either file, and the sprint file's D217 is an unrelated decision. The
  OIC record is the work-inventory text tagged `2026-08-13, D217`."

### A2. Weakened: the STATUS commit lost "path-scoped" (minor)

- **Before**, `ar:28`: "Commit the block path-scoped together with the step it describes".
- **After**, `ag:28`: "commit it with the step it describes".
- **Why it is operative:** two sessions share this tree (`ag:47`, `ag:239`). Intended change 3
  makes STATUS commits more frequent (one at every commit and every dispatch), so an unscoped commit
  of a plan file becomes the likeliest way to sweep the other session's staged work into yours.
  `ag:241` keeps "path-scoped" for Dnnn appends only. **Analytic.**
- **Restore** in `ag:28`: "and commit it path-scoped with the step it describes."

### A3. Altered fact: agent-definition loading (minor as text; see the consequence)

- **Before**, `ar:38`: "the file watcher only scans directories that existed when the session
  started, so **the first session after this lands does not see `.claude/agents/` at all** and
  needs one restart."
- **After**, `ag:46`: "A new agent file is seen only by a session started after it exists."
- **The after text is closer to the truth than the before, and still too narrow.**
  **Observed:** this review leg was dispatched after `7c74a440` as `opus-code-reviewer`, but its
  system prompt is the **659f7a1f** body of `.claude/agents/opus-code-reviewer.md`, not the
  83bea73a body. It carries "## Probe your own toolset in your first minute", the
  `echo probe-<token>` then write-a-file procedure, and "Your status block carries `STATUS`,
  `TOOLS`, `RANGE` ..., `DONE`, and `NEXT`". Those are exactly the `-` lines of
  `git diff 659f7a1f 83bea73a -- .claude/agents/opus-code-reviewer.md`. So an **edited** definition
  in an existing directory was not picked up by the running session either.
- **Consequence the caller should act on:** until the dispatching session restarts, every agent it
  dispatches runs its pre-range definition. `opus-planner` there is still `claude-opus-5` at `max`
  with the three-part probe, the reviewers still write per finding, and `opus-planner-xhigh` and
  `opus-designer` may not be dispatchable at all. Intended changes 1, 2 and 5 are therefore not in
  force for this session's legs, this one included.
- **Restore** at `ag:46`: "A new or edited agent file takes effect only in a session started after
  the change, so restart before dispatching an agent whose definition changed in this session."

### A4. Lost: a blocked plan is not a go (minor)

- **Before**, `ar:22`: "The default after a plan is to stop and state what the next step would be."
  Also: "A plan being blocked without code is not a go."
- **After**, `ag:24`: both sentences are absent. The go-in-words test and the three non-signals are
  kept.
- **Why it is operative:** the second sentence names the rationalisation that broke the rule on
  2026-09-22. The 2026-09-23 narrowing now permits read-only measurement code, but the same
  rationalisation still applies to product code. **Analytic.**
- **Restore**, after `ag:24`'s third sentence: "A plan that can't proceed without product code is
  not a go either; stop and state what the next step would be."

### A5. Weakened: the graph is not the first instrument on a diagnosis (minor)

- **Before**, `ar:783`: "the identifier a defect turns on is exactly what tends to be missing, so
  **do not reach for the graph first on a diagnosis**."
- **After**, `ag:157`: "use the graph for what reaches what and grep for any identifier you'll act
  on".
- **Why it matters:** the ordering rule for diagnoses is gone, and the user-level `CLAUDE.md`
  graphify block says "Graph first for shape", which a diagnosing agent will now read as
  permission. **Analytic.**
- **Restore** in `ag:157`, after "exactly what is missing": ", so on a diagnosis grep first".

### A6. Lost: graphify snapshots can't date a `docs/` file (minor)

- **Before**, `ar:424-425`: "`graphify-out/<date>/manifest.json` holds a per-file mtime per day
  but indexes **no** `docs/` path at all, so do not reach for it here."
- **After**, `ag:87`: absent. Meanwhile `ag:157` now says that "`graphify-out/<date>/` holds a
  snapshot per day", which invites exactly that use.
- **Restore** at the end of `ag:87`: "The graphify snapshots index no `docs/` path, so they can't
  date one."

### A7. Lost clauses in Design principles, recoverable from the global file (minor)

- **Before**, `ar:680-697`, five clauses:
  - "Do not ship the minimum and call it simplicity."
  - "Never trade a working product for unfinished complexity."
  - "not another branch inside an existing one"
  - "Do not reimplement common functionality without a clear reason."
  - "No stopgap that only works for now and is meant to be replaced later."
- **After**, `ag:105-111`: all five are absent.
- All five are still in the global `CLAUDE.md` after the trim: §2 lines 37-38 and §6 lines 98-110
  (**mechanism**, read in B). `ag:103` says this section is the bound form of those principles, so
  an agent that loads both files still has them. No restore is needed unless the project file is
  meant to stand alone.

### A8. Weakened in detail (all minor)

| before | after | what changed |
|---|---|---|
| `ar:852-854` "read `Memory\Available MBytes` and the commit limit first and do not start it on a starved host" | `ag:198` "check available memory first" | The commit limit is dropped. Restore: "check available memory and the commit limit first". |
| `ar:312-314` names-only compare: `(docker inspect <c> \| ConvertFrom-Json).Config.Env \| Where-Object {...}` against the redacted grep | `ag:82` "names only ... compare by SHA-256" | The concrete redacted command is gone. The home `CLAUDE.md` secrets block still carries the grep half. |
| `ar:389` "bucket on the log line's own UTC stamp rather than filtering with docker" | `ag:85` "`--since` with a naked timestamp is LOCAL time" | The prescribed alternative is gone. |
| `ar:37` "an empty destination is the alarm" | `ag:45` absent | The check that makes the register an index is gone. |
| `ar:44` "never describe it back to them as *your* choice ... This binds the decision-log row, the task and plan files, and the reply" | `ag:48` "never as the operator's decision" | The reply and the list of places the rule binds are gone. |
| `ar:21` "an estimate nobody ran is not **measured**" | `ag:23` absent | Recoverable from "one row, one claim, one label"; `opus-planner.md` keeps the sentence. |
| `ar:27` "A plan opens with a `## CONTRACT` block written before implementation", with a real date on FROZEN | `ag:27` "A plan opens with a CONTRACT" | "Written before implementation" is gone. See C3. |

### A9. Suspicions checked and refuted

- **"mutation-pinned" became "pinned" in the review need check** (`ar:31` -> `ag:37`). This is
  consistent with intended change 6: read-only investigation code is outside the three mutation
  classes, so its bar is the red-then-green pair.
- **The NATS bullet still says `docker compose cp` to `/tmp`** (`ag:92`), although `scripts/` is
  now in the image (`ag:136`). The before's reason ("`scripts/` is not in the image",
  `ar:512-513`) was stale, and the after dropped it. `cp` still works, and it is needed for a
  script that is newer than the image.
- **Size-marker timeout wording** (`ar:1036` against `ag:252`): the same claim, with the same scope.
- **The PowerShell claim at `ag:93`** ("in every Bash-carrying agent's tools") still holds with
  the two new agents: of the 17 definitions, 14 name `Bash` on the `^tools:` line and all 14 name `PowerShell`
  (**measured**, `grep -l ... | wc -l` printed 17, 14 and 14).
- **Pre-existing, not from the trim:** `ag:17` and `ag:25` give `python -m pytest tests -q`
  without `PYTHONPATH=src`, which `ag:175` calls mandatory. The archive has the same gap at
  `ar:15` and `ar:23`.

## B. Global CLAUDE.md (.bak, 355 lines) against CLAUDE.md now (331 lines)

The SHA256 of both files matches the brief (see Preflight).

**Kept counts** (**analytic**):

| Section | Kept |
|---|---|
| Commit Messages | 3 |
| §1 | 4 |
| §2 | 8 |
| §3 | 7 |
| §4 | 3 |
| §5 | 6, plus the intended planning and council bullets |
| §6 | 8 of 8, identical text |
| §7 | 10 |
| §8 | 6 |
| §9 | 3 |
| §10 | 2 |
| §11 | 6 |
| §12 | 16 |
| graphify | 2 |

**Findings: none lost, weakened or altered.** Everything else is intended:

- §8's corrected fact (intended change 8). The after text at lines 168-172 matches the 2026-08-26
  re-measurement at `ar:39`.
- §11's "When" line (intended change 3).
- §12's mutation scope at lines 271-274 (intended change 6).
- §5's planning and council bullets at lines 83-86 (intended changes 1 and 2).

The token and number check found nothing else (**measured**, see the headline). Dated narrative was
removed from §5, §7, §8 and §12, and in each case the rule it described is still present. For
example, §12's "The thing I had wrong" paragraph is gone, and its rule survives at lines 261-269.

## C. Agent definitions, 659f7a1f against 83bea73a

**Kept counts** (**analytic**):

| Definition | Kept |
|---|---|
| `opus-code-reviewer.md` | all 7 attack axes, rules and "what you do not do". The probe and write cadence are intended change 5; axis 2's scope is intended change 6. |
| `opus-plan-reviewer.md` | all but the probe and cadence, which are intended change 5 |
| `fable-planner.md`, `fable-designer.md` | description and implementer line only; both supported by rulings 2026-09-23 and 2026-09-24 |
| `opus-planner.md` | about 30 |
| `opus-designer.md` | every rule of the pre-range `fable-designer.md`, plus the intended counter-case pass |

`opus-planner.md` and `opus-planner-xhigh.md` differ only in their frontmatter, first line and
tier section (**measured**, `diff` of the two at 83bea73a). The tier handoff matches the ruling
readings at `tasks/operator-rulings.md:8369-8373`.

**The planner's write cadence refuted as a finding.** "Rewrite it after each decision lands"
became "Add each section as soon as it is finished". Intended change 5 names only the reviewers,
but the 2026-09-23 ruling at `tasks/operator-rulings.md:8155` sets "writes each section as
soon as it is finished" for every dispatched agent, so the change is supported.

### C1. Weakened: the planner's Working notes have no write trigger (minor)

- **Before**, `659f7a1f:opus-planner.md`: "**Rewrite it after each decision lands**, not once at
  the end. If you have settled the schema but not the read path, the file should say exactly that."
- **After**, `83bea73a:opus-planner.md`: "Add each section as soon as it is finished". `## Working
  notes` is a section that is never finished, so under the after text it can wait until the end.
- **Why it is operative:** the notes are "the expensive part to rediscover", and the high tier's
  hand-off to xhigh depends on them being on disk. The same text is in `opus-planner-xhigh.md`.
  **Analytic.**
- **Restore**, after the Working notes bullet in both planner files: "Append to it after each
  decision lands; it is never held back for the end."

### C2. Lost: the planner names a blocking ambiguity at the top of its answer (minor)

- **Before**: "State assumptions. If a genuinely blocking ambiguity remains that you cannot resolve
  from the code or sensible defaults, name it precisely at the top of your output." Also "Surface
  tradeoffs explicitly."
- **After**: absent. Only a disputed DECIDED item goes "at the top of your answer".
- Recoverable: the global §1 ("State your assumptions ... If something is unclear, stop. Name
  what's confusing.") loads into subagents. This leg's context carries it (**observed**).
- **Restore**, under "What you produce": "If a blocking ambiguity remains that the code can't
  settle, name it at the top of your answer and put it under OPEN."

### C3. Lost: when the CONTRACT is dated (minor)

- **Before**: "the caller dates it once the plan is settled, **before the first implementation
  commit**."
- **After**: "the caller dates it once the plan is settled."
- Together with `ag:27` losing "written before implementation" (A8), no after file now says the
  freeze precedes implementation. The freeze gate only protects what is frozen, so a contract dated
  after the first implementation commits can be reworded to fit them.
- **Restore** in both planner files: "the caller dates it once the plan is settled, before the
  first implementation commit."

### C4. Weakened in detail (minor)

- The high-risk examples "such as purges, deletes or rewrites of production data" were cut to
  "irreversible data operations".
- The **observed** wording rule "never as 'always', 'exactly' or 'closes'" was cut to
  "never 'always'".
- In `opus-designer.md`, the Read rule dropped "The shell keeps the things that are computations"
  from the `fable-designer.md` text.
- Restore each clause verbatim.

## D. pin-the-defect SKILL.md

Only the two changes the brief names are checkable, because no copy of the file from before the
change exists (`ls` of the skill directory and of `~/.claude/` shows no `.bak` of it). The rest of
the file is outside what this review can compare.

- **Line 67.** "Applies to every test that guards something that matters, and to every regression
  test" became "Applies to tests that guard the paths where a silent failure costs money or data
  ... In BookSmart those are the signal and emission path, risk and position sizing, and data
  integrity (persistence, migrations, purges, heals); a project names its own. Elsewhere the
  committed red-then-green pair is the bar". This is intended change 6. "Every regression test"
  outside those paths drops to the red-then-green bar, which the ruling implies.
- **Completion criterion, lines 229-230.** "Outside the paths the mutation check applies to, the
  red commit before the fix is the evidence, and the report says the mutation was out of scope."
  This is consistent with line 70 and with the global §12 at lines 271-274 (**mechanism**).
- **Findings:** none. See the reverse-direction check for the other-project wording.

## E. Audit memory (`feedback_audit_report_first.md`)

**Kept: 17** (**mechanism**, file read in full):

- Audit procedure: 5 steps and its how-to-apply.
- Adversarial verification: 3 items and its how-to-apply.
- Procedural discipline: 3 items.
- Exact-match edit discipline: 4 items.

The removed item 2 ("Reread files immediately after each meaningful patch") and the replaced
how-to-apply are intended change 9. The frontmatter description still says "hard-stop and reread
on any warning", which matches the kept item 3. **Findings:** none. See the reverse-direction check.

## Reverse direction: rules in an after file that the before and the intended changes don't support

1. **The mutation scope now reaches other projects** (global §12 lines 271-274, and the skill at
   line 67): "on tests that guard the paths where a silent failure costs money or data ... a
   project names its own". The ruling at `tasks/operator-rulings.md:8380` names BookSmart's
   three paths only. Before the trim, every project applied mutation to "every test that guards
   something that matters". Now a project that names no paths gets a judgement call where it had a
   rule. The rewording is defensible and was probably intended ("I'll go with your recommendations
   for the rest"), but the ruling text doesn't state it. Minor. If it isn't wanted, add to the skill
   line 67: "A project that names none applies it to every test that guards something that matters."
2. **The audit memory's reason for dropping the reread applies only to the `Edit` tool** (line 42:
   "the Edit tool refuses a write to a file that changed since its Read"). The item it governs
   speaks of "patch/apply warnings", and a shell `sed -i` or another harness's patch tool passes no
   such refusal (`ag:47`). Minor. Restore: "... so the reread happens when that refusal or any other
   warning fires; an edit made outside the `Edit` tool still gets a reread."
3. **`ag:46`'s rule on new agent files** is covered in A3. It's stricter than the before and
   supported by this leg's own prompt.
4. **`opus-planner.md`'s "If the plan changes what the trader receives, say the decision is the
   operator's"** and the matching line in `opus-designer.md`. These are supported by `ag:22` (a
   decision whose product is text a human reads comes back to the operator) and by the
   2026-09-24 ruling's designer reading. Not a finding.

## Summary

| # | finding | class | severity | restore text |
|---|---|---|---|---|
| A1 | D217 exception to "D195-D218 resolve in the sprint file" | lost | minor | Append to `ag:241`: "One exception: D217 as cited for the OIC removal has no row in either file, and the sprint file's D217 is an unrelated decision. The OIC record is the work-inventory text tagged `2026-08-13, D217`." |
| A2 | STATUS block commit no longer path-scoped | weakened | minor | `ag:28`: "and commit it path-scoped with the step it describes." |
| A3 | Agent loading: after says a new FILE needs a new session; this leg's prompt shows an EDITED file does too, so this session's dispatches run pre-range definitions | altered fact | minor as text; **act on the consequence** (restart before dispatching planners, reviewers or `opus-designer`) | `ag:46`: "A new or edited agent file takes effect only in a session started after the change, so restart before dispatching an agent whose definition changed in this session." |
| A4 | "Stop and state the next step" and "a plan blocked without code is not a go" | lost | minor | After `ag:24`'s third sentence: "A plan that can't proceed without product code is not a go either; stop and state what the next step would be." |
| A5 | Graph not first on a diagnosis | weakened | minor | `ag:157`: "..., so on a diagnosis grep first". |
| A6 | Graphify snapshots can't date a `docs/` file | lost | minor | End of `ag:87`: "The graphify snapshots index no `docs/` path, so they can't date one." |
| A7 | Five design-principle clauses | lost | minor (in global §2 and §6) | None needed while the global file loads. |
| A8 | Commit limit; names-only env command; UTC bucketing of logs; "empty destination is the alarm"; attribution scope; "estimate nobody ran"; CONTRACT "written before implementation" | weakened | minor | Per the A8 table: restore each clause verbatim from the cited `ar:` line. |
| C1 | Planner Working notes have no write trigger | weakened | minor | Both planner files: "Append to it after each decision lands; it is never held back for the end." |
| C2 | Planner names a blocking ambiguity at the top | lost | minor | "If a blocking ambiguity remains that the code can't settle, name it at the top of your answer and put it under OPEN." |
| C3 | CONTRACT dated before the first implementation commit | lost | minor | Both planner files: "..., before the first implementation commit." |
| C4 | High-risk examples; "exactly/closes"; designer's "shell keeps computations" | weakened | minor | Restore each clause verbatim. |
| R1 | Mutation scope generalised to other projects | reverse (unsupported by ruling text) | minor | Skill line 67: "A project that names none applies it to every test that guards something that matters." |
| R2 | Audit-memory reread removal is justified only for the `Edit` tool | reverse | minor | "...; an edit made outside the `Edit` tool still gets a reread." |
