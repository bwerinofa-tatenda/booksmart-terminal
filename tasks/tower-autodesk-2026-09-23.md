# Tower's two desks and the automated desk: design discovery, 2026-09-23

## STATUS

- **STATUS:** IN PROGRESS, discovery. The first five legs, and the fork each started, were all
  stopped by the account usage limit at about 10:39Z. All five legs are re-dispatched fresh (NEXT).
  No design written yet.
- **LAST UPDATED:** 2026-09-23T13:09:06Z. Re-dispatch 2 is RUNNING: all five legs launched from
  `cf56b9b4` just before this stamp, and `-b6`, `-4a` and `-cd` messaged (`-b6` with an idle
  notice requested).
- **DONE:**
  - The operator's message recorded in `tasks/operator-rulings.md`, entry "2026-09-23, Tower gets
    two desks", `799ac32b`. The requests to the peer sessions logged, `1a67bb22`.
  - In the commit that carries this block: the logging instruction recorded as a ruling (entry
    "2026-09-23, every dispatched agent logs its own progress from its first step"); the briefs,
    resume procedure and re-dispatch addenda at `tasks/tower-autodesk-2026-09-23/briefs.md`; the
    diagnosis session's answer, `from-signal-diagnosis-session.md`; and what the dead legs left, as
    it stood:
    - `signals-and-edge.md` (leg 2): Parts 1 and 2 written, Part 3 not.
    - `ai-chat-and-procedures.md` (leg 5): sections 0 to 7 and 10 written, 8 partial, 9 not.
    - `forks/feature-inventory-planned-and-in-progress.md` (leg 3's fork): planned features, and
      the D581 finding under OPEN.
    - Legs 1 and 4, and leg 3's own report, left nothing.
  - Re-dispatch 2 returns, each committed as it lands:
    - Leg 5 `ai-chat-and-procedures.md`: COMPLETE at 13:37Z, committed with this line. Findings
      F1 to F8 for the operator are its section 10 (F1 and F2 are `src/` fixes written but not
      applied, F7 is which sizing rule the desk uses, F8 is manual prose).
- **NEXT (re-dispatch 2, about 13:10Z):** five fresh `general-purpose` legs on Opus 5.5, reading
  the commit that carries this block (`git log -1 --format=%h -- tasks/tower-autodesk-2026-09-23.md`),
  no forks and no sub-agents. Each prompt points at `briefs.md`: shared rules, logging clause, its
  leg's brief and its "Re-dispatch 2" addendum. Reports, all in `tasks/tower-autodesk-2026-09-23/`:
  `tower-state-and-impacts.md`, `signals-and-edge.md`, `feature-inventory.md`,
  `data-and-references.md`, `ai-chat-and-procedures.md`. Check what they left with
  `Get-ChildItem tasks/tower-autodesk-2026-09-23 -Recurse`, then read each report's STATUS. A report
  reading complete is done; one still in progress is re-dispatched with the same prompt.
  Peers: `-4a` is the diagnosis session and has answered. `-b6` is the Tower session and answered
  after the re-ask: `from-tower-session.md`, committed with this line; leg 1 was told it landed. `-cd` owes the sha of
  `docs/trader-corpus-specialist-flags-2026-09.md`, which was not on disk at 13:06Z.
  The first dispatch, kept for the record: five legs from HEAD `028df6e5`, all `general-purpose` on
  Opus, read-only except their own report, writing to `tasks/tower-autodesk-2026-09-23/`.
  1. `tower-state-and-impacts.md`: Tower's current tab map and status, and every planned or
     in-flight piece of work that changes what it shows.
  2. `signals-and-edge.md`: the signal pipeline as built, everything measured about edge, and the
     operator's context/positioning/trigger ideas mapped onto what exists, incl. the code
     definition of "rewarded" delta.
  3. `feature-inventory.md`: every computed feature, specialist and state, live, degraded, held or
     planned, and where each is consumed.
  4. `data-and-references.md`: every stored table with caveats, and every existing reference
     document with an accuracy check and what could be generated from code.
  5. `ai-chat-and-procedures.md`: every LLM surface today, what a trade-idea second opinion would
     need, and what exists in the manuals for setups, checklists, journaling and review.
  Also asked, at the operator's suggestion: the two peer sessions that hold context not on disk.
  One message went to each of the three live peers (`booksmart-terminal-b6`, `-4a`, `-cd`),
  since which is which was unknown. The Tower/intel app session is asked to write
  `from-tower-session.md`, the signal accuracy diagnosis session `from-signal-diagnosis-session.md`,
  both in the same directory, uncommitted, with a one-line reply when done; the third peer replies
  with what it is. Same `Get-ChildItem` shows whether they landed. `-cd` answered: it is the VP
  specialist upgrade session, and points to `docs/trader-corpus-specialist-flags-2026-09.md`, a
  register of the trade concepts in 1,357 chart images from one professional ES trader, with
  counts, precision and what the code does today. Not committed yet; it will send the sha. Read it
  for the trigger list once it lands. So the Tower and diagnosis sessions are `-b6` and `-4a`.
  When all of these land: synthesise into section 2 below (a design proposal with options and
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
