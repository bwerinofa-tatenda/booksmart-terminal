# Gate 7 review: `tasks/book-persistence-plan.md` rev 8

```
STATUS: in progress
LAST UPDATED: Codex leg dispatched and RUNNING; nothing verified yet
SUBJECT: tasks/book-persistence-plan.md at rev 8, unchanged since d19e826 and frozen
PINNED AT: 0fd04f9
LEGS: <opus: SEE THE DEGRADATION NOTE BELOW, this leg is NOT independent>
      <codex: DISPATCHED, gpt-5.6-sol at xhigh, read-only>
      <codex job: task-msuq9f60-nfsi5b, Codex session 01a006bf-a025-7972-95c7-ac88c124c64b>
      <codex scratch: C:\Users\Tatenda Bwerinofa\.claude\jobs\09cd7c48\tmp\codex_leg_raw.txt
       holds 16,227 bytes of PARTIAL transcript from the killed foreground pipe. It is NOT the
       leg. The leg comes from `codex-companion.mjs result task-msuq9f60-nfsi5b`.>
CONFIRMED: none yet
OUTSTANDING: everything. Next action is
             `node "C:/Users/Tatenda Bwerinofa/.claude/plugins/cache/openai-codex/codex/1.0.4/scripts/codex-companion.mjs" result task-msuq9f60-nfsi5b`
             then APPEND ITS RAW OUTPUT TO THIS FILE VERBATIM BEFORE VERIFYING ANY FINDING.
```

## ⚠️ This gate is DEGRADED, and the degradation is recorded before any finding

**Gate 7 was first dispatched as the two-model council (`opus-reviewer`) at commit `d19e826` and it
DIED.** The Claude weekly limit was reached mid-run (`resets Aug 19, 11pm Africa/Harare`). Its own
last line said *"The Codex leg returned. Now verifying its findings against source rather than
accepting them."*, so a full Codex review was produced, was paid for, and **was lost**: the report
path did not exist and the agent transcript on disk is 0 bytes. That is a lost artifact, and it is
escalated here rather than silently repeated.

**What the loss cost, precisely.** `opus-reviewer`'s own durability protocol says to create this
file as a near-empty skeleton *before investigating anything*, and to append the Codex leg's raw
output verbatim *before verifying the first finding*. The dead run did neither. The rule exists
exactly for what happened, so this file is created first this time.

**Two things about this run are weaker than a council and must be read with every verdict below.**

1. **There is no independent Opus leg.** The Claude weekly limit means no second Opus context can be
   spawned. The Opus work here is done by the same session that WROTE rev 8. That is self-review,
   and self-review is precisely what gates 5 and 6 caught twice: their third axis, "is the sweep
   itself complete", returned positive on two mechanisms *neither of which a self-review would have
   caught*. So this session's contribution is scoped down honestly: it VERIFIES findings against
   source and adjudicates, and it does not claim to be an independent finding pass.
2. **Gate 7 is therefore ONE independent leg (Codex) plus author verification**, not a council.
   Whatever verdict it reaches is weaker evidence than gate 5's council was.

Both facts bear directly on the question this gate exists to answer, and the answer is given at the
end on the evidence actually gathered, not on the strength the dispatch intended.

## ⚠️ A COMPANION JOB OUTLIVES THE SHELL THAT LAUNCHED IT. Do not re-dispatch on a timeout.

Recorded here because it nearly cost a second lost leg in the same hour as the first one. The Codex
leg was launched in the foreground and the **Bash tool killed the pipe at its 10-minute ceiling**
(`exit 143`), leaving 16,227 bytes of partial transcript and every appearance of a failed run. It had
not failed. `codex-companion.mjs status --all` showed `task-msuq9f60-nfsi5b` still `running` at
10m 19s and still issuing `Select-String` commands: **the companion registers a job that survives its
launching process**, so the dead pipe is a dead pipe and nothing more.

Three consequences, and the second is the one that matters:

- **Launch with `--background` and poll `status` / `result`.** Then the 10-minute ceiling never
  arises. The same status listing shows sibling jobs at 17m, 26m and beyond, so **a review of this
  size does not fit inside one foreground call** and the timeout was structural rather than bad luck.
- **On a timeout, run `status --all` BEFORE re-dispatching.** Re-dispatching would have paid for a
  second full review, thrown away a running one, and been indistinguishable in the record from a
  retry that was needed. This is the same class of loss as the dead Opus run above, arrived at from
  the opposite direction: there, work existed and looked like nothing; here, work existed and looked
  like a failure.
- **The partial pipe capture is not the leg** and must not be consolidated as if it were. It is named
  in `LEGS:` as a scratch path precisely so it cannot be mistaken for one, per the protocol's own
  rule about a scratch file not discharging the append step.

Noted in passing, not part of this gate: that same listing carries jobs stuck `running` at 12h, 23h
and 44h, which look wedged rather than live.
