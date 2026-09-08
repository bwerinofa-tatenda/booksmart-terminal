# Design council adjudication: calendar, expiration and DTE awareness for the mech synthesizer

```
STATUS: complete, and three items are open for an operator ruling
LAST UPDATED: 2026-09-08, both legs read in full against current HEAD
LEG A: docs/mech-calendar/2026-09-07/design-codex.md, Codex gpt-6-astra at xhigh, 377 lines,
       read d1cf776b, NO database access (docker denied)
LEG B: docs/mech-calendar/2026-09-07/design-fable.md, Fable 5.1 at xhigh, 667 lines,
       four dispatches against three rate limits, database access WORKING
ADJUDICATOR: this session. Coding decisions taken here; anything whose product is text a
       trader reads is listed in section 4 and is NOT taken.
```

## 1. How to read this

The two legs were dispatched in one message against one brief and never saw each other's work.
They agree far more than they disagree, and the agreement is the useful part: it is two
independent models arriving at the same architecture from the same evidence, which is a much
stronger foundation for the plan than either report alone.

Section 2 is that agreement and it is what the plan gets built on. Section 3 is what I have ruled.
Section 4 is what goes to the operator. Section 5 records the evidence asymmetry between the legs,
because it decides how to weigh several splits. Section 6 records what the legs caught in my brief.

**One caution that shapes everything below.** The legs were not equally equipped. Leg A was denied
Docker (`permission denied while trying to connect to the docker API at npipe:////./pipe/docker_engine`)
and says so, attributing every `observed` row to the prior research legs rather than re-measuring.
Leg B had a working database path and measured against the live tables throughout. So where they
split on a question of fact about this system's data, leg B usually has evidence and leg A usually
has reasoning. Where they split on a question of design, that asymmetry does not apply and the
argument stands on its own.

## 2. What both legs decided independently, and the plan is built on this

Neither leg saw the other. Every row here is a decision both reached alone.

| Question | The shared decision |
|---|---|
| Q1 compute site | In the options engine, off quotes it has already enriched. Not a query at mech-cycle time, which can never be fresher than the last snapshot and couples the tick to a scan of a large hypertable |
| Q1 persistence | One nullable, versioned JSON column on the existing options snapshot row. Not a separate table, and not an extension of `bucket_metrics`, which is keyed by view name and read by that shape |
| Q1 what is ranked | The FRONT expiration, not the whole chain. The chain is at most a denominator |
| Q1 baseline | 20 prior sessions, clock-matched, one snapshot per session, with a minimum eligible count below which the fact reads unavailable rather than being interpolated |
| Q1 prohibition | The 0DTE share of open interest is never read by any rule, and tenor-discounted gamma is not revived as a ranker |
| Q2 shape | A frozen dataclass bound in `build_synth_inputs`, pure, no I/O, where None means unknown with a reason available rather than a zero or a fabricated date |
| Q2, and both contradict my brief | A generic `rth_close` with one value is REJECTED. The cash close and the index-options close are different facts, not one hardcode that drifted |
| Q3 | Display only. **Zero changes to bias, conviction, probability, regime, invalidation, alternatives, dimensions, signal eligibility, stops or sizing.** Three positive fact lines plus one settlement rule held disabled pending a live capture |
| Q3 GC Friday | Kept, but as an activity prior bounded to a session band, explicitly not a direction or an edge, and not extended to ES or NQ |
| Q3 suppressions | Both keep the full prohibition list and both add to it. Neither enforces it by regex over prose, and both give the same reason: the words occur in the sentences that deny them |
| Q4 provenance | `brief_producer` cannot stay an inference from the text provider, because in a narrative mode the provider is a real LLM and the mech candidate gate would decline a mech-authored directive. Both resolve it by reading the artefact instead of the label |
| Q4 failure mode | On any rejection or provider exhaustion, deliver today's deterministic mech output. The cycle never fails because of the narrative |
| Q5 | A confidence-only bounded proposal, stored on the existing per-cycle mech directive row, never applied and never shown to the trader. Both reject reusing `brain_*` and both reject a separate table. Both state that absence is not agreement |
| Q6 B2 | Fix it in this task by delegating to `calculate_option_expiry`. Both reject leaving it, and both reject a second implementation of the OG rule |

That is the spine. Nothing in section 3 or 4 disturbs it.

## 3. Divergences I have ruled, with the reason

These are coding decisions. They pertain to the task, so I have taken them.

### 3.1 Key the ledger by (expiration date, root). Leg B.

Leg A treats settlement class as `unknown` for everything and calls historical AM/PM attribution
unrecoverable. Leg B keys by root and measured why it matters: on ES snapshot 4381 the date
2026-09-18 carries 496 rows over 248 distinct (strike, right) pairs, and every doubled pair holds
two distinct quote tuples, so they are two instruments and not a repeated row. GC has no doubled
pair on any date. The persisted chain has no root column, so today the AM and PM roots collapse
onto one date and the split is invisible in stored data.

**Ruled for leg B.** This is not a judgement split. Leg A could not run that query and did not
claim to. The root is recoverable at engine time and the key is free at that point, and it is the
only way the AM/PM split ever becomes observable. Leg A's caution survives inside it: the class
stays `unknown` until the live capture, and keying by root does not assert a settlement time.

### 3.2 The volume ratio is the headline. The gamma ratio is gated and provisional. Both, plus leg B's late measurement.

Leg B's body proposed volume and traded gamma together. Its own completion pass then measured the
gamma comparator and fired a change condition against it: 4,740.8 bn at 16:42 ET on 08-28 against
1,222.4 bn at 15:08 ET on 09-04, and 0.0 at 16:54 ET on 08-27, with a maximum 0DTE gamma of 0.9321.
Near expiry the quantity follows the ATM strike's moneyness rather than traded size, and after
settlement it is a singularity or a zero. Leg A never built a headline gamma ratio and kept its
gross and signed GEX series separate and audit-only.

**Ruled: volume is the comparative the trader sees.** The gamma ratio reads None once the clock
passes `front.settles_utc`, and it stays provisional until the design's own 20-session baseline
shows whether its dispersion in the 15:00 to 16:00 ET band is set by moneyness or by session. If
moneyness, it is dropped. Volume is unaffected either way, since it freezes at settlement
(1,007,530 at both post-close snapshots).

This is the clearest case in the council of the two legs converging once the measurement existed.

### 3.3 Adopt leg A's unit discipline. Leg A.

Leg A rules that ES and NQ proxy totals are never printed as economic dollar notionals and never
compared across products, because the multipliers are 50 and 20 and the CBOE feed translates
retained strikes; and that the unit convention carries a named version so it cannot change
silently. Leg B says nothing about units.

**Ruled for leg A.** It costs a label and it prevents a class of wrong number reaching a trader.

### 3.4 Minimum eligible samples: 12 of 20. Leg A.

Leg A says at least 12 with a positive median; leg B says it would not accept fewer than 10. Both
call the number uncalibrated policy rather than a measured threshold.

**Ruled for leg A**, on the ground that the stricter of two admittedly uncalibrated numbers is the
right default when the failure mode is a comparative shown on thin history. Always display the
actual sample count, which both legs require.

### 3.5 B1: leg B's mechanism, leg A's contract.

These read as opposed and are complementary. Leg B found that the repo **already has** a per-year
holiday generator at `core/contract_calendar.py:170-232`, that both expiry rules already walk
through it, and that it disagrees with the static nine-date list on Juneteenth. It then measured
the tape and refuted the static list's semantics outright: Globex traded 1,020 one-minute bars to
16:59 UTC on 2026-07-03, a full day on 2026-05-25, and the same shortened session on 2026-06-19,
which is not on the list at all. Control, a full trading day, returns 1,380 bars. So
`MarketHoursSpec.holidays` is a US-exchange-holiday list applied as a closure list, and it is wrong
on about six days a year in the direction of telling a trader the market is shut while it prints
bars.

Leg A saw the two sources (its P40 notes they are not the same source) but built on neither, and
instead requires a hand-maintained exchange-verified dataset. Its load-bearing point is different
and it is correct: **coverage is not the same as generated dates.** A generator produces 2028's
dates without knowing 2028's early closes, and CME says holiday schedules are usually finalised
about two weeks ahead.

**Ruled: the generator supplies dates and names, a name-keyed map supplies the schedule semantics
(full closure, early close with its time, or unknown), and unknown is a legal value that makes the
clock facts read None rather than wrong.** That is leg B's design. Leg A's contract is layered on
top: validate coverage over the whole range a calculation touches, warn 60 days before the horizon
ends, and never certify an unverified exception as an ordinary day. Both legs independently reject
a calendar package, and both reject a test that fails on a calendar day, for the same reason: it
fails for whoever runs the suite that morning and the first response is a skip marker.

**Out of scope and it needs a row of its own:** `MarketHoursSpec.is_open` returns closed all day on
dates the tape shows trading. Whatever reads it for feed-silence detection or scheduling is getting
a wrong answer on about six days a year. That is a pre-existing defect with its own blast radius,
and leg B correctly refused to fold it into a calendar module.

### 3.6 B2 is in scope, and its cost is three times what leg B's body said.

Both legs rule that `resolve_option_expiration` is corrected in this task by delegating to
`calculate_option_expiry`. Leg A ran an isolated AST probe from `d1cf776b` confirming the fallback
returns `2026-09-18` for September and `2026-10-16` for October, both third Fridays. Leg B's
completion pass found its own body had undercounted the tests that pin the wrong value.

I verified the four sites myself rather than at the label:
`tests/options/test_expiry_walltime.py:68-69`, `tests/options/test_rithmic_feed.py:213`,
`tests/options/test_equity_expiry_resolution.py:110`, `tests/options/test_gc_monthly_candidates.py:77-79`.

⚠️ **The last one is a scope finding, not a miscount.** It asserts
`resolve_option_expiration(10, 6, as_of=date(2026, 8, 24)) == date(2026, 10, 16)` at `:77-79`, four
lines above asserting the correct OG rule at `:80`, and its own docstring at `:69-70` says that
reusing `resolve_option_expiration` "would be wrong by 22 days for OGV6". **The test asserts the
wrong date deliberately, as the contrast that gives the test its point.** Fixing B2 does not correct
an expected value there; it removes what the test exists to demonstrate. That test's purpose has to
be rewritten, and the plan owns that decision rather than a mechanical fixup.

## 4. Ruled by the operator, 2026-09-08

Three items went up and all three are ruled. Each is a recommendation of mine that the operator
took, so each stays mine under D298. Full record with the reasoning:
`tasks/operator-rulings.md`, 2026-09-08.

⚠️ **4.1 was ruled against my framing before it was ruled in my favour, and that order matters.**
The operator corrected the premise: interpretation is not fact-invention, and I had read
*"doesn't invent numbers or facts"* as governing *"just interprets"*. It does not. The design
recorded below is the one that survived the correction; §4.1 as first written is left standing
above it so the error is legible rather than quietly replaced.

### 4.1 The narrative constraint model. This is the real disagreement.

> ✅ **RULED, and NEITHER LEG WON.** Free prose (leg B) plus value binding (leg A) plus two checks
> neither leg built. Four categories:
>
> 1. **Values** - every number, level, price, ratio, count, time, date. Rendered by code, bound to
>    the subject they belong to. The model never types a digit.
> 2. **State claims** - *two dimensions agree*, *the bias is long*, *no signal fired*. Must match
>    the directive, and are checkable **with no numeral in the sentence**.
> 3. **Interpretation** - *delta is loading*, *a move is imminent*, *sellers are absorbed rather
>    than exhausted*, *the facts lean bullish*. **Free. This is the product**, and leg A's grammar
>    forbids all of it.
> 4. **Contradiction of the directive** - blocked, and not because it is invented. Blocked because
>    the signal path stays mech, so the narrative may shade the verdict and not invert it.
>
> **What the correction cost leg A.** Its counterexample *"Expect a rally"* was presented as
> fact-invention and is not: every input behind it is real and the sentence is a conclusion. Its
> other counterexample survives untouched - *"Delay is 20 minutes"* when the system says 12 and 20
> occurs elsewhere as a strike distance is a real number bound to the wrong subject, and leg B's
> allowlist passes it. **Category 1 is what kills it, and it is far cheaper than a grammar.**
>
> ⚠️ **Enforceability is uneven and the plan must say so rather than implying a uniform guarantee.**
> 1 and 2 are mechanical. 4 is mechanical where the prose declares a lean, not where it is vague
> ("positioning is building"). **3 is not enforceable at all, ever**: whether *a move is imminent*
> was a good read is calibration, not provenance. Rows 3 and 4 are why ruling 3 exists.

**Leg A: constrained composition.** Code emits a finite set of propositions with opaque IDs, typed
arguments and approved sentence variants. The model returns an ordered sequence of IDs and nothing
else. It may choose emphasis, order and variant. It may not supply any string, literal, quantity,
date or causal connector. The renderer expands every argument from the immutable fact set.

**Leg B: free prose with a numeric allowlist.** The model writes ordinary sentences from a small
prompt (the digest, the directive block, the calendar facts). A validator rejects any numeric token
not present in the fact material, plus any directive block, forbidden tag or degenerate output. It
explicitly does NOT mechanically enforce contradiction or the suppressions, calling those prompt
clauses audited by reading the stored prose weekly.

**On the enforcement question, leg A is right and leg B concedes the gap.** Leg A's counterexamples
are constructed, not empirical, and they are decisive: *"Delay is 20 minutes"* uses only numbers
already present yet changes a fact, and *"Expect a rally"* invents a direction with no numeral at
all. Leg B's validator catches neither. Leg B's own text agrees it does not try to.

**The ruling is yours because the cost is the product.** Leg A's grammar makes the no-invented-facts
promise mechanical, and pays for it by making the model an arranger of pre-approved sentences rather
than a writer. Your instruction was *"where the AI comes in is stringing together the facts into
prose, it doesn't invent numbers or facts, just interprets"*. Leg A's design satisfies the second
half completely and narrows the first. Leg B's satisfies the first and leaves the second to a prompt
clause and a weekly read. Leg A says so itself: if free-form interpretation is required, that
changes the enforceable promise and needs your ruling.

**A middle position exists and neither leg proposed it**, so treat it as mine rather than theirs:
leg A's grammar for every sentence carrying a number, quantity, date or level, and leg B's free
prose for the connective and interpretive sentences that carry none, with the number-free half still
gated on the tag and directive-block checks. That keeps the mechanical guarantee exactly where facts
live and keeps the prose readable. It is more work than either leg costed.

### 4.2 Where the narrative branch lives. My brief was wrong, and it distorted the council.

> ✅ **RULED: leg B's location, leg A's contract.** Inside the existing override block at
> `orchestrator.py:2172-2205`, not a fourth `brief_mode` value.
>
> 🔑 **The finding that settled it was in the config, not in either report.** `config.py:362` is a
> cross-validator reading `AI_MECH_CANDIDATE_ENABLED requires AI_BRIEF_MODE in {mech,
> mech_shadow}`. **A new mode value that does not also update that line silently switches the mech
> candidate OFF when the narrative is switched ON** - landing on the operator's own ruling that the
> signal path stays mech. It is one of ten mode-string sites and the failure mode is the one you
> miss. `:2198` stamps `provider="mech"`, which is the provenance trap both legs found, so the fix
> belongs where the stamp is written.
>
> **The argument for leg A that this overrides:** a parallel branch is more explicit and leaves a
> block with one job alone. Real, and outweighed by a silent enum miss.

My brief instructed both legs that the narrative "must not reuse the `mech_override` short-circuit"
and that a parallel branch was needed. **Leg A complied. Leg B refused it on a measurement** and
says so plainly: *"This is a design disagreement and no command settles it; it is for the
adjudicator."*

So this is not two independent opinions diverging. It is one leg obeying my instruction and the
other challenging it, and weighting them as equal votes would launder my instruction into evidence
for itself.

On the merits leg B has the measurement: ten sites branch on the mode string, five of them
membership tests in `{"mech", "mech_shadow"}` meaning "the directive is canonical", and a new mode
value has to be added to each one, where the failure mode is the set that gets missed. I confirmed
nine of the ten by grep at current HEAD. The override block at `orchestrator.py:2172-2205` is the
one place holding the mech directive and knowing it is mech-authored.

⚠️ **And leg A's objection does not land against what leg B actually proposed.** Leg A rejects the
location because "reusing `mech_override` prevents the requested call", which is true of the block's
early return at `:2172-2177`. Leg B does not keep that early return; it puts a branch inside that
block which calls the LLM when the flag is on. Leg A is refuting a design in which the block is left
unchanged, which is nobody's design.

**My recommendation: leg B's location, leg A's contract, and they are separable.** Both legs say so
independently. Leg B: *"only the call site moves"*. Leg A treats the composition contract as
orthogonal to where it is invoked. I am not taking this one myself because it flows directly from
4.1 and because my own brief created the split.

### 4.3 The shadow record: one envelope or five columns.

> ✅ **RULED: leg A's single versioned envelope, with its pre-declared evaluation target** - mid-price
> direction at 30 and 60 minutes from the first valid market reference, ties as a separate
> population, neutral primaries as a separate stratum.
>
> **Why, in order.** Fixing the outcome measure in advance is what stops the answer being chosen
> after the data is seen; there are at least five plausible measures and picking among them in a
> month guarantees a result nobody can trust. Leg A stores **values** rather than references, so a
> replay is exact, where leg B's baseline is recomputed from a table that keeps growing. And leg A
> counts rejections and provider failures in the denominator, which is the headline a success-only
> schema hides.
>
> **Cost accepted:** the more expensive half of Q5, and JSON rather than directly queryable columns.
>
> 🔗 **This is the same mechanism as 4.1 row 4 seen from the other side.** The narrative cannot
> overrule the directive; when it wants to, that disagreement is what gets recorded here, and it is
> the only evidence that could ever justify letting it.

**Leg A**: one versioned nullable `narrative_shadow` JSONB envelope carrying identity, the full
reproducible basis (frozen facts, comparison median and sample dates, all version stamps), every
provider attempt with latency and token cost, both verdicts, and the join keys. Plus a pre-declared
evaluation target: mid-price direction at 30 and 60 minutes from the first valid market reference
after the response was available, with ties as a separate population and neutral primaries as a
separate stratum.

**Leg B**: five nullable typed columns, directly queryable, storing status, the delivered prose, its
provider and model, and a bounded proposal object.

Leg A's is far richer and is the only one that makes a later replay reproducible, since it stores
values rather than references to mutable caches, and it counts rejections and failures in the
denominator. Leg B's is cheaper and answers its stated month-later question against `inputs_json`
and the weekly review.

**The reason this is yours rather than mine: leg A's pre-declared outcome measure is a research
design, and it commits in advance to what "the model was right" means.** That is a product
judgement about what you want to learn, not a schema choice. Leg A explicitly warns against
reporting a Brier score against an unspecified outcome, which is what leg B's version would drift
into. My recommendation is leg A's envelope and leg A's pre-declared target, with the caveat that it
is the more expensive half of Q5.

## 5. What each leg contributed that the other could not

This is the evidence asymmetry, recorded because it decides how to read several splits above.

| Leg B had, leg A could not | Leg A had, leg B did not |
|---|---|
| The AM/PM root duplication on ES and NQ third Fridays, measured per snapshot (3.1) | Cboe and Nasdaq specifications confirming 16:15 is the real index-options close, so B3's fifteen minutes is two facts and not drift |
| The tape refutation of the holiday list's closure semantics, with a healthy-case control (3.5) | COMEX rule 115101.E: a listed gold option keeps its listed expiration when the holiday schedule later changes, so regenerated arithmetic must not rewrite history |
| The intraday collapse of 0DTE open interest, 7.9 to 84.1 percent on 12 of 12 ES sessions, against the far block moving inside 3 percent on 11 of 12 | The two constructed counterexamples that defeat any digit or token check (4.1) |
| That the repo already owns a per-year holiday generator both expiry rules use | The unit-convention discipline (3.3) and the pre-declared evaluation target (4.3) |
| The four tests pinning the wrong GC expiry, found by auditing its own claim (3.6) | An isolated AST probe of the B2 fallback, run without database access |
| The gamma singularity that fired a change condition against its own design (3.2) | Explicit refusal to certify unverified calendar exceptions as ordinary days (3.5) |

Leg A's contribution is disproportionately reasoning and external sources; leg B's is
disproportionately measurement against this system. That is what the Docker denial produced, and it
is close to the ideal division for a council, by accident rather than design.

## 6. What the legs caught in my brief

Three, and all three are mine.

1. **The `MarketHoursSpec` path was wrong.** The brief's reading map named
   `src/booksmart/products/profiles.py`; it is `src/booksmart/products/base.py:21`. Leg A reported
   it as a correction; leg B navigated past it silently and cited the right file. Corrected
   2026-09-08 after both legs finished, with a note in the brief so a later reader does not read a
   `base.py` citation as a disagreement.
2. **B3 was misread.** The brief presented three RTH hardcodes of which "two disagree by fifteen
   minutes", framing it as drift. Both legs independently answered that two of the three are the
   equity cash session and agree, and the third is the CBOE index-options session, which legitimately
   closes fifteen minutes later and is read inside a poll gate. Migrating it to 16:00 would stop
   polling while `_SPX` and `_NDX` are still trading. The blocker survives, since there is still no
   authoritative cash-session source; its evidence does not.
3. **The Q4 instruction pre-committed the answer.** Covered in 4.2. This is the one that cost
   something: it removed the council's independence on the single question where the two legs most
   needed to disagree freely.

## 7. Still open, and not closeable from a desk

- The third-Friday payload capture, ES and NQ, between 13:30 and 14:30 UTC on **2026-09-18**. It
  settles which root class survives after the AM block settles, which is what unlocks leg A's
  disabled settlement rule and leg B's deferred AM SETTLED line. Both legs converge on this date and
  this window independently.
- Whether `resolve_option_expiration`'s wrong fallback is reached on a live path that feeds a brief.
  Leg A proved the computation is wrong and explicitly declined to claim emission reachability.
- The early-close time per holiday name, which is sourcing rather than design, and which the
  name-keyed map is shaped to receive.
- Three prompt lines carrying refuted numbers, on the live `skills/` bind mount, awaiting an
  operator ruling: `skills/es/market_macro.md:868`, `skills/es/trader_expert.md:1041`,
  `skills/es/options_flow.md:86`.
