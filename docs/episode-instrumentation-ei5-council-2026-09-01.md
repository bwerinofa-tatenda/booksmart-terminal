# EI-5 council - merged report - 2026-09-01

Two `opus-reviewer` legs, dispatched concurrently at 15:55Z and blind to each other, over the whole
EI-5 range `8daf94d9..adf4efaa` (twelve commits). Leg A took the defect axis, leg B took
`trace-to-request` and the deploy. Their own reports are
`docs/episode-instrumentation-ei5-council-a-2026-09-01.md` (leg A, 15 findings culled from 24) and
`docs/episode-instrumentation-ei5-council-b-2026-09-01.md` (leg B, 11 culled from 16). Both cite line
numbers against `adf4efaa`, so resolve a citation with `git show adf4efaa:<path>` and not by opening
the working copy, which has moved a long way since.

This file is the merge and the disposition. It is written after the work rather than before it, so
every row below says where the finding landed.

## The verdict, and the thing worth noticing about it

Both legs returned NEEDS-FIXES with no blocker. The interesting result is that **they did not overlap
at all**, and the shape of the non-overlap is the argument for running two axes rather than one
deeper pass.

Leg A found ten real defects in the committed code and nothing about scope. Leg B found six majors
and **not one of them is a defect in the committed code**: they are about what the plan did not ask
for, what the deploy does, and where a decision was routed. A single reviewer asked for both would
have had to hold both frames at once, and the failure mode `trace-to-request` names is precisely that
the defect axis crowds the other one out, because a defect is concrete and a missing deliverable is
an absence.

The clearest evidence that the split earned its cost: leg A's V4 and leg B's M1 are the same subject,
`observed` coverage, reached from opposite directions and disagreeing about what was wrong. Leg A saw
a censored sample inside one detector. Leg B saw three detectors that had never been wired at all.
Neither leg found the other's half.

## Both legs independently reported the `Bash` tool dead

Every `Bash` call was accepted and executed nothing, on both legs, and both fell back to PowerShell
and said so. That is D484 working as designed, and it is the reason these two reports are worth
reading: without the fallback every gate in both of them would have read **false-clean**, because an
empty return from a dead shell is exactly what a passing `ruff` or a clean `git diff --numstat`
looks like.

## Leg A - the defect axis

| # | finding | disposition |
|---|---|---|
| A-V1 | `replay_signal_construction.py:660-667`, an unscoped `signal_attempts` lookup three statements above the one `adf4efaa` fixed. 27% of replayed signals took `decision_json` from another product | **F1, closed.** Red then green, each alone. Numbers reproduced against production before the red arm rather than taken from the report |
| A-V2 | `history_api.py:910-916`, `signal_events` is the one `bd` domain with `keying="optional"` and no `product_stamped`, so the instrument filter is skipped. Live frontend domain | **F2, closed.** Worse than reported: `useSignalEvents` has no `belongsToProduct` guard, so a foreign lifecycle event could attach to a local signal's timeline |
| A-V3 | the `conviction`/`raw_conviction` swap survives because the test helper defaults both to `0.42` | **F3, closed at `821fd7d4`.** The second mutant is the finding: deleting `raw_conviction` from the row dict was invisible to the whole suite |
| A-V4 | `break_accept.py:149-152` sets `observed` only on the ACCEPTED branch, so the DE-7 sample is censored and a fit can only argue the prior upward | **F5, closed at `1c3de6f1` red / `da6cc367` green**, plus `2c362072` for a survivor |
| A-V5 | the shadow sweep's de-dup is keyed on a bare `signal_code`, so a sibling's emission swallows this product's shadow attempt | **V5, closed at `9541896f` / `cd8b4231`.** Latent: 0 of 116 collide today |
| A-V6 | copy semantics on `observed` are unpinned | **V6, closed at `5af8c522`**, and taken first because F4 is what makes it matter |
| A-V7 | the bare-label design intent is unpinned | **V7, closed at `7882a87a`** |
| A-V8 | migration 0042's `downgrade()` is unpinned | **V8, closed at `a8d3ee1d`** |
| A-V9 | gate-write ordering is unpinned | **V9, closed at `353511c4`** |
| A-V10 | the row-dict arm checks one direction only | **V10, closed at `6f631831`** |
| A-V11 | `split_part(instrument, ':', 1)` compares CONTRACT, not ROOT | **D492. Refuted** on mechanism and on tape; one WORD was wrong and is fixed |
| A-V12 | `summarize_signal_events` `total` silently excludes NULL `update_type` | **D492. Refuted by control**, and the absent seam is recorded as the finding |
| A-V13 | step 6 fixes forward and leaves the existing bare rows behind | **D492. Not backfilled**, with a removal trigger in the row |
| A-V14 | a missing `ledger_gate_decisions` costs 0.75s of every flush and raises a CRITICAL | **Folded into step 9's procedure, step 4.** It is why the step names `deploy.ps1` and not `up -d` |
| A-V15 | `coverage` is unstamped too (adjacent, out of range) | **OPERATOR.** Desk-wide coverage scoping is text a user reads |

**R1 to R9 are accepted as ruled out.** Each was checked against the live database or the code rather
than argued, and the two worth carrying are R7 (`pattern_episodes` is a plain relation, not a
hypertable, so 0042's `ADD COLUMN` is metadata-only) and R9 (~370 resolutions a day desk-wide bounds
the gate-write volume at twice that).

**Leg A's open question 2 is answered by F5 itself**, which is why it gets no row: the rejection
branch is exactly the sub-threshold tail the fit needs, and `on_excursion`'s own docstring had ruled
the opposite way for a reason that was right about a START and wrong about a rejection.

## Leg B - trace-to-request and the deploy

| # | finding | disposition |
|---|---|---|
| B-M1 | `observed` reaches 2 of 5 detectors; 1160 of 1682 rows (69%) write `{}` | **F4 plus the remainder, both closed.** See below - the 69% was true when written and is 7.8% now |
| B-M2 | completion criterion 7's post-deploy config read-back is on no list | **F6, closed** as row W0 in `tasks/post-deploy-measurements-2026-09-01.md`, placed above W1 so existing numbers stay citable |
| B-M3 | the emission-message framing decision is routed nowhere, is image-resident, and this deploy makes the message trader-visible for the first time | **OPERATOR.** Its product is text a trader reads |
| B-m1 | `ledger_gate_decisions` ships four columns past the plan's spec | **No action.** Each is a re-fit input and none is derivable from the others |
| B-m2 | the review range is not a clean EI-5 range | **No action.** Correct as reported; the range given was deliberately the whole batch |
| B-m3 | STATUS said "nothing is pushed yet" while half the range is pushed | **Corrected, twice.** The second correction is the one that matters: the replacement text claimed "11 commits of MINE are unpushed", which is a count this working tree cannot produce, since the peer session commits under the same author on the same branch. It now records the branch distance |
| B-m4 | work-order W7 item 1 is still written as an unresolved condition | **Corrected at `ef480d5c`**, settled as a standing rule rather than a conditional |
| B-D1 | `qualified_instrument` changes the Telegram header too, not only the stored label | **MECHANISM REFUTED. Disposition unchanged at no action** - see below |
| B-DR1 | "last and alone" is right about commit ORDER and silent about the WINDOW | **F7, closed** as the six-step deploy-window procedure written into step 9 |
| B-DR2 | step 9 is not a trailing item; without it the batch ships no behaviour change and ES stays dark | **Accepted.** It is why step 9 is a gated hand-off rather than a cleanup |
| B-DR3 | the deploy is 35 commits, not 5, and turns on trader-visible emission delivery for the first time | **OPERATOR** |
| B-DR4 | the four `config/` commits inside the 35 are ALREADY IN FORCE | **Verified clean, and load-bearing.** Writing them up as firing at the recreate inverts the risk of the whole window |
| B-DR5 | all three templates boot under the new D457 validator | **Verified clean** |

## B-D1: the finding is right, the mechanism is not, and the correction runs the safe way

Leg B warned that step 6's `qualified_instrument` would move the trader's Telegram header from
`GCZ6` to `GCZ6:COMEX`, via `_resolve_instrument_label`'s active-instrument fallback.

**It does not, and the header does not change at all.** `telegram/formatters.py:49-53` is the whole
of it: when the payload carries the field, the function returns
`str(value).split(":", 1)[0]`, which strips the suffix. A payload carrying `GCZ6:COMEX` and a payload
carrying `GCZ6` both render `GCZ6`. The fallback leg at `:57-60` is reachable only when the field is
missing or empty, which is not what step 6 changed. The signal header goes through this function at
`:534`, which is the same site B-M3 cites, so the refutation is on the actual path rather than on a
neighbouring one.

Leg B's disposition of *no action* therefore stands, and it stands on a stronger footing than the one
it was given: there is nothing to guard against rather than a change judged acceptable. The reason
this is written up rather than quietly dropped is that a warning about trader-visible output is
exactly the kind that gets carried forward and acted on later by someone who no longer has the code
in front of them.

## B-M1: the 69% was true when it was written, and the residue is 7.8%

Leg B measured 1160 of 1682 rows writing an empty `observed`, of which `LOADING_AGGRESSIVE` was 953.
F4 wired both loading detectors and F5 wired `BREAK_ACCEPT`, which left `FLOW_ABSORPTION` and
`LEVEL_RESOLUTION`. Re-counted against production before the remaining red arm rather than carried
from the report: 124 plus 13 of 1759 rows, so **7.8% uncovered**. The red arms are committed alone at
`c51a8c55` and the fix at `e116cf0c`. Seven mutants were applied and all seven died.

Two things in that close are worth keeping, because both are judgement calls a later session could
reasonably reverse without knowing why they went the way they did.

**The sign on `flow_absorption` is the answer, not a detail.** PROMOTED is the move against the
aggressor and INVALIDATED is the move with him, so an unsigned number reports the size of a result
and not which result it was. That is the same `abs()` that separates SVI from VPIN one directory
over, and it is pinned by a mutant.

**`level_resolution` writes its hold count on every exit, zero included, which is the opposite of
`BREAK_ACCEPT`'s rule.** There an empty dict means the acceptance event never arrived, so nothing
measured the run. Here the detector counts defences itself and watched the whole window, so a zero is
a reading. Without it an EXPIRED contest defended once is indistinguishable from one nothing ever
touched, which is the same censoring F5 removed from `break_accept` and is the split section 8(e)
reads a level's outcome off. Two of the seven mutants attack exactly this, and both are caught only
by the zero arms.

## What is left, and it is not mine

Three items go to the operator, and all three are image-resident, so none can be deferred past this
deploy window.

- **B-M3**, the emission-message framing (`signals/episode_emission.py:72-84`,
  `telegram/formatters.py:534-564`). The product is text a trader reads.
- **B-DR3**, that the deploy is 35 commits and turns trader-visible emission delivery on for the
  first time, taking the platform from zero to roughly 59 signals a week.
- **A-V15**, `coverage` scoping, for the same reason as B-M3.

**Step 9 is held with them, and deliberately.** Its own F7 procedure binds the three template edits
and the deploy into one action, because `config/` is a live bind mount and any restart in the gap
arms ES at 0.40 on the shipped image. Making the edits now and stopping to ask would open exactly
that window. So the edits are prepared and unapplied, in the step 9 hand-off block of
`tasks/episode-instrumentation-2026-09-01.md`.

**Leg B also asked a question that is out of its own scope and belongs to this session**: the other
commits in the 35 include several touching the live signal and delivery path, and whether they have
had equivalent review is not something this council can answer. It is relayed rather than dispositioned.
