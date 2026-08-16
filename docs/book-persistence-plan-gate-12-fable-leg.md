# Book persistence plan, gate 12, Fable leg

```
STATUS: complete
LAST UPDATED: everything below is written; this status flip is the final edit of the run
LEGS: fable (max): this file, written blind; the other leg was not read and its existence on disk
      was noticed and deliberately not opened
SHAPE: ONE LEG of a two-model council. This is NOT a gate verdict; the consolidation that reads
       both legs produces that. Cited as a leg or not at all.
SUBJECT: tasks/book-persistence-plan.md at d2304d2 (revision 13), 4,872 lines, +318/-94 over
         a351dc3. HEAD == d2304d2 at review start, so citations resolve in place and via
         `git show d2304d2:tasks/book-persistence-plan.md`. Rev 13 line numbers below are d2304d2;
         rev 12 line numbers are a351dc3 and are marked as such.
CONFIRMED: F1 [minor], F2 [minor]. Nothing else survived.
OUTSTANDING: nothing.
VERDICT (leg): PASS. 0 blockers, 0 majors, 2 minors.
```

## The operator's sentence first

**The design is sound and the plan is releasable on its own terms: A3 to A7 are implementable as
written, and I re-measured that from the d2304d2 blob and the repo rather than inheriting it.**
Row 7m (A3 step 8, migration 0035 against the live Timescale volume) is `Blocked by: step 7h`
(`:4845`), row 7h is A3 step 5, the harness edit that adds `Assert-0035Applied` red and alone
(`:4844`, `:3845-3884`), and row 7m's own cell states why 8-before-5 would be green before red.
Row 7g is `Blocked by: step 7m` (`:4846`). All seven contested rows (7, 7w, 7h, 9, 10, 11, 12)
carry **the releasing gate (A-D33)** and no `Blocked by` cell names a gate number. The 7w mutex
carries the measured collision set `{src/booksmart/main.py, src/booksmart/config.py}` with the
C2-failure vacancy clause (`:4843`). A3 steps 1 to 5 are each red-first with a verify and a
mutation (`:3809-3884`); steps 6 to 9 are present (`:3917`, `:3933`, `:3970`, `:4017`); A4 to A7
sections all exist (`:4026`, `:4434`, `:4509`, `:4555`). Against the repo: `alembic/versions/`
ends at `0034_svi_composition_buy_pct.py` with no 0035, `tests/heatmap/` exists, and
`tests/monitoring/` does not (only top-level `test_monitoring*.py` files), exactly as A3 step 4
requires ("the directory does not exist and this step creates it"). No hunk of the rev 13 diff
touches the schedule table, any phase specification, any dependency, any mutex or any red test;
the last hunk in the file is A-D33's row at `:3373`, and it changes two words.

## Verdict, as one leg

**PASS at leg level: no blocker and no major (A-D33 as amended, D252). Two minors, which clear in
the following revision and do not re-gate.** Release is effected by the consolidated gate, not by
one blind leg, so `released` is reported false here.

## Cull

**16 raw candidates attacked → 2 confirmed (both minor), 14 refuted. Separately, all 11 gate 11
sites/limbs verified cleared per site (below), and one limb verified honestly-refuted-with-a-true-
measurement rather than applied.**

## Axis (a): gate 11 clearance, PER SITE, each verified in the d2304d2 blob

Gate 11 (docs/book-persistence-plan-gate-11-review.md, against a351dc3): FIX-FIRST, 0B/1M/3m.

**G11-A [MAJOR], seven assertion sites + two additions:**
1. rev12 `:392` "is the only home for a verdict" → deleted; rev13 `:440` reads "one entry each;
   OPEN carries...". CLEARED.
2. rev12 `:444-445` "This field does not repeat them" → rev13 `:502-505` weak form ("Take a
   verdict from there rather than from this field") with quotational annotation. CLEARED.
3. rev12 `:486-487` "once each; this field carries only what to do next" → the three-run record
   deleted, rev13 `:543-547`; the three verdict restatements at rev12 `:490/:493/:495` deleted
   with the rewrite (rev13 `:549-557` states no counts and points at the report and GATE). CLEARED.
4. rev12 `:739-741` GATE intro exclusivity → rev13 `:826-833` weak form: "EVERY GATE THAT HAS
   RETURNED HAS ONE ENTRY HERE, and this is the field a verdict is CORRECTED in", plus the honest
   history note. CLEARED.
5. rev12 `:933-935` LAST UPDATED intro → rev13 `:1092-1098` weak form; "The overlap is deliberate
   and is kept; the claim that there is none is what is deleted". CLEARED.
6. rev12 `:32` "carry a headline only" → sentence deleted from the REVISION 12 block (rev13
   `:76-81`). CLEARED.
7. rev12 `:3149` A-D33 trailing "once" → rev13 `:3373` reads "recorded in the STATUS block's GATE
   field"; only the word "once" (and its comma) removed. CLEARED.
- Addition 1: GATE entry for the C1 gate → rev13 `:884-900`, carrying the report path, 2 majors,
  5 minors, red/green shas. CLEARED, and NEXT's C1 instruction now names the report (`:554-557`).
- Addition 2 (entries for gates 3/4/5 or a scoping sentence): **NOT applied; REFUTED with a
  measurement instead, and I verified the refutation TRUE.** At a351dc3 the GATE field holds
  exactly TEN entries: Gate 10 (:742), 9 (:772), 8 (:794), 7 (:818), 6 (:832), Council gate 5
  (:849), Council gate 1 (:862), Council gate 2 (:864), Council gate 3 (:870), Council gate 4
  (:916). Gates 3, 4 and 5 are present under the prefix "Council gate", and rev 13's three
  anchors `:870`, `:916`, `:849` (rev13 `:877-878`) are all exact. The gate 11 consolidation's
  "no entry for gate 3, gate 4, gate 5" was false; only the C1 quarter held. An honestly annotated
  finding with a correct measurement, recorded at the finding's home (`:874-882`) and in
  LAST UPDATED (`:1129-1132`).
- Collateral deletions all verified: RELEASE's gate 5/6 verdicts (`:523-526`), "exactly one home"
  and "no verdict has two", "once, and nowhere else" (spec site `:607-608`), the "about 160 lines"
  figure (gate 11's open question, resolved by deletion beyond obligation).

**G11-B [minor], two sites:** rev13 `:134` (REVISION 10 block) and `:961-962` (GATE gate 8 entry)
both read "an instrument that did not exist when gate 8 ran", the gate's exact prescribed text.
Site 2 wraps across lines, which is why a single-line grep misses it. Sweep for the retired string
"has not existed since gate 7": three hits (`:39`, `:859`), all quotational. CLEARED at both sites.

**G11-C [minor], one site:** rev13 `:588-591` "One of C10-1's nine stale sites was inside them;
the rest sat in the dispatch spec, in OPEN and in binding cells..." with the G11-C attribution.
The wording is gate 11's own suggested fix applied verbatim. CLEARED.

**G11-D [minor], one site:** rev13 `:3373` "Gate 10 then ran one of the three axes as written."
CLEARED.

**Retired-string sweep for THIS revision, every hit read:** "has not existed since gate 7",
"only home for a verdict", "does not repeat them", "once each", "Nothing outside this field
states", "they do not repeat what is below", "carry a headline only", "Six of C10-1", "ran none of
the three axes", "exactly one home", "no verdict has two", "once, and nowhere else", "about 160
lines", "ONLY SITE IN THE DOCUMENT", "recorded once", "nowhere else", "only place", "single home".
Zero live hits; every survivor is quotational (`:13-14`, `:24`, `:39-41`, `:70`, `:446-449`,
`:504`, `:828`, `:853`, `:859-861`, `:1094-1121`) or verified design prose predating the delta
(`:2488`, `:3574`, `:3788`, `:4046`, `:4626`, `:461` historical).

## Axis (b): the structural state after rev 13's further deletions

Rev 13 is addition-heavy (+318/-94); its deletions are the RELEASE verdicts, the three-run
dispatch record, and the "about 160 lines" figure. Every pointer left behind resolves: gate 5's
verdict lives in the Council gate 5 entry, gate 6's in the gate 6 entry, the three runs' verdicts
in the gate 10 and C1 entries (the released-rows run returned no verdict and its landing probe
survives at `:580-583`). The GATE field grew 10 → 12 entries and covers every returned gate
(11, C1, 10, 9, 8, 7, 6, council 5, 1, 2, 3, 4), so the intro's completeness claim is now true.
Nothing deleted had no other home. The schedule table, all A-Dnn rows except A-D33's two words,
the phase specs, the mutexes and dependencies are untouched by the diff.

## Axis (d): rev 13's own new claims, each verified

- "All three committed at 5e2ab75" (`:842`): commit exists, "docs(gates): commit gate 11's report
  and its legs", review +428 (new), legs +533/-25. 533 = 344+189, matching "344 and 189 net
  inserted lines" (`:843`) and the report's own figures. 5e2ab75 is d2304d2's direct parent, so
  "committed ... before any finding was acted on" holds, and `git log a351dc3..d2304d2 --
  tasks/book-persistence-plan.md` shows only d2304d2: the FROZEN clause held.
- The C1 entry (`:884-900`): every fact matches docs/book-persistence-c1-gate-1.md (FIX-FIRST,
  0B/2M/5m; row 3, C1 steps 2-3; 3544740 red alone, bcf88f5; single leg, no Agent tool, "THIS IS
  NOT A COUNCIL"; cull 17→7/10; both majors test-adequacy on the live path, one guarding C2's
  STOP dependency; suite green at 215) and docs/implementation-order-2026-08-15.md:23 carries the
  path and counts at exactly that line.
- The gate 11 entry (`:834-883`): verdict, counts, shape, cull, the leg disagreement (Opus
  FIX-FIRST / Fable PASS, one severity call), the skeleton-tracking incident, "all sixteen
  surviving hits", and the scope line all match the gate 11 report.
- "in STATUS, in NEXT, in RELEASE, in DONE and in three revision header blocks" (`:16`, `:830`):
  TRUE including DONE, which gate 11's own falsification list missed; a351dc3 `:1137-1138` (DONE,
  14e1d26 line) states "FIX-FIRST, 0 blockers, 2 majors, 8 minors". The list omits LAST UPDATED
  (gate 11's falsification 6); a non-exhaustive enumeration is not false, and the omission is
  coherent under the new doctrine (that hit is a history entry).
- "One binding cell was edited, A-D33's, at two words" (`:1147-1149`): confirmed against the full
  diff; the only hunk in any binding structure is the A-D33 row, "none"→"one" plus "once" deleted.
- "No schedule row, dependency, mutex, step or red test changed in rev 13" (`:1147`): confirmed
  by the diff (no hunks in those regions).

## FINDINGS (2, both minor, both rev 13's own fresh text)

### F1 [fable] [MINOR] `:7-8` - "What rev 13 changed is listed once, in LAST UPDATED" heads a 46-line block that itself lists what rev 13 changed

The formula is inherited from the REVISION 11 block (`:114`, present since rev 12), where it was
and remains true: that block is four lines and carries no change content, and gate 11 named it the
only block obeying the rule. Rev 13 copies the formula onto a block whose bullets enumerate the
seven deleted exclusivity clauses by quotation (`:12-15`), state "Rev 13 deletes the exclusivity
and keeps the restatements" (`:18`), "Rev 13 adds the entry" (`:29`), and "Three minors ... all
fixed at the claim" with the three enumerated (`:38-42`). Gate 11's falsification 7 counted
exactly this genre of bullet ("The major that took nine edits...", "Eight minors, all
bookkeeping...") as "a per-revision change list" when it falsified rev 12's `:32`, and the new
LAST UPDATED intro concedes the overlap exists and is kept (`:1097`), which sits in direct tension
with "listed once". → Why minor and not major: one site, in a header block that freezes at rev 14;
no binding text; the pointer's substance is correct (LAST UPDATED is the authoritative, itemised,
corrected-in home); every verdict copy is consistent; and the falsity is contestable, since
"listed" can defensibly mean the itemised per-site list, which does have one home. Precedent:
C10-10 (a false self-claim as this file's first assertion) and G11-B (claims in history-by-
construction sites) are both minors; G11-A's major rested on seven sites, a binding cell, the
STATUS certification and a reader-facing absence, none of which apply. → Fix: drop "once" ("What
rev 13 changed is listed in LAST UPDATED"), one word, same as A-D33's repair.

### F2 [fable] [MINOR] `:1118-1119` - "the spent three-run dispatch record at the head of NEXT, whose three verdict restatements were three of the eight falsifications" miscounts the report it cites

Measured at a351dc3: the three-run record proper is `:484-487`; the three verdict statements sat
at `:490`, `:493` and `:495`, in the two 🛑 paragraphs below it, which rev 13 rewrote rather than
deleted (rev 13's own deletion notice gets this right at `:545-547`: "stated three verdicts
immediately below it"). In gate 11's numbered falsification list those three statements are
entries #2 and #3, so they are two of the eight falsifications; counting instances instead gives
three of eleven. "Three of the eight" fits neither. → A wrong count/attribution in a log-field
narrative, fresh in rev 13's own change list, which is carry-item 6's named shape ("a fix that
restated a countable or citable fact and got it wrong"). Uniformly minor on this document's
precedent (G9-2, C10-4, G11-C, G11-D). → Fix: "whose three verdict restatements sat under two of
the eight falsifications" or drop the count.

## REFUTED (14, the load-bearing ones with their evidence)

1. "Seven consecutive gates ... no design defect" (`:46`) as a miscount: REFUTED. The idiom counts
   the dispatched gate, a convention gate 9 explicitly upheld against a miscount claim and gate 11
   itself used ("the seventh consecutive gate").
2. The `:16`/`:830` location lists naming DONE: REFUTED as a defect; DONE at a351dc3 `:1137-1138`
   really states a verdict, so rev 13 measured better than the report here.
3. Council-gate anchors `:870/:916/:849`: REFUTED; all three exact against a351dc3.
4. "GATE held TEN entries": REFUTED; counted ten myself, listed above.
5. 5e2ab75 / 533 net lines / "report untracked entirely": REFUTED; commit arithmetic exact
   (961-428=533 leg insertions, 25 deletions = the skeletons).
6. "One binding cell ... two words": REFUTED; diff-confirmed.
7. G11-C disposition "in binding cells" vs the report's "binding or design sections": REFUTED;
   rev 13 applied gate 11's suggested-fix text verbatim.
8. "stack has been down 27 hours" (`:563`): REFUTED; pre-existing rev 12 text in the log field
   designed to move, not part of the delta.
9. "gate 6's verdict in two places" as under-inclusive (gate 5's was too): REFUTED; literally
   true, not exhaustive, and rev 13's own refutation limb shows the author knew the entries exist.
10. C1 entry facts: REFUTED; all verified against the C1 report and implementation-order:23.
11. Gate 11 entry facts: REFUTED; all match the report.
12. `:114` "listed once" for rev 11: REFUTED; true of that 4-line block.
13. `:676-677` "Carry-item 2 ... is the only site that does": REFUTED; the mechanism enumeration
    exists only there (checked by sweep).
14. `:708-709` instruments "stated in the STATUS block, once": REFUTED; with G11-B's two sites now
    past-tense, no live instrument-availability statement exists outside STATUS.

## Disagreements / open questions

None as a leg; nothing was left neither confirmed nor refuted.

## What I verified, and how

- Subject pinned: HEAD = d2304d2 at start; plan materialised from `git show d2304d2:` and
  `git show a351dc3:` into scratchpad and read with Read only; the full 603-line diff read whole.
- Per-site clearance: every gate 11 site located and read in the d2304d2 blob, not inferred from
  the diff alone; wrapped-phrase hits (G11-B site 2) chased explicitly.
- Sweeps: 18 retired/exclusivity patterns, every hit read and classified live vs quotational.
- Repo: `alembic/versions` tail, `tests/` listing, `.gitignore` (`:135-136` wildcard negations
  `!docs/*-review.md`, `!docs/*-gate-*.md` cover the gate 11 and 12 files), commit graph
  a351dc3..d2304d2, 5e2ab75 stat.
- Cross-documents: gate 11 review read whole first; C1 gate report head; implementation-order:23.
- Not run: no build or suite bears on a planning document; the A4 step 2 bound test (D253) was not
  re-run, as rev 13 does not touch it and it was reproduced by both gate 10 legs.
