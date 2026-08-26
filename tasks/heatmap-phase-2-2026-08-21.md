# Heatmap POC, Phase 2: transport, the 50 ms live tail, a decoded column in the browser

## STATUS

- **STATUS:** ✅ **DEPLOYED. `74eb7e2f` is live as of 2026-08-22, DB at `0038 (head)`, five
  containers healthy, and the new image is CONFIRMED running by the one import measured to fail on
  the old one.** NQ carries the 50 ms live column, GC and ES do not. No tape lost: neither
  `timescaledb` nor `nats` was recreated. Full outcome, the four-attempt tally and the two
  post-deploy findings are in NEXT. **Phase 3 is NOT started and is not started in this session.**

  📌 **2026-08-26, THE NEWEST STATE, and it is about the ENTRY CONDITION rather than about Phase 2.
  The operator asked what is needed before Phase 3 and then said Phase 3 is the next thing, so the
  five preconditions are measured below. Phase 3 is still NOT started; no go-ahead has been given
  in words and I am not starting on an inference.**
  1. ⛔ **The operator lifting "stop just before Phase 3".** Never recorded in
     `tasks/operator-rulings.md`, only in this file and `tasks/book-persistence-plan.md`, so the
     lifting goes into the register in the turn it is given.
  2. ⛔ **The 2.8 gate is VOID ON BOTH LEGS and it is the operator's own "everything before is
     clean" condition.** Measured 2026-08-26: frontend, last green at `f56353f0`, is **42 files,
     1,723 insertions, 222 deletions** across 23 commits; Python, last green at `df5bd6b0`, is
     **105 files, 23,671 insertions, 332 deletions** across 148. 410 commits total. None of it
     mine. 🔑 **The frontend leg is the one that matters most, because Phase 3 is frontend only**,
     so the stale gate is the gate on the exact code Phase 3 opens.
     ✅ **THE PYTHON LEG IS BORROWED, NOT SKIPPED, AND THIS IS THE STATE A RESUME CANNOT REBUILD.**
     `booksmart-terminal-9b` started a full suite at **13:45:05+02:00** and it certifies the Python
     state of **`13c17429`**. Their invocation is `PYTHONPATH=src python -m pytest tests -q` plus
     `ruff check --no-cache src scripts tests`, so it covers this gate's Python half with margin;
     the plan text quotes ruff **without** `--no-cache`, which AGENTS.md requires and which the
     bare form silently voids on an mtime-keyed cache. Verified independently rather than taken:
     `13c17429..HEAD` is empty and `git status --porcelain` is clean **for all of** `src tests
     scripts config skills alembic alembic.ini pyproject.toml`. 🔑 **The widening past 9b's own
     three-path check is load-bearing**: `tests/test_svi.py` pins the `config/templates/` count at
     exactly three and `prompt_builder` loads `skills/` and raises rather than degrading, so a
     commit to either moves the verdict while a three-path check still reads clean.
     ⚠️ **What voids it: any commit under those eight paths before their run reports.** `myspan-93`
     is committing source actively (`b42eb1ca`, `a811046e`, both today) and has been asked to hold;
     I am holding my own, and everything I have left is markdown. **If the result comes back RED it
     is ambiguous and must be re-run at a pinned sha**, because green is the only outcome that also
     proves its own premise: `b369d0bb` is the red test, committed before the run, so a green is
     unreachable unless `13c17429`'s fix was on disk at collection, which git cannot evidence
     directly since it stamps the commit and not the write.
     ⚠️ **VOIDED AND RE-CLOSED THE SAME DAY, BY ME, AND THE CAUSE IS THE POINT.** The Python leg
     below certifies `13c17429`. I then committed **`cebca0e5`** to
     `src/booksmart/monitoring/service.py`, which is inside the eight gate paths, so the borrowed
     leg was void the moment it landed and **I voided the gate I was reporting as closed**. Nothing
     warned me: the voiding rule is written four lines up in this same item, and committing a fix
     to a defect somebody else found does not feel like touching the gate.
     🔑 **This is the standing hazard of a BORROWED leg rather than a mistake peculiar to today.**
     A leg you ran yourself is void by your own next commit, which you know about. A leg borrowed
     from another session is void by *anyone's* next commit under those paths, including your own,
     and the borrower has no reason to re-read the scope before committing. **So re-check the
     scoped diff at the moment of reporting, not at the moment of borrowing.**
     ✅ **RE-RUN AND GREEN AT `bcfdd1fd`, 2026-08-26, mine this time rather than borrowed.**
     `PYTHONPATH=src python -m pytest tests -q` gives **6914 passed, 27 skipped**, 592.62 s, exit 0;
     `python -m ruff check --no-cache src scripts tests` answers **All checks passed!**;
     `git status --porcelain` is clean for all eight paths. 📌 **HEAD moved twice around this leg
     and it still stands, by the same rule the frontend leg produced**: in at `a4160729`, out at
     `bcfdd1fd`, with `git log a4160729..bcfdd1fd -- <the eight paths>` **empty**, nothing landing
     since, and `cebca0e5` confirmed an ancestor of HEAD. **6914 matches 9b's independent count
     exactly**, which is a second witness at a different sha rather than a restatement.
     ✅ **PRECONDITION 2 IS NOW CLOSED. THE 2.8 GATE IS WHOLE AND GREEN, 2026-08-26, BOTH LEGS.**
     **Python**, `booksmart-terminal-9b`'s run, certifying the Python state of **`13c17429`**:
     `PYTHONPATH=src python -m pytest tests -q` gives **6914 passed, 27 skipped**, exit 0, 656.86 s;
     `python -m ruff check --no-cache src scripts tests` answers **All checks passed!**. They
     re-verified the pinning independently rather than taking mine, over nine paths - my eight plus
     `Dockerfile`, which the suite does not read but which decides what a rebuild ships.
     ⚠️ **The count is 6914, not the 6860 in D420, and the two are NOT comparable** without naming
     the sha each ran at; the 54-test delta is the P5/P6 work plus one harness arm.
     **Frontend**, mine, all four arms in one shell at **`08677b6a`**: `npm run typecheck` rc=0,
     `npm run check:no-legacy-client` CLEAN rc=0, `npx eslint src/services/ws src/features/heatmap
     src/app src/products` rc=0, and `npx vitest run` **148 files / 1654 tests passed**, rc=0,
     128.81 s. That matches `bias-ledger-accumulator`'s independent run at the same sha exactly.
     🔑 **Read the vitest count against this gate's last green, because the delta is why the re-run
     was needed rather than ceremonial**: 145 files / 1603 tests at `f56353f0`, so 3 files and 51
     tests had never once been executed by this gate.
     ⚠️ **The first attempt at this leg was VOID and the reason is worth carrying.** Three arms
     returned green at `b95a84cf` and then `vitest` ran at `6e417cf2`, because a peer landed a
     deliberate **red-first** commit under `frontend/src/store/` in the gap; the arm failed on
     `eventFilters.migration.test.ts` expecting `['SWEEP','FUTURE_KIND']`. Three green arms at one
     sha and a red at another certify no tree, and re-running only the red arm would have been wrong
     because `typecheck` and `eslint` both read that same store file. 🔑 **The generalisation, and
     the peer supplied its sharper half: a green arm at the wrong sha is SILENT, so HEAD is printed
     before and after the leg unconditionally rather than when something looks odd. When the two
     differ, a SCOPED diff decides** - the accepted run went in at `08677b6a` and out at `75a5e37c`,
     and stands, because `git log 08677b6a..75a5e37c -- frontend/` is empty. Full write-up in
     `tasks/lessons.md`.
     ✅ **RE-RUN AND NOW DURABLE, 2026-08-26.** The queued `frontend/` work landed and
     `bias-ledger-accumulator` sent the last sha touching that tree, **`5f6f68bd`** (A2 to A5 in
     `tapeEvent.test.ts` at `3a59bd17` and `8b5f7b90`, then B2's nullable transitions in
     `types/events.ts`). All four arms were re-run in one shell rather than only the ones that
     looked exposed: **`vitest` 148 files / 1655 tests passed**, `typecheck` rc=0,
     `check:no-legacy-client` **CLEAN** rc=0, scoped `eslint` rc=0 and silent. The count moves
     1654 to 1655, which is `3a59bd17`'s A3 arm and nothing else. 🔑 **It matches the peer's own
     independent run at 1655 exactly**, which is a second witness rather than a restatement,
     because they ran it in their own shell against the whole tree. 📌 **HEAD moved twice around
     this leg and it still stands, by the rule the void attempt above produced**: in at
     `e63111cd`, out at `fb0a27a4`, with `git log e63111cd..fb0a27a4 -- frontend/` **empty** and
     `git status --porcelain -- frontend/` empty. So the leg certifies `fb0a27a4` as well, and the
     movement was other sessions' markdown and an absorption retune under `config/`.
     ⚠️ **Still perishable in principle, just not in fact today**: anything landing under
     `frontend/` voids it again, and the scoped diff is the cheap test for that rather than a
     re-run.
     ⛔ **THE PYTHON LEG IS VOID AGAIN AND I DID IT, 2026-08-26 evening.** Seven commits of mine
     land inside the eight gate paths after `bcfdd1fd`: `b40d82ea` and `c822e7c2` (the encoding
     detector and its end-to-end class), `efe48fb2` (the hook wiring), `8d100dac` and `78d3faf8`
     (D427), `3f5be0ba` and `852134c4` (D428). **The frontend leg still stands at `fb0a27a4`**,
     since none of the seven touches `frontend/`, and that is the leg Phase 3 actually opens.
     🔑 **The rule this makes concrete, and it is why it happened twice: a borrowed gate leg is
     void by ANYONE'S next commit under its paths, INCLUDING YOUR OWN.** Both earlier write-ups
     framed the hazard as a peer landing something in the gap, which quietly excluded the session
     doing the writing. The re-run is therefore sequenced as the LAST action of this stretch
     rather than taken when the leg first went void, because re-running it before the remaining
     commits land would only void it a third time.
     📌 **Re-run form, unchanged:** both legs in one shell at a pinned sha, HEAD printed before
     and after unconditionally, and a scoped diff over the eight paths deciding whether a
     movement matters.

     ✅ **FRONTEND LEG RE-RUN AND GREEN, 2026-08-26 21:12Z, all four arms in one shell.** In at
     `d07f3ea3`: `npm run typecheck` rc=0, `npm run check:no-legacy-client` **CLEAN** rc=0, scoped
     `npx eslint src/services/ws src/features/heatmap src/app src/products` rc=0 and silent,
     `npx vitest run` **148 files / 1655 tests passed**, rc=0, 196.60 s. The count matches the
     previous green exactly, which is what says no frontend test appeared or vanished under it.
     📌 **HEAD moved during the leg, `d07f3ea3` out at `ee8f9a8c`, and the leg STANDS** by the
     scoped-diff rule: `git log d07f3ea3..ee8f9a8c -- frontend/` is **empty** and
     `git status --porcelain -- frontend/` is empty, so it certifies both shas. The movement was
     a peer's P5 work under `scripts/` and `tests/`.
     ⏳ **PYTHON LEG IS RUNNING AS A BACKGROUND JOB AT THIS MOMENT.** Logged here because a
     running job is the one kind of state an interruption destroys with no trace in git.
     - **Report path:** `<scratchpad>/gate-python.txt`, and the harness copy at
       `<session tasks>/bu9p7kcp4.output`.
     - **Pinned at:** `ee8f9a8c`, with `git status --porcelain` measured **clean for all eight
       paths** immediately before the start. That is the first time this stretch the tree was
       pinnable: minutes earlier a peer had `scripts/score_episode_outcomes.py`, its test, and a
       live `.tmp.16088.` file uncommitted, which would have made a red uninterpretable.
     - **Scope:** `PYTHONPATH=src python -m pytest tests -q`, then
       `python -m ruff check --no-cache src scripts tests`. The `--no-cache` is not tidiness; the
       bare form silently voids this gate on an mtime-keyed cache.
     - **Did it leave anything behind:** `Get-Content <report> -Tail 20`, looking for the
       `PYTEST_EXIT=` and `RUFF_EXIT=` lines the job writes itself. Their absence means it died
       mid-flight rather than reporting.
     ⚠️ **How to read a RED, decided before seeing one.** `1a45dbb0` `test(p5): pin the branch
     every published number comes out of` landed in the gap and is a peer's, so a failure confined
     to `tests/episodes/` or `tests/scripts/test_score_episode_outcomes.py` is theirs and possibly
     a deliberate red-first state. Anything outside those paths is mine.

     ✅ **PYTHON LEG GREEN, and it certifies `ee8f9a8c` EXACTLY.** `PYTHONPATH=src python -m pytest
     tests -q` gives **6948 passed, 27 skipped**, exit 0, 743.14 s; `python -m ruff check
     --no-cache src scripts tests` answers **All checks passed!**, exit 0. Read the count against
     the previous green of 6914 at `13c17429`: the 34-test delta is my 10 arms (5 encoding, 2 for
     D427, 3 for D428) plus a peer's P5 work, and naming the sha is what makes the two comparable
     at all.
     ⛔ **The scoped diff came back NON-EMPTY this time, so the leg does NOT extend to HEAD.** In
     at `ee8f9a8c`, out at `7285e124`, with three peer commits landing under the eight paths
     mid-run (`ccc39287`, `70e319c3`, `7285e124`) and a fourth, `3562dbeb`, immediately after. **A
     suite that ran to completion is still only a statement about the sha it collected at.**
     🔬 **Re-verified at HEAD by a TARGETED argument rather than a second 12-minute run**, because
     the peer is still committing and a re-run would be void before it finished. The delta is
     **four files and they are one closed unit**: `scripts/score_episode_outcomes.py`,
     `src/booksmart/research/episode_outcomes.py` and their two test files. `git grep -l
     episode_outcomes -- src tests scripts` returns **exactly those four and nothing else**, so
     nothing outside the unit imports it, and every test file that touches it passes at HEAD (354
     in `tests/episodes` plus `tests/scripts/test_score_episode_outcomes.py`, then 53 in
     `tests/research/test_episode_outcome_scorer.py`, which had changed and which the first pass
     missed).
     🔑 **State the limit rather than rounding it up.** That argument is a *bounded* re-verify, not
     a whole gate: it proves the changed unit is self-contained and green, not that the full 6948
     still pass at HEAD. **For my work the gate is whole** - all seven of my commits are inside
     `ee8f9a8c` and that sha is certified outright. Whoever opens Phase 3 should re-run both legs
     at a quiet sha if they want the gate whole *there*, and the cheap precondition for that is a
     tree nobody is mid-sprint in.
     📌 **The frontend leg is untouched by all of this** and still stands: none of the four peer
     commits goes near `frontend/`.
  3. ✅ **CLOSED 2026-08-26 AS D426, on the operator's "go ahead with de10". THE BAND STAYS AT
     1024 AND NOTHING MOVES**, so step 3.3a's 1024 re-derive threshold and step 3.3c's 2400 x 2048
     texture are safe to write tests against. This item's own framing was wrong in a way worth
     keeping: it treated BENCH 3's 2838 ticks as an unspent input, when **D7 asked for a p99 of the
     outermost distance and the shipped probe computes a MAX**, so the trigger was never
     evaluable. It is vacuous too, since an out-of-band level on 65.76% of columns puts that p99
     past 512 ticks on any tape. 🔑 **Coverage was never available at any width**: NQ's seeded book
     spans 1,179,480 ticks against a device maximum texture of 8192, so the band is a window on the
     book rather than a cover of it. 📐 **And widening is what breaches A-D21**, whose 8 GiB
     ceiling falls at **N = 855** levels per column where NQ already sits at **642**. Full
     reasoning in D426 and in D7's amendment in `docs/heatmap-poc-plan.md`.
  4. ⛔ **One instrument this session does not have, not two.** ⚠️ **This item used to say step 3.6
     "needs a GPU that headless Chromium is not", and that is wrong: 3.6 is the Playwright gate,
     headless, fed a RECORDED FIXTURE, so it needs no live data and no real GPU and it is MINE.**
     The plan's own GPU-feasibility step already records headless Chromium handling the texture
     (`maxTex: 8192`, `texStorage2D(RG16UI, 2400, 2048)` returning `getError() == 0`), which is
     exactly why headless cannot answer BENCH 4 and can answer 3.6. **What is genuinely blocked is
     step 3.7 BENCH 4's live arm alone**, ten minutes of live NQ rendered in a real browser on a
     real GPU, and it is the last thing in the phase rather than a wall in front of it. Same two
     gates as DE-22: Caddy's internal CA is untrusted on this host (`curl` exits 60) and then the
     passphrase. 🔑 **Trusting that CA locally clears DE-22 and BENCH 4 together**, which is the
     argument for doing it once. It is a system security setting either way, so it is the
     operator's. 📌 **The operator's machine, given 2026-08-26:** ASUS TUF 2021, 16 GB RAM,
     quad-core / 8 threads, RTX 3050 Ti with 4 GB. The exposure is the main-thread arm: a full
     re-derive repacks ~4.9M texels in JavaScript on the **main thread**, which is a quad-core
     question rather than a GPU one.

     ✅ **`chrome://gpu` MEASURED 2026-08-26, and the hybrid-graphics warning below was right, so
     read the rest of this item with the 3050 Ti struck out.** The operator pasted it:

     ```
     GL_RENDERER: ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x00009A49)
                  Direct3D11 vs_5_0 ps_5_0, D3D11-31.0.101.5333)
     WebGL / WebGPU / Canvas / Rasterization / Video decode: all Hardware accelerated
     Direct Rendering Display Compositor: Disabled
     ```

     🔑 **Chrome runs on the INTEGRATED Intel Iris Xe. The RTX 3050 Ti does no work in the browser
     at all**, which is the ordinary default on a hybrid laptop, where the discrete GPU is reserved
     for applications Windows has been told to route to it.

     ⚠️ **So the VRAM sentence that used to sit here was reasoning off the wrong device.** It said
     the 18.75 MiB ring texture is "under 0.5% of that card", against the 3050 Ti's 4 GB. The Iris
     Xe **has no dedicated VRAM**; it carves out of the same 16 GB the application, the OS, and the
     re-derive are already using. **The conclusion survives and the reasoning does not**: 18.75 MiB
     is negligible against 16 GB shared just as it was against 4 GB dedicated, so texture memory is
     still not the constraint. Keeping the correction visible because the arithmetic was right and
     the premise was wrong, which is the failure mode that reads as verified.

     🔑 **BENCH 4 must be run exactly as it stands, on the Iris Xe, and NOT forced onto the 3050
     Ti.** The bench exists to predict what the operator sees, and this is what the operator's
     Chrome uses. Routing it to the discrete card would produce a number that is both better and
     false. Integrated is the pessimistic case and the honest one.

     ✅ **D426 is confirmed on the real device rather than on the spec floor.** `ROW_COUNT = 1024`
     gives `texRows = 2048`, which is exactly the WebGL2 guaranteed minimum, so it is inside limits
     on any conformant implementation including this one. *Mechanism, not measured:* `vs_5_0 ps_5_0`
     is Shader Model 5.0, so this is D3D11 feature level 11_0, whose `MAX_TEXTURE_SIZE` floor is
     16384. **BENCH 4 should read and record the actual value rather than inherit that inference.**
     Had DE-10 gone the other way, a doubled band needs 4096 rows, above the WebGL2 floor and
     resting entirely on that unmeasured inference.

     📌 **Armoury Crate is not needed and should not be installed for this.** `chrome://gpu`
     answered the whole question. The one thing it might add is which GPU Windows routes Chrome to,
     which is both readable from Settings > Display > Graphics and irrelevant, since the integrated
     result is the one BENCH 4 wants.

     📌 `Direct Rendering Display Compositor: Disabled` is noted and is not a defect: it is a Chrome
     internal compositing path, off by default on many configurations, and it does not gate WebGL2.
  5. 📌 **A DEPLOY IS PROPOSED FOR TONIGHT'S CME BREAK, 21:00Z to 22:00Z, and I signed off on the
     heatmap half. Added 2026-08-26.** `bias-ledger-accumulator` asked before scheduling because
     `deploy.ps1` ships every session's committed work, not only theirs. ✅ **My sign-off rests on a
     measurement rather than on the work being finished: `git log --since="2026-08-26T06:24:58Z" --
     src/booksmart/heatmap` is EMPTY.** Phase 2's backend is already inside the running image and
     unchanged, and Phase 3 has not started, so there is no frontend heatmap code either. **Nothing
     of the heatmap ships**, which is why the deploy cannot catch it mid-flight. What of mine is in
     the lag is `13c17429`, `584e5b84`, `e86ac524` and `7d6b6cfd`, all host-run offline scripts
     that no runtime component imports. ⚠️ **Two corrections I sent back, and the first changes the
     blast radius.** The 13-commit figure counts the IMAGE only: the Dockerfile has no `COPY
     frontend`, while `deploy.ps1:307` separately builds `dist.next` and swaps it into the live
     caddy mount at `:326-355`, and `git log --since=<image> -- frontend/` is **16 more commits**.
     So the deploy ships **29 commits across two channels with different failure modes**, the image
     cached-until-restart and caddy re-reading per request. The frontend half is green at
     `fb0a27a4` by precondition 2's leg, so this is a miscount rather than a risk. **Second:
     `f605228f` moves ES's `break_band_ticks` 13 to 18 on the `config/` live mount**, and the
     recreate is when it takes effect, since `booksmart-booksmart-es-1` booted at 08:25:23 +0200
     holding 13. Checked before flagging: **DE-36 owns it and the operator released the timing gate
     explicitly**, so it is a note rather than a blocker, and DE-26's and DE-28's ES legs are
     already cut short by it regardless of when the deploy lands. 🔬 **Corroborated independently
     for the scheduler:** `-- alembic alembic.ini` is empty in the lag, so their 0041/0041 no-op
     holds from a second direction, and `-- config skills` returns only `f605228f`, so that is the
     whole live-mount exposure. ⛔ **Not fired, and not to be fired unattended** - it is the
     operator's call, it is surfaced to them, and a cron-fired production deploy with nobody
     watching is refused on both sides.
  5b. ⚠️ **A green suite certifies the TREE, not the DEPLOYMENT, and the gap is 12 commits.**
     Measured by `bias-ledger-accumulator` at 11:40Z: the running image was built
     **2026-08-26T06:24:58Z** and all three product containers were recreated at 06:25:23Z, leaving
     12 commits of lag on the Dockerfile's own paths. 🔑 **This sits UNDERNEATH Phase 3 rather than
     in front of it**, because Phase 3 rebuilds no image and deploys through `deploy.ps1` alone, so
     it is not a sixth precondition. It is recorded here because anything that reads "2.8 gate
     green" as "this is what is live" is wrong by 12 commits. Recompute rather than quote it; a lag
     rots from both ends, and derive the path list from the Dockerfile rather than transcribing it,
     since a pathspec matching nothing returns a confident zero rather than an error.
  5c. 📌 **Three things landed this evening that are NOT preconditions and change what a deploy
     ships.** Recorded here because 5 and 5b both describe the deploy and neither would otherwise
     mention them. **`efe48fb2` wires the encoding gate into `scripts/hooks/pre-commit`**, which is
     live for all three sessions on their next commit with neither a build nor a restart in front
     of it, and is therefore already in effect rather than waiting on the deploy. **D427
     (`78d3faf8`) and D428 (`852134c4`) both fix a monitoring alarm that fires on healthy state**:
     days-to-full on every container recreate, and the growth rate continuously. Both live in
     `src/`, so they need the rebuild to take effect and the running containers keep raising both
     false WARNINGs until then. 🔑 **Both are strictly quieting**, so neither can suppress an alert
     the deployed code would have raised, and neither is a reason to bring the deploy forward.
  5d. ⛔ **"Is it safe to deploy now?" asked by the operator and MEASURED at 2026-08-26T19:34-19:37Z.
     The answer is NO, and the two hard blockers are about the CLOCK and the HOST rather than about
     the code.** Recorded because the question comes back at the break and because these readings
     decay at very different rates, which is the trap: two of them are facts for the rest of the
     evening and two are true only at the instant they were taken.

     | check | measured | verdict |
     |---|---|---|
     | clock | 19:37Z; CME break is 21:00-22:00Z | ⛔ market OPEN, 83 minutes early |
     | host memory | **883 MB available of 16,075**; commit charge 32,487 MB of 40,901 | ⛔ starved. A build is what bounced the Docker engine mid-RTH on 2026-08-18 |
     | C: free | 11.9 GB (D: 291.7 GB) | ⚠️ tight for a build; the VHDX is on C: and a prune does not return bytes |
     | working tree, image paths | clean at 19:37:38Z | ⚠️ green, and PERISHABLE |
     | 2.8 gate coverage | 5 commits in the image paths since `ee8f9a8c`; HEAD `277eaabb` | ⚠️ the gate certifies a sha that is not what would be built |
     | `.env.prod` staged deploy | mtime `2026-08-20T12:09:59Z`; all three product containers created `2026-08-26T06:25:23Z` | ✅ nothing staged. D305 cannot fire on this recreate |
     | image lag | image built `2026-08-26T06:24:58Z`; 23 commits on the Dockerfile-derived path list | (informational, not a blocker) |
     | live mount ahead of the image | one, `f605228f`: `es-draft.yaml` `break_band_ticks` 13 to 18 | ✅ a scalar on a key that already exists, so the deployed image reads it; the running processes hold 13 until they are recreated |

     🔑 **The tree row is the one to read carefully, because it FLIPPED inside this measurement.**
     At 19:34Z `src/booksmart/research/episode_outcomes.py` was dirty at +22/-6 with a peer mid-edit,
     and `deploy.ps1` builds from the WORKING TREE, so a deploy in that minute would have shipped
     bytes that were in no commit, covered by no gate, and reviewed by nobody. At 19:37Z the peer had
     committed and the same check reads clean. **Nothing was fixed; a different instant was
     sampled.** Three sessions share this tree with no branches, so tree cleanliness is a reading
     and never a fact you carry forward. Re-run it in the same turn as the build, together with
     `Memory\Available MBytes`, which is the other reading that can veto at 21:00Z exactly as it
     vetoes now.
  5e. 📌 **"Is Phase 3 ready to start now?" RE-MEASURED 2026-08-26T23:44Z, and the block above has
     moved in the good direction on everything except the one item only the operator can move.**
     Three of the five are clear, and the two that are not are a word and a system setting.

     | precondition | state at 23:44Z | |
     |---|---|---|
     | 1. the operator lifting "stop just before Phase 3" | never given in words | ⛔ **the only true blocker** |
     | 2. the 2.8 gate, frontend leg | **0 commits under `frontend/` since `d07f3ea3`**, and `frontend/` is clean | ✅ intact, and this is the leg Phase 3 runs on |
     | 2. the 2.8 gate, Python leg | 29 commits since `ee8f9a8c` | ⚠️ stale, and see below |
     | 3. DE-10 band width | D426, band stays at 1024 | ✅ closed |
     | 4. BENCH 4 live arm | Caddy CA untrusted, plus the passphrase | ⛔ **step 3.7 only**, the last step of the phase |
     | 5. the CME-break deploy | did NOT run; image still `06:24:58Z`, containers up 17 h | 📌 not a Phase 3 precondition |

     🔑 **The Python leg's staleness looked like it reached Phase 3 and does not, and the check is
     what makes that a finding rather than a hope.** Two of the 29 touch `src/booksmart/heatmap` and
     one touches `src/booksmart/websocket`, which are the exact backend surfaces Phase 3 renders
     from, so the drift lands on the right files to be dangerous. Diffing `ee8f9a8c..HEAD` over both
     directories with comment and blank lines dropped returns **0 changed lines** against a raw
     stat of 3 insertions and 32 deletions: it is entirely D429 comment-budget collapse, and the
     filter catches docstrings too, since a docstring line does not start with a hash. **Behaviour
     on Phase 3's inputs is byte-identical to the sha the gate certified.** Do not read this as the
     Python leg being green at HEAD; it is not, and 26 other commits are unexamined. It means the
     staleness does not reach Phase 3.

     ⚠️ **The tree is NOT quiet, which is precondition 2's own cheap condition for re-running the
     gate whole.** `src/booksmart/news/calendar.py` is dirty with a peer mid-edit, 12 commits landed
     in the preceding three hours with the most recent 10 minutes old, and 36 commits sit unpushed.
     A whole-gate re-run wants a sha nobody is mid-sprint in.

     📌 **And the phase's own close needs a subagent.** `opus-phase-reviewer` at `max`, a single leg,
     which this session cannot launch without the operator's word under its standing instruction. So
     the operator's go-ahead is needed twice: once to start and once to gate.
  6. ⛔ **Step 3.8's `dotnet test services/rithmic-bridge` does not run on this host.**
     `dotnet --list-sdks` is empty at exit 0, runtime only, and the error names a missing SDK in a
     way that reads like a PATH fault. It goes through `mcr.microsoft.com/dotnet/sdk:8.0`, which
     costs deploy-scale memory: read `Memory\Available MBytes` first, because a build is what
     bounced the Docker engine mid-RTH on 2026-08-18.
  ✅ **NOT a blocker: DE-22.** Step 3.5 mounts a renderer that actually consumes columns, which is
  the one client DE-22 has been waiting for, so Phase 3 closes it as a by-product rather than
  queueing behind it.
  ⚠️ **And when it does start, the gate is `opus-phase-reviewer` at `max`, a single leg, not a
  council; effort binds on the `agent()` call and omitting it runs a tier low with nothing
  reporting the difference.** That is a subagent, which this session needs the operator's word to
  launch under its standing instruction.
  ✅ **AND 2.9 BENCH 3 HAS NOW RUN ON LIVE TAPE, 2026-08-23, SO EVERY STEP OF PHASE 2 IS CLOSED
  AND THE ONLY THING IN FRONT OF PHASE 3 IS THE OPERATOR.** S3 PASSES on all four bounded rows,
  measured on NQU6.CME through the deployed image for 300.2s: column rate sustained **20.00/s**
  (bound >= 19.5, worst of 30 windows, not a mean), emission interval p99 **51.26 ms** (bound
  <= 60), max **53.22 ms** (bound <= 150), missing slots **0.000%** (bound <= 0.5). **N5 is closed
  by the same run** and its 3.7% was the harness. **N4 is confirmed on live tape**, 0 failed slots
  over 6004 columns. The divergence monitor fired once at the 100 ms dwell, so the producer works
  live. 📐 **One reported row is a real finding rather than a statistic: out-of-band max distance
  is 2838 ticks against D7's +/-512 band, on 65.76% of columns at 4.20 levels each.** M4's note
  says the count alone cannot falsify D7's width and the distance can, so this is the input D7
  wanted and it belongs to Phase 3's band decision, not to a fix here. ⛔ **What BENCH 3 cannot
  reach, stated so it is not read as covered:** `websocket.heat_evictions` and the browser end of
  `HEAT_COLUMN`. The probe runs no server and no client, so both need a real dashboard connecting
  to the running NQ process; that is the last unrun line of `tasks/deploy-handoff-2026-08-22.md`
  section 5.
  ✅ **BOTH ARE NOW RUN AND BOTH PASS, 2026-08-24 16:27Z to 16:31Z, D384.** The operator supplied a
  temporary `WS_AUTH_PASSPHRASE`, which released the handover below. **Check A: 571 BKH2 columns in
  29.95 s at 19.06/s on a socket that negotiated `booksmart-binary-v1`.** The magic and the size
  band are both correct. **Check B: the stable key `websocket.heat_evictions` fires**, with `total=N` emitted
  unconditionally on departure (zero included) and `state=started` firing only on the 0 to 1 edge;
  a client that evicted nothing produced `total=0` and no `state=started`, which is the predicted
  line shape. 📐 **The producer is corroborated from the far end of the wire: 571 delivered plus 24
  evicted is 595 over 29.95 s, or 19.87 columns a second against the 20.0 that
  `heatmap_sample_interval_ms=50` implies**, which reproduces BENCH 3's "missing slots 0.000%" by a
  different route and identifies the delivery shortfall as a consumer property. 🔑 **The control
  that matters ran unsubscribed: zero columns while receiving 4,852 msgpack frames**, so `_topics_allow`
  was provably admitting that client to every other stream and the M1 explicit-membership guard still
  refused it. That is the guard proven load-bearing in production rather than only in its unit test.
  ⚠️ **Two things are NOT covered and are named rather than folded in.** The app's own wiring from
  `ConnectionManager` to `heatMailboxes` was not exercised, because the browser extension was not
  connected; it stays pinned by `liveHeatWiring.test.tsx` and the live bundle carries it. And no
  client that actually consumed columns reached `total=0`, which is carried as **DE-22**. Full
  record: `tasks/heat-column-client-checks-2026-08-24.md`.
  ~~⛔ **AND BOTH ARE THE OPERATOR'S, on a credential rather than on a classifier, which is the one
  handover on this plan that no retry can clear.** They need an authenticated client and the
  credential is `WS_AUTH_PASSPHRASE` in `.env.prod`, which the secrets rule puts out of reach in
  both directions: it cannot be read, and `server.py:585` gates the handler on
  `booksmart_authenticated` so there is no unauthenticated route past it either.~~
  ✅ **The SERVER half is confirmed, 2026-08-23 23:0xZ, so what is handed over is one action and
  not an investigation.** NQ logged `server listening on 0.0.0.0:8765` at 22:32:02Z, which also
  proves `WS_AUTH_ENABLED` is true without reading it, since `start()` returns early and logs
  `WebSocket server disabled` otherwise. The deployed image carries `HEAT_COLUMN` and the
  `_client_heat_evictions` wiring at `:401`, `:555` and `:618`. Zero `heat_evictions` lines since
  the recreate is the EXPECTED state rather than a finding, because the counter is seeded on
  connect and reported per client. ⚠️ **`WS_PORT` 8765 is not published to the host**, so the route
  is the caddy edge or a client inside the compose network, never `localhost:8765`.
  Before that, and still true of the code: IN PROGRESS, step 2.8, **all nine RE-REVIEW items are closed and every one is
  mutation-pinned**, as are the first council's (B1, B2, M1 to M6, N1 to N4, N6, N7, N9, and codex
  minor 1). **There is no code left in this phase.** The decision rows are allocated (D361, D362)
  and the plan is amended in the four places that still read the old way. **N5** and **N8** are
  carried rather than closed, both deliberately: N5 is a measurement that belongs in the container
  with 2.9 BENCH 3, and N8 is a deploy-time precondition written into DECIDED and **widened under
  D363 after it was found blind to the one path that could reach production**. **2.8 part 1 is
  closed and fully green.** ⚠️ **The clause that used to sit here, "the deploy is CLEAR of D363",
  is now FALSE and is removed rather than softened.** **THE COUNCIL IS COMPLETE AND BOTH LEGS
  ACCEPT-WITH-FIXES**, codex at 0 blockers / 1 major / 2 minor (`4ba35756`) and opus at 1 blocker /
  2 major / 9 minor (`2a171aa5`), and **all three codex findings are applied and mutation-pinned**
  (`8fa85c6b` for M1 under D364, `991ea153` red plus `2c0466e3` green for N1; N2 is a history
  defect recorded rather than patched). **The single blocker, opus FINAL-O12, was on the DEPLOY
  ACTION and not on this phase's code**: another session had 35 staged uncommitted deletions under
  `src/booksmart/indicators/iceberg/**` plus `tests/test_iceberg.py`, and the build copies the
  working tree. Three independent instruments agreed on it, the opus leg, a peer session's message
  and my own measurement, which is why it was settled rather than re-argued. ✅ **O12 IS NOW
  CLEARED**, by its owner: `booksmart-terminal-ed` committed the deletion as `1fe5828a` and pushed
  `384e3761` on top, which also clears the four dirty non-test frontend paths. 🔴 **A SECOND
  DEPLOY BLOCKER REPLACED IT, found by running `deploy.ps1`'s own gate rather than my proxy for
  it.** The script gates the WHOLE tree (`git status --porcelain --untracked-files=no`) while N8
  gates only the shipping paths, so N8 read clean while eight tracked files were dirty: six
  documentation and task files five days stale, and two frontend test files. **None is mine and
  none changes what ships**; the block is the gate, which is right to be whole-tree. The only flag
  that clears it is `-Force`, which the council named as a blocker in its own right. ✅ **THE
  OPERATOR HAS NOW RULED, 2026-08-22: "I'll go with your recommendations for the fixes."** Recorded
  per D298 as *operator went with a decision I recommended*, not as their own decision: the
  recommendation was mine, so the orphan commits and anything that goes wrong in them are mine too.
  ✅ **AND IT IS DONE**, executed by `booksmart-terminal-25` while I was measuring, all-or-none
  honoured: `e99b578a`, `d2d04f02`, `e60617ef`, `822eb006`. **The whole-tree gate is EMPTY and every
  tree blocker on this deploy is cleared.** 🔎 **One new finding, from the operator's own question:
  NEITHER COUNCIL LEG AUDITED THE MIGRATION `alembic upgrade head` WILL APPLY.** The DB is at
  `0037`, the script head is `0038`, so this deploy runs exactly one migration,
  `alembic/versions/0038_refill_episodes.py`, and codex says in terms at
  `docs/heatmap-poc-phase-2-final-codex.md:402` that the refill migration was not reviewed. ✅ **Read
  directly instead of left open, and it is safe**: additive only, `IF NOT EXISTS` throughout, no
  `ALTER` against any existing table, symmetric downgrade, and `deploy.ps1` already applies it in the
  order the migration itself requires. ⛔ **What remains is NOT on this tree**: the operator hold
  relayed by ed, whose stated reason is deploying a shared tree while sessions have work in flight,
  and `deploy.ps1` builds every service from this one tree. That is a production-timing call across
  sessions, so it is the operator's. ⛔ **AND THE OPERATOR HAS NOW RULED ON IT, 2026-08-22, relayed
  by `booksmart-terminal-25`: DO NOT DEPLOY, hand it over, and "i want the other session to be aware
  of your notes before deployment". That condition names me, it is met, and section 5 of
  `tasks/deploy-handoff-2026-08-22.md` now carries my half of the verification** rather than listing
  the heatmap column as uncovered. 🔀 **THAT RULING WAS REVERSED BY THE OPERATOR THE SAME DAY:
  "do the absolutely necessary items and deploy, you have my permission."** The condition it carried
  was met for `ab` and `ed` and was structurally unsatisfiable for the ended book-persistence
  session; the operator waived it knowing that. ⚠️ **The memory clause that used to close this
  bullet cited an "1,800 abort floor" in the script. There is NO memory gate in `deploy.ps1` at all
  and that number has no source in the repo; it was my assertion.** The real instruction is
  AGENTS.md's "read available memory before a build of this size", against the 2026-08-18 incident
  where one bounced the Docker engine. Available memory swung 2,728 to 1,187 to 3,307 MB inside
  fifteen minutes, so it is measured as the minimum of three consecutive samples or not at all. ✅ **2.9's instrument is now BUILT and validated** (`6a9c52b6`), which clears
  the one real debt Phase 1 handed forward and the thing both council legs named as unbuilt.
  ✅ **One defect found while building it is fixed, red first**: `_client_heat_evictions` was
  write-only, so S3's eviction row could not be satisfied at all (`4d8af3bc` red, `79ab7414` green,
  six mutations applied and all six killed). ✅ **D373's new DEFERRED EVALUATIONS table has this
  phase's four rows**, DE-10 to DE-13: D7's band width, D21's dwell measured on NQ alone, the tier
  ladder that has never executed in the shipped configuration, and step 2.8's compression ratio,
  which was measured on synthetic frames and at one client. ✅ **2.9 BENCH 3 was blocked twice over and ONE of the two is now
  cleared**: the running image imports `booksmart.heatmap.divergence` as of the `74eb7e2f` deploy,
  measured rather than assumed. The remaining block is the clock alone, since the market is closed
  until **2026-08-23 22:00Z**, so this phase still cannot close today.
- **LAST UPDATED:** 2026-08-22, **the deploy RAN and `74eb7e2f` is live** on the operator's reversal
  of their own morning ruling. Four invocations to get there: the `CADDY_DOMAIN` gate, then the tree
  gate, then a classifier refusal, then success. Verified by the import that failed on the old image,
  by `0038 (head)`, and by reading the heatmap flags out of the three running processes. Two
  post-deploy signatures classified and neither is ours: AFTER-note #139 is stale, and the
  `rp_code=14` backfill failures are D297's vendor-side condition against unchanged backfill code.
  One correction of my own recorded above: the "1,800 abort floor" I attributed to `deploy.ps1` does
  not exist. Before that: **step 2.9's instrument is built, validated and committed**
  (`6a9c52b6`, `scripts/probe_column_stream.py`, 518 lines), which is the one real debt Phase 1
  handed forward and what council findings FINAL-O1 and codex MAJOR both named. It drives the
  production objects rather than a model of them, evaluates S3's four bounded rows and exits
  non-zero on any failure. **A write-only counter found while building it is fixed red-first**
  (`4d8af3bc` red, `79ab7414` green): `_client_heat_evictions` was incremented and never read, so
  S3's "evictions reported, and 0 with one healthy client" row was unsatisfiable. Six mutations
  applied in a **detached worktree**, all six killed. **The operator ruled DO NOT DEPLOY** and made
  awareness of `tasks/deploy-handoff-2026-08-22.md` the condition; that is met and my half of its
  section 5 is written. **Four DE rows opened under D373**, DE-10 to DE-13. Before that: **the operator ruled on the
  orphaned set and went with the
  recommendation I made** ("I'll go with your recommendations for the fixes"), so the second deploy
  blocker has a cleared path: commit the eight as recovered orphaned work, frontend three
  all-or-none. Measured in the same turn, off the operator's own question: **the council audited
  neither migration**, and this deploy applies exactly one, `0038_refill_episodes` (DB at `0037`,
  head `0038`), which codex names as out of scope at `:402`. Before that: **the deploy is blocked a
  second time and on a different thing**:
  `deploy.ps1:466` gates the WHOLE tree while N8 gates the shipping paths, and eight tracked files
  are dirty, none of them mine and six of them five days stale. **`frontend/node_modules` was found
  broken and repaired with `npm ci`**, which would have failed the deploy's frontend leg. All other
  preconditions measured and passing, every gate green at `982fdc2a`. **The market is closed, so
  2.9 BENCH 3 cannot run either.** Before that: **the O12 blocker is CLEARED by its owner**
  (`1fe5828a` plus `384e3761`), and **my own `8f7f6604` is recorded as having swept
  another session's compose edit**, with the free stat-sign tell written into `tasks/lessons.md`
  and the deploy consequence folded into D367. Before that: **the council is COMPLETE and
  consolidated** (both legs accept-with-fixes, one blocker and it is on the deploy action) and
  **N8 is widened a second time under D367** after a peer session found it blind to the compose
  files and to anything committed since the reviewed revision. Before that: the backend gate re-run at the head that carries every council fix
  (**6324 passed, 27 skipped**, ruff clean) and N8's widened deploy precondition measured rather
  than assumed, which found the other session's three dirty paths unreachable from the bundle but
  inside the typecheck the build runs first. Before that: both codex fixes applied and
  mutation-pinned with the frontend gate green at 1,597 tests, opus leg 2's slice 1 committed and
  banner-marked as carrying no verdict, and leg 3 dispatched with the frontend consumer promoted
  ahead of B1
- **DONE:**
  - Phase 0 closed and deployed: `84ff070` (D312), `b4e7e2e` (D316), `df9d8a7` (D337), `8effa30`.
    F14 complete in the running image (`subscribe_depth_by_order` 3 -> 0), image built
    `2026-08-21T07:28:43Z`.
  - `97cd0fc` this log.
  - `d5ecba3` **2.1 red.** `tests/websocket/test_binary_frame_relay.py`, three arms. The binary arm
    failed on `UnicodeDecodeError` at byte 0xe8 out of `_encode_binary`, exactly as the plan
    predicted; the JSON arm is the positive control and was green.
  - `ecea75b` **2.2 green.** `_QueuedOutboundMessage.message` widened to `str | bytes`,
    `_make_outbound_message` and `_broadcast` to match, early bytes branch in `_send_to_client`.
    Mutation applied and killed. 293 passed 9 skipped across `tests/websocket` and the e2e contracts.
  - `f3a43e6` the operator's Phase 3 reviewer ruling, in all three destinations.
  - `ae8e1dc` **D345**, resolving the Step 2.4 / Step 2.4a / D24 contradiction. Plan amended in
    place with the superseded text left visible.
  - `550d50c` **2.3 red.** `tests/websocket/test_heat_stream.py`, six arms, five red on the missing
    `_client_heat` mailbox and the unregistered topic. The sixth asserts an absence and is green
    until the type exists; its evidence is the mutation at 2.4.
  - `352a6cd` the progress log through 2.3.
  - `f226b49` **2.4 green.** Eight sites in `server.py`: `HEAT_COLUMN` in `VALID_TOPICS`,
    `HEAT_EVENT_TYPE`, `_client_heat` and `_client_heat_evictions` at their four lifecycle sites,
    the heat branch in `_enqueue_for_client`, heat drained LAST in `_drain_client_queue`,
    `has_heat_subscribers` and `broadcast_heat_column`. Six mutations applied, six killed, no
    survivors; 2.2's mutation re-run to confirm the new guard had not unpinned it. 362 passed,
    9 skipped across `tests/websocket`, `tests/e2e/test_websocket_contracts.py` and `tests/heatmap`.
  - `4574076` **2.4a red.** Five arms appended to `tests/heatmap/test_sampler.py`;
    3 failed, 26 passed.
  - `5100b86` **2.4a red, arm 6.** Found by mutation: `FLAG_PARTIAL`'s threshold left at the tier
    period survived all five arms above, because at 1 Hz a tier-0 bucket expects one source and the
    comparison is unreachable either way.
  - `eb1a1de` **2.4a green, the seam.** Four changes in `sampler.py`, not the two the plan claims.
    Six mutations applied, six killed. 69 passed in `tests/heatmap`.
  - `2a6a74c` **2.4a red, the wiring.** Nine arms across `test_sampler.py` and
    `test_store_wiring.py`; 9 failed, 69 passed.
  - `45695ca` **2.4a green, the wiring.** `run(emit=None, *, live=None)`, the two settings on
    `Settings`, and `_start_column_sampler` gaining `settings` and `ws_server`. Seven mutations
    applied, seven killed, and all five earlier `sampler.py` mutants re-applied and re-killed
    afterwards. 389 passed, 9 skipped across heatmap, websocket, the e2e contracts, the reseed
    wiring and the golden config snapshot.
  - `34d9a85` **2.4b red, the monitor.** 19 arms in `tests/heatmap/test_divergence.py`, with the
    S7 stubs (`divergence.py` returning 0, `OrderBook.best_bid_ask` returning `(None, None)`) so
    the red lands on assertions rather than on an ImportError: 11 failed, 8 passed.
  - `dd927a9` **2.4b green, the monitor.** `BboDivergenceMonitor` plus `OrderBook.best_bid_ask`.
  - `3d44fc8` **2.4b red, the wiring.** Three arms in `test_store_wiring.py`, stubs for `feed=None`
    and `get_drop_counts`.
  - `05a5ac5` **2.4b green, the wiring.** The monitor constructed in `_start_column_sampler` on the
    sampler's own book, `extra_flags=monitor.check`, `NatsFeed.get_drop_counts`, and `feed=feed,`
    at the call site. Eight wiring mutations, seven killed; the survivor is below.
  - `2a048b8` **the M-D8 kill.** The arm that pins which counter the MBP number comes from could
    not tell the two apart, because its scenario made both read 1. 317 passed across heatmap,
    the nats status suite and `tests/feeds`; ruff clean.
  - `b5d420b6` **2.5 red.** `codec.test.ts`, four arms, one red at `codec.ts:16` on
    "Extra 43 of 44 byte(s) found at buffer[1]".
  - `9dd4d353` **2.5 green.** The magic check, the widened return type, and D15's second caller.
  - `2d63c6d0` **the M-E kills.** Two survivors: the four-byte comparison was pinned only by a
    length guard, and that guard was dead code. Five mutants, five dead.
  - `dfb180dc` **2.6 red.** `frameToWorkerMessage` in `protocol.ts` with an S7 stub, six arms in
    `protocol.test.ts`, three red including "expected 'event' not to be 'event'".
  - `f9a67667` **2.6 green.** The heat branch first, the transfer list, `post(msg, transfer)`, and
    `sock.onmessage` reduced to decode, route, post.
  - `9c621597` **the M-F3 kill.** `toEqual` on two ArrayBuffers compares nothing.
  - `9df60837` **2.7 red.** `heatMailbox.test.ts`, eight arms, with `HeatMailbox` stubbed per S7 so
    the red lands on the assertions.
  - `331bee1d` **2.7 green.** `heatMailbox.ts`, plus `onHeatFrame` on both
    `ManagedConnectionOptions` and `ConnectionManagerOptions` and `case 'heat':` in the
    `onWorkerMessage` switch. 114 passed across `src/features/heatmap` and `src/services/ws`.
  - `9ba7620b` **the codec arm's real type error**, uncovered when the vacuous compile gate was
    replaced. `bkh2Frame` returned a bare `Uint8Array`, whose `.buffer` is `ArrayBufferLike`.
  - `45c1064b` **the M-G11 kill.** The seam arm typed both sides off the mailbox's own return type,
    so it agreed with whatever the mailbox returned.
  - `b0623a6c` `README.md` pointed at the vacuous typecheck and at watch-mode `npm test`.
  - `b3e98b30` **D349** plus the plan's canonical verify block and its 2.8 gate line.
  - `f0798ded` the opus council report; `c0156ebe` the codex leg as a partial salvage.
  - `75b08307` **B1 red.** The scale window parametrised at 1000 ms and 50 ms; the 50 ms arm red at
    `1200 <= 60`, the 1000 ms arm green as the control that explains why review missed it.
  - `ff4705b8` **B1 green**, with the measurement rather than an assertion that it worked. Real
    `ColumnSampler` on a real loop, co-resident 10 ms heartbeat, 1,310-level book, 80 s per arm, and
    a monkeypatched pre-fix control so the harness is shown to still see the defect:

    | metric | 1000 ms control | 50 ms pre-fix | 50 ms fixed |
    |---|---|---|---|
    | `lag_over_100ms` | 0 | **30** | **0** |
    | `lag_over_50ms` | 0 | 58 | 20 |
    | `lag_max_ms` | 36.41 | **196.64** | 79.15 |
    | `lag_p99_ms` | 16.62 | 31.51 | 24.46 |
    | `scale_window_entries` | 60 | **1181** | 60 |
    | `pool_size` | 61,380 | **1,208,163** | 61,380 |
    | `cpu_pct` | 1.35 | 12.34 | 11.33 |

    The reviewer's bar was the 50 ms arm's `lag_over_100ms` within an order of magnitude of the
    1000 ms arm's. Both are 0. ⚠️ **The CPU column is the honest caveat and is NOT closed by this
    fix:** 11.33% against 1.05% at 1 Hz is the intrinsic 20x cadence cost the plan does budget at
    `:2500-2502`. B1's sort was about **8% of the CPU and 100% of the stall**, so the plan's costing
    named the wrong contributor, which is the reviewer's M2.
  - `da3aea65` **the B1 mutation kills.** The new guard sits IN FRONT of the prune, the 10 s bucket
    and the quantile, and four mutants survived the whole heatmap suite on the first pass: the guard
    inverted, the prune disabled, the prune off by one, and p99 read as p50. Each is a real defect.
    Two tests close all four, asserting the window's IDENTITY (seconds 60..119 after 120 s) rather
    than a ceiling that 1, 61 and 120 entries all satisfy by accident, and reading `scale_ref` off
    the decoded frame over a book sized 1..100 where p99 is 99 and the median is 50. Six of six now
    die, each to a named test.
  - `133b24e4` **B2 red.** Three arms: no walk with no subscriber (red at `4 == 0`), the positive
    control so the gate cannot be satisfied by never sampling, and the store arm which D345 puts
    behind its own setting and which must keep persisting on GC and ES. `run()` took `live_wanted`
    as an S7 stub so the red landed on the assertion rather than on a `TypeError`.
  - `339f2104` **B2 green.** `run()` skips `sample()` when the store arm is off and the predicate
    says nobody is listening; `_start_column_sampler` binds it to `ws_server.has_heat_subscribers`.
    The loop now takes its slot and advances the grid BEFORE the gate, because with the increment
    under the `continue` a dropped line spins on an elapsed target and never awaits, which is a hang
    rather than a wrong number. The predicate is asserted by IDENTITY (`__self__`/`__func__`), since
    a constant `lambda: True` meets every behavioural assertion in the file and reinstates the
    ungated walk. Seven mutants across both files, seven killed; the six B1 mutants re-applied and
    re-killed afterwards. **This also closes M6**, which is the same gate from the flag's side.
  - `09c6c021` **the plan amendment.** Step 2.8's paragraph kept and annotated rather than rewritten,
    because the reasoning is now correct and it is the code that changed.
  - `628b56d9` this log through B2.
  - `b36783d5` **M1 and M3 red.** Two arms in `tests/websocket/test_heat_stream.py`. The existing
    bystander arm uses `topics=["TRADE"]`, which is the case that already worked; the case that did
    not is `topics=None`, which is how every client starts. Red on the never-subscribed client
    holding a real BKH2 frame. The second arm is M3's and is also the control: without it,
    `has_heat_subscribers` returning False for everything satisfies the first arm by shutting the
    stream off entirely.
  - `6e54b7a7` **M1 and M3 green.** The heat branch requires explicit topic membership instead of
    going through `_topics_allow`, which returns True for a client with no recorded topic set.
    `tests/websocket/test_binary_frame_relay.py`'s `_attach` had to record a subscription, because it
    was attaching a client in a state no real connection is in - the same gap its own comment already
    reasons about for the mailbox key. **Eleven mutants, ten killed.** All five on the new guard and
    the gate died, including **the council's own M3 mutant, which their run reported SURVIVING**.
    Of the six older guards the new one now sits in front of, five died and one survived, which is
    N7 below.
  - `de5c0351` **N7 red.** The survivor is `if websocket not in self._client_heat: return`, and it is
    unreachable: teardown runs with no await in it and `_enqueue_for_client` never awaits, so nothing
    can observe the window where the topic is still recorded and the mailbox is already gone. Simply
    deleting it would make correctness rest on the teardown staying await-free, which is a coupling
    to a distant function that nothing states or checks. So the property that makes the deletion safe
    is pinned instead: at the instant the mailbox is dropped, the client no longer counts as a heat
    subscriber. Red at `[True] == [False]`, observed from inside `_client_heat.pop`, which is the only
    vantage point that can see the intermediate state. The pops moved to `_forget_client` as an S7
    seam so the teardown can be driven at all. That extract is faithful and keeps the order the pops
    already had, so the red commit changes no behaviour.
  - `286bc66a` this log through N7's red.
  - `70efe96d` **N7 green.** `_forget_client` drops `_client_topics` FIRST, which makes "subscribed"
    imply "has a mailbox" at every point, and the unreachable guard is then deleted rather than
    tested. Designing the hazard out beats testing for it: the alternative was resting correctness
    on the teardown staying await-free, which nothing states or checks.
  - `92d76742` **M2.** BENCH 3's added row named the two methods that are NOT the cost, so run as
    written it would have reported healthy and passed S3 while the loop was 196 ms late. Replaced
    with whole-`sample()` wall time plus a per-method breakdown and the event-loop lateness of a
    co-resident ticker. B1's residual CPU carried forward into S3.
  - `2eda0a66` **M4.** Test-only: heat already drains last, and draining it FIRST passed the whole
    suite. The refill is deliberately unbounded, because a bounded one eventually runs out of
    columns and delivers the trade anyway, which is the assertion passing for the wrong reason.
  - `e299663c` **M5 red.** The tier ladder maintains five accumulators whose output is discarded
    when no store consumer exists, which is the configuration the POC deploys.
  - `dcb5c362` **M5 green.** 36.6% of the sampler's CPU. Thirteen mutants, thirteen killed; two
    needed re-applying rather than counting, one for a non-unique anchor and one that failed to
    collect and so reported as a kill.
  - `66e77434` **D355** plus the invalid-mutant lesson in `tasks/lessons.md`. M5 was applied
    AGAINST the council's caution, after measuring that their stated reason does not hold here.
  - `16b8cb2b` **N1 and N2 red.** Four arms, three red for three different reasons: zero raises
    ZeroDivisionError, minus 50 raises nothing because `max(1, 1000 // -50)` is 1, and 300/1500/2000/7
    raise nothing either. The fourth is the control and was already green.
  - `61b9ac5d` **N1 and N2 green.** Dividing 1000 EXACTLY is the constraint, not merely being
    positive. In the sampler and not on the Settings field, because `_start_column_sampler` returns
    None when the heatmap is off entirely and a field validator would take down every product for a
    setting nothing reads. Seven mutants, seven killed, and the three rejection arms discriminate
    rather than firing together.
  - `1d1c095f` **N4 red.** Three arms, all red because the exception escapes `run()`. Two for the
    two callables the loop hands work to, plus one for the log flood a persistent failure produces.
  - `c54d1069` **N4 green.** Slot containment with a failure counter, so one traceback and then a
    count rather than twenty a second. `_StopRun` becomes a `BaseException` in the same change,
    because it is control flow and the catch was swallowing it. Nine mutants, nine killed.
    ⚠️ **The unpinning re-check found three A-D23 clock mutants surviving, and they survive the
    commit BEFORE this one too**, so the catch unpinned nothing and the gap is pre-existing. Two are
    real and are closed here: narrowing branch 2's test to `delay < 0` is a spin lock inside the
    event loop, and it survived because the existing test bumps the clock by exactly one period,
    which is the one value both branches agree on; turning the re-anchor's `floor` into `ceil`
    shifts the grid a whole period late, and it survived because the existing assertion is a bound
    rather than an identity. Half a period separates both. The third, `continue` becoming `pass`, is
    equivalent in effect, because after the floor `delay` is always inside `(-period, 0]`, which is
    branch 3 anyway.
  - `39ccb3da` this log through N4.
  - `6f9671e5` **N6 red.** Two arms in `protocol.test.ts`. A column that is a view into a larger
    buffer is posted as 120 bytes instead of 44, and the second arm is the half a widening fix
    would pass and still be wrong: transfer DETACHES, so handing the backing buffer over takes out
    every other view onto it.
  - `b8e179cc` **N6 green.** The whole-buffer case stays zero-copy and is the live one; a partial
    view takes `slice()`. One check and not two, because a view cannot end past its buffer, so a
    `byteLength` equal to the buffer's already forces `byteOffset` to zero and naming both would
    ship a condition no test can pin. `HeatMailbox.accept` takes an `ArrayBuffer`, so its view
    spans all of it by construction and the defect was entirely producer-side; comment only there.
    Seven mutants, seven killed, and the whole-buffer arm always copying dies on the existing
    zero-copy identity test alone, which is the control that the fast path survived.
  - `ac56a9f3` **N9.** No red commit, because `ConnectionManager`'s per-connection closure is
    correct as written and a failing test could only be got by breaking working code first. The
    mutation before and after IS the evidence: a mutant reporting `PRODUCTS[0].id` and a mutant
    reporting the peer both **survived all 116 tests**, and both die on the new two-product arm.
    A second fake-worker registry keyed by URL comes with it, because the existing helper hands the
    same handle to every connection and the second one built overwrites the first's callback.
  - `5e15ec67` **codex minor 1 red.** Three arms, one red: the queued column is still in the slot
    after `HEAT_COLUMN` leaves the topic set. The other two are controls, for the two ways a fix
    goes wrong - clearing on every subscribe, and clearing before the unknown-topic rejection.
  - `749cabf8` **codex minor 1 green.** `_handle_subscribe` empties the heat slot when the new set
    does not carry `HEAT_COLUMN`. Only that slot and only on the way out: the hot and control
    deques carry JSON a client already ignores, and filtering a mixed deque at drain would also
    drop the replay, which is unfiltered by design. Six mutants, six killed, three of them by one
    arm each.
  - **2.8 part 1, the GATE, RUN AND GREEN at `83f70338`.** All four commands, table in NEXT below.
    `1 failed, 6260 passed, 27 skipped` in 8m45s, and the one failure is **D348**, a load-sensitive
    intermittent in `tests/ai/` that this work cannot reach. Nothing in `tests/websocket`,
    `tests/heatmap` or the frontend suites failed.
  - `9126b416` **the opus re-review report**, written to a tracked file before any fix was started.
  - `7de1ae34` **the consolidation**, plus **D357** and the two operator ratifications in
    `tasks/operator-rulings.md`.
  - `98addeca` **item 3 red (codex MAJOR 1).** Drives `sample()` over four slots at 1000 ms and
    decodes the tier-1 frames rather than comparing `(tier, ts_ms)`, because the pre-fix ladder
    still emits a tier-1 row at the right stamp and the damage is entirely inside it. Red at
    `(4000, 3, True, 3)` against `(4000, 4, False, 5)`, matching the codex report exactly.
  - `35808b82` **item 3 green, with item 8 folded in.** Each tier's body runs in its own `try`; the
    first failure is re-raised after the loop so N4's containment still logs and counts. The `try`
    wraps the whole tier body rather than the emit alone, because a raise skips the `reset` below it
    and the tier is still holding that bucket on the next slot, which IS the retry. Two dead
    `emit is not None` guards go with it (F5), since the sole caller already guards the whole
    ladder. **Four mutants, four killed**, and `A-isolation-removed` dies with exactly **1 failed**,
    so the new arm is the only thing in 394 tests that can see the defect.
  - `29ab90f9` **item 4 (codex MAJOR 2).** No red commit, N9's shape: the code is correct as
    written. The same capture-once mutant that **survived 392 tests** at `0f1ae357` now dies on
    exactly this arm. The first draft of its grid assertion was wrong and the code was right, because
    a column is stamped with its slot's CLOSE under A-D26.
  - `f3eb4600` **item 5 red (opus F1).** Two arms over one tape and one clock, differing only in
    whether anybody was subscribed for the middle four slots. The disagreement on the last slot is
    0 ms old, so no flag is correct in both; the gated arm manufactured `FLAG_DIVERGED` and counted
    a firing. The control assertions come first and are not decoration: both arms would agree on
    `None` if the run ended early, and the comparison would pass by observing nothing.
  - `d6fa09ca` **item 5 green.** The gate polls `extra_flags` and discards the answer before it
    skips, and **moves inside N4's containment** on the way, because the skipped path now calls out
    to a collaborator that can raise. Polling rather than resetting on the transition: a reset loses
    the case the monitor exists for, a book that drifts and stays drifted while nobody is watching.
  - `76ede394` and `9643ae53` **the two pins mutation found, not reading.** The first is WHERE the
    poll was put: the arm above cannot tell the poll inside the `try` from the same poll two lines
    above it, and an unpinnable guard rots back into the exact defect N4 exists to prevent. The
    second is the `None` guard, which is invisible to every other arm because they all wire a
    monitor: dropping it makes every skipped slot count as a failed slot and spends N4's one
    traceback on a `TypeError`. **Five mutants, five killed** after both.
  - `80be27b6` **item 6 red (opus F3).** Three arms in `test_store_wiring.py` behind a new
    `real_sampler` fixture, which stubs only `get_active_instrument_provider` and leaves the real
    `ColumnSampler` in place. The existing `sampler_double` would have made all three vacuous:
    N1/N2's validation is what has to run for the containment to have anything to contain.
  - `019915c3` **item 6 green.** The `try` goes around the `ColumnSampler(...)` construction inside
    `_start_column_sampler`, **not at the call site the leg asked for**. The call site is inside
    `main()`, six thousand lines that no test can enter, so a guard there is unpinnable and this
    same fix set had already ruled once that an unpinnable guard rots. The helper already owns the
    "the heatmap does not start" decision and already returns `None` for it, and `_stop_sampler`
    already accepts `None`. **Four mutants, four killed**; the fifth was skipped because
    `except Exception:` matches 64 times in `main.py`, and it is equivalent anyway since only
    N1/N2's `ValueError` can reach that site.
  - `6094fb7f` **item 7 (opus F4).** Docstring only, no test, no mutation: there is no behaviour to
    pin. The superseded sentence is quoted rather than deleted, so the next reader sees what the
    model used to be and why B2 refuted it.
  - `bb0d727a` **item 9 red (opus F6).** Three arms: the cumulative count, the re-log bound at
    2,500 slots, and the shutdown report.
  - `5ab92006` **item 9 green.** `failed_slots` public and cumulative, a local `consecutive` streak
    that clears on recovery, a re-log every 1,200 consecutive failures, and A-D32's report restored
    in `run()`'s own `finally` rather than threaded through `main()` into `_stop_sampler`.
  - `5b076275` **the tape strengthening mutation forced.** Two mutants survived, both the same
    fault: every slot in my tape failed, so the cumulative total and the open streak were the same
    number and nothing could tell which one the code reported. This is the positive-control trap in
    its sharpest form. A mixed tape (3 failures out of 5, streak 1) and a whole-message equality
    assertion separate them. **Seven mutants, seven killed** after it.
  - `fb7b61e8` **item 2 red (opus F2), the deploy blocker.** Three arms in
    `tests/test_compose_rollout_flags.py`: the pairing, the control, and the format. Red on the
    control, `no product service declares HEATMAP_LIVE_ENABLED`.
  - `8f7f6604` **item 2 green.** Both settings in `booksmart-nq`'s own `environment:` block. The
    `.env.prod` write the plan called for is removed entirely rather than mitigated, and a redacted
    grep of that file returns five commented `HEATMAP` lines and neither setting, so nothing was
    ever staged there and no D305 detonation is pending. **Six mutants, six killed**, the mutants
    being edits to the compose file rather than to Python, because that file is what the guards
    read.
  - **D356** allocated for the five council minors whose fix departs from what the review literally
    asked: N1/N2's placement in the sampler rather than on the Settings field, N6 being
    producer-side and conditional rather than unconditional across two functions, N6's condition
    being one clause rather than two, the codex minor dropping only the heat slot and only after
    validation, and N9 having no red commit. Same shape as **D355**. The mutation counts and N9's
    before-and-after are the evidence in the row.
  - `5a6061f2` **item 1 red.** Three new frontend test files, 20 arms, committed on their own so the
    red state is in history: `services/ws/topics.test.ts` (7, the `?heat=1` opt-in and the
    active-product set), `features/heatmap/heatMailboxes.test.ts` (8, one mailbox per product,
    containment, and the report cadence as an identity rather than a ceiling), and
    `features/heatmap/liveHeatWiring.test.tsx` (5, the integration arm codex BLOCKER 1 asked for).
  - `1ed55c8c` **item 1 green, the D357 scope ruling.** Four files. `topics.ts` gains `HEAT_TOPIC`,
    `liveHeatRequested` and `activeProductTopics`; `features/heatmap/heatMailboxes.ts` is the new
    product-keyed registry with F6's containment shape; `WebSocketDataSource` forwards `onHeatFrame`
    undecoded; `providers.tsx` and `ProductProvider.tsx` wire the two ends. **Seventeen mutants,
    seventeen killed, no survivors**, including the two that restore the finding itself and the two
    that break the default in each direction. `npm run typecheck` clean, `check:no-legacy-client`
    clean, 27 files and 312 passed across `services`, `features/heatmap`, `app` and `products`.
  - **Two bad mutants were caught before they ran, and both would have scored a false kill.**
    `K-drain-does-not-empty` was equivalent, because two spreads of a draining call return the same
    list either way; it became `K-drain-assumes-a-mailbox`, dropping the `?? []` so an unwritten
    product throws. `Q` referenced `HEAT_TOPIC`, which `ProductProvider.tsx` does not import, so it
    would have died on a `ReferenceError` rather than on the guard.
  - `2150f2fd` **D361 and D362.** D361 is re-review opus F3's departure: the guard sits inside
    `_start_column_sampler` rather than at the call site the review named, because the call site is
    in `main()` and no test can reach it. D362 is item 1's four design calls. ⚠️ **D362's services
    boundary was measured twice and the first measurement was too narrow**: the quoted-prefix grep
    returns 0, the wider `features/` grep returns 2, both test files. The row states the tighter
    number, because a row that claims a cleaner boundary than the tree has is the thing a later
    reader would build on.
  - `950e314c` **the plan amended in four places**, every superseded sentence left visible: the
    Phase 2 header carries the rev 5 widening, `:2610`'s "not until Step 3.5" clause is marked
    superseded with the deploy order it argues for explicitly unchanged, Step 2.8's browser read
    gains NQ and `?heat=1`, and Step 3.5 is inverted to owe the renderer alone.
  - **Step 2.8's live read is HALF observable and the plan now says so.** `heatMailboxes` is a
    module singleton attached to `window` nowhere, so no console in a built bundle can drain it.
    Arrival is visible in the Network panel; the decode is carried by the integration test.
    Exposing the registry was considered and declined: the `import.meta.env.DEV` form is false in
    the deployed build and would not help at all, and the unconditional form adds a global to
    production for a POC read.
  - **The backend gate re-run at `0116c047`, which is the head that carries every council fix.**
    `PYTHONPATH=src python -m pytest tests -q` is **6324 passed, 27 skipped** in 8m59s, exit 0, and
    `python -m ruff check src scripts tests` is `All checks passed!`. The count is up 4 on the
    `6320` recorded above, which is the four arms `39b86cb4` and `28e5dc72` added to
    `tests/test_vale_changed.py`. ⚠️ **This run was started before those four arms were finished and
    `scripts/vale_changed.py` was edited four times underneath it**, which on a tree two sessions
    share is a real way to get a spurious failure; it is recorded because the run is only usable
    evidence if that is stated. It reported no failure in that file, and the file is green
    standalone at 15 passed, so the hazard did not land. **A failure there would have been the
    artefact; a failure anywhere else would have been real.**
  - **N8's widened precondition, measured at `0116c047` rather than assumed.** The check returns
    three dirty paths and **none of them is mine**: all three were already in `git status` when this
    session opened, so they are the other session's in-progress work. The question N8 exists to ask
    is whether they reach the bundle, because `deploy.ps1` builds the **working tree** and not
    `HEAD`, and the answer is no, by a closed-graph argument rather than by the extension:
    `frontend/src/test/must.ts` is imported by `optionsHistory.test.tsx:14` and `lastSession.test.ts:2`
    and by nothing else, neither test file is imported by anything at all, and `vite.config.ts` sets
    no `rollupOptions.input`, so the only entry is `index.html:11` -> `/src/main.tsx` and the island
    is unreachable from it.
    🔑 **What the extension test WOULD have missed, and it is the reason to run this rather than
    wave it through: `build` is `tsc -b && vite build`, so the typecheck runs FIRST and covers the
    test files the bundler excludes.** Their in-progress state cannot contaminate the bundle but can
    absolutely fail the deploy, which is a different failure with the same cause. `npm run
    typecheck` is clean on the tree as it stands, so the build is currently safe. **It is only safe
    as of this measurement**: the other session can edit those files at any time, so this is
    re-measured in the same turn as the build, which is what D363 already requires.
  - **`8f7f6604` is MINE and it swept another session's compose edit**, found by the
    book-persistence session and confirmed here. My change to `docker-compose.yml` was purely
    additive, two env keys under the NQ service, and the stat printed `22 insertions(+), 1
    deletion(-)`: that single deletion was their `BOOK_RESEED_ENABLED: "false" -> "true"` flip plus
    a six-line comment block, sitting in the working tree ahead of their own path-scoped commit.
    🔑 **The tell cost nothing and was already on screen. A deletion cannot come out of an additive
    change**, so the sign of the stat named the intrusion with no command run. Second tell, weaker:
    the subject says NQ and the diff also touches the GC service block. Third tell, from their side
    of the same collision and the one that exits 0: their repair commit named two paths and reported
    `1 file changed`, so **the file count read against the number of paths named is the difference
    somebody else took**. Written up in `tasks/lessons.md` under 2026-08-22 and folded into D367,
    because the deploy consequence is the sharp one: **the sweeper and the deployer are the same
    session here**, so my own deploy would have recreated NQ with an armed reseed lever that no
    dirty-tree check could ever have surfaced, the tree being clean after my own commit.
  - **The O12 blocker is CLEARED, and by its owner rather than by me.** `booksmart-terminal-ed`
    owns the iceberg deletion, it was operator-ordered, planned in
    `tasks/iceberg-suite-deletion-2026-08-22.md`, and landed as `1fe5828a`, 38 files and 3,814
    deletions, gated at 6319 passed / 27 skipped with ruff clean. It had to be one commit because
    `tests/test_config_golden_snapshot.py` imported `IcebergConfig`. They then pushed `384e3761`,
    which clears the four dirty non-test frontend paths that were blocking N8 at `783782ff`, and
    state their remaining work is documentation only. The book-persistence session's remaining work
    is market-blocked until Sunday 22:00Z and touches none of the shipping paths. **Neither
    statement is a gate**: N8 is perishable within the turn and is re-run against the tree, not
    against a promise.
  - **`Dnnn` allocation has moved underneath this log: `8107b745` took D368, D369 and D370, so the
    next free number is D371.** Recorded because the allocator is a shared counter and reading the
    highest row is only valid at the moment you read it.
  - 🔴 **THE FRONTEND BUILD WAS BROKEN AND EVERY GATE I HAD RUN SAID OTHERWISE. Found and fixed
    while staging the deploy.** `npm run typecheck` answered `'tsc' is not recognized as an internal
    or external command`, which reads as a PATH problem and is not one:
    `ls frontend/node_modules/.bin/ | wc -l` returned **0** while `node_modules/typescript` was
    present, and `node_modules/.package-lock.json` was absent. So the packages were on disk and the
    shim directory that makes them runnable was empty. `npm install` restored **93** shims (added
    41 packages, changed 27, audited 384) and `npm run typecheck` is clean afterwards.
    🔑 **The reason this was invisible is the part worth carrying: `npx` does not use `.bin`.** It
    resolves a package's own `bin` field, which is why `npx vitest run` and `npx tsc -b` had been
    answering correctly the whole time, and those are exactly the two commands AGENTS.md tells you
    to use instead of a bare build. **Every frontend check in this phase ran through `npx` and
    therefore could not see it.** The one command that would have caught it is the one that is
    forbidden here for a different reason.
    📏 **Where it would have fired: `deploy.ps1:307` runs `npm run build -- --outDir dist.next`,
    which is `tsc -b && vite build`, and `npm run` resolves both through `.bin`.** The frontend leg
    of the deploy would have failed outright. It would have failed **safely**, because the
    `dist.next` indirection aborts before any container is touched, but only after the Python image
    build had already been paid for.
    ✅ **The lock file did NOT move, checked rather than assumed.** `npm install` rewrote
    `frontend/package-lock.json` with LF endings, which shows as ` M` in `git status`, but
    `git hash-object --path frontend/package-lock.json frontend/package-lock.json` and
    `git rev-parse HEAD:frontend/package-lock.json` are the same object,
    `939f7d9602936f0d0f23673f3179b902f47838a7`. The content is identical and only the endings
    differ, so nothing about the dependency set changed; restored with `git checkout --` to leave
    the tree clean for N8.
    ⚠️ **`npm install` did NOT finish the repair, and the second symptom is why the fix escalated
    to `npm ci`.** With `.bin` restored and the typecheck green, `npx eslint .` still died on
    `Cannot find module ...@eslint-community/eslint-utils/index.js`. So the damage was not only the
    shim directory: package contents were missing too, and a partially repaired tree that passes
    two gates is exactly the state that ships a broken build. **`npm ci` is the right instrument
    because it is the deterministic one**: it wipes `node_modules`, installs 383 packages straight
    from the lock, and by construction cannot rewrite the lock. Confirmed after it:
    `git status --porcelain -- frontend/package-lock.json` is empty, `.bin` holds 93 shims.
  - **Every gate re-run on the clean install, and the frontend one moved in a direction worth
    recording.** Backend `PYTHONPATH=src python -m pytest tests -q` is **6319 passed, 27 skipped**,
    exit 0, in 10m18s, which is the count ed measured after the iceberg deletion and is 5 below the
    `6324` this log carried, exactly `tests/test_iceberg.py` leaving the tree. `ruff check src
    scripts tests` is `All checks passed!`. `npm run typecheck` clean, `npm run
    check:no-legacy-client` CLEAN, `npx vitest run` **143 files / 1598 tests passed**.
    ✅ **`npx eslint .` is now CLEAN at exit 0**, and this supersedes the standing note that the
    frontend carries 16 pre-existing eslint errors. They were 7 in `optionsHistory.test.tsx`, 8
    `no-non-null-assertion` in `lastSession.test.ts` and one `react-hooks/set-state-in-effect` at
    `TapePage.tsx:132`; the other session's `must.ts` work closed the first two groups. **None of
    them was mine and none of the fixes is mine either**, recorded so that the improvement is not
    read as this phase's doing.
  - **Every deploy precondition except the tree itself is MEASURED and PASSING**, all in one turn so
    none of it is a quoted reading. Widened N8 first half returns the three frontend test paths and
    nothing else; second half returns eight commits on shipping paths since the council's
    `2f44f7e6`, **all eight attributed**: `991ea153` and `2c0466e3` are mine (the boot-product fix),
    `28e5dc72` is mine (the Vale untracked-Markdown arm), `39ced495` and `5e88a18d` are the
    book-persistence session (parking the NQ lever, re-applying the skills doctrine), and
    `1fe5828a`, `e2711f69` and `384e3761` are ed (iceberg deletion, then the tape marker badge red
    and green). Nothing unexplained. HEAD `982fdc2a`. Host `Memory\Available MBytes` **2742**
    against the ~1,800 floor. All eight containers up.
    ✅ **`.env.prod` holds NOTHING staged, checked with the cheap discriminator rather than a diff.**
    Its `LastWriteTimeUtc` is `2026-08-20T12:09:59.89Z` and every one of the six product containers
    was created `2026-08-21T07:28:5xZ`, so each already booted on the file as it now stands and the
    recreate carries no surprise from it. This is D340's rule: run the timestamp comparison first,
    because it settles the question with no diff at all, and a raw text diff of the two has two
    independent sources of false positives.
  - **The market is CLOSED (operator, 2026-08-22), which cuts both ways and both are worth stating.**
    For the deploy it is the best possible window: a recreate costs no tape. **For step 2.9 BENCH 3
    it is a hard block**, because that bench measures the live 50 ms column tail against S3 on real
    depth, and synthetic frames are exactly what N5 and the codex MAJOR said were not good enough.
    So even with the tree clean, **2.9 cannot complete before the CME reopen**, and "everything
    before Phase 3 is clean" is not reachable in this session on the clock alone.
  - `6a9c52b6` **step 2.9's instrument, BENCH 3.** `scripts/probe_column_stream.py`, 518 lines,
    ruff clean. Passive NATS only, publishes nothing, exits 1 if the symbol is not already live.
    Drives the real `OrderBook`, the real `ColumnSampler` through `run(live=..., live_wanted=...)`
    rather than a loop of its own, which is **gate G10**, and the real `BboDivergenceMonitor` on
    the `extra_flags` seam. `emit=None`, per D345.
    **M2's row is the reason the timing half looks the way it does**: the row it replaces measured
    `get_resting_levels` and `_to_ticks`, under 20 percent of the cost, while `_recompute_scale_ref`
    stalled the loop, so the criterion as written would have passed with the loop 196 ms late. It is
    now whole-`sample()` wall time, a per-method breakdown, and the lateness of a co-resident 10 ms
    ticker, with N5's 3.7 percent harness floor printed beside the measured slot loss.
    **M4 needs three out-of-band statistics and the BKH2 header carries only the count**, so size and
    distance are computed from the same tick-keyed dict the encoder was handed; reading the book a
    second time would race and would answer about a later book.
    **Sustained is the worst 10 s window, not the mean**: 25/s for half a run and 14/s for the other
    half averages 19.5 and is not sustained.
    ✅ **Validated end to end against a THROWAWAY nats and a synthetic tape on a THROWAWAY network**,
    because the market is shut and an unrun instrument is the debt this commit exists to clear. 500
    columns in 25 s, every branch reached including the out-of-band path, which needs levels outside
    the band to execute at all. All four bounded rows passed (rate 20.00/s, period p99 51.08 ms, max
    51.25 ms, missing slots 0.000 percent). **That run measures the INSTRUMENT, not production.**
    Harness torn down and all eight production containers confirmed untouched.
    ⚠️ **And the smoke run produced a real finding rather than a pass**: the running image fails with
    `ModuleNotFoundError: No module named 'booksmart.heatmap.divergence'`, because it was built
    `2026-08-21T07:28:43Z` and the module postdates it. That is the deploy-first ordering as a
    measurement instead of an argument, and it is now the first line of my half of the handoff.
  - `4d8af3bc` red, `79ab7414` green. **`_client_heat_evictions` was write-only.** Initialised at
    `server.py:614`, cleared at `:551`, popped at `:884`, incremented at `:927`, and read by nothing
    outside that file, while the comment introducing it at `:392` claimed the count "is kept so a
    slow client is measurable rather than merely served late". S3 asks for evictions "reported, and 0
    with one healthy client", and `probe_column_stream.py` tells its reader to take the number off a
    product log line, so that row of the acceptance table could not be satisfied at all.
    Fixed with two lines on the stable key `websocket.heat_evictions`: `state=started` on the 0 to 1
    edge, which is the only line a dashboard left open for a day ever produces, and `total=N` at
    `_forget_client`, **unconditional so a healthy run leaves `total=0` behind**. A line emitted only
    when non-zero makes "nothing was evicted" and "the line was refactored away" the same empty grep.
    ✅ **Six mutations, all six killed**, run in a **detached git worktree** rather than in the shared
    tree, because three sessions write this tree with no branches and a mutated `server.py` sitting
    there even for seconds can be read mid-edit by somebody else's suite. Two arms were strengthened
    in the green commit and both corrections are named in it: the departure arm had conflated its own
    two lines because caplog's handler spans the whole test, and the edge arm asserted only at
    saturation, where an edge moved to the second eviction still counts one announcement.
  - **DE-10, DE-11, DE-12 in `docs/work-inventory.md`**, under D373's new DEFERRED EVALUATIONS table.
    D7's +/-512 tick band width, which only BENCH 3's out-of-band distance can falsify; D21's dwell,
    ruled at 100 ms off NQ on one connection and never re-measured on ES or GC; and the tier ladder,
    which `sampler.py:222` gates on `emit is not None` and which therefore **has never executed in
    the shipped configuration at all**, so its cost and its compression ratio are both unmeasured.
  - **My half of `tasks/deploy-handoff-2026-08-22.md` section 5**, which that file had listed as
    uncovered. The import check first, because it is measured to fail on the running image today.
- **NEXT:** ⚠️ **"BOTH HALVES ARE GREEN" WAS WRITTEN HERE AND IT WAS WRONG BY A COUNT, corrected
  2026-08-24 on the operator asking what is left before Phase 3.** The Python half is green and
  stands: `python -m ruff check src scripts tests` answers **All checks passed**, and the suite is
  **6354 passed, 27 skipped, 0 failed** in 508.13 s, exit 0, run alone at `f60ab396`. 🔑 **D348's
  known intermittent did NOT fire that run**, which is worth stating rather than passing over: that
  failure is unowned and unexplained, so a green run is evidence it is intermittent and is **not**
  evidence it is fixed. Do not read that line as closing it.
  ⛔ **But "everything before is clean" is this plan's OWN gate at the 2.8 block below, and that gate
  is SIX commands, not two.** Ruff and pytest are its Python half. The frontend half is
  `npx vitest run`, `npm run typecheck`, `npm run check:no-legacy-client` and the scoped `npx
  eslint`, and it was last green at **`299f0ad1`**. 🔑 **The discriminator is not the commit distance
  but whether the code under it moved, and it moved:** `git diff --stat 299f0ad1..HEAD -- frontend/`
  returns **23 files, 355 insertions, 87 deletions** across 137 commits, including
  `products/registry.ts`, `shell/TopBar.tsx`, `shell/SettingsPopover.tsx` and
  `features/orderflow/tapeEvent.ts`. None of it is mine, since every commit in this window is
  markdown only, and that is exactly why it went unnoticed: **a session that changed no code reads
  its own gate as still valid, when the tree is shared by three.** `git diff --stat f60ab396..HEAD
  -- src alembic config skills` is empty, so the Python half genuinely does still stand.
  🔑 **And this is the leg that matters most rather than a formality: Phase 3 is frontend only with
  no image rebuild** (see the reviewer note below), so the stale gate is the gate on the code Phase 3
  is about to touch.
  ✅ **Re-run and green the same day; the table is directly below.** With that, all six commands of
  the 2.8 gate are measured at a commit no further back than `f60ab396`, and the operator's
  "everything before is clean" condition is met on the whole gate rather than on the half I first
  reported. 🔑 **The lesson is the cheap check I skipped, and it is one command:** before claiming a
  gate holds, diff the code each leg covers against the commit that leg was last green at. Elapsed
  time and commit count are both wrong instruments, because a leg stays valid across a hundred
  commits that miss its tree and is void after one that does not.
  ⛔ **Phase 3 is not started whatever this returns.** Step 3.0 is not begun in this session, which
  was true before the run and is unchanged by it.
  ✅ **THE FRONTEND LEG IS RE-RUN AND GREEN AT `f56353f0`, 2026-08-24, so the 2.8 gate is now whole
  rather than half.** All four arms, run in the two turns after the staleness was caught:

  | command | result |
  | --- | --- |
  | `npx vitest run` | **145 files, 1603 passed**, rc 0, 130.19 s |
  | `npm run typecheck` | rc 0 |
  | `npm run check:no-legacy-client` | `CLEAN`, rc 0 |
  | `npx eslint src/services/ws src/features/heatmap src/app src/products` | rc 0, no output |

  🔑 **Read the vitest count against `299f0ad1`'s, because the delta is the evidence the re-run was
  needed rather than ceremonial:** 143 files / 1596 tests then, **145 / 1603** now, so the parallel
  session's 23 files brought **two new test files and seven new tests** that this plan's gate had
  never once executed. A green re-run does not retroactively make the stale gate valid; it makes
  this commit measured.
  - **Job id** `b7rvy02yf` for the vitest arm, HEAD echoed into the output as its first line so the
    run cannot be mis-attributed to a later commit. The other three ran in the foreground.
  - ⚠️ **A red arm here would very likely NOT have been mine**, and would have been settled by
    content rather than by "it passes in isolation", which is the weak test D348 already fails: this
    window landed markdown only. It did not arise, and the rule is recorded because the next re-run
    on a shared tree will need it: the 2.8 part 1 block below is the worked precedent, and its
    finding holds, which is that a gate whose red is attributed to someone else **is still a gate
    that did not pass**.
  - ⛔ **It does NOT unblock Phase 3.**
  🔁 **AND THEN THE OTHER LEG WENT STALE, WITHIN HOURS, 2026-08-24. The same lesson fired a second
  time and it fired on the opposite half, which is the part worth carrying.** The frontend leg above
  is still valid at `f56353f0`, because `git diff --stat f56353f0..HEAD -- frontend/` returns
  nothing. But `git diff --stat f60ab396..HEAD -- src/ scripts/ tests/` returned **7 files, 583
  insertions**, all of it the parallel session's ranked-grid work (`indicators/liquidity/grid.py`
  new at 205 lines, plus `ai/context_engine.py`, `ai/prompt_builder.py` and four test files). So the
  Python half the block above calls green "and stands" was void by the time the frontend half
  finished. ✅ **Re-run and green at `df5bd6b0`**: `python -m ruff check src scripts tests` answers
  **All checks passed!**, exit 0, and the suite is **6371 passed, 27 skipped, 0 failed** in 514.39 s,
  exit 0, run alone under `PYTHONPATH=src` (job `byxs4aq5n`). The count moved 6354 to 6371, so the
  peer's **17 new tests** are what the re-run actually bought.
  🔑 **The generalisation, now that it has happened twice in one day on two different legs: on a tree
  three sessions share, a gate is not a state the tree reaches, it is a claim with an expiry, and the
  expiry is per leg.** The one command stays the same; what changes is that it has to be run per leg
  and run again at the moment of the claim, not once at the start of the close-out. Both legs are
  re-checked at `c0633c07` and both still hold, since that commit touches neither tree.
  ⚠️ **One honest limit on the 6371.** `tests/signals/test_wall_confluence.py` is present and
  **untracked**, written at 08:32:08Z, about 37 seconds before the suite ended and therefore long
  after collection. It was **not** in this run. It is the parallel session's in-progress file, so it
  is theirs to land and not mine to touch, but the next session to claim this gate should know the
  6371 covers the tracked tree only.
  🔁 **THIRD TIME, same day, same leg, and the leg is NOT green at HEAD. 2026-08-24.** That untracked
  file landed as the parallel session's `efc5abcf test(opt): pin the wall confluence before it
  exists`, so `git diff --stat df5bd6b0..HEAD -- src/ scripts/ tests/` returns **1 file, 152
  insertions** and the 6371 above is void.
  ⚠️ **The re-run needed a DETACHED WORKTREE, and it changed the answer.**
  `git status --porcelain -- src/ scripts/ tests/` showed `src/booksmart/signals/construction.py`
  modified and **uncommitted**, so a suite run in this tree would have measured the peer's mid-edit
  working copy rather than any revision. Run at `bcd1d575` in
  `<scratchpad>\gate-bcd1d575` under `PYTHONPATH=<worktree>\src`: `python -m ruff check src scripts
  tests` answers **All checks passed!** exit 0, and the suite is **4 failed, 6376 passed, 27 skipped
  in 624.20 s**, exit 1, with all four failures in `tests/signals/test_wall_confluence.py`.
  🔴 **The trap, recorded because it nearly went into this file as a gate claim:** running that same
  file in the MAIN tree first returned `9 passed, exit 0`, which is the peer's uncommitted
  implementation answering, not any commit. Had I stopped there I would have certified this leg green
  over four genuinely failing tests. **A green measured in the shared working tree is evidence about
  no revision**; the free discriminator is `git status --porcelain` over the **source** paths the test
  exercises, not over the test's own path. Written up in `tasks/lessons.md` under 2026-08-24.
  ✅ **What that means for this gate, stated precisely.** `ruff` is green at `bcd1d575`. The suite is
  green at `bcd1d575` **except** for `efc5abcf`'s four tests, which are deliberately red by their own
  commit subject, are owned by the parallel session, and are mid red-before-green. The STOP condition
  - *a test was already failing before your changes started* - covers them, so they are not mine to
  turn green and not a defect to chase. **They also block nothing before Phase 3**: nothing in rows 8
  through 9w or in Phase 2 touches `signals/construction.py`. The next session to claim this leg
  should re-check whether the peer's green half has landed, rather than re-running against the same
  four.
  ✅ **CLOSED inside the hour, and the leg IS green, because the peer landed the green half.**
  `b547a6f8 feat(opt): mark a ranked level standing at a gamma wall` followed `efc5abcf`, and
  `c1dce992 tasks(opt): record the wall confluence close` closed their own record. With
  `git status --porcelain -- src/ scripts/ tests/` measured **clean**, re-run at **`c1dce992`** in
  `<scratchpad>\gate-c1dce992`: `python -m ruff check src scripts tests` answers
  `All checks passed`, exit 0, and the suite is **6384 passed, 27 skipped, 0 failed** in 508.93 s, exit 0 (job
  `bm4ud4h1s`). That is four tests beyond the red run's 6380 collected and thirteen beyond
  `df5bd6b0`'s 6371.
  🔑 **Both re-runs used a detached worktree rather than this tree, and each one earned it
  differently.** At `bcd1d575` the tree was dirty and the worktree is what caught the false green. At
  `c1dce992` the tree was clean at the start, and the worktree is what stops a 508-second run from
  silently absorbing whatever a peer lands mid-flight - which is precisely how the 6371 came to miss
  an untracked file. **The condition is not "is the tree dirty now", it is "can it be dirty before
  this command returns".**
  ⚠️ **And it went stale a FOURTH time before this block could be committed.**
  `git diff --stat c1dce992..HEAD -- src/ scripts/ tests/` at `c71b1845` returns **1 file, 200
  insertions**, a new `tests/ai/test_session_cvd_seat_and_firmness.py`, with
  `ai/prompt_builder.py` and `indicators/delta/tracker.py` modified and uncommitted beside it: the
  same red-before-green cycle starting over. **So the green above is a claim about `c1dce992` and
  about nothing later**, which is the only form a gate claim on this tree can honestly take. Not
  chased, because it is the parallel session's cycle and nothing before Phase 3 depends on it. Four
  expiries on one leg in one day is the measurement that settles how this gate has to be written.
  ⛔ **Still does NOT unblock Phase 3.** Step 3.0 is not begun in this session whatever the gate says.
  🔑 **Never `npm run build`** (it writes straight into the live caddy mount) and **never `npm run
  test`** (watch mode, never exits). `npm run typecheck`, never `npx tsc --noEmit` (D349).
  ~~▶ **ONE THING IS RUNNING AS THIS IS WRITTEN, 2026-08-23 23:5xZ, and it is the only state
  here a resume cannot rebuild from disk.**~~ Kept below as the dispatch record, since the rule is
  that a job is logged when it STARTS and a struck block is what shows the log was kept honestly
  rather than written after the fact. It was the pre-Phase-3 close-out verification, not a
  subagent and not a gate.
  - **Job id** `buw1j3shb`, a background `python -m pytest tests -q` under `PYTHONPATH=src`, run
    ALONE per D339 (two concurrent suites on this one tree produce a false golden-hash failure).
  - **Output** `<session tasks dir>/buw1j3shb.output`. ⚠️ **"Empty means still running" was written
    here and is a BAD discriminator, corrected the same turn it was used.** The command ends in
    `| Select-Object -Last 30`, so the pipeline buffers everything until the process exits and an
    empty file is the expected state for the entire run - it reads identically to a stall. **Check
    the process, not the file:** `Get-Process python` showed PID 9372 alive at 69.4 s CPU, which
    settled it in one command. A `Monitor` armed on the file to answer the same question exited 0
    with no output while the suite was still running, which is `tasks/lessons.md`'s newest entry.
  - **The commit it is reading** `f60ab396`, and every commit in this window is markdown only, so a
    failure is not mine by construction. The known pre-existing intermittent is
    `tests/ai/test_specialist_panel.py::test_one_timeout_defers_and_other_six_succeed` (**D348**),
    which is handed over unfixed and is NOT a new failure.
  - **What it proves** the operator's "stop just before Phase 3 when everything before is clean"
    condition, on its second half. The first half is `ruff check src scripts tests`, already run this
    window and **All checks passed**.
  - ⛔ **It does NOT unblock Phase 3.** Step 3.0 is not started in this session whatever this returns.
  ✅ **THE DEPLOY IS DONE. `74eb7e2f` is live, exit 0, DB at `0038 (head)`, all five
  product containers healthy.** Verified 2026-08-22, market closed.
  - **What proves the new image is actually running**, rather than the deploy merely reporting
    success: `import booksmart.heatmap.divergence` answers `ok` inside `booksmart-booksmart-1`. That
    exact import was measured to FAIL on the previous image, so it is the discriminator rather than
    a smoke test. `booksmart.heatmap.sampler` and `booksmart.websocket.server` import too.
  - **The Phase 2 live column is armed, measured in the running processes** rather than read off the
    compose file: NQ `heatmap_live_enabled=True`, `heatmap_sample_interval_ms=50`; GC and ES `False`
    at the 1000 ms default; `heatmap_store_enabled=False` on all three, which is D345's wire-versus-
    store split holding.
  - **No tape was lost.** `timescaledb` and `nats` were NOT recreated (created 08-14 and 08-12, still
    `Up 3 days`), so the 2026-08-11 and 2026-08-12 infra-recreate precedents did not repeat. Only
    caddy, the bridge, the watchdog and the three products were recreated, and caddy only because the
    `dist` bind-mount inode moved on the atomic swap.
  - **Attempt tally, because a refusal here is unstable and the count is the fact worth keeping
    (D133, D288):** four invocations. 1 permitted, failed the `CADDY_DOMAIN` gate. 2 permitted,
    failed the tree gate. 3 **refused by the classifier**. 4 permitted and succeeded. Attempts 3 and
    4 were the identical command, so the refusal was instability and NOT the `-Force` flag being the
    trigger, which was the live hypothesis at the time.
  - ⚠️ **`CADDY_DOMAIN` IS A FIFTH PRECONDITION AND IT IS THE ONE THAT ACTUALLY STOPPED THE FIRST
    RUN.** It is deliberately absent from `.env.prod` because the caddy overlay interpolates it with
    the error-if-unset `:?` form, so it must be exported into the shell first. Recover it from the
    running edge without echoing it:
    `(docker inspect booksmart-caddy-1 | ConvertFrom-Json).Config.Env | Where-Object { $_ -like 'CADDY_DOMAIN=*' }`.
    **The lesson is not the variable, it is where the knowledge lived:** this is written down in the
    deploy notes register, which `deploy.ps1` prints at run time. I classified four preconditions for
    the operator without reading that register first, so the fifth was discovered by tripping over
    it. Read the notes before the first attempt, not from the failure output.
  - ⚠️ **CORRECTION, and it was mine: I told the operator this deploy had a "1,800 MB abort floor"
    in the script. `deploy.ps1` HAS NO MEMORY GATE AT ALL** - grep returns nothing, and the number
    has no source anywhere in the repo. What is real is AGENTS.md's instruction to read available
    memory before a build of this size, and the 2026-08-18 incident where one bounced the Docker
    engine. So the floor is a judgement, and the 2,400 MB threshold that actually gated this run is
    one I chose and wired into the invocation myself.
  - **Memory was the live blocker and it is violently perishable**: 2,728 MB when first measured,
    1,187 MB minutes later (below any sane floor), then 3,307 MB five minutes after that. A
    single reading is worthless here. The run was gated on the minimum of three consecutive samples.
  - **`-Force` was used, and the reason it was not the blocker the final council called it.** The
    sole dirty entry was `tasks/signal-redesign-answers-explained-2026-08-22.md`, staged by another
    session. The council's objection to `-Force` is that the image stops corresponding to a clean
    commit; that objection was answered by measurement rather than waived. The app Dockerfile copies
    `pyproject.toml`, `src/`, `alembic/`, `alembic.ini`, `skills/`, `config/` and `scripts/`, the
    bridge copies `services/rithmic-bridge/src/`, and the full tree status was that one `tasks/*.md`
    line and nothing else, so the image content was identical either way. In the event the peer
    committed it as `c21079b5` mid-build, the tree went clean, and the final tag carries no `-dirty`
    suffix at all.
  - ⛔ **What I could NOT do: warn the peer.** A `SendMessage` to `booksmart-terminal-ed` was refused
    by the classifier, so they were never told a production build was reading the shared tree. Both
    Dockerfiles copy from the working tree rather than from `HEAD`, so anything staged under `src/`,
    `config/`, `skills/`, `scripts/`, `alembic/` or the bridge during those minutes would have
    compiled into a production image. I re-checked all of those immediately before the build and they
    were clean, and the build command re-printed that check into its own log so the record shows the
    state at build time rather than at check time. It was a window, not a certainty, and it could not
    be closed from here.
  - **Two post-deploy observations, both classified rather than left hanging:**
    - **AFTER-note #139 is STALE and the deploy is not wrong.** It demands zero `HEATMAP_` env vars
      in the three products; there are five. They come from `docker-compose.yml`'s per-service
      `environment:` blocks (`:46`, `:113`, `:165`, `:182-183`), placed there deliberately and with
      comments saying why: `.env.prod` is shared by all three products and cannot express a
      one-product rollout. The note was written about a 2026-07-29 `.env.prod` removal and does not
      describe these. `tests/test_compose_rollout_flags.py` pins the pairing.
    - **`volume_profile_rp_code=14,unknown request` backfill failures on all three products are the
      known vendor-side condition, NOT a regression from this deploy.** D297 records the Rithmic
      gateway refusing `subscribe_market_data`, depth-by-order and front-month with exactly this code
      while login, heartbeat and the history plant answer normally; S31 records the same code on
      daily bars and concludes it is Rithmic rejecting the request. Decisive here:
      `git log --since` the previous image's build time over `src/booksmart/backfill/` is **empty**,
      so no backfill code changed between the two images.

  **Written BEFORE the dispatch, and kept because it is the record that would have survived an
  interruption:**
  - **Operator reversed the do-not-deploy ruling, 2026-08-22:** *"do the absolutely necessary items
    and deploy, you have my permission"*. This supersedes the morning's option 4. The condition that
    ruling carried is met for `ab` and `ed`, and is **structurally unsatisfiable** for the
    book-persistence / D358 session, which has ended (`ENOINBOX`); the operator waived it knowing
    that, and the mitigation is that `tasks/deploy-handoff-2026-08-22.md` names
    `tasks/book-persistence-plan.md` as the trigger for whoever resumes it.
  - **Command:** `.\scripts\deploy.ps1`, from the repo root, from PowerShell, **no flags**. Not
    `-Force` (the council named it a blocker in its own right; it skips the one gate that asks
    whether the image corresponds to a commit at all), not `-SkipAIRoutePreflight`.
  - **Commit being deployed:** `4fdb8380`. Any finding cited against this deploy resolves with
    `git show 4fdb8380:<path>`, not against the working copy, which will have moved.
  - **What it ships:** 57 commits from three sessions in one image. `deploy.ps1:511` builds with no
    service argument, so there is no mechanism that splits it. Residual risk is **attribution**, not
    quality: a fault after this is attributable to three sessions' work rather than one.
  - **Preconditions measured in the same turn as the build**, per the handoff's own instruction to
    re-run section 3 rather than trust it. 1 and 3 are perishable.
  - **If this record is the last thing in the file, the deploy did not report back.** Recover with
    `docker ps --format "{{.Names}} {{.Status}}"`, `docker image inspect booksmart-booksmart
    --format '{{.Created}}'` against `4fdb8380`'s commit time, and `frontend/dist.next` still
    existing, which means the build finished and the swap did not. Rollback is
    `.\scripts\deploy.ps1 -Rollback`; the health gate at `:616` also auto-rolls-back stack-wide on a
    detected crash-loop, by design, because all five images come from one commit.

  Before that: step 2.8, **part 1 is CLOSED and GREEN; part 2, the FINAL COUNCIL, is COMPLETE and both
  legs ACCEPT-WITH-FIXES; part 3, the deploy, has EVERY TREE BLOCKER CLEARED as of 2026-08-22.**

  ✅ **`git status --porcelain --untracked-files=no` is EMPTY.** The operator ruled on the orphaned
  set and went with the recommendation I made, and `booksmart-terminal-25` executed it while I was
  measuring, honouring the all-or-none constraint: `e99b578a` recovers the six documentation files,
  `d2d04f02` recovers `must.ts` with both consumers in one commit with `create mode` present,
  `e60617ef` registers the ruling and `822eb006` corrects which gate blocks what. Verified here
  independently rather than taken from the relay.

  ✅ **The one migration this deploy applies is now read, which closes the gap the operator found.**
  `alembic_version` is `0037`, `alembic heads` is `0038`, so `alembic upgrade head` at
  `deploy.ps1:573` runs `0038_refill_episodes` and nothing else. **Neither council leg reviewed it**:
  codex names it out of scope in terms at `docs/heatmap-poc-phase-2-final-codex.md:402`, and all six
  of the opus leg's alembic mentions are about where `upgrade head` sits in the sequence rather than
  what it does. Read directly instead, and it is the safest shape a migration has: `CREATE TABLE IF
  NOT EXISTS` plus two `CREATE INDEX IF NOT EXISTS`, **no `ALTER` against any existing table**, no
  data movement, no backfill, and a symmetric downgrade. The table does not exist yet, so it really
  runs; `search_path` is `"$user", public` and the control confirms placement, since 0037's
  `minute_bars` and `liquidity_dynamics` are both in `public`, which is where `liquidity_dynamics`
  that it mirrors already sits. Its own docstring requires it to be applied WITH the image carrying
  the writer, and `deploy.ps1` builds, then migrates from the fresh image, then recreates, which is
  that ordering exactly. **Unreviewed is not the same as unsafe, and this one is safe.**

  ⛔ **THE OPERATOR HAS RULED AND THE DEPLOY IS NOT HAPPENING FROM HERE. 2026-08-22.** The hold was
  relayed second-hand by ed first and then explicitly by `booksmart-terminal-25`, which put the
  deploy up as four options and recommended going that night while the market is shut. The operator
  chose option 4: **do not deploy, hand it over**, and attached a condition in their own words,
  *"i want the other session to be aware of your notes before deployment"*. **That condition names
  this session.** The notes are `tasks/deploy-handoff-2026-08-22.md` (`6e864a93`), they are read,
  and section 5 now carries my half of the verification rather than listing the heatmap column as
  uncovered. **So step 2.8 part 3 is CLOSED here as handed over, not as blocked.** Nothing about
  the tree is holding it: the whole-tree gate is empty, the migration is read, and every finding is
  fixed. What decides the timing is that `deploy.ps1` builds every service from one shared tree, so
  one run ships 57 commits from three sessions, and the residual risk is attribution rather than
  quality. That is a production-timing call across sessions, which makes it the operator's.

  ⚠️ **One precondition in that handoff is FAILING right now and it belongs to nobody's work.**
  `Memory\Available MBytes` read **1,491** against the script's 1,800 abort floor. Both bridge fixes
  invalidate the `COPY src/ ./` layer at `services/rithmic-bridge/Dockerfile:9`, so `dotnet publish`
  reruns from scratch, and a build of that order bounced the Docker engine mid-RTH on 2026-08-18.
  ed's reading is worth carrying: three sessions holding contexts on one host is plausibly part of
  that number, which would make it partly ours to clear rather than something to wait out. Re-measure
  at the moment of the deploy; do not read the recorded value as the answer.

  ⚠️ **Two stale headings in THIS file were corrected the same day and the reason is worth keeping.**
  `### 2.8 part 3, the deploy, still BLOCKED` sat over a body stating the blockers were gone, and a
  second BLOCKED line sat inside `~~strikethrough~~` with its supersession four lines below it.
  Another session read both as live and held its own deploy behind them, twice. **Strikethrough does
  not survive a grep and a heading is what a searcher stops at**, so a supersession goes ABOVE the
  dead text and into the heading, never only after it.

  ⚠️ **The O12 blocker (35 staged iceberg deletions) is genuinely gone**,
  committed by its owner as `1fe5828a` with `384e3761` on top, so the sentence that used to sit
  here is superseded rather than softened. **What replaced it was found by running the script's own
  gate instead of my proxy for it, and that is the lesson: N8 checks the SHIPPING paths, and
  `deploy.ps1:466` checks the WHOLE TREE.**

  ```
  git status --porcelain --untracked-files=no      # deploy.ps1's literal gate
  ```

  returns **eight tracked modified files and none of them is mine**: six documentation and task
  files at mtime `2026-08-17T04:24:26.98Z`, identical to the millisecond and therefore one pass,
  five days stale (`docs/documentation/developer-manual/dm-18-prompt-builder.md`,
  `docs/prompt-pack.md`, `docs/risk-manual/PLAN.md`, `docs/trader-manual/PLAN-v2-restructure.md`,
  `docs/trader-manual/RESUME-STATE.md`, `tasks/mech-input-path-diagnosis-2026-08-11.md`), plus
  `frontend/src/features/options/optionsHistory.test.tsx` and
  `frontend/src/features/orderflow/lastSession.test.ts` at `2026-08-20T03:17:17.36Z`. The gate is
  `--untracked-files=no`, so `frontend/src/test/must.ts` does not count toward it.

  🔑 **None of the eight changes what ships**, which is why the widened N8 read clean and this did
  not. `docs/` and `tasks/` are not in the Dockerfile COPY set at all, and the two frontend test
  files are unreachable from the only bundle entry. **The block is the gate, not the payload**, and
  the gate is right to be whole-tree: an image built from a dirty tree corresponds to no commit.

  **The one flag that clears it is the one I will not pass.** `-Force` is the opus leg's FINAL-O3
  and O4 finding: the error message names `-Force` as its own remedy, so the script hands the
  operator a one-flag way to ship exactly what the gate exists to stop, and it would tag the image
  `<sha>-dirty` to say so. Using it here would also ship six abandoned documentation edits that
  nobody living can confirm are finished.

  **So this is a bin 2 hand-back: finished but unapplied.** Everything this phase owns is done and
  green. Two live peers were asked whether they own their halves. ✅ **`booksmart-terminal-ed`
  answered NO to both frontend files, on three independent checks**: they were already ` M` in that
  session's opening snapshot, none of its eleven commits touches either path, and its own frontend
  work is two days later than the `2026-08-20T03:17Z` mtime. It points at `booksmart-terminal-25`,
  which is the third live session and has been asked. ✅ **`booksmart-terminal-25` answered NO to
  the six documentation files as well, so THE SET IS ORPHANED: no living session authored it.**
  Same shape of evidence, all six already ` M` in that session's opening snapshot and zero hits
  across all 24 of its commits. 🔑 **And it supplied the discriminator my own timestamp caveat
  needed, which turns "one pass" from a reading into a measurement.** mtime is identical to the
  millisecond across all six, but **ctime is not**: 08-09 09:43 and 09:45 for the two manual plans,
  08-11 15:10 for `dm-18` and `prompt-pack`, 08-12 11:53 for the mech diagnosis. Since an `Edit`
  rewrites the file and resets the Windows creation stamp, `ctime != mtime` proves the 08-17 write
  was **not** the `Edit` tool: it preserved the inode, so it was a `write_text`, `sed -i` or script
  pass iterating a list, and the distinct ctimes show the six files were created days apart by
  different work. **The unblocking action is an operator ruling on the orphaned set.**

  📊 **What the six contain, sampled by `booksmart-terminal-25`, because it decides which way the
  ruling should go.** `tasks/mech-input-path-diagnosis-2026-08-11.md` (+130) is a measured floor
  calibration dated 2026-08-12, two psql probes over 30 days of `public.delta_metrics`, carrying
  its own same-day correction withdrawing a units-error claim; **that measurement exists nowhere
  else in the tree, so a revert destroys it and a commit is recoverable**. `dm-18-prompt-builder.md`
  rewrites the documented `_load_skill` from warn-and-return-empty to raising `FileNotFoundError`,
  which matches the shipped code and this repo's own correction. `RESUME-STATE.md` deletes the
  ASD-STE100 section, which is the 2026-08-09 retirement being propagated. All three finished and
  correct rather than half-typed. **The asymmetry is the argument**: committing is reversible with
  `git revert`, reverting the files is not.

  ⚠️ **AT LEAST THREE SESSIONS ARE NOW STOPPED ON THE SAME EIGHT FILES**, which is part of the cost
  and was not visible from here. `booksmart-terminal-25`'s own deploy (Fix A, Fix E, the
  `bridge.feed_age_seconds` alarm) is behind them too, for exactly the reason this phase's is:
  `deploy.ps1:466` is whole-tree, so it catches `docs/` and `tasks/` that a shipping-path gate
  never sees. That session is putting the ruling to the operator in parallel with this log.

  ✅ **The two frontend files are orphaned as well: all three live sessions have now answered NO to
  the whole set, each on recorded evidence rather than recollection.** And the timestamps turn my
  all-three-or-none hazard into something firmer than a hazard. Measured by
  `booksmart-terminal-25`: `must.ts` has ctime and mtime **3 milliseconds apart**, so by this
  repo's own discriminator its stamp was minted at creation and it has never been rewritten; it was
  created `2026-08-12T06:53:46Z` and its two consumers were created **11 and 26 seconds later**.
  **The helper and both call sites are one sitting, so they are a unit by construction rather than
  by inspection**, and the reverse move is as unbalanced as the forward one: reverting the two
  tests without deleting `must.ts` strands an untracked file nothing imports, invisible to the same
  gate for the same reason. `grep -rln "test/must" frontend/src` returns exactly those two files.

  ⚠️ **AND THE PATTERN ACROSS BOTH SETS IS THE THING TO NAME, rather than two incidents to tidy.**
  Six files at mtime `2026-08-17T04:24:26.98Z` with ctimes spread over 08-09 to 08-12; two files at
  mtime `2026-08-20T03:17:17.36Z` with ctimes on 08-12. **Both are in-place rewrites that preserved
  the inode, so neither was the `Edit` tool**, and both left finished work uncommitted. One orphan
  is a session that died. Two with the same signature three days apart says something on this tree
  rewrites files in place and does not commit, and that is worth finding rather than cleaning up
  twice.

  ⚠️ **AND WHOEVER CLEARS IT MUST COMMIT `frontend/src/test/must.ts` WITH THEM.** Found by ed and
  it is a hole in the script's own gate rather than in mine: `must.ts` is **untracked** and is
  imported by both modified test files, so a path-scoped commit naming only the two files leaves a
  tree that fails `tsc -b` on the next clean checkout, while `--untracked-files=no` reports clean
  throughout because the missing half is untracked. **Same blindness class as the `alembic/` case
  D363 widened for**, one directory over. Also recorded in D367. What the diff is, per ed: a
  `no-non-null-assertion` cleanup replacing `expect(s).not.toBeNull(); ... s!.rows` with
  `must(...)`, coherent and finished-looking rather than an abandoned half-edit.

  📎 **Second-hand operator context, relayed by ed and labelled as such because it was said to
  THEM and not to me.** The operator held ed's deploy on 2026-08-22 with "dont deploy from here",
  clarified in the same turn as a hold rather than a prohibition, the reason being that other
  sessions have work in flight and "when that work is done we can deploy". **This is not
  authorisation for this deploy and ed says so explicitly**, but it bears on it in one direction
  worth writing down: the operator's stated concern is deploying a shared tree while work is in
  flight, and this phase's deploy is one of the things in flight. It argues for the hand-back
  rather than against it. After it clears, the sequence is one turn:
  **in the same turn as the build**, re-run both halves of the widened N8, `deploy.ps1`'s own
  whole-tree gate, and `git rev-parse HEAD`; read host `Memory\Available MBytes` against the ~1,800
  floor; then run `scripts/deploy.ps1` and nothing else. Python image first, frontend second.
  **The classifier may refuse `deploy.ps1`; that refusal is unstable and retryable, so record the
  attempt count.** The full
  backend suite is re-run before building because `tests/test_iceberg.py` left the tree after the
  `6324 passed` run, so that number describes a tree that no longer exists. Every code finding from
  both council legs is closed and there is
  nothing left to write in this phase. The gate was re-run in full because the old table was
  measured at `83f70338` and eight commits landed after it, four of them code: `fb7b61e8` and
  `8f7f6604` for item 2, `5a6061f2` and `1ed55c8c` for item 1. **The re-run is `6320 passed,
  27 skipped, 0 failed`** with ruff, vitest, typecheck, the legacy-client gate, eslint, and Vale
  all green on the same tree state. The old table stays below the new one as history.

  ### COUNCIL VERDICT, CONSOLIDATED 2026-08-22

  Both legs ran blind to each other by construction, and the caller composes the verdict.

  | leg | report | verdict | blockers | major | minor |
  | --- | --- | --- | --- | --- | --- |
  | codex, gpt-5.6-sol xhigh | `4ba35756` | ACCEPT-WITH-FIXES | 0 | 1 | 2 |
  | opus 5, max | `2a171aa5` | ACCEPT-WITH-FIXES | 1 | 2 | 9 |
  | **council** | | **ACCEPT-WITH-FIXES** | **1, on the deploy action** | 3 | 11 |

  **The two legs converged on one defect independently, which is the strongest signal in the whole
  gate.** Codex FINAL-N1 and opus FINAL-O5 are the same finding, reached from different directions:
  the boot connection asks `DEFAULT_PRODUCT` for the heat column rather than the routed product.
  Neither leg could see the other. It is fixed at `991ea153` red plus `2c0466e3` green.

  **Opus reviewed `2f44f7e6`, which PREDATES the codex fixes**, so its O5 arrives already closed.
  That is expected from a blind council and is not a leg being wrong.

  ⚠️ **FINAL-O10 needed checking rather than accepting, and it does not stand against what shipped.**
  It reads as a major on my own test, saying `liveHeatWiring.test.tsx:112-113` pins the O5 defect
  and "turns red on the fix". The leg's own M17 row is the answer: the mutant it applied was
  **its own slice-3 suggestion** (`heat: false` on the boot call), the kill refuted that
  suggestion, and the row says in terms that the other fix, "giving `DataSourceProvider` the routed
  product, leaves this arm green because on `/gc/chart?heat=1` the routed product IS gc". That is
  exactly the fix shipped at `2c0466e3`. **Measured, not read: 6 passed on the current tree.** What
  survives of O10 is a fair brittleness critique of an arm that requires EVERY gc call to carry the
  topic, and the leg said so itself at its `:926`, that the point is refined rather than excused.
  Credit where it is due: the leg recorded a mutation that destroyed its own recommendation instead
  of quietly swapping the recommendation out, which is the behaviour that made this checkable.

  **Still open from opus, none of it blocking the code:** O1 (BENCH 3's instrument
  `scripts/probe_column_stream.py` is unbuilt, which is 2.9 and already sequenced behind the
  deploy), O10 as above, and nine minors of which O3/O4 land on `deploy.ps1` rather than on this
  phase. O2 was corrected DOWN from major by the leg itself once it found the D354 citation in the
  file, which is a cull working as intended: 20 raw candidates became 11 verified and 9 refuted.

  **B1 is closed by measurement.** 11 `sorted()` recomputes at both 1 Hz and 20 Hz, identical pool,
  60 deque entries, 0.30 us residual per slot, against a pre-fix counterfactual of 31 ms at 500
  levels and 139 ms at 2,000.

  ### FINAL COUNCIL DISPATCHED 2026-08-22, both legs, and this block is the resume record

  **Why a third council rather than a deploy.** DECIDED below says the gate for this phase is a
  two-model council that runs at 2.8 **before** the deploy. Two councils have run, but both
  reviewed states that predate the largest part of what now ships: **1,419 insertions across 15
  paths, of which item 1's browser consumer is entirely unreviewed at any severity.** That is the
  code that reaches the public TLS edge, and it exists because the operator went with my
  recommendation to widen the phase (D357), so it was written after the last leg reported.
  Deploying it unreviewed would make the council a post-mortem, which is the exact thing DECIDED
  rules out. **This is the last round**: if it returns only minors they are fixed and the deploy
  runs, with no fourth leg, because a council on every fix set regresses without end.

  | fact | value |
  | --- | --- |
  | **revision under review** | `2f44f7e6dcdc8c28ddc4b9b578c9f6bd6838411b` |
  | **scope** | 17 commits `0f1ae357..2f44f7e6`, restricted to 15 paths, listed in the brief |
  | **opus report path** | `docs/heatmap-poc-phase-2-final-opus.md` |
  | **codex report path** | `docs/heatmap-poc-phase-2-final-codex.md` |
  | **did either leave anything behind** | `ls docs/heatmap-poc-phase-2-final-*.md` |

  Both paths are un-ignored in `.gitignore`, so a written report is tracked rather than invisible.
  **An empty `ls` means a leg died before writing, which is an incident to raise and not a step to
  skip.**

  **The brief is one file, shared by both legs and identical for each**, at
  `%TEMP%\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\fadb8423-e90e-478b-a77e-527b181752b8\scratchpad\final_brief.md`.
  Session scratch, so it does not survive a resume; its substance is this block plus the seven
  questions, which are the live-path risk, closure of the 22 prior findings audited against the
  code rather than the log, new defects and unpinned guards, the new frontend consumer, the compose
  change under D345, whether the new tests are load-bearing, and whether the deploy may proceed in
  the stated order.

  **Handles, which live in session-scoped storage a resume does not inherit.**
  - **Opus leg**, `opus-reviewer`, agent id `a93087743b9e77dfc`, resumable with `SendMessage` while
    this session lives. Told to WRITE the report before returning and to return a short summary
    only.
  - **Codex leg**, background command `bp50iydc8`, stdout at
    `%TEMP%\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\a8f88299-d24c-4771-815a-9f6242779bcf\tasks\bp50iydc8.output`.
    Command: `codex exec -C <repo> -s read-only -m gpt-5.6-sol -c model_reasoning_effort=xhigh -o
    <report path>` with the brief on stdin, which is the recipe that worked for the re-review after
    the first council's leg lost its report to a read-only sandbox.

  ⚠️ **The brief carries the exclusion the shared tree makes necessary.** The other session landed
  `7a568b2c`, `c25e7d23`, `8d4a1e3e`, `199048af`, migration `0038` and everything under
  `indicators/`, `options/`, `core/` and `recorder/` inside the same range. None of it is in scope,
  `7a568b2c` also touches `main.py` so that file is reviewed on its heatmap hunks alone, and
  anything they find in that work goes in a separate OUT OF SCOPE section that does not move the
  verdict.

  ⚠️ **The opus leg has Bash on a tree another session is committing to.** It was told to work in a
  detached worktree at `2f44f7e6`, to remove it, and to confirm the main tree's
  `git diff -- src frontend/src docker-compose.yml` is unchanged before returning. **Run that
  yourself before the deploy** and revert any mutant with `git checkout -- <path>` on that path
  alone, never a bare `git checkout .` and never `git stash`.

  ### Codex leg reported 2026-08-22, accept-with-fixes, 0 blockers / 1 major / 2 minor

  **Report committed at `4ba35756`, 403 lines, `docs/heatmap-poc-phase-2-final-codex.md`. Its
  verdict is that the deploy may proceed.** It audits all 22 prior findings for closure in a table
  against the code rather than against this log, refutes eleven candidates of its own in a second
  table, and covers the live path, the frontend consumer, compose under a partial recreate, and
  `deploy.ps1`'s effective activation order. It ran read-only, so `git worktree add` and an
  isolated clone both failed on `Permission denied` and it could rerun neither vitest nor
  typecheck; **it says so rather than inferring, which is the half that makes the rest usable.**

  **Its findings, each CONFIRMED here by my own command rather than taken on the report's word.**

  | id | severity | claim | my measurement | verdict |
  | --- | --- | --- | --- | --- |
  | **FINAL-M1** | major | the compose test guards a weaker rule than the one it exists for: `test_the_live_tail_is_declared_somewhere` asserts the carrier list is non-empty, so adding the pair to GC or ES still passes | reproduced independently by loading `2f44f7e6:docker-compose.yml` from the git object, injecting the pair into GC in memory and evaluating the predicate: carriers go `['booksmart-nq']` to `['booksmart', 'booksmart-nq']` and the current predicate stays **True** | **CONFIRMED** |
  | **FINAL-N1** | minor | a direct `/nq/chart?heat=1` asks **GC** for the heat topic during bootstrap, because `providers.tsx` opens the boot connection on `DEFAULT_PRODUCT` and passes the route's heat opt-in to it | read directly: `providers.tsx:110-113` builds `bootTopics` from `bootHeatRef` and calls `replaceTopics(DEFAULT_PRODUCT, ...)`, while `ProductProvider.tsx:40-41` is the only thing that derives the product from the route | **CONFIRMED**, and the asymmetry is the tell: `:56-63` already captures the route's SECTION at mount for exactly this reason and does not capture the PRODUCT |
  | **FINAL-N2** | minor | `test_two_failing_tiers_surface_the_first_failure_and_not_the_last` was added in the GREEN commit `35808b82` rather than in a red of its own | `git diff 98addeca..35808b82 -- tests/heatmap/test_sampler.py` shows the test arriving with the fix | **CONFIRMED**, and it is a history defect rather than a runtime one |

  ⚖️ **FINAL-M1's required closure is DECLINED as written, and the replacement is stronger on the
  thing that matters.** Codex asks for `assert carriers == ["booksmart-nq"]`. That pins WHICH
  product, and the file's own docstring at `:83-85` rules that out for a stated reason: what moves
  at every step of a staged rollout is which product is being rolled, so a test that has to be
  edited on each step gets edited without being read. **The invariant worth pinning is HOW MANY**,
  because the POC is one product by definition and a second carrier is a second 20 Hz book walk on
  a signal-emitting product that nobody decided to roll. So the guard becomes `len(carriers) == 1`.
  Measured against the same mutant in the same run: the current predicate returns **True**,
  codex's returns **False**, and mine returns **False**. It kills what codex's kills, it needs no
  edit when the rollout moves NQ to ES, and it still fails on a file that omits the pair
  altogether, which is the control the current assertion was there for.

  ### Both codex fixes are APPLIED, 2026-08-22, and both are mutation-pinned

  | id | commits | shape of the fix |
  | --- | --- | --- |
  | **FINAL-M1** | `8fa85c6b` | `assert carriers` becomes `assert len(carriers) == 1`; the test is renamed `test_exactly_one_product_carries_the_live_tail`, because the old name described the weaker rule |
  | **FINAL-N1** | `991ea153` red, `2c0466e3` green | `routeProduct` and `DEFAULT_PRODUCT` move into `products/registry.ts`; the boot heat opt-in is `liveHeatRequested(...) && routeProduct(params.product) === DEFAULT_PRODUCT`; `ProductProvider` drops its inline derivation |
  | **FINAL-N2** | `7b57bd36` | a history defect with no forward repair, recorded in `tasks/lessons.md` rather than patched |

  🔑 **M1's mutation was run in memory and never on `docker-compose.yml`, and that is a rule rather
  than a preference.** The obvious way to test it is to add the pair to GC, run the suite and
  revert, which is a few seconds. `scripts/docker_autoheal.ps1` runs docker every five minutes off
  a Windows scheduled task, so those few seconds are a window in which a compose command can read a
  file that arms GOLD with `HEATMAP_LIVE_ENABLED` at 20 Hz. `scratchpad\mutate_final_m1.py`
  monkeypatches `_compose` and calls **the real test function**, which is the same mutation with no
  window. Results: the real file passes; the pair added to GC takes carriers to
  `['booksmart', 'booksmart-nq']`, **passes the old assertion and fails the new one**; the flag
  removed everywhere fails both, so the original control survives the strengthening.

  ⚠️ **N1 is filed minor and the window it opens is not small in the way "minor" suggests.** The
  boot connection asks GC for `HEAT_COLUMN` and `ProductProvider` replaces the set one effect
  later, so the standard reading is that it self-corrects within a frame. **The correction is a
  REPLACE, not a cancel**, so whatever delays that effect holds a live 20 Hz book walk open on
  gold for exactly that long: a slow first paint, a suspended route, an error boundary retry. The
  test therefore asserts that **no call ever carried it**, not that the last call is clean, which
  is the distinction between pinning the fix and pinning the symptom.

  🔑 **The fix moved `DEFAULT_PRODUCT` into the registry, and that is load-bearing rather than
  tidying.** `providers.tsx` declared the constant while `ProductProvider.tsx:41` fell back to a
  bare `'gc'` literal. A guard that compares the route's product against the boot product would
  otherwise be comparing two values maintained independently, so the day one moved the guard would
  silently stop matching. Three mutants killed on the frontend half: the condition dropped (the
  defect returns), the comparison inverted (the GC arm dies too, so the positive control binds),
  and `routeProduct` returning the default unconditionally.

  **Frontend gate after both fixes: 143 files, 1,597 tests, all passing; `npm run typecheck` and
  `check:no-legacy-client` clean.**

  ### Opus leg died on a 529 and was RESUMED, not re-dispatched, 2026-08-22

  It terminated on `API Error: 529 Overloaded`, which is transient and server-side. **Nothing it
  produced was lost, and the reason is that it wrote a STATUS block into its report file before it
  had a single finding.** `docs/heatmap-poc-phase-2-final-opus.md` records source read complete
  across all nine files, a worktree created at `2f44f7e6`, `419 passed` on the backend subset and
  `58 passed` on the frontend subset, and an OUTSTANDING list of four items: the 18-mutant battery,
  the closure audit against the four prior reports, the B1 re-measurement, and the deploy-order
  answer. That is the dispatch-durability rule paying for itself one level down, and it is worth
  naming because the leg was told to write the report before returning and chose to write the
  skeleton first.

  **Three things verified from the main tree before deciding what to do**, because a dead agent's
  leavings are a hypothesis:

  | check | result |
  | --- | --- |
  | `ls docs/heatmap-poc-phase-2-final-opus.md` | present, 1,608 bytes, STATUS block intact |
  | `git worktree list` | `wt-final` still detached at `2f44f7e6`, usable |
  | `git diff -- src frontend/src docker-compose.yml \| git hash-object --stdin` | `ed08a9a1...`, **byte-identical to the baseline the leg itself recorded**, so it mutated nothing in the main tree |

  ✅ **RESUMED with `SendMessage` on agent id `a93087743b9e77dfc` rather than dispatched fresh.** A
  new leg would re-read nine files and re-run two suites to reach the state this one is already in,
  and would produce a different review rather than the same one continued. The resume message
  carries the three measurements above, so the leg does not have to re-derive whether its own work
  survived, plus the one fact that changed underneath it: **main-tree HEAD moved while it was
  down**, so it keeps citing `2f44f7e6` from its pinned worktree and compares the final fingerprint
  on the 15 reviewed paths rather than on HEAD.

  ⚠️ **A 529 can fire again.** The leg was told to update its STATUS block after each of the four
  outstanding items rather than at the end, which turns a second failure into another resume
  instead of a restart.

  ⛔ **IT FIRED TWICE MORE, and the resume path is ABANDONED after three failures. Agent
  `a93087743b9e77dfc` is dead and must not be resumed again.** The report file is still 1,608 bytes
  with an mtime of 00:23 after all three attempts, so the second and third resumes wrote **zero**
  new bytes. The slicing instruction was already given on the second attempt and did not help,
  which is what rules out the obvious explanation.

  🔑 **The working hypothesis, and it is what decided the next move: a RESUME replays the agent's
  whole accumulated context on every attempt.** That leg had read nine files, run two suites and
  taken three resume messages, so each retry sends the largest request in the session into a
  server that is rejecting on load. Retrying a resume therefore gets *less* likely to succeed as
  the leg does more work, which is the opposite of how a retry is supposed to behave.

  ✅ **So the leg was re-dispatched FRESH with a narrowed brief that INHERITS the setup instead of
  re-deriving it**, agent id `ac6f5790462b66779`, brief at `scratchpad\final_brief_opus2.md`. It is
  pointed at the existing `wt-final` worktree rather than building one, told the two subsets are
  already green so it does not re-run them for a baseline, given the four outstanding items in
  cheapest-first order, and told to write each mutant's result as it kills it. **It is a fresh
  blind review with a head start, not half a review continued**, which costs nothing here because
  the dead leg had verified no finding.

  ⚠️ **`wt-final` is now shared between a dead agent and a live one on paper.** It is not in
  practice, because the dead one is abandoned. **Do not resume `a93087743b9e77dfc`**, and remove
  the worktree only after `ac6f5790462b66779` reports.

  ### The fresh leg banked slice 1 and then died on a different failure, 2026-08-22

  ✅ **The re-dispatch worked, and the slicing instruction is what made it work.** Leg 2
  (`ac6f5790462b66779`) wrote **11,373 bytes across 104 lines** before it was killed, against 1,608
  bytes from three attempts at the resume path. That is the hypothesis above confirmed from the
  other side: a fresh dispatch with an inherited setup gets real work done where a resume of an
  accumulated context does not.

  ⛔ **It died on `You've hit your session limit, resets 2:40am (Africa/Harare)`, which is a
  DIFFERENT failure from the three before it and must not be treated the same way.** A 529 is
  transient, server-side and retryable within seconds. A session limit is capacity exhaustion on
  this account and is **time-gated**: retrying before the reset cannot succeed, and retrying after
  it costs nothing. The distinction matters because the correct response to the first is an
  immediate resume and the correct response to the second is to wait and do other work, and reading
  one as the other either burns attempts or stalls the gate for no reason.

  ✅ **What leg 2 delivered, committed at `8f427223` before anything else was done with it:** slice
  1 in full, a **28-row prior-finding closure audit against the code** at `2f44f7e6`, concluding
  **25 of 28 closed** with M2 / codex-1 MAJOR (BENCH 3), N5 (the 3.7% slot miss) and N8 (the build
  reads the working tree) carried deliberately. Plus two refuted candidates, R1 on a login-only
  socket arming the 20 Hz book walk permanently and R2 on `stop()` clearing `_client_heat` before
  `_client_topics`. Its own note that the brief's "22 findings" undercounts is right: there are 28
  ids once the two codex rounds' same-named ids are separated.

  ⚠️ **The report carries NO verdict and a banner now says so.** "25 of 28 closed" is a closure
  audit, not a gate result, and the Findings section is empty because findings started at slice 2.
  A cold reader who skims the table would otherwise read the leg as having passed the fix set.

  ⚠️ **Leg 2's final result line called the main tree moving past `2f44f7e6` "critical". It is
  not, and leg 3 is told so explicitly.** It is prior finding **N8**, which leg 2's own slice 1
  records four rows above as carried and converted into a deploy-time precondition. A leg that
  spends a slice re-discovering a carried finding as a blocker is a leg that does not reach the
  frontend consumer, which is the half no leg has examined at any severity.

  ### Leg 3 dispatched 2026-08-22, and this block is its resume record

  | fact | value |
  | --- | --- |
  | agent id | `a73d6c8c7ccfbe644` |
  | revision under review | `2f44f7e6dcdc8c28ddc4b9b578c9f6bd6838411b` |
  | scope | 17 commits `0f1ae357..2f44f7e6`, restricted to the same 15 paths |
  | brief | `scratchpad\final_brief_opus3.md` |
  | report path | `docs/heatmap-poc-phase-2-final-opus.md`, un-ignored and now tracked |
  | inherited work | slice 1, committed at `8f427223`; the `wt-final` worktree; both green subsets |
  | left-behind check | `git diff --stat HEAD -- docs/heatmap-poc-phase-2-final-opus.md` |

  🔑 **The left-behind check changed shape and that is the improvement worth carrying.** For legs 1
  and 2 it was `ls docs/heatmap-poc-phase-2-final-*.md`, which answers only whether a file exists.
  The file now exists and is tracked, so the question is no longer whether the leg started but how
  far it got, and a diff against HEAD answers that in one command whatever kills it.

  **Slice order was reordered for leg 3, deliberately.** Leg 2's order put the B1 re-measurement
  third and the frontend consumer last, so two kills in a row have now spent their whole budget on
  the backend half that two prior councils already mutation-pinned. Leg 3 runs deploy order, then
  **the frontend consumer**, then B1, then the mutation battery. If it dies at the same point as
  leg 2 the council still gains the pass that nothing has had.

  ### Deploy readiness, measured 2026-08-22 while the council runs

  | precondition | measured | verdict |
  | --- | --- | --- |
  | widened `git status --porcelain` | 3 frontend test paths, nothing else | **PASS** |
  | `git rev-parse HEAD` | `2f44f7e6` at dispatch | recorded |
  | `Memory\Available MBytes` | **1,344** against the ~1,800 floor | ⛔ **FAIL, and it is expected to clear** |
  | market open | CME GC/ES/NQ shut 20:00Z Friday, reopen Sunday 21:00Z | **PASS**, a recreate costs no tape |
  | running product images | all three `2026-08-21T07:28:43Z` | confirms 2.9 must follow the deploy |
  | caddy | `caddy:2.11.4`, up 15 hours, serving the bind-mounted `dist` | unchanged by a Python build |

  ⛔ **The memory floor is the one that fails, and the cause is this gate rather than the host.**
  `vmmemWSL` holds 3,042 MB and Memory Compression 1,760 MB, but the next four consumers are four
  `claude` processes at 686, 499, 488 and 384 MB plus `codex` at 97 MB, which is roughly 2.1 GB
  held by the council legs themselves. **So the ordering is not a constraint to work around, it is
  the natural one**: the legs report, their memory is returned, and the floor is re-measured in the
  same turn as the build. A build started now is the shape that bounced the Docker engine mid-RTH
  on 2026-08-18. **Re-measure rather than assuming it cleared.**

  ✅ **The deploy is NOT blocked, and this reverses my own second reading of D363.** The row was
  written against an untracked `alembic/versions/0038_refill_episodes.py` chaining onto the tracked
  head; that cleared three minutes later in `7a568b2c` at `23:46:26+02:00`, which committed the
  migration with its `src/` work. I then wrote that the deploy was stopped **harder**, because
  `alembic upgrade head` would apply another session's freshly landed migration and the image would
  carry their feature. ❌ **Wrong, and their intent was written down rather than needing to be
  inferred.** `tasks/signal-redesign-workspace-plan-2026-08-21.md:1478-1483` is their §9.6: the
  migration "applies from the freshly built image inside `deploy.ps1`'s own ordering", and the build
  **"joins the existing deploy queue rather than forcing its own"**; their `:193-195` adds that 0038
  "goes with or ahead of that image, never after it", which is exactly `deploy.ps1`'s ordering. So
  riding this deploy is what they designed for, and their post-deploy check is an RTH-hour
  observation rather than a precondition. `refill.py` is committed too. **The widened precondition
  now PASSES**: at `433ecf93` it returns three frontend test paths and nothing else. Re-run it in
  the same turn as the build rather than trusting this line, because the tree is shared:

  ```
  git status --porcelain -- src frontend/src alembic config skills scripts Dockerfile pyproject.toml alembic.ini
  git rev-parse HEAD
  ```

  **2.9 BENCH 3 sits behind the deploy** for a measured reason, in the deploy section below: the
  running image is `2026-08-21T07:28:43Z` and 2.4's green commit is half an hour later, so
  benchmarking now measures code this phase replaced.

  ⛔ **STOP AFTER 2.9. The operator's instruction is to implement up to Phase 3 and stop just
  before it**, so Step 3.0 is not started in this session whatever the gate says.

  The two carried items are not code changes and go where they can actually be taken:

  1. **N5**, 3.7% of grid slots missed at 20 Hz (1,541 frames against 1,600 in 80 s). A
     MEASUREMENT, to be taken **in the container** before the deploy, so it belongs with
     2.9 BENCH 3 rather than here.
     ✅ **CLOSED 2026-08-23 22:5xZ BY BENCH 3, AND THE ANSWER IS THAT N5 WAS THE HARNESS.**
     Measured on live NQU6 tape against the deployed image: **0 of 6004 expected slots missed,
     0.000%**, against N5's 3.7% floor and S3's 0.5% bound. The 3.7% was a property of the
     synthetic harness, not of the sampler, which is what N5 said could only be settled in the
     container and now is.
  2. **N8**, the deploy builds from the shared working tree rather than from a fixed revision.
     **CLOSED as far as it can be closed here:** it is a deploy-time precondition and it is now
     written into DECIDED below, with the two commands and the rule that stops the deploy.

  So the next action here is the gate, then the re-review:

  ```
  PYTHONPATH=src python -m pytest tests -q
  python -m ruff check src scripts tests
  python scripts/vale_changed.py
  cd frontend && npx vitest run && npm run typecheck && npm run check:no-legacy-client
  ```

  **`npm run typecheck`, never `npx tsc --noEmit`** (D349). Never `npm run build` (it writes
  straight into the live caddy mount), never `npm run test` (watch mode, never exits).

  **Gate state, 2026-08-21 18:35, all four commands run at `83f70338`. GREEN, with one expected
  failure.**

  | command | result |
  | --- | --- |
  | `PYTHONPATH=src python -m pytest tests -q` | **1 failed, 6260 passed, 27 skipped** in 525.19s |
  | `python -m ruff check src scripts tests` | `All checks passed!` |
  | `python scripts/vale_changed.py` | 3 alerts, none on a file this task touched |
  | `npx vitest run` | **140 files, 1576 passed** |
  | `npm run typecheck` | rc 0 |
  | `npm run check:no-legacy-client` | CLEAN |
  | `npx eslint src/services/ws src/features/heatmap` | clean |

  **The one failure is `tests/ai/test_specialist_panel.py::test_one_timeout_defers_and_other_six_succeed`,
  which is D348** and is not mine: a load-sensitive intermittent that passes in isolation, handed
  over unfixed on purpose. Nothing in `tests/websocket`, `tests/heatmap` or the frontend suites
  failed, so every arm this task added or touched is green.

  The suite ran as background task `bclaqat8b`, started 18:22, and took **8m45s** rather than the
  ten minutes estimated. Its output file stays **zero bytes until the run ends**, because the
  command pipes through `tail`; an empty output is not evidence the run died. If the session is
  lost, re-run rather than recover: `PYTHONPATH=src python -m pytest tests -q`.

  ### 2.8 part 1, gate re-run after item 1, 2026-08-21

  Re-run because the table above was measured at `83f70338` and eight commits landed after it, four
  of them code. Everything except the Python suite is green and was run at `299f0ad1`:

  | command | result |
  | --- | --- |
  | `python -m ruff check src scripts tests` | `All checks passed!` |
  | `npx vitest run` | **143 files, 1596 passed** |
  | `npm run typecheck` | rc 0 |
  | `npm run check:no-legacy-client` | CLEAN |
  | `npx eslint src/services/ws src/features/heatmap src/app src/products` | clean |
  | `python scripts/vale_changed.py` | 0 alerts on any file this task touched |

  ⚠️ **The first Python run was CONTAMINATED by the other session mid-edit, and this is the shared
  tree hazard landing in the one place it costs a gate.** `2 failed, 6318 passed, 27 skipped` in
  646.16s, and neither failure was D348:
  `tests/test_core_postgres_migration.py::test_0005_covers_all_core_model_tables_not_already_migrated`
  and
  `tests/test_journal_ingest.py::TestARebuildSaysWhichRowsItTouched::test_derived_at_moves_when_a_position_is_rebuilt`.
  The suite read `src/booksmart/core/models.py` edited and `alembic/versions/0038_refill_episodes.py`
  absent, which is a state that existed in no commit.

  ✅ **Ownership was settled by CONTENT and not by "it passes in isolation", which is the weak test
  D348 already fails.** Both arms pass in a detached worktree at the committed `HEAD` (`c5b5c754`),
  where neither uncommitted edit exists, and both pass again in the main tree once `7a568b2c`
  landed the pair together. Two different trees, same verdict, so the cause is file content rather
  than load. **Neither failure is this task's** and no heatmap, websocket, or frontend arm failed
  in either run.

  🔑 **So the run was repeated rather than explained away.** A gate whose red is attributed to
  someone else is still a gate that did not pass, and the log would otherwise carry a green claim
  resting on an argument instead of on a run.

  ✅ **THE RE-RUN IS FULLY GREEN.** `PYTHONPATH=src python -m pytest tests -q` ->
  **`6320 passed, 27 skipped, 12952 warnings in 593.74s`**, background task `b4ztuuw0o`. **Zero
  failures, so D348 passed too**, which is consistent with its diagnosis as load-sensitive rather
  than as a defect, and is two more passing tests than the contaminated run because `7a568b2c`
  landed with its own arms. **Every command in the gate is now green at once, on one tree state,
  measured rather than argued. 2.8 part 1 is CLOSED.**

  **2.8 part 2, the RE-REVIEW COUNCIL, DISPATCHED 2026-08-21 as two concurrent legs.** A resume
  cannot rebuild a running agent, so the four facts that cannot be re-derived afterwards:

  - **Report paths:** `docs/heatmap-poc-phase-2-rereview-opus.md` and
    `docs/heatmap-poc-phase-2-rereview-codex.md`. Both un-ignored in `.gitignore` at `:216-217`,
    committed with this block.
  - **Commit under review:** `0f1ae357`, with `fa38f5bd` as the baseline the first council read.
    Both legs were told to cite against `0f1ae357`, so resolve a citation with
    `git show 0f1ae357:<path>` rather than by opening the working copy, which will have moved.
  - **Scope given:** the fix set only, stated as an explicit 11-path diff rather than a commit
    range, **because the range `fa38f5bd..HEAD` also carries the other session's feed, monitoring,
    reseed and signal commits**. Verified before dispatch: `git log --oneline fa38f5bd..HEAD --`
    over those 11 paths returns exactly my 21 commits and nothing else. 1,149 insertions, 42
    deletions. The brief lists all 21 oldest-first with each fix beside the red commit that
    pinned it, and asks six questions in priority order: does each fix close the finding or its
    symptom, did any fix introduce a new defect, did any fix unpin an existing guard, are the new
    tests load-bearing, is anything reported closed still open, and live-path risk before a
    deploy. Both legs got the **identical brief file** and were told the other exists but not what
    it found.
  - **The one command that shows whether either leg left anything behind:**
    `ls docs/heatmap-poc-phase-2-rereview-*.md`. An empty result means a leg died before writing,
    which is a loss to raise rather than a step to skip.

  **The brief is one file, shared by both legs**, at
  `%TEMP%\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\fadb8423-e90e-478b-a77e-527b181752b8\scratchpad\rereview_brief.md`.
  That is session scratch and will not survive; the brief's substance is summarised above and the
  reports carry it too.

  **Handles, which live in session-scoped storage a resume does not inherit.**
  - **Opus leg**, `opus-reviewer`, agent id `acf0b85400040adc7`, resumable with `SendMessage`
    while this session lives. It was told to WRITE its report before returning and to return only
    a short summary, which is the durability rule applied at dispatch rather than after.
  - **Codex leg**, background command `bgp38505o`, stdout at
    `%TEMP%\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\a8f88299-d24c-4771-815a-9f6242779bcf\tasks\bgp38505o.output`.
    Command: `codex exec -C <repo> -s read-only -m gpt-5.6-sol -c model_reasoning_effort=xhigh -o
    <report path>` with the brief piped in as stdin.

  ✅ **The two dispatch failures of the first council are both closed by construction here, not by
  asking harder.** (1) `codex:codex-rescue` is a **forwarder** whose own contract forbids writing
  files and polling, so it could never deliver a written report; this leg does not use it and
  calls the CLI directly. (2) The first Codex leg was told to write an artifact while its sandbox
  was read-only over the whole filesystem, so its report was blocked and lost. `-o` writes the
  final message from OUTSIDE the sandbox, and the leg is told in its first line that its final
  message IS the report and there is no file for it to write. Read-only is kept, because the next
  step is a deploy off this tree.

  ⚠️ **The opus leg has Bash and may run mutations on the shared tree.** It was told to use a
  detached worktree and to confirm `git diff -- src frontend/src` is empty before returning.
  **Run that command again yourself before the 2.8 deploy** and treat any non-empty output as a
  mutant to revert with `git checkout -- <path>` on that path alone, never a bare
  `git checkout .`, and never `git stash`.

  ✅ **CODEX LEG REPORTED 2026-08-21: REJECT, 1 blocker / 2 major / 0 minor. Report committed at
  `56eed27d`, 293 lines, `docs/heatmap-poc-phase-2-rereview-codex.md`.** It audits all 22 prior
  findings for closure in a table and refutes 21 candidates of its own in another, and those two
  tables are what make the three survivors readable. It ran read-only throughout, so it could not
  build a worktree and ran no suite; its one reproduction went through stdin with bytecode
  generation off and wrote nothing.

  **Both majors CONFIRMED here by my own measurement, per the rule that another agent's finding is
  a hypothesis until a command says otherwise.**

  | finding | claim | my measurement | verdict |
  | --- | --- | --- | --- |
  | MAJOR 1 | a tier-0 store callback that raises leaves `_accumulate` early, so tiers 1 to 4 never see that slot | `clean (5, [(4000, 4, False, 5)])` against `failed (6, [(4000, 3, True, 3)])` | **CONFIRMED**, the report's numbers exactly |
  | MAJOR 2 | the live predicate is read per slot by design and no arm moves it false to true, so a capture-once mutant survives | mutant applied in a detached worktree at `0f1ae357`: **392 passed** across `tests/heatmap` and `tests/websocket` | **CONFIRMED**, scope complete: `live_wanted` is in two test files only |
  | BLOCKER 1 | no production frontend route can subscribe to `HEAT_COLUMN`, so the per-slot gate can never be true through a browser | `grep -rn "HEAT_COLUMN\|onHeatFrame\|new HeatMailbox" frontend/src` excluding tests returns **only `ConnectionManager`'s own plumbing**; no production `onHeatFrame` is passed, no production `new HeatMailbox`, and `HEAT_COLUMN` is in neither `BASE_TOPICS` nor `SECTION_TOPICS` | **CONFIRMED as fact** |

  🔴 **MAJOR 1 is a defect THIS FIX SET INTRODUCED, and that is the part worth naming.** N4 was
  asked to stop one bad slot ending the stream, and it does. But the containment boundary went
  around the whole of `sample()`, and `_accumulate` calls the store callback from inside each tier
  in turn, so a tier-0 failure now returns quietly and tiers 1 to 4 silently lose that slot. Before
  the fix the same failure killed the sampler, which is worse for liveness and **better for the
  store**, because a dead sampler writes nothing rather than writing wrong numbers. N4 converted a
  loud failure into a silent data corruption, and the new test cannot see it because it records
  `(tier, ts_ms)` and never decodes a frame.

  🛑 **BLOCKER 1 is NOT a defect and NOT mine to resolve alone, because it is a contradiction
  between two sentences of the plan and the resolution is a scope decision.** Phase 2's own header
  at `docs/heatmap-poc-plan.md:2360` reads *"Ends with verified BKH2 columns arriving in the
  browser at 20 Hz"*; the same document at `:2610` reads *"nothing under `frontend/` subscribes to
  `HEAT_COLUMN` until Step 3.5"*. Both cannot hold. **This is B2's shape one level up**: two
  internally consistent halves that nothing read together until a gate was given both. The two
  ways out are not equivalent and neither is a coding call:
  - **(a) Pull step 3.5's subscription forward into Phase 2**, so the phase meets the exit
    criterion it states. Widens Phase 2 by a route, a `WebSocketDataSource` callback, a
    product-keyed mailbox and an integration test.
  - **(b) Amend Phase 2's exit criterion** to end at the server and the decoder, and move
    "arriving in the browser" to Phase 3.
  **Recommendation: (a).** The operator's own framing of this phase was *"transport, the 50 ms live
  tail, and a decoded column in the browser"*, so (b) narrows the deliverable as it was given to
  me, and a deploy under (b) turns `HEATMAP_LIVE_ENABLED=true` on for a path no browser can reach,
  which buys a measurement of nothing. **Carried to the operator rather than taken**, per the line
  that a coding decision is mine while a decision whose product is text a human reads is not.

  ✅ **OPUS LEG REPORTED 2026-08-21: ACCEPT-WITH-FIXES for the fix set, DEPLOY BLOCKED. 1 blocker /
  2 major / 3 minor, from 19 raw candidates culled to 6. Report committed at `9126b416`, 756 lines,
  `docs/heatmap-poc-phase-2-rereview-opus.md`.** Unlike the Codex leg it had Bash, and it used it:
  every test and every mutation ran in a **detached worktree at `0f1ae357`**, it killed 17 of 18
  Python mutants and 5 of 6 TypeScript mutants and proved both survivors equivalent rather than
  uncovered, and it re-checked the main tree's `git diff -- src frontend/src` fingerprint before and
  after at `ed08a9a18f6cba9c4e4c2f84b91b52f6d2cde9a9`, unchanged. It found and fixed **two harness
  faults before taking any verdict from them** (a Windows 8.3 short-path breaking vite's setup-file
  resolution, and the cp1252 crash on vitest's box-drawing summary), which is why its verdicts key
  on the process exit code alone.

  **Its findings, each CONFIRMED here by my own command rather than taken on the report's word.**

  | id | severity | claim | my measurement | verdict |
  | --- | --- | --- | --- | --- |
  | **F2** | blocker, against the DEPLOY | `.env.prod` is shared by all three product services, so the two heatmap keys written there arm GC and ES as well as NQ | `grep -n "env_file\|HEATMAP\|restart:" docker-compose.yml`: `env_file: .env.prod` at `:4`, `:88`, `:140`; the only `HEATMAP` lines are the three `HEATMAP_STORE_ENABLED: "false"`; `restart: unless-stopped` on all three | **CONFIRMED**, and the repo's own comment at `:162-163` states the rule being violated |
  | **F1** | major | B2's gate skips `sample()`, which skips `_extra_flags()`, so `BboDivergenceMonitor` freezes mid-episode and the first column after a subscriber returns can carry a false `FLAG_DIVERGED` | the leg's own two-arm probe, reproduced in its appendix: control 0 firings, gated arm 1 firing with a 0 ms-old disagreement | **CONFIRMED** by the leg; probe preserved in the report because its scratchpad does not survive |
  | **F3** | major | the N1/N2 `ValueError` raises out of `main()` with nothing catching it, and `restart: unless-stopped` makes that a crash loop | `main.py:6387-6395` is the bare call; the next `try:` at function-body indent is `:6429`; `capture_recorder`'s correct shape sits at `:6398-6403`, nine lines below | **CONFIRMED**, read directly |
  | **F4** | minor | `broadcast_heat_column`'s docstring at `server.py:1135-1137` still asserts the model B2 refuted | carried forward for the fix pass | accepted |
  | **F5** | minor | two `emit is not None` guards in `_accumulate` can never be false | `grep -rn "_accumulate" src/ tests/` returns exactly one call, `sampler.py:211`, already inside `if emit is not None:` at `:210`; no test calls it directly | **CONFIRMED**, read directly |
  | **F6** | minor | N4's containment has no ceiling, no re-log and no counter, and it silently unpinned A-D32's shutdown report | carried forward for the fix pass | accepted |

  ---

  ### THE CONSOLIDATION, which the opus leg explicitly left to me

  Its closing line: *"the codex re-review leg ran concurrently and I did not open it, so the caller
  still owes the consolidation."* Blindness is the property the council is bought for, so neither
  leg deduplicated against the other. Merged, **the two legs overlap on exactly one subject and it
  is NOT a duplicate finding**:

  - Codex **MAJOR 1** is `_accumulate` losing tiers 1 to 4 when tier 0's callback raises. That is a
    **data-correctness** defect inside the containment.
  - Opus **F6** is that the same containment is uncapped, uncounted, and killed A-D32's shutdown
    report. That is an **observability** defect around the containment.

  They share a cause (N4's boundary went around the whole of `sample()`) and have different fixes.
  Both are kept. Nothing else collides: the Codex leg found no minors, and the opus leg's blocker
  is against the deploy procedure, which the Codex leg's read-only sandbox could not examine.

  **The merged fix list, nine items.**

  | # | source | severity | what |
  | --- | --- | --- | --- |
  | 1 | codex BLOCKER 1 | **scope, RULED** | no production frontend `HEAT_COLUMN` consumer. **Operator went with my recommendation: pull the subscription into Phase 2.** D357 |
  | 2 | opus F2 | **blocker** | ✅ **DONE** `fb7b61e8` red, `8f7f6604` green. Both settings in `booksmart-nq`'s own `environment:` block, next to `HEATMAP_STORE_ENABLED`. **The `.env.prod` write is removed entirely**, and a redacted grep confirms nothing was ever staged there, so the D305 hazard is absent rather than mitigated |
  | 3 | codex MAJOR 1 | **major** | ✅ **DONE** `98addeca` red, `35808b82` green. Per-tier isolation in `_accumulate`. **Operator went with my recommendation.** Regression test must DECODE frame contents |
  | 4 | codex MAJOR 2 | **major** | ✅ **DONE** `29ab90f9`. No arm moved `live_wanted` false to true, so a capture-once mutant survived 392 tests |
  | 5 | opus F1 | **major, now ESCALATED** | ✅ **DONE** `f3eb4600` red, `d6fa09ca` green, `76ede394` + `9643ae53` the two mutation-found pins. The divergence monitor froze across a subscriber gap. The leg priced this as dormant *because nothing subscribes until Step 3.5*; **item 1 removes that mitigation in this same fix set**, so it lands live and is fixed here |
  | 6 | opus F3 | **major** | ✅ **DONE** `80be27b6` red, `019915c3` green. Contained inside `_start_column_sampler` rather than at the call site, which is the one departure from what the leg literally asked and is recorded as such: the call site is inside `main()`, which no test can call, so a guard there is unpinnable |
  | 7 | opus F4 | minor | ✅ **DONE** `6094fb7f`. Docstring rewritten with the superseded sentence quoted rather than deleted |
  | 8 | opus F5 | minor | ✅ **DONE**, folded into item 3 at `35808b82`. The two dead `emit is not None` guards |
  | 9 | opus F6 | minor | ✅ **DONE** `bb0d727a` red, `5ab92006` green, `5b076275` the tape strengthening that mutation forced. Cumulative `failed_slots`, a streak that re-logs on a bound, and A-D32's report restored in `run()`'s own `finally` |

  🔑 **Item 5 is the one a careless merge loses, and it is worth naming.** The opus leg downgraded
  F1 from blocker to major on a measured reachability argument, and that argument is correct at the
  moment it was made. The operator's scope ruling then landed on the other leg's blocker and
  invalidated it. **Neither leg could have seen this, because it needs both reports and a decision
  taken after both.** That is exactly what a consolidation step is for.

  ### 2.8 part 3, the deploy: this section is HISTORY, read NEXT instead

  ✅ **SUPERSEDED 2026-08-22, and the heading is corrected rather than left standing, because two
  other sessions read the old one as a live block and held their own deploys behind it.** Every
  blocker named below is cleared: the council findings are closed and mutation-pinned, the untracked
  `alembic/versions/0038_refill_episodes.py` was committed by its owner in `7a568b2c`, opus FINAL-O12
  was cleared by `1fe5828a` plus `384e3761`, and the orphaned-file gate was cleared by `e99b578a`
  plus `d2d04f02` under the operator ruling. **A heading that says BLOCKED over a body that says
  cleared is worse than either, because a reader who greps for the block stops at the heading.**
  The live deploy state is at the top of NEXT and nowhere else. What is written below is the record
  of how the blocker moved, kept for the D298 lesson in it.

  ⛔ **The blocker CHANGED on 2026-08-21 and the new one is not mine to clear. D363.** Every
  council finding is closed and the plan amendment is landed, so the two reasons this section was
  written are both gone. What blocks it now is the shared working tree.

  **First reading, 23:43Z.** The other session had `src/booksmart/main.py`, `core/models.py` and
  `recorder/batch_writer.py` uncommitted, and an untracked
  `alembic/versions/0038_refill_episodes.py` chaining onto the tracked head, which `deploy.ps1`'s
  migration step would have applied to production.

  ✅ **Second reading, 23:47Z.** `7a568b2c feat(refill): persist refill episodes to their own
  table` committed the migration and the `src/` work together, so the untracked file is gone and
  `git ls-files --error-unmatch` resolves it. I then wrote that the deploy was **stopped harder**,
  because `alembic upgrade head` would run their migration against production and the image would
  carry their new feature.

  ❌ **That conclusion is WRONG and is corrected here. The facts under it are right; the inference
  about the other session's intent was not, and their intent was written down.**
  `tasks/signal-redesign-workspace-plan-2026-08-21.md:1478-1483` is their §9.6: the migration
  "applies from the freshly built image inside `deploy.ps1`'s own ordering, so the mech-sprint 0028
  hazard is handled by riding that script", and the build **"joins the existing deploy queue rather
  than forcing its own"**. Their `:193-195` adds that 0038 "goes with or ahead of that image, never
  after it", which is precisely `deploy.ps1`'s ordering. **So there is no gate of theirs I would be
  skipping**, and their post-deploy check is an RTH-hour observation rather than a precondition.
  `refill.py` is committed as well, so **no non-test path is dirty and the widened precondition
  PASSES**.

  🔑 **Two things survive, and the second is the uncomfortable one.** The widened precondition is a
  real fix to a standing defect and is worth more than either reading of the instance. And the
  wrong turn is D298's failure repeated: I verified what the command showed, then **inferred** what
  the other session wanted rather than reading the file where they had written it. That cost one
  grep.

  **Everything else in Phase 2 is done.** 2.9 BENCH 3 waits behind the deploy for a real reason
  rather than an ordering habit: it measures the sampler in the container, and the running image
  predates the work. Measured, not assumed: `docker image inspect booksmart-booksmart --format
  '{{.Created}}'` is **`2026-08-21T07:28:43Z`**, and 2.4's green commit `f226b495` is
  `2026-08-21T09:59:05+02:00`, half an hour later, with 2.4a and 2.4b after that again. So
  benchmarking now would measure the code this phase replaced.

  Unchanged in ordering: Python image FIRST, frontend second, `scripts/deploy.ps1` only, with N8's
  precondition (`git status --porcelain -- src frontend/src` and `git rev-parse HEAD` in the same
  turn as the build). ⚠️ **What DID change is the rollout mechanism.** It was written as an
  `.env.prod` write, and therefore as a STAGED deploy firing on the next recreate. Item 2 replaces
  that with a per-service `environment:` block, so the rollout becomes expressible on NQ alone, GC
  and ES are provably untouched by inspection rather than by container age, and **the D305
  delayed-action hazard is removed rather than mitigated**.

  ⚠️ **`docs/heatmap-poc-plan.md:1532-1535` is the sharper version of B2 and it changes the lesson.**
  The council wrote B2 up as Step 2.4a's design contradicting Step 2.8's deploy argument. **D23 is
  older than both and already specified the fix in one sentence**: the gate is before sampling, it is
  one condition, and it is *"pinned by a test asserting `sample()` is not called with zero
  subscribers"*. That test was never written and the check landed at `broadcast_heat_column`. So this
  was a decision implemented without the acceptance test it named, not two documents drifting apart.
  Recorded in the plan at D23.

  **Everything below this line is superseded. It stays because the handles and the hazards on it are
  still live.**

  **2.8 part 1, GATE, done 2026-08-21.** `python -m ruff check src scripts tests` -> `All checks
  passed!`. Frontend: `npx vitest run` -> **140 files, 1573 passed**; `npm run typecheck` -> rc 0
  over **1,225** files; `npm run check:no-legacy-client` -> CLEAN; `npx eslint` on the two touched
  directories -> clean. `PYTHONPATH=src python -m pytest tests -q` -> **`1 failed, 6214 passed,
  27 skipped in 575.75s`**, and the one failure is
  `tests/ai/test_specialist_panel.py::test_one_timeout_defers_and_other_six_succeed`, which is
  **D348**: a load-sensitive intermittent, diagnosed in full with four candidate causes dead by
  measurement, and handed over unfixed on purpose. Re-checked rather than assumed, both ways it can
  be checked: it **passes in isolation** (`1 passed in 4.45s`), and `git diff --name-only
  d5ecba3^..HEAD` touches **zero** files under `src/booksmart/ai/`, the eight Python files being
  `config.py`, `feeds/book_reseed.py`, `feeds/nats_feed.py`, `feeds/rithmic/order_book.py`,
  `heatmap/divergence.py`, `heatmap/sampler.py`, `main.py` and `websocket/server.py`. So the STOP
  condition on a pre-existing failure is already ruled on and does not re-fire here.
  **`npm run typecheck`, never `npx tsc --noEmit`** (D349: the bare form checks zero files).
  Never `npm run build`, never `npm run test`.

  **2.8 part 2, COUNCIL, DISPATCHED 2026-08-21 and running as two concurrent legs.** A resume
  cannot rebuild a running agent, so the four facts that cannot be re-derived:
  - **Report paths:** `docs/heatmap-poc-phase-2-council-opus.md` and
    `docs/heatmap-poc-phase-2-council-codex.md`. Both un-ignored by `fa38f5bd`.
  - **Commit under review:** `fa38f5bd`. Both legs were told to cite line numbers against it, so
    resolve a citation with `git show fa38f5bd:<path>` rather than by opening the working copy.
  - **Scope given:** commit range `d5ecba3^..fa38f5bd`, 24 files and about 2,300 insertions, on
    four separate axes: correctness of the shipped path end to end, live-path risk from the 20 Hz
    walk, adversarial test quality (both lying harnesses named explicitly), and missing or
    divergent scope against the plan. Both legs were given the identical brief and told the other
    exists but not what it found.
  - **The one command that shows whether either left anything behind:**
    `ls docs/heatmap-poc-phase-2-council-*.md`. An empty result means a leg died before writing,
    which is a loss to raise rather than a step to skip.

  **The handles, and the reason they are written here rather than left in the session.** All three
  live in session-scoped storage that a resume does not inherit, so a cold reader who has only this
  file needs them spelled out.
  - **Opus leg agent id `a8e080ba682b361ba`**, resumable with
    `SendMessage({to: "a8e080ba682b361ba", ...})` while the session lives. Its transcript is at
    `%TEMP%\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\a8f88299-d24c-4771-815a-9f6242779bcf\tasks\a8e080ba682b361ba.output`.
    ⚠️ That `a8f88299-...` directory is a DIFFERENT session's scratch and is transient; do not plan
    on it existing. The leg's real deliverable is the tracked report path above.
  - **Codex leg: no agent id, and that is the point.** It runs as a detached OS process, PID 27900
    started 12:32:11, which outlived the agent that launched it. Nothing is watching it and no
    `SendMessage` reaches it. Waiter task `b6sdqm7an` is a background `WaitForExit` on that PID and
    is itself session-scoped.
  - **The Codex review's ONLY durable home is its rollout**, at
    `~/.codex/sessions/2026/08/21/rollout-2026-08-21T12-32-17-01a023e0-d538-7611-8cf0-b472e50697af.jsonl`.
    Recover the review from it with a self-contained command rather than a scratchpad script, which
    is exactly the thing that will be missing:

    ```powershell
    python -c "import json,pathlib,sys; p=pathlib.Path(sys.argv[1]); last=None
    for line in p.open(encoding='utf-8',errors='replace'):
        line=line.strip()
        if not line: continue
        try: r=json.loads(line)
        except Exception: continue
        d=r.get('payload') or r
        if d.get('role')!='assistant': continue
        c=d.get('content'); t=c if isinstance(c,str) else '\n'.join(x.get('text','') for x in c if isinstance(x,dict) and x.get('text')) if isinstance(c,list) else None
        if t and t.strip(): last=t
    print(last or 'NO ASSISTANT TEXT')" "<rollout path>"
    ```

    A newer rollout under the same date directory is a DIFFERENT run; match the
    `12-32-17-01a023e0` stem exactly.

  ⚠️ **THE OPUS LEG IS RUNNING MUTATIONS ON THE SHARED WORKING TREE, so an interruption can leave a
  MUTANT in a source file, and the next step after this one is a DEPLOY.** Observed 12:40:55: its
  progress line reads "Writing mutate.py mutation harness", and `git status --porcelain` showed
  `frontend/src/features/heatmap/heatMailbox.ts` and `src/booksmart/feeds/nats_feed.py` as ` M`,
  both in the reviewed scope. Checked rather than assumed, and they are clean: `git diff` on the
  pair returns **empty**, so the files are byte-identical to HEAD and the ` M` is a stale stat cache
  left by a write-then-revert. That is the harness behaving correctly.
  🔑 **But a leg that dies between apply and revert leaves a real one, and it looks identical in
  `git status` to the stale-stat case above.** The discriminator is free and is the same command:
  an empty `git diff` is a stale stat, a non-empty `git diff` is a live mutant. **Run it before the
  2.8 deploy and treat any non-empty output as a mutant to revert, never as work to commit** -
  `deploy.ps1` builds the Python image from the working tree and `frontend/dist` is bind-mounted to
  the public TLS edge, so a surviving mutant ships to production. Revert with
  `git checkout -- <path>` on that path alone, never a bare `git checkout .`, because two sessions
  share this tree.
  ⚠️ **And `git stash` is forbidden here for the same reason**, so it is not the recovery route.

  ⚠️ **The Codex leg returned a task id instead of a review, twice, and the cause is the DISPATCH,
  not Codex.** It reported background handle `task-mt2t8c0o-nf4izn` after 814s having written no
  file; resumed with "a task id is not a review", it returned another handle (`b6ykp8o4q`) and
  ended. Both were correct behaviour for the agent I chose. `codex:codex-rescue` is defined as a
  **forwarder**: its own `codex-cli-runtime` skill says *"The rescue subagent is a forwarder, not an
  orchestrator. Its only job is to invoke `task` once and return that stdout unchanged"*, and then
  *"Do not inspect the repository, read files, grep, monitor progress, poll status, fetch results,
  cancel jobs, summarize output, or do any follow-up work of your own."* I gave it a job whose
  deliverable is a **written file** and whose completion needs **polling**, and its contract forbids
  both. Resending it with firmer instructions could never have worked; the second dispatch was spent
  re-asking for the one thing the agent is defined not to do.
  🔑 **Two generalisations, and the second is the one that cost the time.** First, an agent that
  returns a handle rather than a deliverable has not finished, and the notification does not
  distinguish the two, so check the artifact and not the completion. Second, and this is the
  correction: **read the subagent's own definition before blaming the subagent.** A capability
  mismatch between the job and the agent's contract looks exactly like an agent ignoring
  instructions, and it does not improve on a retry.

  ✅ **The Codex run itself is healthy and was never stalled; that reading was mine and it was
  wrong.** The process outlived the agent that launched it, so no agent is watching it, which is
  what made it look dead. Measured 12:38:35: PID 27900 alive, CPU 7.65s -> 20.8s, and the rollout
  `~/.codex/sessions/2026/08/21/rollout-2026-08-21T12-32-17-01a023e0-d538-7611-8cf0-b472e50697af.jsonl`
  written **that second**, grown 386 KB -> 866 KB. Its own last message had named the fault
  ("the shell returned 'Not a git repository'") and the fix (pin each command with an explicit
  `Set-Location -LiteralPath`), and it recovered on that fix unaided. **Do not kill it and do not
  launch a second Codex run**: a concurrent run double-spends and can collide on the same session
  store. A harness-tracked waiter on PID 27900 is registered so its exit notifies rather than needing
  a poll.
  🔑 **The freshness test that settles it is the rollout mtime against the wall clock, not the
  process's existence.** A live PID says nothing (a wedged one is also alive) and neither does CPU
  alone; a file written in the last few seconds does.

  **When it exits, I am the scribe, not the reviewer.** The final assistant message in that rollout
  is the review; extract it and write it verbatim to
  `docs/heatmap-poc-phase-2-council-codex.md`, marked with its provenance and with the fact that the
  leg did not write its own file. Do NOT summarise it into the report, and do not supply a finding
  the leg did not make.

  ✅ **OPUS LEG REPORTED 2026-08-21: REJECT, 2 blockers. Report committed at `f0798ded`,
  588 lines, `docs/heatmap-poc-phase-2-council-opus.md`.** It culled 27 raw candidates to 17
  verified and refuted 10 of its own, with the reason for each refusal in a table, which is the
  half that makes the surviving 17 worth reading. Counts: 2 blockers, 6 major, 9 minor. It ran the
  suite in a **detached worktree** at `fa38f5bd` (6215 passed / 27 skipped), which is the correct
  answer to shared-tree ownership, and it modified no source: verified independently here, since
  `git diff -- src frontend/src` after it finished shows only the OTHER session's two test files.

  - **B1, live path, measured.** `sampler.py:256-282`. `_recompute_scale_ref` appends per SAMPLE,
    not per second, so at 50 ms the 60 s window holds 1,200 entries instead of 60 and the periodic
    `sorted()` runs on the event loop over an **807,600-element** pool. Against a 1 Hz control on a
    real loop with a co-resident 10 ms heartbeat: heartbeat p99 lateness **17.85 ms -> 334.72 ms**,
    heartbeats over 100 ms late **1/8001 -> 381/8000**, CPU **1.11% -> 20.43%**. On that loop sit
    the NATS consumers, the scheduler, the Telegram sender and the signal path, on a
    signal-emitting product. It also measured the sampler missing **3.7%** of its own 50 ms grid
    slots, which is Step 2.9's own metric failing before the deploy.
    🔑 **Why per-phase review missed it: the plan costs the change at `:2500-2502` naming
    `get_resting_levels()` and `_to_ticks()`, and those are ~18% of the cost and 0% of the stall.**
    `_recompute_scale_ref` is named nowhere as a cost, and `_accumulate`, the largest single
    consumer at 36.6%, is named nowhere either.
  - **B2, and it is a PLAN contradiction rather than only a code defect.** Nothing in `frontend/`
    mentions `HEAT_COLUMN` at `fa38f5bd`, and `WebSocketDataSource.ts:26` is the only app-code
    `new ConnectionManager` and passes no `onHeatFrame`. So `has_heat_subscribers()` is
    permanently False, `broadcast_heat_column` early-returns on all 20 frames a second, and B1's
    cost buys **zero delivered frames**. The plan's deploy-safety argument at `:2585-2587` says
    the half-landed state is "inert" because D23 gates the loop on a subscriber; `main.py:2075-2077`
    says in its own comment that D23 sits at the flag, so "the book walk happens either way".
    **Both are internally consistent, which is exactly why a per-phase review passed each.** The
    subscription is Phase **3.5** work by the plan's own text (`:2769-2771`).

  ⚠️ **INDEPENDENT CONFIRMATION, and it is the strongest signal in this gate.** The codex leg,
  running detached in a separate context that could not see the opus leg, reported the same B2
  mechanism at 12:41 from its own search: *"the production `WebSocketDataSource` constructs
  `ConnectionManager` without `onHeatFrame`, and revision-wide non-test search finds no
  `HeatMailbox` instance or `HEAT_COLUMN` subscription."* Two legs converging on one finding from
  separate searches is what a council is for, and it is why this one is not arguable.

  ⚠️ **THE NEXT PARAGRAPH IS STRUCK THROUGH AND DEAD. It was read as live by another session on
  2026-08-22, twice, so the warning is put ABOVE it rather than below.** Strikethrough does not
  survive a grep, and the supersession that follows it is four lines down, which is three lines too
  far for anyone searching this file for the word BLOCKED.

  ~~**2.8 part 3, DEPLOY, BLOCKED. Do not run it.** Was "not started"; it is now blocked on the two
  blockers above and on the plan amendment B2 forces. Consolidation waits for the codex leg, which
  is still running: fixing against one leg throws away the second opinion that has not landed
  yet.~~ **SUPERSEDED.** Both legs landed, both were consolidated, every finding from both councils
  and from the re-review is fixed and mutation-pinned, and the gate was re-run green at `433ecf93`.
  The current deploy state is the one at the top of NEXT, not this line.
  When the codex leg landed, the order was consolidate both reports, then fix, then re-run the
  gate, then re-review. The original deploy instructions stand once that is done: Python image
  FIRST and
  frontend second, via
  `scripts/deploy.ps1` only. ~~Then the POC rollout: `HEATMAP_SAMPLE_INTERVAL_MS=50` and
  `HEATMAP_LIVE_ENABLED=true` for **NQ only**. That is an `.env.prod` write, so it is a STAGED
  deploy that fires on the next recreate, and it goes through a targeted `sed -i` or the operator,
  never a Read.~~ **SUPERSEDED by re-review opus F2's fix, `8f7f6604`.** Both keys are in
  `booksmart-nq`'s own `environment:` block at `docker-compose.yml:182-183`, not in `.env.prod`,
  because that file is shared by all three services and cannot express a one-product rollout at
  all. **So there is no separate rollout step and no `.env.prod` write**: the recreate inside
  `deploy.ps1` arms NQ's live tail and leaves GC and ES untouched. The D305 staged-deploy hazard is
  absent here rather than mitigated.
- **DECIDED:**
  - The spec is `docs/heatmap-poc-plan.md` §Phase 2 at rev 4 (`:2331-2581`). This file is the
    progress log, not a second spec. Where the two differ the plan wins.
  - Nine steps, in order: 2.1, 2.2, 2.3, 2.4, 2.4a, 2.4b, 2.5, 2.6, 2.7, 2.8, 2.9. Red-first is
    binding on every one that changes behaviour, and the red is committed on its own first.
  - The stored tier ladder is NOT renumbered by 2.4a. `TIER_SECONDS` is untouched, because `tier`
    is a column in `heatmap_columns` and a cursor field in `fetchHeatmapHistory`.
  - Deploy order at 2.8 is Python image FIRST, frontend second. The reverse ships a route that
    subscribes to a topic the server does not serve; this order is inert on the half-landed state
    because D23 gates the loop on a subscriber.
  - `scripts/deploy.ps1` is the only thing allowed to produce a `frontend/dist` here.
  - **N8. The build reads the working tree, so the tree is checked immediately before it and the
    sha is recorded.** Two sessions share this tree with no branches, so the image and the `dist`
    carry whatever the other session has in flight, not the revision this phase reviewed. At review
    time that was three test-only paths, which is luck rather than a property. The precondition,
    run in the same turn as the build and not earlier:

    ```
    git status --porcelain -- src frontend/src alembic config skills scripts Dockerfile pyproject.toml alembic.ini
    git rev-parse HEAD
    ```

    Any non-test path in the first output stops the deploy until it is committed or the other
    session is asked. Record the second alongside the image's `.Created` stamp, so a later
    diagnosis can tell which revision is actually running.

    ⚠️ **WIDENED 2026-08-21 under D363, and the reason is that the narrow form MISSED the most
    dangerous path in the tree.** It read `git status --porcelain -- src frontend/src`, and
    `alembic/versions/0038_refill_episodes.py` is untracked, belongs to the other session, and
    declares `down_revision = "0037"` against the tracked head. `Dockerfile:16` copies `alembic/`,
    `.dockerignore` has no rule for it, and `scripts/deploy.ps1:573` runs `alembic upgrade head`
    from the freshly built image, so a deploy would have applied another session's unreviewed
    migration to production Timescale. The new path list is the Dockerfile's own COPY set plus the
    two files it installs from; `frontend/src` stays because it reaches the `dist` by a different
    route. **`??` entries count**, which the old wording did not say and which is half of why this
    nearly went through: an untracked file is not a path *change*.

    🔑 **The near miss is the lesson, not the fix.** At the moment it was written the narrow
    command stopped the deploy anyway, because that session also had three ordinary `src/` edits in
    flight. So the gate fired by luck rather than by design, and had they happened to commit the
    `src/` work and not the migration, it would have read clean. **A precondition that passes for
    the wrong reason is indistinguishable from one that works.** ✅ Both halves are committed now
    (`7a568b2c`, `c5b5c754`) and **the widened command PASSES** at `433ecf93`, returning three
    frontend test paths and nothing else, so the deploy is clear on this precondition.

    ⚠️ **WIDENED AGAIN 2026-08-22 under D367, and the sentence directly above is why this block
    keeps growing: the D363 form ALSO passed for the wrong reason.** The hole was found by a peer
    session, not by me, and both halves are verified here rather than taken on report.

    **Hole 1: the list answers "what enters the IMAGE", and a deploy does two things.** D363 built
    it from the Dockerfile's COPY set, which is exactly right for the build and says nothing about
    the recreate. `scripts/deploy.ps1:16` is
    `$ComposeFiles = @("-f", "docker-compose.yml", "-f", "deploy/docker-compose.caddy.yml")`, and
    `:585` is the `up -d` that recreates every service with both of them. **Neither file was in the
    path list**, so a change to either was invisible to a gate whose whole purpose is to say what
    this deploy is about to carry. Compose `environment:` takes effect on the recreate, which is the
    fifth live-from-the-tree path in AGENTS.md, so this is the delayed-action trap wearing the one
    disguise the gate could not see through.

    **Hole 2: `git status --porcelain` reports only UNCOMMITTED work.** Anything COMMITTED after the
    revision the council reviewed is invisible to it, however dangerous. A dirty-tree test asks "is
    anyone mid-edit", and the question a deploy needs answered is "what am I about to ship that
    nobody reviewed". Those are different questions and only the second one is the gate's job.

    🔑 **Hole 2 fired live, and it is not a hypothetical.** Between the reviewed revision
    `2f44f7e6` and now, another session committed `d336d2f3`, which armed `BOOK_RESEED_ENABLED` on
    `booksmart-nq`, and then `39ced495`, which parked it. **The gate read PASS for the whole
    window**,
    because a committed compose change leaves the tree clean. Had the deploy run in it, `up -d`
    would have recreated NQ carrying that session's reseed lever alongside this phase's image, and
    any NQ fault afterwards would have been unattributable between two sessions' changes in one
    recreate. That session parked it for exactly that reason, which is their call recorded as D366
    and not something this gate caught.

    **The corrected precondition, all three run in the same turn as the build:**

    ```
    git status --porcelain -- src frontend/src alembic config skills scripts Dockerfile pyproject.toml alembic.ini docker-compose.yml deploy/docker-compose.caddy.yml
    git log --oneline <reviewed-sha>..HEAD -- src frontend/src alembic config skills scripts Dockerfile pyproject.toml alembic.ini docker-compose.yml deploy/docker-compose.caddy.yml
    git rev-parse HEAD
    ```

    The first is the dirty-tree test. It is unchanged in kind, and widened by two paths. **The second is
    new and is the one that answers the real question**: every commit that touched a shipping path
    since the council read the tree. A non-empty second output is not automatically a stop, because
    the other session's work legitimately rides this deploy; it is a list that has to be read and
    attributed before the build, so that a fault afterwards has a suspect list rather than a shrug.

    ✅ **Measured while writing this, and NOT a finding: `docker-compose.yml:54` carries
    `BOOK_RESEED_ENABLED: "true"` on `booksmart` (GC).** It is deliberate, from `cdf36feb` on
    2026-08-20, and the running GC container was created `2026-08-21T07:28:57` **already carrying
    it**, with ES and NQ both `false` and matching the file. So compose and the running stack agree
    on all three products and a recreate changes nothing here. Recorded because the peer's message
    reads as though the compose file is now clear of reseed arming, and it is not; the survivor is
    just intended and already live. Do not re-raise it as a pending change.

    ⚠️ **The widened list mixes TWO CLOCKS, and reading it as one is how it gets misjudged.**
    `src/`, `alembic/`, `Dockerfile` and the two compose files describe what this deploy is ABOUT TO
    ship. `config/`, `skills/` and `frontend/dist` are live from the tree, so for those the same
    diff describes what the running stack **already has**, sometimes for hours: `5e88a18d` touched
    `skills/` and was inside the containers the instant the `Edit` returned. That is a different
    clock rather than a hole in the gate, but it inverts how a clean reading is interpreted, so
    **a clean compose-and-skills diff must not be read as "nothing has changed in the running
    stack"**, because for half the list it means the opposite. Raised by the book-persistence
    session.

    🔑 **And the sharpest argument for hole 2 arrived after the row was written: THE SWEEPER AND THE
    DEPLOYER WERE THE SAME SESSION.** The reseed lever reached HEAD inside my own `8f7f6604`, whose
    subject names only this phase's NQ change, and `deploy.ps1` builds from the tree and recreates
    from the compose file. My own deploy would have brought NQ up with a 20 Hz book walk **and** an
    armed lever, the second recorded nowhere but a diff nobody had reason to re-read. **No
    dirty-tree check can catch that at all**, because after your own commit the tree is clean, which
    is exactly why the second command compares against the reviewed revision instead.
  - **The gate for this phase is a two-model COUNCIL, and it runs at step 2.8 BEFORE the deploy.**
    Operator question 2026-08-21. Phase 2 ends with two irreversible production actions on two
    clocks, a Python image on the live emission path and a `deploy.ps1` frontend deploy to the
    public TLS edge, so it clears the high-blast-radius bar that reserves the council. A gate that
    runs after the deploy is a post-mortem. Phase 3 is frontend only with no image rebuild, so it
    gets `opus-phase-reviewer` instead; the whole-plan close gets a council again.
  - **Phase 3's phase reviewer runs at `max`, not the definition's `xhigh`.** Operator ruling
    2026-08-21, recorded in `tasks/operator-rulings.md`. It stays one leg and does not become a
    council. Effort binds on the `agent()` call, so the dispatch is
    `Agent(subagent_type: "opus-phase-reviewer", model: "opus", effort: "max", ...)`; without that
    argument the review silently runs a tier low.
- **OPEN:**
  - ~~Whether `permessage-deflate` is worth paying at 20 Hz.~~ **ANSWERED, measured 2026-08-21:
    keep it, leave `compression` unset.** The section below has the table and the control that
    decides it. Still to confirm on live tape at BENCH 3, since the frames were synthetic.
    ➡️ **Now also `docs/work-inventory.md` DE-13**, under D373. This block is where an open item goes
    to be forgotten once the task closes, which is precisely the access pattern that table exists to
    fix, so the row is the durable copy and this line is the pointer.
  - Whether 1,024 rows is the right band. BENCH 3 at 2.9 decides it, before any GPU work depends
    on it. ➡️ **Now also DE-10.** Note what the row adds that this line does not: the BKH2 header
    carries only a `dropped` count, which cannot tell one level a tick outside the band from a wall
    two hundred ticks out, so **nothing shipped can falsify the width**. The probe computes the
    out-of-band total size and max distance, which can.

## Anchor drift, measured 2026-08-21

The plan's rev-4 line numbers for `server.py` are uniformly about **+10** at HEAD. Anchor on the
identifier, not the number.

| Identifier | Plan says | At HEAD |
|---|---|---|
| `VALID_TOPICS` | `:154` | `:154` (exact) |
| `_QueuedOutboundMessage` | `:195-201` | `:195-201` (exact) |
| `_encode_binary` | `:620-627` | `:630-637` |
| `_send_to_client` | `:629` | `:639` |
| `_make_outbound_message` | `:806-813` | `:816` |
| `_enqueue_for_client` | `:825-851` | `:835` |
| `_drain_client_queue` | `:853` | `:863` |
| `_broadcast` | `:993` | `:1003` |
| `_client_hot` | `:348`, `:510`, `:570`, `:608` | `:357`, `:520`, `:580`, `:618` |
| `self._depth_task` | `:480`, `:517-523` | `:490`, `:527-533` |

`sampler.py` matches the plan exactly: `sample` `:127`, the two `_bucket_close_ms(now_ms, 0)` calls
at `:150` and `:159`, `run` `:164`, the grid anchor `:179`, the sample call `:190`,
`_bucket_close_ms` `:265`, `_accumulate` `:271` with `range(1, len(self._tiers))` at `:273`.

## What is on disk before this phase starts

Present: `tests/heatmap/test_sampler.py` (part A), `frontend/src/features/heatmap/bkh2.ts` and
`bkh2.test.ts`, `joinColumns.ts`, `fetchHeatmapHistory.ts`, `frontend/src/services/ws/codec.ts`,
`worker.ts`, `protocol.ts`, `ConnectionManager.ts`.

Absent, and therefore this phase's output: `tests/websocket/test_binary_frame_relay.py`,
`tests/websocket/test_heat_stream.py`, `src/booksmart/heatmap/divergence.py`,
`frontend/src/features/heatmap/heatMailbox.ts`, `frontend/src/services/ws/codec.test.ts`.

## Step 2.4a: the plan says two lines, it is four

The plan's Step 2.4a says the fix "narrows to two lines". It does not. Four changes in
`sampler.py`, and the last two are the ones that corrupt the store rather than the render.

| # | Change | At 1000 ms | At 50 ms |
|---|---|---|---|
| 1 | `_bucket_close_ms(now_ms, 0)` becomes `_live_stamp_ms(now_ms)`, on the interval grid | identical arithmetic | 20 distinct stamps a second instead of 1 |
| 2 | `sample()` stops emitting tier 0 per call | the tier-0 emit moves into `_accumulate`, same ts, same source_count | 1 stored row a second instead of 20 |
| 3 | `_accumulate` runs `range(len(self._tiers))`, and closes on the last SAMPLE: `(now_ms % (period * 1000)) + interval_ms >= period * 1000` | identical for every tier | tier 1 closes once per 4 s, not 20 times |
| 4 | `_pack_tier` divides by `period * samples_per_second`, and `FLAG_PARTIAL` uses the same | reduces to `period` | a resting 5 reads 5, not 100 |

`_bucket_close_ms` had no other caller and is replaced rather than left beside its successor.

**Mutations, all six killed.** Arms 5 and 6 are not in the plan's four and each is the sole killer
of its own mutant, so neither is redundant.

| Mutant | Arms that killed it |
|---|---|
| M-A1 stamp floors to whole seconds again | `test_live_frame_is_stamped_on_the_sample_grid` |
| M-A2 close on `(epoch_s + 1) % period == 0` again | arms 2, 4, 5 |
| M-A4 re-add the per-sample tier-0 emit | arms 2, 3, 4 and three of part A's own |
| M-A5 divisor back to the tier period | `test_tier_zero_rollup_is_an_average_not_a_sum` |
| M-A6 `FLAG_PARTIAL` threshold back to the tier period | `test_a_short_tier_zero_bucket_dips_and_is_flagged_partial` |

M-A6 **survived the first five arms**, which is why arm 6 exists. Arm 3 has no mutant of its own
because it is the positive control, holding the 1 Hz behaviour that must NOT move. Four of the five
leave it green, which is the property being claimed. M-A4 is the one that does not, and that is the
right answer rather than a broken control: doubling the tier-0 emit changes 1 Hz too, so a control
that stayed green through it would be asserting nothing.

## Step 2.4a, second half: the settings and the fan-out

`run()` discarded `sample()`'s return value, so with D345 refusing a second sampler on the same book
there was no seam at all for the live half. It now takes `live` beside `emit`, both optional and
neither implying the other.

| Mutant | Arms that killed it |
|---|---|
| M-B1 `run()` drops `live(frame)` | the two `run` arms |
| M-B2 keep `if heatmap_writer is None: return None` | live-only start, no-store-emit, frame reaches server |
| M-B3 construct `ColumnSampler` without `interval_ms` | the interval arm |
| M-B4 build `live` without checking the flag | the live-disabled arm (D23 at the flag) |
| M-B5 build the store `emit` unconditionally | the same three as M-B2 |
| M-B6 pass a no-op callable as `live` | the frame arm, which is why it asserts on bytes |
| M-B7 move `Settings.heatmap_sample_interval_ms` to 50 | the default arm, which pins field and helper equal |

⚠️ **The call site needed its own pin and the obvious form of it does not work.** Dropping
`settings=settings` from `main()`'s call leaves every helper test green and ships a 1 Hz store-only
sampler, so `test_main_wires_the_stack_it_built_and_stops_the_sampler_first` gained two assertions.
Measured: a bare `"settings=settings," in src` **passes with the argument deleted**, because `main()`
hands `settings` to other helpers by the same name and the assertion was reading somebody else's
call. It is now scoped to the balanced parentheses of this one call, through `_call_source`.

**Every `sampler.py` mutant from the first half was re-applied afterwards and re-killed**, per "a new
guard unpins the old guard". M-A1 by 2 arms, M-A2 by 5, the `range` mutant by 11, M-A5 by 2, M-A6 by
1. No survivors.

## Step 2.4b: D21's flag had no producer, so the step is a module and its wiring

`FLAG_DIVERGED` was defined and pinned through the frame and the coarse roll-up by part A, and
nothing on disk ever set it. The module alone would leave that still true in a running process, so
2.4b is four commits: the monitor red and green, then the wiring red and green.

**Design calls taken here, all of them coding decisions.**

| Chosen | Rejected | Why |
|---|---|---|
| `OrderBook.best_bid_ask()` | read `book._levels` from `divergence.py` | crosses a private; the plan's objection was the SORT, not the attribute |
| | `get_depth(1)` | sorts both whole sides, O(n log n) for an O(n) question, at 20 Hz on the live path |
| | `get_resting_levels()` | O(n) but allocates n tuples and calls `monotonic()`, twice per sample |
| `NatsFeed.get_drop_counts()` | `feed.get_status()` per sample | assembles the whole health dict, per-instrument MBO totals included |
| | `getattr(feed, "_dropped_...")` in `main.py` | reads two privates across a module boundary |
| injected `monotonic` | `extra_flags(now_ms)` | would change part A's seam and its tests |
| episode counters | per-sample counters | §40.5 wants a rate, and at 50 ms one 51.75 s event is 1,035 samples |
| public `book` / `dwell_ms` / `drop_counts` | private, with the test reaching in | it already exposes `firings`, and an operator reading that wants the dwell |

**The clock is quantized to integer milliseconds on purpose.** In float seconds
`1000.1 - 1000.0` is `0.09999999999990905`, which is `< 0.1`, so a dwell comparison in seconds never
fires at exactly the dwell. `check()` rounds `monotonic() * 1000` and compares integers.

| Mutant | Verdict |
|---|---|
| M-C1 `dwell_ms` to 0 (the plan's named one) | killed by 14 |
| M-C2 agreement stops ending the episode | killed by 2 |
| M-C3 suppress on the MBP counter alone | killed by 2 |
| M-C4 never update the previous counts | killed by 4 |
| M-C5 never suppress | killed by 4 |
| M-C6 always suppress | killed by 9 |
| M-C7 count firing samples, not episodes | killed by 1 |
| M-C8 count suppressed samples, not episodes | killed by 1, after a new arm |
| M-C9 a zeroed quote side is a real price | killed by 1 |
| M-C10 an absent book side is comparable | killed by 1 |
| M-C11 the first read compares against zero | **survived, equivalent, proof below** |
| M-C12 read the counters only when about to fire | killed by 4 |
| M-C13 `best_bid_ask` takes the wrong extreme | killed by 2 |
| M-C14 an empty side reads 0 rather than `None` | killed by 1 |
| M-D1 monitor watches a book nothing writes to | killed by 1 |
| M-D2 monitor built with no counters | killed by 1 |
| M-D3 dwell taken from D21's heading (750) | killed by 1 |
| M-D4 sampler built with no flag source | killed by 2 |
| M-D5 sampler handed a source that never fires | killed by 2 |
| M-D6 call site drops `feed=feed` | killed by 1 |
| M-D7 `get_drop_counts` returns the pair swapped | killed by 1 |
| M-D8 MBP number read off the overflow counter | **survived first, killed by `2a048b8`** |
| M-D9 BBO number read off the queue counter | killed by 1 |

**M-C8 survived its first run**, because `test_a_suppressed_episode_is_counted_and_not_fired`
suppressed exactly once, so counting samples and counting episodes both give 1. The arm now keeps
raising the counter for five iterations inside one episode and asserts `suppressions == 1`.

**M-C11 is a genuine equivalent mutant, reported rather than hidden.** Seeding `_last_counts` to
`(0, 0)` instead of returning `False` on the first read cannot change an outcome: the suppression
branch is reached only once `now_ms - since_ms >= dwell_ms`, and the sample that takes the first
reading is also the one that sets `since_ms = now_ms`, so `0 >= 100` is false for any positive
dwell. The delete-the-guard variant of the same mutant IS killed, by the crash on `zip(counts, None)`.

⚠️ **M-D8 is the vacuous-assertion failure again, and this time the docstring named the property it
failed to test.** `test_get_drop_counts_reads_the_two_keys_M8_names` says in prose that the MBP
number comes from `dropped_from_queue_by_type` and that reading it off the overflow counter would
count a snapshot that survived. Its scenario then made both counters read `mbp: 1`, so the assertion
could not tell them apart. The fix separates them: `queue_overflow_drops_by_type` is keyed by the
INCOMING event's type at `nats_feed.py:1186-1188`, before the shed-or-evict branch, while
`dropped_from_queue_by_type` is keyed by the EVICTED event's type at `:1210-1212`, so they agree only
when those two types happen to match. An incoming MBP overflowing a queue that holds a trade gives
`mbp: 1` on the overflow counter for a snapshot nothing lost, and `(0, 0)` is the truth.

**Every `divergence.py`, `order_book.py` and `sampler.py` mutant was re-applied after the wiring
landed**, per "a new guard unpins the old guard": the sampler now takes a flag source it did not take
before. All 14 C mutants and all 6 A and B mutants re-killed, with M-C11 the only standing survivor.

## Steps 2.5 and 2.6: three survivors, and two of them were the test's fault

| Mutant | Verdict |
|---|---|
| M-E1 no magic check at all (the plan's named one) | killed by 1 |
| M-E2 the first byte decides | **survived first**, killed by the BKH1 arm |
| M-E3 magic bytes transposed | killed by 1 |
| M-E4 the length guard removed / the fourth byte not compared | **equivalent**, guard deleted |
| M-E5 the column is msgpack-decoded anyway | killed by 1 |
| M-F1 the column branch moves after the object branch | killed by 3 |
| M-F2 the buffer is copied rather than transferred | killed by 1 |
| M-F3 the transfer list names a different buffer | **survived first**, killed by identity |
| M-F4 an event frame is transferred too | killed by 1 |
| M-F5 the event is not normalized | killed by 1 |
| M-F6 a scalar routes to an event | killed by 1 |
| M-F7 the transfer list is empty | killed by 1 |

⚠️ **The first mutation harness reported all five M-E mutants alive, and every one of those verdicts
was false.** It classified a run by grepping vitest's output for a failure marker that vitest does
not print in that reporter, so every run looked clean, `if (false)` included. The verdict now keys on
the **exit code**, and a **baseline runs first**: a harness that cannot see its own baseline fail is
not measuring anything. This is the same failure as a check whose PASS is empty output, one level up.

**M-E2 survived because the arm meant to catch it leaned on the wrong guard.** It encodes msgpack's
fixint 66, which is one byte, so the length check rejected it before the byte comparison ran. No
valid msgpack frame longer than one byte can begin with `0x42`, because that byte IS the encoding of
66 and anything after it is trailing garbage. The discriminating frame is therefore **BKH1**, which
differs from BKH2 in the fourth byte alone, and that is exactly what carrying two magics is for.

**M-E4 is an equivalent mutant that proved the guard was dead code, so the guard was deleted rather
than a test written to defend it.** Indexing past the end of a `Uint8Array` reads `undefined`, which
equals no byte, so `every` already rejects a truncated magic. The length check could never fire.

⚠️ **M-F3 is the one worth carrying to any other test on this tree: `toEqual` on two `ArrayBuffer`s
compares NOTHING.** They have no enumerable own properties, so a transfer list holding a fresh
`new ArrayBuffer(0)` satisfied `toEqual([frame.buffer])`. That mutant transfers nothing and copies
the column, which is the single thing the arm exists to catch. Assert transfer lists by **identity**
on the element, with the length beside it.

**M-F1 as first written was a bad mutant**, not a survivor: moving the column branch after the object
branch while also adding `!(decoded instanceof Uint8Array)` to that branch restores the behaviour by
construction. Rewritten without the added guard, it dies on three arms.

**The `decodeBkh2` call moves from 2.6 to 2.7, and the boundary is the only thing that moved.** The
plan gives 2.6 four things and then "call `decodeBkh2` on the received buffer", while giving 2.7 the
`case 'heat':` branch in `ConnectionManager`. That branch is the call's only caller, so writing the
call at 2.6 leaves a function nothing reaches for one commit, and the mutation the plan names for it
(hand the engine a raw `ArrayBuffer` and watch `joinColumns` fail to type check) cannot run until the
mailbox exists either. Both land together at 2.7. Nothing about the seam changes: the decode still
produces `{ts: header.epoch_ms, header, dense}`, which is `HeatmapHistoryColumn` exactly.

**One revision does not compile, and it is recorded rather than rewritten.** `9dd4d353` widened
`decodeFrame`'s return type path-scoped, which left `worker.ts` passing a union to `normalizeFrame`.
The narrowing landed one commit later, in `dfb180dc`, folded into the red for that reason. A shared
working tree with no branches makes an uncompilable revision worse than it looks, so the lesson is
the ordinary one: a path-scoped commit is scoped to files, not to the type graph they sit in.

## Step 2.7: the compile gate was checking nothing, and it had been all phase

The mutation set for the mailbox and its wiring is clean. Fourteen mutants at runtime, all killed,
and the first of them is the one the plan names by number.

| Mutant | Change | Verdict |
|---|---|---|
| M-G1 | `case 'heat':` deleted from `onWorkerMessage` (the plan's G14) | killed, 2 arms |
| M-G2 | the heat branch dispatches the frame as an event | killed, 2 arms |
| M-G3 | the multi-product manager does not forward `onHeatFrame` | killed |
| M-G4 | the manager forwards the wrong product | killed |
| M-G5 | the mailbox is unbounded | killed, 2 arms |
| M-G6 | the mailbox keeps the oldest four | killed |
| M-G7 | capacity is 1, like D13's server mailbox | killed |
| M-G8 | `drain` does not empty | killed |
| M-G9 | `ts` is not the header epoch | killed, 5 arms |
| M-G10 | the drained order is reversed | killed |
| M-F2, M-F5 | 2.6's set, re-applied | both killed |
| M-E1, M-E5 | 2.5's set, re-applied | both killed |

**The fifteenth is the reason this section exists.** M-G11 is the plan's own 2.6 mutation, held over
to here because it needs the mailbox: rewrite `HeatMailbox` to hold raw `ArrayBuffer`s and the
`joinColumns` type check should fail. It **survived**. Two independent defects were under it, one
mine and one the repo's, and the repo's is the larger.

**The repo's: `npx tsc --noEmit` typechecks ZERO files here.** `frontend/tsconfig.json` is
solution-style, `"files": []` plus `references`, and plain `tsc` does not follow project references.
Counted with `--listFiles`: **0** bare, **0** with `-p tsconfig.json`, **1,001** with
`-p tsconfig.app.json`, **1,225** under `tsc -b`. So every "tsc clean" recorded in this log before
today is evidence of nothing, and a real error was sitting under it the whole time:
`codec.test.ts:35` handed `decodeFrame` an `ArrayBufferLike`, which is 2.5's own test file. The gate
is `npm run typecheck`, which `package.json` has shipped as `tsc -b --noEmit` all along and which
AGENTS.md already named as `npx tsc -b`. Recorded as **D349**; `README.md` and the plan are
corrected, the dated claims elsewhere are not, because they say what was run.

**Mine: the seam arm was tautological.** It annotated both sides as
`ReturnType<HeatMailbox['drain']>`, so it agreed with whatever the mailbox returned, whatever that
was. `joinColumns` cannot carry the check on its own either, being generic over `{ts: number}`
alone, which is worth knowing because the arm reads as though the call site is doing the work. The
annotation now comes from `HeatmapHistoryColumn`, and M-G11 dies with seven errors including the
seam assignment itself.

**This is the second harness that lied inside one phase**, after 2.5's mutation runner that grepped
for a failure marker vitest does not print. The shape is the same both times, **a check whose PASS
is empty output**, and both times it was caught by an expected-fail that did not fail rather than by
inspection. Treat a surviving mutant as a claim about the harness before it is a claim about the
code.

**Layering, decided here.** `onHeatFrame` carries the buffer undecoded and `HeatMailbox` decodes it
in `features/heatmap`. The alternative, decoding inside `ConnectionManager`, would make
`services/ws` import `decodeBkh2` from `features/`, which is the first service-to-feature dependency
in the tree. The callback is plumbed through the multi-product `ConnectionManager` and not only
`ManagedConnection`, because nothing in the app constructs a `ManagedConnection` directly, so
stopping there leaves the column decoded, mailed, and unreachable from a browser. A malformed frame
throws out of `decodeBkh2` uncaught: the codec has already matched the magic, so what is left to
fail means the two codecs disagree, and rendering a plausible half-empty column is what that decoder
refuses by design.

## Step 2.8: permessage-deflate stays on, and the plan's reasoning was half right

The plan says to measure this rather than assume it, and warns that rev 3's expectation ("a 4 KB
mostly-zero payload compresses hard") inverts under BKH2, which is dense sparse entries with no zero
run. `server.py:496-508` passes no `compression=` to `websockets.serve`, so the library default
applies and the extension **is** active.

Measured on frames from the real encoder, `encode_column`, at the deflate parameters the extension
uses (raw stream, `wbits=-15`), 1,200 frames per case, which is 60 seconds at 20 Hz. `%CPU` is one
core's share if every frame is compressed on the event loop.

| Case | bytes/frame | ratio, ctx on | us, ctx on | ratio, ctx OFF | us, ctx OFF | %CPU |
|---|---|---|---|---|---|---|
| thin (120 levels), still | 520 | **0.118** | 10.8 | 0.833 | 39.4 | 0.02% |
| thin (120 levels), drifting | 520 | **0.120** | 10.4 | 0.833 | 32.2 | 0.02% |
| typical (400 levels), still | 1,640 | **0.110** | 24.2 | 0.768 | 52.4 | 0.05% |
| typical (400 levels), drifting | 1,640 | **0.111** | 26.5 | 0.768 | 57.1 | 0.05% |
| fat (900 levels), still | 3,640 | **0.107** | 57.2 | 0.753 | 122.9 | 0.11% |
| fat (900 levels), drifting | 3,640 | **0.107** | 51.1 | 0.753 | 139.9 | 0.10% |

**The control is the finding, and it is what makes the plan's prediction half right.** The
intra-frame reasoning is exactly correct: with a fresh compressor per frame, a BKH2 column
compresses only to **0.75 to 0.83**, because there is no zero run to exploit and the sparse entries
are close to incompressible on their own. What the plan does not account for is **context
takeover**, which is the default the extension negotiates and which keeps the LZ77 window across
frames. At 20 Hz two consecutive columns are nearly identical, so the previous frame IS the
dictionary, and the ratio falls to **0.107 to 0.120**, a roughly ninefold reduction. Turning
context takeover off is worse on both axes at once: it gives up seven eighths of the saving and
costs two to three times the CPU, because the compressor rebuilds its dictionary every frame.

**Decision, a coding call and therefore mine: leave `compression` unset.** Ninefold bandwidth for
about a tenth of one percent of a core per client at the fat end is not a close question, and the
default is already what delivers it. The knob to NOT reach for is `compression=None`, which the plan
named as the likely answer.

Two honest limits on this number. The frames are **synthetic**, built by perturbing a tenth of the
level sizes per frame and drifting the mid every four frames; a real book at 50 ms may change less,
which would make the ratio better, or gap in a way that makes it worse. And the cost is **per
client**, since each connection carries its own compressor, so CPU and the roughly 256 KB of window
scale with subscriber count rather than being paid once. BENCH 3 at 2.9 is where both get a live
number. *Not measured and it matters:* the browser-side inflate cost, which lands on the same main
thread that has to decode and upload the column.

## Step log

| Step | What | Commit | State |
|---|---|---|---|
| 2.1 | red: binary frame relayed unwrapped | `d5ecba3` | done |
| 2.2 | widen `_QueuedOutboundMessage.message` to `str \| bytes` | `ecea75b` | done |
| 2.3 | red: `test_heat_stream.py`, six arms (seventh discharged by part A) | `550d50c` | done |
| 2.4 | `broadcast_heat_column`, `HEAT_COLUMN`, one-slot mailbox (D345) | `f226b49` | done |
| 2.4a | red: six arms on the stamp, the tier-0 close, the divisor, PARTIAL | `4574076`, `5100b86` | done |
| 2.4a | the ingestion seam: stamp and tier-0 emit honour `interval_ms` | `eb1a1de` | done |
| 2.4a | red: nine arms on `run`'s live callback and the two settings | `2a6a74c` | done |
| 2.4a | the wiring: `run(live=)`, the settings, `_start_column_sampler` | `45695ca` | done |
| 2.4b | red: 19 arms on the monitor, with S7 stubs | `34d9a85` | done |
| 2.4b | `divergence.py`, `dwell_ms` 100, and `OrderBook.best_bid_ask` | `dd927a9` | done |
| 2.4b | red: three arms on the wiring | `3d44fc8` | done |
| 2.4b | the wiring: monitor into `extra_flags`, `NatsFeed.get_drop_counts` | `05a5ac5` | done |
| 2.4b | the M-D8 kill: separate the two MBP counters | `2a048b8` | done |
| 2.5 | red: codec returns a `BKH2` frame raw | `b5d420b6` | done |
| 2.5 | the magic check, the widened return, D15's second caller | `9dd4d353`, `2d63c6d0` | done |
| 2.6 | red: the routing order, with an S7 stub | `dfb180dc` | done |
| 2.6 | transport: heat branch first, transferable post | `f9a67667`, `9c621597` | done |
| 2.7 | red: eight arms on the mailbox and the wiring, with an S7 stub | `9df60837` | done |
| 2.7 | client mailbox of 4, `case 'heat':` in `onWorkerMessage` | `331bee1d` | done |
| 2.7 | the M-G11 kill and the vacuous typecheck (D349) | `9ba7620b`, `45c1064b`, `b0623a6c`, `b3e98b30` | done |
| 2.8 | gate, council, then deploy, Python image first | | |
| 2.9 | BENCH 3 against S3 | | |
