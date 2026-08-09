# Risk manual v3. The voice and stance revision

**Status:** in progress, started 2026-08-09. **Fallback:** git tag `risk-manual-v2-complete`, which
points at `ee29afc`, the commit where v2 was finished end to end.

v2 is complete and correct. Nothing in this plan says otherwise. What v2 does badly is *speak*: it
reads like an assembly guide, which is the wrong frame for a document whose job is to take a
competent trader to mastery. v3 fixes how the manual speaks and what it assumes about its reader.

---

## 1. What v3 changes, and what it must not

**v3 changes the voice and the stance. Every existing claim keeps its content.**

That single sentence is the whole safety property. It turns review from a matter of taste into a
diff: if a claim moved, that is a defect, not an edit. Where a rewrite seems to need a claim to
move, stop and surface it rather than moving it.

A claim, for this purpose, is any of these:

- a figure, a percentage, a count, a ratio, or a table cell
- a hedge that reports real uncertainty ("about", "one in fourteen", "no page has been read")
- a condition attached to a claim ("provided every one of them closes at its stop")
- an evidence label, and which class a claim sits in
- a cross-reference target
- the direction of an asymmetry ("smaller yes, larger no")

**New claims are allowed where mastery needs content that does not exist yet.** They arrive labelled
in the chapter's closing block like any other claim, and they get a register entry. A new claim is
an addition. It is never a replacement for one that was already there.

---

## 2. The voice

The reference implementation is **chapter 6**, approved 2026-08-09. Read it before writing anything
else. Where this section and chapter 6 disagree, chapter 6 wins, because it is the artefact that was
judged.

### 2.1 An expert speaking from experience, about things you can use tomorrow

The register is a good instructor talking to a competent trader who is about to go live. Confident,
warm, practical, and honest about what nobody knows. Not a specification, and not a lecture.

The single most useful habit: **tie every abstraction to a moment at the desk.** Chapter 6 does not
say "the clause binds under drawdown conditions". It says: after two losses, with forty minutes left
in the session, looking at the trade that finally looks like the one. That trader then returns two
sections later to carry the argument for why the rule decays. Concrete recurring scenarios beat
abstractions, and they cost nothing in precision.

Measured against v2, chapter 6 moved:

| | v2 | v3 |
|---|---|---|
| paragraphs opening in bold | 75% | 35% |
| contractions | 20 | 164 |
| mean sentence | 23.8 words | 19.7 words |

Those are descriptions of what the approved chapter does, not targets to hit. Do not optimise them.

### 2.2 Person

**No third party anywhere.** The operator is not a character in these manuals. Where v2 wrote "the
operator chose two fifths", v3 writes "two fifths is a choice. No measurement produced it." The
distinction that was doing the work was never *who* chose; it was *chosen* against *measured*, and
that survives the person's removal intact.

Where something was set in stone, state it plainly and let the closing block record that it is a
ruling rather than a finding. Do not narrate the decision, and do not date it in the reader-facing
prose; dates belong in the claims register.

**"You" is the trader.** Use it constantly and directly.

**"I" is allowed, sparingly, and only about the research or the manual itself.** "Here's the part
that surprised me" is legitimate, because the research did surprise. Never use "I" to claim trading
experience. Chapter 6 uses it three times in 6,100 words; treat that as the ceiling.

**Plain assertion for what is settled.** No "this manual takes the view that".

### 2.3 Speak in the positive

Say what the manual is and what it achieves. Do not define it by what it is not.

Cut **writer-protecting** negation, which exists to limit the author's exposure: "this manual cannot
tell you", "nobody has verified", "this chapter makes no claim about", "this is not a manual for".

Keep **reader-protecting** contrast, which exists to stop the reader making a specific mistake:
"Not a smaller stop. No trade." "It isn't a quota to fill and it isn't a budget of three losses."
"That isn't a trading loss. That's the account closing." These are load-bearing and removing them
costs the reader money.

The test: ask who is protected by the negation. If it is the writer, cut it. If it is the reader,
keep it, and consider leading with the positive half.

**This is the highest-risk instruction in the plan.** Positive framing pushes constantly against
honest hedging, because the confident sentence always reads better than the hedged one. A dropped
hedge does not look like an error; it looks like an improvement. Section 1 is what catches it.

### 2.4 Build the model before the rule

v2 chapters state a rule and then justify it. v3 chapters build the structure that makes the rule
the obvious answer, and then state it. Chapter 6 poses three questions about what a size has to
answer; the three clauses arrive as the answers.

The payoff is that a reader who forgets the wording can rebuild it. That is the difference between
instruction and mastery, and it is most of why this revision exists.

### 2.5 Mechanics

- **Bold is for the rule boxes, the definitions, and the few sentences that must not be missed.**
  v2's habit of opening every paragraph in bold is the largest single cause of the assembly-guide
  feel. When everything shouts, nothing does.
- **Contractions are correct.** Write "don't" and "it's" where they sound natural.
- **No em dash, and no double hyphen standing in for one.** Absolute, everywhere, including commit
  messages. Semicolons are allowed and are the right fix for two clauses that belong together.
- **Cut the recaps.** v2 closes most sections by summarising what the section said. Delete these.
- **Cut self-reference.** "This chapter will now show you" and "an earlier version of this manual
  said" both go. Decision history lives in the claims register.
- **Keep the closing evidence block**, thinned. The evidence labels are fixed vocabulary and do not
  get reworded.
- **No codes in reader-facing prose.** Never "C-107" or "RM-013". Cite as "chapter 5 (What the
  account actually watches)", and by number alone on a second mention in the same passage.
- **Refer to all three products** where a claim covers all three.
- **A reasoned claim never carries a number.**
- **"A very high probability of being profitable" must never appear.**

---

## 3. The platform boundary

Ruled 2026-08-09. **Signals and platform behaviour belong to the BookSmart user manual.** The risk
and trader manuals may point at the platform where a reference is genuinely needed, and carry no
more detail about it than the reference requires.

Write the mechanism generically and let the platform be one instance of it. Chapter 6 says "where a
trade arrives with an entry and a stop already on it, the difference between them is that stop
distance". That gets the benefit of the sibling relationship and survives any change to the product.
Naming the card's fields, its confidence tiers, or its instruction lines does not, and a rule that
depends on what a card prints goes stale the moment the card changes.

When a useful platform behaviour turns up while writing doctrine, note it for the user manual rather
than absorbing it.

---

## 4. Practice is a separate document

Ruled by the operator. Each manual splits into **chapters** (instruction) and **one practice
document** (drills, the log, the review cadence, progression).

Chapters end on an idea, never on homework, so the manual reads end to end as a book. The practice
document points at chapters constantly; chapters point back rarely, roughly once in the opening and
once per part, because heavy self-reference is itself part of the documentation feel.

Chapter 15 (The desk protocol) stays in the manual. It is daily operations, not training.

**BookSmart does not record trades as of 2026-08-09**, so every log in the practice documents is
designed around a notebook kept by hand. Revisit when trade records land.

### Risk mastery, the five markers

Confirmed by the operator. All five are testable without a profitable month, which is why the risk
manual can teach to mastery before the account is proven.

1. Size correctly without thinking about it.
2. Know your distance at all times.
3. Never breach.
4. Stop when you said you would.
5. Tell a bad process from a bad outcome.

### Market-reading mastery is a different thing

Operator: "mastery for reading the market and risk are different, keep that in mind." That set
belongs to the trader manual.

1. Say what the market is doing in one sentence.
2. Know when you have no read, and say so.
3. Your read is falsifiable before you enter. A lean that cannot be voided is not a lean.
4. Recognise your setups fast enough to act, and don't see them where they aren't.
5. Tell why a trade failed: wrong read, right read with wrong timing, or variance.

Markers 1 to 4 are testable today with a notebook. **Marker 5 needs trade records and is blocked.**

---

## 5. The firm switch

The account is now **Alpha Capital Pro 6%, $25,000**, replacing FundingPips 2-Step Pro. Selected by
the operator on 2026-08-09.

**No money figure in the manual changes.** Alpha Pro 6% is 3% daily and 6% static total, so on
$25,000 the daily limit is $750, the floor is $23,500, and each phase target is $1,500. Those are
the figures Part B already prints. The starting distance is 2.000, so every Part A worked example,
chapter 2.5's halving identity, chapter 7 and chapter 11 survive untouched.

All three Pro variants are doubling plans, so the 2:1 shape is not a coincidence of the variant
chosen.

What changes, and it is all in Part B:

| | FundingPips 2-Step Pro | Alpha Capital Pro 6% |
|---|---|---|
| activity required | one profitable day per phase, plus a closed trade every 30 days | 3 trading days per phase |
| consistency at payout | unsettled, three sources three answers | 40%, on-demand performance fees only |
| drawdown type | static from initial balance | static from initial balance, unchanged |
| daily reset | 00:00 UTC+3, DST unresolved | 00:00 GMT+3, DST still unresolved |

Two facts remain **unverified** and both are dashboard reads the operator owes:

1. **Whether a closed win widens the rest of the day.** The help centre fixes the daily limit to the
   balance and equity at the start of the trading day, which is the reading chapter 6's win term
   needs. The same page also summarises that realised gains do not increase capacity, which does not
   follow from a fixed baseline. Section 6.8 and every winning-day figure depend on the answer.
2. **Whether Pro carries a time limit.** Chapter 6.7's honest-floor paragraph and chapter B2 both
   depend on there being none.

Both go in B3's verification table with a "how to close it" entry, in the form the chapter already
uses. B3 is renamed for the new firm; the whole `docs/risk-manual/` tree is un-ignored, so a renamed
file stays tracked.

---

## 6. Order of work, and the gates

Risk manual first, then the trader manual inheriting only what transfers. The trader manual's tone
was already the operator's benchmark and carries 9 third-party mentions to the risk manual's 51, so
that job is narrower than a sweep. **How much narrower is an open question to put to the operator
before starting it, not to decide alone.**

| step | scope | effort |
|---|---|---|
| done | chapter 6, the approved reference | xhigh |
| 1 | Part A, chapters 0 to 5 and 7 | high |
| gate | claims diff and hedge audit | xhigh |
| 2 | Part A, chapters 8 to 15 | high |
| gate | claims diff and hedge audit | xhigh |
| 3 | Part B, B1 and B2 | high |
| 4 | B3, with the firm switch | xhigh |
| 5 | Part C, glossary and front page | medium for the glossary, high for the front page |
| gate | whole manual | max |
| 6 | the risk practice document | high |

Figures are verified mechanically rather than by an agent: extracting every numeric token from the
committed v2 and from the rewrite and comparing the multisets is deterministic and free. Agents
verify hedges, conditions and evidence labels, which a script cannot see.

---

## 7. Open, and not closed by this plan

Four inconsistencies found during the v2 Part C review. Each is a real disagreement between
chapters, and each needs a ruling rather than a quiet fix during the sweep. **Surface them, do not
resolve them.**

1. Chapter 4.6 says a tightened stop costs "about one winning trade in ten"; chapters 9.6 and 15 say
   one in eleven. Measured values are 9.5%, 9.2% and 8.7%.
2. Chapter 0.7 names chapters 2, 5 and 7 as the essential three, calling chapter 7 "the one rule
   that stops you reaching the barrier". That rule is in chapter 6.
3. Chapters 1 and 2 say "maximum loss limit"; B2 and B3 say "total loss limit" for the same rule.
4. Chapter 0's reader-facing evidence labels and the register's nine classes use different names.
   The register's TESTED and SPECIFICATION have no reader-facing equivalent.
