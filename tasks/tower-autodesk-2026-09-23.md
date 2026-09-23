# Tower's two desks and the automated desk: design discovery, 2026-09-23

## STATUS

- **STATUS:** IN PROGRESS, discovery. The account usage limit has stopped two dispatch rounds, at
  about 10:39Z and between about 13:41Z and 14:08Z. Legs 1, 4 and 5 are complete; legs 2 and 3
  are running (re-dispatch 3, NEXT). No design written yet.
- **LAST UPDATED:** 2026-09-23T18:38:39Z. Leg 4 complete. Legs 2 and 3 are RUNNING from
  `1f868eb3`, launched at about 18:10Z.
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
  - `1f868eb3`: what re-dispatch 2's legs 1 to 4 left when the limit stopped them, and the
    "Re-dispatch 3" section of `briefs.md`.
    - `tower-state-and-impacts.md` (leg 1): PART 1 written; PARTS 2 and 3 not.
    - `signals-and-edge.md` (leg 2): Part 1 written, Part 2 a draft, Part 3 not.
    - `feature-inventory.md` (leg 3): sections 1 to 7 written, 8 started, 9 to 13 not.
    - `data-and-references.md` (leg 4): its measurements recorded; Parts 1 and 2 not written.
  - `ca0e9c85`: the re-ask for the corpus register logged.
  - `4954f99e`:
    - Leg 1, `tower-state-and-impacts.md`, COMPLETE at 18:25:36Z: PARTS 1 to 3 and a summary, with
      21 impact rows (A to U) against `1f868eb3`.
    - Its row A, measured by this session at 18:26Z, because the leg had no database route. No
      signal has carried a `placement_path` since 2026-08-04T12:41:44Z. Since 2026-09-01 the count
      is 0 of 237, of which 147 are mech. The instrument can see one: 27 of 636 signals carried it
      between 2026-07-20 and that date, which was the LLM era, when the model wrote an `ENTRY ZONE:`
      line. The path rides `signals.payload` (`signals/path_metrics.py:13-14`), so
      `payload ? 'placement_path'` is the right test. The query was row A's own, with a per-product
      split. So leg 1's reading stands: PERF's outcome KPIs have no mech population today. This
      qualifies `signals-and-edge.md:289`.
  - In the commit that carries this block: leg 4, `data-and-references.md`, COMPLETE at
    18:34:27Z. Part 1 is the data inventory (29 tables in 22 rows, the six caveats with evidence),
    Part 2 the reference-doc evidence (2.3 one against three, 2.4 generated against hand-written).
    Three findings the design uses:
    - All 15,528 mech findings since 2026-08-05T07:24Z carry a null `trajectory`
      (`ai/mech_dimensions.py:94`, `:121`), and none of the 5,139 LLM findings do, so SPECS'
      trajectory field has had no data since the mech switch.
    - The 92 EP signals carry no stop, targets or events. Outcomes exist only for mech/AI signals:
      538 events on 294 of 538.
    - The weekly plain-table prune did not run at Sun 2026-09-20T02:15Z (no heartbeat for at
      least 14 hours around the slot; cause not diagnosed). Refuting check after Sun 09-27 02:15Z:
      `select count(*) from booksmart_data.staging_signals` returns 0.
- **NEXT (re-dispatch 3, about 18:10Z):** four fresh `general-purpose` legs on Opus 5.5, reading
  `1f868eb3`, no forks and no sub-agents. Legs 1 and 4 are back; legs 2 (`a12aceb97b33e01c3`)
  and 3 (`aa42761f151ba85f0`) are still running. Each prompt points at `briefs.md`: shared rules, logging clause, its
  leg's brief, and its "Re-dispatch 2" and "Re-dispatch 3" addenda (the later wins). Reports, all
  in `tasks/tower-autodesk-2026-09-23/`: `tower-state-and-impacts.md`, `signals-and-edge.md`,
  `feature-inventory.md`, `data-and-references.md`. Check what they left with
  `Get-ChildItem tasks/tower-autodesk-2026-09-23 -Recurse`, then read each report's STATUS. A
  report reading complete is done; one still in progress is re-dispatched with the same prompt.
  Commit each report as it lands.
  Peers: all three have answered. `-4a` (diagnosis) and `-b6` (Tower) wrote the two `from-*.md`
  files, both committed. `-cd` (VP upgrade) built and committed the trader-corpus flag register,
  `docs/trader-corpus-specialist-flags-2026-09.md` at `908df105` (35 flags from 108 concepts over
  1,357 captures of one professional ES trader). Read for the design: sections 1 to 4, 7, 9 to 11,
  and the cards FLOW-1, BOOK-1, DIR-1 to DIR-4 and OPS-1 to OPS-3. Its section 11 maps the Tower
  trigger list onto BOOK-1, DIR-4, FLOW-1 and FLOW-3.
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
    and every plan that holds its deploy on C1 and Q1. The VP session confirmed the finding in the
    message that announced `908df105` (committed 18:23:15Z) and corrected its design and both
    plans at `1225edb5` (18:36:52Z), so the `:233` line no longer stands there. C1 and Q1 are
    still unanswered.
  - Everything in the request below that the operator marked open.

## 1. The request

Recorded verbatim in summary in `tasks/operator-rulings.md`, the 2026-09-23 entry "Tower gets two
desks, and the automated desk's signal work can go first". Items 1 to 9 there are the scope.

## 2. Design proposal

Not written yet.
