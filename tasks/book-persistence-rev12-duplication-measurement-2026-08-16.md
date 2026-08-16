# Rev 12 was told to collapse the duplication, and it grew it

**Measured 2026-08-16 by the main loop, against `tasks/book-persistence-plan.md` at `28e1fc7`
(rev 11) and `a351dc3` (rev 12).** Recorded here rather than acted on, because gate 11 is running
against `a351dc3` right now and the plan file belongs to that run until it reports.

## Why this exists

Rev 12's dispatch carried two jobs. The first was clearing gate 10's ten findings. The second was
the operator's real complaint, that six gates of revisions signals poor planning quality, and the
diagnosis given for it: **the progress log lives inside the plan, so one true fact has to be written
in about ten places and goes stale in nine.** Rev 12 was told to fix that cause by collapsing the
duplicated status narration to one authoritative site with pointers.

The first job appears done and gate 11 is grading it. This file is only about the second.

## The measurement

Structure first, because a deletion-heavy diff has to be checked for what it deleted. **It deleted
no design.** All three revisions carry 11 `A-Dnn` decision rows, 28 schedule rows and 42 red-test
mentions; `verify` moved 50 → 49 and `STOP` 134 → 133.

| | rev 11 (`28e1fc7`) | rev 12 (`a351dc3`) |
|---|---|---|
| lines | 4,546 | 4,648 |
| mentions of a revision number | 53 | **93** |
| of which "rev 10" | 45 | 47 |
| of which "rev 11" | 14 | 21 |
| of which "rev 12" | 1 | 37 |
| references to a gate number | 492 | 527 |
| pointer-style cross-references (`see §` / `see the`) | 1 | 1 |

Diff-side, which is the cleaner cut:

```
git diff 28e1fc7 a351dc3 -- tasks/book-persistence-plan.md | grep '^+' | grep -ciE 'rev(ision)? 1[0-9]\b'   -> 64
git diff 28e1fc7 a351dc3 -- tasks/book-persistence-plan.md | grep '^-' | grep -ciE 'rev(ision)? 1[0-9]\b'   -> 24
```

**The file grew by 102 lines across a diff of 456 insertions and 354 deletions.** So the deletions
were real, and they were more than replaced.

## What it means

The document now carries **three generations of revision narration at once**: rev 10's 47 mentions
survive untouched, rev 11's grew from 14 to 21, and rev 12 added 37 of its own. The pointer count
did not move at all. That is not a collapse; it is another layer, and it is the same mechanism that
produced the previous six gates. On this trajectory rev 13 adds a fourth layer, and every one of
those 93 sites is a thing that can go stale and be found stale.

This is the project's own **replace, do not accumulate** principle, failing on prose instead of on
code.

## The honest counter-argument, which is partly right

Gate 10's C10-1 was a finding closed at one site and contradicted at nine, and the lesson taken from
it was **close a finding per site and annotate each one**. That requirement pushes the mention count
up by design: an honest per-site annotation says which revision fixed it, and saying so costs a
mention. Some part of the 37 is that requirement being obeyed rather than the cause-fix being
missed.

So the finding is not "rev 12 disobeyed". It is narrower and it is still real:

- Per-site annotation explains new mentions of **rev 12**. It does not explain **rev 10's 47
  surviving mentions**, or rev 11's growing from 14 to 21. Those are the old layers, and collapsing
  them was the actual instruction.
- The two requirements are in genuine tension, and nobody resolved it. Annotating per site and
  collapsing narration to one site pull in opposite directions, and rev 12 was handed both in the
  same prompt with no ruling on which wins.

## What to do about it, and why not now

**Not a blocker on releasing A3 to A7.** It is a maintainability defect in the document, not a
defect in the design, and the design is what the gate releases. Every structural count above says
the design is intact.

**The fix is not another revision of the same shape**, which would add a fifth layer. The two
candidates:

1. **Move the progress log out of the plan** into its own file, leaving the plan to hold design
   only. This is the direct fix for the stated cause, and it makes the plan stop changing once the
   design stops changing, which is what would actually end the gate churn.
2. **Rule that per-site annotations are transient**, and strip the previous revision's annotations
   as part of writing each new one, so at most one generation is ever live.

⚠️ **Both are decisions whose product is text a human reads, so both go to the operator rather than
being taken here.** Option 1 also touches how every future gate reads the document.

⚠️ **And neither may be done while gate 11 is in flight**, because rewriting the file the gate is
reviewing invalidates its citations. If the gate returns FIX-FIRST and a rev 13 is written, the
tension above should be resolved in that revision's prompt rather than left for it to guess again.
