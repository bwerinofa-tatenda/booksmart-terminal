# Chart markers and the two slow columns - diagnosis, 2026-08-27

## STATUS

- **STATUS:** all four items are FIXED, verified, pushed, and **LIVE IN PRODUCTION**. Items 1 and 2
  reached production in the deploy `bias-ledger-accumulator` ran at 2026-08-27T22:24Z, which was
  after item 1's green at 21:51Z, so a single deploy carried both halves of item 1 together as
  required.
- **LAST UPDATED:** 2026-08-31T13:05Z, from `[DateTime]::UtcNow`. 🔒 **THE SESSION THAT DID ITEM 5
  WAS CLOSED HERE, DELIBERATELY, WITH THE FIX SET COMMITTED AND UNSHIPPED.** Operator: *"looks like
  work in this session is done, I will close it now and reopen it if the heatmap is still buggy or
  when we need to extend it to the other products"*. The two reopen triggers are in `OPEN`, and so
  is the thing a cold reader most needs to know, which is that **nothing is running and nothing is
  on a timer**: the fix set sits at `1effc253` and ships on the PEER's next deploy. Measured at
  close, both landing stamps still read 2026-08-27, the bundle at `22:24:33Z` and caddy at
  `22:25:20Z`, so it had not shipped. Item 5's remaining work is unchanged by the close and is not
  reopen-gated: the re-look, then 2a and 2d, with DE-42 holding the record in
  `docs/work-inventory.md`.
  Earlier, 2026-08-31T09:44Z. ✅ **THE DEPLOY IS RULED TO THE
  OTHER SESSION: *"we will deploy from the other session"*.** That closes the last open item of the
  fix cycle, and this session runs no deploy for item 5. Recorded in `tasks/operator-rulings.md` in
  the turn it was given, with the destination named there; `NEXT` below carries the check that says
  whether the peer's deploy has landed, which is the frontend bundle rather than the backend image.
  ✅ **D480's blast-radius cell now carries the ruling as well, at `cb6c937f`.** It was held for
  eleven minutes because `docs/work-inventory.md` was dirty with the peer's `DE-45` row; the debt
  was written into `NEXT` first and cleared by polling `git status` rather than by editing through
  the protocol. **Nothing in this task is now open except the peer's deploy and the re-look after
  it.**
  Earlier, 2026-08-31T09:35Z. **THE FIX-SET DECISION ROW IS
  WRITTEN AND THE FIX CYCLE IS COMPLETE TO ITS LAST COMMITTABLE STEP. THE ONLY THING LEFT IS THE
  DEPLOY, WHICH IS THE OPERATOR'S CALL.** The row is **D480** at `b084b359`, and it carries the
  live-look FAIL with the tier table and the union arithmetic, the book evidence, every design call
  (dim rather than hide, the server rollup deliberately untouched, the union-aware clamp semantics,
  header-only columns never anchoring, SUSPECT riding along on its no-set-site grep), the
  `MAX_TEXTURE_SIZE` and 19.66-to-39.3 MB consequences, the rejected alternatives, and the D298 line.
  🔑 **Seven things went into it that did not exist when the cycle started**, and they are the value
  the review steps bought: the council's convergent defect reached by two blind legs by different
  methods; Codex M2 refuting a rejection rationale that was mine; the N1 correction that a NO_MID
  column packs `base_tick` 0 rather than -512; C1b dropping the union cache the adjudication
  planned; C1c collapsing two positioners into one, a deletion justified by a surviving mutant
  rather than by taste; the C7 correction that an UNSEEDED column KEEPS its levels, so the two
  `carriesAnchor` bits are excluded for two different reasons; and the fixes-leg's F1 with the
  second instance it missed. ⚠️ **D479 was the highest allocated rather than the D473 the plan
  predicted**, because the peer took D474 to D479 overnight. `fc529367` then updates DE-42 and
  DE-43, whose gate cells both still read as though the live look were ahead of them.
  Earlier, 2026-08-31T09:26Z. **THE FABLE FIXES-LEG HAS LANDED,
  ITS REPORT IS COMMITTED UNREAD AT `8b09cc13`, IT IS ADJUDICATED, AND BOTH MINORS ARE CLOSED.**
  Verdict **APPROVE WITH MINORS**, 10 raw findings culled to 2, no blocker, and no major. It read
  analytically start to finish: **Bash was dead for the whole leg**, so it ran nothing and re-derived
  every literal by hand instead.
  🔑 **F1 ACCEPTED, and it was worse than the leg scored it, because the same defect had a SECOND
  instance in the production file that the leg never reached.** The bench's control docstring
  described the pre-D440 upload in the present tense and named `renderState.ts`, which holds no GL
  code. Chasing the third of its three claims is what turned up the other one: **a column really is
  a texture ROW now.** `integerTexture(gl, width, height)` is called as `integerTexture(gl, TEX_ROWS,
  RING_CAPACITY)`, so the book is **4,096 wide by 2,400 tall**, and `uploadRange.ts:133` uploads it
  at `x=0, y=firstSlot, w=texRows, h=span` under a header that says so outright and carries the
  measurement that bought it, 48.20 ms as 2,400 one-pixel calls against 15.20 ms as one. So
  `textureLimitOk`'s docstring, reading "the texture is `RING_CAPACITY` wide by `TEX_ROWS` tall", was
  **exactly backwards**. ⚠️ **No behaviour follows from it only because the predicate is
  `>= Math.max(RING_CAPACITY, TEX_ROWS)` and a max cannot tell the two dimensions apart. That is
  luck, not design.** Both fixed at `dcd9f86e`; comment-only, so nothing is owed red-first.
  ✅ **F2 REFUTED, on the one command the leg could not run.** It reported `HeatmapEngine.ts` and
  `regions.test.ts` as carrying uncommitted edits; `git status --porcelain -- frontend/src/features/
  heatmap frontend/scripts` returns nothing, and both were committed before the dispatch
  (`c4a38a3c` and `58a0c3b3`). **The leg reported a blind spot rather than asserting past it, which
  is the right behaviour and is why it cost one command instead of a diagnosis.**
  Re-gated after the two docstring fixes: typecheck rc=0, heatmap 279 in 26 files, the bench parses,
  Vale 0 on changed lines.
  Earlier, 2026-08-31T09:01Z. **C7 IS COMMITTED IN FOUR PIECES
  AND THE FABLE FIXES-LEG WAS DISPATCHED.** The four: `8cbaed4e` the bench premise,
  `78fb9516` the anchor docstring, `c4a38a3c` the lazy staging, `e4abd0de` the strengthened ring arm
  plus this block. Four rather than one because each carries a different subject and a commit whose
  subject needs an "and" is two commits; no red-before-green split is owed anywhere in C7, since the
  only behaviour-adjacent change is itself a test.
  🔑 **The dispatch is logged in NEXT with the four facts, and the one worth reading here is that
  the SCOPE IS NOT THE RANGE.** `BASE2..HEAD` has grown to 136 commits and **114 of them are the
  peer's**, so a leg handed the bare range would have spent itself on marker, news and bias-surface
  work. It was given the 15 files and the 22 shas instead.
  ✅ **The `.gitignore` step the plan put first was not owed**: line 157 `!docs/*-review.md` already
  covers the report path. ⚠️ **`git check-ignore -v` cannot settle that** - it exits 0 and prints
  the matching line even when the match is a negation, so it reports "ignored" for a file that is
  not. A throwaway `docs/zzz-probe-review.md` coming back `??` from `git status` is the decisive
  probe, and it is the one that answered it.
  Earlier, 2026-08-31T08:52Z. **C7 IS IN, and it closes the fix
  set: Opus N4 to N6 and both Codex minors.** One of the five needed no code at all, three are
  comment, docstring and memory, and one is a strengthened arm.
  🔑 **N4 is the one worth reading, because the comment it replaced was wrong in every figure while
  the assertion under it was right all along.** It claimed a re-derive re-places the ring "against a
  base 600 ticks higher"; the jump is 3,200 and the base moves 18,476 to 21,195, because the
  arriving 23,499 widens the union to 4,518 rows and pushes it past the texture. Every band the ring
  holds then falls 896 to 1,190 rows BELOW the texture and the arriving column's own levels sit at
  rows 2,752 to 2,879, so mid height comes back ground for **all 2,504 px**. That figure is
  measured, not derived: the check prints its detail only on failure, so the threshold was flipped
  to `1.1` for one run and reverted. What keeps it a discriminator is the arithmetic on the other
  branch, and that is now in the comment: a one-column upload leaves the other 2,399 columns at
  18,476, where bases 20,005 to 20,076 lay their level strip across row 2,048, which is 576 columns
  and 76% ground, below the 90% the check wants.
  🔑 **N5's mutant is what makes "no unit arm" an honest answer rather than a lazy one.** The 39.3 MB
  of staging is now allocated only when the context survived `textureLimitOk`, with one clause added
  to `upload()`. Inverting that condition, so a real context gets no staging, fails the headless gate
  at 12 assertions headed by `the canvas is a book, not a blank field - 1 distinct colours across
  2504px`, and leaves **all 279 jsdom arms green**. Under jsdom every engine has `gl === null`, so
  the property is not observable through the public API, and the right answer is to say so rather
  than to add an API that would make it observable.
  ⚠️ **N6's first draft was WRONG, and reading `sampler.py` is what caught it rather than any test.**
  I wrote that an unseeded column "has no book at all". `sampler.py:173-176` says the opposite in as
  many words, that UNSEEDED **keeps its levels**, and `column.py:118` computes its `base_tick` from a
  real mid. So the asymmetry the clause exists to state is the other way round: NO_MID's base is a
  header literal and anchoring on it is a WRONG price, while UNSEEDED's base is a RIGHT price that
  the client draws empty, so letting it widen the union spends headroom on rows the shader never
  reads. Same constant, two different arguments, which is exactly what N6 asked for.
  🔑 **Codex m1 is confirmed, and the second of its two mutants is the measurement of the gap.**
  The ring arm now captures `priceView` before the header-only column arrives and asserts it
  unchanged. Codex's own derived mutant, the anchor filter applied only while `viewportBaseTick ===
  null`, is killed by the NEW arm ALONE at 34,256 against 1,024, with both pre-existing header-only
  arms green. Removing the filter outright kills the new arm and the batch arm, and **`a header-only
  column never anchors the viewport` SURVIVES it**, because `anchorUnion` carries its own filter that
  rescues the NO_MID-first order. That is the gap Codex named: the arrival order the tape produced is
  viewport-already-valid, and nothing covered it.
  **Codex m2 needed no code: C4 had already closed it, and the mutant proves that rather than
  asserting it.** Anchoring on `maxBase` instead of the newest base is killed by both C4 arms, at
  -3,696 against 768 in the falling one and 232 against 1,500 in the wide-union one, with every
  pre-existing arm green, because in all of those the newest base IS the max.
  Gates: typecheck rc=0, 2,410 frontend tests in 188 files, 279 heatmap, the headless GPU gate at
  48 of 48 including C3's dim at 0.435, no-legacy-client clean, eslint clean over `heatmap` and the
  bench. The two `MarkerInfoCard` eslint errors are the peer's and are COMMITTED at `894d6b13` and
  `4a3dfdd2`, not working-tree.
  **Still to come: the Fable `xhigh` fixes-leg, the fix-set `Dnnn` row, the frontend-only deploy,
  the live look RE-taken, then 2a.**
  Earlier, 2026-08-31T08:47Z. **C4 IS IN, at `1ea32c60`, two
  arms, and the interesting result is what it measured about the arms that were already there.**
  Every existing arm drove a union that FITS, so the centring was only ever dividing a positive
  spare. Past 4,096 the spare goes negative and the arithmetic INVERTS: a wider union pushes the
  base UP toward the union's middle, costing the newest column room below and buying it room above.
  That is the direction the measured 2,568-tick GC union was heading in, and it was asserted
  nowhere. One arm per clamp state, because the two say different things. A union of 5,096 with the
  newest column 2,000 above its bottom leaves the offset at 1,500, inside `[768, 2304]`, so NEITHER
  clamp binds and the centring itself is what the arm reads; both far ends are clipped (rows -500
  and 4,596) while the live edge is whole with 1,500 rows below and 1,572 above. A fall onto the
  BOTTOM of a 7,024 union wants an offset of -1,464, meaning a live edge hanging off the texture,
  and the floor refuses it at exactly 768.
  🔑 **Three mutants, and the third is a CONTROL that was worth running rather than reasoning
  about.** Clamping the spare at zero (`Math.max(0, TEX_ROWS - W)`, the harmless-looking defensive
  edit) is killed by the first new arm ALONE, at 2,000 against 1,500, with all ten `reDerive.test.ts`
  arms staying green: that is the measurement of how far the wide-union path was unpinned, and it is
  Opus M2's finding confirmed from the other side. Dropping the floor to 0 is killed by the second
  new arm plus reDerive arms 8 and 10. Widening the upper clamp to the full budget is killed by SIX
  pre-existing arms and by neither new one, so C4 correctly adds nothing there and no arm was
  invented for it. Predicted every value before running; all three matched.
  **Still to come: C7, then the Fable fixes-leg, the `Dnnn` row, the deploy and the re-look.**
  Earlier, 2026-08-31T08:25Z. **C3 IS IN, at `58860440`, and it
  is the only piece of this fix set with evidence from a real GPU.** The gate's fixture now packs a
  header flag byte and its stream carries a 120-slot `FLAG_DIVERGED` run at slot 1,700, far enough
  from the injected gap that no pixel is near both. The arm reads the dim as a RATIO: mean distance
  from GROUND across the flagged run against an equally wide clean run just past it, because the
  fixture varies size by column and no two columns share a pixel value to compare directly. A
  correct shader reads **0.435**.
  🔑 **Two mutants, and the second is the one that justifies the arm existing at all.** Restoring
  the 08-30 defect (`FLAG_DIVERGED` back to `'scar'`) is killed twice over, at ratio 0.326 and by
  the PRE-EXISTING `nothing outside the gap is a scar` check, which had never had a flagged column
  to look at before this commit. Mutating the shader's `mix(GROUND, colour, 0.45)` to `1.0` leaves
  that pre-existing check GREEN and kills the new arm alone, at 0.966. So the new arm is
  load-bearing rather than a restatement of what was already gated, and the two mutants separate
  the two properties cleanly: one says a distrusted column is not a scar, the other says it is not
  drawn in full.
  ⚠️ **A single arm here would have been ambiguous, which is why it is a ratio and not a colour.**
  0.966 rather than 1.000 under the second mutant measures how far the two runs differ in the sizes
  they sweep, at 3.4%; that is exactly why a correct shader reads 0.435 and not 0.45
  (0.45 x 0.966 = 0.4347), and it is what sizes the +/- 0.12 tolerance. Recorded in the arm's own
  comment so nobody later "corrects" 0.435 to 0.45.
  **Still to come, in order: C4, C7.**
  Earlier, 2026-08-31T08:12Z. **C1b AND C1c ARE BOTH IN.**
  C1b at `357bf0a5` red and `837cc20a` green: `clear()` nulls `viewportBaseTick`, which is Opus N3.
  Its predicted survivor was pre-empted rather than discovered, by writing the discriminating arm
  before the mutants ran: `= 0` rather than `= null` is killed only by the second arm, which asserts
  a price window resolves against NOTHING after a clear.
  C1c at `e86bf650` red and `58a0c3b3` green, which is the council's convergent defect and the
  largest change in the set. An ingest is now positioned ONCE, up front, off the union of the bands
  it carries and the bands the ring already holds, so the trending page that cost three restages
  costs one. The ring walk is guarded on whether the arriving extremes still fit, because the live
  drain of two to four columns is itself a batch and would otherwise pay a 2,400-slot ring read at
  20 Hz. That guard is not a refinement: I wrote it only because the `leaves the texture alone for
  a page that already fits` arm went red at 2 against 1 on my own first version.
  🔑 **C1c ALSO DELETES A POSITIONER, and that is a design call of mine beyond what the
  adjudication planned.** The seventh mutant, routing single-column ingests through the batch path,
  SURVIVED all 276 heatmap arms. That is the measurement that says the two positioners agree on
  their whole overlap, so `positionForColumn` is deleted and `position` serves every ingest, rather
  than recording an equivalent mutant and keeping two paths that provably do the same thing.
  ⚠️ **The collapse UNPINNED a guard, which is the reason the whole set was re-run against the new
  body rather than trusted from the run before it.** With one positioner gone, the `carriesAnchor`
  filter survived: the two header-only arms ingest their NO_MID column in a SEPARATE call, where
  `anchorUnion`'s own skip excludes it anyway. The filter only bites when a header-only column
  arrives in the SAME batch and lands last, which is the live drain's shape, and it would then be
  the newest base and anchor the texture on a header field. New arm `a header-only column never
  anchors a batch it arrives in`, red at `rowAtBottom` 34,256 against 1,024.
  **Seven mutants, all killed after that.** M1 the restage reset removed, 4 arms; M2 the moved check
  forced true, 1 arm; M3 the anchor taken as `lo`, 3 arms; M4 the ring-union block dropped, 2 arms;
  M5 the backwards filter dropped, 1 arm; M6 the fits-guard dropped, 2 arms; M7 the anchor filter
  dropped, 1 arm, the new one. Gates: typecheck clean, 2,408 frontend tests in 188 files,
  no-legacy-client clean, eslint clean over `heatmap`, `store` and `app`. The two eslint errors in
  `features/chart/MarkerInfoCard*` are the peer's and are committed, not working-tree.
  **Still to come, in order: C3, C4, C7.**
  Earlier, 2026-08-31T06:07Z. **C1a IS IN, at three commits:**
  `0abb6c32` the `reDerive` red, `36a22730` the engine arm red (it moved too, and it is committed
  alone so the red is in git for it as well), `a626483d` the green. Four mutants applied, killed
  and reverted: dropping the floor from the lower bound fails arms 8 and 10, from the upper bound
  arms 6, 7, 10 and the engine arm; dropping the centring fails arms 4, 6, 9 and three engine
  arms; a floor of half the budget fails arms 6, 7, 8 and the engine arm. 268 heatmap tests green.
  ⚠️ **Two things about C1a differ from what the adjudication says it would do, and both are mine
  to record.** The clamp is on the OFFSET rather than on the base, because with a floor in place
  the old outer clamp is unreachable (an offset inside `[768, 2304]` is inside `[0, 3072]` by
  construction), so leaving it would have been accumulating a dead path against the design rules.
  And the engine arm `the base moves to the union when a column walks out of the texture` now
  reads `rowAtBottom -208` where it read 24: the fixture pane sits entirely below `unionLo`, so no
  book exists there at either base, and `HeatmapEngine.ts:101` paints a row outside the texture as
  unseeded. The arm gained a second pane at the oldest band's own base tick, reading row 304,
  which is the assertion that actually pins the union on the texture.
  Earlier, 2026-08-31T05:55Z. ⚠️ **That is EARLIER than the
  06:20Z stamped on the entry below it, and the log has not run backwards: 06:20 was the host's
  LOCAL time written with a `Z`, which is the failure the memory `host-clock-is-utc-plus-two`
  exists for.** The host is UTC+2. Every stamp from here is `[DateTime]::UtcNow`.
  **THE FIX SET IS IN IMPLEMENTATION at `xhigh`, which the operator set after I recommended it
  (D298: the recommendation stays mine).** Four commits so far, all gate-green:
  `ecf01096` packs the NO_MID `base_tick` as the sampler does, in the engine fixture and in
  `renderState`'s docstring, which is C5 and the N1 correction; `26fa1f56` corrects
  `textureLimitOk`'s docstring, which said the texture is 4,096 wide by 2,400 tall and that 2,400
  binds, and both halves inverted when the rows went to 4,096, which is C6; then C2 red at
  `7f0204dd` and green at `dbaef3f5`, which is Codex M3, a column with no mid drawing as an empty
  book rather than as a book with nothing in it. C2 also collapses `carriesAnchor` onto the same
  constant the empty treatment reads, because "no band to draw" and "no band to anchor on" are one
  fact; both its mutants were killed and reverted. **Still to come, in order: C1b, C1c, then
  C3, C4 and C7.**
  Before that, 2026-08-31T06:20Z LOCAL: **BOTH COUNCIL LEGS HAVE LANDED, both reports are committed
  unread, and both are now ADJUDICATED at `max`. The verdict is that the fix set needs rework
  before it ships.** Opus leg: REJECT, one blocker, three majors, six minors, report
  `docs/heatmap-fixcycle-council-opus.md` at **`d7f03a28`**. Codex leg: no blocker, three majors,
  two minors, report `docs/heatmap-fixcycle-council-codex.md` at **`436a22e6`**. The adjudication
  is written into each report's own tail, per the ruling that a gate report is the artifact.
  🔑 **The result that matters: FOUR findings across the two blind legs are ONE defect, and the two
  legs reached it by different methods.** The rebuild trigger reads only the arriving column's base
  against the current viewport, and never asks whether the union it exists to hold still fits, is
  still centred, or has left the newest column room to walk. Opus B1 derived it analytically (at
  the measured union W = 2568 the live edge keeps **764** ticks where fix 2(a) alone gave 1,536,
  and at W >= 4096 it keeps **zero**); Codex M2 measured it on the live engine path (a history
  batch rebuilds **five** times, not the "about two" my own plan asserted when it rejected a batch
  pre-pass, because each rebuild spends half the remaining headroom); Codex M1 found that a
  same-bucket overwrite can shrink the union back to a fitting size with nothing re-centring; and
  Opus N3 found that `clear()` leaves `viewportBaseTick` set, so a new page can fit a stale base
  and never centre. I re-derived every arithmetic claim in all four by hand before accepting it,
  because the Opus leg had no Bash at all and the Codex leg was blocked from running Vitest, so
  **between them the council observed nothing**.
  **One finding is REFUTED:** Opus M1's claim that `WALK`/`JUMP` were not re-derived.
  `bench-heatmap-rederive.mjs:3`, `:57-58`, `:60-63`, `:66` and `:69` all carry 3072 and 4096, and
  `JUMP = 3200` is correct for its purpose because the returned base is at most `newestBase`, so a
  +3200 jump always trips. **And one correction lands on my own defect-3 measurement:** a NO_MID
  column packs `base_tick` **0**, not -512 (`column.py:114-115` packs the literal before `:118`
  computes `mid_tick - 512` on the path that never runs for it), so `renderState.ts:73-74`, the
  `enginePriceWindow.test.ts` fixture, this file and the plan all state it wrongly. The general
  `mid - 512` formula is right; only the NO_MID case is not.
  The fix set C1 to C7 is planned in the Opus report's adjudication section, root first: C1 is one
  change closing all four convergent findings, and it is checked against every existing arm
  (arm 9's self-union stays 3464 and arm 4's 1536 is untouched; arms 6, 7 and 8 move, each in the
  direction of restoring headroom, and arms 7 and 8 are exactly the two that Opus M2 found were
  asserting the zero-headroom state without saying so). Under C1 the measured cascade falls from
  five rebuilds to two, which is why C1c takes the batch pre-pass my plan rejected.
  Before this, the fix cycle's implementation was COMPLETE and every gate it owed was green: fix 1
  at 4 of 4 mutants, fix 2 at 7 of 7, the full frontend suite, typecheck, eslint,
  no-legacy-client, and the headless GPU gate at 46 of 46. The hard stop was taken and the operator
  raised the session to `max`. The rest of
  this block is the state as it stood when the
  live look failed, and it stands: **THE LIVE LOOK WAS TAKEN AND IT FAILS, ON TWO
  MEASURED DEFECTS, NEITHER OF WHICH IS IN THE MOUNT.** The operator ran the dev route, turned HEAT
  on, and sent a screenshot of GC at 5M over 27 and 28 August. The pane carries wide dark red
  vertical bands across much of its width and a bounded blue slab of book that does not follow
  price. Both causes are measured against the production store rather than read off the picture.
  **Defect 1, the red bands, is `FLAG_DIVERGED` amplified by the rollup.** `sampler.py:48` puts
  SUSPECT and DIVERGED in `_MONOTONE_FLAGS`, so a tier ORs the flag across every source column it
  covers, and `renderState.ts:43` renders either as a full height scar (`SCAR = vec3(0.34, 0.06,
  0.12)`, which is the dark red). Over the window in the screenshot GCZ6 carries 1.8% diverged at
  tier 0, then 4.0, 9.1, 19.6 and **38.1% at tier 4**, on 127,595 columns down to 499. So more than
  a third of the coarse pane is scar by construction. The ratio is about 2.05x per tier against a
  4x period, which says the divergence arrives in bursts rather than independently, and SUSPECT is
  zero at every tier, so DIVERGED is the whole of it.
  **This is also the answer to the operator's "the zooming is weird": zooming out selects a coarser
  tier, which is strictly more red, and zooming in is strictly less. The zoom is not broken; it is
  exposing the amplification.**
  **Defect 2, the bounded slab, is the book texture being too short for the span.** `TEX_ROWS` is
  2048 and a column's band is `COLUMN_ROWS` 1024 (`reDerive.ts:18-21`), so the texture holds 2048
  ticks, which is 204.8 GC points. The 485 columns carrying a mid in that window run 4521.1 to
  4675.5, a mid travel of 1544 ticks, and the union of their own bands is **2568 ticks**. That
  overflows the texture by 520 ticks, so about 52 points of the visible history cannot be held at
  any one moment and draws as empty GROUND. `DRIFT_BUDGET` is 1024, so the ingest re-derives at
  least once across that travel and rebuilds the texture around whichever end it last re-centred
  on.
  🔑 **The consequence that changes what the operator decides next: part 2 removes the liquidity
  zone lines on the ruling that the heatmap shows the same thing better, and as measured it does
  not.** Removing them now deletes a working display in favour of one that is 38% scar at the
  default zoom and cannot cover the pane. **The recommendation is to hold 2a until both defects are
  fixed, and to fix them under item 5 rather than as separate work**, since the live look is the
  gate that exists to catch exactly this. Neither defect is in the mount: the hook drives the
  engine correctly, and the store is healthy at 499 columns for 499 buckets with 14 empty and every
  band 1024.
  ⚠️ **The operator's request for a browser test could not be run, for two independent reasons.**
  The passphrase was pasted in chat and entering a credential into any field is prohibited outright,
  so that half was declined and the value is written nowhere; it should be rotated. Separately the
  Claude in Chrome extension reports `Browser extension is not connected`, so no tab could be driven
  at all. Both are recorded here because the look is currently an operator action either way.
  Before that, **THE LIVE LOOK'S DEPLOY WAS MEASURED AND IS BOTH
  BLOCKED AND UNNECESSARY.** A deploy would ship 18 backend commits that are not mine, three of
  which put the live emission path into production while the session owning that work has both
  council legs still running, and the restart it performs is exactly what arms the config those
  commits have already placed on the live mount. The look needs none of it: the Vite dev server
  serves the same frontend straight from the tree with no build and no container touch, and
  `VITE_WS_URL` points it at the production socket. What is left is the passphrase, which I am
  prohibited from entering, so the look is an operator action of two lines. The measurement, the
  route, and the commands are in the NEXT block.
  Before that, **PART 1'S DECISION ROW LANDED AS D472**, which closes the
  part 1 record: eight corrections the work forced on the approved plan rather than the six this
  block used to promise, the right-edge and tier-ladder consequences, three rejected alternatives,
  and the DECLINE of the fixes-review leg's recommendation to escalate this close to `opus-reviewer`.
  **The live look is now the only thing part 1 owes**, and its first step is already ANSWERED: the
  history store is on and current in production at 801, 801, and 800 columns per ten minutes for
  GCZ6, ESU6, and NQU6, which supersedes D335's 2026-08-21 reading of `false` and means step 1 is
  not blocked on the operator action that row implied. Before it, **SET F SHIPPED** at 15 of 15 mutants over three red/green
  pairs, which closes every accepted finding of the fixes review. Three refetch loops are shut: a
  coverage that could not satisfy its own request, a live drain that outran the window being drawn
  and blanked the pane a ring's width out, and a window wider than the ring, which no point fix
  reaches and which the backstop now refuses once and reports. The draw cap moves 64 to 512 on the
  daily timeframe rather than on intraday feed holes, and a refused WebGL2 context is released.
  One mutant survived its first application and bought an arm. **The two items for the operator are
  still open and are surfaced with this update**: the leg's recommendation to escalate the close to
  `opus-reviewer`, which contradicts the one-leg ruling, and the sequencing consequence that the
  live look could not be taken before F-a and F-b, which it now can. Before it, the
  **fixes-review leg returned and was ADJUDICATED**, and the
  **SET F fix plan** was written at the bottom of this file. Four of five findings accepted; F2's
  severity refuted on a production gap count the leg could not run, its calibration error accepted
  and fixed anyway. A third 4 Hz loop path, the `MAX_PAGES` paging one, was found in adjudication and
  is what makes the fix a structural backstop rather than two point fixes. Before it,
  **SET E shipped, which CLOSES the part 1 fix plan** at 5 of 5
  mutants, no survivors. E1 gives `Coverage` the pixel budget it was missing, so a pane widened from
  a sidebar to the full plot stops keeping the coarse grid it was served at the narrow width; the
  clause is one-sided at 1.5, because a narrower plot is already served finer than it can draw, and
  the budget now resolves in `scheduleFetch` so the number the policy reads is the number the fetch
  sends. E3 pins the WebGL teardown in the headless gate, which is the only instrument that can see
  it: 32 mount cycles either side of the same row, ahead of the clear phase because an emptied ring
  draws nothing either way. **E2 is deferred by decision rather than implemented**, as DE-43, since
  per-run fetching replaces `fetchHeatmapHistory`'s one-call shape; ⚠️ **DE-42 had to be OPENED in
  the same edit, because D462 cites it by number and the register held no such row.** Two of the
  plan's three E1 mutants were replaced: the two-sided compare it named is equivalent by
  construction, since `Math.abs` against a 1.5 ratio can never fire on a shrink.
  Before it, **SET D shipped** at 10 of 10 mutants
  across two red/green pairs, no survivors. Set D closes the bounds pair and the units pair: the
  draw loop is capped at 64 regions and drops zero-device-width ones, the reply's tick size is
  compared BEFORE the clear and the ingest rather than after, a `clear()` now empties the pane
  instead of leaving the previous window on screen, and a device whose `MAX_TEXTURE_SIZE` cannot
  hold the book texture is refused once at construction. Two of the four have no jsdom instrument,
  so D1's logic was extracted into a pure module and D3 became phase 6 of the headless gate. Three
  of the plan's own mutants were unreachable or equivalent and were replaced, and its D1 red-arm
  prescription was wrong. ⚠️ **The headless gate flaked a second time with `CONTEXT_LOST_WEBGL`
  (`gl.getError()` 37442), failing 15 assertions on an unchanged tree; the discriminator is a
  re-run, and it passes the clear arm VACUOUSLY, so a red proved on such a run is worthless.**
  Before it, Set C closed the liveness pair at 5 of 5 mutants,
  three of them surviving their first application: a frame draining
  the live mailbox during a request now holds what it took in a fetch tail that the reply joins
  back, and the frame-gap detector drops from two periods to one. The three survivors share one
  cause worth carrying, that every liveness arm read the argument `ingest` was called with and none
  read what the engine kept. Before it, Set B closed the grid blocker: the server emits a bucket
  CLOSE that `absIdxOf` floored, so every history column drew one bucket right of the candles. Set A
  closed the first blocker, a debounce rearmed every frame, so history was never fetched at all; it
  also deleted the ring-headroom clause rather than bounding it, corrected the plan's own A3
  prescription, and its mutation pass measured a sixth defect, an empty history reply leaving the
  request unsatisfied and retried four times a second, fixed red first in the same window.
  Before that, the Codex leg returned 15 findings, all 15 adjudicated at
  `max` in the report itself (`8c898d92`), and the accepted set was turned into the **PART 1 FIX
  PLAN** at the end of this file. Before that, step 1.7 put the mount behind a chart setting, with 5 of 5
  mutants killed. That follows 1.6's fetch loop at 16 of 16, 1.5.3's mount at 7 of 7, 1.5.2's
  per-run drawing at 8 of 8, 1.5.1's plot frame at 7 of 7 and 1.4b's bar runs and refetch rule at
  12 of 12. **EVERY IMPLEMENTATION STEP OF PART 1 IS NOW DONE**, and what remains is the part 1
  close, which opens with a hard stop: the session is at `high`, both implementation stop points are
  spent, and the review-leg ruling says to stop and ask for `max` BEFORE the Codex leg is composed.
  1.7 also carried a finding it states rather than fixes, on the boot connection subscribing a frame
  late, and three wrong paths in the plan's own file list, one of which moved the toggle from the
  control bar to the toolbar. A
  SIXTH correction for part 1's row landed at 1.5.3 and is now shipped: the fetch `instrument` is
  `facts.contract`, and the wrong value fails as an empty reply rather than as an
  error. The Fable refinement of the plan is done and the operator added a third effort ruling: both
  ends of every review leg stop for a raise to `max`, and the fixes each leg motivates get their own
  dispatched Fable leg at `xhigh`. All three rulings are in DECIDED below and indexed in
  `tasks/operator-rulings.md`.
- **DONE:**
  - **FIX 2 IS DONE** at `12fba0d9` (red alone), `3620e26e` (a second red, alone) and `08aae177`
    (green), **7 of 7 mutants killed, no survivors.** `TEX_ROWS` is 4096, `viewportBaseFor` takes the union of the
    bands the ring still draws and clamps so the newest column's band stays whole, and
    `carriesAnchor` keeps a `FLAG_NO_MID` column out of both the union and the re-derive while
    still writing it to the ring. 266 of 266 heatmap tests, typecheck rc=0, eslint rc=0,
    no-legacy-client rc=0.
    - The second red is the one worth noticing, because the first commit missed it: growing
      `TEX_ROWS` moves which dimension `textureLimitOk` binds on, from the ring's 2,400 to the
      texture's 4,096, so a device reporting between the two stops being served. That is a
      behaviour change and not a re-derived expectation, so it got its own arms, proved red by
      putting `TEX_ROWS` back to 2048 for one run, and committed alone.
    - Five prose statements elsewhere said 2048 as a shipped fact and were falsified by this
      change, so they moved with it: `bkh2.ts:15`, `priceWindow.ts:5`, `mapColumn.test.ts:9` and
      `:17`, and the bench's strip comment. The two 2048s left in `uploadRange.test.ts` and
      `bkh2.test.ts:358` are MEASUREMENTS taken at that height and are not rewritten.
    - **The mutation pass, applied one at a time against `08aae177`, each reverted, each killed.**

      | mutant | the edit | killing arm | observed |
      |---|---|---|---|
      | F2-M1 | `const centred = unionLo;` (centring dropped) | `reDerive.test.ts:87` arm 6, and 6 more | 7 arms failed; arm 6 returned 34000 for 33464 |
      | F2-M2 | `return centred;` (both clamps dropped) | `reDerive.test.ts:94` arm 7 and `:101` arm 8 | 11902 for 10000 in the falling-market arm |
      | F2-M3 | the walk keeps anchorless slots (`if (slot === null)`) | `enginePriceWindow.test.ts:83` | `expected 2560 to be 1024` |
      | F2-M4 | the `carriesAnchor` guard on the rebuild dropped | `enginePriceWindow.test.ts:83` | `expected NaN to be 1024` |
      | F2-M5 | the walk misses the arriving column (`lastAbsIdx - 1`) | `enginePriceWindow.test.ts:50`, `:62`, `:83` | 3 arms, all NaN |
      | F2-M6 | `hi: maxBase` (the `+ COLUMN_ROWS` dropped) | `enginePriceWindow.test.ts:50`, `:62`, `:83` | `expected 1536 to be 1024` |
      | F2-M7 | `TEX_ROWS` back to 2048 | `reDerive.test.ts:43`, `regions.test.ts:161` and `:168` | 11 failures across 3 files |

      Swapping min for max in the walk is recorded as equivalent by construction and was not
      chased: the centring is midpoint-symmetric and the clamp reads only `newestBase`.
    - ⚠️ **Three of the plan's predicted mutant values were wrong, and all three were wrong in the
      safe direction, meaning the arm failed harder than predicted rather than passing.** F2-M3 and
      F2-M4 came back exactly as written. **F2-M5** was predicted to give 560 on the two-column
      arm; it gave NaN on three arms, because a stronger failure fires first, an empty union on the
      very first single-column ingest. **F2-M6** was predicted to give 536 and gave 1536. The
      prediction arithmetic in the plan is therefore not a reliable model of the engine path, only
      of `viewportBaseFor` in isolation; the observed column above is the record.
    - ✅ **The headless GPU gate is GREEN on the 4096 texture, 46 of 46 assertions, exit 0**, which
      is fix 2's only pixel evidence and the last gate the cycle owed. **Every colour assertion in
      it stood unchanged**, which is exactly what moving `ROW_AT_BOTTOM` to 1536 was supposed to
      buy: the pane still starts at `BASE_TICK * TICK`, so the FRACS ladder, the scar arm, the
      two-region arms and the cleared-engine arm all read the same pixels they read at 2048.
      Shot in `frontend/.artifacts/p3-heatmap-dev.png`.
    - ⚠️ **The FIRST run of that gate came back with 17 failed assertions, and it was NOT a red.**
      `gl.getError()` returned **37442**, which is `CONTEXT_LOST_WEBGL`, and every pixel arm read
      `0,0,0` because there was no context to read from. The re-run passed untouched. Two things
      make this worth writing down rather than shrugging off, and both will recur at the re-look:
      the failure presents as a broad, plausible red across arms that have nothing to do with each
      other, and **the two "nothing is drawn" arms PASSED on that run, vacuously** (`nothing is
      drawn between the regions`, `a cleared engine leaves no pixel drawn`), so a lost-context run
      can never be used as evidence in either direction. Re-run before reading anything into it.
    - 🔑 **One coupling to put in front of the council rather than fix alone.** `anchorUnion()`
      carries no empty guard, because the ring write at `HeatmapEngine.ts:310` precedes the rebuild
      check at `:317`, so a rebuild can only be reached with at least the arriving anchored column
      in the ring. That is sound today and adding a guard would weaken F2-M4's kill, which works
      precisely through the poisoned non-finite base. The cost is that if the write ever moves
      after the check, the failure is a **silent NaN viewport** rather than a throw. F2-M4 and
      F2-M5 both demonstrate that shape.
  - **FIX 1 IS DONE** at `7f35d18f` (red alone) and `9b789b3d` (green), **4 of 4 mutants killed, no
    survivors.** SUSPECT and DIVERGED now reach the `unconfirmed` treatment, so a distrusted column
    uploads its book and the shader dims it; `scar` is left meaning a hole and nothing else. The
    branch folded from three tests to two, since UNCONFIRMED and the two distrust bits now share an
    arm. Mutants and the arm that killed each: **F1-M1** DIVERGED dropped from the mask, killed by
    renderState arm 5 at `:85` returning `normal`; **F1-M2** the UNSEEDED check moved below the
    mask, killed by arm 6's precedence control at `:97` returning `unconfirmed` for
    `UNSEEDED|DIVERGED`; **F1-M3** a hole treated as `empty`, killed by three arms at once,
    renderState `:69` and uploadRange `:158` and `:195`; **F1-M4** `uploadRange` clearing anything
    that is not `normal`, killed by uploadRange arm 5 at `:251`, whose distrusted column came back
    as zeros. Gates: 255 of 255 frontend heatmap tests, `npm run typecheck` rc=0, eslint rc=0.
  - **The fix cycle's housekeeping**, which is deliberately the first commit of the Opus session
    rather than of the Fable one that planned it, per the 2026-08-30 ruling. It writes the
    `tasks/operator-rulings.md` row for both 2026-08-30 rulings, pins `BASE2` in NEXT, and copies
    the approved plan into this file as "The fix cycle, 2026-08-30" so it stops being an artifact
    that exists only on one machine. No decision row: the `Dnnn` is allocated at the cycle's close.
  - Marker anchoring measured across all three products (items 1 and 3 below). No commit; this file is the artifact.
  - Resting-order column measured across all three products (item 2). No commit.
  - Volume-profile column root-caused to a client-side defect (item 4). No commit.
  - `f1f05fbc` themed the pointer-mode cursor, unrelated to the above, pushed.
  - `11b634c9` recorded this diagnosis. Pushed.
  - `de087b81` committed the VP1 failing test on its own, red at 0 bins against 3.
  - `bec1da5e` fixed item 4: VP2 to VP5 plus the two consumers the typechecker found. Pushed.
  - `95035a48` committed item 3's failing tests on their own, four red against two passing controls.
  - `cdb0e10a` and `72c1e6ce` shipped item 3's whitelist. Typecheck rc=0, 1,717 frontend tests pass,
    no-legacy-client clean. Six mutants applied, six killed, one only after a test was added for it.
    Pushed.
  - `9344fa51` committed item 2's failing test on its own; `8d5330e3` moved ES `block_min_size` to
    300 across the template and the locked-parameter guard together. Pushed, and **live**: the
    production verification below reads 300 from inside the container.
  - `706dea7c` recorded D456, item 1's decision row, before any of item 1's code was written.
  - `975c346a` committed item 1's five failing arms on their own, against three passing controls.
  - Item 1's green. ⚠️ **It is in `1b1d2051`, which is NOT my commit**: its subject reads
    "test(chart): pin the marker info toggle" and it belongs to `booksmart-terminal-82`, which swept
    my nine staged files into it while my gates ran. Content is complete and correct, and history
    was deliberately not rewritten. **The red state survives**: `975c346a` touches neither
    production file, so five arms were genuinely red in it. The one exception is the M7 killer,
    `test_absorption_normalizer_carries_the_episode_close`, which was written mid-mutation-pass and
    so has no red commit of its own. See D456 and `tasks/lessons.md`.
  - Item 1 gates against the committed tree: pytest 7,077 passed and 27 skipped, ruff `--no-cache`
    clean, `comment_budget.py` exit 0, `vale_changed.py` no changed Markdown, `npm run typecheck`
    clean, `npx vitest run` 162 files passed. Mutation 7 applied, 6 killed first pass, M7 survived
    on a real coverage gap and is now killed by a value arm on the absorption normalizer.
  - `ffd3437b` recorded item 5's scope, the four operator corrections, and the D298 attribution.
  - **Item 5, the blank resting column.** `8d9426c5` committed five failing arms on their own.
    Green flips `OVERLAY_DEFAULTS.cob` to `true`, bumps `OVERLAY_DEFAULTS_REV` 2 to 3 so the flip
    reaches settings already persisted, and adds `LQM_REBASE_REV` so that bump cannot switch off
    the stack/pull markers the operator ruled IN. `defaultOverlayFlags()` moves with it and a new
    arm pins the mirror. Five mutants applied, five killed. Recorded as **D459**.
  - ⚠️ **That fix was UNREACHABLE and did not fix the reported column.** `withOverlayDefaults` holds
    the whole re-base, and it is reached from localStorage only through `migrateOverlaySettings`,
    which zustand runs only when the stored version differs from the configured `version`. D459
    left `version: 2`, so for any browser already holding a blob the migration never fired and its
    stored `cob: false` survived. Found by reading the persistence path, not by a failing test:
    every D459 arm called `withOverlayDefaults` directly and none crossed the store. `cfc981fd`
    committed the red arm alone, failing on a seeded rehydrate returning `false`. `11db83d0`
    derives `OVERLAY_STORE_VERSION` from `OVERLAY_DEFAULTS_REV` so the two counters cannot drift
    again, and corrects three comments that reasoned from the migration not firing. Four mutants
    applied, four killed, and **two arms were rewritten mid-pass for passing on the wrong path**:
    one seeded a relative version and moved with its mutant, and the positive control seeded the
    current version, which skips the migration and so asserted nothing. Recorded as **D461**;
    D460 was taken by a peer mid-mutation.
  - **Item 5, the six per-category label toggles.** `9d692f83` committed 15 arms on their own, 13
    red against 2 controls. `3adccf13` opened **DE-42** for the zone-line half. `ef0cc53a` shipped
    the toggles across nine files: four fields on `KeyLevelsGear`, two on `GexGear`, `chip?: boolean`
    on `LevelLine` where absent means push, a `liq` marker on `Draft` by post-assignment, the three
    gutter producers in `levelsOverlay.ts`, and six checkboxes in `OverlayPopover.tsx` under a
    LABEL COLUMN heading. `labelLiquidity` defaults off; the other five default on. Twelve mutants
    applied, twelve killed, all at `anchor_hits=1`. ⚠️ **The mutation harness was itself defective on
    its first pass and had to be re-run**: an `ErrorActionPreference` of `Stop` turned a node stderr
    warning into a terminating error between the mutant write and its revert, so the second run
    started with M1 already applied and M2 ran contaminated; and one `git checkout --` lost a race
    for `.git/index.lock` with a peer session, leaving M9 applied through M10 to M12. All four were
    re-run against a tree verified clean per mutant, with the revert moved into a `finally`.
    Recorded as **D462**.
  - Gates after the toggles: `npm run typecheck` clean, `npx vitest run` **1,880 passed** across 164
    of 165 files, `check:no-legacy-client` clean, `vale_changed.py` 0 on changed lines.
    ⚠️ **The one failing file is `cardPlacement.test.ts`, 3 arms, and it is the PEER session's
    committed red state** (`3fdce1c7`, "pin the card against covering its mark") under the same
    red-before-green rule this file follows. Not mine, not touched, and not a STOP condition:
    it is a deliberate red, not a pre-existing failure I inherited.
  - **Item 5, part 2b: a merged COB block reaches the resting column.** `0efe4a41` committed the red
    arm on its own, failing on the column holding only the far control block. `eef53702` deleted
    `mergedCobPrices` end to end across six files, so the merge scan's only product is now the
    level's ` +RESTING` suffix. ⚠️ **The warning this NEXT line used to carry is DISCHARGED and the
    answer is negative:** removing the suppression cannot add a KIND of overlap to the column, since
    `drawRestingBand` reads `levels.cob` alone, `composeCob`'s `seen` already collapses a tick, and
    `restingBand.ts:28-35` records the ~7 px number-over-bar case as a known accepted consequence of
    the per-bar anchor. Eight mutants applied, eight killed, but **M5 survived its first pass**: the
    nearest-wins comparison in the merge scan was pinned by nothing, because every fixture had one
    level inside the epsilon. `374de4ab` adds the arm that kills it. Recorded as **D463**.
  - ⚠️ **D462 IS DOUBLE-ALLOCATED, and the collision is now recorded in both rows.** Mine is the
    label toggles; a peer session's is the replay-harness emission filter, and theirs reached
    `docs/work-inventory.md` inside MY commit `3adccf13`, because a path-scoped commit carries a
    peer's uncommitted edit to the same path. Neither is renumbered, per the standing rule. Cite
    those two by subject, never by number.
  - **Item 5, part 1, step 1.1, CPU half.** `9aca8635` committed the red, and it is a STAGED red:
    the module ships in that commit carrying today's behaviour, so five arms fail on the arithmetic
    rather than one failing on a missing import. The alignment arm reads `firstOffset` 13 against 0
    and `windowColumns` 21 against 8, which is today's stretching stated by the instrument, with the
    ring-wrap arm passing as the control. `7a31e3df` greened it by intersecting two closed ascending
    ranges. ⚠️ **The approved plan's step 1.1 names uniforms `uFromMs` and `uToMs`, and NEITHER CAN
    EXIST.** An epoch millisecond is about 1.8e12 and a GLSL `highp float` is exact only to 2^24,
    about 1.7e7; that is the same precision wall `HeatmapEngine`'s own shader comment cites for
    passing a slot rather than an absolute index. So the time arithmetic stays on the CPU and four
    small integers cross into the shader instead. That is a coding call and it is mine, but it
    changes an approved plan, so it is recorded here and goes in part 1's `Dnnn` row at close.
    🧪 **Eight mutants, all killed, and three of the eight were NOT killed on the first pass.** M3 to
    M6 died immediately. **M1** (no floor on a negative span) and **M2** (`floor` instead of `ceil`)
    both survived, because every fixture span was a whole number of columns and no arm asserted
    `windowColumns` except through `count`; M2 is the reachable one, since a real viewport's edges
    are wherever the user left them and rounding down drops the newest partial column. `5f84f140`
    adds both arms and kills both. **M7** (the double modulo in `slotOf`) survived as a genuine
    EQUIVALENT: every input to it is epoch-derived, so a negative index is unreachable and the guard
    was defending an impossible case. `d8b7cd02` deletes it rather than counting it as a pass, and
    **M8** on the plain `%` that replaced it is killed by three arms.
  - **Item 5, part 1, step 1.1, GPU half.** `2eca4046` committed the red, staged the same way: the
    engine ships an inert `setWindow` and a `view` reading today's flush-left behaviour, so the
    alignment arm fails on `firstOffset` 0 against 90 rather than on a missing method. `7bfa154b`
    wires `viewForRing` in, drops `uNewestSlot` and `uVisibleColumns` for `uWindowColumns`,
    `uFirstOffset`, `uFirstSlot` and `uCount`, and feeds them from `draw()`.
    🔑 **`engine.view` is the seam that makes any of this testable at all.** jsdom returns `null`
    from `getContext('webgl2')` so no arm can read a pixel; publishing the four integers `draw()` is
    about to upload puts the whole decision in reach of vitest and leaves only the GLSL to the
    headless gate. Three of the four arms exist to pin the DEFAULT rather than the window, because
    `/dev/heatmap` sets none and a regression there is invisible until the gate runs.
    ⚠️ **The shader's `clamp` on the column index is gone and its removal is deliberate.** It was
    defending against `x` reaching the width, which `gl_FragCoord.x` cannot do: it samples pixel
    centres, so it tops out half a pixel short. The new bounds check is the `k` range test, which is
    load-bearing rather than defensive, since a window wider than the ring genuinely resolves
    outside `[0, uCount)` for most of the pane.
    🧪 **Seven mutants, all seven killed on the first pass, each at `anchor_hits=1`.** W1 and W4 kill
    on the empty-ring and flush-left controls, W2 on the default extent, W3, W5, and W6 on the
    window actually reaching the view, W7 on the engine reporting the wrong end of the ring.
  - **Item 5, part 1, step 1.1, the GPU verification.** `d7bb9238` adds a second phase to
    `frontend/scripts/headless-heatmap.mjs`, which is the only instrument on this repo that compiles
    the fragment shader and reads a pixel back. It sets a window twice the ring's held span, derived
    from what the engine reports rather than from the fixture, then asserts the half the window puts
    before the data is unseeded, that the other half still draws a book, and that the injected scar
    moved with it. The middle one is the control: a shader drawing `UNSEEDED` everywhere would
    satisfy the first perfectly. The probe gains `setWindow` and `view`, both DEV-only, because the
    gate has no other way in. ⚠️ **`UNSEEDED` is BOTH "outside the window" and "column marked
    empty"**, which the shader draws the same on purpose, so a gate reading that colour has to know
    from its own fixture which of the two it is looking at.
    🧪 **Six shader mutants, and S4 SURVIVED the first pass on a gap that is reachable live.**
    Deleting the right bound, `k >= uCount`, changed nothing, because both phases ended their window
    exactly at the newest column so `k` never reached `uCount`. The mount hits that side constantly,
    since a chart's right edge is wherever the user left it and the newest column is always a moment
    behind live; unbounded there the shader reads slots past the newest, which **in a wrapped ring
    are the OLDEST ones**, so two-minute-old book would paint into the future gutter as if it were
    now. `ea1fcc6b` adds a third window that opens on the data and runs a full span past it. The
    **whole set** was then re-run rather than S4 alone, per the standing rule that a new guard can
    unpin an older one: 6 of 6 killed, each at `anchor_hits=1` against a tree verified clean.
    ✅ **Gate output at `ea1fcc6b`: 21 assertions, all ok, zero console errors.** Both screenshots in
    `frontend/.artifacts/`.
  - **Item 5, part 1, step 1.2, the price window.** `fa1ff0b0` committed the CPU red and `923dcd70`
    the GPU red, both staged the way step 1.1's were: `priceWindow.ts` and the engine's `priceView`
    ship carrying today's whole-texture mapping, so three arms and then two arms fail on the rows
    rather than one failing on a missing import. `5c534a69` greened both.
    ⚠️ **The shader gains `uRowAtBottom` and `uRowSpan`, and NOT the plan's `uLoPrice` and
    `uHiPrice`. This is the SECOND correction step 1.1's work has forced on the approved plan** and
    it goes in part 1's `Dnnn` row beside the `uFromMs` one. The plan says to resolve a row off the
    column's own `base_tick`, and that is the wrong base: `base_tick = mid_tick - 512` is recomputed
    every column, so it walks with price and each column would give a different y for the same
    price, which is the exact defect the mount exists to remove. A texture row is a tick index
    relative to the VIEWPORT base, the one thing every column in the texture shares. The
    subtraction `loPrice / tickSize - viewportBaseTick` then happens on the CPU, because both terms
    are absolute tick indices in the tens of thousands while their difference is in the hundreds,
    which is the same precision wall that made x pass a slot rather than an absolute index.
    🔑 **The seam is on the ENGINE and has to be**, because `viewportBaseTick` is private and
    `needsReDerive` re-centres it whenever a column walks out of the texture. One arm walks price
    2,000 ticks to force that and asserts the same pane maps somewhere new afterwards; a mount
    holding its own base would be stale there.
    🪤 **A trap worth naming, because the error message points at the wrong thing: `FRAGMENT_SRC` is
    a JS TEMPLATE LITERAL.** It interpolates `${TREATMENT_CODE.scar}u`, so a backtick inside a GLSL
    comment terminates the string, and esbuild then reports `Expected ";" but found "uRowAtBottom"`
    against the comment line, naming the identifier rather than the quote. It broke five test files
    and the gate at once. Write shader comments without backticks.
    🧪 **Eight CPU mutants, all killed at `anchor_hits=1`**: both early exits, the sign on the
    base, the direction of the tick division, the wrong pane edge, a halved default, the engine
    ignoring the base, and an inert setter.
  - **Item 5, part 1, step 1.2, the GPU verification.** `33f27306` adds the gate's fourth phase. One
    row of the drawing buffer cannot see a row mapping, so it samples a LADDER of fourteen rows up
    the pane and classifies each by the shader's own arithmetic mirrored in the script, with eight
    rows of clearance either side of the band so no assertion turns on a pixel the GPU is entitled
    to round the other way. The pair that pins the mapping as having MOVED is the canvas middle: it
    draws the book by default, which is where every earlier phase sampled, and stops once the pane
    sets the rows. Two further arms put a pane off each end of the texture, which nothing else
    reaches. `heatFixture.mjs` gains `VIEWPORT_BASE_TICK`, `BAND_FIRST_ROW` and `BAND_LAST_ROW`,
    mirrored the way `ROW_COUNT` already is, so a `.mjs` gate can predict a row without importing
    TypeScript.
    🧪 **Six new shader mutants, all killed on the first pass, and step 1.1's six RE-RUN and killed
    again**, per the standing rule that a new guard can unpin an older one. 12 of 12, each at
    `anchor_hits=1` against a tree verified clean per mutant.
    ✅ **Gate output at `33f27306`: 30 assertions, all ok, zero console errors.** `npm run typecheck`
    rc=0, `eslint` rc=0, `npx vitest run src/features/heatmap` 18 files and 125 tests pass.
  - **Item 5, part 1, step 1.3, the column budget.** `a9fc0eb5` committed the red, staged the way
    1.1 and 1.2 were: `columnBudget.ts` ships answering with the server's own `DEFAULT_MAX_COLUMNS`
    of 2,600 for a request that carries no budget, so six arms fail on the arithmetic against two
    controls. `d1102a72` greened it at one column per DEVICE pixel, clamped to the server's own
    floor and ceiling, with `null` for a plot that has no width to spend yet.
    ⚠️ **This is the THIRD correction the work has forced on the approved plan and the largest of
    them: the plan asks for a client-side TIER rule, and the client must not have one.**
    `select_tier` (`repository.py:65`) records in its own docstring that the client never runs it,
    because only the server knows `TIER_SECONDS`; and `fetchHeatmapHistory.ts`'s cursor exists for
    the sole purpose of pinning the server's single choice across pages. A second copy of the rule
    on the client is a policy that can disagree with the server with nothing in the reply saying so.
    What the client does own is the pixel budget that rule gets applied to, so the module computes
    that and stops.
    🔑 **The `null` before layout is what earns a module rather than an inline expression.**
    `getBoundingClientRect` reads zero until the first layout, and a zero budget clamps UP to the
    200-column floor, which over any real span selects the coarsest tier: 256-second buckets
    answering a two-minute viewport. Device pixels rather than CSS pixels is the same failure in
    the other direction, since a CSS-pixel budget asks for half the columns on every retina display
    and is served a tier coarser than it needs.
    🧪 **Eight mutants, and TWO survived the first pass**, both of them finite checks in the guard.
    The reachable one is the width: the plot width is the wrap less `--chart-chrome`, read through
    `parseFloat`, which answers `NaN` for a property that is missing or malformed, and an unrefused
    `NaN` reaches the query string as `max_columns=NaN`. `d1f8813a` adds an arm for each, and the
    **whole set** was re-run rather than those two alone: 8 of 8 killed, each at `anchor_hits=1`
    against a tree verified clean per mutant.
    ✅ **Gates at `d1f8813a`:** `npx vitest run src/features/heatmap` 19 files and 135 tests pass,
    `npm run typecheck` rc=0, `eslint` rc=0.
  - **Item 5, part 1, step 1.4, the measurement that re-shaped it.** The plan calls 1.4 a call
    rather than a rewrite, because step 3.0 deliberately made `ingest` take
    `readonly HeatmapHistoryColumn[]`. Measured on the engine before writing anything, and it is
    not: `absIdxOf` divides by the MODULE CONSTANT `COLUMN_PERIOD_MS` of 50 ms, so a history page
    at any coarser tier is placed on the live grid. Ten columns per tier, ingested, then counted
    through `ColumnRing.read`.
    🪤 **The first count was wrong and read 10 of 10 at every tier**, because it used `tsAt` and
    compared the answer against `null`. `tsAt` does read the ring, and it does see a hole, but it
    answers `NaN`, which `!== null` is true of. A probe can agree with a defect this way and look
    like a clean measurement.

    | tier seconds | grid slots the page spans | columns still reachable |
    |---|---|---|
    | 1 | 181 | 10 |
    | 4 | 721 | 10 |
    | 64 | 2,400 | **2** |
    | 256 | 2,400 | **1** |

    ⚠️ **Two separate failures, and the first theory was wrong about both.** I expected
    `ring.write`'s `delta >= capacity` guard to wipe the ring on every coarse column. It does not,
    because at 4 s the delta is 80. What happens instead is HOLES: ten columns occupy ten of 721
    slots and the other 711 are never written, so the page draws as stripes with `UNSEEDED` between
    them. The second failure bites at 64 s and above and arrives through `oldestDrawable`, which
    clamps at `lastAbsIdx - 2399`, so everything older than 2,400 grid slots is unreachable whatever
    was ingested. At 50 ms a slot, 2,400 of them is 120 seconds.
    🔑 **Hence the FOURTH correction, and it is a design one rather than a detail: the grid period
    has to be a property of the ENGINE, set from the reply's `tier_seconds`, and not a module
    constant.** `absIdxOf`, `ColumnRing.write` and `resolveTimeWindow`'s `windowColumns` all key off
    the same constant, so they move together. Changing the period invalidates every generation the
    ring holds, so it clears, which is the case `write` already handles for a jump past a full
    cycle. The envelope already carries `tier_seconds`, which is the input this needs and is the
    same reason the client still must not select a tier for itself.
  - **Item 5, part 1, a defect that measurement found in step 1.3's own green.** `MAX_COLUMNS`
    mirrored the server's 4,096 alone, which is the LOOSER of the two ceilings that apply. The ring
    holds 2,400 slots and the book texture is that wide, so a plot 1,280 CSS pixels wide at a ratio
    of 2 asks for 2,560, and the oldest 160 columns wrap, overwrite, and leave the left edge of the
    pane blank. That is an ordinary retina laptop rather than an edge case. `ce750af9` committed two
    failing arms alone, red at 2,560 against 4,096 and at 4,096 against 2,400; `3a40bd64` derives
    `MAX_COLUMNS` from `RING_CAPACITY` so the two cannot drift.
    ⚠️ **The positive control was the casualty, exactly as `tasks/lessons.md` warns it can be.** It
    asserted the server's 2,600 default came back unchanged, which was true of the staged red and is
    a width past the ring, so by the time the ceiling was right the control was asserting something
    false. Replaced by one clear of both clamps rather than deleted.
    🧪 **Ten mutants, all killed at `anchor_hits=1`:** the whole step 1.3 set re-run, per the
    standing rule that a new guard can unpin an older one, with two added for the new ceiling.
    ✅ **Gates at `3a40bd64`:** `npx vitest run src/features/heatmap` 19 files and 137 tests pass,
    `npm run typecheck` rc=0, `eslint` rc=0.
  - **Item 5, part 1, step 1.4a, the engine's grid period.** `71e8a840` committed the staged red:
    the engine ships `setColumnPeriod` inert and `columnPeriodMs` reading the constant, so five arms
    fail on the counts in the table above rather than on a missing method, against three controls.
    `18077f10` greened it. `absIdxOf`, `ColumnRing` and `resolveTimeWindow` all take a period
    defaulting to the live 50 ms, so every caller that predates the mount is untouched, and the
    engine carries one that `setColumnPeriod` re-bases.
    🔑 **What makes the clear on re-base load-bearing is the RETURN trip, not the outbound one.**
    Coming back to 50 ms, a slot the coarse page never wrote still holds a generation that matches
    the index being asked for, while a coarse column sharing another slot has overwritten its
    payload. That is rev 1's stale-render defect re-opened by the period change, and the ring cannot
    see it, because the generation is exactly what it checks.
    🧪 **Fourteen mutants, nine killed on the first pass and FIVE survived**, which is the worst
    first-pass ratio of the four steps so far. Three were real gaps: a window sized on the tier grid
    but placed on the live one, which resolves to a count of zero and draws nothing; the period
    getter, pinned only at its default, which 1.4b compares against the reply's tier; and the return
    trip above. `46f9c762` adds an arm for each. One was a DEAD GUARD rather than a missing arm, the
    ring duplicating the engine's early return and so unreachable through its only caller; `a5f6cf57`
    removes it rather than counting it a pass. One is a genuine EQUIVALENT, clearing `lastAbsIdx` on
    re-base, which the generation refill on the line above subsumes in every case reachable through
    `write`; the line stays, because leaving the field describing a grid the ring no longer uses is
    the latent nonsense the clear exists to prevent. **Whole set re-run: 12 of 13 killed**, each at
    `anchor_hits=1` against a tree verified clean per mutant.
    ✅ **Gates at `a5f6cf57`:** `npx vitest run src/features/heatmap` 20 files and 148 tests pass,
    `npm run typecheck` rc=0, `eslint` rc=0.
    ⚠️ **`d33190af`, `71e8a840` and `18077f10` reached `origin/main` inside a PEER session's push**,
    not mine, which is the ordinary consequence of three sessions sharing one tree with no branches.
    Read the range before pushing rather than assuming your own commits are the unpushed ones.
  - **Item 5, part 1, step 1.4b: the bar runs plus the refetch rule.** This is the step the FIFTH
    correction forced, so it is the one that carries it: the chart's x axis is bar-index based
    (`axes.ts:69`, `i2x(i) = ((i + 0.5) / slots) * plotW`) while the heatmap's is time-linear, and a
    closed session occupies no width at all, so one linear window over the plot drifts by the width
    of every gap. `heatRegions` splits the visible bars into contiguous runs and gives each its own
    pixel span and time window, which is what lets 1.1's resolver stay correct per run.
    `dfbb193d` committed the staged red alone, five files and 225 insertions: `heatRegions` returning
    one run over the whole span with no pad, `needsRefetch` as `cov === null` alone, and the
    `PlotFrame` interface appended to the peer-owned `features/chart/engine/types.ts` under the
    peer-file protocol, so 1.5.1 fills a seam that already exists. **10 failed against 7 passing,
    every failure on a VALUE.** `16a117dc` greened the runs and `1f9baf41` the policy.
    🔑 **The refetch clause that is not obvious is the SPAN one, and it is not a client heuristic.**
    The server picks the tier from the requested span (`select_tier`, `repository.py:65-75`), so a
    zoom past a quarter is a different grid and the ring cannot be extended into it however much of
    the window it still covers. At the default 24 h view live growth is 0.35% of the span per bar, so
    it fires after about six hours rather than on every new candle.
    🧪 **Twelve mutants, twelve killed, no survivors, every restore byte-exact.** M1 the run split
    removed, M2 `x1` off by one slot, M3 `toMs` without the bar's own duration, M4 the right-edge pad
    applied to every run, M5 the pad forced to zero, M6 `fromMs` left in seconds: all six killed by
    `splits at a missing bar`, `pads the last run to the plot edge` and `pads only the last run`.
    M7 to M10 delete the left-edge, right-edge, span and headroom clauses in turn, each killed by its
    own arm; M11 the left-edge `<` widened to `<=`, killed by that arm's control a millisecond the
    other side; M11a `cov === null` returning false, killed by `null coverage needs a fetch`. Each
    fixture is built so only ONE clause can fire, with a control on the far side of its boundary, so
    a kill names a clause rather than a stack of them.
    🔑 **The harness holds the original BYTES in memory and writes them back** rather than reverting
    with `git checkout --`, which is a no-op on the LF working copy `Edit` writes under autocrlf and
    is what blinded two earlier passes. It also requires the anchor to occur exactly once, trying
    both line-ending forms, so a silent zero-hit mutant cannot be scored as a kill.
    ✅ **Gates at `1f9baf41`:** `npx vitest run src/features/heatmap/chart` 17 of 17 pass, the full
    `npx vitest run` 178 files and 2,092 tests pass, `npm run typecheck` rc=0, `eslint` rc=0, and
    `git status --porcelain -- frontend/src` empty after the pass, which is what proves the restores.
  - **Item 5, part 1, step 1.5.1: the plot frame seam.** `getPlotFrame` on `ChartEngine` and a
    forwarder on `ChartController` answer where the plot is and what time and price it spans, which
    no existing seam publishes: `computeYRange` runs inside the draw pass and `VisibleRange` carries
    no pixels. It is composed the way `hitContext` is, from the same calls the draw makes, so the
    frame IS the drawn geometry rather than a second derivation that can drift from it.
    `ede38500` committed the staged red alone: the method read the whole buffer instead of the
    visible slice, dropped the right-edge pad and took one pad off the height, and the forwarder
    returned null. **5 failed against 3 passing controls**, every failure on a value. `7f0810b2`
    greened it, six lines.
    🧪 **Seven mutants, seven killed, no survivors, every restore byte-exact.** M12 `opens` from the
    whole buffer and M13 `hi`/`lo` from the whole buffer, both killed by an off-screen bar carrying
    the series extremes; M14 the pad dropped, killed by the at-live arm; M15 one pad off the height
    and M16 the chrome left in the width, killed by the geometry arm; M16a the degenerate-width
    guard reduced to a height check, killed by the zero-width arm; M16b the forwarder returning
    null, killed by the controller arm.
    ⚠️ **FOUR of the seven anchors were not unique on the first pass and were scored as skips rather
    than as kills**, because `hitContext` composes the same geometry from the same calls, line for
    line. Each was re-anchored with a neighbouring line and then killed. The harness reports the
    per-line-ending hit counts on a non-unique anchor, which is what made this visible instead of a
    silent pass; a runner that matched greedily would have mutated `hitContext` and reported a kill
    for the wrong function.
    ⚠️ **The plan's claim that the controller forwarder needs a null-engine branch was WRONG.**
    `ChartController.engine` is not nullable and `getVisibleRange` does not check it, so the
    forwarder is a plain delegate and there is no null arm to carry. Corrected in the commit body.
    ✅ **Gates at `7f0810b2`:** the 8 arms pass, the full `npx vitest run` 179 files and 2,100 tests
    pass, `npm run typecheck` rc=0, `eslint` rc=0 on my three files, and the tree is clean after the
    mutation pass.
    ⚠️ **`npx eslint src/features/chart` as a whole is RED, and it is not mine**: two
    `react-refresh/only-export-components` errors in `MarkerInfoCard.tsx`, committed clean by the
    peer's `86aa44bc`. Nothing gates TypeScript lint on commit here, so it reached main. Left for
    the peer session that owns the file.
  - **Item 5, part 1, step 1.5.2: one window per bar run, in the engine.** `f28a804e` committed the
    staged red alone, 12 arms in a new `engine/regions.test.ts` plus a two-region phase 5 in the
    headless gate: **5 vitest arms failed on values** (`expected 3 to be +0`, `expected 2 to be 1`,
    `expected "clear" to be called 1 times, but got 0 times`, `expected 500 to be 1000`) and **2 gate
    assertions failed on pixels**. `2afc1162` greened it with four additive changes: the `uOriginX`
    uniform, `draw(regions?)`, `clear()`, and the backwards-column guard.
    🔑 **A viewport is not enough on its own, which is the whole reason this step exists.**
    `gl_FragCoord` is framebuffer-relative, so restricting the viewport to a bar run does not move
    the coordinate the shader divides and every run would sample as if it started at x = 0.
    `uOriginX` is the region's left edge in device pixels and is zero for a whole-canvas draw, so
    `/dev/heatmap` renders exactly as it did and the 30 pre-existing gate assertions stayed green
    throughout.
    ⚠️ **THREE deviations from the refined plan, all mine, all coding calls (D298).**
    (1) The plan's jsdom fixture, *ingest ts 1000 and 2000 at period 100, expect `columnCount` 2*,
    is arithmetically wrong: `columnCount` counts grid SLOTS SPANNED, `lastAbsIdx - oldestDrawable
    + 1`, so absolute indices 10 and 20 give **11**, not 2. The arms use adjacent buckets instead.
    (2) The plan's probe name `drawRegions` cannot work at all. The dev page's own rAF loop redraws
    without regions on the very next frame, so a draw-only probe can never be read back, which is
    the same reason `debugSample`'s docstring already gives about `preserveDrawingBuffer`. It is
    `sampleRegions(y, regions)`, and `debugSample` took an optional second parameter.
    (3) The plan leaves the window on the LAST region. `draw` now saves and restores it, because
    `get view` documents itself as the window `draw()` will render and a mount reading it between
    frames would get whichever run happened to be last. That added a GPU-observable property, so it
    carries its own gate assertion rather than being an untested nicety.
    🧪 **Eight mutants, eight killed, every restore byte-exact and every anchor unique on the first
    pass.** M19 the guard at `<=`, killed by `does not drop a column that overwrites the newest
    bucket`; M20 the guard removed, by both backwards arms; M22 `setColumnPeriod` no longer clearing,
    by its spy arm and by two pre-existing `setColumnPeriod` arms from 1.4a; M17 the `- uOriginX`
    dropped and M18 `uResolution` left at the canvas width, both by the gate's `the second region
    draws its book in its own right half`; M22a the window restore dropped, by the gate's restore
    assertion.
    ⚠️ **The plan names the WRONG killing arm for M21, and the difference is not cosmetic.** It
    predicts `clear` leaving `firstAbsIdx` behind is caught by `clear empties the engine`. It is not:
    `columnCount` returns 0 whenever `lastAbsIdx` is null, so nulling `lastAbsIdx` alone satisfies
    that arm completely. What kills it is `lets the next column land on the cleared grid`, an arm
    added beyond the plan's list precisely because `columnCount` reads two fields and nothing was
    reading the ring.
    ⚠️ **M22b SURVIVED its first pass, and it was a weak assertion rather than an equivalent
    mutant.** Deleting the canvas-wide `gl.clear` from the region path left the gate green. The
    mechanism: the context is created without `preserveDrawingBuffer`
    (`HeatmapEngine.ts:255`), so the compositor blanks the drawing buffer between frames, and with
    one draw per composite the gap between two runs reads transparent whether `draw` clears or not.
    The reachable defect is **two draws between composites with shrinking regions**, which is what a
    frame that samples and then redraws does, and what phase 5 itself does. `3db16c1b` paints the
    whole canvas through one wide region first, in the same call; the narrow read that follows can
    then only come back transparent if `draw` clears. M22b now dies on 1,248 device pixels carrying
    an alpha.
    ✅ **Gates at `2afc1162` plus `3db16c1b`:** the heatmap suite 23 files and 177 tests pass, the
    gate is **38 assertions all ok** with zero console errors, `npm run typecheck` rc=0, `eslint`
    rc=0 on `src/features/heatmap` and the gate script, and `check:no-legacy-client` is clean.
    ⚠️ **The full `npx vitest run` is 1 failed of 181 files and it is NOT mine**:
    `features/chart/useMarkerInfo.test.tsx > shows nothing while a drawing tool is ARMED`. That file
    and `cardPlacement.ts` are dirty in the working tree from the peer's marker-hover sprint, and the
    test imports nothing this step touched.
  - **Item 5, part 1, step 1.5.3: the mount hook, and the chart page calls it.** `5fe68f5f`
    committed the staged red alone: the hook ships appending its canvas instead of inserting it
    before `#cv`, never sizing it, drawing the whole span, and skipping `dispose`, so **5 arms fail
    on values** (`expected 'cv' to be ''`, `expected '' to be '18px'`, the regions handed to `draw`,
    the same regions after the pad widens, `expected "dispose" to be called 1 times, but got 0`)
    against **6 controls**. `12dc94ab` greened all four. `ca919278` wired it into `ChartPage.tsx`,
    one hook call registered after the drawing overlays, gated on `?heat=1` read through the
    router's params rather than off `location` so a route change reaches it.
    🔑 **The sixth correction for part 1's row, and it is the one that fails SILENTLY.** The refined
    plan says to pass "the HELLO symbol string", pointing at `root_symbol`. That is wrong.
    `load_columns` filters `HeatmapColumnModel.instrument == instrument` by exact equality
    (`heatmap/repository.py:119`) while `get_product_for_symbol` (`registry.py:57`) resolves by
    PREFIX, so `"GC"` passes validation, matches zero rows, and comes back as an empty reply rather
    than as `BadRequestError`. The store is keyed by contract: measured against production,
    `public.heatmap_columns` holds `GCZ6`, `ESU6` and `NQU6` across all five tiers, ~1.07M rows,
    newest `2026-08-28 17:40:35+00`. So it is `facts.contract`, which is also what
    `useChartHistory` already receives at `ChartPage.tsx:52`. 1.6 passes that.
    🧪 **Seven mutants, seven killed, every anchor unique and every restore byte-exact.** M23
    `insertBefore` to `append`, by the sibling-order arm and the sizing arm; M24 `dispose` dropped
    and M25 `cancelAnimationFrame` dropped, both by `tears down on unmount`; M26 `top` from `padB`,
    by `sizes the canvas from the plot frame`; M27 the price window swapped, by `feeds the price
    window each frame`; M28 the memo key without `slots`, by `re-derives the runs when the pad
    changes`; M29 `enabled` ignored, by `mounts nothing when disabled`.
    ⚠️ **`heatmapDevRoute.test.tsx > arm 1` is an INTERMITTENT, and 1.6's pass runs the same
    directory, so a lone failure there must read as suspect rather than as a kill.** It failed once
    inside M27's run while importing nothing M27 touches. Discriminated rather than assumed: the
    mutant applied and that file run alone passed 3 of 3, and the directory at baseline passed 7 of
    7. It is a load flake in a `findBy`, which is the failure `setup.ts` already raised
    `asyncUtilTimeout` to 4000 ms for (D441). Not chased further: one occurrence, no reproduction,
    and nothing in the code under test.
    ⚠️ **Two arms deviate from the plan's list, both mine (D298).** (1) `feeds the price window each
    frame` cannot assert `priceView.rowSpan === (hi - lo) / tickSize` as written: `viewForPrices`
    returns the whole texture whenever `viewportBaseTick` is null, and the hook ingests nothing
    until 1.6, so under jsdom that arm would read 2048 for any input. It asserts the two calls and
    their arguments instead, which pins the per-frame cadence as well and kills M27 on the object
    rather than on a sign. (2) `never adopts the chart canvas` reads the canvases order-independently
    rather than through `firstElementChild`, which as first written was re-asserting the arm above
    it. The layout contract gains `arm 4` for the same rule one level up, driving the hook through
    the existing `getContext` recorder.
    ⚠️ **`5fe68f5f` fails `npm run typecheck`, deliberately not amended.** Naming vitest's spy type
    by hand picked the getter overload and rejected `draw`, `setPriceWindow` and `dispose`; the red
    still failed on the five assertions, which is what the red commit exists to record, and
    `12dc94ab` restores the gate one commit later.
    ⚠️ **PowerShell 5.1's `Set-Content -Encoding utf8` writes a BOM**, and `check_encoding` refused
    the commit for it. Repaired byte-exact with `read_bytes` / `removeprefix` / `write_bytes`. Use
    `Edit`, or a Python `write_bytes`, for any in-place rewrite of a source file.
    ✅ **Gates at `ca919278`:** heatmap suite **189 tests pass** across 24 files, `npm run typecheck`
    rc=0, `eslint` rc=0 on `ChartPage.tsx` and `src/features/heatmap`, full `npx vitest run` **2,142
    of 2,144**. The 2 failures are `useMarkerInfo.test.tsx` card-placement pixels, which are the
    PEER's committed red at `7e6d2f0e` against `cardPlacement.ts` and `useMarkerInfo.ts` still dirty
    in their tree; that suite renders its own harness and never mounts `ChartPage`.
  - **Item 5, part 1, step 1.6: the live drain and the history fetch.** `fd23f9d0` committed the
    staged red alone: the hook ships asking on every frame and taking the reply as it comes, with no
    debounce, no coverage, no grid period, no join and no backoff, so **12 of 14 arms fail on a
    value**. The two that pass are the refetch arms, which a body that fetches unconditionally does
    satisfy; they earn their keep in the green, where everything around them has stopped fetching.
    `e8b2001c` greened them and wired `ChartPage.tsx`, and `1a45a0ff` added five arms for that
    wiring in a new file, because nothing pinned where the hook's options come from.
    🔑 **The client is FAKE but `fetchHeatmapHistory` is REAL**, so the wire names (`from_ms`,
    `to_ms`, `max_columns`, `instrument`) and the reply parser stay in the loop. Mocking the module
    would have let a wrong option name pass every arm.
    🔑 **The mount guard grew `instrument` and `client`**, a call of mine (D298). A client-less
    heatmap is a live-only heatmap, which at the default 24 h view is 2,400 slots of the newest two
    minutes and nothing else. Two arms pin it.
    🧪 **Sixteen mutants, sixteen killed**, every anchor unique and every restore byte-exact. M30 the
    period set after the ingest, M31 `clear` dropped, M32 the debounce timer not restarted, M33
    `inFlight` ignored, M34 the post-await `cancelled` guard dropped, M35 `pending` dropped after the
    flight, M36 the backoff at 0, M37 the frame-gap detector removed, M38 `maxColumns` hardcoded,
    M39 the join stamp taken from the request rather than from the newest column, M40 `cov.toMs` not
    advanced by the live drain; then five on the page, M40a the root symbol for the contract, M40b
    and M40c the product hardcoded in the option and in the client, M40d the memo dropped, M40e the
    timeframe hardcoded.
    ⚠️ **M39 deviates from the plan, deliberately.** The plan mutated `joinColumns`'s own
    comparison, which that module's arms already pin, so a kill there would say nothing about this
    step. The fact this step owns is the stamp the hook hands the join, and that is what is mutated.
    The page mutants are lettered M40a to M40e so 1.7 keeps the plan's M41 to M45.
    ⚠️ **One red arm carried a fixture defect and the green corrects it.** `joins the live tail
    behind the reply` put its stale live column at `NEWEST_TS - PERIOD_MS`, which is itself one of
    the history stamps, so a kept history column and a dropped live one were the same value. The
    stamp is off the tier grid now and the arm asserts the joined length as a premise.
    ⚠️ **`ChartPage.settings.test.tsx` needed a data-source mock**, because the page reads that
    accessor directly now and the real one throws outside a provider that file has no reason to
    mount. It is a peer file; the four arms my change broke were mine to fix and the fix is one mock.
    ✅ **Gates at `1a45a0ff`:** `npm run typecheck` rc=0, heatmap suite 205 of 205, full
    `npx vitest run` **2,166 of 2,166 across 182 files**, `eslint` rc=0 on everything this step
    touched. `eslint` over all of `src/features/chart` reports two errors in `MarkerInfoCard`, both
    in the peer's committed tree and neither in a file this step edits.
  - **Item 5, part 1, step 1.7, the chart setting. DONE at 5 of 5 mutants.** `e1b3153f` committed
    eight failing arms across four files on their own, each failing on a value: two on the store,
    three on the toolbar control, two on the page's gate and one on the subscription. `56483a81`
    greened them with the version bump, the toolbar toggle, the provider's second door and
    `enabled: chart.heatmap`. M41 to M45 applied one at a time, all killed, every restore
    byte-exact and every anchor unique. M41 is the one that matters: reverting the version to 1
    kills on the seeded-blob arm, which is the D461 failure one store over.
    ⚠️ **THREE PATHS IN THE PLAN'S 1.7 FILE LIST ARE WRONG, and the first changes where the control
    lives.** The plan names `ChartControlBar.tsx` for the toggle; that file takes a controller and a
    ref, reads no store and writes no setting, while the `markerInfo` control it cites as the shape
    lives in `ChartToolbar.tsx` with every other per-product chart setting. So the toggle goes in
    the toolbar, beside the chart type rather than beside the pointer controls, because it answers
    what is DRAWN. A placement arm pins that decision so it is not an accident of where the JSX
    landed. The operator was told, kept it, and may still rename or move it; that is text a human
    reads and stays theirs. The other two: `ProductProvider.tsx` is under `src/products/`, not
    `src/app/`, and the wiring arms go beside `liveHeatWiring.test.tsx` in
    `src/features/heatmap/`, not in `src/app/`.
    ⚠️ **The staged red keeps the `bool` line, deliberately, against the plan's wording.** Adding
    the field to `ProductChartSettings` without it makes `withChartDefaults` return an object
    missing a required property, so the red commit would fail `tsc` rather than fail an assertion.
    The version is what is staged out, and it is the whole of the arm anyway: M44 drops the `bool`
    line and dies on the same three arms.
    🔑 **Measured `[false, true]`, and it is a finding this step states rather than fixes.** With
    the setting ON and no `?heat=1`, the boot connection subscribes WITHOUT `HEAT_COLUMN` and the
    provider's REPLACE adds it one effect later, so the live column is late by a frame. The boot
    path in `app/providers.tsx` reads the URL and no store, and it does not resolve the product
    either, which is the same root as the wrong-product window `liveHeatWiring.test.tsx` arm 4
    already documents. Fixing my half alone would patch a symptom of theirs, and new arms there
    need mutants beyond M41 to M45, which is a stop point. The arm pins the shape as the mechanism
    and the finding goes to the Codex leg, whose range covers that file.
    ⚠️ **One line in a peer test file was unavoidable.** `chartSettings.migration.test.ts` asserts
    a whole slice with `toEqual`, which is exhaustive by design and so cannot survive a new field.
    It was clean at the moment of the edit and committed with the red minutes later.
    ✅ **Gates at `56483a81`:** `npm run typecheck` rc=0; store, chart, heatmap, app and products
    suites **1,175 of 1,175 across 86 files**; full `npx vitest run` **2,195 of 2,198**, and all
    three reds pass alone. One is the known `heatmapDevRoute` flake; the other two are
    `SignalBoard.bias` and `SignalBoard.range`, whose `SignalBoard.tsx` is dirty in a peer's working
    tree, which is the documented shape of a peer mutation pass rather than a regression. `eslint`
    clean on everything this step touched, the two `MarkerInfoCard` errors unchanged and not mine.
  - **Item 5, part 1, SET A of the fix plan: the fetch loop. DONE at 10 of 10 mutants.** Findings
    1, 4, 5 and 6 landed as one commit set, as the plan requires: repairing the starved timer alone
    converts a loop that fetches nothing into one that fetches every 250 ms against production.
    `fd39ea47` committed four failing arms on their own across three files, each failing on a value.
    `073e6940` greened them across five files: the debounce is no longer rearmed by a frame asking
    for the window already queued, `HeatRegion` carries the right-edge `padMs` so `unionWindow` can
    subtract it, the ring-headroom clause is deleted, and a new `syncCoverage` re-reads coverage off
    the ring after every ingest.
    ⚠️ **The plan's A3 prescription was wrong, and this is a SEVENTH correction for part 1's `Dnnn`
    row.** It says to recompute `cov.fromMs` from `engine.tsAt(0)`. `tsAt` answers `Number.NaN` for
    a slot the ring never wrote, which is the normal state of a ring holding a sparse history page,
    so guarded with `Number.isFinite` it would never fire in the eviction case it exists to fix.
    Coverage is derived from the newest column and the capacity instead,
    `newestTs - (RING_CAPACITY - 1) * columnPeriodMs`, which needs no unwritten slot to be readable.
    🔑 **The headroom clause was DELETED rather than bounded, and that is the call worth recording.**
    It compared a request in absolute time against the ring at the current period, so it stayed true
    for a window that had already been served and no reply could move it: the frame clock asked
    again, forever. What it approximated is now read off the ring itself, so a window the ring can
    no longer hold reaches the left-edge clause. `fetchPolicy.test.ts` keeps one arm whose only job
    is to stop the clause coming back.
    🧪 **M46 to M55 applied one at a time, all ten killed, and TWO survived their first pass on real
    coverage gaps.** M46 (guard removed) dies on `keeps fetching while the frames keep coming`; M47
    (guard compares only `fromMs`) on `debounces`; M48 (the `debounce !== null` condition dropped)
    on four arms including `refetches after a frame gap`; M49 (`padMs = 0`) on three; M50
    (`unionWindow` drops the subtraction) on `excludes the right-edge pad`; M52 (headroom clause
    restored) on `holds on the window it just fetched, however deep`; M53 (`syncCoverage` not called
    from the live drain) on two; M54 (the `cov.toMs` line dropped) on `advances coverage with live
    columns`.
    ⚠️ **M51 survived: `unionWindow` reading `regions[0].padMs` instead of the last region's.** Every
    padded fixture had ONE run, where the first region IS the last. The production shape has two: a
    session break splits the view and the pad sits on the run at the live edge, so the wrong run
    leaves the whole pad in the request again. `excludes the pad of the LAST run, not of the first`
    kills it.
    ⚠️ **M55 survived, and probing why MEASURED A SIXTH DEFECT that the set had not been written
    for.** Dropping the `Number.isFinite` guard killed nothing because nothing here had ever asked
    what an EMPTY reply does. It does the thing set A exists to stop: coverage took its right edge
    from the newest COLUMN, so a reply carrying none left that edge at the left of the window, the
    right-edge clause stayed true, and the frame clock asked again every 250 ms. Measured at three
    requests for three frames, which is four a second against a store that has nothing for that
    window, and reachable on any view older than the store or on any session it never recorded.
    Fixed red first on its own: `2a149fc3` committed the red arm plus its control, `676fc857` takes
    the right edge from the window that was ASKED for when the reply is empty. The control
    `still reads its edges after an empty reply` is what then kills M55, since asking again is one
    failure and going deaf is the other.
    ✅ **Gates at `676fc857`:** `npm run typecheck` rc=0; `npx vitest run src/features/heatmap` 25
    files and 214 tests pass; full `npx vitest run` **2,209 across 187 files, all passing**;
    `npx eslint src/features/heatmap` rc=0; `check:no-legacy-client` clean; `vale_changed.py` no
    changed Markdown lines; `comment_budget.py` exit 0.
  - **Item 5, part 1, SET B of the fix plan: the time grid. DONE at 7 of 7 mutants.** Findings 2
    and 8, red at `a238ee86` and green at `2d18187e`.
    ✅ **The VERIFY the set opens with is ANSWERED, and the answer is the plan's shared-path
    branch: BOTH the store and the wire emit a bucket CLOSE.** The stored tier writes
    `(tier_state.bucket + 1) * period * 1000` (`sampler.py:411`, and the same arithmetic at `:432`),
    and the live frame carries `encode_column(epoch_ms=self._live_stamp_ms(now_ms))`
    (`sampler.py:184`), where `_live_stamp_ms` is `((now_ms // interval) + 1) * interval` and its
    own docstring reads *"A-D3 plus A-D26 on the SAMPLE grid: floor, then report the CLOSE."* So
    live and history share one convention and the fix belongs on the shared ingest path, not on a
    per-source adapter.
    ⚠️ **The plan's VERIFY command names `src/booksmart/heatmap/publisher.py`, which does not
    exist.** The package is `__init__.py`, `column.py`, `repository.py`, `divergence.py` and
    `sampler.py`; the wire stamp is in the sampler, and `broadcast_heat_column` plus
    `HEAT_EVENT_TYPE` are in `src/booksmart/websocket/server.py`. Traced through those instead
    rather than reading the missing file's absence as an answer.
    🔑 **What the green changes, in three parts.** `absIdxOfClose(ts, periodMs)` is
    `ceil(ts / periodMs) - 1` and replaces the floor on both ingest paths, `ColumnRing.write` and
    `HeatmapEngine.ingest`; flooring a close indexed every column one bucket late, which drew the
    whole heatmap one column right of the candles. `absIdxOf` keeps the START convention and stays
    where a window EDGE is resolved, which is what a chart's bar-open time is. In `resolveTimeWindow`
    the last index is now resolved against the grid rather than taken as the duration divided by the
    period, because a window whose edges are off the grid spans one more bucket than its own length:
    60 s to 180 s at 64 s touches three and the duration selects two. Every pre-existing arm was
    hand-checked to give the identical answer under both forms before the line moved, so the only
    behaviour change is the off-grid case. And in `heatRegions` a bar run's end is clamped to the
    next open, because 1D is session-anchored on a local trade date (`aggregate.ts`,
    `currentSessionAnchor`) while every smaller timeframe is epoch-bucketed, so only 1D can carry a
    23-hour step across a DST transition; the 25-hour step is deliberately left alone, since that
    hour is a real gap no bar covers.
    🧪 **M56 to M62 applied one at a time, all seven killed, NO survivors**, each reverted against a
    `git status --porcelain` that printed nothing. M56 (`absIdxOfClose` reverts to `floor`) and M57
    (the `- 1` dropped) both die on `arm 8 (grid convention): a bucket close indexes to its own
    bucket`, with 19 further arms behind it. M58 (`windowLast` floors) dies on
    `a window off the grid keeps its last partial bucket`. M59 (the engine's `ingest` calls
    `absIdxOf`) dies on `with no window set, draws everything held flush left`, 11 arms in all, and
    it was given the import it needs first so that it failed on a VALUE rather than on a
    `ReferenceError`. M60 (the run-end clamp dropped) and M61 (the clamp takes the max) die on
    `a short daily step does not overlap the next run`, M61 taking `splits at a missing bar` with
    it. M62 (the clamp extended to the last run) dies on eleven arms across two files.
    ⚠️ **Eighteen green failures were fixture restatements, not regressions**, across
    `ring.test.ts`, `uploadRange.test.ts`, `engineWindow.test.ts` and `regions.test.ts`: each helper
    that builds a column wrote its `ts` on the old START convention, so each now writes the close.
    `regions.test.ts`'s live-overwrite arm needed a real fixture move rather than a restatement,
    since at period 100 the pair sharing a bucket is 950 and 1000 where it used to be 1000 and 1050.
    ✅ **Gates at `2d18187e`:** `npm run typecheck` rc=0; `npx vitest run src/features/heatmap` 25
    files and 218 tests pass; full `npx vitest run` **2,213 across 187 files, all passing**;
    `npx eslint src/features/heatmap` rc=0; `check:no-legacy-client` clean; `vale_changed.py` no
    changed Markdown lines; `comment_budget.py` exit 0.
  - **SET C, findings 3 and 7, the liveness pair.** Red at `f6716b55`, two arms failing on a value
    plus the control the threshold change needs; green at `95f6d5e1`. The frame clock drains the
    live mailbox while a request is in flight, and the reply then clears the engine and joins
    against a mailbox those frames have already emptied, so a zoom or a pan left a permanent hole at
    the live edge. A `fetchTail` now holds what a frame took while `inFlight`, and the reply joins
    it back. The first fetch needs no special case: those columns land in one tier bucket and the
    newest wins. The frame-gap detector moves from two periods to one, because a pause under two
    periods long can still cross two bucket boundaries and lose a whole bucket while the coverage
    arithmetic still reads intact.
    ⚠️ **Mutation pass: 5 of 5 killed, and THREE survived their first application**, which is the
    set's real finding. M66 (restore the `2 *`) dies on `invalidates coverage on a gap shorter than
    two periods`, and M67 (`>` to `>=`) on the control `holds coverage across a gap of exactly one
    period`. The three survivors all sat in one blind spot: every liveness arm read the ARGUMENT
    `ingest` was called with, and none read what the engine kept. M63 (never empty `fetchTail`)
    needed `does not carry the tail into the fetch after it`, because nothing asked what the fetch
    AFTER the one that filled the tail does; the defect is unbounded growth at twenty columns a
    second plus a stale re-ingest on every later reply. M64 (push unconditionally rather than only
    while `inFlight`) needed `collects the tail only while a request is in flight`: a column
    arriving between fetches belongs to a window the next reply replaces and nothing empties the
    tail there, where a column arriving DURING a request postdates it, so no reply can carry it.
    M65 (join the tail in front of the history) needed `joins the tail behind the reply, not in
    front of it`, and that arm reads `engine.columnCount` and `engine.droppedBackwards` off
    `spies.ingest.mock.contexts` rather than the call argument. Its defect is the severe one:
    `ingest` takes ascending ts, so a tail in front sends all fourteen history columns into the
    backwards guard and the window collapses to a single column, `expected 1 to be 15`. The three
    arms are committed at `c98fee0b`, and M65's kill was re-proven after the arm moved from
    `mock.instances`, which types as `never[]`, to `mock.contexts`.
    ✅ **Gates at `c98fee0b`:** `npm run typecheck` rc=0; `npx vitest run src/features/heatmap` 25
    files and 224 tests pass; full `npx vitest run` **2,223 across 187 files, all passing**;
    `npx eslint src/features/heatmap` rc=0; `check:no-legacy-client` clean; `vale_changed.py` no
    changed Markdown lines; `comment_budget.py` exit 0.
  - **SET D, findings 9, 10, 14, and 11: the bounds pair plus the units pair.** Four items in two
    red/green pairs, because two of them are reachable under vitest and two are not.
    **D1 and D2**, red `0815ebe5` (six arms failing on a value against three controls), green
    `011cb4d4`. D1: the draw loop had nothing between one region per discontinuous bar run and one
    `drawArrays` per region, and a region's device width could round to zero, so a long timeframe
    zoomed out over a holed tape could ask for thousands of draw calls a frame. The CPU half is
    extracted into `engine/drawableRegions.ts` with `MAX_DRAW_REGIONS = 64`, which drops
    zero-device-width regions and, past the cap, draws NOTHING rather than the first 64: a partly
    drawn heatmap is a directional lie about the part it did not reach, where a blank pane is at
    least honest. D2: `reply.tick_size` was compared to the product facts AFTER the clear and the
    ingest, so a reply in other units was already drawn before anything was logged; the comparison
    moves ahead of the clear and takes the same cooldown a failed fetch does, because a fail-closed
    return leaves coverage null and the frame clock would otherwise retry four times a second.
    ⚠️ **The plan's red-arm prescription for D1 was wrong and two of its mutants were unreachable.**
    It said to spy `drawQuad` under jsdom; jsdom has no WebGL2, so `draw` returns at its context
    guard and reaches no loop, which `regions.test.ts` already documents. Hence the extraction into a
    pure module. M69 as planned (raise the cap past the fixture) is unkillable, because every fixture
    derives its length from the constant, so it became M69' (loosen the cap comparison) plus an arm
    pinning the constant's order of magnitude. M72 as planned (compare with `==` against a STRING
    tick size) is unreachable by construction: `requireNumber` goes through `finiteNumber`, which is
    `typeof v === 'number' && Number.isFinite(v)`, so a string throws long before the comparison. It
    became M72' (a 0.5 tolerance instead of equality), killed by both D2 arms. M68, M70, and M71 as
    planned. Five applied, five killed, no survivors.
    **D3 and D4**, red `601de084` (three vitest arms and one gate assertion failing on a value,
    premise and control arms green), green `dfde88f7`. D3: `draw` returned at a single guard that
    included `lastAbsIdx === null`, so the fetch loop's `clear()` before every reply left the
    PREVIOUS window on screen until the reply landed. The guard splits: no context, disposed, or no
    uniforms still returns at once, and an empty ring now sizes and clears the buffer before
    returning. The regions branch loses its own clear, which that one replaces. D4: the book texture
    is `TEX_ROWS` wide by `RING_CAPACITY` tall, so 2,400 binds against WebGL2's guaranteed minimum of
    2,048, and a conforming device could refuse the allocation with nothing said; the constructor now
    asks `MAX_TEXTURE_SIZE` before `initGl`, warns once, and leaves every later call a no-op the way
    jsdom already is.
    🔑 **D3 has NO jsdom instrument at all**, so it is phase 6 of `scripts/headless-heatmap.mjs`:
    draw, read the row, `clear()`, read it again, all inside ONE `page.evaluate` because the context
    has no `preserveDrawingBuffer` and a composite between the two reads would empty the buffer and
    pass on a canvas nobody drew. It is LAST in the gate, because `clear()` empties the ring for
    good. Red value: 2,504 of 2,504 pixels still carried an alpha. D4's wiring half is pinned in
    jsdom by a FAKE context that answers `MAX_TEXTURE_SIZE` and refuses a program, so the two arms
    differ only in the limit it reports, and the control asserting the constructor reaches `link` is
    what proves the limit is what stopped the other.
    ⚠️ **Mutation pass: 5 of 5 killed, no survivors.** M73 (restore the combined guard) and M74
    (clear opaque, `clearColor(0, 0, 0, 1)`) both need the headless gate: M73 dies on `a cleared
    engine leaves no pixel drawn` alone, M74 on that plus `nothing is drawn between the regions`,
    which is the real defect, since an opaque clear would black out the chart behind the pane. M75
    (`>= TEX_ROWS` only) dies on three arms, M76 (`>` for `>=`) on `accepts the dimension that
    binds`, and M77 (constructor drops the check) on `does not initialise a context that cannot hold
    the texture`. The planned M74 (clear before the resize) was replaced: a resize clears the buffer
    itself, so that mutant is equivalent by construction rather than a survivor.
    ⚠️ **The headless gate flaked again, for the second time in two days, and it costs a whole
    diagnosis if it is read as a code defect.** A baseline run returned 15 failed assertions with
    every sampled pixel reading `0,0,0` and `gl.getError()` returning **37442**, which is `0x9242`,
    `CONTEXT_LOST_WEBGL`. A re-run of the identical tree passed. The free discriminator is the
    re-run, and the tell is that a context loss fails EVERY pixel arm at once while the structural
    arms stay green. It also passes the phase 6 clear arm VACUOUSLY, since a lost context reads as an
    empty canvas, so a red proved on such a run is worthless. Recorded in `tasks/lessons.md`.
    ✅ **Gates at `dfde88f7`:** `npx vitest run src/features/heatmap` **26 files and 240 tests pass**
    (was 233); `node scripts/headless-heatmap.mjs` **OK, rc=0**; `npm run typecheck` rc=0;
    `npx eslint src/features/heatmap` rc=0. One typecheck failure seen mid-leg was in
    `features/chart/overlays/draw.test.ts`, a peer's dirty file, and it cleared on its own.
  - **SET E, findings 12, 13, and 15: the rest, which closes the part 1 fix plan.** Two items
    implemented and one deferred with a row, 5 of 5 mutants killed.
    **E1**, red `e751f6c9` (two arms failing on a value against three controls), green `b4037333`.
    `Coverage` carried no budget, so a pane widened from a sidebar to the full plot kept the grid it
    was served at the narrow width: the same window and the same span, so no existing clause could
    see it. One clause, `req.maxColumns > REFETCH_BUDGET_RATIO * cov.maxColumns` at 1.5, and it is
    one-sided on purpose, because a narrower plot is already being served finer than it can draw.
    🔑 **The budget now resolves in `scheduleFetch` rather than at the request**, so the number the
    policy reads is the number the fetch carries and the one coverage records; `FetchJob` carries it.
    The client still predicts no tier, which is the plan's third correction.
    **E3**, `45b40c38`, and it is a gate arm rather than a fix: `dispose()` already returns its
    context through `WEBGL_lose_context`, and nothing pinned it. The jsdom arm can only watch
    `dispose` get called, so an empty body passes it. Phase 6 of the headless gate now builds and
    disposes 32 engines, twice a renderer's allowance, and reads the same row either side. It goes
    AHEAD of the clear phase, which is renumbered 7, because an emptied ring draws nothing either way
    and the arm would pass vacuously.
    **E2 is DEFERRED with a row rather than implemented**, which is the call the fix plan took: it is
    a design change, needing per-run requests, per-run coverage, several flights and a same-tier
    merge, which replaces `fetchHeatmapHistory`'s one-call shape. **DE-43**, gated on the live look.
    ⚠️ **DE-42 had to be OPENED here, not merely cited.** D462 names it by number as the reason the
    liquidity-zone lines were held back, and the register held no such row, so the citation resolved
    to nothing. Both rows are in `docs/work-inventory.md` and both take the live look as their gate.
    ⚠️ **Mutation pass: 5 of 5 killed, no survivors, and two of the plan's three were replaced.**
    M78 as planned (compare two-sided) is EQUIVALENT in the naive form, since `Math.abs` against a
    1.5 ratio can never fire on a shrink; the realistic defect is the span clause's own shape copied
    across, `Math.abs(delta) > 0.5 * cov.maxColumns`, and that dies on `holds on a budget that
    shrank`. M79 (ratio at 1.0) and M80 (`>=` for `>`) both die on `holds at exactly half again the
    budget`. M81 passes coverage's own budget into the policy, which is the plausible keep-the-type-
    happy slip, and dies on the hook arm. M82 drops the `loseContext` call: it fails the gate at
    `2504px -> 0px` with `gl.getError()` **37442** while phases 1 to 5 stay green, and that shape is
    exactly what separates a real defect from the gate losing its own context.
    ✅ **Gates at `45b40c38`:** `npx vitest run src/features/heatmap` **26 files and 244 tests pass**
    (was 240); `node scripts/headless-heatmap.mjs` **OK, rc=0**, 4 assertions added;
    `npx eslint src/features/heatmap` rc=0; `vale_changed.py` 0 on changed lines. The one typecheck
    error in the leg is `features/chart/markerCardContent.test.ts`, a peer's dirty file, not mine.
- **SET F, the fixes the fixes-review motivated. DONE**, five items over three red/green pairs.
  `e0c51142` red and `8aa061dd` green for F-a, F-b and F-c; `2c09f1b8` red and `b9ffd939` green for
  F-d; `5b927c0a` red and `0e942ecf` green for F-e; `c01efa6d` for the arm a survivor exposed.
  F-f is the record and carries no code.
  - **F-a**, the coverage right edge. `cov.toMs` is the window that was ASKED FOR rather than the
    newest column that came back. `to_ms` is the developing bar's close, so the store is always
    behind it and coverage read off the reply never satisfies the request that produced it: three
    requests where there should be one, and every one of them clears the ring and refills it.
  - **F-b**, the live drain. It moved below the regions and is filtered against the window being
    drawn, one-sided, because an older column is already dropped by the engine's backwards guard.
    The visible half is the wipe: a column a ring's width past the view reaches `ring.write`'s
    backwards branch and blanks the pane, which the arm measures as 14 columns going to 2,400. The
    same filter guards the drain inside `fetchOnce`, which empties a mailbox no frame has checked.
  - **F-c**, the backstop. `needsRefetch` is the only thing between the frame clock and the wire, so
    any predicate that survives its own satisfying reply is a request four times a second. It
    survives legitimately whenever the ring cannot hold what was asked for, which the pager reaches
    past 171 hours, so the fix is to refuse a request identical to the one that just completed and
    warn once per mount. The warning is the only reporter that the coverage model and the server
    disagree, and it is what keeps F-a's and F-b's mutants killable: without it a reverted fix is
    refused rather than observed, and the arm passes on the refusal.
  - **F-d**, the draw cap, 64 to 512. The old justification counted session breaks; the producer
    splits on any missing bar. The daily timeframe is what sets the bound, since a weekend is a gap
    and a run is a trading week, so 80 weeks of view blanked the pane at the old cap. Nothing is
    coalesced: two regions either side of a hole carry different linear windows, which is the drift
    the runs exist to remove.
  - **F-e**, the refused context. `dispose` returns at its own null check, so a device whose texture
    limit is too small leaked one live WebGL2 context per mount against a small per-tab limit.
  - ⚠️ **Mutation pass: 15 of 15 killed, one survivor on its first application.** M83 (coverage from
    `newestTs`) dies on `does not re-ask for a window the reply fell short of`, and only through that
    arm's `expect(warn).not.toHaveBeenCalled()`; the request count alone passes, because F-c refuses
    the loop it cannot see. M84 and M85 (drop the fetch-side filter, then `<` for `<=`) die on the
    two join arms. M86 and M87 are the same pair on the frame drain. **M88 SURVIVED**: folding the
    no-window guard into the filter as a null that passes everything left every arm green, because
    no arm drove a plot with a frame and no visible bars, which the chart hands back during a product
    switch; the arm is `c01efa6d` and the mutant dies on it. M89 to M92 are the backstop, and two are
    worth naming: dropping its `cov !== null` clause dies on the two frame-gap arms, because an
    invalidated coverage would be refused a legitimate re-ask, and dropping `maxColumns` from the
    identity dies on `refetches the same window on a materially wider plot`. M93 to M95 are the cap
    and its fail-closed shape. M96 and M97 are the release and its control, which is what stops the
    fix being a blanket `loseContext` on every context.
  ✅ **Gates at `c01efa6d`:** full `npx vitest run` **188 files and 2,297 tests pass**;
  `npm run typecheck` clean; `npm run check:no-legacy-client` clean. ⚠️ **`npx eslint` returns two
  errors and both are the peer's**, in `features/chart/MarkerInfoCard.tsx` and its test, committed by
  the marker-hover sprint at `894d6b13` and `4a3dfdd2` and clean in the working tree. Not mine to fix
  and not mine to leave silent.
- **PRODUCTION VERIFICATION**, run 2026-08-28 00:45 local from inside the running containers rather
  than from the tree, because the tree cannot tell you which side of a rebuild you are on:
  - Image built `2026-08-27T22:24:48Z`. Commits ahead of it over the Dockerfile's own derived path
    list: **1**, and it is `3f89faba`, a `config/` change on the live bind mount. So the image is
    current for both items.
  - `/app/src/booksmart/websocket/serializers.py` contains `last_trade_time`: **True**.
  - `/app/src/booksmart/websocket/history_api.py` matches `_iso(row.last_trade_time)`: **True**,
    which pins the M7 direction in the deployed code and not merely in the repo.
  - `/app/config/templates/es-draft.yaml` `block_min_size`: **300**. Item 2 is live.
  - `frontend/dist` written `2026-08-27T22:24:33Z` with `dist.rollback` rotated to the 08-26 build,
    so `deploy.ps1` ran its `dist.next` swap rather than a bare `npm run build`.
  - `last_trade_time` appears in exactly one bundle, `index-9Le78JdN.js`, and
    `grep -rl` inside `booksmart-caddy-1` finds that same filename at
    `/srv/booksmart-ui/assets/index-9Le78JdN.js`. **Matching hash, so the bundle on the TLS edge is
    the one built from this tree**, which a dist mtime alone would not establish.
  - **Pre-switch housekeeping. ⚠️ It says "closed on Opus" below and that is FALSE: it ran on
    FABLE**, corrected 2026-08-28. The session had already been switched and never read its own
    model line, so it carried a summary's plan for a future switch as evidence the switch had not
    happened, and did three commits and two pushes against the operator's "no housekeeping on
    Fable" ruling. The error is mine (D298), the lesson is in `tasks/lessons.md`, and the record
    stands as written below rather than being rewritten, so the mistake stays visible.
    `f462ac4a` cut the routing to one deep leg;
    `e7b39ddb` recorded the Fable-at-max, Opus-at-high, no-housekeeping rulings and mirrored them
    into NEXT. Both pushed; `origin/main` was `e7b39ddb` at 2026-08-28T13:0xZ. The plan file
    `~/.claude/plans/moonlit-purring-bee.md` is current for the refinement: a STATE header, the
    four corrections, a FACTS section measured against `f462ac4a` (engine seams, fetch and mailbox,
    chart geometry with the two unpublished terms, the two toggle homes and their version rules,
    the peer's footprint), and every remaining step marked TO REFINE with its design calls named.
    Three facts corrected while writing it: the overlay store has no custom `merge`, so a new
    field there needs the rev bumped; the `+RESTING` suffix is still composed at
    `overlays/keyLevels.ts:218` behind `labelResting` and is an operator call; and there is no
    `engine/keyLevels.ts`, the composition lives in `overlays/`.
- **NEXT:** ⚠️ **THE CURRENT WORK IS THE FIX CYCLE, and its plan is the section
  "The fix cycle, 2026-08-30" at the BOTTOM OF THIS FILE**, which is the tracked home for a plan the
  operator approved on 2026-08-30; the approved copy at `~/.claude/plans/moonlit-purring-bee.md` is
  machine-local and untracked, so it is not the reference a cold reader can rely on.
  **`BASE2` is `6410b8c6dd8292f97a0832b05560a50ca7bc4f8c`**, the sha the fix-cycle council ranges
  from. ✅ **THE HARD STOP WAS TAKEN AND THE OPERATOR RAISED THE SESSION TO `max` ON 2026-08-31.**

  ✅ **BOTH LEGS HAVE LANDED, BOTH REPORTS ARE COMMITTED UNREAD, AND BOTH ARE ADJUDICATED. NOTHING
  IS RUNNING.** Opus REJECT at `d7f03a28`; Codex no-blocker at `436a22e6`; the adjudication is in
  each report's own tail.
  ✅ **THE FIX SET IS COMPLETE. C1a, C1b, C1c, C2, C3, C4, C5, C6 and C7 are all in**; see LAST
  UPDATED for each one's shas, mutants and the results that moved a design call.
  ✅ **THE FABLE `xhigh` FIXES-LEG HAS LANDED AND NOTHING IS RUNNING.** Its report is committed
  unread at `8b09cc13` and both minors are closed, F1 at `dcd9f86e` and the adjudication at
  `f09af86e`. Dispatched 2026-08-31T09:01Z, which the
  2026-08-28 cycle ruling puts at step 6 and which is the one Agent call this work is authorised to
  make. The four facts a resume cannot re-derive:

  | | the fixes leg |
  |---|---|
  | how | Agent, `opus-phase-reviewer` (that definition's `effort: xhigh`), **`model: fable`** overriding its frontmatter |
  | report | `docs/heatmap-fixcycle-fixes-review.md`, written by the agent |
  | reads | tree at **`e4abd0de`**, diffed from `BASE2` `6410b8c6` |
  | scope | **by PATH, not by range.** The 15 heatmap files and the 22 commits below; NOT the mount, NOT the server sampler, NOT the peer's work |
  | residue | `ls docs/heatmap-fixcycle-fixes-review.md` |

  ⚠️ **The range is NOT the scope, and telling the leg otherwise would have wasted it.**
  `6410b8c6..HEAD` is **136 commits, of which 114 are the peer's** (markers, news, bias surfaces).
  The fix set is 22: `7f0204dd dbaef3f5 ecf01096 26fa1f56 357bf0a5 837cc20a 0abb6c32 36a22730
  a626483d 7f35d18f 9b789b3d 12fba0d9 3620e26e 08aae177 e86bf650 58a0c3b3 58860440 1ea32c60
  8cbaed4e 78fb9516 c4a38a3c e4abd0de`, over 15 files under `frontend/src/features/heatmap` plus
  `bench-heatmap-rederive.mjs`, `headless-heatmap.mjs` and `heatFixture.mjs`. The leg was given the
  file list verbatim and told a finding against a peer file is out of scope.
  ✅ **NO `.gitignore` EDIT WAS OWED, and the instruction above to make one first was wrong.** Line
  157 is already `!docs/*-review.md`, which covers this path. ⚠️ **`git check-ignore -v` is the
  WRONG instrument for settling that: it exits 0 and prints the matching line even when the match is
  a NEGATION**, so it reads as "ignored" for a file that is not. The decisive probe is to write a
  throwaway `docs/zzz-probe-review.md` and see it come back `??` from `git status --porcelain`.
  The leg was also told not to run the suites: the gates are already green and re-running `npx
  vitest run` inside a review costs minutes and proves nothing new.
  ✅ **THE FIX-SET ROW IS WRITTEN: it is D480, at `b084b359`.** ⚠️ **D479 was the highest allocated,
  not the D473 both the plan and this block predicted**, because the peer took D474 to D479
  overnight; re-grepping immediately before the edit is the only reason that was caught, and it is
  why the rule says to allocate at the moment of the write rather than at the start of the task.
  `fc529367` then closes the half the row itself could not carry: **DE-42 and DE-43 both name the
  live look as their gate and both cells still read as though it were ahead of them**, so a cold
  reader would have taken the 08-30 look as having cleared them. DE-43 is the worse of the two,
  because its question is whether the weekend seam is too coarse and a pane that is 38% scar and
  cannot span its own price range answers nothing about that.

  ✅ **RULED 2026-08-31: THE DEPLOY IS THE OTHER SESSION'S, so nothing here is blocked on a decision
  any more.** Operator verbatim, **"we will deploy from the other session"**, answering the blocker
  below. The fix set ships on the PEER's next deploy and **this session runs none**. Per D298 the
  two ways forward were mine and the operator picked the second, so it is a ratification; what is
  not mine is the finding it answers, since measuring that no frontend-only deploy exists is what
  made this a decision rather than a step. **A resume must NOT run `scripts/deploy.ps1` for item
  5**, and that is now a ruling rather than a caution.
  ⚠️ **The consequence: the fix set can go live in a window this session is not watching, and the
  tell is the FRONTEND BUNDLE rather than the backend image**, because `deploy.ps1` builds into
  `frontend/dist.next` and swaps it into the live caddy bind mount just before `up -d`. The check is
  `(Get-Item frontend/dist/index.html).LastWriteTimeUtc` against
  `docker inspect booksmart-caddy-1 --format '{{.Created}}'`; both having moved is the deploy having
  landed.
  ✅ **D480's blast-radius cell now carries the ruling too, at `cb6c937f`.** It was held for eleven
  minutes by the peer-file protocol, because `docs/work-inventory.md` was dirty with the peer's
  uncommitted `DE-45` row when the ruling came in and a `--only` commit would have carried it. The
  hold was written into this block first and then cleared by polling `git status --porcelain` until
  it printed nothing, which is the shape any peer-blocked edit should take: record the debt, then
  wait, never edit through it. The blocker text stays in the cell beside the answer, because it is
  the reason the question reached the operator rather than being taken as a step.
  After the deploy lands: the live look RE-taken, with the checklist in the plan's own live-look
  section plus the two verdict-specific checks - red columns render as dimmed book rather than as
  opaque scar and coarser tiers no longer grow red, and the book spans the full pane with no
  bounded slab. Then 2a and DE-42.

  🛑 **THE "FRONTEND-ONLY DEPLOY" THE PLAN NAMES DOES NOT EXIST, measured 2026-08-31T09:04Z, and
  this is an OPERATOR DECISION rather than a coding one.** `scripts/deploy.ps1` takes exactly three
  switches, `-Rollback`, `-Force` and `-SkipAIRoutePreflight` (`:1`); there is no frontend-only
  path, and the script builds the image and recreates the services as one ordered act that
  `AGENTS.md` forbids taking apart. So a deploy run for my frontend fix set would also ship
  **23 backend commits, every one of them the PEER's**, measured against the running image of
  `2026-08-27T22:24:48Z` over the derived `COPY`/`ADD` path list.
  ⚠️ **Four of the 23 arm or widen EMISSION, which is the class this repo puts a standing flag on**:
  `8b21ba2c feat(bias): send an emission to the board and to Telegram`, `ec9481f5 config(episodes):
  arm emission on es and nq`, `3f89faba config(gc): arm the bias-ledger emission breaker`, and
  `ba4e4217 feat(ws): broadcast the news window as a NEWS_STATE snapshot`. Shipping another
  session's un-deployed live-path work as a side effect of a chart-rendering fix is not a call this
  task gets to take.
  ✅ What is NOT a problem, so it does not need re-checking: **no alembic migration is among the 23**
  (`git log --since=<image> --name-only -- alembic` matches no `alembic/versions` path), so no
  schema change would ride along; and **nothing is staged in `.env.prod`** - it was last written
  `2026-08-20T12:09:59Z` and all five services that DECLARE `env_file` (`booksmart`, `booksmart-es`,
  `booksmart-nq`, `watchdog`, `rithmic-bridge`) were created `2026-08-27T22:25Z`, so each already
  booted on the file as it stands. Running that discriminator over the declaring services only is
  what keeps `timescaledb` (created 08-14) and `nats` (08-12) from crying wolf.
  ✅ **The live-look precondition is already met**: `HEATMAP_STORE_ENABLED` is bound and true in
  `booksmart-booksmart-1`, read as two booleans rather than by printing the environment.
  ⚠️ **C3's gate run is the ONLY real-GPU evidence in this set and it is not part of any suite**, so
  a resume that runs `npx vitest run` and calls the set verified has not verified fix 1 at all.
  `node frontend/scripts/headless-heatmap.mjs` spawns its own dev server and takes about a minute;
  it must be re-run after any shader or `renderState` change.
  ⚠️ **C1b DROPS the union cache the adjudication planned for Codex M1, and this is a design change
  of mine that the report does not yet carry.** The reason it is safe: `needsReDerive`'s two
  branches already guarantee the whole union is held whenever it fits, at any staleness, because
  `offset < 0` forces `v <= unionLo` and `offset > 3072` forces `unionHi <= v + 4096`. M1's clip is
  created by the CLAMP when the union does not fit and then never revisited once it fits again,
  and under C1a that window narrows from `W <= 4096` to `W <= 3328`. Against that residual the
  cache costs an extra `ring.read` per column, a new invalidation rule that is a known high-risk
  mutation target, and an O(ring) walk of 2,400 reads per column at 20 Hz live. **C1c's batch
  pre-pass closes M1 on the batch path by construction**, which leaves only a small live-path
  residual that the hysteresis self-corrects. Record this in the fixes report and the `Dnnn` row.
  After the fixes: one Fable `xhigh` fixes-leg into
  `docs/heatmap-fixcycle-fixes-review.md` (its `!docs/` line first), the fix-set `Dnnn` row, the
  frontend-only deploy, and the live look RE-taken. **The `Dnnn` row now owes six things it did
  not before**: that the council's convergent finding was reached by two blind legs by different
  methods, that Codex M2 refuted a rejection rationale that was mine, the N1 correction that a
  NO_MID column packs `base_tick` 0 rather than -512, the C1b design change above, the C1c
  collapse of the two positioners into one, which is a deletion the adjudication did not plan and
  which a surviving mutant is what justified, and the C7 correction that an UNSEEDED column KEEPS
  its levels and its base is a real price, so the two `carriesAnchor` bits are excluded for two
  different reasons rather than one.
  ⚠️ **The line below is the DISPATCH RECORD as it stood while the legs ran. It is kept because it
  is the shape a cold reader needs the next time a leg is running, not because anything is
  running now.**

  | | Opus leg | Codex leg |
  |---|---|---|
  | how | Agent, `opus-reviewer`, Opus 5 at max | background PowerShell, `codex exec --model gpt-5.6-sol -c model_reasoning_effort=ultra --sandbox read-only -` |
  | report | `docs/heatmap-fixcycle-council-opus.md`, written by the agent | `docs/heatmap-fixcycle-council-codex.md`, a CAPTURE of the leg's own output stream |
  | reads | code range `6410b8c6..08aae177`, tree at `39d2e945` | the same, obtained by the leg running `git diff` itself |

  ⚠️ **The Codex leg went out at `xhigh`, was HELD by the operator mid-run, and was relaunched at
  `ultra`. `xhigh` IS NOT THE CODEX CEILING and the approved plan was wrong to name it.** On this
  host at codex-cli **0.144.1**, `~/.codex/models_cache.json` (fetched from the API, stamped
  `fetched_at` with an `etag`) lists `gpt-5.6-sol`'s `supported_reasoning_levels` as low, medium,
  high, xhigh, max, ultra, with ultra described as "Maximum reasoning with automatic task
  delegation"; the run header echoes `reasoning effort: ultra` and the call returns exit 0. This
  was already recorded in the memory `codex-review-effort-routing`, whose closing line is *never
  again map the operator's "ultra" down to xhigh*, and the plan reproduced the same error anyway.
  ⚠️ **Do NOT settle this question with an invalid-value control alone. It answers a different
  question and it nearly cost a second tier here.** Sending `-c model_reasoning_effort=bogus`
  returns `400 invalid_enum_value` listing supported values that stop at `max`, which reads as
  proof that ultra is fake; that enumeration belongs to the base `ReasoningEffortParam` and not to
  the model's capability list, and the two are different objects. The model catalogue above is the
  one that answers it. Full record in `tasks/lessons.md` under 2026-08-31.
  **Nothing was lost to the hold**: the held capture never reached a report, its tail shows it
  still reading `priceWindow.ts`, and its only `BLOCKER` hits were my own prompt text echoed back.
  Two other corrections went in with the relaunch: `--model gpt-5.6-sol` is now explicit, because a
  bare `gpt-5.6` is 400-blocked on this account tier; and **`--sandbox read-only` replaces the
  default `workspace-write`**, which a review leg has no business holding at all and which is worse
  than untidy here, because a peer session is committing into this same working tree.

  ⚠️ **A dispatch line goes stale the moment it is written, so the LIVENESS of each leg is re-logged
  rather than assumed. Checked 2026-08-31T04:55Z: both legs alive and both actively writing.** Opus
  32,221 bytes, last written 04:54:37Z, having sat at 1,296 bytes since 04:30Z while it read; Codex
  729,637 bytes, last written 04:54:50Z. **A static report is not evidence of a dead leg here, and
  that is the trap this line exists to close**: the Opus agent reads for its whole run and writes
  the report at the end, so its file is 1,296 bytes of header for as long as it works, while the
  Codex leg's file is a capture of a live output stream and grows continuously. The two therefore
  need different liveness tests, and only the second can be read off the size at all. `Get-Process
  codex` shows three processes started 06:33 to 06:36 local, consistent with ultra's automatic task
  delegation; **the five older ones, dated 08-15, 08-24 twice and 08-25 twice, are orphans belonging
  to other sessions and must not be killed.**

  **Scope given to both, identically and strictly:** the 15 files of
  `frontend/src/features/heatmap` and `frontend/scripts` that the five commits `7f35d18f`,
  `9b789b3d`, `12fba0d9`, `3620e26e` and `08aae177` touch, +270/-117. Everything else in the range
  is the peer session's and is explicitly out of scope, so **a finding against `features/chart/`,
  `services/`, `store/`, `types/` or `contract/` is not mine to fix** and is dropped at
  adjudication rather than actioned.
  **The prompt is on disk** at the session scratchpad as `codex-council-prompt.txt`, so a resume
  can re-dispatch identically rather than re-composing at the wrong effort.
  **The one command that shows whether a leg left anything behind:**
  `ls docs/heatmap-fixcycle-council-*.md`. The `.gitignore` negations landed FIRST, at `39d2e945`,
  precisely so a leg that dies mid-answer leaves a visible half-written report.
  **Two things went into both prompts that neither leg would otherwise see:** the `anchorUnion()`
  empty-guard coupling in the DONE block above, and the three plan-vs-observed mutant
  discrepancies, which say the plan's arithmetic models `viewportBaseFor` alone rather than the
  engine path around it, so the engine path is where both legs are told to look hardest.
  ⚠️ **The Codex invocation in the approved plan DOES NOT WORK on this build and was corrected at
  dispatch.** `codex exec review --base <sha> -c ... "<prompt>"` is refused with `the argument
  '--base <BRANCH>' cannot be used with '[PROMPT]'`, so the review subcommand can take a range or
  custom instructions but never both. Dropping the prompt would have sent the leg out blind to the
  scope and to the whole evidence base, and it would have spent its budget on the peer's
  concurrent work, so the leg runs as plain `codex exec` with the range named inside the prompt
  instead. **Do not restore the plan's form.**
  **After both land:** commit each report unread, then adjudicate both at `max` in the reports
  themselves, plan the fixes there, implement at `high`, one Fable `xhigh` fixes leg, the `Dnnn`
  row, the frontend-only deploy, and the live look re-taken.
  Order: this housekeeping commit (DONE, see the DONE block), then fix 1 red alone, green,
  four mutants (DONE); then fix 2 red alone, green, seven mutants (DONE, 7 of 7, table in the DONE
  block); then the headless gate (DONE, 46 of 46, exit 0); then
  **a hard STOP to ask for `max`**
  before the council is composed; the two council legs concurrently; adjudication and the fixes at
  `high`; one Fable `xhigh` fixes leg; the `Dnnn` row; a frontend-only deploy; and the live look
  RE-taken. **2a and DE-42 stay gated until that re-look passes**, which is the 2026-08-27 gate
  unchanged rather than a new one.
  Below is the state as it stood before this cycle opened. Nothing on items 1 to 4; they are
  closed. **Item 5's part 1 is closed at D472**, plan at
  `~/.claude/plans/moonlit-purring-bee.md`, and its ORDER changed on 2026-08-28 after two further
  operator messages: the blank resting column is fixed first (done, D459 plus D461), then the
  per-category label toggles and the liquidity chips, and only then the heatmap mount. The chips no
  longer wait for the live look, because the screenshot shows they are redundant today with no
  heatmap involved; only the zone LINES still wait for it.
  The label toggles are DONE (D462), part 2b is DONE (D463), and DE-42 is open for the line half.
  **Steps 1.1, 1.2 and 1.3 are DONE**, the first two verified on the GPU through `33f27306` and the
  third pinned by 10 of 10 mutants at `3a40bd64`, which also corrected its own ceiling. Neither axis
  of the mount remains open, and all four corrections the work has forced on the approved plan are
  recorded in their DONE bullets above, for part 1's `Dnnn` row at close.
  **Step 1.4a is DONE** and pinned by 12 of 13 mutants at `a5f6cf57`, **step 1.4b is DONE** and
  pinned by 12 of 12 at `1f9baf41`, and **step 1.5.1 is DONE** and pinned by 7 of 7 at `7f0810b2`.
  **Step 1.5.2 is DONE** and pinned by 8 of 8 mutants at `2afc1162` plus `3db16c1b`, and
  **step 1.5.3 is DONE** and pinned by 7 of 7 at `5fe68f5f`, `12dc94ab` and `ca919278`, and
  **step 1.6 is DONE** and pinned by 16 of 16 at `fd23f9d0`, `e8b2001c` and `1a45a0ff`. Both
  implementation stop points are now spent; the operator dropped the session back to `high` at
  1.5.3's close, and the next raise is the part 1 review leg.
  **Step 1.7 is DONE** and pinned by 5 of 5 mutants at `e1b3153f` and `56483a81`, which closes
  every implementation step of part 1.
  ✅ **The hard stop was taken and the operator raised the session to `max` on 2026-08-28.** The
  Codex leg is composed and LAUNCHED; what follows is the record a cold reader needs, because a
  running external agent is the one kind of state an interruption cannot rebuild.
  ✅ **THE PART 1 CODEX LEG IS DONE**, exit 0, and its report is committed unread at `9e38ae32` and
  adjudicated at `8c898d92`. **SET A IS DONE** at `fd39ea47`, `073e6940`, `2a149fc3` and `676fc857`,
  10 of 10 mutants, with a sixth defect found by the mutation pass and fixed red first.
  **SET B IS DONE** at `a238ee86` and `2d18187e`, 7 of 7 mutants and no survivors; its VERIFY is
  answered in the DONE bullet above, and the answer is that both the store and the wire emit a
  bucket close.
  The two Set B commits were pushed with the log commit `0c1bee5c`.
  **SET C IS DONE** at `f6716b55`, `95f6d5e1` and `c98fee0b`, 5 of 5 mutants, three of which
  survived their first application and each needed a new arm; the DONE bullet above carries which
  arm killed which. Pushed with the log commit `fc06ce61`.
  **SET D IS DONE** at `0815ebe5`, `011cb4d4`, `601de084` and `dfde88f7`, in two red/green pairs
  because two of the four items have no jsdom instrument at all. 10 of 10 mutants across both
  passes, no survivors, with three of the plan's own mutants replaced as unreachable or equivalent
  and its D1 red-arm prescription corrected. The DONE bullet above carries each substitution and why.
  **SET E IS DONE** at `e751f6c9` and `b4037333` (E1) and `45b40c38` (E3), 5 of 5 mutants, no
  survivors, **which closes every accepted finding of the part 1 fix plan.** E2 is the one accepted
  finding NOT implemented: it is deferred by decision as **DE-43**, gated on the live look, because
  per-run fetching replaces `fetchHeatmapHistory`'s one-call shape. **DE-42 was opened in the same
  edit**, having been cited by D462 against an empty register. Both rows are in
  `docs/work-inventory.md`.
  ⚠️ **Set E's mutant numbers COLLIDED with Set D's**, because the plan allocated M75 and M76 before
  Set D's pass needed five numbers and took M73 to M77. **Set E ran as M78 to M82**, four on E1 and
  one on E3; do not read a bare "M75" without checking which set it belongs to.
  ✅ **THE FIXES-REVIEW LEG IS DONE AND ADJUDICATED.** Report committed unread at `00b30f3f`; the
  adjudication is appended to the same file and the SET F fix plan is at the bottom of this one.
  **F1, F3, F4 and F5 accepted, all seven refutations accepted, and F2's severity REFUTED** on a
  production measurement the leg had no instrument for: over the newest 10,080 one-minute bars,
  GCZ6 has 10 gaps and ESU6/NQU6 16 each, against a cap of 64. Its calibration error is real and is
  fixed anyway, because the comment counts session breaks while the code splits on feed holes, and
  the 1D weekend structure is a latent cliff that arrives with nothing but the passage of time.
  🔑 **A THIRD 4 Hz loop path was found during adjudication and the leg did not have it:**
  `fetchHeatmapHistory` pages to `MAX_PAGES = 8` and `select_tier` falls back to the largest tier, so
  a span past 171 hours ingests up to 19,200 columns into a 2,400-column ring, the ring evicts, and
  the left-edge clause is permanently true through no defect in F1's or F4's mechanism. That is what
  turns two point fixes into a structural backstop, F-c.
  ✅ **SET F IS DONE** at `e0c51142`, `8aa061dd`, `2c09f1b8`, `b9ffd939`, `5b927c0a`, `0e942ecf` and
  `c01efa6d`, 15 of 15 mutants, one survivor on its first application, which closes the fixes review
  and with it the review cycle's step 7. The DONE bullet above carries each item, each mutant, and
  the arm that killed it.
  ✅ **PART 1'S `Dnnn` ROW IS WRITTEN, as D472**, allocated by re-grepping `docs/work-inventory.md`
  at the moment of the edit (D471 was still the highest) and committed path-scoped. It carries all
  EIGHT corrections rather than the six this line used to name, since Set A's A3 prescription and Set
  B's missing `publisher.py` are corrections to the plan too; the right-edge and tier-ladder
  consequences; F2's refuted severity beside its accepted calibration error; the three rejected
  alternatives; and the review-routing decision below. `vale_changed.py` 0 on changed lines.
  🔑 **The escalation is DECLINED, and that call is recorded in D472 rather than left in a reply.**
  The fixes-review leg recommended taking this close to `opus-reviewer` at `max`, which contradicts
  the one-deep-leg ruling. That ruling is a recommendation of mine the operator took, so per D298
  changing it is mine to argue: part 1 is frontend-only and behind a default-off setting, it has
  already had two legs against the ruling's one, and the second is the one asking for a third. The
  decisive argument is that none of Set F's three loops was reachable from the code at review time,
  so the live look is the stronger remaining instrument. ⚠️ **"switched effort to max, continue" is
  read as ratifying the decline, not as authorising the escalation**; a one-word correction reverses
  it.
  🔑 **NEXT ACTION: THE LIVE LOOK. It is the operator's gate and both DE-42 and DE-43 turn on it.**
  It could not be taken before Set F, because F-a and F-b were both visible on the surface being
  looked at: a refetch four times a second and a pane that blanks on a pan. It can be taken now.
  Three steps, in order. ✅ **(1) IS DONE and the answer is YES: the history store is ON and current
  in production**, measured 2026-08-30 17:10Z rather than inferred from a flag. `public.heatmap_columns`
  over the last ten minutes holds **801 rows for GCZ6, 801 for ESU6, and 800 for NQU6**, which is one
  column per 750 ms on all three and matches D419's verified cadence exactly. ⚠️ **This SUPERSEDES
  D335, which read `HEATMAP_STORE_ENABLED` as `false` on all three products on 2026-08-21**; it was
  turned on between then and D419's 08-26 deploy, and a session quoting that row would have concluded
  the look was blocked on an operator action it is not blocked on. The env names are set on all three
  containers (denominators 96, 95, and 97, so every probe read a real container), but the DB is the
  better instrument here because it proves the MECHANISM rather than the configuration.
  🔑 **Free confirmation of Set B in production, and it is worth reading before the look:** the newest
  stamp is **1 to 2 seconds AHEAD of `now()`**, a negative lag, which is the bucket CLOSE convention
  Set B found on both the store and the wire. A future-dated newest column is therefore correct here,
  and anyone reading it as a clock fault will chase D419's already-fixed defect.
  ⛔ **(2) IS BLOCKED, AND THE FINDING IS THAT IT IS ALSO UNNECESSARY. Measured 2026-08-30 against
  `aeaac3b6`: a deploy right now would ship 18 backend commits that are not mine, and three of them
  put the live emission path into production.** The running image is `2026-08-27T22:24:48Z`, and
  `git log --since=<image> -- <paths derived from the Dockerfile>` returns 18. Among them are
  `8b21ba2c feat(bias): send an emission to the board and to Telegram` (`main.py` plus
  `signals/episode_emission.py`), `ec9481f5 config(episodes): arm emission on es and nq`, and
  `3f89faba config(gc): arm the bias-ledger emission breaker`. The two config commits are already on
  the live `config/` bind mount and are cached in the running processes, and
  `tasks/bias-surface-plan-2026-08-28.md:1950` records that arming is **a restart rather than a
  recreate**, so a deploy is precisely what detonates them. That same plan says at `:788` that
  *nothing here is deployed*, and at `:790` that if L1 plus L2 *is deployed on its own, the escalation
  comes due immediately*; its two council legs were dispatched and are still running as of its own
  `17f2ef09`. So a deploy taken for a frontend-only look would arm episode emission on all three
  products and ship another session's Telegram delivery code ahead of the review gating it. That is
  the live emission path and it is another session's work, so it is bin 2: recorded, not taken.
  ✅ **THE LOOK DOES NOT NEED A DEPLOY, and the alternative is verified rather than proposed.** Serve
  the frontend from the Vite dev server, which builds nothing, writes no `dist`, and touches no
  container: `frontend/package.json`'s `dev` script is bare `vite`, and `node_modules` is present.
  Point it at the production socket with `VITE_WS_URL`, which `ConnectionManager.ts:244-248` honours
  ahead of both the `DEV` default of `ws://localhost:8765` (unreachable, because the WS port is
  unpublished by design) and the production form. Caddy's CSP pins `connect-src` to its own origin,
  but Caddy serves that header for Caddy's origin and it does not constrain a page served from
  `:5173`. Login works from there because it rides the same socket: `services/auth/login.ts:35` opens
  a login-only WebSocket to that URL, sends the passphrase once, and keeps only the server-issued
  token.
  🔑 **The route is SANCTIONED rather than merely tolerated:** `deploy/Caddyfile:67-71` withholds HSTS
  on the local form specifically because pinning every localhost port to https would, in D470's own
  words, kill the Vite dev server on `:5173`.
  ⚠️ **CORRECTION, 2026-08-30: the route as written above was one gate short, and the operator hit it
  on the first try.** The login screen answered `Could not reach the server`, which is
  `shell/authMessages.ts:15` for a `connection` LoginError, so the socket never opened. The cause is
  neither the certificate nor the feed: `websocket/server.py:1183-1187` enforces an **Origin
  allowlist** at the handshake and returns `403 Forbidden` before auth is reached.
  `WS_AUTH_ALLOWED_ORIGINS` on `booksmart-booksmart-1` holds exactly one entry, matching neither
  `5173` nor `http://localhost`, so a page served from the dev origin is refused by construction.
  🔑 **What I had verified was the transport, the override precedence, and the login mechanism. I had
  not verified the handshake gate, which is the property the recommendation actually turned on**, so
  this is the D298 diligence half failing in the way D298 describes: checking the first item rather
  than every item.
  ✅ **FIXED at `aa47413a`, with nothing in production touched.** `frontend/vite.config.ts` gains a
  dev-only `server.proxy` on `/ws` targeting `https://localhost` with `ws: true` and an explicit
  `Origin` header, so the socket is same-origin to the page and reaches the server with an allowed
  Origin. `secure: false` is required because Node does not read the Windows certificate store that
  already trusts Caddy's internal CA. Point the app at the proxy with
  `VITE_WS_URL=ws://localhost:5173/ws/gc` rather than at the edge directly.
  🧪 **Before and after on the same path:** a direct GET answered **403 Forbidden**, through the proxy
  it answers **426 Upgrade Required**, and a real `ClientWebSocket` offering the wire subprotocols
  then reached `State=Open` with `booksmart-json-v1` negotiated, which is exactly the login-only
  socket the LoginScreen opens. Typecheck and eslint are both clean on the change.
  ⚖️ **REJECTED: adding the dev origin to `WS_AUTH_ALLOWED_ORIGINS`.** That is an `.env.prod` write,
  and `.env.prod` is read only at container CREATE, so it needs a recreate, and that recreate is
  precisely what arms `3f89faba config(gc): arm the bias-ledger emission breaker` off the live
  `config/` mount. The proxy costs a dev-only config block and detonates nothing.
  ⚠️ **What I cannot do is the whole of the handover:** the LoginScreen needs the passphrase typed
  into it, and entering a credential into any field is prohibited outright, so the operator runs two
  lines and looks. `cd frontend`, then `$env:VITE_WS_URL = 'wss://<CADDY_DOMAIN>/ws/gc'; npm run
  dev`, then log in at `http://localhost:5173` and turn `HEAT` on in the chart toolbar.
  `VITE_USE_MOCK=true` is not a substitute: it bypasses login but wires no heat frames
  (`HeatmapDevPage.tsx:32`), so it would show an empty pane and prove nothing.
  ⚠️ **One trap in that route, and it is silent: the override pins ONE product for the whole UI.**
  `resolveWsUrl(product)` returns `VITE_WS_URL` before it ever reads `product.wsPath`
  (`ConnectionManager.ts:245-246`), so switching to ES or NQ in the shell still connects to
  `/ws/gc` and draws GC data under an ES label. Stay on GC for the look, or restart the dev server
  with the path changed. The deploy is still
  owed eventually, and the cheapest time to take it is the peer's own, once their council closes and
  they ship the emission path deliberately.
  **(3)** Turn the setting on and look at the zooms actually traded,
  against the five checks the plan names: a structural level's line and the heatmap row at its price
  coincide at every zoom (y); the heatmap does not shift across the CME break or at the right edge
  (x, the runs); the newest bucket moves with the book (live); a zoom in goes blocky to fine after
  the 250 ms debounce (tier); and the chart's own frame rate is unchanged. The result goes in this
  file, and proceeding to 2a is the operator's call.
  Below it is the record of the dispatch, which is history now.
  It was **Opus at `xhigh`**, ruled 2026-08-28, dispatched
  as `subagent_type: 'opus-phase-reviewer'` with no model override and no effort override, since that
  definition already carries both. What follows is what a cold reader cannot rebuild, because a
  running agent is the one kind of state an interruption destroys with no trace.
  🔑 **Report path `docs/heatmap-mount-fixes-review.md`**, trackable through `.gitignore:150`
  (`!docs/*-review.md`), to be committed the moment it lands and BEFORE it is read for action.
  🔑 **The commit it reads is `92195eb5f037a90ba881cb6467b336d5fbe7db1a`**, so its citations resolve
  with `git show 92195eb5:<path>` rather than against the working copy, which peers keep moving.
  ⚠️ **It was told to read the WORKING COPY rather than `git show`, and that is deliberate**: the
  Bash tool has been returning empty output in this session, and a leg that cannot run `git` would
  otherwise present as a flake. The premise was measured first, so the substitution is safe: with
  eight peer commits landed since `92195eb5`, `git diff --name-only 92195eb5 HEAD` over all 19 files
  plus both document inputs printed NOTHING, because the peer sprint lives in `features/chart/` and
  `features/intel/` and does not touch `features/heatmap/`.
  🔑 **The scope it was given:** the 16 fix commits of sets A to E, named individually with their
  set and their finding numbers, over 19 files (all of `features/heatmap/` touched by the sets, plus
  `frontend/scripts/headless-heatmap.mjs`). Five axes: does each accepted finding's fix close the
  mechanism the finding named, did a fix introduce a new defect, are the committed arms load-bearing
  against a defect class the mutation passes did not try, are the REFUTATIONS sound, and what residue
  the fixes left. Three bounds were stated so they cannot come back as findings: client-side tier
  prediction is rejected by design, jsdom has no WebGL2 so "no vitest arm" is not itself a finding
  for GL-dependent behaviour, and DE-42 and DE-43 are recorded decisions rather than gaps.
  🔑 **The one command that says whether it left anything behind:**
  `ls docs/heatmap-mount-fixes-review.md`. If it is absent the leg died before writing, and a
  re-dispatch is a FRESH one rather than a resume, per `tasks/lessons.md`.
  What follows is the record of how the PART 1 leg was launched, which is history now.
  Report path `docs/heatmap-mount-review.md`, already
  trackable and so committed the moment it lands, BEFORE it is read for action. It reads
  **`9e3bc027c171af03b7ac245436b99e484d3b5a17..c3af317c`**, and the prompt tells it to pin every
  read to `git show c3af317c:<path>` rather than to the working copy, which peers keep moving, so
  the line numbers it cites still resolve afterwards. Launched from PowerShell through a batch file
  so the redirection and the stdin prompt survive the quoting:
  `codex exec -m gpt-5.6-sol -c model_reasoning_effort=xhigh -s read-only -o docs\heatmap-mount-review.md - < <scratch>\codex_part1_prompt.txt > <scratch>\codex-part1-transcript.log 2>&1`.
  Confirmed live from the transcript header: `model: gpt-5.6-sol`, `reasoning effort: xhigh`,
  `sandbox: read-only`, `approval: never`.
  **The one command that says whether it left anything behind:** `ls docs/heatmap-mount-review.md`,
  with `<scratch>\codex-exit.txt` carrying the exit code and the transcript log holding the whole
  run if the report is short or missing.
  ⚠️ **The plan's command shape does not exist, and the first launch died on it in seconds:**
  `codex exec review --base <BRANCH>` **cannot be combined with a custom `[PROMPT]`**, which the
  CLI rejects outright with *"the argument '--base <BRANCH>' cannot be used with '[PROMPT]'"*. So
  the `review` subcommand offers a scoped diff OR custom instructions, never both, and on a tree
  where two other sprints are inside the same range, instructions are worth more than the built-in
  diff. The leg therefore runs as a plain `codex exec` whose prompt carries the range and the git
  commands to read it. Both artifacts changed with it: `-o` now writes the report directly, so it
  is the clean final message rather than a stdout capture, and the transcript goes to scratch.
  🔑 **Scope given, since it is the whole of what makes the leg usable.** The range is 161 commits
  over 125 files, and **three** sessions share this tree, so it carries the marker-hover sprint in
  `features/chart` and the bias sprint in `features/intel` in full. The prompt therefore names
  every in-scope file by path in three groups: 22 new files, 9 modified outright, and 5 that this
  work and a peer BOTH touched, where only the named hunk is in scope (`getPlotFrame` and its
  forwarder, the `PlotFrame` interface, the `useChartHeatmap` call with its `heatClient` memo, and
  the `HEAT` button). Everything else is named as another session's and explicitly declared waste
  to report against, while staying readable for context. It also carries the nine measured
  mechanisms the code turns on, the bar-index x axis first, because a reviewer without that one
  reads `heatRegions` as gratuitous.
  ⚠️ **Two deviations from the plan's command shape, both mine (D298).** The plan says to add
  `!docs/heatmap-mount-review.md` to `.gitignore`; **no edit was needed and none was made**, because
  `.gitignore:150` is already `!docs/*-review.md`, verified with `git check-ignore -q` returning
  **1** and a `git add --dry-run` accepting the path. Reading `check-ignore -v` output instead would
  have got this backwards: it PRINTS the negation pattern, so any-output-means-ignored is wrong and
  only the exit code answers. And `-o` writes a second copy of the final message, which the plan
  does not ask for; it costs nothing and covers the case where the stdout capture is progress noise
  rather than the review.
  🔑 **Carry 1.7's boot-lateness finding into the leg's scope explicitly**, since it is the one
  thing part 1 measured and deliberately did not fix, and its root is in `app/providers.tsx`, a
  file no step of part 1 edited.
  🔑 **Part 1's `Dnnn` row carries SIX corrections**, not the plan's five: the four in the plan's
  header, the fifth on the bar-index x axis, and the sixth from 1.5.3, that the fetch `instrument`
  is `facts.contract` and a root symbol fails as an empty reply rather than as an error.
  🔑 **`heatmapDevRoute.test.tsx > arm 1` flakes about 1 in 8 under a whole-directory run**, and it
  did so again in 1.6's full-suite run before passing alone. Treat a lone failure there as suspect
  and re-run the file by itself before scoring it as a kill. 1.6's mutation pass avoided it by
  scoping to the three files its arms live in.
  🔑 **Before touching `ChartPage.tsx` or any other peer file, `git status --porcelain -- <file>`
  must print NOTHING**, and the commit follows within minutes, because `--only` carries a peer's
  uncommitted hunks in the same path.
  🔑 **The 1.5.1 pass leaves one lesson for every later mutation set here:** four of its seven
  anchors matched `hitContext` as well as the method under test, because the two compose the same
  geometry from the same calls. Anchor on a neighbouring line and make the runner REPORT a
  non-unique anchor rather than matching greedily, or a kill gets scored against the wrong function.
  ⚠️ **The consequence 1.6 has to state rather than hide:** at any tier above 50 ms the live 50 ms
  columns cannot share the ring with the history, so the right edge lags by up to one bucket. At
  tier 1 s that is a second; at tier 256 s it is four minutes. Decide it against the viewport the
  mount actually uses and write the answer down. The refined plan's answer, to be confirmed at the
  live look: the same-bucket overwrite makes the newest bucket a running snapshot, so the edge is
  live at every tier while the live column flows and freezes with the candles when it does not.
  🔑 **Follow the shape that has now worked three times**: the arithmetic goes in a CPU module with
  a staged red that ships today's behaviour, the engine publishes it the way `view` and `priceView`
  do, and the headless gate reads pixels for anything the shader decides. A red that fails on a
  missing import demonstrates nothing.
  ✅ **THE FABLE REFINEMENT IS DONE**, on 2026-08-28. `~/.claude/plans/moonlit-purring-bee.md` now
  names, for every remaining step, its files, identifiers, staged-red bodies, arms with fixture
  values and a numbered mutation set (M1 to M45), so the mutation-set stop point is lifted for 1.4b
  to 1.7. It re-cut 1.5 into three sub-steps (1.5.1 the `getPlotFrame` seam, 1.5.2 regions in the
  engine, 1.5.3 the mount hook) and added a FIFTH correction for part 1's row: **the chart's x axis
  is bar-index based while the heatmap is time-linear**, so one linear window drifts by the width of
  every closed-hours gap (about 60 px after the CME break at the default view). The design is
  bar-run regions, one linear window per run. Three measurements it turns on: the shader maps x
  through `gl_FragCoord` (`HeatmapEngine.ts:80`), so per-run drawing needs a `uOriginX` uniform; a
  backwards column WIPES the ring (`ring.ts:118`), so the engine gets `clear()` and a drop guard;
  and `instrument` resolves server-side through `get_product_for_symbol` (`repository.py:134-141`).
  ⚠️ **Every step from here is EXECUTED ON OPUS AT HIGH** (operator ruling 2026-08-28). Two stop
  points remain inside the implementation: 1.5.2's shader edit and 1.5.3's `ChartPage` wiring, since
  jsdom has no WebGL2 and nothing but the headless gate and reasoning reaches either. **Both are now
  spent and the session is back at `high`**; 1.6 and 1.7 carry no stop point of their own.
  ⚠️ **And a THIRD, ruled 2026-08-28: BOTH ENDS OF EVERY REVIEW LEG.** Stop and ask for `max`
  BEFORE the leg is launched, because a prompt written at `high` is spent the moment it goes out;
  compose and launch at `max`; adjudicate the findings and PLAN the fixes at `max`; drop to `high`
  to implement them; then a dispatched **Fable leg at `xhigh`** reviews those fixes into its own
  report file, and `high` implements anything further. Step 6 runs once per section, which is my
  recommendation and not the operator's instruction (D298). Nothing here can raise its own effort,
  so the halt is hard and the ask is explicit.
  1.6 and 1.7 are both closed, so the next thing is the third stop point, and it is the review leg
  rather than an edit.
  🔑 **A second lesson for every later mutation set here, from 1.5.2, and it is about the ASSERTION
  rather than the anchor:** M22b survived on an arm that could not see the guard it was written for,
  because the browser was doing the guard's job for it between frames. A survivor is a negative
  result, so before calling one equivalent, ask what ELSE could be producing the passing state.
  🔑 **Do not delete the `columnCount` and `tsAt` accessors while wiring**: `HeatmapDevPage` reads
  both, and the dev route is what the headless gate drives.
  🔑 **Two facts that decide whether 1.5 is safe, both already measured:** `ChartEngine.ts:997` is a
  bare `clearRect` and never fills a background, so `#cv` is transparent and a canvas inserted
  before it shows through with no change to the chart's draw; and `heatmapLayout.contract.test.ts`
  pins in three arms that the engine creates its OWN canvas and must never adopt one, so follow
  `HeatmapDevPage.tsx` and append `engine.canvas` to the host.
  ⚠️ **A peer session owns `ChartEngine.ts`, `ChartEngine.test.ts`, `cardPlacement.ts`,
  `chartPerf.test.tsx` and `useOverlayData.ts`** for the marker-hover sprint. Part 1 touches
  `frontend/src/features/heatmap/` plus a mount point in `ChartPage.tsx`, which is clear of all
  five. Expect their in-flight red arms to show in a full `vitest run`; diagnose before claiming one.
  Then the live look, which is the gate the operator set, then the zone lines under DE-42.
  ⚠️ **Do NOT edit `config/templates/es-draft.yaml` on its own** if item 2 is ever revisited: the
  mount is live, the running process is already cached, and the guard at `construction.py:207`
  raises at the next restart if the template moves without it.
- **DECIDED:**
  - **Review routing for the rest of item 5.** Operator ruling 2026-08-28, in the words *"not now but
    when we are implementing thats the setup"*, on a table I recommended and then corrected when the
    operator asked whether I had kept in mind that the implementer in the main session is Opus. I had
    not carried it to every row: I routed the part 1 close to a single `opus-phase-reviewer` leg,
    which is the same family as the implementer and, at xhigh against a session set to max, a lower
    effort as well. It takes effect at implementation, not now, and D298 binds: this is a
    recommendation the operator took, not a decision the operator made.

    | section | leg | depth | what it is buying |
    |---|---|---|---|
    | 1.4b | none | | mutation reaches all of it; a review here is wall clock against a collapsed find rate |
    | part 1 close, 1.5 to 1.7 | **Codex**, one | deep | jsdom has no WebGL2, so the mount is where coverage runs out. `exec review --base` is built for a range |
    | the live look | the operator | | not a model question |
    | part 2 close, 2a to 2d, plus the deploy | **Fable**, one | deep | a small dense diff changing what the trader reads. Precision, where volume is noise |

    🔑 **The rule the table encodes, which outlives this sprint: while the implementer is Opus, a
    SINGLE-leg review is never Opus.** A lone leg's whole job is to be differently wrong, and fresh
    context fixes anchoring rather than a blind spot the family shares. Opus stays legitimate as the
    RECALL leg of a multi-leg council, because there the independence comes from the other leg; that
    is why the 2026-08-20 council composition survives on the live trading path.

    ⚠️ **Two rows fewer than the version committed at `88ba4390`, and the difference is a second
    operator ruling rather than a correction of mine.** That table gave 2a and 2b their own Fable leg
    and closed on a two-model council. The operator ruled a SINGLE leg sufficient, on the mechanism
    that Codex findings are adjudicated by Opus here, so the adjudication supplies the second model
    and a second finding leg is redundant. They also ruled for DEPTH, *"especially if its one review
    at the end of a section"*. Both fold the same way: reviews collapse onto section ends and each
    one runs deeper.

    ⚠️ **What a single leg actually costs, stated because the table hides it.** Adjudication is
    PRECISION and not recall. Rejecting a false positive needs only a re-read of the code; finding
    what the leg missed needs someone who did not write it, and the adjudicator here is the author.
    So the recall of a single-leg review IS the leg's recall, and the only levers on it are depth and
    scoping. That is why the depth column exists, and why leaving it blank was the defect in the
    first table: with one leg, depth is the sole remaining lever and it was the one variable I never
    specified. The cadence was my recommendation; the depth was the operator's.

    ⚠️ **The depth lever is `-c model_reasoning_effort=<value>` and THE VALID VALUES ARE UNVERIFIED.**
    A probe with a bogus value hung reading stdin and exited 255 before rejecting or accepting it, so
    nothing was learned. Settle it on the first real dispatch rather than asserting a token here.
    `codex exec review` is a purpose-built subcommand taking `--uncommitted`, `--base <BRANCH>` and
    `--commit <SHA>`, which fits a section close better than a hand-rolled prompt does.

    ⚠️ **A PEER COMMIT ABSORBED THIS RULING, and it is a shape of the shared-tree hazard that had
    not been seen before.** The corrected entry was written to `tasks/operator-rulings.md` and then
    committed path-scoped alongside this file. Git committed ONE file: the ruling was already in
    `ec9481f5`, *"config(episodes): arm emission on es and nq"*, an unrelated peer commit from
    14:41+02:00 that carried 80 insertions on `tasks/operator-rulings.md` on its way past. Nothing
    was lost and nothing conflicted, which is exactly the problem.
    🔑 **The known hazard was a CONFLICT on the shared index; this is SILENT ABSORPTION, which has no
    symptom at all.** The peer's commit was not path-scoped, so it swept an edit made seconds earlier
    by another session and attributed a review-routing ruling to a commit about arming ES and NQ
    emission. The tell is the only one available: **`git commit --only` reporting fewer files than
    you named**, which reads as a no-op and is not one. Check the count, and when it is short run
    `git log --oneline -S "<a phrase you just wrote>" -- <path>` to find out who took it. Do not
    re-apply the edit on the assumption it was dropped.
    ⚠️ **Route facts measured 2026-08-28 before the table was offered, and they change the
    mechanism.** The Bash tool is dead in this session: `echo` printed nothing. So
    `codex:codex-rescue`, which declares Bash alone, is unusable here and would fail looking like a
    flake; `codex` 0.144.1 is on PATH from PowerShell and that is the working route. All three
    `opus-*` reviewer definitions also declare Bash rather than PowerShell, so they can read a diff
    but probably cannot run a command. Unverified for subagents; have the first dispatch echo.
  - Items 2, 3, and 4 all go ahead. The operator went with the recommendations I made on each, in
    the message *"lets run it"*, with a deadline of 23:00 local which is also the next deployment.
    Ratifying is not authoring: these stay my recommendations and my responsibility (D298).
  - The VP `min_occupied_bins` floor STAYS. It is correctly scoped on the backend and the defect is
    entirely client-side. Do not re-litigate the floor.
  - Reaction flags are anchored correctly. `lvl.price_zone` is the right price for an event about a
    level. The defect is which TRANSITIONS draw, not where they draw.
  - Absorption `price_level` is always a real print. Only the x position is in question, and the
    current convention is defensible, so it is the operator's call rather than a bug.
  - Item 3 shipped as option (c), the whitelist, which is what the ratification covered. The
    predicate is `drawsReactionPin` in `overlays/data.ts`, keyed on `state` and `outcome` only,
    because `prev_state` does not survive persistence and the two producers would otherwise
    disagree about the same reaction.
  - Item 2 was re-scoped mid-task and IS applied. It is a locked product parameter, so the template
    and `construction.py` had to move together behind a rebuild. My "no rebuild, no deploy" was wrong
    and the correction is mine, not the operator's (D298). The rebuild ran at 22:24Z and the
    verification below reads 300 from inside the container.
- **OPEN:**
  - ~~Item 2: 300 or 400.~~ Closed at **300**. Shipped, and live in production.
  - Item 1: whether to draw absorption at `last_trade_time` instead of the adjudication time.
    Operator's, because the product is a visual convention a human reads.
  - **The session that did item 5 was CLOSED on 2026-08-31 at 13:0xZ. It ended deliberately rather
    than by an interruption, and the fix set is committed but unshipped.** Operator, verbatim: *"looks like work
    in this session is done, I will close it now and reopen it if the heatmap is still buggy or when
    we need to extend it to the other products"*. So there are exactly two reopen triggers, and
    neither is a schedule: **the heatmap still misbehaving after the peer's deploy carries the fix
    set**, or **extending it to ES and NQ**.
    🔑 **The trap a cold reader walks into here is that NOTHING IS RUNNING and nothing is waiting on
    a timer.** The fix set is at `1effc253` and behind it, and the deploy that ships it is the PEER
    session's (ruling of 2026-08-31, recorded in `tasks/operator-rulings.md` and in D480's
    blast-radius cell). Measured at close, both landing stamps still read 2026-08-27: the bundle
    `frontend/dist/index.html` at `22:24:33Z` and `booksmart-caddy-1` at `22:25:20Z`. Both moving is
    the deploy having landed; that is the whole of the tell, and it is in `NEXT` as well.
  - **Item 5's own remaining work is unchanged by the close and is NOT reopen-triggered**: the live
    look re-taken after the peer's deploy, then 2a (DE-42, the liquidity-zone LINES) and 2d. DE-42
    stays OPEN in `docs/work-inventory.md` with the RE-look as its gate, so that row is the record
    that survives this file.
  - **Extending to ES and NQ is unscoped and unmeasured.** Nothing in item 5 chose GC; the mount
    binds whatever `active` is. What is NOT known is whether the store carries the other two
    products' columns at the tiers the chart asks for, which is a server-side question and the
    first thing to measure when that trigger fires. Do not assume the client is the work.

## Item 5: the heatmap mount, then the liquidity removal

Scope settled 2026-08-28 over four operator exchanges, after I mis-scoped it twice. The plan is at
`~/.claude/plans/moonlit-purring-bee.md`; what belongs here is the ruling and the ordering.

**Ordering, and it is load-bearing.** Mount the heatmap, look at it live behind real candles, then
remove. The heatmap is undeployed, opt-in, reads a store whose live tail is 120 seconds and whose
history has known gaps, and it **failed** its own S4 bar (42.7 to 49.3 ms worst against 33 ms,
accepted as failed under D442). Removing the lines in the same change would leave the chart strictly
worse than today in every state where the heatmap is off or empty. The operator went with this
ordering on my recommendation; ratifying is not authoring (D298).

**What goes, and what stays.**

| surface | verdict | source |
|---|---|---|
| Liquidity-zone lines (brightness, thickness, heatline) | remove | operator, explicit |
| Liquidity-zone chips (`86%`, `86% · 234`) | remove | operator, explicit |
| `+RESTING` suffix on a merged level's chip | remove | a resting-order label |
| The ruled 90 px resting-order column | **stays** | *"we have a resting order column for this"* |
| `cob` overlay default | flip to on | operator answer, 2026-08-28 |
| Liquidity stack/pull markers (`lqm` triangles) | **stays** | *"these are markers not lables, we are only talking about labels here"* |
| Structural lines and chips, GEX, zero-gamma, the labels column, D343 | **stays** | not in scope |

**Two measurements that shaped it.** "High resting orders" (COB) draws no lines and no labels at
all; G7 moved it entirely into the ruled column (`cob.ts:8-10`), so the resting-order lines and
labels on the plot are the liquidity-zone ones. And `drawRestingBand` reads `levels.cob` and nothing
else (`restingBand.ts:165-173`) while `defaultOverlayFlags()` has `cob: false`, so that column is
ruled and empty on a default chart and resting size reaches the trader only through the zone lines
about to go. Hence the default flip.

**A regression the removal creates, and the fix.** A COB block within epsilon ticks of a key level
merges into it and is then skipped from the column (`cob.ts:34`, `keyLevels.ts:210`), its only trace
the `+RESTING` suffix. Remove the chips and the block disappears twice over. So the merge
suppression is undone in the same change. Coding call, taken.

**A consequence stated rather than hidden.** The naked annotation (` · NAKED`, `keyLevels.ts:218`)
is text-only with no other surface, so on a liquidity zone it goes with the chip. Direct consequence
of the removal, not a defect.

## The question this started from

Operator, verbatim: *"absorption squares, levels reactions flags sometimes happen where price never
touched, this doesnt make sense to me. isnt absorption and reactions happenning at the current
price?"* and, separately, that the resting-order column *"isn't showing much"* and the volume-profile
column *"is taking long to display"*.

The operator corrected the framing once and the correction is recorded here because it changed the
work: *"I was asking you to investigate not saying that the positioning was wrong"*. Everything below
is a measurement or a file read, labelled as such. Where I formed an opinion it is marked as one.

---

## Item 1: absorption squares

**The price was never wrong.** `detector.py:163-166` enters on `on_trade` and rounds `trade.price` to
the tick grid, so `candidate.price` - which becomes `price_level` at `:504` - is always a price that
actually printed.

**The x position is the adjudication time, not the absorption window.** The event is stamped
`timestamp=ts` at `:503`, where `ts` is the timestamp of whichever trade resolved the candidate.
`_scan_impact`'s own docstring at `:303` states the rule: *"IMPACT/REJECTED check across ALL pending
candidates (any trade price)."* So a candidate at price P is resolved by a trade at some other price,
at a later time, and the square is drawn at that later time.

`first_trade_time` and `last_trade_time` are on the Python event (`:509-510`) and are **not on the
wire**: `frontend/src/types/events.ts:151-165` declares `price_level`, `timestamp` and
`time_window_ms` and neither trade time.

**Verdict.** Mechanism, read from the tree. The square sits at a real traded price and at the moment
the absorption was *adjudicated*. Whether that is the right moment to draw is a product convention,
not a defect, so it is the operator's call. The plumbing to change it is two wire fields.

## Item 2: the resting-order column

**A real defect, and ES only.** Measured over 24h against each product's own `block_min_size`:

| product | `block_min_size` | levels seen | p50 | p90 | max | pass the filter |
|---|---|---|---|---|---|---|
| **ES** | **2000** | 5,911 | 344 | 713 | 2,758 | **19 (0.3%)** |
| GC | 20 | 11,442 | 33 | 139 | 303 | 6,790 (59%) |
| NQ | 50 | 8,254 | 39 | 227 | 533 | 3,683 (45%) |

GC and NQ threshold just under their own medians, which is what a size filter is for. ES's threshold
sits **above its own p90 and near its 24h maximum**, so it admits almost nothing. The
scale-equivalent value for ES is near 300.

**Caveat, stated because it bounds the claim.** `avg_volume` on `liquidity_key_levels` is a proxy for
the COB block that `cob.py:108` actually filters, not literally the same object. The ratio between
products is the finding; the absolute number to set wants one confirming read against the COB path.

### The confirming read, done

`cob.py:108` gates on `size`, the instantaneous resting size at a price level. `max_volume` is the
peak resting size seen in the zone over the window, so it is a much closer proxy than `avg_volume`
and it brackets the gate from above. Seven days, `public.liquidity_key_levels`:

| product | `block_min_size` | n | peak p50 | peak p90 | peak p99 | peak max | avg p90 |
|---|---|---|---|---|---|---|---|
| **ES** | **2000** | 30,307 | 396 | 1,027 | **1,850** | 3,589 | 644 |
| GC | 20 | 60,071 | 84 | 208 | 435 | 725 | 129 |
| NQ | 50 | 44,969 | 69 | 360 | 754 | 1,016 | 205 |

The direction holds under the closer proxy and gets worse, not better: ES's threshold sits **above
its own p99**, while GC's and NQ's sit below their own medians. Both proxies agree, which is the
point of running the second one. In-family for ES is 300 to 400.

### Stop: this is not the config-only change I said it was

**My recommendation said "one config value, no rebuild, no deploy". That was wrong, and the error is
mine to correct (D298).** `block_min_size` is a LOCKED product parameter.
`signals/construction.py:94` holds ES at 2000, and `:207` raises `ConstructionConfigError` on any
disagreement with the template, deliberately, so that construction can never silently run on GC
defaults. `main.py:3145` feeds the template's value straight into that check.

**So editing the template alone is the 2026-08-14 incident shape exactly.** `config/` is a live bind
mount, confirmed today on `booksmart-booksmart-es-1`
(`...\config -> /app/config`), so the edit lands inside the running container
immediately, the already-running ES process keeps its cached value and looks fine, and the **next
restart raises at startup**. A watchdog container runs here.

**Two further reasons it is not mine to apply alone.** It makes the system more active on ES: a
lower floor qualifies more levels as blocks (`cob.py:108`, `clustering.py:489`), which feeds more
construction candidates (`construction.py:1314`) and lowers the strong-block bar
(`tiering.py:161`, `block_min_size * multiple`). And it touches the live signal path, so it wants a
rebuild and a deploy rather than a mount edit.

**Finished but unapplied. The whole change, so the decision is one word:**

| # | file | change |
|---|---|---|
| 1 | `config/templates/es-draft.yaml:65,173,178` | `2000` to the chosen value, all three sites |
| 2 | `src/booksmart/signals/construction.py:94` | `LOCKED_PRODUCT_PARAMS["ES"]["block_min_size"]` to match |
| 3 | `tests/signals/test_signal_construction.py:650-651,857` | the pinned 2000 |
| 4 | `tests/signals/test_value_area_fade_candidates.py:59` | same |
| 5 | `tests/ai/test_context_engine_excursion_onset.py:42,513` | same |
| 6 | `tests/test_wp10_fix_b_esnq.py:246` | asserts the heatmap's COB config carries 2000 |
| 7 | `tasks/fuzz_eviction.py:197` | same constant, not a gate |

Then a rebuild and `scripts/deploy.ps1`, because the guard compares the template against the value
compiled into the image and the two must move together. Nothing here is started; the tree is clean
of it.

**What is still genuinely open is the number, not the direction.** 300 puts ES just under its own
peak-size median, which is where GC and NQ sit. 400 is the same position measured against the
average-size proxy. The measurement cannot choose between them, and the choice changes how many
signals ES offers a trader, so it is the operator's.

**Verdict.** Coding call, mine to take under the autonomous-bug-fix rule. Not yet applied.

## Item 3: level-reaction flags

**The state machine is driven by the ORDER BOOK, not by trades.** `_book_step` (`level_reaction.py:412`)
is reached from `on_book`, and every transition is evaluated against the book's `mid`. A flag can
therefore fire with no trade at that level at all. The operator's *"price never touched"* is literal
rather than approximate.

**Every transition emits.** `_enter` (`:1024-1066`) is the sole state mutator and publishes a
`LevelReactionEvent` at all fourteen of its call sites, with `price=lvl.price_zone` (`:1050`),
`timestamp=datetime.now(timezone.utc)` (`:1049`), and `distance_ticks` computed at `:1044` and set at
`:1059`.

**Four of those transitions are not interactions:**

| site | transition | what it means |
|---|---|---|
| `:429` | TRACKING to APPROACH | mid came within `approach` ticks. Never touched |
| `:456` | APPROACH to TRACKING | mid left again without ever testing |
| `:468` | TEST to TRACKING | the test fizzled, price walked away |
| `:481` | REVERSAL_WATCH to TRACKING | the watch fizzled |

The last two are the housekeeping exits the operator asked about. The code comments at `:463-466` and
`:475-479` say why they exist: without them a level *"sticks in TEST forever and never clears"*. They
are deliberate and correct. **I earlier called them uninformative and that was wrong** - a transition
existing for a housekeeping reason is not evidence it carries no information.

**The frontend discards the field that would separate these.** `useOverlayData.ts:467-478` reads
`level_price`, `ts` and `naked`, and never reads `ev.state` or `ev.prev_state`, both of which are
already on the wire (`types/events.ts:414-425`). So all fourteen transitions draw an identical pin.

**Partial mitigation already in place.** `sameReaction` (`overlays/data.ts:318-327`) collapses pins on
rounded price plus `|dts| <= 5s`. The residual case is a slow sequence: approach at T, test at T+30s,
abandon at T+90s is three pins, none deduped.

**Recommendation, and it is an opinion.** Option (c), shaped as a **whitelist**: draw only TEST entry
(`_begin_test`, `:836`), REVERSAL_WATCH entry, BREAK_TEST entry, and any terminal carrying a
`scenario` (S1-S6). A whitelist rather than a blacklist so a state added later defaults to silent.
Cost is one filter in `useOverlayData.ts`; no wire change, no Python, no rebuild, no deploy.

Rejected: (a) drawing at `mid` relocates the mark to a price where nothing happened either, and needs
`mid` on the wire. (b) dimming by `distance_ticks` still draws a mark for a non-event, and needs a
wire field.

**Implementation trap.** The `naked` map is written at `:471`, BEFORE the ring push at `:476`.
Suppressing the whole handler stops naked-level shading updating. The filter goes on the ring push
only.

### What actually shipped

`drawsReactionPin(state, outcome)` in `overlays/data.ts`, next to `sameReaction`, called by both
producers of the ring: the live handler in `useOverlayData.ts` and `applyReactions` in
`overlays/hydrate.ts`. No wire change, no Python, no rebuild.

**The recommendation named `scenario` and the wire field is `outcome`.** They are the same value:
`serializers.py:717` is `"outcome": event.scenario`, non-null exactly on the terminals, so the
predicate admits all six without enumerating them and a seventh added later still draws.

**One thing the recommendation did not account for, and it changed the design.** `prev_state` is on
the live wire but is NOT persisted (`history_api.py:411-413`), so a filter keyed on it would have
drawn a reaction live and dropped the same reaction on reload. The predicate therefore reads `state`
and `outcome` only, which are the two fields both paths carry.

| file | change |
|---|---|
| `overlays/data.ts` | `drawsReactionPin` plus the three-state whitelist |
| `useOverlayData.ts` | ring push gated; naked write left unconditional above it; probe gains `naked` |
| `overlays/hydrate.ts` | same gate on `incoming.push`, plus a `touched` flag so a housekeeping-only page still reports the shading change |
| `useOverlayData.hydrate.test.tsx` | six tests; five fixtures gained a `state`, since they pin dedup and now need a drawable one |
| `overlays/hydrate.test.ts` | the isolating test for `touched` |

Mutation record. Six applied, six killed, and the sixth needed a test written for it.

| # | mutant | killed by |
|---|---|---|
| 1 | live filter removed | the three live housekeeping tests, and NOT the hydrate one |
| 2 | hydrate filter removed | the hydrate test alone, which is the disjointness that proves both producers are pinned |
| 3 | whitelist inverted into a blacklist | the unknown-state test |
| 4 | terminal admission dropped | the terminal test, so that control is load-bearing |
| 5 | naked write moved inside the filter | the APPROACH test's naked assertion, which is the trap above |
| 6 | `touched` replaced by a bare false | SURVIVED the first pass |

Mutant 6 survived because `__overlayProbe` reads the naked map directly and so cannot see a missing
redraw. It ran, and the arm was on the line, so it was a coverage gap rather than an equivalent
mutant: a page of purely housekeeping rows dresses the shading and reports no change, and the caller
ORs that flag across domains to decide whether to redraw, so the shading sits in the data with
nothing on screen. Pinned in `overlays/hydrate.test.ts`, which calls the entry point directly.

## Item 4: the volume-profile column

**Root cause found, and it is client-side.** The two layers are working against each other:

| layer | bars (`price_buckets`) | value area (`poc`/`vah`/`val`) |
|---|---|---|
| tracker | ungated, *"a sum per bin is honest at any bin count"* (`tracker.py:304-306`) | withheld below `min_occupied_bins` (`:359-363`) |
| serializer | on the wire (`serializers.py:749`) | null |
| **frontend** | **discarded together with the band** (`useOverlayData.ts:402-412`) | - |

`useOverlayData.ts:402-412` sets `data.vp = null` and returns whenever any of `poc`, `vah`, `val`,
`session_high` or `session_low` is null. `bins` is only assigned at `:421`, inside the branch that
runs when all five are present. So the bars are invisible for exactly as long as the value area is
withheld, which on GC is the first ~22 bars of tape.

**The clearing is not gratuitous and the comment says why** (`:403-408`): an early `return` left the
PREVIOUS session's band drawn across the gap, which was a genuine wrong-session bug. The fix was
right about the band and took the bars with it.

**Things ruled out, each by a read rather than by reasoning:**

- Not the 30s cadence. `main.py:5601-5611` has `await asyncio.sleep(30)` at the END of the loop, so
  the first publish is immediate.
- Not a missing replay on connect. `server.py:384` keeps a `_latest_events` cache, `:700` sends it on
  connect, and `:1107` names VOLUME_PROFILE explicitly.
- Not the backend floor. See the table above.

**Two stale details in that same comment**, worth correcting when the code is touched and not worth a
commit on their own: it cites `tracker.py:267` for the floor, which is now `:359`; and it describes GC
as *"eight $2 bins"* where GC is `min_occupied_bins: 16` at `cluster_ticks: 10` = $1.00/bin. Both give
$16 of range, so the conclusion stands and only the decomposition is wrong.

### Fix plan, delivered

The band and the bins have different availability, so the type should say so. `composeVpBand`
(`compose.ts:103-118`) currently folds both into one `VpBandSpec`, which is why this is a type change
and not a one-line edit.

- **VP1.** Failing test first, committed alone. In `useOverlayData.hydrate.test.tsx`, emit a
  VOLUME_PROFILE frame with `poc`/`vah`/`val` null, `session_high`/`session_low` numeric and
  `price_buckets` populated, then assert `probe()?.vpBins.length` is non-zero. The probe seam already
  exists at `useOverlayData.ts:726`. This must go red on the current code.
- **VP2.** Widen `VpLive.poc`/`vah`/`val` to `number | null` (`overlays/data.ts:41-43`).
- **VP3.** Widen `VpBandSpec` the same way and stop `composeVpBand` returning null for a
  band-less-but-binned profile. Keep the `vp.bins.length === 0` guard; that one is correct.
- **VP4.** `profileBand.ts` skips the three level lines when their price is null, and draws the bars
  regardless.
- **VP5.** `useOverlayData.ts:402-412` clears the BAND and keeps the bins, instead of clearing the
  frame. The wrong-session symptom the original fix closed must stay closed: assert it.

`hydrate.ts` is the second producer of the same field and needs checking in VP2, not a separate step.

**Blast radius.** Frontend only. No Python, no wire change, no migration, nothing under `config/`,
`skills/` or `.env.prod`, no container, no image rebuild. It reaches production only through
`scripts/deploy.ps1`; a bare `npm run build` publishes to the live TLS edge and must not be run.

**Collision warning.** The other session's marker-hover sprint (MH1-MH9, D453) claims
`overlays/data.ts` among its files. VP2 edits that file. Coordinate before starting, or sequence
after MH lands.

### What actually shipped

VP1 to VP5 as specced, plus **two consumers the spec missed and the typechecker found**. Widening
`VpLive` broke six call sites in two files, which is the argument for putting the nullability in the
type rather than guarding at each reader.

| file | change | origin |
|---|---|---|
| `overlays/data.ts` | `VpLive.poc/vah/val` to `number \| null` | VP2 |
| `engine/types.ts` | `VpBandSpec` widened the same way | VP3 |
| `engine/profileBand.ts` | `strong` reads false with no band; each tag skipped on a null level | VP4 |
| `useOverlayData.ts` | the frame is gated on the session extremes alone | VP5 |
| `overlays/hydrate.ts` | the same split, as the second producer of `data.vp` | spec footnote |
| `overlays/keyLevels.ts` | the value-area trio is skipped; HOD and LOD stay | found by `tsc` |
| `overlays/vpProfile.ts` | `ClientVp` narrows the return type | found by `tsc` |

`compose.ts` needed **no** edit. `composeVpBand` already returned non-null whenever the profile had
bins, and its `vp.bins.length === 0` guard is correct as written.

`computeClientVp` got a narrower return type instead of null guards at its call sites, because it
returns null for the WHOLE profile when the value area fails (`vpProfile.ts:177`). A client profile
therefore never carries a withheld band, which is a different invariant from the wire frame's, and
the type now says so rather than forcing two unreachable branches into `historyLevels.ts`.

**Mutation record**, per `pin-the-defect`. Six applied, six killed, each reverted with `Edit` rather
than `git checkout`, because the fix was still uncommitted and a checkout would have deleted it.

| # | mutant | killed by |
|---|---|---|
| 1 | live guard restored to the five-way check | VP1's bars test **and** the floor test |
| 2 | hydrate guard restored to the five-way check | the new stored-row test only |
| 3 | withheld band falls back to the previous frame's levels | the floor test's null assertions |
| 4 | every bin `strong` when the band is null | the new profileBand test |
| 5 | tags drawn at `lo` when the level is null | the new profileBand test, three phantom tags |
| 6 | value-area lines pushed at price 0 | the new keyLevels test |

Mutants 1 and 2 killed disjoint tests, which is what proves the live and hydrate producers are
pinned independently rather than by one test covering both.

**Mutants 4, 5 and 6 survived on the first pass**, because the render side and the `keyLevels`
consumer had no null-band coverage at all. Mutant 6 was checked for having actually RUN before any
test was written for it, on the rule that a survivor is a negative result and not a pass; three
existing tests do drive `pushVa` with a real band, so the gap was coverage rather than harness. Its
failure output was then exactly the defect it predicts: `{ px: +0, cls: 'sup', d: 'POC' }`, a POC
line drawn at price zero.

---

## What is NOT claimed here

- No runtime measurement was taken of the VP column's actual first-paint time on any product. The
  root cause is read from the tree; the ~22 bars figure is GC's measured median cost to reach the
  occupied-bin floor, which is the floor's cost and not a measured paint latency.
- ES and NQ were not separately measured for the time-to-floor. Their spans are computed from their
  own config and are labelled inference in the item 4 table.
- The candle stream and the trade stream are two independent paths and can disagree. Measured over
  24h on `source='live'`, joined per minute: ES 97 minutes with no bar of 757,418 trades, GC 78 of
  106,777 with 489 prints outside the bar hi/lo, NQ 65 of 414,977 with 0 outside. Real, GC-only for
  the hi/lo case, and far too small to explain what the screenshots show.

---

# PART 1 FIX PLAN, written at max for the high implementer

Adjudication: `docs/heatmap-mount-review.md`, committed at `8c898d92`, 15 accepted of 15 raw. This
section is the executable half. **Every path and identifier below was opened at `max`**, per the
2026-08-28 ruling that a fix plan verifies against the tree rather than copying the review report;
the five test files the leg cites all exist and are named with their real paths.

**How to read this.** Each fix names its file, the identifier to anchor on, the change, the red arm
that must fail first, and the mutants. Where a call was open, it is taken here with its reason, so
nothing below needs a design decision at `high`. One step is marked VERIFY: it names the one command
whose answer picks between two branches, and both branches are written out.

**Order is A, B, C, D, E and it is not arbitrary.** A is the blocker set and it is what makes the
feature fetch at all, so every later manual check depends on it landing first.

**Discipline, unchanged from part 1.** Red committed alone, then green, then each listed mutant
applied one at a time, killed, reverted, and reported here with the arm that killed it. A survivor is
a negative result: prove it ran before calling it equivalent.

## SET A - the fetch loop. Findings 1, 4, 5, 6. ONE commit set.

🔑 **These four land together or not at all, and this is the single most important sentence in the
plan.** Today finding 1 starves the debounce so nothing is ever fetched, which makes 4 and 6 latent.
Fix 1 alone and both wake up: 4 leaves `fetchPolicy.ts:30` permanently unsatisfiable at live, 6 does
the same for any span between 2,160 and 2,400 columns at the chosen tier, and because the request
value is unchanged in both cases the repaired timer fires, resolves, and immediately qualifies again.
That converts a dead loop into a 250 ms refetch against production. **Do not split this set.**

### A1 Do not rearm the debounce for a request already armed (finding 1, BLOCKER)

`frontend/src/features/heatmap/chart/useChartHeatmap.ts`, `scheduleFetch`. Before writing `pending`,
return early when a timer is already armed for the identical job:

```ts
if (debounce !== null && pending !== null &&
    pending.req.fromMs === req.fromMs && pending.req.toMs === req.toMs &&
    pending.plotW === plotW) {
  return;
}
```

`onDebounce` sets `debounce = null` before it fires, so a window that is still genuinely uncovered
rearms on the next frame. Nothing else in the function changes; `pending` is deliberately still not
cleared after a fetch, because `fetchOnce`'s `finally` compares against it by identity.

**Red arm**, new, in `chart/useChartHeatmap.test.tsx`: `keeps fetching while frames keep coming` -
drive frames continuously across the debounce window (a frame every 16 ms of fake time for 400 ms)
and assert exactly one request. It fails today with zero. **This arm is the whole finding**: the
existing arm at `useChartHeatmap.test.tsx:424` passes only because it stops generating frames before
advancing the clock, so it omits the production frame clock. Leave that arm alone and add this one
beside it.

**Mutants:** M46 delete the guard (the new arm); M47 compare `fromMs` only, leaving `toMs` out (a
second arm where only `toMs` moves must still refetch); M48 drop the `debounce !== null` conjunct,
which stops a legitimately-needed window from ever rearming after the timer fires.

### A2 Keep the right-edge pad out of the fetch window (finding 4)

`frontend/src/features/heatmap/chart/heatRegions.ts`. The pad is correct for DRAWING and its arms
stay green; it is wrong for fetching, because it asks the server for time that cannot exist yet.

**Call taken:** add one optional field to `HeatRegion`, `padMs`, written at the single site that
applies the pad (`heatRegions.ts:43-47`) and read by `unionWindow`, which subtracts it. Rejected
alternatives and why: a separate `fetchWindow()` duplicates the run walk, and passing the pad in from
the hook puts the pad formula in two files where it will drift.

```ts
export interface HeatRegion { x0: number; x1: number; fromMs: number; toMs: number; padMs?: number }
// in the pad block: last.padMs = pad * tfSec * 1000;
// in unionWindow: toMs: last.toMs - (last.padMs ?? 0)
```

**Red arm**, in `chart/heatRegions.test.ts`: `the union window excludes the right-edge pad` - the
existing `pads the last run to the plot edge` fixture (opens `[0, 300, 600]`, slots 7, plotW 700),
asserting `unionWindow(...)` is `{ fromMs: 0, toMs: 900_000 }` while the region itself still ends at
`2_100_000`. Both halves in the one arm, so a fix that removes the draw pad fails too.

**Mutants:** M49 `unionWindow` ignores `padMs`; M50 the pad block stops setting `padMs`; M51 the pad
is subtracted from the region's own `toMs` as well, which breaks the existing draw arm.

### A3 Derive coverage from the ring, and delete the headroom predicate (findings 5 and 6)

`frontend/src/features/heatmap/chart/fetchPolicy.ts` and `useChartHeatmap.ts`.

**Call taken: 5 and 6 are one fix, and it removes a predicate rather than adding one.** `cov.fromMs`
is written once at `useChartHeatmap.ts:131` and never moves, which is finding 5; `RING_HEADROOM`
exists to approximate the eviction that a real left bound would report, which is finding 6. Derive
the bounds and the approximation is redundant.

- `fetchPolicy.ts`: delete `RING_HEADROOM` and the `:34` return. `needsRefetch` ends at the zoom
  clause with `return false`.
- `useChartHeatmap.ts`: after every ingest, in BOTH the live drain and `fetchOnce`, recompute
  `cov.fromMs` and `cov.toMs` from `engine.tsAt(0)` and `engine.tsAt(engine.columnCount - 1)`.
  `tsAt` returns `NaN` for an unwritten slot, so guard with `Number.isFinite` and leave the previous
  value when it is not. **`spanMs` still comes from the REQUEST** and must not be derived: it is what
  the server picked the tier from, which is the whole point of the zoom clause.

**Why the left rule then covers eviction:** as live ingestion evicts the ring's left edge, the derived
`cov.fromMs` rises above a frozen `req.fromMs`, and `fetchPolicy.ts:29` fires. That is the case the
leg's finding 5 scenario missed and the one that actually bites, a view panned OFF live where every
other predicate compares two constants.

**Red arms**, in `chart/fetchPolicy.test.ts` and `chart/useChartHeatmap.test.tsx`:
- `a span that fits the ring does not refetch itself forever` - cov `{fromMs 0, toMs 2_300_000,
  periodMs 1_000, spanMs 2_300_000}`, req identical, expect `false`. Red today at `true`. Delete the
  two existing headroom arms at `fetchPolicy.test.ts:52` and their control in the same commit: they
  pin the predicate being removed, and leaving them green would mean the deletion did not happen.
- `coverage follows the ring's oldest column` - after a reply, ingest live columns until the ring has
  evicted past the request start, then assert a request for the original window refetches.

**Mutants:** M52 restore the headroom return (the first arm); M53 derive `spanMs` from the ring too
(the zoom arm goes wrong); M54 derive only `toMs` and leave `fromMs` at the request (the eviction
arm); M55 drop the `Number.isFinite` guard and assert a hole does not poison coverage with `NaN`.

## SET B - the time grid. Findings 2 and 8.

### B1 A stored column's ts is a bucket CLOSE (finding 2, promoted to BLOCKER)

`frontend/src/features/heatmap/engine/ring.ts` and `engine/timeWindow.ts`.

**The measurement this rests on:** `src/booksmart/heatmap/sampler.py:385` is "floor, then report the
CLOSE", and both emit sites (`:411`, `:432`) write `(bucket + 1) * period * 1000`. So for bucket `k`
the ts is `(k+1)*period`, and `absIdxOf`'s `Math.floor(ts / periodMs)` returns `k+1`. Every history
column is indexed one bucket late, which draws the whole heatmap one column right of the candles: 64
seconds at the default view, 256 seconds at the 168 h ceiling.

⚠️ **VERIFY BEFORE EDITING, and this is the one open branch in the plan.** The live column reaches the
client over the wire, and D345 puts the store and the wire behind separate paths. Confirm the wire's
convention with one command:

```
grep -n "ts" src/booksmart/heatmap/publisher.py src/booksmart/heatmap/sampler.py | grep -n "bucket"
```

- **If the wire also emits `(bucket + 1) * period`** (expected, since both come from `_accumulate`):
  apply the change below to the shared ingest path, and live and history stay consistent with each
  other while both move one bucket left onto the candles.
- **If the wire emits the bucket START**: apply the change to the HISTORY ingest only, and add an arm
  pinning that a live column and a history column with the same ts land in DIFFERENT slots. Do not
  make them agree; they genuinely disagree and the conversion belongs at the boundary.

**The change.** Add a second exported function beside `absIdxOf`, named for its convention so the two
can never be confused again:

```ts
/** A stored column's ts is its bucket CLOSE, so the bucket it belongs to is one below. */
export function absIdxOfClose(ts: number, periodMs: number = COLUMN_PERIOD_MS): number {
  return Math.ceil(ts / periodMs) - 1;
}
```

`absIdxOf` keeps the START convention and stays in `timeWindow.ts`, where it resolves a window from
bar-open times. `absIdxOfClose` is what indexes an arriving column.

**Second half, same finding:** `resolveTimeWindow` (`timeWindow.ts:94`) computes `windowColumns` from
the duration alone, so a window whose edges are not on the grid drops its last partial bucket. The
leg's own case: `[60s, 180s)` at 64 s touches buckets 0, 1 and 2 but `ceil(120/64) = 2` selects 0 and
1. Replace the duration arithmetic with an explicit last index:

```ts
const windowFirst = absIdxOf(fromMs, periodMs);
const windowLast = Math.ceil(toMs / periodMs) - 1;
const windowColumns = Math.max(0, windowLast - windowFirst + 1);
```

**Red arms:** in `engine/ring.test.ts`, `a bucket close indexes to its own bucket` - `absIdxOfClose(
128_000, 64_000)` is `1`, with `absIdxOf(128_000, 64_000)` asserted as `2` beside it so the two
conventions are pinned against each other. In `engine/timeWindow.test.ts`, `a window off the grid
keeps its last partial bucket` - the `[60s, 180s)` case at 64 s, expecting `windowColumns` 3. ⚠️ The
existing arm at `engine/engineTier.test.ts:79` extends its window a full period past the newest close
and so masks the shift; widen that fixture to end ON the newest close in the same commit, or it will
stay green through the fix and prove nothing.

**Mutants:** M56 `absIdxOfClose` reverts to `floor`; M57 the `- 1` is dropped; M58 `windowLast` uses
`floor`; M59 the ingest path calls `absIdxOf` instead of `absIdxOfClose`.

### B2 A 1D region must end at the next open, not at open plus a day (finding 8)

`frontend/src/features/heatmap/chart/heatRegions.ts:31-36`.

**This nearly refuted and the surviving half is narrow, so do not widen it.** `5M`, `15M`, `1H` and
`4H` all bucket by `floor(epoch / tfSec)` (`features/chart/aggregate.ts:16-25`), so their steps are
exact multiples by construction and the overlap cannot arise. **`1D` is the exception**: it is
`daily_bars` pages plus a developing candle on the house 18:00 ET trade-date anchor
(`aggregate.ts:3-5`, `currentSessionAnchor`), a local-time convention, so a US DST transition puts a
23-hour or 25-hour step between consecutive opens. At 23 hours the region ending at `open + 86400`
overshoots the next open by an hour and the same hour of liquidity is drawn in two candle slots.

**Call taken, and it is simpler than the leg's.** The leg proposes classifying session-anchor
transitions separately, which needs a session calendar in a pure geometry module. Clamp instead:

```ts
const nextOpen = i < opens.length ? opens[i] : null;
toMs: (nextOpen === null ? opens[b] + tfSec : Math.min(opens[b] + tfSec, nextOpen)) * 1000,
```

One line, no timeframe special case, and it is correct for both directions: the 23-hour step clamps
to the next open so nothing overlaps, and the 25-hour step is left as a genuine one-hour gap, which is
right because no bar covers it.

**Red arm**, in `chart/heatRegions.test.ts`: `a short daily step does not overlap the next run` -
opens `[0, 82_800]` at `tfSec 86_400`, slots 2, plotW 200, expecting the first region to end at
`82_800_000` and the second to begin there. A control in the same arm keeps the long step: opens
`[0, 90_000]` must leave the first region ending at `86_400_000`.

**Mutants:** M60 drop the `Math.min`; M61 clamp with `Math.max`; M62 apply the clamp to the last run
too, which would eat the right-edge pad.

## SET C - liveness. Findings 3 and 7.

### C1 Keep live columns that arrive while a fetch is in flight (finding 3)

`useChartHeatmap.ts`. `tick` drains the mailbox every frame at `:190`, including while `inFlight`;
`fetchOnce` then calls `engine.clear()` at `:126` and joins against a mailbox those frames already
emptied at `:129`. Those columns are gone.

**Narrowed from the filing, which matters for the arm.** On the FIRST fetch the loss is by design and
is written down: live columns before the first reply sit on the default 50 ms grid and the reply's
`clear()` is what moves the engine onto the tier grid. The defect is every fetch AFTER that, where a
zoom or a pan drops the live columns arriving during the request and leaves permanent holes.

Add `let fetchTail: HeatmapHistoryColumn[] = [];`, push into it from `tick` when `inFlight`, and in
`fetchOnce` join it after the reply, then clear it. It needs no first-fetch special case: those
columns land in one tier bucket and the newest wins, which is the right answer anyway.

**Red arm:** `live columns arriving during a refetch survive it` - complete one fetch, start a second,
run frames that deliver live columns while it is in flight, resolve, and assert `ingest` receives
them. The existing arm at `useChartHeatmap.test.tsx:530` settles the request without an intervening
frame, so it cannot see this; add beside it.

**Mutants:** M63 never clear `fetchTail`, so columns are re-ingested every fetch; M64 push
unconditionally rather than only when `inFlight`; M65 join `fetchTail` before the history columns.

### C2 The frame-gap detector triggers on ONE period (finding 7)

`useChartHeatmap.ts:185`. `> 2 * engine.columnPeriodMs` misses a pause that crosses two grid
boundaries while being under two periods long: at 64 s, frames at 63 s and 163 s are 100 s apart and
bucket 1 is lost with coverage still believed intact. **Call taken: the threshold is ONE period**,
because any gap longer than a single period can straddle two boundaries.

**Red arm:** `a gap shorter than two periods still invalidates coverage` - the leg's own 63 s / 163 s
case, asserting a refetch. The existing arm at `useChartHeatmap.test.tsx:586` uses a three-period
pause and stays green either way; leave it as the control.

**Mutants:** M66 restore the `2 *`; M67 use `>=` and show the exact-one-period control does not
refetch.

## SET D - engine hardening. Findings 9, 10, 14, 11.

### D1 Bound the region draw loop and drop zero-width regions (finding 9)

`frontend/src/features/heatmap/engine/HeatmapEngine.ts`, the `draw` region loop at `:424`. There is no
bound between one region per discontinuous bar and one `drawArrays` per region, and `:427` can compute
a zero device width. A 1M chart zoomed out over a tape with real holes produces thousands of both.

**Calls taken.** Skip a region whose rounded device width is `<= 0`, before the draw. Cap the count at
`MAX_DRAW_REGIONS = 64`: the plan's own worst case is about seven at 168 h, so 64 is an order of
magnitude of headroom and still bounds a frame. **Past the cap, draw NOTHING and warn once per
mount** rather than drawing the first 64. A partially drawn heatmap is a directional lie about the
part it did not reach, which is the same failure class as the min-size times maxMarks bug, and a blank
pane is at least honest.

**Red arm**, in `engine/regions.test.ts`: `a zero-width region is skipped` and `past the cap nothing is
drawn`, both spying on `drawQuad`. jsdom has no WebGL2, so drive these through the same staged path
the existing region arms use and keep the pixel assertions in the headless gate.

**Mutants:** M68 drop the zero-width skip; M69 raise the cap past the fixture; M70 draw the first 64
instead of none.

### D2 A tick-size mismatch fails closed (finding 10)

`useChartHeatmap.ts:136`. The check runs AFTER `engine.clear()` at `:126` and `engine.ingest()` at
`:129`, so a reply whose rows are in different units is already rendered: facts at `0.25` against a
reply at `0.10` puts a 5,000 price at about 20,000 fact ticks against a texture base near 50,000
server ticks, off-texture, showing a confidently blank pane.

⚠️ **This CHANGES a plan decision rather than repairing a deviation from one, and the row must say
so.** The plan ruled that a mismatch is a server defect, logged and never corrected client-side, and
the code implements exactly that. The rule narrows to **"logged, never corrected, and never
ingested"**: move the comparison above `:126` and return without clearing or ingesting. It is a coding
call and I am taking it.

**Red arm:** `a reply whose tick size disagrees is not ingested` - assert `clear` and `ingest` are
both untouched and the previous window still draws.

**Mutants:** M71 warn but continue; M72 compare with `==` against a string tick size.

### D3 An emptied engine clears the canvas (finding 14)

`HeatmapEngine.ts:387-398`. `draw()` returns at `:389` when `lastAbsIdx === null`, which is the state
`clear()` leaves, so it returns before the resize at `:393-398` and before the `gl.clear` at
`:421-422`. The context is created without `preserveDrawingBuffer`, so what stays on screen is
implementation-defined and on a retaining implementation it is stale liquidity.

Split the guard: keep the `gl === null || disposed || uniforms === null` arm as the early return, then
size and clear the framebuffer, and only then return on `lastAbsIdx === null`.

**Red arm:** in the headless gate `frontend/scripts/headless-heatmap.mjs`, ingest, draw, `clear()`,
draw, and assert `debugSample(y)` reads the clear colour across the row. It cannot be a jsdom arm.

**Mutants:** M73 restore the combined guard; M74 clear without resizing first.

### D4 Query MAX_TEXTURE_SIZE (finding 11, downgraded to MINOR)

`HeatmapEngine.ts`, at context creation. The book texture is `RING_CAPACITY` = 2,400 wide against
WebGL2's guaranteed minimum of 2,048. **Downgraded because the failing device does not exist on this
system**: this dashboard runs in desktop Chrome behind the TLS edge, where the reported limit is 8,192
or higher. Read `gl.getParameter(gl.MAX_TEXTURE_SIZE)` once, and if it is below either `RING_CAPACITY`
or `TEX_ROWS`, log once and leave `draw()` a no-op rather than allocating storage that will be
rejected.

**This is the one item in the plan that may be dropped if the set runs long.** Say so in the close if
it is; do not drop it silently.

## SET E - the rest. Findings 12, 13, 15.

### E1 A wider plot can ask for a finer tier (finding 12, MINOR)

`fetchPolicy.ts`. `Coverage` carries no budget, so widening the window from 300 px to 1,200 px leaves
the same time window covered and the heatmap four times coarser than it could be. Add `maxColumns` to
`Coverage`, record the completed request's budget, and refetch when the new budget exceeds it by more
than half: `export const REFETCH_BUDGET_RATIO = 1.5`. Only widening matters, so the comparison is
one-sided by design. **Do not reimplement `select_tier` client-side to predict the tier** - the plan's
third correction is explicit that tier choice is the server's and the client's only lever is the
budget.

**Red arm:** `a materially wider budget refetches` plus a control at an unchanged budget.
**Mutants:** M75 compare two-sided; M76 ratio at 1.0, which refetches on every pixel of resize.

### E2 Per-run budgets - DEFERRED, and recorded rather than done (finding 13, MINOR)

Fetching `unionWindow` makes the server pick a tier from wall-clock the bar-index chart does not draw:
fifty Friday and fifty Monday 1M bars span a weekend in the request and land at roughly 256 s where
each 500 px run could support about 16 s.

**Call taken: this is deferred with a `DE` row in `docs/work-inventory.md`, not implemented here, and
the reason is that it is a design change rather than a fix.** It needs per-run requests, per-run
coverage, multiple flights, and a same-tier merge before ingest, which is larger than every other item
in this plan combined and replaces the deliberate "one call, the function pages" shape. Its symptom is
a coarser grid across a closed session, which is visible and not wrong. The row's gate is the live
look: if the weekend seam reads as unusably blocky on a 1M chart, it is promoted.

### E3 Pin the WebGL teardown in the headless gate (finding 15, MINOR)

`useChartHeatmap.test.tsx:231` asserts only that `dispose()` was called, so an empty `dispose` body
would pass. **The prescribed fix does not fit where the leg put it**: jsdom has no WebGL2, so the
assertion cannot live in that file. Put it in `frontend/scripts/headless-heatmap.mjs`, which has a
real context: mount and unmount past the browser's context allowance and assert the canvas still
draws. Leave the jsdom arm as the call-order check it already is.

## Gates for the whole set

`cd frontend; npm run typecheck`, then `npx vitest run src/features/heatmap` and the full
`npx vitest run`; `npx eslint src/features/heatmap src/features/chart src/store src/app`;
`npm run check:no-legacy-client`; `node frontend/scripts/headless-heatmap.mjs` against the dev server
for B1, D1, D3 and E3. Never a bare `npm run build` and never a bare `npm test`.

**Peer protocol still binds**: `git status --porcelain -- <file>` must print nothing before editing
any file in `features/chart/`, and new arms for peer files go in new test files.

## What this set does NOT do

- **E2 is deferred by decision**, with a `DE` row and a gate. It is the only accepted finding not
  implemented here.
- The boot-lateness item stays a stated finding. The leg confirmed the ordering claim, corrected the
  cost (one subscribe round-trip plus up to one 50 ms interval, not replayed), and added a failure
  mode worth carrying: **if the topic replacement fails while the connection stays up, HEAT can remain
  absent until a dependency change or a reconnect.** Its fix belongs in `app/providers.tsx`, which no
  step of part 1 edited, and generic retry belongs in the connection layer. Neither is in this scope.
- Part 1's `Dnnn` row is written at the close, after this set is green, and carries the six
  corrections plus D2's narrowing of the tick-size rule.

---

# Set F fix plan, from the fixes review

Adjudicated at `xhigh` on 2026-08-29 in `docs/heatmap-mount-fixes-review.md`, which carries the
verdict per finding and the measurement that moved F2. This section is the executable half: five
fixes, the order they land in, the red arm each one turns green, and the mutants that pin it.
Implement at `high`.

⚠️ **The order is load-bearing and F5 is not code.** F1 and F4 land BEFORE the backstop, because
the backstop hides both loops by design and a mutant reverted under it survives. F6 carries the
mitigation that makes them killable afterwards.

| step | fix | file | red arm fails on |
|---|---|---|---|
| F-a | coverage records the window ASKED FOR | `useChartHeatmap.ts` | a second request for an unchanged window |
| F-b | the live drain cannot outrun the drawn window | `useChartHeatmap.ts` | a live column past the right edge reaching `ingest` |
| F-c | the repeat-request backstop, and its warning | `useChartHeatmap.ts` | a third identical request on the paging path |
| F-d | `MAX_DRAW_REGIONS` 64 to 512, on the measurement | `drawableRegions.ts` | 512 regions being culled at the old cap |
| F-e | release a refused context | `HeatmapEngine.ts` | `loseContext` never asked for |

## F-a Coverage is the window asked for, not the window that came back (F1, BLOCKER)

`useChartHeatmap.ts:180`, one line: `toMs: reply.columns.length === 0 ? job.req.toMs : newestTs`
becomes `toMs: job.req.toMs`. The empty-reply special case from `676fc857` dissolves into the
general rule, which is the tell that the general rule is right; `cov.fromMs` and `cov.spanMs`
already record the request rather than the reply, so this makes the record internally consistent.

`syncCoverage:136` keeps `Math.max(cov.toMs, newestTs)`, which is what lets live columns push the
right edge past the request between fetches. That is the intended growth path and F-b bounds it.

**Red arm**, `useChartHeatmap.test.tsx`: a reply whose newest column is one period short of the
requested `toMs` (the developing-bar case, which is EVERY fetch in production), then a second frame
with the identical window. Assert exactly one request. Red today because
`req.toMs > cov.toMs + cov.periodMs` stays true forever.

**Mutants:** M83 revert to `newestTs` unconditionally. M84 `toMs: job.req.toMs + cov.periodMs`,
which passes the arm above by luck and is caught by an arm asserting no request when the window
right edge sits exactly one period past coverage (`fetchPolicy`'s own boundary control).

## F-b, the live drain cannot outrun the window being drawn (F4, blocker)

Today `useChartHeatmap.ts:251-258` drains and ingests BEFORE `getPlotFrame` is called, so at the
moment it ingests, the tick does not yet know what window it is about to draw. Two edits:

1. **Move the drain below `const plot = controller.getPlotFrame()` and below `regions`/`win`**, so
   it runs against the frame it is about to draw.
2. **Filter, one-sided:** ingest only `c.ts <= win.toMs`. Columns older than the window need no
   filter, because the engine's backwards guard already drops them and they cannot evict anything.
   Apply the same filter to `fetchTail` and to the fresh drain inside `fetchOnce`, against
   `job.req.toMs`, or step 6 re-opens through the join.

**Consequence, stated rather than discovered later:** with no plot frame there is no window, so
nothing drains and the four-deep mailbox drops. That costs nothing, because before the first reply
live columns ingest at the default 50 ms period and the reply's `clear()` discards them anyway.

**Red arms** (both, and the boundary is the point):
- `a live column past the drawn window is not ingested`: frame window ends at `T1`, mailbox holds
  `T1 + 1`, assert `ingest` is not called with it.
- `a live column at the window edge is ingested`: same frame, mailbox holds exactly `T1`, assert it
  IS. This is the positive control and it sits ON the boundary deliberately, so `<=` to `<` is
  killable rather than an equivalent mutant.

**Mutants:** M85 drop the filter. M86 `<=` to `<` (the edge arm). M87 filter the fresh drain in
`fetchOnce` but not `fetchTail`. M88 drain back above `getPlotFrame` with the filter kept, which
filters against the PREVIOUS frame's window and is the subtle half of the bug.

## F-c The repeat-request backstop (the third loop path, found in adjudication)

`fetchHeatmapHistory:160` pages up to `MAX_PAGES = 8`, and `select_tier` falls back to the LARGEST
tier and lets the server truncate, so a span wider than `2400 * 256 s` = **171 hours** returns up
to 19,200 columns into a 2,400-column ring. The ring evicts, `cov.fromMs` legitimately rises above
`job.req.fromMs`, and `needsRefetch`'s left-edge clause is permanently true with no defect in F-a's
or F-b's mechanism. A 1D or 4H chart showing more than a week reaches this by turning the toggle on.

**So the generic property is the fix:** `needsRefetch` is the only thing between the frame clock and
the wire, and any predicate that survives its own satisfying reply is a 4 Hz loop by construction.
Record the completed request as `lastRequest = { fromMs, toMs, maxColumns }` on SUCCESS only, and
refuse in `scheduleFetch` when `cov !== null` and the triple is equal. Clear `lastRequest` wherever
`cov` is nulled (the frame-gap detector at `:246-248`) and leave it unrecorded on error, so the
backoff path is unaffected.

🔑 **It warns once per mount when it refuses, and that warning is what keeps F-a and F-b killable.**
A silent backstop makes M83 and M85 survive, because the loop they restore is refused rather than
observed. With the warning, F-a's and F-b's arms each add `expect(warn).not.toHaveBeenCalled()` and
the mutants die on that line. The warning also earns its place in production on its own: it means
the client's coverage model disagrees with what the server returned, which is a real diagnostic and
has no other reporter. Same shape as D2's tick-size mismatch warning.

**Red arm:** a client whose reply is truncated so that the ring cannot hold the requested span
(mock `fetchHeatmapHistory` to return more columns than `RING_CAPACITY`), then three frames on one
unchanged window. Assert two requests at most, and that the warning fired once rather than per
frame.

**Mutants:** M89 drop the guard. M90 record on error too (an arm: an error then a retry after the
backoff still issues its request). M91 leave `lastRequest` set when the frame-gap detector nulls
`cov` (an arm: a hidden-tab gap re-fetches the same window). M92 compare only `fromMs`/`toMs`, which
survives unless an arm changes `maxColumns` alone through a plot resize.

## F-d `MAX_DRAW_REGIONS` 64 to 512, and the justification replaced (F2, MAJOR downgraded)

The calibration comment at `drawableRegions.ts:16-17` counts SESSION BREAKS and the code splits on
FEED HOLES, which is the reasoning a future reader would use to move the constant. Replace it with
the measurement, which is the part that was missing:

> Measured 2026-08-29 against production `public.minute_bars`: over the newest 10,080 one-minute
> bars, GCZ6 has 10 gaps and ESU6/NQU6 have 16 each. On 1D the split is one per weekend, about 4.3
> per month of view. The zero-width filter above already bounds survivors at the plot's device
> width, so this cap only has to sit under that while clearing every reachable case.

**Severity note, so nobody re-raises it:** at 64 the measured intraday worst case has 4x headroom
and the finding's blank-pane trigger is NOT reachable on this tape. What 512 buys is the 1D cliff,
which arrives with nothing but the passage of time: at 64 the pane blanks past roughly 15 months of
daily bars, and the store holds about one month.

**Fail-closed is KEPT.** Coalescing was considered and rejected: merging is only defensible across a
gap under a device pixel, which is true of a feed hole and false of a weekend, and the weekend is
the case that produces the count. Blanking beats silently misaligning, and a visible UI state for it
is product surface, not a coding call.

**Arms** (`drawableRegions.test.ts`, mine, no peer protocol): raise the existing cap arms from 64/65
to 512/513, and add the producer-side arm the leg correctly said was missing: build `opens` with 20
holes, run `heatRegions`, assert 21 regions and that `drawableRegions` returns all 21 rather than
`[]`. That arm is what connects the constant to the thing it counts, which is what went wrong.

**Mutants:** M93 cap back to 64 (the producer arm still passes at 21, so this one is pinned by the
513 arm only, which is correct: 64 is not a defect today, it is a latent one). M94 `>` to `>=` at
`:38`. M95 drop the zero-width filter (an arm: a region rounding to zero device pixels is excluded).

## F-e, release a refused context (F3, minor)

`HeatmapEngine.ts:275` keeps the allocated context out of `this.gl` when `textureLimitOk` fails, and
`dispose:509` discriminates on that same field, so `:518`'s `loseContext()` never runs on this path
and the browser holds a context it can only reclaim by eviction. Call
`gl.getExtension('WEBGL_lose_context')?.loseContext()` at the refusal site, beside the warn at
`:276-281`.

**The transferable half, for the row:** `this.gl === null` meant "no context exists" until this
commit gave it a second meaning, "a context exists that we refuse to use", and every reader of the
field inherited the older one.

**Red arm:** `regions.test.ts`'s `fakeContext` already answers `MAX_TEXTURE_SIZE` and refuses a
program. Add a recording `getExtension` to it and assert, in the existing 2048 arm, that
`WEBGL_lose_context` was requested and `loseContext` called. The headless gate cannot see this: its
GPU clears the limit and never enters the branch.

**Mutants:** M96 drop the call. M97 call it without the optional chain on a fake returning null,
which must not throw the constructor.

## F-f, the record (F5, no code)

Finding 2's phase clause was replaced by the `windowColumns` correction in the fix PLAN, not by the
implementer, so there is no implementation error to find; the residual is bounded by one heatmap
column, which is the data's own resolution. It becomes an eighth correction in part 1's `Dnnn` row.

## Gates and the close

The whole-set gates above apply unchanged. Additionally the headless gate runs for F-d, because the
region loop is the thing it draws.

**Two items are the operator's and are surfaced, not acted on:** the leg's recommendation to
escalate the close to `opus-reviewer` at max, which contradicts the 2026-08-28 ruling of one deep
leg plus one fixes leg per section; and the sequencing consequence that the live look DE-42 and
DE-43 both gate on must not be taken until F-a and F-b are closed, or it is a look at a broken
surface and returns a wrong verdict on both rows.

---

# The fix cycle, 2026-08-30: the two defects the live look found

⚠️ **This section is the TRACKED HOME of a plan the operator approved on 2026-08-30.** The plan
itself is at `~/.claude/plans/moonlit-purring-bee.md`, which is machine-local and untracked, so it
dies with the machine and is invisible to review; that is the same shape as the gate-report failure
`AGENTS.md` line 17 exists to close, one level up. Written on Fable at max for an Opus 5 high
implementer, per the 2026-08-30 ruling in `tasks/operator-rulings.md`. `BASE2` is
`6410b8c6dd8292f97a0832b05560a50ca7bc4f8c`, the sha the council ranges from.

**Order:** this housekeeping commit, then fix 1 red/green/mutants, then fix 2 red/green/mutants,
then the hard STOP for `max` and the council, then the adjudicated fixes, one Fable `xhigh` fixes
leg, the `Dnnn` row, the deploy, and the live look RE-taken. 2a starts only after that.

## The verdict and the evidence under it

Measured against the production store, GCZ6, 2026-08-27 05:55Z to 2026-08-28 17:30Z. The full
figures are in the STATUS block above; what the fixes turn on:

1. **Scar amplification.** `sampler.py:48` holds `FLAG_DIVERGED` in `_MONOTONE_FLAGS`, so the bit
   ORs across every source of a coarse bucket: 1.8% of columns diverged at tier 0, **38.1% at tier
   4**. `renderState.ts:43` maps `FLAG_SUSPECT | FLAG_DIVERGED` to `'scar'`, an opaque full-height
   dark red. SUSPECT measured zero at every tier, so DIVERGED is the whole of it.
2. **Texture span.** `TEX_ROWS` 2048 against a measured union of held bands of **2,568 ticks**, so
   520 ticks (about 52 GC points) cannot be held at once and `mapColumnIntoScratch` clips them
   silently (`count <= 0` yields 0 rows).
3. **Found while planning the fixes, and folded into fix 2.** 14 tier-4 columns in that window
   carry `FLAG_NO_MID` (0x80) with `mid_tick` 0, hence `base_tick` **0**. `HeatmapEngine.ingest`
   re-derives the viewport from ANY arriving column's base, so one header-only column re-centres
   the texture roughly 34,000 ticks below the tape and blanks the pane until a later column walks
   it back out. ⚠️ **This paragraph read `base_tick` -512 until the council adjudication, and so
   did `renderState.ts`, the engine fixture and the plan; `column.py:114-115` packs the literal 0
   on the NO_MID branch and never reaches the `mid_tick - ROW_COUNT // 2` line at `:118`.** The
   defect and its fix are unchanged, because the guard turns on the FLAG and not on the value.

**Why dim rather than hide, and why the server is not touched.** Diverged tier-0 columns carry
essentially full books: average `level_count` 608 against 636 for clean ones, minimum 207, measured
2026-08-30. DIVERGED means the reconstructed book disagreed with an independent BBO past a 100 ms
dwell (`divergence.py`, ruled 2026-08-14), which is a distrust marker on a column that still HAS a
book. The rollup's monotone OR is honest metadata, and `sampler.py:45-47` already draws exactly
this line for the seed bits. How much the distrust matters visually is the display layer's call, so
the fix is client-only.

## Fix 1: a distrusted column dims instead of scarring

**Files:** `frontend/src/features/heatmap/engine/renderState.ts` and its test, plus
`engine/uploadRange.test.ts`.

**Edit.** Replace `SCAR_FLAGS` with
`UNCONFIRMED_FLAGS = FLAG_UNCONFIRMED | FLAG_SUSPECT | FLAG_DIVERGED`, so `columnTreatment` reads
null to `'scar'`, UNSEEDED to `'empty'`, UNCONFIRMED_FLAGS to `'unconfirmed'`, else `'normal'`.
`'scar'` then means a HOLE and nothing else. No shader change: the `'unconfirmed'` dim
(`mix(GROUND, colour, 0.45)`) already exists and `carriesBook('unconfirmed')` is already true, so
diverged books begin uploading, which is the point. SUSPECT rides along deliberately: it has **no
set-site in `src/`** (the definition at `column.py:31` and the rollup OR at `sampler.py:48` are its
only two mentions) and measured zero across five days, and its meaning is the same "present but
distrusted".

**Red first, committed alone.** `renderState.test.ts` arm 5 and arm 6's suspect half expect
`'unconfirmed'` with `carriesBook` true. `uploadRange.test.ts` arm 5's FLAG_SUSPECT column expects
rows PLACED and `metaAt` `[200, TREATMENT_CODE.unconfirmed]`. Controls that stay green untouched:
`UNSEEDED|DIVERGED` to `'empty'`, and uploadRange arms 1 and 3, which are hole scars.

**Mutants.** F1-M1 drop DIVERGED from the mask, killed by the diverged arm. F1-M2 move the UNSEEDED
check below the mask, killed by the `UNSEEDED|DIVERGED` control. F1-M3 null slot to `'empty'`,
killed by uploadRange arm 1. F1-M4 keep `.fill(0)` for `'unconfirmed'` in `uploadRange`, killed by
the rewritten arm 5.

## Fix 2: the texture holds the union

**Why the three parts are one fix.** 4096 alone, centred on the newest base, reaches +2560 above
that base against the measured need of +2568, so it still clips. The union-aware base closes that
and stops centring wasting headroom in a trend. And the union is only sound if a NO_MID base of
-512 can never enter it, which is the same predicate that stops a header-only column re-centring
the viewport. **Rejected:** server-side 2:1 tick downsampling, which loses the row-equals-tick
identity `priceWindow` is built on for a saving that 39 MB of GPU makes unnecessary; and a batch
pre-pass to avoid mid-ingest rebuilds, since a monotone 3,000-tick trend costs about two.

**Files:** `engine/reDerive.ts`, `engine/renderState.ts` (one exported predicate),
`engine/HeatmapEngine.ts` (the ingest rebuild branch), their tests, `engine/enginePriceWindow.test.ts`,
`frontend/scripts/heatFixture.mjs`, `frontend/scripts/headless-heatmap.mjs`.

1. `reDerive.ts`: `TEX_ROWS` 4096, so `DRIFT_BUDGET` derives to 3072 and `needsReDerive` is
   unchanged. `viewportBaseFor` grows two defaulted parameters, REPLACING its body rather than
   gaining a sibling function:

   ```ts
   export function viewportBaseFor(
     newestBase: number,
     unionLo = newestBase,
     unionHi = newestBase + COLUMN_ROWS,
   ): number {
     const centred = unionLo - Math.floor((TEX_ROWS - (unionHi - unionLo)) / 2);
     return Math.min(newestBase, Math.max(centred, newestBase + COLUMN_ROWS - TEX_ROWS));
   }
   ```

   The centring is midpoint-based, so it is symmetric in lo and hi, and the clamp guarantees the
   newest-in-time column's whole band is held whatever the union spans: the low clamp binds in a
   rising market, the high clamp in a falling one, which is reachable because `unionHi` is the max
   over the RING rather than over the arriving column.
2. `renderState.ts`: `carriesAnchor(flags)` is `(flags & (FLAG_UNSEEDED | FLAG_NO_MID)) === 0`.
   `FLAG_NO_MID` is already exported at `bkh2.ts:31`. A DIVERGED column anchors, because its band
   is real; an UNSEEDED or NO_MID one does not.
3. `HeatmapEngine.ingest`, the rebuild branch. The ring write precedes the re-derive check, so the
   arriving column is already in the ring and the union is non-empty whenever the guard passes.
   The condition becomes `anchored && (viewportBaseTick === null || needsReDerive(...))`, so an
   anchorless column is still ring-written and uploaded and simply never moves the viewport. On
   rebuild, walk `[oldestDrawable(), lastAbsIdx]`, skip null slots and `!carriesAnchor(slot.flags)`,
   and call `viewportBaseFor(arrivingBase, unionLo, maxBase + COLUMN_ROWS)` so the clamp anchors
   the live edge rather than the highest price seen.
4. Gate mirrors, pure re-derivations that leave **every downstream assertion literal unchanged**
   because the pane is priced off `BASE_TICK` either way: `heatFixture.mjs:30` becomes
   `BASE_TICK - 1536` with its derivation comment and the "half the texture height" comment at
   `:13` corrected, and `headless-heatmap.mjs:414` `ROW_AT_BOTTOM` becomes 1536, which holds
   `LO_PRICE` at `BASE_TICK * TICK` so the FRACS ladder stands. A headless-gate failure after this
   is a real defect, never an expectation to update. VERIFY `bench-heatmap-rederive.mjs`'s local
   2048: update it only if it sizes the drift walk that forces re-derives.
5. `textureLimitOk` follows `TEX_ROWS` by construction, so it needs no edit. The consequence for
   the row: devices whose `MAX_TEXTURE_SIZE` is in [2048, 4095] now refuse through the existing
   constructor warn path. WebGL2's floor is 2048, desktop is at least 8192 and current mobile at
   least 4096, so this is accepted rather than mitigated. Staging and GPU each go 19.66 to 39.3 MB.

**Red first, with the arithmetic beside each literal.** `reDerive.test.ts`: `DRIFT_BUDGET` 3072;
boundaries 3072 false and 3073 true; the reset-property arm 1536. New arms:
`viewportBaseFor(36000, 34000, 37024)` is 33464 (span 3024, centred);
`viewportBaseFor(40000, 30000, 41024)` is 36928 (span 11024 overflows, low clamp);
`viewportBaseFor(10000, 9900, 18000)` is 10000 (centred 11902, high clamp);
`viewportBaseFor(5000)` is 3464 (self union). `renderState.test.ts` gains four `carriesAnchor` arms:
flags 0 true, UNSEEDED false, NO_MID false, DIVERGED true. `enginePriceWindow.test.ts` recomputes:
one column at base 34000 gives viewport 32464 and `rowAtBottom` 1024 for the 33488 pane; a second at
36000 rebuilds on union [34000, 37024] to 33464 and gives 24. Two new engine arms: a NO_MID column
ingested FIRST then a normal one still reads the normal-only 1024, and a NO_MID column still lands
in the ring (`columnCount` 2), since only the re-derive is skipped and never the write.

**Mutants.** F2-M1 centring dropped, killed by the 33464 arm. F2-M2 both clamps dropped, killed by
the falling-market arm. F2-M3 the walk keeps anchorless slots, killed by the arm that ingests a
header-only column first, at 2560 against 1024. F2-M4 the `anchored` guard dropped, killed by that
same arm through the
poisoned-base path. F2-M5 the walk misses the arriving column, killed by the two-column arm at 560
against 24. F2-M6 `unionHi` without `+ COLUMN_ROWS`, killed by the two-column arm at 536. F2-M7
`TEX_ROWS` back to 2048, killed by the DRIFT_BUDGET arm. Recorded rather than chased: swapping min
and max in the walk is equivalent by construction, because the centring is midpoint-symmetric and
the clamp reads only `newestBase`.

## The council, at the fix-set close and before the deploy

The operator asked for its placement by name. It runs after both fixes are green, mutants reported,
gates green and everything committed, and before anything ships. It is `opus-reviewer`, a two-leg
council, rather than `opus-phase-reviewer`, on blast radius: this changes how distrusted data
renders on the chart the operator trades from, and doubles GPU memory on the public dashboard.

The 2026-08-28 review cycle applies unchanged. Reach the close at `high`; **STOP and ask for `max`
before anything is composed**, because a prompt written at `high` is spent the moment it goes out;
at `max` launch both legs concurrently and blind to each other, the Agent leg over `BASE2..HEAD` to
`docs/heatmap-fixcycle-council-opus.md` and the Codex leg from PowerShell to
`docs/heatmap-fixcycle-council-codex.md`; add both `!docs/` lines and commit each report BEFORE
reading it for action; log the dispatch in STATUS in the same turn, with the report paths, BASE2,
the scope and the `ls` that shows whether a leg left anything behind. Adjudicate in-report at `max`
and plan the fixes there, implement at `high`, then one Fable `xhigh` fixes leg into
`docs/heatmap-fixcycle-fixes-review.md`, then close.

## Close, deploy, re-look

The `Dnnn` row is allocated at the close, not at the start; re-grep the highest first, since peers
allocate on the same counter. It carries the live-look FAIL with its tier table and union
arithmetic, the book evidence, the design calls (dim not hide, the server rollup deliberately
untouched, the clamp semantics, header-only columns never anchoring, SUSPECT riding along with its
no-set-site grep), the `MAX_TEXTURE_SIZE` consequence, the rejected alternatives, and the D298 line
that the operator went with recommendations which remain mine.

The deploy is frontend-only, since no Python changes in this set, and runs through
`scripts/deploy.ps1` and nothing else; a classifier refusal is retryable and the attempt count is
recorded. Before the recreate half, run the `.env.prod` staged-change discriminator over the
services that DECLARE `env_file` only. Then RE-take the live look with the existing checklist plus
two verdict-specific checks: the red columns of 08-30 render as dimmed book rather than opaque
scar and coarser tiers no longer grow red, and the book spans the full pane with no bounded slab.
2a's gate is then the operator's call, exactly as it was before.
