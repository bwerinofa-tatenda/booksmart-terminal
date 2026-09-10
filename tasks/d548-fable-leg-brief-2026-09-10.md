# D548 fable council leg: the brief as sent, and every delta sent under it

**Why this file exists.** The report at `docs/d548-council-fable-2026-09-10.md` records what the leg
found. Nothing recorded what it was ASKED, and that lived in one session's context only. A brief is
not recoverable from its report: from findings alone you cannot tell whether the leg skipped
something because it judged it unimportant or because nobody told it to look. It also cannot be
audited for its own errors, and this one had an error, recorded at the bottom.

⚠️ **The first draft of this file was NOT verbatim, and its heading said it was.** It was written
after a compaction, from memory, under "verbatim as sent", and a check against the transcript found
the wrong delta count and both deltas paraphrased. It was never committed. Everything inside the
fenced blocks below is extracted by script from the parent session's transcript,
`~/.claude/projects/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/f0715996-a3bf-4424-aad9-a9ba7cb00fa5.jsonl`,
reading the `input` of the one `Agent` call with `subagent_type` `fable-code-reviewer` and of the
`SendMessage` calls addressed to the leg. So "verbatim" is a measured claim rather than an
intention. **Do not retype these blocks; re-extract them.**

**Dispatched** 2026-09-10 08:35:52 local, `06:35:52Z` on the tool call. Subagent id
`a758632778265c51d`, description `D548 blind council leg`.
**Returned** <<RETURN_STATS>>
**Agent** `fable-code-reviewer`, `model: claude-fable-5-1`.
**Effort** the tracked definition said `effort: max` at dispatch, raised at `760ae132` to honour
the operator's *"run the review using fable at max effort"*, and returned to `xhigh` at `c323ea7d`
on their later ruling. ⚠️ **Which effort the harness actually launched it with was never
established.** This session's agent listing was captured before the raise and still described the
leg at xhigh, and the subagent transcript carries no `effort` field, so the two available
instruments disagree and neither is authoritative. Do not cite this leg as a max-effort run.
**Report** `docs/d548-council-fable-2026-09-10.md`, committed at `544bbefa`, 122 lines.

---

## The brief, verbatim as sent

<<BRIEF>>

---

## Deltas sent under the running leg, verbatim

The ownership rule is that a running leg's files and inputs are off-limits, and that a correction
ships as a MESSAGE rather than as an edit underneath it. **Two** were sent to `a758632778265c51d`
and neither edited a file. The transcript holds 18 `SendMessage` calls from this session and
exactly these two name the leg.

### Delta 1, 08:46:50 local: a third blindness door, and the `label` measurement

Sent because D548's row in `docs/work-inventory.md` carries a false premise plus adjudication text,
and a leg working its first axis can reach that row by following AGENTS.md. Process note N2 in the
report confirms the leg never opened the row, and that it verified the `label` fact at its own
revision rather than taking this message's word for it.

<<DELTA1>>

### Delta 2, 08:57:16 local: flush your progress now

Sent after the report had sat at 599 bytes from 08:36:12 to 08:56:25 with the leg alive, which
`ListAgents` confirmed. **The report reached 21,178 bytes by 08:59:02, under two minutes after this
message**, so the flush is what put the work on disk ahead of the return.

⚠️ **Read that as a defect in the brief, not as a save.** The brief already said to "append as you
go", and the leg wrote a header stub and stopped. What worked was naming WHAT to append, in what
order, and WHEN. A future brief should carry this delta's wording in place of the brief's.

<<DELTA2>>

---

## Errors in this brief, found by the leg

**N1, and it is mine.** The brief told the leg that a four-step equivalence derivation for a
surviving mutant sat in the plan at `046272ed`, and told it to attack that derivation. It does not
resolve: `046272ed` says "Seven mutants applied, killed and reverted. No survivors.", and the
20-applied, 19-killed figure with M12's derivation landed in the nine later plan commits
(`4fbda348`..`9d567cf0`) that the brief itself had placed out of scope. So the leg was sent to
attack a passage that the revision it was pinned to does not contain. It correctly declined to
open the later commits rather than breaking its own scope to find it, and produced an independent
equivalent-survivor derivation instead, its R4.

🔑 **The general shape: a blindness pin and a citation have to be checked against each other.**
Pinning a leg to revision X and then citing content that only exists at X+9 is a contradiction
that neither half reveals on its own, and it is invisible exactly when the brief is written from
the working copy while the pin points at history. The check is one command per citation, run
before dispatch: `git show <pin>:<path> | Select-String <the thing being cited>`.
