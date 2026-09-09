# Second review gate, two-leg council: adjudication

Adjudicating `tasks/mech-calendar-plan-review-2-codex-2026-09-08.md` (leg B, Codex `gpt-6-astra`
xhigh, 67,133 bytes) against `tasks/mech-calendar-plan-review-2-opus-2026-09-08.md` (leg A',
`opus-reviewer` at max, 59,164 bytes). Both read revision 4 at `a88d3f22`. Both were blind to each
other; leg A' was dispatched after leg B's report was already committed and was forbidden to open it.

```
STATUS: ADJUDICATED. Both legs REJECT. 14 consolidated blockers. Revision 5 is required.
LAST UPDATED: 2026-09-09 06:52Z
OWNER: main session
VERDICT: REJECT, accepted in full from both legs. Nothing is overturned.

DONE:
  - Both reports committed before adjudication: leg B at 055c1857, leg A' at 77f3e0e0.
  - Read both in full. Merged and de-duplicated their findings into the 13 blockers below.
  - Verified the decisive claim myself rather than accepting it from either leg.
  - Resolved the one place the two legs directly contradict each other, with a command.
  - Verified the single most important finding only one leg made, at the source.

NEXT: revision 5 of tasks/mech-calendar-plan-2026-09-08.md against the 13 blockers below.
      Steps 1, 2 and 3 must be REWRITTEN, not annotated; that is the whole lesson of this gate.

THEN: PAUSE. The operator's stop still holds at the first code commit. NO CODE IS WRITTEN.
```

## The decisive finding, and I verified it rather than taking it on trust

Both legs independently reached the same mechanical conclusion: **steps 1, 2, 3 and 4 of revision 4
are byte-identical to revision 3.** So B1, B2 and B4 of the first review, all three accepted "in
full", were never applied to the text that governs the implementer, while the premises table around
them was corrected to say the opposite.

My own check, run against the two commits:

```
git diff 7f4f7466 a88d3f22 --numstat -- tasks/mech-calendar-plan-2026-09-08.md
  687  179

git diff -U0 ... | grep '^@@'
  ... @@ -276,0 +381,23 @@
  ... @@ -606,0 +734,16 @@      <- nothing between these two
```

Old lines 277 to 605 are untouched. That is a 329-line contiguous region containing step 1, step 2,
step 3, step 4 and step 5's header. Confirmed.

🔑 **This is the worst shape a plan revision can take, and it is worth naming precisely: the
premises were corrected while the instructions were not.** A reader who audits the premises table
concludes the finding was applied, because P34a now says step 2 extends a live table. Step 2 still
says it creates a new file. The annotation is what makes the defect invisible; without it, a reader
comparing the step against the review would have caught it immediately.

The plan's own STATUS list corroborates rather than contradicts. It enumerates B9, M5, B3, B6, M4,
M10, B5, M7, M2, B7, M1, P38, M3 and B8. **B1, B2, B4 and M6 are named nowhere in it.** Nobody
claimed to have applied them. The gap was not noticed.

## Where the two legs agree, which is where the evidence is

They ran blind and concurrently, so agreement is evidence and disagreement is what needs a ruling.
Eleven findings landed independently in both reports:

| # | Finding | Leg B | Leg A' |
|---|---|---|---|
| 1 | Step 1 unchanged: "two assertions", "no other test in `tests/options` changed state" | B1 | blocker 1 |
| 2 | Step 2 unchanged: `EARLY_CLOSE` demands a non-`None` time against 3.18's UNKNOWN; P34a never reaches the step; "two callers" is one | B2 | blocker 2 |
| 3 | Step 3 unchanged: per-block "share of total open interest" against step 6's "`oi_share` lives on `largest` and NOWHERE ELSE" | B3 | blocker 3 |
| 4 | BLOCK renders through the OI gate. Step 8 sets the field `None`, step 9 mutes only on `False`, criterion 8 requires absence | M5 | blocker 5 |
| 5 | `MechDirective` has no `state` field, which 10.1, 10.2 check 3 and criterion 6 all require | M1 | blocker 6 |
| 6 | Accepted prose displaces the PARSE. Both legs executed the pinned parser in memory | B6 | blocker 7 |
| 7 | Criterion 5's oracle compares new-with-facts against new-without-facts, never against `df7beb31` | B7, C.5 | blocker 8 |
| 8 | 6.1 contains no query, while P39 (labelled **measured**) and criterion 7 both cite one | B5 | blocker 10 |
| 9 | The baseline cannot be rebuilt from history: no root column on `options_strike_data`, and step 4 forbids a backfill | B5 | blocker 9 |
| 10 | `BriefResult` does not exist; the class is `BriefGenerationResult` | M3 | major |
| 11 | Six of the ten success criteria name no deciding command | C table | major |

Item 11 is the one to look at twice. The two legs graded all ten criteria separately, by different
methods, and **both arrived at exactly six failing**. Leg B's table C returns one Yes, three Partial
and six No. Leg A' counted six of ten against the plan's own header claim at 1.2 that "Each line
names the command that decides it". Independent convergence on the same integer.

Item 6 is the most serious of the eleven, because both legs went past reading and ran the parser.
Two reachable attacks, neither needing a digit:

- A partial injected block sets `malformed=True` at `bias_tracker.py:329-331`, and every consumer
  degrades to WAIT. That is silent suppression of directional signals.
- A complete block with `primary_p: [[primary_p]]` yields a fully parsed directive that overrides
  the mech one, because `bias_tracker.py:359` is a bare `float(primary_p_raw)` and `float("nan")`
  parses with no character in `0123456789`.

Leg B's executed output:

```
proposed_checks_accept= True  actual_parser_bias= None   malformed= True
proposed_checks_accept= True  actual_parser_bias= SHORT  malformed= False
control                       LONG                       False
```

The plan's `1.3` promise that "the directive is never mutated" does not cover this. The prose
displaces the *parse*, which is a different seam, and it is the seam the signal path reads.

## Where they disagree, resolved

**One direct contradiction.** Leg A' reports that revision 4's step swap silently dropped rev-3's
test 7, `test_vague_lean_is_accepted_and_the_docstring_says_so`, taking with it the asserted arm for
both 3.11's operator-ruled limit and 10.2's docstring requirement. Leg B's reference audit says the
opposite: "no additional silently dropped numbered swap test was verified".

Resolved by command:

```
git show 7f4f7466:tasks/mech-calendar-plan-2026-09-08.md | Select-String 'vague_lean'
  7. `test_vague_lean_is_accepted_and_the_docstring_says_so` - "positioning is building" passes. Assert

git show a88d3f22:tasks/mech-calendar-plan-2026-09-08.md | Select-String 'vague_lean'
  (nothing)
```

**Leg A' is right.** The test is in revision 3 and gone from revision 4. Leg B searched for a dropped
*numbered swap* test and this one is identified by name, so its negative is a scope artifact rather
than a refutation. It is carried as a major.

⚠️ Note what this is an instance of: a zero from a search whose pattern encodes the searcher's own
framing. The rule in `CLAUDE.md` is written about graphify and it is instrument-independent.

## What only one leg found

Both sets are verified below and both are carried. The asymmetry is the argument for a council: a
single leg at either model would have shipped a plan carrying the other's blockers.

**Leg B alone, and its blocker 4 is the largest miss on leg A''s side.** Step 6 puts a repository
baseline read "in `OptionsEngine._run_pipeline_blocking`, after step 5's ledger call". I read the
pinned method rather than accepting the citation:

```
engine.py:1197  def _run_pipeline_blocking(self, chain, now, oi_shift=None) -> tuple[...]:
engine.py:1200      """Compute GEX/hedging/buckets (worker thread); DOES NOT persist.
engine.py:1202      Runs OFF the event loop via ``asyncio.to_thread`` - must stay fully
engine.py:1203      synchronous and must not touch loop-side state OR the async repository.
```

**CONFIRMED, and it is a hard blocker.** The step places an async repository call inside the one
method whose docstring forbids exactly that. A literal implementer gets a coroutine back; an
inventive one starts a second event loop and breaches the repository's ownership constraint.

And the constraint is not only in the docstring: **both existing entry paths solve this exact
problem already, in the exact way step 6 does not**, each carrying a comment saying so.

```
engine.py:186   # Real OI-shift score from the EOD oi_daily baselines, loaded
engine.py:187   # loop-side and handed to the worker, which must never touch the
engine.py:188   # repository. ...
engine.py:189   oi_shift = await self._load_oi_shift(chain.spot_price)
engine.py:201   ) = await asyncio.to_thread(self._run_pipeline_blocking, chain, now, oi_shift)

engine.py:1304  # Real OI-shift score is loaded loop-side (async repo read) and
engine.py:1305  # handed to the worker - the worker never touches the repository.
engine.py:1306  oi_shift = await self._load_oi_shift(pipeline_chain.spot_price)
```

🔑 **So this is stronger than leg B claimed.** The repository already carries the pattern the plan
needs, twice, under a comment naming the constraint, and step 6 places its read on the wrong side of
it anyway. The fix is not a new design; it is the shape sitting three lines above the call the step
is trying to extend. Note also what leg B found in section 2.1: **the worker/repository boundary is
absent from the plan's own not-measured list**, so the plan neither honours the constraint nor
records it as open. Leg B's secondary point holds too: `records` belongs to
`_calculate_from_chain`, and `_run_pipeline_blocking` receives only its returned snapshot at
`engine.py:1216`.

Leg B alone also carries: both JSONB boundaries lack any wire contract, with no serializer, no
string-date convention, no representation for the `(date, root)` key and no schema-version value,
and `repository.py:181` is a named projection that will not round-trip the new field; the migration
rollback has no safe procedure and `alembic/env.py:48` selects `DATABASE_URL`, so step 4's verify
line is a production mutation rather than a read-only check; the narrative `await` has no timeout in
what was a deterministic emission path; root and date extraction does not cover three products,
since `OptionQuote` carries neither a root nor a contract month and CBOE passes its provider symbol
through unchanged; and the digit scan is ASCII-only, so "twenty" and a full-width "２０" both pass.

**Leg A' alone.** Its strongest contribution is the second half of B1. Both legs named the same four
unnamed tests; leg A' opened them and found that `test_gc_resolver_unchanged` carries a comment
recording a **deliberate decision** - that GC keeps the unadjusted third Friday, Juneteenth is not
walked back on the GC path, pinned byte-identically. Step 1 overturns a recorded decision without
knowing it exists, and the implementer meets four unexpected failures plus the STOP condition "a
test was already failing before your changes started", which will be false: they caused it.

Leg A' alone also carries: step 3's mutant 4 is an equivalent mutant inside the step's own gate,
because the field it says to "expose" is already exposed by step 3's spec, so test 5 passes before
and after and the implementer records a kill that never happened; step 9 has no Anchor against the
plan's own rule; `AM SETTLED` must be coded in step 9 while no step produces its inputs; and 6.1's
52 / 22 / 68 session figures do not reconcile.

**A minor with outside corroboration.** Leg B's minor 3 says P20b and step 7 call 2026-09-08 a
Monday and it is a Tuesday. Independently true from this session's own unrelated work: 2026-09-07
was Labor Day, and the options snapshot table has no rows for 09-05, 09-06 or 09-07 for any symbol.
Leg A' did not catch it.

## The 14 consolidated blockers for revision 5

Ordered by what blocks the implementer earliest.

| # | Blocker | Source |
|---|---|---|
| 1 | Step 1 is unchanged. B1 unapplied: five tests in four files, one of which pins a recorded decision step 1 overturns | both, A' stronger |
| 2 | Step 2 is unchanged. B2 unapplied: `EARLY_CLOSE` demands a time 3.18 says ships UNKNOWN; P34a's live-table extension never reaches the step | both |
| 3 | Step 3 is unchanged. B4 unapplied: the forbidden OI share is still mandated, and its mutant 4 is unkillable | both, A' stronger |
| 4 | Step 6 puts an async repository read inside `_run_pipeline_blocking`, which forbids it at `engine.py:1202` | B only, verified here |
| 5 | Rank and provisional gamma still have no step, no field and no test. B3's own recurrence | both |
| 6 | BLOCK renders unknowns through the OI gate: `None` is not `False`, against criterion 8 | both |
| 7 | `MechDirective` has no `state` field, so 10.2 check 3 and criterion 6 cannot be written | both |
| 8 | Accepted prose displaces the parsed directive. Signal-path integrity, executed by both legs | both |
| 9 | Criterion 5 and step 11 test 1 name an oracle nobody builds; no golden is captured at `df7beb31` | both |
| 10 | 6.1 contains no query, while a **measured** premise and a close criterion both cite one | both |
| 11 | The baseline cannot be rebuilt from history, so criterion 7 is false at close by construction | both |
| 12 | Both JSONB boundaries lack a wire contract, and the repository read projection will not round-trip | B only |
| 13 | The migrations have no safe execution and rollback procedure, and the verify line targets production | B blocker, A' major |
| 14 | P30 is labelled **measured** in the table while the plan's own STATUS and step 6 both say UNVERIFIED | B only, verified here |

Blocker 14 arrived from leg B's premises audit and I checked all three places before recording it,
because it is the byte-identical-steps failure in miniature and I did not want it on one leg's word:

```
line 228  | P30 | ...times out at 120 s... | measured | the timed-out query and its bounded replacement |
line  31  OPEN: ... P30 (the 120 s timeout) was not re-run by the reviewer and stays UNVERIFIED
          rather than being promoted.
line 894  WARNING Bound the query. P30 is UNVERIFIED and stays that way.
```

🔑 **The author wrote the correction in two places and left the governing label alone.** That is
the same mechanism as steps 1 through 3, on a smaller surface, and it is the second instance in one
document, which is what makes it structural rather than an oversight. The premises table is what
`AGENTS.md` appoints as the thing a second reader audits; a false label there is not cosmetic.

## What section D adds beyond the blockers

Leg B audited all 42 premise rows individually and the systematic finding is worth more than any
single row: **a large share of the table puts two claims under one label**, which the repo's own
rule forbids in the sentence "one row, one claim, one label", added after the table passed a claim
it should have caught. The recurring shape is a measurement in the first clause and an inference in
the second, inheriting **measured** from its neighbour: P1 (a measured head plus an inferred
allocation), P16 (no root column, plus "so it cannot be recovered"), P17a, P17b ("which excludes
both a greeks fault and a quote fault"), P17c ("nothing false reached the trader"), P20a ("which is
settlement"), P25 and P28.

Leg B also read section 2.1, the plan's own not-measured list, as **honest but incomplete**, and one
of the omissions is exactly what blocker 4 turns on: **the worker/repository boundary is not named
there.** So the plan neither implements that constraint nor lists it as an open question. The other
omissions it names are the unavailable query evidence, the session and timezone assumptions, whether
GC-only sampling applies to ES and NQ, the baseline query cost, the output wire schemas, and the
narrative state mappings.

## What this gate says about the process, which is the part worth keeping

**The council earned its cost, and the measurement is specific.** Of 14 blockers, 9 were found by
both legs, 4 by leg B alone and 1 by leg A' alone in its decisive form. Either leg shipping alone
would have passed a plan carrying between one and four blockers, and blocker 4 is one that stops
the implementer dead at step 6.

⚠️ **The near-miss is the one to record.** Leg A was lost to a rate limit and leg A' only exists
because the operator pre-authorised an opus substitution. Had the council run as one leg plus a lost
leg, blocker 4 would have shipped if the survivor was A', and the recorded-decision half of blocker 1
plus the dropped test would have shipped if the survivor was B.

**And the first adjudication's own language is implicated.** It reads "Verdict accepted in full:
REJECT. Nothing in this report is overturned." Accepting a verdict is not applying it, and nothing
in the revision-4 process checked the difference. The cheap instrument exists and both legs reached
for it unprompted: **diff the revision against its predecessor and confirm that every accepted
finding's step actually moved.** That check costs one command and would have caught all three.

## Not adjudicated here

The plan's `P21` still reads that the GC open-interest cause is unmeasured. That has moved
substantially since revision 4 was written, in `tasks/gc-oi-dark-2026-09-08.md`: the symptom is now
known to be an empty denominator at `engine.py:542` rather than an OI outage, a control over four
healthy days refutes the benign reading of it, and volume and OI are measured to go dark together on
every day with data. Revision 5 should re-derive P21 from that file rather than from revision 4's
text. It does not change any of the 13 blockers.
