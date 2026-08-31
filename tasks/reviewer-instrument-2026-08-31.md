# Reviewer instrument gap - the Bash tool executes nothing, and five agents have no fallback

## STATUS

```
STATUS:       COMPLETE IN THE REPO, UNVERIFIABLE FROM THIS SESSION.
              Committed at 6a2c762a, ten files. Operator said "implement
              the fixes" on the four-item recommendation given the same
              day. The one thing outstanding is not work: it is the
              post-restart dispatch under VERIFICATION below, which this
              session cannot run because the file watcher will not see
              .claude/agents/ until a session starts after the change.
LAST UPDATED: 2026-08-31, third write, after the commit.
DONE:         All in 6a2c762a:
              - PowerShell added to the tools: line of all five
                Bash-carrying agents.
              - Preflight ported to opus-reviewer, manual-doctrine-
                reviewer, manual-harvester and manual-voice-sweep, each
                written to ITS OWN failure mode rather than templated.
              - Preflight strengthened in opus-phase-reviewer: two-leg
                probe, PowerShell fallback, false-clean consequence.
              - TOOLS: added to the status block of the four that report
                one (voice-sweep has no Write and keeps no log).
              - AGENTS.md: fifth member of the blocked-probes class.
              - D484 allocated and written.
              - Lip ruling registered and the plan's OPEN cleared.
NEXT:         For the FIRST SESSION AFTER A RESTART, and for nobody
              else: run the dispatch in VERIFICATION below and read the
              TOOLS: line of the report it writes. That is the only
              check that can tell a landed fix from a wrong tool name,
              because a token the harness does not recognise is most
              likely IGNORED rather than refused, which fails open and
              leaves the agent exactly as it is today.
GATES:        python scripts/vale_changed.py returns 0 on changed lines,
              794 pre-existing suppressed across 5 files. Two runs were
              needed: the first flagged Google.OxfordComma on a line of
              mine in operator-rulings.md, which was rewritten.
              ⚠️ The five agent files CANNOT be linted and that is not a
              new fault. Each returns E201:yaml because its unquoted
              description: carries a colon and a space, recorded in
              docs/style-guide.md as measured and deliberately not
              fixed. Their prose is held on reading alone. Vale exits 2
              on the first such file, so the gate was re-run over the
              non-agent paths to get a real verdict rather than a halt.
              No pytest and no ruff: this commit contains no Python.
DECIDED:      D-1 The descriptions are NOT quoted, even though five of
              them are invalid YAML and I am editing four of those files.
              docs/style-guide.md records that as measured and
              deliberately not fixed, so it is a recorded decision and
              changing it means changing the decision first.
              D-2 No red-before-green. There is no behaviour to pin: a
              tools list is harness configuration and the rest is prose.
              AGENTS.md exempts this case explicitly. The verification is
              a post-restart dispatch instead, written out below.
OPEN:         Nothing.
```

---

## The diagnosis

`diagnose` Phase 1, three probes, all run before any theory was formed.

| Probe | Predicted if healthy | Measured |
|---|---|---|
| `echo probe-a1b2c3` | `probe-a1b2c3` | empty |
| `false` | `Exit code 1` surfaced | empty, no exit code |
| `echo probe-x9y8 > <scratchpad>/bashprobe.txt`, then `Test-Path` from PowerShell | file exists | **ABSENT** |

**The third probe is the one that settles it.** The first two are consistent with an
output-capture fault, which would be survivable: the command runs, you just cannot read what it
said. The side-effect probe rules that out. Nothing runs. Every `Bash` call in this session has
been a silent no-op returning exit 0.

🔑 **The failure direction is the dangerous one, and it is the same shape as the ruff cache
trap in AGENTS.md: a false CLEAN, silent by construction.** A gate whose pass is empty output
cannot be told from a gate that never ran. `ruff check` passing is empty. `git diff --numstat`
on a clean tree is empty. A reviewer running either one through a dead `Bash` reads "clean" and
reports it, and nothing anywhere in the transcript looks wrong.

**Not diagnosed:** why. That is a Claude Code harness fault rather than a repo fault, it is
filed as product feedback, and no amount of work in this repository fixes it. What this task
fixes is the consequence.

## What actually failed, and it is NOT what I first recommended

The recommendation I gave the operator had four items. Reading the definitions afterwards
showed two of them were already in place:

- `opus-phase-reviewer.md:53-59` already carries the toolset preflight, and `:43` already
  carries a `TOOLS:` field in the report's status block. Both were added **2026-08-28**, after
  the same failure on that date.
- So the leg behaved correctly. It probed, it found `Bash` dead, it reported that at the top of
  its report, and it labelled every finding ANALYTIC. The definition worked as written.

⚠️ **That means the 2026-08-28 fix was a REPORTING fix for a CAPABILITY failure, and three days
later the same loss recurred.** Making the blindness legible is worth having and it is why both
legs' findings cost one command each instead of a diagnosis. It does not restore a single
mechanical gate.

🔑 **So this is four legs across two dates, not two.** Two on 2026-08-28 (recorded in the
definition itself) and two on 2026-08-31 (the band-collision phase review and its fixes
review). The failure recurs, the reporting fix does not stop it, and the reason is that no
agent definition in this repository grants a second shell.

**I recommended items 2 and 3 from the harness's agent listing without reading the definition
body.** That is D298's diligence half in miniature: verify the property the recommendation
turns on, for every item rather than the first. Recorded here rather than quietly dropped.

## The measured gap

`grep '^tools:' .claude/agents/*.md`, 2026-08-31. Nine definitions, five carry `Bash`, **none
carries `PowerShell`**:

| agent | tools | has `Bash` | has the preflight |
|---|---|---|---|
| `opus-phase-reviewer` | Glob, Grep, Read, Write, Bash, WebFetch, Skill | yes | **yes** |
| `opus-reviewer` | Glob, Grep, Read, Write, Bash, WebFetch, Skill | yes | **no** |
| `manual-doctrine-reviewer` | Glob, Grep, Read, Write, Bash | yes | **no** |
| `manual-harvester` | Glob, Grep, Read, Write, Bash | yes | **no** |
| `manual-voice-sweep` | Glob, Grep, Read, Edit, Bash | yes | **no** |
| `opus-planner` | Glob, Grep, Read, Write, Edit, WebFetch, WebSearch | no | n/a |
| `manual-author` | Glob, Grep, Read, Write, Edit | no | n/a |
| `manual-opener` | Glob, Grep, Read, Edit | no | n/a |
| `manual-triage` | Glob, Grep, Read, Write | no | n/a |

**`opus-reviewer` is the serious one.** It is the `max` final gate, invoked only at high blast
radius: irreversible operations, the live trading and emission path, and whole-plan closes. It
has one shell, that shell is dead, and unlike `opus-phase-reviewer` it has nothing telling it
to check. It would run a council leg on the emission path and report clean gates it never ran.

**The four with no preflight are worse off than the one with it**, because a silent no-op reads
as a pass. `manual-harvester` runs study SQL; `manual-voice-sweep` runs `manual_check.py`. Both
would report a gate green having executed nothing.

## The fixes

1. **`PowerShell` added to the `tools:` line of all five Bash-carrying agents.** This is the
   fix; everything else is what makes the failure legible if it takes a new shape.
2. **The preflight added to the four that lack it**, and **strengthened in the one that has
   it**. Two changes to the text: `echo hello` alone is not sufficient, because empty output is
   ambiguous for any command that can legitimately return nothing, so the probe gets a
   side-effect leg; and the fallback is now named, since after fix 1 there is one.
3. **A named consequence in each: a dead shell makes every gate false-CLEAN.** That sentence is
   the one a reviewer needs, because the instinct on empty output is to read it as a pass.
4. **AGENTS.md** gains the entry, in the blocked-probes section, as a new class beside the four
   already there: not a refusal, not a wrong database name, not an MSYS rewrite, not an
   unpublished port, but a tool that accepts the call and does nothing.

## Verification

⚠️ **There is no test seam and no red-before-green.** A `tools:` line is harness configuration
and the rest is prose; AGENTS.md exempts changes with no behaviour to pin. Saying so is part of
the deliverable rather than a gap in it.

What can be checked now:

- `python scripts/vale_changed.py` on the changed prose. ⚠️ **Expect `E201:yaml:` rather than
  alerts on four of the five agent files**, because their unquoted `description:` carries a
  colon and a space and Vale's YAML parser rejects it. That is recorded in
  `docs/style-guide.md` as deliberate and is NOT a gate failure. It does mean these four files
  are effectively unlinted, so the prose in them is held on reading.
- The frontmatter still parses for the harness, which is a different and more lenient parser
  than Vale's: the proof is that all nine agents load and run today with five of them invalid
  as YAML.

⚠️ **What CANNOT be checked in this session, and it is the load-bearing half.** AGENTS.md
records that the file watcher only scans directories that existed when the session started, so
a change under `.claude/agents/` needs **one session restart** before it takes effect. So the
fix is staged, not live, in exactly the sense the `.env.prod` trap describes.

**The verification command, for the first session after a restart.** Dispatch any of the five
with a throwaway scope and read the `TOOLS:` line of its report:

```
Agent(subagent_type: "opus-phase-reviewer", prompt:
  "Probe your toolset per your definition and write ONLY the status block to
   docs/toolset-probe-review.md. Review nothing.")
```

Expected: `TOOLS:` naming `Bash` dead and `PowerShell` working. If it names only `Bash`, the
restart has not picked the change up. If it names `PowerShell` as absent, the tool name in the
frontmatter is wrong and fix 1 has not landed.
