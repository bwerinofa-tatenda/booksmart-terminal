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
did not reach, and it is a defect in a test the plan tells the implementer to paste verbatim. It was
**unverified** when this document was committed raw at `1386ff94`, because the leg died before
writing an anchor for it.

---

## ✅ C6 VERIFIED by the adjudicating session, 2026-09-09, and it is a BLOCKER

The paragraph above said the arm "passes for the wrong reason". **That was my guess and it is
wrong; the arm FAILS, permanently.** Left standing so the error is legible. Codex's own wording was
exactly right and mine was the loose restatement.

**The anchors.**

- The gate is `_low_tier_broadcast_suppressed` (`src/booksmart/main.py:805-819`). Its return is a
  **conjunction of two conditions**: `str(signal.get("confidence", "")).upper() == "LOW"` **and**
  `bool(signal.get("confidence_explicit"))` (`:816-819`).
- The plan's test helper `_signal()` (plan `532d8516` line 1984-1993) builds a seven-key dict:
  `id`, `instrument`, `signal_type`, `confidence`, `ai_provider`, `entry_price`, `timestamp`.
  **There is no `confidence_explicit` key and no parameter that could add one.**
- T3 arm 6, `test_a_low_tier_later_loop_signal_is_withheld_by_the_low_gate` (plan line 2090-2099),
  calls `_signal("T3-6", offset_seconds=1800, confidence="LOW")` and asserts
  `outcome == "withheld_low"` and `recorder.sent == []`.

**The failure.** `signal.get("confidence_explicit")` returns `None`, `bool(None)` is `False`, so the
conjunction is `False`, so the gate does not fire, so `_persist_and_deliver_live_signal` returns
`"delivered"` and the recorder holds one send. Both asserts fail. **This arm is red at step 5 and
still red after step 6, because nothing in step 6 touches the LOW gate.** Green never arrives.

🔑 **Why this is a blocker rather than a typo, and it is the plan's own worst-case shape.** The plan
tabulates arm 6's expected red as an artifact of the rule not being implemented yet. It is not. The
implementer reaches step 6, implements the rule exactly as written, sees arm 6 still failing, and
STOP S4 tells it "a red test fails for a reason other than the one tabulated: fix the test, not the
plan". The correct fix is to add `confidence_explicit=True` to the helper call, which requires the
implementer to first discover that the LOW gate is a two-condition conjunction, reading a function
the plan never quotes. **That is precisely the judgement call rev 2 exists to eliminate**, handed to
the weakest implementer at the point where the plan has told it the fault is its own.

⚠️ **This also sharpens the Fable leg's M1 rather than duplicating it.** M1 correctly says arm 6
fails on the `outcome ==` assert rather than on the recorder assert the table names, and it treats
that as a mislabeled red. **Both legs are looking at the same assert and only one of them noticed
that it never goes green.** M1's fix, rewriting the expected-red table per arm, would leave the
defect in place and make it harder to spot, because the table would then document the failure as
expected.

**Fix.** Give `_signal()` a `confidence_explicit` parameter defaulting to `False` and pass
`confidence_explicit=True` in arm 6, or add the key unconditionally where `confidence == "LOW"`.
Then quote `_low_tier_broadcast_suppressed`'s two-condition return in §2 as a premise row, because
no row currently carries it: P19 covers the **ping** gate
(`_signal_update_broadcast_suppressed`, `main.py:822-832`), which checks `confidence` alone and does
**not** read `confidence_explicit`. Two different functions, one letter apart in the reading, and
the plan documents the one arm 6 does not use.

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
