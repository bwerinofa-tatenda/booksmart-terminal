# D548: reject the geometry when the min-T1 floor binds

Implements the ruling already recorded in `docs/work-inventory.md` **D548**: option **(b)**
reject the geometry, with option **(a)**'s achieved-multiple label in the same change, and
with **D545**'s rejected-cohort recording in the same change because a suppression with no
record cannot be reviewed afterwards.

Nothing here is a new decision. The design is locked by D548's GATE column; what follows is
the implementation, its premises, and the two premise corrections the implementation turned up.

---

## STATUS

**STATUS:** IMPLEMENTATION COMPLETE, 6 of 6, **and the first council leg's fixes are ALL
committed: 7a, 7b, 7c and 7d close its F1 to F9.** The operator ruled F9 and authorised a second
leg in one message. ✅ **That second leg has RETURNED, `SOUND-WITH-FIXES` with 0 blockers, and all
eight of its findings carry a disposition at item 0a:** F1, F3 and F4 are closed by a peer session,
F7 is covered by the F9 ruling, and F8 needs nothing. ✅ **All three that were mine are closed: F2
on a mutation run with no new test, F6 on one new arm at `9a364bd0`, and F5 red at `a466d77b` then
green at `662dfd07`.** ✅ **Full gates: `7927 passed` and ruff clean, and the run's 10 failures
are a peer's red-first commit landing mid-run, traced in NEXT.** ✅ **The D548 row carries all of
it.** ~~The deploy is the only thing that makes any of it real~~ ✅ **DEPLOYED 2026-09-12 by a peer
session**, and the forward gates have had their first post-deploy run. Already pushed by a peer's
push before the review returned, so
every fix landed as a follow-up commit on `main` rather than as a fix before a push.
**LAST UPDATED:** 2026-09-14

✅ **THE DEPLOY LANDED 2026-09-12T19:14Z.** Image `booksmart-booksmart` built `19:14:21Z`, all six
product containers recreated `19:14:38Z` to `19:14:58Z`, live `alembic_version` `0046`, and
`git log --since=<image>` over the Dockerfile-derived path set returns **0 commits**, so `src/` is
level with what is running. The decisive check is the identifier inside the container rather than
the image date: `grep -c` over the running GC container now reads `emission.py:1`,
`ai/orchestrator.py:5`, `telegram/formatters.py:1` against `0 0 0` before, and those match host
`HEAD`. **D548 is live.**

⚠️ **The forward gates RAN on 2026-09-12T19:26Z and THREE OF THEM CANNOT ANSWER YET. Do not read
their zeros.** `scripts/sql/d548_forward_gates.sql`, whole file, against the live database.

| gate | result | informative? |
| --- | --- | --- |
| 0, the trip-wire | `gated_on_gc 0`, `decided_any_product 0`, `h4_failed_at_all 3`, `h4_passed 382`, `attempts_all_time 19702` | **NO** |
| 1, D544's null | all 87 / suppressed 83 / clean 60, `z` -1.80, -1.85, -1.67 | partly, cohort frozen by the deploy |
| 2, clustering | 27 floored over 9 days, NQ 22 of them | frozen by the deploy, as its own 2b note predicted |
| 2b, the continuation | 0 rows | **NO** |
| 3, cap versus floor | GC LOW 6, band still **empty**, 38.0 to 115.0 ticks; MEDIUM 15 with 4 under the floor | yes, and unchanged from 2026-09-10 |
| 4, published versus recorded tier | GC enforce 82 rows, `cap_moved` 10, `tier_diverged` **0**; ES shadow `tier_diverged` 4 | yes |

🔑 **What the healthy case returns for gates 0 and 2b today is exactly the zero they returned**, so
the refuting query is stated here rather than left for a later reader to think of:
`select count(*) filter (where created_at >= '2026-09-12T19:14:39Z') ... from
booksmart_data.signal_attempts` returns **0 attempts since the deploy**, `max(created_at)` is
`2026-09-11 20:50Z`, and **2026-09-12 is a Saturday**. There has been no tape since the image was
built. A zero from a gate whose predicate has not yet been given a single attempt to judge is not
evidence that the floor does not fire; it is the market being shut. **The first informative run is
after the tape reopens**, and gate 0's first non-zero is still the first evidence the check
executes at all.

✅ **Gate 4 is the one that says something now, and it says the F3 divergence is absent while the
expression still discriminates.** GC enforce carries `tier_diverged` 0 over 82 rows with
`cap_moved` 10, so the path was warm rather than cold, and the ES shadow control carries 4. Both
figures are identical to the 2026-09-10 baseline, which is consistent with GC having emitted
nothing new: gate 3's GC population is still 6 LOW and 15 MEDIUM, and the last signal of any
product is `2026-09-11 13:11Z`.

⚠️ **Second post-deploy run, 2026-09-14T00:02Z, two hours into the Sunday open, and the gates
STILL cannot answer.** The refuting query went first and read `attempts_since_deploy 39`, last
`2026-09-14 00:00:00Z`, so the tape is back. The whole file then returned the 2026-09-12 figures
unchanged except `attempts_all_time`, which moved from 19,702 to **19,741**: gate 0 `gated_on_gc 0`,
`decided_any_product 0`, `h4_failed_at_all 3`, **`h4_passed 382`**; gate 2b 0 rows; gate 3 GC LOW 6
and MEDIUM 15 with 4 under the floor; gate 4 GC enforce `cap_moved` 10 and `tier_diverged` 0, ES
shadow 4. No signal of any product since the deploy (`signals.generated_at`).

🔑 **`h4_passed` not moving is what makes the zeros unreadable: none of the 39 reached H4 at all.**
Measured by grouping the 39 on `outcome` and `failed_gate`: 36 are `NO_SIGNAL` / `MECH_WAIT`, 12 per
product, and 3 are the `SKIPPED` / `NO_CURRENT_SPECIALIST_BIAS` row each product writes at 22:00:00Z.
All 39 carry a null `decision_json`, so no geometry was built for the floor to judge. **The healthy
case returns the same thing:** from 2026-09-01 to the deploy, 87.5% of 3,031 attempts were
`MECH_WAIT` against 92.3% here, and 98 of them (3.23%) carried an H4 verdict, which predicts about
1.3 in 39. Seeing none is ordinary. Per product that base rate is GC 3.1, ES 2.8 and NQ 6.4 H4
verdicts per trading day over 8 days, so **a readable gate 0 needs about one full session, not
hours**. That per-day figure is an estimate from the pre-deploy tape, not a measurement of the
post-deploy one.

**DONE**
- Step 1, the prefactor, `4db1a4e6`, committed in the same commit as this file. `_geometry_fails` returns
  `str | None` instead of `bool`; every former `True` returns the literal `"H4_GEOMETRY"` and
  every former `False` returns `None`, and the caller writes whatever came back rather than a
  hard-coded string. ✅ **Behaviour-preserving, and shown so before any conclusion is drawn from
  the test diff**: the mapping is total, the reason constant is unchanged, and the 60 green tests
  include four asserting `primary_reason == "H4_GEOMETRY"` across three distinct failure branches
  (LONG direction, SHORT direction, SHORT monotonicity) plus the sub-tick arm.
  ✅ **RESILIENCE MEASURED, and this is the second axis of D497:** `git diff --numstat` named
  **no path under `tests/`**. The H4 tests assert on `decision.primary_reason` and
  `decision.gates`, which is the seam the caller observes, so restructuring the predicate under
  them moved nothing. This seam is not a change detector.
- **Step 1b, a SECOND prefactor, `a7225054`.** `EmissionInputs` gains `min_t1_ticks: int = 0`
  and nothing reads it. Split out of the red step deliberately, because without it every new
  test would die in the constructor with a `TypeError`, and a `TypeError` in git history is not
  evidence about a gate that does not exist yet. Behaviour-preserving and shown so: 499 passed
  in `tests/signals`, ruff clean, and `git diff --numstat` again named **no path under `tests/`**,
  so no test was pinned to the old field set.
- **Step 2, red, `75633a46`.** Six arms, committed alone. Four failed on their own assertions,
  which was read before committing: `'PASS' == 'FAIL'` on the gate, `KeyError: 'entry'` on the
  snapshot, and `KeyError: 'achieved_r'` twice. Not one died on an import or a constructor.
  ⚠️ **Two of the six were GREEN at the red commit and that is recorded rather than papered
  over.** A gate that does not exist cannot fail open or misplace its boundary, so
  `test_h4_passes_when_risk_is_exactly_the_floor` and
  `test_h4_floor_is_inert_when_the_product_declares_no_minimum` are mutation killers for the
  code step 3 writes, not red-first evidence. Step 4 is what earns them.

- **Step 3, green, `f0f24a5a`.** All five edits in one commit over six paths. Verified before
  committing: `7826 passed, 1 skipped, 26 deselected` on the full suite at exit 0, and
  `ruff check --no-cache src scripts tests` clean. The seven failures the first full run
  returned are all in that count; see the fixture note below.
  ⚠️ **Three fixture files were widened in the same commit and that is a BEHAVIOUR-driven test
  edit, not change-detector evidence.** `test_emission_wiring.py` (5 failures),
  `test_construction_wiring.py` (1) and `test_llm_slot_budget.py` (1) all put `value_area_low`
  three ticks under the 3372.5 entry, so each built a five-tick GC stop against a thirty-tick
  floor: every one of them was silently exercising the exact defect D548 names, and all seven
  logged `primary=H4_RISK_UNDER_MIN_T1`. They now carry `3369.0`, a 37-tick stop. D497 only
  reads a test edit as change-detector evidence once a PREFACTOR has been shown
  behaviour-preserving; this is the green step, where an assert moving because behaviour moved
  is the expected thing.

- **Step 4, mutate, `c6b9eef3`.** Seven mutants applied, killed and reverted. **No survivors.**
  Harness at `<scratchpad>/d548_mutate.py`, which refuses a mutant whose target is not present
  exactly once, so a silent no-op cannot be read as a pass. That guard earned itself on the
  first run: all seven patterns matched **0** times, because the files are CRLF on disk and the
  patterns were written with `\n`. Every mutant would have been reported as a survivor.

  | mutant | verdict | killed by |
  |---|---|---|
  | M1 `abs(entry - stop)` to `entry - stop` | killed | 5, three of them pre-existing |
  | M2 floor comparison `<` to `<=` | killed | 1, `test_h4_passes_when_risk_is_exactly_the_floor` |
  | M3 reason code to `H4_GEOMETRY` | killed | 3, including the adapter arm |
  | M4 `min_t1_ticks * tick` to `min_t1_ticks` | killed | 9 |
  | M5 `"entry"` dropped from `_SNAPSHOT_FIELDS` | killed | 2 |
  | M6 `achieved_r` echoes `multiple` | killed | 1, `test_a_floored_target_records_the_multiple_it_actually_achieved` |
  | M7 adapter passes `min_t1_ticks=0` | killed | 1, `test_enforce_gates_a_floored_ladder_through_the_real_adapter` |

  ⛔ **One of the two DERIVED survivors was not a survivor, and the control is what said so.**
  Re-run with step 4's three new arms deselected (`<scratchpad>/d548_control.py`), so the
  verdict is the one the suite would have returned at `f0f24a5a`: **M7 survived** exactly as
  derived, and **M1 already died** to `test_marginal_below_floor_blocks`,
  `test_h2_short_stop_breached` and `test_transition_align_crosses_the_floor`. The derivation
  missed that the `abs` is shared with the sub-tick check one line above it, which pre-existing
  SHORT tests already cover. The two SHORT arms stay, because they pin the floor gate's own
  SHORT behaviour, which nothing else reaches, and one of them is a killer for M3. But they
  closed nothing, and a mutation report that had skipped the control would have claimed they
  did.

- **Step 5, recompute, measured 2026-09-10.** ✅ **The three queries a forward gate has to re-run
  are at `scripts/sql/d548_forward_gates.sql`, tracked, alongside a fourth that says whether the
  gate has fired at all yet.** They were written at a psql prompt and would otherwise have died
  with this session's scratchpad, which is the shape `tasks/lessons.md` 2026-09-09 warns about:
  ad-hoc SQL sits outside every guard the codebase has. Verified end to end against production
  and it reproduces every figure below. ⚠️ **The sample has MOVED since the plan was written: 75
  post-sprint non-`EP` signals now, not 70, and 22 floored, not 18** (ES 1, GC 4, NQ 17).
  D544's row already warns that this table is live; it is.

  **D544's null, against the ladder as it will stand.** Observed hits are `TARGET_HIT` with
  `target_index >= 1` joined on `(signal_code, instrument)`, per D544's own correction.

  | population | n | observed | mean k | expected | sd | z |
  |---|---|---|---|---|---|---|
  | all, as emitted today | 75 | 17 | 2.49 | 23.36 | 3.98 | -1.60 |
  | after D548 (b), GC floored suppressed | 71 | 16 | 2.37 | 22.40 | 3.89 | -1.64 |
  | clean cohort only, for reference | 53 | 13 | 1.99 | 17.75 | 3.44 | -1.38 |

  🔑 **The recompute does not move D544's conclusion, and the reason is P3.** The null shifts
  from z = -1.60 to z = -1.64, because only 4 of the 22 floored signals sit on the one product
  whose emission decision is `enforce`. No edge is demonstrated and no significant shortfall
  either, exactly as the row says. The third line is what the null would become if enforce were
  turned on for all three, and even that is only z = -1.38.

  **What (b) actually takes off the tape**, so the suppression is legible: **4 GC signals, all
  declaring MEDIUM**, risk 0.30 to 2.80 points, of which **1 reached TP2**. That last number is
  the honest cost of the change and it belongs in the row.

  **The counter-argument's clustering check re-runs the same way**, on a sample that has grown:
  floored signals still arrive in day-clusters rather than independently. 2026-09-04 carries 10
  (GC 3 of 9, NQ 7 of 7), 2026-09-10 carries 4 of 5 NQ, and 2026-09-08 3 of 6 NQ. Nothing here
  reopens (b); the shape that produced the spurious z is still the shape.

- **Step 5's plan edits, `3bd2e2a1`.** ⚠️ **The file carried mojibake when this step was
  written, and the cause was mine: the STATUS line was advanced with a PowerShell
  `Get-Content | Set-Content -Encoding utf8` round trip instead of an `Edit`, which is what
  global CLAUDE.md §8 forbids.** Byte-probed rather than eyeballed, per the discriminator that
  shell output cannot tell a corrupt file from a corrupt pipe: the blob held a literal `0x8F`
  at offset 2500 and a BOM at 0, which is prose that cannot occur, so the corruption was in the
  FILE. Repaired in bytes by re-encoding the text as cp1252 with the five holes Python leaves
  undefined filled in, and the repair was PROVEN rather than trusted by diffing it line by line
  against `git show HEAD:` and finding only this step's four intended edits.

- **Step 6, record, `72d9b10a`.** Three rows in `docs/work-inventory.md`, no code.
  **D548** gains the blast-radius correction, the never-fired finding, the step 5 recompute,
  the implementation shas and the three forward gates. **D544** gains the recomputed null and a
  re-run gate for after the deploy. **D545** gains the P5/P6 measurement and the fact that
  `_SNAPSHOT_FIELDS` now carries the geometry, so its status moves from nothing-implemented to
  the recording half done. ✅ `python scripts/vale_changed.py` returns 7 alerts across the three
  rows and **all 7 sit on pre-existing prose**, checked by offset one at a time; that check is
  by hand because D530 records the forward-only filter as unsound on this file, since a row is
  one 15,000-character line and any edit marks the whole line changed.

- **Step 7a, the row and the SQL, `94eec315`** (F4, F7, F8). No code. Every gate in
  `scripts/sql/d548_forward_gates.sql` now reads a `params` CTE carrying `construction.py`'s
  locked 30/10/75 against 0.10/0.25/0.25, so `floored` is the predicate the gate fires on
  (`risk < tick * min_t1_ticks`) rather than the `t1_r > 1.05` proxy, gate 3 stops hardcoding
  the GC tick, and `gated_on_gc` gained the `instrument like 'GC%'` filter its own name claims.
  ✅ **F4's proxy was measured against the gate predicate before the swap, not merely replaced:**
  over the same 76 post-sprint signals the two agree on every row, ES 1 and 1, GC 4 and 4,
  NQ 18 and 18, **0 missed and 0 falsely tagged**, so this corrects the instrument and moves no
  number already recorded. The blind band is real and is narrow: a floored GC T1 sits at 30
  ticks, so `t1_r > 1.05` needs `risk_ticks < 28.571` and GC risk of **28.58 to 30.00 ticks** is
  floored while the proxy cannot see it. D548's row took the 18-to-22 correction, the 5.5x
  ratio, and F7's telemetry paragraph in the same commit.
- **Step 7b, the SHORT arm, `85a4719f`** (F5). One arm in `tests/ai/test_mechanical_geometry.py`
  plus a `_SHORT_BODY` fixture; the file goes 16 to 17 passing.
  ⚠️ **Not red before green, and the reason is stated rather than papered over:** the `abs()` is
  already correct, so no red state was available and the evidence has to be the mutation. M8 was
  added to `<scratchpad>/d548_mutate.py` and **all eight** mutants re-run rather than M8 alone,
  because a new arm can change which mutant each test kills (`new-guard-unpins-the-old-guard`):
  **8 applied, 8 killed, 0 survivors**, and M8 is killed by exactly
  `test_a_short_ladder_records_a_positive_achieved_multiple`. Full suite
  `7865 passed, 1 skipped, 26 deselected`, ruff clean.

- **Step 7c, the re-tier fix, in three commits** (F1, and F2, F3, F6 falling out of it).
  **Red `4863d763`** (F1 and F3), **red `caf7cc52`** (F6), **green `ca2d043d`**. The enforce
  block now re-decides the ladder it re-planned, stamps that decision back onto the payload,
  guards the re-plan on the risk cap rather than on the tier label, and reads H4's tick and
  floor from one object. Full suite `7891 passed, 1 skipped, 26 deselected`;
  `ruff check --no-cache src scripts tests` clean.
  ✅ **Both reds failed on their own assertions and the output was read before either was
  committed.** F1's arm died on `assert signal is None` against a payload carrying
  `'atr_points': 0.3`, which is positive evidence rather than a bare failure: it names the ATR
  candidate as the stop that was planned AND emitted, so the re-plan happened and nothing
  re-decided it. F3's arm died on `assert 3360.5 == 3369.0`. F6's arm was shown red by reverting
  only its own hunk, where it died on `assert signal is None` with `'atr_points': None,
  'atr_reason': 'NO_PROVIDER'`.
  ⚠️ **The red uses the ATR's last-resort slot where the review suggested a recipe stop, and the
  substitution is deliberate.** `_stop_candidates` orders recipe, then structure, then ATR, and
  the defect turns on the cap CHOOSING a different rung, not on which rung it chose. A structural
  level outside the cap plus an ATR candidate inside it expresses that with a two-line stub
  provider; the recipe route needs a construction-menu fixture and pins the menu as well as the
  gate. Same mechanism, smaller blast radius.
  ✅ **Mutation, and the WHOLE set was re-run rather than the five new mutants, because a guard
  added in front of another can revive a mutant that was dead** (`new-guard-unpins-the-old-guard`).
  **13 applied, 12 killed, 1 survivor.** M9 (the re-decision computed and discarded) is killed by
  `test_enforce_re_decides_the_geometry_the_re_tier_re_planned`; M10 (the guard reverts to the
  tier label) by `test_enforce_leaves_the_plan_alone_when_the_re_tier_moves_no_cap`; M11 (the
  guard never fires) by both of those plus the pre-existing
  `test_enforce_re_tier_re_plans_the_stop_and_gates_when_it_cannot`; M13 (H4 reads the ProductSpec
  tick again) by `test_h4_measures_the_floor_in_the_tick_the_ladder_was_built_with`.
  ⚠️ **M12 SURVIVED, it was predicted to, and it is an EQUIVALENT mutant on today's reachable
  states rather than a hole** (`equivalent-mutant-is-a-prompt-not-a-pass`, so the derivation is
  written out and not asserted). The mutant stamps `confidence_explicit = True` before the second
  decision instead of after it. Four steps, and the mutant becomes killable the moment any one of
  them stops holding. (1) Pass 2's TIER is never taken, only its `emit` and its `primary_reason`,
  so an inflated E4 cannot reach the payload. (2) `confidence_explicit` feeds only E4, and E4 is a
  score component that enters no gate. (3) Pass 2's un-inflated net EQUALS pass 1's: E1, E3, and P1
  are unchanged, TRANSITION_ALIGN cannot decay in microseconds, P2 is pinned at 0.0 on any
  mechanical ladder because T1 is at least 1R against `rr_ok_threshold = 1.0`, and construction is
  shadow on all three products so P3 and P4 never fold in. (4) Pass 1 emitted, so its net cleared
  the 2.5 floor, and therefore pass 2 cannot gate on `SCORE_BELOW_FLOOR` inflated or not.
  🔑 **What would make it killable: taking pass 2's tier, or moving construction off shadow.**
  ⚠️ **One deliberate asymmetry, recorded so a later reader does not read it as a bug.** A signal
  gated by the SECOND decision records the code-owned tier, where one gated by the first still
  records the tier the LLM declared. The rejected ladder was planned against the code-owned tier,
  so the row should say which tier produced the geometry it is rejecting.
  ⛔ **The tier is NOT re-taken on the second pass**, and that is a design call rather than an
  omission: a second bite opens a fixed point with no termination argument, and by step (3) above
  it would change no number today.
- **Step 7d, F9, `4437fc3f` red, `eccf763f` green, `10e613a3` a strengthened arm.** The signal card
  now renders the multiple the rung actually sits at, in the Level column, as `T1 (10.2R)`. The red
  carried three arms and all three failed on their own assertions.
  ⚠️ **The finding's substance held and the review's WORDING of it was false.** The correction and
  its evidence sit under F9 in the findings table, and it is flagged here as well because I had
  already propagated the false sentence into this file and into D548's inventory row.
  ⚠️ **A defect found while implementing had to land with it**: `_clamp_targets_to_blocks` rewrites
  `target["price"]` without recomputing `achieved_r`, and only ever moves a target toward entry, so
  a clamped rung carries a multiple that OVERSTATES its own distance. It now recomputes, and drops
  the value where the risk cannot be computed. Per AGENTS.md a bug found while doing a task belongs
  to that task.
  ⛔ **That defect is in the SOURCE TREE and has NEVER been in production, and `eccf763f`'s commit
  message says otherwise. Corrected here on a peer's measurement, and the error is this repo's
  standard one.** The message reads *"had been going stale on the live path since the clamp
  shipped"*, which is true of the tree and false of the deployment. `git log -S "achieved_r" --all
  -- src` returns exactly two commits, `f0f24a5a` (this package's own step 5, 2026-09-10) and
  `eccf763f`, while the running image is `2026-09-07T06:28:59Z`, so the deployed code has no such
  field for the clamp to invalidate. `booksmart-terminal-01` measured it from inside the container
  with two controls against the false-clean risk: `grep -c 'achieved_r'` returns 0 while
  `grep -c '_clamp_targets_to_blocks'` on the same file returns 2, so the path resolves and the
  clamp itself IS deployed. 🔑 **What the correction costs is the URGENCY, not the fix**: this
  deploy is the first shipment of a new number together with the guard that keeps it honest under
  clamping, not the repair of a live defect, so nothing accumulates while it waits. I had told a
  peer the opposite while they were weighing a live deploy, which is the reason it is written here
  in full rather than quietly fixed.
  ✅ **Mutation, the WHOLE set re-run again for 7c's reason: 20 applied, 19 killed, 1 survivor.**
  The seven new ones are M14 (the card never renders the multiple, which is F9 restored) and M15
  (rendered to whole R), both killed by
  `test_format_signal_renders_the_achieved_multiple_beside_each_rung`; M16 (the clamp stops
  repairing) by two arms; M17 (the repair measures off the PRE-clamp price, which is the defect in
  disguise) by `test_clamp_recomputes_achieved_r_from_the_clamped_price`; M18 (a stale multiple kept
  rather than dropped) by `test_clamp_drops_achieved_r_when_risk_is_unknown`; M19 (a multiple
  invented on a target carrying none) by `test_clamp_does_not_invent_an_achieved_r`; and M20 (risk
  computed without type-checking entry and stop) by 11 arms, since it raises inside a method
  documented as never raising. **M12 is still the only survivor and the derivation above is
  unchanged**, which is the point of re-running the whole set rather than the new seven.
  🔑 **One arm was strengthened BEFORE the run rather than after it**
  (`positive-control-can-be-the-defect`). `test_unclamped_target_keeps_its_achieved_r` stored a
  multiple a recompute would have reproduced, so no mutant of the repair could ever have been killed
  by it. Dropping the entry and the stop makes a recompute yield `None` there, so the arm now
  separates "left alone" from "recomputed".
  ✅ **7908 passed, 1 skipped, 26 deselected**, `ruff check --no-cache src scripts tests` clean.
  The count reconciles: 7900 at the last full run, plus my 6 new arms, plus 2 from a peer's
  `tests/options/test_engine_expiration_ledger.py` and `tests/test_migration_0046_schema.py`.
  ⚠️ **A peer caught mutant M10 on disk mid-pass and was right to ask.** `docker build` copies the
  working tree rather than `HEAD` and `.dockerignore` excludes `tests` but not `src`, so a deploy
  launched inside one of those 25-second windows would ship a mutant on the live geometry path with
  the test that kills it excluded from the image. The harness restores the bytes in a `finally` and
  re-checks the tree green at the end, and `git status --porcelain -- src tests` was empty
  afterwards. **The rule this leaves behind: never run a mutation pass on this tree while a deploy
  is live, and say so in the channel before starting one.**

- **Step 8, the second council leg's close, 2026-09-10.** The leg ran on Fable at xhigh by the
  operator's ruling, `c323ea7d`. `5f8e8139` commits the leg log and the brief it ran under,
  `544bbefa` the report, `edca0291` the brief verbatim and a disposition for all eight findings,
  `e8a0c0d0` indexes the F9 ruling in `tasks/operator-rulings.md`, `a466d77b` is F5's red test
  alone, `9a364bd0` is F6's arm with F2 and F6 closed, `662dfd07` is F5's fix, and the D548 row in
  `docs/work-inventory.md` is committed with this line. Detail and evidence at item 0a.

**NEXT**
Both council legs have returned, the push was overtaken, and the first leg's fixes are finished in
full. **7a is `94eec315`, 7b is `85a4719f`, 7c is `4863d763` plus `caf7cc52` plus `ca2d043d`, and
7d is `4437fc3f` plus `eccf763f` plus `10e613a3`, all in DONE above.** The second leg's report is
committed at `544bbefa` and its dispositions are at item 0a. **F2, F5 and F6 are closed, all
recorded at item 0a.** ✅ **Full gates over the shared tree with all three in it, started
`2026-09-10T14:57:59+02:00` at HEAD `f4cb8082`: `10 failed, 7927 passed, 1 skipped, 26 deselected`
in 225.00s, and `ruff check --no-cache src scripts tests` clean.** ⚠️ **None of the ten is a D548
path, and none is a STOP.** All ten sit in `tests/options/test_expiration_ledger.py` and
`tests/options/test_engine_expiration_ledger.py`, where a peer's `a6533120` landed at
`15:00:28+02:00`, inside the run, as the red half of step 7 of the mech-calendar plan. Its own
message says `Red for the stated reasons: 10 failed, 39 passed`, the same ten this run shows, and
its source (`options/engine.py`, `options/expiration_ledger.py`) is still uncommitted in the tree.
So the failures are a correct red-first commit, not a test that was failing before this work
began. Logs under
`C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\f0715996-a3bf-4424-aad9-a9ba7cb00fa5\`:
`scratchpad\d548_gates_pytest.log`, `scratchpad\d548_gates_ruff.log` and
`scratchpad\d548_gates_meta.txt`, plus the mutation run's `scratchpad\d548_mut.py` and
`scratchpad\d548_mut_run1.log`, which finished with `worktree_remove rc=0` and left no residue in
`git worktree list`. ✅ **The D548 row in `docs/work-inventory.md` carries 7d, the second leg's
dispositions, these gate results and the named `label` premise correction, committed with this
line;** `git log -1 --format='%h %s' -- docs/work-inventory.md` names it. ~~⏳ Next is the deploy at
item 2, which is the operator's to time and the only thing that makes any of this real, run by
session 01 from a clean tree it measures itself.~~ ✅ **Deployed 2026-09-12T19:14Z by a peer
session, and D548 is live in the running image; the evidence is in STATUS.**

⏳ **NEXT is the post-deploy re-run of the forward gates, and it cannot usefully run before
2026-09-14T21:00Z.** ~~It cannot usefully run before 2026-09-13T22:00Z.~~ The tape reopened then,
and the run at 2026-09-14T00:02Z found 39 attempts of which none reached H4, so its zeros are not a
result either; the numbers are in STATUS. `21:00Z` is 17:00 `America/New_York`, the end of Monday's
GC session, which gives one full session of attempts at the pre-deploy rate of about 12 H4 verdicts
a day across the three products. The run at 2026-09-12T19:26Z gave gates 0 and 2b no attempt to
judge at all. **Before reading any gate, also check `h4_passed` has moved off 382**: if it has not,
no attempt reached the floor and gate 0's zero is still the WAIT rate, not the floor.

1. **Run the refuting query first, and read no gate until it is non-zero.** From PowerShell:
   `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d
   booksmart -c "select count(*) filter (where created_at >= '2026-09-12T19:14:39Z') as
   attempts_since_deploy, max(created_at) as last_attempt from booksmart_data.signal_attempts;"`
   It read `0` and `2026-09-11 20:50Z` on 2026-09-12. The first attempt after the open is not
   instant, so a zero a few minutes past 22:00Z is still the market and not the floor.
2. **Then the whole file:** `docker compose --env-file .env.prod -p booksmart cp
   scripts/sql/d548_forward_gates.sql timescaledb:/tmp/` then `... exec -T timescaledb psql -U
   booksmart -d booksmart -f /tmp/d548_forward_gates.sql`.
3. **How to read it, against the pre-deploy baseline** that the 2026-09-12 run did establish,
   because every one of its 19,702 attempts predates the image: `h4_failed_at_all 3`,
   `h4_passed 382`, both reason columns 0.
   - **Gate 0.** A non-zero in `decided_any_product` or `gated_on_gc` names the floor's own reason
     string, so it is the first direct evidence the floor executes. A rise in `h4_failed_at_all`
     above 3 is only the trip-wire: `H4_GEOMETRY` fails H4 too and was live before the deploy, and
     `reasons` is not serialized, so open the row before calling it the floor. A zero still
     standing after a full session of attempts is a real question; a zero before that is nothing.
   - **Gate 2b.** For GC, add its day counts to gate 2's 27 floored arrivals, since an enforced
     floor stops GC's floored ladders reaching `signals`. ⚠️ **Not for ES and NQ, which is 22 of
     the 27.** Gate 0's header says the shadow products record the FAIL without suppressing, so a
     floored shadow arrival would land in both queries and count twice. That is mechanism read off
     the SQL's own comments, not measured: before adding the shadow rows, match one ES or NQ H4
     FAIL attempt to an emitted signal at the same minute.
   - **Gate 1.** Its populations are still the pre-deploy ones and move only once GC emits past
     19:14Z.
   - **Gate 3** describes the emitted GC population. Four MEDIUM signals under the 30-tick floor
     are the pre-deploy count; after the deploy that shape is rejected at H4, so the count should
     stop growing. That is the fix landing, not a regression.
   - **Gate 4.** Read `cap_moved` first, since a zero beside a cold path says nothing. Healthy is
     GC enforce `tier_diverged` at 0 while the ES shadow control stays non-zero; a non-zero on GC
     enforce is F3's reporting divergence arriving, not a mis-sized stop.
4. **Write the results into STATUS and commit path-scoped**, reading the insertion count against
   what you wrote before the commit: this file sits beside a busy register on a shared tree.

0. ✅ **RETURNED 2026-09-10, `SOUND-WITH-FIXES`: 0 blocker, 1 major, 8 minor**, from 17 raw
   candidates of which it refuted 8 and downgraded 2 on live measurement rather than on argument.
   Report committed at `a096c7bd`, 707 lines. Its own verdict line records that it ran one-legged,
   so it cannot later be read as a cross-model check. **Triage, and step 7 below is the work:**
   F1, F2, F3, F6 are one code fix; F4 and F8 are the SQL; F5 is a test arm for a mutant it
   applied and watched survive; F7 and F8 are row edits. **F9 comes back to the operator**, being
   a judgement about text a trader reads rather than a coding decision.
   Four facts a resume cannot re-derive.
   - **Report path:** `docs/d548-council-opus-2026-09-10.md`, un-ignored at `.gitignore:185`
     (written here as `:178`, which a peer's insertions had already moved by the time the line
     was committed; anchor on the `!docs/d548-` string, not the number).
   - **Commits it is reading:** `4db1a4e6`, `a7225054`, `75633a46`, `f0f24a5a`, `c6b9eef3`, plus
     `scripts/sql/d548_forward_gates.sql` as added at `046272ed`. Its findings cite lines against
     those revisions, so resolve a citation with `git show <sha>:<path>` and not by opening the
     working copy, which has moved past all five.
   - **Scope:** those commits ONLY. `34411885..HEAD` is contaminated: it carries 23 files of two
     peer sessions' work (`core/contract_calendar.py`, `core/market_holidays.py`,
     `options/feeds/config.py`, `products/{es,gc,nq}.py`, `tests/heatmap/*`, `tests/options/*`),
     none of it D548's, and a review scoped to the range would report on all of it.
   - **Did it leave anything behind:** `ls docs/d548-council-opus-2026-09-10.md`.

   ⛔ **The council ran ONE-LEGGED and that is a deviation, recorded rather than quietly taken.**
   `review-at-each-package-close.md` calls for the two-model council at high blast radius, which
   this is twice over: the live emission path, and a whole-plan multi-commit close. The Codex leg
   could not be launched. Smoke test 2026-09-10, per `codex-review-effort-routing.md`:
   `codex --version` returns `codex-cli 0.153.4`, and
   `codex exec --model gpt-5.6-sol -c model_reasoning_effort=low --sandbox read-only "reply with
   the single word ok"` returns exit 1 with `ERROR: You've hit your usage limit ... or try again
   at 3:44 AM`. That is a ChatGPT-tier account limit, not a wedge and not a wrong model name, so
   retrying it sooner cannot succeed. The Opus leg's brief says so in its own terms, so the report
   cannot be read later as a full council.

   ✅ **AUTHORISED 2026-09-10, and this closes the paragraph below rather than deleting it.** The
   operator's words were *"run the review using fable at max effort"*, given in the same message
   that ruled F9. So the second leg runs on `fable-code-reviewer`, blind to the Opus leg's report,
   pinned over the complete package including 7d. The paragraph that follows stays as written
   because the constraint it records is still the standing one: the authorisation was needed, it
   was given here for this leg only, and the next `fable-*` dispatch needs its own.

   ⛔ **And the limit was the SECOND blocker, not the first: a second leg was not mine to launch at
   all, whichever model it ran on.** The ruling of 2026-09-08
   (`tasks/operator-rulings.md:5219`) makes every `fable-*` dispatch the operator's to authorise
   each time, and closes with *"`codex exec` returns to needing a request once this council
   closes"*, which it has. Only the `opus-*` legs are mine unasked. So a cold reader must not read
   the 3:44 AM line as an invitation to retry Codex on their own; **completing the council is an
   operator decision and it is the one open question on this close.** What the ruling of
   2026-08-28 (`:2777`) supplies in the meantime is the mitigation the operator named when they
   dropped the council elsewhere, which is depth and scoping, and that same entry is explicit that
   the council **still governs the live trading path**, which is exactly where D548 sits. Its cost
   note applies here word for word: adjudication is precision, not recall, and the adjudicator
   wrote the code, so with one leg the review's recall IS that leg's recall and nothing in the
   loop raises it.
0a. ✅ **RETURNED 2026-09-10, `SOUND-WITH-FIXES`: 0 blocker, 4 major, 4 minor, 2 process notes**,
   from 12 mutants applied, run and restored, with the restore verified per file. The second leg
   was `fable-code-reviewer`, Fable 5.1, blind, pinned over the complete package including 7d.
   **Report committed at `544bbefa`, 122 lines.** The brief it ran under is written out at
   `tasks/d548-fable-leg-brief-2026-09-10.md`, because a report records what a leg FOUND and
   nothing recorded what it was ASKED, which is what a re-dispatch after an interruption needs.
   ⚠️ **Which effort the harness launched it at was never established, so it must not be cited as
   a max-effort run**; the two available instruments disagree and the reasoning sits with the
   ruling in `tasks/operator-rulings.md`.

   ✅ **The leg established that its working-tree runs measure THIS package**, which is what makes
   its executed evidence admissible at all: HEAD at dispatch was `ff018f18`, and the D548-touched
   files are byte-identical between `10e613a3` and that HEAD, `git diff --stat` empty. So the
   mutants it applied and the suites it ran were against the package's own code and not against
   three peer sessions' later work.

   ⛔ **NOTHING BELOW WAS ADJUDICATED WHEN IT WAS WRITTEN. These are the leg's numbers, not mine.**
   The two legs use independent F-numbering over the same code, so `F1` here is NOT `F1` at item 0b,
   and merging them is the open work. `path:line` resolves at **`10e613a3`** unless a row names
   another sha.

   ✅ **ALL EIGHT NOW CARRY A DISPOSITION, 2026-09-10: three closed by a peer session, two needing
   nothing, and three open and mine.** F1 and F3 were adjudicated on the operator's standing word
   in `tasks/o4-reemission-split-plan.md` under gates (2'') and (2'), which is where the reasoning
   and the measurements sit; what follows is only the disposition.
   - **F1, fixed at `a43df71c`.** It held on its own terms, and verifying it rather than accepting
     it found the larger fact underneath: `H4_RISK_UNDER_MIN_T1` reads 0 of 19,118 because the
     check cannot fire in the running image. So the gates were reporting that, not that the
     geometry is sound.
     ⚠️ **The MECHANISM this bullet first gave was WRONG, and the conclusion survives it.** It said
     `min_t1_ticks` "reaches the emission inputs as 0". The running image carries neither the
     field nor the reason code, so nothing passes a 0: there is nothing to pass it to. Measured
     2026-09-10 after 14:30, from PowerShell. `docker image inspect booksmart-booksmart` returns
     `2026-09-07T06:28:59Z`. Inside `booksmart-booksmart-1`, `grep -rl --include=*.py` over
     `/app/src` finds `min_t1_ticks` in `main.py`, `signals/geometry.py`,
     `signals/construction.py` and `research/episode_outcomes.py` and NOT in `signals/emission.py`,
     and finds `H4_RISK_UNDER_MIN_T1` in no file at all. The control is the same grep for
     `H4_GEOMETRY`, which does find `signals/emission.py`, so the instrument can see that module.
     On the tree, `git log -S` puts the field into `emission.py` at `a7225054` and the reason code
     at `f0f24a5a`, both 2026-09-10, three days after the image. **What the correction changes:**
     H4's floor has never executed in production, so the deploy is its first run rather than the
     repair of a zero at one call site. The peer session that owns
     `tasks/o4-reemission-split-plan.md` and `scripts/sql/d548_forward_gates.sql` carried the same
     wrong mechanism, replicated the container measurement on this evidence, and corrected both at
     `f69f0e84`, keeping the wrong sentence beside the fix. One consequence lives there and bears on
     item 2: the o4 plan's Claim B, about 19% fewer GC emissions after the deploy, is a forecast
     about a code path with no production history at all, and its own interval at n=21 already runs
     from 5% to 42%.
   - **F3, shipped as `D558`: red `a1f7d19e`, green `302f3fd0`, arm `e44df8ba`.** ⚠️ **CONFIRMED as
     real, severity INVERTED, and the fix it proposes REJECTED in the form given.** The mechanism is
     correctly located, but the ladder is planned off `signal["confidence"]` at `:3816` after
     `:1611` writes it, so the label and the cap AGREE and the payload is the outlier: it is a
     reporting defect, not a mis-sized stop. The leg's smallest fix is wrong in direction rather
     than in size, since only LOW is capped, so writing the second tier onto the row would move the
     disagreement onto the pair that is currently correct. 📊 Measured 0 of 82 GC enforce emissions
     with the re-decision firing on 10 of them, against 4 on ES shadow rows in the same query.
     ⛔ **What is NOT settled and is the operator's: which tier is canonical after a re-decision.**
     What shipped is only the report, which presumes nothing about that answer.
   - **F4, fixed at `f40964d0`** by the same peer session, which gave Gate 2 a continuation past
     the deploy.
   - **F7, covered by the F9 ruling.** The leg said to discount it to nothing if a ruling decided
     the Level-column text, and one did: item 0b's RESOLVED paragraph, indexed in
     `tasks/operator-rulings.md` under 2026-09-10. The leg could not have read either from its pin.
   - **F8, no action.** Pre-existing, and the invariant it was asked about holds on every path it
     traced.
   - ✅ **F2, CLOSED with no new test, because D558's test already kills it.** M-C deletes the
     re-decision's payload stamp, `signal["emission_decision"] = emission_decision.to_json()`
     directly after `emission_decision = redecided`. One harness run, 2026-09-10 after 14:45 local,
     in a throwaway worktree detached at `f69f0e84`, never on this tree:
     | run | scope | result |
     |---|---|---|
     | control, unmutated | `tests/signals`, `tests/ai`, both formatter files | `2162 passed in 65.84s` |
     | M-C, one site at `orchestrator.py:1658` | `tests/signals`, `tests/ai` | `1 failed, 2071 passed`; the one is `test_enforce_reports_a_re_decision_that_moved_the_published_tier` |
     | M-F, one site | `tests/test_telegram_formatters.py`, `tests/test_telegram_signal_staging.py` | `1 failed, 89 passed`; the one is F6's new arm |

     Both mutants restored byte-identical and `worktree_remove rc=0`. So the leg's
     `inputs.stop == stop_loss` arm is not added, and `tests/signals/test_emission_wiring.py`, a
     peer session's file, is not touched.
   - ✅ **F6, CLOSED on one new arm, `9a364bd0`.**
     `test_format_signal_renders_a_bare_rung_when_the_multiple_is_not_a_number` feeds
     `_format_targets` a string multiple and asserts the bare rung. Under M-F
     (`isinstance(achieved, (int, float))` to `achieved is not None`) it is the one failure in the
     table above. The writer produces only a rounded float or `None` (`orchestrator.py:3851` and
     `:4006`), so bool and NaN arms were not added: nothing produces either.
   - ✅ **F5, CLOSED red then green: `a466d77b` is the red test alone, and `662dfd07` is the
     fix.** `scripts/replay_emission_decision.py` took H4's tick from the `ProductSpec` and
     its floor from `ConstructionParams`, and H4 multiplies the two. `tick_size` now comes off the
     same `geometry_params` as `min_t1_ticks`, which is the rule the orchestrator adapter took at
     `ca2d043d`, and falls back to the `ProductSpec` tick only where the floor already falls back to
     zero. `test_replay_measures_the_floor_in_the_tick_the_ladder_was_built_with` stubs the params
     tick to 0.25 with a 30-tick floor, so a 4.00-point GC stop sits under a 7.50-point floor.
     **The red state was replayed from git history rather than remembered**: a throwaway worktree
     detached at `a466d77b`, where `:226` still reads `tick_size=spec.tick_size`, returned
     `1 failed, 2 passed` on `got SCORE_BELOW_FLOOR` with H1 to H4 and B1 all `PASS`, and was
     removed with no residue. On the tree with the fix: `3 passed`, ruff clean. 🔑 **That red
     commit IS the fix's mutant**, because reverting the one expression is exactly what it holds,
     so no separate pass is run. The `None` fallback is not mutated: `locked_construction_params`
     covers GC, ES and NQ and `get_product_for_symbol` raises on any other symbol, so no row
     reaches it. 📊 *measured*, **live exposure nil, which is why no replay figure moves**: the two
     ticks agree for every registered product, GC 0.10 against 0.10 and ES and NQ 0.25 against 0.25
     (`signals/construction.py:69`, `:84`, `:99` against `products/gc.py:43`, `es.py:63`,
     `nq.py:61`). The fix removes the ability to diverge rather than a live miscount, as the leg
     said.

   | # | sev | what | evidence |
   |---|---|---|---|
   | F1 | major | Gate 3 (`d548_forward_gates.sql:145-176`) reads `booksmart_data.signals`, which holds EMITTED rows only. Post-deploy a GC ladder under the 30-tick floor is GATED and writes no row, so a healthy system and a broken one both return zero. False-clean, and NEXT item 4 sends D552 to this query | read, plus one executed test showing the mechanism |
   | F2 | major | `signal["emission_decision"] = ...to_json()` at `orchestrator.py:1660` is pinned by nothing. The attempt half is pinned, the payload half is not, and 77 of 120 production rows since 09-01 carry that stamp | **executed**: mutant M-C deleted the line, survived 100/100 |
   | F3 | major, contingent | `ca2d043d`'s stated reason, "the second net equals the first", is false whenever a block clamped T1. `signal["confidence"]` set at `:1613` is never updated while `redecided` at `:1659` may carry another `final_tier`, so the card and the stored row can disagree on tier | **executed at the pure seam**: 7.00 against 6.50, boundaries 4.0 and 6.5. NOT reproduced end to end |
   | F4 | major, conservative | Gate 2 (`:108-133`) has the same blindness as F1, against step 6's own claim that the GC quarter is trackable "only because step 3 records them". The direction delays a reopen rather than causing a bad one; the leg says discounting to minor is reasonable | read |
   | F5 | minor | F6's one-object rule reached the adapter and not `scripts/replay_emission_decision.py:226`, which still pairs a `ProductSpec` tick with a `geometry_params` floor. Live exposure nil, since the three products agree on the shipped table | read |
   | F6 | minor | the formatter type guard at `formatters.py:520` is pinned by nothing. The writer only ever produces a rounded float or `None`, so this is robustness with no test | **executed**: mutant M-F survived 85/85 |
   | F7 | minor, process | `eccf763f` puts `T1 (10.2R)` on the trader's card and picks the column and the format, which the plan at `046272ed` does not decide, and AGENTS.md routes product text to the operator. The leg says discount to nothing if a ruling covered it, which it could not read | read |
   | F8 | minor, pre-existing | a re-planned ladder is never re-clamped, at either re-plan site. Predates D548 and is recorded because it is the ordering that makes F3 possible. ✅ **the brief's invariant question is answered YES**: multiple-matches-price-or-absent holds on every path traced, including SHORT, a second clamp call, and a target the clamp declines to move | read |

   Plus **nine refuted suspicions, R1 to R9**, which are worth as much as the findings because they
   are what stops the next reader spending the same hours: R2 shows a gated row records the tier
   that produced the rejected geometry on BOTH paths, which is a stronger property than
   `ca2d043d`'s own message claims for it; R3 kills the exact-floor float trap by measurement; R4
   is the leg's own four-step equivalent-survivor derivation, offered in place of the one my brief
   sent it to attack and could not.

   ⛔ **N1 is an error in MY brief, and it is recorded here rather than left only in the report.** I
   told the leg that a four-step equivalence derivation for a surviving mutant sat in the plan at
   `046272ed` and to attack it. It is not there: that revision says "Seven mutants applied, killed
   and reverted. No survivors", and the 20-applied, 19-killed figure landed in the **nine** later
   plan commits (`4fbda348`..`9d567cf0`) that the brief itself had put out of scope. So the leg was
   sent to attack a passage its own pin does not contain. It correctly declined to break scope to
   go and find it, and derived R4 independently instead. 🔑 **The general shape: a blindness pin and
   a citation have to be checked against each other**, and neither half reveals the contradiction on
   its own. It is invisible exactly when the brief is written from the working copy while the pin
   points at history. One command per citation before dispatch:
   `git show <pin>:<path> | Select-String <the thing being cited>`.

   ✅ **N2 confirms the delta landed the way the ownership rule intends.** The leg did not open the
   D548 row in `docs/work-inventory.md` at any point, and it verified the `label` fact from its own
   read rather than from my assertion: `10e613a3` carries `"label": f"T{idx}"`. This line cited it
   as `orchestrator.py:3836`; `git grep -n -F 'T{idx}' 10e613a3 -- src` puts it at
   `src/booksmart/ai/orchestrator.py:3835`, one line up.

   The dispatch record below stays as written. It exists because a running agent is the one piece of
   state a resume cannot rebuild: a committed edit survives an interruption by definition, and a leg
   dispatched into a background context survives nothing. Four facts, the same four the Opus leg
   carries at item 0.
   - **Report path:** `docs/d548-council-fable-2026-09-10.md`, un-ignored at `.gitignore:186` by
     `176c318d`, directly under the Opus leg's line. Anchor on the `!docs/d548-council-fable`
     string rather than the number; a peer's insertions move it.
   - **Commits it is reading:** all fourteen of the package, `4db1a4e6`, `a7225054`, `75633a46`,
     `f0f24a5a`, `c6b9eef3`, `046272ed`, `94eec315`, `85a4719f`, `4863d763`, `caf7cc52`,
     `ca2d043d`, `4437fc3f`, `eccf763f`, `10e613a3`, plus the plan itself as it stood at
     `046272ed`. Its citations resolve with `git show <sha>:<path>`, never against the working
     copy, which has moved past every one of them.
   - **Scope:** those fourteen shas by `git show`, explicitly NOT the range `34411885..HEAD`, for
     the contamination reason recorded at item 0. Fixes are in scope on the same terms as the
     original implementation: a change is not exempt from review because a reviewer asked for it.
     Off-limits: every path but its own report, no edits, no commits.
   - **Did it leave anything behind:** `ls docs/d548-council-fable-2026-09-10.md`.

   ⛔ **Its blindness has TWO doors and the second one is new, so do not undo it.** The first is the
   Opus leg's report, which the brief forbids opening. The second is **this file**: the findings
   table at item 0b now carries F1 to F9 by number and substance, so the working copy would hand the
   fable leg the other leg's output under a different cover. The brief therefore sends it to
   `git show 046272ed:tasks/d548-floor-rejection-2026-09-10.md`, which holds the design, the
   `## Premises` table and DECIDED, and none of the Opus leg's findings. A future edit to this file
   cannot leak into a leg that reads a fixed revision, which is the property that made the fix cheap.

   ⚠️ **The brief also carries the deploy hazard this session measured**, because a review leg is
   exactly the actor that would apply a mutant and then go read something: `docker build` copies the
   working tree rather than `HEAD` and `.dockerignore` excludes `tests` but not `src`, so a mutant
   left on disk during a deploy ships to production with its killing test excluded from the image.
   Apply, run, restore, and confirm with `git status --porcelain -- src` returning empty, or reason
   about the mutant analytically and label the finding as analytic at the claim itself.

   ⏸️ **HELD until the leg reports, and this is a deferral rather than an omission: D548's row in
   `docs/work-inventory.md` still carries the false `label` premise, and correcting it now would be
   an edit to a running leg's INPUT.** The row is not named in the brief, but `AGENTS.md` sends any
   reviewer working axis 1 to the `docs/work-inventory.md` line item and to the decision-log row
   that ruled it, so a leg following its own instructions can reach it, and the standing rule is
   that a dispatched agent's inputs are off-limits until it reports. Two things follow and both are
   uncomfortable enough to write down rather than leave implied. **The leak already exists**: that
   row carries F9's substance today, so the blindness on F9 alone is imperfect whatever I do now,
   which is an argument for correcting the record later and not for touching it sooner. **Trigger:
   the leg's report lands at `docs/d548-council-fable-2026-09-10.md`.** Then the row gets 7d and the
   premise correction in one edit, on the same terms as `9d567cf0`, which is to say the false
   sentence is named and replaced rather than quietly overwritten.
   🔔 **TRIGGER FIRED: the report is committed at `544bbefa`, so the hold is over.** The row edit
   is queued in NEXT.

   ⚠️ **The second reason this paragraph originally gave was OVERSTATED and is withdrawn, on a
   peer's refutation I checked and accepted.** It said the correction is not urgent because nothing
   acts off the row today. A peer pointed out that the two reasons pull against each other: if the
   leg can reach the row then something IS acting off it, and if it cannot then there was no
   input-ownership reason to hold. The dichotomy is not quite complete, because a third case exists
   and it is the one that applies. Editing a file a running leg may already have read is the harm,
   independent of whether the current text is stale, so holding buys the leg CONSISTENCY rather than
   correctness. That is a real reason to hold and the urgency claim was not.

   ✅ **So the delta shipped instead, which is what the ownership rule actually prescribes: message
   the leg, never edit a file underneath it.** Sent 2026-09-10 to the running leg, carrying two
   things. A third blindness door, since the row also holds the adjudication text and is a decision
   register rather than a specification, so it is not evidence for this review. And the mechanical
   correction with its measurement rather than my assertion:
   `git show c6b9eef3:src/booksmart/ai/orchestrator.py | Select-String -Pattern '"label"' -Context
   2,2` returns the ladder built as `{"label": f"T{idx}", "price": price, "hit": False, ...}`, one
   match, with `_clamp_targets_to_blocks` returning 2 on the same object as the impossible-empty
   control that makes the single hit readable. So a mechanical target carries a label, the new
   tests' arrange blocks are production shape rather than convenience, and the leg was told to
   verify it at its own revision rather than to take my word.

   ⛔ **Measured before sending, because the whole question turned on a fact neither of us had
   checked:** `docs/work-inventory.md:576` does carry it, reading *"since Telegram's
   `_format_targets` renders `price` and `label` and mechanical targets carry no `label`, so the
   ladder is not MISLABELLED to the trader, it is UNLABELLED"*. Had the row not carried it, the
   whole hold-versus-correct argument would have dissolved and no delta was needed.
0b. **STEP 7, the review fixes. 7a, 7b, and 7c are committed; only 7d is open, and it is the
   operator's.** Findings and their disposition, all `path:line` resolving at `c6b9eef3` unless
   noted:

   | # | sev | what | mine? |
   |---|---|---|---|
   | F1 | major | the enforce re-tier re-plans the geometry (`orchestrator.py:1632-1664`) and never re-decides, so a cap-serving re-plan emits exactly the ladder D548 rejects, carrying `"H4": "PASS"` on its own record | ✅ `4863d763` red, `ca2d043d` green |
   | F2 | minor | `emission_decision` stamped at `:1579` before the re-plan at `:1640`, so an emitted row can record a plan it does not have | ✅ `ca2d043d`, free with F1 |
   | F3 | minor | the comment at `:1636-1638` is false against production (a LOW to MEDIUM re-tier on GCZ6 2026-08-25), and 7 of 13 re-plans move no cap at all | ✅ `4863d763` red, `ca2d043d` green |
   | F4 | minor | the SQL calls a signal floored on `t1_r > 1.05` while the gate fires on `risk < min_t1_ticks * tick`; blind band is GC 28.58 to 30.00 ticks. Live miss today 0 | ✅ `94eec315` |
   | F5 | minor | `achieved_r`'s `abs()` is unpinned on SHORT. **Mutant applied, survived 7829 passed, with a positive control at the same expression killing 2** | ✅ `85a4719f` |
   | F6 | minor | the gate multiplies a `ConstructionParams` field by a `ProductSpec` field, so DECIDED's "cannot disagree by construction" is stronger than what is built | ✅ `caf7cc52` red, `ca2d043d` green |
   | F7 | minor | H4 now outranks B1 and H5 to H11 in `primary_reason`, a telemetry discontinuity the forward gates should expect | ✅ `94eec315` |
   | F8 | minor | the row says 18 and 4.5x where the measurement is **22 and 5.5x**, and the stale figure is Gate 0's acceptance criterion; separately `gated_on_gc` applies no product filter | ✅ `94eec315` |
   | F9 | minor | the rung's MULTIPLE reaches no reader: `_format_targets` renders `label` and `price`, so a T1 the floor lifted to 10R reads exactly like a T1 at 1R. ⚠️ the review's own wording of this is false, corrected below | ✅ `4437fc3f` red, `eccf763f` green |

   ⚠️ **F9's substance survives and the review's WORDING of it is FALSE, and I propagated the false
   half into this file and into D548's inventory row before checking it.** The review wrote that
   "mechanical targets carry no `label`, so the card renders three bare prices". Mechanical targets
   DO carry `"label": f"T{idx}"` (`orchestrator.py:3835`, present at `c6b9eef3`, which is the
   revision the leg read), so the card has always rendered `T1 | $4,455.10` and never a bare price.
   The red arm's failure output at `4437fc3f` shows both labels rendering, and that is the evidence.
   What is true is the substance, and it is enough on its own: the rung's MULTIPLE reaches nobody,
   so a T1 the min-T1 floor lifted to 10R reads exactly like a T1 sitting at 1R.

   ✅ **RESOLVED 2026-09-10. The operator went with a recommendation of mine, which was to give
   `_format_targets` the achieved multiple.** It renders in the Level column as `T1 (10.2R)`, chosen
   over a third column because the card is a fixed-width block on a phone, and over a suffix on the
   price because the multiple qualifies the rung rather than the price. It renders whenever one is
   present, the unremarkable values included, because suppressing the sane case would make an absent
   number ambiguous. `:g` keeps `10.0` reading as `10` and `1.04` as `1.04`.

   ⚠️ **Implementing it turned up a defect that had to land with it: `achieved_r` goes stale the
   moment the clamp runs.** (In the TREE, never in production, and step 7d's DONE entry carries the
   measurement plus the correction to what I first wrote.) `_clamp_targets_to_blocks` runs
   after `_apply_mechanical_geometry` (`:1440` against `:3664`) and rewrites `target["price"]`
   without recomputing the multiple, and it only ever moves a target toward entry, so every clamped
   rung has carried a number that OVERSTATES its own distance. Rendering that unfixed would have put
   a figure on the card contradicting the price beside it, in the direction that matters for a
   scale-out decision. The clamp now recomputes, and drops the value where the risk cannot be
   recomputed, because a stale number is worse than an absent one. Deriving the multiple in the
   formatter instead was rejected for the reason DECIDED already gives for the H4 floor: it would be
   a second implementation of a number `_apply_mechanical_geometry` owns.

1. ⛔ **PUSHED ALREADY, and not by me. The push gate was overtaken rather than passed, so the
   review is now a follow-up and not a fix-before-push.** Measured 2026-09-10 while the leg was
   still running: `git merge-base --is-ancestor <sha> origin/main` returns true for **all ten** of
   this package's commits, `4db1a4e6`, `a7225054`, `75633a46`, `f0f24a5a`, `c6b9eef3`, `3bd2e2a1`,
   `72d9b10a`, `046272ed`, `4fbda348`, `e7b0f949`. A peer session pushed `main`, and a push here
   is never scoped to the pusher, so it carried every unpushed commit on the branch including
   mine. `feedback-commit-and-push-each-task.md` says this in as many words, that the first push
   carries every session's work and not that session's, so it is expected behaviour on a shared
   `main` and there is nothing for the peer to undo.
   🔑 **What it changes and what it does not.** My gate is REVIEWED and COMPLETED, and the review
   had not returned, so a gate I hold was satisfied by an action I did not take; any finding now
   lands as a follow-up commit on `main` instead of a fix before the push. **The blast radius is
   unchanged**, because `src/` reaches production only through `COPY src/ src/` (`Dockerfile:15`)
   and no deploy has run, so D548 is no more live on the remote than it was locally. The deploy at
   item 2 is still the only thing that makes any of it real, and it is still gated on the review.
   ⚠️ **The general form, worth more than this instance: a push on this tree silently satisfies or
   bypasses whatever gate every OTHER session is holding, and neither party chooses it.** Three
   sessions commit to one `main` with no branches, so holding a commit back locally is not a
   control over when it ships. Anything that genuinely must not reach the remote before a gate
   has to be uncommitted, or on a branch, and neither is free here.
2. **Deploy.** `emission.py`, `orchestrator.py` and `geometry.py` reach production only through
   `COPY src/ src/` (`Dockerfile:15`), so nothing here is live and none of the six
   live-from-the-tree paths carries it. Until `scripts/deploy.ps1` runs, the floored ladders in
   the step 5 tables keep being emitted on GC. **The first check afterwards is the file's last
   query**, which reads 0 and 0 today: `gated_on_gc` going non-zero is the gate's first
   suppression ever, and `decided_any_product` should run about **5.5x** it off the two shadow
   products (written here as 4.5x until 2026-09-10, from the superseded 18-signal cohort; the
   step 5 recompute measured 22 floored of which GC holds 4, and 22/4 is 5.5. F8).

   ⛔ **BEFORE running `deploy.ps1`, check `frontend/src`, not only the Dockerfile-derived set. A
   deploy of D548 ships whatever is sitting in the frontend working tree to the PUBLIC edge, and it
   is a different build with a different source set.** Raised by a peer 2026-09-10 and verified
   here: `deploy.ps1:327` is `Push-Location $FrontendDir` and `:334` is
   `npm run build -- --outDir dist.next --emptyOutDir`, and vite reads the working tree. So the
   derived manifest at the top of this file bounds the IMAGE and bounds nothing this second build
   touches. `AGENTS.md` already carries the general form of this, that the derived set answers only
   what a rebuild would ship and bounds nothing that is mounted; the sharpening is that
   `deploy.ps1` itself is one of the paths outside it.
   ✅ **`dist.next` is still not the hazard and must not be "simplified" away.** It protects against
   a BROKEN build, which aborts before any container is touched. It does not protect against a
   SUCCESSFUL build of uncommitted source, which is a different failure and the one to check for.

   ⚠️ **Measured on this tree at `8bda7c48`, and the blast radius is one file rather than the
   eleven that are dirty.** `git status --porcelain -- frontend` returns 11 modified paths, of
   which 10 are `.test.ts`. Vite bundles what the app entry imports, and no app module imports a
   test file, so those 10 cannot reach the bundle; `tsc -b` does typecheck them, so the worst they
   do is fail the build, which is the safe direction. The eleventh is
   `frontend/src/features/heatmap/bkh2.ts`, and it **does** reach the bundle: `heatMailbox.ts:10`,
   `fetchHeatmapHistory.ts:18`, `column.ts:10` and `engine/renderState.ts:26` all import it. That
   file is the heatmap wire-format decoder, so a mid-edit copy of it going to the public edge is
   worse per file than the count suggests, not better. It is a peer's in-flight work, not mine, and
   the rule is to wait for them rather than to revert it.
3. **Forward gate 1**, D544's null, re-run once GC has emitted past that deploy. Every figure in
   step 5 is a projection over rows the OLD geometry produced.
4. **Forward gate 2**, the counter-argument, re-run past about 60 floored signals spanning more
   than 15 days. What it has to show before the ruling is reopened is floored signals arriving
   INDEPENDENTLY; today they still arrive in day-clusters.
5. **Forward gate 3**, the cap-versus-floor conflict in OPEN below. It reaches **D552**, which
   must not be closed without reading D548's row first.

**DECIDED**
- ⛔ **The gate reads `risk < min_t1_ticks * tick` directly. It does NOT re-derive the condition
  from the target prices, and my first design did, which was wrong.** `EmissionInputs` gains
  `min_t1_ticks: int = 0`, supplied by the adapter from `_geometry_params()`, which is the same
  `ConstructionParams` object `_apply_mechanical_geometry` builds the ladder from, so the gate
  and the ladder read one number by construction. `emission.py` stays PURE (module docstring
  `:3-8`); a float parameter is not a config import.
  🔑 **Why the price-derived version is wrong, and the test suite is what exposed it.** P4 says
  T1 > 1R implies the floor bound, which is true of `_target_prices` TODAY. But
  `_geometry_fails` is a pure predicate over arbitrary inputs, and "T1 is beyond 1R" is a much
  larger claim than "the stop is under the product's minimum T1 distance". The default fixture
  in `tests/signals/test_emission_decision.py:69` is `targets=[109.0]` on `entry=100, stop=95`,
  carrying its own comment `# R = 9/5 = 1.8`, so a price-derived gate would have failed H4 on
  the all-gates-pass vector every other test in that file is built from. **More to the point it
  would not survive option (c)**, the ladder re-spacing D548 keeps on the table, which makes a
  legitimate 10R T1 the intended output. That is exactly the stopgap the design principles
  forbid. The parameter form says what the ruling means and depends on nothing about how the
  ladder is built.
- ⛔ **The comparison is the naive one in POINTS, and the epsilon I was about to add is not
  needed. My premise was wrong and a probe refuted it before any code was written.** I believed
  `min_t1_ticks * tick` was inexact at GC's real parameters (`30 * 0.10`), which would have made
  a legitimate 30-tick stop read as under its own 30-tick floor, and I was going to compare in
  tick space with a `round(risk / tick, 6)`. Measured 2026-09-10 in
  `<scratchpad>/float_probe.py`: `30 * 0.10` is **exactly** `3.0`, and so are `10 * 0.25` and
  `75 * 0.25`, so all three products' real boundaries compare correctly with no tolerance at
  all. (The value I was remembering is `3 * 0.1 = 0.30000000000000004`, which is a different
  scale; doubles near 3.0 are spaced 4.4e-16 and the error in `30 * 0.1` is 1.7e-16, under half
  a ULP.) 🔑 **And the real justification is stronger than any epsilon: the gate uses the
  identical expression `_target_prices` uses inside its `max()` at `geometry.py:449,454`, so the
  gate fires exactly when that `max` picked the floor over `1R`. The two cannot disagree by
  construction.** The residual is a sub-rounding margin where `max` picks the floor but
  `round(..., 2)` gives the same emitted price; the probe shows every real boundary vector clear
  of it, and engineering for it would be a tolerance nobody can calibrate.
- `min_t1_ticks` defaults to `0`, meaning **inert**, so an omitted parameter fails open. Same
  reasoning as `geometry.py:498-504`'s volatility floor: an absent product parameter is a
  data-quality state rather than a reason to change emission behaviour. The cost is that a
  caller forgetting to pass it silently never gates, which is the false-clean direction, so
  step 2's third test pins the adapter passing the real value rather than only the predicate.
- The reason code is `H4_RISK_UNDER_MIN_T1`, distinct from the existing `H4_GEOMETRY`, so the
  suppressed cohort is countable with one `group by failed_gate` and never pools with a
  direction or monotonicity failure.
- The achieved multiple is written as a new `achieved_r` key on each target dict, and
  `"source"` keeps its existing `"mechanical NR"` text unchanged, so nothing that reads
  `source` today changes meaning.
- D545's recording is satisfied by adding `entry`, `stop` and `targets` to
  `emission._SNAPSHOT_FIELDS`, which puts them in `decision_json` on the attempt row. See P5:
  the comment that currently justifies omitting them is false for exactly the population this
  change creates.
- **7c's four calls, taken at `ca2d043d` and derived in the DONE entry above rather than here.**
  The second decision verifies the geometry and does NOT re-take the tier; the re-plan is
  guarded on `tier_cap_ticks` rather than on the tier label, which moves it BOTH ways; a signal
  gated by the second decision records the code-owned tier where one gated by the first records
  the declared one; and `_decide_emission_safely` returning `None` keeps the first decision and
  emits, which matches the inert contract the rest of the adapter already has. No new reason
  code was added for an unstable re-tier, and the GATED recording was reused in place rather
  than extracted into a prefactor, because a fourth copy was the alternative and an extraction
  on a three-session tree is not free.

**OPEN**
- Nothing blocking the implementation. Two forward gates are recorded in step 6 rather than
  left open here, and step 3 turned up a THIRD, below.
- ⛔ **NEW, found while wiring step 3: the LOW risk cap and the minimum-T1 floor are mutually
  unsatisfiable on all three products, so option (b) suppresses every cap-compliant LOW
  signal.** `construction.py:68-111` gives `low_risk_cap_ticks` 5 / 2 / 12 against
  `min_t1_ticks` 30 / 10 / 75 for GC / ES / NQ, so the cap is strictly under the floor
  everywhere. A LOW-tier stop that satisfies its own cap has `risk <= cap < floor` by
  arithmetic and now fails H4 with `H4_RISK_UNDER_MIN_T1`.
  🔑 **This is a real change in behaviour, not a double negative, because the cap is telemetry
  today and the floor is not.** `low_stop_too_wide` becomes an H11 FAIL only under
  `enforce_construction`, and `config/profiles/gc.yaml:23` is `archetype_construction: shadow`
  while `:22` is `emission_decision: enforce`; D447 measured 52 of 54 LOW signals already
  breaching the cap with none of them declined for it. So before this change nothing about a
  LOW stop suppressed anything, and after it the floor does.
  It does not reopen the ruling: a five-tick GC stop whose T1 sits thirty ticks out is the
  untradeable geometry D548 exists to reject, whatever tier declared it. What it needs is a
  named gate, because the mechanism says the two parameters cannot both be met and neither was
  chosen with the other in view. Goes in step 6 as the third forward gate.
  ⛔ **MEASURED 2026-09-10, and it corrects the framing above rather than the arithmetic: the
  impossible band is EMPTY on GC, so the live blast radius of this conflict is ZERO.** Of the
  five post-sprint GC signals declaring LOW, **none** is inside the 5-tick cap and **none** is
  under the 30-tick floor; their risk runs **38 to 115 ticks**, 7.6x to 23x the cap. All four
  suppressed GC signals declare **MEDIUM**. So the two parameters are inconsistent on paper and
  no LOW signal has ever been written into the band between them, which is the same fact D447
  measured from the other side when it found 52 of 54 LOW signals already breaching the cap.
  🔑 **That downgrades this from a blocker to exactly what it is filed as, a forward gate**: it
  bites the day the stop-selection path starts honouring the LOW cap, which is D552's subject,
  and D552 must not be closed without reading this row first.
- ✅ **CLOSED 2026-09-10. Was: does option (a)'s label reach the trader, or is it recorded as a
  database-and-wire field with no UI? OPERATOR DECISION, F9.** Everything else the review
  returned was a coding decision and mine to take; this one's product is text a human reads, so
  per AGENTS.md it came back. **The operator went with a recommendation of mine, which was to
  give `_format_targets` the multiple.** Shipped at `4437fc3f` red and `eccf763f` green, rendered
  in the Level column as `T1 (10.2R)`. The measurement that framed the question is corrected in
  the findings table above: the card was never showing bare prices, it was showing labelled rungs
  whose multiple nobody could see. The `source: "mechanical 1R"` string is still not rendered and
  deliberately so, since it is the multiple the ladder ASKED for and the trader needs the one the
  rung sits at.
- ⛔ **Completing the council is also the operator's, and it is a second question rather than
  part of the first.** The close review ran one-legged (NEXT item 0). A `fable-*` leg needs
  their authorisation each time, and `codex exec` returned to needing a request when the council
  it was granted for closed, so neither is mine to launch. Either they authorise a second leg,
  or the one-legged review stands with the deviation on the record where it now is.
  ⛔ **AND A PEER SESSION WITH CAPACITY IS NOT A ROUTE AROUND THAT. Offered 2026-09-10 and
  declined, recorded here so a cold reader does not take it later.** `booksmart-terminal-5c`
  offered to run a second leg from its own session once its step 5 lands, and was careful to
  say it would not pre-empt the operator. **The constraint was never capacity.** The
  authorisation is the operator's to give, so asking a peer to launch what I am not authorised
  to launch is the same act carrying a different session's name, and a peer cannot grant what
  the operator has reserved. Declined on that ground rather than on availability. If the
  operator authorises a second leg, they also decide which session runs it. Read the 3:44 AM
  Codex reset in NEXT item 0 the same way: it says when a limit lifts, not when a permission
  does.

---

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| P1. `emission_decision` is `enforce` on GC and `shadow` on ES and NQ, so an H4 failure suppresses on GC only. | **measured** | `config/profiles/gc.yaml:22` `enforce`; `es-draft.yaml:25` and `nq-draft.yaml:25` `shadow`. All three profile files last written `2026-09-05T23:37Z`/`23:22Z`; all three product containers report `.State.StartedAt` = `2026-09-09T15:55:29Z`, so every running process read the profiles as they now stand. | 2026-09-10 |
| P2. The floored-T1 cohort splits ES 1, GC 4, NQ 13 of 18, over 70 post-sprint non-`EP` signals. ⚠️ **SUPERSEDED by step 5's recompute the same day: ES 1, GC 4, NQ 17 of 22, over 75.** The table is live and it grew while this package was in flight; GC's 4 is the only figure that did not move, which is why P3 survives unchanged. | **measured** | Q29, `scratchpad/d548_scope.sql`, over `booksmart_data.signals` since 2026-09-01. Also returns GC min risk **0.300 pts** and NQ max T1 **12.50R**. Recompute: `scripts/sql/d548_forward_gates.sql`, tracked. | 2026-09-10 |
| P3. ⛔ **Option (b) therefore suppresses 4 of 70 today, not 18 of 70** (on P2's recompute, 4 of 75 and not 22 of 75; the point is the same and the ratio moved from 4.5x to 5.5x, which is F8). This is an inference from P1 and P2 and is labelled separately from either. | *inference* from P1 + P2 | P1 gives which product blocks; P2 gives the per-product cohort. Neither alone says this. | 2026-09-10 |
| P4. Every directional signal's `targets` come from `geometry._target_prices`, so a T1 distance greater than R implies the `min_t1_ticks` floor bound, with no other cause. | **mechanism** | `orchestrator.py:3651-3652`, *"`stop_loss` and `targets` are NO LONGER read from the response. Mechanical geometry (`_apply_mechanical_geometry`) is their sole"* source; both the mechanical path (`:3587`) and the LLM path (`:3630`) call it. `geometry._target_prices:449-454` sets T1 to `max(1.0 * risk, min_t1_ticks * tick)`, so T1 > R happens exactly when the floor exceeds R. | 2026-09-10 |
| P5. A gated attempt records **no** entry, stop or targets today, so a suppressed signal cannot be scored against the tape. | **measured** | Q30: of the `signal_attempts` rows since 2026-09-01, 80 carry a `decision_json` and **0** of them mention `entry`. `SignalAttemptModel` (`core/booksmart_data_models.py:98-143`) has no entry, stop or target column, and `_record_attempt_safely` (`orchestrator.py:2007-2060`) passes none. | 2026-09-10 |
| P6. 🔍 The reason it is missing is a comment whose premise is false for this population. | **mechanism** | `emission.py:56-58`: *"Entry, stop, targets and the declared confidence are already on the signal row ... so neither is copied."* True of an EMITTED signal; a gated one has no signal row at all. | 2026-09-10 |
| P7. ⛔ **`H4_GEOMETRY` has never fired. The H4 gate currently rejects nothing.** | **measured** | Q31: `select ... from booksmart_data.signal_attempts where failed_gate = 'H4_GEOMETRY'` returns **0 rows**, all-time. The gated population is `MECH_WAIT` 1940, `MECH_POSITION_OPEN` 128, `MECH_BIAS_INVALID` 47, `SCORE_BELOW_FLOOR` 2. | 2026-09-10 |
| P8. The three products' floors are GC 3.00 pts, ES 2.50 pts, NQ 18.75 pts. | **measured** | `construction.py:68-111`, `min_t1_ticks` 30/10/75 against `tick` 0.10/0.25/0.25. Reproduces D548's worked example exactly: signal 506, GC, entry 4462.1, stop 4461.8, R 0.30, T1 4465.1 = entry + 3.00. | 2026-09-10 |
| P9. `geometry.py` reaches production by `COPY`, so this ships on a deploy and on none of the six live-from-the-tree paths. | **mechanism** | `Dockerfile:15` `COPY src/ src/`. `src/` appears in no `volumes:` block for the three product services. | 2026-09-10 |
| P10. A reason for NOT doing something, per AGENTS.md. **The ladder is NOT re-spaced (option (c)) and the label is NOT shipped alone (option (a)).** | *recorded decision* | Both were put to the operator and both were rejected in D548's row, with the reasons kept there verbatim. This row exists so the omission is legible rather than invisible. | 2026-09-09 |

### What P3 and P7 change, and what they do not

They do **not** reopen the ruling. Option (b) is still the right change, the floored geometry is
still untradeable, and the label half is still needed. What they change is the **claim D548's
mechanism column makes about the blast radius**, which reads *"This REDUCES emission on 18 of
70"*. Measured, it reduces emission on **4 of 70**, because 14 of the 18 are on products whose
emission decision is observational. Both corrections go into D548's row in step 6.
⚠️ **On step 5's recompute the same day the cohort is 22 of 75, so the shadow half is 18 and not
14, and the row's figure to correct is 22 rather than 18** (F8). GC's 4 does not move, so this
paragraph's conclusion is untouched; what moves is the multiple the deploy check expects, 5.5x.

P7 has a second consequence worth stating: since H4 has never fired, this change creates the
first population that gate will ever have, so there is no precedent for how an H4 rejection is
recorded and step 4 is building it rather than extending it.

---

## Steps

Each step names its own verification. Red before green is binding: step 2 is the failing test
committed on its own, step 3 is the code that turns it green.

**1. Prefactor.** `_geometry_fails` returns `str | None` instead of `bool`. Behaviour identical:
every current failure returns `"H4_GEOMETRY"` and success returns `None`. No test file is
touched.
→ verify: `PYTHONPATH=src python -m pytest tests/signals/test_emission_decision.py -q` green,
and `git diff --stat` names no path under `tests/`.

**2. Red.** Five failing tests, committed alone:
- a GC-shaped LONG whose R is 3 ticks against `min_t1_ticks=30, tick=0.1` fails H4 with
  `H4_RISK_UNDER_MIN_T1`, which is D548's own worked example, signal 506;
- a risk of **exactly** `min_t1_ticks * tick` PASSES. The boundary arm, per
  `a-statistic-asserted-only-at-saturation`: a gate asserted only well inside its threshold is
  pinned by nothing, and this is the arm that catches a `<` flipped to `<=`;
- `min_t1_ticks=0` leaves H4 passing on a 3-tick stop, pinning the fail-open default so that a
  later change cannot make an omitted parameter start gating silently;
- `snapshot_inputs` carries `entry`, `stop` and `targets`;
- each target dict carries `achieved_r` equal to its distance from entry over R, on a floored
  ladder where that is NOT the number in `source`. D548's example again: `mechanical 1R` with
  `achieved_r` 10.0.
→ verify: all five fail, and each fails for the stated reason rather than on an import or a
constructor error. Read the failure text before committing.

**3. Green.** `EmissionInputs.min_t1_ticks` plus the predicate in `_geometry_fails`; the adapter
at `orchestrator.py:1967-1992` passing it from `_geometry_params()`; `entry`/`stop`/`targets`
added to `_SNAPSHOT_FIELDS` with the false comment at `emission.py:56-58` corrected; `achieved_r`
added to each target dict at `orchestrator.py:3782-3793`. ⚠️ **`scripts/replay_emission_decision.py:211`
is a THIRD caller of `EmissionInputs` and is wired in the same step**: left on the inert default
it would replay history reporting that the gate did not fire when it would have, which is the
false-clean direction again.
→ verify: `PYTHONPATH=src python -m pytest tests -q` and
`python -m ruff check --no-cache src scripts tests`, both shown.

**4. Mutate.** Per `pin-the-defect`, mutate at the seam the caller observes, not at the line the
test names. At least: invert the floor comparison; drop the tolerance; remove one snapshot
field; drop `achieved_r`. Each applied, killed, reverted, and the survivor count reported.

**5. Recompute.** Re-run the D544 null and the D548 counter-argument query against the ladder as
it will stand, so the row's own numbers are not left describing the superseded geometry.

**6. Record.** D548's row gains the P3 blast-radius correction, the P7 never-fired finding, and
the implementation shas; D545's row gains the P5/P6 measurement, since its "confirm P34 at the
source" step is upstream of a gate that does not exist yet and this change closes a different
half of the same hole. Two forward gates are written rather than left open:
- D544's null is recomputed against the post-deploy ladder once GC has emitted past the change;
- the D548 counter-argument is re-run past about 60 floored signals spanning more than 15 days,
  which is now possible for the GC quarter of them only because step 3 records them.

**7. Close the review.** Added 2026-09-10 after the close review returned `SOUND-WITH-FIXES`,
so it is a step this plan did not originally have and the package is not done without it. The
findings are tabled at NEXT item 0b; the order below is by what unblocks what, not by severity.

- ✅ **7a, the row and the SQL, `94eec315`** (F4, F7, F8). No code, and it comes first because **F8 is Gate 0's
  own acceptance criterion**, so the gate cannot be read until the number is right: D548's row
  says 18 and 4.5x where the recompute measured **22 and 5.5x**. Same pass corrects the gate
  predicate in `scripts/sql/d548_forward_gates.sql` (`:49`, `:103`, `:133-134`) from `t1_r > 1.05`
  to the floor the gate actually fires on, stops hardcoding the GC tick at `:121`, adds the
  missing `instrument like 'GC%'` filter to `gated_on_gc` at `:141-150`, and adds one line to
  the row on the H4-outranks-B1 telemetry discontinuity. ⛔ **Do NOT touch the earlier
  "overstates by 4.5x" clause in that row, which is a different quantity and is arithmetically
  correct.**
  → verify: each corrected query run against the live DB and its rows pasted into the row's
  gate note, since a SQL edit nobody executed is a claim rather than a measurement.

- ✅ **7b, the SHORT arm, `85a4719f`** (F5). `achieved_r`'s `abs()` is unpinned on SHORT: the reviewer applied
  that mutant, watched it survive `7829 passed`, and confirmed the harness by killing 2 with a
  positive control at the same expression. One arm in `tests/ai/test_mechanical_geometry.py`.
  → verify: red first is not available here (the gate exists and passes), so the evidence is the
  mutation: re-apply the reviewer's M8, confirm the NEW arm is what fails, revert.

- **7c, the re-tier fix** (F1, and F2, F3, F6 fall out of it). The enforce re-tier at
  `orchestrator.py:1632-1664` re-plans the geometry and never re-decides, so a cap-serving
  re-plan emits the exact ladder D548 rejects while its own record says `"H4": "PASS"`. Red
  first, and the red test needs **two** structural levels straddling the cap plus a recipe stop
  outside it; one level cannot express the shape, which is why the existing re-tier test does
  not catch this. Green is a re-run of `decide_emission` after a re-tier that moved the geometry,
  which is the more honest fix than re-running `_geometry_fails` alone because the re-plan also
  moves P2's R:R and re-stamping closes F2 for free. F3 corrects the false comment at
  `:1636-1638` and gates on `tier_cap_ticks(final) != tier_cap_ticks(prior)`; F6 reads
  `tick_size` from the same `ConstructionParams` the ladder used, at `:1972-1978`.
  → verify: `PYTHONPATH=src python -m pytest tests -q` and
  `python -m ruff check --no-cache src scripts tests`, both shown, plus a mutation pass on the
  new gate.

- **7d, F9 goes to the operator** and is not mine to take, being a judgement about text a trader
  reads. It stays open in this file until answered.

---

## What this does NOT do

- It does not touch the stop-SELECTION path. D548's own row says the real defect is probably
  upstream, that a 3-tick stop should not have been offered at all, and D552 carries that.
- It does not change `min_t1_ticks` for any product.
- It does not gate emission on the clock. That is D544, its feasibility half is measured and
  recorded as ledger 8.58, and its direction half still needs 8 to 10 weeks.
- It does not deploy. `scripts/deploy.ps1` is the operator's call to schedule; committing this
  changes nothing in production (P9).
