# O4 plan rev 2 review, Codex leg, 2026-09-08: PARTIAL, salvaged from a killed run

⚠️ **This is NOT a completed review, and it must not be adjudicated as one.** The leg died on an
OpenAI usage limit before it wrote a single line of its report. Everything below is salvaged from
the run's transcript, which is the only place it ever existed.

| field | value |
|---|---|
| model | `gpt-6-astra`, `model_reasoning_effort=xhigh`, `--sandbox read-only` |
| subject | `tasks/o4-reemission-split-plan.md` at `532d8516` |
| dispatched | 2026-09-08, plain `codex exec` backgrounded from PowerShell |
| died | exit 1, `You've hit your usage limit ... try again at 11:20 PM` |
| tokens spent | 179,168 |
| report written | **none.** The `-o` path was never created |
| transcript | 8,634 lines, preserved at `scratchpad/codex-leg-b-transcript-2026-09-08.txt` |
| salvage | four progress summaries the CLI printed between tool calls |

**Why nothing survived the normal way.** `codex exec -o <path>` writes the report from the final
message, so a run that dies before its final message writes nothing at all. The concurrent Fable
leg died the same way, on a session limit, and lost nothing, because it was writing its findings
into a tracked file as it confirmed them and its report carried a STATUS block from the first
write. That difference is the whole lesson and it is recorded in `tasks/lessons.md`, 2026-09-08.

---

## What the leg had established when it died

Four progress summaries, quoted verbatim from the transcript. Each is Codex's own words, printed
between tool calls, so they are claims it had reached rather than a report it had written. **None
carries the evidence a finding needs**; the anchor reads that back them are in the transcript.

**1.** *"The plan still contains two internal conflicts: success criterion 5 requires a marker on
the live WebSocket frame that O4-6 says cannot carry it, and P86 cites rev 1 meanings for P30/P40
despite the quarantine. I'm now checking whether the paste code and tests expose further failures,
including the claimed one-directional lifecycle race."*

**2.** *"A search required by the repository's diagnosis procedure unexpectedly returned one
candidate-findings line from the concurrent Fable report. I'll exclude that file from further
searches and ground each finding in this plan, fixed-revision code, or an executable probe. I'm
also applying the repository's test-review and request-trace procedures."*

**3.** *"An in-memory probe of the exact `directive_run_start` code returned `None` for a lone
directive, although T0 requires that row's timestamp. The control with a different-bias predecessor
returned the correct run start. I'm checking the test harness and commit gates next to distinguish
plan defects from environment failures."*

**4.** *"The literal paste tests confirm two more failures: T3's LOW case lacks
`confidence_explicit=True`, so the unchanged LOW gate delivers it; and all five T4 arms pass with
M8 applied because none calls `get_tracked_signal`. The step-1 extraction also leaves an unused
`_save_signal` import that ruff rejects. I'm finishing the lifecycle and deployment checks."*

---

## The findings those summaries name, against the Fable leg

Read the convergence column carefully: these two legs were blind to each other except for the one
leak recorded below, so agreement is worth something and disagreement is worth more.

| # | Codex claim | Fable finding | convergent |
|---|---|---|---|
| C1 | criterion 5 needs a live `SIGNAL_CREATED` marker that O4-6 says the frame cannot carry | B4, same conflict, with the serializer anchors | yes, independently |
| C2 | P86 cites rev 1 meanings for P30/P40 despite the §2Z quarantine | M3, same row, plus the §5.3 P69 miscitation | yes, independently |
| C3 | `directive_run_start` returns `None` for a lone directive although T0 requires that row's timestamp | M4, reached from the SQL's `LAG` definition rather than from a probe | yes, by a different route |
| C4 | all five T4 arms pass with M8 applied because none calls `get_tracked_signal` | B3, same mechanism, plus the observation that nothing pins step 6d | yes, independently |
| C5 | step 1's extraction leaves an unused `_save_signal` import that ruff rejects | M2, same import, plus the hook-refuses-the-first-commit consequence | yes, independently |
| **C6** | **T3's LOW case lacks `confidence_explicit=True`, so the unchanged LOW gate delivers it** | **nothing** | **NO. Unique to this leg** |

🔑 **C6 is the reason this salvage was worth doing.** It is the only claim here that the Fable leg
did not reach, it is a defect in a test the plan tells the implementer to paste verbatim, and its
shape is the one a weak implementer cannot recover from: the arm passes for the wrong reason, so
the suite is green and the gate it was written to pin is not pinned. It is **unverified** by me and
carries no anchor, because the leg died before writing one. **Verify it before it is adjudicated,
and do not let it into a rev 3 on this document's authority.**

---

## The blindness leak, recorded rather than waved off

Summary 2 is the leg reporting, unprompted, that a required search returned **one candidate-findings
line from the concurrent Fable report**. `docs/o4-plan-rev2-review-fable-2026-09-08.md` was being
written into the working tree while this leg was grepping it, and `diagnose` Phase 0 requires a grep
over `tasks/` and `docs/` for the symptom's own identifier, so the collision is structural rather
than bad luck: **any leg that follows this repo's own diagnosis procedure will read the other leg's
report if it is sitting in `docs/` unfinished.**

The leg excluded the file and said so, which is the right response and is why this is a leak rather
than a contamination. But the independence of C1 to C5 above cannot be claimed as absolutely as it
would be if the leak had not happened, and stating that is cheaper than pretending the council was
clean. The fix for the next leg is to name the other leg's report path and forbid reading it, which
costs one sentence in the brief.

---

## What this leg did NOT do

Named so that no later run assumes otherwise.

- It wrote no report and reached no verdict. There is no accept, reject or count of findings.
- It never got to §5.4 rollback, step 11's deploy, or §0's implementer contract, which were the
  fourth and fifth items in its brief. Summary 4 says it was "finishing the lifecycle and
  deployment checks" when it died.
- It ran probes whose output is in the transcript and nowhere else, and this document does not
  reproduce them. C6 in particular is a bare claim here.
- Nothing here has been re-verified by the adjudicating session. The convergence table is a
  comparison of claims, not a confirmation of either side.
