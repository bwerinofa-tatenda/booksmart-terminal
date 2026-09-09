# mech-calendar plan, revision 4 - Opus council leg (blind)

```
STATUS: complete
LAST UPDATED: full leg written and closed - verdict, 10 blockers, 15 majors, 17 minors, what the
              plan gets right, 8 refutations, open questions, and the verification log. The final
              edit corrected the cull arithmetic (50 raw candidates, not 38) and flipped this line.
TOOLS: Bash is DEAD on this host. Every call, including a bare `git rev-parse HEAD`, returns
       exit 2 with `/usr/bin/bash: -c: line 95: unexpected EOF while looking for matching '`.
       It fails inside its init prelude before executing the command, so it is a LOUD failure
       rather than the silent false-clean mode AGENTS.md documents. The side-effect probe file
       `bashprobe-opusleg-k7m2q9x4.txt` (a name minted this turn, not `bashprobe.txt`) did NOT
       land, confirmed by a PowerShell read-back that returned nothing. PowerShell WORKS:
       `git rev-parse HEAD` returned 1386ff943ade1f735830fdce53db03ac2029b901, and every
       command in "What I verified" below ran through it. Read/Grep/Glob used for every file
       read, per the operator ruling; no `cat`/`head`/`sed -n`. The `Edit` tool was disabled
       part-way through this run, so the closing correction was applied with a full `Write`.
LEG: opus (this file), single leg, written blind. The codex leg's report at
     tasks/mech-calendar-plan-review-2-codex-2026-09-08.md was NOT opened, and neither was
     tasks/mech-calendar-plan-review-2-2026-09-08.md.
     ⚠️ ONE LEAK, DISCLOSED: an early repo-wide `Grep` for `BriefResult` (before I had scoped
     my searches to src/ and tests/) returned one matching line from the codex report, its M1
     row. I stated it at the time, scoped every later search, and note here that the
     `BriefResult` finding was already formed independently - a `class BriefResult` grep
     returning nothing in src/ is what prompted the follow-up. No other line of that file has
     been seen.
PIN: every citation is against a88d3f22 unless it says otherwise. HEAD has moved to 1386ff94.
     Plan line numbers are `git show a88d3f22:tasks/mech-calendar-plan-2026-09-08.md` (1,499
     lines). Source line numbers are the working tree, which has not moved on any file cited.
CONFIRMED: 10 blockers, 15 majors, 17 minors. 8 candidates refuted and kept with the command.
OUTSTANDING: nothing.
```

## Verdict

**REJECT. 10 blockers.**

Revision 4 is a real improvement on the six findings it engaged with, and B9's fix in particular is
the best work in the document. But it did not apply three of the nine blockers it accepted **in
full**, and the reason is mechanical rather than a matter of judgement: **steps 1, 2, 3 and 4 are
byte-identical to revision 3.** B1 lives in step 1, B2 in step 2 and B4 in step 3, so all three are
still standing exactly as the first review found them, while the premises table around them was
corrected to say the opposite. That is the worst shape a plan can have, because a reader who checks
the premises concludes the finding was applied.

On top of that, revision 4 reproduced the defect it was written to fix. B3 was a blocker because 3.4
declared the volume ratio the headline and no step produced it. 3.4 has a second half - the gamma
ratio, `None` past `front.settles_utc` and provisional before it - and no step produces that either;
and the design's EXPIRY line needs a rank `r of N` that step 6 does not compute, which the plan's own
diagnosis of B3 names as one of the three things revision 3 failed to produce.

And the narrative layer, which is the part that reaches a trader, has a live-path hole the four
validator checks do not touch: model prose is concatenated ahead of the real directive block and then
fed to `parse_brief_directive`, which takes the **first** `<brief_directive>` it finds.

## Cull

50 raw candidates, **42 findings verified** (10 blocker, 15 major, 17 minor), **8 refuted**. The
refutations are kept below with the command that killed them. Four of the eight were killed by
reading source I had already reasoned about wrongly, which is the reason the section exists.

---

## Axis A. APPLIED or ANNOTATED, for all nineteen accepted findings

The decisive command, and it settles most of this table at once:

```
git show 7f4f7466:tasks/mech-calendar-plan-2026-09-08.md  -> 991 lines
git show a88d3f22:tasks/mech-calendar-plan-2026-09-08.md  -> 1499 lines
old[280..603] vs new[407..730]: 14,957 chars each, -ceq TRUE
```

Those 324 lines are byte-identical between revisions, and they contain, in full:

```
310: ### Step 1 (G, B2). Correct `resolve_option_expiration` to the real OG termination rule
398: ### Step 2 (F, B1). Holiday names and semantics
467: ### Step 3 (A). The per-expiration ledger, as a pure function
536: ### Step 4 (A). Migration 0046 and the snapshot column
590: ### Step 5 (A). Wire the ledger into the engine snapshot   <- header only; the body was rewritten
```

(numbers above are revision 3's). `git diff 7f4f7466 a88d3f22 --numstat` on this file is
**687 insertions, 179 deletions**, and there is **no hunk at all between `@@ -274,6 +378,29 @@` and
`@@ -604,6 +731,22 @@`.** Steps 1 to 4 were not edited by revision 4.

The plan's own STATUS block corroborates it rather than contradicting it. Lines 26-27 enumerate what
revision 4 did, finding by finding, and the list is B9, M5, B3, B6, M4, M10, B5, M7, M2, B7, M1, P38,
M3, B8. **B1, B2, B4 and M6 are named nowhere.** Nobody claimed to have applied them; the gap simply
was not noticed, which is what a whole-plan gate exists to catch.

| finding | verdict | the normative text that now governs | grep / command |
|---|---|---|---|
| **B1** step 1 understates its blast radius | **NOT APPLIED, not even annotated** | ":495" *"Then fix the two assertions this breaks. P6."* and ":514" *"no other test in `tests/options` changed state"*. Files list is still three files (":445-448") | byte-identity above; `Grep test_resolve_option_expiration_uses_third_friday\|test_adv_fetcher_uses_shared_monthly_parser\|test_gc_resolver_unchanged\|test_resolve_expiry_fallback_carries_walltime_for_unknown_root tests/` returns four hits in three files the plan never names |
| **B2** step 2's test 2 vs its anti-goal; the second name table; the caller count | **NOT APPLIED. Worse: revision 4 added text that contradicts it** | ":554-555" test 2 demands `EARLY_CLOSE` **with a non-`None` local time**, while new 3.18 (":398") says the time *"ships as `UNKNOWN` with a reason, never guessed"*. ":535" still says *"new: `src/booksmart/core/market_holidays.py`"* while new P34a (":232") says step 2 *"EXTENDS a live table rather than creating one"* | byte-identity above; `Grep CME_HOLIDAY_NAMES` over the plan returns only P34/P34a, never step 2 |
| **B3** the spine's ledger contents have no step | **APPLIED, two thirds** | new step 6 (":787-941"): `settles_utc`, `volume_ratio`, `baseline_sessions`, `baseline_unavailable_reason`, `largest`, `oi_share`, `matches_rule`; step 8 adds `weekday`, `session`, `next_monthly_termination_dte`; criterion 7 added | `Grep -i "gamma\|rank"` over the plan: no step produces a gamma ratio or a `rank`. See blocker 4 |
| **B4** step 3 exposes the 0DTE OI share; test 5 cannot detect it | **ANNOTATED ONLY, in a different step** | step 3 still says every block carries *"the block's share of total open interest across all blocks"* (":617"), test 5 (":639") and mutant 4 (":652") unchanged. 6.2 (":865") reverses it three steps later | byte-identity above |
| **B5** `GC FRIDAY` is wrong-directional; the listing-size fallback is refuted | **APPLIED** | ":1135-1152" and P29a (":226"); test 5 and test 6 replace the old test 5 | `Grep "listing size"` over the plan: only in the ⛔ that refutes it |
| **B6** the threshold gates a different population | **APPLIED** | ":971-986" *"It is the engine's own `oi_coverage` value, passed into the ledger function by the step 5 call site"*, `LEDGER_OI_AVAILABILITY_THRESHOLD`, P37 | `Read src/booksmart/options/engine.py` confirms P37's comment |
| **B7** step 10 names no mechanism | **APPLIED, with a hole** | 10.1 (":1199-1229") and 10.2 (":1231-1263"): the three-field contract, `[[name]]` placeholders, the signature and the four checks | the `state` field it turns on does not exist; see blocker 6 |
| **B8** criteria 4 and 5 false, 6 circular | **APPLIED, with defects** | ":134-162": 4 reads `0047`, 5 is field identity plus a bounded digest delta, 6 reads off the envelope, 7/8/9 added | criteria 5 and 7 name instruments that do not exist; blockers 8 and 10 |
| **B9** the ledger never reaches the row | **APPLIED, and it is the best fix in the document** | ":734-748" ⛔ block, the second red test (":762-764"), mutation 2 (":781-783"), P36/P36a, R9 | `Read engine.py:311-340` confirms the dict literal |
| **M1** provenance, placement, provider | **APPLIED, with a wrong identifier** | 11.1 (":1324-1340") and 3.16 | `BriefResult` does not exist; see major M-a |
| **M2** validator before the branch | **APPLIED** | 3.17 (":392-396"), steps renumbered 10 then 11 | plan headings |
| **M3** orchestrator missing from the envelope step | **APPLIED** | ":1392-1395" | plan text |
| **M4** step 7's close fields contradict themselves; B3 dropped | **APPLIED** | step 8's field table (":1062-1072"), `cash_session` added, `signal_capture.py` deferred with a `Dnnn` | P35 verified: `Grep cash_session src/booksmart/products/` returns one comment |
| **M5** step 5's mutant is equivalent | **APPLIED** | ":775-780" *"drop the final record before the ledger call"* | plan text |
| **M6** root extraction per provider; the `.date()` rule | **NOT APPLIED** | 3.1 (":268-270") unchanged: *"the root comes off the quote symbol"*. No CBOE rule, no `.date()` rule, no premise row | byte-identity of the surrounding region plus `Grep "_root_of\|SPX\|NDX"` over the plan: no hits |
| **M7** step 8 test 4 checks 7 of 16 fields | **APPLIED** | ":1160-1168" all fifteen non-digest fields, with the sixteen named | `Read mech_directive.py:308` confirms sixteen |
| **M8** P21 rests on a defect the record does not support | **APPLIED** | P17a/P17b/P17c/P20a/P20b, P21 now lists *"a cash-open republish"*, trigger is the first post-holiday morning, owner is D506 | plan text |
| **M9** flag names unnamed | **APPLIED** | `AI_NARRATIVE_ENABLED` (":1314"), `AI_AM_SETTLED_LINE_ENABLED` (":1111") | plan text |
| **M10** step 7 test 4 conflates two absences | **APPLIED** | ":1082-1087" | plan text |

Minors: **m1 half-applied** (P32 corrected, step 1's *"three places"* not), **m5, m7, m9 applied**,
**m2, m3, m4, m6, m8, m10 not applied** (m6 and m8 because their steps were untouched). Detail in the
minors section.

**Score: 6 of 9 blockers applied, 9 of 10 majors, 4 of 10 minors.** Three blockers and one major are
standing verbatim in a plan whose adjudication reads *"Verdict accepted in full: REJECT. All 9
blockers, all 10 majors and all 10 minors are accepted... Nothing in this report is overturned."*

---

## BLOCKERS

### Blocker 1. B1 is unapplied: step 1 breaks five tests in four files and names one

**What the plan says.** ":495-503" *"Then fix the two assertions this breaks. P6. In
`tests/options/test_gc_monthly_candidates.py`, `test_og_termination_is_not_the_futures_last_trade_date`"*,
two bullets, one file. Files list (":445-448") names three files. Verify (":513-514") *"no other test
in `tests/options` changed state"*. Anti-goal (":519-521") *"Do not change any of the three callers at
P9; they call the same signature and get a corrected answer for free."*

**Measured.** The first review ran the full suite with the plan's own delegation applied through a
pytest plugin: `5 failed, 7777 passed, 1 skipped, 26 deselected`. I did not re-run the suite (see
"What I could not check"), but I opened all four tests the plan does not name and every one pins the
third-Friday answer that step 1 removes:

- `tests/options/test_rithmic_feed.py:211-214` - `test_resolve_option_expiration_uses_third_friday`:
  `expiration == get_third_friday(2026, 4)` and `== date(2026, 4, 17)`. Under the delegation OGJ6 is
  2026-03-26. **The plan adds its new red test to this same file** (":453"), three lines above a test
  whose *name* asserts the opposite behaviour, and never says to rename it.
- `tests/options/test_rithmic_feed.py:216-224` - `test_adv_fetcher_uses_shared_monthly_parser` pins
  `{"expiration": date(2026, 4, 17)}` through `ADVFetcher._parse_option_symbol("OGJ6C2800")`.
- `tests/options/test_expiry_walltime.py:61-69` pins `expiry_datetime_utc(date(2026, 6, 19))` and
  `datetime(2026, 6, 19, 17, 30, tzinfo=utc)`, so the fix is not a date swap: the corrected value has
  to be re-wrapped in the same walltime helper.
- `tests/options/test_equity_expiry_resolution.py:97-110` - `test_gc_resolver_unchanged`, and this one
  is not a value at all. Its comment reads: *"GC keeps 12:30 CT and the UNADJUSTED third Friday
  (2026-06-19 - Juneteenth is NOT walked back on the GC path; **byte-identity pin**)."* That is a
  recorded decision that the GC path deliberately does not walk back off a holiday, and
  `calculate_option_expiry` walks back off a holiday by construction (P3). Step 1 overturns a pinned
  decision and does not know it exists.

**Why it is a blocker rather than a documentation slip.** The implementer runs
`PYTHONPATH=src python -m pytest tests/options -q` (the plan's own verify line), sees four failures
the plan told them not to expect, and faces the STOP condition *"a test was already failing before
your changes started"* - which is false, they caused it. Either they stop and the task stalls at step
1, or they rewrite four pinned assertions with no expected values given and no instruction to rename
the test whose name is now a lie.

**Fix.** List all five tests with their corrected values (OGJ6 2026-03-26, OGM6 2026-05-26 keeping the
17:30 UTC wrapper, OGV6 2026-09-24), rename `test_resolve_option_expiration_uses_third_friday`, add
`test_expiry_walltime.py` and `test_equity_expiry_resolution.py` to **Files**, decide explicitly what
happens to `test_gc_resolver_unchanged`'s Juneteenth pin, and rewrite the verify line as *"exactly
these five tests change state and nothing else in the suite does"*. Extend 3.13 to cover all five
edits, not one.

### Blocker 2. B2 is unapplied, and revision 4 added text that contradicts step 2 in a third direction

Three documents in one plan give three answers for one date.

| where | what it says about the day after Thanksgiving 2026 |
|---|---|
| step 2 test 2, ":554-555" | resolves `EARLY_CLOSE` **with a non-`None` local time** |
| step 2 test 3 + anti-goal, ":556-558", ":590" | *"a date the generator does not produce ... resolves `UNKNOWN`"*, and *"Do not change what dates the generator produces"* |
| 3.18 + 2.1, ":398-402", ":259-262" | the early-close TIME *"ships as `UNKNOWN` with a reason, never guessed"* |

`_get_us_holidays` (`core/contract_calendar.py:170-232`) returns a `set[date]` of full closures only
and does not produce 2026-11-27. So under the anti-goal, test 3 makes test 2 fail; and under 3.18,
test 2's *non-`None` time* is the guessed value 3.18 exists to prevent. Revision 4 took the right
decision on the time and left the test that demands the opposite untouched, because it never opened
step 2.

**Second half, and it is the cleanest APPLIED-vs-ANNOTATED instance in the plan.** New P34 (":231")
records that `CME_HOLIDAY_NAMES: dict[date, str]` already exists at `products/cme_holidays.py:24` and
is bound on all three products; new P34a (":232") concludes *"Step 2 therefore EXTENDS a live table
rather than creating one, and creating a second name map beside it would leave two tables disagreeing
with no gate between them."* Step 2's normative text says (":535") *"new:
`src/booksmart/core/market_holidays.py`"* and (":539-540") *"The generator supplies dates and names. A
separate name-keyed map supplies semantics"*, and mentions `CME_HOLIDAY_NAMES` nowhere. The premise
row forbids exactly what the step instructs.

The two tables **already** disagree, which is what makes P34a's warning concrete rather than
stylistic: `_get_us_holidays` includes Juneteenth 2026-06-19; `CME_HOLIDAY_NAMES` carries nine 2026
dates and does not.

**Third half.** ":566" *"update its two callers"*. Measured: `Grep _get_us_holidays src/` returns
`contract_calendar.py:167` (the one caller), `:170` (the definition) and `products/base.py:37` (a
comment). One caller. The step's own *"and any other. Grep `_get_us_holidays` before editing"* softens
it, but the number is still wrong in a step whose numbers the implementer is told to trust.

**Fix.** Decide, in the step: which table is authoritative and what happens to the other; whether the
generator emits early closes at all; and restate test 2 as `EARLY_CLOSE` with a `None` time and a
reason, matching 3.18. Then reconcile Juneteenth.

### Blocker 3. B4 is unapplied in step 3, reversed only in step 6, and step 3's mutant 4 is unkillable

Step 3 still instructs the forbidden field:

- ":617" - every block carries *"the block's share of total open interest across all blocks"*.
- ":626-627" - *"Never compute or expose the 0DTE open-interest share (1.3)."*
- ":639-640" - test 5: *"build a 0DTE block with positive OI and assert the returned structure exposes
  no 0DTE OI share field at all"*.
- ":652" - mutant 4: *"Expose the 0DTE OI share. Test 5 fails."*

6.2 (":865-871") states the correct design three steps later, and states why: *"GC's front block **is**
the 0DTE block on the large majority of weekdays, so a generic `oi_share` on `front` is the forbidden
number wearing a different name. Revision 3's test 5 looked for a field named for 0DTE, found none,
and passed while the value sat in plain view."*

Three consequences, and the implementer hits all three:

1. **Step 3 is built wrong.** Steps ship in order, each independently green; step 3's normative text is
   what governs step 3.
2. **Mutant 4 is unkillable at step 3, and reports a kill it did not make.** The 0DTE OI share is
   already exposed by step 3's own output spec, so "expose it" is a no-op, test 5 passes before and
   after, and the implementer records the mutant as killed. That is the exact `pin-the-defect` failure
   AGENTS.md calls an equivalent mutant, sitting inside a step whose mutation set is the gate.
3. **Nothing tells the implementer to delete it at step 6.** 6.2 says the field lives on `largest` and
   nowhere else, but step 6's Files, tests and anti-goals never mention removing the field step 3
   added, and "replace, do not accumulate" is left to be inferred.

**Fix.** Rewrite step 3's output spec so no block carries an OI share; delete test 5 and mutant 4 and
replace them with 6.4's test 5 (`largest` is never the 0DTE block); or, if the fields must exist at
step 3, say in step 3 that step 6 removes them and make step 3's test assert the interim shape
explicitly.

### Blocker 4. B3's recurrence: two of 3.4's four decisions still have no step

3.4 (":281-283") is one decision with two halves:

> **3.4 The front expiration is what gets ranked, and volume ratio is the headline.** Gamma ratio is
> `None` past `front.settles_utc` and is marked provisional before it. Both legs converged on this
> independently.

Step 3 restates both halves at ":624". Revision 4 built the first half and not the second.
`Grep -i "gamma"` over the whole plan returns 3.4, step 3's restatement, P12, P15, P17b, P17c, and
step 5's tuple - **no field, no step, no test, no criterion produces a gamma ratio.** `settles_utc` is
added by 6.2 and its only stated purpose in 3.4 is to gate a quantity that does not exist.

The same is true of the rank. `design-fable.md:129` gives the EXPIRY line as *"front block DATE settles
HH:MM UTC; traded volume R times its 20-session norm for this hour **(rank r of N)**"*, and
`design-fable.md:140` makes `front.rank` the instrument for the whole design's stated payoff: *"did
signals emitted with `front.rank` in the top quintile behave differently"*. 6.2's field table produces
`baseline_sessions` (the N) and no `r`. Step 9's EXPIRY (":1127-1129") renders *"the volume ratio with
the session count it was taken over"*. `Grep -i rank` over the plan finds `rank` used only for the
front tie rule and for ranking by OI.

**Why this is a blocker and not a nice-to-have.** B3 was a blocker for precisely this shape: a spine
decision with no step, no field and no criterion, discovered only when the display step reached for an
input nobody built. The plan's own diagnosis of B3 (":791-793") reads *"an EXPIRY line the design
defines in terms of `front.volume_ratio`, `front.settles_utc` and **a rank**, none of which any step
produced"* - and then produces two of the three. An implementer reaches step 9, needs `r of N`, and
either invents a rank from a pool they do not have or drops it silently, which is what step 9 already
did.

**Fix.** Either add `rank` (the current session's position among the eligible pool, one line given the
pool is already in hand) and the gamma ratio to 6.2, with a criterion for each; or record in 2.1 that
both are dropped from this task, with the reason, so the next reader does not find them missing and
re-derive this finding. Silence is what made B3 a blocker.

### Blocker 5. The BLOCK line renders through the OI gate, contradicting criterion 8, with no test

Four quotes, and they cannot all be true:

- `design-fable.md:130` - BLOCK fires when *"`largest` non-None **and** `largest.matches_rule` is not
  False"*. Two conjuncts.
- Step 9, ":1130-1132" - *"`BLOCK` carries `largest_expiration` and `largest_oi_share`, and is muted
  entirely when `largest_matches_rule` is `False`"*. One conjunct.
- Step 8's field list, ":1067" - *"`largest_expiration`, `largest_oi_share`, `largest_matches_rule` |
  step 6, **all `None` when step 7's gate fired**"*.
- Step 9's design rule, ":1124" - *"A `None` fact renders as an explicit unknown marker, not as a blank
  and not as a zero."*

So when the OI gate fires, `largest_matches_rule` is `None`. `None` is not `False`. The mute does not
trigger. The BLOCK line renders with two explicit unknown markers. And criterion 8 (":155-158") says:

> **When `oi_coverage` is below `LEDGER_OI_AVAILABILITY_THRESHOLD`, the ledger's OI-derived fields are
> null with a reason and the OI-derived display lines are **absent** from the digest** - not zero, not
> "0 contracts", not a wall at strike 0. This is the 2026-09-08 outage's lesson made mechanical.

Step 9 has no test for the gate-fired case. Its test 5 covers `matches_rule` `False`; test 6 covers
GC FRIDAY; test 3 covers a `None` `front_volume_ratio`. So on the next multi-hour GC open-interest
episode - which step 7's own text says will recur, hours long, and did so twice in thirty days - the
digest carries a BLOCK line reading "unknown" where the criterion says it must carry nothing, and no
test in the plan fails.

**A second contradiction on the same fields.** 6.2 types `largest.matches_rule` as `bool` (":863")
while step 8 says it is `None` when gated (":1067"). The implementer must pick, and the two picks
render differently.

**Fix.** Step 9's BLOCK rule becomes *"rendered only when `largest_expiration` is not None and
`largest_matches_rule` is not False"*, matching the design; add a step 9 test that a gated ledger
produces no BLOCK line at all; and make 6.2's type `bool | None`.

### Blocker 6. `MechDirective` has no `state` field, and three load-bearing places reference one

- 10.1's contract, ":1211" - `state` is *"one of the directive's own state vocabulary. Not free text"*.
- 10.2's check 3, ":1243" - *"`result.state` does not match the directive's state. Reject."*
- Criterion 6, ":145-146" - *"its recorded `state` equals the directive's state on every row"*.

Measured. `class MechDirective` at `src/booksmart/ai/mech_directive.py:308` carries exactly sixteen
fields, and the plan itself lists all sixteen at ":1161-1164": regime, bias, conviction, primary_p,
dimensions_aligned, invalidation, squeeze_watch, alt1_bias, alt1_p, alt1_activation, alt2_bias,
alt2_p, alt2_activation, rules_fired, digest_text, directive_block. **None is `state`.** `Grep "state"`
over that module returns `Finding.state` at `:148`, `:156` and `:340` - a per-specialist field on the
LLM-fed findings, not on the directive - plus a docstring and a word in a comment.

So the model's `state` enum has no vocabulary to draw from, check 3 cannot be written, tests 4 and 5
of step 10 cannot be written, and criterion 6 - which B8's fix moved onto the envelope specifically to
make it *"a second instrument"* - has nothing to compare. A literal implementer picks `regime`, or
`bias`, or a `Finding.state`, and each choice is a different product with a different failure mode.
Note that `bias` is the one that would make check 3 and check 4 redundant, and `regime` is the one
that makes check 3 the interesting check; the plan gives no way to tell.

**Fix.** Name the field. If it is `regime`, say so and give the vocabulary (the `_select_regime` output
set); if a new `state` is intended on `MechDirective`, that is a step, and it is a change to the
directive, which 1.3's first anti-goal forbids.

### Blocker 7. Model prose reaches `parse_brief_directive`, and the validator does not guard the tag

This is the live signal path and the plan does not mention it.

**The mechanism, all measured.** In narrative mode 11.1 (":1329-1332") keeps
`content = <prose> + "\n\n" + directive_block`. The override block at `ai/orchestrator.py:2172-2205`
does `parsed = bias_tracker.parse_brief_directive(content)` and returns it on the
`BriefGenerationResult`. In `signals/bias_tracker.py`:

```python
_DIRECTIVE_BLOCK_RE = re.compile(r"<brief_directive>(?P<body>.*?)</brief_directive>",
                                 flags=re.DOTALL | re.IGNORECASE)          # :270-273
def _scalar(body, key):
    m = re.search(rf"^\s*{key}\s*:\s*(?P<v>.+?)\s*$", body, re.MULTILINE | re.IGNORECASE)  # :287
block = _DIRECTIVE_BLOCK_RE.search(brief_text)                              # :302
```

`search` returns the **first** block; `_scalar` returns the **first** matching key. So prose containing
the literal string `<brief_directive>` is parsed **instead of** the real block that follows it.

**Two reachable outcomes, both digit-free, so both pass 10.2's four checks.**

1. **Suppression.** Any prose carrying `<brief_directive>` with an incomplete body sets
   `malformed=True` (`:329-331`), and the function's own docstring says *"the consumers treat that
   exactly like a missing directive: bias unproven -> WAIT"*. The live signal path stops emitting a
   directional bias while the brief reads normally to a human.
2. **Substitution.** The four required scalars are regime, bias, conviction, primary_p (`:329`). `bias`
   must be in `{LONG, SHORT, NEUTRAL}` (`:336`); an out-of-vocabulary `conviction` only **warns**
   (`:352-358`); and `primary_p` is a bare `float(primary_p_raw)` (`:359`). **`float("nan")` and
   `float("inf")` both parse and neither contains a character in `0123456789`.** So a digit-free,
   placeholder-free paragraph can carry a complete, well-formed directive block that overrides the mech
   one on the live path.

10.2's four checks are digits, unknown placeholder, state, lean. None looks at the tag. Step 11's five
mutants do not include it. The plan names `parse_brief_directive` exactly once, in step 9 test 4's
rationale (":1165"), and never in step 10 or 11.

**Why the existing anti-goals do not cover it.** 1.3's first line is *"The directive is never mutated by
any of this... Display and narration read the directive; they do not write it."* The prose does not
mutate the `MechDirective` object; it displaces the *parse* of the rendered block, which is a different
seam, and it is the seam the signal path reads.

**Fix.** Add check 0 to 10.2: reject any `prose` containing `<` immediately followed by
`brief_directive`, case-insensitive, or any `</brief_directive>`. Add a step 11 test that a prose
paragraph carrying a synthetic block falls back to the mech brief, and a step 11 mutant that removes
the check. State in 11.1 that `parse_brief_directive` reads `content` and takes the first block.

### Blocker 8. Criterion 5 and step 11 test 1 name an instrument nobody builds

- Criterion 5, ":137-139" - *"every `MechDirective` field other than `digest_text` is identical to the
  same field **at `df7beb31`** for the same inputs"*.
- Criterion 5's named instrument, ":143-144" - *"The instrument is step 9's test 4, which compares all
  fifteen non-digest fields."*
- Step 9 test 4, ":1165-1167" - *"Build a directive with the facts and without, assert all fifteen
  fields other than `digest_text` are equal."*
- Step 11 test 1, ":1353-1354" - *"with the flag off, every `MechDirective` field is identical to
  `df7beb31` for the same inputs"*.

Step 9's test 4 is a **within-tree** comparison of two configurations. It cannot see a field that both
arms move together, which is exactly what step 8's binding into `build_synth_inputs` and step 11's
branch could do. Nothing in the plan captures a golden at `df7beb31`: no fixture, no step, no file. The
commit exists (`df7beb316ffdba20654b3ec7a6c95df94ba7b638`, 2026-09-08) and nothing reads it.

So the criterion that closes the task and the test the plan calls *"the regression guard for the whole
task"* are both unrunnable as written, and their substitute is blind to the failure mode they exist to
catch. This is B8 half-fixed: the impossible byte-identity claim was correctly removed, and the
replacement inherited the same missing instrument.

**Fix.** Add a step - it can be step 0 - that captures a `MechDirective` from `df7beb31` for a pinned
`SynthInputs` fixture and commits it as a golden JSON under `tests/fixtures/`. Then criterion 5 and step
11 test 1 read that file, and step 9 test 4 keeps its within-tree role as the cheaper guard.

### Blocker 9. 6.3's baseline read names no data source, and criterion 7 cannot pass at close

6.3 (":877-897") is the whole specification of the headline's input:

> One repository function. It takes the symbol, the reference time, the front's DTE, and a lookback
> bound; it returns the eligible session volumes.

Five rules follow. **The table is never named, the columns are never named, and how a past session's
front DTE is recovered is never said.** Both candidates fail:

- **`options_snapshots.expiration_ledger`** is created by 0046 **in this task**. Every historical row is
  NULL, and step 4's anti-goals say *"Do not backfill"*. So on the day this ships, every session's front
  DTE is unknown, the eligible count is 0, and `volume_ratio` is `None` everywhere - including on the
  0DTE fronts criterion 7 requires it to be populated for.
- **`booksmart_data.options_strike_data`** carries expiration, volume, open_interest and snapshot_id and
  **no root** (P16, and I re-read `OptionsStrikeDataModel` at `core/booksmart_data_models.py:450-481` to
  confirm). The ledger's block key is `(expiration_date, root)` (3.1), so a past session's front *block*
  cannot be reconstructed from it - only a front *expiration*, which is a different quantity whenever
  two roots share a date, the case 6.2's tie rule exists for. P30 additionally warns that a wide join
  over this table timed out at 120 s.

Criterion 7 (":150-153") is a close gate: *"On a session whose front expiration is 0DTE, `volume_ratio`
is non-null with `baseline_sessions >= 12`"*. Under the first candidate it is false at close by
construction; under the second it is unspecified.

**Fix.** Name the table and the columns; state how the historical front DTE is derived (almost certainly
`min(expiration)` per snapshot off `options_strike_data`, keyed by expiration alone, with the root
mismatch against 3.1 acknowledged); and either say criterion 7 is checked over data written after this
ships, with a date, or add a bounded backfill as its own step.

### Blocker 10. 6.1 contains no query, and two load-bearing things cite it as one

6.1 (":812-844") is a heading, one prose sentence, a five-row table and a paragraph. There is no SQL,
no script, no command.

- P39's evidence cell (":239") reads *"the baseline query in 6.1, over stored GC snapshots"*.
- Criterion 7 (":153-154") reads *"Checkable over stored history with 6.1's query."*

Neither exists. P39 is labelled **measured** and it is the premise the entire new design rests on: 3.5
(":289-293") says *"'DTE-matched' was added in revision 4 and it is a measurement, not a refinement"*,
and R10 lists P39 as the mitigation for the risk that an implementer loosens the match. AGENTS.md
requires the evidence column to carry *"the command or `file:line` that established it"* and says
*"evidence is never a citation to another document"*; here it is a citation to a section of this
document that contains no command, which is the same defect one level in.

Consequences: nobody can reproduce the measurement that justifies DTE matching; nobody can run
criterion 7; and the implementer of 6.3, who needs exactly this query as their starting point, cannot
copy it.

**Fix.** Paste the query into 6.1, with the psql invocation used, and make P39's evidence cell point at
the block rather than at the section.

---

## MAJORS

**M-a. `BriefResult` does not exist.** 11.1 (":1337-1338") - *"Carry the directive on the result as
`BriefResult.directive: MechDirective | None`, and change `:2743-2747` to read `brief_producer` off the
presence of that artefact"*. Measured: `Grep "^class .*Result" src/` returns `BriefGenerationResult` at
`ai/orchestrator.py:304` and no `BriefResult` anywhere in `src/`. The override block returns
`BriefGenerationResult` (`:2196`). The identifier the whole of M1's fix hangs on is wrong, in the step
whose stated purpose is to stop three different briefs from satisfying the same tests. **Fix:** name the
real type.

**M-b. The migration verify lines cannot run on this host, and the only reachable database is
production.** Criterion 4, step 4's verify (":706-709") and step 12's verify (":1427-1429") all run
`alembic upgrade head` / `alembic downgrade`. Measured this session:

```
docker ps                                                  -> booksmart-timescaledb-1 | 5432/tcp   (no host binding)
docker inspect booksmart-timescaledb-1 '{{json .HostConfig.PortBindings}}'  -> {}
Test-NetConnection 127.0.0.1 -Port 5432 -InformationLevel Quiet             -> False
alembic.ini:3   sqlalchemy.url = postgresql+asyncpg://booksmart:...@localhost:5432/booksmart
alembic/env.py:48-50   db_url = os.getenv("DATABASE_URL", ""); if db_url: config.set_main_option(...)
```

So a bare `alembic upgrade head` on the host resolves to `localhost:5432`, which nothing is listening
on - the same shape as the documented NATS trap, and for the same reason (`deploy/docker-compose.caddy.yml`
resets the port on both infrastructure services). The route that does work goes through the compose
network, where the database is **production**, holding the live Timescale volume. There,
`alembic downgrade 0045` drops both new columns, and while downgraded the deployed image's
`OptionsSnapshotModel` references a column that no longer exists, so every options snapshot insert
fails for the duration of the round-trip.

The plan says nothing about which database any of this runs against. 5.3's deploy note (":1493-1499")
covers the six live-from-the-tree paths correctly and stops at *"they ship on an image rebuild and a
migration run, not on a file save"*. **Fix:** state that the round-trip runs against a scratch database,
give the command that creates one, and state separately how 0046 and 0047 reach production (per
AGENTS.md, `scripts/deploy.ps1` migrates from the freshly built image, so the ordering is already the
script's own and must not be taken apart).

**M-c. Step 7's Files omit `engine.py`, but its own rule requires an engine edit.** Step 7's rule
(":971-972") is *"It is the engine's own `oi_coverage` value, **passed into the ledger function** by the
step 5 call site."* Step 7's Files (":961-963") are `expiration_ledger.py` and its test. Step 5's change
(":750-751") says only *"Call step 3's function once, after pass 1 and before the result dict is built"*
and never mentions passing `oi_coverage`. So B6's fix requires a signature change and a call-site edit
that no step's Files list carries.

**M-d. Step 6 test 7 is declared small and touches a database.** ":901-902" - *"All are small: build the
session rows as fixtures and pass them to the pure derivation. **Only test 7 touches the repository.**"*
AGENTS.md's taxonomy, enforced by a collection hook in `tests/conftest.py` with a 30 s budget, defines
small as *"no socket, no subprocess, no sleep, no database, no wall clock"*. The plan's own step 4 says
*"Mark both `@pytest.mark.medium` if they need a database"*. Two sizes, one sentence.

**M-e. Step 8's mutation 3 cannot be run at step 8.** ":1096-1098" - *"Drop `weekday` from the field
list; **step 9's tests fail**, which is the forward dependency made visible."* Step 9 does not exist
when step 8's mutation set runs, and the plan's structure ("Standing gates, run at the end of every
step") puts the mutation at the end of step 8. The mutant is unrunnable, so it is a mutant nobody
applies.

**M-f. `AM SETTLED` must be coded in step 9 and no step produces its inputs.** ":1110-1112" - *"A fourth,
`AM SETTLED`, is written but shipped disabled... Ship the code path behind `AI_AM_SETTLED_LINE_ENABLED`."*
`design-fable.md:132` gives its trigger as *"third Friday, after 09:30 ET, an AM root present for today's
date"* and its content as *"AM block P percent of chain OI settled at the open"*. Step 8's CalendarFacts
list has no third-Friday flag; the ledger has no AM/PM root split; and the OI share the line needs is
restricted by 6.2 to `largest`, which is DTE >= 1 by construction. 2.1 defers the rule's **wording**, not
its inputs - the plan says *"the ledger is built now and the rule is written from the capture"* is the
design's position, but no step builds the AM/PM split. The implementer writes a disabled code path over
fields that do not exist, or invents them.

**M-g. Step 9 has no Anchor, against the plan's own reading instructions.** ":412-414" - *"Each step gives
you the anchor as an identifier plus the exact text to find, not a line number."* Step 9 edits
`ai/mech_directive.py`, a 1,100-line module, and its Files list says only *"(digest rendering)"* and *"the
nearest existing digest test"*. The insertion point is `_build_digest` (`:977`), specifically the `action`
variable at `:1060-1074` - the `## ACTION WINDOW` section beside the CAUTION line, which is what
`design-fable.md:125` prescribes and the plan omits.

**M-h. The premises table's own label vocabulary has no label for an inference, and six rows use one
anyway.** ":182-184" defines *"**mechanism** means the code was read and says so"*. Six rows are labelled
`mechanism (inference from ...)`: P18a, P29, P34a, P35a, P36a, P39a. P18a is an inference from two SQL
counts; P29 from an 81-year evaluation of a calendar rule; P39a from a session-volume measurement. No
code was read for any of them. The `(inference from X, and a SEPARATE claim from it)` parenthetical is a
good-faith attempt at the one-row-one-claim rule and it makes the mislabel visible rather than hiding it,
but the label is still wrong by the plan's own definition, and P18a and P39a are load-bearing. **Fix:**
add a fourth label, `inference`, and re-label the six.

**M-i. P30 is labelled `measured` while the step that uses it says it is not a measurement.** P30 (":227")
carries the label `measured`. 6.3 (":893-895") says *"P30 is UNVERIFIED and stays that way... treat it as
a warning rather than a measurement"*, and the STATUS block agrees (":30"). The row also carries a claim
plus two instructions (*"bound it, or read `oi_coverage` off the snapshot"*), which the one-row-one-claim
rule forbids.

**M-j. P29a violates three premise rules at once.** ":226" - claim column: *"Listing size is NOT a
validated discriminator **and this plan must not use it as one**"* (a claim plus an instruction). Label:
`measured (refuted)`, which is not one of the three labels the section defines. Evidence column: prose
reasoning plus *"Same conclusion as ledger 8.54"*, a citation to another document, which AGENTS.md
explicitly rules out. And the measurement that actually refutes the discriminator - 80 distinct strikes
for the near-week dailies, 80 for the monthlies, 16 for the far weeks - appears only in step 9's
normative text (":1143-1146") with no premise row of its own.

**M-k. 6.1's three population figures do not reconcile, and the eligibility threshold rests on the
smallest one.** The DTE table (":818-824") sums to 52 sessions (40 + 7 + 1 + 3 + 1) with 42 eligible, so
10 ineligible. The paragraph immediately below (":838-844") reasons over *"the four degenerate sessions in
the **22-session sample**"*. 6.3 (":886") says GC *"holds 68 session days"*. Four degenerate against ten
ineligible, and 22 against 52 against 68, with no statement of how the samples relate. The 20-strike-row
eligibility threshold - which gates the headline on every session - is calibrated on the 22-session
figure, and neither the sample nor the threshold has a premise row.

**M-l. A test was silently dropped by the step 10/11 rewrite.** Revision 3's step 10 test 7 was
`test_vague_lean_is_accepted_and_the_docstring_says_so` - *"'positioning is building' passes. Assert the
documented limit rather than pretending to catch it."* Revision 4's test 7 is
`test_neutral_lean_against_a_directional_bias_is_accepted`, a different assertion about a different case.
Revision 4 explicitly announces its replacement of test 3 (*"the structural replacement for revision 3's
'value bound to the wrong subject'"*) and says nothing about test 7. So 3.11's documented limit - *"it
cannot catch vagueness like 'positioning is building'"*, which is an **operator ruling** - and 10.2's
instruction to *"State the uneven enforceability in the module docstring"* both lose their asserted arm.
The dispatch's warning that the swap dropped one test was right, and this is a second.

**M-m. Category 1 is not mechanically enforceable as specified, and 3.11 claims it is.** 3.11's table says
category 1 is *"yes, mechanically"* enforceable and 10.1 says *"the model cannot type a number because the
schema gives it nowhere to put one"*. The schema constrains **characters**, not numbers. Four gaps the
plan does not admit:

1. **Numerals as words.** "twenty minutes", "triple the norm", "half its average" contain no digit and are
   accepted. This is the *identical* failure that 0.2 rejected the numeric allowlist for (*"passes 'Delay
   is 20 minutes'"*), reproduced by the mechanism chosen to replace it.
2. **Non-ASCII digits.** Check 1 is defined as *"`prose` contains any character in `0123456789`"*.
   Fullwidth `２０`, Arabic-Indic `٢٠` and Roman `XX` all pass.
3. **Placeholder forms the check does not match.** Check 2 rejects *"any `[[name]]` in `prose` whose
   `name` is absent from `bound`"*. `[front_dte]`, `{front_dte}`, `{{front_dte}}` and `[[ front_dte ]]`
   are not `[[name]]`, so they are neither rejected nor substituted, and they ship literally into the
   brief. The plan never says the validator and the substituter share one pattern.
4. **`bound`'s contents are unspecified.** Nothing says a suppressed or `None` fact is excluded from
   `bound`, so `[[front_volume_ratio]]` on a non-0DTE front - the *normal* case per 3.5 - substitutes
   whatever the caller put there. "traded volume None times its norm" is reachable.

**Fix:** either narrow 3.11's claim to *"the model cannot type a digit"*, which is what the mechanism
actually delivers, or add the checks. The honest version is the more valuable one, because 3.11 is where
the operator's own ruling on uneven enforceability lives.

**M-n. M6 is unapplied.** 3.1 (":268-270") still says *"the root comes off the quote symbol"* with no
per-provider rule. `_root_of` parses Rithmic symbols; ES and NQ run on CBOE (`_SPX`/`_NDX`), and the plan
says nothing about their root. And `OptionQuote.expiration` is a `datetime` (`options/types.py:32`)
carrying a settlement walltime, while the key is `(expiration_date, root)` - the `.date()` rule (UTC
date or ET date) is unstated. 6.2's tie rule then compounds it by ranking *"by expiration **datetime**
ascending"* (":873") against a key that is a date.

**M-o. 1.2's own header claim is false.** ":127" - *"**Each line names the command that decides it**,
because a criterion nobody can run is a wish."* Criteria 1, 2, 3 and 4 do. Criteria 5, 6, 8, 9 and 10 name
no command. Criterion 7 names a query that does not exist (blocker 10). Criterion 10 (*"No step deleted
logic it did not add"*) is not binary and has no instrument at all. Six of ten fail the section's own
test, which is checkable in one pass and is the kind of claim a close is run against.

---

## MINORS

- **m-a** ":408" - *"Eleven steps."* There are twelve.
- **m-b** ":1351" - step 11's *"Six tests"* is followed by seven numbered tests.
- **m-c** ":629" - step 3 says *"the display in step 8 renders them differently"*. The display is step 9.
  Stale because step 3 was never touched by the renumber.
- **m-d** Mixed revision numbering inside warning boxes: ":791" describes revision 3's failure using
  revision 4's number (*"asked step 9 to render an EXPIRY line"*), while ":1027" describes the same class
  of failure in revision 3's numbering (*"revision 3 asked step 7 to read 'the cash-session close'"*).
- **m-e** P36 (":235") says `_build_snapshot_data` projects *"17 NAMED keys"*. Measured: the dict literal
  at `engine.py:321-340` has **18** (symbol, provider, fetched_at, total_gex, total_gex_weighted,
  total_gex_oi, gross_gex, gex_basis, oi_coverage, spot_source, zero_gamma, call_wall_strike,
  call_wall_gex, put_wall_strike, put_wall_gex, pc_ratio, top_5_gex, bucket_metrics). The conclusion is
  unaffected. The `:311-340` anchor is exact.
- **m-f** (accepted m8, unapplied) ":696" - *"the existing `or None` idiom on `bucket_metrics` two lines
  down"*. Measured: `oi_coverage=` is `options/repository.py:115`, `bucket_metrics=` is `:124`. Nine
  lines. The anchor is what the implementer searches for.
- **m-g** (accepted m1, half-applied) P32 was corrected to two uses (`:337`, `:410`), and step 1 still
  says (":488") *"already uses it this way in three places"*. The premise was fixed and the step that
  cites it was not.
- **m-h** (accepted m6, unapplied) ":572" - *"Use `structlog` with a stable event key"*. The convention
  here is the module logger through `core/logging.py` (88 modules) with six direct `structlog` imports.
- **m-i** (accepted m3, unapplied) P24's evidence cell (":219") still reads *"read against the
  derivation"* with no citation. 11.1 cites `orchestrator.py:2743-2747`, so the fact is in the document
  and not in the row that carries the claim.
- **m-j** (accepted m2, unapplied) P17 (":206") still reads *"0 of 1,312 strikes"*; the accepted
  correction was that these are per-snapshot row counts summed over the window.
- **m-k** (accepted m10, unapplied) 2.1's first bullet still omits that `products/base.py:241`
  `monthly_expiration` has zero callers in `src/`, which bounds how far step 1's correction can travel.
- **m-l** *"or the nearest existing test file"* appears six times (":674", ":724", ":1041", ":1117",
  ":1308", ":1396"). Measured: `tests/options/test_options_repository.py`, `tests/options/test_options_engine.py`
  and `tests/ai/test_mech_inputs.py` **do not exist**; `tests/ai/` does. `tests/core/` does not exist and
  step 2 creates it without saying so.
- **m-m** ":1137" cites `design-fable.md:131` with no directory. Two files carry that name:
  `docs/signal-review/2026-09-06/design-fable.md` and `docs/mech-calendar/2026-09-07/design-fable.md`.
  It is the plan's only citation of the design document.
- **m-n** 6.2 (":852") says `settles_utc` is *"parsed from the quote's `expiration`, which is stored as
  ISO text carrying a walltime"*. At the seam step 6 runs on (the engine's pass-1 records) `q.expiration`
  is already a `datetime` (`options/types.py:32`), so a literal `fromisoformat` raises `TypeError`. The
  ISO text is the stored representation, which is a different seam.
- **m-o** 6.3's repository function has no name and no signature, against the plan's own anchor
  discipline; step 6's call site (`OptionsEngine._run_pipeline_blocking`, ":801") has no premise row.
- **m-p** 1.3's narrowing now forbids the plan's own substitution. ":169" - *"**No regex that EDITS,
  STRIPS or REWRITES generated prose.**"* 10.2 (":1247") - *"Substitution happens **after** acceptance, in
  the caller."* Substituting `[[name]]` rewrites generated prose. The intent is obvious and the anti-goal
  is the text a literal implementer treats as a hard rule; it needs the carve-out written in.
- **m-q** Load-bearing claims with no premise row: `MechDirective`'s sixteen fields (criterion 5 and R1
  both turn on *"fifteen non-digest"*); `AIConfig` at `config.py:296-375` with env prefix `AI_`;
  `_run_pipeline_blocking`; `BriefGenerationResult`; GC history *"begins 2026-06-04 and holds 68 session
  days"* (which is what bounds the 90-day lookback); the 20-strike eligibility threshold; and the 80/80/16
  strike measurement that kills the listing-size discriminator.

---

## What the plan gets right

- **B9's fix is exemplary and should survive any rewrite.** The ⛔ block at ":734-748", the second red
  test asserting on what `_build_snapshot_data` returns, the mutant that cuts at that seam, the
  asymmetry note (*"test 2 must fail and test 1 must still pass... it is the evidence that test 2 is not
  redundant"*), P36, P36a and R9. The paragraph explaining why the hole was invisible - *"a contained
  seam is a test blindfold"* - is the best writing in the document.
- **B6's fix, and the length of it is justified.** *"They share a value and not a meaning. Two constants
  is the correct answer, and the near-miss is why this paragraph is long."* Exactly right.
- **M2 / 3.17.** Shipping the validator first is correct, and step 11 test 4
  (`test_rejected_prose_falls_back_to_mech_output`) only becomes writable because of it, which the plan
  says out loud.
- **M8's fix is better than the finding.** P17a, P17b and P17c are new measurements, and P17c - *"nothing
  false reached the trader during the window: the six GC briefs in it carry no options content at all"* -
  is the control the first review did not have and the strongest evidence for step 7 existing at all.
- **3.5's ⛔** that the headline is *usually unavailable* and that loosening the DTE match reverts a
  measurement, backed by R10 and 6.4's anti-goals. That is the right instinct about the right risk.
- **3.11's category table and its correction paragraph**, and step 10's four accepting arms named as a
  group against the accept-everything mutant nobody had listed.
- The two-half shell preflight, `--no-cache` on every gate line, red-then-green with the red commit
  alone, the nullable-JSONB constraint carried from `inputs_json`, the *"re-run step 3's mutants after
  this step"* guard-revives-a-mutant instruction, and 5.3's six live-from-the-tree paths.
- **4.1 item 4** catching that ledger 8.54 is already written, which is how a second copy of a ledger
  entry gets created.

---

## Findings I considered and REFUTED, with the command that refuted them

1. **"Step 9's fact lines land in `directive_block`, contradicting the design's ACTION WINDOW
   placement."** Refuted. `Read src/booksmart/ai/mech_directive.py:1020-1101`: the `## ACTION WINDOW`
   section and its CAUTION line are built at `:1060-1074` inside `_build_digest` (`:977`), whose return
   is `"\n\n".join([primary, alternatives, evidence, levels, action])` at `:1076`.
   `render_directive_block` is a **separate** function at `:1079`. The design's placement and step 9's
   anti-goal agree.
2. **"11.1's single edit at `orchestrator.py:2743-2747` misses other `provider == 'mech'` consumers."**
   Refuted. The only other consumer is `:1379`,
   `mech_produced = self._mech_candidate_enabled and brief_producer == "mech"`, which reads the
   propagated value rather than re-deriving it. One edit site is sufficient.
3. **"The design document is invisible to the implementer because `docs/` is gitignored."** Refuted.
   `git ls-files docs/mech-calendar/2026-09-07/design-fable.md` returns the path, so it is tracked.
4. **"The prose injection in blocker 7 is blocked by the digit check, because `primary_p` needs a
   number."** Refuted. `bias_tracker.py:359` is a bare `float(primary_p_raw)`, and `float("nan")` and
   `float("inf")` both parse with no character in `0123456789`. The injection survives check 1.
5. **"P1 is stale and the head has moved past 0045."** Refuted.
   `Select-String '^down_revision' alembic/versions/*.py` returns nothing pointing at `"0045"`, and
   `0045_signal_attempts_atr_reason.py` has `down_revision = "0044"`. 0045 is the head.
6. **"Criterion 4 is unsatisfiable because `alembic downgrade 0045` cannot round-trip two migrations."**
   Refuted. 0047's `down_revision` is 0046 and 0046's is 0045, so the chain steps down cleanly. The
   defect is *which database* it runs against (M-b), not the chain.
7. **"P32 is still wrong about `:675` and 'three uses'."** Refuted for the premise. Revision 4's P32 no
   longer cites `:675` and now says two uses. The error survives only in step 1's prose (m-g).
8. **"Step 6's `largest` can be the front block, so B4 survives into step 6 too."** Refuted. 6.2 (":861")
   scopes `largest` to *"blocks with DTE >= 1"* by construction and 6.4 test 5 plus mutant 4 pin it. The
   defect is confined to step 3, which is blocker 3.

---

## Open questions, neither confirmed nor refuted

- **What `DATABASE_URL` is in the implementer's shell.** I measured that 5432 is unpublished and that
  `alembic.ini` defaults to `localhost:5432`; I did not establish what the environment sets, and the
  secrets rule forbids reading `.env.prod`. M-b's conclusion (the plan must say which database) holds
  either way.
- **Whether `_get_us_holidays`'s Juneteenth entry versus `CME_HOLIDAY_NAMES`'s omission is a defect in
  one table or a deliberate difference.** `test_equity_expiry_resolution.py:98-99` says Juneteenth is
  deliberately not walked back on the GC path, which suggests the two tables encode different intents.
  Step 2 has to decide it and currently does not know the second table exists.
- **Whether 6.1's "22-session sample" and its 52-session table are two measurements or one mis-stated.**
  Unresolvable from the document because the query is missing (blocker 10).
- **Whether the operator wants `rank` at all.** Dropping it may be the right call; the plan should say it
  was dropped rather than leave it as a design decision with no step, which is what B3 was.
- **P30.** Still not re-run by anyone. Correctly labelled unverified in the STATUS block and incorrectly
  labelled `measured` in the table (M-i).
- **Whether the five tests B1 names are still exactly five.** The first review's measurement was taken at
  `7f4f7466` against the same source; I read the four tests but did not re-run the suite under the
  delegation, because that would require editing `options/feeds/config.py` and this leg is read-only.

---

## What I verified, and how

Every command below ran through **PowerShell**; Bash is dead on this host (see TOOLS).

**Plan provenance and axis A**
- `git show 7f4f7466:tasks/mech-calendar-plan-2026-09-08.md` (991 lines) and
  `git show a88d3f22:...` (1,499 lines), both exported to the scratchpad and read in full.
- `git diff 7f4f7466 a88d3f22 --numstat -- tasks/mech-calendar-plan-2026-09-08.md` -> `687 179`.
- Full diff exported (1,132 lines) and every deleted line read, which is the direct evidence for
  APPLIED versus ANNOTATED.
- Byte-identity of the untouched region: `old[279..602]` vs `new[406..729]`, 14,957 chars each,
  `-ceq` **True**; headings inside it printed to confirm they are steps 1 to 4.
- `git cat-file -t df7beb31` -> `commit`; `git log -1 --format=...` -> 2026-09-08, *"tasks(mech-calendar):
  plan for a weak implementer"*.

**Source anchors opened with `Read`**
`ai/mech_directive.py:308-331` (16 fields), `:977`, `:1020-1101` (`_build_digest`, ACTION WINDOW,
`render_directive_block`); `ai/orchestrator.py:304`, `:2172-2205`, `:2743-2747`, `:1379`;
`signals/bias_tracker.py:267-305`, `:286-288`, `:291-385`; `options/engine.py:70`, `:305-346`
(`_build_snapshot_data`, 18 keys), `:492-497`; `options/repository.py:104-125`;
`options/types.py:15-49` (`OptionQuote.expiration: datetime`); `core/contract_calendar.py:158-232`,
`:547-587`; `core/booksmart_data_models.py:286-337`, `:414-481`; `products/base.py:20-76`;
`products/cme_holidays.py`; `config.py:296-375`; `alembic/env.py:35-64`; `alembic.ini`;
`docs/mech-calendar/2026-09-07/design-fable.md:110-169`;
`tests/options/test_rithmic_feed.py:203-226`, `tests/options/test_equity_expiry_resolution.py:92-111`,
`tests/options/test_expiry_walltime.py:55-70`, `tests/options/test_gc_monthly_candidates.py:65-80`.

**Greps (all scoped to `src/`, `tests/` or a single file, after the leak noted in the header)**
`^class .*Result` over `src/` (no `BriefResult`); `_get_us_holidays` over `src/` (one caller);
`state` over `mech_directive.py`; `_DIRECTIVE_BLOCK_RE|_scalar|parse_brief_directive` over
`bias_tracker.py`; the four B1 test names over `tests/`; `[Ss]tep [0-9]+`, `gamma|rank|provisional`,
`nearest existing|design-fable`, `\bB[1-9]\b|\bM[1-9]\b` over the pinned plan.

**Live system, read-only**
```
docker ps --format "{{.Names}} | {{.Ports}}"        -> booksmart-timescaledb-1 | 5432/tcp
docker inspect booksmart-timescaledb-1 --format '{{json .HostConfig.PortBindings}}'  -> {}
Test-NetConnection 127.0.0.1 -Port 5432 -InformationLevel Quiet                      -> False
Get-ChildItem alembic/versions/004*.py ; Select-String '^down_revision' alembic/versions/*.py
Test-Path on nine plan-named paths (three named test files absent, tests/core absent)
Glob **/design-fable.md   -> two files
git ls-files docs/mech-calendar/2026-09-07/design-fable.md  -> tracked
```

**What I could not check**
- The full suite under step 1's delegation. That needs an edit to `src/booksmart/options/feeds/config.py`
  or a pytest plugin, and this leg is read-only. B1's five-in-four figure is the first review's
  measurement; what I add is that all four unnamed tests exist and pin the value step 1 removes, which is
  independent of the count.
- Any psql query. The database is unreachable from the host (measured above) and every claim I make about
  stored data is either the plan's own or explicitly labelled as unverifiable from here (blockers 9 and
  10 are *about* that unverifiability).
- P30, unchanged.
- The CBOE quote symbol format at runtime; M-n is analytic, traced against `OptionQuote` and 3.1's key.
