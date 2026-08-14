# Operator rulings

Every ruling the operator gives in conversation, written down in the turn it is given.

**Why this file exists.** Opened 2026-08-14, after the operator pointed out that two things agreed
in one session were never actioned. Every other durability rule in this project covers something an
*agent* produced: `AGENTS.md` line 17 covers a subagent's gate report, `tasks/lessons.md` covers a
correction, `docs/market-dynamics-ledger.md` covers a measurement, the `Dnnn` decision logs cover an
autonomous decision. Not one covered what the **operator** said. That is the worst gap to have,
because everything else in this repo can be re-derived by reading the repo, and a ruling cannot: no
file explains why the dwell is 100 ms rather than 750 ms except the sentence in which it was ruled.

**The two failure modes it catches**, both measured on this project on 2026-08-14:

- **Never written.** The 100 ms dwell was ruled as item 3 of a five-part message, acknowledged in a
  reply, and recorded in no file. It survived only because a grep for something else tripped over
  its absence six hours later. Nothing would have found it otherwise.
- **Written but orphaned.** The volume-profile direction was ruled and *is* correct in
  `docs/vp-dp-sprint-plan.md:253`. What never happened is the connection: `docs/heatmap-poc-plan.md`
  contained zero references to that plan, in either direction, while both own the same chart gutter.
  A ruling landing in one document is not the same as it being findable from the document that will
  be read when the work starts.

So the load-bearing column is **Landed in**, not the ruling text. An empty or vague destination is
the alarm. The register is the index; the substance belongs in the document that owns the surface.

**The tell to watch for.** Both losses were short items inside long messages. The long items get
long answers, and long answers leave artifacts behind; the short items get one-word answers, and a
one-word answer leaves nothing. The rule that follows is counterintuitive and it is the useful one:
**the shorter the answer, the more likely it needs a file.** "ok", "noted", "yes", "we'll take 100"
are the dangerous replies, not the ones that take a paragraph.

---

## 2026-08-13 to 2026-08-14, heatmap and book-persistence session

| Ruling | Landed in | Status |
| --- | --- | --- |
| Heatmap mounts **behind** the main chart, not in a separate pane | `docs/heatmap-poc-plan.md:116` | applied |
| F12: the heatmap spans the chart's **entire viewable range**, 3 days for now, extensible to 7+ in a later sprint | `docs/heatmap-poc-plan.md:116` | applied |
| Level-of-detail tiering is required, because 3 days at 50 ms is undrawable at any real pixel budget | `docs/heatmap-poc-plan.md` rulings box; `tasks/book-persistence-plan.md` PART A | applied |
| Dwell is **100 ms**, not 750 ms | `docs/heatmap-poc-plan.md` rulings box + the note before the `dwell_ms` line | applied, **and this is the one that was lost**; recorded `af2eb24`, hours after it was ruled |
| Persist the book by doing **both C and A**, not one of them | `tasks/book-persistence-plan.md` (`9f13228`) | applied |
| Volume profile bars are **right-anchored, growing left**; delta sub-band to its left | `docs/vp-dp-sprint-plan.md:253-254` | applied in the VP/DP plan, **orphaned from the heatmap plan** until this session |
| `opus-planner` must be able to edit plans, not only return them | `.claude/agents/opus-planner.md` frontmatter `tools:` | applied |
| `opus-planner` must log progress so an interrupted run resumes seamlessly | `.claude/agents/opus-planner.md` body, STATUS/LAST UPDATED/DECIDED/OPEN block | applied |
| Subagent definitions belong in the repo, tracked and reviewable | `.claude/agents/*.md` (nine files) + `AGENTS.md` line 18 | applied |
| Every review or gate lands in a tracked file before it is acted on | `AGENTS.md` line 17 | applied |
| Run the back-month contamination probe | Stopped at pre-flight, which found a live defect: `docs/heatmap-feasibility.md` §66 | applied |
| Re-run `scale_ref` across the RTH open, 13:25 UTC | Detached containers `scaleref_nq` / `scaleref_gc`; result goes to `docs/heatmap-feasibility.md` | **pending, relaunched.** The first scheduling was a shell-hosted background job and it died silently; found 2026-08-14 11:39Z with no process and no tracked task, 1h46m before it was due to fire. Re-launched as detached Docker containers, which survive a compaction. Collect with `docker logs scaleref_nq` after 13:55Z |
| Delete the 289,141 back-month rows, but fix the scoping first | Evidence preserved in `docs/heatmap-feasibility.md` §66.2 | **accepted, not done** |
| Fix the `capture.py` root-prefix scoping (`"ESZ6".startswith("ES")`) | Root cause in `docs/heatmap-feasibility.md` §66; `src/booksmart/recorder/capture.py:112-121`, `:135-144` | **accepted, not done, implementation held** |
| Hold off on implementation for now | This register | current state |
| Parallelize agent work wherever the work is independent | Working practice | applied |
