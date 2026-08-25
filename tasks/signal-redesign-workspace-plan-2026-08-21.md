# Signal redesign workspace: build the artifact into the shared design page

The operator is opening a redesign of signal generation (observation layer, episode
detectors, running bias/conviction state, decision matrix with calibrated
probabilities). Before any of that is designed in earnest, the shared workspace gets
built: the regime-cascade artifact is extended with per-indicator "what the system can
see" sections and the redesign concepts, so operator doctrine can be captured against
it indicator by indicator. This file is the plan and the progress log for that build.

## STATUS

STATUS: §9 BUILT. All six steps of §9.5 are committed and green. The refill
tracker, the clip statistic and the persistence path are in the tree behind no
flag, the mutation pass kills 18 of 18, and the full suite is 6324 passed / 27
skipped at bbd05515. NOT DEPLOYED, by design: it joins the §9.6 queue rather
than forcing its own recreate, and migration 0038 must go with or ahead of that
image, never after it. ALL 25 OPERATOR QUESTIONS ARE ANSWERED (D372); the
artifact fold is the only piece of that item still open, and it is gated on the
operator choosing between the page and the paused explanation document
LAST UPDATED: 2026-08-22, the 25 answers recorded, then folded into the artifact

DONE:
- Spec opened and committed (4aaeb84f).
- All three Sonnet explorers returned; decisive citations spot-verified with direct
  Reads (ladder forced-on at `tracker.py:542-553`; SVI divergence mapping at
  `mech_inputs.py:87`; ledger 1.1-1.4; `near_max_ticks` in the current draft
  templates; skills/ five-state grep = zero; live `marker_state` distribution from
  production Timescale).
- Plan body written in full: implementer contract, artifact structure, fact blocks
  2.1-2.8, funnel paragraphs 2.9, doctrine block 2.5.1 (F16 verbatim),
  interpretations 3.1-3.7 with numbered operator questions, Part five 5.1-5.6,
  implementer verification, findings §7. (Committed with this block; sha in the log.)
- Ledger entry 1.20 written from the live `marker_state` distribution (7d9d6f97).
- ARTIFACT BUILT AND PUBLISHED, same URL, same favicon, same title. Part four is
  seven indicator sections (4.1 liquidity through 4.7 options), Part five is the
  redesign proposal 5.1-5.6. Added: masthead process line, five-chip table of
  contents, two new mermaid diagrams (the observation pipeline, and STOP_RUN_RECLAIM
  as a sequence). The 23 numbered questions are live on the page.
- All five §5 verification gates green, in order:
  1. grep pass - all 28 `Implementer grep` identifiers return >=1 file in `src/`;
     no dead anchors.
  2. transcription pass - 43 VERBATIM passages extracted from the published HTML and
     substring-matched against this plan: 43/43. Checker at
     `<scratchpad>/verify_transcription.py`.
  3. theming - zero colour literals outside the token blocks except the pre-existing
     `.plate`; zero inline `style=`; every `var(--token)` used is defined in the bare
     `:root`, and both dark blocks are present.
  4. structure - 5/5 TOC anchors resolve, 7/7 mermaid blocks inside `.plate`, 16/16
     tables inside `.tablewrap`, div/section/table/pre/p all balanced, no en dash or
     prose double hyphen.
  5. published to https://claude.ai/code/artifact/1a95722d-6928-4b63-890f-b6751bb04f7d
- Finding 7.4 recorded: the iceberg suite is built, tested and dark; the meta-order
  clusterer is the live loading primitive (b3948e3d).
- §8 authored: the 5.7 loading-family spec, with the two operator rulings of the
  mid-turn "my calls" message recorded in §8.0 (loading never emits alone; decay
  shape taken as recommended). Ledger entry 1.21 written the same turn (31aa2dd5,
  b669bceb).
- 5.7 BUILT AND PUBLISHED to the same URL. The favicon and the title are
  unchanged. It carries
  the armed-state reframe, the three episode definitions, the LOADING_TO_BREAK
  sequence diagram with its refuted branch, the risks-and-log-first paragraph, the
  settled-at-the-desk callout, the iceberg paragraph, and Q-LOAD.1-2.
- Gates, §5 plus §8.6, all green:
  1. grep - all ten new identifiers alive in `src/`; `IcebergEngine` exactly two
     files repo-wide, as §8.6 requires.
  2. transcription - 58/58 (43 prior plus 15 from 5.7). The checker gained a 5.7
     extractor bounded by the section's end marker, and its normalizer now treats
     em-dash SPACING as insignificant: the plan is linted to Google's unspaced form
     while the page has always set the dash with spaces, and that is presentation,
     not wording.
  3. theming - no colour literal outside the token blocks except the pre-existing
     `.plate`; no inline `style=`; every token defined in the bare `:root`. No CSS
     was added: 5.7 reuses `.section`/`.col`/`.eyebrow`/`.plate`/`.platecap`/
     `.callout`/`.qs`/`.qrow`/`.qid`/`.m`.
  4. structure - 8/8 mermaid inside `.plate`, 16/16 tables wrapped, 5/5 anchors
     resolve, div/section/table/pre/p balanced, no en dash.
  5. republished to the same URL.
- D353 allocated: the iceberg suite stays retired, with the measured anatomy as its
  reasoning. It does NOT delete the suite.
- §9 authored: the hidden-size sensor build plan (refill tracker with episode
  endings, clusterer clip statistic; reload sequencing parked to the family build).
  Six calls in §9.0, D358 allocated for the separate-event shape. The found fact
  driving it: `dynamics.py:383` gates on net impact, so refill windows are
  structurally invisible today and calibration cannot come from stored history.
  Page block "What the iceberg leaves behind" folded into 5.7 and republished;
  the ruling registered in `tasks/operator-rulings.md`. (Committed with this
  block; sha in the log.)

- §9.5 step 1 DONE (95701478). `tests/test_refill_tracker.py` committed RED on its
  own, 16 tests, failing with `ImportError: cannot import name
  'LiquidityRefillEvent'`, which is the stated reason.
- §9.5 step 2 DONE (8d4a1e3e). `LiquidityRefillEvent` in `core/types.py`,
  `RefillTracker` in `indicators/liquidity/refill.py`, five wiring edits in
  `dynamics.py` (import, construction, `on_trade` fan-out, `_snap_levels`, the
  `observe_window` call ahead of the threshold gate, `reset_session`). Full suite
  6302 passed / 27 skipped, ruff clean, both shown.
- Two corrections to §9.2 taken as coding decisions during step 2, both now in the
  code and pinned by a test:
  1. The sensor is driven by the TRADE map, not by a pass over the accumulators.
     `_compare_levels` skips a zero delta, so a level restored between two
     sub-comparisons produces no accumulator at all, and the spec's original
     wording would have blinded the sensor to the fastest refills. The first test
     asserts `_accumulators == {}` mid-window to hold this.
  2. `_qualifies` gained an explicit rests-nothing gate. The ratio divisor carries
     a floor of 1 so it cannot divide by zero, which let any print at a price the
     book never showed clear a ratio of 1.0 and pass the flat-net test as well,
     since nothing to nothing is flat. Surfaced by the robustness test, pinned by
     `test_a_level_that_rests_nothing_opens_nothing`.

- §9.5 step 3 DONE (1660058f red, c25e7d23 green). `clip_profile` lives in
  `concentration/metrics.py` beside `concentration_hhi` and `top_burst_share`,
  and BOTH placements call it, so the price-level reading and the burst reading
  cannot drift. The refill tracker's private copy is deleted in the same change.
  `_Burst` carries a 512-deep print-size deque (memory only, `prints` still
  counts every trade) and `completed_bursts()` is new.
- §9.5 step 4 DONE (f694dbd1 red, 7a568b2c green).
  `LiquidityRefillEpisodeModel` plus `liquidity_refill_event_to_row_dict` in
  `core/models.py`, the `refill_episodes` key in `batch_writer._TABLES`,
  `_persist_liquidity_refill` and its subscription in `main.py`, and migration
  `0038_refill_episodes` on the 0037 head.
- The first full-suite run after step 4 came back 1 failed, 6319 passed, and
  the one failure was a pre-existing gate catching this change correctly:
  `test_0005_covers_all_core_model_tables_not_already_migrated` asserts that
  every public-schema model on the shared `Base` is named by migration 0005,
  and `refill_episodes` is owned by 0038. Closed by adding it to that test's
  `PREEXISTING_MIGRATION_TABLES` with the owning migration in the comment,
  which is exactly the shape of the two entries above it (`heatmap_columns`
  from 0035, `active_contract` from 0036). Worth recording because the gate is
  the only thing in the suite that would have caught a model shipped with no
  DDL anywhere, and it fires on the model rather than on the migration.
- `at_key_level` verified live rather than assumed. `refill.py` reads
  `kl.get("bucket_start", 0) <= price <= kl.get("bucket_end", 0)`, which is
  silently always False if the key-level dicts lack those keys.
  `clustering.py:535-536` (`_build_resting_level`) and `:829-830` both set
  them, and `dynamics.py:448` indexes `matched_kl["bucket_start"]` unguarded
  on every marker flush in production, so the keys are present by proof rather
  than by convention. The idiom is copied from the shipped path, not invented.
- One §9.4 spec item deliberately NOT built, taken as a coding decision: the
  separate `refill.persist_failed` log. Measured, the existing writer already
  holds that contract: `batch_writer.add` returns a bool and never raises, and
  the flush path catches every exception, logs `recorder.batch_write_failed
  table=refill_episodes` and calls `on_loss`. A second log key on top would be a
  second answer to a solved question, and mirroring the marker exactly is what
  §9.4's own primary instruction asks for.
- The migration is safe to apply EARLY and MUST NOT be applied late. It creates
  a table nothing yet writes, so it can go ahead of the image; but once the
  image carrying the subscription ships without it, every episode is queued
  against a missing table, the batch flush raises, and the writer swallows it as
  a logged drop. That is silent loss with no crash, on the one signal that
  cannot be recovered from history. Recorded in the migration docstring.

- §9.5 step 5 DONE (bbd05515). 18 mutants, applied one at a time against
  `tests/test_refill_tracker.py`, `test_refill_persistence.py`,
  `indicators/test_meta_order_clip_sizes.py`,
  `indicators/test_meta_order_clusterer.py` and `test_large_trade_meta_order.py`
  (baseline 73 passed). Runner at `<scratchpad>/mutate.py`; it reverts from git
  in a `finally` and prints the tree state at the end, which read `clean` on
  both passes. FIRST PASS: 14 killed, 4 survived. SECOND PASS after the four
  tests were written: 18 of 18 killed.

  | # | Mutation | Killed by |
  |---|---|---|
  | M01 | `ratio_floor` gate never fires | `test_light_volume_at_a_level_opens_nothing` |
  | M02 | `net_flat_fraction` gate never fires | `test_a_level_that_is_eaten_and_not_replaced_opens_nothing` |
  | M03 | rests-nothing gate removed | `test_a_level_that_rests_nothing_opens_nothing` |
  | M04 | near cut removed from `_qualifies` | `test_a_far_level_opens_nothing` |
  | M05 | `min_traded_contracts` floor removed | `test_a_tiny_level_eaten_by_a_tiny_print_opens_nothing` (NEW) |
  | M06 | gap tolerance removed | `test_the_episode_ends_faded_when_nothing_decisive_happens` |
  | M07 | CONSUMED_THROUGH branch dead | `test_the_episode_ends_consumed_through_when_price_crosses_the_level` |
  | M08 | PRICE_LEFT branch dead | `test_the_episode_ends_price_left_when_the_defence_works` |
  | M09 | PULLED branch dead | `test_the_episode_ends_pulled_when_the_size_leaves_untouched` |
  | M10 | FADED replaced by PULLED | `test_the_episode_ends_faded_when_nothing_decisive_happens` |
  | M11 | episode side inverted | `test_the_side_is_fixed_at_open_and_survives_the_mid_crossing_it` (+3) |
  | M12 | `collapse_fraction` never reached | `test_the_episode_ends_pulled_when_the_size_leaves_untouched` (+1) |
  | M13 | clip tie-break flipped to smaller | `test_clip_profile_breaks_a_tie_toward_the_larger_size` |
  | M14 | clip non-positive filter removed | `test_clip_profile_ignores_non_positive_sizes` |
  | M15 | burst deque capped at 4 | `test_a_crowd_burst_reports_a_scattered_clip_profile` |
  | M16 | modal share rounded to 0 dp | `test_clip_profile_keeps_four_decimal_places_of_share` (NEW) |
  | M17 | `book_oscillation` on stacking alone | `test_stacking_without_pulling_is_not_oscillation` (NEW) |
  | M18 | `_prune_clips` no longer prunes | `test_prints_before_the_episode_do_not_enter_its_clip_profile` (NEW) |

  The four survivors were not near-misses, and what they have in common is
  worth carrying: each was a behaviour every existing assertion was
  ACCIDENTALLY INSENSITIVE to. M16 survived because every other share
  assertion is either exactly 1.0 or a range, and both read the same at 0 and
  at 4 decimal places. M17 survived because the core test holds stacking and
  pulling both at zero, where AND and OR agree. M05 survived because no test
  used a level small enough for the scale-free ratio to matter. M18 was the
  one that was not merely unpinned but mis-labelled: it sits under
  "Housekeeping" and reads as a memory bound, while a price is reused all
  session, so stale samples would have opened the next episode at that price
  reporting a clip profile describing prints that were not part of it.

- §9.5 step 6 DONE. Four gates, all at bbd05515:
  - `PYTHONPATH=src python -m pytest tests -q` = **6324 passed, 27 skipped**,
    exit 0, 595s.
  - `python -m ruff check src scripts tests` = **All checks passed!**
  - Emoji sweep: `refill.py`, `metrics.py`, `clusterer.py`,
    `0038_refill_episodes.py`, `test_refill_persistence.py` and
    `test_meta_order_clip_sizes.py` are **pure ASCII**.
    `test_refill_tracker.py` carries U+2500 x421, which is the box-drawing
    section rule the sibling test files already use, and no emoji.
    `test_core_postgres_migration.py`'s U+00A7 and U+2014 are on pre-existing
    lines; the two lines this build added there are ASCII.
  - `python scripts/vale_changed.py --base 8d4a1e3e~1 -- tasks alembic` = 5
    alerts on changed lines, **none in any file this build touched** (all five
    are the other session's `heatmap-phase-2`, `lessons.md` and
    `mech-input-path-diagnosis`).

NEXT:
- **DEPLOY, and it is the only thing left on §9. HELD, not cancelled.**
  Operator ruling 2026-08-22, "dont deploy from here", clarified the same turn
  and recorded in `tasks/operator-rulings.md`: the hold is because other
  sessions have work in flight, and "when that work is done we can deploy".
  A deploy recreates every service, so one run mid-flight ships whatever any
  session has committed and makes any later fault unattributable between them.
  **Confirm with the operator before running it**; a quiet tree is not the
  release signal.
  The build sits in the tree
  and reaches nothing until an image carries it. It joins the existing §9.6
  queue (F1 `e4c4eb7`, F2 `e0d5637`, F3a `69f9716`, F7 `da45b9f` + `a63cb16`,
  F8a `0c8ad7b` + `3bfecee`) rather than forcing its own recreate. Ordering
  that is not negotiable: **migration 0038 goes WITH or AHEAD of that image,
  never after it.** Early is safe, because it creates a table nothing yet
  writes. Late is silent data loss, because `main.py` already subscribes
  `_persist_liquidity_refill`, so every episode queues against a missing table,
  the flush raises, and `batch_writer` swallows it as a logged
  `recorder.batch_write_failed` with no crash to notice it by. `deploy.ps1`
  already runs migrations from the freshly built image before it recreates
  (`:477-559`), so the script's own order is correct and must not be taken
  apart.
- **OPEN WORK: pick a surface for refill, AFTER the deploy and after the table has filled.**
  D371, operator ruling 2026-08-22 going with the recommendation to deploy first
  ("ok noted, we'll deploy first and pick later, record this somewhere as open
  work"), in answer to their question *"perhaps we can add refills as a marker on
  the main chat?"* 🔑 **The gate is a measurement, not a date.** Query the episode
  rate and the per-episode `EXTEND` count out of `refill_episodes` before choosing,
  because both are unmeasured today and both decide whether a push surface is
  tolerable: `OPEN` / `EXTEND` / `END` is three messages minimum per episode at an
  unknown frequency. Candidates, each carrying the desk recommendation that stays
  the desk's per D298: **(A) a chart overlay** at the price level for the episode's
  life, recommended, costing a WS event type, a serializer, a `ws_contract.json`
  entry, a history route and an overlay module shaped like
  `frontend/src/features/chart/overlays/stackPull.ts`; **(B) Telegram**, one
  formatter plus one `subscribe`, and the only candidate that reopens §8.0, bounded
  to `END` phase only and into the existing `liquidity_marker` thread if it is taken
  at all; **(C) an annotation on the next event at that level**, which honours §8.0
  in its own words at the cost of a level-keyed live store. ⚖️ **Do not re-propose
  folding refill into the `LiquidityMarkerEvent` message.** It is ruled out by
  construction, not on cost: `core/types.py:548-550` records that the marker flush
  gates on net book change and a refilling level nets to about zero, so there is no
  marker to attach to, and that blindness is why this sensor exists. ⚠️ Refill
  currently reaches **no** surface - four files under `src/booksmart` and neither
  `websocket/serializers.py` nor anything under `telegram/` - so every candidate is
  new wiring rather than a config change.
- **A recreate detonates any staged `.env.prod` edit** (D305). Run the cheap
  discriminator before deploying: if `(Get-Item .env.prod).LastWriteTimeUtc` is
  earlier than `docker inspect <c> --format '{{.Created}}'` for every
  container, nothing is staged and no diff is needed.
- ~~Operator answers the Part-four questions (Q-SVI, Q-DLT, Q-ABS, Q-LGT, Q-LIQ,
  Q-VP, Q-OPT) and, once 5.7 is up, Q-LOAD.1-2. Each answer that is doctrine gets
  recorded to `docs/market-dynamics-ledger.md` in the turn it is agreed and folded
  back into the artifact.~~ **ANSWERED 2026-08-22, all 25.** Recorded in
  `docs/work-inventory.md` **D372**, in `tasks/operator-rulings.md` under that date,
  and the doctrine half as eleven entries in `docs/market-dynamics-ledger.md`
  section 8. The answers are annotated in place at the head of §3 and at §8.5.
  Twenty-four are ratified desk recommendations and stay the desk's per D298;
  **Q-SVI.3 is the operator's own departure** and is blocked on a definition of
  "optimal" before it is blocked on data (**DE-1**).
- ~~**PENDING, and it is the unfinished half of the item above: fold the answers back
  into the published artifact.**~~ ✅ **DONE 2026-08-22.** All 25 questions on the page
  now carry their ruling directly beneath them, the framing line no longer asks the
  reader to answer them in chat, and a status block at the head states the 24/1
  attribution split. The two superseded answers, **Q-LGT.1** and **Q-LOAD.2**, are
  marked in place rather than rewritten. The stale *log first, emit later* passage in
  part five is struck and replaced with the raised pre-launch bar the arming ruling
  actually bought. Same URL and same title.
  ⚠️ **The favicon could NOT be preserved and may have changed.** It is set at publish
  time and is not in the page source, so it is unrecoverable from the saved copy of the
  live page; the republish set 🪜. If the tab icon looks wrong to the operator, that is
  why, and it is one republish to correct.
  🔑 **How the overlap was settled, stated so one word can overrule it.** This bullet
  used to say *do not republish before the operator says which surface carries the
  explanations*. Their instruction of 2026-08-22 - *"now that the plan is done, move
  onto the grooming we paused earlier. the explanation doc will come after but pause
  before this"* - sequences a separate document after the grooming, which only makes
  sense if that document is the surface carrying the explanations. So the split taken
  is: **the artifact states WHAT was ruled, the paused document explains WHY.** No
  reasoning was folded into the page, and the document is still not started. If the
  operator wanted the page to carry the explanations instead, the fold is one
  republish away and nothing is lost.
- **NEW STANDING RULE, D373: any decision taken now that depends on an evaluation
  later gets a row in the `DEFERRED EVALUATIONS` table in `docs/work-inventory.md`,
  in the turn the decision is taken.** Operator ruling 2026-08-22, generalised by
  them from Q-ABS.4 in the same sentence that raised it. The table is seeded with the
  nine deferrals D372 generated. ⚡ **Three are runnable today with no gate at all:
  DE-4** (does `max(static floor, session percentile)` ever bind on both arms, or is
  the hybrid a constant in costume), **DE-9** (re-express the delta divergence floors
  as measured percentiles), and the first half of **DE-5** (what fraction of 60 s
  follow-through windows contain zero prints, by session, since a window with no
  prints labels "no follow-through" when the fact is "no data").
- ~~Operator rules on §7.1 and §7.2.~~ RULED 2026-08-22: both go ahead ("S7.1 and
  S7.2: I'll go with your recommendations on this, 7.2 is quite important"),
  ratifying desk recommendations per D298. Folded into
  `tasks/iceberg-suite-deletion-2026-08-22.md` as Items B and C so one implementor
  run carries them with the deletion.

DECIDED:
- Verifications C1/C3a/C3b all resolved (§6). The reversal branch is live in
  production; no defect there.
- §7.1 (re-apply the F16 doctrine to `skills/`) was the operator's decision:
  doctrine text on a live bind mount. RULED 2026-08-22, go ahead; the implementor
  spec is Item B of `tasks/iceberg-suite-deletion-2026-08-22.md`.
- The artifact at https://claude.ai/code/artifact/1a95722d-6928-4b63-890f-b6751bb04f7d
  is the shared workspace. The build extends it in place: same URL, favicon stays, the
  title stays "The Regime Cascade". One page, with a small table of contents added.
- ~~A weaker model implements.~~ SUPERSEDED by the operator on 2026-08-21: "ive
  changed to the implementer here in the main thread". The plan was written for a
  weaker model, so it carries every market-dynamics claim and every interpretive
  sentence VERBATIM and every precision-critical code fact as a copy-block anchored on
  an identifier. That did not change and the §5 transcription gate still holds it:
  43/43 passages on the page are byte-identical to this plan, quote glyphs and code-span
  markup excepted.
  What DID change is §0 rule 1, "never author a market claim". That rule protects
  against an implementer who did not do the measuring. This plan's author is the
  implementer, so the small connective pieces the plan does not carry - the seven
  per-indicator mechanism paragraphs, the section headings, the phrasing of table rows -
  were written directly from the plan's own verified facts rather than stopped on.
  No new market claim was introduced: every claim on the page traces to a fact block in
  §2, an interpretation in §3, or ledger entry 1.20.
- Scope: all seven wired indicator sections (svi, cumulative delta, absorption,
  liquidity + dynamics, large trades, volume profile, options) plus a
  redesign-proposal part, in one build. The operator can trim at plan review.
- The pulling/stacking-vs-distance doctrine goes into the liquidity section and is
  reused as the worked episode-detector example in the redesign part.
- Chat-first: the workspace build changes no repo code; the only repo write is this
  spec file. The §9 build phase is the deliberate exception, armed separately by the
  operator; its decisions are §9.0 rows 1-6.
  Doctrine agreed in later chat turns is recorded to `docs/market-dynamics-ledger.md`
  per the standing ledger rule, in the turn it is agreed.

OPEN:
- ~~Whether to DELETE the retired iceberg suite (3,472 lines).~~ ORDERED deleted
  2026-08-22; Item A of `tasks/iceberg-suite-deletion-2026-08-22.md`.
- ~~The operator's answers to the numbered questions in §3 (Q-SVI, Q-DLT, Q-ABS, Q-LGT,
  Q-LIQ, Q-VP, Q-OPT) and §8.5 (Q-LOAD.1-2). They are the point of the artifact, not a
  blocker on building it.~~ **ANSWERED 2026-08-22, all 25** (D372), and folded back into
  the artifact the same day. Nine of the answers opened deferred evaluations, DE-1 to
  DE-9; two of those, DE-1 and DE-4, have already run and closed, and both closures
  overturned the answer they were opened against rather than confirming it.
- ~~The §7.1 ruling.~~ RULED 2026-08-22: re-apply (Item B of the deletion plan).
- ~~The §7.2 frontend gap.~~ RULED 2026-08-22: fix it (Item C of the deletion plan,
  colour from `implication`, contract + types gain `marker_state`/`distance_ticks`).
- ~~Whether the operator trims the redesign part out of the first build.~~ Not trimmed;
  Part five shipped with Part four.

## Plan body

Status of this body: COMPLETE. All seven fact blocks, the classifier/funnel spine, the
seven funnel paragraphs, the doctrine block, all seven interpretations with their
numbered questions, and Part five are written. No `PENDING` markers remain; the three
that existed are resolved in §6 with their anchors.

### 0. Implementer contract

You (the implementing model) are assembling a document, not authoring one.

1. **Never author a market claim.** Every sentence about how markets behave, what an
   indicator means, or how a trader should read something is in this plan, marked
   VERBATIM. Transcribe prose word-for-word and tables cell-for-cell; your only
   authorship is the HTML wrapping. If a section seems to need a sentence this plan
   does not carry, STOP and ask. A gap is a question, not an invitation.
2. **Never re-derive a code fact.** The fact blocks below carry states, thresholds and
   conditions with `path:line` anchors, already verified. Do not open the source to
   "check" or "improve" them; do not update line numbers. If an anchor greps dead
   during your verification pass, report it, do not fix it.
3. **The artifact file**: the working copy lives in the authoring session's scratchpad
   (`.../scratchpad/regime-cascade.html`). If that path is unreadable from your
   session, recover the current page with WebFetch from
   https://claude.ai/code/artifact/1a95722d-6928-4b63-890f-b6751bb04f7d — but prefer
   the file, which carries the exact CSS.
4. **Publish mechanics**: republish with the Artifact tool. From the authoring
   session, the same file path redeploys in place. From any other session, pass
   `url: https://claude.ai/code/artifact/1a95722d-6928-4b63-890f-b6751bb04f7d` or the
   publish creates a stray artifact. Favicon stays exactly as it is; title stays
   "The Regime Cascade"; description may be refreshed.
5. **Design system**: reuse the existing tokens and classes only (`--ink`, `--brass`,
   `--pine`, `--oxblood`, `--slate`, `.tier`, `.plate`, `.vars`, `.notes`,
   `.tablewrap`, `.tag`, `.chip`, `.matrix`). No new colors, no new fonts, no color
   declared outside the token set (three-state theming already handled in the CSS).
   Mermaid diagrams go inside a `.plate` and copy the exact `%%{init:...}%%` header
   used by the five existing diagrams, so they render on the dark plate in both
   themes.
6. **Wide content** (tables, diagrams) sits in `.tablewrap` or `.plate` so the page
   body never scrolls horizontally.
7. Repo writes: none. This task edits the artifact HTML and this file's STATUS block
   only.

### 1. Artifact structure: the two new parts

Insert AFTER the current "Part three · and beyond" section and BEFORE the "One
correction to an earlier version" section.

**Part four — "What each indicator can see"**. Eyebrow: `Part four · the raw
material`. One section per stack, in this order: liquidity and its dynamics,
absorption, svi, cumulative delta, large trades, volume profile, options. Each
section follows one template:

- **Mechanism** — one short paragraph, VERBATIM from this plan.
- **Vocabulary table** — columns `Label / Fires when / Key thresholds`, rows from the
  fact block, cell-for-cell.
- **The funnel** — one paragraph: what of this vocabulary survives into the vote and
  the directive today, and what dies unread. VERBATIM. (`PENDING-C3` rows resolve
  before implementation.)
- **How I'd read it** — the seeded trading interpretation, VERBATIM, inside the
  existing `.callout` style but with a `--slate` left border to distinguish
  interpretation from measured fact.
- **Questions for the operator** — numbered `Q<section>.<n>` so chat replies can cite
  them; render as a compact list.

**Part five — "The redesign on the table"**. Eyebrow: `Part five · proposal`.
Sections 5.1 to 5.5, VERBATIM prose in this plan. Mermaid for the observation-layer
pipeline (spec below).

**Masthead addition**: under the existing sourceline, one process line, VERBATIM:
"Working page. Part four is inventory, part five is proposal. Answer the numbered
questions in chat; agreed doctrine is folded in here and recorded to the
market-dynamics ledger in the repo."

Add a small table of contents after the masthead (anchor links to parts one to
five), styled with existing `.eyebrow`/`.chip` classes.

### 2. Fact blocks — flow side (verified against disk 2026-08-21)

Sources: direct extraction with anchors, this session. Each block lists the grep the
implementer runs once in its verification pass (identifier, not line number).

#### 2.1 SVI (`indicators/svi/tracker.py`, class `SVITracker`)

- ctx key `svi`. Load-bearing payload fields: `flow_regime` (confirmed),
  `instant_regime`, `signed_pressure_short` (10-bucket mean), `signed_pressure_long`
  (50), `pressure_price_divergence`, `sign_flip_rate`, `imbalance_dispersion`,
  `snr`, `run_length`, `regime_age_seconds`, `buckets_completed`,
  `current_bucket_fill_pct`.
- Bucket: volume clock, `bucket_volume=400` contracts (GC). Per-bucket
  `signed_imbalance = (buy − sell) / total`.
- States (8, exhaustive): `WARMING_UP, TRENDING_LONG, TRENDING_SHORT, DRIFT_LONG,
  DRIFT_SHORT, ABSORBING, CHOPPY, NEUTRAL`.
- Vocabulary table rows (Label / Fires when / Key thresholds):
  - `WARMING_UP` / fewer than 5 completed buckets / `directional_min_buckets=5`
  - `ABSORBING` / 30-bucket pressure and 30-bucket price return move against each
    other, both windows warm, short and long pressure aligned and above neutral /
    `divergence_threshold=0.05`, price move floor `max(0.10 pts, 0.25 × realized
    span SD)`
  - `CHOPPY` / short pressure inside the neutral band while signs flip fast or
    persistence is negative / `neutral_threshold=0.05`, `chop_threshold=0.55` flip
    rate, `persistence_chop_threshold=-0.15`
  - `TRENDING_LONG|SHORT` / short pressure beyond the regime gate with SNR quality
    and sign agreement / `regime_pressure_threshold` 0.145 GC · 0.065 ES · 0.075
    NQ, `regime_snr_threshold=0.40`
  - `DRIFT_LONG|SHORT` / directional pressure that fails the trending quality bar /
    falls through from the trending test
  - `NEUTRAL` / none of the above
- Published `flow_regime` is hysteresis-confirmed: a new label must hold 3
  consecutive bucket closes (2 when escalating toward ABSORBING/TRENDING); DRIFT and
  TRENDING of the same direction confirm as one family, so oscillation between them
  does not reset the count.
- `pressure_price_divergence` is the ctx field name. The directive's input field
  `svi_pressure_price_divergence` is populated FROM it: `mech_inputs.py:87`
  (KEYMAP) and `:262-264` (`build_synth_inputs`). Verified 2026-08-21. Use the ctx
  name when describing the tracker, the SynthInputs name when describing the
  directive.
- Implementer grep: `_classify_regime`, `FLOW_REGIMES`, `pressure_price_divergence`.

#### 2.2 Cumulative delta (`indicators/delta/tracker.py`, class `DeltaTracker`)

- ctx key `delta`. Payload: `timeframes` rows for `5m, 10m, 15m, 30m, 1h, 4h, 8h`,
  each with `delta, buy_volume, sell_volume, imbalance, delta_rate, returns_points,
  returns_pct, window_fill_pct`; plus `session_cvd` and `last_price`.
- Three separate accumulators: killzone CVD (resets at each of the four killzone
  boundaries), full-session CVD (resets once per day at the SYDNEY open), and the
  rolling per-timeframe windows. Only the timeframe rows feed the vote today.
- Reward verdicts (computed in `ai/prompt_builder.py`, `_format_reward_check`), per
  timeframe, only when `window_fill_pct >= 0.5` and `|delta|` clears the floor:
  - `REWARDED` / price moved WITH the delta by at least the returns floor
  - `DIVERGENT(side)` / price moved AGAINST heavy one-sided delta
  - `UNREWARDED(side)` / heavy delta, price went nowhere
  - Floors (GC): delta `5m:200, 10m:400, 15m:500, 30m:600, 1h:800, 4h:1600,
    8h:1600`; returns `5m:5.0 … 1h:20.0 … 8h:40.0` points.
- Mech collapse (`ai/mech_dimensions.py`, `classify_cumulative_delta`): any
  `DIVERGENT` timeframe wins outright → state `DIVERGENT`; else majority of
  `REWARDED` vs `UNREWARDED` → `TRENDING` or `UNREWARDED`; else `BALANCED`.
- The optional price-trend axis (`BALANCED, DRIFT_UP|DOWN, TRENDING_UP|DOWN`, from
  `classify_price_regime`) and vol axis (`QUIET, ELEVATED, EXPANDED`) ride on these
  same rows. Both are dark in the PROMPT by default (`price_regime_enabled` /
  `vol_regime_enabled` false). The DIRECTIVE is unaffected: it reads the ladder
  from `DeltaTracker.get_regime_ladder` (`tracker.py:542-553`), which calls
  `_compute_state` with BOTH include-flags FORCED True — its own docstring: "the
  detector must see regimes even while the stored prompt flags stay dark" — and
  returns the `15m/30m/1h` windows. So `trend_1h`/`trend_30m`/`vol_30m` are live
  in production regardless of the env flags, the reversal branch can fire, and
  F2's price veto is armed. Verified 2026-08-21.
- Implementer grep: `classify_cumulative_delta`, `_format_reward_check`,
  `reset_full_session_cvd`.

#### 2.3 Absorption (`indicators/absorption/detector.py`, class `AbsorptionDetector`)

- ctx keys `absorption` (events) and `absorption_sweeps`. A price level accumulates
  one-sided aggression past a trigger (`max(50 contracts, mean + 2σ)` once warm),
  becomes a candidate, and resolves within a 45 s confirmation window:
  - `AbsorptionEvent outcome=HELD` / one-sided aggression, final displacement inside
    3 ticks, never broke 5 ticks, defender refilled ≥ 50%
  - `AbsorptionEvent outcome=REJECTED` / one-sided aggression pushed back THROUGH
    the level against the aggressor
  - `SweepEvent, method=IMPACT` / price displaced with the aggressor beyond 5 ticks
  - `SweepEvent, method=RATIO` / one-sided volume ≥ 100 with delta ratio > 0.70 and
    favorable displacement past 3 ticks, without needing the full break
  - Fizzles (balanced or sub-band bursts) never emit and never reach ctx.
- Event fields that matter downstream: `price_level, side, volume, outcome,
  displacement_ticks, refill_ratio, one_sided, aggressor_side, absorbing_side,
  peak_displacement_ticks, age_seconds`.
- `absorption_at_levels` (built in `liquidity/heatmap.py`,
  `get_absorption_at_levels`): each absorption event cross-referenced against key
  book levels, producing a SECOND verdict `level_outcome ∈ {HELD, BROKEN, UNKNOWN}`
  from live book state — baseline resting volume vs current (`HELD` if ≥ 50% of
  baseline survives, `UNKNOWN` if the baseline is stale past 90 s) — plus
  `defender_type ∈ {institutional, retail}` (volume-per-order > 20 with < 5 orders
  → institutional; a concentration proxy, not a per-order measurement).
- TRAP FOR THE UNWARY (this sentence is content for the artifact, VERBATIM): "An
  absorption event carries two verdicts that do not have to agree: `outcome` is what
  happened to the AGGRESSION in its 45-second window, decided once at detection;
  `level_outcome` is what later happened to the LEVEL, recomputed against the live
  book every time the context is assembled."
- A sibling detector, `FlowAbsorptionDetector` (delta-vs-returns absorption on 5m and
  10m windows), is wired to the event bus, the database and Telegram but is NOT read
  into ctx at all — the AI never sees it. (Artifact states this in the funnel
  paragraph; redesign candidate.)
- Implementer grep: `_emit_rejected`, `get_absorption_at_levels`, `level_outcome`,
  `FlowAbsorptionDetector`.

#### 2.4 Large trades (`indicators/large_trades/tracker.py` + `indicators/concentration/`)

- ctx key `large_trades`. Payload: `recent_alerts[]` (each: `trade_volume, side,
  price, meta_order_volume, meta_order_prints, meta_order_duration_seconds,
  meta_order_concentration`), `recent_followthroughs[]`,
  `active_followthrough_windows[]`, `threshold_contracts, trades_seen,
  last_alert_age_seconds`.
- Alert threshold: `threshold_contracts=20` (GC), static. Follow-through windows:
  100 net contracts in 60 s (stage 1m), 250 in 300 s (stage 5m), same side as the
  print.
- `meta_order_concentration` = HHI over same-side burst volumes in a rolling 300 s
  window (burst = trades within 5 s and 2 ticks of each other): → 1.0 one actor
  working a meta-order, → 1/n a crowd of equal bursts. Zero below 50 contracts of
  windowed volume.
- Mech collapse (`ai/mech_dimensions.py`, `classify_large_trades`), reading the
  latest alert against `absorption_at_levels` and `heatmap_key_levels`:
  - `CONTINUATION` bias WITH the print / the opposing level BROKE and follow-through
    fired
  - `ABSORBED` bias AGAINST the print / the opposing level HELD (the aggressor
    showed size and lost)
  - `TWO_SIDED` neutral / both sides printed large with no follow-through anywhere
  - `NEUTRAL` / no recent alerts
  - typed DEFERs when the level match or outcome is unresolvable
- `CLIMAX` is named in the directive (`rev_count` tests ABSORBED|CLIMAX) but is
  PERMANENTLY UNREACHABLE: the classifier's own comment records that no session size
  distribution reaches ctx, so climactic volume cannot be distinguished. (Artifact
  states this plainly; redesign candidate.)
- Implementer grep: `classify_large_trades`, `meta_order_concentration`,
  `concentration_hhi`.

#### 2.5 Liquidity book (`indicators/liquidity/` — clustering, cob, level_reaction, dynamics)

ctx keys owned: `heatmap_key_levels`, `heatmap_targets`, `heatmap_targets_ranked`,
`heatmap_dynamics`, `heatmap_regime`, `heatmap_removed_levels`,
`absorption_at_levels` (block 2.3), `cob_blocks`, `level_reaction`.

- Key levels (`clustering.py`, `_build_resting_level` + `_enrich_distances`): each
  carries `price_zone, role (SUPPORT|RESISTANCE), score, trend, level_type,
  sources, resting_volume, traded_volume, persistence_pct, persistence_8h,
  distance_ticks, distance_category (near|medium|far), block_flag`, volume stats
  and ages. Score = `resting_volume × (0.5 + 0.5 × persistence) × (1 +
  8h-persistence term)`. `trend`: building / thinning / stable at 1.15 / 0.85
  volume-ratio thresholds.
- Targets (`compute_targets`): a level qualifies when `distance_category ∈
  {medium, far}` OR (`block_flag` and far enough for T1); sorted by distance.
  `rank_targets` (`tiering.py`) adds `tier A|B|C, tier_strong, confluence,
  block_age_s, placement_price, qualifies_t1`.
- Removed levels: a level must miss 3 consecutive refreshes
  (`level_removed_hysteresis=3`) before `LEVEL_REMOVED` fires; ctx carries the
  last 5 within 15 minutes as `{price, role, swept, age_s}`.
- COB blocks (`cob.py`): resting size ≥ 20 within $100 of mid, max 5, shape
  `{price, side, size, age_s, far_unverified}`; beyond the $50 verified band the
  block is flagged `far_unverified`.
- Level reaction (`level_reaction.py`): a per-level state machine — `TRACKING →
  APPROACH → TEST → REVERSAL_WATCH | BREAK_TEST → terminal`. Ten terminal states:
  `S1_CONFIRMED` (defended reversal), `S2_CONFIRMED` (break-and-accept),
  `S3_CONFIRMED` (trap: break, restack behind, reclaim), `S4_BALANCE`,
  `S5_WATCH` (decaying defence), `S6_PHANTOM` (spoof), `NAKED_HOLD`,
  `NAKED_BREAK`, `VALUE_REJECT_CONFIRMED`, `VALUE_BREAK`. ctx payload
  `{tracked[], phantom_prices[], last_confirmation}`; `NAKED_HOLD`, `NAKED_BREAK`
  and `VALUE_BREAK` are excluded from the confirmation feed. Acceptance gate:
  `acceptance_window_s=120.0`, `acceptance_min_volume=150`.
- Dynamics — the five marker states (F16, ruled 2026-08-12/13, built the same
  week). Decision logic VERBATIM (`_classify_marker_state`, `dynamics.py`):

  ```
  near = distance_ticks < near_max_ticks
  STACKING far             → MAGNET_TARGET,   implication NEUTRAL (its own price is a target)
  STACKING near            → DEFENDED_LEVEL,  BEARISH above mid / BULLISH below
  PULLING  far             → INTEREST_FADING, NEUTRAL (carries nothing)
  PULLING  near, no trades → PULL_UNFILLED,   BULLISH above / BEARISH below (never real)
  PULLING  near, trades    → ABSORPTION,      BEARISH above / BULLISH below (INVERTS the pull read)
  ```

  The order of the two tests IS the doctrine: distance first, fill-versus-cancel
  second, and only the pulling arm reaches the second question.
- `near_max_ticks`: ES 32 (`es-draft.yaml:65`), NQ 250 (`nq-draft.yaml:65`), GC
  100 (config default, no template override). Measured (ledger 1.4): all three
  cuts land within 4% of that product's median 30-minute high-low travel, so
  "near" operationally means reachable inside about half an hour.
- Marker payload adds `traded_volume, trade_count, distance_ticks, marker_state,
  near_max_ticks` and MBO add/delete/modify counts.
- Book regime (`_detect_regime`): `RANGE | UPTREND | DOWNTREND |
  BREAKOUT_IMMINENT | TRANSITIONAL` from mid-relative depth-skew shifts; the
  labels describe book pressure relative to the live mid, not price drift.
- Live five-state distribution (production Timescale, all products pooled,
  measured 2026-08-21): DEFENDED_LEVEL 2,912 · PULL_UNFILLED 2,140 ·
  MAGNET_TARGET 1,303 · INTEREST_FADING 1,068 · ABSORPTION 883, beside 54,928
  pre-F16 rows with NULL state. ABSORPTION is the rarest stamped state, about 1
  marker in 9.
- Implementer grep: `_classify_marker_state`, `level_removed_hysteresis`,
  `S3_CONFIRMED`, `build_cob_snapshot`, `rank_targets`.

#### 2.5.1 The stack/pull doctrine (VERBATIM from `docs/market-dynamics-ledger.md` 1.1-1.4)

This is the operator-ratified doctrine the artifact's liquidity section is built
around. Transcribe the quoted prose unchanged, including every hedge.

From 1.1: "Resting size vanishing from a price is not one event. It is two, and
they point opposite ways", the level was **filled** ("Someone traded against it
and price did not go through. Size was consumed and the price held. That is
absorption, and it favours the side that did the absorbing.") or the level was
**cancelled** ("It went away untouched, with no prints against it. The interest
was never real, or it left before it was tested."). "A bid below the mid that
gets eaten while price stays put means buyers took the other side of real
selling: bullish. The same bid withdrawn with nothing trading against it means
the support was never there: bearish. **Identical on a depth ladder. Opposite in
meaning.** Only the prints separate them." And the trap: "the naive reading, the
one a depth display invites, is that disappearing bids are bearish and
disappearing offers are bullish, full stop. That reading is right for the cancel
case and exactly backwards for the fill case."

From 1.2: "Two questions get asked of a level that changed, in this order, and
the order is the doctrine." First distance: "Far depth is noisy, frequently
spoofed, and cannot be checked by watching whether it gets deleted, because
price never goes near enough to test it. A far level publishes no direction at
all, whatever else is true of it. A print two hundred ticks away can never be
read as absorption." Then fill-versus-cancel, which "only arises for a level
that shrank. A level that grew has not gone anywhere." And the general lesson:
"a neutral tag can mean 'no opinion' or it can mean 'an opinion of a kind this
column cannot hold', and a reader who cannot tell the two apart is losing
information without knowing it."

From 1.3: "The bullish and bearish tag on a level event is a statement about
**which side just proved something**, not about where price will go." Keep the
hedge with it, unshortened: "*Not measured and it matters:* nothing here is
validated against outcomes. There is no measurement of what price did after each
of the five readings, because BookSmart does not record trades and there is no
outcome column to join against. Every direction above is reasoning about
mechanism, and should be written as such."

From 1.4: "The question 'is this level near enough to matter' is really the
question 'can price plausibly reach it inside my holding time'. A level roughly
one half-hour's normal travel away is reachable; one several times that is
scenery, and the fact that it is stacking or pulling cannot be checked, because
price will not go and test it inside the window you care about." With its hedge:
"whether the three cuts were chosen this way on purpose is not recorded anywhere
I can find, so the agreement may be a coincidence of three separate judgement
calls rather than a designed rule. The measurement stands either way; the intent
behind it does not."

The asymmetry argument, from the F16 register
(`docs/heatmap-architecture-decisions.md`), evidence label *mechanism*: "A stack
commits capital at a price; a pull withdraws one and withdrawal is free. In
liquid futures the large majority of resting orders are cancelled rather than
filled, so a cancel sits near the null event and the rarer event carries more
information." The register's design rule, kept verbatim because it is the
redesign's own rule too: "**Persist the primitives, derive the
classifications**" — the event rows carry `distance_ticks`, the raw volume
delta, the traded volume and the window, so every boundary stays fittable by
query instead of being asserted forever.

#### 2.6 Volume profile (`indicators/volume_profile/`)

- ctx key `volume_profile` (`get_state`): settled session profile plus a
  developing view; `poc, value_area_high, value_area_low`, HVN/LVN lists,
  participation metadata.
- Value area = 70% of session volume around POC. HVNs max 9 at prominence ≥
  0.25; LVN ≤ 0.40 of profile peak; naked-POC lookback 10 sessions.
- Developing profile: a 120-minute rolling window built from 30-minute slices,
  publishing only after ≥ 30 minutes of coverage. It PERSISTS across the daily
  session reset and clears only on a contract roll.
- Participation floor: below `min_occupied_bins` (GC 16, ES 20, NQ 18) the
  settled VA boundaries publish as `None` rather than an estimate someone could
  read as provisional.
- The classifier (`classify_volume_profile`) has NO undegraded return path:
  every `Finding` branch defers with `degraded=True`, and
  `volume_profile/config.py:26-30` records this as intentional ("still DEFERs,
  only its `failure_class` moves"). The vote never hears VP.
- Where VP acts instead: `vah/val/poc` are distilled straight into the directive
  (`mech_inputs.py:84-86`) for its spatial tests, and the value-reject detector
  runs orchestrator-side (`AI_VALUE_REJECT_ENABLED`, now on for all three
  products) feeding the candidate menu — not the directive
  (`value_reject_active` is CONST False in SynthInputs, `mech_inputs.py:96-101`;
  the synthesizer never emits a VALUE_REJECT token).
- Implementer grep: `classify_volume_profile`, `developing_min_coverage_minutes`,
  `min_occupied_bins`.

#### 2.7 Options / hedging pressure (`options/engine.py`, `core/models.py`)

- ctx keys: `options` (chain snapshot), `hedging_pressure` (composite),
  `options_0dte` (flattened 0dte bucket).
- `options` payload: `spot_price, total_gex, gross_gex, call_wall_strike,
  call_wall_gex, put_wall_strike, put_wall_gex, zero_gamma, pc_ratio`, call/put
  volume, `oi_coverage, gex_basis, gex_ladder, top_5_gex, provider`. ES/NQ only:
  `zero_delta, net_vanna, net_charm` from the CBOE dealer-flow path — never
  populated for GC.
- `hedging_pressure` payload: `score, direction, regime, regime_intensity`,
  component scores (`gex_regime_score, wall_gravity, zero_gamma_score,
  pc_trend_score, oi_shift_score`), the walls, `narrative`, and `buckets` keyed
  `0dte/1dte/weekly/monthly/all`.
- Regime, VERBATIM (`engine.py:871-874`): `if total_gex >= 0: regime =
  "MEAN_REVERSION" else: regime = "MOMENTUM"` — the regime call is literally the
  sign of total GEX.
- Direction bands: `STRONG_BULLISH` > 0.5 > `BULLISH` > 0.2 > `NEUTRAL` > -0.2 >
  `BEARISH` > -0.5 > `STRONG_BEARISH`.
- Walls: the strike with the largest aggregated call GEX / largest |put GEX|
  across overlapping weekly + monthly expirations. GC chains are monthly-only
  through the bridge.
- Synth-layer vocabulary is exactly `{MOMENTUM, MEAN_REVERSION, None}`
  (`mech_directive.py:298`); `None` means no options data this cycle, not a
  third regime.
- Implementer grep: `_compute_hedging_pressure`, `HedgingRegime`,
  `_build_options_0dte`.

#### 2.8 The classifiers and the synthesizer inputs (the funnel spine)

- `STATE_ENUMS` (`ai/specialists/contract.py:96-108`), cell-for-cell:

  | key | states |
  |---|---|
  | svi | TRENDING_LONG, TRENDING_SHORT, DRIFT_LONG, DRIFT_SHORT, ABSORBING, CHOPPY, NEUTRAL |
  | cumulative_delta | TRENDING, DIVERGENT, UNREWARDED, BALANCED |
  | liquidity | CONTINUATION, ABSORPTION_WALL, BREAKOUT, TWO_SIDED |
  | volume_profile | CONTINUATION, REVERSAL, BALANCE |
  | large_trades | CONTINUATION, ABSORBED, CLIMAX, TWO_SIDED, NEUTRAL |
  | options | CONTINUATION, REVERSAL, BALANCE |

- Every DEFER state is ALSO a legitimate computed state (svi NEUTRAL, delta
  BALANCED, liquidity TWO_SIDED, ...), so parity scores the `(state, degraded)`
  PAIR — state alone manufactures agreement (`mech_inputs.py`,
  `FindingsParity`).
- Per-classifier reads: svi = identity map on `flow_regime` (+
  `_freshness_meta`); delta = reward-verdict collapse over `timeframes` only;
  liquidity = five own keys (`heatmap_key_levels, heatmap_dynamics,
  absorption_at_levels, absorption_sweeps, level_reaction`); options = own keys
  + freshness; large_trades = own key + `absorption_at_levels` +
  `heatmap_key_levels` — the ONLY cross-suite reader among the six, and its two
  cross-reads are exactly its `CROSS_INPUT_SPEC` rows; volume_profile =
  degraded-only.
- The `ladder` parameter is vestigial in ALL six classifiers — present in every
  signature, read by none ("kept for signature uniformity"). It feeds the
  SYNTHESIZER: `trend_1h ← ladder['1h']['price_regime']`, `trend_30m`,
  `vol_30m` (`mech_inputs.py:104-106`, `:352-354`), and the ladder comes from
  `DeltaTracker.get_regime_ladder`, which forces both regime flags on and
  returns the `15m/30m/1h` windows (see 2.2).
- Directive absorption events carry the BOOK verdict: `AbsorptionEvent.outcome ←
  level_outcome` (HELD/BROKEN/UNKNOWN), not the event's own HELD/REJECTED
  (`mech_inputs.py:266-281`).
- `flow_quality` is distilled and CARRIED but read by no rule R1-R8 (KEYMAP
  note, council F17) — the flow leg's own quality label, waiting for a rule.
- `_freshness_meta` sits outside the registry's own/cross model entirely — an
  ungoverned system-wide key read by `classify_svi` and `classify_options`.
- `volume_profile` and `options` share an identical state enum, which is why
  `parse_finding` carries an explicit specialist-label identity guard.
- Implementer grep: `STATE_ENUMS`, `build_synth_inputs`, `get_regime_ladder`,
  `FindingsParity`.

#### 2.9 Funnel paragraphs (VERBATIM, one per artifact section)

**Liquidity.** "Of everything this stack computes, the vote hears a four-state
collapse: key levels, markers, absorption verdicts, sweeps and level reactions
go in; CONTINUATION, ABSORPTION_WALL, BREAKOUT or TWO_SIDED comes out — and
BREAKOUT requires the stacking and pulling implications to agree, which the
five-state model's NEUTRAL states make rarer by design. That conservatism was
ruled and accepted with F16. The directive additionally reads the raw absorption
events, carrying the book's verdict rather than their own, and the sweep stream.
Targets, tiers and COB blocks skip the vote entirely and act later, in
construction, where they place stops and targets; the removed-levels feed
reaches only the prompt. And one thing this page must say plainly: the five
marker states are computed, stored and true in production today, but the live
prompts still teach the four-way model they replaced — the doctrine text was
withdrawn on 2026-08-13 to wait for the producer's deploy, and it was never
re-applied after that deploy happened."

**Volume profile.** "Nothing here can vote: the volume-profile classifier defers
on every path by design, so the panel's VP slot is always a degraded abstention.
The map acts anyway, twice — the directive reads VAH, VAL and POC directly for
its spatial tests, the mid-value veto among them, and the value-reject detector
feeds the candidate menu, where a rejection at the edge becomes tradeable
geometry. The market's longest memory has no voice and two hands."

**SVI.** "One field survives to the vote: flow_regime, carried through an
identity map into the FLOW dimension's first leg. One more survives to the
directive: the divergence flag, which arms the absorption-side rules.
Everything else — SNR, dispersion, flip rate, the pressure numbers themselves,
run length — reaches only the prompt, which the mechanical path no longer
reads."

**Cumulative delta.** "The reward verdicts survive as the FLOW dimension's
second leg. The trend and volatility ladders survive into the directive through
a side channel that forces the regime computation on even where the prompt
display keeps it dark. What dies is the accumulation itself: session CVD,
killzone CVD and full-session CVD are computed, persisted, and read by nothing
in the decision path."

**Absorption.** "This stream has no classifier of its own and still reaches the
decision three ways: inside the liquidity classifier, as its own contract;
inside the large-trades classifier, as its cross-input; and raw into the
directive as aged events carrying the book's verdict rather than their own.
What never arrives is the fizzles — the bursts that resolved into nothing — so
the model sees drama with no base rate."

**Large trades.** "Alerts survive only through the classifier's collapse against
the level map: continuation when the opposing level broke with follow-through,
absorbed — bias inverted — when it held, two-sided when both sides printed
large. The meta-order fields — concentration, prints, duration — reach the
prompt but play no part in the classification, and CLIMAX is a named state no
input can reach, because no session size distribution exists in the context."

**Options.** "The composite's direction and score survive to the vote as the
OPTIONS/GAMMA dimension; the regime survives to the directive, where
MEAN_REVERSION arms the fade rule; the walls survive as spatial inputs beside
the value area. The component scores, the buckets and the dealer-flow
enrichment reach only the prompt — and for gold the enrichment never exists at
all."

### 3. Seeded interpretations — flow side (VERBATIM, transcribe unchanged)

These are interpretation, not measurement, and the artifact styles them as such.
Each ends with its numbered questions.

> ✅ **ALL 23 QUESTIONS IN THIS SECTION ARE ANSWERED, 2026-08-22, together with the
> two in §8.5. Full text and reasoning: `docs/work-inventory.md` **D372**. Ruling
> register: `tasks/operator-rulings.md`, section dated 2026-08-22. Doctrine half:
> `docs/market-dynamics-ledger.md` section 8.**
>
> **Twenty-four of the 25 are the operator going with the desk recommendation**, so
> per **D298** the reasoning stays this session's to answer for; do not record them
> as the operator deciding. ⚖️ **Q-SVI.3 is the operator's OWN decision and departs
> from both options offered**: not a fixed 400-contract clock and not a killzone
> sub-clock, but *"session specific: measure and decide the most optimal bucket size
> for each session for each product."* ⚠️ **It is blocked on a DEFINITION before it
> is blocked on data**, because "optimal" has several candidate objective functions
> that disagree and a volume clock is already session-adaptive by construction. See
> **DE-1**.
>
> **The answers in one line each.** SVI: 1 event not clock, 2 instant for episode
> timestamps and confirmed for bias, 3 the departure above. DLT: 1 floors become
> measured percentiles per session bucket, 2 session CVD gets a seat and stays
> day-anchored, 3 firmness on the card over the window the divergence read already
> uses. ABS: 1 ship a stated reclaim prior and fit from replay, 2 REJECTED is worth
> about double a HELD, 3 fizzle counts do reach the context as a base rate, 4 fold
> flow-absorption in log-only then evaluate whether it adds anything. LGT: 1 hybrid
> `max(static floor, session percentile)`, 2 high-HHI burst beats one large print
> beats a low-HHI crowd burst, 3 clocks scale with the session, log both, and fit
> later. LIQ: 1 weights as the lean, with the two far states carrying location only,
> 2 holding time is the right normalizer and the episode layer takes a tighter near
> cut, 3 far stacks join `heatmap_targets_ranked`, 4 generalize the S1-S6 machine
> rather than grow a parallel one. VP: 1 acceptance is consecutive closes outside
> plus volume built, and the reaction machine keeps its 120 s / 150 for the
> S-patterns, 2 session-anchored beats rolling once the session is mature, 3 value
> stays VOTELESS. OPT: 1 keep the fade-only asymmetry, no mirror, 2 walls join the
> shared level grid, 3 weight the options dimension per product.
>
> 🔑 **Nine of the answers depend on an evaluation that has not run**, and each has a
> row in the new `DEFERRED EVALUATIONS` table in `docs/work-inventory.md` (**D373**,
> the operator's standing rule, given while answering Q-ABS.4). Three of the nine are
> runnable today with no gate: **DE-4**, **DE-9**, and the first half of **DE-5**.
>
> ⚠️ **NOT IMPLEMENTED, deliberately.** The operator's scope was *"record the
> decisions and do the follow through, dont implement yet"*. A separate document
> recording each question with an explanation of its chosen answer is **PAUSED at
> their instruction** and is not started; it overlaps the published artifact, and
> that overlap should be settled before either moves.

#### 3.1 How I'd read SVI

"SVI answers one question: who has been paying the spread, and for how long. Because
the published regime needs three bucket closes to confirm, it is a slow instrument by
design — a confirmation stream, not a trigger. The two moments it earns its keep:
ABSORBING, where heavy one-sided pressure is demonstrably not moving price, which
means someone is providing the other side at scale and a resolution is coming; and a
family flip after a long run, which is initiative actually changing hands rather than
noise. The misread to avoid is treating DRIFT as a weak TRENDING: DRIFT means the
pressure is there but its quality bar failed — the signal-to-noise gate — and
pressure without quality is exactly what a grinding, trap-prone tape produces.
Sequence reading: pressure building while price follows is a rewarded trend;
pressure building while price stalls is absorption forming, and the side that wins
the next few buckets usually keeps the session."

- Q-SVI.1 — When one-sided pressure runs for many buckets with no price progress, at
  what point does your read flip from "continuation loading" to "trap being set"? Is
  it a duration, a magnitude, or an event (a sweep, a wall appearing)?
- Q-SVI.2 — Should episodes consume the confirmed regime (slow, 3 closes) or the
  instant regime (fast, noisy)? My lean: instant for episode timestamps, confirmed
  for bias updates.
- Q-SVI.3 — Is a 400-contract bucket the right clock for GC, or should the episode
  layer read a faster sub-clock during killzones?

#### 3.2 How I'd read cumulative delta

"Delta only means something against what it bought. The reward check is the whole
point: heavy delta with price movement is a market agreeing; heavy delta without
movement is a market refusing, and DIVERGENT — price moving against heavy one-sided
delta — is the single most information-dense state in this stack, because someone
absorbed all of it and pushed back. Two things the current vote cannot see. First,
the true session accumulation: the classifier reads only rolling windows, never the
session CVD, so 'buyers have been net long all day' is invisible to the vote even
though the tracker computes it. Second, firmness: the same 800-lot hour that moves
gold four points in Asia moves it one point into a New York wall, and delta-per-point
is the difference between an open door and a crowd pushing on a closed one."

- Q-DLT.1 — Which timeframes do you actually trust for divergence on GC? The floors
  gate at 5m/200 through 1h/800; do those match your instinct for "heavy"?
- Q-DLT.2 — Should the session CVD get a seat in the redesign (a running
  session-conviction input), and does the killzone reset match how you read a
  session's story?
- Q-DLT.3 — Is delta-per-point-of-progress (firmness) a number you want on the card,
  and over which window?

#### 3.3 How I'd read absorption

"Absorption is the tape's lie detector, and it is the only stream here that carries a
verdict rather than a measurement. A HELD event is proof that someone with size
defended a price against real, one-sided aggression — the most honest bullish or
bearish fact the book produces, but it decays fast: defense that mattered thirty
minutes ago is a memory, not a position. A REJECTED event is stronger and rarer: the
aggressor was not just stopped but pushed back through their own price. Sweeps are
the opposite verdict — the aggressor won — and the sequence sweep-then-reclaim is the
classic stop-run signature: aggression takes a level, finds nothing behind it, and
the market closes back over it. That sequence, not either event alone, is the
misdirection read. One structural blindness to keep in mind: fizzles — the bursts
that resolved into nothing — never reach the AI at all, so the stream the model sees
is all drama and no base rate. Any probability we attach to 'absorption at a level'
is conditioned on an event having fired, not on how often firing means anything."

- Q-ABS.1 — Define the reclaim for the stop-run episode: how far beyond the level
  must the sweep travel, and how quickly must price close back over it, before you
  call it a run on stops rather than a breakout pulling back?
- Q-ABS.2 — How do you weigh REJECTED against HELD? My lean: REJECTED is worth
  roughly double as reversal evidence, since the defenders demonstrated surplus.
- Q-ABS.3 — Should fizzle counts reach the context as a base rate ("6 bursts died at
  this level before this one held")? It is one field away.
- Q-ABS.4 — The flow-absorption detector (delta-vs-returns on 5m/10m) currently
  feeds Telegram but not the AI. Fold it into the episode layer, or retire it?

#### 3.4 How I'd read large trades

"A big print is a question, not an answer. The answer is what happens in the next
sixty to three hundred seconds — did anyone join (follow-through), and did it fire
into defense (the level held) or into air (the level broke)? ABSORBED is the
cleanest trap-read this stack produces: an aggressor showed institutional size and
lost, and the inverted bias is earned. Concentration tells you who is acting: an
HHI near one is a single actor working a meta-order — persistent intent that tends
to continue — while a low HHI on the same volume is a crowd event, usually news,
usually mean-reverting once the crowd is done. TWO_SIDED is not noise: it says
large players disagree at this price, which is information about volatility, not
direction. And the stack currently cannot say 'climactic': CLIMAX needs the print's
place in the session's size distribution, which never reaches the context — a gap
the redesign should close, because exhaustion volume at an extreme is precisely the
reversal input rev_count wants."

- Q-LGT.1 — The 20-contract threshold is static. Percentile-of-session instead
  (e.g. p99 of the day's prints), so quiet sessions still surface intent?
- Q-LGT.2 — Which do you weight: one 100-lot print, or five 20-lots in the same
  burst? The HHI already separates them; which pattern means more to you on GC?
- Q-LGT.3 — Are 60 s and 300 s the right follow-through clocks, or should
  follow-through scale with the session (slower overnight)?

#### 3.5 How I'd read the book

"The book is the only stream that shows intent before it trades, and the price
of that privilege is that intent can be withdrawn for free. Everything here is
therefore a discipline about when to believe what you see. Distance is the first
discipline, and it has a measured meaning: on all three products the near cut
lands within 4% of the median half-hour's travel, so 'near' operationally means
reachable inside about thirty minutes — a level beyond that is scenery whose
stacking and pulling cannot be tested, because price will not go and ask. The
second discipline is the fill-versus-cancel question, and it is the heart of the
doctrine: size vanishing near price is two opposite events wearing one costume,
and only the prints tell them apart. Eaten against real aggression while price
holds — absorption — favours the side that did the absorbing. Withdrawn
untouched — the level was never real, and the honest read is a vacuum where the
market thought a floor was. The third discipline is asymmetry: a stack commits
capital at a price, a pull withdraws it for free, and in a market where most
resting orders die by cancellation, the stack is the rarer and more informative
act. And the sequences outrank any single marker. Pull-then-restack behind the
intruder is the trap, and the reaction machine already names it S3, the
strongest reversal it knows. Repeated pull-on-approach at one price with
nothing ever traded is the spoof signature, S6. A defended level being eaten
while price holds its gains is not defence working — it is squeeze fuel."

- Q-LIQ.1 — Weights for the five states as episode evidence. My lean: ABSORPTION
  heaviest (rarest, prints-confirmed), DEFENDED_LEVEL and PULL_UNFILLED mid, the
  two far states carrying location only. Where do you disagree?
- Q-LIQ.2 — The near cut currently equals one half-hour of normal travel. Is
  holding time the right normalizer for how you trade, and should the episode
  layer use a tighter "near" than the marker does? (The primitives are
  persisted, so the boundary is fittable by query — the F16 register's own
  design rule.)
- Q-LIQ.3 — MAGNET_TARGET names a target at its own price, but today it feeds no
  target list (targets come from the clustering path). Should far stacks join
  `heatmap_targets_ranked`?
- Q-LIQ.4 — The level-reaction machine (S1-S6) is a working episode detector. Do
  you agree the episode layer should generalize THIS machine — same shape, more
  patterns — rather than grow a parallel one?

#### 3.6 How I'd read value

"Value is the market's memory of where business actually got done, and I read it
as the map rather than the weather. POC and the value area say where the market
last agreed on fair; every other stream describes how price is behaving relative
to that agreement. The edges are where the information is. Acceptance outside
value — time spent and volume built beyond the edge — is the market changing its
mind about fair, and it is the continuation fact that outlives any flow burst.
Rejection at the edge — a probe that comes back inside quickly — is the market
confirming the old fair, and it points back toward POC. A naked POC from a prior
session is unfinished business, and markets have long memories for unfinished
business. The structural oddity to sit with: this is the slowest, most
load-bearing stream in the stack, and it is the one stream with no vote — it
acts only as geometry. Whether that is a defect or a wisdom is a real question:
value tells you where you are, not what to do, and maybe a map should not vote."

- Q-VP.1 — Define acceptance for the break-accept episode: how much time or
  volume outside the edge before "accepted"? (The reaction machine's acceptance
  gate is 120 s / 150 contracts today.)
- Q-VP.2 — The developing window is a rolling 120 minutes. For your intraday
  read, is that the right memory, or does the session-anchored profile matter
  more once the session is mature?
- Q-VP.3 — F8b will give VP a real classifier. Should it vote CONTINUATION on
  acceptance / REVERSAL on edge rejection / BALANCE inside value — or do you
  want value kept voteless, a map by design?

#### 3.7 How I'd read the options field

"Options are the one stream describing the field price moves through rather than
the players moving it. Positive net gamma means dealers lean against motion —
they sell rallies and buy dips to stay hedged — so moves tend to die young;
negative means dealers chase, and moves feed themselves. Respect how blunt our
regime call is: it is literally the sign of one number, total GEX, so treat it
as a climate reading with wide error bars, not a signal. The walls are where the
field anchors — the biggest gamma strikes act like gravity, honest places to
expect stalls and honest magnets into expiry — and the 0dte bucket is the same
physics on today's clock. For gold specifically, two humilities: the chain is
monthly-only and thin, so GC's walls move slowly and deserve less weight than
the index products'; and the dealer-flow enrichment — vanna, charm — exists only
on the CBOE path, so ES and NQ see a richer field than GC ever will."

- Q-OPT.1 — R5 fades continuation conviction in MEAN_REVERSION. Do you want the
  mirror — extra conviction when the regime is MOMENTUM and flow agrees — or is
  the asymmetry (fade only) the right shape?
- Q-OPT.2 — Should the walls join the shared level grid the episodes will use,
  so a defended level AT the put wall scores differently from a level in open
  space?
- Q-OPT.3 — Given the thin GC chain, should the ledger weight the options
  dimension per product rather than uniformly?

### 4. Part five — the redesign on the table (VERBATIM, transcribe unchanged)

#### 5.1 The gap, stated once

"Memory lives in the indicators, not in the judgment. The trackers carry windows,
ages and histories; the directive that decides regime and bias is a pure function of
the context as of now. It does not know what it concluded last cycle. Every brief is
a cold read, and the fixes shipped so far (the price-trend veto, the lone-leg guard)
are patches on the symptom. The redesign gives judgment its own memory."

#### 5.2 The three layers

Table, columns `Layer / What it is / Exists today / New work`:
- `Events` / typed, timestamped occurrences with side and magnitude / mostly exists:
  absorption, sweeps, prints, level transitions all emit / promote pollable-only
  states to events (value-area acceptance, dynamics transitions)
- `Episode detectors` / small state machines that recognize named tactical
  sequences: stop-run-reclaim, break-accept, absorption-fail, initiative burst /
  one real precedent already runs in production — the level-reaction machine,
  TRACKING through APPROACH and TEST to a confirmed scenario, S1 to S6; R7 is a
  crude one; the raw material is captured / the detectors — one named pattern
  each, each replayable against stored tape as a fixture, generalizing the
  level-reaction shape rather than competing with it
- `Bias ledger` / per-product running state: a long case and a short case, each an
  evidence score; episodes add or subtract weighted evidence; everything decays on a
  time constant / nothing / the accumulator, the decay, and the emission rule —
  fire only when conviction is high AND a fresh episode confirms, which is what
  fixes 'right signal, wrong timing'

#### 5.3 Why mechanical, and where the LLM still earns a seat

"Signals need determinism, replayability against stored tape, and an audit trail —
a rule trace, not a story. All three say mechanical, and the mech-dimensions fork
already voted that way. The story falls out for free: if bias is a ledger, the
narrative is the ledger's changelog — 'long case 0.62, up from 0.48: sweep-reclaim
at 3408 (+0.10), absorption HELD on retest (+0.08), delta divergence still open
(−0.04)'. That sentence is generated by arithmetic. The LLM keeps two jobs: prose
polish on the brief, and offline pattern-mining over the event history — proposing
episode candidates for us to formalize, never deciding live."

#### 5.4 What it costs

"Machine cost is noise: events are a few hundred bytes and bounded deques cap a
pessimistic day at ~10 MB per product, against a stack that already holds full
depth-of-book history in memory; detector updates are microseconds beside per-tick
book processing. The real costs are design costs: decay constants that keep bias
from flip-flopping, a restart story (v1: in-memory, reset on restart — promoted to
Postgres snapshots only once it earns it), and validation, where the replay
infrastructure becomes the load-bearing asset. Every episode detector ships with a
replayed fixture from the real tape, red before green."

#### 5.5 Probabilities: calibrate, don't assign

"The conviction ladder on the card today (0.30 / 0.40 / 0.55 / 0.65) is a
hand-assigned probability table that has never been checked against outcomes. Step
zero of a decision matrix with probabilities is an outcome scorer over the stored
tape — did the move reach T3-scale targets after each episode type, by regime, by
session, by position in value. Operator priors seed every cell; measurement
replaces them where the sample allows; and each cell carries the manual's evidence
label — measured, mechanism, convention, or not measured and it matters — so the
matrix never hides which kind of number it is showing."

#### 5.6 The worked example: STOP_RUN_RECLAIM

"One episode, end to end, from fields that exist today. The pattern is the stop
run: aggression takes a support, finds nothing behind it, and price closes back
over the level — the market's most reliable misdirection, and a sequence the
five marker states and the reaction machine can already half-name. Ingredients:
a key level with role SUPPORT; the break — a sweep event at that price, or the
level leaving the book swept with a BROKEN verdict; the character of the break —
if the marker at that price read PULL_UNFILLED as price arrived, the floor was
removed rather than paid for, and a vacuum break travels on air, which makes the
reclaim MORE meaningful, not less; the reclaim — price closing back above the
level inside the reclaim window; the confirmation — on the retest from above, an
absorption event holding with the buyer as the absorbing side, or a
DEFENDED_LEVEL stack building underneath. Emission: STOP_RUN_RECLAIM, side LONG,
at that level, with a magnitude built from swept depth, reclaim speed and
confirming volume. The ledger adds its weight to the long case and starts the
decay clock, and the emission gate can now fire long precisely because a fresh
confirming episode exists while conviction is high — which is the timing fix,
stated mechanically. The open parameters — reclaim window, minimum sweep depth,
confirmation deadline — are Q-ABS.1, and the detector ships with a replayed
fixture from the stored tape before it goes live: red before green. The
reaction machine's S3 is this episode's cousin seen from the book's side; the
episode layer generalizes that machine rather than competing with it."

Mermaid for 5.2 (observation pipeline): nodes `event stream → episode detectors →
bias ledger → emission gate`, with a decay loop on the ledger and a dashed edge
`fresh episode` joining the ledger at the emission gate. Copy the plate init header.

### 5. Verification (implementer runs before publish)

1. Grep pass: every `Implementer grep` identifier above returns at least one hit in
   `src/`; report any that do not, change nothing.
2. Transcription pass: pick five VERBATIM sentences at random, diff against this
   plan — must be byte-identical (HTML entities excepted).
3. Theming scan: no color literal outside the token blocks; every new element takes
   background and color from tokens.
4. Render: page loads with no horizontal scroll at 390 px width; every mermaid block
   renders (no raw text fallback); anchors in the new TOC all resolve.
5. Publish: same URL, favicon unchanged, title unchanged. Confirm the returned URL
   matches https://claude.ai/code/artifact/1a95722d-6928-4b63-890f-b6751bb04f7d.

### 6. Verification queue — ALL RESOLVED 2026-08-21

- C3a: `DeltaTracker.get_regime_ladder` (`tracker.py:542-553`) forces both
  regime include-flags True, so the directive's `trend_1h`/`trend_30m`/`vol_30m`
  are live in production regardless of the prompt-display env flags. The
  reversal branch can fire and F2's veto is armed. No operator finding.
- C3b: `SynthInputs.svi_pressure_price_divergence` ← ctx
  `pressure_price_divergence` (`mech_inputs.py:87`, `:262-264`). Anchored in
  2.1.
- C1: the doctrine is F16 (ruled 2026-08-12/13). Recovered and quoted verbatim
  in 2.5.1, worked into 3.5 and 5.6.

### 7. Findings handed to the operator (not plan content)

**7.1 The F16 doctrine re-apply is overdue.** Each step measured 2026-08-21:

1. `d98be626` (2026-08-13) wrote the five-state doctrine into the live prompt
   skills.
2. `6c25e41e` + `1ecdc01f` (same day) withdrew it, because `skills/` is a live
   bind mount and the DEPLOYED image still ran the four-way producer — "the
   prompt was telling the model a five-state field exists on markers the
   deployed emitter never stamps." Both commits record the trigger: "Re-apply at
   deploy, in the same change as the image rebuild, by reverting this commit."
3. The producer has since deployed: `public.liquidity_dynamics` carries all four
   F16 columns, and 8,306 rows are stamped with the five states
   (DEFENDED_LEVEL 2,912 · PULL_UNFILLED 2,140 · MAGNET_TARGET 1,303 ·
   INTEREST_FADING 1,068 · ABSORPTION 883).
4. `skills/` today: zero five-state tokens anywhere (grep for the five names,
   0 files). The live prompts teach the four-way model the ruling replaced, and
   they are now stale in the direction the F16 ordering ruling called worse —
   the producer sends `marker_state` and the prompts never mention it.

   The exact change when ruled: `git revert 6c25e41e 1ecdc01f`, regenerate the
   golden prompt pins those commits moved, verify with a `skills/` grep for
   `MAGNET_TARGET` (the withdrawal-era count was seven files). It is a deploy
   the moment the Edit returns (live mount, `_load_skill` runs per prompt
   build), and it is doctrine text — the operator's to order, not mine to take.
   One honest qualifier: with the mech panel in force, the specialist prompts'
   influence on the VOTE is gone, but the macro/trader/brief prompt paths still
   render, so the stale doctrine still reaches the model where those run.

**7.2 The frontend never learned F16.** `frontend/contract/ws_contract.json`'s
`LIQUIDITY_MARKER` / `liquidity_markers` schemas carry none of `marker_state,
distance_ticks, traded_volume, trade_count`; and
`frontend/src/features/orderflow/tapeEvent.ts` colors the tape badge STACKING =
bull / PULLING = bear unconditionally — no side, no distance, so it predates
even the four-way model. A frontend work item, queued at the operator's call.

**7.3 Recorded, no action.** `docs/documentation/developer-manual/dm-10` describes
a pre-F16 architecture — already covered by the standing ruling that the
`docs/documentation/` tree stays as written; this plan cites it nowhere. And one
explorer claim did not survive verification: `skills/gc/trader_expert.md` does
NOT carry the marker_state doctrine (the quoted text lives in
`docs/specialists/absorption.md`); the live prompts are uniformly four-way.

**7.4 The iceberg suite is built, tested, and completely dark.** Found 2026-08-21
while scoping the operator's loading-detection question. `indicators/iceberg/` is
a full subsystem — `IcebergEngine` composing a native MBO detector
(`detector/native/fsm.py`), a synthetic refill detector
(`detector/synthetic/price_level_monitor.py`), size prediction
(`prediction/`), and outcome evaluation (`evaluation/outcome_log.py`,
`accumulator.py`) — and `IcebergEngine` is referenced by exactly two files in
the repo: its own module and `tests/test_iceberg.py`. Zero imports of the suite
from outside its own directory in `src/`; zero mentions of "iceberg" in
`main.py` or the context engine. The only "iceberg" the funnel knows is the
absorption-wall repetition doctrine in `mech_dimensions.py:551`, which borrowed
the word, not the code. Relevant now because the passive half of
loading-detection (someone refilling one side while price stays put) is exactly
what this suite computes. Its readiness is UNMEASURED — never wired may mean
never finished — so wiring it starts with running its own evaluation layer over
replay, not with trusting it. Also noted: `MetaOrderClusterer`
(`indicators/concentration/clusterer.py`) IS live inside the large-trades
tracker and already computes same-side burst campaigns
(`active_meta_order`, HHI `concentration`, `top_share`), stamped onto alerts as
`meta_order_concentration` (`large_trades/tracker.py:132`).

### 8. Extension: Part five gains the loading family (5.7)

Operator approval 2026-08-21: "yes this sounds great create a plan for it, or
add to the existing then ill arm the implementer and we'll continue." The
approved framing is the loading-detection design from the same conversation:
armed states, three independent episodes, log-first calibration. This section
is the implementer spec for that artifact extension. The §0 contract binds
unchanged; §5 verification runs again with the additions in §8.6.

**8.0 DECIDED, operator rulings 2026-08-21 (mid-turn message "my calls").**

1. **Loading alone never emits.** Operator's word: "no" to "does loading alone
   ever emit?". Loading strictly ARMS: it writes evidence to the ledger and can
   never satisfy the confirmation half of the emission gate. The gate itself is
   unchanged.
2. **The decay shape is the desk's recommendation, taken by the operator**
   ("ill go with your recommendations"; per D298 it stays the desk's): loading
   evidence decays on the order of HOURS, shakeout evidence on the order of
   MINUTES, and acceptance against the loaded direction CUTS the loaded bias
   immediately rather than waiting for decay. Exact half-lives come from the
   log-first phase, not from these words.
3. **The iceberg suite stays RETIRED, and block (h) SHIPPED.** The operator's
   stated lean was "my lean is towards leaving it as retired but I will hear
   from you"; the desk's verdict agreed and gave the measured reason; the
   operator then ordered `implement` on this plan, whose gate on block (h) was
   stated in the reply they were answering. That is ratification, so the block
   shipped. Per D298 the verdict stays the desk's, not the operator's.
   Recorded as **D353**. The suite is NOT deleted: that is a separate explicit
   order, because it is substantial implemented logic that is not ours.
   If this read of "implement" is wrong, the fix is one Edit removing the
   iceberg paragraph and the third settled line, and a republish.

**8.1 What lands where.** One new subsection at the end of Part five, after
`<!-- ── end part five ── -->`'s preceding content (move the end-marker comment
below the new subsection). Eyebrow `5.7 · the loading family`, heading
"Catching the move before it happens". Markup, classes, and spacing copy the
existing 5.1-5.6 subsections exactly; every wide element sits in `.tablewrap`
or `.plate`. Internal order: block (a) armed states, (b) three episodes not one
pattern, (c) LOADING, (d) SHAKEOUT, (e) LEVEL_RESOLUTION, the mermaid diagram
of §8.4, (f) risks and the log-first path, (g) the settled list, (h) the
iceberg paragraph (gated on §8.0 row 3), then the numbered questions of §8.5 in
the same `.qs`/`.qrow`/`.qid` structure as Part four. No new TOC chip: 5.7 is
inside Part five.

**8.2 VERBATIM page content.** Authored by the plan's author under the §0
departure recorded in DECIDED; every paragraph below lands byte-identical
(HTML entities excepted) and joins the transcription gate.

Block (a), armed states, two paragraphs:

"Catching a move before it happens cannot be prediction. Mechanically it is an
armed state: loading builds latent evidence that never emits on its own, and
its whole function is to change what the next event means. An unarmed system
needs the move itself to light up the flow dimensions, so it is structurally
late. An armed system needs only the first confirming event—the initial
push, the reclaim—because the case was already mostly built. The earliness
comes not from calling the origin but from needing one confirmation where the
flow-only read needs three."

"This drops straight into the ledger above. Loading is an episode family that
writes large evidence and never satisfies the confirmation half of the
emission gate. Nothing about the gate changes: high conviction AND a fresh
confirming episode, exactly as before."

Block (b), one paragraph:

"The trap would be one monolithic accumulation pattern: quiet, then loading,
then maybe a shakeout, then the move. The optional shakeout and the variable
timescale fork that pattern into a fragile grammar of special cases. The
stable version is three independent, context-free detectors whose sequencing
lives in the ledger's state and decay, not in hard-coded order."

Block (c), LOADING:

"LOADING—two modes, one direction rule. Aggressive: a string of large
same-side prints with follow-through, arriving out of a quiet regime (NEUTRAL
or CHOPPY on the confirmed-regime machine). Passive: one side keeps absorbing
at a level while price stays put—aggression keeps hitting it and keeps
failing. In both modes the loading side is the direction of the armed bias.
The aggressive primitive is already live: the meta-order clusterer inside the
large-trades tracker groups same-side prints within a time gap and a price
tolerance into bursts, reports the open burst's volume, prints and duration,
and stamps a concentration score onto every large-trade alert. What is missing
is not detection but memory: the burst evidence evaporates with its rolling
window, and nothing downstream treats it as a campaign."

Block (d), SHAKEOUT:

"SHAKEOUT—a fast move against the loaded direction into nearby resting
liquidity, then a reclaim. Because it is a separate episode, 'sometimes there
is a fake move, sometimes there is not' stops being a design problem: when it
does not happen, nothing was waiting for it; when it does, its resolution
adjusts the ledger. A sweep against the loaded side that reclaims is an
upgrade, not a contradiction—someone cleared the stops that would have been
fuel against the move, and probably filled at better prices. A sweep that
extends and gets accepted beyond the level refutes the loading read: the
loaded bias is cut at once, not decayed. The verdict is the reclaim, and the
S1-S6 machine already judges it."

Block (e), LEVEL_RESOLUTION:

"LEVEL_RESOLUTION—large prints in trend arriving at a level with heavy
resting orders is not one setup, it is a question, and the answer is the
level's outcome. Breaks with a real sweep (level_swept true, not mere
depletion): continuation, and the far stacks beyond it are the targets. Holds
repeatedly with the aggression absorbed: the trend side is being inventoried
against—reversal risk; decay the trend bias and credit the other side. The
deciding vocabulary is already live: HELD and BROKEN recomputed against the
live book, the repetition requirement before a wall counts as a wall, and the
five marker states."

Block (f), risks and the log-first path:

"Two honest risks, and one path that answers both. Base rates are unknown: a
string of large same-side prints in quiet is also a losing whale exiting, a
spread leg, or roll flow. Some of that is filterable by construction—exclude
roll windows, require follow-through, require repetition. But how often
genuine loading precedes a trend versus precedes nothing is a number nobody
has. And thresholds are per-product and per-time-of-day: quiet, large and
cluster must come from measured percentiles against the session profile, not
from constants. ~~So the path is log first, emit later: the detectors ship as
episode loggers persisting to the database with no influence on emission, run
for weeks on live tape, and the ledger weights are set from measured lift—the
same way the five marker states earned trust, with thousands of stamped
rows before doctrine leaned on them.~~ ⚠️ **SUPERSEDED 2026-08-22 by the
emission-arming ruling, and the two risks stated above are NOT dismissed with
it.** Calibration now runs concurrently with live rather than as a gate in
front of it, and what pays for that is a higher pre-launch bar: the outcome
scorer and the dashboard tape become preconditions for arming rather than
later phases, every threshold still ships as a logged prior fitted from the
session profile rather than as a constant, the rollout starts on GC alone, and
the arming carries a kill switch read once per evaluation plus an emission
budget. See `tasks/signal-redesign-implementation-plan-2026-08-22.md` P7. The whole layer is pure functions over
events already computed: no model call, kilobytes of state. What cannot be
promised is the origin tick: the mechanical read confirms only after the
reclaim or acceptance verdict, minutes behind the ideal discretionary read of
the same tape. The armed ledger is what turns minutes-after-origin into
well-ahead-of-the-flow-only read."

Block (g), the settled list, rendered as three short lines under a small
"Settled at the desk" label (same visual weight as Part four's callout labels,
reuse an existing class):

"Loading alone never emits. It arms; the gate still requires a fresh
confirming episode."

"Decay: loading on the order of hours, shakeouts on the order of minutes;
acceptance against the loaded direction cuts immediately. Exact half-lives
come from the logged episodes."

"The dark iceberg suite stays retired; the passive mode reads the absorption
wall and the marker states instead."

Block (h), the iceberg paragraph, SHIP ONLY once §8.0 row 3 records the
operator's confirmation:

"The retired iceberg suite chased two questions: is hidden size refilling
here, and how much remains. The first is already answered by simpler machinery
that is live—a repeatedly held wall under aggression, which the funnel
refuses to call a wall until it repeats. The second needed an academic paper,
a survival estimator and a tranche graph, and it is not load-bearing for any
episode here: the tradeable fact is that the level keeps holding, not the
size of what remains behind it. So passive loading is built on the absorption
and marker primitives, and the suite stays retired."

**8.3 Code facts for 5.7 (Implementer grep each identifier).**

- `MetaOrderClusterer`—`src/booksmart/indicators/concentration/clusterer.py`.
  Burst semantics from its own docstring: "a burst extends an open same-side
  burst when the trade is within `burst_timeout_seconds` of its last trade AND
  within `price_tolerance_ticks * tick_size` of its first price; otherwise it
  closes (timeout, price drift, or an opposite-side trade) and a new burst
  opens." `active_meta_order(side)` returns volume, prints, duration_seconds,
  first_price. `concentration()` is HHI over completed burst volumes in a
  rolling `window_seconds`; `top_share()` is the top burst's share. Both
  return 0.0 under `min_window_volume`.
- Stamped onto live alerts: `meta_order_concentration` at
  `large_trades/tracker.py:132` (payload key at `:280`).
- SVI quiet states: `NEUTRAL` and `CHOPPY`, rank 0 in `_REGIME_RANK`
  (`indicators/svi/tracker.py:34-40`), behind the confirmed-regime machine.
- Wall repetition: `_absorption_wall` (`ai/mech_dimensions.py:546-589`)
  requires a second HELD at the zone or `S1_CONFIRMED`/`test_count >= 2`, and
  any BROKEN at the zone disqualifies. Real break: `_realized_break`
  (`:596-612`) requires `level_swept`, not mere depletion.
- The iceberg suite: 3,472 lines, 25 files, referenced by exactly two files
  (its own `engine.py` and `tests/test_iceberg.py`); `IcebergConfig`'s
  docstring reads "Dormant iceberg configuration defaults". §7.4 is the full
  finding.

**8.4 The mermaid diagram: LOADING_TO_BREAK, end to end.** A sequence diagram
in a `.plate`, using the SAME `%%{init:...}%%` header as the existing
STOP_RUN_RECLAIM diagram (copy it exactly), placed between blocks (e) and (f).
Write `<br/>` as `&lt;br/&gt;` in the HTML source, per the existing diagrams.
Body, verbatim apart from the copied init header:

```
sequenceDiagram
    participant T as TAPE
    participant D as DETECTORS
    participant L as LEDGER
    participant G as GATE
    T->>D: quiet regime confirmed (NEUTRAL / CHOPPY)
    T->>D: burst of large buys, follow-through holds
    D->>L: LOADING long. Armed, long evidence up
    Note over L: conviction rising, no fresh<br/>confirming episode: nothing emits
    T->>D: fast push down through nearby stops
    alt reclaim confirmed (S1-S6)
        D->>L: SHAKEOUT resolved RECLAIMED. Long upgraded
        T->>D: push up, defended level breaks, level_swept
        D->>L: LEVEL_RESOLUTION BROKEN. Fresh confirming episode
        L->>G: conviction high AND fresh confirmation
        G->>G: emit LONG
    else accepted below the swept level
        D->>L: SHAKEOUT resolved ACCEPTED. Loading refuted, cut
        Note over G: nothing emits
    end
```

**8.5 Numbered questions for the page** (same structure as Part four; the
Q-regex in the transcription checker already matches them):

> ✅ **BOTH ANSWERED 2026-08-22, as the operator going with the desk
> recommendation. Reasoning: `docs/work-inventory.md` **D372**.**
> **Q-LOAD.1: arming requires TWO OR MORE same-side bursts within a window.** A
> campaign is repeated by definition, and single-burst arming admits every one-off
> into the population, which poisons the base rate the logged episodes exist to
> establish. This is the log-mode prior only; both definitions are measured from the
> same logs, tracked as **DE-8**.
> ~~**Q-LOAD.2: the DASHBOARD TAPE, not Telegram, while the detectors run log-only.**
> This follows §8.0 rather than negotiating with it. A chart is read when the trader
> looks, which is what "loading never emits on its own" describes; a Telegram push
> arrives whether or not they look and reads as something to act on, which is
> emission in everything but name. Same line as D371 draws for the refill surface.~~
> ⚠️ **STRUCK 2026-08-22 by the operator who gave it, and read the reason carefully,
> because the answer was not wrong.** Its premise was withdrawn. Every clause above is
> conditioned on "while the detectors run log-only", and the same day the operator
> ruled that they will NOT run log-only: emission is armed inside the sprint, Telegram
> included, so the live behaviour can feed the next round of improvements. The
> objection this answer raised, that a Telegram push is emission in everything but
> name, is now the intent rather than the hazard. So the reasoning stands and simply
> no longer applies. The dashboard tape is still built (P6) and is now a precondition
> for arming rather than a substitute for it. Destination:
> `tasks/signal-redesign-implementation-plan-2026-08-22.md` §1 and P7.

- Q-LOAD.1—What counts as a campaign: does one qualifying burst arm the
  ledger, or does arming require two or more same-side bursts within a window?
  The logged episodes will measure both; your prior sets the log-mode
  definition.
- Q-LOAD.2—While the detectors run log-only, where should the episodes
  render: a Telegram thread, the dashboard tape, or both?

**8.6 Verification additions** (on top of §5, all five of which run again):

1. Grep pass extends to: `MetaOrderClusterer`, `active_meta_order`,
   `meta_order_concentration`, `burst_timeout_seconds`,
   `price_tolerance_ticks`, `concentration_hhi`, `top_burst_share`,
   `_absorption_wall`, `_realized_break`, `level_swept`—each returns at
   least one file in `src/`. ⚠️ **`IcebergEngine` returns ZERO files, and the
   expected value here was EXACTLY TWO (the engine and its test), with more or
   fewer called a stop-and-report. That expectation expired the day after this
   was written and the zero is correct.** Item A of
   `tasks/iceberg-suite-deletion-2026-08-22.md` deleted the whole suite at
   `1fe5828a` by operator order, 38 files and 3,814 deletions, D368. The two
   were only ever evidence that a built-but-dark subsystem had stayed unwired,
   so a suite that no longer exists satisfies what this asked more strongly
   than two files did. **Run the grep anyway and expect zero**; anything above
   zero in `src/` is a revival and IS the stop-and-report this clause meant.
2. Transcription pass: extend `verify_transcription.py`'s Part-five eyebrow
   list with the 5.7 blocks and the settled list; Q-LOAD questions are caught
   by the existing pattern. Expected total rises from 43; all must match.
3. Mermaid count becomes 8/8 inside `.plate`; tables all in `.tablewrap`; tag
   balance clean; no en dash, no prose double hyphen.
4. Republish to the same URL with the favicon and the title unchanged.

### 9. Extension: hidden-size sensors (the refill tracker and the clip statistic)

Operator direction 2026-08-21, two messages. First: "back to the iceberg talk,
is it possible to have a smaller and simpler version of it that gives us what
we need for the loading etc states, such as refills and those other things you
mentioned. look into this". Then, on the desk's findings and the three-reading
answer: "ok how do we add all this to our tools, sounds like we need it. can
you draft a plan?" This section is that plan. It covers the two sensors that
are new code (the refill tracker with episode endings, and the clip-size
statistic) and parks the third reading (reload sequencing), which is
ledger-layer sequencing belonging to the family build in §8. D353 stands:
nothing here extracts from the retired suite.

**9.0 DECIDED (desk recommendations, taken by the operator's "ok how do we add
all this to our tools"; per D298 each stays the desk's).**

1. **Separate event, not a sixth marker state.** The refill tracker publishes
   its own `LiquidityRefillEvent` (defined beside `LiquidityMarkerEvent`,
   `core/types.py:449`); F16's five states and their ruled doctrine are
   untouched. F16 answers "which way is the book leaning"; this answers "is
   someone hiding size"—different questions that happen to share a sampler.
   Reversal: one edit at the emit site plus an F16 register amendment.
   Recorded as **D358**.
2. **`end_reason` ships in the first commit.** How an episode ends is the
   trade (consumed-through, pulled, price-left, faded); a log without endings
   cannot answer the calibration question "which ending predicts what".
3. **The alternation counters are confidence, never a gate.** A refill faster
   than the sub-comparison cadence shows no book oscillation at all (the size
   is restored between samples) while the trade counters still catch it;
   gating on `stacking_count`/`pulling_count` would blind the detector to
   exactly the fastest, most mechanical refills.
4. **Log-first, strictly.** No consumer, no WS serializer, no Telegram
   surface, no emission influence until distributions are measured from live
   tape. The provisional constants below exist only to bound log volume; the
   real thresholds come from the logged data. Same path as §8 block (f).
5. **All defaults live in code; no `config/` or `skills/` edits in this
   phase.** Editing the live-mounted templates ahead of the image that reads
   them is the 2026-08-14 incident class. Per-product overrides can move to
   the templates after calibration, behind the deploy that reads them.
6. **Additive only on shared surfaces.** The clusterer's payloads gain keys;
   no existing key changes shape or meaning.

**9.1 Why this is small: the found fact.** The dynamics sampler already
accumulates, per price per window, everything a refill detector needs:
`stacking_count`, `pulling_count`, `volume_at_window_start`,
`volume_at_window_end` (`_PriceAccumulator`, `liquidity/dynamics.py:50-57`)
plus trades at that exact price (`_window_trade_count` and
`_window_trade_volume`, `:88-89`). But the flush loop gates on net book
change—`if abs(acc.net_impact) < threshold: continue` (`dynamics.py:383`)—and
a refilling level nets to about zero by construction: consumed 400,
replenished 400, skipped. The refill signature is structurally invisible to
the marker path, and `public.liquidity_dynamics` therefore holds no
refill-shaped windows. Calibration CANNOT come from stored history, only from
running the logger; that is why this ships ahead of the rest of the family.
The detector is the opposite gate over the same accumulators.

**9.2 The refill tracker.** New module
`src/booksmart/indicators/liquidity/refill.py`, class `RefillTracker`,
composed inside `LiquidityMarker` (one attribute, two call sites: a forward
from `on_trade` carrying the print size, and one pass over ALL accumulators in
`_flush_window` before the `:383` gate, receiving the window's trade maps, the
mid, the key-level list, and the timestamp). `RefillConfig` dataclass beside
it; defaults in code per 9.0 row 5. Constants marked P are provisional in the
9.0-row-4 sense.

Candidate window, all conditions together:

- `distance_ticks < near_max_ticks`—the same doctrine-6 near cut F16 uses; no
  new distance constant.
- `traded_volume >= ratio_floor * display_ref` where
  `display_ref = max(volume_at_window_start, volume_at_window_end, 1)`;
  `ratio_floor` P=1.0. The level absorbed at least what it ever displayed.
- `traded_volume >= min_traded_contracts`, P per product—an absolute floor so
  one-lot noise at a two-lot level cannot qualify.
- `abs(net_impact) <= net_flat_fraction * display_ref`, P=0.25—and it is
  still there.

Episode state per tick-grid key (`_tick_key`): side fixed at open (a bid-side
level below mid refilling is a passive buyer, PASSIVE_LOADING long),
refill_windows, consumed_total, max replenishment ratio, clip stats, opened
and last-extended timestamps. Gap tolerance `max_gap_windows` P=1
non-qualifying window before the episode closes FADED. `end_reason`:

- `CONSUMED_THROUGH`—the final window printed at the level, the displayed
  size collapsed, and mid crossed beyond it at flush. Break confirmation;
  keeps `_realized_break`'s sweep-not-depletion doctrine.
- `PULLED`—size collapsed with no or few prints against it. The defender
  withdrew: loaded in full or abandoned; which one is resolved by what price
  does next, downstream, not guessed here.
- `PRICE_LEFT`—the level's distance reached `near_max_ticks` on the defended
  side. The defense worked; reuses the existing near cut, no new constant.
- `FADED`—gap tolerance exceeded with nothing decisive. Logged like the rest.

Clip statistic at the level: `RefillTracker.on_trade` keeps a bounded per-level
deque of print sizes (near levels only, pruned at flush), and episodes report
`modal_clip_share`, `mode_size`, `distinct_sizes`—an iceberg's display
quantity is constant, so its prints cluster at one size. This corroborates the
book read from the independent trade stream; two sensors agreeing is the audit
property.

Emission: publish on OPEN, on each EXTEND, and on END—the time series is what
calibration consumes. Defensive like the sampler's own `on_trade`: a sensor
must never be able to take the feed loop down.

**9.3 The clip statistic in the clusterer.**
`concentration/clusterer.py`: `_Burst` gains a bounded deque of print sizes;
`active_meta_order()` and the completed-burst records gain `modal_clip_share`,
`mode_size`, `distinct_sizes` (additive, 9.0 row 6). Placement two of the same
statistic: inside a directional burst it separates one algorithm slicing a
parent order from a crowd piling in, which upgrades aggressive LOADING from
"large trades appeared" to "one participant is working size".

**9.4 Persistence.** Locate the component that persists
`LiquidityMarkerEvent` into `public.liquidity_dynamics` and mirror it exactly
for refill episodes: same schema choice, same hypertable decision, new table
`refill_episodes`, alembic migration on the current chain head at build time.
The writer is defensive: a missing table logs `refill.persist_failed` and
drops the row; it never raises. Structlog keys: `refill.episode_open`,
`refill.episode_extend`, `refill.episode_end`.

**9.5 Build order (red before green, each step committed path-scoped).**

1. RED: `tests/test_refill_tracker.py`—the candidate gate (qualifying window
   fires; below the ratio floor does not; far level does not), the
   cadence-blind case (zero alternation, heavy traded volume, flat net STILL
   fires, alternation reported false), all four endings, side fixed at open,
   never-raises on malformed input. Committed failing, on its own.
2. GREEN: `refill.py`, the event, the two wiring call sites. Suite green,
   ruff clean.
3. RED then GREEN: the clusterer clip statistic.
4. Persistence and the migration, with §9.4's locate-and-mirror verification.
5. Mutation pass per `pin-the-defect`: mutate each gate comparison
   (`ratio_floor`, `net_flat_fraction`, the near cut, each `end_reason`
   branch, the gap tolerance); name the test that kills each; revert.
6. `python -m pytest tests -q` and `python -m ruff check src scripts tests`,
   output shown. No emoji in any new code file.

**9.6 Deploy and activation.** Code takes effect on image rebuild plus
recreate and at no earlier moment (`src/` is baked into the image, not
mounted); the migration applies from the freshly built image inside
`deploy.ps1`'s own ordering, so the mech-sprint 0028 hazard is handled by
riding that script. Joins the existing deploy queue rather than forcing its
own. Post-deploy check: rows arriving in `refill_episodes` within the first
RTH hour, and the three structlog keys visible in `docker compose logs`. Then
the calibration clock runs: distributions of the replenishment ratio,
refill_windows, and endings against subsequent movement; thresholds ruled from
measurement; only then any consumer, which is §8's PASSIVE_LOADING episode
reading refill events as one input. Reload sequencing (the traveling iceberg:
same-side episodes re-established at successive levels) is ledger-layer
sequencing over these events and builds with the family, not here.

**9.7 VERBATIM page content.** Lands inside 5.7 as a new `.col` after the
iceberg paragraph and before the questions, heading "What the iceberg leaves
behind" as an `h3`; the endings render as a `.tablewrap` table whose cell text
is outside the transcription gate; the fourth settled line joins the existing
callout. The paragraphs, byte-identical (HTML entities excepted):

"A smaller iceberg is possible because the hard part is already running. The
dynamics sampler accumulates, per price and per window, how many
sub-intervals the size grew or shrank, the size at the window's start and
end, and the trades that printed at that exact price. But its flush gates on
net change, and a refilling level nets to about zero by
construction—consumed 400, replenished 400, skipped. The refill signature is
not merely unread today, it is structurally invisible: the one component that
computes every input the detector needs discards exactly the windows the
detector wants. So the sensor is the opposite gate over the same
accumulators: heavy volume traded into a near level whose displayed size ends
where it started. Order a hundred lines, and nothing of the retired suite
survives into it—measured, not asserted: even the suite's simplest file keyed
everything on order identity, which the mini version does not need at all."

"That a level is refilling arms us; how it stops is the trade. Every episode
ends with a reason, shipped from the first commit, because the calibration
question the log must answer is which ending predicts what."

"Two companion readings ride the same data. Clip size: an iceberg's display
quantity is constant, so the prints it generates cluster at one size—at a
refilling level this corroborates the book read from the independent trade
stream, and inside a directional burst it separates one algorithm slicing a
parent order from a crowd piling in. And reload sequencing—the same side
re-establishing a refill a few ticks along after its level breaks or
withdraws, someone buying every dip with hidden size—is sequencing over these
episodes in the ledger, built with the family. The dividing line that keeps
the suite retired is transition versus magnitude: everything here is an
observable state change; the suite's dead weight was estimating how much
remains, which no decision above consumes."

The fourth settled line:

"The refill tracker, the episode endings and the clip statistic are the
iceberg's useful residue: state transitions only, log-first, no size
estimation."

**9.8 Verification additions.** Grep pass extends to `_PriceAccumulator`,
`net_impact`, `_window_trade_volume`, and `_tick_key`, each returning at
least one file in `src/`. Transcription total rises again and all must match.
The page structure gates re-run: every table wrapped, tags balanced, no en
dash, no prose double hyphen. Republish to the same URL with the favicon and
the title unchanged.
