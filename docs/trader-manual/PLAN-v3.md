# Trader manual v3: the plan

## STATUS

**STATUS:** all nine phases complete. The final gate has returned and every finding is applied. What
is left is with the operator, not with the plan: the eight frozen-category body defects under OPEN,
and the three open questions the gate could not settle.
**LAST UPDATED:** 2026-08-18.

**DONE.**

- `0ef4cd8`, `aa44b64` Part A sweep and its gate applied, chapters 0 to 6.
- `d115fa8`, `944b7e9`, `7b94fe1`, `3f24806`, `c0bdb91` Part B sweep, chapters 7 to 10.
- `eb417cd` Part B gate applied, and the contraction measurement corrected. `manual_check.py`
  counts every possessive, so the risk manual's *true* band is 0.5 to 7.6 per thousand words with a
  mean of 3.3, not the 4.4 to 10.1 the naive instrument reports. The spec's "roughly 20 per
  chapter" was set on the naive instrument too.
- `df1ad88`, `58e6719` Part C sweep, chapters 11 and 12.
- `eefe216` front page swept. Bold-led 70.6% to 0%, spans 26.9 to 8.2 per thousand against the risk
  manual front page's 8.4, contractions 0 to 4.3 per thousand against its 4.3.
- `c8b54b2` Part A brought inside the contraction band. All thirteen chapters now run 1.3 to 7.2
  true contractions per thousand, mean 5.0.
- `b864fa6` this STATUS block, and the lost-gate incident recorded below.
- `a93d2ee` phase 6 openings for chapters 0 to 10, each with its epigraph except chapter 0, which
  is bare by ruling and had no opening at all before this.
- `7de364c` phase 7 glossary, about fifty entries, each naming the chapter and section that own the
  argument. Two terms were used and never defined and are fixed at first use as well: *R* in
  chapter 9, and the *stated from time at the screen* label in chapter 0.
- `c446e3a` phase 8 `practice.md`. The five markers had never been written down anywhere, so it
  defines them. Marker 5 stage 3 ships as a named gap with its trigger.
- `06adb88` Part C gate applied and its report tracked. One blocker (chapter 12 stated the opposite
  of its own table), one major (the front page still called 42% the bar after C-090 classed that
  framing wrong), seven minors, plus the gate's open question, which chapter 12 now answers by
  pointing at 9.4 for the gold exception.
- `e73a03e` phase 6 closed. Openings for chapters 11 and 12, the section II placement table in
  `docs/epigraph-library.md`, and `epigraph-notes.md`.

- `5359da8` phase 9 gate report saved, at `docs/trader-manual/reviews/phase9-final-gate-2026-08-18.md`.
  Findings cite lines against `d9961ba`, so resolve a citation with `git show d9961ba:<path>` rather
  than by opening the working copy. One blocker, thirteen major, six minor, three open questions,
  and the eight already-open items met and passed over. A single leg rather than a council: the
  agent carries no Agent tool and the Bash tool is inert here, so no second model was reachable.
- `f256763` phase 9 findings applied, all twenty two, plus U1 and the chapter 4 span note the gate
  asked for under Q2. Figure drift traced per chapter against `5359da8`, dash scan and reference
  resolution both clean with their controls firing.

**NEXT.** Nothing is queued. The plan is closed and the remaining items are the operator's:

- The eight frozen-category body defects under OPEN below. Each is a claims change rather than a
  writing one, which is why nine phases and four gates all correctly left them alone.
- The gate's three open questions. **Q1**, whether chapter 6's headline heavy multiple should
  exclude the two session-boundary hours it elsewhere says have no normal bar; recomputed over the
  21 hours the chapter publishes it is ES 1.56 and NQ 1.53 against the published 1.67 and 1.63, and
  the published figure is the more conservative one. **Q2** is answered in chapter 4 by this commit.
  **Q3**, phase 5's numeric register targets, which the gate could not verify because running
  `manual_check.py` needs a shell it did not have; they are verified in this STATUS block's own DONE
  rows and were re-run here.

**DECIDED.**

- **The freeze in section 5 protected the defects it named, and a later plan of this shape needs a
  read-and-verify pass over the frozen categories.** This is the final gate's own
  `trace-to-request` finding and it is the strongest argument in the record for that gate existing.
  Section 5 forbids a sweep from moving a figure, a hedge, a condition, an evidence label, a
  cross-reference target or the direction of an asymmetry. Nine phases read that correctly, as a
  prohibition on *changing* them, and so produced zero detections in those categories across the
  whole plan. The gate then found six there, including the blocker. A frozen category is precisely
  the one nobody may fix in passing, which makes it the one most in need of being checked on
  purpose, and no phase owned that.
- The register target is the risk manual's v4, not the trader manual's own earlier voice.
- Bold survives for a rule the reader follows and a caution that protects them from a loss.
  Definitions and evidence labels go italic. Parallel structure is not a reason to promote or
  demote a span; where a section's bold sits on an observation and its instruction sits plain, the
  bold moves to the instruction.
- The comparator for the front page is the risk manual's own front page, not its chapters.
- The "Read this before anything else" blockquote is a prose box rather than a rule box, so it
  follows the risk manual's prose box: bold on the cautions, plain on the explanation. The spec's
  blockquote exclusion covers rule boxes, which this is not.
- Epigraphs land in phase 6, after the sweep has set the register the opening has to match. Chapter
  0 stays bare and the front page stays bare.
- Epigraphs are chosen against the whole of section II at once rather than chapter by chapter, so
  that an author collision with the risk manual is avoided wherever the pool holds a better fit.
  II-46 Feynman is excluded outright, because the library records no settled source for it.
- An opening carries no figure of its own. Chapter 3's first draft quoted two accurate hour
  comparisons and they were removed: an opening that carries a figure creates a second place for
  that figure to drift, and the risk manual's openings quote none. A figure the previous opening
  already carried stays, because removing one is a frozen-category change.
- The reflow is confined to blocks a run actually changed.

**OPEN.**

- Eight frozen-category body defects raised with the operator and not yet ruled. They are
  contradictions between chapters over figures, hedges and evidence labels, so a sweep may not
  touch them in either direction. Listed in the Part B gate application, `eb417cd`.
- `trace-to-request` was not run at the Part A gate. It folds into the phase 9 final review.

**INCIDENT, 2026-08-18.** The Part A and Part B gate reports were never written to a tracked file.
Both were returned into a context window, read, applied, and lost. What survives of them is the
commit message of the change that applied each one, which records what was fixed and not what was
found. This is the failure the gate-report rule in `AGENTS.md` exists to prevent, and it ran twice
here without being noticed. It is not recoverable and it is not a schedule item. Forward fix: the
Part C reviewer writes its own report to the path named under NEXT before it returns anything.

---

**Opened 2026-08-11** on the operator's ruling that the risk manual as it now stands is the standard
and the trader manual follows it. This document is the design authority for v3. It supersedes
`PLAN-v2-restructure.md` as the statement of *what the manual is and how it is being changed*, and it
inherits that document's §4 writing contract and §7 research strategy unchanged. Where the two
disagree about structure or numbering, this one wins. `PLAN-v2-restructure.md` is not edited, and
`STRUCTURE.md` is older still and is superseded by both.

---

## 1. What v3 is

Three things are open, and only one of them is voice.

**The register.** The risk manual went through a v3 and then a v4 after the trader manual was last
touched. The old note calling the trader manual the tone benchmark was written before any of that
and is stale. The target is the risk manual's v4 register, written down in
`~/.claude/agents/manual-voice-sweep.md` and visible in the nineteen risk chapters on disk.

Measured with `scripts/manual_check.py` over all twelve trader chapters against all nineteen risk
chapters, on the day this plan opened:

| | trader manual now | risk manual now | the target |
|---|---|---|---|
| bold-led paragraphs | 648 of 1,075 (60%) | 54 of 1,015 (5.3%) | roughly 5% |
| bold spans | 1,005 | 412 | rules and cautions only |
| contractions | 108 (9 per chapter) | 402 (21 per chapter) | roughly 20 per chapter |
| I / my / me | 23 | 8 | "we" |
| generic he / him / his | 5 | 1 | "you" or "they" |
| third-party mentions | 9 | 0 | none |
| epigraphs | 0 of 12 | 18 of 19 | all but chapter 0 |

The risk manual's *rejected* v3 intermediate sat at 42 to 51% bold-led. The trader manual is on the
far side of the version that was judged wrong, so this is not a near miss on a preference.

**Volume profile.** The Notion statement that the operator does not use volume profile is stale; he
has since ruled that it is applied throughout, including in the code. The v1 archive taught the
subject properly and the v2 rewrite kept the findings while deleting the teaching. Phase 3 repairs
that.

**The week.** Section 3.9 was left thin because C-017's provenance was unresolved. The operator has
now answered: the weekly pattern is mostly his own, with research supplying the words for what he was
already seeing, and it applies to all three products. That unblocks a chapter of its own.

---

## 2. Structure

Adopted 2026-08-11. Three named parts, a new chapter for the week, and the renumber that follows.

```
Part A. Reading the market
  0  How to read this manual                       no epigraph, matching the risk manual
  1  How price moves                               + value defined here
  2  Reading the state of the market               + value as the measurement of balance
  3  Where you are in the day                      retitled; 3.9 moves out
  4  Where you are in the week                     NEW
  5  Who is in the market and how they are positioned    was 4
  6  The markers, and what they mean when          was 5

Part B. Trading it
  7  Building a trade idea                         was 6
  8  Worked scenarios                              was 7
  9  Getting in, managing, getting out             was 8
 10  Risk and survival                             was 9

Part C. Yourself and your tools
 11  Working with machine information              was 10, retitled
 12  Trading psychology                            was 11, previously absent from the README
```

Chapters 3 and 4 take parallel titles on purpose. The parallel is how the week fits in with the rest
of the manual; peer status with the day is how it stands out.

Chapter 11's retitle is not cosmetic. `PLAN-v2-restructure.md` §3 already respecified it as
tool-agnostic doctrine, with the screen tour moved to `user-manual-seed/terminal-views.md`, and the
file never caught up. The platform ruling settles it: these two manuals point at the platform and
never describe it, because that detail belongs to the BookSmart user manual.

### The word "Part" is retired as a name for a chapter

The v2 manual used "Part 3" to mean chapter 3. That collides with Part A, B and C, so every such
reference now reads "chapter 3". This affected roughly 290 references across the live document set.

---

## 3. Three numbering schemes coexist in this directory

This is the trap that phase 1 found, and it is recorded here because any future sweep will hit it.

- **The v1 scheme.** `chapters/archive-v1/`, in which Part 2 was Timing, Part 4 Positioning, Part 5
  Signals, Part 6 Scenarios, Part 8 Risk and Part 9 the system chapter.
- **The v2 scheme.** The twelve chapters as they stood before this renumber.
- **The v3 scheme.** What is on disk now.

**Three live documents are written entirely in the v1 scheme and must be excluded from every
renumber.** Two of them say so in their own text:

| Document | How it is known |
|---|---|
| `reviews/doctrine-review-2026-08-04.md` | States that it was run against the first draft and that every "Part N" means the old Part N |
| `STRUCTURE.md` | States that its chapter numbering is the old numbering |
| `sprints/trade-management-sprint.md` | No declaration. Proven by title comparison: v1 §8.1 is the noise-floor section the sprint names, while v2 §8.1 is "The order" |

The first renumber pass rewrote all three, including the sentence in which the doctrine review
declares its own scheme. All three were reverted. Excluding them is a correctness requirement, not a
tidiness preference.

`claims-register.md` carries a **mix** of v1 and v2 section references, which is why a bare `§N.M`
in that file may never be bulk-rewritten. Phase 1 repaired only those references it could resolve
structurally: a `§M.K` that follows a `chapters/NN-...` link on the same line must have `M == NN`.
Everything else was read and judged individually.

---

## 4. Phases

**Phase 1. Structure.** *Done 2026-08-11.* Nine chapter files renamed, roughly 290 references
rewritten, the README rebuilt into three part tables, the stale status line and the stale register
count (61, against 113 claims actually present) corrected.

**Phase 2. Source staleness.** Re-read `sources/cpc-assessment.md` and the claims register for any
other decision resting on a premise the operator has since overturned. Changes no chapter; produces
a list.

**Phase 3. Value and volume profile.** Define value in chapter 1, where two undefined uses already
sit, because chapter 1 is about equilibrium and the value area is what equilibrium looks like on a
chart. Build the measurement in chapter 2 beside §2.4 and §2.5: the value area, the point of
control, high and low volume nodes, how they are built, what a developing value area does in each of
the three states, and the two decision-relevant things v2 dropped, which are the
widening-through-the-day artefact and excursion against migration. Repair chapter 6's antecedent.
All three products. Every restored claim gets a register row.

**Phase 4. The week.** New chapter 4, seeded from 3.9 and extended with what the sources hold and the
manual never published: the weekly structure itself, holiday-shortened weeks (never registered as a
claim at all), month-end and quarter-end effects (C-041, registered and explicitly not testable on
roughly six monthly expiries, so it enters as a calendar hazard sourced from the exchange calendar),
and the news reset rule (C-018, registered, testable but expensive, currently in no chapter). C-014,
C-015 and C-016 do not change: the Friday ATR claim stays unsupported, weekday volume stays refused,
and session shares stay killed.

**Phase 5. Voice sweep.** Twelve existing chapters plus the two new bodies, run one chapter at a time
against `manual-voice-sweep.md`. Bold survives only for a rule the reader follows and a caution that
protects them from a loss; definitions and evidence labels go italic, not plain. Removal must be
even-handed, because the known failure mode is stripping cautions faster than instructions and
leaving warnings quieter than orders. Contractions roughly doubled. "I" resolved to "we", except
genuine single-person research judgements, which are reported rather than converted. Generic "he" to
"you" or "they", with care for the passages that describe a trader who is deliberately not the
reader. Third-party mentions removed. Desk scenes demoted rather than deleted: abstraction first,
example after. **Gate: an xhigh review after each of Part A, Part B and Part C.**

**Phase 6. Openings and epigraphs.** Thirteen chapters get a v4 opening: epigraph, why it matters,
the structure of the problem. Chapter 0 stays bare and the front page stays bare. Section II of
`docs/epigraph-library.md` is the reserved pool. Every epigraph verified against its source before it
ships, then `epigraph-notes.md` as back matter, one short paragraph each, pointing forward and giving
nothing away.

**Phase 7. Reference apparatus.** A glossary, additive only, since the writing contract still
requires every term of art to be defined at first use in running text. One new evidence label,
*asserted*, glossed as stated from experience at the desk and not measured here: phase 4 needs it and
the front page already describes C-109 in those words while having no label for it. The other five
risk-manual labels are not imported, because they earn their place in a manual that does arithmetic
and simulation and this one does measurement and convention. Final README rebuild and register
reconciliation. *Closed: the register holds 119 claims, C-000 to C-118, which is what the front page
already printed, and C-118 now cites chapter 0 by heading name rather than by the dead §0.5.*

**Phase 8. Practice document.** `practice.md`, split from the chapters the way the risk manual's is,
built on the five market-reading mastery markers. Markers 1 to 4 are drillable today with a notebook.
Marker 5, telling why a trade failed, needs trade records and is blocked; it ships as a named gap
with the trigger for revisiting it, not as a drill that cannot be run.

**Phase 9. Final gate.** A max-effort review over the whole manual.

*Closed: `5359da8` saves the report and `f256763` applies all twenty two findings. It ran two axes
separately, defects and `trace-to-request`, and the second axis is where the value was: it found
that this plan's own frozen-claims rule had been read as a prohibition and never as a checklist,
which is recorded in DECIDED above.*

---

## 5. Claims are frozen

No phase here is a research phase. Across every sweep and every rewrite, none of the following may be
introduced, altered or removed: a figure, percentage, count, ratio or table cell; a hedge that
reports real uncertainty; a condition attached to a claim; an evidence label, its class or its scope;
a cross-reference target; the direction of an asymmetry. Phases 3 and 4 add claims, and each addition
gets a register row before it enters a chapter.

---

## 6. Out of scope

- **Re-measuring the contaminated claims.** C-023, C-036, C-055, C-056, C-057, C-058, C-059 and
  C-081 are affected by contract-roll contamination and have not been rebuilt on front-month bars.
  That is research work. It blocks nothing here, but it does mean the README's provisional excursion
  figures (1.29R / 1.06R / 1.18R) keep their *provisional as of 2026-08-05* label through every
  phase. That label is a frozen hedge.
- **The 178 unread journal screenshots.** A separate mining pass.

---

## 7. Verification

Every check carries a positive control, because most of them pass on empty output.

| Phase | Check | Control |
|---|---|---|
| 1 | Link and reference resolver over the live document set | A planted broken link must be reported |
| 1 | Masked-digit multiset diff against the pre-renumber commit | A planted `8.7% -> 9.7%` must read as drift while a legal `8.3 -> 9.3` does not |
| 3, 4 | `manual_check.py --baseline`, every drift traced to a register row | A fabricated claim id must return nothing in either direction |
| 5 | `manual_check.py --bold` before and after; `decontract.py` list read before any edit | Counts reported per chapter against the risk-manual distribution |
| 5, 6 | Dash scan in Python for em dash, en dash and prose double hyphen | A planted string containing all three must fire |
| 6 | Every epigraph checked against its source; every section reference resolved against headings on disk | A fabricated section number must not resolve |
| all | Heading and table integrity diff against the previous commit | A planted heading change must be reported |

A renumber does not leave figures untouched, and an early draft of this plan wrongly said it must.
Renumbering chapter 8 to chapter 9 renumbers its sections 8.x to 9.x by design, so the check is that
every moved digit belongs to a heading, a chapter reference or a file path, and that no digit inside
a measurement moved. That is what the masked-digit diff tests.

`grep -P` fails in this locale, so every Unicode scan runs in Python. Commits stay path-scoped to
`docs/trader-manual/` and `docs/epigraph-library.md`, because a second session shares this working
tree.
