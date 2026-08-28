# Specialist panel: four pending fixes, opened 2026-08-28

**STATUS:** ALL FIVE (P1, P2, P3, P4, P5) plus the timeline opacity fix are
IMPLEMENTED, GREEN, PINNED and PUSHED. **NOT YET DEPLOYED, and the deploy is not
mine** - the operator delegated it to another session. Opened from the
operator's review of the live INTEL - SPECIALISTS page at 06:08Z on 2026-08-28
(GC, ASIA).
**LAST UPDATED:** 2026-08-28

**DONE:**
- `1612a1aa` - the deploy check that preceded this, appended to
  `tasks/specialist-darkness-diagnosis-2026-08-06.md`.
- `71d3dbf7` - this file. P2 diagnosed to a confirmed root cause, two controls
  passed.
- `2dbb152c` - **P1 red.** `tests/ai/test_mech_one_line.py` plus five flipped
  `one_line is None` assertions. 22 failed, 351 passed in `tests/ai`.
- **P1 green (this commit).** `_DEFER_LINE` (19 classes), `_SVI_LINE` (7
  regimes), a required `one_line` keyword on `_mech_finding` and a sentence at
  all 13 call sites; `ConfidenceBar` and the four `.spc-conf*` CSS rules deleted.
  **7099 passed, 27 skipped**; `ruff --no-cache` clean; frontend specialists 58
  passed.
- Verified by command rather than assumed, both asserted by the plan: `one_line`
  needs no schema or wire work (`booksmart_data_models.py:211` is already a
  nullable `Text` column, `repository.py:589` writes it, `history_api.py:722`
  serializes it), and populating it cannot change the brief
  (`mech_directive.py:1009-1016` builds `## KEY EVIDENCE` from
  `_evidence_sentence` off typed fields, and no `f.one_line` read is left in
  `src/`).

- **P1 pinned. 8 of 8 mutants killed**, each by the test meant to catch it. Byte
  level replacement so no line ending was rewritten, byte equality against the
  intended mutant asserted before each pytest run, and the file restored from
  `ae9bed1c` and diffed clean afterwards.

  | mutant | killed by |
  |---|---|
  | M1 `_defer` ignores `_DEFER_LINE` | `test_defer_line_survives_an_unmapped_class`, `test_volume_profile_defer_carries_its_line` |
  | M2 `_defer` emits `one_line=None` | the same two |
  | M3 `one_line` becomes optional | `test_mech_finding_requires_a_one_line` |
  | M4 `_mech_finding` drops the line | `test_mech_finding_carries_the_line_it_was_given` plus 5 dimension tests |
  | M5 a class loses its line | `test_every_defer_failure_class_has_a_line` |
  | M6 a dead entry appears | `test_defer_line_table_carries_no_dead_entries` |
  | M7 a line echoes its enum | `test_every_defer_line_is_prose_not_an_enum_echo` |
  | **M8 a new dynamic failure class** | **`test_the_scan_resolves_every_defer_call`** |

  M8 is the load-bearing one: it is the only mutant that proves the AST scan
  actually fires when a `_defer` argument stops being a literal, which is the
  shape in which this regresses.

  ⚠️ **One harness defect, found and fixed inside the pass rather than read as a
  result.** The first M6 run aborted on my own "prove it applied" assertion,
  which tested that the anchor was GONE from the file. M6's replacement contains
  its anchor as a prefix, so the check was wrong, not the mutant. Byte equality
  against the intended mutant is the correct proof and is what the harness uses
  now. An assertion of that shape fails toward reporting a real mutant as not
  applied, which is the safe direction, but only because it crashed; a softer
  version would have logged NOT APPLIED and read as a gap in the mutant set.

- `0422010e` - **P2 red.** `tests/options/test_zero_gamma_status.py`, eight
  tests. All eight fail on `KeyError: zero_gamma_status`, and in every one the
  PRECEDING assert passes, which is what validates the fixtures rather than the
  test: `_two_sided()` really produces a crossing and the other four really
  produce `None`.
- **P2 green (this commit).** `_zero_gamma_profile` returns
  `tuple[float | None, str]`; `not_computed` at the gate, `bad_spot` at the spot
  guard, `no_contribs` and `one_sided` inside the profile. New
  `zero_gamma_status` key on the snapshot dict, through
  `serialize_options_ladder`, into `LadderBucket` behind a closed-union guard,
  rendered as `NO FLIP`.

  **Three plan claims corrected by measurement, all in the smaller direction.**
  The plan named work that does not exist.

  | plan said | measured |
  |---|---|
  | `history_api.py:487` is the ladder hydrate | `normalize_options_snapshot_history` deliberately EXCLUDES `bucket_metrics` and reads the flat column. The ladder has no DB hydrate at all: `server.py:174,249` replay the cached live event, so `serializers.py:978` covers both paths. |
  | add the key to `frontend/contract/ws_contract.json` | that file enumerates top-level event keys only (`buckets` is one key) and DB column lists. `LadderBucket` fields are not in it. No change. |
  | may need a column plus an alembic revision | none. `engine.py:339` puts the whole per-bucket `snapshot` into `bucket_metrics`, which `repository.py:124` writes to JSONB, so the key persists as it stands. |

  ⚠️ **One approved string changed, and the reason is a correctness fact rather
  than taste, so the operator may want to overrule it.** The plan said render
  `no flip in +/-5%`. The +/-5% is GC's grid alone: `_profile_grid` gives the
  CBOE arm `0.50`, ten times wider, so that label is false on ES and NQ and the
  frontend cannot know which it is looking at. It renders `NO FLIP`, which is
  true on both and fits the narrow `hp-mini` cell, with the width-free
  explanation on the cell's `title`. One string to change if you want it back.

  Four orphaned call sites in `tests/options/test_zero_gamma_vectorised.py`
  unpack the tuple; two of them now also assert the status, which is what those
  two tests are named for.

- **P2 pinned. 9 of 9 mutants killed**, across both runners, each by the test
  meant to catch it.

  | mutant | killed by |
  |---|---|
  | N1 `one_sided` collapses into `not_computed` | `test_a_one_sided_book_reports_one_sided`, `test_one_sided_book_still_returns_none`, +2 |
  | N2 `no_contribs` collapses into `one_sided` | `test_no_usable_contributions_reports_no_contribs`, `test_empty_contribs_returns_none`, +1 |
  | N3 the gate claims it measured | `test_a_gated_off_view_reports_not_computed` +1 |
  | N4 the spot guard drops the key | `test_a_non_positive_spot_reports_bad_spot` +1 |
  | N5 the result dict drops the key | six tests |
  | N6 the ladder serializer drops the key | `test_the_ladder_surfaces_the_status_per_bucket` |
  | N7 the strip never renders NO FLIP | `renders NO FLIP when the profile ran and the book never changed sign` |
  | **N8 any null reads as one-sided** | **both em-dash tests** |
  | N9 the guard accepts any string | `a zero-gamma status outside the set fails closed` |

  N8 is the load-bearing one. Rendering `NO FLIP` for every null is the plausible
  way this regresses, it passes the `one_sided` test, and only an arm asserting
  the em dash on a DIFFERENT null catches it. `test_the_four_blank_causes_are_distinguishable`
  killed four of the six Python mutants, which is what that guard was written for.

  ⚠️ **Two harness defects, both already in `tasks/lessons.md` and both hit
  anyway.** N4, N5 and N6 first reported `NOT APPLIED (anchor x0)`: their anchors
  carried a trailing `\n` and this tree is CRLF, so the anchor matched zero
  times. That is the safe direction only because the harness prints NOT APPLIED
  rather than SURVIVED; the anchors are now normalised to the file's own line
  ending per mutant. And the final restore assertion failed on `engine.py` for a
  reason that was not a lost fix: the baseline was snapshotted from the working
  copy, where `Edit` had written LF, while `git checkout --` restores CRLF. The
  tree was verified clean against HEAD by hand before continuing, and the
  baseline is now taken AFTER a restore.

## P5. The same blank, on the LLM prompt surface

Ruled in by the operator on 2026-08-28 out of the OPEN item below, which had
recorded it as their call because it changes text a model reads rather than text
the panel renders. Scope is the two sites they named and nothing else.

**One premise from that OPEN item was wrong and is corrected here.** It said
`context_engine.py:507` "passes the raw value through and needs no change either
way". True of the value, false of the status: `_build_options_0dte` builds a flat
view from an **explicit key list**, so anything not named there is dropped and
the 0DTE sub-block would have had no status to read. That is one of the three red
arms.

**Rendered text**, and it mirrors P2's `NO FLIP` rather than inventing a second
vocabulary. `one_sided` renders `no flip in profile range`; the other three
statuses, and an absent status on an older snapshot, keep `n/a`. The width is
left unnamed for the reason P2 left it off the panel: the two arms differ 10x
(`ZERO_GAMMA_GRID_RANGE` 0.05 against the CBOE `profile_range` 0.50) and neither
the builder nor the snapshot carries which one ran, so `in +/-5%` would be false
on ES and NQ. `none` was rejected as overclaiming - a crossing can exist outside
the grid, and GC's does, at 4084.2 once the grid reaches +/-20%.

**Three surfaces were checked and only two needed a change.**
`prompt_builder.py:1821` renders `zero_gamma_score`, a hedging-pressure component
on a fixed scale, not the flip level. `telegram/formatters.py:824` and `:881`
render that same score, so the trader-facing message has no blank flip level to
disambiguate and is untouched. That leaves the operator's two sites as the whole
of it.

- `2a7a1e84` - **P5 red.** Seven arms across
  `tests/test_prompt_builder_render_fields.py` and
  `tests/ai/test_context_engine_options_0dte.py`. **Three fail, four pass**, and
  the split is the point: the three red ones are the new rendering and the
  context-engine carry-through, while the four green ones pin that every unknown
  blank still says `n/a`. Those four are what catch the mutant that renders EVERY
  null as one-sided, which is how this regresses and which passes all three red
  arms on its own.

- `b582e884` - **P5 green.** A `_format_zero_gamma(level, status)` helper on
  `PromptBuilder` plus the `zero_gamma_status` key in `_build_options_0dte`; both
  render sites now call the one helper, so the two surfaces cannot drift apart.
  **7114 passed, 27 skipped** (up 7); `ruff --no-cache src scripts tests` clean.

- **P5 pinned. 7 of 7 mutants killed**, each by the arm written for it.

  | mutant | killed by |
  |---|---|
  | **P1 every null reads as one-sided** | **the three `n/a` arms** |
  | P2 the wrong status wins the label | all four rendering arms |
  | P3 the helper reverts to `n/a` | both no-flip arms |
  | P4 a present level is overridden by the status | `test_a_present_level_ignores_the_status` |
  | P5 the options block drops the status | `test_a_one_sided_book_renders_no_flip_not_na` |
  | P6 the 0DTE sub-block drops the status | `test_the_0dte_subblock_renders_no_flip_for_a_one_sided_book` |
  | P7 the flat 0DTE view drops the key | `test_options_0dte_carries_the_zero_gamma_status` |

  P1 is the load-bearing one and it is the same shape as P2's N8: rendering every
  null as one-sided passes all three arms that assert the new text, and only an
  arm asserting `n/a` on a DIFFERENT null catches it. That is why four of the
  seven tests in the red commit were green from the start.

  ⚠️ **A third harness defect, and it is the P2 pass's fix failing.** The pass
  ended on `RESTORE FAILED: prompt_builder.py` again, and the file was again
  fine: 2,403 CRLF against a `HEAD` blob exactly 2,403 bytes shorter, equal once
  normalised, `git diff HEAD` empty. Taking the baseline after a `git checkout
  --` does not help, because that checkout is a NO-OP on a file git considers
  unmodified, which an LF working copy under `autocrlf` is. The comparison is now
  LF-normalised, which is what "did the pass lose the fix" actually asks. Full
  write-up in `tasks/lessons.md`.

- `ef6aafc3` - **P4 red.** Six arms in `FusionStrip.test.tsx`, the chip's first
  tests at all: the file set `brief: null`, so `DirectiveBadge` never rendered.
  **2 failed, 8 passed** - both MECH arms, label and tooltip, on
  `Received: "LLM 3 / code 3"`. The four LLM arms passed from the start, which
  is what proves they are not tautological: they pin the cases the plan's own
  rule would have broken.
- **P4 green (this commit).** `producerOf(cycle)` on the corrected three-conjunct
  derivation, the `title` and the label read off it, module docstring updated.
  **10 passed** in the file, `npx tsc -b` clean, `src/features/intel` **199
  passed across 21 files**.

  ⚠️ **The approved plan's rule for this was wrong and was corrected before it
  was written**, not after. See the P4 section for the derivation and the three
  lines it rests on. Recording the correction here because a plan the operator
  approved is not thereby verified: they ratified reasoning I claimed to have
  done, so the check was still mine to run (D298).

  ⚠️ **The full frontend suite was RED on the run before this one and none of it
  was mine.** `features/heatmap/engine/engineTier.test.ts` returned 5 failed;
  `git status` showed three of the peer session's engine files modified and
  uncommitted, and the same file re-run minutes later is **8 passed**. That is
  the documented shared-tree shape, not a regression. My scope is green by the
  narrower gates above.

- **P4 pinned. 8 of 8 mutants killed**, each by the arm written for it. Every
  anchor matched exactly once, so none was a silent non-application, and the
  LF-normalised restore check passed clean for the first time across three
  passes. Harness: `scratchpad/mutate_p4.py`, run against `1ab7b4d2`.

  | mutant | killed by |
  |---|---|
  | M1 every cycle reads as LLM (the pre-fix behaviour) | both MECH arms |
  | M2 every cycle reads as MECH | all four LLM arms |
  | **M3 a repair no longer demotes to LLM** | **`names the LLM when a repair re-prompted the model`** |
  | M4 shadow mode counts as mech-authored | `names the LLM in shadow mode` |
  | M5 `mech_shadow` stops counting as mech-authored | `names the mechanical synthesizer` |
  | **M6 a missing mech row no longer forces LLM** | **`names the LLM when no mechanical directive was built`** |
  | M7 the tooltip keeps the hardcoded LLM wording | `names the same producer in the tooltip` |
  | M8 the mismatch class never fires | `still flags a producer/code disagreement` |

  M3 and M6 are the load-bearing pair: they are the two conjuncts the approved
  plan's rule omitted, and each is killed by exactly one arm. Had the plan been
  implemented as written, both mutants would have been the shipped code.

- `bc84c77b` - **item 3 red.** The finding rows were the only rows on the
  timeline still reading `0.35 + 0.65 * (confidence ?? 0.5)`, and `confidence`
  has been null on every mech finding since 2026-08-05, so all four rows have
  rendered at a flat **0.675** for three weeks. **4 failed, 9 passed**, measured
  at 0.675 where 1 was expected and 0.415 where 0.5 was.
- `846c0da1` - **item 3 green.** `findingCell` drops the confidence ramp for
  `f.degraded ? 0.5 : 1`, which is the scale FLOW and DIRECTIVE already speak.
  **69 tests across 5 files**, `npx tsc -b` clean.

  ⚠️ **My own first recommendation on this was wrong and I reversed it before
  the operator acted on it.** I leaned toward flattening every present cell to
  1.0 on the argument that no magnitude exists in the mech path, which is true
  (`fusion.py:344` and `:368` give every votable dimension weight 1.0
  unconditionally). Reading `CycleTimeline.tsx:60-170` refuted the conclusion:
  opacity is a LIVE three-level scale, 0.12 absent / 0.5 present-but-unproven /
  1 proven, and FLOW and DIRECTIVE both already speak it. Flattening would have
  left one component with two dialects of the same channel. D298: a
  recommendation is gated before it is offered.

- `cd2452b0` - **P3 red.** Nine arms: five in `CycleTimeline.test.tsx` and four
  in a new `PanelNow.test.tsx`, which is the card's first test file. **4 failed,
  18 passed.** The five that passed from the start are the positive controls and
  the two label arms, which is what stops the set being tautological.
- `707242e5` - **P3 green.** A shared `isNotBuilt` predicate on the one failure
  class; the card keeps full opacity and shows a quiet `NOT BUILT` badge, and
  the timeline cell drops the hatch for a quiet grey while the ROW LABEL carries
  the name. **213 passed across 22 files**, `npx tsc -b` clean.

  **The measurement that sized this.** Over the seven days to 2026-08-28,
  `booksmart_data.staging_specialist_findings`, 383 cycles per dimension:

  | dimension | degraded | rate |
  |---|---|---|
  | **volume_profile** | **383** | **100.0%** |
  | options | 161 | 42.0% |
  | svi | 116 | 30.3% |
  | liquidity | 56 | 14.6% |
  | large_trades | 53 | 13.8% |
  | cumulative_delta | 37 | 9.7% |

  Across the four timeline finding rows that is 653 of 1,532 cells hatched
  (42.6%), of which volume_profile alone is 59%. Removing it takes the page to
  **23.5%**, which is what makes the hatch mean something again.

  ⚠️ **The approved plan named two surfaces and there are three.** It named the
  badge and the hatch and missed `.spc-is-degraded` (`specialists.css:21`),
  which sets the whole card to 55% opacity - so the plan as written would have
  left P1's new one-line permanently faded on the one card where the sentence IS
  the entire content. Same class of miss as P4's, recorded for the same reason
  (D298).

  ⚠️ **The operator objected to the design mid-implementation and was right.**
  Rendering "not built" as a flat grey cell would have collapsed "no rule yet"
  into "no data", which is the exact ambiguity P2 and P5 had just spent two
  commits removing. The answer is that the cell stays quiet and the ROW LABEL
  carries the words, computed from the visible columns rather than hardcoded -
  so the note leaves on its own the cycle a real VP read lands, and F8b retires
  this with no edit here. The cell keeps a tooltip reusing P1's classifier line.

- `0405910a` - **the mutation pass changed the code.** `columns.length > 0` in
  the `unbuiltLabels` filter could not be killed, and reading it showed why: the
  labels render only inside the non-empty branch of the ternary above them, so
  no value of that guard can change anything rendered. Removed rather than
  recorded as equivalent.

- **P3 pinned. 9 of 9 mutants killed**, every anchor matching exactly once and
  the LF-normalised restore clean. Harness: `scratchpad/mutate_p3.py`.

  | mutant | killed by |
  |---|---|
  | M1 the not-built branch is gone (pre-fix) | `spends no alarm styling on a state that cannot clear` |
  | M2 the class name matches nothing on the wire | 4 arms across both files |
  | **M3 one unbuilt column labels the whole row** | **`drops the label the cycle a real read arrives`** |
  | M4 the not-built cell keeps the hatch | `spends no alarm styling ...` |
  | M5 the cell loses its own class | the same arm |
  | M6 the quiet grey is left bare | `names the state on the cell, so the quiet grey is never bare` |
  | M7 the card fades again | `does not fade the card, so the one-line stays legible` |
  | M8 the badge goes back to the red alarm | `states it once, quietly, instead of restating it as an alarm` |
  | **M9 every finding reads as not-built** | **both positive controls, plus 3 item-3 arms** |

  M3 is the load-bearing one: `some` for `every` is the plausible regression and
  it is what makes the label self-retiring rather than a hardcoded stopgap. M9
  exists because mutation never touches the arm asserting that good input still
  passes, so without it the two positive controls would be decorative.

**NEXT:** deploy, and **it is not mine** - the operator delegated it to another
session on 2026-08-28. Everything below is pushed and none of it is live until
`scripts/deploy.ps1` runs. Nothing here touches `config/`, `skills/`,
`.env.prod` or `scripts/docker_autoheal.ps1`, so no live-bind-mount ordering
check applies; `frontend/dist` IS live, which is why no bare `npm run build` was
run on this tree. Plan approved 2026-08-28 at
`.claude/plans/delightful-hugging-knuth.md`, with two of its rules corrected -
see the P4 and P3 sections. Order was **P1, P2, P4, P3** and all four are done.

✅ **The frontend gate runs whole again.** The `ChartEngine.test.ts:2786` TS2352
error recorded here is gone: the parallel session committed that file. `npx tsc -b`
is clean.

✅ **The frontend suite is whole again; the one failure was never this work.**
`src/features/structure/structureLogic.test.ts:242` expected `reactionBadge` to
return `HELD / naked / bull` for `NAKED_HOLD` and got `NAKED_HOLD / neut`. The
operator deferred it on 2026-08-28 ("point 1 we can fix once the other session is
done if it's still open"); re-run the same day, the file is **33 passed**, so the
parallel session closed it. Nothing in this task ever touched
`features/structure/` and the AGENTS.md STOP applied throughout.

⚠️ **Run vitest from `frontend/`, not from the repo root with a path filter.**
A filtered run from the root collects the files but applies neither `setupFiles`
nor the jsdom environment, so all 11 `HedgingStrip` tests fail on
`ReferenceError: document is not defined` and read as a real regression. The
tell is `setup 0ms` / `environment 0ms` in the summary. Unfiltered from the root
is fine, which is what makes this look arbitrary. The same 104 tests pass from
`frontend/`.

**ORDER, and why it changed.** The operator's actual complaint is "the emptiness
in the cards", not the VP row. **P1 alone fixes that on all six cards including
volume profile**, because VP returns through `_defer()` and the defer table
gives it a line. So P1 leads, and P3 shrinks to a cosmetic badge tweak that may
not be wanted once the card reads properly. Ask before building P3.

**DECIDED:**
- The mech classifiers WILL emit a one-line. Operator, 2026-08-28. This reverses
  the M3 decision recorded at `ai/mech_directive.py:1012`; see P1.
- `volume_profile` is NOT in the vote roster and its DEFER costs no conviction
  (`ai/specialists/fusion.py:33-38`, A4). Anything below that reads as a
  conviction cost is wrong.
- `9aef4d1d` is not reverted. It is a correct fix and the zero-gamma loss is a
  consequence of GC's chain becoming complete; see P2.
- GC's zero-gamma grid stays at +/-5%. Make the blank honest instead of widening.
  Operator, 2026-08-28.
- `confidence` is dropped from the card rather than emitted. Recommended by me,
  operator did not dispute. No single scale exists across six dimensions: three
  classifiers have a real numeric predicate and three are identity maps, so one
  column would print six different statistics. The pre-mech value carried no
  measured semantics either - `contract.py:31` scraped `CONFIDENCE: 0.72` out of
  the model's own text. Reversible: the `Finding` field stays, so restoring it is
  a render change.
- **F8b is deprioritized. Operator, 2026-08-28.** It is not unimportant and that
  is not why it has sat: it belongs to the parallel session, which owns
  `indicators/volume_profile/*` (`tasks/fix-plan-2026-08-20.md:133`). It is
  deprioritized here because it is not what fixes the emptiness the operator
  raised. It stays theirs to run.

**OPEN:**
- **The timeline's opacity encoding is now inert, and the fix is a design call.**
  `CycleTimeline.tsx:44-45` scales each cell's opacity by `f.confidence ?? 0.5`,
  and its own docstring at `:7` says the cells encode confidence. Since the mech
  switch on 2026-08-05 every finding's `confidence` is NULL, so every cell has
  taken the 0.5 fallback and the encoding has carried no information for 23 days.
  P1 does not create this and does not touch it. Two honest fixes exist - drop the
  opacity ramp and correct the docstring, or re-encode the cell on something the
  mech path does produce, such as `degraded`. Choosing between them is a UI design
  decision, so it comes back to the operator rather than being taken here.
- Whether P3 is wanted at all once P1 is live (see ORDER above).
- ~~The same ambiguity on the LLM prompt surface.~~ **CLOSED as P5**, operator
  ruled it in on 2026-08-28: "fix this now". See the P5 entry under DONE.

---

## P2. GC zero-gamma has been dark since 2026-08-24. **Highest priority.**

The header's ZERO-G reads blank on GC and has since 08-24. This is a real
defect, not a display gap.

Measured over `booksmart_data.options_snapshots`, 7 days:

| symbol | provider | rows | zero-gamma | call wall | last zero-gamma |
|---|---|---:|---:|---:|---|
| ES | cboe | 259 | 259 | 259 | 04:05Z 08-28 |
| NQ | cboe | 30 | 30 | 30 | 15:44Z 08-27 (NDX RTH close, expected) |
| GC | nats | 227 | **59** | 227 | **10:54Z 08-24** |

Per day on GC, and the step is sharp rather than a drift:

```
08-17 41/46   08-20  5/7    08-23  3/4    08-26  0/47
08-18 43/46   08-21 42/44   08-24 23/37   08-27  0/48
08-19 27/28                 08-25  0/47   08-28  0/9
```

Spot is flat across the boundary (4663-4740 on 08-24, 4624-4740 after), the
walls keep computing on every row, and `oi_coverage` is 0.99+ throughout. So the
chain is healthy and only the flip is missing.

### Root cause, CONFIRMED by recomputation

**`9aef4d1d` "fix(options): walk the og calendar for gc monthly chains",
committed 2026-08-24T10:26:32Z, deployed in the image built
2026-08-24T11:17:13Z.** The last populated GC row is 10:54Z that day, between
the commit and the build, which is the old container still serving. Every row
after the deploy is null.

**That commit is correct and must not be reverted.** It fixed the dark GC
MONTHLY bucket recorded in `docs/gex-ladder-dark-buckets-2026-08-24.md`, where
GC's chain on 08-24 09:30Z was 640 quotes with `monthly` absent entirely. The
zero-gamma loss is a consequence of the chain becoming complete, not of it
breaking.

**The mechanism, measured.** Bucket composition per day, from
`options_snapshots.bucket_metrics`:

| day | buckets present | all | monthly | net GEX | gross GEX | zero-gamma |
|---|---|---:|---:|---:|---:|---|
| 08-21 | 0dte, all, weekly | 596 | - | 361M | 435M | populated |
| 08-23 | 1dte, all, weekly | 480 | - | 290M | 371M | populated |
| **08-24** | + **monthly** | 638 | 160 | 706M | 812M | last day |
| 08-25 | all, monthly, weekly | 771 | 160 | 1,316M | 1,940M | **none** |
| 08-27 | 0dte, 1dte, all, monthly, weekly | 1,073 | 159 | 1,325M | 2,306M | **none** |
| 08-28 | 0dte, all, monthly, weekly | 1,088 | 160 | 1,406M | 2,646M | **none** |

The `monthly` bucket first appears on 08-24 and never leaves. Net GEX triples.
On the latest snapshot the single 2026-09-24 monthly expiry contributes
**+913M of the +1,390M total, 66%, all one sign**, against nine weekly
expirations that sum to roughly +459M.

`_zero_gamma_profile` (`options/engine.py:633-696`) signs calls +1 and puts -1
(`:680`) and returns the sign crossing nearest spot, or None when the profile
never crosses. Its grid comes from `_profile_grid` (`:622-631`), and **the two
arms differ by a factor of ten**: `ZERO_GAMMA_GRID_RANGE = 0.05` on GC/Rithmic
(`engine.py:72`, 201 levels) against `profile_range = 0.50` on the CBOE spec
(`products/base.py:605`, 300 levels).

**Recomputation of the engine's own formula** (`engine.py:684-687` transcribed
term for term) over the latest stored GC chain, 532 contribs, spot 4630.6,
strikes 4465-4860, call OI 52,286 against put OI 22,806:

| grid | profile min .. max | crossings | nearest |
|---|---|---:|---|
| **+/-5%, 201 (shipped GC)** | 2.137e+06 .. 1.556e+07 | **0** | - |
| +/-10%, 401 | 4.734e+05 .. 1.556e+07 | 0 | - |
| +/-20%, 401 | -1.854e+05 .. 1.556e+07 | 1 | **4084.2** |
| +/-50%, 300 (CBOE width) | -1.854e+05 .. 1.556e+07 | 2 | 4080.9 |

The +/-5% row reproduces the production null exactly, which is the control that
the recomputation is faithful. **So the flip is real and sits about 11.8% below
spot, outside a grid that is 5% wide.** Note it sits in a nearly flat tail:
-1.85e5 against a +1.56e7 maximum, 84 times smaller, so it is numerically
fragile as well as far away.

Probe: `scripts`-free, run from the host against
`booksmart_data.options_strike_data` for the latest GC `snapshot_id`.

**Controls run, and both passed.** ES carries a monthly leg too and is 259 of
259, so "the chain gained a monthly bucket" is present on the healthy arm and
is not by itself the cause; what ES also has is the ten-times-wider grid.
The +/-5% recomputation reproducing the null is the second control.

**Ruled out:** gold moving out of its own structure (spot is flat 4620-4740
across the boundary and the walls track it); a dead options feed (227 GC rows in
7 days, latest 04:06Z today, `oi_coverage` 0.99+); the `hedging_data_stale`
class on the options dimension (T20 / D210, a per-process sticky field rather
than a per-snapshot computation); a revert of `9aef4d1d` (it would re-dark the
MONTHLY bucket to recover a level 11.8% away).

### What the fix is, and it is not "restore zero-gamma"

The blank is **arithmetically correct**. GC is genuinely in a strongly
net-positive-gamma regime with no flip anywhere near spot. Two separable halves:

- **Coding, mine to run.** A one-sided book and an uncomputed one are currently
  indistinguishable: both persist NULL through
  `repository.py:117` (`snapshot_data.get("zero_gamma")`) and both render blank.
  The engine knows which it was and throws that away. Make the two distinct so
  the header can say "no flip in range" rather than showing the same blank a
  dead feed shows.
- **Operator's call, because it is a number a trader reads.** Whether GC's grid
  widens toward the CBOE convention, and whether a flip 11.8% from spot in a
  flat tail should be printed at all. Widening to +/-20% would print 4084.2
  today. My recommendation is to make the blank honest first and leave the grid
  at 5%, because a level that far out in a tail that shallow is not a level a
  trader can use, and printing it would look like the feature working.

---

## P1. Mech classifiers emit `one_line`, and possibly `confidence`

**Operator has ruled: the classifiers start emitting.** What follows is the
shape of the work and the one question still open.

### What is true now

`ai/mech_dimensions.py` has one constructor for a live finding, `_finding()` at
`:55-79`, and one for a DEFER, `_defer()` at `:82-102`. Both hardcode
`one_line=None`, `trajectory=None` and `confidence=None`. Every field the panel
cards leave blank comes from those two functions and nowhere else.

`one_line` and `trajectory` are unset **on purpose**, and `_finding`'s own
docstring says so: `## KEY EVIDENCE` renders from a template table rather than
from prose. `mech_directive.py:1012` records the same decision from the other
end - M3 removed the `and f.one_line` guard because the line is now templated.
So this reverses a recorded decision, which is the operator's to reverse.

`confidence` carries **no** such justification. It is silently None, and it has
a live consumer already wired: `orchestrator.py:2582-2584` and `:2912-2914` emit
a `specialist.confidence.{key}` metric whenever it is not None. That metric has
recorded nothing since the mech switch on 2026-08-05.

Last time either field was populated anywhere in the table: **2026-08-05
07:16:40Z**, eight minutes before `mech` mode began.

### Size of the change

14 `_finding(` call sites and 18 `_defer(` call sites in `mech_dimensions.py`.
The signature grows one required argument and each site supplies its own text,
because the whole point is that the line states the predicate that fired.

### Accuracy

A one-line generated from the predicate that already selected the state cannot
disagree with the state: it renders a decision rather than making a new claim.
The risk is register, not correctness - it must read as a mechanism statement
("two-sided book, no wall inside 0.5 ATR") and never as advice.

`confidence` is the part that can be wrong. A mechanical classifier has no
natural probability. Three candidate scales, and only the first is honest:

1. **Margin from the threshold that decided the state**, normalised. Defensible
   and derivable at every site. It is NOT a probability of being right, so
   rendering it as `0.00-1.00` beside a state invites the trader to read it as
   one. If it ships it should be labelled as margin.
2. A fixed value per state. Says nothing; worse than blank.
3. Input completeness. Duplicates `degraded`, which the panel already shows.

**Recommendation: ship the one-line, and ship confidence only as margin with a
margin label.** Open for the operator.

### Does `volume_profile` start showing something?

Yes, but not what the question hopes for. VP returns through `_defer()`, so its
line would say what the DEFER means - the rule is not implemented - rather than
a read of the profile. That is strictly better than today's red `DEGRADED ·
developing_va_unimplemented` badge showing a raw enum, and it is not a working
dimension. VP becomes readable, not votable. The vote needs F8b.

---

## P3. The VP badge renders an always-true condition as an alarm

`volume_profile` is 100% degraded on every cycle and always will be until F8b
writes the rule (`classify_volume_profile`, `ai/mech_dimensions.py:848-878`,
both paths return `_defer`). The flag is on: `developing_va_enabled: true` in
all three templates, repo and container, so F8a shipped and the dominant class
is now `developing_va_unimplemented` rather than `developing_va_disabled`.

The cost is not conviction - VP is not in `_DIM_OF_KEY`, so its DEFER is free.
The cost is that a permanently-true condition renders as a red badge and a fully
hatched timeline row (`CycleTimeline.tsx:127`), which trains the reader to stop
noticing degraded styling anywhere on the page.

**Proposed:** render `developing_va_unimplemented` as a distinct neutral
"not implemented" state, separate from a degraded input. This is a UI decision
and belongs to the operator.

✅ **RULED AND SHIPPED, 2026-08-28.** The operator took the recommendation and
then improved it: a flat grey cell would read as "no data", so the row LABEL
carries the words. Three surfaces changed, not the two the plan named - the card
fade at `specialists.css:21` is the third and is the one that mattered, because
it was fading P1's new one-line. `isNotBuilt` is scoped to that single failure
class in `specialistCycle.ts`, and the timeline note is computed off the visible
columns, so F8b retires both with no edit here. `cd2452b0` red, `707242e5`
green, 9 of 9 mutants killed.

---

## P4. The `LLM n / code n` chip is mislabelled

`FusionStrip.tsx:51-52` reads `brief.dimensionsAligned` and prints it as "LLM".
In the LLM era the brief was LLM-written and the label was true. It now carries
the mech directive's own count, so the chip implies an LLM leg ran when the
`brain_*` columns on the last three GC directives are all null, because none
did. The mismatch class can never fire either.

A relabel. No data defect behind it.

⚠️ **The approved plan's rule for the relabel is WRONG, and the code says so in
prose.** The plan says "label the chip `MECH n / code n` when `briefMode` is
mech-ish, `LLM n / code n` otherwise". `orchestrator.py:2720-2722`, immediately
above `brief_producer`, forbids exactly that inference: *"Provenance is read off
the ARTEFACT, never off the mode. [...] A REPAIR demotes it, because repaired
text is LLM prose re-parsed. D23, mech log."* Two cases break the plan's rule:

| case | why the mode is not enough |
|---|---|
| a **repair** ran | `_reprompt` calls `generate_brief_result` with no override (`:2626-2634`) and re-parses the model's prose (`:2643`), so the count is the LLM's however the cycle was configured |
| the mech build **failed** | `mech_override_kwargs` is `{}` when `mech_directive is None` (`:2607-2612`), so the brain authored the brief even under mech mode |

**The corrected derivation, and it is exact rather than approximate**, because
when the override IS passed `provider` is unconditionally `"mech"` (`:2183`), so
no residual fallback case exists:

```
mechAuthored =
  cycle.mech !== null                                       // a directive was BUILT
  && (briefMode === 'mech' || briefMode === 'mech_shadow')  // ...and passed as an override
  && brief.directiveRepaired !== true                       // ...and not re-prompted
```

Each conjunct traces to a line. `_persist_mech_directive_row` returns early on
`mech is None` (`:2369`), so a mech row exists only when a directive was built;
`shadow` mode writes that row and withholds the override (`:2607-2612`), which
is why `shadow` must read LLM while `mech_shadow` reads MECH. All three are on
the wire already, so the plan's "no backend change needed" holds.
