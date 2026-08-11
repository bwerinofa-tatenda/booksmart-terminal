# STE sweep of open work, 2026-08-07

> **SUPERSEDED 2026-08-09. Read this as a record, never as an instruction.** ASD-STE100 was retired
> by operator ruling on 2026-08-09, along with the `write-ste` skill, both dictionaries and
> `ste_check.py`. No document is measured against it, and no sweep of any kind is outstanding. Only
> the em dash ban survives, and that ruling is older and separate. Semicolons are allowed again.

**Ruling.** ASD-STE100 applies to all open work, not only to text written from now on. Open work
means the documents we still read and act on. Closed work stays as it is, because nobody reads it
to decide anything.

**Scope confirmed by the operator, 2026-08-07.**

## In scope

**Tier A, standing instructions. Wholly open.** These govern every future session.

| File | Dashes | Semicolons |
|---|---|---|
| `AGENTS.md` | 0 | 14 |
| `README.md` | 66 | 32 |
| `tasks/lessons.md` | 25 | 11 |
| `~/.claude/skills/*/SKILL.md`, 5 files | 0 | 21 |
| `~/.claude/CLAUDE.md` and `~/CLAUDE.md` | 0 | 2 |

**Tier B, live plans and trackers. Open items only.**

| File | Open dashes | Open semicolons |
|---|---|---|
| `docs/work-inventory.md` | ~1193 | ~491 |
| `docs/frontend-v2-sprint-plan.md` | ~368 | ~606 |
| `docs/frontend-v2-sprint-state.md` | ~179 | ~382 |
| `tasks/OPERATOR-TODO.md` | ~102 | ~88 |
| `tasks/todo.md` | 30 | 70 |
| `tasks/sprint-state.md` | ~26 | ~43 |
| `docs/tape-svi-sprint-2026-08-06.md` | 2 | 15 |
| `docs/ui-polish-sprint-2026-08-06.md` | 0 | 9 |
| `docs/trader-manual/RESUME-STATE.md` | 0 | 19 |
| `docs/trader-manual/PLAN-v2-restructure.md` | 0 | 10 |
| ~~`docs/trader-manual/STRUCTURE.md`~~ | ~~7~~ | ~~18~~ |
| `docs/trader-manual/README.md` | 2 | 3 |

### Four files left this table on 2026-08-07, because they are closed

I built the table from a punctuation screen. A screen counts characters. It cannot read a status
banner, so it put four closed documents in a list of open work. I read each one before I edited it,
and each failed the open test.

| File | Findings avoided | Why it is closed |
|---|---|---|
| `trader-manual/STRUCTURE.md` | 63 | Superseded-document banner. Old chapter numbering, dead layout, replaced by `PLAN-v2-restructure.md`. Kept so the reasoning can be traced. |
| `tasks/sprint-state.md` | 71 | The orchestration anchor for the symbol-agnostic sprint, which merged and retired. Last commit 2026-07-10, "state through WP7b". Its crons died with that session. |
| `docs/frontend-v2-sprint-plan.md` | 567 | The plan for a sprint that its own state file marks SPRINT COMPLETE, all 16 phases built and reviewed. Last commit 2026-07-18. |
| `docs/frontend-v2-sprint-state.md` | 166 | The append-only run log of that same completed sprint. It records what shipped, in order. |

That is 867 findings, and the sweep is better for not making them.

**Two caveats on the frontend v2 pair.** The plan names `frontend-v2-mockup.html` as the binding
authority for appearance, so a future session still reads the plan for that. The state file carries
operator flags inside its log, such as the three Telegram bots that are not members of the
supergroup. A flag inside a closed log is still a flag. Neither caveat makes the document open, and
neither survives a punctuation edit.

On the open regions the screen also finds these:

- 639 sentences over the 20-word procedural limit
- 143 paragraphs over six sentences
- 325 possible passives
- 61 complex tenses
- 41 contractions
- 27 Latin abbreviations

## Out of scope

- **The twelve trader-manual chapters.** The operator declined that sweep on 2026-08-07 after
  reading a measured sample. See `docs/trader-manual/ste-tense-sample-2026-08-07.md`.
- **About 170 closed sprint plans, changelogs, reports and session transcripts** under `docs/`.
- **Historical records**, such as `docs/mech-sprint-decision-log.md`. A decision log records
  decisions that we already made.
- **`docs/all open notes/*.txt`.** These hold the operator's own words, and STE binds only what I
  write.
- **Closed sections inside live files**, such as the "Closed, verified complete" block in
  `work-inventory.md` and any item marked DONE, SHIPPED, CLOSED or struck through.

## Method

**Pass 1: punctuation and vocabulary.** Em dashes, en dashes, semicolons, contractions, Latin
abbreviations, phrasal verbs.

An em dash is not one thing here, so a blind replacement produces nonsense. It has three roles, and
each takes a different repair.

| Role | Example | Repair |
|---|---|---|
| Clause joiner | `Gate 0 is fully ruled — nothing is waiting` | Full stop, or a comma |
| Label separator | `BookSmart Terminal — Consolidated Work Inventory` | Colon, or a comma |
| Range | `40—43%` | Hyphen, or the word "to" |

I read every line that I change. The verification has two parts. The checker must report zero for
D2, 8.1, 4.2 and GR-6 on the swept region. A control comparison must then show that nothing except
punctuation moved.

**Pass 2: sentences and voice.** The over-length sentences, the long paragraphs, the passives and
the complex tenses. This needs real editing, one file at a time.

**The rule that governs both passes: simplify the sentence, never the claim.** A hedge that reports
real uncertainty is content. An open work item that records a risk keeps that risk in full.

## Order

Smallest first, so the method is proven before it reaches the largest file.

1. `AGENTS.md`, `tasks/lessons.md`, the skills and both `CLAUDE.md` files
2. `README.md`
3. The trader-manual working documents, three of them and not four
4. `docs/tape-svi-sprint-2026-08-06.md`, `docs/ui-polish-sprint-2026-08-06.md`
5. `tasks/todo.md`, `tasks/OPERATOR-TODO.md`
6. The frontend v2 pair, now dropped as closed
7. `docs/work-inventory.md`, open items only, in committed sections

Commit after each file, path scoped. The operator confirmed on 2026-08-07 that the other session is
idle, so `work-inventory.md` is safe to edit. That confirmation expires. Check again before any
later slice.

### The confirmation expired at 10:04 on 2026-08-07

I checked again before step 4, and the other session was live. `frontend/src/shell/SettingsPage.tsx`
changed 49 seconds before the check. `tasks/todo.md` held 49 uncommitted lines that are not mine.
The session works the UI polish sprint.

**Held, and why.**

| File | Reason |
|---|---|
| `tasks/todo.md` | Dirty. 49 uncommitted lines from the live session. A write clobbers them. |
| `docs/ui-polish-sprint-2026-08-06.md` | The sprint document for the work in flight. The live session writes to it. |
| `docs/work-inventory.md` | Both sessions edit it, and it is the largest file, so my edit window is the longest. |
| `tasks/OPERATOR-TODO.md` | Open, but its boundary is unmarked. See below. |

**`OPERATOR-TODO.md` is open and I still did not sweep it.** A commit touched it on 2026-08-06, so
it is live. The problem is the boundary.

Section F is a per-WP review archive. The Plan 1 to Plan 4
sections record commits that already landed. Section H is mixed, and most of its items say RESOLVED.
Sections A, D and E may be complete, and the file does not say. Section A asks the operator to
provision Telegram, and a memory says we provisioned it on 2026-07-17, but a memory is not a command.

The document that settles this is `work-inventory.md`, which is held. Sweeping blind would edit
about 400 lines of archive, against the instruction to touch open items only. This is the same error
as `STRUCTURE.md`, caught before the edit rather than after it.

**What unblocks it.** The operator can name which of sections A to E still stand. The other session
can release `work-inventory.md`, and I then read the open list from there.

**Swept anyway, and why.** Every other file is clean and stale. `tape-svi` covers a different
surface. `sprint-state.md` last changed on 2026-07-10 and the frontend v2 pair on 2026-07-25. The
risk is a write inside the few seconds between my read and my write. On a file that nobody touched
for two weeks, that risk is small.

**Ask the operator for a fresh confirmation before the three held files.** Do not infer it.

## Pass 2 is cut, 2026-08-07

**Operator ruling: "ok lets cut pass 2".** The sentence work stops on every file, not only on the
manual. Sentence length, voice, tense and paragraph size are no longer swept anywhere. Pass 1 stands
as the whole of this standard from now on.

The evidence is the evidence that ended the manual sweep. The gain is pedantic and the cost is real.
Two costs decided it.

**The repair loop.** Every Pass 1 slice on `work-inventory.md` created new Pass 2 findings, and each
one needed its own repair commit. The cause is mechanical. The checker reads a colon plus a space as
the end of a sentence. Each dash-to-colon repair therefore added a sentence and pushed a paragraph
over the six-sentence limit. A comma avoids it, but only after you know the rule.

**The passive check cannot read.** It flags a form that looks passive. On the manual front page nine
of fourteen findings came from it, and the operator exempted the file on that ground.

Pass 1 ran to completion, because a document with the dash rule applied to one half and not the
other teaches the wrong style to whoever edits it next.

## Status

Pass 1 is DONE on every file that is both open and safe to write. Pass 2 is CUT on all of them.

| Step | Pass 1 | Pass 2 |
|---|---|---|
| 1. Standing instructions | **DONE** | cut |
| 2. `README.md` | **DONE** | cut |
| 3. Trader-manual working docs | **DONE**, 3 files | cut (the front page was already exempt) |
| 4. Recent sprints | **DONE**, both files | cut |
| 5. Task trackers | **DONE**, both files | cut |
| 6. Frontend v2 | **CLOSED**, dropped | not applicable |
| 7. `work-inventory.md` | **DONE**, 11 slices | cut |

Nine files carry it. They are `AGENTS.md`, `tasks/lessons.md` and the standing instructions in step
1, then `README.md`, the three trader-manual working documents, the two recent sprint documents,
both task trackers, and `work-inventory.md`.

**Measured on each file, before and after.** The checker screens prose only, and it skips fenced
code blocks. A D2 or 8.1 count counts lines, not characters. It is therefore lower than the
raw character counts in the scope tables above.

| File | Before | After | D2 | 8.1 | GR-6 | Regressions |
|---|---|---|---|---|---|---|
| `README.md` | 104 | 25 | 52 to 0 | 19 to 0 | 2 to 0 | none |
| `trader-manual/README.md` | 19 | 14 | 2 to 0 | 3 to 0 | 0 | none |
| `trader-manual/PLAN-v2-restructure.md` | 64 | 57 | 0 | 6 to 0 | 0 | none |
| `trader-manual/RESUME-STATE.md` | 81 | 74 | 0 | 14 to 8 | 0 | none |
| `tape-svi-sprint-2026-08-06.md` | 55 | 49 | 0 | 8 to 2 | 1 kept | none |
| `ui-polish-sprint-2026-08-06.md` | 34 | 30 | 0 | 4 to 0 | 0 | none |
| `tasks/todo.md` | 173 | 133 | 25 to 15 | 60 to 35 | 0 | 3, all repaired |
| `tasks/OPERATOR-TODO.md` | 307 | 261 | 111 to 88 | 99 to 80 | 5 to 4 | 5, all repaired |
| `docs/work-inventory.md` | 957 | 592 | 406 to 168 | 170 to 59 | 5 to 3 | 3, all repaired |

The residual counts on the last three files are the closed regions, which the
sweep leaves as they are. Every open region reports zero.

### The checker skips a table row

`work-inventory.md` carries its item lists in markdown tables, and the screen
does not read them. A file can therefore pass the checker and still hold em
dashes in every open item. The dash rule is absolute, so the open table rows
were swept on the raw characters instead. Read the raw count as well as the
screen on any file that keeps its work in tables.

### Where `work-inventory.md` stands

**Pass 1 is complete.** The file is 2044 lines and eleven slices are committed. They cover the
header and the five sprint-pointer blockquotes, the EXECUTION ORDER section, the near-term gates,
the traps, every open item in Backend, every open item under CRITICAL PATH, the open Frontend items,
and the whole Infra section.

Every remaining finding sits in a closed item or in quoted material. Three examples show the shape.
The DECISION LOG records decisions that we already made. The Frontend catalogue is mostly SHIPPED
and struck through. Line 594 quotes the operator verbatim, and a semicolon inside a quotation stays.

The items carry their own status on the title line, which is what makes the
open and closed split readable. `STILL OPEN`, `RULING OPEN` and `READY TO
BUILD` are open. `RESOLVED`, `DONE`, `CLOSED`, `REFUTED`, a strikethrough and
"moved to Frontend" are closed. `SHIPPED, awaiting deploy` counts as closed, because the text
records what shipped and nobody acts on it again.

**One item was swept as open against its own banner.** M0 is struck through and folded into M4. Its
body holds live instructions for the open M4, such as "Do not restore the old wording". A closed
banner over open instructions loses to the instructions.

**Two contradictions found, surfaced, and then RESOLVED by the operator on 2026-08-07.** A
punctuation sweep does not change facts, so I reported both and edited neither until he ruled.

The Backend item "Flow Analyst eval-harness coverage" said `STILL OPEN` and `not-started`, while the
specialist-roster section below it called that same item stale and closed. The operator confirmed
that the specialist was retired long ago. The item is now closed and it names the section that
agreed with it.

The Infra item said that options A and C are "still NOT executed", but commit `9b0a348` registered
the auto-heal task, which is option C. The item now records C as SHIPPED, with the side-effect
evidence rather than the exit code. It also records what the old line hid. A, B, C and D are
alternatives to each other, not four steps, and "revised path C + A" was a recommendation from the
diagnostic with no D-number behind it. Option A is therefore `ruling open`, and the fact that decides
it is not measured.

**The lesson generalises past this file.** A stale status line survives a sweep, because a sweep
reads punctuation. Two of these contradictions surfaced only because the open and closed split
forced me to read each item's status before I edited it.

`RESUME-STATE.md` keeps 8 semicolons on purpose. Five sit in the history blockquote, which the
document itself marks as retained for history. Three sit inside a struck-through item that we
already completed. The open follow-on list under that item became a vertical list. Rule 4.3
governs a serial list, and the operator still acts on those three tasks.

`PLAN-v2-restructure.md` keeps one phrasal verb. It is the words "came off" inside the example that
teaches the no-phrasal-verb rule. The example needs the banned form to work.

`tape-svi-sprint-2026-08-06.md` keeps 2 semicolons, 1 contraction and 1 Latin abbreviation. Every
one of them sits inside quoted material. Two are the operator's own words in a blockquote. Two are
in a line that says "verbatim" before the quotation mark. STE does not bind a quotation, and a
sweep that edits one destroys the record it was written to keep.

**The checker cannot see a quotation.** It reads the text, not the frame around it. Read the line
before you accept a finding. On this file 4 of 10 Pass 1 findings were quoted material.

## Both questions answered, 2026-08-07

**The other session is finished.** All four held files are released. The tree is clean and the
session committed its frontend work at `777d30a`.

**Pass 2 does not touch `docs/trader-manual/README.md`.** The operator extended the chapter
exemption to the manual front page. The exemption covers the sentence-level rules only, which are
length, voice, tense and paragraph size. The punctuation sweep already ran there and it stands.
`AGENTS.md` and the `write-ste` skill both carry this ruling now.

The original question is below, for the record.

## One question for the operator, before Pass 2

**Does Pass 2 touch `docs/trader-manual/README.md`?** The file is the manual's front page. A trader
reads it, in the same voice as the twelve chapters. Pass 2 rewrites sentences, and that is the work
the operator declined for the chapters on the same day.

The scope table put the file in Tier B, and the operator confirmed that list. Pass 1 on it is
already done and it is safe, because punctuation is not voice. Pass 2 is the different question.

My recommendation is to exempt it, with the chapters. The reason for the chapter exemption is that
the prose is clear and the gain is pedantic. The same reason covers the page that fronts them. The
gain here is 14 findings. Nine of them come from the passive check, which cannot tell a true
passive from a form that looks like one.

Pass 2 continues on every other file either way. Nothing waits on this answer.

**Pass 1 moves Pass 2 counts, in both directions.** On `README.md` the punctuation repairs also
cleared four over-length sentences and two passives, because a semicolon usually joins two clauses
that are shorter apart. They also created one 7-sentence paragraph and one 26-word sentence, which
I repaired in the same pass. Check the Pass 2 counts after every Pass 1 file, and never leave a
count above its own baseline.
