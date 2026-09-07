# Prompt audit—Claude prompt surface, 2026-09-07

Produced by `/claude-api prompt-audit`, following `shared/prompt-audit.md` Steps 0-6.

⚠️ **APPLIED 2026-09-07 on the operator's instruction ("fix it all"), with one finding reversed.**
The audit was written as a proposal and is kept as written below, because the reasoning is what a
later reader needs. What changed on disk is F1, F2, F3, F4(b), F4(c) and F5, exactly as the Step 6
hunks state them. **F4(a), the removal of the LAPSED Fable block, was NOT applied**: the reversal and
its evidence are in the F4 section and in `tasks/prompt-audit-fixes-2026-09-07.md`.

---

## Step 0—stated assumptions

The request was the bare string `prompt-audit`: no file, no target model. The scope below was
narrowed by the operator mid-run.

**Scope—Claude's own prompt surface only.** `skills/` in this repository is **not** a Claude
skills directory. It holds product prompt content for the models BookSmart calls (DeepSeek-v4,
Qwen, Grok, Gemini), and it is out of scope by operator instruction. The surface audited is the
prompt text Claude itself is given:

| Surface | Files | Size |
|---|---|---|
| `.claude/agents/*.md`—subagent system prompts, tracked in this repo | 12 | 101,393 chars |
| `~/.claude/skills/*/SKILL.md`—user-scoped Claude skills | 5 | 93,908 chars |
| | **17** | **196,301 chars** |

`.claude/agents/` is project-scoped, so it beats a same-named user-scoped copy with no merge.

**Target model.** Declared per file in the frontmatter, and all four pins are **current**:

| Model pin | Files | Status |
|---|---|---|
| `claude-opus-5` | 6 | current |
| `claude-fable-5-1` | 3 | current |
| `claude-sonnet-5` | 1 | current |
| `claude-haiku-4-5-20251001` | 1 | current—the date suffix is this model's real ID |

No retired ID, no `claude-3`, no `budget_tokens`, no sampling parameter anywhere on this surface.
The skills declare no model and inherit the session's.

---

## Summary

**Five findings, and this surface is in good shape.** The classic dated-prompting patterns are
absent outright: no reasoning incantations, no `<scratchpad>`, no forced output-reasoning sections,
no hard word caps on reasoning, no model-version fossils, and pressure-language density near zero.
What is left is not prompt-craft cruft at all—it is three correctness defects and two pieces of
edit-history that ended up living in a system prompt.

| Group | Pattern class | Findings |
|---|---|---|
| 1a | Pressure and importance language | 0 |
| 1b | Scaffolds replaced by API features | 0 |
| 1c | Over-specification | 0 |
| 1d | Model-version fossils / migration-relative phrasing | 1—F4 |
| 1f | Output-shaping choreography | 0 |
| 2 | Brittle skill files | 2—F2, F3 |
| 3 | Tool / routing descriptions | 2—F1, F5 |
| 4 | Request config and architecture | 0 (n/a—no request-construction code on this surface) |

### The two that matter

**A reviewer is pointed at a skills directory that does not exist, and the hedge makes the miss
invisible.** `opus-phase-reviewer.md:22` opens its skills section with
`` (`.claude/skills/`; absent in repos that have none) ``. Measured: `.claude/skills/` **does not
exist in this repo**; the five skills live at `~/.claude/skills/` and load by name from user scope.
So the agent looks, finds nothing, and reads its own instruction as confirming this repo has
none, and quietly skips `pin-the-defect` and `diagnose`, which the same section then spends two paragraphs
telling it to use. This is the failure mode the guide calls an unenforced instruction, with the
added twist that the parenthetical converts a wrong path into a plausible negative result.

**Five of the twelve agent definitions have YAML frontmatter that does not parse.** Measured with
`yaml.safe_load` over each frontmatter block: `manual-harvester`, `manual-triage`,
`opus-phase-reviewer`, `opus-planner` and `opus-reviewer` all raise
`mapping values are not allowed here`. The cause is an unquoted `description:` whose value contains
a colon followed by a space—"for the PLAN phase: lock all design decisions", "on Sonnet 5: pulls
claims verbatim". `fable-designer.md:3` already carries the fix (the value is quoted), so the
convention exists and five files miss it. This is what makes Vale return `E201:yaml:` on those
files instead of lint results, which `AGENTS.md` records; the count here was measured
independently and agrees.

---

## Findings

### F1—reviewer pointed at a skills path that does not exist

**Location.** `.claude/agents/opus-phase-reviewer.md:22`.

**Evidence.**

> **Skills, where the project defines them** (`.claude/skills/`; absent in repos that have none):

followed by `:23-25`, which direct the agent to invoke `pin-the-defect` for judging tests, invoke
`diagnose` for judging a diagnosis, and leave the request axis to `trace-to-request`.

**Pattern.** Group 3—an instruction whose stated location is wrong; Group 1d—unenforced
instruction, self-concealing.

**Why it is wrong.** Measured this run:

```
.claude\skills  -> ABSENT: does not exist in the repo
~/.claude/skills -> design-sync, diagnose, graphify, pin-the-defect, trace-to-request
```

All three skills the section names exist and are invocable by name from user scope. The agent
carries `Skill` in its `tools:` line, so it can reach them. The parenthetical is what does the
damage: an agent that checks the named path and finds nothing has been handed a reading of that
result—"this repo has none"—and stops. The two most consequential review disciplines this
project has are behind that lookup.

**Confidence.** High—verified by command.

**Action.** `rewrite`—drop the path, name the skills, and say they resolve by name.

---

### F2—five agent definitions have unparseable frontmatter

**Location.** `.claude/agents/`: `manual-harvester.md:3`, `manual-triage.md:3`,
`opus-phase-reviewer.md:3`, `opus-planner.md:3`, `opus-reviewer.md:3`.

**Evidence.** Each `description:` value is unquoted and contains `": "`, which YAML reads as a
nested mapping key:

| File | The colon that breaks it |
|---|---|
| `opus-planner.md:3` | `for the PLAN phase: lock all design decisions` |
| `opus-phase-reviewer.md:3` | `at high blast radius: irreversible operations` |
| `opus-reviewer.md:3` | `Invoke ONLY at high blast radius: irreversible operations` |
| `manual-triage.md:3` | `on Haiku 4.5: reads many documents` |
| `manual-harvester.md:3` | `on Sonnet 5: pulls claims verbatim` |

Measured over all twelve with `yaml.safe_load`: seven `OK`, five
`FAILS: mapping values are not allowed here`.

**Pattern.** Group 2—brittle skill file.

**Why it matters.** Any strict YAML consumer sees a parse error rather than the file's metadata.
That is already visible in this project as Vale returning `E201:yaml:` on these files instead of
alerts, so five definitions—including all three engineering reviewers—are outside the prose
gate that is supposed to cover tier C. The tolerant loader Claude Code uses hides it.

**The convention already exists in the directory.** `fable-designer.md:3` quotes its description
and parses clean.

**Confidence.** High—measured.

**Action.** `rewrite`—quote the five values.

---

### F3—version-pinned absolute path into one operator's home directory

**Location.** `.claude/agents/opus-reviewer.md:86`.

**Evidence.**

```bash
node "C:/Users/Tatenda Bwerinofa/.claude/plugins/cache/openai-codex/codex/1.0.4/scripts/codex-companion.mjs" \
  task --model gpt-5.6-sol --effort xhigh "<full review prompt: what changed, what to scrutinise>"
```

**Pattern.** Group 2—brittle skill file.

**Why it is a finding even though it works.** Measured: the path resolves, and `1.0.4` is currently
the only version in the plugin cache. Three ways it stops resolving, none of which announce
themselves: the plugin updates and the cache directory is renamed; the repo is cloned by anyone
else; the account name changes. This is a **tracked project file** carrying a hardcoded path under
one user's profile.

**And the failure is silent in the direction this file cares most about.** `opus-reviewer.md:28`
already states the rule: a Codex leg that does not dispatch degrades the council to one leg *while
looking like it ran*. A stale path is exactly that failure with a different cause, and the file's
own `LEGS: codex: failed (no shell)` convention would mislabel it.

**Confidence.** Medium—the brittleness is certain, the timing is not.

**Action.** `rewrite`—resolve the version rather than pinning it, and fail loudly if the resolve
comes back empty.

---

### F4—`opus-reviewer.md` narrates its own edit history at three sites

**Location.** `.claude/agents/opus-reviewer.md:45-55` (the `<details>` LAPSED block), `:59`, `:141`.

**Evidence.** Quoted verbatim from the file under audit, so the two Vale rules suppressed below are
suppressed because the text is evidence and correcting it would falsify the quotation.

<!-- vale Google.OxfordComma = NO -->
<!-- vale Google.Ellipses = NO -->

- `:46`—`<summary><b>LAPSED: the Fable substitution of 2026-08-16, kept because Codex has gone away once and can again</b></summary>`, wrapping roughly 700 characters of instruction that is explicitly not in force.
- `:59`—"Step 1 **used to read** *\"your own review, FIRST and blind... before you look at anything from Codex\"*, which made blindness a discipline the Opus leg had to follow"
- `:141`—"Not \"the moment it returns\", **which is what this step used to say** and is a trigger you have to notice while you are busy doing something else."

<!-- vale Google.Ellipses = YES -->
<!-- vale Google.OxfordComma = YES -->

**Pattern.** Group 1d—migration-relative phrasing and patch accretion.

**Why obsolete.** The model has never seen a previous revision of this file. A sentence describing
what a step *used to say* asks it to hold a diff it cannot see, and the rule the sentence protects
is stated right next to it and stands on its own. The LAPSED block is the sharper case: it ships a
complete alternative procedure, marked not-in-force, on every invocation of the most expensive gate
in the project.

**What must not be lost.** All three carry real content—the Fable leg's spend-limit hazard, the
reason concurrent dispatch beats sequential blindness, the reason "before you verify" beats "the
moment it returns". That content belongs in `tasks/operator-rulings.md`, which this project already
maintains as the register for exactly this, with a one-line pointer left in the prompt.

**Explicitly kept.** `:90`—"This file said `high` until 2026-08-14 and the book persistence gate 2
ran a tier below the routing because of it"—stays. It is one line justifying a specific value
against the obvious wrong alternative, which is the shape this project's own comment rule endorses.

**Confidence.** Medium.

**Action.** `move` the record; keep the rules.

⛔ **REVERSED on application, 2026-09-07: F4(a) is dropped and the LAPSED Fable block STAYS.** The
evidence is `tasks/operator-rulings.md:952-959`, which was read as a destination when this finding
was written and not read as a ruling on the same question:

> Its condition is now false, so nothing needs overruling and the Fable text does not get deleted
> either. It stays in the file marked LAPSED, with the condition that would revive it, because
> Codex has been unavailable once and can be again.

That is a recorded decision which deliberately placed the block, and the project's design
principles carve exactly that out: *"any `_enabled` flag or provider fallback that a decision-log
entry deliberately put there. To remove one of those, change the decision first."* The finding's
error was lumping it with the two narration sites when it is a different thing. A dormant,
clearly marked standby configuration carrying its own revival trigger is live contingency config,
not a model-version fossil, and the audit's own keep list protects it under "context is never
cruft". Medium confidence is the band where a fact like this turns the call.

**F4(b) and F4(c) are applied and unaffected.** Both narrate what the file previously said, both sit
next to the rule they explain, and (b)'s substance is already recorded at
`tasks/operator-rulings.md:968-972`, so dropping the archaeology loses nothing.

---

### F5—routing description carries a dated ruling already stated in the body

**Location.** `.claude/agents/opus-reviewer.md:3`, against `:38-43`.

**Evidence.** The `description:` reads "run as a two-model COUNCIL (Opus 5 max plus Codex
gpt-5.6-sol xhigh, **per the operator ruling of 2026-08-20 that Codex is available again**)". The
body at `:38-43` states the same ruling in full, quoted, with its lapse mechanics, and with a
verification step.

**Pattern.** Group 3—routing text carrying content that is not routing.

**Why obsolete.** The description is read to decide *whether to dispatch this agent*. A dated
ruling about which model fills the second leg does not bear on that decision, and it is already in
the body where it does bear on something. Group 3 warns that under-description is the common
failure, so the fix is narrow: everything routing-relevant stays—the "FINAL adversarial review
gate", the composition, the blast-radius gate, and the pointer to `opus-phase-reviewer` for routine
work. Only the parenthetical citation goes.

**Confidence.** Medium.

**Action.** `rewrite`.

---

## Examined and clean

Recorded so the absences read as results rather than as gaps.

| Probe | Result |
|---|---|
| Group 1b incantations across all 17 files | **Zero.** No `think step by step`, `take a deep breath`, `<scratchpad>`, `You are an expert`, `world-class`, `Take your time`, `Do your best`, `I will tip`. The single grep hit was `opus-planner.md:3` "step-by-step implementation plan"—a plan with steps, not a reasoning instruction |
| Group 1a pressure language across the 5 skills | 4 hits in 93,908 chars, all in `graphify` |
| Model pins | All four current. No retired ID, no `budget_tokens`, no `temperature`/`top_p`/`top_k` anywhere on this surface |
| Migration-relative phrasing in `~/.claude/skills/` | **Zero.** All three `no longer` hits are current-tense usage |
| Required output-reasoning sections | **Zero.** No agent asks Claude to emit reasoning into the response; all 12 declare `effort:` or inherit it. This is the API feature being used correctly |
| Hard word caps | None on reasoning. `manual-opener.md:29` "roughly 200 to 280 words" is the spec for a prose deliverable, and `:56` "no run of nine words" is a mechanical dedup test—both content, not clamps |
| `manual-triage.md:46` "batches of no more than ten" | **Keep.** A write cadence for crash resumption, not output shaping |
| The Bash-probe blocks, `opus-reviewer.md:18-31` / `opus-phase-reviewer.md:53-65` | **Keep** (item 5). Prohibition against a demonstrated current failure—the silent no-op recurred 2026-09-07, per the most recent commit on this branch. Near-identical across the two files, which is correct: separate agents, separate contexts |
| The status-block and write-as-you-go sections | **Keep** (items 1, 2, 5). Long, and every incident narrative in them teaches a distinct failure that has actually happened here. Cruft is not length |
| `opus-planner.md:59-70` Premises table | **Keep** (item 1). Structure plus the D480 worked example |
| `trace-to-request/SKILL.md` | **Clean throughout.** 66 lines, no findings |
| Group 4 | Not applicable—this surface is prompt text and frontmatter; it constructs no API requests |

---

## Step 6—proposed diff

High and medium confidence only, one finding per hunk. Nothing applied.

### Hunk 1—F1: point the reviewer at skills that exist

```diff
--- a/.claude/agents/opus-phase-reviewer.md
+++ b/.claude/agents/opus-phase-reviewer.md
@@ -22,1 +22,1 @@
-**Skills, where the project defines them** (`.claude/skills/`; absent in repos that have none):
+**Skills. Invoke these by name; they resolve from user scope and need no path.** If an invocation
+reports the skill is unavailable, say so in the report rather than skipping the check silently:
```

### Hunk 2—F2: quote the five descriptions

```diff
--- a/.claude/agents/opus-planner.md
+++ b/.claude/agents/opus-planner.md
@@ -3,1 +3,1 @@
-description: Design/planning agent running on Opus 5 at max thinking effort. Invoke for the PLAN phase: lock all design decisions and produce a concrete, step-by-step implementation plan before any code is written. Returns a plan, not edits.
+description: "Design/planning agent running on Opus 5 at max thinking effort. Invoke for the PLAN phase: lock all design decisions and produce a concrete, step-by-step implementation plan before any code is written. Returns a plan, not edits."
```

```diff
--- a/.claude/agents/opus-phase-reviewer.md
+++ b/.claude/agents/opus-phase-reviewer.md
@@ -3,1 +3,1 @@
-description: Per-commit / per-phase adversarial review, Opus 5 at xhigh. This is the DEFAULT reviewer for routine implementation work. Escalate to opus-reviewer (max) only at high blast radius: irreversible operations, the live trading path, or a whole-plan close. Returns findings, not edits.
+description: "Per-commit / per-phase adversarial review, Opus 5 at xhigh. This is the DEFAULT reviewer for routine implementation work. Escalate to opus-reviewer (max) only at high blast radius: irreversible operations, the live trading path, or a whole-plan close. Returns findings, not edits."
```

```diff
--- a/.claude/agents/manual-triage.md
+++ b/.claude/agents/manual-triage.md
@@ -3,1 +3,1 @@
-description: High-volume relevance triage for the BookSmart trader manual on Haiku 4.5: reads many documents and sorts them keep/reject with a one-line reason each. Returns BOTH lists in full; the reject list is always audited by a stronger model.
+description: "High-volume relevance triage for the BookSmart trader manual on Haiku 4.5: reads many documents and sorts them keep/reject with a one-line reason each. Returns BOTH lists in full; the reject list is always audited by a stronger model."
```

```diff
--- a/.claude/agents/manual-harvester.md
+++ b/.claude/agents/manual-harvester.md
@@ -3,1 +3,1 @@
-description: Mechanical extraction for the BookSmart trader manual on Sonnet 5: pulls claims verbatim into the claims register with exact source locations, and writes study SQL. Extraction only. Forbidden from classifying evidence or judging whether a claim is true.
+description: "Mechanical extraction for the BookSmart trader manual on Sonnet 5: pulls claims verbatim into the claims register with exact source locations, and writes study SQL. Extraction only. Forbidden from classifying evidence or judging whether a claim is true."
```

`opus-reviewer.md:3` is quoted as part of Hunk 4, which edits the same line.

**Verify the whole set with the instrument that found it:**

```powershell
python -c "import glob,io,yaml; [print(p, 'OK' if not exec('yaml.safe_load(io.open(p,encoding=\"utf-8\").read().split(chr(45)*3,2)[1])') else '') for p in sorted(glob.glob('.claude/agents/*.md'))]"
```

or simply re-run the loop used above; twelve `OK` is the pass condition.

### Hunk 3—F3: resolve the codex companion instead of pinning it

```diff
--- a/.claude/agents/opus-reviewer.md
+++ b/.claude/agents/opus-reviewer.md
@@ -85,4 +85,8 @@
 ```bash
-node "C:/Users/Tatenda Bwerinofa/.claude/plugins/cache/openai-codex/codex/1.0.4/scripts/codex-companion.mjs" \
-  task --model gpt-5.6-sol --effort xhigh "<full review prompt: what changed, what to scrutinise>"
+COMPANION=$(ls -d "$HOME"/.claude/plugins/cache/openai-codex/codex/*/scripts/codex-companion.mjs \
+  2>/dev/null | sort -V | tail -1)
+# Empty means the plugin moved or is not installed. Record `codex: failed (companion
+# not found)` in LEGS: and report as a single-leg review. Never continue silently.
+node "$COMPANION" \
+  task --model gpt-5.6-sol --effort xhigh "<full review prompt: what changed, what to scrutinise>"
 ```
```

⚠️ **This hunk runs through `Bash`, which is the tool `:20-31` of this same file documents as
intermittently dead on this host.** The empty-`COMPANION` branch is what makes the failure legible
rather than silent, and it is the load-bearing half of the change—do not drop it for brevity.

### Hunk 4—F4 + F5: move the record out, quote the description

```diff
--- a/.claude/agents/opus-reviewer.md
+++ b/.claude/agents/opus-reviewer.md
@@ -3,1 +3,1 @@
-description: FINAL adversarial review gate for high-risk work, run as a two-model COUNCIL (Opus 5 max plus Codex gpt-5.6-sol xhigh, per the operator ruling of 2026-08-20 that Codex is available again). Composed by the caller, which launches both legs concurrently so blindness is a property of the harness. Invoke ONLY at high blast radius: irreversible operations, the live trading/emission path, or a whole-plan/multi-commit close. Routine per-phase review belongs to opus-phase-reviewer. Returns findings, not edits.
+description: "FINAL adversarial review gate for high-risk work, run as a two-model COUNCIL: Opus 5 at max plus Codex gpt-5.6-sol at xhigh. Composed by the caller, which launches both legs concurrently so blindness is a property of the harness. Invoke ONLY at high blast radius: irreversible operations, the live trading/emission path, or a whole-plan/multi-commit close. Routine per-phase review belongs to opus-phase-reviewer. Returns findings, not edits."
```

⛔ **NOT APPLIED.** The hunk that removed the `<details>` LAPSED block is withdrawn; see the
reversal in F4. It is kept here, struck, so a later reader sees what was proposed and why it did not
land rather than finding the finding and the file disagreeing.

~~~~
~-<details>
~-<summary><b>LAPSED: the Fable substitution of 2026-08-16 ...</b></summary>
~-  ... roughly 700 characters, replaced by a three-line pointer to tasks/operator-rulings.md ...
~-</details>
~~~~

<!-- vale Google.Ellipses = NO -->
<!-- vale Google.OxfordComma = NO -->

```diff
--- a/.claude/agents/opus-reviewer.md
+++ b/.claude/agents/opus-reviewer.md
@@ -57,7 +57,5 @@
-✅ **What does NOT revert with the roster, and restoring it would be a regression.** The council is
-still **composed by the caller, with both legs launched concurrently**, and this agent still carries
-**no `Agent` tool**, so it never dispatches its own second leg. Step 1 used to read *"your own review,
-FIRST and blind... before you look at anything from Codex"*, which made blindness a discipline the
-Opus leg had to follow, and a sequential dispatch could anchor it to Codex's framing anyway. Legs
-launched together are blind **by construction, in both directions**, which is strictly stronger. Keep
-that shape; only the second leg's identity changed back.
+✅ **The council is composed by the caller, with both legs launched concurrently, and this agent
+carries no `Agent` tool, so it never dispatches its own second leg.** Legs launched together are
+blind **by construction, in both directions**. Making blindness a discipline the Opus leg has to
+follow is strictly weaker, because a sequential dispatch can anchor it to the other leg's framing.
+Do not change this shape. It does not move when the second leg's identity does; ruled 2026-08-20 and
+recorded in `tasks/operator-rulings.md`.
```

<!-- vale Google.OxfordComma = YES -->
<!-- vale Google.Ellipses = YES -->

```diff
--- a/.claude/agents/opus-reviewer.md
+++ b/.claude/agents/opus-reviewer.md
@@ -140,3 +140,3 @@
-3. **Append the Codex leg's raw output verbatim BEFORE you verify the first finding.** Not "the
-   moment it returns", which is what this step used to say and is a trigger you have to notice while
-   you are busy doing something else. This is a boundary you cannot pass: **verification does not
+3. **Append the Codex leg's raw output verbatim BEFORE you verify the first finding.** Not "the
+   moment it returns", which is a trigger you have to notice while you are busy doing something
+   else. This is a boundary you cannot pass: **verification does not
```

**No new `tasks/operator-rulings.md` entry was needed.** The proposal made one a condition of this
hunk, so that removing the block could not be the cheapest way to delete the knowledge. With F4(a)
withdrawn the block still carries its own terms and its spend-limit hazard, and both surviving
edits point at the register entry that already records them.

---

## Not audited, and why

- **`skills/` (BookSmart product prompts, ~651K chars across 15 files).** Out of scope by operator
  instruction: those are prompts for the models BookSmart calls, not for Claude. They are also a
  live production bind mount, so any change there is a deploy.
- **`src/booksmart/ai/`.** Same reason—`prompt_builder.py` and the provider layer construct
  requests for the product's own models. The one Claude-facing part, `ClaudeProvider`, is Anthropic
  API code rather than a Claude skill and was left out of the rescoped audit.
- **`CLAUDE.md` / `AGENTS.md`.** Claude-facing, but they are the operator's own standing
  instructions and a decision record, not an engineered prompt. Auditing them would be auditing the
  rules this audit is run under.
