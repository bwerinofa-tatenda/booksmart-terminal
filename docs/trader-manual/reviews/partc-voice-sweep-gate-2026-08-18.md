# Part C voice-sweep gate - trader manual - 2026-08-18

```
STATUS: complete
LAST UPDATED: all nine verified findings, the ten refutations, the open question, the
  blockquote ruling, the instrument note and the citation-correction pass are on disk.
  This is the final state of the run.
CHECKED: the sweep spec (~/.claude/agents/manual-voice-sweep.md); PLAN-v3.md; all three
  scoped files read in full; every heading under docs/trader-manual/chapters/; every N.M
  cross-reference in the three files resolved against headings on disk; em dash / en dash
  / double hyphen scan; mid-sentence and sentence-initial "Chapter" scan; claims-register
  heading count; chapter 8's eleven/eight; risk-manual README rule box (:94) and prose box
  (:343); chapter 3 hourly and settlement tables; chapter 9 in full; chapter 10 sections 1
  to 4; chapter 0's evidence-label section; claims-register rows C-022, C-034, C-055,
  C-090, C-093; findings/value-area-fade-2026-08-05.md; RESUME-STATE.md; contraction
  inventory for all three files, counted and placed; every line number cited in this
  report re-resolved against the file it names.
CONFIRMED: nine findings - one blocker, one major, seven minor. Ten candidates refuted.
  One open question.
OUTSTANDING: nothing. The one thing I could NOT do is the mechanical diff against each
  file's pre-sweep parent, because the shell is inert in this session; see the instrument
  note, which states what that costs.
```

**Verdict: FIX-FIRST.** One blocker and one major, so a PASS is not available.

**Cull: 20 raw candidates -> 9 verified -> 10 refuted, 1 left open.**

Subject: Part C of the trader manual v3 voice sweep, at commit `c8b54b2`.

Scope, exactly three files:

- `docs/trader-manual/chapters/11-working-with-machine-information.md` (swept in `df1ad88`)
- `docs/trader-manual/chapters/12-trading-psychology.md` (swept in `58e6719`)
- `docs/trader-manual/README.md` (swept in `eefe216`)

---

## Instrument note: what I could not run, and what that costs

**The Bash tool is inert in this session.** `echo hello; pwd` returned nothing, and a command
redirected to a file in the scratchpad produced no file at all, so commands are not executing rather
than merely losing their output. No PowerShell tool is exposed to me. Consequences:

- **I could not run `git show c8b54b2:<path>` or any diff**, so I could not mechanically compare each
  file against its pre-sweep parent. The task's central instruction, "diff each file against its
  pre-sweep state and check every one", is therefore **not mechanically satisfied**, and this report
  should not be read as if it were. What I did instead is a source-consistency audit: every figure in
  the three files was checked against the chapter, finding or register row that owns it. That catches
  a figure that moved during the sweep whenever the sweep did not also move its source, which is the
  realistic case. It does **not** catch a figure that was already wrong before the sweep, nor a word
  silently dropped from a sentence whose earlier form I cannot see.
- I could not run `scripts/manual_check.py` or `scripts/decontract.py`. I re-derived the contraction
  counts by hand instead and they agree with the sweep's report.
- Line citations are against the working copy. `git status` at session start listed
  `docs/trader-manual/PLAN-v2-restructure.md` and `docs/trader-manual/RESUME-STATE.md` as modified
  and **neither chapter nor the README**, so the working copy should equal `c8b54b2` for the three
  scoped files and for the chapters I checked them against.

**This is the largest gap in the review.** If a shell becomes available, the frozen-claim check
should be re-run as a real diff before this gate is treated as closed. Three of the six frozen
categories - a dropped hedge, a dropped condition, a silently altered word - are only partly visible
to the substitute method.

**A correction I made to my own work, recorded because it bears on how much to trust the rest.** My
first pass cited chapter 9 with line numbers that were uniformly **15 too low**, and chapter 0 with a
number 95 too low. I caught this by re-resolving every citation against the file it names before
closing, and every chapter-9 and chapter-0 reference below is the corrected one. The *substance* of
each citation survived re-checking unchanged - the retraction, the fade result, the gold lean and the
46.9% rule all say what I reported them as saying - but a reader following the original numbers would
have landed in the wrong paragraph. Chapter 12's and chapter 8's numbers were checked the same way
and were already right.

---

## Findings

### [blocker] `chapters/12-trading-psychology.md:141`: the chapter states the opposite of the table printed five lines above it

Exact text at fault (`:133-141`):

```
| how the day turned out | the fade won | a coin flip won |
|---|---|---|
| it favoured this side | 67.0% | 69.8% |
| it fought this side | 29.4% | 25.5% |

**Read across each row and never down a column.** The rows are sorted by how the coin flip itself
did, so the top row is bound to hold the larger numbers in both columns; that part means nothing at
all. The only comparison that carries information is the one inside a row, and inside both rows the
fade lost to the coin flip.
```

**Why it is wrong.** In the second row (`:136`) the fade won **29.4%** and the coin flip won
**25.5%**. The fade *beat* the coin flip there, by 3.9 points. The sentence asserts the opposite, and
it does so in the one sentence the paragraph exists to deliver, immediately after instructing the
reader at `:138` to read across the row. Three independent sources on disk contradict it:

1. The table on the same page, `:136`.
2. `findings/value-area-fade-2026-08-05.md:52-54`, the source, which prints the excess column
   explicitly: `favoured this side ... 67.0% | 69.8% | -2.8` and
   `fought this side ... 29.4% | 25.5% | +3.9`. **One row each way, not both against.**
3. `chapters/08-worked-scenarios.md:561-562` and
   `chapters/09-getting-in-managing-getting-out.md:247-250`, which are the manual's settled wording
   for this result: **"No better than the coin flip: five points better with a range running from
   four points worse to fourteen points better."** Five points *better*, with an interval covering
   zero. Not "lost".

This is frozen category 6, the direction of an asymmetry, and it is inverted. It is also frozen
category 1 by implication, because the sentence tells the reader what two printed figures mean and
tells them wrongly. Whether the sweep introduced it or inherited it, this gate cannot pass it: a
reader who does what the bold sentence at `:138` tells them to do will read the bottom row, see 29.4
against 25.5, and find the manual's own conclusion contradicting the manual's own table.

Note that chapter 9 makes the same point without the error, at `:249-250`: "what it was really doing
was reproducing the direction the day was already going". That is the claim chapter 12 was reaching
for, and it does not require the fade to have lost both rows.

**Proposed replacement** (`:140-141`), using the manual's fixed phrasing from chapters 8 and 9 and
introducing no new figure:

```
all. The only comparison that carries information is the one inside a row, and inside a row the
fade is no better than the coin flip.
```

If the operator prefers the figures stated, the honest longer form is: *"and inside a row the fade
barely moves off the coin flip, 2.8 points worse in the top row and 3.9 points better in the bottom,
with the interval on the whole result covering zero."* That version adds figures, so it is a claims
change and belongs to the operator rather than to a sweep.

---

### [major] `README.md:30-31` and `README.md:105-106`: the front page still prints 42% as "the bar" after chapters 8 and 9 retracted exactly that sentence and the register classed it `WRONG`

Exact text at fault, first instance, inside the "Read this before anything else" box (`:29-32`):

```
> the stop where this manual says it belongs, wins about *42%* of the time. Breakeven at a 1R
> target is *50%*. Every setup in here has to beat 42% by a clear margin, and by enough to also
> cover costs. **None of them has yet been shown to.**
```

Second instance (`:105-106`):

```
- *What a random entry achieves.* 42% at 1R, resolved by which barrier price touched first. This
  is the bar (chapter 9, C-055).
```

**Why it is wrong.** `chapters/09-getting-in-managing-getting-out.md:141-145` retracts this in terms:

```
*The correction that matters more than the numbers.* This section used to say the bar was "about
42%" and applied it to every scenario in chapter 8. **That was the long side only.** Roughly half the
cards in chapter 8 are short cards, and for those the real bar is 54 to 56%. The old figure understated
their bar by about thirteen points, which is enough to make a losing short setup read as a comfortable
edge. If you have been using 42% as a general bar, stop.
```

`chapters/08-worked-scenarios.md:526-527` repeats it ("**42% is the long side only.**"), and the
manual then names the replacement: **"The bar is what a coin flip would have achieved on the same
product on the same day, taking the same side"** (`08-worked-scenarios.md:554-555`, restated at
`07-building-a-trade-idea.md:514` and argued at `09-getting-in-managing-getting-out.md:241-243`).

The front page names neither the long-side restriction nor the replacement comparator, and `:106`
asserts "This is the bar" - the sentence those chapters exist to withdraw. The instruction at `:31`
("Every setup in here has to beat 42% by a clear margin") therefore understates the bar for every
short idea in the manual by roughly thirteen points, which is the direction that loses money.

**The register settles it, and this is what turns a judgement call into a defect.** The README's own
citation is `C-055`, and that row does say at `claims-register.md:787` "**This is the bar every setup
in the manual must clear**", so the front page is reproducing its stated source faithfully. But two
later rows overtake that source:

- **`C-090` (`claims-register.md:1177-1180`) is classed `WRONG`**, and what it classes wrong is
  precisely this framing: "chapter 8's evidence footer states the bar every scenario must clear as a
  random entry winning 'about **42%** of the time'. **That is the long side only.** ... the footer
  understates their bar by roughly fifteen points."
- **`C-093` (`claims-register.md:1213-1214`) is the replacement definition**, classed `TESTED`: "**The
  bar a setup must clear is what a coin flip would have achieved on the same product, on the same
  day, taking the same side**, not a single global figure", carrying the corrected pooled rates
  **ES 43.7, GC 45.5, NQ 43.8** against C-055's superseded 42.0 / 43.1 / 39.9.

So the front page cites a row that a row classed `WRONG` was written to correct. That is not a matter
of taste, and it sits in the manual's two most-read positions: the opening box and the evidence
summary.

**Attribution.** This is almost certainly **not** sweep drift. The figures were frozen and the sweep
was right not to move them. But the sweep re-set the markup on these exact figures (`**42%**` to
`*42%*`, `**50%**` to `*50%*`) and did not report the defect, which the spec's last bullet requires:
"any defect you noticed in the body. **Report it, do not fix it.**" It is unlikely to be among the
eight frozen-category body defects the plan records as already with the operator, since those were
raised at the Part B gate whose scope was chapters 7 to 10 and not the front page.

**Proposed replacement**, minimal, at `:105-106`:

```
- *What a random entry achieves.* 42% at 1R on the long side, resolved by which barrier price
  touched first. A short in the same race wins 54 to 56%, and the bar this manual now uses is what
  a coin flip achieved on the same product, on the same day, taking the same side (chapter 9,
  C-090, C-093).
```

and at `:30-31`, inside the box:

```
> target is *50%*. Every long setup in here has to beat 42% by a clear margin, every short setup
> has to beat 54 to 56%, and both by enough to also cover costs. **None of them has yet been shown
> to.**
```

Both edits change what a claim says, so **this is the operator's call and not a sweep's**, which is
why it is reported here rather than expected of the sweeper.

---

### [minor] `chapters/12-trading-psychology.md:268`: a sentence starts with lowercase "chapter"

Exact text at fault (`:267-268`):

```
*Confirmation bias.* The general version is well known. The version that matters in this manual is
specific and worse. **chapter 6 gives you a set of markers, and once you hold a position you will
```

**Why it is wrong.** Every other sentence-initial chapter reference in this file is capitalised:
`Chapter 9.4` at `:109`, `Chapter 10.2` at `:228`, and four more. This one is not, and the reason is
mechanical: it is the only sentence-initial reference in the chapter sitting immediately behind a
`**` opener, so a regex anchored on `\. chapter` could not see it. The pass left an inconsistency the
chapter did not have before it ran, in the most visible position on the line.

**Proposed replacement:**

```
specific and worse. **Chapter 6 gives you a set of markers, and once you hold a position you will
```

I checked the opposite direction, which is the one the task flagged as the known failure - a regex
that capitalises mid-sentence. `[a-z,] Chapter` returns **no matches** in chapter 12. **The
over-capitalisation failure did not happen.** Only this single under-capitalisation did.

---

### [minor] `chapters/12-trading-psychology.md:188-189`: a reflow artifact leaves one of four parallel items wrapped differently from the other three

Exact text at fault (`:186-190`):

```
*You stop trading after a loss when your plan said to continue.* This is the quiet one, because
it looks like discipline. The tell is that you would have taken the next setup happily an hour
earlier.
*The counter:* decide in advance what ends your session. A number of losses, a loss limit, a time.
Anything decided in advance. Standing down because the last one hurt is a reaction, not a rule.
```

**Why it is wrong.** Section 12.4 runs four parallel items and in the other three the `*The counter:*`
run-in continues the line it falls on. Only the fourth begins on a fresh source line after an
eight-character line (`earlier.`) in a file that otherwise wraps at about 100 columns. It renders
identically, because a single newline inside a paragraph is a soft break, so nothing is broken for a
reader. It is a tell that this paragraph was edited and not re-wrapped, which is exactly the class the
task asked me to look for, and it is the one place in the three files where the wrap is visibly torn
rather than merely short.

**Proposed replacement** (re-wrap only, no word changed):

```
*You stop trading after a loss when your plan said to continue.* This is the quiet one, because
it looks like discipline. The tell is that you would have taken the next setup happily an hour
earlier. *The counter:* decide in advance what ends your session. A number of losses, a loss limit,
a time. Anything decided in advance. Standing down because the last one hurt is a reaction, not a
rule.
```

---

### [minor] `README.md:17-45`: the box classification call is right, but the precedent it cites was applied only halfway

**The ruling asked for, stated plainly: the operator's reading of the spec HOLDS.** The spec's
exclusion is "in a blockquote **rule box**", not "in a blockquote", and the qualifier is doing work.
I verified both shapes on the risk manual's own front page rather than taking the claim on trust:

- `docs/risk-manual/README.md:94-103` is the **rule box**. Five consecutive blockquote lines, every
  one of them entirely bold, each a clause of the sizing rule. Nothing in it is convertible, which is
  why the spec can exclude it without losing anything.
- `docs/risk-manual/README.md:343-351` is the **prose box**. It opens on a bold caution ("**No plan
  term in chapter B3 has been read off a live dashboard, and most of that table has no firm source at
  all.**") and then runs six lines of **plain** explanation.

The trader front page's "Read this before anything else" box is unambiguously the second shape: two
loss cautions and five paragraphs of explanation. Treating it as a rule box would have frozen the
most bold-heavy passage on the front page behind a clause written for a different object. **The call
is correct and should stand.**

**Where it was applied only halfway.** The risk manual's prose box sets its non-caution text
**plain**. The trader box sets its non-caution run-ins **italic**. The spec's default is plain -
"Everything else loses it", and its worked example converts a bold sentence straight to plain - with
italic reserved for three named classes: definitions, evidence labels, and foot-block run-ins. Three
of the conversions land inside a named class and are right:

- `:25-26` "It is registered as *asserted*, awaiting measurement (C-109)" - evidence label, correct.
- `:22-25` the asserted-scope sentence - carries the label and states its scope, defensible.
- `:34-38` "*measured movement*", "*measured risk geometry*" - each carries the *measured* label.

Three do not, and should be plain rather than italic:

- `:28` `*What this manual holds is the part that can be written down and checked.*`
- `:36-38` `*markers explained in context*` and `*a list of things that measurement killed*`
- `:40` `*So the job of these two manuals is a narrow one, and it is the job that decides everything.*`

**Proposed fix:** drop the emphasis markers on those three, leaving the sentences word-for-word
unchanged.

**And one rule in the box lost its bold while the two cautions kept theirs.** `:45`:

```
> Where this manual and the market disagree, the market is right.
```

That is a rule the reader is meant to follow, and following it is what stops a loss. Under the spec's
two-item keep list it qualifies on both counts, and it is the closing line of the box, which is where
a rule is least likely to be reread. **Proposed fix:** restore bold -
`> **Where this manual and the market disagree, the market is right.**`

This is the only instance of the spec's named failure mode - cautions and rules stripped faster than
other material - that I found anywhere in the three files, and it is a single span. The
even-handedness check otherwise comes back clean; see "What I verified".

---

### [minor] `README.md:189-191`: the evidence-label gloss lists four labels, and the box two hundred lines above it uses a fifth

Exact text at fault (`:189-191`):

```
*Evidence is labelled in plain words throughout the chapters:* *measured* (we ran it on our own
data), *convention* (widely used, not tested here), *mechanism* (how something works, from a
reliable source), and *not measured and it matters* (a gap, named rather than hidden). The register
behind them uses the stricter classes.
```

**Why it is wrong.** The list reads as exhaustive and is not. `README.md:25-26` uses ***asserted*** as
a label ("It is registered as *asserted*, awaiting measurement (C-109)"), and
`chapters/00-how-to-read-this-manual.md` carries ten labels in three groups, of which this gloss names
four. A reader who meets *asserted* on the same page has been handed a label the page told them does
not exist.

**Attribution and proposed fix.** `PLAN-v3.md` phase 7 already owns this: it adds *asserted* as a
formally registered label and rebuilds the front page, and it notes that "the front page already
describes C-109 in those words while having no label for it". So this is a **known, scheduled** defect
rather than sweep drift, and the correct action now is **none**. It is recorded here only so a later
reader of this gate does not raise it as new. If the operator wants it closed early, the fix is to add
`, *asserted* (stated from experience at the desk and not measured here)` to the list at `:191`.

---

### [minor] `README.md:98-99`: an asymmetry stated in the wrong direction against the manual's own table

Exact text at fault:

```
- *The shape of each product's day, in range rather than volume.* Gold's 21:00 ET hour is the
  second-best of its day. ES moves nearly as far at 20:00 ET as at 14:00 ET on one-sixth the volume.
```

**Why it is wrong.** `chapters/03-where-you-are-in-the-day.md` carries the hourly range table, rebuilt
2026-08-05 on front-month data. ES at 20:00 is **11.75**; ES at 14:00 is **11.00**. ES moves
**further** at 20:00 than at 14:00, so "nearly as far ... as" states the comparison the wrong way
round. The gold half of the same sentence checks out exactly: gold's 21:00 at 17.80 is second only to
09:00 at 20.65, which chapter 3 states in the same words.

The error is conservative - it understates the overnight case the bullet exists to make - so it costs
nothing at the desk. It is still a stated direction that the table refutes, which is frozen category
6. I could not verify the "one-sixth the volume" half at all: chapter 3 publishes range by hour, not
volume by hour.

**Attribution:** pre-existing, in all likelihood. The line survived the phase 1 README rebuild and the
sweep had no business touching it.

**Proposed replacement:**

```
- *The shape of each product's day, in range rather than volume.* Gold's 21:00 ET hour is the
  second-best of its day. ES moves slightly further at 20:00 ET than at 14:00 ET on one-sixth the
  volume.
```

---

### [minor] `README.md:123`: a contraction inside an evidence-class gloss

Exact text at fault:

```
*Measured and not established*: tested, and the result doesn't support trading on it:
```

**Why it is wrong.** This line does not describe one claim; it defines an evidence class, and it
governs the bullets under it. The spec's rule is that a contraction earns its place in a direct
instruction and usually does not "in the middle of a definition", and an evidence-class gloss is a
definition. The sweep drew this distinction correctly elsewhere on the same page - at `:166` the plain
half reads "didn't establish anything" while the bold caution beside it keeps the full form. This line
is the one place where the contraction lands on the formal half rather than the conversational one.

This is a register judgement, not a claim change: the class and its scope are untouched either way.

**Proposed replacement:**

```
*Measured and not established*: tested, and the result does not support trading on it:
```

---

### [minor] `chapters/12-trading-psychology.md:268` and `:272-273`: bold sits on the observation while the instruction sits unemphasised

Exact text at fault (`:267-274`):

```
*Confirmation bias.* The general version is well known. The version that matters in this manual is
specific and worse. **chapter 6 gives you a set of markers, and once you hold a position you will
read those markers more generously.** Absorption looks clearer, the sweep looks more like a failure,
the level looks more respected. Every marker in chapter 6 is taught with the conditions under which
it means nothing or means the reverse, and those conditions are exactly the ones you will stop
checking while holding. *The counter:* decide what would confirm and what would refute before you
look, which is the whole reason chapter 7 fixes the order. And when you find yourself building a new
reason to stay in a trade, notice that the reason is new.
```

**Why it is wrong.** The Part A precedent is that where a section's bold sits on an observation and its
instruction sits plain, the bold belongs on the instruction and the observation goes italic. Here the
bold sits on a description of what will happen to you, and the instruction that does the work - decide
what would confirm and what would refute before you look - carries no emphasis at all. This is the
same shape the sweep handled correctly twice in chapter 11: at `:66-67` the observation "*Numbers that
arrive with a signal were not necessarily chosen for your trade.*" is italic and the instruction
"**Place your own stop where chapter 10.2 says it belongs.**" is bold, and again at `:73-74`.

**I grade this minor rather than major because the counter-reading is real:** the bolded sentence can
be classified as a caution that protects the reader from a loss, and a caution keeps bold under the
spec. The precedent's condition is met either way, so the caller may reasonably rule that the caution
reading wins and leave it. What is not defensible is leaving the instruction unemphasised while the
section's only emphasis sits on the observation.

**Proposed replacement** (this also carries the capitalisation fix above):

```
specific and worse. *Chapter 6 gives you a set of markers, and once you hold a position you will
read those markers more generously.* Absorption looks clearer, the sweep looks more like a failure,
the level looks more respected. Every marker in chapter 6 is taught with the conditions under which
it means nothing or means the reverse, and those conditions are exactly the ones you will stop
checking while holding. *The counter:* **decide what would confirm and what would refute before you
look**, which is the whole reason chapter 7 fixes the order. And when you find yourself building a
new reason to stay in a trade, notice that the reason is new.
```

---

## Open question, neither confirmed nor refuted

**`chapters/12-trading-psychology.md:81-83` compresses a per-product condition that chapter 9 attaches.**

```
Among trades that finished, either the target came first or the stop did, so the short figure is
just a hundred minus the long figure. What the pair records is a downward tilt in this stretch of
record at this holding time, on this side of a fixed distance. It is one fact about a sample, not an
edge, and chapter 9.4's own conclusion is that a single number per side is not the bar either.
```

Chapter 9 splits this verdict by product. `09-getting-in-managing-getting-out.md:168-171` says the
question "cannot be answered" on ES and NQ and warns "**Do not read the raw tables above as evidence
of an ES or NQ lean**"; but `:161-166` says "*On gold, a lean survives*", that it was "built again
from scratch on a different gold contract over a different nine weeks, and it came back the same", and
`:204` turns it into a rule: "**Any gold long idea has to beat 46.9%, not 50%. Any gold short idea has
to beat 53.1%.**" `chapters/00-how-to-read-this-manual.md:40` carries the same 46.9%.

So "one fact about a sample" is precisely what chapter 9 denies for gold, and chapter 12 applies the
ES/NQ verdict to all three products without the condition. That is frozen category 3 territory, a
condition attached to a claim.

**Why I am not calling it.** Chapter 12 is discussing the *raw* pair (43.7 / 45.5 / 43.8), not the
drift-adjusted 46.9%, and for the raw pair "one fact about a sample" is chapter 9's own framing before
the drift check runs at `:147`. Chapter 12 also limits the claim immediately after, at `:85`, with
"What it does mean here is narrow". Whether the compression is a defect or a legitimate narrowing is a
judgement about the manual's argument rather than a mechanical question, and under the spec a decision
whose product is prose a human reads goes back to the operator. Flagging, not ruling.

---

## Refuted (raised, then killed)

Ten candidates that did not survive verification. Recorded so a later run does not re-spend the
verification on them.

1. **"The capitalisation regex over-applied mid-sentence in chapter 12."** Refuted by measurement:
   `[a-z,] Chapter` returns zero matches in the file, and every `Chapter` occurrence follows a full
   stop. The pass under-applied in exactly one place instead, which is a finding above.
2. **"`*Observed about machine output:*` in chapter 11's foot block is a reworded evidence label."**
   Refuted by `chapters/00-how-to-read-this-manual.md:135`: "Every chapter ends with a section sorting
   its own contents this way, in its own words." Chapter-specific phrasing of a foot-block run-in is
   contract-sanctioned, and chapter 12's block does the same thing six times.
3. **"`README:107-110`'s 1.47x / 1.23x / 1.93x / 0.68x are unsourced."** Refuted by
   `claims-register.md:525` (C-034), which prints them exactly, and `:534`, which records the
   front-month rebuild moving 1.94/0.64 to 1.93/0.68. **The README also obeys that row's explicit
   quoting instruction**, at `claims-register.md:538`: "The 1.94x / 0.64x pair is a **volume**
   multiple ... Quote the range figures, or name the volume ones as volume." `README:107-109` leads
   with the range pair on the ground that movement "is what you're paid from" and names the volume
   pair as volume. Correct, and deliberately so.
4. **"`README:128`'s bare triple 43.9 / 45.5 / 46.9% is in the wrong product order."** The source
   (`claims-register.md:372`, C-022) is NQ / ES / GC while the README's neighbouring lines run ES / GC
   / NQ. Refuted as a *sweep* finding: the triple carries no product labels in either direction, so
   nothing moved, and a voice sweep has no business adding labels to a frozen figure. Left as a
   pre-existing ambiguity, not a finding.
5. **"The run-length figures in 12.2 are invented."** Refuted by arithmetic and by a second chapter. At
   gold's long-side loss rate of 0.545 over 100 trades, a Poisson-clumping estimate gives about 88%
   for a run of five and 69% for six; calibrating that estimator against the chapter's own p=0.5 table
   (which it reads 2 to 3 points low at 97 / 81 / 55) lands on 91% and 71%, which is what the chapter
   prints. Ten in a row comes out at 9.3% and twelve at 2.9%, matching `:95-96` ("about nine times in a
   hundred; twelve, under three"). `chapters/10-risk-and-survival.md:196-197` states the same two
   independently: "a run of six losses turns up about seven times in ten, and even a run of ten turns
   up about nine times in a hundred."
6. **"Section 12.5 has zero bold, so cautions were stripped there."** Refuted on structure: 12.4 and
   12.5 are parallel catalogues and are treated identically, with italic shape run-ins and italic
   `*The counter:*` payloads throughout. 12.4's single bold span is its closing "note what the four
   have in common" paragraph, and 12.5 has no such closing paragraph to carry one. The count follows
   from the sections differing, not from uneven removal.
7. **"`12:230` sets 'A smaller position in a worse trade is still a worse trade' plain, where chapter
   10 sets the same sentence bold."** **Refuted on a false premise, and the premise was mine.** That
   sentence occurs **only** at `12:230`; a grep across all chapters returns no other instance, so there
   is no bold original being contradicted. Chapter 10's neighbouring rule at `:80-81` ("**The stop
   belongs where the idea fails, and where you happened to get in does not change where the idea
   fails.**") does keep bold, but it is a different sentence in a different chapter. A residual tension
   survives and is worth naming without raising it as a finding: 12.4 and 12.5 set *every* `*The
   counter:*` payload plain, including outright rules such as "there is no trade", while chapter 11
   sets its instructions bold. That is a cross-chapter question of degree against a sweep explicitly
   told to cut 84 spans to 36, and the sections are internally consistent, so it is not a defect in
   this pass.
8. **"The README's figures drifted during the sweep."** Refuted by spot-check of roughly twenty of them
   against their owners, all matching: 15.50 / 11.60 / 100.25 and the +/-15% band; 63x and 5.2x at the
   ES settlement minute; 44 contracts falling to about 9 overnight; gold's 21:00 second-best hour;
   0.006R (`09:414`, `09:460`); the excursion row ES 0.98R / 1.29R / 0.31R (`09:309`); the simulated
   13% to 87% against gold's observed 17% to 79% (`09:232`, `09:220`). Nothing moved.
9. **"Contractions were added inside cautions or evidence labels in chapter 11."** Refuted by
   inventory: chapter 11 carries exactly six true contractions, matching the reported count. None sits
   inside a bold caution, an evidence label, or a figure statement. The one at `:60` sits in the
   explanatory half beside the caution at `:59`, which is the correct side of the line.
10. **"Chapter 12's foot block picked up contractions."** Refuted: the block carries **zero**
    contractions across fifty-eight lines, including "are not independent" and "has not tested" where a
    sweep would most easily have reached for one. This is the strongest single piece of evidence that
    the contraction pass was applied with judgement rather than globally.

---

## What I verified

**Ran and passed.**

- **Cross-reference resolution, all three files, every reference.** Collected every heading under
  `docs/trader-manual/chapters/` and resolved each `N.M` against it. Chapter 11 cites 3.3, 7.2, 10.2,
  10.5 and bare chapters 1, 3, 5, 7. Chapter 12 cites 9.4, 9.7, 9.8, 10.1, 10.2, 10.3, 10.4, 10.6,
  bare chapters 0, 3, 6, 7, 10, and its own 12.1 to 12.9. **Every one resolves.** No fabricated section
  number.
- **Dash scan.** Zero em dashes, en dashes and prose double hyphens across all three files.
- **README link targets.** All exist: `chapters/00` through `chapters/12`, `claims-register.md`,
  `findings/`, `reviews/`, `PLAN-v3.md`, `PLAN-v2-restructure.md`, `STRUCTURE.md`, `RESUME-STATE.md`,
  `chapters/archive-v1/README.md`, `sources/`, and `../risk-manual/README.md`.
- **The three intended figure corrections. All verify.**
  - `README:72` "Eleven complete situations": `08-worked-scenarios.md:3` reads "Eleven situations that
    occur often enough to prepare for", and `:74` records "An earlier version of this chapter had eight
    scenarios". Correct, and in the right direction.
  - `README:179` "119 claims": `claims-register.md` carries exactly **119** `### C-nnn` headings, C-000
    through C-118 with no gap in the tail.
  - `README:11` status date 2026-08-18, matching the sweep.
- **Bold survivor classification, chapter 11.** Twelve spans, matching the reported 21 to 12. Every
  survivor is a rule or a loss caution, including all five cautions in 11.4. **Cautions were not
  stripped faster than instructions here.**
- **Bold survivor classification, chapter 12.** Thirty-six spans, matching the reported 84 to 36:
  twenty-eight in prose and eight in table cells, and the spec's table-cell exclusion was honoured in
  both tables. Roughly eighteen survivors are rules or instructions and ten are cautions.
- **Contraction inventory, counted by hand because I could not run the script.** Chapter 11: six.
  Chapter 12: thirty-three, with none in the foot block. README: nine. All three match the reported
  figures. **I challenged the instrument as instructed and agree with the choice**: `manual_check.py`
  counting possessives makes it unusable here, and a hand count over three files is the right size of
  job. The one placement I would change is `README:123`, above.
- **Blockquote precedent.** Read both risk-manual front-page boxes end to end rather than accepting the
  line numbers. The distinction the operator drew is real and visible in the source.
- **Every line number in this report**, re-resolved against the file it names after I found my first
  chapter-9 set was uniformly 15 low. See the instrument note.

**Could not check.**

- **Any diff against the pre-sweep parents.** See the instrument note. This is the review's main
  limitation.
- `scripts/manual_check.py`, `scripts/decontract.py`, `scripts/vale_changed.py`, and any test or build.
  None executes in this session.
- The "one-sixth the volume" half of `README:98-99`. Chapter 3 publishes range by hour and not volume
  by hour, so there is nothing on disk to check it against.

---

## Note for the caller

This change is documentation only. It touches no live trading path, no irreversible operation and no
emission code, and it is one part of a nine-phase plan rather than a whole-plan close, so it does
**not** meet the bar for escalation to `opus-reviewer` at max. The one thing that would change that
judgement is the missing diff: if the frozen-claim check matters more than the findings above, it
needs a session with a working shell rather than a stronger model.
