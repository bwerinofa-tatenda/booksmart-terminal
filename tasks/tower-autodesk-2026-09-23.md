# Tower's two desks and the automated desk: design discovery, 2026-09-23

## STATUS

- **STATUS:** IN PROGRESS, discovery. The account usage limit has stopped two dispatch rounds, at
  about 10:39Z and between about 13:41Z and 14:08Z. Leg 5 is complete; legs 1 to 4 are
  re-dispatched a third time (NEXT). No design written yet.
- **LAST UPDATED:** 2026-09-23T18:05:25Z. Re-dispatch 3 is RUNNING: legs 1 to 4 launched from the
  commit that carries this block, just after it lands.
- **DONE:**
  - The operator's message recorded in `tasks/operator-rulings.md`, entry "2026-09-23, Tower gets
    two desks", `799ac32b`. The requests to the peer sessions logged, `1a67bb22`.
  - `cf56b9b4`: the logging instruction recorded as a ruling (entry "2026-09-23, every dispatched
    agent logs its own progress from its first step"); the briefs, resume procedure and re-dispatch
    addenda at `tasks/tower-autodesk-2026-09-23/briefs.md`; the diagnosis session's answer,
    `from-signal-diagnosis-session.md`; and what the first round's dead legs left.
  - `c166e03c`: the Tower session's answer, `from-tower-session.md`.
  - `edc5b392`: leg 5, `ai-chat-and-procedures.md`, COMPLETE at 13:37Z. Its section 10 holds
    findings F1 to F8 for the operator (F1 and F2 are `src/` fixes written but not applied, F7 is
    which sizing rule the desk uses, F8 is manual prose).
  - In the commit that carries this block: what re-dispatch 2's legs 1 to 4 left when the limit
    stopped them, and the "Re-dispatch 3" section of `briefs.md`.
    - `tower-state-and-impacts.md` (leg 1): PART 1 written; PARTS 2 and 3 not.
    - `signals-and-edge.md` (leg 2): Part 1 written, Part 2 a draft, Part 3 not.
    - `feature-inventory.md` (leg 3): sections 1 to 7 written, 8 started, 9 to 13 not.
    - `data-and-references.md` (leg 4): its measurements recorded; Parts 1 and 2 not written.
- **NEXT (re-dispatch 3, about 18:10Z):** four fresh `general-purpose` legs on Opus 5.5, reading
  the commit that carries this block (`git log -1 --format=%h -- tasks/tower-autodesk-2026-09-23.md`),
  no forks and no sub-agents. Each prompt points at `briefs.md`: shared rules, logging clause, its
  leg's brief, and its "Re-dispatch 2" and "Re-dispatch 3" addenda (the later wins). Reports, all
  in `tasks/tower-autodesk-2026-09-23/`: `tower-state-and-impacts.md`, `signals-and-edge.md`,
  `feature-inventory.md`, `data-and-references.md`. Check what they left with
  `Get-ChildItem tasks/tower-autodesk-2026-09-23 -Recurse`, then read each report's STATUS. A
  report reading complete is done; one still in progress is re-dispatched with the same prompt.
  Commit each report as it lands.
  Peers: `-4a` (diagnosis) and `-b6` (Tower) have answered, and both answers are committed. `-cd`
  (VP upgrade) owes the sha of `docs/trader-corpus-specialist-flags-2026-09.md`, a register of the
  trade concepts in 1,357 chart images from one professional ES trader. At about 18:08Z it was in
  none of the 9 worktrees and on no branch (`git log --all` over the path is empty), so `-cd` was
  re-asked for its path or its sha. It isn't lost: building it is the VP plan's NEXT
  (`tasks/vp-specialist-upgrade-2026-09-21.md:22`, `:323`). Read it for the trigger list once it
  lands; the design doesn't wait on it.
  When the four legs are complete: synthesise section 2 below (a design proposal with options and
  tradeoffs, and the questions that are the operator's), then stop. No plan for code, no worktree.
- **DECIDED:**
  - This is discovery and design only. A written plan ends the work (ruling 2026-09-22).
  - Product direction, tab names and wording come back to the operator; they are text a human
    reads (AGENTS.md, autonomous-fix bullet).
  - Every agent logs its own STATUS from its first step, the briefs live on disk, and a dead agent
    is re-dispatched fresh, never resumed (ruling 2026-09-23, "every dispatched agent logs its own
    progress").
  - Re-dispatched legs may not fork or start sub-agents. Ten concurrent agents met the usage limit,
    and the scope doesn't need them.
  - Re-dispatch 3 orders each leg's remaining parts by what the design needs first, and has the legs
    cite each other's recorded measurements instead of re-running them, since two rounds met the
    usage limit. Leg 4's own Part 1 keeps its measurement sections as evidence rather than
    rewriting them.
  - The D581 finding below is surfaced, not acted on. Its C1 and Q1 are the operator's (D589), and
    either fix is a deploy: a `config/` edit is live on the next process start, and an `src/` edit
    needs a go in words.
- **OPEN:**
  - 🔴 **D581 went live with nobody deciding it.** Measured 2026-09-23 about 13:05Z: inside all three
    product containers, `load_episodes_config` over the profile's own template returns
    `file_break_accept False`, `fade_promoted_break_accept True`, `weight_break_accept 0.1` (GC off
    `gc-default.yaml`, ES `es-draft.yaml`, NQ `nq-draft.yaml`). The containers were created
    2026-09-23T09:48:25Z, and `git merge-base --is-ancestor d138f098 7d3fe6ae` is true, so the
    narrative task's deploy carried the merge. `tasks/ba-vote-off-2026-09-22.md` STATUS still reads
    "the deploy is held until they answer", and its own replay (`:232-251`) puts the live arm, (b),
    at 324 gate emits against 595 (GC 49 to 3, NQ 87 to 10), scoring -0.30 T3 (z -3.0) against
    -0.01. The 301 emits it removes scored +0.30 (z +3.2, n 270). That plan recommends (a), restore
    filing. Refuting query: the same `load_episodes_config` probe returning `True` in any container.
    Also stale because of it: `docs/vp-upgrade-design-2026-09.md:233` ("on `main` and not deployed"),
    and every plan that holds its deploy on C1 and Q1.
  - Everything in the request below that the operator marked open.

## 1. The request

Recorded verbatim in summary in `tasks/operator-rulings.md`, the 2026-09-23 entry "Tower gets two
desks, and the automated desk's signal work can go first". Items 1 to 9 there are the scope.

## 2. Design proposal

Not written yet.
