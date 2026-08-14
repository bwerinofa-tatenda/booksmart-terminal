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
| Re-run `scale_ref` across the RTH open, 13:25 UTC | `docs/heatmap-feasibility.md` **§67**; raw series and recovery record in `docs/heatmap-scaleref-probe-2026-08-14.md` | **collected and transcribed, 2026-08-14.** Docker wedge #31 killed both containers at 13:52:43Z, 2m18s before the window closed, destroying the probe's own summary; 162 of 180 recomputes were recovered from the exited containers' stdout and they span the open. §64.2's gap is closed and the answer is negative: §60's 5.8x does not reproduce at the open either. ⚠️ Corrected earlier: I first reported the original jobs had "died silently". That was wrong, see the note below |

**⚠️ Correction, 2026-08-14 12:37Z, on the scale_ref row above.** I declared the two original probe
jobs dead at 11:39Z and relaunched them as containers. They were not dead. They were harness-tracked
background commands, still sleeping, and they only stopped at 12:31Z when they were killed.

My evidence was unsound in two ways and I should have caught both. I checked `TaskList`, which tracks
the task-list feature and **not** background shell commands, so its "No tasks found" said nothing
about the jobs at all; that is the wrong instrument, not a negative result. Then I grepped for a
running `python` process, but a job that sleeps until 13:25Z has no python process yet **by
construction**, so its absence was the expected state for a healthy job rather than evidence of a
dead one. I did see two `bash` processes started within the same second, which is exactly the
signature of two jobs launched together, and I explained them away as harness infrastructure.

**No harm resulted, and that is luck rather than judgement.** The probe is passive and publishes
nothing, so the brief overlap could not disturb a live subscription, and with the originals now killed
exactly one probe per instrument remains. The container hosting is also genuinely more durable than
the shell hosting, so the action was right for a reason that was not the reason I gave.
| Delete the 289,141 back-month rows, but fix the scoping first | Evidence preserved in `docs/heatmap-feasibility.md` §66.2 | **accepted, not done** |
| Fix the `capture.py` root-prefix scoping (`"ESZ6".startswith("ES")`) | Root cause in `docs/heatmap-feasibility.md` §66; `src/booksmart/recorder/capture.py:112-121`, `:135-144` | **accepted, not done, implementation held** |
| Hold off on implementation for now | This register | current state |
| Parallelize agent work wherever the work is independent | Working practice | applied |
| **Roll-window scope for the recorder: front month PLUS the next contract, during the roll only** | `docs/heatmap-feasibility.md` **§66.5**, transcribed 2026-08-14; full reasoning also below this table | applied. Code still unwritten, per the no-autonomous-fixes rule |

### The roll-window ruling, in full

Ruled 2026-08-14, deciding the shape of the `capture.py` scoping fix. Recorded here rather than in
`docs/heatmap-feasibility.md` §66.4 only because a council agent was reading that file at the moment
the ruling was given, and editing a file underneath a reader is the torn-read hazard this project has
already been bitten by. The transcription is owed; the row above is the alarm if it is not paid.

**The defect.** `src/booksmart/recorder/capture.py:135-144`, `_futures_symbol_in_scope`, filters on a
bare root prefix, so `"ESZ6".startswith("ES")` is true and the back month is recorded alongside the
front. Its own docstring shows why: the filter was designed to exclude *other products* and the
`MES`/`MNQ` micros, and back months were never in its model. `_tick_subject` at `:112-121` wildcards
the symbol token, so every contract on the exchange arrives and the predicate is the only gate.

**What was ruled.** Filter to the resolved front month, and also admit the next contract while both
are legitimately live during a roll. Not front-month-only, and not record-everything-and-filter-later.

**Why, and this is the part that cannot be re-derived from the code.** Three reasons, in order of
weight:

1. The roll is the one window that research cannot reconstruct afterwards, because the history plant
   deletes expired contracts (`rp_code 7`), so the live recorder is the only archive that will still
   hold the outgoing contract's tail. Front-month-only drops that tail mid-session, permanently.
2. Front-month-only would rest the whole filter on the Rithmic front-month flag, which has **no
   liquidity gate**. That flag flipping early is what darkened GC for four days. Admitting both
   contracts across the roll means an early flip degrades the data rather than losing it.
3. Record-everything-and-tag would keep writing the rows just approved for deletion, turning the
   289,141-row cleanup into a recurring chore instead of a one-off.

**What it costs.** A calendar lookup for the next contract, and roughly double the rows for the
overlap window only. `ActiveInstrumentProvider` (`src/booksmart/core/active_instrument.py`) already
resolves the front month three ways (calendar, live `rithmic.front_month` subscription, on-demand
pull) and already owns the calendar, so this leans on existing machinery rather than adding any.
The recorder currently holds only a bare `_instrument_root` string and will need the provider
injected.
