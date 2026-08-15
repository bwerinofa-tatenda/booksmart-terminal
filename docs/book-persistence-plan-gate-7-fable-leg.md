# Gate 7, Fable leg (independent adversarial review)

STATUS: COMPLETE
LAST UPDATED: 2026-08-15
PIN: HEAD `149a364`; `tasks/book-persistence-plan.md` frozen since `d19e826`. `src/booksmart/main.py`
is unchanged between `0fd04f9` (the verification pass's pin) and HEAD, so its line anchors carry.
LEG: single-model (Fable, max effort). The Codex leg was NOT dispatched, per the calling session's
instruction (the provider lost the prior job's thread; it reported `running` for an hour on nothing).
This report is one leg of a council, degraded to a single model, and must be read as such.

## 1. VERDICT

FIX-FIRST. **A3, A4, A5, A6 and A7 stay CONTESTED.** One blocker survives rev 8: the A3 release
banner still names "gate 5" as its pending release condition (plan `:3003-3004`), so the G6-1 sweep
rev 8 claims as grep-verified is incomplete, and by A-D33's own rule a gate that finds this cannot
be the releasing gate. Single-model review (Fable only; Codex not dispatched).

## 2. CULL

**15 raw -> 8 verified -> 6 refuted -> 1 folded.** The 8 verified are reported as 7 findings (the
two B6 mutation gaps share one entry; the STATUS-field sweep claim is folded into the blocker as
blast radius). Refuted, with the refuting fact:

- "A4 step 9" in the OQ3 bullet is a dangling reference: REFUTED. `:1006-1007` names the
  rebuilt-table row at `:1439`, which is rev 2's own numbering and says "moved into A3" itself.
- A-D34's "thirteen downgrade bodies" is stale-prone: REFUTED. The cell self-dates by endpoints
  ("`0034` through `0022`"), and the OQ3-closing bullet at `:998-1008` dates it explicitly and
  forbids asserting on the count.
- A4 step 2's WARNING-log condition was narrowed from complement-of-guard to flag-false-only:
  REFUTED. A-D20's cell rules the warn fires when the flag is off; rev 8 aligned step text with the
  standing decision, and current `main.py:1850-1862` has no else-log at all, so nothing regressed.
- Schedule rows 9a/10/11/12 referents collide with step numbers: REFUTED. Row 9a's cell states
  every other referent in the column is a schedule row, and A5 has 3 steps, A6 has 2, A7 has 3, so
  no bare number is ambiguous in context.
- G6-9's `:345` anchor and OQ1's script facts are wrong: REFUTED. Measured against
  `scripts/test_migrations_timescale.ps1`: the first `Assert-0022Applied` call is exactly `:345`,
  the throw is exactly `:219`, the idempotence block is exactly `:348-372`, and `:351-356` holds
  exactly six `Assert-001x` calls each commented "survives a 0022-only rollback".
- Rev 8 header miscounts gate 6's majors and minors: REFUTED for the header. `:33` says "Four
  majors and five minors", which matches the gate 6 report exactly (G6-4..G6-7 majors, G6-8..G6-12
  minors). The miscount is real only in LAST UPDATED (finding 2).

## 3. FINDINGS

**[BLOCKER] tasks/book-persistence-plan.md:3003-3004** (the A3 RELEASE banner): the live release
sentence still reads "**It ships after gate 5 passes it** (A-D33)".
-> Why it is wrong: this is a gate NUMBER in a release position, the exact class gate 6 blocker
G6-1 required swept and the class A-D33 itself defines as a defect ("any surviving gate number in a
release position is a defect"). It is not narrative: gates 5 and 6 have both run, neither passed
this scope, and a reader who checks "did gate 5 run" gets yes, on the phase whose step 8 is the
irreversible `0035` migration against the live Timescale volume. Worse, `:2767-2768@531d03b` (this
banner) is one of the two sites G6-1 QUOTED, so the sweep missed a site it was handed. The
mechanism of the miss is visible in the text: "gate 5" ends `:3003` and "passes it" begins `:3004`,
so any single-line grep for the phrase returns nothing. My own multiline sweep (`rg -U`) over the
whole plan finds exactly one other gate-number-near-release-verb site, `:2586` "released by gate 3
and gate 4", which is past-tense narrative and exempt; this banner is the only survivor.
-> Blast radius, all four now false as written: the rev 8 header's claim that surviving gate
numbers are only past-tense narrative; the STATUS field `:227-228` "every sweep is verified by grep
rather than asserted"; A-D33's cell `:2582` "No other site in this document names a gate NUMBER as
a pending release condition"; and the verification pass's "G6-1: SWEEP CONFIRMED COMPLETE".
-> Fix: rewrite the banner sentence to the pointer form the schedule table already uses ("it ships
after the releasing gate A-D33 names passes it"), and re-run the sweep with a multiline tool
(`rg -U`) so a phrase wrapped across a line break cannot hide again.

**[minor] tasks/book-persistence-plan.md:35-36 and :526-527** (rev 8 header and LAST UPDATED):
both say G6-5 and G6-6 land "in the A3 banner and in schedule row 2"; LAST UPDATED adds "and six
minors".
-> Why it is wrong: gate 6's report defines G6-5 as A3 step 7's stale `tests/test_monitoring.py`
anchor (`:2883@531d03b`) and G6-6 as O3's uncorrected blast-radius section (`:895@531d03b`). The A3
banner belongs to G6-1's site list and schedule row 2 is G6-10. And gate 6 had five minors
(G6-8..G6-12); "six minors", with G6-1..G6-6 enumerated beside it, silently demotes G6-7 (the
collision-set major) to a minor. The header (`:33` "Four majors and five minors") and LAST UPDATED
("six minors") also now disagree with each other. The header is the map a future reader uses to
audit the sweep; a wrong map defeats the applied-versus-annotated audit this gate runs.
-> Fix: correct the attribution sentence in both places to name G6-5 = A3 step 7 anchor and
G6-6 = O3, attribute the banner and row 2 to G6-1/G6-2 and G6-10, and make the minor count five.

**[minor] tasks/book-persistence-plan.md:288-289** (GATE block): "23 raw -> 12 verified -> 11
refuted, which is a 48% survival rate".
-> Why it is wrong: 12/23 is 52.2%. 48% is the refuted share (11/23 = 47.8%) mislabeled as
survival.
-> Fix: "52%", or drop the percentage; the three counts carry the information.

**[minor] tasks/book-persistence-plan.md:2581** (A-D32's cell): "Reversibility high, ten lines
across two sites", followed by an enumeration of three sites (eight lines at the shutdown site, one
`add_done_callback` at the task-creation site, one `sampler_task = None` initialisation).
-> Why it is wrong: the sentence contradicts its own enumeration one clause later. This is the
same shape G6-12 was raised against ("four lines" no longer describing the change); the repair
introduced a fresh internal miscount.
-> Fix: "ten lines across three sites".

**[minor] tasks/book-persistence-plan.md:3007 versus :230 and :262-263**: the A3 banner note says
"the current number is in the STATUS block's NEXT field and deliberately nowhere else", while the
STATUS field (`:230`) says "the next action is GATE 7" and the RELEASE field (`:262-263`) says "The
next one is gate 7 on rev 8; if gate 7 also finds something... gate 8 becomes the one".
-> Why it is wrong: the exclusivity claim is false as written; three sibling fields carry the
number. The stakes are low because all three live in the same always-updated block, but the G6-1
remedy's point was one self-updating pointer plus exactly one live number, and two extra copies
re-create the divergence class (update NEXT, forget RELEASE, and the block disagrees with itself).
-> Fix: either reword STATUS and RELEASE to the pointer form, or amend `:3007` to claim the STATUS
block rather than the NEXT field.

**[minor] tasks/book-persistence-plan.md:3103-3105** (A3 step 5, the comment-repair bullet):
"nothing between `:220` and `:372` has ever been observed to run: the harness has never got past
its first throw at `:219` at head `0034`".
-> Why it is wrong: the sentence contradicts itself. The throw at `:219` is inside
`Assert-0022Applied`'s body (`:217-236`), whose first call is `:345`; any run that reaches that
throw has already executed and PASSED `:252-:344`, which is the whole head-side leg: container
setup, `upgrade head` (`:286`), the hypertable and policy checks (`:289-305`), the
`booksmart_data` table check (`:307-314`), and the seven head-side assert calls (`:317-:341`,
`Assert-0015Objects` through `Assert-0021Applied`; I verified `Assert-0021Applied` checks only
that `user_settings` exists, so it passes at head `0034` and `:219` really is the first throw).
The true unexercised region is `:220-:236`, `:238-:250` and `:346-:372`. The bullet's conclusion
survives, because the six comments at `:351-356` sit inside `:346-:372`; the stated boundary
teaches a reader that the head-side leg is unexercised text, which it is not.
-> Fix: restate the region as "`:346-:372`, plus the bodies of `Assert-0022Applied` past `:219`
and `Assert-0022Reverted`".

**[minor] tasks/book-persistence-plan.md:3346-3355 and :3418-3468** (A4 step 2): B6's mutation set
leaves two guards of the step's own shutdown snippet unpinned.
-> (a) The `timeout=5.0` bound: a mutant replacing `asyncio.wait_for(sampler_task, timeout=5.0)`
with a bare `await sampler_task` passes both specified arms, because the fixture's sampler double
always finishes once released, so the bound that gate 5 F2's second half added has no red test and
a shutdown that can hang forever is green.
-> (b) The sampler's `add_done_callback`: the writer's callback has a red test (the sixth), the
sampler's has none, so a mutant deleting the attach at the `:5783-5789` site survives and a sampler
crash goes unlogged.
-> Why it matters: pin-the-defect binds on this repo ("every guard gets a mutation"), and A4 step 5
is the live path.
-> Fix: a third arm whose sampler double swallows `CancelledError` and never returns, asserting
shutdown completes; and a crash arm asserting the sampler's crash log fires. Plan-completeness
findings, not code bugs; nothing here reopens the B6 determinism question, which I traced and
which holds (see section 6).

## 4. CHALLENGES TO THE AUTHOR'S VERIFICATION PASS

The pass is `docs/book-persistence-plan-gate-7-review.md`, run at `0fd04f9` by the session that
wrote rev 8, so it is self-review. Two of its conclusions do not survive contact with the source;
the rest held up under attempted refutation.

1. **"G6-1: SWEEP CONFIRMED COMPLETE" is wrong.** The surviving site `:3003-3004` is one of the two
   sites gate 6 quoted when it raised G6-1. The pass verified the replacement pattern at the sites
   rev 8 edited rather than re-running the sweep over the whole document; one multiline grep finds
   the survivor.
2. **Its OQ1 confirmation endorses a conclusion its own evidence refutes.** At `:203-204` it says
   "The plan's supporting claim that the region is unexercised is also right: `Assert-0022Applied`
   throws at `:219` on `if ($revision[0] -ne '0022')`, and head is `0034`." Both cited facts are
   true; I verified them. The conclusion does not follow, because the throw at `:219` first fires
   from the call at `:345`, which entails `:252-:344` executed and passed. The pass repeated the
   plan's reasoning without distinguishing the definition site from the call site.
3. **What held up** (each attacked, none broke): the refutation of "`if writer:`" via A-D28's
   rename; the refutation of the `:6226-6232` versus `:6226-6234` anchor; every `main.py` anchor it
   cites (`:1850-1852`, `:5741`, `:5783-5789`, the shutdown block `:6188-6245`, 31 `create_task`
   against `add_done_callback` at exactly `main.py:5741`, `main.py:5787` and `news/calendar.py:688`);
   the thirteen downgrade bodies (exactly thirteen revision files above `0021`, `0022..0034`, no
   gaps, no `0035` yet); the six `Assert-001x` calls at `:351-356` with the quoted comment; and
   `tests/test_monitoring.py:1242` holding `assert len(size_keys) == 8`.

## 5. OPEN QUESTIONS

1. Whether the migration harness ever ran green end to end at head `0022`, before `0023` landed. If
   it did, `:346-:372` was exercised then, and the plan's "has EVER been observed to run" is wrong
   historically as well as regionally. Nothing in the tree records a run either way; the finding on
   `:3103-3105` stands on the internal contradiction alone and does not depend on this.

## 6. WHAT I VERIFIED

- **Pin**: HEAD `149a364`; plan untouched since `d19e826`; `git log 0fd04f9..149a364 -- src/booksmart/main.py`
  returns nothing, so the verification pass's anchors carry to HEAD.
- **The rev 8 delta first**: `git diff 531d03b..HEAD` read in full (716 lines).
- **Plan regions read whole**: header `:28-49`, STATUS/RELEASE/GATE block `:225-289`, LAST UPDATED
  `:509-535`, OQ3 bullet `:985-1012`, rebuilt-table rows `:1138-1145`, A-D32/A-D33/A-D34
  `:2581-2610`, effort bullet `:2361-2376`, A3 banner and note `:3001-3007`, A3 step 5
  `:3059-3112`, A4 step 2 complete `:3246-3494` including the B6 fixture `:3418-3468`, A5/A6/A7
  banners `:3564-3687`, collision set `:3903/:3983`, schedule table `:3944-3979`.
- **Composition**: 21 schedule rows, 9 released plus 12 contested; no released row depends on a
  contested one; the dependency graph is acyclic; the C3 mutex is enforced transitively
  (7w <- 7 <- 6b <- 4); row referents unambiguous. A5/A6/A7 banners carry no gate number.
- **B6 determinism, traced under asyncio FIFO ready-queue semantics**: correct code passes
  deterministically; mutant 1 (cancel removed) fails on the missing final row; mutant 2 (await
  dropped) fails deterministically because the sampler's post-cancel add lands after the writer's
  `run_returned` marker; the rev 8 pin of the fake writer's `run()` to the parking form
  (`:3457-3464`) is load-bearing, exactly as the plan claims. Both specified arms kill; the two
  guards in finding 7 are the ones without arms.
- **Sources measured**: `main.py:1692`, `:1840-1912`, `:5688-5795`, `:6188-6245` (19 unconditional
  cancels, 3 conditional, the `batch_writer` block at `:6226-6234`); `scripts/test_migrations_timescale.ps1`
  read in full, structure as stated in finding 6; `alembic/versions/` listed (exactly `0022`..`0034`
  above `0021`, thirteen files, no gaps); `tests/test_monitoring.py:1238-1242`;
  `monitoring/service.py:271-280` (`_HYPERTABLE_SIZE_TABLES`, exactly eight entries, matching the
  cell at `:1144` and its retired `:1204-1208` annotation, which survives only as history).
- **The 0023-0034 ALTER spot-check the plan claims at `:3101-3102`**: grepped all twelve files for
  every object the six `Assert-001x` functions assert (indexes, columns, retention and compression
  jobs, dropped tables). Only `0034` touches an asserted table, adding and dropping
  `svi_metrics.composition_buy_pct`, and `Assert-0016Objects` checks only that table's retention
  policy. The plan's "found nothing that would falsify them" holds.
- **My own sweep of the blocker class**: `rg -n -U` over the plan for gate numbers adjacent to
  release verbs (ships, passes, released by) returns exactly `:2586` (past tense, exempt) and
  `:3003` (the blocker). 310 lines mention "gate n"; only these two sit in a release position.
- **Not checked**: A4 steps 3-4 source anchors (`docker-compose.yml:2/:65/:104`,
  `scripts/deploy.ps1:477-559`), which are outside the rev 8 delta and the dispatch's attention
  list; the gate 5 report's own F-numbering beyond what the plan cites; and no test suite was run,
  because this review changes no code and the subject is a frozen document.
