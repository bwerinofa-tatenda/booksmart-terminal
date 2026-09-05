# Peer session crossover: Briefs AI regeneration cost comparison

STATUS: DONE
LAST UPDATED: 2026-09-06

Extracted from the peer session's own committed artifacts (`tasks/brief-directive-diagnosis-2026-09-04.md`,
`docs/brief-brier-2026-09-04.md`, D504 and its DE-52..55 children in `docs/work-inventory.md`,
`docs/market-dynamics-ledger.md` §8.36-8.39, the 2026-09-04 entries in `tasks/lessons.md`) plus the
current state of `src/` and the deploy timeline, for the O1/O2/O7 implementation and the ten-option
council review. No file other than this report was edited.

## What the peer built that I would otherwise rebuild

**Two distinct mechanisms ship under "D504 item 2," on two different tables. Do not conflate them.**

| Thing | Where | Commits (red / green) | Touches | Deployed |
|---|---|---|---|---|
| `EmissionDecision.inputs`, a **12-field** snapshot (`_SNAPSHOT_FIELDS`: `panel_aligned`, `panel_opposed`, `brief_bias`, `brief_conviction`, `brief_dimensions_aligned`, `brief_malformed`, `alt_biases`, `bias_status`, `flipped_to_bias`, `veto_reason`, `aligned_onset_direction`, `construction_mode`) | `src/booksmart/signals/emission.py:59-77` (fields, `snapshot_inputs`), `:118-137` (dataclass field) | `00cf8337` / `8009f758` | Not O1/O2/O7 directly - no `trend_1h`, no ATR, no T3 field | Yes (pure `src/`) |
| Adapter stamps `snapshot_inputs(inputs)` into the decision, present-only key so a caller with no snapshot leaves the legacy payload byte-identical | `src/booksmart/signals/emission.py` (same class) | `bda7f8bc` / `2d2a6fdb` | Writes into `signal_attempts.decision_json->>'inputs'`. **This is where "twelve field names" comes from** - it is not the mechanism that carries `trend_1h` | Yes |
| `SynthInputs`, a **22-field** distillation of ctx/fusion/panel/ladder, including `trend_1h`, `trend_30m`, `vol_30m` | `src/booksmart/ai/mech_directive.py:246-283` (dataclass); `src/booksmart/ai/mech_inputs.py:68-104` (`KEYMAP`), `:219-349` (`build_synth_inputs`), `:352-363` (`synth_inputs_json`) | built as part of steps 3-4 below | **O7 direct** - this is the trend_1h carrier | Yes |
| Migration `0044` + ORM column `inputs_json TEXT` on `booksmart_data.staging_mech_directives` | `alembic/versions/0044_mech_directive_inputs.py`; `src/booksmart/core/booksmart_data_models.py:323` | n/a / `103f0ba4`, schema-qualification fixed at `b287c3ae` | O7 direct | Yes, migration ran - see Deploy section |
| Repository writer + both orchestrator call sites | `src/booksmart/signals/repository.py:920-994` (`save_staging_mech_directive`, `inputs_json` param); `src/booksmart/ai/orchestrator.py:2717-2726` and `:3046-3055` (`_persist_mech_directive_row(..., inputs_json=mech_inputs_json)`), fed from `_build_mech_directive_safely` at `:2605`/`:2935` which imports and calls `synth_inputs_json` at `:2326`/`:2345` | `3e4028e0` / `2fc3f8ae` | O7 direct | Yes |
| Shadow-cycle's own arm (mutation-pass addition) | not cited with file:line in the diagnosis doc beyond "the shadow cycle's own arm" | n/a (passed on arrival) / `b50ee805` | O7, edge-case coverage | Yes |

**Nothing found for O1 or O2.** No stop/target/ATR code, and no T3-terminal-state code, appears in
any commit on the D504/item-2/item-3 lineage. The T3 bar sizes (GC 9.00, ES 7.50, NQ 56.25 points,
60-minute window) exist only as a **scoring** definition inside the offline Brier driver
(`tasks/brief-directive-diagnosis-2026-09-04.md` §3.4/§10), not as production stop/target logic -
listed under Measurements below since it is a reusable reference, not a built mechanism.

**Reconciliation of the task's premise sentence.** Two quotes, both about the same claim:

- `tasks/brief-directive-diagnosis-2026-09-04.md:65-72`: "`trend_1h` wants persisting on the staging
  row to unblock DE-55, which is one column on the write path item 2 built."
- `docs/work-inventory.md:734` (DE-55 row): "Corrected gate: persist `trend_1h` on the staging row -
  one column on the write path item 2 already built - then one further run of this script."

Against the code, "one column" is true only loosely. The column that landed is `inputs_json TEXT`
(migration 0044), a JSON blob serializing all 22 `SynthInputs` fields; `trend_1h` is one **key**
inside that blob, not a queryable column of its own. So:

- **Persisted and live**: yes. The writer deployed in the 2026-09-04 ~17:46-17:53 UTC window (see
  Deploy section), matching the calling session's own measured first-populated-row timestamp of
  17:49:29 UTC almost exactly, and `trend_1h` is present on all 12 rows populated that day.
- **Open**: yes, on consumption. `scripts/score_directives.py` (DE-55's named instrument) has
  **zero** references to `trend_1h` or `inputs_json` (grepped directly). Neither does anything under
  `src/booksmart/signals/` (the live emission-scoring path) - a repo-wide grep for `trend_1h` returns
  only the two writer files, `src/booksmart/ai/mech_inputs.py` and `src/booksmart/ai/mech_directive.py`.
  So whichever "score" O7 means - the offline Brier script or the live emission score - **nothing
  reads the field yet**. The write half of O7 is done; the read half is fully open, and it is a
  smaller task than "add a column and a writer" since that half already exists.

## O9, the construction assessment

**Nothing in the peer session's own artifacts.** Checked: `tasks/brief-directive-diagnosis-2026-09-04.md`,
`docs/brief-brier-2026-09-04.md`, `docs/market-dynamics-ledger.md` §8.36-8.39, and `git show --stat`
on every commit in the D504 lineage (`eed28d5d`, `aac9b29f`, `1019bc9b`, `fa1989dc`, `d05af366`,
`f6b11bc7`, `205286ba`, `0224abd1`, `96962229`, `4048910f`, `c6d4c062`, plus the item-2/3 code commits
`00cf8337`, `8009f758`, `bda7f8bc`, `2d2a6fdb`, `103f0ba4`, `b287c3ae`, `3e4028e0`, `2fc3f8ae`,
`b50ee805`, `8f4a551a`). None touches `build_construction_menu`, `_recipe_stops`, `placement_path`,
`_init_placement_path`, or `archetype_construction` in any `config/profiles/*.yaml`. Grepped for
"construction" across the same set of files with no D504-linked hit.

`tasks/fix-plan-2026-08-20.md` was checked specifically per the task prompt: the peer session's only
edit there is an 11-line STATUS correction about two unrelated recommendations (`git show --stat
eed28d5d`). A pre-existing `_recipe_stops` mention at that file's line 1007 predates the peer session
(08-20/08-21 content) and was not touched by it.

**Separately - not peer-session content, but directly relevant and worth surfacing here since it
answers the same question**: the calling/orchestrating session ran its own O9 audit today, in
`tasks/signal-options-2026-09-06.md` (created by `e70fc877`, 2026-09-06T00:35:07+02:00). Its finding,
in brief: of 76 rows in the review window, 0 carry `placement_path`, 0 have an entry-zone line in
`raw_response`. Root cause - the mech path now writes a directive-block render (`<brief_directive>...`)
instead of the LLM trade-plan text `_reparse_entry_zone_bounds`'s regex (`orchestrator.py:187`)
expects, so the match is permanently impossible rather than intermittently strict. The construction
assessment is in `shadow` on all three products; the empty eligible set is therefore not evidence the
assessment is inert, it is a reading through a broken instrument. `_recipe_stops`
(`orchestrator.py:3690`) still calls `build_construction_menu` unconditionally and feeds
`required_stop` into `plan_trade_geometry` (`:3761`) - the construction **machinery** is live and
load-bearing; only the **observer** is dead. That file's own OPEN item: whether
`_path_observer_active` is actually `True` in the running processes, unresolved as of its last update.

## Measurements that bear on the ten options

| Measurement | Value | Citation | Option | Relevance |
|---|---|---|---|---|
| Hourly-ATR coverage | 766/2,424 rows scorable, 1,658 UNSCORABLE; severe session selection - GCQ6 has **zero** scorable overnight rows | `docs/market-dynamics-ledger.md` §8.38 | O1, O6 | An ATR/measured-horizon derivation inherits the same tape holes that null `atr_points` on stale-tape rows; the gap is structural (`public.trades` holes), not incidental |
| WAIT-brief "neither" rate vs. stated constant | ES 43.5% measured vs. 0.30-0.35 stated; GC 26.7% (close); NQ 51.5% | `docs/market-dynamics-ledger.md` §8.36 | O5 | GC's stand-aside number reads near-calibrated; ES's and NQ's read 13-21 points off, in the direction of overstating "something happens" |
| Directional conviction ladder, stated vs. realised | WEAK 0.409/0.250 (n=92); MODERATE 0.578/0.433 (n=30); STRONG 0.708/0.333 (n=6, "says nothing") | `docs/market-dynamics-ledger.md` §8.37 | O3 | Ladder orders correctly (realised rate rises with tier) but overstates ~15 points on both usable tiers; resolution is positive and 1-2 orders of magnitude above the stand-aside arm on all 4 contracts, yet net skill is still negative because reliability dominates |
| Directional skill, held out (leave-one-out) | Negative on every contract: ES ceiling 0.145 / LOO **-0.154**; GCZ6 0.126/**-0.149**; NQ 0.103/**-0.067**; GCQ6 0.562/**-1.358** (n=7) | `docs/work-inventory.md:729` (DE-52 amendment); `docs/brief-brier-2026-09-04.md` §9 | O3 | The in-sample resolution above does not survive cross-validation; peer's own read is "neither established nor refuted," 129 rows over 20 cells is not enough |
| Stand-aside base rate, per product/contract | ESU6 0.365 (n=783), GCQ6 0.334 (n=156), GCZ6 0.249 (n=580), NQU6 0.409 (n=790); disagrees with an earlier narrower-window probe by 7-11 points; the two GC contracts disagree with each other by 8.5 points | `docs/work-inventory.md:731` (DE-54) | O5 | Contract-level heterogeneity means a single per-product constant would average across contracts that behave differently |
| `MECH_WAIT` gate funnel, since 2026-08-21 | `MECH_WAIT` 3,748 NO_SIGNAL; `MECH_POSITION_OPEN` 254; `MECH_BIAS_INVALID` 105; `SCORE_BELOW_FLOOR` 66 GATED; **161 EMITTED** (128 LOW + 33 MEDIUM); 36 SKIPPED no gate; `MECH_WAIT` is 0 of the 161 EMITTED rows | `tasks/brief-directive-diagnosis-2026-09-04.md` (§3.6, corrected); `docs/work-inventory.md:532` | no direct O1/O2/O7 mapping; general volume context for O4/O8 | WAIT directives are declined outright at the gate, not emitted at reduced size. This corrected count itself replaced a bad time-proximity join - see Standing limitations |
| 0.05 unassigned probability mass | Costs nothing; renormalising to 1.0 scores **worse** (0.6812 vs. published 0.6806 on T3; 0.6973 vs. 0.6958 on ATR) | `docs/work-inventory.md:730` (DE-53, CLOSED) | O3 | Premise inversion - closing the residual would cost Brier, not save it |
| Full recalibration ceiling | Overall skill as published -0.022; perfect-recalibration ceiling +0.023; leave-one-out ceiling -0.002 | `docs/market-dynamics-ledger.md` §8.39 | O3 | Bounds how much value a probability-only fix (vs. a resolution-improving fix) can add |
| T3 bar sizes used for scoring | GC 9.00 pts, ES 7.50 pts, NQ 56.25 pts, 60-min window, "first touch of reference +/- T3" | `tasks/brief-directive-diagnosis-2026-09-04.md` §3.4/§10; `docs/market-dynamics-ledger.md` §8.36 | O6 | Built for scoring the brief, not for production stops/targets - a reusable reference point, not a shipped mechanism |

No peer-session measurement was found bearing on O2, O4, O8, O9 (see its own section), or O10.

## Deploy state and the hold

**Operator's verbatim, on the hold**: *"we'll hold the deployment until the other sessions are
done"* - recorded by the peer session at `c1764a7a` (2026-09-04T16:57:20+02:00), corrected at
`66bc32bc` once migration 0044 existed. Independently confirmed at `tasks/operator-rulings.md:4082-4083`
("Verbatim: ... answering my recommendation to hold, which the operator took") and
`tasks/heatmap-zoom-bins-2026-09-04.md:22-23`.

**What was held**: rulings 3 and 5, and all of item 2 (the two mechanisms above), all in `src/` and
`alembic/`, needing an image rebuild; migration 0044 means the deploy also runs a schema change
(additive, nullable, unindexed, idempotent, with a real `downgrade`). The standing blocker named at
hold time was unrelated to D504: the COB session's pre-deploy council REJECT
(`docs/cob-predeploy-council.md`, a frame-clock blocker in `heatmap.py`) - "nothing here depends on
going out first."

**Hold lifted**: `tasks/operator-rulings.md:4137`, "the hold is LIFTED and the deploy runs after the
17:30Z cash close"; `tasks/heatmap-zoom-bins-2026-09-04.md:74`, "HOLD LIFTED 17:06Z... Both sessions
reported done."

**Deploy landing**: `87f06f90` (2026-09-04T19:46:13+02:00 = 17:46:13 UTC, "stamp the deploy start")
and `d455076c` (19:53:05+02:00 = 17:53:05 UTC, "record the deploy landing and its verification").
This window brackets the calling session's own measured first-populated `inputs_json` row
(2026-09-04 17:49:29 UTC) almost exactly - strong corroboration the migration and writer went live in
this deploy.

**Current state**: the writer side of item 2 (both mechanisms) is deployed and live, as of
~17:46-17:53 UTC on 2026-09-04. The diagnosis doc's own DEPLOY sentence ("rulings 3 and 5 and all of
item 2 are in `src/`, so they need the image and are not live") describes the state at first commit
(`eed28d5d`, 11:52:30+02:00, well before the hold and the deploy) and was never updated even though
the file's own last commit (`c6d4c062`, 20:03:50+02:00) postdates the deploy by over two hours - read
that sentence as stale relative to the file's own later edits, not as current fact.

**Consumption side, confirmed by direct grep**: `scripts/score_directives.py` has zero references to
`trend_1h` or `inputs_json`; a repo-wide grep for `trend_1h` returns only the two writer files. So
persistence is live, but nothing reads the field back yet, anywhere.

## Standing limitations

- **`signal_attempts` carries no `cycle_id`**, so a signal cannot be joined to the directive that
  produced it (`tasks/brief-directive-diagnosis-2026-09-04.md:78-81`, restated `:296-298`). This
  already cost the peer session real accuracy: the diagnosis doc's first draft (§3.6) reported
  emission-by-directive-type splits (39 from WAIT, 100+28 from directional) that could only have come
  from a time-proximity join, which both mis-attributed and over-counted (167 reported vs. 161 actual
  rows) - corrected in the same file by querying `signal_attempts` directly instead of joining. "Item
  2 did not close that; it made each side self-describing instead" (`:80-81`) - the new snapshots let
  a row explain itself without a join, but the join capability is still absent.
- **Two distinct "inputs snapshot" mechanisms exist side by side under the same "D504 item 2" label**
  (12-field `EmissionDecision.inputs` on `signal_attempts.decision_json`, no `trend_1h`; 22-field
  `SynthInputs`/`inputs_json` on `staging_mech_directives`, has `trend_1h`). A future reader asking
  "does the inputs snapshot carry field X" must specify which table.
- **A gate that names an instrument must be checked against that instrument's schema before it is
  offered.** The peer's own lesson (`tasks/lessons.md:8386-8404`) generalizes DE-55's error: "the gate
  named a column, and a gate that names a column is answerable by `information_schema.columns` before
  the sentence is finished." Applies directly to any new gate O1/O2/O7's implementation writes.
- **ATR coverage is severely session-selected** (see Measurements table) - an ATR/measured-horizon
  fix for O1 or O6 inherits a documented structural tape-hole problem, not an incidental one.
  `docs/market-dynamics-ledger.md` §8.38 cites the same `public.trades` hole fact recorded elsewhere
  in this codebase's memory (`trades-table-has-permanent-rth-holes`).
- **The construction assessment's observer is confirmed dead** (calling session's own audit, not
  peer content, restated here because it is a fact a successor needs): the regex-based entry-zone
  parser can never match the mech path's directive-block render, so evidence collection has been zero
  for the whole review window while the underlying stop-geometry machinery remains live.

## DE-52 to DE-55

| DE | Question | Original ruling (2026-09-04) | Gate | Current state |
|---|---|---|---|---|
| **DE-52** | Does the SVI neutral quantile move? | LEAVE IT, on the peer's recommendation; operator asked it auto-reopen at item 3's first score | First `scripts/score_directives.py` report | RUN 2026-09-04, does **not** close the row. Directional resolution positive and 1-2 orders of magnitude above stand-aside on all 4 contracts, but the arm loses to climatology on **reliability** (WEAK/MODERATE stated ~15 pts high) and leave-one-out held-out skill is negative on every contract. New gate: recalibrate + score a month + a counterfactual quantile pass over stored history. Also now carries ruling 2's reopen trigger (a dropped ruling; reconsidered if the arm turns positive held-out on a larger sample, via DE-54's four-week re-run) |
| **DE-53** | Is the 0.05 unassigned probability mass intended? | (open at time of writing) | First `scripts/score_directives.py` report | **CLOSED 2026-09-04** - premise inverted: the residual earns +0.0006 to +0.0014 Brier vs. renormalising to 1.0. Ruled to leave it |
| **DE-54** | Restore the stand-aside probability as a measured per-product rate? | Constant 0.30 removed now, on the peer's recommendation; publishing a measured rate instead is the deferred half | First report + a second run >=4 weeks later; decision rule stated in advance: if any per-product rate moves >~5 points between runs, no publishable constant exists | RUN 2026-09-04: ESU6 0.365, GCQ6 0.334, GCZ6 0.249, NQU6 0.409 - disagrees with an earlier probe by 7-11 pts, and the two GC contracts disagree with each other by 8.5 pts. STRENGTHENED same day: per-cell recalibration transfers well out-of-sample on this arm (large n) but the ceiling is tiny (0.002-0.004) and does not touch the stability-across-time question. Four-week re-run gate unchanged |
| **DE-55** | May price trend CARRY a regime, not just veto one? | Fix the prose now, defer the mechanism | First report, on cycles with directional `trend_1h` + non-directional flow | **BLOCKED 2026-09-04 as written**: `staging_mech_directives` had 31 columns, none named `trend_1h` - gate unmeetable, logged as the peer's own error (D298 pattern: a ratified gate that was never schema-checked). Corrected gate: persist `trend_1h` (shipped same day as `inputs_json`) then re-run the script. **Still not runnable**: `scripts/score_directives.py` has zero references to `trend_1h` or `inputs_json` even though persistence is now live |

## What I could not establish

- **`docs/prompt-hash-provenance.md`, named as a known artifact of this peer session, does not read
  as one.** Its full history (`git log --follow`) is 3 commits: `2006322e`
  (2026-09-04T19:39:43+02:00, "skills(liquidity): teach the book regime block," about D499's
  book-regime block for the liquidity specialist), `c2fd486d` (2026-09-02), `4200154f` (2026-08-26).
  None touch D504, briefs, mech directives, or the inputs-snapshot work; the one 2026-09-04 commit is
  same-day but a different subject and reads as a different concurrent session's work. Flagging this
  rather than force-fitting it.
- I did not read `tasks/brief-directive-diagnosis-2026-09-04.md` (63 KB) end to end. I read it in
  targeted passes covering the STATUS block, §3.6, §5.8/DEPLOY/OPEN, §6.1's commit table, §7's item-3
  design and sweep results, and the `cycle_id` lines - a large majority of the file, but not all of
  it (roughly §1-2, most of §4, and parts of §5 and §8 were not directly read). A measurement or
  ruling sitting only in one of those stretches would not be reflected here.
- I did not read `docs/brief-brier-2026-09-04.md` (23 KB) in full, only via targeted grep context
  (DE-55, the recommendations list, its single commit). Everywhere I could cross-check it against the
  ledger entries and the work-inventory DE rows, the two agreed; I did not verify there is no further
  nuance in the unread parts.
- Whether `_path_observer_active` is actually `True` in the currently running processes is explicitly
  still open per the calling session's own `tasks/signal-options-2026-09-06.md` OPEN item. Out of
  scope for this peer-session extraction; not attempted here.
