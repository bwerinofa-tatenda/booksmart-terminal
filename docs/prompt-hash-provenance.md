# Prompt golden-hash provenance

Every time a golden prompt hash is re-pinned, the entry saying **which** hash
moved and **why** goes here. This file is the record; the test file carries the
constants and a pointer to this page.

Two gates pin prompt bytes, and they cover different surfaces.

| gate | pins | section below |
|---|---|---|
| `tests/ai/test_prod_orchestrator_unchanged.py` | the four brief and signal SYS/USR hashes, which embed `skills/gc/market_macro.md` and `skills/gc/trader_expert.md` | [Brief and signal hashes](#brief-and-signal-hashes) |
| `tests/ai/test_wp4_prompt_byte_identity.py` | the six shared specialist files, the nine code-side personas, the rendered frame, and the brief titles | [Specialist hashes](#specialist-hashes) |

**How to add an entry.** Re-pin the constant in the test file, then append a
dated entry to the matching section here. Say which hashes moved, which did not,
and why that split is the check that the commit did what it claims. An entry
that records only the hashes that moved cannot catch a change that reached a
surface it had no business reaching.

⚠️ **Compute the hashes that did NOT move by hand.** A failing assert
short-circuits the assert on the line below it, so a hash that moved when it
should not have hides inside its neighbour's failure. Several entries below
record that lesson after it cost a commit.

🔑 **A constant is a `Golden(sha, chars)` pair, and a re-pin updates both.**
Added 2026-09-02 under D497. Neither gate stores golden text: the renders embed
files this repo already tracks under `skills/` and `config/templates/`, so a
stored copy would be a derived duplicate of them and a diff is deliberately
unavailable. The character count is the one thing a failure can report instead,
and it is what separates a word changing from a whole skill file vanishing. The
worked case is the incident in `AGENTS.md`: a missing `skills/gc/trader_expert.md`
cut the signal system prompt from 83,461 characters to 628, and against a bare
hash that reads the same as a typo.

`tests/ai/golden_hash.py` refuses a pin whose two halves disagree, so a re-pin
that updates the hash and forgets the count fails at once rather than printing a
wrong number at the next real failure. The failure message itself carries the
subject, both hashes in full, the signed size move, and a pointer back to this
page. It is pinned by `tests/ai/test_golden_hash.py`.

**Why the record lives here rather than in the test file.** Both changelogs were
append-only comment blocks inside the test files, 263 and 175 lines, and they
are what the operator's ruling of 2026-08-26 named: a decision log transcribed
inline. Moved under D429 with no text changed. See `AGENTS.md` Conventions and
`tasks/comment-budget-2026-08-26.md`.

⚠️ **Every entry below sits between `vale off` and `vale on`, and that is
deliberate.** The entries are a dated record moved here word for word, not prose
written for this page, so correcting their punctuation would edit history to
please a linter. Vale adoption is forward-only. **A new entry you write goes
below the `vale on` marker at the end of its section**, where the linter reaches
it.

---

## Brief and signal hashes

`_GOLDEN_BRIEF_SYS`, `_GOLDEN_BRIEF_USR`, `_GOLDEN_SIGNAL_SYS`, `_GOLDEN_SIGNAL_USR`.

Pinned in `tests/ai/test_prod_orchestrator_unchanged.py`.

<!-- vale off -->

Regenerated 2026-07-02 (go-live prompt batch): BRIEF_SYS moved — market_macro.md
gained squeeze_watch lines in all exemplars + a squeeze_watch_armed exemplar +
self-audit (h) (C1), the corrected 21:00/22:00 UTC session-reset doctrine (C2),
the VALUE_REJECT detector-fact availability clause (A3), and the 1b price-regime
displacement doctrine (DP1). SIGNAL_SYS moved — trader_expert.md's EMERGING text
now cites SVI-ABSORBING only (flow-analyst removed), gained the panel-age
tempering bullet (F3), and carries the corrected session-reset line (C2).
BRIEF_USR / SIGNAL_USR unchanged by the 07-02 pass: every new user-prompt surface
in that pass (<detectors …>, <panel_age …>, generated_at) is flag-gated or
panel-path-only and never renders in the empty-panel dark prompts. Prior
provenance: P3/P4/P5/Phase-A regen 2026-07-01 (EMERGING skill text, reversal
section, price-regime 1b, VALUE_REJECT grammar + flow_regime renders).

Regenerated 2026-07-09 (killzone removal): the delta state's session accumulator
is now keyed/rendered as ``session_cvd`` — the unconditional "- Session CVD: N"
line (formerly "- Killzone CVD: N") changed BRIEF_USR/SIGNAL_USR bytes; SYS
hashes are untouched.

Re-pinned 2026-07-10 (WP0, symbol-agnostic branch — OD-4 / §2.5 stage 1): the
buysell removal dropped the program-detections surface from the empty-panel
user prompts (BRIEF_USR + SIGNAL_USR moved), and the on-branch trader_expert.md
scrub — embedded verbatim into the micro system prompt — moved SIGNAL_SYS.
BRIEF_SYS is UNCHANGED (market_macro.md is not scrubbed until WP4). These four
constants now pin the CURRENT post-buysell + already-scrubbed-trader_expert
output; the 3 corresponding node-ids were stripped from tasks/baseline-tests.txt
in the SAME commit (they are must-pass from here). Any further BRIEF_SYS/
SIGNAL_SYS movement before WP4 = stop-on-contradiction.

Re-pinned 2026-07-10 (WP4, OD-3 scrub commit — §2.5 stage 2): the market_macro.md
Buy/Sell-Program scrub (flow trio→duo, PROGRAM grammar/doctrine removed, flow
weighting re-normalised) is embedded verbatim into the brief SYSTEM prompt, so
BRIEF_SYS moved. SIGNAL_SYS is UNCHANGED (trader_expert.md was already scrubbed
on-branch and is untouched by WP4's scrub); BRIEF_USR / SIGNAL_USR are UNCHANGED
(the scrub only touched the macro skill body, not any user-prompt surface). Only
BRIEF_SYS is re-pinned here. Any BRIEF_USR / SIGNAL_SYS / SIGNAL_USR movement in
this commit = stop-on-contradiction.

Re-pinned 2026-07-25 (SVI volume-clock recalibration, bug register M1/S32): the
code-owned staleness ceiling moved 600s -> 1800s and gained an update-age arm,
so the doctrine embedded verbatim in the skill bodies had to move with it or
the LLM leg would fight the mech leg. market_macro.md (conviction tier + BLIND
SPOT list) moved BRIEF_SYS; trader_expert.md (recency bullet + the freshness/
staleness rule, which is the micro SIGNAL system prompt) moved SIGNAL_SYS.
BOTH USR hashes are UNCHANGED and deliberately NOT re-pinned — only skill
BODIES were edited, no user-prompt surface — and that asymmetry is the check
that this commit did what it claims. Any BRIEF_USR / SIGNAL_USR movement here
= stop-on-contradiction.

Re-pinned 2026-08-13 (A4 follow-through — the prose half). ALL FOUR move, and
each for its own reason, which is the check that this commit did what it claims:

- BOTH SYS hashes — market_macro.md and trader_expert.md are embedded verbatim
  into the brief / signal system prompts, and both taught a SIX-dimension
  ledger with a standalone ABSORPTION-AT-LEVEL the code has never had plus a
  VOLUME-PROFILE row A4 removed. They now teach the four the tally counts.
- BOTH USR hashes — the no-panel `<dimensions>` legend renders into the
  empty-panel user prompt, and it is now generated from the same
  `ai.dimension_ledger.DIMENSION_ROWS` as the panel's legend rather than from
  its own drifted copy.
A SYS-only or USR-only move here would mean half the change did not land.

Re-pinned 2026-08-13 (F16 task C — the stack/pull doctrine). ONLY the two SYS
hashes move, and that asymmetry is this commit's check:

- BOTH SYS hashes — market_macro.md and trader_expert.md are embedded verbatim
  into the brief / signal system prompts, and both taught the four-way
  side x dominant sign flip that F16 replaced. They now teach the five
  marker_state readings, including the two that abstain (MAGNET_TARGET and
  INTEREST_FADING carry NEUTRAL and score 0) and the inversion (ABSORPTION is
  the opposite sign to PULL_UNFILLED at the same price).
- BOTH USR hashes UNCHANGED and deliberately NOT re-pinned. Only skill BODIES
  were edited. `prompt_builder._state_token` does add a state token to the
  marker lines, but it renders only where a marker carries a `marker_state`,
  and the empty-panel dark prompt carries no markers at all. A USR move here
  would mean the state token leaked into a surface it has no business in.

Re-pinned again 2026-08-13, later the same day (T10 fallout). ONLY the two SYS
hashes move, and that asymmetry is again this commit's check:

- BOTH SYS hashes. Two numeric gates on `signed_pressure_long` were measured
  unreachable and replaced. `market_macro.md` gated its exhaustion archetype on
  `|signed_pressure_long| > 0.35`, met by 0 of 27 TRENDING_* rows, where the
  largest value ever seen on such a row is 0.073; it now keys "large in
  magnitude" off the product's own `regime_pressure_threshold`.
  `trader_expert.md` gated stale-vs-fresh divergence on `> 0.20`, met by 0 of
  2,919 warm buckets; it now keys off live `|signed_pressure_short|` past
  `neutral_threshold`, since sign disagreement alone runs 33% to 37%. The
  ABSORBING worked example also quoted `signed_pressure_long +0.31`, roughly
  6x the warm maximum, and now quotes a reachable `signed_pressure_short`
  value on the field that gate actually reads. Both files additionally state
  that short and long differ in LOOKBACK, not in side, which neither said.
- BOTH USR hashes UNCHANGED and deliberately NOT re-pinned. Only skill BODIES
  were edited, and no builder code moved. A USR move here would mean an edit
  meant for the system prompt reached the user prompt.

Re-pinned a third time 2026-08-13, and this one is the MIRROR of the pin above
it, which is the whole check. Only the two USR hashes move now:

- BOTH USR hashes. `prompt_builder` renders the SVI pressure line, and it now
  reads "Signed pressure (short and long are LOOKBACKS, not sides)". The
  operator read `signed_pressure_short` as sell-side pressure, which is the
  natural reading of the name, and nothing in the rendered panel said
  otherwise. This line renders even on the empty panel, because the fields
  default to 0 rather than being omitted, so the dark prompt moves too.
- BOTH SYS hashes UNCHANGED and deliberately NOT re-pinned. No skill body was
  touched by this edit. A SYS move here would mean a builder change leaked
  into the embedded skills.

Re-pinned 2026-08-13 (f16 five-state doctrine withdrawn from the live prompt):

- skills/ is a bind mount and _load_skill runs per prompt build, so d98be62
  reached the live model with no deploy, while src/ still runs the four-way
  sign flip it needs an image rebuild to replace. Measured in all three
  containers that day: zero files under /app/src/booksmart/indicators/
  liquidity/ mention marker_state, against seven under /app/skills/ naming
  MAGNET_TARGET. The six product skill bodies are reverted to the deployed
  doctrine until the rebuild ships; market_macro.md moved BRIEF_SYS and
  trader_expert.md moved SIGNAL_SYS.
- The three later commits on these files are PRESERVED, not reverted. d98be62
  was excised by a three-way reverse apply and the one conflict, the ABSORBING
  worked example, was resolved to keep d7e6215's signed_pressure_short +0.11
  while dropping d98be62's DEFENDED_LEVEL. Verified by hash: the working tree
  against d98be62^ is byte-identical to the three later commits combined.
- BOTH USR hashes UNCHANGED and deliberately NOT re-pinned. Only skill BODIES
  were reverted and no builder code moved, so `_state_token` still renders
  wherever a marker carries a `marker_state`; it simply never does on the
  deployed emitter. A USR move here would mean the revert reached a
  user-prompt surface.

Re-pinned 2026-08-17 (F1: the flow-abstention doctrine reaches the model):

- SIGNAL_SYS only. The trader_expert collapse section taught the pre-F1 rule,
  that a present NEUTRAL leg vetoes, against the exact panels 694dda7 flips,
  and its "exhaustion is already filtered out for you" bullet told the model
  not to perform a check nothing else performs. Replaced by the ruled prose in
  docs/standaside-f1-skill-prose-draft.md, byte-identical across gc/es/nq.
  The EMERGING section survives but now opens by saying the label is not
  normally rendered, because under production flags a lone directional leg is
  COHERENT before that branch can see it.
- BOTH USR hashes UNCHANGED and deliberately NOT re-pinned, and BRIEF_SYS too.
  Only trader_expert.md moved, and it loads into the signal SYSTEM prompt. A
  USR move here would mean a skill edit reached a user-prompt surface; a
  BRIEF_SYS move would mean it reached market_macro.md.
- This edit ships WITH the image rebuild, not ahead of it. skills/ is a bind
  mount and _load_skill runs per prompt build, so the text is live the instant
  it is written; the 08-13 note above this one is the record of what happens
  when those two get out of order.

Re-pinned 2026-08-18 (D272, council major 4: the profile's own grid reaches the
model). BOTH SYS hashes move and BOTH USR hashes must not, which is this
commit's check:

- BOTH SYS hashes. market_macro.md:40 and trader_expert.md:49 each told the
  model that the volume profile and book-liquidity bin the same traded volume
  on ONE shared grid, and each printed the heatmap's cluster width as the
  profile's. D268 gave the profile its own finer width (GC 20 -> 10 ticks, ES
  16 -> 4, NQ 60 -> 20) and moved no prose with it. Both clauses now name both
  widths and say that the overlap is read off PROXIMITY, since an exact price
  match is no longer what happens when a value level meets a book level. The
  doctrine underneath is unchanged and deliberately so: the profile does not
  vote, and a coinciding level is one piece of evidence wearing two hats.
- BOTH USR hashes UNCHANGED and deliberately NOT re-pinned. The only builder
  change is the three `vp_grid` values in `_SPECIALIST_PROSE_TOKENS`, which
  substitute into skills/specialists/volume_profile.md and reach the
  SPECIALIST prompts alone. A USR move here would mean a specialist token
  leaked into the brief or signal user prompt, which is what
  tests/ai/test_skill_vp_grid_prose.py exists to pin from the other side.
- This edit ships WITH the image rebuild, not ahead of it. `vp_grid` was
  redefined to carry both widths rather than a second token being added, so
  nothing new reaches the skills mount that the deployed image cannot fill;
  the 08-13 note above is the record of what the other ordering costs.

Re-pinned 2026-08-20 (F14, D312: the MBO bullet becomes CONDITIONAL rather than
being deleted). SIGNAL_SYS alone moves:

- SIGNAL_SYS only. trader_expert.md told the model that "MBO action counts on
  stack/pull events describe raw order-book activity in the comparison
  window". F14 removes the render that fed it, and b9cba68 had already made
  the description wrong by counting level changes rather than MBO events. The
  bullet now opens "If any MBO action or event count appears", and the
  parenthetical caveat is preserved word for word. Byte-identical across
  gc/es/nq.
- BOTH USR hashes UNCHANGED and BRIEF_SYS too, and this time they were hashed
  BY HAND rather than inferred from a green run. The failing SYS assert
  short-circuits the USR assert on the line below it, so a moved USR would
  have been invisible in the same failure. A USR move here would mean a skill
  edit reached a user-prompt surface; a BRIEF_SYS move would mean it reached
  market_macro.md.
- This edit does NOT ship with the image rebuild, which departs from the three
  notes above it, and the departure is the point rather than an oversight.
  The deploy is a cron one-shot at 07:11Z with nobody standing in the window,
  so an edit held for that window is an edit nobody makes. Deleting the bullet
  outright was the first attempt and it failed in the direction the 08-13 note
  names: the DEPLOYED builder renders "- MBO events (last interval)" at
  prompt_builder.py:1671-1675 under `if mbo_counts:`, and the dict that guard
  reads always carries three keys, so it is truthy at zero and the line
  renders unconditionally. Deleting the bullet would have stripped the caveat
  off a line the model still sees. A CONDITIONAL bullet is true under both
  images, so it needs no ordering at all.

Re-pinned 2026-08-21 (the phase-0 gate's one OUT-OF-SCOPE finding, which both
council legs flagged and neither fixed: trader_expert.md:292 on defender_type).
SIGNAL_SYS alone moves:

- SIGNAL_SYS only. The bullet told the model that defender_type is "live only
  while the MBO event stream feeds the book, unreliable on the MBP-snapshot
  fallback". ca993d8 (2026-08-12) made MBP the SOLE writer of the level view,
  so there is no MBO event stream feeding the book and the "live" branch names
  a state that cannot occur. heatmap.py:567-570 says so in the source, and
  :643-652 shows the arithmetic: defender_type is thresholded on vol_per_order
  over book.{bid,ask}_order_counts, which are synthetic at one order per
  populated price level. The bullet now states the permanent fact instead of a
  condition, and the tape-proxy fallback it points at is preserved word for
  word. Byte-identical across gc/es/nq.
- THE OTHER THREE HASHES WERE COMPUTED BY HAND, not inferred from a green run,
  for the reason the 08-20 note above records: the failing SYS assert
  short-circuits the USR assert on the next line, so a moved USR hides inside
  the same failure. Measured: BRIEF_SYS, BRIEF_USR and SIGNAL_USR all same.
- This edit needs NO deploy window, which is what separates it from the two
  notes above. Both of those turned on a fact that flips at the rebuild, so
  they had to be sequenced against it. This one is false on the DEPLOYED image
  too: ca993d8 predates the running build (2026-08-20T12:25:12Z) by eight
  days, so the bullet is wrong on both sides of 0.13 and correct on both sides
  after. _load_skill re-reads the file per prompt build with no cache
  (prompt_builder.py:342, called at :418 and :762), so it goes live on the
  next build either way.

Re-pinned 2026-08-22 (the F16 five-state doctrine RE-APPLIED to the product
prompts, reverting 1ecdc01f). BOTH SYS hashes move, neither USR:

- This is the re-apply the withdrawal commits were written to trigger. On
  2026-08-13 d98be626 taught the prompts the five marker states, and the same
  day 1ecdc01f took them back out because the DEPLOYED image still ran the
  four-way producer, so the prompts would have described a vocabulary the
  model never saw in its input. Both withdrawal commits recorded the trigger
  as "re-apply at deploy". The producer has since deployed: measured
  2026-08-22, public.liquidity_dynamics carries all five states in the last
  three days (MAGNET_TARGET 685, DEFENDED_LEVEL 660, INTEREST_FADING 517,
  PULL_UNFILLED 335, ABSORPTION 329) with no NULLs in that window. So the
  condition the withdrawal named is met and the text is true of the running
  system.
- BRIEF_SYS moves because the doctrine lands in market_macro.md; SIGNAL_SYS
  because it lands in trader_expert.md. Byte-identical across gc/es/nq.
- BOTH USR HASHES WERE COMPUTED BY HAND and are unchanged, for the reason the
  08-20 and 08-21 notes above record: the failing SYS assert short-circuits
  the USR assert on the next line, so a moved USR would hide inside the same
  failure. Measured directly through the builder: BRIEF_USR and SIGNAL_USR
  both hold. That is the expected result - doctrine belongs to the system
  prompt, and a USR move would have meant the revert reached a render.
- This edit needs NO deploy window and is not sequenced against the rebuild.
  skills/ is a live bind mount and _load_skill re-reads the file per prompt
  build with no cache, so the text is live for every new prompt the moment
  the write lands. It is safe in both directions BECAUSE the producer already
  deployed: the running image emits the five states, so the doctrine is true
  of the current build and of every build after it. That is exactly the fact
  that was false on 08-13 and is what the withdrawal was waiting on.

Re-pinned 2026-08-24 (LIQ.3: the target grid says what KIND of level each row
is). BOTH USR hashes move, NEITHER SYS:

- BOTH USR. <liquidity_targets> printed a tier, a block and a placement but
  never the row's source, while <key_levels> three sections up has always
  rendered its own `src:` token. LIQ.3 admits far liquidity stacks into the
  same grid as a second source, so an unlabelled row reads as a book level
  whatever it actually is. The targets render now carries the same `src:`
  form the key-levels section uses.
- THE FIXTURE MOVED WITH IT, and that half is the point rather than a
  convenience. `_golden_ctx`'s ranked row carried no `sources` key, so the new
  conditional rendered empty, all four hashes held on a green run, and the
  gate could not see the change it exists to catch. This function's docstring
  claims EVERY conditional section is populated, so the row now carries
  `sources: ["resting"]` - what every production row carries, since
  clustering.py:552 sets it on each resting level it builds. The row's OTHER
  unpopulated conditionals (`tier_strong`, `confluence`, `place`) were thin
  before this commit and are deliberately left alone.
- ALL FOUR HASHES WERE COMPUTED BY HAND, not inferred from a run, for the
  reason the 08-20, 08-21 and 08-22 notes above record: a failing assert
  short-circuits the one on the next line, so a moved hash hides inside its
  neighbour's failure. Measured: BRIEF_SYS and SIGNAL_SYS both hold. That is
  the expected result - this is builder code and reaches no skill, so a SYS
  move would have meant the render leaked into market_macro.md or
  trader_expert.md.
- This edit needs NO deploy window of its own. The render is builder code
  rather than a skills/ payload, so it is inert until the rebuild in both
  directions, and the token is emitted only for rows that already carry
  `sources`, which every clustering-built row does on the DEPLOYED image. The
  prompt therefore gains a label for something the running producer already
  emits, never a vocabulary it cannot fill - which is the failure mode the
  08-13 note above this one records.

<!-- vale on -->

Re-pinned 2026-09-27 (R7-1 of `docs/deploy-batch-2026-09-27-review.md`: the
signal prompt says what `STALE_CLOCK` means). SIGNAL_SYS moves; the other three
don't.

- SIGNAL_SYS. Row 7 of `tasks/priority-order-2026-09-25.md` split a stalled SVI
  clock out of `WARMING` into its own flow agreement code, `STALE_CLOCK`, and
  the prompt named every other code but that one. `trader_expert.md` gains two
  lines after the `WARMING_UP` bullet saying that Flow doesn't vote on it,
  identical in the gc, es, and nq forks. The render grew from 88,954 to 89,126
  characters, which is exactly the 172 characters inserted.
- All four hashes were computed by hand through the builder, since a failing
  assert hides its neighbour. BRIEF_SYS, BRIEF_USR and SIGNAL_USR hold, which is
  the check: the text lands in the signal skill only and reaches no render.
- The ordering is safe. The running image, deployed 2026-09-27 at 05:29Z,
  already emits the code (`fusion.py:241` inside the `booksmart` container), so
  the line describes something the producer sends. `_load_skill` caches per
  process, so each product reads the line at its next process start.

Re-pinned 2026-09-27 (row 17 of `tasks/priority-order-2026-09-25.md`, steps PC1
and PC2 of `tasks/candlestick-specialist-plan.md`: the candles specialist
becomes the fifth votable dimension). All four move, each by exactly the text
inserted.

- BRIEF_SYS, 66,850 to 66,971 characters (+121). `market_macro.md` gains the
  line `5. **CANDLES**: candles. ...` in its dimension list, the same in the gc,
  es and nq forks. The file's other edits swap a count or an ordinal for one of
  the same length (four to five, fifth to sixth), which moves no count, and so
  does the one edit to `options_flow.md` in each fork.
- SIGNAL_SYS, 89,126 to 89,195 (+69). `trader_expert.md` gains the table row
  `| 5 | **CANDLES** | ...`, the same in all three forks, with the same
  same-length swaps around it.
- BRIEF_USR, 8,194 to 8,295, and SIGNAL_USR, 9,806 to 9,907 (+101 each).
  `DIMENSION_ROWS` gains its fifth row, and each of the two user prompts
  renders the legend once.
- The five-dimension addendum in `prompt_builder.py` changes too (+9). It
  renders only with a panel, and each hash above moved by exactly the other
  text, so it reaches none of these four renders;
  `tests/test_prompt_builder_render_fields.py` pins it instead.
- The ordering has a window. The skill text reaches the live `skills/` mount
  at the branch's merge, and `DIMENSION_ROWS` and the fifth vote reach
  production only at the deploy after it. `_load_skill` caches the text in its
  builder, so a product process that starts between the two reads five
  dimensions in its system prompt against a four-row legend. The edits add no
  `{{token}}`, so nothing raises; the cost is a misleading prompt until the
  deploy, and step S3 runs the merge and the deploy back to back.

---

## Specialist hashes

The LF-normalised SHA-256 of the original, pre-tokenization specialist files, so the token-substituted GC render must reproduce them exactly.

Pinned in `tests/ai/test_wp4_prompt_byte_identity.py`.

<!-- vale off -->

LF-normalised SHA-256 of the ORIGINAL (pre-tokenization) specialist files.

`svi` re-pinned 2026-07-25 (SVI volume-clock recalibration, M1/S32): svi.md's
staleness section had to move with the code — it carried a competing ≳600s
watch line and the claim "there is no 600s gate in the code" (false both
before and after), and its warmup tier said the flow vote turns on at 5
buckets when the runtime forces a degraded defer below 20. The other five
hashes are UNCHANGED, which is the check that this edit touched only svi.

`svi` re-pinned again 2026-08-10 (T8, `ema_enabled` now defaults True) for the
same class of reason: the file told the specialist that `signed_pressure_ema`
"is dead by default (ema_enabled=False → None)", and T8 makes that false in the
very prompt the sentence ships in. `skills/` is mounted `./skills:/app/skills`
and drives the prompts, so a stale claim here is not documentation drift, it is
a contradiction handed to the model. The replacement also tells it how to read
a blank on an older row (never calculated, not flat flow), which the bare
removal would not have. The other five hashes are again UNCHANGED, which is the
check that this edit touched only svi.

`svi` re-pinned a third time 2026-08-10 (T12), and this one moves for a
different reason from the other two: `skills/specialists/svi.md` is untouched,
but the GC value of `{{svi_dmin_note}}` changed from "= 5 on GC, the for_gold()
config" to "= 5 on GC, the template value". `SVIConfig.for_gold()` does not
exist and no `for_gold()` classmethod survives anywhere in src/ (WP2 deleted
them all), so the old text named a config path to a model that could not be
reached. ES and NQ already said "the template value"; GC now matches them, and
it is accurate, since `gc-default.yaml` sets `directional_min_buckets: 5`
explicitly. A token-value change reaches exactly one hash here, so the other
five being unchanged is again the check.

Five re-pinned 2026-08-13 (A4 follow-through, the counting half): A4 dropped
volume_profile from `fusion._DIM_OF_KEY`, so the roster paragraph each of these
files opens with — "BookSmart reads every market through FIVE dimensions …, and
VOLUME-PROFILE" — became a count the code cannot reach, and `volume_profile.md`
additionally told its own specialist that "the brain counts ~1.5 votes, not 2"
for a level shared with the book. `skills/` is mounted `./skills:/app/skills`,
so those are contradictions handed to the live model, not documentation drift.
The roster is now FOUR with Volume Profile named as the map. `svi` is UNCHANGED
and deliberately NOT re-pinned — svi.md carries no dimension roster — and that
asymmetry is the check that this edit touched only the counting doctrine. The
volume_profile SPECIALIST, its roster entry and its data sections are untouched
(2026-08-12 ruling): what moved is what its output is COUNTED as.

ALL SIX re-pinned 2026-08-13, the FLOW fold one level down. The dimension ledger
says FLOW is ONE vote; how many readings collapse into it is a second claim, and
it had gone stale the same way. `buysell_program` was retired as a specialist
(`repository.py` calls the key RETIRED, there is no `indicators/buysell_program/`,
and `_FLOW_LEGS` is `("svi", "cumulative_delta")`), but all six files still taught
a THREE-legged fold, and `cumulative_delta.md` split a 45/30/25 weighting across
the leg that does not run. The fold is now the surviving PAIR everywhere; the
weighting is renormalised to the same 45:30 ratio (SVI ~60 / delta ~40, which
preserves 1.5 exactly and so adds no new claim), and the "~40% on sub-1h" figure
became "toward parity" rather than a freshly invented number, because `svi.md`
already states these are doctrine guidance and that no such weights exist in the
confluence logic. `svi` moves this time, which does NOT contradict the note above:
svi.md still carries no dimension roster, but it does carry the FLOW-leg count,
and that is the ledger this edit moves. All six moving is expected here, since
every one of them named the retired leg. `tests/ai/test_skill_dimension_ledger.py`
now derives the leg count from `_FLOW_LEGS`, so the next retirement fails there
first with the reason, and only then here with a hash.

`liquidity` ALONE re-pinned 2026-08-13 (F16 task C — the stack/pull doctrine).
Its doctrine 4 was the four-way side x dominant sign flip and now names the five
`marker_state` readings; doctrines 2 and 6 and the CRB states moved with it, as
did the absorption half's control-shift and refill caveats. The other FIVE are
unchanged and deliberately not re-pinned: no other specialist carries stack/pull
doctrine, so a second hash moving here would mean the edit reached a file it had
no business in.

`svi` ALONE re-pinned again 2026-08-13, later the same day, for a different
reason: the file misattributed a calibration. It said `neutral_threshold = 0.05`
was "calibrated near p95 of |signed_pressure_short|". Measured that day over
6,639 production buckets, 0.05 sits near p95 of |signed_pressure_LONG| and only
around p65 to p85 of |signed_pressure_short|; the p95-of-short description
belongs to `regime_pressure_threshold = 0.13`, which `svi/config.py` documents
and which was re-measured at GC's 0.1316. The sentence mattered beyond tidiness
because it was quoted as the provenance for why `tracker.py:330`'s DRIFT-hold
branch is dead, and a wrong provenance for a real defect is how a re-rooting
starts. The other five are unchanged and deliberately not re-pinned: no other
specialist quotes an SVI gate's calibration, so a second hash moving here would
mean the edit reached a file it had no business in.

`svi` ALONE re-pinned a THIRD time 2026-08-13, closing the ambiguity the two
edits above kept circling. The file used short and long in both senses without
ever saying so: as LOOKBACKS in the window names and in
signed_pressure_short/long, and as SIDES in the flow_regime values and in the
CURRENT_BIAS the model emits. Ten lines separate the two uses. A convention
paragraph now states the split, both consequences of it (the 50-bucket field is
about 2.1x narrower by construction, so no threshold carries between windows;
and a sign disagreement is ordinary, 32.5% to 36.6% of warm buckets), and one
sentence that said "if you read those states on a short window" now says "on too
few buckets", which was the third sense in the same file.

The other five are unchanged and deliberately not re-pinned. `cumulative_delta`
was checked and left alone on purpose: it uses "short windows" and "long
windows" for DURATIONS next to 4h/8h deltas, where no side reading is available,
so amending it would add noise to a file that has no defect. A second hash
moving here would mean the edit reached a file it had no business in.

Re-pinned 2026-08-13 (f16 five-state doctrine withdrawn from the live prompt):
skills/ is a bind mount and _load_skill runs per prompt build, so d98be62 reached
the live specialist with no deploy, while src/ still runs the four-way sign flip
it needs an image rebuild to replace. Measured in all three containers that day:
zero files under /app/src/booksmart/indicators/liquidity/ mention marker_state.
liquidity.md item 6 therefore promised a filter the code does not apply, so the
skill body is reverted to the deployed doctrine until the rebuild ships.

- Only `liquidity` moves. The other five are unchanged and deliberately not
  re-pinned, which is the check that the revert stayed in the one file it
  names. A second hash moving here would mean it reached a file it had no
  business in.
`svi` ALONE re-pinned a FOURTH time 2026-08-15, and this one is not an edit to
the skill file at all: svi.md is unchanged and the move came from underneath it.
{{svi_bucket}} substitutes config/templates/gc-default.yaml's bucket_volume,
which D234's follow-on took from 500 to 400, so line 9 now reads "fixed-VOLUME
buckets (400 GC contracts)". Verified as the ONLY line that moved before this
hash was touched, by rendering the prompt and printing every line containing
400 or 500: exactly one. That is the token working as designed -- the prompt
quotes the bucket size the tracker actually uses, and a stale 500 here would
have told the model the wrong unit for every number it reads.
Worth knowing when reading this file: config/ is a bind mount, so this render
moved in production the moment the yaml was written, for every process started
after it. The other five are unchanged and deliberately not re-pinned; a second
hash moving here would mean the calibration reached a file it had no business
in.
`svi` ALONE re-pinned a FIFTH time 2026-08-15, hours after the fourth and in the
same paragraph the fourth one left alone: regime_pressure_threshold was a literal
0.13 and is now {{svi_gate}}, resolved per product through load_svi_config. This
is the held-back half of 7ba3a54, which 6f5ce22 reverted off the mount because
the running image could not fill the token; that image is now deployed and all
three containers were confirmed rendering it before this hash was touched.
The reason it needed re-deriving rather than restoring: 7ba3a54's own message
said "GC's rendered VALUE does not move; its bytes do", and that has stopped
being true. GC's gate moved 0.13 -> 0.145 with bucket_volume in ee5ecf2, so the
GC prompt had been quoting a gate its own tracker no longer classified on, and
this substitution closes that too. The worked example beside it moved with the
gate, because it carried its own 0.11-versus-0.13 literal that inverts for both
index products. Confirmed by diffing the GC render before and after: one hunk,
that paragraph, nothing else. The other five are unchanged and deliberately not
re-pinned; no other specialist states an SVI gate, so a second hash moving here
would mean the edit reached a file it had no business in.
`volume_profile` ALONE re-pinned 2026-08-18 (D272, council major 4), and this one
is both halves at once: the skill body moved AND the token underneath it moved.
The paragraph told this specialist that its own bars and Book-Liquidity's clusters
bin the same traded volume on one shared grid, and {{vp_grid}} printed that shared
width as a single figure. D268 gave the profile its own finer width and moved no
prose with it, so the single figure was necessarily one grid stated as the other,
and it was the heatmap's on all three products. {{vp_grid}} now carries BOTH
widths -- GC "$1.00 / 10 ticks" against "$2.00 / 20 ticks" -- and the paragraph
says an exact price match is no longer the tell that a value level has landed on a
book level, so judge it by proximity. What is deliberately NOT changed is the
doctrine the paragraph exists for: the profile still does not vote, and the shared
level is still one piece of evidence wearing two hats rather than two
confirmations or one and a half.
Redefining the existing token rather than adding a second one is the point of the
shape: a new {{token}} in a mounted skill that the deployed image cannot fill
raises `unresolved skill token(s)` on the next restart, which is the 2026-08-14
incident. This edit therefore ships WITH the rebuild and could also survive
arriving ahead of it.
The other five are unchanged and deliberately not re-pinned. No other specialist
body states a grid width and none substitutes {{vp_grid}}, so a second hash moving
here would mean the token reached a file it has no business in.

Re-pinned 2026-08-22: LIQUIDITY only, the F16 five-state doctrine RE-APPLIED
(reverting 6c25e41e). This is the re-apply that commit was written to trigger.
d98be626 taught the specialist the five marker states on 2026-08-13 and 6c25e41e
withdrew them the same day, because the DEPLOYED image still ran the four-way
stacking/pulling producer and the prompt would have named a vocabulary absent from
its own input. The producer has since deployed: measured 2026-08-22,
public.liquidity_dynamics carries all five states over the last three days with no
NULLs, so the withdrawal's stated condition is met.
The edit adds NO new {{token}}, which is what makes it safe on a live mount in both
directions: a new token the deployed image cannot fill raises `unresolved skill
token(s)` on the next restart, and that hazard is absent here. Verified by grepping
the staged diff for added lines carrying `{{`, which returned nothing.
The other five stay unchanged and are deliberately not re-pinned. Only the liquidity
specialist describes the marker states, so a second hash moving here would mean the
doctrine reached a file it has no business in.

Re-pinned 2026-09-04: LIQUIDITY only, the book-regime block (D499 item 2, approved
by the operator as drafted). e6874c14 32989 chars becomes 50ec4907 37515 chars,
+4526. The block teaches the seven regime keys the C4 work added to
`heatmap_dynamics`, and the doctrine it exists for is that `regime_shift_ticks` is
only signed when `regime_shift_basis` is "avg", so a "max" magnitude carries no
direction and must never be compared against an "avg" one.
The other five stay unchanged and are deliberately not re-pinned, and this time
that split was computed BY HAND rather than read off the run, because the gate's
own failure message says a failing assert short-circuits the one below it. All six
renders were hashed in one pass: cumulative_delta e6890fad 8646, large_trades
b311ad36 12675, options 4338e60f 11022, svi 42ae9163 15185 and volume_profile
d81588 7349 all reproduce their pins exactly. Only the liquidity specialist
receives `heatmap_dynamics`, so a second hash moving here would mean the block
reached a file it has no business in.
The edit adds NO new {{token}} and the five it already carries still substitute,
so it cannot raise `unresolved skill token(s)` on a restart the way the 2026-08-14
incident did. Verified two ways rather than by reading: the staged diff carries
zero added lines containing `{{`, and the GC render passes the gate's own
`"{{" not in rendered` assertion.
This entry differs from every one above it in a way worth stating plainly, because
the shape is the 2026-08-14 hazard rather than the safe direction: THIS EDIT IS
AHEAD OF ITS IMAGE. The running image was built 2026-09-01T21:14:34Z, while
`regime_shift_ticks` and `regime_shift_basis` landed at 51e5f6ee and
`regime_dwell_seconds` and `regime_window_seconds` at c71a3cce, so four of the
seven keys the block names are not emitted in production at the moment it was
written. It was written that way on an explicit operator instruction, and the cost
is bounded rather than assumed: `load_specialist_prompt` is `@lru_cache`, so the
running processes hold their old text and the exposure is a process start on the
old image before the deploy. What it would cost there is a misleading prompt and
not an outage, and the block's own last two bullets reduce even that, since they
tell the model that absence means not yet computed and that "UNKNOWN at 0.0" means
no regime read is available.

<!-- vale on -->

Re-pinned 2026-09-27 (row 17 of `tasks/priority-order-2026-09-25.md`, steps PC1
and PC2 of `tasks/candlestick-specialist-plan.md`: the candles specialist
becomes the fifth votable dimension). Five move and svi holds.

- cumulative_delta 8,646 to 8,655, large_trades 12,675 to 12,684, liquidity
  37,515 to 37,524, options 11,022 to 11,031 and volume_profile 7,349 to 7,358,
  +9 each. The sentence in each file that names the dimensions gains CANDLES:
  "OPTIONS/GAMMA and LARGE-PRINTS" becomes "OPTIONS/GAMMA, LARGE-PRINTS and
  CANDLES", which is the nine characters. The words around it swap a count or
  an ordinal for one of the same length.
- svi holds at 42ae9163 15,185, which is the check: `svi.md` isn't among the
  edited files.
- No `{{token}}` is added. The window between the merge and the deploy is the
  one the brief and signal entry of the same date describes; here it is
  `load_specialist_prompt`'s `@lru_cache` that holds the old text per process.

