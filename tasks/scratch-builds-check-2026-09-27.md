# Plans that built their code while planning, 2026-09-27

Asked by the operator on 2026-09-27 (`tasks/operator-rulings.md`, "Tower keeps the planner's
scratch builds and implements through U17"): which other plans took Tower's approach, where the
planner applies the plan's own edits to a scratch copy to measure them, so that the code exists
before implementation starts and a leg then builds it again.

## Method

- Grep over `tasks/` for `dry run`, `scratch` (copy, branch, repo, worktree), `rehears`,
  `git archive`, `sandbox` and `byte for byte`, then reading each hit in context. A hit counts only
  where the plan's own edits were applied to a copy, not where a scratch file ran a query or a
  probe.
- Each plan's STATUS, and `tasks/priority-order-2026-09-25.md`, for whether it's built yet.
- The session scratchpads under `%TEMP%\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\`
  for the copies the plans name, run at about 05:58Z.

A zero from the grep isn't proof that a plan didn't do it; the plans with no hit were read at their
STATUS and premise tables only.

## Findings

| Plan (priority row) | What was built while planning | Where it is now | Built for real yet? | What it saves |
|---|---|---|---|---|
| Tower (18) | U01 to U16, each built twice by the planner, as commits | Scratch repo `338c365c-.../scratchpad/towerdry`, branch `run3-u16` at `3af8896` | No | Being ported now instead of re-implemented (`tasks/tower-port-2026-09-27.md`) |
| Walk-forward tuner (15) | The prefactor and the whole tuner module with its tests; the plan also carries every file byte for byte, extracted by its own `tuner_extract.py` | Scratch repo `35333c95-.../scratchpad/wf`: `79f3f68 scratch: prefactor and tuner` on `784e928`, the first screen at `15412d95` | No; revision 2 is required first, because the first screen changed after `15412d95` | Revision 2 can update that commit and ship it, rather than write a brief for a leg to rebuild it. The port then needs the first screen's changes, which the revision measures anyway |
| Feed-age gate (3) | Steps 1 to 4 applied with their exact text, 14 passed, 20 of 20 mutants killed (the plan's W19) | `2a305b44-.../scratchpad/fag-sbx`, a `git archive ed356e52` copy with the final state only, not a git repo | No; its dispatch was the NEXT at 05:55Z | Little. The copy holds the end state, not the four red and green commits, and `main.py` has moved since `ed356e52`. The Steps' FIND blocks are exact, so applying them by script is the same work as the leg |
| Options fixes B (5) | B8's 27 FIND blocks and 8 mutants in a copy of `412d7e88` (2026-09-20); S8q's 14 FINDs in the worktree `bs-pcred` at `78398e71` | `bs-pcred` exists; the 09-20 copy wasn't found | S1 to S8 are committed; leg 2 (S8q, S9 to S16) was dispatched at about 05:34Z | Nothing now; leg 2 is already running |
| Plan geometry (6) | Steps built in a scratch worktree; the legs then rebuilt them, and "each commit's tree equals its scratch twin's" | Branch `geometry-floor`, done | Yes | Nothing left; this is the same double build, already paid |
| Options fixes A (4), first screen, edge screen, platform freeze fix, BA fade, work convergence | Each measured its steps on a copy while planning | Built and merged or on their branches | Yes | Nothing left |

**No build while planning** (their scratch hits are queries, probes or a simulated rule): divergence
gate (8), placement path (9), range presets (10), resting column (11), edge confirmation (13), VP
upgrade (16), candlestick specialist (17). Replay view (12) and BOOK-1 route A (14) have no plan
yet. These cost a normal implementation.

## Update, 2026-09-27T10:41Z

Read from each plan's STATUS. No plan has an unused scratch build left:

- **Walk-forward tuner:** took the saving. Revision 2 shipped the scratch build as the
  implementation (`5a74b1f1`, port logged `ed8a6a12`), and review round 1's fixes are being ported
  onto `tuner`.
- **Feed-age gate:** built by its leg on `feed-age` and verified (`362fea40`, D605), as the table
  expected.
- **Options fixes B:** S1 to S18 done on `options-fixes` at `3a42646f`.
- **Tower:** U01 to U16 ported, U17 built; paused before the U18 fix brief.

So the saving is now only available to plans that haven't been written yet, if their planners
commit the measured copy as the branch.

## The pattern, for the plans still to be written

The double build comes from a planning rule that a brief is ready only when its edits have been
applied and measured, which is right, followed by a separate leg that builds the same edits again.
The cheaper shape keeps the measuring and drops the rebuild: the planner's measured copy is
committed as the red and green commits on a real branch cut from `main`, and implementation becomes
a port, the checks, and the review. `tasks/lessons.md`, 2026-09-27, has the rule and the tell.
