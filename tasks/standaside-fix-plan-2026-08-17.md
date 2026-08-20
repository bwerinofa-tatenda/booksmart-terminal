# Fix plan: the stand-aside directive, the frozen-looking briefs, and the silent signal thread

```
STATUS: GATE 2 IS IN, BOTH LEGS, NEEDS-FIXES. THE BLOCKER IS CLOSED (red
  928c83c, fix 53eee1c, mutation pass three-for-three) AND SO ARE FIVE OF THE
  SIX MAJORS: A1-1, A1-3 (D260, accepted with a trigger), A1-4, A1-6 (D259),
  A2-1 and A3-1. Every minor from both legs is closed too.
  F1 IS LIVE. Item 8 is complete: the ruled prose landed in
  skills/{gc,es,nq}/trader_expert.md (b0958d3) and `.\scripts\deploy.ps1
  -Force` ran in the same operation, exit 0, every gate PASSED. Verified from
  inside the containers rather than from the script's own report: the image
  carries the reversal guard, all three read the new skill text at the same
  hashes as the host, and no product logged a prompt error.
  BOTH GATED RULINGS ARE NOW APPLIED. D262 re-seeds the ES and NQ delta
  floors to their measured p95 (ES 5m 1750 -> 684, NQ 600 -> 324, all seven
  buckets each); D263 retires the 12-50 alerts/day band for large trades with
  every threshold value unchanged. Suite green at 5805 passed / 27 skipped.
  ✅ THIS PLAN IS COMPLETE, 2026-08-17 22:40Z. Nothing in it is open. What is
  left is not this plan's and not mine: D262's acceptance test needs a session
  of tape that does not exist yet (baseline and query are below), the .env.prod
  rotation is the operator's, and C2/D-G costs a live product's feed.
  THREE THINGS CLOSED TODAY THAT THIS PLAN DID NOT SCHEDULE, recorded here
  because they were done in its session and a reader of this file is the one
  who will wonder: C1 step 4's verify was run and m4 discharged (0ef1234);
  A4 step 4 was found already met by this plan's own deploy and marked so
  (5c27b23), with the overclaim that it released step 5 corrected immediately
  after (ac4149d, A-D30 gates step 5 on C2); and the stale START HERE banner in
  docs/implementation-order-2026-08-15.md was deleted rather than re-pointed.
  [CLOSED 18:11Z, see DONE below.] ONE OPEN CONSEQUENCE, MEASURED NOT ASSUMED:
  the products WERE in a SPLIT STATE on the floors. The three containers started 17:26:39Z and the two
  templates were written 17:31:09Z and 17:31:11Z, so the running processes
  still hold the OLD floors in the module-level dicts that
  configure_reward_floors mutates at boot, while config/ being a bind mount
  means the FILE they would re-read is already new. A fresh process in the
  deployed image resolves the new floors cleanly through main.py's own path
  (GC gc-default 200/400/500/600/800/1600/1600 unchanged, ES es-draft
  684/953/1148/1589/2237/5365/5948, NQ nq-draft 324/469/583/812/1189/2203/
  2734), which is the AGENTS.md ordering check passing: a restart cannot
  crash-loop on these files. The remaining action WAS a restart of the three
  product services, and it was run at 18:11Z.
  DONE 18:11Z, OPERATOR PERMISSION GIVEN. The three products restarted at
  18:10:59 / 18:11:08 / 18:11:14, all after the 17:31 template mtimes, and
  the split is closed. Verified three ways: the production-path probe now
  resolves GC 200 (unchanged), ES 684 and NQ 324; apply_template provably ran
  at boot, since main.py:1997 is unconditional and both products logged
  "Market brief sent: source=hourly:STARTUP" at 18:11:43 and 18:11:51, far
  downstream of it; and no product logged a prompt error, an unresolved skill
  token or a FileNotFoundError.
  ⚠️ TRAP, AND IT COST A WRONG READING BEFORE IT WAS CAUGHT: the SHORT probe
  `python -c "from booksmart.ai import prompt_builder;
  print(prompt_builder.REWARD_DELTA_FLOOR)"` prints
  200/400/500/600/800/1600/1600 on ALL THREE products, which reads exactly
  like "the re-seed did not take". It is the dataclass literal at
  prompt_builder.py:225. A bare import never runs apply_template, so that
  probe reports the module's own default and NEVER the product's config, on
  any product, at any time, including GC where the number is right by
  coincidence. Only the long probe below, which calls load_profile_from_env,
  load_template and apply_template, answers the question.
  BASELINE FOR D262'S ACCEPTANCE TEST, captured 18:05Z while the old floors
  were still resident, over the preceding 8 hours of
  booksmart_data.staging_mech_directives: ES, GC and NQ each n=10, bias
  NEUTRAL 10/10, regime BALANCE 9/10, avg dimensions_aligned 0.00, and
  digest_text still rendering the operator's original
  "stand aside until VALUE_ACCEPT:ABOVE@VAH fires". Re-run the same query
  after a full session and compare; if that distribution does not move, the
  re-seed did not buy what it was granted for.
  ONE SIDE EFFECT, PRE-EXISTING AND KNOWN: all three logged
  backfill.chunk_failed for the 17:26-18:11 window with "Unable to connect to
  the remote server". That is the HISTORY_PLANT one-session limit, whose fix
  is recorded as half-built and PAUSED; the restart pays it, it is not new,
  and no backfill success line follows it in the current capture.
  THE COMMAND THAT WAS RUN, AND IT IS A PRODUCTION ACTION MID-RTH:
    docker compose -p booksmart restart booksmart booksmart-es booksmart-nq
  Restart, NOT recreate and NOT deploy: the image is already correct as of
  17:26:39Z and only the mounted template moved. Cost is the known one, 2-6
  RTH minutes of tape per product, because HISTORY_PLANT admits one session
  and the replay login evicts the live-bar login on each boot. The three
  products carry NO healthcheck (only nats, timescaledb and rithmic-bridge
  report one), so the five-minute autoheal task cannot race this and does not
  need disabling. VERIFY STRUCTURALLY, because nothing logs the floors at
  boot: no startup log line names them anywhere in src, so the check is
  (1) StartedAt is now LATER than the template mtimes 17:31:09Z / 17:31:11Z,
  (2) the fresh-process probe below still resolves the new values, and
  (3) neither product logged an error on the way up. Probe, from PowerShell
  and not Bash, which rewrites container paths:
    docker compose -p booksmart exec -T booksmart-es python -c "from
    booksmart.products import load_profile_from_env; from
    booksmart.products.profiles import resolve_path; from
    booksmart.products.templates import apply_template, load_template; from
    booksmart.ai import prompt_builder; p=load_profile_from_env();
    t=load_template(resolve_path(p.instance.template)); apply_template(t);
    print(prompt_builder.REWARD_DELTA_FLOOR)"
  Then the granted ruling's own acceptance test, which is NOT the restart:
  count cumulative-delta leg states per product over the first session after
  it, against the same count before. D262's whole claim is that the leg read
  flat because its floor was unreachable, so a BALANCED-vs-directional split
  that does not move is the ruling failing to do what it was granted for.
  ⏹ EVERYTHING FROM HERE TO "LAST UPDATED" IS THE GATE-2 NARRATIVE AS IT WAS
  WRITTEN FORWARD IN TIME, AND IT IS SUPERSEDED. Live state is the paragraphs
  ABOVE this line; the reusable measurements (the restart record, the probe
  trap, the D262 baseline) are up there too and are not history. Each paragraph
  below now carries its own [CLOSED]/[SUPERSEDED]/[DONE] tag, because every one
  of them was true when written and false within hours, and a cold reader going
  top-down met four such sentences before meeting the lines that falsify them.
  Same defect class as the persistence plan's G11-A, found in my own spec on
  2026-08-17 22:40Z. Kept rather than deleted: the reasoning is worth reading,
  the tense is what was wrong.
  Fable PASS (2b71baa, 5 minors) + Opus NEEDS-FIXES (79b81e9, 1 blocker +
  6 majors + 7 minors) = the gate fails, because a PASS is no blocker and no
  major (D252) over BOTH legs. [SUPERSEDED: the list WAS emptied and F1 IS
  deployed, 17:26Z. "F1 does not deploy until the list is empty" was the rule
  while the list had entries; it is not a live hold.]
  [CLOSED: red 928c83c, fix 53eee1c, three mutants killed.] THE BLOCKER WAS
  A1-5 AND ITS FIX WAS NOT WHERE IT LOOKED. F1 turned an R3
  WAIT into a directional REVERSAL, proven to EMIT on the live mech path with an
  EMPTY rules_fired. It gets there through r3_raw's third source
  (inputs.svi_pressure_price_divergence, a ctx input, not a leg state), and past
  that through rev_count's four sources, two of which (liquidity
  ABSORPTION_WALL, large_trades ABSORBED/CLIMAX) are not flow legs at all.
  _COUNTER_STATES IS FLOW-LEG-ONLY, SO NO ADDITION TO IT CAN CLOSE THIS; a fix
  there passes its own tests and leaves the route open. Guard belongs at
  reversal_candidate (mech_directive.py:456-458) or the reversal arms of
  _select_regime (:814-818).
  Both legs had died once on a monthly spend limit having confirmed nothing; a
  one-word probe showed the limit was TRANSIENT and both were resumed against
  base 34e409c. The hold on the five Fable minors is now RELEASED (no leg is
  reading the tree).
  [DONE at b0958d3, prose and deploy in ONE operation exactly as this required.]
  THE ONE THING A COLD READER WOULD HAVE GOT WRONG: the ruled skill prose was
  NOT yet in skills/ and had to not be put there on its own. That directory is a live bind
  mount, so the edit publishes F1's doctrine to every new process while the
  deployed image still behaves pre-F1. Prose and deploy.ps1 are ONE operation.
  What B1 was: "bias is NEUTRAL" is the WRONG
  TEST for abstention, because a cumulative_delta leg reading DIVERGENT and an svi
  leg reading ABSORBING both publish bias=NEUTRAL while the directive reads their
  STATE as evidence, so F1 treated a leg saying "no" as a leg saying nothing and
  R3 flipped from FIRING to SUSPENDED on the exact market state it exists to stand
  aside from. Fixed by a state-aware rule with two clauses and no more: a
  counter-state leg does not abstain, and does not carry a lone vote. It does NOT
  touch two agreeing legs one of which is exhausted, and n4 in the mutation pass
  is the mutant that re-widens it.
  THE 2026-08-17 EXHAUSTION RULING WAS TAKEN ON A REFUTED PREMISE and this is
  recorded rather than quietly dropped: the operator ruled "fix it in code" on a
  framing the Opus leg then killed as R1. The ruling holds anyway, because B1's
  second clause delivers the same conservatism, but the promotion error behind it
  is written up in the rulings register third batch and is the reusable half.
LAST UPDATED: 2026-08-17, both gate-2 legs landed and consolidated: NEEDS-FIXES
DONE:
  - M2 replayed, reported and committed at 0aed1ae; the flow-leg distribution it
    turned up recorded as ledger entry 2.31 at f4c0721
  - the exhaustion wording ruled and the prose draft frozen at 7c4a2b3
  - the council dispatch logged BEFORE it ran, at 34e409c
  - re-measurement of the whole surface committed at 4f765cf (recheck doc)
  - this plan, the D257 row, the operator-ruling register row, and the A2-row
    cross-reference committed at 62d5227
  - recheck doc's stale A2/A3 pending bullets struck at e619cdc
  - rulings recorded and destinations swept (register second 08-17 section, this
    block, F5 below, implementation-order D-B) at 5a3e92b
  - soak reframed off measured history + the corrupt-SQL lesson at 2488676
  - seam step 1, F1 red tests committed ALONE and shown failing, at 1b9e293
  - seam steps 2+3, F1 implementation + the six updated tests, at 694dda7
  - seam step 5, full suite 5787 passed / 27 skipped, ruff clean on src scripts
    tests, both run against 694dda7
  - seam step 4, the four-mutation pass, RE-RUN against the committed code after
    the first attempt was invalidated (see the lessons.md entry of this date: the
    revert step wiped the then-uncommitted fix, so m2 to m4 scored against pre-F1
    HEAD). Valid results, each mutant killed by a DIFFERENT and correct guard:
      m1 restore the old first-sign veto  -> 6 failed: all three F1 tests, both
         alignment tests, and test_specialist_panel.py::test_one_timeout_defers_
         and_other_six_succeed (a real downstream consumer, not a fusion test)
      m2 drop the all-agree check         -> exactly the 2 INTERNAL_DISAGREE tests
      m3 remove the degraded-present arm  -> exactly the 2 degraded-CVD tests
      m4 drop the demotion guard          -> 14 EMERGING/demotion tests
    Tree confirmed clean after the pass.
DECIDED: (D257) BALANCED-vs-DEFER closed, BALANCED stays; A2 stays closed, F1
  subsumes it. Rulings 2026-08-17: F1 SHIP LIVE; F4 YES, wording back at draft;
  AI_VALUE_REJECT_ENABLED=true on ALL THREE products (the GC extension was ruled,
  not assumed). Soak-window definition answered in-session; D-B item 3 still open.
  Council report path SPLIT into one file per leg, because two agents cannot write
  one file without racing; the two are read together as a single gate.
NEXT (in order):
  7. DONE. B1 and M1 were put to the operator WITH the R1 refutation and both were
     ruled on the recommendation; register third batch. Applied:
       a068e99  fix: the counter-state rule + M1's gate deletion
       df2bc86  test: the fusion-to-directive seam (M3)
       411f1c9  test: the M1 pin + the mutation record
     Full suite 5792 passed / 27 skipped at a068e99's parent state; ruff clean.
     Six mutants, ALL KILLED, each by a different and correct guard - n1 drop the
     guard (7 tests), n2 drop the abstain clause (6), n3 drop the lone-carrier
     clause (exactly 1), n4 re-widen to any counter-state leg (exactly the 4
     boundary tests), n5 add CHOPPY to the set (exactly the 2 controls), n6 undo
     M1 (exactly the M1 pin). Tree clean after the pass.
     ONE THING THE SEAM TESTS FOUND that nothing else pins, and it bounds F1: the
     regime selector requires the SVI STATE itself to be TRENDING_*/DRIFT_* before
     any CONTINUATION_* (mech_directive.py:822-835), whatever the flow vote says.
     So a COHERENT vote carried by the DELTA leg alone can never reach a
     directional regime; it reports BALANCE with dimensions_aligned 0 even though
     fusion counted 1.
     CORRECTED BY THE REPLAY, item 9: the mechanism above is right, the SIZE I
     attached to it was not. "Half of F1's newly-COHERENT class is inert" was read
     off POOLED data, and the carrier distribution INVERTS between the two eras -
     64 of 64 delta-carried on the LLM path, 67 of 74 svi-carried on the mech path.
     The pooled number describes no system that runs. On the live path 44 of 74
     reach the regime gate, not half.
  8. RULED, NOT APPLIED, and the gap between those two words is the whole of this
     item. MAJOR-1 from Fable. docs/standaside-f1-skill-prose-draft.md is now
     final: the exhaustion bullet was ruled 2026-08-17 (fourth batch) to ship as
     the SPLIT statement, verbatim, over a shorter instruction-first rewrite and
     over cutting it. The brackets are off and no wording question remains.
     IT IS STILL NOT IN skills/. Do not write it there to tick this off. skills/
     is a live bind mount, so the file reaches every new process the instant the
     Edit returns, and it describes F1 behaviour the DEPLOYED image does not have.
     It lands in the same operation as scripts/deploy.ps1, after the council
     verdict, never before. The three files are byte-identical at lines 53-69
     across gc/es/nq (hash-verified), so it is one edit applied three times.
  9. DONE. M2 closed, and the minors (m1-m6, MINOR-1, MINOR-3) landed with it at
     0caa79c + eaf7cb8; full suite 5799 passed / 27 skipped against eaf7cb8.
     Report: docs/standaside-f1-m2-replay-2026-08-17.md, and it is tracked (the
     !docs/ line went in with it). Replayed 1,475 stored panels through the real
     fuse_panel under three rules, joined to the 1,324 directives actually
     produced. THE SPLIT THAT DECIDES THE ANSWER: staging_specialist_findings
     POOLS TWO WORLDS on the `provider` column - 836 LLM panels to 2026-08-04 and
     639 `mech` panels from 2026-08-05. Live config is specialist_enabled=False,
     so only the mech rows describe the path F1 ships into, and the two eras give
     opposite answers.
     Mech era: COHERENT 4 -> 78. dims>=2 goes 36 (5.6%) -> 60 (9.4%), so +24
     panels at the emit threshold, and B1 costs F1 three of them. The non-WAIT
     funnel is 74 newly-COHERENT -> 46 with no WAIT-class rule -> 44 whose SVI
     state admits CONTINUATION -> 18 at dims>=2. 18 of 639 against a live
     baseline of ONE directional directive in 638 stored mech directives.
     All 18 are svi DRIFT_* + delta BALANCED, 9 each way, no counter-state among
     them: the clean case F1 was built for. By instrument GC 16, ES 2, NQ 0, and
     the NQ zero is measured rather than guessed - NQ's options finding is live on
     27.7% of panels against ES 68.4% and GC 71.4% (T20's rth_only=True showing up
     in the fusion arithmetic), so NQ is short of dimensions, not of flow votes.
     18 IS AN UPPER BOUND: a newly-COHERENT panel can newly FIRE R1/R5/R7, which
     read flow_direction with COHERENT, and those need ctx the staging tables do
     not carry.
     AND WHERE B1 BITES, which was not obvious: it is REDUNDANT at the continuation
     seam, because r3_raw already blocks it on exactly the counter-state set
     (:531-535 against :822-835). Its independent routes are dominant_side ->
     reversal_candidate, where REVERSAL_* has NO r3 guard and the counter-state is
     itself what supplies rev_count>=1, plus dimensions_aligned and R4. The
     bootstrap shape occurs 150 times in the LLM era (65 reaching a decision) and
     ZERO times in the mech era, because the mechanical SVI emitted ABSORBING on 4
     of 1,474 rows. So B1 is insurance on today's path and becomes load-bearing
     the moment AI_SPECIALIST_ENABLED returns to true. Ship it now.
  10. IN FLIGHT: the re-gate council, DISPATCHED 2026-08-17. Ruled (fourth batch)
     to run rather than to ship on the evidence in hand, because F1 touches the
     live emission path and gate 1 found a real blocker inside an arm I wrote and
     had reviewed myself. Two parallel legs, composed by this loop because
     opus-reviewer has no Agent tool and cannot dispatch its own second leg.
       REPORT PATHS  docs/standaside-f1-gate2-opus.md
                     docs/standaside-f1-gate2-fable.md
                     (separate files: two agents cannot write one without racing;
                     the two are read together as a single gate)
       BASE COMMIT   34e409c, which is what both legs were told. This line said
                     7c4a2b3 when first written, because it was written before
                     the commit that carries it; corrected on the next log pass.
                     The two differ ONLY in this plan file, so no finding's line
                     numbers move, but resolve citations with
                     `git show 34e409c:<path>` and not against the working copy.
       SCOPE         src/booksmart/ai/specialists/fusion.py (the counter-state
                     rule and M1's gate deletion), the four test files, config.py
                     349-372, repository.py's _FLOW_DOCTRINE stamp, the M2 report
                     and the ruled skill prose draft.
       DID IT LAND?  ls docs/standaside-f1-gate2-*.md
                     An empty result after a crash means the gate produced
                     nothing and must be re-dispatched, NOT that it passed.
       TICKER, appended as things happen, so the WAIT is legible and not a gap:
         - dispatched, both legs, base 34e409c
         - both legs added their own `!docs/standaside-f1-gate2-*.md` negation
           to .gitignore before writing. Committed here rather than left loose:
           two sessions share this tree and an uncommitted .gitignore is exactly
           what a `git add -A` from the other one swallows.
         - SUPERSEDED, and this is the line the ticker exists to catch: it said
           "neither report file exists yet" and both already did. Do not read a
           stale ticker line as current state; re-run the ls.
         - both legs opened with a STATUS-block scaffold of their own before
           investigating, opus 1,319 bytes and fable 1,287. Both say
           `STATUS: in progress` and `CONFIRMED: none yet`, both confirm base
           34e409c, and neither has reached a verdict. Committed here while
           partial: written is NOT tracked, and a crash loses an untracked
           report exactly the way the 2026-08-16 lesson describes.
         - fable's OUTSTANDING list names a step I did not ask for and want kept:
           it will mutation-check the load-bearing tests against a mutated COPY
           of the package rather than editing source. That is the right shape
           for a reviewer forbidden to edit, and its result is worth reading
           against my own six-mutant pass.
         - BOTH LEGS DIED. "Agent terminated early due to an API error: You've
           hit your monthly spend limit." Not a technical failure and not a
           verdict: opus got as far as "I'll start by creating the report
           skeleton", fable as far as "Gate 1 Opus leg is fully absorbed. Now
           the ruled skill prose draft and the plan". Both files on disk are
           still the scaffolds committed at 46ddf75, both saying CONFIRMED: none
           yet. THE GATE PRODUCED NOTHING.
           THIS IS THE SECOND TIME AND THAT IS THE POINT: gate 9 of the book
           persistence plan died the same way, on the same limit, and the rule
           taken from it is recorded in memory as "a partial is not a pass".
           It is not a partial this time, it is nothing, so the rule binds
           harder rather than less.
           DO NOT LET THE SCAFFOLDS READ AS A GATE. They carry a scope list, a
           base commit and a STATUS block, which is exactly the shape of a real
           report; the only thing distinguishing them is CONFIRMED: none yet.
           A later reader who greps for the report path FINDS ONE.
         - THE LIMIT WAS TRANSIENT, AND THE PROBE THAT ESTABLISHED IT IS THE
           REUSABLE PART. Rather than assume the account was dead for the month,
           I resumed one leg with a one-word instruction, "reply ALIVE and stop,
           read nothing". It returned ALIVE in 2.8 seconds. A spend-limit
           termination is therefore NOT evidence that a retry fails, and the
           cost of finding out is one token. Do this before ever writing off a
           gate or standing in for it yourself.
         - BOTH LEGS RESUMED, same scope, same base 34e409c, same report paths.
           Two instructions added because a second kill is likely:
             * WRITE INCREMENTALLY. Append each finding as it is confirmed and
               update the file's own STATUS block every time. Whatever is on
               disk when a leg dies IS the gate.
             * FRONT-LOAD the axis most likely to hold a blocker, so a partial
               run is still worth reading. Opus: enumerate the flow-leg
               (state, bias) space against fusion.py:118-164 first, because
               gate 1's blocker lived exactly there. Fable: the model-facing
               doctrine first (it raised MAJOR-1), then its mutated-COPY
               mutation check.
           If a leg dies again, resume it the same way rather than restarting;
           the transcript survives and the file is append-only.
         - FABLE LEG LANDED: PASS. No blocker, no major, five minors. Report
           committed at 2b71baa BEFORE any finding was acted on. 11 raw
           candidates, 5 verified, 6 refuted. Its evidence is measurement and
           not argument: an exhaustive 3-revision enumeration over 1,288 rows
           showing HEAD differs from F1 on exactly the two ruled clauses and
           nowhere else; a 9-mutant pass on a package COPY, 8 killed; and an
           independent M2 reproduction from a fresh dump hitting the funnel
           74/46/44/18 and dims 36/63/60 exact.
           THE FIVE MINORS, all mine, none applied yet:
             DOC-1       the prose draft's absent-or-flat symmetry sentence is
                         false when the ABSENT leg is svi, because that is
                         WARMING and vote 0, not "the same answer".
             TEST-GAP-1  MUT-J survives 56 green tests: nothing pins
                         cumulative_delta UNREWARDED staying OUT of the counter
                         set, and svi NEUTRAL + cd UNREWARDED/LONG is
                         mech-reachable. One parametrized test closes it.
             COMMENT-1   fusion.py's narrative of its own blast radius is wrong
                         in three places, incl. ":115-117 nothing downstream
                         reads those as evidence", which is FALSE for CHOPPY
                         via r6 at mech_directive.py:568. Code correct, prose not.
             COMMENT-2   mech_dimensions.py:393-396, the gate-1 B1 residue, was
                         never touched. B1 cured its substance; its fusion.py
                         citation is now stale and its phrasing still teaches
                         the repealed rule to a code reader.
             M2-DOC-1    my M2 report section 6: 65/85 is really 59/91; the
                         "4 of 1,474 mech ABSORBING" pools eras and the mech
                         truth is 1 of 639; "exactly the counter-state set"
                         overstates r3_raw, which has a third term
                         (svi_pressure_price_divergence). No conclusion flips
                         and the ABSORBING one is STRENGTHENED by its fix.
           HELD, NOT DEFERRED, and the reason is a rule not a preference: every
           one of those five files is inside the OPUS leg's scope and that leg
           is still running. Editing under a live reviewer invalidates its line
           citations and its enumeration both. Apply them the turn opus lands,
           in one commit, then re-run the suite.
           ALSO CORRECTED TO THE OPERATOR IN-MESSAGE, because I had already said
           it out loud: the "4 of 1,474" ABSORBING figure was quoted in my M2
           summary. A wrong number that reached the operator gets corrected in a
           reply, not only in a file they have no reason to re-read.
         - OPUS LEG LANDED: NEEDS-FIXES, 1 blocker + 6 majors + 7 minors, from
           22 raw candidates (14 verified, 6 refuted, 2 self-corrected inside
           their own findings). Report committed at 79b81e9, 1,080 lines,
           BEFORE any finding was acted on.
           CONSOLIDATED GATE VERDICT: NEEDS-FIXES. Fable PASS + Opus
           NEEDS-FIXES = NEEDS-FIXES, because a PASS is no blocker and no major
           (D252) measured over BOTH legs. F1 DOES NOT DEPLOY.
           THE BLOCKER, A1-5, and the shape of its fix is the finding rather
           than the bug: F1 still converts an R3 WAIT into a directional
           REVERSAL, proven to EMIT end to end on the live mech path (net 3.25,
           EMIT=True, rules_fired EMPTY so the audit trail says nothing). It
           reaches it through the THIRD source of r3_raw,
           inputs.svi_pressure_price_divergence, which is a ctx input and not a
           leg state. STRENGTHENED past that: rev_count has FOUR sources
           (mech_directive.py:437-444) and two of them, liquidity
           ABSORPTION_WALL and large_trades ABSORBED/CLIMAX, are not flow legs
           at all. _COUNTER_STATES is a flow-leg-only mechanism, so NO ADDITION
           TO THE FROZENSET CAN CLOSE THIS. A fix there passes its own tests and
           leaves the door open. The guard belongs at reversal_candidate
           (:456-458) or on _select_regime's reversal arms (:814-818).
           The six majors: A1-1 the stated _COUNTER_STATES membership criterion
           is false with three contradicting downstream readers; A1-3 emission
           reads panel_aligned from FUSION never the directive
           (orchestrator.py:2281-2282), flipping EMIT in 170 combinations;
           A1-4 the seam test cannot fail if its stated guard is deleted;
           A1-6 cumulative_delta UNREWARDED now carries a lone vote; A2-1 the
           M2 funnel measures the CONTINUATION route only while section 5
           states the exclusion as a general truth; A3-1 the SVI-state guard on
           both continuation arms survives the whole 5,799-test suite while
           three claims rest on it.
           WHY GATE 1 MISSED IT, recorded because it is mine: my M2 section 6
           says r3_raw is true "on exactly the counter-state set", which is
           false at the very lines it cites, and section 4 of the same document
           hedges correctly. The document contradicts itself and B1's
           sufficiency argument rests on the wrong half.
         - THE HOLD ON THE FIVE FABLE MINORS IS RELEASED. Both legs are in, so
           nothing is reading the tree any more.
         - BLOCKER A1-5 CLOSED. Reproduced with my own instrument first (the
           seam file's _directive helper, not the agent's script), then fixed:
             928c83c  test: the two red tests, committed ALONE and shown
                      failing for the stated reason - R3 SUSPENDED where it
                      must be FIRED, REVERSAL_BOTTOM where it must be BALANCE
             53eee1c  fix: the guard at reversal_candidate
           THE GUARD, and its shape is the finding: a reversal candidacy is
           refused when the dominant side exists ONLY because F1 admitted one
           flow leg's vote. Two halves, both load-bearing and both with a test
           that fails if the guard widens - a vote two legs AGREE on was
           COHERENT before F1, and a lone-leg vote whose side SURVIVES without
           it was dominant before F1. Neither is touched.
           Probe after the fix: A1-5 and A1-6 both go to BALANCE/WAIT with R3
           firing; the corroborated control still reaches REVERSAL_BOTTOM with
           R3 suspended; F1's own ruled win (lone trending svi + quiet delta,
           trend agreeing) still reaches CONTINUATION_UP.
           TWO PRE-EXISTING DEFECTS THE RED TESTS TURNED UP, both fixed in
           928c83c because my own tests needed them: _r3_state's SUSPENDED
           branch was UNREACHABLE (it matched the tag R3, and the suspension
           line is tagged R3/R8), and the CHOPPY seam test credited a
           _select_regime gate that R6 short-circuits before it is reached
           (A1-4). A3-1's gate is now pinned by a test that routes around R6.
         - A3-2 IS NOT A TEST GAP, IT IS DEAD CODE, and this is mine to record
           because an M2 claim rested on it. The `not r3_raw` guard on both
           continuation arms can never be evaluated as False: reaching
           _select_regime with r3_raw true requires wait_class false, which
           requires reversal_candidate true, and a true reversal_candidate
           always returns from the reversal block above (its own preconditions
           are exactly one of the two arms' conditions). So no test can kill
           it. Left in place per the do-not-delete-what-is-not-yours rule; the
           M2 sentence that leaned on it is corrected instead.
         - NOTHING IN THEIR SCOPE MAY BE EDITED while they run, which is
           fusion.py, the four test files, config.py, repository.py,
           mech_directive.py, mech_dimensions.py, the M2 report, the prose draft
           and this plan below the STATUS block. Log entries here are the
           exception and are append-only.
         - FULL SUITE GREEN AGAINST THE BLOCKER FIX: 5804 passed / 27 skipped
           against 53eee1c, which is the 5799 baseline plus the five new seam
           tests. Ruff clean on src scripts tests.
         - MUTATION PASS ON THE NEW GUARD, three mutants, three kills, three
           DIFFERENT tests, tree restored byte-identical afterwards (empty
           `git diff --stat` on mech_directive.py):
             p1 drop the guard entirely      -> exactly the 2 A1-5 pins, and
                both controls stayed green, so the guard is not over-wide
             p2 drop `flow_carriers < 2`     -> exactly the two-agreeing-legs
                control, which is the half that protects pre-F1 behaviour
             p3 drop `dom_dims - 1 <= opp_dims` -> exactly the other-dimensions-
                carry-the-side control (it went CONTINUATION_UP, not REVERSAL)
         - A1-1, A1-2, COMMENT-2 APPLIED. The _COUNTER_STATES comment now states
           the IMPLEMENTED criterion (raises rev_count at :437-440 AND sets
           r3_raw at :564-568, which the old text mis-cited as :531-535), names
           the two ways that criterion is a SUBSET rather than a mirror, and
           replaces "nothing downstream reads those" with R6's actual handling
           of CHOPPY. fuse_flow_vote's "exactly as it did before F1" gains the
           BOTH-PRESENT qualifier plus A1-2's two stricter cells and why they
           are unreachable. mech_dimensions.py's B1 residue no longer teaches
           the repealed present-NEUTRAL rule.
         - A1-6 / TEST-GAP-1 RULED AND PINNED, D259. UNREWARDED stays OUT of
           _COUNTER_STATES on the classifier's own semantics: a TIE resolves to
           it as the WEAKER claim with the signs MATCHING (mech_dimensions.py
           :283-285), so it is weak-but-aligned, not DIVERGENT's contradiction,
           and it fails the membership criterion on both halves.
           THE FIRST VERSION OF THAT PIN WAS TAUTOLOGICAL and this is the
           reusable half: written on two agreeing directional legs, it PASSED
           with UNREWARDED added to the set, because _counter_state_blocks only
           fires when the counter-state leg publishes bias 0 or is the ONLY
           directional leg. A pin has to sit on the shape the rule decides.
           Rewritten onto the lone-leg shape, the mutant dies.
         - A1-3 ACCEPTED WITHOUT A CODE CHANGE, D260, with a removal trigger.
           The suggested gate would move 251 of 638 stored mech directives to
           close the 57 that are newly COHERENT under F1, on the live emission
           path, and the general decoupling is out of scope by the reviewer's
           own words. Its exposure path needs the mech candidate DECLINED and
           the LLM micro to run: all three products carry
           AI_MECH_CANDIDATE_ENABLED=true, and "Mech candidate SKIPPED"
           (orchestrator.py:1652-1655) appears ZERO times across ~15.7h per
           product (GC 01:10:05Z-16:52:53Z, ES 02:13:28Z-16:53:20Z, NQ
           01:17:45Z-16:53:30Z). Freshness checked BEFORE the count, because
           docker logs returns a stale capture past the current file's length.
           TRIGGER: that log line appearing, or that flag going false anywhere.
         - A5-2 CLOSED by D261, the M1 render-only retirement's missing row.
         - GATE 2 FINDING LIST IS NOW EMPTY, both legs, and here is the map so a
           cold reader does not re-open a closed one:
             A1-5 blocker  928c83c + 53eee1c, D258
             A1-1 major    fusion.py comment rewritten (= Fable COMMENT-1)
             A1-3 major    D260, accepted with a removal trigger
             A1-4 major    928c83c, the CHOPPY seam test now asserts R6 fired
             A1-6 major    D259 (= Fable TEST-GAP-1)
             A2-1 major    5bdb184, the M2 funnel's scope stated + bound measured
             A3-1 major    928c83c, the SVI-state guard pinned around R6
             A1-2 minor    fusion.py:336 qualifier
             A2-2/3/4      5bdb184 (= Fable M2-DOC-1)
             A3-2 minor    recorded as DEAD CODE, not a test gap; M2 corrected
             A5-1 minor    3d598e2, the ruled bullet moved into the collapse
                           section where the model actually reads it
             A5-2 minor    D261
             DOC-1         3d598e2, the absent-svi asymmetry
             COMMENT-2     mech_dimensions.py docstring
         - ITEM 8 HALF DONE, AND THE HALF THAT IS DONE IS THE DANGEROUS ONE.
           The ruled prose is spliced into skills/{gc,es,nq}/trader_expert.md
           and committed at b0958d3. Region hash identical across the three
           before and after; no `{{token}}` introduced, so the DEPLOYED image
           tolerates it (that was the 2026-08-14 incident's failure mode).
           The golden SIGNAL_SYS hash is re-pinned to
           c736e5b4eaa26624... with its provenance note; BRIEF_SYS and both
           USR hashes did NOT move, which is the check that the edit stayed on
           the surface it was meant for.
         - DEPLOY DISPATCHED: `.\scripts\deploy.ps1 -Force`, from the repo
           root, against b0958d3. -Force is CORRECT here and not a shortcut:
           deploy-notes BEFORE:77 says so explicitly, because two sessions
           share this tree and the gate will always see it dirty.
           WHAT WOULD SHIP, read before building per BEFORE:92 rather than
           assumed: services/rithmic-bridge CLEAN, src/booksmart CLEAN,
           skills and config CLEAN. The only dirty paths in a build context
           are three frontend TEST files belonging to the other session
           (optionsHistory.test.tsx, lastSession.test.ts, src/test/must.ts).
           If the deploy fails, it will fail at the frontend build, loudly,
           and that is the safe failure.
           IF THIS LINE IS THE LAST ONE HERE, the deploy's outcome was never
           recorded. Check it with:
             docker inspect booksmart-booksmart-1 --format '{{.Created}}'
             docker compose -p booksmart ps
           A .Created older than this entry means the deploy did not land and
           the split state above is still open.
         - FIRST ATTEMPT FAILED AT A DOCUMENTED GATE, safely: "error while
           interpolating services.caddy.environment.CADDY_DOMAIN: required
           variable ... is missing a value", then "ERROR: build failed -
           running containers untouched, rollback tags intact". This is
           deploy-notes BEFORE:137 firing exactly as written; CADDY_DOMAIN is
           deliberately NOT in .env.prod and must be in the SHELL env.
           The value was READ from the running container rather than guessed
           (`docker inspect booksmart-caddy-1` filtered to that one name):
           CADDY_DOMAIN=localhost. The SPA build had already passed before the
           gate, so the other session's three dirty frontend test files did
           not break the build.
         - SECOND ATTEMPT RUNNING IN BACKGROUND, `$env:CADDY_DOMAIN='localhost';
           .\scripts\deploy.ps1 -Force`, task b7vwr9q3e, output at
           %TEMP%\claude\...\5c093163-...\tasks\b7vwr9q3e.output. It passed the
           600s foreground timeout, which is expected: the script builds five
           images, migrates from the freshly built image and recreates. DO NOT
           start a second deploy while this is open. Read that file first.
         - DEPLOY LANDED, exit 0, every gate PASSED: AI route preflight, SPA
           build, infrastructure, migration (DB AT HEAD, revision 0034, so
           nothing new was applied and 0035 remains the operator's), health
           gate on all five containers for ~85s, caddy edge check. The dirty
           -Force warning fired as deploy-notes says it always does here.
           THE SPLIT STATE IS CLOSED, and it is closed on a measurement rather
           than on the deploy's own say-so:
             * the DEPLOYED image carries the guard - `lone_leg_carries_
               dominant` present in /app's mech_directive.py, and
               _COUNTER_STATES reads {svi: ABSORBING, cumulative_delta:
               DIVERGENT} with UNREWARDED absent, read out of the running
               interpreter in booksmart-booksmart-1
             * all three containers read the NEW skill text, hashes taken
               inside each container and matching the host byte for byte:
               gc c736e5b4eaa26624, es 86043fe314218120, nq 401a0d86348d6211
             * zero prompt or startup errors across the last 300 log lines on
               each product (no unresolved skill token, no FileNotFoundError,
               no traceback), logs fresh at 17:29Z
         - AFTER-CHECK RUN, the one deploy-notes says to do first: every
           directional signal carries a stop. Two rows in seven days, both GC
           SHORT, both with a non-NULL stop_loss (4380.2 and 4376.2). That
           doubles as a re-measurement of the emission baseline this whole
           sprint is about: two directional signals in a week.
     AFTER the verdict, in this order and not another: fix whatever it raises,
     then land the ruled prose into skills/{gc,es,nq}/trader_expert.md AND run
     scripts/deploy.ps1 as one operation (bind mount, item 8), then apply the two
     granted rulings that were gated on the deploy - delta floors to a measured
     p95, and the threshold_contracts band re-ruled with values unchanged.
     A PASS is no blocker and no major (D252).
  6. COMPLETE. Both legs in and committed. CONSOLIDATED VERDICT: NEEDS-FIXES,
     1 blocker, 4 majors, 9 minors. A PASS is no blocker and no major (D252), so
     F1 DOES NOT DEPLOY until B1 is closed.
     OPUS LEG: NEEDS-FIXES, 1 blocker (B1), 3 majors (M1-M3), 6 minors (m1-m6),
     and SIX REFUTED (R1-R6) out of 16 raw candidates. Evidence: a 192-combination
     old-vs-new matrix, an EMERGING reachability probe over all 35 two-leg shapes,
     and end-to-end runs through the real fuse_panel / synthesize_directive /
     decide_emission rather than through reasoning.
       B1, BLOCKER, and it is NOT in the arm I wrote. "bias == NEUTRAL" is the
         wrong test for abstention. classify_cumulative_delta publishes
         state="DIVERGENT" WITH bias="NEUTRAL" (mech_dimensions.py:419-420) and
         _bias_sign reads only bias (fusion.py:88-96), so F1 now treats DIVERGENT
         as an abstention. It is not one: DIVERGENT raises rev_count
         (mech_directive.py:439-440) and sets r3_raw (:531-535), and a directional
         dominant_side satisfies reversal_candidate (:456-458), which SUSPENDS R3,
         a WAIT-class safety rule (:616-618), and opens the REVERSAL doors
         (:814-818). Measured product: svi TRENDING_LONG + delta DIVERGENT with
         the 1h TRENDING_DOWN goes from BALANCE/WAIT to
         REVERSAL_BOTTOM/LONG/WEAK/LOW. Same defect through svi ABSORBING -> bias
         NEUTRAL. mech_dimensions.py:393-396 documents that it CHOSE NEUTRAL bias
         BECAUSE fusion would collapse the vote and calls that the honest outcome,
         so that comment is now a false statement either way.
       M1 the render-only configuration (emerging_enabled on, counts_lone_leg off)
         is retired in fact but not in record, which closes Decision 8's A/B
         evidence path. M2 the +1 to dimensions_aligned is worth 1.75 net emission
         points, not 1.0 (E1 +1.00, E3 +0.50, E4 +0.25), so the arithmetic in the
         plan understates the blast radius; a bare two-leg panel still nets 2.25
         against a 2.5 floor and declines SCORE_BELOW_FLOOR, and the emit threshold
         for the whole new class is dimensions_aligned >= 2. M3 there is no
         directive-level test composed from a real fuse_panel, which is exactly the
         seam B1 slipped through.
       R1 REFUTES MY OWN PROMOTED CANDIDATE (c), the exhaustion finding, and this
         is the correction that matters most. I promoted it to both legs as the
         strongest item on the board and the operator ruled on it. The control I
         never ran: read the sibling-ABSENT rows. Under the OLD code at the LIVE
         flag setting an exhausted lone lean was ALREADY a counted COHERENT +1,
         because the EXHAUSTION guard at fusion.py:288 sits inside
         `if emerging_enabled:` at :287 and that flag is False in all three
         containers, so the guard HAS NEVER EXECUTED ON THE LIVE PATH. Exhaustion
         has never blocked a counted vote in production. F1 did not change
         exhaustion doctrine; it changed the present-and-flat sibling case only.
     FABLE LEG: NEEDS-FIXES, 0 blockers, 1 major, 3 minors. It reproduced the
     red state by execution in a scratch worktree (3 failed at 1b9e293), reproduced
     the full suite (5787 passed / 27 skipped, matching), ran a FIFTH mutant I had
     not (half-revert lead = present_signs[0] while keeping the non_zero electorate:
     survives the entire file except test_abstention_holds_when_the_flat_leg_is_svi_
     and_delta_carries_direction, so that mirror-order red test is the strongest pin
     in the set), and independently measured the live ledger (COHERENT 5/237 GCZ6,
     6/449 ESU6, 4/450 NQU6). It found the CODE correct against the ruled doctrine
     and the test set strictly stronger than what it replaced.
     WHAT FAILS THE GATE is composition, not code:
       MAJOR-1, OPERATOR'S CALL (model-facing doctrine prose): all three
         skills/{gc,es,nq}/trader_expert.md still teach the REPEALED doctrine at
         :62/:65/:66 ("neither disagreement nor coherence", "Do not promote it to a
         confirmed Flow vote", "Alone it is a WAIT") against the exact panels F1
         flips to COHERENT +1, while the same prompt calls the panel "the SOLE
         votable ledger". Dormant on the mech candidate path, LIVE on the standing
         LLM fallback (orchestrator.py:1650-1685, which :3028-3030 makes the
         designed behaviour of every failed mech build). Prose-only, no {{token}},
         so it is safe against the running image, but skills/ is a live bind mount
         and it must land WITH the deploy, not after it.
       MINOR-1, MINE: fusion.py:104-110, the FlowVote CLASS docstring still states
         the pre-F1 contract and now contradicts the function docstring 80 lines
         below it. I rewrote the function docstring and missed the class one.
       MINOR-2, SPLIT: an EXHAUSTED lone lean (svi ABSORBING + healthy flat cvd)
         now counts flags-off and is pinned by no test in either direction. This is
         the SAME shape the Opus leg flagged as its candidate MAJOR, found
         independently by both legs, which is the strongest signal on the board.
         Fable rates it minor because R3 (mech_directive.py:533) makes such a panel
         wait-class on the mech path; the exposure is the LLM fallback. The TEST is
         mine; whether the shape SHOULD count is doctrine and is the operator's.
       MINOR-3, MINE: config.py:349-358's comment still describes the render flag
         working alone, which F1 made inert (a lone leg is COHERENT before the
         EMERGING branch sees it).
     REFUTED by Fable, so do not re-raise: A/B reconstruction corruption, and any
     frontend leg-count assumption. Both were on my own worry list.
     MINOR-2 IS SUPERSEDED BY OPUS R1. Both legs found the exhaustion shape and
     both were reasoning from my framing; Opus then ran the control and refuted it.
     The shape is real, it is just not a REGRESSION, so it is a doctrine question
     and not a gate item. Do not carry it as a defect.
     The src/ hold is LIFTED: both legs have returned.
  6-partial-history. Both legs were killed once by the monthly spend limit before
     writing findings, then resumed. What each left behind at that point:
       leg 1 (Opus)  docs/standaside-f1-gate-opus.md   47 lines, REAL EVIDENCE
       leg 2 (Fable) docs/standaside-f1-gate-fable.md  18 lines, skeleton only
     The Opus leg's captured evidence is worth resuming FROM rather than repeating.
     It had already run a 192-combination old-vs-new matrix and read the live flags
     from inside the containers. Three of its lines change what the resume must do:
       (a) at the LIVE flag setting 12 of 48 two-leg shapes change, ALL of them
           INCONCLUSIVE/0 -> COHERENT/+-1, with WARMING, INTERNAL_DISAGREE,
           degraded-CVD and all-flat byte-identical. That is F1 doing exactly and
           only what it was ruled to do, independently derived.
       (b) with BOTH flags ON the change is a complete NO-OP.
       (c) REFUTED 2026-08-17 by the Opus leg's own R1, having been promoted by me
           to both legs as the strongest item on the board. Left standing as
           written so the error is legible: it reasons from a guard that never
           runs. CANDIDATE MAJOR, unwritten when it died: an EXHAUSTED lean (svi
           ABSORBING) beside a flat healthy sibling is now COHERENT/+-1 where it
           was INCONCLUSIVE at EVERY flag setting before. The EXHAUSTION guard was
           listed as untouched, but it sits INSIDE the EMERGING branch, so with the
           flags off it never runs, and F1 reaches that shape ahead of it. Chase
           this first on resume; it is the only shape so far that looks like a
           doctrine change nobody ruled.
       (d) RESOLVED 2026-08-17 by my own measurement, and the answer is the
           OPPOSITE of the worry. The agent's specialist_enabled=False is correct,
           confirmed twice from inside booksmart-booksmart-1: the process env holds
           AI_SPECIALIST_ENABLED='false', and load_ai_config() resolves
             specialist_enabled=False   mech_dimensions_enabled=True
             flow_emerging_enabled=False  flow_emerging_counts_lone_leg=False
             brief_mode=mech
           F1 IS LIVE-REACHABLE at that setting, and specialists being off is what
           makes it so rather than what blocks it. orchestrator.py:2913 returns None
           only when specialists AND mech dimensions are both off; with mech on the
           cycle proceeds, :2939-2941 takes the else branch and builds the panel
           MECHANICALLY via _build_mech_panel (provider "mech", model
           "mech-dimensions-v1"), and :2975 calls fuse_panel on it. So the legs
           feeding fuse_flow_vote are mechanical classifier output, not LLM output,
           which strengthens F1's premise: a mechanical classifier returns NEUTRAL
           on a flat read reliably, and NEUTRAL from a healthy leg is precisely the
           stand-aside shape F1 was ruled to fix.
           Both flow flags being OFF is also the setting where the Opus leg measured
           F1 at maximum effect (12 of 48 shapes change); with both ON it is a no-op.
           Dead in production, worth knowing for the review: the SECOND fuse_panel
           call site, orchestrator.py:3340, sits behind :3275
           `if not load_ai_config().specialist_enabled:` and cannot run live.
           Command, single line, run from PowerShell not Bash (MSYS rewrites
           container paths): docker compose --env-file .env.prod -p booksmart exec
           -T booksmart python -c "from booksmart.config import load_ai_config;
           c=load_ai_config();print(c.specialist_enabled, c.mech_dimensions_enabled)"
           Note Settings() has NO .ai attribute, and load_ai_config is imported
           locally inside the orchestrator method, so it is booksmart.config
           .load_ai_config; both wrong guesses cost a round trip here.
     UNREVIEWED, so the gate is genuinely open on: dimensions_aligned consumers,
     mech_directive R3 to R8, the repository flow_vote blob and EMERGING A/B, the
     render and frontend paths, the strength of the six updated tests, unmutated
     branches.
     RESUMED 2026-08-17, all three agents, via SendMessage on their existing ids
     rather than a fresh dispatch, so each keeps its transcript and does not repeat
     work already paid for. Ids: council Opus ac82506bedccd0162, council Fable
     a38c74860245f177c, calibration a3727129d8d44a510. Each was told to WRITE EACH
     FINDING TO ITS FILE AS IT IS CONFIRMED and to update that file's own STATUS
     block, which is the whole lesson of the first death: the Opus leg survived
     because it had written its evidence down, the calibration agent lost 27 minutes
     because it had not. The Opus leg was told to promote (c) above everything else
     and to skip (d) since I measured it. The Fable leg stays blind to the Opus file.
  6-history. The original dispatch record, kept because a resume needs the scope:
       leg 1  default Opus 5  -> docs/standaside-f1-gate-opus.md
       leg 2  model=fable     -> docs/standaside-f1-gate-fable.md
     COMMIT UNDER REVIEW: 694dda7 (implementation) and 1b9e293 (red tests). Their
     line citations are against THOSE revisions, so resolve one with
     `git show 694dda7:src/booksmart/ai/specialists/fusion.py`, not by opening the
     working copy, which will have moved.
     SCOPE GIVEN: (a) does the new condition admit a panel it should not, over the
     full {svi,cvd} x {LONG,SHORT,NEUTRAL,degraded,absent} matrix, (b) does any
     consumer assume COHERENT implies BOTH legs directional, given the +1 to
     dimensions_aligned, (c) is the added activity on a live trading path safe,
     (d) are the six updated tests weaker than what they replaced, (e) what the
     mutation set did not reach.
     DID IT LEAVE ANYTHING BEHIND: ls docs/standaside-f1-gate-*.md
     Both reports are committed (with the two !docs/ negations, docs/* is ignored)
     BEFORE anything is acted on. A PASS is no blocker and no major (D252).
  6b. DONE 2026-08-17 on the resumed run, 12 of 12 queries, committed at 3ceefa4
     with my interpretation appended above the raw output. THREE THINGS CAME BACK
     AND TWO OF THEM ARE NOT WHAT THIS PLAN EXPECTED:
       - threshold_contracts: NEEDS A RULING, and not the one F5 item 3 asked for.
         Its instruction to lock to p99.75 (ES 36, NQ 13) is SUPERSEDED BY D162,
         which chose notional parity over p99.75 deliberately and records that in
         nq-draft.yaml:44 ("NOT p99.75"). But the rates are OUT OF F5's own 12-50
         band: Q10 gives ES 88.4 and NQ 96.9 alerts/day. I first wrote this up as
         "change nothing", which was wrong, and Q13 (my own sweep, not the agent's)
         is what corrected it: a qualifying PRINT is not an ALERT, ES runs about 4.5
         prints per alert and NQ about 1.4, so no print percentile maps to an alert
         rate on either product. Three objectives, only two hold at once: notional
         parity (holds), rate parity (holds), the 12-50 band (does not). D162 spent
         the band to buy parity, on its own record, moving ES off 100 where it made
         about 19 alerts/day. RECOMMENDED: keep the values, re-rule the band, since
         parity is a recorded decision and the band is inherited and undefended.
       - returns floors: change nothing, ES ~p82 and NQ ~p84, matched.
       - delta floors: MIS-SET 2x to 4x, and this is the UPSTREAM HALF OF THE
         STAND-ASIDE. Both templates label the block "p95 rule"; ES sits above its
         own p99 in EVERY bucket. Those dicts are what the mechanical dimension
         classifier compares against (mech_dimensions.py:335), and with specialists
         off the mech panel IS the flow legs, so the cumulative-delta leg reads
         flat-but-healthy because its floor is unreachable, not because the tape is
         balanced. F1 fixes the fusion half; this is why the leg is flat at all.
         RECOMMENDED: re-seed both blocks to the measured p95. NOT APPLIED. It is a
         live bind mount, it is operator-facing, and it makes the system MORE
         active, so it needs a ruling. Hold it until the F1 council verdict lands,
         so the two effects do not arrive in one unattributable step.
  6b-history. The first attempt DIED on the spend limit leaving NOTHING on disk:
     the ES/NQ calibration measurement agent, general-purpose,
     running the Q1 to Q12 probes off stored history (the close-out that replaced
     the 10-day soak, F5 item 3). Its last words were that Q8, book stats over the
     170M-row bbo_quotes table, had been running server-side past 27 minutes. So on
     resume, run Q8 LAST or bound it, and have the agent append each answer to the
     report file as it lands rather than writing the report at the end. That single
     change is the difference between losing 27 minutes and losing everything.
     REPORT PATH: docs/es-nq-calibration-measurements-2026-08-17.md
     SCOPE: raw measured output only, NO interpretation. It touches no source and
     no config, so it cannot collide with the council or with the deploy.
     DID IT LEAVE ANYTHING BEHIND: ls docs/es-nq-calibration-measurements-*.md
     ON ARRIVAL: commit the report (+ !docs/ negation) BEFORE interpreting it, then
     read it against F5 item 3. The interpretation ends in a template ruling
     (threshold_contracts := p99.75, delta floors := p95, price_regime and returns
     floors at GC's percentile anchors), and a template edit is BOTH operator-facing
     and a live bind mount, so the numbers go back to the operator, they are not
     applied here.
     IF IT DIED: the probes are re-runnable from F5 item 3, which carries the depth
     numbers already measured (ES p99.75 = 36, NQ p99.75 = 13); nothing is lost but
     the run time.
  7. scripts/deploy.ps1 (mine to run, ruling 2026-08-16), then the live
     verification in "Verification" below. Independent of 6b: the calibration
     close-out changes no code and must not hold the F1 deploy.
  8. F2 design pass (opus-planner); F4 build follows F1.
OPEN: F2 ruling after its design pass; F4 wording sign-off at draft; F5 env
  application (operator applies, .env writes are operator-only; snippet in F5);
  D-B item 3 REFRAMED after the 2026-08-17 data measurement (see F5 item 3): the
  ask is no longer a 10-day window but authorization to run the close-out harness
  off stored history now, with only the in-band validation days left on the clock.
```

## The operator ruling this plan is built under

**"I want the changes live and reflecting everywhere where they appear, no shadow or
nulls."** Given 2026-08-17, mid-turn, while this plan was being researched. Read as:

1. Fixes land on the **live emission path** and every surface that renders them
   (briefs, signal cards, Telegram, dashboard) in the same change. No half-integration
   that leaves a surface showing a placeholder where a live value belongs.
2. **No shadow legs.** `AI_BRIEF_MODE=mech_shadow` (and `shadow`) are off the table as
   vehicles. This **withdraws D-B item 1** (the mech_shadow switch recommended for M1
   parity data) in `docs/implementation-order-2026-08-15.md` §4. Consequence, flagged
   rather than decided here: M1 (LLM-vs-mech parity reading) loses its instrument;
   if it is ever wanted it must be redesigned onto stored history (the 07-30 to 08-04
   no-LLM window is the natural control). M1 was last in the queue, so nothing moves.
3. The `brain_*` columns stay NULL in `mech` mode **by design**: only a shadow LLM
   call could fill them, and the same sentence forbids that call. "No nulls" is read
   as rule 1 (no placeholder surfaces), not as an instruction to fabricate provenance.

If reading 3 is wrong and the operator wants those columns populated some other way,
say so; nothing below depends on it.

## What is broken, in one paragraph

Both sprints are deployed and working (`tasks/brief-standaside-recheck-2026-08-17.md`).
The specialist legs are now healthy on GC and they vote NEUTRAL, so fusion reads
INCONCLUSIVE, and the directive's only directional doors need `flow_agreement ==
"COHERENT"` (`mech_directive.py:824,:831`) or a price trend OPPOSING the dominant side
(reversal, `:814-818`). A healthy-but-flat leg **vetoes** coherence
(`fusion.py:239,:201`), the delta leg is flat on 97 to 99.7% of windows by
construction (p95 reward floors), and price trend can never confirm, only oppose. So
the directive is BALANCE/WAIT on 23 of 24 cycles, the briefs render the BALANCE
template's fixed hypothesis block, and every signal attempt declines `MECH_WAIT`. On
ES (and NQ partly) there is a second, upstream cause: the svi leg itself is still
degraded `warmup`, so those panels read WARMING before any of this matters.

## What the register has already closed here (do not re-litigate)

- **A2 is CLOSED INEFFECTIVE** (D191, `docs/work-inventory.md:931`): its addressable
  population was at most 7 cycles in 1,095, and R4 catches INTERNAL_DISAGREE before
  `_select_regime` anyway. Its revisit trigger ("when the SVI degrade rate falls") has
  now fired on GC, but A2 stays closed: under F1 below, a directional svi leg makes
  the panel non-INCONCLUSIVE by construction, so admitting INCONCLUSIVE panels can
  never again be the binding relaxation. F1 subsumes A2's intent correctly.
- **A3 is KILLED** (operator ruling 2026-08-13, `docs/work-inventory.md:933`): there
  is no degraded-but-usable SVI state to pass through; `warmup` belongs to T5 and
  `stale_clock` was re-filed as T23. Nothing in this plan re-files it, and nothing
  touches `_fstate`, which is a mutation-pinned cross-dimension contract.
- **Delta floor options 1 and 2 are refuted** (`tasks/mech-input-path-diagnosis-2026-08-11.md`):
  below the floor the delta sign is noise (48 to 51% agreement with the forward move),
  so lowering or per-product-scaling the floor admits coin flips.
- **The BALANCED-vs-DEFER variant is closed by D257, BALANCED stays.** Two reasons,
  either sufficient. (a) Below the floor the sign is noise, so "balanced flow" is the
  honest assertion; DEFER would claim "could not read" about a read that succeeded.
  (b) Composition: `fuse_flow_vote` sends any present-but-degraded CVD leg to
  INCONCLUSIVE (`fusion.py:232-236`), so a DEFER'd below-floor leg would **veto the
  very panels F1 opens**; DEFER is strictly worse than BALANCED under either F1
  outcome, and identical in effect today.

## The fixes

### F1: a healthy flat leg abstains instead of vetoing (fusion doctrine change)

Option 3 of the 08-11 diagnosis, unruled until now. One sentence of doctrine: **a
healthy leg with nothing to say is treated exactly like an absent leg, everywhere in
the flow vote.** Today a single directional leg whose sibling is ABSENT already counts
COHERENT vote=±1 (`fusion.py:204`), while the same leg next to a present-but-flat
sibling reads INCONCLUSIVE; F1 removes that asymmetry. COHERENT becomes "at least one
directional present leg, and no leg opposing". Untouched: pure-flat panels stay
INCONCLUSIVE, opposing signs stay INTERNAL_DISAGREE, degraded CVD stays INCONCLUSIVE,
degraded/warming SVI stays WARMING, and the `emerging_enabled` demotion arm keeps its
meaning (both flags on still demotes the single-leg shape to the advisory EMERGING,
exactly as it does for the ABSENT-sibling case today).

- **Replay-validated** on 411 stored panels (08-05 to 08-11): COHERENT 1 (0.24%) to
  40 (9.7%); the WARMING share untouched at 56.9%. That 9.7% is a panel-stage upper
  bound, not an emission prediction: the directive still needs dominant alignment,
  `svi_state` in TRENDING/DRIFT, no R3/R6/R7, and the tier gate.
- **It binds more now than in the replay window**: the replay ran when svi was
  degraded 56.9% of panels; post-specialist-sprint GC svi is healthy on ~7 of 8
  cycles, and healthy svi reads directional roughly 20% of the time (T10's
  distribution: 31 directional of 160 non-degraded findings). Expect GC COHERENT
  well above the replay's 9.7% once live.
- **What it does not fix**: the 3am shape. At 01:00Z today svi read NEUTRAL while the
  ladder read TRENDING_UP; F1 opens the door only when svi reads directional. That
  gap is F2's.
- Build standard: red-first (failing tests committed alone), mutation pass, council
  review at max (live emission path), `scripts/deploy.ps1`, then live verification
  (below). Ships live on all three products; no soak leg, per the ruling above.

### F2: a price-led continuation door (design pass, then ruling, then build)

The direct fix for the operator's observed contradiction: two regime-watch advisories
on the long side, then a stand-aside brief. The directive **already receives** the
ladder labels the detector advises on (`inputs.trend_30m` / `trend_1h`,
`mech_directive.py:446-451`) and uses them only to oppose (the reversal arm). At
01:00Z today every internal was flat (svi NEUTRAL, delta BALANCED, dominant NEUTRAL)
while the ladder held TRENDING_UP, so **no flow-side change can open that cycle**;
only a door where the established trend supplies the direction can.

Shape to be designed (leading candidate): when the ladder holds DRIFT/TRENDING on one
side, and no internal opposes (no INTERNAL_DISAGREE, svi not opposing-side, not
r3/r7), select CONTINUATION on that side with conviction capped WEAK and invalidation
anchored to the drift structure. This is a genuine doctrine change: price evidence may
lead, internals demote from co-requirement to veto. It is the change that makes the
directive consistent with the advisory the trader already received on their phone.

Input plumbing already exists, so it is a door change in `_select_regime`, not new
wiring. Needs its own design pass (opus-planner) because the guard set, the conviction
cap, the invalidation anchor, and the interaction with the reversal arm (which reads
the same `pt`) each have real alternatives. Design pass dispatches after the F1
ruling so the design assumes the right fusion doctrine; ruling on the designed door
comes back to the operator; build to the same standard as F1.

### F3: the WARMING half on ES and NQ (already queued, no new ruling)

ES svi read 8/8 degraded `warmup` in the recheck window; that window was
weekend-heavy, so re-measure after tonight's 22:00Z reopen before treating it as the
live rate. The fix path is already the top of tier 5 in
`docs/implementation-order-2026-08-15.md`: **build T24 Layer 1** (ruled D231:
contiguity, 5-minute tolerance, structural close exclusion, front month only, fill
only missing sub-ranges; D250: distinct `source` literal, harness check first,
one-product-one-week first run), then **re-measure T5**, then rule the
`warm_up_buckets = 20` calibration. The seed race half (T22) is already in the
deployed 08-15 image (`e3700f6` wait_for_postgres and `83cf6c5` suites_failed, both
committed 08-13, image built 08-15 06:03Z). F1 without F3 leaves ES/NQ panels WARMING
whenever the seed has not filled; F3 without F1 leaves healthy panels INCONCLUSIVE.
They compose; neither substitutes.

### F4: briefs render what the system sees (kills the perceived blindness)

The BALANCE brief renders the doctrine constants (P 0.30/0.40/0.25) and a fixed
sentence, and nothing from the transition detector, which is why a brief minutes
after two advisories reads as blind. Add to the brief's evidence block the current
ladder/transition state and any advisory sent in the last hour, for example:
"Regime watch: TRENDING_UP escalation 01:09Z; directive holds BALANCE, flow internals
flat." The doctrine constants stay; the brief stops contradicting the trader's own
notification history even on cycles where standing aside is correct. The wording is
operator-facing product text, so the draft comes back for sign-off; the decision to
include it is what this plan asks. Renders on every brief surface (Telegram and
dashboard) in the same change, per the ruling above.

### F5: the surviving D-B switches (operator applies; env is operator-only)

Item 1 (mech_shadow) is withdrawn by today's ruling. **Item 2 was ruled 2026-08-17:
yes, and extended to GC**, so the flag goes on all three products, which collapses the
application to one line in the shared `.env.prod` (all three services read it):

- **Item 2, RULED**: `AI_VALUE_REJECT_ENABLED=true` on GC, ES and NQ. Unlocks
  `RECIPE_VP_EDGE`, dead code while the flag is unset (`config.py:322`,
  `value_reject_enabled`).
- **Item 3, OPEN, and REFRAMED by measurement 2026-08-17.** The operator asked
  whether stored data already suffices, and it mostly does; the 10-day window in the
  plans was written for a cold start and we are not cold. Measured against production
  (single-line psql probes; a first multi-line probe returned corrupt results, see
  `tasks/lessons.md` 2026-08-17): `minute_bars` ESU6/NQU6 continuous 02-12 to now,
  liquid from the week of 06-15 (~9 usable weeks); `trades` 07-16 to now (4.6
  weeks); `delta_metrics` 07-19 to now (3.5M/4.3M rows); `bbo_quotes` 07-19 to now;
  `options_snapshots` ES 895 / NQ 238 rows 07-20 to now spanning four Fridays. So
  measurements 1 to 4, the spread/L1 half of 5, and the options audits are
  computable TODAY from history. What is NOT in the data: (a) `mbp_snapshots` holds
  2,045 rows, all GCQ6, all from 2026-07-08, so measurement 5's resting-level trio
  (min_cluster_volume / marker_threshold / block_min_size) has no source for any
  product and none accumulating until the book-persistence row lands; (b) the
  in-band close cannot be granted retrospectively, because the last full week is
  out of band: large_trade_alerts ran 75/87/116/304/232 per day on ES and
  30/53/145/163/145 on NQ against a 12-50 band, which is the draft
  `threshold_contracts` seed sitting far below the p99.75 the print CDF will lock.
  The reframed decision: authorize the close-out harness runs off history now (the
  runs are mine), rule on the measured template values when they come back, and the
  only wall-clock left is 5 consecutive in-band days AFTER the new values land,
  plus 2-3 day re-observes per further trigger nudge. Deadline pressure is real:
  ESU6/NQU6 expire mid-September, expired contracts are deleted from the history
  plant, and one-day ESZ6/NQZ6 subscriptions already appeared on 08-12/13, so the
  pools should be measured against U6 before the roll splits them.

Application is an `.env.prod` edit plus a recreate of the three product containers,
and `.env` writes are operator-only by standing STOP condition. Snippet:

```
# .env.prod (all three product services read it; recreate them after editing)
AI_VALUE_REJECT_ENABLED=true
```
then: `docker compose --env-file .env.prod -p booksmart up -d --force-recreate booksmart booksmart-es booksmart-nq`

The `--force-recreate` is there so an env-only change cannot be silently skipped by
compose's change detection. Restart cost, known and accepted with the ruling: one
warm-up cycle per product, NQ's options dimension dark until the next RTH poll
window, and the history-plant single-session eviction on the replay login.

## Verification, stated before the build starts

- **F1 close condition**: within the first live sessions after deploy, the GC flow
  panel shows COHERENT on a non-trivial share of healthy directional-svi cycles
  (replay floor: ~10% of all panels), and at least one directive selects a
  CONTINUATION regime on a cycle where delta was below floor. Command: the recheck
  doc's panel query over `staging_fusion_panels` / `staging_mech_directives`.
- **Signal path**: `signal_attempts` shows declines other than `MECH_WAIT` falling
  below 100% ex-08-14. No promise of an emitted signal by a date; the promise is the
  gate opens whenever svi reads directional, which is market-dependent.
- **F4 close condition**: a BALANCE brief generated within an hour of a sent advisory
  names that advisory.
- Suite and lint before any commit: `PYTHONPATH=src python -m pytest tests -q`,
  `python -m ruff check src scripts tests`.

## The rest of the pending queue, reconciled

- **D-B**: item 1 withdrawn (this plan); items 2 and 3 are F5.
- **D-G** (authorize C2, costs one live product's feed 0.6 to 23.6 s): untouched,
  still open, unrelated to this surface.
- **D-E** (iVolatility credential rotation at the vendor): untouched, still open.
- **C1 step 4** (bridge image deploy authorization): untouched, still open.
- **Tier 5** (`docs/implementation-order-2026-08-15.md`): T24 build is F3's first
  step, so this plan consumes the queue head rather than jumping it. T23
  (stale_clock ruling) stays ranked below T5. M1 last, and see ruling consequence 2.
- **Persistence plan** schedule row 1: startable and displaced by this plan, on the
  assumption that the operator's two turns today express priority. Say so if wrong.
- **The other session's chart-gutter chain and its uncommitted section in
  `tasks/mech-input-path-diagnosis-2026-08-11.md`**: untouched by any edit here.
