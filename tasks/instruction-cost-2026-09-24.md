# Instruction and review overhead, 2026-09-24

```
STATUS: complete
LAST UPDATED: 2026-09-24, A9 fixed and DE-77 opened, both pushed
DONE: 659f7a1f ruling and this file; 76df0cd6 agent definitions (deliverables 1, 2, 5);
      27bb0365 verbatim archive, blob c0d94432 equal to e5001b50:AGENTS.md;
      83bea73a trimmed AGENTS.md (deliverables 3, 4, 6, 7 in this repo);
      out of repo, no sha: ~/.claude/CLAUDE.md trimmed 23,445 -> 21,098 bytes (backup
      .bak-2026-09-24, SHA256 A079861D..., new 108F0CF6...), pin-the-defect "Applies to"
      and completion criterion scoped, audit memory reread removed (deliverables 6, 8, 9);
      32d69ac8 coverage review report tracked before any fix (0 blockers, 14 minor);
      cde4a01b the 11 in-repo restores (A1-A6, A8, C1-C4); out of repo: R1 in global §12
      (now F464F44B, 21,189 bytes) and the skill (now 5C6E8630), R2 in the audit memory;
      A3 lesson in tasks/lessons.md, committed with this block;
      341874b0 PYTHONPATH=src in AGENTS.md's two bare pytest commands (review A9);
      28888fbf DE-77 opened, the deferred cost-and-quality evaluation
NEXT: none in this task. DE-77 fires after seven days on the trimmed files, one high-tier
      plan and one council run. Changed agent definitions: check the Agent list shows the
      new description before dispatching one (A3).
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

- 2026-09-24T07:34Z: the coverage review returned. No blocker; no wrong command, path or number;
  all 87 numbers in the new `AGENTS.md` appear in the archive. 12 minor losses and 2 unsupported
  rules (R1, R2). A7 needed nothing because global §2 and §6 carry those clauses.
- Restored every finding. Two departures from the report's suggested text, both on evidence:
  - A3: the report said a new or edited file takes effect only in a new session. Later in this
    session the Agent list showed the new `opus-planner` description and both new agents with no
    restart, so the rule says to check the listed description rather than to restart.
  - A8, the names-only env compare: the archived command printed `KEY=value`; the restore keeps
    only the key.
- Vale on the four changed tier C files: 0 alerts on changed lines. The two planner bodies still
  differ only in frontmatter, first line and tier section (12 differing lines, as before).
