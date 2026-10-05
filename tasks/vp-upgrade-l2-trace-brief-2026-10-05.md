# Trace brief: the volume profile upgrade against its request

Written 2026-10-05 for one `opus-code-reviewer` leg. **This pass is the request trace, not the
defect review.** A defect review of the same range is running beside you, so don't repeat it.

## The procedure

Read `C:\Users\Tatenda Bwerinofa\.claude\skills\trace-to-request\SKILL.md` first and follow it.
For this pass it replaces the defect checklist in your own definition: report nothing about
correctness, test strength, or style. The question is whether every changed line traces to
something that was asked for, and whether everything asked for appears.

## The diff

| Item | Value |
| --- | --- |
| Range | `102db4a3...3b514c8d`, 50 commits on branch `vp-upgrade` |
| List it with | `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" diff --stat 102db4a3...3b514c8d` |
| Read files in | `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade`, which sits at `3b514c8d` |
| Don't read | The working copy of `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify`. The defect review applies mutants there, so a file can be wrong for a minute |
| Your report | `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\docs\vp-upgrade-l2-trace-review.md` |

For a hunk's text, write the diff to a file in your scratch directory with
`git diff --output=<file> 102db4a3...3b514c8d -- <path>` and open that file with `Read`.

## The request, most authoritative first

Every path below is in the main tree, `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`.

1. **The operator's words.** `tasks/operator-rulings.md` is the register. Grep it for
   `volume profile`, `vp-upgrade`, and `acceptance`, and read the entries you hit. The words that
   started the runs of 2026-10-05, in order:

   - "ill go with your recommendations: continue"
   - "continue until finish"

   The recommendations those words took are the session's own. They are in
   `tasks/vp-go-live-2026-10-04.md`: the work list, steps 1 to 4, and "Where it stands".
2. **The plan**, `tasks/vp-upgrade-implementation-2026-09-22.md`. Read it by section and not from
   the top: `## CONTRACT` at line 458 (nine deliverables with two withdrawn, eleven checks with one
   withdrawn, and the anti-goals), `## Decisions` at line 621, and under `## Steps` at line 653 the
   legs L1, L2a, L2b, L2c, and L2e, then "Layer 2 runs" and "Layer 2 close". Legs L2d and L2f are
   withdrawn.
3. **The three fix briefs** under `tasks/`: `vp-overflow-exclusion-brief-2026-10-05.md` (leg L2g),
   `vp-phase-wiring-fix-brief-2026-10-05.md` (leg L2h), and
   `vp-r8-standing-fix-brief-2026-10-05.md` (leg L2i).
4. **The decision rows** in `docs/work-inventory.md`. Grep for `D626` and for `vp-upgrade`, and
   read a hit with a `limit` of 10 lines. The file is far too large to open whole.

## Pending, so not missing

- `tasks/vp-acceptance-replay/bar-tier.md`, the fifth phase report of deliverable 7. The phase is
  held behind another session's deploy and runs next.
- Deliverable 9 and check 11, the `Dnnn` row. It's written at the layer 2 close, after the bar
  phase.
- Check 5 at the layer 2 close: the full suite, then ruff. The same hold applies.
- The merge into `main`. It waits for the operator's go.
- Deliverable 2 (S1b). Commit `80928a9b` did it on `main` before the base, so it isn't in the
  range.

Report one of these only if the range shows it can't be delivered as asked.

## Where to slow down

- **Misread** is the list that matters most here. The plan is long, and several decisions were
  read again during the runs; the plan's DECIDED entries dated 2026-10-05 record each of those
  readings as the session's. Where a decision has two honest readings, name both. Then say which
  one shipped. Start with I13 to I15 (the pooling, the share floors, and the verdict cell), I17,
  I20 (what stands at a WAIT), I21 (the bar tier), and D626's exclusion.
- **Unasked** in the script: a flag, a report section, a helper, or a constant that no decision,
  leg, or brief asks for. `--product` and `--out` are the first two to trace.
- **The anti-goals** are part of the request. A hunk that crosses one is a finding even where the
  contract's check 10 prints 0.

## What you may run

The host has 0.3 GB of physical memory free and a production deploy is running. Run `git` read
commands and nothing else: no pytest, no ruff, no script, no docker command, no database read,
and nothing under `frontend/`. Never open `.env.prod` or `.env.staging`. Edit nothing but your
report.

## What comes back

The three lists under their own headings, each finding with the request line quoted and the hunk
as `file:line` at `3b514c8d`. Then the count per list, and one plain sentence on whether the range
delivers what was asked. Label a judgement call as one. Write the report file as you go, status
block first.
