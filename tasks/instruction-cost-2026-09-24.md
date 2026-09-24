# Instruction and review overhead, 2026-09-24

```
STATUS: in progress
LAST UPDATED: 2026-09-24T07:14:41Z, ruling registered, this file created
DONE: (none committed yet)
NEXT: write the planner definitions (.claude/agents/opus-planner.md at 5.5 high,
      new opus-planner-xhigh.md, fable-planner.md marked not routed) and opus-designer.md
DECIDED: see ## DECIDED
OPEN: none
```

## CONTRACT

**FROZEN:** 2026-09-24

Request: the operator's message of 2026-09-24, registered in `tasks/operator-rulings.md` under
"cut the instruction and review overhead without lowering quality".

Deliverables:

1. Planning in two tiers on Opus 5.5: `opus-planner` (high, 1 to 3 phases) and `opus-planner-xhigh`
   (xhigh, 4 or more). `fable-planner` marked not routed. Both Opus bodies name the DeepSeek V4.1
   Flash implementer.
2. The signal-evaluation council as one leg: a new `opus-designer` on Opus 5.5 at xhigh, with a
   counter-case pass.
3. `AGENTS.md` trimmed to rules plus pointers, with the full 2026-09-24 text archived verbatim at
   `docs/archive/agents-md-2026-09-24.md` and tracked.
4. Record-keeping: STATUS updated at commits and dispatches; a `Dnnn` row only for a decision that
   changes system behaviour; a fact written once, in the document that owns it.
5. Reviewer cadence: the report is created first and written per section; the toolset probe is one
   check whose empty output is impossible.
6. The full mutation routine is scoped to the signal, risk and data-integrity paths; elsewhere the
   committed red-then-green test is the bar.
7. "Review `tasks/lessons.md` at session start" becomes "grep it for the subject".
8. The global `~/.claude/CLAUDE.md` loses the narrative that duplicates project files, backed up
   first, and keeps every rule.
9. The audit memory loses its reread-after-every-edit section.

Checks that decide done:

- `git show HEAD:docs/archive/agents-md-2026-09-24.md` is byte-identical to `git show e5001b50:AGENTS.md`.
- An Opus 5.5 high review of the archive against the new `AGENTS.md` reports no operative rule lost,
  or every rule it names is restored; its report is tracked before any fix.
- `python scripts/vale_changed.py` on the changed tier C files is clean or each alert is answered.
- Each agent definition's frontmatter reads the model and effort named above.
- Every commit is path-scoped and passes the commit-msg hook.

Anti-goals:

- No rule is dropped to save tokens. Narrative, history and repeated measurements move to the
  archive; rules, STOP conditions, commands and traps stay.
- No product code, config, skills or database is touched.
- Nothing already written elsewhere (plans, chapters, registers) is rewritten.

## DECIDED

- The phase-count ambiguity goes to xhigh. A high run that finds 4+ phases stops after the CONTRACT
  and notes with OPEN "needs the xhigh tier".
- The probe: `git rev-parse HEAD` must print a 40-character sha. Empty means the shell is dead or its
  stdout is lost, so switch shells. Re-run it after any empty return from a check whose pass is
  empty. This covers the three measured modes (no execution, lost stdout, a stale probe file) with
  one call.
- Mutation scope: tests that guard the signal and emission path, risk and position sizing, and data
  integrity (persistence, migrations, purges, heals). Elsewhere the red commit is the evidence.
- The coverage review is needed (need check per the 2026-09-23 review ruling): `AGENTS.md` loads in
  every session and dispatched agent, and a lost rule is silent and expensive to find.
- Global file: every section keeps its rule; the dated history of how a rule came to be goes, and
  the backup at `~/.claude/CLAUDE.md.bak-2026-09-24` keeps it.

## Progress notes

(appended as steps land)
