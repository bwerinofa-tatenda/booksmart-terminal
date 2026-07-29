---
name: diagnose
description: Diagnosis gate for anything broken, wrong, missing, slow, silent, or behaving unexpectedly — including live-system questions whose answer is a measurement rather than a crash. Use when the user reports something failing/stuck/dark/wrong, asks why a number looks off, or says diagnose, debug, investigate, or root-cause.
---

# Diagnose

Adapted from Matt Pocock's `diagnosing-bugs`. Two additions carry the weight here: a **measurement**
branch, because most questions on this system are "this number has looked wrong for 14 hours" rather
than "this throws"; and **the control**, because the expensive errors here have not been sloppy — they
have been well-reasoned, tested, reviewed diagnoses of the *wrong mechanism*.

The cost this exists to prevent is **re-rooting**. #68/M1 was re-rooted three times. A written-up root
cause died on a single control check. Six of seven errors in one session were checkable and unchecked.

## Phase 1 — Build the probe

**This is the skill; everything after it is mechanical.** A probe is one command that returns a verdict
on *this* question. With one, hypotheses get tested. Without one, reading code yields a theory, and a
theory that feels complete is exactly what gets shipped and later re-rooted.

Spend disproportionate effort here. Take the branch that matches the question.

### Red branch — it throws, crashes, hangs, or returns a wrong value

The probe goes **red** now and green once fixed. In rough order of preference: a failing test at
whatever seam reaches it; a CLI invocation against a fixture, diffed against known-good output; a
replayed captured payload driven through the code path in isolation; a throwaway harness booting the
one service involved; a loop of 1000 inputs when the symptom is "sometimes wrong".

### Measurement branch — it is dark, silent, stuck, drifting, or "always X"

Nothing can be made to go red: the system is running and the question is whether its behaviour is
*correct*. The probe returns **a number, printed next to the number you predicted**. Recomputation
over stored history, a counted log query, a resolved-config dump, a frequency table.

**State the prediction before running it.** A number with no prior prediction confirms whatever you
already believed — that is the measurement branch's version of a tautological test.

Worked example: "5m is always BALANCED" became a recomputation over 120 days of `minute_bars`
reproducing the provider's own semantics, predicted at "if the ladder is fine, the bottom bucket holds
well under 90%", measured at 96.1–96.9%.

### When the probe is blocked

Some probes cannot run here: production DB reads via `psql`, `deploy.ps1`, and `schtasks` are refused
by the permission layer. When the natural probe is blocked, **say so and name the blocked command**,
then either find a reachable substitute that answers the same question (container logs, a `docker exec`
against the app's own code, stored history rather than live state) or hand the command to the operator.

Substituting inference for a blocked measurement, silently, is how an unverified hypothesis enters the
record looking verified — see #133.

### Completion criterion

Phase 1 is done when you can name **one command you have already run**, paste its invocation and its
output, and it is:

- **Pointed** — it exercises the actual path and reports the operator's exact symptom, so it can
  distinguish this cause from its neighbours. Not "it runs without erroring".
- **Deterministic** — same verdict every run. Pin the clock, seed the RNG, freeze the window.
- **Cheap enough to repeat** — you will run it once per hypothesis.

Reading code to build a theory before this command exists is the failure this skill prevents.

## Phase 2 — Check the premise

Before hypothesising about the code, confirm you are reasoning about **what is actually running**.
Premise errors survive review because everything downstream of them is internally consistent.

- **Config ships on a container restart; code needs the deploy.** `./config:/app/config` is a bind
  mount on all three product services. "The fix is not live yet" is wrong for any template or profile
  change the moment a container has restarted. Check the container's start time against the edit.
- **Resolve values from the running process, not from a file.** ES and NQ read `{es,nq}-draft.yaml`;
  the `-default.yaml` files are the prompt builder's. A config edit that targets the wrong file ships
  inert and reads as a failed hypothesis.
- **Trust a log line's message, not its attribution.** A chain can report the *first* leg's error as
  the cause of the *last* leg's failure — every specialist DEFER currently blames DeepSeek for an
  OpenRouter rate-limit. Confirm the named component is the one that failed.

## Phase 3 — Hypothesise, then run the control

Generate **3–5 ranked hypotheses before testing any of them.** One hypothesis anchors: the first
plausible story becomes the story, and the probe gets pointed at confirming it.

Each must be falsifiable — state the prediction: *if X is the cause, then changing Y makes the symptom
go away, and Z would show N instead of M.* A hypothesis with no prediction is a vibe; sharpen or drop it.

**Then run the control.** For the leading hypothesis, ask: **does the healthy case also have the alleged
cause?** If GC works and ES does not, and the cause you have named is present in GC too, it is not the
cause. This single check killed a fully written-up root cause (B02 killzones — GC's template omits them
as well) and costs one command.

Show the ranked list to the operator before testing. They re-rank instantly from knowledge you do not
have ("we restarted that container last night"). Proceed with your own ranking if they are away.

## Phase 4 — Instrument

One probe per prediction, one variable at a time. Prefer inspecting live state over adding logs; prefer
targeted logs at the boundary that separates two hypotheses over broad logging.

Tag every temporary log with a unique marker such as `[DBG-a4f2]`, so cleanup is one grep.

## Phase 5 — Fix, and pin it

Write the regression test before the fix, at a seam that exercises the **real** pattern as it occurs at
the call site. Follow `pin-the-defect` for what makes that test worth keeping — in particular, mutate
the fix afterwards and confirm the new test is what fails.

If no honest seam exists, **that is itself the finding**: record it rather than writing a shallow test
that gives false confidence.

For a measurement-branch finding, the equivalent of the regression test is the probe itself: record the
command and its numbers in the decision log, so the next session re-measures instead of re-arguing.

## Phase 6 — Close

- Re-run the Phase 1 probe against the original, un-minimised scenario.
- Remove tagged instrumentation (`grep` the marker) and delete throwaway harnesses.
- State the hypothesis that proved correct **and the ones that did not**, in the commit or the decision
  log. A ruled-out cause is worth as much as the found one; it is what stops the next session
  re-opening it.
- Ask what would have prevented this. If the answer is structural — no seam, an unobservable label, a
  log that misattributes — file it rather than fixing it now.
