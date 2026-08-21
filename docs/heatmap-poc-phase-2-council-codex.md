# Heatmap POC Phase 2 - council gate, CODEX leg (SALVAGED, PARTIAL)

**Provenance, read off the rollout's own records rather than from what the dispatch asked for:**
model `gpt-5.6-sol`, effort `xhigh`, cwd `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`.
So the leg genuinely ran at the requested tier and there was no silent fallback.

- **Commit under review:** `fa38f5bd`.
- **Scope given:** identical brief to the opus leg, commit range `d5ecba3^..fa38f5bd`, four axes.
- **Rollout:** `~/.codex/sessions/2026/08/21/rollout-2026-08-21T12-32-17-01a023e0-d538-7611-8cf0-b472e50697af.jsonl`
  (1,905,078 bytes, last written 12:58:14).

---

## Read this first: what this document is, and what it is NOT

⚠️ **This leg's detailed report was never written and is LOST. What follows is transcribed from the
fifteen progress messages it emitted between tool calls, which is all that survives.** The verdict
and the finding counts are the leg's own words. The **evidence is not**: the `file:line` citations,
the failure scenarios and the evidence commands existed only inside the report it was blocked from
writing. Nothing here should be cited as though it carried that evidence.

**Why it was blocked, and it is my error rather than the leg's.** The brief said *"Review only. Do
not modify any source file, and do not let Codex apply edits. Use a read-only/suggest mode if the
CLI offers one."* The runtime applied read-only to the **whole filesystem**, which includes
`docs/heatmap-poc-phase-2-council-codex.md`, the artifact the same brief required it to write. Turn
14, verbatim:

> *"The report content is complete, but the required artifact write was rejected by the
> environment's read-only sandbox before any file changed. This is a durability incident under the
> project rule, not a review ambiguity. I'm checking the target once to confirm no partial file
> exists; I will not use a shell write workaround because the task and workspace policy forbid it."*

The leg behaved correctly at every step, including refusing a shell workaround. **The brief was
self-contradictory and I wrote it.** This is the second capability mismatch in this one dispatch,
after `codex:codex-rescue`'s forwarder contract, and both have the same shape: a constraint that
sounded like it bounded one thing while actually bounding a wider one. Recorded in
`tasks/lessons.md`.

🔑 **The fix for next time is one flag, now that the CLI's surface is known:** run
`codex exec -C <dir> -s read-only -o <report path>`, where `-o/--output-last-message` writes the
final message OUTSIDE the sandbox, so a read-only review can still deliver its artifact. The
sandbox modes are `read-only`, `workspace-write` and `danger-full-access`.

**I am the scribe for this leg, not its author.** Everything in the findings table below is the
leg's own claim in its own words. I have added no finding, no citation and no severity it did not
state, and where its evidence is missing I have said so rather than reconstructing it from the opus
leg's report, which would manufacture the agreement a council exists to test.

---

## VERDICT

**REJECT - one blocker.** Turn 15, verbatim and complete:

> *"REJECT - one blocker. The read-only sandbox prevented writing the required report; the target
> file remains absent."*

Counts as the leg stated them at turn 13: **1 blocker, 1 major, 2 minors.**

> *"The report is now converged: one blocker, one major acceptance gap, and two minors. I'm writing
> the pinned-revision evidence artifact now. The blocker is the absent production
> subscriber/consumer composition; the major is the still-unbuilt, still-unrun BENCH 3 gate; the
> minors are post-unsubscribe queued delivery and invalid interval acceptance."*

---

## Findings, transcribed

### BLOCKER. The production browser path has no heat subscriber and no consumer

Turns 6 and 9, verbatim:

> *"A release-blocking seam failure is emerging: the production `WebSocketDataSource` constructs
> `ConnectionManager` without `onHeatFrame`, and revision-wide non-test search finds no
> `HeatMailbox` instance or `HEAT_COLUMN` subscription. The optional callback therefore drops every
> heat message in the shipped browser path. I'm now auditing the tests to identify why their
> end-to-end arm did not exercise that production constructor and to look for additional surviving
> mutations."*

> *"The contract mismatch is now explicit: `HEAT_COLUMN` is absent from the frontend's event-type
> union and every production topic set, not merely absent from one route. That makes the
> subscriber-side gate permanently false in the shipped application. I'm separating this blocking
> composition failure from the smaller server behavior where one already-queued frame can leak
> across a topic replacement."*

Turn 12 adds why the green gates do not clear it:

> *"None of these green gates changes the production-composition blocker, because the current unit
> seam constructs the missing callback itself."*

**This is independent confirmation of the opus leg's B2**, reached from a separate search in a
separate context with no visibility of the other leg. Two additions the opus leg did not state in
these terms: `HEAT_COLUMN` is absent from the frontend's **event-type union** as well as from every
production topic set, and the reason the tests missed it is that **the unit seam constructs the
missing callback itself**.

### MAJOR. BENCH 3 is unbuilt and unrun, and it is the acceptance gate

Turn 10 is the leg's own live-path measurement, and note that it **declined to promote it to a
blocker**:

> *"The live-path benchmark does not prove a failure, but it does show why BENCH 3 is load-bearing:
> the synchronous sample consumed a median 4.8 ms on a 1,310-level book and 14.6 ms on 5,000
> levels, with maxima of 27.2 ms and 44.6 ms respectively. The NQ full-book geometry is still
> unmeasured in the pinned records, so I'm keeping this as an acceptance risk tied to the planned
> post-deploy benchmark, not promoting it into a code blocker without the live control."*

⚠️ **The legs DISAGREE here, and the disagreement is informative rather than a wash.** The opus leg
made the same area its **B1** and measured a **305 ms** maximum inside `_recompute_scale_ref`; this
leg measured a **27.2 ms** maximum on a comparable 1,310-level book and concluded there was no code
blocker. The two are reconcilable: the stall is a spike that only occurs on the 10-second
`_recompute_scale_ref` boundary once the 60 s window has filled with 1,200 entries, so a benchmark
that does not run long enough to reach a recompute never sees it and reports the steady-state cost
honestly. **The lower number is not a refutation of the higher one; it is the same code measured
without the accumulation that causes the fault.** That is worth keeping as a worked example of a
benchmark understating a defect by construction.

### MINOR 1. A queued frame is delivered after HEAT_COLUMN is unsubscribed

Turn 7, verbatim:

> *"The first concrete lifecycle defect is reproducible: a queued BKH2 frame survives replacement of
> the client's topic set and is sent after HEAT_COLUMN has been removed. I'm now checking whether
> any existing arm can kill that behavior and whether the 50 ms sampler guards cover configuration
> boundaries rather than only the intended value."*

**This finding is unique to this leg.** It is not the opus leg's M1, which is a different lifecycle
hole (a client that never sent `subscribe` receiving frames once any other client subscribes). The
leg called it reproducible; its reproduction is in the lost report.

### MINOR 2. The sample interval is unvalidated

Turn 8, verbatim:

> *"The sampler guards are strong for the intended 50 ms cadence, but the setting itself is
> unconstrained and feeds integer division and clock arithmetic directly. I'll treat that as a
> smaller configuration defect unless a safe constructor probe shows it can fail startup."*

Corresponds to the opus leg's N1 (`HEATMAP_SAMPLE_INTERVAL_MS=0` crash-loops at boot) and N2 (an
interval not dividing 1000 corrupts the stored roll-up).

---

## Gates this leg ran, and the two it could not

- **Focused Python phase tests: 59/59 pass. Ruff: pass.** (turn 12)
- **Full Python suite: BLOCKED.** Turn 11: *"pytest's auto-loaded plugin stack requires a writable
  temporary directory; the failure occurs before collection."* It preserved this as a blocked probe
  and retried with third-party autoload disabled rather than reporting a pass it did not have.
- **Frontend vitest: BLOCKED.** Turn 12: *"esbuild cannot traverse the sandbox boundary while
  loading `vitest.config.ts`."* It ran build-mode TypeScript checking and the legacy-client guard
  separately *"so one failure cannot hide the others."*

Both blockages are the same read-only sandbox that lost the report. Neither is evidence about the
code, and the leg was explicit about that rather than letting a blocked probe read as a pass. The
opus leg ran the full suite successfully in a detached worktree (6215 passed / 27 skipped), so
these gates are covered.

---

## What this leg did NOT cover, stated so the gap is not mistaken for a clean bill

- It never reached the opus leg's **B1** (the `_recompute_scale_ref` event-loop stall). Its own
  benchmark touched the same method and read it as steady-state cost only; see the MAJOR above.
- Its **axis-3 mutation work is largely lost.** Turn 6 says it was *"look[ing] for additional
  surviving mutations"* and turn 3 promised *"each test judgment paired with a falsifying
  mutation"*, but no mutation result survives in the commentary beyond the composition finding.
  The opus leg's four named survivors are therefore **uncorroborated** by this leg.
- No `file:line` citation from this leg survives at all.

---

## Counts

**1 blocker, 1 major, 2 minor** - the leg's own numbers at turn 13, not a count of the sections
above. One of the four (MINOR 1) is unique to this leg; the blocker independently confirms the opus
leg's B2; the other two overlap opus N1/N2 and the Step 2.9 area.
