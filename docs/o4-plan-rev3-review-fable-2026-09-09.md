# O4 re-emission split plan, rev 3 review, Fable leg

Subject: `tasks/o4-reemission-split-plan.md` at commit `08dd02c4`, read via `git show`.
Leg: one BLIND leg of a two-model council (Opus 5 at `max`, dispatched first; this leg is Fable 5.1
at `xhigh`). Neither leg adjudicates. The dispatching session consolidates both afterwards.
Pass is defined as no BLOCKER and no MAJOR.

```
STATUS: in progress
LAST UPDATED: preflight done, report file created, nothing reviewed yet
TOOLS: Bash is DEAD in both halves (D484 three-part probe, 2026-09-09): the uniquely named
  side-effect file `bashprobe-fable-9f2a7c11.txt` was ABSENT on PowerShell read-back, and
  `git rev-parse HEAD` plus `wc -l AGENTS.md` returned EMPTY through Bash. PowerShell works:
  HEAD=122fc9f9, `git log --oneline -1 08dd02c4` returns the commit line, AGENTS.md is 1,047 lines.
  All shell work runs through PowerShell. Files are read with Read, searched with Grep.
  `git check-ignore -q docs/o4-plan-rev3-review-fable-2026-09-09.md` exits 1 (not ignored).
  Plan file drift: `git log --oneline -1 -- tasks/o4-reemission-split-plan.md` names `21d84ff7`
  ("log the rev 3 review dispatch"), not `d11efcf1`/`08dd02c4` as the brief expected. Reviewing
  `08dd02c4` via `git show` regardless; the delta is checked below.
CHECKED: nothing yet
CONFIRMED: none yet
OUTSTANDING: axis 1 blind cold read of rev 3 (sections 0 to end), then axis 2 closure audit
  against docs/o4-plan-rev2-council-adjudication-2026-09-09.md. Next: extract
  08dd02c4:tasks/o4-reemission-split-plan.md into the scratchpad and Read it in batches.
```

Off-limits paths for this leg, per the brief delta: `docs/o4-plan-rev3-review-opus-2026-09-09.md`
and `docs/o4-plan-rev3-review-codex-2026-09-09.md`. Any grep line from either is discarded and
noted here.

## Axis 1: blind cold read of rev 3

(findings appended as confirmed)

## Axis 2: closure audit against the rev 2 adjudication

(not started; axis 1 is written first)

## Refuted

(none yet)

## Verdict

(pending)
