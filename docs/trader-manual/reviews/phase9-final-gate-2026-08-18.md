# Phase 9 final gate: BookSmart trader manual

```
STATUS: complete
LAST UPDATED: both axes finished. Axis 1 carries 20 verified findings. Axis 2 carries 6.
              Every candidate resolved; nothing is left in a holding bucket.
LEGS: opus: complete, this file.
      second leg: NOT DISPATCHED, and this is a SINGLE-LEG gate, not a council. This agent
      carries no Agent tool and the Bash tool is inert in this environment (verified:
      `git log --oneline -3` returned no output), so no second model was reachable from
      here. Read the verdict with that in mind.
CULL: 32 raw candidates -> 20 verified Axis 1 findings + 6 Axis 2 findings (4 of the 6
      restate an Axis 1 defect from the request side, so the distinct defect count is 22)
      -> 12 refuted or resolved as no defect -> 3 open questions -> 8 already open with the
      operator and not re-raised.
SEVERITY: 1 blocker, 13 major, 6 minor.
VERDICT: fix-first.
NOTE: Edit is disabled in this session, so this file was rewritten whole on every checkpoint.
```

Subject: whole BookSmart trader manual at commit `d9961ba` on `main`.
Scope: `docs/trader-manual/chapters/00-*.md` .. `12-*.md`, `README.md`, `glossary.md`,
`practice.md`, `epigraph-notes.md`, and the "Where these are placed in the trader manual"
section of `docs/epigraph-library.md`.

Two axes, run separately: Axis 1 defects, Axis 2 `trace-to-request`.

---

## Tool caveat that affects every negative result in this report

`Grep` rooted at `docs/` returns **nothing**, because `docs/*` is gitignored and ripgrep
honours it; `Grep` rooted at `docs/trader-manual/` or deeper returns results normally,
because an explicitly named root is not itself filtered. Measured this run: the pattern
`470 on gold|347 gold` rooted at `docs` returned "No matches found", and the same pattern
rooted at `docs/trader-manual` returned both sites.

Consequence: **a zero from a `docs`-rooted grep is not evidence of absence.** Every
negative claimed in this report was re-run from `docs/trader-manual/` or from the single
file. A later reader repeating a check must do the same.

**A second trap, and it cost this review two wrong statements before it was caught.** A
pattern like `chapter 4` does not match `chapters 3 and 4`, and a pattern like
`chapters? [0-9]+( and [0-9]+)*4` does not either if it requires a trailing digit. This
report twice claimed "no chapter cites chapter 4" on such a grep, and both times it was
wrong. The reliable form is to search for the bare joiner (`and 4\b`, `, 4\b`) as well as
the phrase. Anything in this report of the shape "X appears nowhere" was re-run that way.

---

## Axis 1: defects

Severity: **blocker** = wrong in a way that can cost a reader money or that the manual's
own data refutes; **major** = a figure, span, or cross-reference that contradicts another
document in scope; **minor** = local, no reader consequence.

Every finding carries file and line at `d9961ba`, the text at fault quoted, the
contradicting source quoted and cited, and a minimal replacement.

**Numbering.** F1 to F24 with no gaps and nothing dropped. The apparent jumps are findings
that live in another section: **F11, F12 and F14 are in Refuted**; **F13** was the
cross-reference sweep, which finished clean except for the one failure now written up as
F17, and is recorded under Refuted as resolved; **F16** was the placeholder for
`epigraph-notes.md` and the epigraph-library section, which were read and produced F22, F23
and F24. No number was allocated and abandoned.

---

### F1 [blocker] The gold hourly-spread claim is inverted, and the manual's own table refutes it

`chapters/02-reading-the-state-of-the-market.md:120-121`

> Its widest hour is more than three times its quietest, which
> is the largest spread of the three products, and both of the extremes sit outside New York hours.

Repeated in the same chapter's evidence summary, `02-...:550-551`:

> measured hour by hour,
> gold's spread between its widest and quietest hour is the largest of the three products.

**Why it is wrong.** Chapter 3's own hourly table, `chapters/03-where-you-are-in-the-day.md:74-99`,
gives widest-to-quietest for each product:

| product | widest | quietest | ratio |
|---|---|---|---|
| GC | 20.65 (09:00) | 6.90 (16:00) | **2.99x** |
| ES | 25.75 (10:00) | 7.00 (06:00, 23:00) | **3.68x** |
| NQ | 184.25 (10:00) | 48.25 (06:00) | **3.82x** |

Gold's hourly spread is the **smallest** of the three, not the largest. Two other chapters
say so in plain words.

`chapters/03-where-you-are-in-the-day.md:147-150`:

> *Between individual hours* it is the opposite way round, and gold is the trap. Its widest hour is
> about three times its narrowest, from 6.90 at 16:00 to 20.65 at 09:00.
>
> That spread is not unusual in itself. ES and NQ both vary a little more, closer to four times.

`chapters/09-getting-in-managing-getting-out.md:105-106`:

> The danger is not that
> gold varies more than the index products, because it varies slightly less.

So the manual states the comparison three times and gets it backwards once, in the chapter
that a reader meets first, and repeats the backwards version in that chapter's summary.

**A second arithmetic error in the same clause.** 20.65 / 6.90 = **2.99**, so "more than
three times" is also false on the table. 3.5 says "about three times" and 9.3 says "from
about 7 in its deadest hour to about 21 in its most active" (`09-...:104-105`), both of
which are right. Chapter 2 is the only site that rounds it upward.

**A third site, in the drill sheet.** See F18. The inversion has already been copied out of
chapter 2 into `practice.md`, where it is scored as a pass or a fail.

**Where it came from**, which matters because it will otherwise be reintroduced.
`reviews/v2-eleven-chapter-review-2026-08-05.md:76` records the fix that created it:

> Gold's widest hour is more than three times its quietest, the largest spread of the three products.
> **Fixed in 2.3 and in every consumer** (9.3, 3.5, chapter 8 scenario 8).

The correction to 2.3 was right in substance (the session table must never size a stop on
its own) and carried a wrong comparative into the chapter. 3.5, 9.3 and chapter 8's
scenario 8 were all written to the correct comparative and all three are clean today. 2.3
was not.

**Trader safety.** The sentence sits three lines above `02-...:123-124`, "Use chapter 3.3 to
judge an hour, and to size a stop." A reader who takes "gold has the largest hourly spread"
at face value will treat gold as the product most in need of hourly stop adjustment and ES
and NQ as least, which is the wrong way round on the manual's own numbers.

**Minimal replacement**, at `02-...:120-121`:

> Its widest hour is about three times its quietest, and its quietest hour, 16:00, falls inside
> New York hours.

and at `02-...:550-551`:

> measured hour by hour, gold's widest hour is about three times its quietest.

Dropping the comparative rather than reversing it is the smaller change and loses nothing:
the paragraph's point is that gold's *session* averages hide its *hourly* variation, which
is true and is what 3.5 and 9.3 both argue.

**Frozen-claims note.** PLAN-v3 section 5 forbids a sweep from altering the direction of an
asymmetry. This is a direction-of-asymmetry defect that already exists in the text, so
fixing it is a claims change and belongs to the operator, not to a voice pass.

---

### F1b [major] "Both of the extremes sit outside New York hours" contradicts chapter 3 in the same sentence

`chapters/02-reading-the-state-of-the-market.md:121`

> and both of the extremes sit outside New York hours.

**Why it is wrong.** The extremes named are gold's widest hour (09:00, 20.65) and its
quietest (16:00, 6.90), from `03-...:74-99`. Chapter 3.5 says the quietest one is inside:

`chapters/03-where-you-are-in-the-day.md:133-134`:

> Gold's quietest hour of the entire day is 16:00 ET, at 6.90. That is
> inside regular trading hours.

Chapter 2 defines the term itself at `02-...:106`: *"New York hours" here means 09:30 to
16:00 New York time*. The 09:00 hour straddles the 09:30 open and the 16:00 hour is the
close. Neither is "outside New York hours" on chapter 2's own definition.

**Minimal replacement.** Delete the clause. It is doing no work that the following
sentence ("Gold is the product where the session table will mislead you most") does not
already do.

Reported separately from F1 because it is a different error in the same sentence and a fix
to one does not fix the other.

---

### F2 [major] Chapter 8 compares a filtered ES event count against an unfiltered gold one, and points at a chapter that gives a different number

`chapters/08-worked-scenarios.md:577-579`

> On ES and NQ the sample is far too small to say anything at all: 16
> absorption events on ES, against 470 on gold. Chapter 6 gives the numbers.

**Why it is wrong.** The source table, `findings/marker-and-exit-studies-2026-08-04.md:30-34`:

| marker | product | events | after the complete-window filter | kept |
|---|---|---|---|---|
| absorption | ES | 91 | **16** | 18% |
| absorption | GC | 470 | **347** | 74% |
| absorption | NQ | 91 | **40** | 44% |

16 is ES **after** the complete-window filter. 470 is gold **before** it. The two numbers
are on different bases. Like for like the comparison is 16 against 347, or 91 against 470.
As printed it reads as 29 to 1 when the honest figures are 22 to 1 or 5 to 1.

The pointer compounds it. Chapter 6 does not give 470.
`chapters/06-markers-and-what-they-mean-when.md:695`:

> All 347 gold absorption events came from 23 trading days

So a reader who follows "Chapter 6 gives the numbers" finds a different number for the same
quantity with nothing to explain the gap.

**Refutation attempted.** 470 does appear elsewhere as a live figure:
`findings/state-split-cost-2026-08-08.md:91` gives GC absorption "470 plus 72" over 31 days
with events. But that is the **later, 2026-08-08** accrual count, and on that same table ES
is **122**, not 16. So there is no reading on which 16 and 470 belong to the same table.
The finding stands.

**Minimal replacement**, at `08-...:578-579`:

> On ES and NQ the sample is far too small to say anything at all: 16
> absorption events on ES after filtering, against 347 on gold. Chapter 6 gives the numbers.

---

### F3 [major] The front page's status line describes work that PLAN-v3 records as complete

`README.md:11-13`

> *Status:* third draft in progress, 2026-08-18. All thirteen chapters are written and the voice
> sweep is complete. The chapter openings, the epigraphs and the reference apparatus are still
> outstanding, and so is everything under *What is missing*.

**Why it is wrong.** `PLAN-v3.md`'s STATUS block records phases 5 through 8 as complete with
shas: chapter openings 0 to 10 at `a93d2ee` (phase 6), the glossary at `7de364c` (phase 7),
`practice.md` at `c446e3a` (phase 8), the Part C gate at `06adb88`, and phase 6 closed
including the epigraph-library table and `epigraph-notes.md` at `e73a03e`. All three of the
things this line calls outstanding are on disk: every chapter opens with an epigraph except
chapter 0 and the front page, which carry none by operator ruling; `glossary.md`,
`practice.md` and `epigraph-notes.md` all exist and are linked from `README.md:89-91` in
the same file.

This is the front page telling a reader that the apparatus it links to two sections lower
does not exist yet.

**Minimal replacement:**

> *Status:* third draft, 2026-08-18. All thirteen chapters are written, the voice sweep is
> complete, and the chapter openings, epigraphs, glossary, drill sheet and epigraph notes are
> in place. What remains is everything under *What is missing*.

**Note.** This is the single most visible line in the manual and it is the one a reader uses
to decide how much of the document to trust. It is also the line most likely to have been
missed by a per-phase review, because each phase checked its own deliverable and none owned
the front page's summary of all of them. See Axis 2 M1: correcting this exact line was a
named phase 1 deliverable, so this is a regression rather than an oversight.

---

### F4 [major] The movement figures are eight weeks, and two chapter summaries call them three months

`chapters/02-reading-the-state-of-the-market.md:86`

> **They come from about eight weeks of trading, so treat every number here as good to about fifteen
> percent either way.**

`chapters/02-reading-the-state-of-the-market.md:543-544`, the same chapter's evidence summary,
about the same table:

> *Measured on our own data:* the typical movement figures in 2.3, on three months of data through
> August 2026

`chapters/03-where-you-are-in-the-day.md:68`, on the hourly table:

> *Rebuilt 5 August 2026* over eight weeks, using only the
> contract that was actually being traded at the time.

`chapters/03-where-you-are-in-the-day.md:408` and `:412`, that chapter's summary:

> and 3.5. Three months of data through August 2026, using only periods where our record is
> ...
> One limitation to hold. Three months is a single set of market conditions.

**Why eight weeks is the right figure.** `findings/stop-floors-rebuilt-2026-08-05.md:62`:

> three products measured over the **same eight weeks**, so they can be compared with each other.

and `:169-170`:

> **It also means the floor is not a constant.** A number measured over eight weeks describes those
> eight weeks. Gold's floor was 14.70 in April and 10.10 in July, and both were correct at the time.

Chapter 9.3 has it right as well, `09-...:94`: "Each comes from about eight weeks".

**Mechanism.** Three months is the span of the *raw* record. The 2026-08-05 rebuild restricted
every figure to the contract actually being traded at the time, which is what cut it to eight
weeks; see `findings/contract-roll-contamination-2026-08-05.md`. Sections 2.3, 3.3 and 9.3 were
updated to the rebuilt span. The two chapter summaries were not.

**Trader safety.** Overstating the span by half makes the plus-or-minus-fifteen-percent band
look better founded than it is, and both summaries are the sections chapter 0 tells the
reader to read first if short of time (`00-...:135-137`).

**Minimal replacement.** At `02-...:543-544` and `03-...:408`, replace "three months of data
through August 2026" with "about eight weeks of front-month data through August 2026", and at
`03-...:412` replace "Three months is a single set of market conditions" with "Eight weeks is a
single set of market conditions".

**Not the already-open record-span item.** The operator's frozen list carries a span
contradiction about the *trader's own trade records* ("several separate weeks" against "four
separate dated days across two weeks" against chapter 7's "thirteen trading days"). This is a
different quantity: the span of the *movement measurement*. The two should not be merged.

See also Q2, which is a consequence of this one inside chapter 4.

---

### F5 [minor] Missing preposition in chapter 10's closing section

`chapters/10-risk-and-survival.md:359-360`

> The fifth cannot: *are you in a fit state to be doing this at all?* It belongs
> chapter 12, which is where the answer lives

**Why it is wrong.** "It belongs chapter 12" is missing its preposition. Every other
cross-reference in the manual reads "belongs in" or "belongs to"; compare
`11-working-with-machine-information.md:19`, "belongs in a user manual".

**Minimal replacement.** "It belongs in chapter 12, which is where the answer lives".

---

### F6 [major] Chapter 7 sends the reader to chapter 3 for the week, which chapter 4 now owns

`chapters/07-building-a-trade-idea.md:100-101`

> *What usually follows from here.* Given the state you identified in chapter 2 and the time of day and
> week from chapter 3, what normally happens next?

**Why it is wrong.** Chapter 3 is *Where you are in the day* and every one of its eleven
sections is day-scoped: 3.1 the correction, 3.2 the trading day, 3.3 the hourly table, 3.4
the three periods, 3.5 gold's clock, 3.6 the quiet hours, 3.7 what each session does, 3.8
session-to-session carry, 3.9 scheduled events, 3.10 clock problems, 3.11 what was removed.
The week is chapter 4, added by PLAN-v3 phase 4, whose own opening says so:
`chapters/04-where-you-are-in-the-week.md:1`, "# Chapter 4. Where you are in the week".

**The glossary already has this right, and says the chapters outrank it.**
`glossary.md:80-82`, the *context* entry:

> The first of the three questions behind a trade idea. Chapter 7, section 7.2. It answers what is
> realistically on the table today, given everything that has already happened. Chapters 2, 3 and 4
> are the material it is answered from.

and `glossary.md:18-19`:

> **Nothing here overrides a chapter.** If a definition below and a chapter disagree, the chapter is
> right and this file has an error in it.

So on the glossary's own precedence rule the reader is sent back to 7.2, which is the wrong
one of the two.

**The wider fact, and it is the more serious half.** Searched with the bare joiner as well as
the phrase (`and 4\b`, `, 4\b`, `chapters? 4\b`) across the thirteen live chapters, **exactly
one chapter body cites chapter 4**, and it is a hand-off list rather than a use:

`chapters/01-how-price-moves.md:19-20`:

> The chapter owns the mechanism and hands on the rest. Reading it goes to chapter 2, timing it to
> chapters 3 and 4, and the question of who the patient side is to chapter 5.

Outside the chapter bodies it is cited by `00-how-to-read-this-manual.md:173` (the
reading-order list), `practice.md:283`, `glossary.md:81`, `epigraph-notes.md:52` and
`claims-register.md:1524-1531`. Chapter 4 meanwhile cites chapter 3 eleven times
(`04-...:7, 18, 23, 58, 87, 151, 158, 209, 212, 261, 321`). **Nothing in Part B or Part C
cites chapter 4 at all**, and 7.2 is the single place in Part B where the week enters the
process.

*Corrected twice during this review.* An earlier draft said "no chapter cites chapter 4",
which was wrong because the grep pattern could not match "chapters 3 and 4". The statement
above is the re-run.

Chapter 7 also has a bullet at `07-...:91-93` headed *"Where are we in the week."* which
cites nothing.

**Minimal replacement**, at `07-...:100-101`:

> *What usually follows from here.* Given the state you identified in chapter 2, the time of day from
> chapter 3 and the place in the week from chapter 4, what normally happens next?

and at `07-...:91-93`, append a pointer to chapter 4.

**Why a per-phase review could not catch this.** Phase 4 built chapter 4 and phase 4's own
deliverable is complete and good. What phase 4 did not do is re-point the consumers of the
week reading, and no phase owned that. This is the composition failure the final gate exists
for, and it is the clearest instance of it in the manual. Axis 2 M2.

---

### F7 [major] Chapter 5 attributes to chapter 3.8 a measurement that chapter 3.8 does not contain

`chapters/05-who-is-in-the-market.md:388-391`

> *The overnight crowd in 5.8 is convention, and the crude version has been measured.* Whether the
> whole overnight move continues or reverses at the New York open was tested, split by the size of the
> move, and it found nothing on any product. A large overnight move did not behave differently from a
> small one. Chapter 3.8 carries the numbers.

**Why it is wrong.** Chapter 3.8 carries no split by size of move. Its whole measurement is
`03-where-you-are-in-the-day.md:273-284`:

> Across 82 days on ES and gold and 76 on NQ, comparing the overnight move with the New York session
> that followed:
>
> | | overnight move continued | what pure chance gives | correlation |
> |---|---|---|---|
> | ES | 56.1% | 51.9% | +0.07 |
> | GC | 39.0% | 49.3% | -0.18 |
> | NQ | 52.6% | 51.6% | +0.08 |

One split only, and it is by product. And 3.8's own statement of what it tested is narrower
than chapter 5's: `03-...:293-296`, "It says the *direction* of the overnight move, taken
alone, does not predict the day... This measurement tested the crudest possible version of
the question and the crude version failed."

**Refutation attempted, and it fails.** The phrase "split by the size of the move" and the
sentence "a large overnight move did not behave differently from a small one" appear at
exactly one place in the whole of `docs/trader-manual/`, which is `05-...:390` itself.
Searched: `size of the move|large overnight|by size|tercile|quartile`, case-insensitive,
across chapters, findings, README, the register, `RESUME-STATE.md`, `sources/` and the
reviews, with `archive-v1` excluded. No such measurement exists in any of the manual's
sources.

**Why it matters more than a bad citation.** 5.8's claim is about *a strong push in the
final hours* before the open. The paragraph immediately following, `05-...:393-397`, concedes
that the measurement "covered the whole overnight session" and therefore does not settle 5.8,
"But it does mean the burden of proof has moved. Treat this as a reason to be slower to join
a move that is already old". The burden shift is bought with the size split. Without it, the
measurement is a test of direction only, which does not speak to move size at all, and the
burden does not move. The paragraph then tells the reader not to fade an old move on the
strength of it, which is advice founded on a measurement that was not run.

**Minimal replacement:**

> *The overnight crowd in 5.8 is convention, and the crudest version has been measured.* Whether the
> direction of the overnight move continues or reverses at the New York open was tested, and it found
> nothing on any product. Chapter 3.8 carries the numbers. Whether a large overnight move behaves
> differently from a small one has not been measured.

and either delete the burden-shift sentence at `05-...:394-395` or re-found it on something
that exists.

---

### F8 [major] The heavy-volume rule is stated four ways and two of them disagree

`chapters/06-markers-and-what-they-mean-when.md:64-66`, in the opening section, which is
where a reader meets the rule first:

> A mismatch only counts if the effort was genuinely heavy for the time of day. Light trade with no
> progress is not a mismatch. It's a quiet market. *Heavy means about twice the typical five minute
> bar for that hour*, and 6.1 explains why the phrase "for that hour" is doing most of the work.

`chapters/06-...:90-97`, the section that owns the rule:

> *How much is heavy.* **Heavy is between one and a half and two times the typical five minute bar
> for that hour of the day.** This has been measured on all three products and they agree closely: ES
> 1.67 times, gold 1.80 times, NQ 1.63 times.
> ...
> **Lean to the low end in the busy hours and the high end in the quiet ones.** The multiple is not the
> same all day. It runs near one and a half between ten and two in New York, and near two overnight.

**Why it is wrong.** "About twice" names the *ceiling* of a one-and-a-half-to-two band whose
three measured centres are 1.63, 1.67 and 1.80, and it drops the hour qualifier that 6.1
calls decisive. In the New York hours, where most trades are taken, 6.1's own figure is "near
one and a half". A reader who takes the opening statement at face value applies 2.0x through
the 10:00 to 14:00 hours and will not register heavy volume there at all, which silences
every mismatch marker in the chapter during the busiest part of the day.

**Second site.** `06-...:585-586`:

> The rule in 6.1 is a multiple, not a number, and the multiple is the same on all three products.

6.1 gives three different multiples and describes them as agreeing "closely", which is what
the source says (`findings/volume-thresholds-2026-08-05.md:78`, "Close"). "The same" is a
step past "closely".

**Third site, in the drill sheet, and it is the one that hardens the error.** See F19.
`practice.md:193-194` copies the "the same on all three products" wording out of `06-...:585`
and attributes it to 6.1, which is the section that gives the three different numbers.

**Minimal replacement**, at `06-...:65-66`:

> *Heavy means between one and a half and two times the typical five minute bar for that hour*, nearer
> the low end in the busy hours, and 6.1 explains why the phrase "for that hour" is doing most of the
> work.

and at `06-...:586`: "and the multiple is close to the same on all three products."

---

### F9 [major] The plus-or-minus-fifteen-percent shorthand understates NQ, in the direction that makes a stop too tight

`chapters/09-getting-in-managing-getting-out.md:94-97`

> *They are also not precise, and you should treat them accordingly.* Each comes from about eight
> weeks and is good to roughly fifteen percent either way. The ES figure could honestly be anywhere
> from about 13 to about 18, and the NQ figure from about 88 to about 123. **Round them up rather than
> down.**

**The intervals themselves are correct.** `findings/stop-floors-rebuilt-2026-08-05.md:66-73`
gives 95% bootstrap bands resampling whole trading days:

| | session | published | rebuilt | 95% band | days |
|---|---|---|---|---|---|
| ES | New York | 17.75 | 15.50 | 13.25 to 18.25 | 31 |
| GC | New York | 11.80 | 11.60 | 10.50 to 13.20 | 31 |
| GC | outside | 11.30 | 11.10 | 10.30 to 12.10 | 41 |
| NQ | New York | 119.50 | 100.25 | 88.25 to 122.75 | 32 |
| NQ | outside | 65.00 | 63.50 | 57.75 to 69.12 | 40 |

**What is wrong is the shorthand around them.** The six bands are not fifteen percent either
way and they are not the same width as each other:

| | lower | upper |
|---|---|---|
| ES New York | -14.5% | +17.7% |
| GC New York | -9.5% | +13.8% |
| GC outside | -7.2% | +9.0% |
| NQ New York | -12.0% | **+22.4%** |
| NQ outside | -9.1% | +8.9% |

NQ's New York upper bound is half again as far out as the shorthand says. The manual states
the flat fifteen percent three times, and two of those carry no band at all:
`02-reading-the-state-of-the-market.md:86` ("good to about fifteen percent either way") and
`10-risk-and-survival.md:61` ("Each of those figures is good to about fifteen percent either
way, so use them as a scale and round up rather than down").

**Trader safety, and it is the wrong direction.** 10.2 is the section that owns the stop
rule, and its reader gets the shorthand and no band. A trader who rounds NQ up from the
shorthand reaches 115. The honest upper bound is 123. 9.3 says of exactly this: "A stop set
at the low end of that range is doing the exact thing this section warns against."

The source anticipated this. `findings/stop-floors-rebuilt-2026-08-05.md:176-177`:

> - **C-053 keeps its numbers within their bands but loses its false precision.** The manual must
>   print the band, or print a rounded number and say the sample is 31 days.

9.3 prints the band for ES and NQ. 2.3 and 10.2 print neither the band nor the day count.

**Fourth site, and it turns the shorthand into a grading rule.** See F20. `practice.md:183-184`
and `:304` make the fifteen percent the pass mark of a drill.

**Minimal replacement.** At `10-...:61` and `02-...:86`, replace "good to about fifteen
percent either way" with "good to between ten and twenty percent either way, widest on NQ",
or carry 9.3's bands.

---

### F10 [minor] The front page's delta-thrust triple is unlabelled, and the bullet above it primes the wrong order

`README.md:140`

> - The 10-minute delta thrust. 43.9 / 45.5 / 46.9%, *below 50 on all three.* Kept as a caution.

**Why it is wrong.** `claims-register.md:372` (C-022) labels the three:

> favourable-exceeds-adverse excursion in 43.9% of firings on NQ (N=187), 45.5% on ES (N=145), 46.9%
> on GC (N=143)

so the source order is NQ, ES, GC. The bullet immediately above it, `README.md:137`, runs
"GC 57.5%, ES 53.9%, NQ 51.7%", which is GC, ES, NQ. A reader carrying that order into the
next bullet reads gold as the worst of the three when it is the best of the three.

**Prior adjudication, and why this gate grades it differently.**
`reviews/partc-voice-sweep-gate-2026-08-18.md:508-512` raised the same line (then at
`README:128`) and refuted it, correctly, *as a sweep finding*: "the triple carries no product
labels in either direction, so nothing moved, and a voice sweep has no business adding labels
to a frozen figure. Left as a pre-existing ambiguity, not a finding." That reasoning is sound
for a voice sweep and does not bind a final gate, whose subject is the manual rather than the
sweep. A pre-existing ambiguity on the front page is in scope here.

**Severity is minor and stays minor.** All three figures are below 50, the claim is kept as a
caution rather than as a permission, and no trading decision turns on which product is which.

**Minimal replacement:**

> - The 10-minute delta thrust. NQ 43.9, ES 45.5, GC 46.9%, *below 50 on all three.* Kept as a caution.

---

### F15 [minor] Chapter 5's evidence summary says the chapter has no measurement behind it, eleven lines after citing two

`chapters/05-who-is-in-the-market.md:399-400`

> *Not measured and it matters.* This chapter has no measurement behind it at all.

**Why it is wrong.** The same summary block cites two measurements above it: `05-...:376`
points at chapter 6.6, and `05-...:388-391` at chapter 3.8 (the sentence F7 is about).
Read literally the claim is self-contradicting inside one block.

**Refutation attempted, and it half succeeds.** The intended reading is almost certainly "no
measurement of *this chapter's own subject*", which is positioning and dealer hedging, and on
that reading it is true and is the manual at its most honest. Two things keep it as a finding
anyway. The sentence as printed is absolute, and it is printed under an evidence label, which
is the one register in this manual where the words are held to a fixed meaning
(`00-...:81-132` evidence taxonomy; `PLAN-v2-restructure.md:155-157` writing contract, "Nothing
may simplify a claim while it simplifies a sentence").

**Direction is safe**, which is why it is minor: the error understates the evidence rather
than overstating it. No reader risks more because of it.

**Minimal replacement:**

> *Not measured and it matters.* Nothing in this chapter's own subject, who is positioned and how
> they hedge, has been measured here. The two measurements cited above belong to other chapters.

---

### F17 [major] All three of chapter 10's cross-references into the risk manual resolve against the archived v1 numbering

Three sites, all in `chapters/10-risk-and-survival.md`.

`10-...:176-177`:

> When the firm has
> already drawn a line that does not move, that line is what your size should answer to. The risk
> manual's chapter 04 does it that way and says why.

`10-...:189-190`:

> ... size against the distance to the limit that ends the account, and the step down
> happens on its own at the balance where it should. See its chapters 04 and 07. **The numbers there
> depend on that account's terms and do not carry to any other arrangement.**

`10-...:240-241`:

> The risk manual's chapter 04 turns this measurement into a hard rule of
> one open position at a time, for that reason rather than for this one.

**Why they are wrong.** The live risk manual is version 4, dated 2026-08-10
(`docs/risk-manual/README.md:3`, "Version 4, 2026-08-10. Nineteen chapters in two parts, plus
a reference section"), and its numbering is:

| number | file | subject |
|---|---|---|
| 04 | `04-the-stop-is-a-measurement.md` | the noise floor under a stop distance |
| 05 | `05-what-the-account-actually-watches.md` | the trough, and what the account reads |
| 06 | `06-the-size-of-one-position.md` | the sizing rule |
| 07 | `07-the-size-of-one-day.md` | the daily loss limit |
| 08 | `08-two-positions-at-once.md` | correlated positions |
| 11 | `11-the-risk-ramp.md` | the step down and the way back |

Risk chapter 4 is the stop-distance chapter. It contains no prop-account material at all: a
grep of it for `prop|firm|maximum loss|headroom|the line that|refill` returns four hits, none
of them about an account limit (`04-...:73, 87, 140, 155`). So each of the three citations
lands on a chapter about something else.

The correct targets are all findable and all say the thing chapter 10 describes:

- "size against the distance to the limit that ends the account" is risk `06-...:220`, "**No
  position ever risks more than one fifth of the distance to the floor.**"
- "the step down happens on its own" is risk `06-...:179`, "loss makes the next position
  smaller on its own, without you deciding anything, on the day you are".
- "the trigger, and what brings you back to normal size" is risk chapter 11, *The risk ramp*.
- "a hard rule of one open position at a time" is risk `08-...:26`, "The default is one
  position at a time, and this chapter prices the exception rather than only".

**Where the wrong numbers came from, which is what makes this a composition defect rather than
three typos.** The risk manual's own superseded first draft used exactly the cited numbering:
`docs/risk-manual/chapters/archive-v1/04-position-size.md` and
`archive-v1/07-the-risk-ramp.md`. And `archive-v1/04-position-size.md:280` is verbatim the
material `10-...:240` attributes to "chapter 04":

> - **One open position at a time.** Equity reads the sum of everything open, so two correlated

So chapter 10 was written against the v1 risk manual and never re-pointed when the risk manual
restructured to v2/v4. The trader manual's own front page marks that archive as unusable:
`README.md:198`, "**Every file in it carries a do-not-trade-from-this banner**".

**Trader safety.** `README.md:98` and `:100` both send the reader here: chapter 10 is one of
the two "if you read nothing else" chapters, and `README.md:100` is explicit, "Chapter 10
twice refuses to give you a fraction, because it does not know your account. If you trade a
prop account, that manual does know it and answers." `10-...:185` then promises "*If you
trade a prop account, this section has been answered*" and hands over a number that resolves
to the noise-floor chapter. A prop trader who follows it finds no fraction, no trigger and no
way back, and the most likely conclusion is that the manual was wrong to say the question had
been answered.

**Minimal replacement:**

- `10-...:177`: "The risk manual's chapter 6 (The size of one position) does it that way and
  says why."
- `10-...:189`: "See its chapters 6 (The size of one position) and 7 (The size of one day),
  and chapter 11 (The risk ramp) for the trigger and the way back."
- `10-...:240`: "The risk manual's chapter 8 (Two positions at once) turns this measurement
  into a hard rule of one open position at a time".

Naming the chapter as well as numbering it is what the risk manual does everywhere in its own
prose (`docs/risk-manual/README.md:35, 40`; `06-...:12-17`), and it is what would have made
this defect visible the first time anyone read the sentence. Axis 2 M3.

---

### F18 [major] The drill sheet scores a reader against the inverted gold claim

`practice.md:186-189`

> **Drill 2b. The gold check.** Do drill 2a on gold at two hours far apart in the day. Section 2.3
> says gold's session figures are close while its hourly spread is the largest of the three products,
> and that the session table is where a gold trader gets misled. This drill is that warning turned
> into a mark.

**Why it is wrong.** It restates F1's inverted claim, correctly attributed to 2.3, which is
where the inversion lives. Gold's hourly spread is 2.99x against ES 3.68x and NQ 3.82x
(`03-...:74-99`), so it is the smallest of the three.

**Why it is worse than a third copy of F1.** The other two sites are prose a reader passes
through once. This one is a **drill the reader repeats**, and its closing sentence, "This
drill is that warning turned into a mark", makes the inverted comparative the thing being
scored. A reader who does drill 2b as written comes away having practised the wrong belief.

It also means F1 cannot be fixed in chapter 2 alone. Any fix has to carry here, and the
drill's own text names its source, so the propagation is discoverable by grep on "2.3".

**Minimal replacement:**

> **Drill 2b. The gold check.** Do drill 2a on gold at two hours far apart in the day. Section 2.3
> says gold's session figures are close while its hourly figures are not, and that the session table
> is where a gold trader gets misled. This drill is that warning turned into a mark.

---

### F19 [major] The drill sheet propagates F8's over-statement and attributes it to the section that refutes it

`practice.md:191-195`

> **Drill 2c. Cold, once, on the five minute bar.** Chapter 6, section 6.15, gives what a normal five
> minute bar looks like. Read it once to check your eye against the data, then go back to watching the
> screen. Section 6.1 makes the point that the rule is a multiple rather than a number, and the
> multiple is the same on all three products, so this is a calibration you do once rather than a table
> you carry.

**Why it is wrong, twice over.**

First, the attribution. The sentence "the multiple is the same on all three products" is
`06-...:585-586`, which is chapter 6's closing summary. **Section 6.1 says the opposite**, at
`06-...:92-93`: "This has been measured on all three products and they agree closely: ES 1.67
times, gold 1.80 times, NQ 1.63 times." Three numbers, described as close, not as the same.
So the drill cites 6.1 for a claim 6.1 contradicts.

Second, the consequence the drill draws from it. "So this is a calibration you do once rather
than a table you carry" is a *procedural instruction* built on the multiple being identical.
It is not: 6.1 spreads the three products over 1.63 to 1.80, and `06-...:96-97` spreads the
same product across the day, "near one and a half between ten and two in New York, and near
two overnight". On the chapter's own figures the calibration is neither once nor
product-independent.

**Trader safety.** This is the same direction as F8 and one step further. A reader who
calibrates once, on one product, at one time of day, and then applies it everywhere, will
under-register heavy volume in the New York hours on ES and NQ, which is where the mismatch
markers in chapter 6 are supposed to fire.

**Minimal replacement:**

> **Drill 2c. Cold, once, on the five minute bar.** Chapter 6, section 6.15, gives what a normal five
> minute bar looks like. Read it once to check your eye against the data, then go back to watching the
> screen. Section 6.1 makes the point that the rule is a multiple rather than a number, so what you
> are calibrating is the ratio; the multiple itself runs from about one and a half in the busy New York
> hours to about two overnight, and 6.1 gives it per product.

---

### F20 [major] The drill sheet turns the fifteen percent shorthand into a pass mark

`practice.md:183-184`

> Section 2.3 asks you to treat every figure there as good to about fifteen percent either way, so
> right means inside that band rather than on the digit.

`practice.md:304`, in the progression ladder:

> your guess in drill 2a lands inside the fifteen percent section 2.3 allows, on every session

**Why it is wrong.** F9 establishes that the real 95% bands are not fifteen percent either
way and are not the same width per product
(`findings/stop-floors-rebuilt-2026-08-05.md:66-73`). NQ's New York band runs to **+22.4%**.

**What that does to the drill.** Drill 2a asks the reader to guess a typical half hour and
then mark it right or wrong. A reader who guesses 120 on NQ in the New York session is
**inside the measured band** (88.25 to 122.75) and is marked **wrong** by this rule, because
115.3 is where fifteen percent stops. The ladder at `:304` then requires "on every session"
before the reader may advance.

So the shorthand has been promoted from a hedge into a scoring gate, and the gate is tighter
than the measurement on the one product where the measurement is widest. The manual is
training the reader to hold a tighter belief about NQ than its own data supports, and 9.3's
warning ("A stop set at the low end of that range is doing the exact thing this section warns
against") is exactly about that belief.

**Minimal replacement.** Either carry 9.3's per-product bands into the drill, or widen the
mark:

> Section 2.3 asks you to treat every figure there as approximate, so right means inside the band
> chapter 9.3 gives for that product rather than on the digit. The band is widest on NQ.

**Note on ordering.** F20 is a consequence of F9 and cannot be fixed independently of it. If
F9 is fixed by carrying the bands, this site has to be re-pointed at the bands too, or the
drill silently keeps the old tolerance.

---

### F21 [major] "The most expensive mistake" is attributed to 7.7, which calls it the most common

`chapters/07-building-a-trade-idea.md:402-403`, section 7.7, *The four ways this goes wrong*:

> *Working backwards.* You see something interesting, then build context to justify it. This is the
> most common failure and it's almost undetectable from the inside, because the reasoning you produce
> is genuinely good reasoning.

Two documents in scope quote it back as a different superlative.

`chapters/08-worked-scenarios.md:19`:

> three you will find it, and section 7.7 explains why that is the most expensive mistake available.

`glossary.md:74-76`, the *confirmation* entry:

> **Reasons are always
> available, so looking at confirmation before context is settled is how an idea gets built
> backwards**, which section 7.7 names as the most expensive mistake in the chapter.

**Why it is wrong.** 7.7 names four failures and ranks exactly one thing about them, which is
frequency. It states no cost ranking at all, and none of the four carries a measured cost. So
"the most expensive mistake available" and "the most expensive mistake in the chapter" are
both claims the cited section does not make, and the second one is stated as a quotation of it.

**The glossary contradicts itself on this, in the same file.** Its *working backwards* entry,
`glossary.md:388`, has it right:

> 7.7, names it the most common way a trade idea fails, and the hardest to catch from the inside,

So `glossary.md` says "most expensive" at `:76` and "most common" at `:388` about the same
sentence of the same section. `glossary.md:18-19` settles which is right: "**Nothing here
overrides a chapter.** If a definition below and a chapter disagree, the chapter is right and
this file has an error in it."

**Why it is major rather than minor.** Cost and frequency are different claims and this manual
is unusually careful about that distinction everywhere else; it is the whole content of
`README.md:135-146`, the *measured and not established* block. Upgrading a frequency
observation to a cost ranking is the register error the writing contract exists to prevent,
and it is done here in the reader's two most-used lookup surfaces, the scenario chapter's
opening and the glossary.

**Minimal replacement.** At `08-...:19`: "section 7.7 explains why that is the most common
mistake available." At `glossary.md:76`: "which section 7.7 names as the most common failure
in the chapter." Either is a one-word change and neither touches a figure.

---

### F22 [minor] The epigraph notes make a market claim in a file that declares it makes none

`epigraph-notes.md:5`

> It is optional. No chapter depends on it, and nothing here is a claim about markets or about
> your account.

`epigraph-notes.md:69-72`, the chapter 5 note:

> Some of the people trading against you have already given up the ability to choose. What they do
> next follows from a commitment they made earlier, which makes them the most predictable participants
> in the market and the least interested in your idea.

**Why it is wrong.** "The most predictable participants in the market" is a market claim, it
is unhedged, it carries no evidence label, and it is stronger than the chapter it introduces.
Chapter 5's own evidence block says the opposite about its footing,
`05-who-is-in-the-market.md:399-400`: "*Not measured and it matters.* This chapter has no
measurement behind it at all."

I read all thirteen notes against this test. This is the only one that fails it. The chapter
2, 11 and practice-sheet notes come close but each stays inside its quotation's own claim; the
rest are about the manual, the reader or the method.

**Direction.** It over-states rather than under-states, which is why it is worth reporting at
all in optional back matter.

**Minimal replacement:**

> Some of the people trading against you have already given up the ability to choose. What they do
> next follows from a commitment they made earlier rather than from your idea. Schelling is where that
> shape was first written down clearly, and chapter 5 is careful about how little of it is measured.
> Section 5.3 says which way it points.

---

### F23 [minor] "Only three of the quotations come from anyone writing about trading" does not hold against the thirteen that shipped

`epigraph-notes.md:7-10`

> Only three of the quotations come from anyone writing about trading. The rest are from physics,
> philosophy, war, systems, medicine, strategy and psychology, and they were chosen that way on
> purpose: a market claim in an epigraph reads as evidence, and an epigraph is not evidence of
> anything.

**Why it is wrong.** The thirteen quotations that shipped, verified against the chapter files
themselves and not against this page, are Kuhn *The Structure of Scientific Revolutions*,
Meadows *Thinking in Systems*, Feynman *The Character of Physical Law*, Hume *An Enquiry
Concerning Human Understanding*, Schelling *The Strategy of Conflict*, Gawande *The Checklist
Manifesto*, Rumelt *Good Strategy/Bad Strategy*, Clausewitz *On War*, Spiegelhalter *The Art
of Statistics*, Gigerenzer *Risk Savvy*, Lewis *The Undoing Project*, Thaler *Misbehaving*,
and Duke *Thinking in Bets* on the practice sheet. **None of the thirteen cited works is about
trading.**

**Refutation attempted.** A generous reading gets to three by counting Lewis, Thaler and Duke
as money-adjacent. Three things argue against it. The notes' own descriptions do not treat any
of them as trading writers, and the Duke note explicitly places her elsewhere ("Duke names it
in the setting where it is easiest to see", meaning poker). The sentence's stated purpose is
that a market claim in an epigraph reads as evidence, which would make three exceptions
something the page needs to explain and it explains none. And the number reads like a carry
from the risk manual's pool, which does contain markets writers (Marks, Douglas, Bernstein,
Mauboussin), where the trader pool does not.

**Why it is worth a line at all.** The claim is checkable in one pass by a reader and it is
wrong in the direction that makes the page look less careful than it is. The honest number
makes the argument stronger, not weaker.

**Minimal replacement:**

> None of the quotations comes from anyone writing about trading. They are from physics, philosophy,
> war, systems, medicine, strategy and psychology, and they were chosen that way on purpose: a market
> claim in an epigraph reads as evidence, and an epigraph is not evidence of anything.

If three exceptions were intended, name them.

---

### F24 [minor] The epigraph library's placement table prints one title differently from the chapter it records

`docs/epigraph-library.md:500`, in the "Where these are placed in the trader manual" table,
whose column header is *source as printed*:

> | 11. Working with machine information | II-7 Lewis | *The Undoing Project* (2016) | ...

**Why it is wrong.** What is printed is the full subtitle, in both places a reader meets it:
`chapters/11-working-with-machine-information.md:5` and `epigraph-notes.md:133` both read
*The Undoing Project: A Friendship That Changed Our Minds* (2016).

Trivial, and reported only because that column's entire job is to record what was printed,
and because `PLAN-v3.md:294` makes "every epigraph checked against its source" a verification
row. This is the one row where the record and the printed text differ. The other twelve match
exactly, as does the practice sheet's.

**Minimal replacement.** Print the subtitle in the table, or add "(subtitle dropped here)".

---

## Refuted, and resolved-as-no-defect

Kept so a later reader does not re-raise them, and so the cull is auditable.

- **F11** `README.md:191`, "**The gate.** 119 claims". **Refuted.** A count of claim-row headings in
  `claims-register.md` returns exactly **119**, and phase 7 records the same range, C-000 to C-118.
- **F12** `README.md:114`, "printed to a precision 31 trading days cannot support", read as a third
  span contradicting F4's eight weeks. **Refuted.**
  `findings/stop-floors-rebuilt-2026-08-05.md:66-73` gives 31 usable days for ES New York and GC New
  York, 32 for NQ New York and 40 to 41 for the two outside-hours rows, all inside the same eight
  weeks. Thirty-one usable days inside eight weeks is not a contradiction, it is the day count of the
  same measurement. README is right and specific here.
- **F13** The cross-reference sweep. **Resolved, not a finding in itself.** Every section and chapter
  reference out of all thirteen chapters, `glossary.md` and `practice.md` was resolved against the
  headings on disk. All resolve except the three risk-manual pointers, which are F17. Specifically
  checked and correct: 12.1, 12.2, 12.3, 12.7, 12.8 from chapter 0; 1.2, 2.4, 2.6, chapters 2, 5, 6
  and "chapters 3 and 4" from chapter 1; 3.3, 9.3, 1.10 from chapter 2; 3.2, 3.6, 3.8, 3.9, 3.11,
  6.14 from chapter 4; 6.6 from chapter 5; 2.3, 2.4, 3.3 from chapter 6; 2.6, 3.3, 5, 9.3, 9.4, 1,
  7.7, 6 and "chapters 9 and 10" from chapter 8; 3.3, 10.2 from chapter 9; 9.11, 9.7, 9.8, 9.9, 10.3,
  10.4 from chapter 10; 3.3, 7.2, 10.2, 10.5 from chapter 11; 9.4, 9.7, 9.8, 10.2, 10.3, 10.4, 10.5,
  10.6 from chapter 12; 2.3, 3.3, 5.3, 6.15, 12 and chapter 4 from `practice.md`; 2.1, 7.2, 7.4, 7.7
  from `glossary.md`.
- **F14** Chapter 8's eleven scenarios run 1, 2, 3, 4, 9, 10, 11, 6, 5, 7, 8 in file order, suspected
  of being an unexplained reordering. **Refuted.** `08-...:26-45`, "How the chapter is arranged",
  states the grouping explicitly: the scenarios are ordered by market state, and the file order is
  what that grouping produces. The chapter says what it is doing.
- **F16** `epigraph-notes.md` and the epigraph-library section. **Resolved**; they produced F22, F23
  and F24, and cleared four checks: all twelve chapter epigraphs match the notes verbatim; the
  practice sheet's does too; "Three authors also appear in the risk manual" is exactly right (Meadows
  at trader 2 and risk 3, Gawande at trader 6 and risk 15, Feynman at trader 3 and risk 13, from
  different books); and none of the thirteen is on the library's four-substitution punctuation list,
  so the trader notes correctly carry no punctuation note where the risk notes do.
- **The *arithmetic* label, suspected of being a risk-manual label imported against phase 7's
  decision.** `PLAN-v3.md:247-249` says the risk manual's other five labels "are not imported", and
  `09-...:626` ("*Arithmetic, not opinion:*") and `02-...:562` ("*Mechanism, and it is arithmetic:*")
  use it. **Refuted.** Chapter 0's own thirteen-label taxonomy defines *Arithmetic* at `00-...:81`
  in the trader manual's own words, independently of the risk manual's six
  (`docs/risk-manual/chapters/00-...:86, 90, 95, 98, 102, 107`). Both uses are legitimate, and
  `00-...:135` sanctions per-chapter phrasing of the closing block. Recorded because already-open
  item 7 is about 10.6's *use* of the label on a measured claim, and a reader who confuses the two
  will "fix" the wrong thing.
- **C-041's sample size, suspected of contradicting chapter 4.** `claims-register.md:619` says
  "~6 monthly expiries and ~2 quarter-ends" and `04-...:345` says "About three month ends and one
  quarter end". **Refuted as a chapter defect.** Monthly *expiries* and month *ends* are different
  events, and the same register row's notes at `:623` end with the chapter's own wording. The one
  real mismatch, ~2 quarter-ends against one, is inside the register, which is out of scope.
- **Chapter 12's run arithmetic**, checked and correct. `12-...:68-74`'s coin-flip table (97 / 81 /
  55 / 97 / 81 percent) reproduces the exact run probabilities for 100 Bernoulli trials at p=0.5; a
  Poisson approximation gives 95 / 78 / 53, and the exact values are the printed ones. `12-...:100-101`
  ("a 91% chance of five losses in a row somewhere and a 71% chance of six") and `12-...:108-110`
  ("about nine times in a hundred; twelve, under three") all reproduce at gold's measured long-side
  loss rate of 54.5% from `09-...:141`, carrying the same approximation offset. `10-...:196-197`
  states the same two figures and agrees. **No defect.**
- **Chapter 9's internal arithmetic**, checked and correct: both 9.4 baseline tables sum to 100.0%,
  the finished-trade rates recompute, 9.5's R-ratios recompute from 9.4's excursion figures, the
  spread-cost fractions recompute, the breakeven rates are right, and 9's closing block's "four
  limits" are four. **No defect.**
- **Chapter 6's per-product heavy multiples** 1.67 / 1.80 / 1.63, suspected of not reproducing from
  the 6.15 table. **Refuted.** They reproduce exactly once the two session-boundary hours are
  included, which is what `findings/volume-thresholds-2026-08-05.md:72-76` does with its 23-hour
  count. Gold reproduces at 1.800 against the published 1.80 over the 23 hours it publishes. See Q1
  for the part of this that is a genuine open question rather than a defect.
- **Chapter 5's citation of 3.8 as the overnight-continuation section.** **Refuted as a pointer
  defect**: 3.8 is indeed *What carries from one session into the next*. What survives is F7, which is
  about the content attributed to it, not the section number.
- **Chapter 8 scenario 8's gold figures and its stop instruction.** Suspected of conflicting with
  9.3. **Refuted, and both are right.** `08-...:452-453`'s 17.80 at 21:00 and 8.60 at 14:00 are exact
  against `03-...:97` and `03-...:90`, and 17.80 is indeed gold's second-highest cell. `08-...:462-463`
  ("Size the stop from the hourly figures in chapter 3.3, not from the session table in chapter 9.3")
  is word for word what 9.3 itself instructs at `09-...:110`.
- **`practice.md:283`'s use of chapter 4**, suspected of over-reading it. **Refuted.** "Chapter 4 is
  the reason no gate below asks for a rate: it says thirteen of anything settles nothing" is exactly
  what `04-...:9-10` says. Correct, and the drill sheet is the only place in the manual that uses
  chapter 4 as a live constraint on something else.
- **Chapter 9's "one six-month period", suspected of being a fourth span against F4's eight weeks.**
  **Refuted.** `09-...:618` states a *limitation*, that everything in the chapter comes from one
  six-month period and one volatility regime. Eight weeks sits inside six months, so the statement is
  weaker than the chapter's own numbers and not in conflict with them.

## Open questions

Neither confirmed nor refuted, and deliberately not mixed with the findings.

- **Q1** The heavy multiples 1.67 (ES) and 1.63 (NQ) are computed over **23 hours**
  (`findings/volume-thresholds-2026-08-05.md:72-76`), which includes the 09:00 and 16:00 hours that
  chapter 6 twice declares have no normal bar and therefore no heavy threshold (`06-...:112-115` and
  `06-...:619-622`). Those two hours are the range outliers on both products (ES to 2.93, NQ to 2.73).
  Recomputing from the 6.15 table over the 21 hours the chapter does publish gives ES 1.56 and NQ 1.53.
  Gold, which has no excluded hour, reproduces at exactly 1.800 against the published 1.80, which is
  what makes the ES and NQ gap attributable to those two hours rather than to arithmetic. Whether the
  headline multiple should exclude them is a question for whoever owns the finding, not a manual
  defect: the chapter reproduces its source faithfully, and the direction is conservative, since the
  published multiple is the higher one.
- **Q2** `04-where-you-are-in-the-week.md:259` says "Three months of records contain about three month
  ends and one quarter end", and the chapter counts about thirteen of each weekday. Thirteen Mondays
  is thirteen weeks, which is three months, not the eight weeks F4 establishes for the movement
  figures. This is probably not a contradiction: chapter 4 rests on the *unrebuilt* record (its own
  evidence block calls it the weakest in Part A) while 2.3, 3.3 and 9.3 rest on the front-month
  rebuild. But the manual never says the two chapters run on different spans, and after F4 is fixed a
  reader will meet "eight weeks" in chapter 3 and "thirteen Mondays" in chapter 4 with nothing to
  reconcile them. Whoever fixes F4 should decide whether chapter 4 needs a sentence.
- **Q3** Phase 5's numeric targets cannot be verified from here. `PLAN-v3.md:106` measures the register
  with `scripts/manual_check.py`, and the STATUS block reports the results (bold-led 60% to roughly 5%,
  contractions 1.3 to 7.2 per thousand with a mean of 5.0, front page bold-led 70.6% to 0%). Running
  that script needs a shell and the Bash tool is inert in this environment, so **the voice sweep's
  quantitative claims are unverified by this gate**, in either direction. What was verified by reading
  is the qualitative half: third-party mentions are at zero, no live chapter carries a code reference,
  and the one-name-per-thing vocabulary holds.

## Already open with the operator, not re-raised

Recorded only so a later reader can see they were met and deliberately passed over.

1. Sub-1R targets, 9.6 against 9.11 item 3. **Already open.**
2. The short-side bar, chapter 8's 55 to 58% against chapter 9's 54 to 56%. **Already open.**
   Note in passing: `12-...:88-89` prints the same short-side figures as 56.3 / 54.5 / 56.2, so the
   top of the range is 56.3 rather than 56. Same item.
3. The NQ overnight spread, "close to six" in 9.2 against "over six" in 9.5. **Already open.**
4. The record span, "several separate weeks" (`10-...:105`) against "four separate dated days across
   two weeks" (`10-...:391`) against chapter 7's "thirteen trading days" (`07-...:476`).
   **Already open.** F4 above is a different span and is not this item.
5. 9.4 promoting an absence of evidence to a negative finding. **Already open.**
6. 10.4's "both of those inversions" having no antecedent, at `10-...:215`. **Already open.**
7. 10.6 labelling the ES/NQ counting rule *arithmetic*, at `10-...:380-382`. **Already open.**
   One clarification that affects the fix and nothing else: the *label* is legitimate, because
   chapter 0 defines *Arithmetic* at `00-...:81` as one of its own thirteen. The item is whether the
   ES/NQ correlation is arithmetic, which it is not. See the Refuted section.
8. Chapter 6's "One question" section saying "Three warnings" at `06-...:59` then running four
   paragraphs (`06-...:61, 64, 68, 71`). **Already open.**

---

## Axis 2: trace-to-request

Run separately from Axis 1 and after it, so neither masked the other. `trace-to-request` was never
run on this manual, which is why this gate is at max.

**Where the requests live**, most authoritative first, as the skill's step 1 requires:

1. `docs/trader-manual/PLAN-v3.md`: the nine phases (§4), the frozen-claims rule (§5), the structure
   (§2), what is out of scope (§6), the verification table (§7), and the DECIDED block.
2. The approved plan's own text quoted inside PLAN-v3, principally the DECIDED entries.
3. `docs/trader-manual/PLAN-v2-restructure.md` §4, the writing contract, inherited unchanged by
   `PLAN-v3.md:91`.

Three lists, kept apart and unranked against each other.

### Missing: asked for, and not there

**M1 [major] Phase 1's front-page status-line fix has regressed, in the opposite direction.**
`PLAN-v3.md:204-206` lists as a phase 1 deliverable: "the README rebuilt into three part tables, the
stale status line and the stale register count (61, against 113 claims actually present) corrected."
Two of those three hold today: the three part tables are at `README.md:57, 69, 78`, and the register
count is right at `:191`. The status line is stale again, now describing the openings, the epigraphs
and the reference apparatus as outstanding after phases 6, 7 and 8 shipped all three. This is F3. It
is *missing* rather than merely wrong because a named deliverable was undone by later phases and no
phase re-owned it.

**M2 [major] Phase 4 created chapter 4 and nothing re-pointed its consumers.**
`PLAN-v3.md:220-226` specifies chapter 4's contents in detail and every item landed (see the phase
table below). What no phase owned is the reverse direction: which existing chapters should now cite
it. The result is the one-way dependency in F6. `PLAN-v3.md:158-159` states the intent explicitly,
"Chapters 3 and 4 take parallel titles on purpose... peer status with the day is how it stands out",
and the manual does not read that way from inside: chapter 3 is cited from six chapters and chapter 4
from one hand-off list.

**M3 [major] No verification row covered a reference into the other manual.**
`PLAN-v3.md:294` is the phase 6 row: "Every epigraph checked against its source; every section
reference resolved against headings on disk", with the control "A fabricated section number must not
resolve". That check is scoped to headings *on disk in this manual*. Chapter 10's three pointers are
chapter references to a *different* manual, given as bare numbers in prose. Nothing in §7 covers
them, which is how three wrong pointers survived a phase 1 link resolver, a Part B voice gate and a
Part C gate. This is F17.

**M4 [major] `practice.md` shipped with no gate against the chapters it quotes.**
`PLAN-v3.md:236` puts a gate after each of Part A, Part B and Part C, all of which are voice gates
over chapters. Phase 8 has no gate of its own in §4. The drill sheet then shipped restating three
chapter claims, two of them wrong (F18, F19) and one hardened from a hedge into a pass mark (F20).
§5 freezes figures and hedges "across every sweep and every rewrite", so the drill sheet was inside
the freeze and outside every check of it.

### Unasked: there, and nobody asked for it

**U1 [minor] The word *asserted* exists on the front page and in no chapter.**
`PLAN-v3.md:246-247` asked for "One new evidence label, *asserted*, glossed as stated from experience
at the desk and not measured here: phase 4 needs it". What shipped is `README.md:203` glossing
*asserted* as "(stated from time at the screen and not measured here)", chapter 0's thirteen-label
list carrying that concept under the name *Stated from time at the screen* (`00-...:102`), and
chapter 4 using the chapter-0 name (`04-...:334`). A case-insensitive search for `asserted` across
all thirteen chapters returns nothing. So a reader meets a label word on the front page, is told at
`README.md:204` that "Chapter 0 carries the full list", and does not find that word there.
Nothing is broken by it and the inline gloss does the work; it is a fourteenth name for a thing that
already had one.

**Nothing else.** I looked for scope creep against the plan and found none. Every prohibition the
plan carries is holding: zero code references in live chapters, zero third-party mentions (against
nine at the plan's baseline), no platform description anywhere in chapter 11, no "Part N" used as a
chapter name in any live document, and the vocabulary rules from `PLAN-v2-restructure.md:147-150`
hold (no "stop-loss", no "price level", and the single live "regime" at `09-...:618` is "volatility
regime", a different concept with no substitute name in the manual).

### Misread: a different reading of what was asked

**X1 [major, and it is the finding of this axis] §5's freeze was read as "do not touch these" and
never as "these are the class of thing to check".**
`PLAN-v3.md:264-267` freezes, among other things, "a cross-reference target" and "the direction of an
asymmetry". Three of this gate's findings are exactly those two categories: F1 is a reversed
asymmetry, F17 is three wrong cross-reference targets, F21 is a superlative changed between a source
and the two documents quoting it. All three pre-date v3 and all three passed through every v3 phase
untouched, because each phase correctly read the freeze as a prohibition on *changing* them.

That reading is right for a voice sweep and it is why §5 produced no detection anywhere in nine
phases. **The freeze protected the defects.** A frozen category is precisely the category nobody is
allowed to fix in passing, so it is the category that most needs an explicit read-and-verify pass,
and the plan has none. This is the observation a per-phase review structurally cannot produce, and it
is the strongest argument in the record for the final gate existing.

**X2 [minor] Phase 6's "an opening carries no figure of its own" reasoning was not carried to the
drill sheet.** `PLAN-v3.md:66-69` reasons that "an opening that carries a figure creates a second
place for that figure to drift", and removes two accurate hour comparisons from chapter 3's opening
on that ground. Two phases later the drill sheet shipped carrying restatements of three chapter
claims and became exactly the second place that reasoning predicts (F18, F19, F20). Not a rule
violation, because the rule was written about openings. The argument was available and was not
reused.

**X3 [minor, resolved] "The other five risk-manual labels are not imported" describes a manual that
already had its own.** `PLAN-v3.md:247-249` says the trader manual "does measurement and convention"
and did not import the risk manual's other five labels. Chapter 0's taxonomy is thirteen labels and
includes *Arithmetic* (`00-...:81`), which is one of the risk manual's six. **Adjudicated as no
defect**: chapter 0's taxonomy is its own and predates phase 7, and its uses at `09-...:626` and
`02-...:562` are legitimate. Recorded here only so nobody "fixes" the chapters to match the plan's
loose sentence, and because already-open item 7 sits next to it.

### Phases 1 to 4: deliverables checked on disk, not taken on trust

| phase | what was asked | what is on disk | verdict |
|---|---|---|---|
| **1** structure | nine files renamed, roughly 290 references rewritten, README rebuilt into three part tables, stale status line and stale register count corrected | thirteen chapter files in the v3 names; three part tables at `README.md:57, 69, 78` plus "Alongside the chapters" at `:85`; `:191` says 119 claims and the register carries exactly 119 rows; no live document uses "Part N" as a chapter name (the only hits are `STRUCTURE.md`, `archive-v1/`, `ste-tense-sample-2026-08-07.md` and the two plans, all declared v1-scheme or deliberately unedited) | **landed, except the status line, which is stale again: M1** |
| **2** source staleness | "Changes no chapter; produces a list" | `sources/staleness-audit-2026-08-11.md` exists, and `claims-register.md:623` records it catching a real error before chapter 4 was written ("Generalising gold's mechanism to the index products was the specific error sources/staleness-audit-2026-08-11.md §4 flagged") | **landed, and it did work** |
| **3** value and volume profile | define value in chapter 1 where two undefined uses sit; build the measurement in chapter 2 beside 2.4 and 2.5; restore the widening-through-the-day artefact and excursion against migration; repair chapter 6's antecedent; register rows | `01-...:107-115` defines *value*, *value area* and *point of control* in running text at first use, then hands construction to 2.4; `02-...:232-243` is the widening artefact including the "afternoon balanced read is partly an artefact" consequence; `02-...:247-267` is the "Excursion and migration" section with both terms defined and the timing claim marked unmeasured; `06-...:429, 464, 666` all now name chapter 2.4 as the antecedent; `02-...:562, 571, 589` carry the labels for all of it | **landed in full** |
| **4** the week | new chapter 4 seeded from 3.9, plus the weekly structure, holiday-shortened weeks, month-end and quarter-end (C-041, explicitly not testable, entering as a calendar hazard from the exchange calendar), the news reset rule (C-018); C-014, C-015, C-016 unchanged | chapter 4 carries all of it: stages in 4.1 and the pattern in 4.2, weekend arithmetic in 4.3, level crowding in 4.4, the reset rule in 4.5 (`:175`, `:340`), holiday shifts in 4.6, month and quarter end in 4.7 with `:344-346` refusing to produce a number, and 4.9 holding the three unchanged claims (Friday range removed, weekday volume refused, session shares killed). The evidence block at `:329-366` labels every one | **landed in full; only the consumers were missed, M2** |

Spot-checks on the later phases, for completeness:

- **Phase 5.** Third-party mentions 9 to **0**, verified by grep across the live chapters. No code
  references. Vocabulary rules hold. The numeric register targets are unverifiable here, see Q3.
- **Phase 6.** Thirteen openings, chapter 0 bare and the front page bare, as ruled. All twelve chapter
  epigraphs match `epigraph-notes.md` verbatim; the practice sheet's does too. Thirteen notes, one
  paragraph each, all pointing forward. "Three authors appear in both manuals" is exactly right.
  II-46 Feynman is excluded and II-2 shipped, as decided. Two small defects: F22 and F24.
- **Phase 7.** Glossary additive, about fifty entries, each naming its chapter and section. Register
  reconciled at 119. One loose end: U1.
- **Phase 8.** Five markers; markers 1 to 4 drillable without trading (`practice.md:16-19`); marker 5
  stage 3 shipped as a named gap with its trigger and its reasoning at `:345-368`, and listed as a
  gap in the closing block at `:399`. Exactly as specified. The defects in it are F18, F19 and F20,
  which are propagations from the chapters rather than departures from phase 8's brief.

---

## Verdict

**fix-first.**

**This was a single-leg gate, not a council.** No second model was reachable: this agent has no Agent
tool, and the Bash tool is inert here, which removes both routes to a second leg. Everything above is
one model at max effort. Weight it accordingly, and in particular treat the six minor findings as the
ones a second leg would most likely have disagreed with.

**Cull: 32 raw candidates, 20 verified Axis 1 findings, 6 Axis 2 findings, 12 refuted or resolved as
no defect, 3 open questions, 8 already open and not re-raised.** Four of the six Axis 2 findings
restate an Axis 1 defect from the request side rather than adding a new one, so the distinct defect
count is 22.

**One blocker.** F1, the inverted gold hourly-spread comparison, which the manual's own table refutes
and which has already propagated into a scored drill (F18).

**Thirteen majors**, of which the three that matter most are F17 (every risk-manual pointer in the
manual's most important chapter resolves to a superseded numbering), F9 with F20 (a hedge that
understates the real band on NQ in the direction that makes a stop too tight, now also a pass mark),
and F6 (the new chapter 4 is cited by nothing in Part B or Part C).

**One structural recommendation, which is the whole of Axis 2's X1.** Before the next draft, run one
pass whose only job is to *read* the frozen categories rather than to preserve them: every direction
of an asymmetry, every cross-reference target, every hedge that carries a number. Nine phases of
correct behaviour under §5 produced zero detections in those categories, and this gate found six.
