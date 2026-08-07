# Manual v2: restructure and writing contract

**Opened 2026-08-04** on the operator's reframing. The v1 manual is preliminary. This document sets
what v2 is, how it is organised, and how it is written. It supersedes `STRUCTURE.md` once adopted.

---

## 1. The reframing, stated plainly

**Every source given so far was direction, not instruction.** The `.md` resources, the Notion pages,
the CPC material: these show how the operator has thought about the market, so that the manual can
infer, extend and research outward from that starting point. They are not a specification to be
transcribed. Where they are thin, incomplete or wrong, the manual researches past them, including
into outside sources: published work by experienced traders, and reputable market-structure writing.

This applies **retroactively**. Work already done treated several of these sources as authorities.
That was the wrong reading and it produced at least one bad chapter, documented below.

**Numbers alone were never going to be enough.** The clearest case is timing. The study measured
volume, found the overnight hours quiet, and called them dead. Measured on **range**, gold's 21:00 ET
hour is the second-best hour of its entire day and beats its own New York afternoon by half again
(`findings/opportunity-by-hour-2026-08-04.md`). Volume counts how many people are present. A trader
is paid for movement. The query was correct and the question was wrong, which is the failure mode
raw measurement cannot catch on its own.

---

## 2. Why the structure has to change

The manual currently has three consecutive chapters named Context, Positioning and Confirmation.
CPC is a good working method. It is **one framework**, and building the spine of the manual out of
it means the manual teaches a framework rather than teaching the market.

The deeper problem is that the current shape cannot hold the thing the manual most needs to say.
**A marker has no fixed meaning.** Absorption at the edge of a balanced market and absorption in the
third hour of a trend are different events with different consequences. A sweep into an area where
positions are trapped means something, but the same sweep into empty space means nothing. The manual
today lists markers and gives each one a meaning. It has nowhere to put "and here is when this means
the opposite," which is the part that keeps a trader out of losing trades.

So the spine becomes: **the laws that govern price → the state the market is in → what the markers
mean given that state → how to turn that into a trade.** CPC survives as a method inside it.

---

## 3. The v2 chapter architecture

**Part 0. How to read this manual.** What the evidence labels mean, what is measured and what is
judgement, how to use the manual while trading rather than reading it front to back.

**Part 1. How price moves.** Demand, supply and equilibrium as the governing laws. Price moves
because one side needs to act more urgently than the other. It stops when that urgency is met by
someone willing to take the other side in size. It goes sideways when both sides agree on value.
Everything later in the manual is a method for telling which of those three is happening now. *New
chapter. This is the foundation the operator named and the manual currently has no equivalent of.*

**Part 2. Reading the state of the market.** The states and how to tell them apart: imbalanced and
moving, balanced and rotating, and the transition between them. This is the read every other read
depends on, because every marker's meaning is conditional on it. *Replaces the current Part 3
"Context" chapter and takes over the regime material.*

**Part 3. Where you are in time.** The day, the week, the session, the event. Rebuilt on
opportunity rather than participation. Covers what carries from one session into the next and what
gets reversed, the overnight windows, the events that reliably matter, and the calendar hazards.
*Rebuild of the current Part 2. Its central verdict is now known to be wrong.*

**Part 4. Who is in the market and how they are positioned.** Participants and their constraints.
Options positioning and what dealers hedging their books does to the underlying. Expiries that
matter. Large trades and where they sat. Where money changed hands recently and who is now offside.
Where the pain is. *Broadened from the current Part 4, and the options material is largely new and needs
outside research.*

**Part 5. The markers, and what they mean when.** Absorption, sweeps, level reactions, delta
divergence, volume spikes, failed auctions, and the rest. Every marker gets the same four-part
treatment:

1. what it is, in plain terms
2. what it means when the market is trending
3. what it means when the market is balanced
4. **when it means nothing, and when it means the opposite**

*New chapter, and probably the most valuable one in the manual. Nothing like it exists today.*

**Part 6. Building a trade idea.** Here CPC appears, once, correctly labelled as one disciplined
method for assembling Parts 2 to 5 into a decision. Context: what has happened, where we are in the
week, what usually follows from the facts we have, what has been defended and what has broken.
Positioning: how participants are placed and where they hurt. Confirmation: the things that line up
to say the move has actually started. *Absorbs three current chapters into one.*

**Part 7. Worked scenarios.** The cards, rebuilt so each one names the state it belongs to and the
markers that confirm or kill it.

**Part 8. Getting in, managing, getting out.** Entry, the stop and why it is where it is, targets,
scaling in and out, and time-based exits. *Output of the trade-management sprint.*

**Part 9. Risk and survival.** Sizing, loss limits, and the operational hazards: feed outages, the
exchange halt, contract rolls, slippage, thin books.

**Part 10. Working with machine information.** How much weight a machine's output deserves, in what
order to take it, and when to distrust all of it. Written for someone who will never see the code and
has no reason to.

*Revised 2026-08-05.* This was "Using the terminal", organised screen by screen. The operator ruled
that a screen tour clashes with the user manual, which is a separate future document, and approved
the split. The view-by-view material now lives in `user-manual-seed/terminal-views.md`. What stayed
is tool-agnostic doctrine that does not change when the layout does.

CPC goes from three chapters of eleven to one of eleven. That is the correct weight for a framework.

---

## 4. The writing contract

**The reader.** An experienced futures trader whose English is a third language. The ideas can be as
advanced as the market demands. The sentences cannot be. If a paragraph needs two readings, it is
the paragraph's fault.

**The hard rules.**

- Short sentences. One idea each. Break long ones rather than punctuating them into submission.
- Common words over precise-but-rare ones. Say "the price stopped going up" before "the advance was
  arrested."
- Every term of art gets defined the first time it appears, in a sentence, in the running text. No
  glossary-only definitions, because nobody reads the glossary mid-trade.
- Active voice. Name who is doing the thing. "Buyers pulled their bids," not "bids were withdrawn."
- No idioms, no metaphors that depend on English culture, no sports or war analogies.
- **No code references, ever.** No file names, no function names, no settings, no "the system
  computes this as." The trader has no access to the code and no reason to want any. If something
  can only be explained by describing the code, it is not ready to be in the manual.
- No sentence whose job is to introduce the next sentence.
- Concrete over abstract. Prices, times, sizes, and what appeared on the screen.
- **No em dashes. A single dash is allowed, used conservatively.** Operator rule, 2026-08-05, revised
  the same day. The em dash is banned outright, everywhere: chapters, findings, reviews, register
  entries, and conversation about this work. A single hyphen dash may be used, but sparingly, and
  never as the default way to join two clauses. Prefer a full stop, a comma, a colon or brackets.
  The reason to keep it rationed: the dash is the most common way a long sentence gets smuggled past
  the short-sentence rule above.

**The specification behind these rules: ASD-STE100.** Operator ruling, 2026-08-07. Simplified
Technical English is now the house standard for all technical writing, and it governs this manual.
It does not replace the rules above. It gives them a specification, a rule number and a numeric
test, which they did not have.

STE exists for exactly this reader. The airline industry commissioned it so that engineers whose
English is a second or third language could read maintenance instructions. The full rule set and the
two dictionaries live in the `write-ste` skill.

What STE adds that the contract did not carry:

- **A word limit.** 25 words per sentence in chapter prose, which is descriptive writing. 20 words
  in a checklist, a scenario step or any instruction. "Short sentences" is now countable.
- **A paragraph limit.** One topic, six sentences at most.
- **Tense restriction.** Simple present, simple past, simple future, infinitive, imperative, and the
  past participle used as an adjective. Nothing else. This removes the present perfect and the
  progressive, which are the two hardest forms for a non-native reader.
- **No phrasal verbs.** "The price came off" becomes "the price decreased". This closes the largest
  remaining hole in the no-idiom rule. A phrasal verb reads as plain English to a native speaker
  and is opaque to everyone else.
- **One name per thing, written down.** The house dictionary records which name won and why. The
  rulings taken from this corpus: **stop** not stop-loss, **offer** not ask, **state** not regime,
  **level** not price level, **signal** for what the system emits, **marker** for one piece of
  evidence.
- **No Latin abbreviations, no contractions, no omitted articles, no semicolons.**

What outranks STE here. The no-code-references rule is stricter and stands. British spelling is kept
against STE rule 1.14, which permits a local directive to override it. The em dash ban is stricter
than STE's punctuation section and stands. The four evidence labels are fixed vocabulary and STE
does not touch them.

**The one real danger, named.** STE must not be allowed to simplify a claim while simplifying a
sentence. A hedge that reports genuine uncertainty is content, not decoration. The manual's whole
value rests on saying plainly what has not been measured. Shorten around the hedge, never through
it.

**The sweep is measured, sampled and declined.** We wrote the chapters before this ruling.
`ste_check.py` in the `write-ste` skill screened all twelve on 2026-08-07. It found 1309 items.

| Rule | Items | What it is |
|---|---|---|
| 3.6 | 458 | Possible passive voice, some of it permitted |
| 3.2 | 392 | Present perfect, progressive, or a modal stack |
| 6.3 | 375 | Sentence over 25 words |
| 6.6 | 47 | Paragraph over six sentences |
| 9.3 | 20 | Phrasal verb |
| 8.1 | 17 | Semicolon |
| D2 | 0 | Dash. The operator's ban is already fully honoured |

**Operator ruling, 2026-08-07, after a 25-sentence sample.** `ste-tense-sample-2026-08-07.md`
rewrote 25 real complex tenses as tense-only changes. The result moved 565 words to 547, which is
-3.19 percent. The sample showed that the gain is precision, not brevity. The operator judged the
existing prose already human-readable and clear, and ruled the retrofit not worth its value.

**The existing chapters stand as written.** A chapter that we rewrite for another reason becomes
STE-compliant then. A chapter nobody touches keeps its items, and that is the decision rather than a
debt.

**The exception covers the chapters only.** A later ruling on the same day put all open work under
STE, and it swept the live plans and trackers of this project. This document is one of them. The
chapters are the one carve-out, and the sample is why.

Read the table as a record of the gap, not as a workload. The 458 passive items include cases rule
3.6 permits. Rule 3.2 carries about 5 percent false positives, measured, so its real count is near
373. The checker also cannot judge whether a word is approved.

**Adopted from the two style sources, with judgement.** Both repos are direction rather than law, and
the same reading applies to them as to everything else. Taken:

- Cut throat-clearing openers, filler and hedging stacks.
- No significance inflation or vague attribution.
- No rule-of-three padding.
- No synonym cycling. Repeat the clear word.
- No manufactured punchlines or aphorisms.
- No emoji.
- Sentence-case headings.
- No self-referential meta-commentary.

The operator's absolute ban above supersedes the repos' "no em-dash overuse".

**Not taken, and why.** A blanket ban on bold would make a reference document worse, since a trader
scanning mid-session needs anchors, so bold is kept but rationed to genuinely load-bearing terms.
The ban on all adverbs and all wh- openers is a style preference that fights plain-language clarity
for a non-native reader, and clarity wins. Passive voice is allowed in the rare case where the actor
is genuinely unknown and inventing one would be a lie.

---

## 5. What the reframing does to work already done

| Work | Status under v2 |
|---|---|
| Timing chapter (Part 2) | **Central verdict wrong.** Measured participation, not opportunity. Rebuild on range. |
| Killzone forensics | Still valid as forensics. The replacement windows must now be chosen on range. |
| Claims register | Keep. The evidence discipline is the one thing that should not loosen. |
| C-021 / C-022 demotion | Stands. Unaffected. |
| C-053 noise band | Stands, and gains weight: it is the input to the new Part 8. |
| Scenario cards | Keep the content, re-cut against Part 2 states and Part 5 markers. |
| CPC source assessment | Reread as direction. The gaps in the Notion pages stop being blockers, because the manual is now expected to research past them. |
| "Dead time" language | Delete wherever it appears. |

**One consequence worth stating in advance.** The claims register exists to stop unsupported
assertions entering the manual. Researching outward into outside sources will produce a lot of
material that is well-established among experienced traders and has never been measured on this
data. That material belongs in the manual, and it must be labelled honestly rather than either
excluded or quietly promoted. The register already has the class for it: `ASSERTED`, with the source
named. Expect v2 to be much larger and to carry proportionally more `ASSERTED` than v1, and expect
that to be correct rather than a decline in standards.

---

## 6. Order of work

1. Part 1 and Part 2 first. Everything downstream is conditional on them, and neither exists.
2. Part 5 next, since it is the highest-value new chapter and the one the operator described most
   specifically.
3. Part 3 rebuilt on the opportunity data, which is already measured.
4. Part 4's options material, which needs the most outside research and is the weakest area today.
5. Parts 7 to 10 last: they consume the others.

**Open, needs the operator.** The CPC interview still cannot be replaced by research, because
Positioning and Confirmation as *you* run them are not written down anywhere legible. Research can
supply the market's general knowledge. It cannot supply your specific method.

**Source noted, not yet mined.** `systematicindividualinvestor.com/blog` was reachable but only
exposed article titles. Its options and expiry material has to be read properly before Part 4 is
written, not summarised from a landing page.

---

## 7. Research strategy

Three kinds of knowledge feed this manual. They are good at different things, and most of the
mistakes so far came from using one where another was needed.

**Our own data.** Strong for what actually happens on these three instruments: how far they move,
when, and how that differs between sessions. Weak for anything rare, and weak wherever we have no
record of the outcome. It cannot tell us *why* anything happens.

**Outside literature.** Published work by experienced traders and serious market-structure writing.
Strong for mechanism, for vocabulary, and for patterns observed across far more markets and years
than we hold. Weak for numbers, because their numbers came from other instruments in other periods.

**The operator's experience.** Strong for method and judgement: what he actually does, in what
order, and what he looks at. Weak wherever he says a number was eyeballed, which so far has been
every number he was asked about.

**The rule that combines them: mechanism from the literature, numbers from our data, method from the
operator.** Never take a number out of a book and never take a mechanism from a single measurement.
Most bad chapters in v1 broke this in one direction or the other.

### When to measure and when to cite

Measuring everything is not the goal and would stall the manual. A claim gets measured when all
three hold: it is load-bearing for a decision a trader makes, we have data that can answer it, and
the query is cheap. Otherwise it enters as `ASSERTED` with the source named, and gets a line saying
whether it is testable here and what it would cost.

That line matters more than it looks. It turns the manual into its own research queue: anything
marked testable and unmeasured is a candidate for the next study, ranked by how much weight the
chapter puts on it.

### Vetting an outside source

**Practitioners first.** The target is practical knowledge: people who have traded and who write
about what they actually do. Academic papers are usually the wrong source for this manual. They
answer questions nobody trading has to answer, they test on instruments and horizons we do not
trade, and their findings are typically too small to survive costs. *Usually*, not always: they are
worth reading where the question is genuinely mechanical rather than about edge, for example how
options hedging flow moves an underlying, or how an exchange's matching rules work. Use them for
mechanism, never for what to trade.

Prefer writers who state a mechanism over writers who state a pattern. A mechanism can be checked
against our data and can be reasoned about when conditions change. A bare pattern cannot. Prefer
specifics, dates and numbers over general claims. Discount anyone selling a method, and discount
anything presented without conditions under which it fails. Where two reputable sources disagree,
say so in the manual rather than picking the one that fits.

### Discipline carried forward from the research sprint

State the question and the threshold before running the query. Compute how many results chance alone
would produce before reading the output. Put error bars on independent episodes, not on raw counts.
Where a study dies, report what is now unmeasured rather than promoting the next-best result. And
before measuring anything, write down what the number is a **proxy for**, and where the proxy and
the real target come apart. The volume-versus-range failure was invisible to every statistical check
because the statistics were fine.

## 8. Research queue

Ordered by how much of the manual is waiting on each.

1. **Forward-path dataset.** Excursion in both directions at 30 minutes, 1, 2 and 3 hours, for every
   signature, all three products. Unlocks targets, scaling rules, and the overnight
   continuation-or-reversal question in one build.
2. **Overnight into New York.** Does a move made overnight continue or get reversed at the open?
   Decides whether an overnight position is held through the session or closed into it.
3. **Options and dealer positioning.** The largest gap in the manual and the one most dependent on
   outside reading. Expiries, hedging flow, and what it does to the underlying.
4. **Marker conditionality.** For the two or three markers we can actually resolve from stored data,
   measure what follows them in a trending state against a balanced one. This is the empirical spine
   of Part 5, and Part 5 can be written honestly without it as long as the labels are correct.
5. **Slippage.** Never measured, and the overnight finding now depends on it.
6. **Volume thresholds for ES and NQ.** Gold's are the only ones that exist.
7. **The daily candle taxonomy.** Sixteen worked examples, no measurement.
