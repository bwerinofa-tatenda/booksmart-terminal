# The bias surface — plan

```
STATUS:       L3 IS UNDER WAY. Steps 8, 9 and 10 are done. 8 and 9 red at
              935a0a30 and green at 695924eb: an episode emission routes onto
              its own overlay ring and never reaches the signal pins,
              whichever entry price it carries. 10 red at d87af4fc and green
              at 96075950: the capsule draws in the pad band, and the M4
              popover checkbox is RESTORED in the same commit, which closes
              the last obligation §8.2 item 8 left open. ✅ L3 IS COMPLETE:
              steps 11 and 12 are green and committed and the mutation pass
              is run, 15 mutants, 14 killed and 1 equivalent whose
              equivalence is read out of the code rather than assumed.
              ✅ L4 IS COMPLETE: both steps are green and committed and the
              mutation pass is run, 13 mutants, 12 killed and 1 equivalent
              whose equivalence rests on a cross-file ordering that is cited
              rather than assumed.
              ✅ §10.2 IS ANSWERED AND L5 IS DROPPED, both steps, 2026-08-29.
              EVERY LAYER THIS PLAN SHIPS IS NOW BUILT. Push was lifted by
              the operator in the same exchange and was taken BEFORE the
              council.
              ✅ THE MAX COUNCIL IS RUN AND CONSOLIDATED, 2026-08-31. Both
              legs fix-first. Five findings survive verification, four major:
              G1 same-bar news/bias hit inversion (both legs), G2 the D474
              fail-open, mutation-proven unpinned (both legs), G3 the
              same-second tie-break leading with the older emission (codex,
              and it refutes my own stage-5 F2 fix), G4 bar-index grouping
              not preventing screen-space collision (codex), G5 the L5
              residue on SignalCard (codex, minor). Both L3/L4 equivalence
              claims survive a second model's reading. Fix list, evidence and
              adjudication: docs/bias-surface-gate-1.md.
              ✅ ALL FIVE COUNCIL FIXES AND ALL SIX MINORS ARE LANDED,
              2026-08-31. F-G1 to F-G5 each red-first and each mutated;
              minors 6 to 11 closed on top, three of them real defects
              rather than the comment fixes the table read as.
              ✅ THE PLAN IS CLOSED, 2026-08-31. The §8.1 protocol ran to
              stage 6 and the one major it found is fixed, red first in two
              commits and mutated at 8 of 8, with D481 carrying the
              derivation and the sequencing call. Every layer this plan
              ships is built, reviewed twice and gated. What stays open is
              §10 items 4 and 5, both operator design calls on what is
              DRAWN, and neither gates the close.
              ✅ §10 ITEMS 4 AND 5 ARE BOTH ANSWERED, 2026-08-31, AND THIS
              PLAN IS DONE. The operator delegated both rather than ruling,
              so per D298 both answers are MINE. Item 4 ships no glyph and
              no code. Item 5 has the covered tablet YIELD the band with a
              5px lip, which supersedes D481's hit snap and retires
              coveredHitX. ⚠️ THE WORK ITSELF IS NOT IN THIS FILE. It has
              its own plan at tasks/band-collision-plan-2026-08-31.md,
              which also takes the news-side analogue of G4 that this plan
              had routed to the news-mark session, and it is PLANNED, NOT
              STARTED, waiting on an effort change to Opus at high. Record:
              D482.
              §13 DRIFT AUDIT DONE, and it is the reason L3 did not start on
              2026-08-29. §12 was written at max against d2312a66; 47 commits
              have touched the chart and intel trees since, and FOUR L3/L4
              premises had moved. All four are folded into §4.2, §6 M3 and
              steps 9, 11 and 14, with the record in §13. None was a design
              break, so no §8.1 handback fired.
              ✅ §10.3 IS ANSWERED: the operator said "ok continue" twice with
              L3 named as the next action, which takes the on-screen look at
              the L2 row as read. Recorded here rather than left implicit,
              because a call answered in conversation and written nowhere is
              exactly the loss the operator-rulings rule exists to stop.
              ⛔ §10.2, whether L5 ships at all, is STILL OPEN. It does not
              gate L3 or L4 and comes due at step 15.
              §8.1 STAGE 6 DONE. The whole review protocol is closed: the fix
              review landed three findings, all minor, and all three are
              applied. §8.2's eight items are recorded as D469. Stage 3 is COMPLETE: the
              review landed, every finding was verified in the main thread at
              xhigh, and the verified fix list is §8.2. Stage 4's handback
              happened and the operator dropped effort back to high. L1 AND L2
              ARE BOTH COMPLETE: every step is
              green and committed, L1 mutation-gated at 7 of 7 and L2 at 7 of
              7 (one of the eight was equivalent and was retargeted rather
              than counted). ⛔ The next action is NOT L3. It is §8.2, items 1
              to 8 in order (M4 became item 8 when it was ratified; items 1 to
              7 are unrenumbered, so every existing citation still resolves).
              Design ratified in
              conversation 2026-08-28. ES, NQ and GC are ARMED and LIVE (§11).
              Effort-gap audit done (§12): the plan is written at max effort
              for a high-effort implementer, by operator ruling 2026-08-28.
LAST UPDATED: 2026-08-31, forty-fifth write: STAGE 6 IS LANDED AND THE
              PLAN IS CLOSED. The operator raised effort to high and said
              "effort now at high, continue", which is the §8.1 stage 6
              handback; the fix was implemented in this session rather
              than dispatched, because the DECIDED block above had already
              scoped it at xhigh and there was nothing left for an
              implementer to decide.
              RED IN TWO COMMITS, and the second is the part worth
              carrying. 969f437f holds the adjacent-bar arm at a 1.4px
              slot plus two controls that pass against the unfixed code.
              Mutating the fix BEFORE committing it then showed two live
              mutants those four arms could not reach, so c1471fb6 adds
              the boundary arm, at exactly 3.5px where the two edges meet,
              and a mirror arm putting the release on the bar BEFORE the
              bias. Cover is a distance: a rule written on the signed gap
              takes one side and leaves the other with every arm in the
              first commit still green.
              GREEN at 7f0edf3d with the D481 row in the same commit.
              coveredHitX hands a fully covered tablet the capsule's
              centre, which turns the overlap into the exact tie paint
              order already resolves. The single biasGroups call is
              hoisted into makePinsOverlay.draw and the map passed to both
              passes, because the capsule anchors did not exist yet where
              the news push needed them; that also drops a duplicated per
              frame grouping. Passing the map rather than the gear flag is
              what makes the snap unable to target a capsule nobody drew.
              MUTATION 8 OF 8, each applied and reverted singly, and three
              of the eight are killed by exactly one arm each: `<=` to `<`
              by the boundary arm, the one-directional gap by the mirror
              arm, and the widened threshold by the partial-cover control.
              The rest: Math.abs dropped, the null guard removed (29 arms
              fail on the deref), the snap returning X, null passed at the
              call site, and the two band passes swapped, which flips the
              tie and takes the pre-existing same-bar arm with it. The
              restore was confirmed byte-identical by SHA-256 against the
              pre-mutation copy rather than by eye.
              GATES: npx vitest run src/features/chart/ 941 passed across
              45 files, and npx tsc -b CLEAN. The exit 2 the forty-fourth
              write recorded was the peer's uncommitted HeatmapEngine.ts
              and is gone from this tree.
              ⚠️ MY D NUMBER MOVED AGAIN while the work ran: the peer took
              D480, so this is D481. Re-measured against the allocator
              immediately before the Edit, not carried from the last
              reading.
              NEXT: nothing in this plan. §10 item 4 (a neutral chart
              glyph for the unknown side) and §10 item 5 (the band's
              visibility design, which owns the covered-sliver cost this
              fix inherits) are operator design calls and are surfaced in
              the close message. The news-side G4 analogue stays ROUTED to
              the news-mark session, D476 to D478.

LAST UPDATED: 2026-08-31, forty-fourth write: §8.1 STAGE 4 IS COMPLETE.
              F-G4, F-G2 and every council minor are landed on top of the
              forty-third write's three.
              F-G4 at 2cd0405b red, 9bdb2811 green: `biasGroups` gathered
              by bar index, which catches only an EXACT collision, while
              the capsule is 18px wide against a slot that is about 1.4px
              at the 1M range. Grouping is now a screen-space cluster
              measured from the ANCHOR, so a dense run cannot chain into a
              smear, and each cluster keeps its leftmost bar. 3 mutants,
              all killed, and M3 was predicted exactly: measuring from the
              previous member instead of the anchor takes the chaining arm
              and nothing else.
              F-G2 at d5089bbd red, 08c861cf green: `pinSide` is hoisted
              above the routing branch and both surfaces resolve through
              it, so the D474 fail-open is closed and the asymmetry that
              produced it cannot recur. 3 mutants, all killed.
              ⚠️ THE FIX LIST SAID THE UNKNOWN SIDE SHOULD DRAW NEUTRAL AND
              I MADE IT SKIP. F6 already ruled that way for the capsule one
              stage earlier, the triangle IS the direction, and inventing a
              neutral chart glyph is a design call the operator owns. It is
              logged in §10.4 rather than taken here.
              MINORS 10 and 11 plus one self-inflicted stale docstring at
              a572890f. Both verified stale by measurement before acting,
              not taken on the council's word: `BiasPinLive` has seven
              fields and not eight, and `PAD_B` is 29 at ChartEngine.ts:58
              and not 26 at :48. chart.css now states the relationship and
              points at the contract test, because a fresh hardcoded number
              is what went stale the first time.
              MINOR 7 at 891da53f red, 2de54a33 green, and it was a REAL
              defect. The crosshair set a colour and a dash and no width,
              so it took whatever the pass before it left; registered
              overlays draw earlier in the same frame and pins.ts leaves 1
              or 1.5 behind unrestored, so one hairline drew at two
              thicknesses depending on which marks were in view. 3 mutants
              killed. The recording engine now stamps each segment with the
              width its stroke committed.
              MINOR 6 at 4408404b, pure coverage so no red half, load
              bearing by 3 mutants: the tether, the outline and the
              chevron each fail the arm when their width is dropped. The
              chevron's 1.5 is deliberate and is now stated rather than
              looking like a leak.
              MINOR 8 at aeb10d3a red, 21bc4cfb green, and it was REAL and
              the largest of the four. The publish guard compared the card
              payload by reference, which is right for every mark whose
              producer holds its row and wrong for the only two that do
              not: both band marks push a GROUP that their draw function
              rebuilds every frame, so the card's DOM was rewritten under a
              resting pointer for as long as a trader read it. `sameMark`
              keeps the reference test and adds one level of element
              identity behind it.
              🔑 TWO OF ITS FOUR MUTANTS SURVIVED THEIR FIRST PASS, and
              both survivals were the control being too weak rather than
              the fix being wrong. Dropping the element comparison needed a
              group that changes at the SAME length, which is an emission's
              conviction being restated; dropping the length check needed
              one that grows at the END, which is a hydrate delivering an
              emission older than the ones already shown. Both cases were
              added and the whole set was re-run afterwards, because a new
              leg can revive an older mutant.
              MINOR 9 at 746f6b19, pure coverage, 3 mutants killed. Two
              circumradius entries are aspect ratios built from the
              capsule's and the tablet's pixel dimensions, which the index
              cannot import because pins.ts imports IT. The four numbers
              stay written down twice and the arms make the drift loud,
              rather than inverting a module boundary that is deliberate.
              ⚠️ `npx tsc -b` is EXIT 2 on this tree and none of it is
              mine: two errors in the peer's uncommitted
              heatmap/engine/HeatmapEngine.ts. Nothing under
              features/chart reports. STOP condition observed.
              ✅ THE THREE CLOSE-OUT ITEMS ARE DONE. D479 is allocated and
              committed path-scoped at ad30ee73, carrying all six minors
              with the readings that were ruled out as well as the ones
              that held. The gate's minors table and this plan are at
              5fac95c1. main is PUSHED to 5fac95c1, 48a7c2fd..5fac95c1,
              31 commits, and origin/main is level.
              ⚠️ D479's row rode two peer rows to git, D477 and D478, both
              complete in this shared tree at the moment of the commit and
              both named in the message. A path-scoped commit takes whole
              files, so this is the granularity, not an oversight.
              ✅ THE EFFORT WAS RAISED, 2026-08-31: model fable, effort
              xhigh, operator said "go".
              ✅ §8.1 STAGE 5 RAN AND IS BACK, same day. The fixes
              reviewer was DISPATCHED as fable at xhigh (opus-phase-
              reviewer definition carrying the model override). The four
              facts the dispatch recorded:
              - report path: docs/bias-surface-fixes-review.md, negation
                added to .gitignore in the commit carrying this line.
              - commit under review: 5d9a3c5d. Findings cite lines against
                it, so resolve a citation with
                git show 5d9a3c5d:<path>, not the working copy.
              - scope: the sixteen stage-4 commits, F-G5 6cab7afc, F-G3
                6817400d/0a3df830, F-G1 14e2c445/904e1063, F-G4
                2cd0405b/9bdb2811, F-G2 d5089bbd/08c861cf, minors
                a572890f, 891da53f/2de54a33, 4408404b, aeb10d3a/21bc4cfb,
                746f6b19. The interleaved news-mark commits are excluded
                as another session's task.
              - did it leave anything behind:
                ls docs/bias-surface-fixes-review.md
              ✅ THE REPORT LANDED AND IS ADJUDICATED at xhigh,
              2026-08-31, committed at d639ac09. Ten of ten scope items
              CLOSE. Nine raw candidates culled to 2 verified, 6 refuted,
              1 routed. ⚠️ The leg's Bash tool was DEAD throughout (echo
              probe empty, redirect probe created no file), so the whole
              review is analytic and its TOOLS block says so; the
              mechanical gates it could not run exist first hand in this
              session's record (suite 936, all mutants killed), so it was
              not re-dispatched for them.
              ✅ FINDING 2 (minor) IS FIXED: D479's minor-10 clause
              shipped transposed and is corrected in place with the
              original kept beside it. The correction rode the peer's
              4196508d to git, whole-file granularity in the opposite
              direction to the ride ad30ee73 gave their rows.
              🔑 FINDING 1 (major) IS CONFIRMED, independently re-derived
              here rather than taken from the leg: the G1 inversion
              survives on ADJACENT bars, because bandHitY equalises the
              two band centres in y only. At the 1M range a slot is about
              1.4px, a tablet one bar over is covered except its 2px
              rise, its centre sits 1.4px from the capsule's, and
              pickHit's nearest-covering-centre rule hands roughly the
              tablet-side half of a visible capsule's clicks to a mark
              the trader cannot see. Jointly incomplete F-G1+F-G4, not a
              regression.
DECIDED:      stage 6 TAKES THE CODING FIX NOW rather than sequencing it
              behind the §10.5 ruling. Mine, a coding call: §10.5 has no
              ruling date, the inversion is live at the common zoom, and
              all three §10.5 shapes sit on top of this fix without
              conflict. FIX SHAPE, scoped at xhigh for the opus-high
              implementer: cross-kind band collision under the already-
              ruled paint-order principle. A news tablet whose anchor
              sits within full-cover distance of a PUSHED capsule centre
              (the F-G4 cluster anchor, not the raw bar) pushes its hit
              entry AT that capsule centre, so the overlap becomes the
              exact tie the same-bar fix already resolves by paint
              order: bias over, news under. Full-cover distance is
              (BIAS_W - NEWS_W) / 2 = 3.5px. Partial overlap, 3.5 to
              14.5px, deliberately stays nearest-centre: the tablet is
              substantially visible there, and the covered-sliver cost at
              full cover is the same recorded G1b cost the same-bar rule
              already carries (§10.5 still owns visibility). Arms: RED
              adjacent-bar arm, capsule wins its whole span; a separation
              control near 20px keeping two live centres; the same-bar
              arms staying green untouched. Files: overlays/pins.ts (the
              news push site) and overlays/draw.test.ts. The fix commit
              allocates the Dnnn row and carries this sequencing call in
              it.
              ROUTED, not implemented from this plan: the news-side G4
              analogue (newsGroups groups by bar only, so adjacent-bar
              tablets overdraw and the xN badge undercounts) belongs to
              the news-mark session, D476 to D478; it is next-step 3 of
              the committed report and is surfaced to the operator in the
              close message.
              NEXT: ⛔ OPERATOR PAUSE, the §8.1 effort change: switch to
              OPUS AT HIGH to implement the stage 6 fix scoped in DECIDED
              above, red first, mutated, path-scoped. After it lands and
              its row is allocated, the plan is closable; §10 items 4 and
              5 stay open as operator design calls and do not block the
              close.

LAST UPDATED: 2026-08-31, forty-third write: §8.1 STAGE 4 IS UNDER WAY
              AT HIGH. Three of the five council fixes are landed, each
              red-first and each mutated.
              F-G5 at 6cab7afc: `episodeType` and `confirmingAt` deleted
              from signalCard.ts and store/signals.ts plus three
              fixtures. No red test, because a field no production code
              reads has no behaviour to pin. The SignalBoard WIRE
              fixture keeps `confirming_at` on purpose: the backend
              still sends it, only the store stopped keeping it.
              F-G3 at 6817400d red, 0a3df830 green: `biasGroups` sorted
              equal timestamps by ASCENDING code while sorting the
              timestamps descending, so a same-second pair led with the
              older emission. Ties now break on the code's trailing
              digit run, numeric and descending. 2 mutants, both killed:
              `sa - sb` took 2 arms, the naive lexicographic sign-flip
              took exactly the NY10-vs-NY2 arm.
              F-G1 at 14e2c445 red, 904e1063 green: the two band marks
              pushed hit centres 1px apart (tablet 380.5, capsule
              381.5), and `pickHit` takes the nearest COVERING centre,
              so every point above 381 resolved to the tablet the
              capsule had drawn over and fully covered. Both now push
              `bandHitY`, which puts the whole overlap on the exact-tie
              rule, and that rule is paint order: news under, bias over,
              which is what pins.ts:122-127 already stated. Only the
              PUSHED centre moves; the tablet still draws at 380.5 and
              its glyph still hangs off the drawn `cy`.
              2 mutants, both killed, and by DIFFERENT arms, which is
              the separation worth having: news pushing `bandHitY - 1`
              took the collision arm and the tablet's y arm, while
              shifting `bandHitY` itself 1px left the collision arm
              GREEN (both marks move together, so they stay identical)
              and took both absolute-row arms instead. Restore clean,
              `git diff --numstat` on pins.ts empty.
              ⚠️ A RED TEST IN THE FULL FRONTEND RUN WAS NOT MINE:
              renderState.test.ts arm 11 failed against the peer's
              uncommitted renderState.ts. They committed the fix at
              dbaef3f5 while I was mutating. STOP condition observed,
              nothing touched.
              NEXT: F-G4, then F-G2 LAST.

LAST UPDATED: 2026-08-31, forty-second write: THE MAX COUNCIL IS BACK,
              BOTH LEGS TRACKED, AND CONSOLIDATED. Both returned
              fix-first. Leg A is committed at 5fa88034, leg B at
              6c3e5c5a, the consolidation is docs/bias-surface-gate-1.md.
              ⛔ NEXT IS THE §8.1 STAGE 4 HANDBACK: the operator drops
              effort back to high, then F-G1 to F-G5 are implemented in
              order off the fix list in that consolidation. NOTHING IS
              IMPLEMENTED YET.
              ⚠️ NEITHER LEG EXECUTED A SINGLE COMMAND, so every claim
              either one made arrived analytic. What ran in the main
              thread instead, and what it settled:
              BASELINE AT HEAD is clean, which the dispatch-time
              baseline was not: `npx tsc -b` exit 0 and
              `npx vitest run src/features/chart src/features/intel`
              1159 passed, 0 failed. The two draw.test.ts news-mark
              failures standing at dispatch were the PEER'S and they
              cleared them in c57c2a56 and 36565d28.
              MUTATION ON THE D474 FAIL-OPEN, useOverlayData.ts:252.
              Mutant `signalType === 'LONG' ? 'B' : 'S'`, which differs
              from the shipped line ONLY for an unknown side, SURVIVED
              at 1159 passed. Positive control `dir: 'S' as const`
              KILLED, 1 failed, `leaves an ordinary signal on the signal
              surface`. So the line is executed and the fail-open is
              pinned by nothing. Restored by Edit, diff_chars=0.
              DRIFT: 147573f6..HEAD touches 10 frontend files, but the
              peer's pins.ts edits are all inside drawNewsPins which
              starts at :418, so the findings at :122, :350 and :367
              keep their line numbers and useOverlayData.ts and
              hitIndex.ts are not in the diff at all. NO FINDING WAS
              INVALIDATED.
              🔑 THE FINDING THAT MATTERS MOST REFUTES MY OWN WORK:
              pins.ts:367's same-second tie-break leads with the OLDER
              emission. The comparator's primary key is `b.ts - a.ts`,
              newest first, and its tie-break is `a.code` ascending,
              oldest first, so the two halves disagree. Confirmed
              against the producer: signal_code.py:58-60 builds
              ddmmyy+session+seq and episode_emission.py:170-177 passes
              `issued + 1`, so codes rise with issue order. My stage-5
              F2 fix bought determinism in the wrong direction. Codex
              found it; the Opus leg did not.
              🚀 THE FOUR FACTS A RESUME CANNOT RE-DERIVE:
              REPORT PATHS docs/bias-surface-gate-1-opus.md (leg A) and
              docs/bias-surface-gate-1-codex.md (leg B), both un-ignored
              in .gitignore BEFORE dispatch. The consolidation goes to
              docs/bias-surface-gate-1.md.
              COMMIT THE AGENTS READ: 147573f6, which is also HEAD and
              origin/main, so a citation resolves with
              `git show 147573f6:<path>` and never against the working
              copy, which will have moved.
              SCOPE: an EXPLICIT 29-SHA LIST, not a range, because the
              peer session's news-tablet commits interleave with mine in
              the same two directories. `git log 935a0a30^..147573f6 --
              frontend/src/features/chart frontend/src/features/intel`
              returns 35, of which six are theirs (7cfff080, bb1b212b,
              5ed9b6df, ce0296d0, 518f936d, f6a05c5a) and are named in
              the brief as out of scope.
              THE ONE COMMAND that shows whether they left anything
              behind: `ls docs/bias-surface-gate-1-*.md`.
              The shared brief is scratchpad/gate1-prompt.md and BOTH
              legs got it verbatim, which is what makes the blindness a
              property of the harness rather than an instruction either
              leg has to keep.
              ⚠️ LEG B RUNS AT max, NOT the xhigh that
              .claude/agents/opus-reviewer.md:72 still specifies, and
              the operator asked for the check that found it. MEASURED
              this turn, as a control first: `-c
              model_reasoning_effort=bogus` is refused by the API, which
              enumerates its own scale in the refusal as none, minimal,
              low, medium, high, xhigh and max. So max is the ceiling
              and xhigh sat one tier below it.
              ⛔ CORRECTED, SAME TURN, AND THE CORRECTION IS MINE BEING
              WRONG. I wrote here that `ultra` IS NOT IN THAT ENUM and
              that it refuted the memory codex-review-effort-routing.
              That was wrong and the operator was right to push. The
              enum in the refusal is the base ReasoningEffortParam. It
              is NOT the model's capability list, and the two are
              different objects. `~/.codex/models_cache.json`, which the
              CLI fetches from the API, gives gpt-5.6-sol
              supported_reasoning_levels of low, medium, high, xhigh,
              max, ultra, with ultra as "Maximum reasoning with
              automatic task delegation". So ultra is real and sits
              ABOVE max, implemented around the base param rather than
              as one of its values, which is why that param's error text
              does not name it.
              🔑 THE LESSON, because both errors have the same shape in
              opposite directions: a smoke test that only asks "did it
              come back" cannot tell a real tier from an ignored value,
              and an error enumeration cannot tell a missing tier from
              one the enumeration does not govern. Name which object
              answers the question. Leg B still ran at max, which is a
              real tier and one below the ceiling; nothing about the
              leg's output is in doubt.
              ⚠️ LEG B IS READ-ONLY and cannot write, per the reviewer
              rule that a review leg never gets --write, so its file is
              the caller's capture of its stdout. If that capture comes
              back empty or truncated the leg is LOST rather than
              resumable: RE-DISPATCH, do not resume.
              🔁 AND THAT RULE FIRED ON ITSELF INSIDE THE SAME TURN:
              LEG B'S FIRST DISPATCH DIED AND IT IS RE-DISPATCHED. Exit
              2, `unexpected argument`, capture 0 bytes. TWO defects,
              both in the CALLER and neither in codex. The brief went as
              a positional argument, so PowerShell's native-argument
              encoder broke it at the first embedded double quote; and
              `Get-Content -Raw` with no -Encoding read the UTF-8 brief
              as cp1252, which is the same charmap trap AGENTS.md
              already records on the Python side.
              🔑 THE ROUTE THAT WORKS, measured rather than reasoned:
              pipe the prompt into `codex exec ... -`, trailing dash,
              which the help text documents as reading instructions from
              stdin. Probed with a string carrying both an apostrophe
              and double quotes; both survived.
              ⚠️ SO LEG B READS scratchpad/gate1-prompt-codex.txt, an
              ASCII transliteration, because PowerShell encodes a pipe
              to a native exe in the OEM codepage and the section signs
              and stop glyphs would mangle a second time. It differs
              from leg A's copy in GLYPHS ONLY, and that is worth
              stating rather than glossing: the two legs did NOT get
              byte-identical text, only semantically identical text.
              Earlier, 2026-08-31, fortieth write: STAGE 5 IS CLOSED AND ITS
              REVIEW SAYS SHIP. All eight §8.4 items done and
              mutation-gated; the fable leg returned 2 minor findings and
              both are taken at 5d93cb75, with D474 and DE-44. Report
              tracked at a7c000ab. The ONLY thing left on this plan is
              the max council over L3 and L4 together, which carries the
              §8.1 effort handback, so PAUSE FOR THE OPERATOR before it.
              Earlier, 2026-08-31, thirty-ninth write: STAGE 5 IS CLOSED.
              All eight §8.4 council items are done and mutation-gated.
              F6 at 67354332 red and a0ba6c69 green with 2 of 2 mutants
              killed, F7 at 655d8fe2 with tsc -b as its gate.
              Earlier, 2026-08-30T21:44Z, thirty-fourth write: §8.4 ITEM 2
              IS CLOSED. Two of the eight council items are now done and
              mutation-gated.
              1. F2 GREEN at 2d16f86c, after the red alone at 7c506c3f.
                 The comparator falls back to `code` when two members
                 share a second. Compared with the plain relational
                 operators and NOT localeCompare, which reads the
                 runtime's default locale and would make the order
                 environment dependent, which is the property being
                 fixed.
              2. F2 MUTATION PASS: 3 mutants, 3 killed, and the DIRECTION
                 is pinned rather than the mere presence of a tie-break.
                 M1 drop the tie-break, fails at draw.test.ts:1703 and
                 PASSES :1702, which is §8.4's "exactly one of the two
                 orders" met literally. M2 invert the tie-break, fails at
                 :1702 instead, the other line. M3 reverse the PRIMARY
                 key, killed by THREE older arms, which is the check that
                 the new secondary key did not make the ts ordering
                 vacuous. Restored by Edit, never `git checkout --`, and
                 `git diff --stat` is empty.
              3. F5 IS CLOSED, OUT OF ORDER, because items 6 and 7 are
                 BLOCKED on files the peer session is holding uncommitted.
                 Red 7208273f, green 6410b8c6, harness f9a25b32.
                 4 mutants, 4 killed, but only after the harness fix.
                 ⚠️ THE RED WAS NINE ARMS, NOT TWO. The fixture derived
                 its own expected stamp from LOCAL time, in two separate
                 places, so the suite was host dependent in exactly the
                 way the code was. The second place, `clockAt` inside the
                 collapsed-group block, agreed with the code while the
                 code was wrong, so it could only surface AFTER the fix.
                 🔑 F5-3 SURVIVED ITS FIRST PASS and the survival was a
                 HARNESS defect, not an equivalent mutant. Dropping
                 `timeZone` from the shared formatter left all 64 green.
                 The formatter is built once at module scope, so it
                 captures the zone ambient at IMPORT, and a `beforeAll`
                 stub arrives after that. It then held the host zone,
                 which is UTC+2, which is the offset every arm asserts.
                 `vi.hoisted` runs above the imports and kills it.
              ⛔ F6 AND F7 ARE BLOCKED, AND NOT BY ANYTHING IN THE PLAN.
                 Both live in useOverlayData.ts and overlays/data.ts, and
                 BOTH are modified-uncommitted by the peer session's news
                 work, along with OverlayPopover.tsx, overlaySettings.ts,
                 types/events.ts, ws/topics.ts and mock/fixtures/events.ts.
                 Editing a file another session is mid-change on is the
                 one thing the shared-tree rule forbids outright. Wait for
                 their commit; do not "help" by updating their call sites.
              ⚠️ `npx tsc -b` IS RED AND IT IS NOT OURS. Four errors, all
                 the required `PinsGear.news` key the peer added in that
                 uncommitted overlaySettings.ts, three of them in
                 draw.test.ts literals. Do NOT add `news:` to them: the
                 change is theirs and lands with their commit. Re-check
                 tsc after they land rather than treating it as a gate
                 failure of this work.
              ▶ RUNNING: the Python suite, id b4ihpaz9j, output at
                 <scratchpad>/../tasks/b4ihpaz9j.output. It is a PUSH gate
                 and not this task's own work: the 33-commit unpushed
                 range carries three sessions' commits, the peers' among
                 them touching src/booksmart and tests, so main is not
                 pushed until it is green. Ruff is already clean and the
                 secret scan over the pinned range a508a46f..b9c32782 is
                 clear, its one hit a dummy fixture in
                 tests/websocket/test_news_state.py. Re-run rather than
                 resume it: PYTHONPATH=src python -m pytest tests -q.
              ✅ NOTHING ELSE OF MINE IS RUNNING. Both
                 re-runs are in and F3+F4 is committed at f3415cb6.
                 L4 (bbvrhc5ly, 13 mutants) reproduces its original
                 exactly: 12 killed, the survivor N13 the same one
                 already recorded as equivalent at the L4 close. L3 draw
                 (bgp3c8n9l, 5 mutants) is 5 of 5. So the richer spy
                 unmasked no vacuous kill in either set, which is the
                 answer §8.4 demanded before F3+F4 could land.
              ⚠️ TWO OF THE FIVE L3 ANCHORS WERE STALE AND WERE REWRITTEN
                 BEFORE LAUNCH, and this is the general cost of re-running
                 an older set after a fix. L3-M8 and L3-M8b both anchored
                 on the one-line `g.sort((a, b) => b.ts - a.ts);` that F2
                 replaced with the two-key block, so both would have
                 failed to apply. M8 is now the primary key reversed and
                 M8b the whole block dropped. A driver that exits on a
                 missing anchor is the only reason it was visible at all;
                 one that skipped would have reported two silent passes.
              🔑 F1's record, since it left this block: red 6987647e,
              green 152b9b81, 3 mutants 3 killed. Its fix is CONDITIONAL
              (`if (getHoveredMark() === ownHover)`) because one module
              ref serves every chart instance, and M2 there proved it:
              an unconditional clear wipes a live sibling's hover.
              2026-08-30T17:33Z, thirty-second write: BOTH LEGS ARE IN
              AND §8.1 STAGE 3 IS COMPLETE. The merged table, the
              adjudications and the three measurements neither leg could
              take are in docs/bias-surface-l4-review.md; the fix list
              stage 5 executes is §8.4.
              ⛔ STOP. THE EFFORT HANDBACK IS DUE AND NOTHING IS
              IMPLEMENTED UNTIL IT HAPPENS. §8.1 stage 4 puts the drop to
              high here, and the operator ruled on 2026-08-29 that I pause
              rather than assume it.
              RESULT: 32 raw findings across both legs, 7 to fix, 1 for the
              operator, 1 correction to this plan's own record. TWO were
              reached by BOTH legs independently, F1 and F2, and those are
              the two held with most confidence.
              🔑 M1 IS CLEARED THREE WAYS AND THE THIRD IS THE TAPE. §6
              predicted M1 as this plan's likely false green before any
              code existed, so a survivor there was the most suspicious
              line in the record. Both legs refuted it by reading, and a
              query neither could run closes it: all six emissions that
              have ever existed carry level_price and NO entry_price key at
              all, so the field the mutant would corrupt is absent from the
              wire.
              ⚠️ ONE ITEM LEAVES THIS DESK. O3, the crosshair time chip
              paints over the bias capsule, 12 of its 13 rows, opaque,
              drawn after the overlays, with cross as the default cursor.
              It is worse than leg A filed it: the chip has no hoverY gate,
              so it fires anywhere in the column, and the measured live
              conviction of 0.33 to 0.46 puts the whole 4 to 6 pixel fill
              inside the covered rows. Every fix changes what a trader sees
              at the bottom of EVERY chart, so it is a product call and it
              is not mine.
              2026-08-30T17:24Z, thirty-first write: LEG B HAS RETURNED
              AND IS CAPTURED; LEG A IS STILL RUNNING. The Codex leg exited
              0 and its raw output is on a tracked path at
              docs/bias-surface-l4-codex-leg.md, in a file of its own
              rather than appended to the gate report, because leg A owns
              that report and rewrites it whole on every checkpoint. The
              durability boundary the reviewer contract sets is therefore
              discharged and verification could begin.
              🔑 ITS BASH WORKED AND LEG A'S DID NOT, so the two legs are
              not symmetric in what they could check. The executed half
              landed on the leg with a shell, which is the single best
              argument this council was worth running.
              VERDICT fix-first, 11 raw to 4 verified and 7 refuted. All
              four are now verified in the main thread at max, and the
              table is §8.3. Three CONFIRMED against the code, one
              RECLASSIFIED.
              ⛔ THE RECLASSIFIED ONE IS A DEFECT IN MY OWN BRIEF, and it
              is the finding to read first. Leg B was told N13 removed the
              hit-null clear at useMarkerInfo.ts:44. The plan says the
              armed-tool clear at :55, and THE PLAN IS RIGHT. Both lines
              exist, they behave differently, and the brief misdescribed
              which one the surviving mutant touched.
              The plan's equivalence argument for :55 is re-verified by
              tracing it rather than by re-reading the claim:
              clearMarkerCard reaches clearMarkerInfo with markerShown
              already true, so the :805 gate lets it through and the null
              it publishes re-enters `show` and clears the tether by the
              other path. Leg B's counter-mechanism is ALSO right, for the
              line it was given: at :44 the flag is already false, so
              nothing repairs the stale hover.
              🔑 So the finding is not a production defect. It is an UNRUN
              MUTANT: :44 was never mutated by the L4 pass and would
              survive if it were. That is a test gap, and it is the second
              time in this council that leg B found a real hole by
              mutating a line the pass never covered. pins.ts:245 is the
              first.
              2026-08-30T17:03Z, thirtieth write: BOTH COUNCIL LEGS ARE
              DISPATCHED AND RUNNING. The dispatch record is the first block
              of NEXT, which is where a resume must look; nothing else in
              this plan is owed behind it.
              ⚠️ THE TWENTY-NINTH WRITE'S STAMP BELOW IS CORRECTED FROM
              07:52Z TO 07:28Z. It was hand-derived from the write before it
              rather than measured, which is the exact failure
              tasks/lessons.md records for a hand-appended Z. The true value
              is 90665be2's own committer stamp,
              2026-08-29T09:28:56+02:00, read back with git rather than
              recalled. Note also the DAY: the writes above ran on 08-29 and
              the council opens on 08-30, so this plan spans two days and a
              stamp that ignores the date reads as 23 minutes of drift when
              it is really 33 hours.
              2026-08-29T07:28Z, twenty-ninth write: the drop is COMMITTED at
              dcffbf66 and PUSHED, so the only thing left in this plan is the
              council. The twenty-eighth write, below, is what that commit
              carries and stands unchanged.
              L5 IS DROPPED AND THE BUILD IS COMPLETE. Operator ruling, registered in
              tasks/operator-rulings.md and recorded as D471, allocated after
              re-grepping the shared counter, which had moved to D470 under the
              peer session's Caddy work since I took D469.
              ⚠️ THE ATTRIBUTION IS SPLIT AND MUST STAY SPLIT, per D298. The
              intel link is the operator's own call, stated first and
              unprompted. Dropping the pin as well is a recommendation of MINE
              that they ratified after I explained what the pin was, so a
              later reader asking why the pin went should find me and not
              them.
              🔑 The pin falls with the link rather than surviving alone
              because the link was the ONLY thing that ever reversed my
              never-pins ruling of 2026-08-27: a hover-only card cannot hold a
              link, since reaching it means leaving the mark. Take the link
              away and the reversal has no requirement behind it.
              §4.4 is KEPT and marked withdrawn rather than deleted, because a
              reversal that was itself reversed is worth more to a later
              reader than a gap. §4.3 item 2 dropped with it under §6 M2, and
              NOTHING has to be removed for either: `meter` already omits
              `opposing` rather than setting it `undefined`, which is exactly
              what M2 chose that shape for.
              ⚠️ PUSH WAS LIFTED in the same exchange, mid-turn, and is taken
              BEFORE the council rather than after.
              2026-08-29T07:12Z, twenty-seventh write: THE L4 MUTATION PASS IS
              RUN AND L4 IS CLOSED. 13 mutants over the thirteen targets NEXT
              named, 12 killed, 1 equivalent. Every arm that was green on
              arrival is now killed by something: both cull bounds fell
              separately, the no-level arm fell to the defensive-default
              shape, and the guard arm killed its own mutant and nothing
              else's, which is what makes it load-bearing rather than
              incidental.
              ⛔ N13 SURVIVED AND IS EQUIVALENT, and its equivalence rests on
              an ordering in a file this one does not own, so it is cited
              rather than asserted. Dropping `hover(null)` from the armed-tool
              branch changes nothing because ChartEngine.ts:764 sets
              `markerShown` BEFORE :770 publishes, so a hit reaching `show`
              always finds the flag already true, `clearMarkerInfo`'s
              `!markerShown` gate at :805 lets the clear through, and the null
              it publishes re-enters `show` and clears the tether by the other
              path.
              🔑 THE LINE STAYS, and the survivor is the reason rather than an
              argument against it: what it guards is not local, so the arm
              cannot see it and neither can the mutation. If that ordering
              ever flips, the stub still publishes and the arm still passes
              while production leaves a line reaching for a level the trader
              can no longer read. That is the contained-seam shape, and the
              citation above is what a future session needs to notice it.
              2026-08-29T06:35Z, twenty-sixth write: ALL OF L4 IS IMPLEMENTED,
              in six commits, and only its mutation pass is left. Step 13 red
              at 96a5675c and green at bd937dfe: the tether extends to the
              confirming level on hover and stays a stub otherwise, culled on
              the drawn price range because the scale answers for an off-range
              price without complaint and an uncrossed branch there draws the
              line into the axis rather than drawing nothing. The terminus is
              red at 0a8dddf7 and green at 8b13ab2f. Step 14's wiring is red at
              d758e6f1 and green at 3552048a.
              ⚠️ ONE DEVIATION FROM STEP 14 AS WRITTEN, and it is deliberate.
              The step puts the changed-comparison at the CALLER; it is at the
              seam instead, with `setHoveredMark` returning whether the value
              moved and the redraw hanging off that return. Same guard, one
              place, and a caller cannot forget it. It is also directly
              testable, which the caller-side form is not.
              ⚠️ AND THE TERMINUS ARM CAUGHT A REAL CANVAS BUG BEFORE IT
              SHIPPED, of exactly the contained-seam shape. `restore()` puts
              back the stroke style on a real canvas, so the terminus would
              have drawn in the wrong colour while the SPY, which did not
              restore it, reported the right one. Both sides are fixed: the
              colour is restated after the restore, and the spy now restores
              it the way the real thing does.
              The arm's own tick-finder was wrong twice on the way, and the
              second correction is the one to remember: `px2y` is the IDENTITY
              in the draw fixtures, so an in-range price does not land in the
              plot band and a filter reading "above the band" finds nothing.
              It keys off the tether's own tip instead.
              2026-08-29T06:11Z, twenty-fifth write: THE L3 MUTATION PASS IS
              RUN AND L3 IS CLOSED. 15 mutants over the eleven targets NEXT
              named, 14 killed, 1 equivalent. The equivalent one is worth
              reading before L4: it is the parser mutant step 8 named, giving
              an emission the level as its entry price, and it survives
              because NOTHING on the emission path reads that field. Every
              read is inside a branch keyed on the flag, filtered out at
              IntelPage.tsx:69, or behind a placement payload an emission
              never carries. So the line is pinned by the realistic defect
              instead, dropping entry_price outright, which three arms kill.
              ⚠️ Chasing the equivalence found a real gap and it is fixed at
              a8cde213. The L2 arm that pins "an emission has a level and no
              entry" seeded a fixture with NO trade geometry, so a board
              choosing its cells on the price rather than on the emission key
              took the right branch by accident and passed. The fixture now
              carries an entry, a stop and a target; the arm reads the same
              and now kills that mutant. This is the equivalent-mutant rule
              paying for itself: the survivor was not the defect, it was the
              pointer to one.
              The other flagged risk did NOT materialise. Reversing the group
              sort to oldest-first is killed by two arms, and the one that
              matters is the hit arm asserting both push orders, which is
              exactly what a two-member fixture pushed newest first would
              otherwise have hidden.
              2026-08-29T05:54Z, twenty-fourth write: L3 step 12, red at
              b1721010 and green at bbfa10ec. EVERY IMPLEMENTATION STEP OF L3
              IS NOW DONE and only the L3 mutation pass stands between here and
              L4.
              2026-08-29T05:41Z, twenty-third write: L3 step 11, red at
              4a3dfdd2 and green at 894d6b13. §6 M2 is SETTLED and §4.3 item 2
              drops to L5. ⚠️ This stamp is EARLIER than the twenty-second
              write's and both are in order: 05:41Z is true UTC from
              [DateTime]::UtcNow, and 05:44Z sits in the FUTURE of it, which is
              the free tell that it was derived the inflated way. Do not
              "correct" this one forward.
              2026-08-29T05:44Z, twenty-second write: L3 step 10, red at
              d87af4fc and green at 96075950. tsc is CLEAN again: the peer's
              heatmap test that made it red an hour ago has been fixed in
              their own tree. 55 files and 928 tests green.
              2026-08-29T05:12Z, twenty-first write: L3 steps 8 and 9, red and
              green. Two plan deviations, both coding calls and both taken
              rather than referred, are written into the step text below.
              tsc is RED on the whole project and it is not mine: two errors
              in frontend/src/features/heatmap/chart/useChartHeatmap.test.tsx,
              a peer session's UNCOMMITTED working-tree edit. My scope is
              green at 55 files and 923 tests.
              2026-08-29, twentieth write: the §13 drift audit, run at HIGH
              effort after the operator asked whether one was needed and
              whether the records could stand in for it. They cannot: only 8
              lines across all 47 commits name a Dnnn, and three of the four
              findings carry none, because a convention tightened in passing
              never becomes a decision somebody records. Four premises
              corrected, no design break, no handback. The heatmap cluster is
              the one bounded corner, read by subject only and named as such
              in §13 rather than left silent.
              2026-08-29T04:00Z, nineteenth write: STAGE 6 IS DONE and the
              §8.1 protocol is closed. The fix review is at
              docs/bias-surface-l2-fix-review.md, tracked at fa107bc0. Its
              three minor findings are all applied, each CONFIRMED against
              the file first rather than taken on the leg's word, because
              the leg ran with a dead Bash tool and every claim in it is an
              analytic trace rather than an executed pass.
              2026-08-28T20:58Z, eighteenth write: the fix review is
              DISPATCHED and running. Logged in the turn it happened, with
              the report path, the commit it reads, the sha-list scope and
              the one `ls` that shows whether it left anything behind. The
              model diverges from the peer's bbbc0eb3 ruling on purpose and
              the reasoning is in NEXT.
              2026-08-28T20:52Z, seventeenth write: D469 written, so the
              record half of stage 5 is closed and only the Fable-at-xhigh
              fix review is left. The full Python gate was re-run on the
              FINAL tree for that row rather than reusing item 5's numbers:
              ruff clean, 7,128 passed and 27 skipped.
              2026-08-28T20:33Z, sixteenth write: §8.2 item 8, M4,
              landed. ALL EIGHT ITEMS OF §8.2 ARE NOW DONE.
              2026-08-28T20:25Z, fifteenth write: §8.2 item 6, F-M1,
              landed. The stage 4 handback happened just before this stamp,
              so the session is back at Opus high and item 8 is unblocked.
              2026-08-28T20:18Z, fourteenth write: M4 RATIFIED as option 1
              and SCOPED into §8.2 item 8, with the restore written into L3
              step 10 and the ruling registered in
              tasks/operator-rulings.md. NOTHING WAS IMPLEMENTED: the
              operator holds implementation until effort drops back to high,
              so the deletion and its test arm are still owed.
              2026-08-28T19:39Z, thirteenth write: §8.2 items 4 and 5
              landed. ⚠️ This stamp is EARLIER than the twelfth write's and
              the writes are still in order: 19:39Z is true UTC from
              [DateTime]::UtcNow, and the stamps above it are local time with
              a Z appended, so they read two hours fast. Every stamp from here
              down is the inflated kind. Do not "correct" this one forward.
              2026-08-28T19:58Z, twelfth write: §8.2 items 1 to 3 landed.
              Eleventh, 18:41Z: stage 3 closed and §8.2
              written. The review is at docs/bias-surface-l2-review.md with a
              caller verification section appended to it. Seven findings
              CONFIRMED, one (M4) referred to the operator, one new one (B4)
              added from a DB read the reviewer could not run. Tenth, 18:04Z,
              was the stage 3 dispatch, logged in
              the turn it happened. Ninth, 17:52:25Z, was L2 closed, mutation
              pass included. Eighth, 16:04:11Z, was L1 closed, steps 3 and 4 red at
              9b8eda6c and green at 8b21ba2c. Seventh, 15:41:06Z, was L1 step 2
              green at d4ee1380. Sixth, 15:07:34Z, was the review protocol
              (§8.1), by operator ruling: the implementer STOPS before any
              reviewer dispatch. Fifth, 14:54:49Z, was the effort-gap audit,
              committed with the sixth at e2c5b468.
DONE:         THE L4 MUTATION PASS, 13 mutants, 12 killed and 1 equivalent.
              The spec is scratchpad/mut_l4.json, not the repo, so this table
              is the record.
              DRAW (pins.ts), 9 of 9: N1 the hover comparison dropped so every
              mark extends; N3 and N4 the low and high cull bounds dropped
              SEPARATELY, each killed, which is what a single two-sided arm
              could not have shown; N5 a missing level defaulted to the range
              top rather than culled; N6 the level read off the oldest member
              instead of the group lead; N7 the stub length and N8 the
              terminus width retuned; N9 the terminus drawn on a stub too;
              N10 the save and restore around the dash removed; N11 the
              restated stroke style dropped, so the terminus inherits what the
              restore put back.
              SEAM AND WIRING, 3 of 4 plus 1 equivalent: N2 the
              changed-comparison dropped, killed by the second-identical-
              resolve arm AND BY NOTHING ELSE; N12 a non-emission mark leaving
              the last tether extended. N13 SURVIVED and is equivalent, with
              the ordering it rests on cited in LAST UPDATED.
              ⚠️ N7 AND N10 EACH FELL TO FOUR ARMS and N11 to one. The narrow
              kill is the honest one to read: the stroke-style restatement is
              held up by a single arm, and that arm exists only because the
              spy was fixed to restore the style the way a real canvas does.
              Gate on the closing tree: tsc clean, 79 files and 1,204 tests
              green across chart, intel and store.
              ALL OF L4, steps 13 and 14, six commits.
              STEP 13, red 96a5675c, green bd937dfe. The red ships the STUB
              rather than nothing at all, on the peer convention from
              e1b3153f: with no tether whatsoever four of the seven arms crash
              on an empty array instead of failing on a value, and a crash
              does not say which arm is asserting what. So the stub is the
              minimal default, three arms fail on values and four are
              controls. `hoveredMark.ts` is a NEW FILE and the seam is a plain
              module ref: the draw pass reads it inside a frame and the writer
              sets it outside one, so a subscription would only add a render
              to a value the next frame re-reads anyway, and the engine's
              hover sink holds exactly one subscriber which is already taken.
              THE TERMINUS, red 0a8dddf7, green 8b13ab2f. A dotted line that
              merely stops reads as an unfinished stroke rather than as a
              reading placed at a price, so an extended tether ends on a 9px
              solid tick and a stub ends on nothing.
              STEP 14 WIRING, red d758e6f1, green 3552048a. Six arms, five
              failing on values and one green on arrival as a control. The
              hook publishes the group LEAD's code and asks for one redraw
              when it moves, and clears on the way out, on a mark that is not
              an emission, and on an armed tool.
              🔑 THE LOAD-BEARING ARM IS THE SECOND IDENTICAL RESOLVE ASKING
              FOR NO REDRAW. It is the only one of the six that fails when the
              comparison goes, and without the comparison c309b621's reverse
              edge closes the cycle: hover to redraw to draw to resolve to
              hover, unbounded.
              Gate on the closing tree: tsc clean, 79 files and 1,204 tests
              green across chart, intel and store.
              THE L3 MUTATION PASS, 15 mutants, 14 killed and 1 equivalent.
              Specs and the driver are in the session scratchpad, not the
              repo, so the table below is the record.
              DRAW (draw.test.ts), 5 of 5: M4 the capsule circumradius
              flattened to 1; M7 the collapse dropped, back to one capsule
              and one hit per emission; M8 the sort reversed to oldest-first;
              M8b the sort dropped for arrival order; M9 the capsule drawn
              from the oldest member. M7 fell to three arms, M8 and M8b to
              two each.
              CARD (markerCardContent.test.ts), 6 of 6: M5 the meter emitted
              as undefined rather than omitted, which is the shape a bare
              toEqual would miss; M6 a level row printed unconditionally; M10
              every older line toned bearish rather than by its own side; M11
              the time span dropped; M12 a missing older score printed as
              0.00; M13 slice(1) widened to the whole group, so the lead is
              printed twice, killed by five arms.
              ROUTING AND PARSER, 3 of 4 plus 1 equivalent: M2 the routing
              key flipped from the emission flag to a missing price, killed
              by three arms; M3 the reasoning pass-through dropped, which is
              the one owed here because a required field is not red-first;
              M1b entry_price dropped outright, killed by three arms. M1,
              step 8's own named mutant, SURVIVED and is equivalent, with the
              reason and the gap it exposed in LAST UPDATED.
              BOARD, 1 of 1: M1c the board choosing its level cells on the
              price rather than the emission key, killed ONLY by the fixture
              strengthened at a8cde213 and green on HEAD before it.
              Gate on the closing tree: tsc clean, 79 files and 1,190 tests
              green across chart, intel and store.
              L3 step 12 RED at b1721010, GREEN at bbfa10ec. Seven failing
              arms, seven green, plus THREE green on arrival as controls: two
              bars stay two capsules, two hit entries hold one member each, and
              a single member still renders exactly as it did.
              The hit payload is `BiasGroup`, a NON-EMPTY TUPLE, so the member
              the capsule is drawn from is a type rather than a comment.
              ⚠️ L4 THEREFORE READS `mark[0].levelPrice`, not `mark.levelPrice`.
              The group is SORTED by time rather than left in arrival order, and
              the hit arm asserts the same answer from BOTH push orders, because
              a hydrate can deliver an older emission after a newer one.
              The canvas spy gained `rectArgs` and kept `rects` as the count the
              older arms read. The clip rect's height IS the conviction, so
              without it "one capsule" is assertable and "at the latest score"
              is not.
              tsc -b clean; 55 files and 952 tests green across
              src/features/chart and src/store.
              L3 step 11 RED at 4a3dfdd2, GREEN at 894d6b13. Eleven failing
              arms, eleven green. The capsule pushes a hit entry, the card has
              a `bias` case, `MarkShape` has its sixth member and
              `MarkerCardContent` has its optional `meter`. `hitR` and `r` are
              two separate numbers here and that matters more than on any other
              mark: the capsule is the only one wider than it is tall, so one
              field carrying both would put the card 4.5px off the glyph.
              ⚠️ `CIRCUMRADIUS.capsule` is the ONE aspect-dependent entry in
              that map. Every other multiple is shape-intrinsic and holds at any
              size; this one is 18 x 13 over its half-height, so
              re-proportioning the capsule silently invalidates it and nothing
              else would catch that. The comment above it says so.
              ⛔ §6 M2 IS SETTLED AND §4.3 ITEM 2 DROPS TO L5, under M2's own
              fallback rule. The opposing score is one line inside
              `emission_check`, where the ledger is in scope, and NINE sites
              from `EpisodeEmitter.build`, which takes an `EmissionDecision` and
              never sees a ledger. Five of those nine are Python that L1 never
              touched and four are inside L1's CLOSED, six-stage-reviewed wire.
              `meter` therefore carries `value`, `gate` and `tone` and OMITS an
              `opposing` key rather than declaring it `undefined`, so L5 adds a
              key rather than changing one. Not deferred silently: it inherits
              §10.2, so if L5 does not ship, item 2 does not either.
              ⚠️ THE DEVIATION IS `BiasPinLive.reasoning`, one field, and it is
              written into step 11's text. §4.3's bubble wanted four structured
              fields and three of them have NO wire field to rebuild from; the
              server already composes that sentence by arithmetic and
              `SignalCard.biasReasoning` already parses it, so the card prints
              it. Zero Python moved, and there is now no TypeScript sentence
              that can disagree with the one Telegram sent.
              ⚠️ THREE ARMS WERE GREEN ON ARRIVAL and are controls rather than
              red-first: the gear-off push, the absent meter and the absent
              level row. The absent-meter arm asserts `'meter' in c` and NOT
              `toBeUndefined`, because `toEqual` ignores an undefined-valued key
              (§12 row 11) and a writer setting `meter: undefined` would pass a
              comparison while drawing an empty bar.
              The `reasoning` pass-through is NOT red-first by construction, and
              is owed to the L3 mutation pass on the F-B3/F-B4 precedent.
              Card rows wrap now (`pre-wrap`, not `normal`: the LQM cluster row
              spaces two of its three figures with a double space that `normal`
              collapses) and `.mkcard` is bounded at 320px.
              Gates: `npx tsc -b` clean; 55 files and 942 tests green across
              src/features/chart and src/store. ⚠️ The FULL frontend run has 3
              failures in src/features/heatmap/engine/regions.test.ts and they
              are NOT mine: `git status --porcelain` shows the peer session's
              uncommitted HeatmapEngine.ts against their own committed test at
              601de084. Named, not touched.
              L3 step 10 RED at d87af4fc, GREEN at 96075950. Five failing
              arms, five green. The capsule is built from arcs and lines
              rather than `roundRect`, so the ends are the circle step 11's
              hit radius is derived from and one path serves the fill, the
              clip and the stroke; the conviction fill is CLIPPED because a
              rect squares off the rounded ends at most heights. `PinsState`
              gained `bias` here, which is the field step 9 handed forward,
              and that cost `bias: []` on ten inline literals in
              overlays/draw.test.ts. The spy gained a `fillStyles` record and
              a no-op `clip`, which is what makes "no accent, ever"
              assertable rather than assumed.
              ✅ §8.2 ITEM 8 IS FULLY CLOSED: the popover checkbox is back in
              the same commit that gives it a reader, which is the whole
              basis on which deleting it was ratified.
              L3 step 9 GREEN at 695924eb. The routing keys on
              `episodeEmission` and the price check moves below it, so a
              flagged card builds a `BiasPinLive` and skips the signal ring
              while an unflagged one still needs a price. `syncSignals` gains
              a second dedup key and redraws when either moves, and the DEV
              probe returns the marks whole.
              L3 step 8 RED at 935a0a30, four arms, two of them failing on a
              value. The seam is `deriveSignalPins`, a pure exported function
              extracted from the sync closure, which no test and no probe can
              reach; the extraction is behaviour-preserving, which the 921
              other green tests are the evidence for.
              ⚠️ TWO DEVIATIONS FROM THE STEP TEXT, both mine, both coding
              calls under the 2026-08-15 ruling. (1) The `BiasPinLive` type
              and the empty `bias` array ship in step 8's RED, not step 9,
              following the convention e1b3153f states: a red must fail on a
              value rather than on a missing import. (2) `PinsState.bias`
              moves OUT of step 9 and into step 10. Nothing reads it until
              the draw exists, and adding it now would edit eleven inline
              call sites in overlays/draw.test.ts for a field with no reader.
              §8.1 stage 6, the fix review's own findings, at a1b38f82.
              The leg DIED on the account session limit, and the report
              survived anyway because the agent definition makes the report a
              RUNNING record rather than a final artifact: 21,140 bytes were
              already on disk, verdict included, when it was killed. Tracked
              at fa107bc0. ⚠️ ITS BASH TOOL WAS DEAD FOR THE WHOLE RUN, the
              second leg in a row on this plan, so it executed nothing and
              every mutant claim in it is an ANALYTIC TRACE. All three
              findings were therefore re-confirmed against the files here
              before being acted on, and all three held.
              F1, and it is the one the dispatch asked for, a realistic defect
              on a changed line that none of the 34 mutants catch:
              episode_emission.py:317's `getattr(exc, "leg", None)` default
              was unpinned. The two named-leg arms drive fan_out, so `exc`
              always HAS `.leg` and the default never evaluates; the one
              plain-callable arm never read `leg` at all. FIXED with three
              lines in test_a_delivery_failure_does_not_cost_the_stored_row,
              and the mutant `getattr(exc, "leg", "telegram")` now fails
              exactly that arm with the other 32 green, which is what proves
              it was a real gap and not a duplicate of the pair at :860/:877.
              F2: app/App.tsx:43 passes `facts[active]?.root_symbol ?? null`
              and NO test reads that argument, so rewiring it to `.instrument`
              would darken the whole bias surface with all six F-B4 arms and
              all 34 mutants green. ⚠️ NOT FIXED BY AN ARM, and that is
              stated rather than glossed: no test imports App, and jsdom has
              no WebGL2 so the shell will not mount, which makes an
              App-render harness disproportionate and brittle for one
              argument. TAKEN INSTEAD, and it is stronger than the reviewer's
              suggested comment: the parameter is RENAMED
              `instrument` -> `root` at useSignalFeed.ts:65. The value was
              already called `root` by the helper it feeds
              (`belongsToProduct(cardInstrument, root)`), so the old name was
              the actual invitation to the bad edit, and `belongsToProduct(
              c.instrument, root)` now reads correctly at the two call sites
              where the card's own instrument sits beside it. A rename cannot
              CATCH the regression the way an arm would; it makes it read as
              wrong at the point where it would be written. Pure rename, no
              behaviour, so no red-first.
              F3: §8.2's item 2 row named tests/signals/test_repository_
              sessions.py, which does not exist. The F-B4 python arm is in
              tests/test_signals_product_scope.py, which is what the DONE
              block and D469 both already said. One cell, corrected, and it
              matters because §8.2 is the document stage 6 executes from.
              ⚖️ THE LEG ALSO REFUTED 12 SUSPICIONS and they are listed in
              its own report. Do not re-open them; the F-B2 cap in particular
              is intact at useSignalRange.ts:147-149 and still pinned.
              §8.1 stage 5, the fixes. Stage 3's close is committed at
              99e1ac1d, which is where docs/bias-surface-l2-review.md became
              tracked.
              §8.2 item 6, F-M1, at 7abee443. Three prose edits were
              planned and only ONE was needed, which is the finding. The
              comment landed above _ws_deliver in main.py: the WS leg is
              best-effort by construction because broadcast_payload swallows
              everything (server.py:1111-1120), so a WS outage cannot reach
              fan_out's caller and surfaces only in that method's own
              "Error broadcasting payload" at server.py:1118. §5 step 3's
              re-raise justification was already struck in the thirteenth
              write. ⚠️ AND fan_out's docstring NEEDED NO EDIT, which was
              checked rather than assumed: item 5 rewrote it into a
              CONDITIONAL claim, that a leg which fails is named to the
              caller, and that is true. It never claimed every leg can fail,
              and fan_out is generic, so teaching it about broadcast_payload
              would be the wrong direction. No test, deliberately: there is
              no behaviour change to pin and inventing one would be the
              tautological kind.
              §8.2 items 1 to 8 are RECORDED at THIS COMMIT as D469 in
              docs/work-inventory.md, which is what AGENTS.md owes for an
              autonomous fix taken on the operator's behalf: the ruled-out
              causes as well as the found ones, both REJECTED alternatives on
              F-M1 and M4, the four red-before-green sha pairs, 34 of 34
              mutants, and the full-tree gate re-run on the FINAL tree rather
              than item 5's stale numbers (ruff clean, 7,128 passed and 27
              skipped). Per D298 the M4 ratification is recorded there as a
              recommendation of mine that the operator took.
              §8.2 item 8, M4: scoped at f17c6428, red at 9962ee83, green at
              ab8a19a5. The inert Bias checkbox is gone from the pins
              gear, 7 lines out of OverlayPopover.tsx and nothing else moved,
              exactly as the scope's table said. The operator ratified option
              1 and per D298 the call stays mine.
              The scoping measured the blast radius rather than estimating
              it, and it is SMALLER than the finding implied: NO test arm
              existed to break, overlaySettings.ts does not move at all
              because the list still reads the key, and there are no orphaned
              imports. It also found the half the original finding missed,
              which is that the control is not merely inert but MISLABELLED
              BY LOCATION: it was the fifth row in a group of four chart-pin
              toggles and the only one that changes a different panel. That
              is what rules out option 2 as well as motivating option 1.
              The arm asserts the SET, not the absence, so L3 step 10 amends
              it from four names to five rather than deleting it.
              4 of 4 mutants killed, and TWO of them are the point: M4-3
              (typo one label) and M4-4 (swap Reactions out for Bias) both
              hold the COUNT at 4, so they are killed by the name loop and
              the Bias-null line alone. Without those two the arm would have
              been a length check wearing a set check's name.
              tsc -b clean; 79 files and 1157 tests green across
              src/features/chart, src/features/intel and src/store.
              §8.2 item 5, F-M2: red at 2a11ad65, green at 66831801. The
              delivery log now names the leg. fan_out takes (name, leg) pairs
              and raises DeliveryLegError naming the FIRST leg that failed,
              chained from that leg's own exception, and the service reads
              `leg=getattr(exc, "leg", None)` so a plain single callable
              still logs honestly rather than lying about a leg it has not
              got. The four existing arms moved to the named form in the red
              commit, ordering unchanged; the two that pinned exception
              IDENTITY now pin it through __cause__, which is the one
              semantic this deliberately changes. TWO new arms, not one: a
              single arm passes on a hardcoded name, and M2-4 (self.leg =
              "telegram") is killed by the second alone. 7 of 7 mutants
              killed. 480 tests green in tests/signals; ruff clean uncached.
              §8.2 item 4, F-B1, THE BLOCKER: red at 0853dda5, green at
              712c240f. initialSessions takes the newest ordinary session AND
              the newest emission one and asks for both. Emissions are NOT
              filtered out, which would have undone L2. The two picks are
              held apart by KIND rather than by position, and that is not
              decoration: mutant B1-2 (drop the different-kind guard)
              SURVIVED the first pass, because a two-entry fixture already
              happens to hold one of each. The arm that kills it puts two EP
              sessions ahead of the AI one, which is the ordinary shape after
              a quiet day. 6 of 6 killed; 350 tests green across
              src/features/intel and src/store.
              §8.2 item 1, F-B3, at fb0831c6: three arms holding
              episode_emission and the wire status apart, since every fixture
              in that file had set them together. 5 of 5 mutants killed.
              ⚠️ ONE OF THE FIVE WAS FOUND BY THE PASS, NOT PREDICTED: the
              first arm asserted column placement only, which left the card's
              own three branches (meter, badge, LEVEL-only geometry) free to
              route on the status. The arm now asserts the rendered treatment
              too, and a fourth arm was added for IntelPage's strip, which the
              board arms could not reach. Null control green at 14.
              §8.2 item 2, F-B4: the two-instrument-form dependency, pinned on
              both sides. Python in tests/test_signals_product_scope.py
              (TestBothInstrumentFormsShareOneScope, an EP row at GCZ6 and an
              AI row at GCZ6:COMEX returning under ONE unscoped-prefix read),
              TypeScript in the new
              frontend/src/features/intel/useSignalFeed.test.tsx. 6 of 6
              mutants killed: qualified-only and bare-only scoping on each
              side independently, the vacuous `return true`, and the D460
              capture group with EP outside it. The last of those is killed by
              the new arm ALONE, which is what makes it load-bearing rather
              than incidental. No production code moved.
              §8.2 item 3, F-B2: red at 3052e686 (two arms, the empty state
              absent and the banner reading 120), green at 770644f6. One
              `shown` derived beside `showBias` and read by all three
              counters, so a future counter has one thing to read rather than
              a fourth chance to pick the wrong list. The M5 arm in
              SignalBoard.range.test.tsx had ASSERTED the cap, so it encoded
              the defect and was rewritten as part of the red. RANGE_CARD_CAP
              became an orphan import in SignalBoard.tsx and was removed with
              it. 6 of 6 mutants killed, each site reverted alone so no
              counter can be covered by another, and B2-2 is what proves the
              switched-on arm is a control rather than decoration.
              tsc -b clean; 34 files and 346 tests green across
              src/features/intel and src/store.
              L2, the list, all three steps.
              Step 5 red at fe65b3d5: SignalBoard.bias.test.tsx, 7 arms,
              driving the real parseSignalCard over the wire shape
              to_signal() produces so a drift at either end lands here. The
              red captured F14 and F12 in one rendered string,
              `▲ LONGLOWEMISSIONENTRY—STOP—28 May 22…`. Step 6 green at
              e1d08875: the six keys REQUIRED on SignalCard, parsed with
              `episode_emission === true` rather than key presence, and the
              cost was exactly the one literal at signalReducer.test.ts:17 as
              predicted. Step 7 red at 69b5c0f0 (4 gate arms, pinsGear.bias,
              and three PinsGear literals in draft.test.ts that tsc found)
              and green at 7621ed4f (board split, control, popover checkbox).
              The mutation-pass fixes are at a3beea00.
              derivedStatus is left untouched, per step 6: every routing site
              reads episodeEmission, so a later status rename cannot turn a
              bias mark back into a tradeable signal.
              Mutations, 7 killed and each by exactly its predicted arm:
              the meter fill drawn from the gate (the meter arm); the F14
              split dropped, `lifecycle = signals` (the ACTIVE-column arm and
              the switched-off arm); showBias ignoring the switch (the
              off-by-default arm); the levels block always rendering entry and
              stop (the `toEqual(['LEVEL'])` arm); the BIAS badge never
              rendering (the badge arm); IntelPage's emission guard removed
              (the strip arm). ⚠️ The EIGHTH was an EQUIVALENT MUTANT and is
              the finding worth carrying: `bias: bool(pn.bias, ...)` cannot be
              mutated, because withOverlayDefaults spreads `pn` over the
              defaults at overlaySettings.ts:214, so pn.bias is never
              undefined and the fallback is dead code for EVERY pins key. My
              own comment had named that fallback as the mechanism delivering
              false to a legacy gear, which was wrong; it now names the
              spread. Retargeted to OVERLAY_DEFAULTS.pinsGear.bias, and that
              one partially survived on a FALSE GREEN of my own making: the
              afterEach wrote a hardcoded false, so the off-by-default arm was
              reading its own reset. It resets to withOverlayDefaults() now
              and the arm fails under the mutant as it should.
              Gates: tsc -b clean on everything of mine, 33 files and 354
              tests green across src/features/intel, src/store and
              OverlayPopover.test.tsx. No Python moved in L2, so L1's full
              suite and ruff run stands.
              L1, the wire, all four steps.
              Steps 3 and 4, the two delivery legs. Red at 9b8eda6c
              (tests/signals/test_episode_emission.py, 4 arms, all stopping at
              `ImportError: cannot import name 'fan_out'`). Green at 8b21ba2c:
              `fan_out` in signals/episode_emission.py awaits each leg in its
              own try and re-raises the FIRST failure after every leg has run,
              and main.py passes `fan_out(bot.broadcast_signal, _ws_deliver)`.
              The WS leg builds a `SignalGenerated` it never publishes and
              hands the frame to `ws_server.broadcast_payload`. main.py has no
              tests, so the frame expression alone was probed once against a
              real `EpisodeEmission.to_signal()` payload: SIGNAL_CREATED,
              status EMISSION, all six bias keys present, 569 bytes of valid
              JSON. Mutations, 4 of 4 killed and each by the arms predicted:
              drop the try (3 fail, the order arm correctly survives); contain
              but never re-raise (the same 3, and the service-log arm is what
              makes the re-raise load-bearing rather than decorative);
              re-raise the LAST failure (only the first-failure arm); reverse
              the leg order (all 4).
              Steps 1 and 2, the wire keys. Red at 0e28287e
              (tests/websocket/test_signal_bias_keys.py, 4 of 7 arms failing:
              the live frame labelled an emission ACTIVE and neither path
              forwarded the five payload fields). Green at d4ee1380:
              `_history_signal_status` renamed to `_signal_status` and called
              from the live branch too, and the two passthrough tuples
              replaced by ONE `_PASSTHROUGH_KEYS`, since their drift is what
              F4 and F5 were. Full suite 7121 passed, 27 skipped, and
              `ruff check --no-cache src scripts tests` clean; the
              pre-existing live/history parity arms at
              test_history_signal_attempts.py:364-412 stay green untouched.
              Mutations, 3 of 3 killed and each by exactly its predicted arm:
              drop `episode_emission` from the tuple (the two presence arms
              and the verbatim arm); revert the live status line (the live
              EMISSION arm); return EMISSION ahead of an explicit status (the
              explicit-status arm, which is the one pinning the rename).
              The effort-gap audit is committed at e2c5b468.
              Earlier: this plan's precondition shipped as
              a9214d83 (D464, per-product conviction thresholds) and 6b0af4a8
              (ledger 8.27). The arming edit to both draft templates is
              committed as ec9481f5 (D465). All three product containers were
              then restarted one at a time, ES at 12:42:42Z, NQ at 12:43:41Z
              and GC at 12:43:49Z, each cleanly: no traceback, no TemplateError
              and no unresolved skill token in any boot log.
              Confirmed by §11.6, both ends measured. The direct in-process
              echo has NOT been seen yet and is redundant, not outstanding.
NEXT:         ▶ §8.1 STAGE 4 IS RUNNING, at high. The fix list is the table
              at the end of docs/bias-surface-gate-1.md. Order, and it is
              NOT the finding order:
                 1. F-G5 dead fields        ✅ 6cab7afc
                 2. F-G3 group lead         ✅ 6817400d red, 0a3df830 green,
                                               mutation 2/2
                 3. F-G1 shared-bar hit     ✅ 14e2c445 red, 904e1063 green,
                                               mutation 2/2
                 4. F-G4 screen-space group ▶ NEXT. pins.ts `biasGroups`
                                               keys on visibleIndexForTs, so
                                               two emissions in adjacent bar
                                               slots draw as two capsules
                                               18px wide in a gutter that is
                                               ~1.4px per slot at the 1M
                                               range. Arms at 10px and
                                               sub-18px spacing; mutate by
                                               widening the threshold to 0.
                 5. F-G2 three-way resolver LAST, and deliberately: the peer
                                               has an uncommitted edit in
                                               useOverlayData.ts, so a
                                               path-scoped commit there
                                               would sweep it in. Re-check
                                               `git status --porcelain --
                                               frontend/src/features/chart/
                                               useOverlayData.ts` before
                                               starting it.
              Then F-G6 to F-G11, the six Opus minors, taken only if they
              survive a look while the five above are worked.
              Then the §8.1 stage 5 handback: FABLE at xhigh as the fixes
              reviewer, OPUS at high for anything it finds.
              Then the Dnnn rows for the council calls. Highest allocated
              in docs/work-inventory.md at last check was D475, the peer's.

NEXT:         ▶ STAGE 5 IS DONE. §8.4 items 1 to 8, red first, each with
              the arm and the mutant §8.4 names against it. Both operator
              items are answered, so nothing is waiting on anyone.
              THE ORDER, and it is not §8.4's numbering:
                 1. F1 hover singleton      ✅ 6987647e red, 152b9b81 green
                 2. F2 sort tie-break       ✅ 7c506c3f red, 2d16f86c green
                 3. F3 + F4 the canvas spy  ✅ f3415cb6
                 4. re-run BOTH mutation sets, L3 and L4  ✅ 5/5 and 12/13
                 5. F5 timezone             ✅ 7208273f, 6410b8c6, f9a25b32
                 6. F6 fail-open side       ✅ 67354332 red, a0ba6c69 green,
                                               mutation 2/2
                 7. F7 dead fields          ✅ 655d8fe2, tsc -b clean
                 8. O3 grow the band        ✅ 51e1154d red, 6feff573 green,
                                               526a155e arm, mutation 4/4
              ▶ ALL EIGHT ARE DONE. Stage 5 is closed and the next action is
              the push, then the fix review.
              ✅ F6 AND F7 UNBLOCKED AND LANDED. The peer released every
              file at 5ed9b6df, so `git status --porcelain -- frontend/src`
              returned nothing and both items ran back to back. F6 resolves
              the side the three ways SignalBoard.tsx `sideOf` does and
              skips the pin on the third, because a capsule is a direction
              and has no neutral rendering to fall back to. The ordinary
              signal path at useOverlayData.ts keeps its own two-way
              ternary: it predates this plan and §8.4 scoped only the bias
              site. Two mutants, both killed - the fail-open ternary
              restored, and the LONG mapping inverted, which is what makes
              the positive control arm load-bearing rather than decorative.
              F7 removed both fields from BiasPinLive, the producer, the
              redraw key and six fixture sites, keeping the parse in
              signalCard.ts because that is the wire contract.
              ✅ BIAS_ROW IS LOAD-BEARING, checked rather than assumed
              after TIME_CHIP_ROW turned out not to be. Offset 1 to 4 kills
              13 arms across ChartEngine.test.ts and draw.test.ts. So the
              O3 lesson is specific to the chip, not general to the pair.
              ⚠️ O3 BROKE FOUR MIRRORS, NOT THE TWO THIS BLOCK PREDICTED,
              and the two it did not predict are the ones to remember. The
              known pair (ChartEngine.test.ts :1560 and :3015) now import
              PAD_B instead of mirroring it, and so does plotFrame.test.ts.
              The third is chartLayout.contract.test.ts, which SCRAPES the
              declaration out of the source with a regex anchored on
              `^const PAD_B = `, so adding `export` broke it without
              touching its subject; no grep for the number 26 finds that.
              The fourth is src/test/fixtures/mockup-golden.json, whose
              three gutter tops all move because the plot is 3 px shorter.
              🔑 THE FIXTURE WAS RE-BASED UNDER A PREDICTION, NOT
              REGENERATED. Each new value was predicted as the pure pad
              projection 18 + (old - 18) * 773/776 BEFORE it was measured,
              and all three landed within 0.004 px. That is the only thing
              standing between a re-base and a laundered regression, so do
              it that way if the pads ever move again.
              🔑 AND THE MUTANT §8.4 NAMED IS NOT SUFFICIENT. "Restore
              either value" is killed by an arm that is pure arithmetic over
              two exported constants, which cannot see whether the RENDERER
              reads them. A fifth mutant putting the old literal back at the
              draw site, both constants left correct, SURVIVED all 149 arms.
              526a155e adds an arm that renders a crosshair frame and reads
              the chip's baseline back, and that kills it. Generalise it:
              exporting a constant so a test can assert on it creates a
              second thing to keep in step, and the arithmetic arm cannot
              tell you the two agree.
              ✅ THE PEER'S NEWS TABLET DOES NOT COLLIDE WITH O3, checked
              rather than assumed once they landed it: NEWS_H is 15 with
              NEWS_RISE 2, so the tablet spans band rows -2 to +12 and its
              bottom aligns with the capsule's. It shares the capsule's rows
              and draws under it, so it needs none of the chip's. If that
              ever changes, extend the collision arm with a NEWS_ROW rather
              than re-deriving the band by hand.
              ✅ THE STAGE 5 FIX REVIEW IS BACK AND ITS VERDICT IS SHIP.
                 Report committed at a7c000ab BEFORE anything was acted
                 on. 7 raw findings culled to 2 minor, 4 refuted, 1 open.
                 BOTH MINORS TAKEN at 5d93cb75, with D474 and DE-44.
                 - the redraw key's comment promised a surface growing
                   into L5, which D471 dropped; it now names the whole
                   interface, which is the invariant it actually holds.
                 - the signal pin's two-way fail-open STAYS and is now
                   MARKED. The reviewer argued the surface left open is
                   the HIGHER risk one, since a signal pin draws at a
                   price and reads as a tradeable call, and it is right.
                   The fix it implies still loses: skipping an unknown
                   side there REMOVES a pin a trader may hold a position
                   against, and §8.4 is a closed list the operator
                   ratified, so widening it after the review had run
                   would ship the widened part ungated. D474 carries the
                   argument; DE-44 carries what is owed, which is one
                   resolver with the fail-open as a named default.
                 ⚠️ ITS KILL CLAIMS ARE ANALYTIC, NOT RUN. The Bash tool
                 was dead for the whole leg, probed three times, so it
                 executed no vitest, no tsc, no mutation and no git.
                 The mechanical close is the caller's and IS RUN: tsc -b
                 clean, vitest 188 files and 2373 tests green.
                 ⚠️ ONE ITEM LEFT OPEN BY IT, deliberately not chased:
                 pins.ts:332, the capsule outline width, has no arm it
                 could find. Not a §8.4 claim; it needs a mutation run
                 to settle and belongs to whoever next opens that file.
                 ▶ THE DISPATCH AS LOGGED WHEN IT WAS RUNNING, kept
                 because the resume facts outlive the run:
                 report:   docs/bias-surface-l4-fix-review.md
                 reviewing: 2a76d420, which is HEAD at dispatch, so its
                            citations resolve with
                            `git show 2a76d420:<path>` and NOT against
                            the working copy once this moves again.
                 scope:    the fourteen commits that implement §8.4
                            items 1 to 8, named in the prompt oldest
                            first. The peer's news-mark commits are
                            interleaved in that range and are excluded
                            explicitly.
                 asked:    does each arm pin its fix the way O3's did
                            not; is F6's scope call wrong; can F7's
                            shortened redraw key suppress a redraw; and
                            trace-to-request over §8.4.
                 did it leave anything behind:
                            ls docs/bias-surface-l4-fix-review.md
                 ⚠️ IF THAT LS IS EMPTY the review is LOST, not
                 pending. Re-dispatch fresh rather than resuming it.
              ▶ THE PUSH GATE, run 2026-08-31 before the review closed.
                 range a508a46f..2a76d420, 47 commits from three
                 sessions, 52 files. Secret scan clear, zero .env paths.
                 ruff --no-cache clean. Frontend 188 files and 2373
                 tests green, tsc -b clean. The Python suite is running
                 suite came back 2 FAILED, 7089 PASSED, 1 skipped, and
                 both failures are the peer's committed NEWS_STATE
                 red-first in tests/websocket/test_frontend_contract.py.
                 Attributed with git log on frontend/contract/
                 ws_contract.json rather than assumed; this task touched
                 no Python at all. Identical to the previous window's
                 full run, so nothing moved.
                 ⚠️ THE FIRST RUN USED -x AND THAT WAS A MISTAKE worth
                 not repeating: it stopped at the first NEWS_STATE
                 failure with ~370 tests unrun, which cannot answer
                 whether anything ELSE is red. A push gate needs the
                 WHOLE failure list, so the run was repeated without it.
              ▶ THE COMMAND THAT SHOWS WHERE THIS STOPPED:
                 git log --oneline -12 -- frontend/src/features/chart
                 Each item lands as a red commit then a green one. The
                 first subject with no matching green is where to resume.
              ▶ AFTER STAGE 5, unchanged from the protocol: dispatch the fix
                 review as opus-phase-reviewer with model 'fable', which
                 supplies xhigh from its own frontmatter, so do NOT pass an
                 effort. Report docs/bias-surface-l4-fix-review.md, negation
                 already committed. Then stage 6 at Opus high for anything
                 it finds.
              ⚠️ F3 AND F4 ARE ONE COMMIT AND THEY RE-OPEN THE MUTATION
              RECORD. Both change the canvas spy. A spy that models more can
              change which EARLIER mutants were being killed vacuously, so
              re-run BOTH the L3 and the L4 sets after that commit rather
              than trusting the 14-of-15 and 12-of-13 already recorded.
              ⚠️ READ THE RANGE, DO NOT TRUST A LIST OF SHAS HERE. The
              three this line used to name are pushed. `origin/main` moves
              under a hold and the peer commits into the same range, so
              `git log --oneline origin/main..HEAD` is the only honest
              answer and two of what it returns are the peer's news work.
              ✅ THE THREE MEASUREMENTS NEITHER LEG COULD RUN ARE DONE and
              are in the review doc: the entry_price query that closes M1,
              the same-second tie count that sizes F2 at zero occurrences
              in 387 signals, and the conviction range that sizes O3.
              LEG A, OPUS. `opus-reviewer`, no model override, so Opus 5 at
              max from the definition's own frontmatter.
                report:  docs/bias-surface-l4-review.md (tracked, negation
                         committed with the skeleton at b4c08a4e)
                reading: 3552048a. frontend/src/features/chart is
                         BYTE-IDENTICAL between 3552048a and HEAD, measured
                         before dispatch, so its citations resolve against
                         the working copy as well as against
                         `git show 3552048a:<path>`.
                scope:   L3's eight commits 935a0a30 to bbfa10ec and L4's six
                         96a5675c to 3552048a, 17 files and 1,742 diff lines.
                         Heatmap and src/booksmart are the peer session's and
                         were excluded by path.
                left behind: ls docs/bias-surface-l4-review.md, then read its
                         STATUS block, which the leg rewrites on every write.
              ✅ LEG B, CODEX. CLOSED, exit 0, returned 17:20Z.
              gpt-5.6-sol at xhigh, launched from PowerShell.
                report:  docs/bias-surface-l4-codex-leg.md, tracked, its
                         negation committed alongside. Raw and verbatim,
                         Vale fenced off around the capture because it is
                         another program's output. The scratch originals
                         are codex-leg-raw.txt and codex-leg-stream.txt and
                         they still exist, so the tracked copy can be
                         checked against them.
                verdict: fix-first. 4 verified, 7 refuted. Verification in
                         §8.3.
                ⚠️ IT COULD NOT START VITEST. esbuild was denied access
                         resolving frontend/vitest.config.ts, so it claims
                         no test run and none should be read into it.
                         Its git and echo probes did run.
              ⚠️ LEG B IS `codex exec`, NOT the companion wrapper the
              reviewer definition names, and the swap is deliberate. The
              companion spawns its child with shell:true and warns on its own
              stderr that arguments are "not escaped, only concatenated"
              (DEP0190). This brief is 12 KB of markdown carrying pipes,
              backticks, quotes and angle brackets, so passing it positionally
              would have been mangled or would have injected shell syntax.
              `codex exec` takes the prompt on STDIN, which has no quoting
              surface at all. Same model, same xhigh tier via
              -c model_reasoning_effort="xhigh", so this is a transport change
              and NOT the escalation past xhigh that the definition reserves
              `codex exec` for. Flags are separate argv tokens, read-only
              sandbox, no --write.
              ⚠️ BASH IS DEAD IN THIS SESSION AND IN LEG A. Probed twice from
              the main thread (`echo`, then `pwd && git rev-parse`), empty
              both times; leg A probed it twice more and declared it dead in
              its first line, which is what the dispatch asked for. So leg A
              is a STATIC review through Read and Grep, its "Commands I could
              not run" section is part of its deliverable, and the caller runs
              them. This is the third and fourth leg on this plan to hit it;
              the difference is that this time it is declared rather than
              discovered at the end of the report.
              🔑 The gates were therefore measured BY THE CALLER before
              dispatch and handed to both legs: tsc -b exit 0, and vitest on
              src/features/chart 45 files and 853 tests green.
              ▶ WHEN BOTH LEGS RETURN: append the Codex raw output to the
              tracked file BEFORE verifying anything, then verify every
              finding from BOTH legs against the code, per §8.1 stage 3.
              Stage 3's output is a fix LIST written into §8.2's shape, not an
              edit. Then hand back for the drop to high before implementing.
              ⚖️ The effort handback that opened this council is DONE. It
              fired twice: once on the plan's own §8.1 stage 2, and once more
              because the first switch was reported and then withdrawn as a
              false alarm, so the brief was composed a second time at the real
              max. The prompt is scratchpad/council-prompt.md and it is the
              artifact that raise was for.
              ⚠️ AND N13 IS THE ONE THING TO HAND THE COUNCIL DIRECTLY: it
              survived as equivalent on an ordering in ChartEngine.ts that
              this plan's files do not own, so it is exactly the shape a
              second pair of eyes is for.
              ✅ PUSH IS DONE and is no longer owed. The operator lifted the
              hold mid-turn on 2026-08-29 with "you can also push before the
              max council", so it was taken before the council rather than
              after. Pushed f2abd537..dcffbf66, three commits, of which
              00b30f3f is the peer session's and rode along. The scan read
              104,448 diff characters over four files, with no .env path and
              no secret-like added line.
              Steps 8 to 12 are DONE. Their premises were current: the §13
              audit corrected §4.2, steps 9, 11 and 14, and re-confirmed
              §6 M3 against HEAD. A cold reader continuing L3 should read §13
              FIRST, because three of its four rows change a line of code the
              step text used to specify outright, and steps 11 and 14 are
              both still ahead.
              ⚠️ The §13 scope is bounded in one place on purpose: the six
              heatmap commits were read by subject only. If something later
              goes wrong in the pins band's draw order, that corner is where
              to look before anywhere else.
              The stage 3 leg finished; its report is at
              docs/bias-surface-l2-review.md, tracked, with the caller
              verification section appended at the end of it. Read that
              section together with any finding, because it settles both of
              the reviewer's open questions and rejects one of its two
              proposed fixes.
              ⛔ Item 6's rejected alternative, making broadcast_payload
              report failure, STAYS rejected now that item 6 has landed, and
              §8.2 item 6 carries the six call sites and the typed test
              double that decide it. Do not re-open it.
              The mutation driver is reusable and is
              scratchpad/mutate_vitest.py, taking a JSON spec; it restores
              from captured bytes rather than `git checkout --`, and it
              retries an LF anchor as CRLF, which is what the first F-B3 pass
              needed.
              F-N1 is ALREADY DONE in this same write, since the dangling
              §4.6 citation was in this block: it now reads "per step 6".
              ⚠️ TWO items are NOT red-first and that is deliberate, not an
              omission: F-B3 and F-B4 pin behaviour that is already correct,
              so the arm passes on arrival and the evidence it is
              load-bearing is the MUTATION. Every other item is red first.
              ✅ ALL EIGHT ITEMS OF §8.2 ARE DONE. Nothing in the fix list is
              outstanding, so do not re-open one; the two things left in
              stage 5 are the record and the review.
              ✅ THE Dnnn ROW IS WRITTEN: D469, allocated after re-grepping the
              shared counter, which had indeed moved to D468 under the peer
              session's chart-marker work. The duplicated warning that used to
              sit here twice is gone with it.
              L3 step 8's named mutation is STILL OWED and belongs to the L3
              mutation pass, not to the step: make the parser set
              `entryPrice = levelPrice` for an emission, and step 8's test
              must still keep the card out of `signals`. Its second target is
              the routing key itself, flipping `s.episodeEmission` to
              `s.entryPrice === null`, which the fourth arm exists to kill.
              ⛔ NEVER a bare `npm run build`: frontend/dist is the
              live caddy mount. `npx tsc -b` and `npx vitest run` only, both
              run from frontend/ and never the repo root.
              ⚖️ THE MAX COUNCIL IS DEFERRED TO THE L5 CLOSE, NOT NOW, and
              this is a call rather than an oversight. BOTH review legs have
              now recommended escalating to `opus-reviewer` at max, and the
              reason both give is the right one: F-M2 and F-M1 sit on the live
              emission delivery path, which is that gate's territory by this
              project's own routing. What neither leg had is the schedule.
              `opus-reviewer` is defined for a WHOLE-PLAN close and the plan
              is five layers of which two are done, so running it now buys a
              max-effort council over a third of the surface and then owes a
              second one at L5 over the same code plus the rest. The delivery
              path does not reach a trader any sooner for it either, because
              L1 does not deploy without L2 (§3, F14) and nothing here is
              deployed. ⛔ SO THE COUNCIL IS OWED AT THE L5 CLOSE AND IS NOT
              OPTIONAL THERE. If the plan is cut short, or L1+L2 is deployed
              on its own, the escalation comes due immediately and this
              deferral expires with it.
              ✅ STAGE 5'S REVIEW LEG IS FINISHED AND STAGE 6 IS APPLIED, so
              nothing below this line is outstanding; it is kept as the record
              of what was dispatched and what it cost.
              ⚠️ THE MODEL CALL BELOW WAS WRONG ON ITS OWN TERMS AND THE COST
              LANDED: the leg died on the account session limit mid-run,
              which is the exact failure the peer's bbbc0eb3 ruling names as
              its reason for routing a fixes leg to Opus. It survived only
              because the report was already on disk. ⛔ SO IF ANOTHER FIXES
              LEG IS DISPATCHED ON THIS PLAN, RUN IT AS OPUS AT XHIGH with no
              model override, per that ruling. The decorrelation argument
              below is still true and it lost to a spend limit, which is not
              an argument it can answer.
              🚀 STAGE 5'S SECOND HALF WAS DISPATCHED at 2026-08-28T20:58Z.
              The four facts a resume cannot re-derive:
              REPORT PATH docs/bias-surface-l2-fix-review.md, un-ignored in
              .gitignore at 963aa23a. COMMIT THE AGENT READS: HEAD 1bcead58,
              so its citations resolve with `git show 1bcead58:<path>` and not
              against the working copy, which will have moved. SCOPE: an
              EXPLICIT SHA LIST, not a range, because the peer session's
              heatmap and chart-marker commits are interleaved with mine and
              `git diff 99e1ac1d..HEAD` spans 28 files of which more than half
              are theirs. The list is fb0831c6, 7a9971f7, 3052e686, 770644f6,
              0853dda5, 712c240f, 2a11ad65, 66831801, 7abee443, 9962ee83,
              ab8a19a5, plus f17c6428, ac82d64b and 1bcead58 for the record
              writes. THE ONE COMMAND that shows whether it left anything
              behind: `ls docs/bias-surface-l2-fix-review.md`.
              ⚠️ MODEL: fable at xhigh, via `subagent_type:
              'opus-phase-reviewer'` with model OVERRIDDEN, which is the only
              route to it because the Agent tool has no effort parameter.
              ⚖️ THAT DIVERGES from the peer's ruling committed at bbbc0eb3,
              which routes a fixes leg to Opus at xhigh, and the divergence is
              deliberate rather than an oversight. That entry scopes itself,
              in its own words, to "the part 1 fixes and every later section
              close that cites the same cycle", and its offsetting argument is
              that the finding list it reviews came from Codex so
              decorrelation was already bought. NEITHER holds here: §8.1 is a
              different cycle with its own operator ruling naming fable, and
              nothing upstream of this fix list came from another lab, so the
              decorrelation this leg buys is the only decorrelation it gets.
              🔑 The residual risk is the one that entry names, that fable
              draws on the account spend limit which killed a gate mid-review
              before. If this leg dies, RE-DISPATCH rather than resume, and
              re-dispatching as Opus at xhigh is then the right call because
              the ruling's cost has been paid.
              Two standing constraints:
              all three products deliver an emission straight to a live
              Telegram thread today with none of L1 to L5 in place, so the
              first ES or NQ emission reaches the trader through Telegram
              alone; and L1 does not deploy without L2 (§3, F14). ⛔ AT THE L2
              CLOSE, STOP: do not dispatch a reviewer, hand back for the
              effort change (§8.1 stage 2). The two pointers owed in
              tasks/operator-rulings.md are DONE at 8647b0ab: the peer had
              recorded both rulings from their own session with no Destination
              line at all, so each gained one naming this file, and the §8.1
              entry also gained the two Fable-at-xhigh launch forms that fail
              silently. H5 note for L3, re-measured at 17:52Z: the peer now
              holds frontend/src/features/chart/cardPlacement.ts and
              useMarkerInfo.ts uncommitted, and has two untracked files under
              frontend/src/features/heatmap/chart/. Those two are the ONLY
              source of the five tsc -b errors on this tree, so do not read
              a red tsc as a defect of L2 without checking the file list
              first, and do not touch either file.
DECIDED:      the mark lives in the time-axis band, not the price field (§4.1),
              placed at `H - padB + 1 .. + 14` with a disc hit entry of
              `r: 6.5, hitR: circumradius('capsule', 6.5)` (§4.2, corrected by
              §13 row 1 from a bare `r: 11`, which now means the DRAWN radius
              and would over-clear the card gap by 4.5 px);
              the tether extends on hover to `level_price` (§4.2); the
              bubble gains a meter rather than a second card component (§4.3);
              hover-peek plus click-to-pin, reversing the never-pins call
              (§4.4); the one switch is `pinsGear.bias` on
              `useOverlaySettingsStore` with NO `OVERLAY_DEFAULTS_REV` bump
              (§4.5); the WS path is a second `deliver` through a tested
              `fan_out` and `broadcast_payload` on a locally built event, never
              an event-bus publish (steps 3-4, hazard H1); the six card fields
              are REQUIRED on `SignalCard` (step 6); routing keys on
              `episodeEmission`, never on a null price (step 8, H7); the hover
              redraw goes through a module ref plus the existing `redraw()`
              (step 14); L1 and L2 deploy as one unit (§3); review is six
              stages with two handbacks, the phase leg Opus xhigh and the fix
              leg the SAME agentType overridden to Fable, which is the only
              route to xhigh because the Agent tool has no effort parameter
              (§8.1, operator); the D464
              thresholds are NOT moved on this window, and GC is restarted
              alongside the two armed products (§11.3).
              TWO L2 coding calls are mine and are recorded as D466: the BIAS
              column is conditional on CONTENT as well as the switch, so a
              board that emitted nothing keeps its three-column layout byte
              for byte; and the control's count is read from the cards rather
              than from the rendered rows, because with the group hidden there
              are no rows and a control that always reads zero is the one
              nobody presses. That second one deviates from this plan's
              literal `useSignalStore` selector: the count comes off
              `signals`, which is `stored` in LIVE and `range.cards` in RANGE,
              so it stays consistent with what the board would actually show.
              ⚠️ The single LEVEL cell with NO em-dash placeholder is NOT a
              call of mine and must not be written up as one: this plan's own
              NEXT line already specified it before step 5 was written. All
              mine under D298.
OPEN:         M4 (§8.2), the inert Bias checkbox in the chart overlay popover:
              two one-edit options, recommendation on record is option 1, and
              it is the operator's because the product is a visible control.
              ⚠️ Not to be confused with the review's M1 and M2, which are
              accepted and ARE mine, nor with §6's own M2 below, which is a
              measurement item and unrelated to the review's numbering.
              Whether L5 ships at all, or the intel link is deferred (operator,
              after L3 is on screen). M2 (§6) is still unmeasured. ES's 0.88
              waits on a second independent burst before it is recalibrated
              (§11.3), and the seven-day recount that decides it is
              unscheduled.
```

**Design authority:** the conversation of 2026-08-28 and the published artifact
(`https://claude.ai/code/artifact/4723dad1-cdd2-417d-b985-c0a72a63fdd4`). The
ledger arithmetic is P4, the delivery path is P7, and the thresholds this surface
displays are **D464**.

**Implementer:** Opus at high effort. This plan is written to be executed without
re-deriving anything below; every claim in §2 was measured on 2026-08-28 and
carries the anchor it came from.

**Effort ruling, operator 2026-08-28:** *"implementation is going to be at high
effort - I want the plan to be aware of that as its being written at max effort,
dont want errors that we would not have if we implemented at a higher effort."*
So the plan was audited once more at max effort against the code, and every place
a high-effort pass would plausibly go wrong is written out here rather than left to
be derived: the anchors, the trap beside each step, and the mutation that proves
the guard. §12 is the record of that audit, including the two claims of this
plan's own that it refuted. Where a step says *do not*, it is because the code
invites exactly that.

---

## 1. ⛔ The correction this plan opens with

**I told the operator that a bias emission "has no volume and no price". The
no-volume half is right. The no-price half is wrong, and it was wrong in the
published artifact too.**

`EpisodeEmission` (`signals/episode_emission.py`) carries **`level_price`** — the
*confirming episode's* level, taken from `decision.fresh_confirmation`, and its
own docstring is explicit that this is the confirming episode's level rather than
the triggering one's. It reaches the stored payload as `level_price` and it
reaches Telegram inside `reasoning`.

What it does **not** carry is an entry, a stop or targets, and the class says so
in as many words: *"Carries no entry, no stop and no targets ... inventing the
rest would put a trade instruction on a phone that no measurement supports."*

**This improves the design rather than breaking it, and it makes the operator's
own question 1 the better idea.** The hover tether now has a real terminus — the
level the confirming episode resolved at — instead of the bar's close, which was
the best I could offer while believing there was no price. It is also *cheaper*
to implement, because `level_price` is a scalar on the payload and needs no
bar lookup at all: one pass through the existing price scale.

§4.1 re-derives the gutter decision from scratch against this correction rather
than assuming it survives.

---

## 2. Measured ground truth

Everything here was read on 2026-08-28 at `88ba4390`. Anchor on the identifiers;
the line numbers are hints and this repo's drift is documented as non-uniform.

| # | fact | where |
|---|---|---|
| F1 | The stored emission payload carries `episode_emission`, `episode_type`, `confirming_at`, `level_price`, `conviction`, `conviction_threshold`, `bias_reasoning`, and `confidence: "LOW"` hardcoded. **No `status` key, deliberately** — its absence is what keeps an emission out of the LONG/SHORT+ACTIVE rehydration in `load_active_signals`. | `EpisodeEmission.to_signal` |
| F2 | **There is NO live WebSocket path for an emission.** `EpisodeEmissionService` subscribes to `EpisodeArmed`, persists with `save_signal`, then calls one `deliver`, and `main.py` passes `deliver=bot.broadcast_signal` — Telegram. Nothing publishes `SignalGenerated`. The dashboard sees an emission only on a history fetch. | `EpisodeEmissionService.on_armed`; `main.py:3428-3432` |
| F3 | History labels it correctly. `normalize_signal_full` routes status through `_history_signal_status`, which returns an explicit `payload["status"]` **first** and only then `"EMISSION"` for a payload carrying `episode_emission`, else `ACTIVE` (D460). That first limb is what makes step 2's rename safe: the live branch's `signal.get("status") or "ACTIVE"` precedence is already inside the function, so calling it from both normalizers changes only the fallback. | `serializers.py:514-526` |
| F4 | **The live branch does not.** `serialize_signal_generated`'s full branch is `signal.get("status") or "ACTIVE"` and never calls `_history_signal_status`. This is **latent, not live**: by F2 no emission reaches it today. It becomes a real defect the moment L1 adds the WS path, so L1 must fix it in the same phase it creates the exposure. | `serializers.py:409` |
| F5 | **Neither normalizer forwards the bias payload.** Both have a passthrough tuple; history's is `("emission_decision", "declared_confidence", "placement_path", "episode_emission")` and live's is the first three only. `conviction`, `conviction_threshold`, `level_price`, `episode_type` and `confirming_at` are forwarded by neither. The payload is stored complete and transmitted empty. | `serializers.py:423`, `:553-560` |
| F6 | A chart signal pin **requires a price**: `SignalPinLive { ts, price, dir, invalidated }`, commented *"needs a price"*. An emission has no `entry_price` (F1), `parseSignalCard` maps a missing one through `finiteNumber` to `null`, and the pin sync skips any card whose `entryPrice === null`. So today an emission is **dropped** from the pins, silently and correctly; it is not drawn at a junk price. The routing guard in step 8 exists for the day someone maps `level_price` into `entryPrice`, which is the one edit that would turn the drop into a pin at the confirming level (H7). | `overlays/data.ts:118-127`, `signalCard.ts:54`, `lib/guard.ts:17`, `useOverlayData.ts:371` |
| F7 | The marker card is a **pure function over a tagged union**: `markerCardContent(hit, decimals)` switches on `hit.kind` across `largeTrade`, `absorption`, `sweep`, `signal`, `reaction`, `lqm`. Content model is `MarkerCardContent { accent, label, rows, time, note? }`, rendered by an **imperative** `writeMarkerCard(host, content, pos)`. | `markerCardContent.ts`, `MarkerInfoCard.tsx` |
| F8 | **Hover already exists and is already per-frame.** *"The engine owns the hover: it coalesces to one hit-test per frame and suppresses the card for every reason it can see for itself."* `useMarkerInfo` owns only the two it cannot: an armed drawing tool, and `Escape`. | `useMarkerInfo.ts:4-6` |
| F9 | Marker radius is `clamp(22·√(volume / maxSameKindInView), 6, 22)` — 12 to 44 px diameter, **relative to what is in view**. So size is a channel that already carries meaning. | `overlays/format.ts:30`, `relativeRadius` |
| F10 | A cross-surface locate mechanism already exists, in the **list→chart** direction: the tape writes `?t=<epochSeconds>`, `useChartLocate` does `scrollToTs` then `flashAt`, pages history backward at most 5 × 1500 bars, then toasts `outside loaded range`. | `useChartLocate.ts` |
| F11 | **Naming collision.** `features/intel/decision.ts` already exports `EMISSION_FLOOR` (2.5), `EMISSION_TIER_MEDIUM` (4.0), `EMISSION_TIER_HIGH` (6.5). That is the **specialist AI decision** scale and has nothing to do with an episode emission. | `features/intel/decision.ts:20-22` |
| F12 | The list surface is `features/intel/SignalBoard.tsx`, whose card model treats confidence as *"a tier string (\"HIGH\") or a 0..1 number"*. An emission arrives with the tier string `"LOW"` **and** a separate `conviction` float, so a naive row shows LOW beside 0.71. | `SignalBoard.tsx`, `signalCard.ts:27` |
| F13 | The peer session's marker-card work has **landed and the tree is clean** (`26e12ec0 feat(chart): show the marker card on hover`, `cf093da1`). It is no longer in flight, so `markerCardContent.ts` and `MarkerInfoCard.tsx` are editable — but they are three days old, so treat them as recently-changed territory and re-read before editing. | `git log`, `git status` |
| F14 | **The list already mis-files an emission today, on the history path.** `derivedStatus` returns the wire status unchanged unless it is HIT or INVALIDATED (the HIT derivation is guarded by `targets.length > 0`, so an empty target list does not trip it), `SignalBoard` buckets everything else into the active column, and `IntelPage` counts the same set as ACTIVE on the strip. A stored emission therefore renders in the ACTIVE column with `—` in entry, target, and stop, and inflates the strip's ACTIVE count. L2 fixes both; L1 extends the same defect to the live path, which is why L1 and L2 deploy as one unit (§3). | `store/signals.ts:98-112`, `SignalBoard.tsx:317-322`, `IntelPage.tsx:66-69` |
| F15 | **The per-kind toggle store is `useOverlaySettingsStore`, persisted per product** (`bs.overlaySettings.v1`). The `pins` master toggle defaults OFF, `pinsGear` is `{ absorption, sweeps, reactions, signals, sizeMode }`, the pins overlay gates each kind on it, and `OverlayPopover` edits it with one hand-written checkbox per key. `useChartToolsStore`, which §6 named as a candidate, is the transient armed drawing tool and has nothing to do with visibility. `features/intel` imports neither. | `store/overlaySettings.ts:96-102`, `:154`, `:162`, `:278-284`; `overlays/pins.ts:36-47`; `OverlayPopover.tsx:378-411`; `store/chartTools.ts` |
| F16 | **Hover does not redraw the canvas.** `resolveMarkerHover` hit-tests the pointer against the LAST frame's index and publishes to the DOM sink; nothing schedules a frame on a hover change. The index is circular: `MarkGeom { x, y, r }`, picked by nearest centre among marks whose `hitRadius(r) = max(r + 3, 6)` covers the point, later entry wins a tie. The pointer is recorded wherever it is over the canvas, with no plot-bounds test, and `placeCard` clamps the card into `plotRect()`. | `ChartEngine.ts:496-515`, `:704-709`, `:728-733`; `overlays/hitIndex.ts:9-50`; `useMarkerInfo.ts:43-51` |
| F17 | **What the repo calls "the gutter" is the RIGHT chrome**, not the time axis: `pushGutter`, `GutterItem`, `renderGutter`, `#lvl-gutter`, and the GD1 `bands` all mean the price-label column. The time axis lives in the BOTTOM pad: `PAD_B = 26` px, axis line at `y = H - padB`, 3 px ticks below it, stamps centred at baseline `H - 8` every `kstep` bars, `CAT` at the left. `dc.H` and `dc.padB` are on `DrawContext`. No `.clip()` exists anywhere in `engine/`, and the registered overlays draw AFTER the time axis and BEFORE the crosshair's time chip, so an overlay can paint in that band and sits over the stamps and under the chip. | `ChartEngine.ts:54-56`, `:1171-1200`, `:1338`, `:1403-1409`; `engine/types.ts:295`, `:303`, `:334-335` |

**The one-sentence summary of F1 to F5:** the backend computes and stores the
entire bias payload correctly, and then the wire drops all of it and, on the live
path that does not exist yet, would mislabel what is left.

---

## 3. Layers

Five, in dependency order, each shippable on its own. This follows the repo's
"grow in layers" principle: **L1 and L2 alone are a complete, useful surface**,
and everything after them is depth on something that already works.

| layer | what lands | value on its own |
|---|---|---|
| **L1** | the wire carries the bias payload, live and history, labelled EMISSION | closes F4 + F5; the dashboard stops lying about what an emission is |
| **L2** | the BIAS row on `SignalBoard`, default-hidden with a live count | the surface the operator asked for, complete |
| **L3** | the chart mark: routing, the gutter capsule, hit-test, card case | bias becomes visible where context belongs |
| **L4** | hover-extend the tether to `level_price` | answers "at what level did the book lean" |
| ~~**L5**~~ | ~~click-to-pin and the intel link~~ | ⛔ **DROPPED 2026-08-29, §10.2 and D471. Not built.** |

**Stop after L2 and reassess.** L3 to L5 are worth building, but L2 on screen is
what tells the operator whether the row reads the way the artifact promised, and
that judgement is theirs.

**L1 and L2 deploy as one unit.** Each is its own commits, but the deploy that
carries L1 must carry L2: L1 forwards the live emission to a list that files it in
the ACTIVE column and counts it on the strip (F14), so a deploy stopping at L1
turns a defect the dashboard shows once per page load into one it shows the moment
an emission fires. The chart is not exposed by L1 at all (F6).

---

## 4. The design decisions, and what each one is answering

### 4.1 The mark lives in the time gutter — re-derived after the §1 correction

The original argument had three legs. The correction kills one of them, so it is
worth stating which two are load-bearing.

1. **Size already means relative volume (F9), and an emission has no volume.** A
   mark that joined that scale would state a magnitude it does not have; one
   larger than 22 px would claim to be the biggest print in view. **STANDS.**
2. ~~It has no price, so placing it at one would be a fabrication.~~ **FALLS.**
   `level_price` exists (§1).
3. **It must not read as actionable.** A mark in the price field, at a level, in
   a family where every neighbour is a tradeable print, is read as a level to
   act on. That is the exact confusion the whole design exists to prevent.
   **STANDS.**

A fourth leg appears once leg 2 falls, and it is specific: **`level_price` is the
confirming episode's level, not the emission's.** Drawing the bias mark there
puts it on top of the very thing that caused it, and duplicates a mark the
reaction/episode layer may already draw at that coordinate. The emission's own
identity is temporal — *the book leaned, at this moment* — and the level is a
property of its cause.

**So: gutter for the mark, `level_price` for the hover tether's terminus.** Two of
three legs survive, plus a new one, and the correction improves L4 rather than
threatening L3.

### 4.2 Geometry

| | volume marker (today) | bias mark (this plan) |
|---|---|---|
| shape | filled circle | rounded capsule, chevron inside |
| size | 12–44 px diameter, scales with F9 | **18 × 13 px, fixed, never scales** |
| lives in | price field, at (time, price) | time-axis band, at time only |
| colour | side colour | side colour; **no accent, ever** |
| fill | solid | bottom-filled to conviction, like the row's meter rotated |
| tether | none | 1 px dotted, 18 px, rising into the plot |
| hit target | the circle | **28 × 28 px**, padded past the glyph |

**Fixed size is the tell and it is deliberate.** On a chart where everything else
grows and shrinks as you pan, the one that never moves reads as a different kind
of object within seconds, without ever being the loudest thing on screen. It also
survives the crowded case, where one big print pushes every neighbour to the 6 px
floor.

**No accent.** Gold is this palette's *actionable*. Withholding it is the single
reason a bias mark cannot be misread as a trade, and it binds on both surfaces.

**Where in the band, measured (F17).** The band is 26 px. Draw the capsule with
its top at `H - padB + 1` so its 13 px sit at `H - padB + 1 .. H - padB + 14`,
under the axis line and over the 3 px ticks, and the tether rises from
`H - padB` into the plot. The stamps' glyphs occupy roughly `H - 15 .. H - 8`, so a
capsule on a stamped bar overlaps the stamp's ascenders by about 3 px. That is
accepted: stamps are drawn in `C.low` and the capsule in a full-alpha side colour,
so the mark reads over the text, and stamps are thinned to at most eight per
pane so most bars carry none. Do not erase the stamp under the capsule; a 12
character stamp with an 18 px hole in it is worse than a 3 px overlap.

**The hit entry is a disc, not a rect (F16).** The pointer is hit-tested in the
band without any change to the engine, and the card is clamped up into the plot
by `placeCard`, which is the right place for it.

⛔ **The push form this paragraph carried is STALE and would ship a wrong card
gap. Corrected 2026-08-29 by §13 row 1; the reasoning below replaces it.** It
read `pushHit?.({ x, y, r: 11, kind: 'bias', mark })`, on the argument that the
picker adds 3 px of slop so `r: 11` yields the 28 px target. **`r` stopped
meaning that six hours after this plan's audit base.** D468 (`a048cfab`,
`fe60b1a0`) split the two numbers, and `fe60b1a0`'s own message states why one
field cannot carry both: `placeCard` gained `r` as a second reader and wants the
**drawn** size, so the card gap runs off the flat edge rather than the corner,
while `hitR` carries the circumradius the picker slops outward from.

**So the bias push states both, and names its shape:**

```ts
pushHit?.({ x, y, r: 6.5, hitR: circumradius('capsule', 6.5), kind: 'bias', mark })
```

- `r: 6.5` is the capsule's half-height, which is the extent `placeCard` must
  clear because the card sits **above** the mark. The old `r: 11` would have
  pushed the card 4.5 px further off than the glyph needs.
- `hitR` is `hypot(9, 6.5) = 11.10`, so `hitRadius` returns `14.10` and the
  target is **28.2 px**, which still meets this table's 28 px ask. The old form
  reached the same hit target **by accident**, since an absent `hitR` defaults to
  `r` and `r` happened to be 11. Right number, wrong field, and only the card gap
  showed it.
- ⚠️ **`MarkShape` is a closed union of five and has no `capsule`, so step 11
  does not compile until one is added** — which is D468's gate working as
  designed, not an obstacle. `CIRCUMRADIUS.capsule` is `Math.hypot(9, 6.5) / 6.5`,
  and it is a constant **only because this table fixes the size at 18 × 13 and
  forbids scaling**. Every other entry is shape-intrinsic (a square is `√2` at any
  size); this one is aspect-dependent. Say so at the entry, because a later
  change to the capsule's proportions silently invalidates the multiple and
  nothing else would catch it.

### 4.3 The bubble extends the existing card, it does not become a second one

`MarkerCardContent` (F7) is `{accent, label, rows, time, note?}` — text only. The
bias bubble needs a drawn meter with a gate line, which that model cannot carry.

**Add one optional field rather than a parallel component:**

```ts
meter?: { value: number; gate: number; tone: CardTone; opposing?: number };
```

The interface lives in `MarkerInfoCard.tsx:26-34`, not in `markerCardContent.ts`,
and `CardTone` (`:17`) is `'bull' | 'bear' | 'neutral' | 'warn'`. Optional and
additive, so **no existing case changes and no existing test moves**: the
existing card tests compare with `toEqual` (16 sites, no `toStrictEqual`), which
ignores an `undefined`-valued key, so the claim holds either way; still omit the
key rather than writing `meter: undefined`, the way the `signal` case spreads
`note` conditionally (`markerCardContent.ts:99`). `writeMarkerCard` grows one
branch beside the `note` one (`MarkerInfoCard.tsx:82`), and because it rebuilds
the body with `replaceChildren` on every hover (`:87`) a meter can never persist
onto the next mark's card. Render the meter as DOM in `chart.css`: a filled span
whose width is the value as a percentage, and a positioned 1 px child at the
gate. No canvas, no SVG. One card component, one hover mechanism, one dismissal
path, one z-index.

**What the bubble carries**, and the first item is a correctness fix rather than a
nicety:

1. **The fresh-confirmation limb, named.** The emission predicate has two limbs —
   conviction ≥ threshold **AND** a fresh confirming episode — and the artifact's
   bubble showed only the first. A reader could not tell a 0.71 that fired from a
   0.71 that did not, because the discriminator was not on screen. The payload
   already carries it: `confirming_type`, `confirming_verdict`, `confirming_age_s`.
2. **The opposing side's score.** Long 0.71 means one thing beside short 0.12 and
   another beside short 0.55. ⚠️ **Not currently on the wire** — see M2.
3. The delta (`up from 0.48`), which `changelog` already computes.
4. `level_price`, printed, matching L4's tether terminus.
5. Top 3 contributions, with `+N more` when there are more.

**The split, stated as a principle rather than a spill-over rule:** the bubble
answers *should I care about this right now*; the intel page answers *why did this
happen*.

### 4.4 Hover to peek, click to pin: reversed, and then reversed back

⛔ **WITHDRAWN 2026-08-29 by the ruling at §10.2, and this section is kept rather
than deleted because a reversal that was itself reversed is more useful to a
later reader than a gap.** The bubble is hover-only. Nothing pins. Read the rest
of this section as the record of why the pin was proposed and what removed the
need for it, not as a specification of anything the surface does.

**What the ruling turns on, in one line:** the pin existed ONLY to make the intel
link reachable, the link is dropped, so the requirement that reversed my original
call is gone and the original call stands again on its own merits. Full record,
including the readability argument for keeping the pin anyway and why it was
rejected, in **D471**.

I ruled the bubble "hover only, never pins" on 2026-08-27. **The intel link is
what breaks it**: a hover-only bubble cannot contain a link, because reaching it
means leaving the marker, which closes it.

Two alternatives were considered and rejected. Marker-click navigates directly:
too heavy an action on an 18 × 13 px target that is easy to hit by accident. A
safe-corridor tooltip: works, more engineering, buys nothing the pin does not.

**So: hover peeks, click pins, `Escape` or click-away dismisses, and only the
pinned state carries the intel link.** `useMarkerInfo` already owns `Escape`
suppression (F8), so the dismissal path exists.

This is my decision reversed by a new requirement, not the operator's — recorded
here per D298 so the attribution does not drift.

### 4.5 One toggle, two surfaces

Bias visibility is **off by default on both surfaces and driven by one switch**.
Two independent toggles produce the state where a trader sees bias on the chart
and not in the list, and then has to work out which surface is lying.

**The switch is `pinsGear.bias: boolean`, default `false`, on
`useOverlaySettingsStore` (F15).** Three edits in `store/overlaySettings.ts`: the
`PinsGear` interface (`:96-102`), `OVERLAY_DEFAULTS.pinsGear` (`:162`), and the
`pinsGear` block of `withOverlayDefaults` (`:278-284`) as
`bias: bool(pn.bias, d.pinsGear.bias)`, which is how every persisted or
server-supplied gear that predates the key gets `false`. The chart draws bias when
`pins && pinsGear.bias`, exactly as `signals` pins are gated today
(`overlays/pins.ts:39-44`). The list reads the same key,
`useOverlaySettingsStore((s) => s.get(product).pinsGear.bias)`, and its own
control writes `setGear(product, 'pinsGear', { bias })`. Add the matching
checkbox to the popover's pins rows (`OverlayPopover.tsx:378-411`, copy the
`signals` row); two controls on one key is still one switch.

⛔ **Do not bump `OVERLAY_DEFAULTS_REV`.** It exists to force retired default-ON
state back to the defaults, and `OVERLAY_STORE_VERSION` is derived from it
(D461), so a bump re-bases `cob` for every client and runs `migrate` on every
stored blob. A new default-OFF key needs none of that: the spread in
`withOverlayDefaults` fills it. The file's own comment at `:229-233` records the
opposite trap, a new default-ON field swept into the re-base and shipped OFF.

**What is not the inconsistency this section forbids:** the master `pins` toggle
is OFF by default (`:154`), so a trader can have `pinsGear.bias` on, the list
showing the row, and no mark on the chart. `signals` pins live in that same state
today, and the list is the primary surface for both. The state to prevent is two
different `bias` switches, and there is one.

---

## 5. The steps

Each numbered step is **one red commit then one green commit**, path-scoped, with
the STATUS block updated in the same turn. Red-first is binding here: every step
below changes behaviour. A step written as "Red + green" is still two commits;
the label only means the red and the green are described in one line. Pin each
green afterwards per `pin-the-defect`; §8 names the mutations that matter.

### L1 — the wire

1. **Red:** a live `SIGNAL_CREATED` frame built from an emission payload asserts
   `status == "EMISSION"` and the presence of `conviction`, `conviction_threshold`,
   `level_price`, `episode_type`, `confirming_at`, `episode_emission`. Assert the
   same six on the history frame. Both fail today (F4, F5).
2. **Green:** rename `_history_signal_status` to `_signal_status` and call it from
   **both** normalizers; extend **both** passthrough tuples with the six keys.
   Keep the omit-when-absent behaviour verbatim — a pre-emission signal's wire
   shape must stay byte-identical, which both existing comments require. The
   rename cannot change the live branch's precedence: the function already
   returns an explicit `status` first (F3), so `signal.get("status") or "ACTIVE"`
   becomes `_signal_status(signal)` with no other edit. Do not write a second
   helper for the live side.
3. **Red:** an armed decision produces a WS broadcast as well as a Telegram send,
   and a failure in one leg does not skip the other. `main.py` has no tests, so
   the composition is a small `fan_out(*delivers)` in
   `signals/episode_emission.py` returning one `deliver`, tested there: each leg
   in its own `try`, the first exception re-raised after both ran, so the
   service's `episodes.emission_delivery_failed` log (`:268`) still fires.
   `main.py` only calls it.

   ⚠️ **Corrected by §8.2 item 6 (F-M1): the last clause is true of the Telegram
   leg and FALSE of the WS one, and the sentence as written invited the wrong
   fix.** `broadcast_payload` swallows every exception
   (`websocket/server.py:1111-1120`), so once control reaches it the WS leg
   cannot raise and so cannot reach `emission_delivery_failed`. What can still
   raise on that leg is the frame construction ahead of the call. A WS outage is
   not unobservable, it just surfaces somewhere else: `server.py:1118` logs
   `Error broadcasting payload` itself. The swallow is deliberate and five other
   callers depend on it, so item 6 rejects changing it and corrects the claim
   instead. **Also stale in both steps: `fan_out` takes `(name, leg)` pairs since
   §8.2 item 5**, and raises `DeliveryLegError` naming the first leg that failed
   rather than re-raising that leg's own exception.
4. **Green:** `deliver=fan_out(bot.broadcast_signal, ws_deliver)` at
   `main.py:3428-3431`. `ws_server` is built at `:3026`, so it is in scope. The
   WS half is `ws_server.broadcast_payload(frame)` (`server.py:1103`), which
   buffers by the frame's `eventType` replay class exactly as the bus path does,
   and `frame` is `serialize_signal_generated(SignalGenerated(...))` on an event
   built locally from the payload (`core/types.py:824-829`: `signal_id`,
   `instrument`, `signal_type`, `timestamp` parsed from the payload's ISO
   `timestamp`, `full_signal=payload`) and **never published**. ⚠️ **See hazard
   H1: do NOT do this by publishing `SignalGenerated`.** Telegram first, then
   WS: the trader's channel is the one that must not wait on a socket.

### L2 — the row

5. **Red:** three assertions, and the first two fail today on a history-loaded
   emission (F14). (a) An `EMISSION` card is **not** in the active bucket and the
   strip's ACTIVE count excludes it (`IntelPage.tsx:66-69`); it is not terminal
   either, so `lastOutcome` stays as it is. (b) `SignalBoard` renders it in its own
   `BIAS` group with a `BIAS` badge, no entry/target/stop cells **and no `—`
   placeholders in them**; a `—` reads as data that failed to arrive, which is
   the whole reason the cells are removed rather than blanked
   (`signalCard.ts:4` documents the null-state). (c) The conviction meter is drawn
   against the gate. Branch on `card.episodeEmission`, never on
   `status === 'EMISSION'` alone, so the guard survives a later status rename.
6. **Green:** parse the six keys in `parseSignalCard` after the P13 pattern
   (`signalCard.ts:61-67`): `episodeEmission: raw.episode_emission === true`,
   `conviction`, `convictionThreshold`, `levelPrice` through `finiteNumber`,
   `episodeType` through `str`, `confirmingAt` through `toEpoch`. Make them
   **required** on `SignalCard`, as P13 did: exactly one test literal builds a
   card (`signalReducer.test.ts:17`, the only `hasEmissionDecision:` in the
   tests), so the cost is six lines there and `tsc -b` finds anything else.
   Resolve F12 here: the row shows `conviction` and the gate, never the
   hardcoded `"LOW"` tier. `derivedStatus` needs no change; leave it.
7. **Red + green:** default-hidden behind `pinsGear.bias` (§4.5), with a live
   count on the control: the number of `episodeEmission` cards in the product's
   slice, from a `useSignalStore` selector, not from the rendered rows.

### L3 — the chart mark

8. ✅ **DONE at 935a0a30.** **Red:** the routing, asserted from the positive side. An `episodeEmission`
   card produces one `BiasPinLive` in `data.bias` and nothing in `data.signals`,
   **including when the fixture carries a finite `entryPrice`**. The negative
   half alone is already true today by the null guard (F6), so a test of only
   that half is green for the wrong reason; the finite-price fixture is what
   makes the guard load-bearing, and it is the mutation §8 names. Route on
   `card.episodeEmission`, never on `entryPrice === null`: a pre-lifecycle AI
   signal can also lack a price and must stay a signal.
9. ✅ **DONE at 695924eb.** **Green:** `BiasPinLive` in `overlays/data.ts` beside
   `SignalPinLive` (`:118-127`): `{ ts, code, side, conviction, threshold,
   levelPrice, episodeType, confirmingAt }`. A `bias` array on
   `OverlayLiveData` and on
   `PinsState` (`overlays/pins.ts:23-29`), supplied at
   `useOverlayData.ts:290-296`. It gets its own sync and its own dedup key
   (`:377-380` is the pattern, keyed on `code`).
   ⚠️ **Two things landed differently, both coding calls taken here.** The type
   and the empty array shipped in step 8's RED instead, so the arms would fail
   on a value rather than on a missing import, which is the convention
   `e1b3153f` states. And **`PinsState.bias` moved to step 10**: nothing reads
   the field until the draw exists, and adding it in this step would have meant
   editing eleven inline `makePinsOverlay` literals in `overlays/draw.test.ts`
   for a field with no reader.
   ⚠️ **The dedup key is every field, not `code` alone.** A pin key names four
   because a pin draws exactly four and always will. A bias mark picks up a
   meter at step 11, a card at step 11 and a tether at L4, so a key naming
   today's fields goes stale under the next layer and suppresses a redraw the
   trader needs. The DEV probe returns the marks whole for the same reason a
   count cannot separate a mark built from a card from one built on blanks.
   ⛔ **THIRD DEVIATION, and it is the one worth arguing with: the `MarkHit`
   widening MOVED TO STEP 11 and did not happen here.** The step said to add
   `| { kind: 'bias'; mark: BiasPinLive }` to `MarkHit`
   (`engine/types.ts:254`, from `:250-257`) on the reasoning that
   `markerCardContent`'s switch has no default and a non-optional return, so
   `tsc` refuses to build until step 11's case exists, "which is the
   compile-time check working as intended". The check is real, but the cost is
   that **steps 9 and 10 both close with the project un-typecheckable**, so
   neither can run its own gate and a genuine type error in either hides behind
   the deliberate one. The compile-time argument is an argument for keeping the
   widening and the case in ONE commit, which is step 11. Nothing is lost: the
   widening has no other reader before then.
   ⚠️ **The switch is over `HoverHit`, not `MarkHit`, since `86aa44bc`** (§13
   row 2). `HoverHit = MarkHit | BandHit` (`types.ts:290`), because the engine
   grew a second index for the lines and boxes a disc rule cannot serve.
   **Widen `MarkHit`, which is still the disc tier**, and the bias mark reaches
   the card through it unchanged. Do NOT reach for `BandEntry`: `hitMark` tries
   the discs first and the bands only on a miss, so a bias mark pushed as a band
   would lose to any disc near it, and a band carries no radius, which is the
   one thing `placeCard` now needs (§4.2).
10. ✅ **DONE. Red at d87af4fc, green at 96075950.** **Red + green:** the capsule draw, to §4.2's geometry and placement, drawn
    last in `makePinsOverlay.draw` behind `gear.bias` so it sits on top of the
    other pins. ⚠️ **It opens by adding `bias: readonly BiasPinLive[]` to
    `PinsState` and supplying it from `dataRef.current.bias`**, which step 9
    deliberately left out (see its second deviation). That means `bias: []` on
    the eleven inline `makePinsOverlay` literals in `overlays/draw.test.ts`;
    they carry no factory, so the edit is eleven sites and is mechanical.
    ⚠️ **This step also RESTORES the popover checkbox that §8.2 item
    8 deletes**, and that restore is the whole basis on which the deletion was
    ratified. The `<Check id="ping-bias" label="Bias">` row goes back into
    `OverlayPopover.tsx` fifth in the pins group, and the toggle-set arm in
    `OverlayPopover.test.tsx` moves from four names to five. Land both in THIS
    commit and not a later one: the control becomes honest the moment
    `gear.bias` has a reader, and not one step before.
11. ✅ **DONE. Red at 4a3dfdd2, green at 894d6b13.** **Red + green:** the hit entry (§4.2, F16, and read its ⛔ block: the form is
    `r: 6.5, hitR: circumradius('capsule', 6.5)`, **not** the `r: 11` this step
    used to name), plus the sixth `MarkShape` member and its `CIRCUMRADIUS`
    entry, **the `MarkHit` widening step 9 handed forward** (`| { kind: 'bias';
    mark: BiasPinLive }` at `engine/types.ts:254`), the `bias` case in
    `markerCardContent`, and the optional `meter` on
    `MarkerCardContent` (§4.3). ✅ **The optional-field half has a precedent to
    copy rather than invent**: `86aa44bc` made `MarkerCardContent.time` optional
    for exactly this reason, a band being a price that persists rather than a
    moment that happened, and `b7220962` pins that an absent one renders no line
    after a mutation pass found the writer's own guard unpinned. Pin `meter` the
    same way, absent then present, and note that the tests use `toEqual`, which
    ignores an `undefined` key (§12 row 11) and so cannot fail on an omission.
    ⚠️ **ONE DEVIATION, a coding call taken here: `BiasPinLive` gained a
    `reasoning` field and the card PRINTS it rather than composing a sentence
    from parts.** §4.3's bubble items 1, 3 and 5 need the confirming verdict, the
    changelog delta and the contribution list, and **none of the three is a field
    on the wire**; two of them cannot be rebuilt from what is there at all. The
    server already composes exactly that sentence by arithmetic in
    `EpisodeEmission.reasoning`, `to_signal()` already ships it as
    `bias_reasoning`, and `SignalCard.biasReasoning` already parses it, so one
    pass-through field delivers all three items with **no Python change** and no
    second sentence that could disagree with the one Telegram sent.
    ⚠️ **The pass-through itself is not red-first**, because a required field
    forces its own writer to compile. It is owed to the L3 mutation pass, on the
    F-B3 and F-B4 precedent.
12. ✅ **DONE. Red at b1721010, green at bbfa10ec.** **Red + green:** the
    clustering collapse. Emissions burst: the session cap is
    3 and two can land inside a minute, which at a wide zoom is a few pixels
    apart. **There is no existing rule to follow**: neither the pins nor the
    large-trade overlay clusters, and the only clustering in the chart is the
    stack/pull netting in `levelsOverlay.ts`, which is a different thing. The
    rule is: marks whose `visibleIndexForTs` resolve to the same bar index
    collapse to one capsule carrying the latest score, the card lists every
    member newest first, and the hit entry is pushed once for the group.
    ⚠️ **The hit payload became `BiasGroup`, a NON-EMPTY TUPLE
    (`readonly [BiasPinLive, ...BiasPinLive[]]`), not an array.** The member the
    capsule is drawn from and the card leads with is then a type rather than a
    comment, and `[0]` needs no null check anywhere downstream. **L4 reads
    `mark[0].levelPrice` for the tether**, not `mark.levelPrice`.
    ⚠️ **The group is SORTED, not assumed sorted.** The store's order is arrival
    order and a hydrate can deliver an older emission after a newer one, so the
    hit arm asserts the same answer from both push orders: time is the rule and
    iteration order is not.
    **The card:** the newest member whole (level, narrative, meter), then ONE
    line per older member carrying its time, side and score, toned by ITS OWN
    side because a bar can hold a long emission and a short one. A narrative per
    member would be a card taller than the chart, and each is on the L2 list in
    full. The `time` spans the burst, which is the LQM cluster card's own rule.
    ⚠️ **The canvas spy gained `rectArgs`**, keeping `rects` as the count the
    older arms read. The clip rect's height IS the conviction, so it is the only
    place the score a capsule was drawn AT survives; without it "one capsule"
    is assertable and "at the latest score" is not.

### L4 — the hover tether

13. **Red:** the tether's top coordinate is the stub length when not hovered and
    `px2y(levelPrice)` when hovered; a `levelPrice` outside `[dc.lo, dc.hi]` does
    not extend. Assert that cull explicitly: `px2y` returns a y above `padT` or
    inside the band for an off-range price without complaint, so without the
    branch the tether draws to the top of the plot or down into the axis. (The
    ts cull is not the case: a mark whose bar is not in `vb` is never drawn, so
    it can never be hovered.)
14. **Green:** the conditional plus the terminus dash, **and a redraw on hover
    change, because hover does not redraw today (F16, M3 settled).** The seam:
    a plain module ref (`chart/hoveredMark.ts`, get and set of the hovered bias
    `code` or null) written from `useMarkerInfo`'s `show` and read by
    `makePinsOverlay`'s `getState`, and `useOverlayData`'s existing `redraw()`
    (`:382`) called when the value changes. Leave and `Escape` both pass through
    `show(null)`, so they clear it on the same path. Do not add a second
    subscriber to the engine's hover sink; it holds exactly one.
    ⛔ **This step now closes a CYCLE, and the plan could not know it: since
    `c309b621` the draw pass re-resolves a shown card at its end**
    (`ChartEngine.ts:1480-1483`, `if (this.markerShown) { cancelMarkerHoverRaf();
    resolveMarkerHover(); }`). §13 row 3. So the chain this step creates is
    hover to module ref to `redraw()` to draw to `resolveMarkerHover` to `show`
    to module ref again. **It terminates on the second pass and only for one
    reason: the "called when the value changes" clause above.** The second
    resolve returns the same mark, the hovered `code` is unchanged, and no
    further redraw is requested. Drop that comparison and this is an unbounded
    redraw loop for as long as the pointer rests on a bias mark.
    🔑 **So the comparison is load-bearing and gets its own arm**, asserting a
    second identical `show` requests **no** redraw. Without that arm the guard is
    exactly the shape `b7220962` caught one commit earlier: a writer's own
    condition that every other arm passes straight through. `resolveMarkerHover`
    itself never redraws (`:761-771` publishes to the DOM sink only), which is
    what keeps the cycle at one extra frame rather than making it re-entrant.

### L5, pin and link ⛔ dropped, not built

⛔ **Both steps are dropped by the ruling at §10.2 on 2026-08-29 and neither is
written. The plan ends at L4.** Kept here as the record of what was scoped and
declined; do not read either step as outstanding work, and do not resurface them
as queued. Reasoning, the three rejected alternatives, and the consequence a
trader lives with are in **D471**.

15. **Red + green:** click-to-pin, `Escape` and click-away dismissal.
16. **Red + green:** the intel link. Mirror F10's mechanism in reverse — the chart
    writes a param, the intel page reads it and highlights that card. Reuse the
    `?t=` convention's shape rather than inventing a second one; the signal `code`
    is the better key here than a timestamp, since it is unique and already on the
    payload as `id`.

---

## 6. Measure before you build

Three things this plan does **not** assert, each with the command that settles it.
Each is cheap, and each changes a step if it comes back the other way.

- **M1, where the marker toggles live. SETTLED 2026-08-28 (F15):** both
  candidates were wrong; the store is `useOverlaySettingsStore` and the key is
  `pinsGear.bias`. §4.5 carries the three edits and the one thing not to do.
- **M2 — is the opposing side's score reachable?** §4.3 item 2 wants it, and
  `EpisodeEmission` does **not** carry it: `BiasLedger.score(side, at)` computes
  per side, and only the armed side reaches the payload. Adding it means a field
  on `EpisodeEmission` and a migration-free payload key. **If that costs more
  than a line, drop item 2 to L5 rather than growing L1.**
  ⛔ **SETTLED 2026-08-29 at step 11: reachable, but nowhere near one line, so
  §4.3 item 2 DROPS TO L5** under this bullet's own test. Measured against
  `HEAD`, and the fact that decides it is a scoping one: **the ledger is in
  scope at the DECISION and not at the EMISSION.** `emission_check`
  (`ledger.py:402`) already holds `self._raw_score`, so the opposing number
  genuinely is one line there. `EpisodeEmitter.build`
  (`episode_emission.py:136`) takes an `EmissionDecision` and never sees a
  ledger, so the number can only reach the payload by riding on that decision
  through nine sites: a field on `EmissionDecision` and its computation at
  `:402`, a field on `EpisodeEmission` (`:41`), the pass-through in `build`, a
  key in `to_signal` (`:76`), then `SignalCard`, the store parse, `BiasPinLive`,
  `deriveSignalPins` and the L3 dedup key.
  🔑 **Five of those are Python that L1 never touched and four are inside L1's
  CLOSED wire**, which is the part that makes the number an argument rather than
  an inconvenience: L1 went through all six §8.1 stages and reopening it to add
  a field is a second pass over a reviewed surface for one bubble line. The
  fallback this bullet already wrote is the right call and is taken as written.
  **What step 11 ships instead:** §4.3's four remaining items, and `meter`
  carries `value`, `gate` and `tone` with **`opposing` left off the object
  rather than set to `undefined`**, so the L5 pass adds a key rather than
  changing one. Not deferred silently: it inherits §10.2, so if L5 does not
  ship, item 2 does not ship either, and that is the honest reading of a bubble
  line whose input does not exist on the wire.
  ⛔ **CLOSED 2026-08-29: L5 does not ship, so §4.3 ITEM 2 DOES NOT SHIP.** The
  inheritance written into the sentence above fired exactly as stated, which is
  the whole reason it was written rather than left implicit. **Nothing is owed
  and there is nothing to remove:** `meter` already omits `opposing` rather than
  setting it `undefined`, so the shipped object is the final one. The nine sites
  are not touched and L1's closed wire is not reopened. Recorded in **D471**;
  do not resurface item 2 as queued work.
- **M3, does a hover change trigger a canvas redraw today? SETTLED 2026-08-28
  (F16): no.** The inference from F8 was wrong in the direction that matters:
  the hit-test is coalesced to one per frame, but it runs against the last
  frame's index and publishes to the DOM, and nothing requests a frame on a
  hover change. Step 14 carries the redraw and its seam.
  ✅ **RE-CONFIRMED 2026-08-29 against `HEAD`, not carried forward on trust**
  (§13 row 3). `resolveMarkerHover` (`ChartEngine.ts:761-771`) hit-tests and
  calls `markerInfoSink`, and there is no `invalidate()` on that path, so the
  answer is still no. The re-measurement was worth its cost anyway: the
  **opposite** edge has since been wired, a draw now re-resolving a shown card,
  which is what makes step 14's guard load-bearing rather than tidy.

---

## 7. Hazards

- **H1 — do not deliver by publishing `SignalGenerated`.** It looks like the clean
  reuse (the WS serializer already handles that event) and it risks a **double
  Telegram post**: `EpisodeEmissionService` already sends to Telegram itself, and
  `main.py` carries other `SignalGenerated` subscribers that broadcast. Compose
  two callables into the existing `deliver` instead. Minimal blast radius, no new
  subscriber, no double-send.
- **H2 — the `EMISSION_*` name is taken** (F11). Ours is `BIAS_*`. Two unrelated
  "emission" scales in `features/intel/` is a confusion that will outlive us.
- **H3 — `to_signal` deliberately omits `status`** (F1), and `load_active_signals`
  depends on that absence. L1 must add a *derived* status on the wire and must not
  write one into the stored payload.
- **H4 — `config/` is a live bind mount.** Nothing in this plan edits a template,
  but if a threshold moves, the ordering check from D464 applies again.
- **H5 — three sessions share this tree.** Commit each step path-scoped in the
  turn it is made. Path-scoping protects what is committed and protects nothing
  about uncommitted edits, and it has a trap of its own (D462): a path-scoped
  commit carries a PEER'S uncommitted hunk in the same file. Before every
  commit, `git diff -- <paths>` and confirm every hunk is yours; if one is not,
  wait, because interactive staging is not available here.
- **H6 — "gutter" means the right chrome in this codebase (F17).** `pushGutter`,
  `GutterItem`, and `renderGutter` all place DOM chips in the price-label column.
  The bias mark is canvas, drawn by the pins overlay in the bottom pad band, and
  reaches none of those. An implementer who greps "gutter" lands on the wrong
  mechanism; grep `padB` instead.
- **H7, never map `level_price` into `entryPrice`.** It is the one edit that
  turns F6's silent drop into a signal pin at the confirming level, which is
  §4.1 leg 3's exact confusion, and it is tempting because §1 says the price
  exists. `levelPrice` is its own field on the card and on `BiasPinLive`.

---

## 8. Verification

- `PYTHONPATH=src python -m pytest tests -q` and
  `python -m ruff check --no-cache src scripts tests`, output shown. The
  `--no-cache` is load-bearing.
- `cd frontend && npx tsc -b && npx vitest run`. ⚠️ **Never a bare `npm run build`**
  — `frontend/dist` is the live caddy mount on the public TLS edge.
- `python scripts/vale_changed.py` on touched prose.
- **Mutation pass** per `pin-the-defect` on: the status derivation, the passthrough
  tuples, the routing guard at step 8, the tether's cull branch, and the gate
  comparison in the meter. The routing guard is the one to mutate hardest — it is
  a *negative* assertion, and a negative that passes for the wrong reason is the
  classic false green. Its mutation is named: make the parser set
  `entryPrice = levelPrice` for an emission, and the step 8 test must still keep
  the card out of `signals`; a test that drops the finite-price fixture survives
  that mutant and is the false green. Two more that are cheap and load-bearing:
  the `fan_out` leg isolation (make the first leg raise; the second must still
  run and the exception must still reach the service's log), and
  `withOverlayDefaults` on a persisted gear that predates `bias` at the CURRENT
  `defaultsRev` (must yield `bias: false` and keep the stored `cob`, which is
  the assertion a rev bump would break).
- **Phase review** at the L2 close and again at the L5 close. ⛔ **The implementer
  does NOT dispatch it. Stop and hand back. See §8.1, which is an operator
  ruling and binds.**

---

## 8.1 The review protocol, and the stop that opens it

**Operator ruling 2026-08-28**, given as: *"request that it stops before it calls
the reviewers: you need to change effort level here so that the prompt is good
and when the leg comes back the smarter model gets to verify and suggest next
steps. Tell it to scope out and plan the fix implementations then change back to
high for implementation of the fixes, launch the fixes reviewer as fable at xhigh
effort, and opus high to implement further fixes if they are needed."*

**The shape.** Implementation runs at high. Review is composed, dispatched and
*received* at a raised effort, then implementation of the fixes drops back to
high. Effort is not something a session can set for itself, so each transition is
a **HANDBACK**: stop, say in one line which stage is next and what it needs, and
wait. A handback is not an open item and not a failure to finish; it is this
protocol's own step, and skipping one by dispatching at high effort anyway is the
defect it exists to prevent.

⚠️ **Generalised by operator ruling 2026-08-29**, given as *"also remember to
pause when you need me to change the effort"*, and registered in
`tasks/operator-rulings.md`. The handback is no longer scoped to this protocol's
four transitions: **any** step that wants an effort other than the one the
session is running at gets the same stop. Name the step, the effort it wants and
why, then wait. The reason it needs stating is that the failure is silent, since
effort is not a tool a session can call and therefore nothing fails when it is
wrong. The step runs at whatever is set and returns a normal-looking answer.

**Why the stop is where it is, and not one step later.** The expensive half of a
review is not running it, it is *writing the prompt* and *judging what comes
back*. A leg dispatched on a thin prompt returns a thin report, and no amount of
later care recovers it. A returning finding is a **hypothesis someone recorded**,
not a fact (`diagnose` Phase 3), and the session that just wrote the code is the
worst-placed reader of a claim that the code is wrong. Both of those land on the
same seat, so both are raised.

### The six stages

| # | stage | who | effort | dispatch |
|---|---|---|---|---|
| 1 | implement the phase | main thread | high | — |
| 2 | **HANDBACK**: do not dispatch | — | — | halt and name the phase and its commit |
| 3 | compose prompt, dispatch phase review, receive it, verify findings, plan fixes | main thread | raised | `opus-phase-reviewer` (Opus 5, xhigh) |
| 4 | **HANDBACK**: back to high to implement | — | — | halt and name the accepted findings |
| 5 | implement the fixes, then dispatch the fix review | main thread | high | `opus-phase-reviewer` **as Fable**, xhigh |
| 6 | further fixes, if the fix review finds any | main thread, **Opus** | high | — |

**Stage 3's output is a plan, not an edit.** Verify each finding against the code
before accepting it. A review leg is subject to the same premise traps as
anything else here, and the audit in §12 refuted two claims this plan made about
its own code. Reject with the command that refutes it, in the report file, so a
rejected finding cannot come back. Then write the fix list into this file, each
item carrying its anchor, its test, and its mutation, so stage 5 executes rather
than re-derives. That is the same contract §12 wrote for the steps.

### The two dispatches, exactly

⚠️ **The Agent tool takes `model` and has NO `effort` parameter**, so effort comes
from the agent definition's frontmatter and cannot be overridden at the call site.
`.claude/agents/opus-phase-reviewer.md:4-5` is `model: claude-opus-5` / `effort:
xhigh`. That is what makes the Fable leg expressible at all:

- **Stage 3:** `subagent_type: 'opus-phase-reviewer'`, no `model` override. Opus 5
  at xhigh, straight from the frontmatter.
- **Stage 5:** `subagent_type: 'opus-phase-reviewer'`, `model: 'fable'`. The
  frontmatter supplies xhigh; the override supplies Fable. **Do not** pass
  `effort`, which the schema rejects, and **do not** reach for a generic agent
  with `model: 'fable'`, which inherits the session's effort and silently gives
  you a high-effort review wearing an xhigh label. The precedent for overriding
  the model on a reviewer definition is `.claude/agents/opus-reviewer.md:35`.

**Why the fix pass changes model rather than re-running Opus.** A reviewer
re-reading its own accepted findings is checking its own work, and the fixes were
written from its report, so the two share a premise. Changing the model makes the
blindness a property of the harness rather than of an instruction, which is the
same reason `opus-reviewer` is composed as a two-model council. It is also the
cheaper direction: Fable is on an account spend limit that has already killed one
gate mid-review (`opus-reviewer.md:36`), so it goes on the **second, narrower**
pass, over a fix diff, and not on the first pass over a whole phase.

### What binds every leg

- **The report is a tracked file before the next action.** `docs/bias-surface-<L2
  |L5>-review.md` for stage 3, `docs/bias-surface-<L2|L5>-fix-review.md` for
  stage 5, each with its `!docs/…` line in `.gitignore` in the same commit,
  written **before** any fix is applied. A summary is not the artifact and a grep
  over it is not the artifact. An artifact that exists only in context is an
  incident to raise in the turn you notice it, not a schedule item.
- **The dispatch gets its own STATUS line in the turn it happens**, carrying the
  four things a resume cannot re-derive: the report path, **the commit the agent
  is reading** (its findings cite lines against that revision, so resolve a
  citation with `git show <sha>:<path>`, never against the working copy), the
  scope it was given, and the one `ls` that shows whether it left anything
  behind. Re-log the line as the leg's state changes; a stale dispatch line is
  worse than none.
- **Findings, not edits.** Both legs are read-only on the codebase by definition.
  Every fix is written in the main thread, red-first, with the mutation that pins
  it.

---

## 8.2 Stage 3 output: the verified fix list

Written 2026-08-28 at the end of stage 3, at xhigh, from `docs/bias-surface-l2-review.md` plus the
caller verification section appended to it. **Every item below was checked against the code before it
was accepted**, and the two the reviewer could not run were settled by command. Stage 5 executes this
list at high effort without re-deriving it.

Order is dependency-first, not severity-first: B3 and B4 are test-only and touch nothing, so they land
first and cannot be destabilised by the behaviour changes after them.

| # | id | kind | files | red-first? |
|---|---|---|---|---|
| 1 | F-B3 | test only | `SignalBoard.bias.test.tsx` | no—mutation-first |
| 2 | F-B4 | test only | new `useSignalFeed.test.tsx`, `tests/test_signals_product_scope.py` | no—mutation-first |
| 3 | F-B2 | behaviour | `SignalBoard.tsx` | yes |
| 4 | F-B1 | behaviour | `useSignalFeed.ts` | yes |
| 5 | F-M2 | behaviour | `episode_emission.py`, `main.py` | yes |
| 6 | F-M1 | comment + this plan | `main.py`, `episode_emission.py`, §5 step 3 | no |
| 7 | F-N1 | this plan | STATUS block | no |
|—| M4 | **operator's call** |—| not mine |

**Why B3 and B4 are not red-first.** Red-first binds behaviour changes. Both of these add an arm to
pin behaviour that is already correct, so the arm passes on arrival and the evidence it is
load-bearing is the mutation, not a red commit. That is `pin-the-defect`, and it is the exemption §
"Red before green" already carries for changes with no behaviour to pin.

### 1. F-B3—pin the routing key so a status rename cannot re-arm a mark

The requirement is written four times (step 5(c), step 8, H3, `store/signals.ts:53-56`) and the code
honours it at every site. Nothing tests it: `episode_emission` appears in exactly one frontend fixture,
`SignalBoard.bias.test.tsx:34`, and that fixture also sets `status: 'EMISSION'` at `:32`, so no arm can
tell the two discriminators apart. **Verified by applying the mutant**: rewriting the split at
`SignalBoard.tsx:358-359` to `s.status === 'EMISSION'` / `s.status !== 'EMISSION'` leaves all eleven
arms green.

- **Arms.** `emission({ status: 'ACTIVE' })` lands in BIAS and leaves ACTIVE empty. Second arm,
  `emission({ episode_emission: 'yes' })` lands in the lifecycle columns, which pins
  `signalCard.ts:72-74`'s documented `=== true` against both `'episode_emission' in raw` and
  `!!raw.episode_emission`.
- **Why the fixture is realistic, not a contrivance.** `_signal_status` returns an explicit status
  first (`serializers.py:531-533`), and the Python suite already builds the analogue at
  `test_signal_bias_keys.py:121`.
- **Mutation.** The status-routed split above, plus `shownStatus === 'EMISSION'` at `SignalBoard.tsx:162`,
  `:182`, `:195` and `derivedStatus(s) === 'EMISSION'` at `IntelPage.tsx:69`. Each must turn an arm red.

### 2. F-B4—pin root-symbol scoping across the two instrument forms

⚠️ **New at stage 3, from the DB read, and it is not a defect to fix—it is a dependency to pin.**
Every emission row is stored under the **bare contract** and every AI signal under the
**exchange-qualified** form, with no overlap:

| instrument | EP rows | AI rows |
|---|---|---|
| `NQU6` | 3 | 0 |
| `GCZ6` | 3 | 0 |
| `GCZ6:COMEX` | 0 | 47 |
| `ESU6:CME` | 0 | 43 |
| `NQU6:CME` | 0 | 40 |

That is the seam between two subsystems, not a bug: `public.pattern_episodes` holds only bare
contracts, and `to_signal` passes `self.instrument` through unchanged (`episode_emission.py:85`).
Since `confirming_at` is the documented join key back into `pattern_episodes`
(`episode_emission.py:92-94`), the bare form is the defensible one to store and changing it would break
the side the row points at. **So no production change.**

What makes it worth an item is that the bias surface is visible today only because two independent
scopes happen to key on the root symbol, and neither is tested with an emission's instrument:

- `product_scope` (`signals/product_scope.py:43-44`) falls back to
  `get_active_product().root_symbol`, and both list call sites pass no prefix
  (`websocket/server.py:1380`, `:1382-1385`), so `LIKE 'GC%'` spans both forms.
- `belongsToProduct` (`useSignalFeed.ts:38-41`) is fed `facts[active]?.root_symbol` from
  `App.tsx:43`, so `'GCZ6'.startsWith('GC')` is true. **This was the leading hypothesis for a second
  blocker and the call site refutes it.** Had `App.tsx` passed the qualified contract, every emission
  card would be dropped at `useSignalFeed.ts:76` and L2 would render nothing.

- **Arms.** Python: rows at `GCZ6` and `GCZ6:COMEX` both come back from one unscoped-prefix
  `list_signal_sessions` / `list_signals`. TypeScript: `belongsToProduct('GCZ6', 'GC')` is true and
  `belongsToProduct('GCZ6:COMEX', 'GC')` is true.
- **Mutation.** Scope on the qualified contract instead of the root, on each side independently. Both
  arms must go red.

### 3. F-B2—the two counters left reading the unsplit list

L2 split the three lifecycle columns and fixed `IntelPage`'s ACTIVE strip, and left two of the four
counters over the same list unsplit: the module badge at `SignalBoard.tsx:378` and the empty-state gate
at `:404`. F14 named two sites; there are four. A killzone with two emissions and no AI signal renders
three empty columns under a badge reading 2, with no empty state to explain it, and that is the common
case here rather than an edge.

- **Fix.** `:378` reads the count the board will actually render—`signals.length` when `biasOn`,
  `lifecycle.length` otherwise. `:404` takes the same treatment, so a board holding only hidden
  emissions says "no signals yet".
- **M5, folded in because it is the same defect at a third counter.** The truncation banner at `:412-416`
  prints the constant `RANGE_CARD_CAP` (120, `useSignalRange.ts:25`), so with bias off it claims 120 rows
  while rendering fewer. It prints the rendered count instead. The cap itself is left alone: the fetch has
  to happen for the BIAS control's own count to be honest.
- **Arm.** Seed `[emission()]` alone with bias off: the empty state renders and the badge reads 0. One
  arm covers `:378` and `:404` together. A second arm covers the banner.
- **Mutation.** Revert either site to `signals.length`. Each must turn an arm red.

### 4. F-B1—on a cold load the board fetches only the emission session

**The blocker, and it is CONFIRMED live rather than analytic.** Measured 2026-08-28: GC's newest
signals row is `EP280826NY3` at 15:00:13Z against its newest AI signal at 14:10:00Z, and NQ's is
`EP280826NY3` at 15:31:48Z against an AI signal from the previous day. `useSignalFeed.ts:57` takes
`sessionsReply[0]` and stops, `list_signal_sessions` returns groups ordered by their newest row, and
D460 gave emissions their own session key by putting `EP` inside the capture group
(`repository.py:254-256`). So on GC and NQ today, a cold load fetches `EP280826NY` alone and every AI
signal is absent until a fresh `SIGNAL_CREATED` arrives, which for a signal generated 95 minutes ago
never comes. The same store feeds the chart (`useOverlayData.ts:370`), so the signal pins go too.

⚠️ **Pre-existing, root-caused to D460, and NOT introduced by L1 or L2**—the decision that shipped
the regex considered the RANGE selector and never considered `sessionsReply[0]`. It is still the state
the operator would judge L2 in, and a bug found while doing a task belongs to that task.

⚠️ **Blast radius is the COLD LOAD only.** A reconnect or a product switch does not wipe the board:
`loadInitial` routes through `mergeById`, which is a union (`store/signals.ts:130-135`), `byProduct` is
module-level, and `LIST_CAP` is 200. The reviewer wrote the wider claim and then refuted it itself.

- **Fix.** `useSignalFeed.ts:57` selects the newest non-`EP` session **and** the newest `EP` session and
  loads both, concatenating into one `loadInitial`. The client-side discriminator is
  `!key.startsWith('EP')`; the backend equivalent already exists as `EPISODE_CODE_PREFIX` /
  `not_episode_code_sql` (`signal_code.py:24`, `:27-33`). ⛔ **Do not filter `EP` out**—that takes
  emissions back off the live board and undoes L2.
- **Arm.** A new `useSignalFeed.test.tsx` with a fake data source whose `list_signal_sessions` returns
  `['EP280826NY', '280826NY']`, asserting the store ends up holding **both** cards **from an empty
  start**. The empty start is load-bearing: the union hides the defect on any pre-populated store.
- **Mutation.** Restore `sessionsReply[0]`. The arm must go red.

### 5. F-M2—`emission_delivery_failed` names no leg

`fan_out` discards which leg failed (`episode_emission.py:205-214`) and the service logs one event
with no leg field (`:297-302`). With two legs and one ambiguous line, an operator reading
`emission_delivery_failed` after a Telegram rate-limit concludes nothing was delivered, when the
dashboard did get the row.

- **Fix.** Named legs: `fan_out(("telegram", bot.broadcast_signal), ("ws", _ws_deliver))`, with the name
  threaded into the raised exception or onto a `leg=` field on the service's log.
- **Arm.** The four existing `fan_out` arms already pin the ordering and re-raise semantics the change
  must preserve; one new arm asserts the failing leg's **name** reaches the log.
- **Mutation.** Report the second leg's name for a first-leg failure. The new arm must go red.
- ✅ **Cleared and not to be re-opened: there is no double-Telegram risk.** `on_armed` catches and only
  logs, `EpisodeArmed` has one subscriber, `_ws_deliver` never publishes `SignalGenerated`, and
  `save_signal` runs before delivery so a re-emit would mint a new code anyway.

### 6. F-M1—the WS leg cannot report a failure, so correct the claim rather than the mechanism

`broadcast_payload` swallows every exception and never re-raises (`websocket/server.py:1111-1120`), so
once control reaches it the WS leg cannot fail. What can still raise in `_ws_deliver` is the frame
construction ahead of the call. The plan's step 3 justification and `fan_out`'s docstring both claim
the re-raise keeps `episodes.emission_delivery_failed` reachable for this leg. For the WS leg that is
false.

⛔ **The reviewer's alternative—make `broadcast_payload` report failure—is REJECTED, and not on
blast-radius grounds alone.** It has six call sites in `main.py` (`:324`, `:3435`, `:5083`, `:5589`,
`:5611`, `:5627`) and a test double typed `-> None` at `tests/test_roll_broadcast.py:33`. Its swallow is
deliberate: a broadcast failure must not take down the producer of the event, which is why every other
caller uses it. Wiring one caller to raise would fire `emission_delivery_failed` on a transient
client-enqueue error where the emission was saved and Telegram delivered—a worse line than the one
that exists. **And the outage is not unobservable**: `server.py:1118` logs `Error broadcasting payload`
itself. The defect is the claim, not the mechanism.

- **Fix.** One comment at the `_ws_deliver` site recording that the WS leg is best-effort by
  construction and where its failures do surface; correct `fan_out`'s docstring, which M2 makes honest
  for the leg that can fail; and strike the WS half of step 3's re-raise justification in §5 so the next
  reader does not inherit the wrong belief.
- No test. There is no behaviour change to pin, and inventing one would be the tautological kind.

### 7. F-N1—the STATUS block cites a §4.6 that does not exist

The headings run 4.1 to 4.5 and then `## 5. The steps`. Re-point the citation at step 6, which is where
the `derivedStatus` decision actually lives. The justification itself is sound and the code honours it;
F-B3 is what makes it tested.

### 8. M4—the chart popover ships an inert "Bias" checkbox. RATIFIED: option 1

⚠️ **RATIFIED 2026-08-28. Per D298 this is a ratification of a recommendation of MINE, not an operator
decision, and it is recorded that way: the call and anything it costs stay mine.** The operator's words
were "I'll go with option 1". That authorises the scope below. It is not a second design pass, and the
choice is not re-openable.

`OverlayPopover.tsx:405-411` writes `pinsGear.bias`, and `overlays/pins.ts:42-45` reads no `gear.bias`
because the drawing is L3 step 10. With §3's "stop after L2 and reassess" and L1+L2 deploying as one
unit, that puts a control on the live chart that does nothing, for however long the reassessment takes.

⚠️ **It is worse than inert, and this half was missing when the finding was first written: the control
is MISLABELLED BY ITS LOCATION.** It sits fifth among four chart-pin toggles (`Absorption`, `Sweeps`,
`Reactions`, `Signals`; ids `ping-abs`, `ping-swp`, `ping-rea`, `ping-sig`) under a gear whose own title
is `EVENT + SIGNAL PINS` (`OverlayPopover.tsx:49`). Every other row in that group draws on the chart.
This one changes a different panel, because §4.5 deliberately shares `pinsGear.bias` with the signal
list. So the reader's model of the whole group is wrong for exactly one row, and nothing on the surface
says which. **That is also what settles option 2**: a disabled control with a "list-only" tooltip keeps
the row in a group it does not belong to and adds a second thing to explain, where deleting it leaves
one honest writer, at the surface §4.5 already calls primary.

**Blast radius, measured rather than estimated. Every row below was read.**

| Site | Verdict | Why |
|---|---|---|
| `OverlayPopover.tsx:405-411` | **DELETE**, 7 lines: the comment plus the whole `<Check id="ping-bias">` | the only writer with no reader |
| `OverlayPopover.test.tsx` | **NO ARM EXISTS**, so the deletion breaks nothing | and that absence is exactly why an inert control shipped unnoticed |
| `store/overlaySettings.ts:98-105`, `:165`, `:288` | **ALL STAY**: the `PinsGear.bias` type, the `bias: false` default, the hydration | the list reads the key, so the state stays live |
| `SignalBoard.tsx:353`, `:390-397` | **STAYS**, and becomes the SOLE writer | §4.5's primary surface, which is what keeps the switch reachable at L2 |
| `overlays/pins.ts:42-45` | **UNTOUCHED** | step 10 adds the read; there is nothing to remove first |
| `chart/draw.test.ts:427`, `:1291`, `:1309`, `:1333` | **STAY**: four `bias:` literals in `PinsGear` fixtures | the type still requires the key |
| orphaned imports | **NONE**: `Check` serves every other row | |

**Red first, and the arm is picked so that step 10 AMENDS it rather than throws it away.** Asserting a
bare absence (`queryByLabelText('Bias')` returning null) dies the moment the control comes back, and it
catches nothing else in the meantime. Assert the SET instead, following the precedent already in the
file at `OverlayPopover.test.tsx:17-37`, which pins the seven master rows and then names the two
controls that moved out:

- open the pins gear with `fireEvent.click(screen.getByRole('button', { name: 'EVENT + SIGNAL PINS
  settings' }))`, which is the pattern at `:47-66`;
- assert the toggle set is exactly `['Absorption', 'Sweeps', 'Reactions', 'Signals']`;
- it goes RED with the checkbox still present, which is the red-first evidence, and green on the
  deletion.

At L3 step 10 that arm changes four names to five rather than being deleted, and until then it catches
any other undrawn control being added to the group. **The restore is written into step 10 itself**,
which is the whole basis on which deleting was ratified: the block returns in the commit that makes it
true, not before.

---

## 8.3 The council, verified

Stage 3 of §8.1 for the L3 and L4 close. **Leg B is verified and in the table; leg A was still
running when this section was opened**, so a row appears here only once I have tried to refute it
against the code myself. Leg B's raw output is `docs/bias-surface-l4-codex-leg.md` and the
consolidated gate is `docs/bias-surface-l4-review.md`.

⚠️ **This section is leg B's verification alone and it is SUPERSEDED as a work list.** Leg A landed
while it was being written, so nothing here carries the `both` attribution and one row changed
verdict afterwards. **The merged table is in `docs/bias-surface-l4-review.md` and the fix list stage
5 executes is §8.4.** It is kept rather than rewritten because the order the verdicts arrived in is
the point: C1 and C5 were later found independently by leg A, which is what makes them the two
findings held with most confidence, and C2 took three wrong readings before an arm settled it.

| # | who | claim | severity as filed | verdict after my check | what it costs |
|---|---|---|---|---|---|
| C1 | codex | `hoveredMark.ts:9` is module-global and the `useMarkerInfo` cleanup never clears it | blocker | **CONFIRMED** | a remount can draw an extended tether with no hover and no card |
| C2 | codex | N13 is not equivalent for the line the brief named | blocker | **RECLASSIFIED**, see below | no production defect. One unrun mutant |
| C3 | codex | every marker card time is host-local while the axis is `Africa/Harare` | major | **CONFIRMED, latent** | invisible on a UTC+2 host, wrong everywhere else |
| C4 | codex | the canvas spy's save and restore omits `lineWidth` | minor | **CONFIRMED** | `pins.ts:245` is unpinned and unpinnable as the spy stands |
| C5 | codex | `pins.ts:301` sorts on `ts` alone, with no secondary key | open question | **CONFIRMED, narrow** | tied stamps pick their lead by arrival order, which differs hydrate against live |

**C1, how it was checked.** `hoveredMark.ts:9` holds `hovered` at module scope, and
`useMarkerInfo.ts:89-93` removes the key listener, detaches the sink, and clears the card without
ever calling `setHoveredMark(null)`. The draw pass reads `getHoveredMark()`, so the next mount of
the same product renders the tether extended for a mark nobody is pointing at. One line in the
cleanup fixes it; the arms it needs are hover, unmount, remount, and two live instances.

**C2, and it is a defect in my brief rather than in the code.** The brief told leg B that N13
removed the hit-null clear at `useMarkerInfo.ts:44`. The plan says the armed-tool clear at `:55`,
and the plan is right. Both lines exist and they are not interchangeable:

- **At `:55` the mutation IS equivalent**, and I re-derived it rather than re-reading the claim.
  `clearMarkerCard` reaches `clearMarkerInfo` while `markerShown` is still true, because
  `ChartEngine.ts:764` sets the flag before `:770` publishes. The `:805` gate therefore lets the
  clear through, and the null it publishes re-enters `show` and clears the tether by the hit-null
  path. The plan's citation stands.
- **At `:44` leg B's mechanism is correct.** The flag is already false by the time `show(null)`
  runs, so `clearMarkerInfo` returns at `:805` and nothing repairs the stale hover.

⛔ **My first reading of that was wrong too, and the correction is leg A's.** I wrote here that `:44`
was a line the pass never mutated and that a mutant there would therefore survive, leaving a test
gap. It does not survive. `useMarkerInfo.test.tsx:333-341`, *"clears on the way out, so no tether
stays extended"*, hovers a bias mark, drives the sink with `null`, and asserts both
`getHoveredMark()` is null **and** that exactly two redraws were asked for. Removing `:44` fails both
assertions, so the mutant is killed twice over. I read the arm before accepting the correction.

**So C2 leaves no work in the code at all.** The plan is right, `:55` is equivalent, `:44` is
pinned, and the only defect was in the brief I wrote. What it does leave is a lesson worth the row:
leg B reasoned correctly from mechanism to a defect and never checked whether a test already covered
the line, and I then repeated the same omission when I verified it. Mechanism alone is a hypothesis.
The arm is the measurement.

**C3, and the codebase already knew.** `format.ts:61`'s `fmtTs` follows the host timezone;
`axes.ts:188` pins the chart axis to `Africa/Harare`. `SignalBoard.tsx:88` carries the comment
*"bare `fmtTs` follows the host TZ"* and formats explicitly for that reason, so this exact trap was
found once and fixed in one place. The marker cards never got it, and `markerCardContent.ts` uses
bare `fmtTs` at `:28`, `:98`, `:109`, `:119`, `:148`, `:170`, `:197`, and `:226`.

⚠️ **Only `:148` is mine.** The other seven are pre-existing and belong to marker kinds this plan
never touched, so the fix is a scope call rather than a free one, and it is taken in §8.4 with its
reasoning rather than here. Severity is latent: the operator's host is UTC+2, which IS
`Africa/Harare`, so today the two agree and nothing is visibly wrong.

**C4, and the spy tells on itself.** `draw.test.ts:59-70` pushes and pops `globalAlpha`, the dash,
and `strokeStyle`, and `:67-68` explains why `strokeStyle` had to be added: *"a colour set inside a
save and read after one looks right here and is gone on the canvas."* `lineWidth` is the same class
and was missed, so `pins.ts:245` restating it after the restore is unpinned. `strokes` does not
record a width either, so no arm could assert one even if the restore were modelled. Both halves
have to change together.

**C5.** `pins.ts:301` is `g.sort((a, b) => b.ts - a.ts)`. Array sort is stable, so equal stamps keep
input order, which is the store's arrival order. A hydrate and a live tape can deliver two emissions
sharing a second in either order, and the lead decides the capsule's conviction height, the card, and
the tether's level. A secondary key is one line and makes it total.

**What leg B refuted, and the one that matters.** M1 was refuted as a blocker: the parser keeps
`entry_price` and `level_price` distinct, routing branches on `episodeEmission` before it reads
`entryPrice`, and the fixture already carries a finite price. That is the refutation to weigh most
carefully, because §6 M1 predicted that exact mutant as the false green **before any code existed**.
A refutation is a finding and gets the same treatment, so it is re-checked against leg A rather than
accepted on one leg's word.

---

## 8.4 Stage 3 output: the council fix list

The merged table, the adjudications, and the three measurements neither leg could take are in
`docs/bias-surface-l4-review.md` under *Caller verification and consolidated findings*. This section
is only what stage 5 executes, in §8.2's shape: an anchor, the arm that pins it, and the mutant that
proves the arm. **Nothing here is written yet, and nothing is written until the effort handback.**

Seven code items and one that leaves this desk. Ordered by consequence, not by leg.

**1. F1, the hover singleton outlives the chart. Both legs, independently.**
`useMarkerInfo.ts:89-93` removes the key listener, detaches the sink, and clears the card, but never
calls `setHoveredMark(null)`, and `hovered` is module scope at `hoveredMark.ts:9`. A remount of the
same product paints an extended tether and its terminus at a price with no pointer on it and no card.
The test file's own `afterEach` resets the singleton, which is the tell that it is global state.
- **fix:** `setHoveredMark(null)` in the cleanup.
- **arm:** hover an emission, unmount, remount, assert `getHoveredMark()` is null and that no tether
  is drawn. A second arm with two live instances.
- **mutant:** delete the new line; the remount arm must fail.

**2. F2, the group lead is not a total order. Both legs, independently.**
`pins.ts:301` is `g.sort((a, b) => b.ts - a.ts)`. Stamps land at one-second resolution
(`signalCard.ts:21`), and the store's two entry paths tie oppositely: `upsertCreated` prepends
(`signals.ts:160`) while `mergeById` sorts a map whose order is existing-then-incoming
(`signals.ts:134`). The lead decides the capsule side, colour, chevron, conviction height, the tether
target, and the card headline, so the same data can render bull live and bear after a reload.
- **fix:** a secondary key on `code`, making the order total.
- **arm:** two emissions sharing a timestamp, fed in both input orders, same lead both times.
- **mutant:** drop the tie-break; the arm must fail in exactly one of the two orders.
- ⚠️ **latent, and measured so.** Zero same-second ties across all 387 signals, and the six emissions
  that exist are all distinct seconds. Grouping itself IS observed: two NQ emissions 110 seconds
  apart share one 5M bar. Fixed because it is one line, not because it has fired.

**3. F3, the conviction clip's `restore()` cannot be falsified. Leg A.**
`pins.ts:265` closes the `save()`/`clip()` at `:258-261`. `draw.test.ts:93` is `clip() {}` with no
stack, so deleting `:265` changes nothing any arm records, while on a real canvas it would leave the
clip active for the whole remainder of the frame. No mutant in either pass targeted it.
- **fix:** the spy models a clip region, or at minimum a save/restore depth that an arm can assert
  returns to zero.
- **arm:** two marks in view; the second capsule and everything after it still draw.
- **mutant:** delete `pins.ts:265`; the new arm must fail.

**4. F4, the spy's save and restore omits `lineWidth`. Leg B.**
`draw.test.ts:59-70` stacks `globalAlpha`, the dash, and `strokeStyle`, and `:67-68` records why
`strokeStyle` had to be added. `lineWidth` is the same class and was missed, so `pins.ts:245`
restating the width after the restore is unpinned. `strokes` does not record a width either, so no
arm could assert one even with the stack fixed.
- **fix:** both halves. Stack `lineWidth` across save and restore, and record it on each stroke.
- **arm:** begin at a non-1 width, draw a tether, assert the terminus stroke is 1.
- **mutant:** delete `pins.ts:245`; the arm must fail.
- 🔑 F3 and F4 are ONE finding about the spy found from two sides, and each leg found only its own.
  Do them in one commit and re-run **both** L3 and L4 mutation sets afterwards, because a spy that
  models more can change which older mutants were being killed vacuously.

**5. F5, the card's clock disagrees with the axis above it. Leg B, with an executed control.**
`markerCardContent.ts` formats every card time with bare `fmtTs`, which follows the host timezone
(`format.ts:61`), while the chart axis is pinned to `Africa/Harare` (`axes.ts:188`). Leg B measured
`09:14:30` against `11:14:30` for one instant under `TZ=UTC`. `SignalBoard.tsx:88` already carries
the comment *"bare `fmtTs` follows the host TZ"* and formats explicitly for exactly this reason, so
the trap was found once and fixed in one place and the marker cards never got it.
- ⚠️ **SCOPE CALL, and I am taking it rather than asking.** Only `:148` is L3's. The other seven
  sites belong to marker kinds this plan never touched. Fixing one leaves the bias card disagreeing
  with the other cards on the same chart, which is a worse state than the one it replaces, so the
  fix is the whole file behind one shared formatter. That is one file, one import, and eight
  mechanical call sites, and it is the "replace, do not accumulate" reading: two clock conventions in
  one file is the accumulation.
- **arm:** render a card under a non-Harare process timezone and assert the card time equals the axis
  time for the same instant.
- **mutant:** put one site back to bare `fmtTs`; the arm must fail.
- **latent:** the operator's host is UTC+2, which IS `Africa/Harare`, so today the two agree and
  nothing is visibly wrong. It fires for any other viewer.

**6. F6, the side defaults open. Leg A.**
`useOverlayData.ts:220` is `s.signalType === 'SHORT' ? 'S' : 'B'`, so anything that is not exactly
`SHORT` renders as a long bias, where `SignalBoard.tsx:60-63` resolves three ways. Latent: production
carries only `LONG` and `SHORT`.
- **fix:** match the board's three-way resolution and skip the pin when the side is unknown.
- **arm:** a card with an unrecognised `signalType` produces no bias pin.
- **mutant:** restore the fail-open ternary; the arm must fail.

**7. F7, two fields are carried and rendered nowhere. Leg A.**
`episodeType` and `confirmingAt` are parsed, put on `BiasPinLive` (`useOverlayData.ts:224-225`), and
read by nothing, and the comment justifying them cites L5, which is dropped. Production populates
both, so this is live dead weight rather than an unused optional.
- **fix:** remove both from `BiasPinLive` and the comment with them. Keep the parse in
  `signalCard.ts`, which is the wire contract and is not L5's.
- **arm:** none needed; the type change is the gate and `tsc -b` is the check.
- 🔑 This is the "replace, do not accumulate" rule catching the L5 drop. §10.2 removed the consumer
  and the producer stayed.

**8. O3, the crosshair chip buries the capsule. ✅ RATIFIED 2026-08-30: option 1, grow the band.**
The crosshair time chip paints over the bias capsule. `pins.ts:216` puts the capsule at
`y = H - padB + 1` with `BIAS_H = 13`; `ChartEngine.ts:1459` draws an opaque `C.bg3`
`fillRect(X - 25, H - padB + 2, 50, 15)` at `:1422`, **after** the overlays at `:1394`. That is 12 of
the capsule's 13 rows, and `cursor: 'cross'` is the default.
- ⚠️ **Worse than leg A filed it, on two counts.** The time chip sits OUTSIDE the `hoverY` gate the
  price chip gets at `:1431`, so it paints whenever the pointer is anywhere in that column, including
  high in the price area with no intent to touch the mark. And the live conviction range is 0.33 to
  0.46, so the fill is 4 to 6 pixels and sits entirely inside the covered rows, so the meter is the
  part that is completely gone at every conviction the tape has produced.
- **fix:** `PAD_B` 26 to 29 (`ChartEngine.ts:57`), and the chip's band offset 2 to 14
  (`:1459` and `:1461`, with the text baseline at `:1465` following it). The capsule holds `+1..+13`
  and the chip takes `+14..+28`, so the rows are disjoint and neither is layered over the other.
- **arm:** the two rectangles do not intersect, asserted from the constants rather than from a
  screenshot, plus an arm that the capsule's own rows are untouched by the chip's rect.
- **mutant:** put `PAD_B` back to 26, or the offset back to 2; the intersection arm must fail.
- ⚠️ **`PAD_B` is read by more than the chip.** It sets the plot floor at `:1429`, the price chip's
  gate at `:1431`, `px2y`/`y2px`, and the gutter render. Grow it and every one of those moves by 3 px,
  which is the whole reason this was the operator's call and not mine to take.
- 🔑 **Attribution, D298: this stays MINE.** Option 1 was my recommendation, put with the geometry
  measured from source and rendered at 6x in the artifact *Axis Band Collision*, and the operator
  ratified it with *"option 1 makes the most sense"*. Recorded as **D473**. The three rejected options
  each paid for the capsule out of something else on the same band: the axis label the chip exists to
  mask, the chip's availability at the moment the axis is being read, or two characters of the
  timestamp. What made it the operator's to ratify is that it moves the bottom edge of every chart on
  every product whether or not a bias mark is present.

**What is NOT on this list, and why.** M1 is equivalent on three independent arguments, the third
being that no emission on the wire carries `entry_price` at all. N13 is equivalent as the plan states
it, and the brief that said otherwise was mine and is corrected in §8.3. Leg B's seven other
refutations were re-checked and stand.

---

## 9. Out of scope

Any `.env.prod` write. Any template edit (the arming is done, §11). Any change to the
ledger arithmetic, the weights or the thresholds — D464 settled those and this
plan only *displays* them. The Telegram formatter. The `confidence: "LOW"`
hardcode in `to_signal`, which is a backend question and not this surface's.

## 10. Open — the operator's calls

1. ✅ **ANSWERED 2026-08-28: ES and NQ get armed.** Operator ruling, given as
   "ES and NQ will be armed now". The edit is in both draft templates and the
   measurement behind it is §11. Every surface in this plan now holds three
   products, which changes nothing structural, since the row is per-product
   already. It does mean L2's list can carry three emissions in a session rather
   than one, and L3's gutter can hold three marks on one chart.
2. ✅ **ANSWERED 2026-08-29: L5 IS DROPPED, both steps, and the plan closes at
   L4.** Operator ruling, given as *"I dont want the intel deep link anymore"*
   and then, after I explained what the pin was and recommended dropping it too,
   *"yeah lets drop it all"*. ⚠️ **The two halves have different authors and per
   D298 must not be collapsed:** the link is the operator's own call, stated
   first and unprompted; dropping the pin as well is a recommendation of MINE
   that they ratified. The reasoning, the three rejected alternatives, and what a
   trader consequently does not get are in **D471**. §4.4 below is kept rather
   than deleted, because the reversal it records is now itself reversed, and
   §4.3 item 2 is dropped under §6 M2.
3. **Whether to stop after L2** and look at the row on screen before L3 starts.
   Recommended.
4. ✅ **ANSWERED 2026-08-31: no neutral chart glyph is built, and the answer is
   MINE.** The operator delegated this rather than ruling on it, with *"I'll go
   with your recommendations for these items"*, so per D298 it is a ratification
   of my recommendation below and not their call. What settled it was a
   measurement the item could not make: **390 of 390 stored signal rows are LONG
   or SHORT**, emission rows included, so the null branch guards a malformed
   payload rather than a market state. **D482** and
   `tasks/band-collision-plan-2026-08-31.md` §1 carry it. No code: the behaviour
   is already pinned at `useOverlayData.test.ts:230` and `:252`. The item as
   raised follows.
   **Is there a neutral chart glyph, and if so what does it look like?** Raised
   2026-08-31 out of F-G2. `pinSide` now returns null for a `signalType` that is
   neither `LONG` nor `SHORT`, and a null side draws nothing at all. The council's
   fix list said to draw neutral instead, and I did not, for a reason that is a
   coding call: F6 had already ruled the same way for the capsule one stage
   earlier, on the ground that *a capsule is a direction and has no neutral
   rendering to fall back to*, and the signal triangle is the same shape of
   object. What is NOT a coding call is whether the chart should acquire such a
   glyph, because that is a mark a trader reads and therefore yours.
   **What it costs as shipped:** a card whose side does not parse is invisible on
   the chart. It is still on the signal list, so nothing is lost silently, and
   `signalCard.ts` misses to `''`, so a payload that omits the field entirely
   lands here rather than drawing a LONG arrow at a real entry price, which is
   what it used to do.
   **What a fix would need from you:** a shape that is legibly not a direction,
   at 13px, in the same band as a capsule and a tablet, in both themes. My
   recommendation is to leave it undrawn: the frequency is a defect rate rather
   than a market state, and a mark for it teaches a trader to read a fourth glyph
   that should never appear.
5. ✅ **ANSWERED 2026-08-31: a fully covered tablet YIELDS the band, keeping a
   5px lip, and the answer is MINE.** Delegated on the same message as item 4, so
   per D298 it is a ratification of a recommendation and not the operator's call.
   ⚠️ **Note that the item below says "I have no recommendation", so the
   recommendation was formed AFTER it, on one measurement: the band has no spare
   row under the capsule, because `PAD_B` is 29 and D473 gave rows 14 to 28 to
   the time chip.** That kills the vertical shape outright and forces the fork
   between putting a mark in the price field and giving up the tablet's glyph.
   Yielding's worst case is today's behaviour; lifting's worst case is a new
   false claim. A **fourth** shape not listed below, lifting the tablet clear,
   was the strongest rejected option. **D482** and
   `tasks/band-collision-plan-2026-08-31.md` §2 carry the design, all four
   rejected shapes, and the steps. It supersedes D481's hit snap. The item as
   raised follows.
   **The news tablet is effectively invisible on a bar it shares with a capsule.**
   Raised 2026-08-31, and it is the half of G1 that I could not take. G1a, the
   hit centres, was a coding call and is fixed: both band marks now push the same
   centre, so the overlap resolves on paint order and the picker returns the
   capsule, which is what the screen shows. G1b is what the screen showing that
   MEANS. The tablet draws first and the capsule draws over it, and the capsule
   is 18x13 against the tablet's 11x15 in the same band, so all that survives is
   the 2px rise above the band's top edge. The glyph is fully covered.
   **So on a bar carrying both, a trader cannot see that a release happened.**
   Half-hour releases and emission bursts genuinely coincide; that is not a rare
   pixel case.
   **The three shapes a fix takes, and each is a design call:** offset the two
   horizontally within the bar, stack them vertically at the cost of a taller
   band, or merge them into one mark whose card carries both. I have no
   recommendation, because all three trade something a trader sees for something
   else a trader sees, and none of them is cheaper than the others in code.

---

## 11. Arming ES and NQ: the measurement

Operator ruling 2026-08-28: **"ES and NQ will be armed now - measure and
investigate if needed."** Registered in `tasks/operator-rulings.md`; the
substance is here, and the decision row is **D465**.

### 11.1 The lever, and what it takes effect on

This is the part that had to be settled before the edit, because it decides
whether the change is live, staged, or inert.

`emission_enabled` is **not** an environment variable and **not** live-on-next-
read. It is a template field, parsed into `LedgerConfig`, captured **once** at
process construction:

- `main.py:2519` — `emission_enabled=lambda: bias_ledger.config.emission_enabled`,
  with the comment beside it recording the call: *"DE-24 landed the flag on the
  product template (P7.4a), so arming is a restart rather than a recreate."*
- `runner.py:139` — the runner stores that callable and evaluates it per cycle,
  so the *read* is live but the *value* is frozen at the config the process was
  built with.

So the template edit is a **staged** change on the `config/` live bind mount.
Both of that mount's hazards apply and they point in opposite directions: the
file is inside the running containers the instant the `Edit` returns, and none
of the three processes will act on it until it restarts. Treat it exactly like
the `.env.prod` delayed-action case until §11.4 is done.

The probe that settles the resolved value, run from PowerShell (the Bash tool
rewrites container-side paths):

```powershell
$probe = "from booksmart.products.profiles import load_profile_from_env, resolve_path; from booksmart.products.templates import load_template; from booksmart.config import load_episodes_config; p=load_profile_from_env(); q=resolve_path(p.instance.template); t=load_template(q); c=load_episodes_config(t); print('RESOLVED', p.instance.product, q, 'enabled=', c.emission_enabled, 'thr=', c.conviction_threshold)"
foreach ($svc in 'booksmart','booksmart-es','booksmart-nq') {
  docker compose --env-file .env.prod -p booksmart exec -T $svc python -c $probe
}
```

**Ordering check, both sides, per the `config/` rule.** Before the edit it
returned GC `True/0.36`, ES `False/0.88`, NQ `False/0.32`, and each product
resolving its own file. So the deployed image already carries the
`emission_enabled` field and parses all three templates. After the edit it
returned `True` for all three, and `import booksmart.ai.specialists` still
succeeds in both edited containers. The next restart therefore cannot
crash-loop on this change, which is the failure the 2026-08-14 incident was.

### 11.2 What the gate log actually says

The live gate already logs its own decision, so the ledger did not need
recomputing. `runner.py:746-765` emits `episodes.emission_check` carrying
`conviction`, `conviction_met`, `threshold`, `fresh_type` and `at`, which is
both limbs of the predicate, per evaluation. Captured with an OS-level
redirect, because
structlog writes to stderr and PowerShell drops it otherwise:

```powershell
cmd /c "docker logs --since 24h booksmart-booksmart-es-1 > out.log 2>&1"
```

Counting rows whose `fresh_type` is non-null (limb 2 satisfied) and whose
`conviction` clears the product's own D464 threshold (limb 1):

| product | gate | window | checks | limb 2 met | max conviction | **would emit** |
|---|---|---|---|---|---|---|
| GC | 0.36 | 12.6 h | 30 | 15 | 0.2419 | **0** |
| ES | 0.88 | 10.1 h | 34 | 20 | 0.2800 | **0** |
| NQ | 0.32 | 12.3 h | 28 | 20 | 0.3141 | **0** |

Three findings, in order of how much they change the plan:

1. **All three running processes hold `threshold=0.6`, not their D464 value.**
   Every `episodes.emission_check` line in the capture reports `thr=0.6`. D464
   shipped on 2026-08-27 and **has never taken effect on any product**, because
   nothing has restarted since. The template is cached per process, and the
   threshold is captured into `LedgerConfig` the same way `emission_enabled` is.
2. **GC is armed at a threshold it cannot reach.** GC's log shows
   `enabled=True` with `thr=0.6`, and D464 measured GC's 61.8 h peak at 0.4055.
   So the one product the operator armed has been structurally silent since it
   was armed, and the fix for that is already committed and merely unlanded.
   This is why §11.4 restarts GC too.
3. **At the D464 gates, nothing emits over this window on any product.** NQ is
   the interesting one: its peak of 0.3141 misses its own 0.32 gate by 0.0059,
   about one part in fifty.

### 11.3 The threshold call, and why they do not move

**Recommendation, and it is mine under D298 rather than the operator's: arm at
the D464 thresholds unchanged.** Four reasons, and the last is the one that
decides it:

- Zero over twelve hours is **not** evidence against the design target. D464
  set each gate at that product's own p99 precisely to target roughly one
  emission per product per day, which makes the three-per-session cap a backstop
  rather than the mechanism. Half a day with no p99 event is the expected case,
  not a refutation.
- D464's sample is **five times longer** (61.8 h, 832 stored episodes) and it
  contains a burst. This window contains none. Re-fitting a tail statistic to
  the quieter of two samples is fitting to noise.
- For a first arming on two products that have never emitted, **under-firing is
  the safe failure direction**. A gate set too low floods a Telegram thread and
  the trader learns to ignore the row, which is unrecoverable in a way that a
  quiet week is not.
- Nothing about arming is expensive to reverse. It is one line in a template
  and one restart, and §11.1 is the probe that proves which state a process is
  in. A threshold moved on thin evidence costs more than a threshold left alone
  for a week.

**What stays flagged.** ES's 0.88 is the least trustworthy of the three and
D464 already said so: ES's entire population above 0.60 is nineteen anchors
inside one 72-minute window on one product side, so 0.88 is a statistic about a
single event. Arming makes that *more* pressing rather than less, because the
consequence is no longer a log line: armed at 0.88, ES will be silent in normal
tape and then emit in a cluster during a burst, which is the shape D464 said it
wanted to avoid. The trigger is unchanged, which is to recalibrate on a second
independent burst, and the arming does not create one.

**The review that closes this.** Seven days after the restart, re-run §11.2's
count over the pooled live gate log rather than the recomputed ledger, because
the live log is now the better instrument: it records the real predicate at the
real cadence, and after §11.4 it records it at the real thresholds. If ES has
emitted zero and NQ fewer than three across that week, recalibrate all three
off that log. This is unscheduled and is listed in the STATUS block's OPEN
field.

### 11.4 The restart, and its cost

Arming needs `docker compose restart` on `booksmart-es` and `booksmart-nq`, and
on `booksmart` as well so finding 2 above is closed in the same window.

Not a recreate and not a deploy: nothing in the image changes, and the compose
environment is untouched, so none of the `.env.prod` staged-change hazard
applies. What it does cost is tape. `HISTORY_PLANT` allows one session per
login, so restarts are taken one product at a time rather than together, and
each costs a few minutes of that product's feed. Take the window before the
13:30Z cash open rather than inside it.

Verify each with the §11.1 probe plus the first `episodes.emission_check` line
after the restart, which must report the product's own threshold rather than
0.6. That log line is the confirmation, because it is the running process
speaking rather than the file.

### 11.5 What arming does not change

No layer in this plan changes shape. L1's serializer gap, L2's list row, L3's
gutter mark, L4's bubble and L5's intel link are all per-product already and
none of them branches on which products are armed. Two second-order effects
are worth holding:

- **L2's list can now hold three emissions in a session where it previously
  held one**, so the "rare row" premise the design leans on is three times
  weaker than it was. It is still rare in absolute terms, because the cap is
  three per product per session and the measured rate is far below it. But if
  ever stops reading as rare, this is the change that did it.
- **The `signals` delivery category is whitelisted on all three profiles**
  (`config/profiles/`: GC 14, ES 4, NQ 10), so an ES or NQ emission has a
  Telegram destination the moment it fires. Arming is therefore visible to the
  trader immediately, without any of L1 to L5. That is a reason to keep the
  thresholds conservative, and it is the fourth bullet in §11.3 stated from the
  delivery side.

### 11.6 The restart, and how the arming was confirmed

Restarted one product at a time, before the 13:30Z cash open: **ES at
12:42:42Z, NQ at 12:43:41Z, GC at 12:43:49Z**. All three booted clean, with no
traceback, no `TemplateError` and no unresolved skill token in any boot log,
which is the specific control the 2026-08-14 incident earned.

⚠️ **The obvious instrument does not work, and mistaking it for evidence is the
trap here.** The §11.1 probe runs `docker compose exec`, which starts a **new**
Python process that reads the file. It therefore says nothing about the process
that is already running, which is the only thing arming depends on. The direct
observation is the first `episodes.emission_check` line stamped after the
container's own `StartedAt`, and ⚠️ **the three lines captured immediately after
the restarts are the OLD processes flushing at shutdown**: their stamps fall
inside the restart second and all three still read `thr=0.6`.

**No such line had appeared 14 minutes after the last restart, on any product.**
That is quiet tape rather than a fault, and it was checked rather than assumed:
in the four minutes to 12:57Z each container logged 13 to 14 lines with a
newest stamp within a second of the clock, so all three are alive and consuming
tape. The gate fires on episode resolution, which ran at roughly one per
25 minutes per product before the restart, and the window straddled the
pre-open lull.

**So the confirmation is built from both ends instead, and every link but the
last is measured:**

| # | link | how | value |
|---|---|---|---|
| 1 | the file each process resolves | measured, in-container, through the product's own profile | GC `gc-default.yaml`, ES `es-draft.yaml`, NQ `nq-draft.yaml` |
| 2 | what that file now says | measured, in-container, after the edit | `enabled=True` on all three; thresholds 0.36, 0.88, 0.32 |
| 3 | when that file last changed, as the container sees it | measured, `os.path.getmtime` on the mounted path | GC 09:09:41Z (D464), ES 12:27:19Z, NQ 12:27:21Z |
| 4 | when the process started | measured, `docker inspect .State.StartedAt` | GC 12:43:49Z, ES 12:42:41Z, NQ 12:43:41Z |
| 5 | the config is built at construction and never re-read | **mechanism**, read at `main.py:2508` and `:2519` | `BiasLedger(..., config=load_episodes_config(analysis_template))` |

Every process started **after** the edit it reads, on the file it resolves, and
the config is built once at construction. **ES, NQ and GC are armed and live.**
Link 5 is the one link taken from the source rather than from an instrument,
and it is labelled that way on purpose.

🔑 **Do not treat the missing log echo as an open item.** It is redundant
confirmation of a chain that is already closed, and it arrives on its own with
the first resolved episode on each product. If it ever arrives reading `0.6`,
that refutes link 5 and is worth a diagnosis; nothing else about it is
interesting.

---

## 12. The effort-gap audit, 2026-08-28

The operator ruled that implementation runs at high effort while the plan is
written at max, and asked for the plan to carry every error a higher-effort
implementation would have avoided. This pass re-read the plan against the code
at `d2312a66` with that question only. Everything it changed is folded into the
sections above; this table is the record, so nothing here needs re-deriving and
none of the refuted claims can come back.

| # | what the plan said | what the code says | where it landed |
|---|---|---|---|
| 1 | step 8: an unrouted emission "silently renders as a normal signal pin at a junk price" | **refuted.** `finiteNumber` turns the missing `entry_price` into `null` and `useOverlayData.ts:371` skips it, so it is dropped, not drawn | F6, step 8, H7, §8 |
| 2 | M1: the toggle store is `ChartToolbar.tsx` or `useChartToolsStore` | **refuted.** `useChartToolsStore` is the armed drawing tool; the store is `useOverlaySettingsStore`, key `pinsGear.bias` | F15, §4.5, M1 |
| 3 | F3: history "returns EMISSION for a payload carrying `episode_emission`" | **incomplete.** It returns an explicit `status` first, which is what makes step 2's rename safe | F3, step 2 |
| 4 | F6: `SignalPinLive { ts, price, dir }` | **stale.** It carries `invalidated` (D75) | F6 |
| 5 | (unstated) the list is correct today on the history path | **a live defect.** An emission files under ACTIVE with `—` cells and inflates the strip's count | F14, §3, step 5 |
| 6 | M3: hover "strongly suggests a loop is already running" | **wrong direction.** Hover hit-tests the last frame's index and never redraws | F16, M3, step 14 |
| 7 | §4.2: "28 × 28 px hit target"; "time gutter" | the index is a disc with 3 px slop, so it is `r: 11`; "gutter" is the right chrome here, and the mark lives in the 26 px bottom pad | F16, F17, §4.2, H6 |
| 8 | step 4: "compose the two deliveries in `main.py`" | the seam is `broadcast_payload` on a locally built `SignalGenerated`; `ws_server` is in scope from `:3026`; `main.py` has no tests, so the composition is a tested helper | steps 3, 4 |
| 9 | step 12: "follow whatever the volume markers already do" | nothing clusters pins or prints; the rule had to be written | step 12 |
| 10 | step 13: cull on the ts-to-bar sentinel | a culled bar is never drawn, so never hovered; the real cull is `levelPrice` outside `[lo, hi]` | step 13 |
| 11 | §4.3: "no existing test moves" | true, for a reason the plan did not give: the tests use `toEqual`, which ignores an `undefined` key | §4.3 |
| 12 | §5: steps labelled "Red + green" | ambiguous against the header's two-commit rule | §5 header |
| 13 | §9: "Arming ES or NQ" out of scope | stale since §11 | §9 |
| 14 | H5: path-scoping | did not carry the D462 trap, a peer's uncommitted hunk in the same file | H5 |

**What the audit did not change.** §4.1's three legs and the band decision
stand, and leg 3 gains H7 as its enforcement. §11 is untouched. The layer order
and the stop after L2 stand; the one addition is that L1 and L2 deploy together.

---

## 13. The drift audit, 2026-08-29

§12 was written at max effort against the tree at **`d2312a66`, 2026-08-28
12:58Z**. L1 and L2 then took a day, and a peer session worked the chart the
whole time. This pass asks the one question §12 could not: **has anything landed
since that base which undercuts a premise L3 or L4 stands on?** Same form as §12,
same rule that everything it finds is folded into the sections above so nothing
here needs re-deriving.

**Scope, stated so the coverage is legible rather than implied.** 113 commits in
`d2312a66..HEAD`; **47** touch `features/chart` or `features/intel`; about 13 of
those are this plan's own L1 and L2 work. The remaining ~34 were triaged by
subject into four clusters, and three were read in full: hit geometry, card
placement and lifecycle, and hover with the band index. **The heatmap cluster
(six commits) was read by subject only and dropped**, on the ground that
`ca919278` puts it on its own canvas *behind* the candles, registered after the
drawing overlays without disturbing their order, so it cannot reach the pins
band. That is the one bounded corner of this pass, and it is named here rather
than left silent.

| # | what the plan said | what the code says at `HEAD` | where it landed |
|---|---|---|---|
| 1 | §4.2 and step 11: push `{ x, y, r: 11, kind: 'bias', mark }`, since slop over 11 yields the 28 px target | **stale, and wrong in the field that does not show.** D468 (`a048cfab`, `fe60b1a0`) split `r` from `hitR`: `r` is now the DRAWN radius that `placeCard` runs the card gap off, `hitR` the circumradius the picker slops outward from. `r: 11` on a 13 px-tall capsule over-clears the gap by 4.5 px. The hit target was right **by accident**, an absent `hitR` defaulting to `r`. `MarkShape` is also a closed union of five with no `capsule`, so the step does not compile | §4.2 ⛔ block, step 11 |
| 2 | step 9: widen `MarkHit`; `markerCardContent`'s switch then refuses to build | **half stale.** `86aa44bc` added a second index for lines and boxes, so the switch is over `HoverHit = MarkHit \| BandHit`. Widening `MarkHit` is still right and still trips the exhaustiveness check; the anchor moved to `types.ts:254` | step 9 |
| 3 | §6 M3 and step 14: hover does not redraw, so step 14 adds one | **premise HOLDS, and a new edge appeared beside it.** `resolveMarkerHover` (`:761-771`) still publishes to the DOM sink and never invalidates. But `c309b621` wired the reverse: a draw now re-resolves a shown card (`:1480-1483`). Step 14 therefore closes a cycle that terminates only on its own "when the value changes" clause | §6 M3, step 14 |
| 4 | step 11: the optional `meter` on `MarkerCardContent`, no precedent named | **a precedent now exists and should be copied.** `86aa44bc` made `time` optional for the same reason, and `b7220962` pins the absent case after a mutation pass found the writer's own guard unpinned at 25 of 26 | step 11 |

**What this audit did not change.** Every §4.1 decision, the band placement and
the 18 × 13 fixed size, step 8's routing premise, step 10's draw order, step 12's
clustering rule and step 13's cull all stand. **None of the four is a design
break**, which is what kept this pass at high effort rather than triggering the
§8.1 handback: three are anchors that moved under a convention the peer
tightened, and the fourth is a free improvement.

🔑 **The methodological finding, because it is the reusable half.** The cheaper
route considered first was to read the **records** rather than the commits, on
the reasoning that anything mattering would carry a `Dnnn`. Measured, that route
misses most of it: **8 lines across all 47 commits name any `Dnnn`**. Row 1 is
inside that 8 and would have been caught, which is exactly what makes the record
route feel sufficient, since the first example anybody pulls is the recorded one.
Rows 2, 3 and 4 carry no decision number at all, because they are conventions
tightened in passing rather than decisions taken. **A `Dnnn` marks a decision
somebody chose to record; nothing obliges a convention to become one.** The
instrument that actually worked was a pathspec over the range plus the plan's own
written premises as a checklist, which cost one command and one read per cluster.
