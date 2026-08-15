# Council gate 4: `tasks/book-persistence-plan.md` rev 4

**Artifact under review:** `tasks/book-persistence-plan.md` rev 4, 2,827 lines, **uncommitted** in the
working tree (last commit on the file is `781b39d`, 2026-08-15 00:15:56; file mtime 2026-08-15
07:47:59).
**Date:** 2026-08-15. **Repository HEAD at review time:** `6d27444`.
**Deployed image:** `7111821`, built 2026-08-14T22:21:35Z, carries `12c2939` and not `47e22aa`.

**Scope of this gate**, per the operator ruling at `tasks/operator-rulings.md:100` and the dispatch:
the sections rev 4 changed, plus the composition axis. Four named subjects: (1) the split release
itself and the three rev 4 amendments inside released scope; (2) the disputed blocker 2 direction and
whether A-D28's lifecycle ruling closes it; (3) the composition axis, including the rebuilt 97-row
audit table and its self-corrected tally; (4) the three open operator items O1, O2, O3 against
AGENTS.md's three-bin test.

**Council composition.**

| Leg | Model | Effort | Status |
|---|---|---|---|
| A | Opus 5 (1M context), blind | max | complete, written to this file before leg B was dispatched |
| B | `gpt-5.6-sol` via the Codex companion | `high` | complete; the leg B **of record** is **section 2A**, the agent's own saved artifact. Section 2 is a separate earlier Codex run, recovered and then superseded |

**Checkpoint discipline, and what it cost.** Section 1 was written to disk in full before the Codex
dispatch, which is why it survived. The council agent was then killed by a session limit while
verifying leg B's findings, before it had appended them. The practical consequence is in 3.1: leg
A's findings arrived verified, leg B's did not, so every leg B finding was verified afterwards by
the main session, by running the check rather than reading the claim.

⚠️ **And the recovery went to the wrong run first.** The agent ran Codex twice, at 08:11 and 08:40,
and saved the second to `.codex-leg-b.txt`. Section 2 is the first run, recovered from the rollout
store on a 92-second-gap argument that was never checked against the file the agent actually wrote.
**Section 2A is the leg B of record**, section 3 consolidated section 2 and stands as far as it
goes, and **section 4 is the delta**: one new blocker, one new major and four new minors, all of
them live against rev 5. Read 2 and 2A as two independent Codex passes, because that is what they
are. Full account in 4.6.

> ### VERDICT
>
> **RELEASED scope: NEEDS-FIXES.** Two blockers, both mechanical.
> **CONTESTED scope: REJECT.** Three blockers, and **four** once section 4 lands.
>
> **All three passes reached these two verdicts independently, without seeing each other:** leg A,
> and both Codex runs. Neither consolidation changed either verdict. The design is not what fails
> this gate; rev 4's answer to gate 3's blocker 2 is confirmed correct by every pass. What fails is
> the apparatus around it.
>
> **Two fix lists, and the second one is not optional.** 3.7 is the nine-item list rev 5 applied in
> full. **4.1 is the delta the leg B of record adds**, and it is live against rev 5: blocker **B6**
> (the sampler task is a producer and A4's shutdown does not own it), major **M6** (O3 is decided as
> A-D30 and two sections still print the old answer), and minors m1 to m4. Rev 6 applies it.

**Prior gates.** Rev 1 rejected by gate 1 (36 findings, 10 blockers). Rev 2 rejected by gate 2 (34
findings: 7 blockers, 16 majors, 10 minors). Rev 3 rejected by gate 3 (5 blockers, 11 majors, 10
minors, from 39 raw). Read for continuity, not repeated here:
`docs/book-persistence-plan-council-2-review.md`, `docs/book-persistence-plan-council-3-review.md`.

---

## 1. Leg A: Opus blind review

Written before any Codex output existed. Every line citation below was opened with `Read` or matched
with `Grep` at HEAD `6d27444`; every count was re-derived with a script rather than repeated.

### 1.1 What passed, stated first, because most of rev 4 holds

This is the least of the four revisions to reject, and three of the four gate subjects came back
clean under mechanical checks. Saying so is not politeness; it is what makes the surviving findings
worth acting on.

**The rebuilt 97-row clause audit table verifies completely, and the operator's stated smell does not
reproduce.** I counted it with a script that honours GFM's `\|` escaping, over lines 526 to 736:

- **97 audit rows**, all five columns, plus a separate three-column nested table at `:719-729`
  listing the nine rev 1 regressions, which is not part of the audit and is not counted in it.
- **97 line citations, all 97 distinct**, no duplicates, maximum cited line 353 against a
  `docs/rev1-part-a-reference.md` that is exactly 356 lines. Gate 3 blocker 1's requirements 1 and 3
  are met.
- **The corrected tally is right.** By rev 4's own stated rule, the first word of the verdict cell:
  **Keep 77, Supersede 18 + Superseded 1 = 19, Drop 1, sum 97 of 97 rows, with zero rows whose
  verdict begins with anything else.** The self-correction at `:501-505` is sound and the discarded
  intermediate figure was correctly discarded. **I filed a draft finding that this table had 107 rows
  and a 96-row tally and then refuted it against the file**; the 107 came from lumping in the nested
  regressions table and the 96 came from splitting on escaped pipes. Both are withdrawn.
- The four `**Keep, restored**` rows are real and sit at plan lines 566, 568, 625, 661.

**Gate 3 blocker 3 is answered correctly, and this is the most load-bearing of the three released
amendments.** `docs/heatmap-poc-plan.md:930-945` carries D22's loop verbatim and it has exactly the
three branches A-D23 now states: `delay > 0` sleeps then samples; `delay < -period` re-anchors
`k = math.floor((now - t0) / period)` and `continue`s, emitting nothing; the fall-through case
`-period <= delay <= 0` samples immediately. I worked both A2 tests through the loop by hand. A
one-period jump gives `delay == 0` and takes the fall-through branch, one column. A ten-period stall
gives `delay ~ -9 * period`, takes the resync branch, emits nothing that iteration, and the following
iteration lands one period ahead. The prescribed mutation ("backfill the skipped buckets") kills the
multi-period test and leaves the one-period test green, which is exactly the discrimination rev 4
claims. Rev 3's inversion is genuinely repaired.

**Gate 3 major 8's module rename is correct on the merits.** `docs/heatmap-poc-plan.md:455-456` reads
"New package `src/booksmart/heatmap/` with `column.py` (pure encoder, no I/O), `sampler.py`
(`ColumnSampler`) and `divergence.py` (D21)". A-D29's `column.py` ruling matches D3. (Its *citation*
is wrong; see 1.4 A-5.)

**Gate 3 blocker 2's mechanism is confirmed independently and rev 4's dispute is upheld.** At HEAD,
`flush_once()` is awaited at `src/booksmart/recorder/batch_writer.py:257`, `:259` and `:262`, all
three inside `run()` (`:241-262`), and `rg` over `src/` finds no other caller. `stop()` (`:236-239`)
only sets `_stopping` and the event. `add()` (`:199-213`) sets `_flush_event` only
`if ... is not None`. So with no `run()` task there is no flush at any point in the process lifetime,
and rev 4 is right that the consequence is zero rows from the first second rather than "every row
past 50,000". Gate 3's characterisation was the milder one and rev 4's correction is the accurate
one.

**Other claims checked and found correct:** `_HYPERTABLE_SIZE_TABLES` at
`monitoring/service.py:271-280` holding exactly eight tables; `monitoring/service.py:302` and `:312`
for the `batch_writer` parameter and its assignment; `config.py:529` (`recorder_queue_max_rows =
50_000`), `:533` (`seed_timeout_seconds = 120`); `recorder/coverage.py:64`
(`batch_writer.on_loss = self.on_loss`); `batch_writer.py:76` (`_TABLES`); `order_book.py:49`,
`:154`, `:185`, `:193`; **`main.py:1086-1106` returns exactly the twelve retention rows rev 4 names,
in the order it names them**, so A3 step 3's corrected count is right and gate 3 finding 13 is
properly closed; `docs/rev1-part-a-reference.md` is 356 lines; `.gitignore:135` already un-ignores
`docs/*-review.md`.

### 1.2 The one thing that turns this gate

Rev 4's own headline lesson, stated at `:462-471` and recorded in `tasks/lessons.md`, is that **an
audit whose evidence column is empty is indistinguishable from an audit that was performed**. Rev 4
fixed that for the clause table, completely and well.

It then reproduced the same failure one layer out, in the form the lesson does not name: **an
evidence column that is populated with citations which do not resolve.** That is strictly worse than
an empty one, because an empty column stops a reader and a wrong number does not.

The measurement, taken over every code citation I could mechanically check:

| File | Plan's anchors | State at HEAD `6d27444` |
|---|---|---|
| `config.py` | `:529`, `:533`, `:551` | correct |
| `main.py` up to ~`:1110` | `:1086-1106` | correct |
| `recorder/coverage.py` | `:64` | correct |
| `monitoring/service.py` header + ctor | `:271-280`, `:302`, `:312`, `:318-327` | correct |
| `order_book.py` | `:49`, `:154-165`, `:185-191`, `:193-206` | correct |
| **`main.py` from ~`:2195` onward** | 12 distinct anchors | **uniformly +9 stale** |
| **`nats_feed.py`** | `:324`, `:763`, `:773`, `:773-812` | **wrong by 29 to 36, and never right** |
| **`recorder/batch_writer.py`** | `:192`, `:250`, `:252`, `:255`, `:229-232`, `:176-177`, `:437-438` | **+7 stale**; `:120-131` wrong outright |
| **`monitoring/service.py` gauge loop** | `:674-676`, `:675`, `:728-740` | **+7 to +8 stale** |
| **`tests/test_monitoring.py`** | `:1204-1208`, `:1208` (claimed "re-verified at HEAD", twice) | **assertion is at `:1242`** |

Two different root causes, and they need different remedies.

**Cause 1, drift under a shared tree.** `26058d8` (2026-08-15) shifted `main.py` by +9 below line
~1110. `3ae0ed1` (07:36:20), `a2e0175` (07:36:35) and `3152d00` (07:39:13) shifted
`recorder/batch_writer.py` by +7, `tests/test_monitoring.py` by +34 and `monitoring/service.py`'s
gauge loop by +7. The plan file's own mtime is **07:47:59**, after all four. This is
`two-sessions-one-working-tree` in its exact documented shape, and rev 4's twice-repeated "Re-verified
at HEAD" (`:92-93`, `:359`) was not true of the HEAD that existed when the file was last written.

**Cause 2, and it is not drift.** `nats_feed.py:324` and `:773` are wrong at HEAD, wrong at rev 3's
commit `c0f631f` (I checked `git show c0f631f:src/booksmart/feeds/nats_feed.py`; `subscribe` was at
`:353` and `_handle_bridge_restart` at `:809` then too, identical to now), and therefore wrong through
three council gates without any leg catching them. Same for `batch_writer.py:120-131`, which gate 3
gave as `:192-206` and which rev 4 changed to a number that matches nothing (it is the
`_INSTRUMENT_COLUMNS` dict).

**The remedy is one line the plan does not carry: an as-of commit SHA for its citations.** A0 step 1
already insists on re-taking the pytest baseline rather than inheriting one, for exactly this reason,
and the citations get no equivalent rule.

### 1.3 Leg A findings against the RELEASED scope

Numbering is `A-n`; final numbering is in section 3.

---

**A-1 [BLOCKER] `tasks/book-persistence-plan.md:1316-1317` - the Part C release banner sets a lower
implementation effort than three other places in the same document, and it is new rev 4 text inside
released scope.**

The banner reads: "Effort: `high`, except C3, which is `xhigh` because it edits the live emission
path."

Three other statements say the opposite:

- `:1382-1383`, the C. Steps preamble: "**All C phases touch the live market-data path: implement at
  `xhigh` and review with `opus-reviewer`, not `opus-phase-reviewer`.**"
- `:1539-1541`, C. Risks: "**`xhigh` required for every C phase**, with `opus-reviewer`. C1 and C3
  both change the live market-data subscription path; a defect there takes a product dark, which is
  the 5h11m failure mode already in this repo's history."
- The schedule at `:2793`, `:2796`, `:2797`: C1 `xhigh`, C2 `xhigh`, C3 steps 10 to 13 `xhigh`.

C1 adds a `case "reseed":` to `DispatchCommand` and a new method on `SubscriptionManager`, then
rebuilds and recreates the bridge container that all three products depend on. C2 publishes commands
against the production Rithmic session. Calling either of those `high` is not a clerical slip; it is
the one routing decision on this plan where getting it wrong has a measured 5h11m cost in this
repository's own history.

The document does contain a tiebreak (`:170`, "at the effort the schedule names"), so a reader who
consults the schedule recovers. But rev 4's stated design is that the banner is self-sufficient:
`:36-37`, "Every affected section repeats its own state at its head, so a reader who opens this file
at A5 does not have to scroll up to learn it." The banner is precisely the artifact built so that
nobody scrolls up, and it is the one that is wrong.

**Fix:** the banner reads "Effort: `xhigh` for C1, C2 and C3, with `opus-reviewer`; `high` for C0's
baseline run and C3 step 14's transcription", which is what the schedule already says.

---

**A-2 [MAJOR] `:1357` (C-D8) and `:1486` (C3 step 9) - `nats_feed.py:324` and `:773` name the two
Python `mark_unseeded()` trigger sites and neither anchor has ever resolved.**

At HEAD and at `c0f631f`:

- `nats_feed.py:324` is `logger.warning("NATS unsubscribe during disconnect failed: %s", e)`, inside
  the exception handler of `async def disconnect()`. `async def subscribe(self, instruments)` is at
  **`:353`**.
- `nats_feed.py:773` is `def is_warming_up(self)`. `async def _handle_bridge_restart(self)` is at
  **`:809`**.
- `:763`, cited at `:1433` for the dark-desk observation, and `:773-812`, cited there for automatic
  recovery, are displaced by the same amount.

The method *names* are given alongside the numbers, so a careful implementer lands correctly. That is
why this is major and not a blocker. What makes it major rather than minor is where it sits: Part C's
released, `xhigh`, live-market-data phase, in the two sentences that tell an implementer which two
call sites to edit, in a document whose central claim this revision is that its evidence column now
resolves.

**Fix:** `nats_feed.py:353` and `nats_feed.py:809`, and re-derive `:763` / `:773-812` in the same
pass.

---

**A-3 [MAJOR] Every `main.py` anchor in the plan below line ~1110 is nine lines stale, including six
inside released Part C.**

Measured at HEAD against the plan's numbers:

| Plan says | Actually at | Where the plan uses it |
|---|---|---|
| `_on_instrument_change` `:2195` | `:2204` | C-D8 trigger 6, C3 step 9 (RELEASED) |
| `connect_market_feeds` `:5509` | `:5518` | C3 step 11 (RELEASED) |
| `process_feed` `:5883` | `:5892` | C3 step 11, "set the drain-live event as its first statement" (RELEASED) |
| the drain at `:6090` | `:6099` | C-D9's whole argument (RELEASED) |
| call sites `:5702`, `:5617` | `:5711`, `:5626` | C-D9, C3 step 11 (RELEASED) |
| `:5774-5776`, `:6217-6225`, `:3064-3071` | `:5783`, `:6227`, `:3073` | A-D28 (contested) |
| `:4305-4311`, `:4239`, `:6218` | `:4316`, `:4248`, `:6227` | A-D13, A-D18 (contested) |

`main.py:5883` is now the comment `# ── 15. Main processing loop ──`, nine lines above the function
the instruction is about.

**One of these has become actively confusing rather than merely stale.** C-D9 (`:1358`) argues "the
5 s wait started at `main.py:5518` cannot observe a seeded book because nothing drains the queue
until `:6090`". At HEAD, `main.py:5518` **is** `async def connect_market_feeds()`, which the very next
sentence of C3 step 11 cites as `:5509`. So the same number means two different things inside one
released decision, and both are wrong.

**Fix:** re-derive every `main.py` anchor at a named commit and record that commit at the top of the
plan.

---

**A-4 [MAJOR, released half; see A-9 for the blocker half] `:1951-1958` (A0 step 2, RELEASED) states
the migration harness's root cause incompletely, and the handoff it produces is what O2 is built on.**

A0 step 2 tells the implementer to hand the operator "the root cause and the exact repair, which is
two hard-coded revisions, `'0022'` at `:217-219` and `0021` as the `downgrade -1` target at
`:238-240`, both needing to track the current head."

That is not the root cause. See A-9: the revision literals are one of two independent reasons the
harness cannot pass at head `0034`, and repairing only them leaves it red. A0 step 2 is released and
will run first, so this incomplete diagnosis is what actually reaches the operator.

**Fix:** A0 step 2 hands over both halves, or hands over the observation only and points at O2 for
the diagnosis.

---

**A-5 [MINOR] `:1703` (A-D1) and `:1731` (A-D29) cite `docs/heatmap-poc-plan.md:126-132` for the
module names, and that passage names no modules.**

`:126-132` says this plan builds `src/booksmart/heatmap/` "at the paths and with the semantics
D3/D4/D6/D7/D8/D9 specify". The paths themselves are at **`:455-456`**, which is D3 and which does
name `column.py`, `sampler.py` and `divergence.py`. The ruling is right; its citation points one level
too high, in a released amendment whose entire content is "the name is D3's".

**Fix:** cite `docs/heatmap-poc-plan.md:455-456`.

---

**A-6 [MINOR] `:2036` (A2 step 1) and `:1725` (A-D23) say the POC "already has the test" at
`docs/heatmap-poc-plan.md:1511` and that A2 copies it. There is no test at `:1511` to copy.**

`:1509-1511` reads: "**Arms 5 and 6, added in rev 3 (G11).** Step 2.4's mutation clause named two
tests that no step in rev 2 created, so both mutations pointed at nothing:
`test_sample_is_not_called_with_zero_subscribers` (D23's gate), and
`test_a_one_second_clock_jump_emits_one_column` on a fake clock (D22's resync)."

So `:1511` is a mutation-arm entry inside a paragraph whose own subject is that the named tests do not
exist. Rev 4 specifies the test fully in its own words, so nothing substantive turns on this; the
citation just claims more than the source carries, in the same released amendment as A-1's blocker.

---

**A-7 [MAJOR] `:2101-2104` (A2 step 2, RELEASED) pins the sampler's `emit` contract to "its row
fields", and the row's column set is defined only in A3 step 1, which is CONTESTED.**

A2 is released on the argument that it is pure: "The sampler does not import `BatchWriter` and does
not know the table exists" (`:2107`). That is true of the *coupling* and false of the *contract*.
`run(emit)` calls emit "with the packed frame and **its row fields**", and the row fields are
`instrument`, `ts`, `tier`, `band_ticks`, `dropped`, `level_count`, `frame`, whose authoritative
definition is `HeatmapColumnModel` in A3 step 1 (`:2132-2137`) with A-D9 and A-D12 supplying the
semantics. A3 is contested and gate 4 may move it.

This is the one place where the split is not clean, and it is the exact question this gate was asked
to judge. It is not fatal: A-D9 and A-D12 are shared decisions and no gate 3 finding attacks the
column list. But an implementer told "A2 is released, A3 is not" has no way to know that A2's emit
signature is the contested phase's schema in another form.

**Fix, and it is cheap:** state the emit tuple explicitly in A2 step 2, and add one sentence saying
that the field *set* is frozen by A-D9 and A-D12 and is not among the things gate 4 may move. If gate
4 cannot promise that, A2's release should be narrowed to step 1 plus the pure encoder half.

---

**A-8 [MAJOR] `:2001-2004` (A1 step 2, RELEASED) rewrites the red test in the green commit, which
destroys the git evidence that this test was ever red, and leaves the fixture's provenance
ambiguous.**

A1 step 1 commits `test_encode_golden_bytes` with the expected bytes "written as a **hex literal in
the test file**". A1 step 2 then says: "**In the same commit**, write the byte string from
`test_encode_golden_bytes` out to `tests/fixtures/heatmap/bkh2_golden.bin` and make the Python test
read the file rather than the literal."

Two problems, and the second is the serious one.

1. The test that is green in commit N+1 is not the test that was red in commit N. AGENTS.md is
   explicit that the *commit* is the evidence: "One commit for the red test, then one for the code
   that turns it green", because "a test committed together with the code that passes it leaves
   nothing behind to show it ever failed". Rewriting the assertion source in the green commit
   reintroduces exactly that gap for the one test that is success criterion 4's instrument.
2. "the byte string from `test_encode_golden_bytes`" has two readings. If it means the hand-built hex
   literal from the red commit, the fixture is derived from the requirement and everything is fine.
   If it means running the new encoder and dumping what it produces, the fixture is derived from the
   implementation, the test can never fail, and the golden artifact that is supposed to keep the
   Python and TypeScript codecs in step is pinned to whatever the Python happened to emit. The plan's
   phrasing points at the safe reading, and the ambiguity is on the wrong side for a plan that has
   been rejected three times for exactly this class of imprecision.

**Fix:** state that the fixture bytes are the red commit's literal, byte for byte, and that the green
commit adds the file and changes only the *loading* of an unchanged expected value; or keep the
literal and have A6 read the literal's committed `.bin` sibling produced in the red commit.

---

### 1.4 Leg A findings against the CONTESTED scope

**A-9 [BLOCKER] `:262-309` (O2) - the finished-but-unapplied harness repair, applied exactly as
written, leaves the harness red. Its stated root cause is half the root cause.**

O2 part 3 says: "Delete the revision check out of the object assertions. `Assert-0022Applied` loses
`:218-219` and keeps `:220-235` unchanged; `Assert-0022Reverted` loses `:239-240` and keeps `:241-249`
unchanged. **This is the part that makes them correct rather than merely current:** 0022's tables,
columns, indexes and identity generation are all still true at head `0034`, and it was only the
revision literal that made a true assertion fail."

That sentence is true of `Assert-0022Applied` and **false of `Assert-0022Reverted`**.

Read `scripts/test_migrations_timescale.ps1:348-356`:

```powershell
# ── Idempotence: downgrade the head migration (0022), then re-apply ──────
Invoke-Alembic @('downgrade', '-1')
Assert-0022Reverted  # 0022 head rolled back; 0021 user_settings remains
```

and `Assert-0022Reverted` at `:238-250`:

```powershell
foreach ($table in @('staging_mech_directives', 'regime_transitions')) {
    $cnt = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='booksmart_data' AND tablename='$table';")
    if ($cnt[0] -ne '0') { throw "downgrade -1 should drop $table (0022)" }
}
```

The whole block is written on the premise that **0022 is the head**, so that `downgrade -1` rolls back
0022 specifically. At head `0034`, `downgrade -1` lands on `0033` and touches nothing 0022 created.
`staging_mech_directives` and `regime_transitions` are still present, so `:243` throws
`downgrade -1 should drop staging_mech_directives (0022)`. The `decision_json` check at `:247` throws
for the same reason.

So the repair moves the failure from `:219` to `:243` and the operator, having said the one word rev
4 asked for, gets a still-red harness. AGENTS.md's bin-2 standard is that the handoff arrives with
"root cause, the exact change, the test that pins it - so the operator's decision is one word rather
than a new sprint". This one buys a new sprint.

**Root cause, stated in full:** the harness's idempotence leg is not parameterised on "the head", it
is *written for* head 0022. Two literals are a symptom. The real question the operator has to be
handed is which of these the leg should become: (a) downgrade to `0021` by revision rather than by
`-1`, keeping `Assert-0022Reverted` meaningful and testing the same chain segment forever; (b) keep
`downgrade -1` and replace `Assert-0022Reverted` with an assertion about the *current head's own*
objects, which means the function is rewritten every revision and is not what "no literal" buys; or
(c) `downgrade -1` and assert only the revision landed on `$repo.Parent`, dropping the object
assertions, which loses coverage rev 4 correctly wants to keep. The plan's `Get-RepoHead` and
`Assert-HeadRevision` are good and survive under (a) unchanged.

Note also: rev 4's own `A-D12` at `:1714` repeats the two-literal diagnosis, so this is not confined
to O2.

**No autonomous fix is proposed and none should be applied.** This is a pre-existing failing test,
which is a STOP condition; the point of this finding is that the *handoff document* is wrong, not
that anyone should now go and repair the harness.

---

**A-10 [BLOCKER] `:1730` (A-D28) - the decision that answers gate 3's blocker 2 carries six code
citations and not one of them resolves at HEAD, including one that resolves at no revision.**

A-D28's evidence, against HEAD `6d27444`:

| A-D28 says | Actually |
|---|---|
| `flush_once()` at `batch_writer.py:250`, `:252`, `:255` | `:257`, `:259`, `:262` |
| `add()` at `:120-131` | `:199-213`. **`:120-131` is the `_INSTRUMENT_COLUMNS` dict**, and gate 3 gave `:192-206`, so this number matches no revision of the file |
| `stop()` at `:229-232` | `:236-239` |
| `_enqueue`'s `rows_dropped` at `:176-177` | `:184` (`:176-177` is the `def` line and its docstring) |
| the gauges at `monitoring/service.py:674-676` | `_collect_recorder_metric` guard at `:682`, gauges from `:686` |
| `main.py:5774-5776`, `:6217-6225`, `:3064-3071` | `:5783`, `:6227`, `:3073` |

**The mechanism A-D28 asserts is correct** and I verified it independently before reading rev 4's
version, so this is a finding about evidence and not about design. That is precisely why it is a
blocker rather than a major: A-D28 is the one decision in rev 4 that is presented as *measured rather
than repeated* ("rev 4 measured it rather than repeating it", `:1730`), and it is the decision whose
whole subject is that a previous revision reasoned about a property correctly and then enumerated the
sites incompletely. Shipping it with an evidence column that does not resolve reproduces the
enumeration failure one level up.

Two of the seven are drift the plan could not have avoided without an as-of SHA. `:120-131` is not.

**Fix:** re-derive against a named commit, record the commit, and correct `add()`.

---

**A-11 [MAJOR] `:92-93` and `:359` - "Re-verified at HEAD: the assertion is still at `:1208`" is not
true at any HEAD from 07:36:35 today onward, and the plan was last written at 07:47:59.**

`tests/test_monitoring.py`'s `assert len(size_keys) == 8` is at **`:1242`**; `size_keys` is at
`:1238`. It moved in `a2e0175` ("test(monitoring): pin the flush breakout reaching the metrics
table", 2026-08-15 07:36:35). The plan file's mtime is 07:47:59, so the claim was written after the
commit that falsified it, or was written earlier and carried forward through a final pass that did
not recheck it.

**The substance of gate 3 blocker 5 is undisturbed:** `_HYPERTABLE_SIZE_TABLES` is still at
`:271-280` and still holds exactly eight entries, so adding `heatmap_columns` still breaks that
assertion, and A3 step 7 must still update it in the same commit. Only the number is wrong. But this
is the one claim in rev 4 that is explicitly labelled a re-verification, and the label is what makes
a reader stop checking.

---

**A-12 [MAJOR] `:311-339` (O3) - this is a design decision with a recommendation on the record and a
standing operator ruling to take it, presented as a question. AGENTS.md bin 1 is not empty.**

Two facts sit against rev 4's "Rev 4 does not choose":

1. The measurement record already recommends: `docs/heatmap-feasibility.md:6658`, "Recommendation: C
   then A", which rev 4 itself quotes at `:315`.
2. `tasks/operator-rulings.md:111`, ruled 2026-08-15: "**Standing autonomy for this stretch: where a
   decision is required, take the recommendation and record it.** This is the operator's own phrasing
   and it applies to the whole implementation run, not to one item", with the carve-out being "the
   no-autonomous-bug-fixes rule or the STOP conditions, which are about defects and blast radius
   rather than about design choices".

O3 is a sequencing choice, not a defect and not a STOP condition. Rev 4's counter-argument is that it
is "a data-permanence question about production and the two answers differ in what they cost the
operator rather than in what they cost the design" (`:337`). That is the strongest available
defence and I do not think it survives, for two reasons rev 4 supplies itself: rev 4 already accepts
(`:321-325`) that the departure is scoped to C2 *failing*, in which case there is no "C then A" order
available at all; and it already establishes that A4 step 5 is the only step affected, that every
column self-describes its seed state through bit1 and bit5, and that the record itself accepts an
imperfect start at `:6661`.

So the shape the standing ruling asks for is available: take option 1 (gate A4 activation on C2,
following the record), record it as a `Dnnn`, name the reversal trigger, and let the operator
override with one word if the cost of a later archive start is the one they would rather not pay.
That is a smaller ask than the current one, which is a question with two paragraphs of cost analysis
and no default.

**This does not reach the released scope.** O3 blocks A4 step 5 only, and the plan says so correctly.

---

**A-13 [MINOR] `:192-244` (O1) - "rule-forced" is the wrong label; the constraint is self-imposed.**

O1's reason for not acting is "this planning pass is scoped to one file" (`:203`) and "that sentence
is an edit this planning pass is not allowed to make" (`:223`). No rule in AGENTS.md or the operator
rulings scopes a planning pass to one file. The genuine constraint is different and better: the
receiving document `docs/heatmap-poc-plan.md` has been through its own gates, and appending a
decision row to a gated plan from outside it is not a thing a planning pass should do silently. That
is a real reason and it puts O1 in bin 3, not bin 2.

Note the ownership half is already settled in the receiving document itself, at
`docs/heatmap-poc-plan.md:134-139`, which names R1 by number and rules that "the store is not an
optional history source". So O1 is genuinely narrow and genuinely blocks nothing. The label is what
is wrong, not the item.

---

**A-14 [MINOR] `:1730` - "the seven gauges" is now eight plus a per-table family.**

`_collect_recorder_metric` sets `rows_written`, `rows_dropped`, `write_errors`, `ingest_loss_rows`,
`flush_retries`, `queue_depth_max`, `flush_ms` and `decode_errors`, which is eight, plus one
`recorder.flush_ms_<table>` per table that wrote in the last cycle (added by `3152d00` at 07:39
today). A-D28's argument does not depend on the count.

---

**A-15 [MINOR] `:1704` (A-D2) carries the same stale batch_writer anchors as A-10.**

`BatchWriter.add(...)` cited as `recorder/batch_writer.py:192` (actual `:199`); `_enqueue`'s
increment as `:176-177` (actual `:184`); `on_conflict_do_nothing` as `:437-438` (now `:444-445` under
the same +7). Listed separately from A-10 because it is a different decision row and will need a
separate edit.

---

### 1.5 Leg A: findings I raised and then refuted

Stated because a review that refutes nothing has not looked hard enough, and because two of these
would have been confident and wrong.

1. **"The rebuilt table has 107 rows against a claimed 97."** Refuted. Ten of those are a separate
   three-column table at `:719-729` listing the nine rev 1 regressions, with its own header. The
   audit proper is 97 rows.
2. **"The corrected tally is wrong again: 76 Keep, not 77, and the first-word rule leaves 11 rows
   unclassifiable."** Refuted. The artifact was my own splitter not honouring GFM's `\|` escape,
   which four rows use correctly inside code spans. Honouring it gives exactly 77 / 19 / 1 / 97.
3. **"Four rows of the audit table are malformed at six columns and render misaligned."** Refuted,
   same cause. All 97 rows are five columns.
4. **"`3152d00`'s new per-table gauge family and `tests/test_recorder.py:226,230` give A3 step 7 a
   second broken test that rev 4 does not name."** Refuted. `test_flush_ms_by_table_forgets_a_table_that_stops_writing`
   constructs its own `BatchWriter` and adds only `trades` and `bbo_quotes` rows, and the monitoring
   test passes `last_flush_ms_by_table` as an explicit fixture. Registering `heatmap_columns` in
   `_TABLES` adds no rows to either, so neither test changes.
5. **"A2 cannot be released because it depends on C3 step 9, and C3 sits behind the C2 STOP gate."**
   Refuted by the plan's own ordering section at `:2766-2780`, which pulls C3 steps 8 and 9 ahead of
   C2 with a stated reason, and by schedule row 4, which blocks them on step 1 alone. The reasoning is
   sound: steps 8 and 9 add state and `mark_unseeded()` calls at existing sites, touch neither the
   bridge nor subscription behaviour, and are correct whether or not Rithmic re-images.
6. **"A0 step 2's `:217-219` / `:238-240` contradict O2's `:218-219` / `:239-240`."** Refuted as a
   defect. `Assert-0022Applied` starts at `:217` and its revision check spans `:218-219`; both ranges
   are defensible descriptions of the same thing. Not worth an edit.

### 1.6 Leg A verdict

- **Released scope: NEEDS-FIXES.** One blocker (A-1, the effort banner) and five majors, all
  cheap. Nothing in the released *design* is wrong: the three amendments gate 3 raised against A1 and
  A2 are all substantively correct, and I verified the hardest of them (A-D23's three branches)
  against the POC's normative text by hand. What fails is the surrounding apparatus, and A-1 fails in
  a direction that lowers a live-path safeguard.
- **Contested scope: REJECT.** Two blockers. A-9 means the one rule-forced handoff in the document
  does not do the job the handoff rule exists for, and A-10 means the one decision presented as
  freshly measured is the one whose measurements do not resolve.

### 1.7 Leg A open questions

- Whether the "Re-verified at HEAD" paragraphs were written before `a2e0175` and carried through the
  final pass, or written after it without a recheck. The mtime says the file was last written at
  07:47:59 and the commit landed at 07:36:35; it does not say which paragraph was touched when. The
  finding stands either way, because the plan is being handed to an implementer now.
- Whether the operator reads the 2026-08-15 standing-autonomy ruling as covering a *planning*
  document's open items or only an implementation run's decisions. A-12 turns on this and I have
  adjudicated it one way; it is the operator's to settle.

---

## 2. Codex run 1, raw. NOT the leg B of record

🛑 **CORRECTED 2026-08-15, later the same day, and the correction is mine.** This section is a real
Codex review of rev 4 and its findings were verified and acted on, but **it is not the leg B the
council agent produced.** The agent ran Codex twice. It saved the SECOND run to
`.codex-leg-b.txt` in the repo root at 08:48, and I never looked for that file: I went to the
rollout store, found two sessions, assumed the 08:11 one was leg B on a 92-second-gap argument, and
recovered it without checking the other. The authoritative leg B is **section 2A** below, and the
delta it carries is **section 4**. Section 2 is kept rather than deleted because three of its
findings are consolidated in section 3 and the plan has already been changed on them; deleting it
would orphan that history. Read sections 2 and 2A as two independent Codex passes, which is what
they are, and section 4 as what the second pass found that the first did not.

**Provenance of this run.** The reviewing agent was killed by a
session limit after it had received this output and before it appended it. What follows was
recovered on 2026-08-15 from the Codex rollout at
`~/.codex/sessions/2026/08/15/rollout-2026-08-15T08-11-13-01a0040b-aaf6-7d03-af1f-b9edef6ae11e.jsonl`,
dispatched 08:11:13 and last written 08:26:07, which is 92 seconds after leg A was written to this
file at 08:09:41. It is the final assistant message of that session, 9,669 characters, copied
verbatim and not summarised.

Two things this recovery does NOT give back. The agent's dying report said it was "verifying
Codex's findings adversarially before consolidating", so **no finding below has been through the
council's verification step**, and section 3, the consolidation, does not exist. Treat every
Leg B finding as *claimed, not confirmed*. Leg A's findings in section 1 were verified before they
were written; these were not.

Note also that Codex reviewed at HEAD `942d0b2` while this report's header records HEAD `6d27444`.
The working tree moved underneath the gate, which the concurrent session explains. Anything below
that turns on a line number needs re-checking at current HEAD.

Reviewed read-only against current HEAD `942d0b2`. The plan remained unchanged during review, SHA256 `D1E9BDCC8B0BABF4CCA56DD7EC1E7A443B5DC063008A5F77046C847E48791E62`.

Anchor sample: 20 of 33 sampled plan citations were exact semantic hits, a 60.6% hit rate. The 97-row clause audit separately passed: 97 rows, 97 citations, tally 77 Keep, 19 Supersede, 1 Drop; 13 of 13 evenly spaced rows matched their cited rev 1 clauses.

## Findings

1. **BLOCKER, RELEASED scope**: [tasks/book-persistence-plan.md:1458](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:1458>) - C2 says not to proceed to C3, while [the schedule](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:2795>) requires C3 steps 8 and 9 before C2 so released A2 can start -> following the local C2 instruction blocks the released A2 dependency, while following the schedule violates the phase-local STOP text -> split C3 explicitly into gate-independent seed-state steps 8 and 9 before C2, and gate-dependent reseed steps 10 to 14 after C2; change the STOP to forbid only steps 10 to 14.

2. **BLOCKER, RELEASED scope**: [tasks/book-persistence-plan.md:2694](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:2694>) - the plan says every released row remains blocked by the implementation hold -> [tasks/operator-rulings.md:109](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/operator-rulings.md:109>) lifted that hold before rev 4 was written, yet schedule row 1 still names it as a blocker -> delete the stale precondition and make row 1 blocked by nothing.

3. **MAJOR, RELEASED scope**: [tasks/book-persistence-plan.md:1313](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:1313>) - Part C’s effort and reviewer routing disagree internally -> the banner says `high` except C3, the steps say every C phase is `xhigh` with `opus-reviewer`, the risks repeat every C phase, while the schedule says C0 is `high`, C1 to C3 are `xhigh`, and C3 step 14 is `high` -> declare the schedule’s row-level routing authoritative: C0 and the harvest at `high`; C1, C2 and live C3 at `xhigh` with `opus-reviewer`; align all three summaries.

4. **BLOCKER, CONTESTED scope**: [tasks/book-persistence-plan.md:1730](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:1730>) - A-D28 enumerates three lifecycle sites but misses the existing task completion callback at [src/booksmart/main.py:5786](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/main.py:5786>) -> the prescribed rename creates `writer_task`, but the next statement still reads `batch_writer_task`; following the plan literally raises before recorder startup even when `recorder_enabled=True` -> either retain the existing task variable name and change only its producer, or rename the callback guard and callback target too; add a recorder-enabled startup test that proves the callback is attached and startup continues.

5. **BLOCKER, CONTESTED scope**: [tasks/book-persistence-plan.md:262](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:262>) - O2’s four-part repair does not make the harness pass -> after head `0034` downgrades to `0033`, the retained body of [Assert-0022Reverted](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/scripts/test_migrations_timescale.ps1:238>) still requires 0022’s tables and columns to be absent, but they remain present at 0033; removing only its revision literal therefore fails at line 243 -> after the downgrade, assert the computed parent revision and that 0022 remains applied; add migration-specific applied and reverted assertions for the actual head, including 0035 when A3 starts.

6. **BLOCKER, CONTESTED scope**: [tasks/book-persistence-plan.md:2168](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:2168>) - A3 says harness step 5 is the red commit before migration step 8, but [schedule row 7](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:2799>) runs step 8 before the O2-gated red step 5 -> this violates the binding committed-red-before-green rule and derives the harness test after the migration implementation -> row 7 should contain steps 1 to 4 and 6 to 7; place step 5 after O2, then step 8, then step 9.

7. **MAJOR, CONTESTED scope**: [tasks/book-persistence-plan.md:337](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:337>) - O3 is in-scope work relabelled as an operator question -> [tasks/operator-rulings.md:111](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/operator-rulings.md:111>) grants autonomy to take and record the recommendation, and O3 already cites the recommendation “C then A”; later [the Ordering section](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:2774>) also states the opposite outcome as decided -> take the recorded recommendation, gate A4 activation on C2 passing, and remove the passages claiming all of A proceeds after C2 fails.

8. **MAJOR, CONTESTED scope**: [tasks/book-persistence-plan.md:192](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:192>) - O1 is also in-scope design work handed back despite the standing autonomy ruling -> renderer ownership is already settled, option 3 is declared impossible, and the plan recommends widening POC Phase 3; only timing remains -> choose and record the recommended complete path in the POC decision table, preferably Phase 3 owning the history reader outright because the three-day-open requirement otherwise remains unmet, then cross-link A7’s handoff.

9. **MAJOR, CONTESTED scope, COMPOSITION**: [tasks/book-persistence-plan.md:1157](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:1157>) - the retained working notes say `_retention_policy_targets` has eleven rows, while [rev 4’s later measurement](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:1249>) and current code show twelve -> this is the same live fact stated two ways inside the provenance apparatus, and it controls A3’s red expectation of thirteen -> mark the eleven-row note explicitly superseded or replace it with twelve.

10. **MAJOR, CONTESTED scope, COMPOSITION**: [tasks/book-persistence-plan.md:1210](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/book-persistence-plan.md:1210>) - the document claims its critical anchors were reopened and reverified at HEAD, but 13 of 33 sampled anchors miss their claimed code -> examples include the monitoring test at actual [tests/test_monitoring.py:1242](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tests/test_monitoring.py:1242>), size-gauge loop at [monitoring/service.py:754](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/monitoring/service.py:754>), task at [main.py:5783](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/main.py:5783>), shutdown at [main.py:6226](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/main.py:6226>), and BatchWriter calls at [batch_writer.py:257](</C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/recorder/batch_writer.py:257>); the plan also says seven recorder gauges although the current collector emits eight fixed gauges plus per-table gauges -> rerun the anchor pass against the frozen implementation commit and replace every asserted-reverified location.

## CULLED

1. A-D23 clock defect: refuted. Rev 4 matches POC D22’s three branches, including no emission when more than one period late.

2. A-D29 module mismatch: refuted. `column.py`, `sampler.py`, the additive `repository.py`, and POC-owned `divergence.py` agree with D3.

3. Accumulator lifecycle conflict: refuted. A-D4, A-D25 and the A2 tests now consistently clear only the accumulator whose own bucket closed.

4. Rev 4’s “zero rows” BatchWriter direction: confirmed, not a finding. `flush_once()` is reached only from `run()`; without that task, nothing drains from the first row.

5. Missing heatmap-only `on_loss`: refuted as a defect. `rows_dropped` advances independently, its threshold exists, and the callback’s additional function is recorder coverage accounting.

6. Clause-audit self-correction: refuted. The final table really has 97 rows and 97 citations; its 77, 19, 1 tally, 40 exact Keeps, eight partial supersedes and four `Keep, restored...` verdicts reconcile.

7. Renumbered-step references: sampled references resolve. The defect is schedule order, not a stale A3 or C3 step number.

8. Repository drift during review: refuted as affecting this gate. HEAD advanced from the prompt’s `6d27444` to `942d0b2`, but the plan hash and scoped implementation files remained unchanged.

## OPEN QUESTIONS

1. Whether Rithmic emits a second image after a genuine reseed remains unknowable statically. C2 correctly owns that live measurement.

2. The packed `bytea` compression ratio remains unmeasured. That is an intentional A4 harvest, not a plan contradiction.

## VERDICTS

**Released scope: NEEDS-FIXES.** The three high-risk amendments are correct, but the stale hold, contradictory C2/C3 ordering and inconsistent effort routing prevent safe execution from the released text as written.

**Contested scope: REJECT.** A-D28 misses a fatal callback reference, O2’s exact repair fails, the schedule violates committed red-before-green, and O1/O3 ignore standing decision autonomy.

---

---

## 2A. Leg B of record: Codex `gpt-5.6-sol`, run 2, raw

**Provenance.** This is the file the council agent itself wrote, `.codex-leg-b.txt` in the repo root,
10,405 bytes, mtime 08:48, corresponding to the Codex rollout dispatched 08:40:00 and last written
08:48:22. The agent composed its dispatch prompt into `.codex-gate4-prompt.txt` at 08:39 and ran
Codex against it one minute later, so this is the run the recorded routing produced. It is the
agent's own artifact rather than a recovery, and it is copied here verbatim and unsummarised. Two
mechanical normalisations and no others: Codex's `file://` link targets are reduced to the plain
repo-relative paths they point at, and curly apostrophes are straightened. No wording is changed,
nothing is reordered, and nothing is dropped. The untouched original stays at `.codex-leg-b.txt`.

**Both codex files are now tracked**, at the repo root where the agent wrote them:
`.codex-leg-b.txt` (this output) and `.codex-gate4-prompt.txt` (the dispatch prompt the agent
composed at 08:39 and ran against at 08:40). They are kept at the root rather than moved under
`docs/` for one mechanical reason: `docs/*` is gitignored and un-ignoring a path there means editing
`.gitignore`, which currently carries another session's uncommitted changes on a working tree two
sessions share. Tracking them where they already sit costs nothing and keeps every citation in this
report accurate. Moving them under `docs/` with the matching `!docs/…` lines is a tidy-up for
whenever `.gitignore` is free, not a correctness item.

Two things this still does NOT give back, unchanged from section 2: the agent was killed during
"verifying Codex's findings adversarially before consolidating", so **no finding below reached the
council's own verification step**, and the agent wrote no consolidation. Every finding here was
verified by the main session before it was allowed to change anything; that verification is section
4, not this section. The Codex session id it prints is `01a00426-05fd-7b52-9a4a-f5a59ead719b`, which
differs from section 2's `01a0040b-aaf6-7d03-af1f-b9edef6ae11e` and is the mechanical proof these
are two distinct runs.

Structurally the two runs differ more than their verdicts do: run 1 returned ten findings, run 2
returns seven plus an explicit `## Confirmed correct` section that run 1 did not produce. The two
verdicts are identical at the headline level.

---

Rev 4 materially improves the plan, but it does not clear either gate. The released design is mostly self-contained, yet its Part C review routing contradicts itself. The contested half retains two lifecycle and migration blockers.

## Findings

1. **BLOCKER, RELEASED scope**: `tasks/book-persistence-plan.md:1313` - Part C has contradictory effort and reviewer routing → the release banner says `high` except C3 at `xhigh`; the steps and risks say every C phase is `xhigh` with `opus-reviewer`; the schedule instead assigns C0 and C3 step 14 to `high`, while C1, C2, and the live C3 work are `xhigh` → replace the blanket statements with one authoritative mapping: C0 `high`, C1 `xhigh`, C2 `xhigh`, C3 steps 8 to 13 `xhigh`, C3 step 14 `high`, plus the reviewer for each category. The released scope cannot safely ship with two model-routing instructions.

2. **BLOCKER, CONTESTED scope**: `tasks/book-persistence-plan.md:246` - O2's four-part repair does not make the current migration harness pass → after upgrading to head 0034 and downgrading once to 0033, the proposed dynamic revision assertion passes, but the existing caller still invokes `Assert-0022Reverted` at `scripts/test_migrations_timescale.ps1:350`. That function asserts that migration 0022's tables and columns are absent, although they must remain present at 0033. Removing only its revision literal does not change those failing object assertions → for the current harness, assert the dynamic parent revision and then assert that 0022 remains applied. When 0035 exists, replace the rollback call with the planned `Assert-0035Reverted`, which should assert that 0035 objects disappeared while 0022 objects survived. O2 is genuinely rule-forced, but its "finished but unapplied" repair is not finished.

3. **BLOCKER, CONTESTED scope**: `tasks/book-persistence-plan.md:2331` - A-D28 still omits the sampler task from shutdown ownership → rev 4 starts a `ColumnSampler` task and moves the writer task, metrics, and shutdown guard to `writer`, but it never binds, cancels, or awaits the sampler task before the writer's final flush. The sampler can therefore enqueue after `BatchWriter.run()` performs its final `flush_once()`. This affects heatmap-only mode and recorder-enabled mode when heatmap storage is also enabled, because both use the same writer → bind the sampler task explicitly, stop or cancel it, await it, and only then stop and await the writer. Add a controlled shutdown test that forces the sampler to attempt an emission during shutdown and proves no row remains queued after the writer exits.

4. **MAJOR, CONTESTED scope**: `tasks/book-persistence-plan.md:311` - O3 is declared open while two later sections already choose option 2 → O3 says rev 4 does not decide whether A4 activation waits for C2, but C2 states "A still proceeds" at line 1460 and the ordering section states that failed C2 "does not stop A" at line 2774. Those are the permanent-incomplete-archive ruling O3 supposedly leaves to the operator → make both later sections conditional on O3, or record an operator ruling for option 2 and close O3. Until then, the activation dependency is internally contradictory.

5. **MINOR, CONTESTED scope**: `tasks/book-persistence-plan.md:192` - O1's heading says nobody owns the renderer, while its operative text says ownership is settled → lines 225 to 236 assign the reader to the POC plan and narrow the open issue to timing. The heading, header summary, and some schedule language still describe an ownership question → rename O1 as the Phase 3 timing and ingestion-seam decision, and update references that still say renderer ownership is open. The surviving timing choice is genuinely operator-forced.

6. **MINOR, RELEASED scope**: `tasks/book-persistence-plan.md:49` - the gate 2 provenance count does not add up → the plan reports 34 surviving findings but lists 7 blockers, 16 majors, and 10 minors, totaling 33. The retained gate 2 report repeats the same mismatch → recount the gate 2 final set and correct either the total or one severity subtotal. Do not propagate the inherited arithmetic as provenance.

7. **MINOR, RELEASED scope**: `tasks/book-persistence-plan.md:104` - rev 4 claims A-D28's anchors were reverified and remain current, but they are nine lines stale → current locations are `main.py:5783`, `:6226`, and `:3073`, not `:5774`, `:6217`, and `:3064`. Commit `26058d8` changed only the positions, not the BatchWriter mechanisms → update the explicitly reverified anchors or cite stable symbols instead.

## Confirmed correct

- **The split is structurally self-contained.** A1 and A2 are pure and do not require migration 0035, the writer, or the contested read path. A2's only hard dependency is C3 steps 8 and 9, and those steps are released and scheduled before A2. C2 gates only the later reseed rollout, not the seed-state model.

- **A-D23 now matches POC D22.** `docs/heatmap-poc-plan.md:915` has exactly the three branches rev 4 states: sleep when early, resynchronise and emit nothing when more than one period late, and sample immediately when at most one period late. A2 contains separate tests for the third branch and the multi-period resynchronisation branch.

- **A-D29 follows POC D3.** POC D3 names `column.py` as the pure encoder, `sampler.py` for `ColumnSampler`, and `divergence.py` for the POC path. Rev 4 correctly restores `column.py`, labels `repository.py` as additive, and does not build `divergence.py` or `codec.py`.

- **The accumulator amendment composes.** A-D4, A-D25, and A2 all say the same thing: each coarse accumulator is cleared in whole at its own close; other-tier accumulators remain untouched; out-of-band entries are excluded only from the emitted frame. The renamed test kills both pruning and clearing all tiers together.

- **The disputed BatchWriter direction is correct.** `src/booksmart/recorder/batch_writer.py:241` shows that only `run()` drives `flush_once()`. Without that task, `add()` accepts rows into the queue, nothing is persisted, and `stop()` merely sets state and an event that no loop is awaiting. "Zero persisted rows from the first second" is more accurate than gate 3's "drops after 50,000."

- **A-D28's three listed writer changes are individually sound.** Starting and stopping the task from `writer`, and passing `writer` to monitoring, repair the flush loop, final flush, and metrics in heatmap-only mode. Omitting a heatmap-only `on_loss` callback is defensible because `rows_dropped` and `write_errors` remain observable and no heatmap coverage ledger exists. The separate sampler shutdown omission remains Finding 3.

- **The 97-row audit tally checks mechanically.** It contains 97 rows and 97 distinct source citations, classified as 77 Keep, 19 Supersede, and 1 Drop.

- **Commit `26058d8` did not invalidate the C2 proxy-safety claim.** The new contract filter is additional. The existing root filter still rejects `MESU6` for ES and `MNQU6` for NQ before the contract filter runs. The commit changed anchors and added active-contract scoping, not the probe's exclusion mechanism.

- **All three operator items are genuine operator or rule gates.** O1 changes Phase 3 delivery timing; O2 is a shipped-code defect that the no-autonomous-fixes rule forbids repairing without approval; O3 chooses whether production may create an irrecoverably incomplete archive. O2's proposed repair is defective, but its escalation is legitimate.

## Culled

- **Gate 3's original "rows after 50,000" description:** refuted. The queue accepts early rows but persists none because no flush loop exists. Rev 4's stronger direction is correct.

- **The rebuilt clause audit is merely decorative:** refuted by the mechanical 97-row, 97-citation, and 77/19/1 checks.

- **Heatmap-only mode must install the recorder coverage callback:** refuted. That callback owns recorder coverage intervals. Passing the writer to monitoring preserves the relevant counters without inventing a second coverage system.

- **The shared callback corrupts recorder-enabled heatmap writes:** refuted. Heatmap is treated as a non-coverage table; loss handling emits a generic ingest-loss event instead of attempting to mutate a recorder coverage interval.

- **Commit `26058d8` made the MES or MNQ C2 probe enter recorder storage:** refuted by the unchanged root-prefix rejection.

## Open questions

- A4 does not explicitly state that `writer` and `heatmap_writer` are initialized to `None` before the widened construction condition. The store-disabled red test may force this naturally, but the implementation text should say so.

- The intended reviewer for C0 and the documentary C3 step 14 is unclear because the blanket `opus-reviewer` instruction conflicts with the phase-specific effort schedule.

## Verdicts

**Released scope, Part C plus A0 to A2: NEEDS-FIXES.** The split itself and all three released amendments are sound, but the contradictory Part C effort and reviewer routing must be resolved before implementation authorization is unambiguous.

**Contested scope, A3 to A7: REJECT.** O2's written repair does not pass its downgrade leg, A-D28 still permits shutdown tail loss in both supported writer configurations, and O3 is simultaneously open and decided in different sections.

Codex session ID: 01a00426-05fd-7b52-9a4a-f5a59ead719b

---

## 3. Consolidation

Written 2026-08-15 by the main session, not by the council agent, which was killed before it reached
this section. Leg B was recovered from the Codex rollout and had never been through the adversarial
verification step. So every leg B finding below was verified here, against the code and the plan, by
running the check rather than by reading the claim; where a verification is quoted it was run for this
section. Leg A's findings arrived already verified and are re-stated, not re-derived, except where a
leg B finding forced a re-read.

### 3.1 What the two legs did to each other

The legs never saw each other's output, and they reached the same two verdicts. That is the single
most useful fact in this gate, and it is worth stating before the findings, because it means the
verdict does not rest on either model's judgment alone.

They also converged on four specific defects, by different routes:

| Defect | Leg A | Leg B | Consolidated |
|---|---|---|---|
| Part C effort routing contradicts itself | A-1, BLOCKER, released | major 3 | **BLOCKER**. Leg A's severity is right: it lowers a live-path safeguard, and leg A alone priced it against the 5h11m outage in this repo's history |
| O2's harness repair leaves the harness red | A-9, BLOCKER, contested | blocker 5 | **BLOCKER**. Same mechanism found twice. Leg A's *framing* wins; see 3.3 |
| A-D28 is defective | A-10, BLOCKER, evidence | blocker 4, design | **Two distinct blockers in one decision**, both confirmed. See 3.2 |
| `main.py` anchors are stale | A-3, MAJOR, systematic | finding 10, 13 of 33 sampled | **MAJOR**. Leg A characterised it better: a uniform 9-line offset, not scattered misses |

Leg B found two things leg A missed entirely, and one of them is the most consequential finding in
the gate. Leg A found the entire minor tier and the whole released-scope apparatus, which leg B
sampled rather than swept. Neither leg subsumes the other, which is the argument for the two-model
council surviving as a format.

### 3.2 Consolidated blockers

**B1 [RELEASED] The stale implementation hold. `:2694-2696`, and schedule row 1 at `:2791`.**
Leg B only. Verified for this section: `tasks/operator-rulings.md:109` reads "**THE IMPLEMENTATION
HOLD IS LIFTED**, 2026-08-15. Row 95 above is superseded and is no longer the current state." The
plan says the opposite at `:2694`, that the hold "must be lifted. Release state does not lift it, and
nothing in this document can", and schedule row 1 names it as the only thing blocking the first
implementation step. The ruling predates the plan's own last write at 07:47:59. An implementer who
opens the schedule at row 1 and obeys it does nothing at all, which makes this blocker-grade for a
document whose entire purpose is to be executed. **Fix:** delete the precondition; row 1 is blocked by
nothing.

**B2 [RELEASED] The Part C effort banner. `:1316-1317`.**
Both legs. The banner says `high` except C3; `:1382-1383`, `:1539-1541` and the schedule at `:2793`,
`:2796`, `:2797` all say `xhigh` for every C phase with `opus-reviewer`. C1 rebuilds the bridge
container all three products depend on and C2 publishes against the production Rithmic session.
**Fix:** the banner reads `xhigh` for C1, C2 and C3 with `opus-reviewer`, `high` for C0's baseline run
and C3 step 14's transcription, which is what the schedule already says.

**B3 [CONTESTED] A-D28's rename raises at startup. `:1730`, against `src/booksmart/main.py`.**
Leg B only, and it is the finding this gate turns on. Verified for this section with a grep over
`main.py`: `batch_writer_task` occurs at **`:5783`, `:5786`, `:5787`, `:6228`, `:6230` and `:6232`**,
six sites, not one. A-D28 prescribes creating `writer_task`; the very next statement at `:5786` still
reads `batch_writer_task`. Following A-D28 literally raises `NameError` before recorder startup, in
the `recorder_enabled=True` path, which is the path the whole of Part A exists to turn on. **Fix:**
keep the existing variable name and change only its producer, or rename the guard, the callback target
and both shutdown sites together; then add a startup test with `recorder_enabled=True` proving the
callback attaches and startup continues.

**B4 [CONTESTED] A-D28's evidence resolves nowhere. `:1730`.**
Leg A only. Six citations, none correct at HEAD, and `add()` at `:120-131` matches no revision of
`batch_writer.py` (that range is the `_INSTRUMENT_COLUMNS` dict; gate 3 gave `:192-206`; it is
actually `:199-213`). This is a separate defect from B3 in the same decision, and it is blocker-grade
for the reason leg A gives: A-D28 is the one decision rev 4 presents as freshly measured, and its
subject is a previous revision that reasoned correctly and then enumerated sites incompletely.
Shipping it with an unresolvable evidence column reproduces that failure one level up. **Fix:**
re-derive against a named commit and record the commit in the decision.

**B5 [CONTESTED] O2's handoff does not work. `:262-309`.**
Both legs, same mechanism. Verified for this section by reading
`scripts/test_migrations_timescale.ps1:238-250`: `Assert-0022Reverted` asserts revision `0021` at
`:240`, then that `staging_mech_directives` and `regime_transitions` are **absent** at `:241-244`, then
that `decision_json` is absent at `:245-248`. That whole block is written on the premise that 0022 is
the head. At head `0034`, `downgrade -1` lands on `0033` and touches nothing 0022 created, so the
tables are still present and `:243` throws. O2 deletes only the revision literals, which moves the
failure from `:219` to `:243`. The operator says the one word rev 4 asks for and gets a still-red
harness. **Fix:** see 3.3, because the two legs disagree about what "fix" is even permitted here.

### 3.3 Where the legs disagreed, and how it resolves

**On O2, leg A is right and leg B overstepped.** Both diagnosed the defect identically. Leg B then
prescribed a repair. Leg A refused to, and said so explicitly: this is a test that was already failing
before any of this work started, which is a named STOP condition in AGENTS.md, and the
no-autonomous-bug-fixes rule binds. Leg A instead enumerated the three shapes the idempotence leg
could take and handed the choice over: (a) downgrade to `0021` by revision rather than by `-1`, which
keeps `Assert-0022Reverted` meaningful forever; (b) keep `downgrade -1` and assert the current head's
own objects, which means rewriting the function every revision; (c) keep `downgrade -1` and assert
only the revision landed on, dropping object coverage rev 4 wants to keep.

Leg B's prescription is a (b) and (c) hybrid. It is recorded here as a **fourth option**, not adopted:
after the downgrade, assert the computed parent revision and that 0022 remains applied, then add
applied and reverted assertions specific to the actual head, including 0035 once A3 starts. It is a
reasonable option and it is still the operator's call. What rev 5 must not do is present any of the
four as decided.

**On O1 and O3, leg B is right and leg A was too cautious.** Leg A raised both as findings (A-12
MAJOR, A-13 MINOR) and then made resolving them an open question, on the grounds that it was unclear
whether the standing autonomy ruling covers a planning document's open items. Leg B cited the ruling
directly. Verified for this section: `tasks/operator-rulings.md:111` reads "**Standing autonomy for
this stretch: where a decision is required, take the recommendation and record it.** This is the
operator's own phrasing and it applies to the whole implementation run, not to one item." That is
explicit and it is not scoped to implementation decisions only. Leg A's open question 2 is therefore
**resolved against leg A**: O1 and O3 are in-scope design work relabelled as operator questions, and
rev 5 takes the recommendation already on the record in each and writes it into the decision table.

### 3.4 Confirmed majors, deduped

- **M1 [RELEASED] The C2 STOP forbids work already done.** Leg B blocker 1, **downgraded to major**
  here. `:1458` says "Do not proceed to C3" if the gate fails, but schedule row 4 runs C3 steps 8 and
  9 *before* C2 at row 5, so at the moment the STOP fires those steps are already committed, and A2 at
  row 6b depends on them. Downgraded because `:1460-1464` immediately resolves the consequential half
  in plain terms ("A still proceeds"), so the released dependency is not actually at risk from a
  careful reader. The wording is still wrong. **Fix:** the STOP forbids C3 steps 10 to 14 only.
- **M2 [RELEASED] Every `main.py` anchor below ~line 1110 is nine lines stale.** Leg A A-3, leg B
  finding 10. One systematic offset, not scattered error. **Fix:** re-derive at a named commit, and
  state the commit.
- **M3 [CONTESTED] Migration 0035 ships before the harness assertion that pins it.** Leg B blocker 6,
  **downgraded to major**. Schedule row 7 carries A3 step 8 (migration 0035); row 7h carries step 5,
  the harness edit that adds `Assert-0035Applied`. Step 5 asserts on objects step 8 creates, so
  running 8 before 5 is green before red, which AGENTS.md makes binding for behaviour changes.
  Downgraded because rev 4 did this deliberately and for a good reason: step 5 is blocked on O2 and
  step 8 is not, and rev 3 was rejected at gate 3 for authorising the harness edit ahead of that
  ruling. So this is a genuine collision between two binding rules rather than an oversight, and it
  dissolves the moment O2 is answered. **Fix:** block step 8 on O2 as well, and order it 5, 8, 9.
- **M4 [CONTESTED] Eleven rows against twelve.** Leg B finding 9. Verified for this section:
  `_retention_policy_targets` at `src/booksmart/main.py:1089-1106` returns **twelve** rows. The plan's
  retained working note at `:1157` says eleven and its own later measurement at `:1249` says twelve.
  It controls A3's red expectation of thirteen. **Fix:** mark the eleven-row note superseded.
- **M5 [CONTESTED] "Re-verified at HEAD" is not true at any HEAD.** Leg A A-11.
- Leg A's A-2, A-4, A-7 and A-8 stand as written in section 1.3 and are not re-derived here.

### 3.5 What both legs confirmed as correct, stated because it is most of the document

Gate 3's blocker 2 was the reason this plan went to a fourth revision, and **rev 4's answer to it is
right**. Leg B raised the "zero rows" BatchWriter direction as a candidate finding and then culled it:
`flush_once()` is reached only from `run()`, so without that task nothing drains, from the first row.
Leg A verified the same mechanism independently before reading rev 4's version. Leg B further culled
seven other candidates, including the A-D23 clock branches, the A-D29 module mismatch, the accumulator
lifecycle, and the 97-row clause audit, which it checked at 13 evenly spaced rows and found sound: 97
rows, 97 citations, a 77 / 19 / 1 tally that reconciles. Leg A refuted six of its own.

So the design is not what fails this gate. The apparatus around it is: stale anchors, a stale
precondition, a self-contradicting effort banner, a handoff that does not run, and two ordering
conflicts. Every blocker above is cheap to fix except B5, which is not ours to fix at all.

### 3.6 Consolidated verdict

**RELEASED scope: NEEDS-FIXES.** Two blockers, B1 and B2, both mechanical, both fixable in single
edits. Nothing in the released design is wrong. Rev 5 clears these and the released half is
implementable.

**CONTESTED scope: REJECT.** Three blockers. B3 would raise at startup on the path Part A exists to
enable. B4 leaves the gate's own answer resting on evidence that resolves nowhere. B5 means the one
rule-forced handoff in the document does not do the job the handoff rule exists for.

**Both legs reached these two verdicts independently.** Consolidation changed neither.

### 3.7 The fix list for rev 5

Ordered so the released half unblocks first.

1. Delete the implementation-hold precondition at `:2694-2696`; schedule row 1 blocked by nothing. (B1)
2. Rewrite the Part C banner at `:1316-1317` to `xhigh` for C1, C2, C3 with `opus-reviewer`. (B2)
3. Narrow the C2 STOP at `:1458` to C3 steps 10 to 14. (M1)
4. Re-derive every `main.py` and `batch_writer.py` anchor at a named commit; record the commit in the
   document; correct `add()` specifically. (B4, M2)
5. Rewrite A-D28 so the rename covers all six `batch_writer_task` sites, or keeps the name; add the
   `recorder_enabled=True` startup test. (B3)
6. Mark the eleven-row note at `:1157` superseded by twelve. (M4)
7. Take the recommendation in O1 and O3, write both into the decision table, and delete the passages
   that state the opposite outcome as already decided. (3.3)
8. Re-order A3 to 5, 8, 9 and block step 8 on O2. (M3)
9. Leave O2 open, and present all four repair options as options. (B5)

Items 1 to 3 and 6 are edits to single lines. Item 9 is the operator's, and until it is answered A3
steps 5, 8 and 9 do not start.

---

## 4. Delta consolidation: what the leg B of record adds

Written 2026-08-15 by the main session after discovering that section 3 had consolidated the wrong
Codex run. Section 3 is not withdrawn: it is correct about everything it covers, rev 5 already
applied its nine-item fix list, and nothing in it is contradicted here. This section covers only the
**delta**, meaning section 2A's seven findings checked one by one against **rev 5 as it stands**,
not against rev 4. Three of them were never consolidated and are live; two more come from section
2A's open questions and are also live.

Every finding below was verified against the file before it was written here, by the same standard
section 1 used and section 2 did not get.

### 4.1 The map, seven findings against rev 5

| 2A finding | Severity | Maps to | State against rev 5 |
|---|---|---|---|
| 1. Part C contradictory effort and reviewer routing | BLOCKER, released | **§3.2 B2** | ✅ **Closed.** Rev 5's banner (`:1441-1442`) states exactly 2A's prescribed mapping: `xhigh` for C1, C2, C3; `high` for C0's baseline and C3 step 14. Two runs converged on the same fix independently |
| 2. O2's four-part repair does not pass | BLOCKER, contested | **§3.2 B5** | 🛑 **Open, unchanged, and it is still the operator's.** Rev 5 records four options and picks none. 2A adds one confirmation section 2 lacked: it names the caller, `scripts/test_migrations_timescale.ps1:350`, `Assert-0022Reverted`, verified present at that line |
| 3. A-D28 omits the sampler task from shutdown ownership | BLOCKER, contested | **nothing. NEW** | 🛑 **LIVE. Confirmed. This is B6 below** |
| 4. O3 open in one place and decided in two others | MAJOR, contested | partially §3.3 | 🛑 **LIVE against rev 5, and rev 5 made it worse rather than better. M6 below** |
| 5. O1 heading says nobody owns the renderer | MINOR, contested | **nothing. NEW** | 🛑 **LIVE. m1 below** |
| 6. Gate 2 provenance count does not add up | MINOR, released | **nothing. NEW** | 🛑 **LIVE. m2 below** |
| 7. A-D28 anchors nine lines stale | MINOR, released | **§3.2 B4, §3.4 M2** | ✅ **Closed.** Rev 5 re-derives every anchor at a named commit |

Both runs also independently confirmed the same thing about the design, which is the finding that
matters most and now has four votes behind it rather than three: **rev 4's answer to gate 3's
blocker 2 is correct**, `flush_once()` is reached from nowhere but `run()`, and the failure mode is
zero persisted rows from the first second rather than drops past 50,000.

### 4.2 B6. The sampler task is a producer and the shutdown does not own it

**CONFIRMED, blocker, contested scope.** This is the one finding in this gate that neither leg A nor
Codex run 1 reached, and it is the more interesting half of A-D28's subject rather than a footnote
to it.

*What the plan says.* A4 step 2 (`tasks/book-persistence-plan.md:2467-2469`) reads "Construct and
start the `ColumnSampler` task when `heatmap_store_enabled and postgres_ready and feed_mode ==
NATS`, binding its `emit` to `heatmap_writer.add("heatmap_columns", row)`". A4 then enumerates
**four** lifecycle sites (`:2472-2496`) and every one of them is the *writer*: the task, the
done-callback, the shutdown, the metrics. The sampler task is created and then never mentioned
again. Nothing binds it to a name that shutdown can see, nothing cancels it, nothing awaits it.

*Why that is a defect and not a tidiness point, verified in the code.* `src/booksmart/main.py`
already has a settled convention for exactly this, and A4 breaks it. Lines `:6206-6220` cancel
**every** producer task, thirteen of them, including the optional ones behind `if recorder_task:`
and `if options_stream_task:`. Only after that, at `:6226-6234`, does the writer stop and get
awaited with a 5-second timeout. The ordering is the whole design: producers stop, then the writer
performs its final flush, so the flush is the last thing that touches the queue.

A sampler task that is never cancelled keeps running through `writer.stop()`. Its `emit` is bound
straight to `writer.add(...)`, so it can enqueue a row after `run()` has performed its final
`flush_once()` and returned. That row is lost silently, and this is not confined to the exotic
configuration: it is true in heatmap-only mode and in recorder-plus-heatmap mode, because A4's own
`test_both_writers_are_the_same_object_when_both_enabled` (`:2441`) makes both modes share one
writer. 2A's verdict line, "A-D28 still permits shutdown tail loss in both supported writer
configurations", is exact.

*Why rev 5's new test does not catch it.* A4's `test_rows_reach_the_database_in_heatmap_only_mode`
(`:2445-2453`) does assert that the tail is flushed at shutdown, but it "hand[s] the sampler's
`emit` one row" itself. It never starts the sampler task, so it cannot observe the race between a
live sampler and a stopping writer. The test is right about what it tests and blind to this.

*The fix, taken under the standing autonomy ruling and recorded as **A-D32**.* A4 gains a **fifth**
lifecycle site: bind the sampler task to a name, and cancel-and-await it immediately before the
`if writer:` block, so the guarantee is structural rather than incidental. Following the repo
convention exactly would be a bare `.cancel()` alongside the other twelve, which works today only
because two awaits sit between `:6220` and `:6226` and give the loop a chance to process the
cancellation. That is a property of unrelated lines and it must not be what a persistence guarantee
rests on, so A-D32 awaits. The red test is a shutdown-ordering test with the sampler actually
running.

### 4.3 M6. O3 is decided and two sections still print the old answer

**CONFIRMED, major, and it is a finding against rev 5, not rev 4.** 2A raised this against rev 4,
where O3 was open while `:1460` and `:2774` had already chosen option 2. Rev 5 closed O3 the *other*
way, as **A-D30, option 1: A4 step 5 is gated on C2 passing** (`:434`), and did not touch either
section. So rev 4 was internally consistent in substance and inconsistent in form, and rev 5 is now
inconsistent in substance:

- `:1594` "**What Part A does if the gate fails.** A still proceeds."
- `:2937` "**The consequence is the important part: a failed C2 gate does not stop A.**"

A-D30 says A1 to A3 and A4 steps 1 to 4 proceed regardless and **A4 step 5, the turn-on, waits**.
Both sentences above are true of the build and false of the activation, and neither says which it
means. Rev 6 qualifies both in place. This is the exact failure mode the plan's own B4 finding was
about, one revision later and in prose rather than in anchors: a decision changed in one place and
the places that restate it were not swept.

### 4.4 The four confirmed minors

- **m1. O1's heading is stale.** `:223` still reads "### O1. Nobody owns the renderer that draws the
  stored columns", while rev 5 settled ownership as A-D31 and wrote the operative half into
  `docs/heatmap-poc-plan.md` as D24. What survives as operator-forced is the *timing* of POC Phase 3
  and its ingestion seam, not ownership. Rename the heading and sweep the header summary and the
  schedule language for "ownership".
- **m2. The gate 2 provenance count does not add up, and the error is inherited.** `:50-51` and
  `:79-81` both report 34 surviving findings and then break them down as 7 blockers, 16 majors and
  10 minors, which is 33. The gate 2 report says the same thing in its own voice
  (`docs/book-persistence-plan-council-2-review.md:1717` "Seven blockers, sixteen majors, ten
  minors", `:1725` "Eight of the thirty-four findings"), so the plan is faithfully copying an
  arithmetic error rather than making one. Rev 6 does not silently pick a number: it prints both and
  names the discrepancy, because the gate 2 final set would have to be recounted to know which half
  is wrong, and a provenance line is not worth a recount that could itself be wrong.
- **m3, from 2A's first open question. A4 never says the two names start as `None`.** A4 step 2
  (`:2463-2466`) widens the construction condition and assigns `writer`, `batch_writer` and
  `heatmap_writer` inside it, but the implementation text never states that all three are initialised
  to `None` ahead of the condition. `test_batch_writer_is_none_when_recorder_disabled` may force it
  by accident; the text should say it.
- **m4, from 2A's second open question. The Part C banner names a reviewer for only half its
  mapping.** `:1441-1442` gives `opus-reviewer` for the `xhigh` phases and leaves C0's baseline and
  C3 step 14 with an effort and no reviewer. The plan's own convention answers it everywhere else
  (`:759`, `:763`, `:779`: `high` pairs with `opus-phase-reviewer`), so rev 6 states it rather than
  leaving it to be inferred.

### 4.5 What this does to the gate verdict

**Nothing, and that is worth saying plainly.** Both Codex runs and leg A returned NEEDS-FIXES on the
released scope and REJECT on the contested scope. Section 3's consolidated verdict was the same.
Section 2A's is the same. The delta does not move a verdict; it moves the fix list, by one blocker,
one major and four minors, all of them in rev 5 rather than rev 4.

What it does move is the **release state of A4**. A4 was already CONTESTED and unstartable, so B6
blocks nothing that was not already blocked, and schedule row 1 stays blocked by nothing. The
practical cost of the recovery error is therefore one revision of the plan, not a schedule slip.

### 4.6 The recovery error itself, recorded because the method is reusable and the failure is too

Section 2's provenance argued from a 92-second gap: leg A was written at 08:09:41, the 08:11:13
rollout began 92 seconds later, therefore that rollout is leg B. The inference was sound and the
premise was never checked. There were two rollouts that day, the second at 08:40:00, and the agent
had written its own output to `.codex-leg-b.txt` in the repo root at 08:48 where a `git status`
would show it. I ran `git status` at the end of the session and that is how this was caught, which
means the correction was luck of ordering rather than method.

The rule this yields is narrow and mechanical: **when recovering a killed agent's output, look for
what the agent wrote before reconstructing what it received.** An agent's own saved artifact
outranks anything recovered from a provider's session store, because the store records every
attempt and the artifact records the one the agent chose. Checking cost one `git status`; skipping
it cost a wrong consolidation that had already been acted on across four commits.

