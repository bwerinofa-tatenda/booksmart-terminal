# STE sweep of open work, 2026-08-07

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

**`STRUCTURE.md` left this table on 2026-08-07.** I listed it before I read its first line. It
opens with a superseded-document banner. Its chapter numbering is the old numbering, its layout is
dead, and `PLAN-v2-restructure.md` replaced it. The banner states the reason to keep it: the
reasoning is worth tracing. That is closed work by the test above, so 63 findings on it are churn.

On the open regions the screen also finds 639 sentences over the 20-word procedural limit, 143
paragraphs over six sentences, 325 possible passives, 61 complex tenses, 41 contractions and 27
Latin abbreviations.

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
3. The four trader-manual working documents
4. `docs/tape-svi-sprint-2026-08-06.md`, `docs/ui-polish-sprint-2026-08-06.md`
5. `tasks/todo.md`, `tasks/sprint-state.md`, `tasks/OPERATOR-TODO.md`
6. `docs/frontend-v2-sprint-plan.md`, `docs/frontend-v2-sprint-state.md`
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

**Swept anyway, and why.** Every other file is clean and stale. `tape-svi` covers a different
surface. `sprint-state.md` last changed on 2026-07-10 and the frontend v2 pair on 2026-07-25. The
risk is a write inside the few seconds between my read and my write, and on a file nobody has
touched for two weeks that risk is small.

**Ask the operator for a fresh confirmation before the three held files.** Do not infer it.

## Status

| Step | Pass 1 | Pass 2 |
|---|---|---|
| 1. Standing instructions | **DONE** | not started |
| 2. `README.md` | **DONE** | not started |
| 3. Trader-manual working docs | **DONE**, 3 files | **see the question below** |
| 4. Recent sprints | **DONE** for `tape-svi`, `ui-polish` **HELD** | not started |
| 5. Task trackers | not started | not started |
| 6. Frontend v2 | not started | not started |
| 7. `work-inventory.md` | not started | not started |

**Measured on each file, before and after.** The checker screens prose only, and it skips fenced
code blocks. A D2 or 8.1 count is a count of lines, not of characters, so it is lower than the raw
character counts in the scope tables above.

| File | Before | After | D2 | 8.1 | GR-6 | Regressions |
|---|---|---|---|---|---|---|
| `README.md` | 104 | 25 | 52 to 0 | 19 to 0 | 2 to 0 | none |
| `trader-manual/README.md` | 19 | 14 | 2 to 0 | 3 to 0 | 0 | none |
| `trader-manual/PLAN-v2-restructure.md` | 64 | 57 | 0 | 6 to 0 | 0 | none |
| `trader-manual/RESUME-STATE.md` | 81 | 74 | 0 | 14 to 8 | 0 | none |
| `tape-svi-sprint-2026-08-06.md` | 55 | 49 | 0 | 8 to 2 | 1 kept | none |

`RESUME-STATE.md` keeps 8 semicolons on purpose. Five sit in the history blockquote, which the
document itself marks as retained for history. Three sit inside a struck-through item that we
already completed. The open follow-on list under that item became a vertical list, because rule 4.3
governs a serial list and the operator still acts on those three tasks.

`PLAN-v2-restructure.md` keeps one phrasal verb. It is the words "came off" inside the example that
teaches the no-phrasal-verb rule. The example needs the banned form to work.

`tape-svi-sprint-2026-08-06.md` keeps 2 semicolons, 1 contraction and 1 Latin abbreviation. Every
one of them sits inside quoted material. Two are the operator's own words in a blockquote. Two are
in a line that says "verbatim" before the quotation mark. STE does not bind a quotation, and a
sweep that edits one destroys the record it was written to keep.

**The checker cannot see a quotation.** It reads the text, not the frame around it. Read the line
before you accept a finding. On this file 4 of 10 Pass 1 findings were quoted material.

## One question for the operator, before Pass 2

**Does Pass 2 touch `docs/trader-manual/README.md`?** The file is the manual's front page. A trader
reads it, in the same voice as the twelve chapters. Pass 2 rewrites sentences, and that is the work
the operator declined for the chapters on the same day.

The scope table put the file in Tier B, and the operator confirmed that list. Pass 1 on it is
already done and it is safe, because punctuation is not voice. Pass 2 is the different question.

My recommendation is to exempt it, with the chapters. The reason for the chapter exemption is that
the prose is clear and the gain is pedantic. The same reason covers the page that fronts them. The
gain here is 14 findings, and 9 of those are the passive check, which flags a form the checker
cannot tell from a true passive.

Pass 2 continues on every other file either way. Nothing waits on this answer.

**Pass 1 moves Pass 2 counts, in both directions.** On `README.md` the punctuation repairs also
cleared four over-length sentences and two passives, because a semicolon usually joins two clauses
that are shorter apart. They also created one 7-sentence paragraph and one 26-word sentence, which
I repaired in the same pass. Check the Pass 2 counts after every Pass 1 file, and never leave a
count above its own baseline.
