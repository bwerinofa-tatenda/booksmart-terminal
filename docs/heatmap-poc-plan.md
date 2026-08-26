# Heatmap POC build plan, rev 4

Rev 1 was produced by the plan phase on 2026-08-12 (Opus 5 at max) against `docs/heatmap-feasibility.md`
and `docs/heatmap-architecture-decisions.md`. It went to a two-model council and came back **REJECT**
with five blockers; the review is `docs/heatmap-poc-plan-council-review.md` and it stands unedited.

Rev 2 answered that council. It then went to two gates of its own on 2026-08-13, and **both are on
disk unedited**:

| Gate | Agent | Verdict | Findings |
|---|---|---|---|
| `docs/heatmap-poc-plan-gate-design-completeness.md` | `opus-planner` | READY WITH GAPS | 14, **renumbered G1 to G14 here** |
| `docs/heatmap-poc-plan-council-2-review.md` | `opus-reviewer`, two-model council | **REJECT** | 20: B1-B5, M1-M8, 7 minors |

Neither gate was written to a file when it was produced. Both existed only in a context window for a
day and were recovered from the session transcript on 2026-08-14. That failure, and the standing rule
that now prevents it, are in `tasks/lessons.md` and `AGENTS.md`.

**The design gate's findings are renumbered `G1` to `G14` in this document, and only in this document.**
The gate numbered them F1 to F14, and the feasibility study already uses F-numbers for its own open
questions, five of which collide outright: its F3 is the MBP-first ruling, F8 the build-order argument,
F10 the drop-and-coalesce rule, F12 the host surface, F14 the Python MBO removal. Rev 2 carried both
meanings with no marker, so "F10" appeared twice within twenty lines meaning two different things and
"F14" appeared twenty-two times meaning both. `Gn` here maps one-to-one onto `Fn` in
`docs/heatmap-poc-plan-gate-design-completeness.md`, which stays unedited as the artifact. A bare `Fn`
anywhere below is the feasibility study's.

Rev 3 is this document, written 2026-08-14 against both gates.

**One measurement reorganises rev 3, and it is not in either gate.** §53 of the feasibility study,
measured after both gates ran, found that the bridge's market-data **unsubscribe has never worked**:
it omitted `update_bits`, Rithmic rejected every one with `rp_code 1010`, and nothing reconciled the
rejection. §46.3's "a re-subscribe returns no snapshot" was therefore measured through a *failed*
unsubscribe, so what it actually measured was a duplicate subscribe on a subscription Rithmic still
held. §46.3's own evidence says so in passing: "deltas resume because they are broadcast to a stream
Rithmic still considers live."

That single fact sits underneath four of the council's items. **B2** (the book can never return to
`SEEDED`), **B3** (`SUSPECT` can never clear), **M6** (operator decision 4 weighs a cost against a
benefit measured at zero) and **M1**'s self-healing all rest on "no re-seed lever exists". The lever
may exist and be one field away. The fix is committed (`cef154e`, with `c935b0b` behind it) and is
**deploying now**; it was not live when either gate ran, and it is not live as this rev is written.

Rev 3 therefore does not assume the lever works. It adds **Step 0.2a**, the one measurement that
settles it, ahead of everything that depends on it, and rules each affected decision in a form that
is correct either way with the branch stated.

**The after-the-council delta is §45 through §57.** §47 is rev 2's rewrite, reconciled by
construction. §48 corroborates §34 and moves nothing. **§48.1 does move something and rev 2 missed
it**: it closes the host-side NATS path that three of rev 2's steps assumed (G1). §49 and §50 are
F16, whose *doctrine* surfaces do not overlap this plan but whose *file* footprint does, through
`dynamics.py`, which Step 0.7 edits (G9, G5). §53 through §56 are the bridge unsubscribe defect, its
fix, and the pre-send state defect found alongside it. §57 is the gate-report recovery.

**Rev 4 is this document, written 2026-08-20 against the operator ruling of the same day.** It un-parks
the plan. The PARK note of 2026-08-15 said rev 3 would be superseded by "a rev 4, triggered by A5
landing"; A5 has landed, and the ruling answers the one question that note left open.

**Status: NOT approved as a whole and NOT started.** Rev 1 and rev 2 were both REJECTed. Rev 3 answered
rev 2's rejection and was never reviewed by anyone. Rev 4 answers an operator ruling rather than a gate,
so the phases it changes are ruled rather than reviewed, and the phases it does not change carry
whatever standing rev 3 gave them.

---

## STATUS

- **STATUS:** rev 4 written. **Steps 0.0 and 0.3 through 0.7 done, so F14 is complete**, **Step
  0.12 has passed on all four gates**, and **0.11a is BUILT**. The Python book is MBP-only end to end,
  nothing downstream of it still counts MBO, and as of `b4e7e2e` the bridge no longer asks Rithmic
  for it either. **The Phase 0 council has RUN and its remediation is applied**; the report
  is `docs/heatmap-poc-phase-0-gate.md` and every fix that was mine to take is committed. What is
  was left in Phase 0 was **0.13 the deploy**. ✅ **0.13 IS DONE AND PHASE 0 IS CLOSED.** The bridge
  half ran alone at 05:28:57Z; the product half ran at **07:27:36Z to 07:31:44Z on 2026-08-21**,
  image built 07:28:43Z, all products recreated 07:28:56Z, and it is verified below.
- **LAST UPDATED:** 2026-08-21 07:32Z, after the product deploy. ✅ **Nothing is left in Phase 0.**
  The three `trader_expert.md` lines moved off this list at `84ff070` (**D312**), **0.11a** at
  `b4e7e2e` (**D316**), the council's out-of-scope `:292` finding at `df9d8a7` (**D337**), and
  **0.13** here. Read that as its members rather than as a count, because a remembered "nothing
  left" is exactly what the council refuted here.

  **0.13 verified after the recreate, and the first row is the whole of F14:**

  | check | before | after |
  |---|---|---|
  | `rithmic.subscribe_depth_by_order` | 3, one per instrument | **0** |
  | `rithmic.subscribe_market_data` | 3 | 3, unchanged |
  | `rithmic.connected` | 1 | 1 |
  | `"mbo"` in the deployed `nats_feed.py` | 4 | **2**, matching the tree, both decode-path literals at `:1226` and `:1240` |
  | `Exception` in 600 bridge lines | 0 | 0 |
  | containers | 8 up | 8 up, bridge healthy |
  | `dist` / `dist.rollback` | 08-20 build / 08-20 08:17 | **07:28:26Z / 2026-08-20 12:24:57Z**, correctly paired |

  ⚠️ **Six `error` matches in the bridge log are FALSE POSITIVES and are recorded so the next reader
  does not re-open them.** All six are `rithmic.history_replay_finished` at `"level":"info"`, for
  `GCZ6`, `ESU6` and `NQU6`, three `complete` and three `empty`; the substring matches a field name.
  The seeding replay ran normally on all three products after the recreate.

  ❌ **One prediction in the previous revision of this block was WRONG and is corrected rather than
  quietly dropped.** It said the 07:11Z job "will leave the bridge alone", on a `up -d --dry-run`
  taken at 05:39Z that reported the bridge `Running`. **The bridge WAS recreated, at 07:28:56Z.**
  The dry-run was honest about the state it was taken in and could not see past it: `deploy.ps1:511`
  runs `build` with **no service list**, so every service including `rithmic-bridge` gets a fresh
  image, and `up -d` then recreates whatever the image id moved under. **A dry-run predicts the next
  command, not the next command after a build.** What the bridge-alone deploy actually bought is
  unchanged and is not this: it was a clean attributable measurement at 05:28Z, which is what caught
  `subscribe_depth_by_order` at 3 and told us F14 was half-shipped rather than broken.
- **DONE:**
  - Rev 3 written 2026-08-14 against two gates, both on disk unedited.
  - PARKED 2026-08-15 pending A5.
  - **Part A of `tasks/book-persistence-plan.md` landed and took Phase 1's whole scope with it**, plus
    three frontend rows this plan never asked for. Read off disk rather than remembered:
    `src/booksmart/heatmap/{column,sampler,repository}.py`,
    `frontend/src/features/heatmap/{bkh2,fetchHeatmapHistory,joinColumns}.ts` with tests, and the
    `get_heatmap_columns` action wired at `src/booksmart/websocket/server.py:1394-1397`.
  - Operator ruling 2026-08-20 answering R1's *when* half. `tasks/operator-rulings.md`, `5912e64`.
  - Rev 4 written. `cf56fc2`.
  - **Step 0.0, both halves.** Baseline `6099 passed, 27 skipped in 490.37s, exit 0` and ruff
    `All checks passed!` at `cf56fc2`, on a tree with no dirty Python. Eleven citations re-verified and
    the six that moved corrected in place; three more found naming the **wrong file** and corrected;
    Step 0.2's verify criterion re-pointed from the superseded 750 ms to the ruled 100 ms.
  - **Phase 0 measured against disk** before building it, `8670179`: the seeding half is built and F14
    was entirely unbuilt, which the step list did not say.
  - **F14 complete, three commits, red before green each time.**
    - `7b05242` Step 0.3, the red test alone.
    - `ed68d9e` Steps 0.4 and 0.5. Four `"mbo"` sites out of `nats_feed.py`; the two decode-path
      literals stay. Rev 4 named one broken assertion in the integration file and there were five:
      the other four are `subscribe.call_count == 4`, now 3.
    - `ecbc90d` Steps 0.6 and 0.6a red, then `b9cba68` Step 0.7 green. The prompt line, the
      `get_summary` emitter, the `sample_count` repoint, and the three contract keys with the TS type
      and both mock producers. Nine mutations across the three commits, all killed.
  - **Step 0.12 PASSED, all four gates.** `6101 passed, 27 skipped, 12510 warnings in 518.26s`,
    exit 0, run at HEAD `0182971` on a tree with no dirty Python. That is the number the arithmetic
    predicted before the run, so the claim under test held: `7b05242` +1, `ecbc90d` +2, `b9cba68` -1
    against the `cf56fc2` baseline of `6099 passed, 27 skipped`. `python -m ruff check src scripts
    tests` returns `All checks passed!`. The frontend half is green too, and it matters here because
    `b9cba68` edited four frontend files: `npx tsc --noEmit` returns silent, and `npx vitest run`
    returns `138 passed (138)` files and `1549 passed (1549)` tests in 108.53s, exit 0.
  - **Operator ruling 2026-08-20, later: Codex is back and is the council's second leg again.**
    `tasks/operator-rulings.md`, `28ac97b`. It lapses the 2026-08-16 Fable substitution, which
    carried its own expiry condition.
  - **The Phase 0 council RAN and its report is on disk.** `docs/heatmap-poc-phase-0-gate.md`,
    un-ignored at `.gitignore:128`, written at `8f7d3c7`; the Codex leg's raw output is captured
    verbatim beside it at `docs/heatmap-poc-phase-0-gate-codex-leg.md` (`ac15ff0`) with its dispatch
    command and session id. A real two-model council, Opus 5 at `max` plus Codex `gpt-5.6-sol` at
    `xhigh`, launched together so blindness is a property of the dispatch. Both legs returned: 18 and
    12 raw findings, 12 verified, and eight of the twelve came from one leg alone. Its line citations
    resolve against `28ac97b`, so quote them with `git show 28ac97b:<path>` rather than by opening
    the working copy, which has moved. **It did not pass under D252**, so the remediation below is
    the response to it rather than an improvement on it.
  - **The remediation is DONE, seven commits, red before green on the behaviour change.**
    - `540be22` the red arm alone, then `1d25e7f`: `sample_count` removed from the live marker rather
      than repointed, which closes the duplicate and gives the persisted column a NULL boundary.
      **D311.** Carries the `_window_mbo_counts` orphan removal.
    - `1f43cae` the `NatsFeed` class docstring, which still named `rithmic.mbo` as a subscribed
      subject.
    - `b66d131` deletes `test_f15_markers_omit_mbo_line_when_absent`, which F14 made unable to fail.
    - `2a051f1` the `COPY scripts/ scripts/` the plan promises at `:1538` and `:1553` and the
      `Dockerfile` never had. This was the Codex finding that refuted "no unblocked build work left".
      It carries a second, unrelated hole found on the way in: `.dockerignore`'s bare `.env` line
      matched only that exact name, so `.env.prod` and its `.bak` backups were in the build context.
    - `1d1b99f` this document, which the council found carried four false claims about its own state.
    - `85079fd` closes `docs/heatmap-poc-phase-0-gate.md`: the eight findings that were coding
      decisions mapped to the commits above, the six-mutation table, and the two items that are not
      coding decisions written out unapplied. The mutations ran in a **detached worktree**, so the
      shared tree was never red while the other session was mid-edit.
  - **Step 0.11a BUILT, four commits, red before green.** Authorised by the operator ruling of
    2026-08-20 that closes `OPEN` 3 below; the calls are **D316** and the progress log is
    `tasks/heatmap-0-11a-2026-08-20.md`.
    - Baseline first, so the STOP condition on a pre-existing failure is cleared: `Failed: 0,
      Passed: 238` at `f63d05b`.
    - `03d9db2` the API surface added **inert**, still 238/238. Deliberate: in a statically typed
      language a test cannot fail on a value it cannot compile against, so red-before-green splits
      into three commits here rather than two.
    - `7ff4db4` then `ad9c532`, the eight arms committed alone in the red state. **7 failed, 239
      passed.**
      The control `Roll_WithMboInDataTypes_StillSubscribesDepthByOrder` passed in the red state,
      which is what makes the three orphan arms mean anything.
    - `b4e7e2e` green, **246 passed, 0 failed**. The connect loop's `SubscribeDepthByOrder` deleted
      outright and `roll` gated to match `subscribe`; `[Key(25)] ConnectionGeneration` on
      `NormalizedTick`, advanced after the login rather than on socket open, and stamped in
      `NatsPublisher.EnqueueTick`, the one point every published tick passes through.
    - **Five mutations, all killed, all eight arms load-bearing.** Table in the progress log. The
      one result worth carrying: `EveryPublishPath_StampsTheGeneration` survives the
      increment-removed mutant, because the stamp is still copied faithfully and the assertion reads
      `0 == 0`. It dies to the stamp-removed one. That separation is the design, not a hole.
- **NEXT:** ✅ **0.13's BRIDGE HALF IS DONE, 2026-08-21 05:28:57Z, and it resolves the ordering
  collision the rest of this field argues about.** The operator authorised deploying the bridge from
  this session rather than editing a job it cannot reach. Built alone, recreated alone in 3.8 s, with
  nats, timescaledb, watchdog, caddy, and all three products untouched; afterwards **0 restarts,
  healthy, 0 errors, `rithmic.connected` once and `rithmic.subscribe_market_data` three times**, and
  a full `up -d --dry-run` reports the bridge `Running`, which is what says the 07:11Z job will not
  recreate it. Preconditions and the full record: `tasks/heatmap-0-11a-2026-08-20.md`.
  🔑 **It paid for itself immediately, and this is the reason 0.13 wants the bridge alone rather than
  a stylistic preference.** `rithmic.subscribe_depth_by_order` came back **3 where the deploy note
  predicted 0**, and because nothing else had moved the cause was readable in one pass: F14 ships in
  two images, and the running product image was built 2h10m BEFORE `ed68d9e` stopped the products
  asking, so all three still send `mbo` and the `subscribe` gate correctly honours it. Not a fault.
  Had the bridge shipped with the products, that same 3 would have surfaced with everything moving at
  once. `docs/deploy-notes.md` is corrected: zero is the expected value only on the far side of the
  PRODUCT deploy, and the genuine fault signature is a subscription with no matching command.
  ▶ **What remains of 0.13 is the PRODUCT half only**, on that job, in the paragraphs below. Read
  them as history for the bridge and as live for the products.

  **Step 0.13, the deploy, and it is now SCHEDULED rather than held.** Both memory
  preconditions cleared on their own between 16:05Z and 17:33Z, measured by the other session at
  `0f13658`: available memory 610 MB to 1,731 MB and commit charge 89% to 71.8%, about 6.8 GB
  released against a lever that was only worth 1.5 GB. **So `OPEN` 1's remaining condition is the
  hour, and the hour is booked.**

  🔑 **Read this next part carefully, because 0.13 is going to be run by a session that is not
  working on this plan.** `tasks/apply-d289-d291-2026-08-20.md:133-155` records a cron one-shot, job
  **`a91b624f`**, firing at **07:11Z on 2026-08-21**, whose prompt re-measures three preconditions,
  applies the D289 rungs, disables `BookSmartDockerAutoHeal` in a `finally`, and runs
  `scripts/deploy.ps1`. That build carries **every F14 commit in this plan**, because they are on
  `main` and in this tree, so it IS Step 0.13 whether or not it is labelled as one. Its hour also
  satisfies 0.13's own second condition, since 07:11Z is 03:11 ET and nowhere near GC RTH. ⚠️ **The
  job is in that session's memory only.** If it dies before firing, nothing runs and nothing says
  so, and 0.13 goes back to being unscheduled work this plan owns.

  ⚠️ **The id moved on 2026-08-20 in `839ea95`, committed 19:48Z, and the earlier one is DELETED, so
  a `CronDelete` on it fails as an unknown id rather than as a job already gone.** This plan named
  `b6625c32` until `7fe74b3`; the chain is `96188b14` then `b6625c32` then `a91b624f`, recorded by
  the other session at `839ea95`. 🔑 **The reason it moved is the fact that decides everything below: a session-only
  cron job holds a FROZEN COPY of its prompt.** Writing a new precondition into the task file does
  not reach a job that is already scheduled, so that session had to delete and recreate to carry a
  DNS check in. The same is true of the ordering below. **Nothing written to any file reaches
  `a91b624f`**, and the only two channels that reach the runner at all are the `deploy.ps1` console,
  which the `docs/deploy-notes.md` bullet already uses, and another delete-and-recreate, which only
  the session holding the job can do.

  🛑 **And 0.11a landing on `main` has put that job in conflict with 0.13's ordering, which is the
  one thing on this list that is not mine to resolve.** `:2011-2015` and `:2594-2600` require the
  bridge recreated **first and alone**, with `rithmic.status` watched to `connected=true`, before any
  product container is touched, so a bridge fault is read against an otherwise unchanged stack.
  `scripts/deploy.ps1` takes **no service list** at either `:511` (`build`) or `:585` (`up -d`). Both
  facts were true before; what changed at `b4e7e2e` is that there is now a bridge change in the tree
  for them to collide over, and `a91b624f` will ship it together with all three products in one
  motion. The job lives in the other session's memory, so this session can neither read it nor
  cancel it. **The mitigation that was mine is done**: `docs/deploy-notes.md` carries a `BEFORE`
  bullet with the two-command bridge-first sequence, and `deploy.ps1` prints it through
  `Show-DeployNotes` before it builds anything, verified by running the parser over the file. That
  makes the ordering *visible* at deploy time; it does not make it *happen*, because nobody is awake
  at 07:11Z to read it.

  **My recommendation, and per D298 it stays mine after it is taken: have the other session
  re-dispatch the job once more with the bridge-first sequence prepended to its prompt.** It keeps
  the booked hour, keeps its three preconditions, and needs no one awake. The two commands are in the
  `docs/deploy-notes.md` bullet; the `rithmic.status` watch has to run inside the compose network,
  because NATS is not reachable on `localhost:4222` from this host (**D279**). Ranked against the
  alternatives: *let the combined deploy run* is second and is survivable rather than good, because
  `deploy.ps1`'s health gate does watch `rithmic-bridge` by name and auto-rolls the whole stack back
  on a crash-loop (`:593-616`); *cancel the job* is third, since it trades a diagnosability
  problem for an unscheduled deploy and three other riders lose their window with it. **Not mine to
  take** only because the job is in another session's memory, which this one can neither read nor
  cancel.

  ⏳ **Checked again at 21:05Z on 2026-08-20, roughly ten hours out, and the collision is
  UNCHANGED.** The job *was* re-dispatched in that interval, in `839ea95` at 19:48Z, but for the DNS
  precondition and not for this: the new prompt runs `scripts/deploy.ps1` bare, as its predecessor
  did.
  The operator has not answered. ~~So the recommendation above still stands and still needs one of two
  people~~, and the state to report is that a re-dispatch has already been proved cheap and has already
  happened once tonight, which strengthens it rather than weakening it.

  ✅ **CLOSED 2026-08-24 by events, and the recommendation needs nobody now. The whole block above,
  from the cron id through the ordering collision, is history rather than an open item.** `a91b624f`
  fired on 2026-08-21, and `74eb7e2f` then recreated all five containers together at 09:48Z on
  2026-08-22. So the combined deploy happened, twice over, and **the ordering property is spent
  exactly as this block predicted**. 📊 **What it cost is the half that could not be known when this
  was written, and the answer is nothing.** Measured against this block's own stated check, which is
  ticks flowing rather than a green container:

  - **Trade path**: `public.trades` with `source='live'` since the 2026-08-23 22:00Z reopen holds
    ES 6,365, GC 3,476, and NQ 6,725 rows, newest within seconds of the query.
  - **Book path**: `public.liquidity_dynamics` newest row is seconds old on the same query.
    ⚠️ **Do NOT use `mbp_snapshots` for this check.** It is a frozen archive whose newest row is
    2026-07-08 and which holds 2,045 rows in total, so a zero there is not evidence about the book
    feed and would read as a dark book on a healthy stack.
  - **Step 0.11a's own result on live**: `bridge.mbo_count` reads **0 on every one of 11,765
    samples** since the recreate, which is the outcome form of D316's "zero
    `subscribe_depth_by_order`". `bridge.connected` reaches 1 on both days.

  📊 **One more zero measured here so it is not later read as a fault: `heatmap_columns` holds 0
  rows, and that is the CONFIGURED state rather than a broken writer.** `HEATMAP_STORE_ENABLED` is
  `false` on both the GC and the NQ container, and NQ additionally carries
  `HEATMAP_LIVE_ENABLED=true` with `HEATMAP_SAMPLE_INTERVAL_MS=50`, which is the POC configuration
  from D345: one sampler, live tail only, NQ only, store off. An empty store table is what that
  setting means.

  ⚠️ **What the health gate does NOT cover, which is why the ordering is worth the message.** It
  detects a crash-loop. A bridge that starts, stays up, and subscribes to nothing looks identical to
  a healthy one from outside, and that is the failure mode this change could plausibly have: the
  post-login block was extracted into `RithmicConnection.BeginSessionAsync`, whose sole production
  call site is `:113`. Nothing pins that call, because reaching `RunAsync` needs a real socket and a
  real login. The extraction did not *lower* coverage here, it raised it, since the inline block was
  equally unpinned and was not testable at all; but it does mean the post-deploy check is **ticks
  flowing on `rithmic.trade` and `rithmic.mbp`**, not a green container.

  ✅ **The three `trader_expert.md` lines are DONE, at `84ff070`, and that reverses what this bullet
  used to say.** It required them to ship WITH the deploy and not before, which was right while the
  deploy was a window a person would be standing in. It is not one any more, and nobody is awake at
  07:11Z to make the edit.

  ⚠️ **The first attempt at it, `2c5339e`, deleted the bullet and was wrong; read `84ff070` and
  D312 rather than this paragraph's earlier form.** I checked for a remaining referent in the TREE,
  where F14 has already removed the render, when the question on a live bind mount is what the
  **deployed** image does. It still renders `- MBO events (last interval)` at
  `prompt_builder.py:1671-1675`, under a guard that reads a dict which always carries three keys and
  is therefore truthy at zero. The golden SIGNAL_SYS hash in
  `tests/ai/test_prod_orchestrator_unchanged.py` caught it. **The bullet is now conditional**, which
  removes the ordering problem rather than answering it: *"If any MBO action or event count
  appears"* is true under the deployed image and true after the rebuild, and the caveat it carries
  is preserved word for word. **D312** carries the measurement.

  0.12's frontend half is `npx tsc --noEmit` then `npx vitest run` (**never `npm run test`**, which is
  watch mode, and **never `npm run build`**, which writes the live caddy mount). Both were re-run after
  the council fixes and are clean.

  **0.13 is a session call rather than an operator one:** `scripts/deploy.ps1` was un-blocked by
  operator ruling 2026-08-16 and it already orders build, migrate, recreate correctly.

  ⚠️ **Do not go looking for Step 0.8 as the next build.** The measured box below says 0.8 through 0.11
  are already built bar one arm, and that arm plus 0.11's fourth trigger are the same blocked thing.
  **Step 0.2 and Step 0.2a remain operator calls and are not on this path.** 0.2a touches a live venue
  on GC (a 0.6 s to 23.6 s dark window) and 0.2 is a 600 s passive probe run inside the container.
  0.2a's "no snapshot" branch is a STOP that gates **Phase 3**, not Phase 0, and 0.2's result can only
  move D21's threshold, which Phase 2 reads and Phase 0 does not.

  ⚠️ **After 0.13, Phase 0 does NOT close.** Corrected by the Phase 0 council 2026-08-20; the sentence
  here used to read *"After 0.13, Phase 0 closes and Phase 2 is the next phase with build work"*, and
  the plan body never said that. **Step 0.11a is inside Phase 0**, it is the C# half of the same MBO
  removal (`:1560`, `:2550`), and the council found it unbuilt. ✅ **It is built now, at `b4e7e2e`**,
  which changes what 0.13 has to *carry* rather than what it closes: the deploy now ships the Python
  half and the C# half in one image, and that is exactly why the ordering warning above matters.
  Phase 2's Step 2.4a is the next place with *unblocked* build work, which is a different claim and
  is the one that was meant.
- **DECIDED:** the four operator rulings of 2026-08-14; the R1 *when* answer of 2026-08-20; **D25** in
  §0.5 below, the wire-format ruling, which is mine and is the coding half of the seam fix; **not to
  gate rev 4** (see below); and **D311**, removing `sample_count` from the live marker rather than
  repointing it, which reverses my own call of the same day and is the council's strongest finding.
  A resume does not re-argue any of these.
- **OPEN:** three things, and **two of them are now closed**. Both are kept in place rather than
  ticked away: the second because three of the four sentences it carried were wrong and the
  corrections are worth more than the tick, the third because what replaced it is a different
  operator question, on ordering rather than on scope.
  1. **Step 0.13, the deploy, is held rather than skipped**, on two measurements taken 2026-08-20 at
     18:05 local. `Memory\Available MBytes` is **401**, and AGENTS.md's own rule on the dotnet SDK
     image says not to start a build on a starved host, because a build is what bounced the Docker
     engine mid-RTH on 2026-08-18. It is also **16:05 UTC, inside GC RTH** (12:20 to 17:30 UTC).
     `deploy.ps1` is un-blocked and is mine to run; neither of those facts is about permission.
     Nothing in F14 is time-sensitive, so waiting costs nothing.

     ⚠️ **Corrected within the hour, and the correction matters: the memory does not come back on its
     own, so "wait for the RTH close" is not a release condition.** The other session measured the
     same host independently and recorded it at `tasks/book-persistence-plan.md:1173` (`0182971`):
     **509 MB at 14:31Z, 445 MB at 16:01Z, 395 MB at 16:05Z**, which is degrading rather than
     recovering, and my own 401 MB at 16:05Z agrees with theirs. VM headroom is not the binding
     constraint at about 4.4 GiB of 10.7 GiB. **The lever is the operator's and it is one action:
     free roughly 1.5 GB of host RAM by closing Chrome and the other desktop applications.**
     **Release condition: available memory above about 2 GB, which requires that action, plus outside
     GC RTH.**

     🔗 **Two plans now hold a deploy on this one precondition and neither referenced the other**,
     which is the orphaned-cross-reference failure `AGENTS.md` names. `tasks/book-persistence-plan.md`
     has a deferred redeploy waiting on the same host reading; this is the F14 deploy. **One operator
     action releases both.** If you change this entry, change theirs.
  2. ✅ **CLOSED 2026-08-20 by the council fix. Three of the four sentences it used to carry were
     wrong, which is why it is rewritten rather than ticked.** It read: *"`sample_count` on
     `liquidity_markers` changes meaning at `b9cba68`"*, then *"`created_at` is the discriminator if
     one is ever needed. Not worth a migration."*

     - The table is **`liquidity_dynamics`**. `liquidity_markers` is the live event name and the
       history-API domain; there is no table of that name.
     - The boundary is the **deploy**, not the commit. No stored row can carry the new meaning until
       the running image holds the line, and Step 0.13 was still held.
     - **`created_at` is not available as a discriminator.** `websocket/history_api.py` serves
       `sample_count` and does not serve `created_at`; the only time field it exposes is
       `row.timestamp`. A client could not have used it.
     - "Not worth a migration" was right, and no migration was needed. The writer stopped supplying
       the key, so the column reads **NULL** on every new row, and the NULL is the discriminator.
       That is the `marker_state` device already in the same normalizer three lines up.

     It closed at the same time as the duplicate the council found underneath it: repointing the
     field onto the level tally had made it an exact copy of `order_count`. Removing it from the
     live event fixed both, and the history API keeps serving the column because old rows do carry
     readings.
  3. ✅ **ANSWERED by the operator on 2026-08-20: yes, the bridge stops asking.** The question was
     whether the bridge should stop asking Rithmic for depth-by-order at all, given that `data_types`
     gated one of three call sites while the roll case and the on-connect loop were unconditional, so
     F14 removed the Python decode and left the Rithmic stream running. Closing the other two was a
     C# change and it decides whether MBO data exists for anything later, which §46 and §53 both
     reason about. The ruling is in `tasks/operator-rulings.md` (`1ff9192`), the calls are **D316**,
     and it is built at `b4e7e2e`. Two things the ruling did **not** touch, both deliberate:
     `NatsPublisher.PublishMbo` stays, because the bridge must still serve MBO to a caller that asks
     for it and F14 removes the asking rather than the ability; and `SubscriptionManager`'s reconnect
     replay of `_desiredMbo` stays ungated, because that set is written only by the two callers just
     closed, so it empties itself and a second guard on the same fact would only look like one.

     ⚠️ **What replaced it is a different operator question and it is live: the deploy ordering.**
     It is stated in `NEXT` above rather than duplicated here, and the deploy-notes bullet is the
     half of it that was mine.

  **The gate question is decided rather than open, and it is mine, so it is
  recorded as mine.** The PARK note said "Gate rev 4", which was my own instruction and not an operator
  ruling; the operator's ruling of 2026-08-16 closed gating on the persistence plan by name and does not
  reach here; gate 12 died partway on the monthly account spend limit, so a gate is a real budget call.
  **Decision: do not gate rev 4**, for three reasons. Phases 0 and 2 are substantially the text two
  gates already reviewed; the two phases rev 4 changes are changed *by operator ruling*, so a gate would
  largely be reviewing the operator; and rev 4 is materially smaller than rev 3 because Part A built
  half of it. **Fully reversible**: the document is written, so a gate can be run on it at any later
  point without redoing anything. If the operator wants one, say so and it runs.

---

> ✅ **UN-PARKED 2026-08-20. What the PARK note said, and what became of each half.** Kept because a
> reader arriving at Phases 1 and 3 needs to know why they no longer match rev 3's own §0 tables.
>
> - **Phase 1 is gone, and that is now a fact rather than a plan.** Ruling 3 of 2026-08-14 moved
>   `src/booksmart/heatmap/` into `tasks/book-persistence-plan.md` part A, and part A has since built and
>   shipped it. Phase 1 is replaced below by a tombstone naming what exists and naming the one thing
>   Phase 1 owned that part A did **not** deliver, which is BENCH 3 and success criterion S3.
> - **Phase 3 could not produce the ruled surface, and rev 4 rewrites it.** Rev 3's Phase 3 was a fixed
>   2,400-slot ring at 50 ms with wrap arms, no tiers and no store query. Ruling 2 makes the heatmap
>   level-of-detail with column duration derived from the visible span. **Ruling 2 also said the ring
>   stays as the live tail**, and that clause is what makes a live-only Phase 3 legal rather than a
>   stopgap: the ring is not the thing the LOD architecture replaces, it is the piece of it that draws
>   the newest span.
>
> **Phases 0 and 2 are untouched in scope by any of this**; ruling 3 says so explicitly. Phase 2 changes
> only in its wire *format*, per §0.5, and gains the seam fix and BENCH 3.

---

## 0. What rev 3 changes

Two tables. The first is the council's five blockers, because those are what the REJECT turns on. The
second is everything else, in one line each.

**Nothing on either list is deferred.** Where an item is answered by a measurement that has not been
taken yet, the measurement is a numbered step ahead of its dependants, not a promise.

### 0.1 The five blockers

| # | What it found | Ruling in rev 3 |
|---|---|---|
| **B1** | D10 trigger 5 fires on the *return* to healthy, which normally arrives after the snapshot has already re-seeded, so it destroys the valid book it protects. Status publishes at 5 s (`NatsPublisher.cs:373`), not the 1 Hz the plan claims, and travels on a different subject from the data with no ordering relation. | **Confirmed. Trigger 5 is deleted and replaced by a connection generation carried on the data path.** `NormalizedTick` has 25 keys and none of them is a connection identity, so this needs a C# field and a bridge image rebuild. See D10 and operator decision 7. |
| **B2** | After the routine daily break the book can never return to `SEEDED`. `UNCONFIRMED` is absorbing, and S5 certifies that outcome as success. | **Confirmed, and its premise is now in doubt.** The break's unsubscribe is one of the calls §53 proved never worked, so the reopen's subscribe was a duplicate, not a new subscription. Step 0.2a measures the reopen after the fix. S5 gains a bound: a routine reopen must reach `SEEDED`. |
| **B3** | `SUSPECT` clears "only by a `SNAPSHOT_IMAGE`", which does not occur in steady state, so the first firing is permanent. | **Confirmed. Ruled explicitly** in D12: it clears on re-seed and on nothing else, and re-seed is Step 0.2a's question. If no lever exists, a session-long `SUSPECT` is the *true* statement about that book and the fix is to say so on the wire, not to decay it to clean. This ruling only holds because B4 is fixed first. |
| **B4** | `SUSPECT` keys on `_queue_overflow_drops_by_type`, which increments for an MBP that is then *successfully* enqueued, so the flag fires precisely when the book is intact. | **Confirmed, and it is the one to fix first.** D12 now watches `_dropped_from_queue_by_type["mbp"]` and `_deserialize_drops_by_type["mbp"]` only. `_queue_overflow_drops_by_type` is dropped from D12 entirely. |
| **B5** | Trigger 5's stated limit is wrong in cadence (5 s, not 1 Hz) and in bound (unbounded, not one column period). | **Confirmed.** Resolved with B1 by the generation field. The limit is restated against the measured publish cadence in D10. |

### 0.2 Everything else

| # | Disposition |
|---|---|
| M1 | Contract roll becomes an explicit trigger, and queued events for the retired symbol are rejected. §53 sharpens it: the roll's unsubscribe also failed, so the old contract kept *producing*, not merely draining. |
| M2 | `HEAT_QUEUE_SIZE = 40` drained FIFO replays the oldest first, the opposite of the F10 rule cited to justify it. Replaced by a one-slot mailbox. D13 rewritten. |
| M3 | Server-side heat evictions are uncounted, so S6 compares two client numbers and cannot see them. Eviction counter added, surfaced in BENCH 3, and S6 now compares server-emitted indices against client scars. |
| M4 | D7 justifies a price *span* with a level *count*, and BENCH 3 measures only in-band occupancy so it can never falsify the band. The sampler now counts out-of-band levels, their total size and max distance from mid. |
| M5 | D17's ring stores no per-slot `scale_ref` although D6 puts one on the wire, so every recompute re-colours the whole visible history. `Uint16Array(2400)` added. |
| M6 | Operator decision 4 is restated. §53 is why: the lever's benefit was measured through a broken unsubscribe. |
| M7 | S2's bridge clause rests on a false mechanism and asserts against a global boolean that cannot express one instrument. **Resolved by moving to branch A** (below), which deletes the clause rather than rewriting it. |
| M8 | D21 degrades in the condition it is deployed for, and Risk 6 states the asymmetry backwards. Risk 6 rewritten from `nats_feed.py:1004-1017`: a quote is **shed**, everything else **evicts and survives**, so the failure is a false `DIVERGED` at peak load, not a silent agreement. `DIVERGED` is suppressed while **either** `_dropped_from_queue_by_type["mbp"]` or `_queue_overflow_drops_by_type["bbo"]` is rising. |
| minors | All seven applied: S3 gains pass/fail bounds; D21 uses `min()`/`max()` not `get_depth(1)`; `"CONNECTED"` removed from the healthy set; D8's 714x justification withdrawn as a non-sequitur; D5's "discharges item 3 structurally" softened; D1's 37 percent labelled an upper bound; D17's jump rule names `absIdx` explicitly. |
| G1 | **Blocked the build.** `scripts/` is not in the image *and* the host cannot reach NATS (`§48.1`, `deploy/docker-compose.caddy.yml:29-30` resets the port). `COPY scripts/ scripts/` is added to the Dockerfile in Phase 0 and every probe moves to the container form. |
| G2, G3, G12 | Step 0.7's three under-specified halves: two vitest fixtures it silently breaks, a mutation targeting a test no step creates, and a fourth broken test named at the wrong line. All three named exactly, with a new red-first step 0.6a. |
| G4 | Step 2.7 named `dispatch`, which cannot see the `WorkerMessage` variant it branches on. Read at HEAD: `dispatch` is called from `case 'event'` alone, so a heat variant fell off the end of the switch before reaching it. Moved to the `onWorkerMessage` switch, with an arm that pins it. |
| G5, G9 | Eleven citations drifted 8 to 150 lines because F16 rewrote `dynamics.py`. Re-verified at HEAD in Step 0.0 and the "different surface" claim corrected to "different decisions, overlapping files". |
| G6 | `HEAT_COLUMN` client typing ruled: keep it out of `ws_contract.json` and cast, per the `topics.ts:26` precedent. Step 3.5 writes the cast. |
| G7 | The S1 baseline was pinned to a commit the tree has left. Step 0.0 re-records it with its SHA. |
| G8 | Step 3.3 carried the render halves of S5 and S6 with no red and no mutation. Split into 3.3a `reDerive.test.ts`, 3.3b `renderState.test.ts` on a stub GL context, and 3.3c the implementation. |
| G10 | BENCH 3 would have measured its own loop. D22's clock moves into `ColumnSampler.run(emit)` and both callers use it. |
| G11 | Step 2.4's two mutations referenced tests no step creates. Added as arms 5 and 6 of Step 2.3, with a seventh for M2's mailbox. |
| G13 | The blocked-probe list was the version `AGENTS.md` retracted the same day. Replaced, and the re-test rule added. |
| G14 | All six one-liners applied: `headless-heatmap.mjs` named with its npm script and put in the final gate; the compose deploy commands written out at Step 0.13 and reused at 2.8; `heatmap.sampler_constructed` as Step 1.5's event key; a mutation each for Step 0.11's fourth trigger, Step 2.7 and Step 3.4. |

The two rulings the council asked to be *recorded* rather than fixed are in §6.

---

## 0.5 What rev 4 changes

Rev 4 has one input that rev 3 did not: **Part A shipped.** Everything below follows from reading what
it actually built rather than from what rev 3 predicted it would build.

### 0.5.1 The ruling

> **"stay live-only, just fix the ingestion seam. then continue with the heatmap work"**, operator,
> 2026-08-20.

That answers R1's *when* half as §1 posed it. **It was the option this document already recommended**,
in §1's own analysis, from the `AGENTS.md` design principles; the operator went with a recommendation of
mine rather than originating a call, so the reasoning and any fault in it stay mine (D298).

**It reverses D24, which is mine and dated 2026-08-15.** D24 ruled that Phase 3 "owns the reader". Rev 4
strikes that half and keeps the rest; D24 is amended in place rather than deleted, so the argument that
lost is still readable next to the one that won.

### 0.5.2 What "fix the ingestion seam" costs, measured

The seam is most of the way built, by rows of part A this plan never asked for. Each of the three
frontend files says in its own header that the remaining step is this plan's:

| built, on disk | what it gives the seam |
|---|---|
| `frontend/src/features/heatmap/bkh2.ts` | decodes a stored frame to `{header, dense}`. Its docstring ends *"computing that offset and calling `texSubImage2D` is POC Phase 3's step, not this one"* |
| `frontend/src/features/heatmap/fetchHeatmapHistory.ts` | pages the store and returns `HeatmapHistoryColumn[]`, which is `{ts, header, dense}`. *"This module stops at the decoded columns"* |
| `frontend/src/features/heatmap/joinColumns.ts` | the history/live partition at `t_join`, generic over anything carrying a `ts`, with the same `(from, to]` inequality `repository.py` asserts |
| `src/booksmart/heatmap/repository.py`, `server.py:1394-1397` | `get_heatmap_columns`, already reachable on the wire |

So the ruling buys **no deferral of the reader**, because the reader exists. It defers everything the
reader is *for*: tier selection from the visible span, paging on zoom, and the LOD pyramid. What Phase 3
owes the seam is one property, that the engine consumes a **column** rather than a socket frame, so those
four rows plug in later as a source instead of forcing a rewrite.

### 0.5.3 D25. The live wire frame is BKH2, the same format the store writes

**This is a coding decision and it is mine.** Rev 3's Phase 2 carries **BKH1**: a 32-byte header, a dense
interleaved plane of `row_count * 4` bytes, and a `column_idx` checked as `absIdx % 1_728_000`. Part A
shipped **BKH2** instead: a 40-byte header, a **sparse** payload of `level_count * 4`, an absolute
`epoch_ms`, and no `column_idx` at all. `bkh2.ts` says the two "carry different magics and a divergence
between them is visible in the first four bytes". **There is no BKH1 encoder anywhere in `src/`.**

Rev 4 rules that the live frame is BKH2. Four reasons, in the order they weigh:

1. **It is the seam.** With BKH1 live and BKH2 stored, the client needs two decoders producing two header
   types, `joinColumns` joins two different column types, and the engine carries two paths. That is
   exactly the rework the ruling exists to prevent, so a BKH1 live path would satisfy the ruling's words
   and defeat its purpose.
2. **It is smaller on the wire, not larger.** Sparse is `40 + 4 * level_count`; BENCH 3 in rev 3 predicted
   a *dense* 4,128 bytes, and the study's occupancy figures put a typical column at a few hundred levels.
   The decode loop runs over `level_count`, not over 1,024 rows.
3. **`epoch_ms` deletes a bug class rather than a test.** `column_idx` was day-scoped, which is why D17
   carries a wrap arm for "an index reset (backwards jump, which is also the midnight case)". An absolute
   `epoch_ms` has no midnight, so that arm stops guarding anything and the failure it guarded cannot
   occur. The arm is kept anyway, re-pointed at a *backwards* `epoch_ms`, because a clock step is real.
4. **One encoder was already the rule.** D24's closing line refuses "the two-samplers mistake": one
   encoder, `column.py`, one engine. Two wire formats is the same mistake in a different place.

**What D25 deletes from Phase 2**: Step 2.5's `columnFrame.test.ts` and its `column.bin` fixture, Step
2.6's `columnFrame.ts`, and the `absIdx % 1_728_000 === column_idx` check. `bkh2.ts` and `bkh2.test.ts`
already exist and are already pinned, so this is a deletion, not a substitution.

**What D25 costs, stated once.** A dense plane is a zero-copy `Uint16Array` view onto the received buffer;
sparse requires allocating a 2,048-entry plane and filling it per frame, which `decodeBkh2` already does.
At 20 Hz that is 20 allocations a second of 4 KB each. **This is not measured on a browser main thread at
20 Hz and it matters**, so it is BENCH 4's `main-thread ms per column` line, which already exists, and
Step 3.7 now reads it against this decision by name rather than as a general statistic.

### 0.5.4 The seam defect in the sampler, measured

Part A's `ColumnSampler` runs at `interval_ms=1000` with `TIER_SECONDS = (1, 4, 16, 64, 256)`. Tier 0's
period is **one second**, and `sample()` stamps its returned frame with `_bucket_close_ms(now_ms, 0)`,
which floors to whole seconds (`sampler.py:265-269`), then emits that same frame to tier 0 on every call
(`sampler.py:158-159`). At 1 Hz the sample grid and the tier-0 grid coincide exactly. At the POC's 50 ms
they do not:

```
$ python probe_seam.py
sample_at_ms  returned.epoch_ms  returned.tier
1755000000000  1755000001000  0
1755000000050  1755000001000  0
1755000000100  1755000001000  0
1755000000150  1755000001000  0

emitted (ts, tier): [(1755000001000, 0), (1755000001000, 0), (1755000001000, 0), (1755000001000, 0)]
distinct tier-0 ts: [1755000001000]
```

Four samples 50 ms apart, one distinct timestamp. **Raising `interval_ms` to 50 without fixing this
would hand the renderer twenty frames a second that all claim the same instant, and write twenty rows a
second into tier 0 all claiming the same bucket close.** Neither is visible from part A, which never runs
below 1 Hz.

**This is the ingestion seam, precisely located, and Step 2.4a fixes it red-first.** The fix does not
renumber the stored tier ladder: `tier` is a stored column and a cursor field in `fetchHeatmapHistory`, so
inserting a 50 ms tier below tier 0 would be a migration. Instead the **live** frame is stamped on the
sampler's own `interval_ms` grid and is not written to the store, while tier 0 becomes an accumulator like
tiers 1 to 4. Detail and the mutation set are in Step 2.4a.

---

## 1. Blocking ambiguities and operator decisions (read first)

None of these block Phases 0 through 3 as written. Each is flagged because the plan deliberately avoids
assuming an answer.

> ⚠️ **FOUR OPERATOR RULINGS LANDED ON 2026-08-14 AND THEY SUPERSEDE PARTS OF WHAT FOLLOWS.** Read this
> box before acting on ambiguity 1 or on D21. The rulings are recorded here because they existed only in
> conversation, which on this repo is an incident rather than a backlog item.
>
> 1. **F12 is RULED.** The heatmap is mounted behind the main chart and spans **the chart's entire
>    viewable range**, initially 3 days, with an explicit intention to raise that to 7 days or more in a
>    later sprint for the heatmap and for the rest of the chart display. So ambiguity 1 below is no longer
>    open on the *which surface* half, and the third reading of the single-canvas rule in ambiguity 2 is
>    the mechanism that makes it legal.
> 2. **The heatmap is therefore LEVEL-OF-DETAIL, and the fixed 50 ms ring cannot serve F12 alone.** 3 days
>    at 50 ms is 5,184,000 columns against the ring's 2,400, which is 21.2 GB scaled naively. The pixel
>    budget resolves it: a ~1,600 px plot over 3 days is 162 seconds per pixel, so anything finer is
>    undrawable at that zoom. Column duration must derive from the visible span. The ring stays as the
>    live tail. Feasibility §65.4.
> 3. **A persisted column store is approved and is being built FIRST**, as `tasks/book-persistence-plan.md`
>    part A, together with a book re-seed lever as part C. That plan **builds `src/booksmart/heatmap/`
>    itself**, at the paths and with the semantics D3/D4/D6/D7/D8/D9 specify, clocked at a 1 s base tier
>    with the database as its only consumer. **Phase 3 here no longer starts from an empty directory**: it
>    raises the cadence to 50 ms and adds the WebSocket consumer on top of a band, address maths and codec
>    that already exist and are already pinned. Read that plan's "A. Scope boundary" section before
>    starting Phase 3.
>
>    **This also settles half of that plan's one open question, R1, 2026-08-14.** R1 asks who owns the
>    renderer that draws the stored columns, since part A writes the store and names the database as its
>    only consumer (council M14). Ruling 2 above forces the answer rather than leaving it to preference:
>    the ruled span is 3 days and the ring holds 2,400 columns at 50 ms, which is 120 s, so on the ruled
>    surface the store is not an optional history source. It is the only source for everything older than
>    the live tail, and F12 cannot be built without a reader. What is genuinely open is *when*, and that
>    is the narrower question to put to the operator: whether Phase 3 builds the reader, or Phase 3 stays
>    live-only and merely fixes the ingestion seam so that a history source is later a source rather than
>    a rework. The design principles in `AGENTS.md` point at the second, because Phase 3's success
>    criteria are live-rendering benchmarks (S4, BENCH 4) and a capability should be added on top of
>    something that already works. The seam is the part that cannot be deferred: an engine whose only
>    input is a WebSocket stream has to be reworked to accept history, and that is exactly the stopgap
>    the design principles forbid.
>
>    ✅ **ANSWERED 2026-08-20: the second. "stay live-only, just fix the ingestion seam."** The operator
>    went with the option the paragraph above recommends, so this is a recommendation of mine that was
>    ratified, not a call they originated, and the reasoning stays mine (D298). It **reverses D24**,
>    which had ruled the opposite five days earlier. What it means in code, what it does and does not
>    defer, and the one seam defect it names are in §0.5. The successor that picks up the reader's *use*
>    is named in §6, because "no document queued to pick it up" was D24's own argument against this
>    option and it does not stop being true just because the option won.
> 4. **D21's dwell is RULED at 100 ms, not 750 ms.** Measured: false fires are flat at 1 on GC and 0 on ES
>    across the entire 100 ms to 1000 ms range, because 99% of real divergence episodes resolve inside
>    47 ms on GC and 55 ms on ES, so both candidates sit far above the noise. 100 ms therefore costs
>    nothing measurable and detects a genuine desync about seven times sooner. To the naked eye the two
>    are identical in normal operation; the difference is 650 ms of a visibly wrong picture, 13 frames at
>    20 Hz, in the failure case. Feasibility §63.2. **Every `dwell_ms=750` below is superseded**, including
>    the module line (rev 3 cited `:837`; **`:1133` at `cf56fc2`**) and the NQ-only caveat (rev 3 cited
>    `:1735`; **`:2419`**).
>
> What is NOT ruled and is still genuinely open: nothing in this box touches F12b or F12c, which were
> already ruled.
>
> ⚠️ **Rev 4 strikes the rest of that sentence, which read "and none of it changes Phases 0 through 2".
> Ruling 4 changes Step 0.2.** That step's verify criterion is a 750 ms threshold, and a threshold is not
> an assignment, so a sweep for `dwell_ms=750` did not see it. Left as written it would have passed a
> distribution that makes the ruled 100 ms fire on healthy tape. Corrected at Step 0.2.

> ⚠️ **ONE MORE RULING, 2026-08-17, and it lands ON this sprint rather than inside it: when the heatmap
> ships, liquidity levels lose their label-gutter chips entirely.** The operator's words, given against a
> screenshot of the label band: *"once the heatmap sprint is in, there will be no labels for liquidity
> levels in the labels section (none)."* The parenthetical is theirs and it rules out a thinned survivor
> as well as the full set.
>
> **Why it is recorded here and not only in the gutter plan.** The trigger is this sprint's own landing,
> so this is the document whose completion fires it, and a ruling whose destination is a plan that does
> not know about it is the failure `AGENTS.md` calls an orphaned ruling. The substance and the geometry
> live in `docs/chart-gutter-redesign-plan.md` section 5.4 item 3, which owns the label band; this box is
> the trigger, not the home.
>
> **What it means in practice.** Once the heatmap is mounted behind the chart it draws the liquidity
> levels on the plot, so the chip repeats what the reader is already looking at, which is the same
> reasoning F12c used to refuse spending the gutter twice on one fact. Until then the chip is the level's
> only surface, so it stays; removing it early is a straight loss and not a de-duplication.

1. **F12 (which surface hosts the heatmap).** Phase 3 builds the engine behind a dev-only route that is
   *not* registered in `frontend/src/app/sections.ts` or `frontend/src/services/ws/topics.ts`, so no
   section commitment is made. Mounting it is a separate follow-up of roughly 30 lines.

   ✅ **F12 IS CLOSED, both halves, 2026-08-15. This paragraph used to say F12 was "still genuinely
   unruled" and it was wrong on both counts.** The surface half was ruled by the operator on 2026-08-14
   and is in the box 40 lines above this line and in `tasks/operator-rulings.md:39-40`, so this sentence
   contradicted an applied ruling inside its own document. Read that as the cost of writing a correction
   without re-reading what it corrects.

   The second half was a real finding and it is now answered. Its premise was that the ring is the
   heatmap's history: the finest chart timeframe is 60 s (`frontend/src/features/chart/aggregate.ts:19`)
   while the ring holds 2,400 columns at 50 ms, which is 120 s, so **the heatmap would be two candles wide
   on the chart it sits behind.** Ruling 3 in the box above removes that premise. The reader queries
   `public.heatmap_columns` and the server picks the column duration from the visible span
   (`TIER_SECONDS = (1, 4, 16, 64, 256)`, `max_columns` 2600), so the heatmap covers the chart's whole span
   at every zoom and from 200 candles inward is *finer* than the candles rather than coarser: 3.75 heatmap
   columns per 60 s candle at 200 candles, 15 at 60 candles. At the ruled 3-day default it is deliberately
   coarser, 256 s per column against 162 s per pixel, which is level-of-detail working as ruling 2
   requires. The ring keeps only the live tail, joined at the seam by that plan's A-D17. None of §61.4's
   three candidates is needed: growing the ring is 21.2 GB, drawing over the last two candles abandons the
   ruled span, and a sub-minute chart timeframe fixes nothing at 3 days. Feasibility §61.5.

   ⚠️ **What survives, and it is a sizing question rather than a design one.** Retention is 7 days
   (`retention_heatmap_days`), and the coarsest tier serves all 7 in one 2.91 MB reply, so the ruling's own
   "3 days now, 7 or more later" is free up to 7 days and **is not free past it**. Past 7 the store holds
   nothing, so raising the span means raising retention, which lands against the 8 GiB ceiling in that
   plan's A-D21 on a compression ratio that is *not measured and it matters* until A4 step 6 harvests it.
   Ask it when the 7+ day sprint is scheduled, not before.

   ⚠️ **The 30-line estimate still holds only for the standalone route.** Mounting behind the candles is
   the `registerOverlay` blit in ambiguity 2's third reading, and registration order is load-bearing.
2. **The single-canvas rule, as it applies to B1.**
   `frontend/src/features/chart/engine/ChartEngine.ts:15-17` forbids a second canvas synced to the
   chart's. A standalone `HeatmapEngine` on its own route is plainly not that pattern. A heatmap panel
   inside the chart section sharing the chart's price axis plainly *is* that pattern. Phase 3 only needs
   the first reading. F12 needs the second one ruled.

   **A third reading exists and is what makes a chart-mounted heatmap legal, 2026-08-14.** The two above
   are not exhaustive. `ChartEngine.registerOverlay` (`ChartEngine.ts:307`) admits an
   `Overlay = { draw: (dc: DrawContext) => void }` (`engine/types.ts:215-217`) into the single pass, and
   `DrawContext.ctx` is a `CanvasRenderingContext2D` (`engine/types.ts:174`). `drawImage` on a 2D context
   accepts an `HTMLCanvasElement` whatever context it carries, so the heatmap can render WebGL2 into a
   canvas that is never added to the document and be blitted into the chart's own pass as the first
   overlay. Nothing is synced to anything, because the blit happens at the moment the pass computes its
   geometry, which is what the rule exists to guarantee. Two costs: one full-plot `drawImage` per chart
   frame, and overlay registration order becomes load-bearing, since anything registered earlier ends up
   drawn over. Feasibility §61.3.
3. **Trade bubbles.** Out of scope for this POC. The column frame has no trade plane and adding one later
   is a version bump, not a redesign.
4. **Integrity contract item 2, mechanism 2. Restated, because rev 2 put the question wrongly** (M6).
   Rev 2 asked the operator to weigh the cost of the only re-seed lever (unsubscribe plus subscribe,
   costing the whole product's trade and BBO feed for the measured 0.6 s to 23.6 s seed latency)
   against a benefit §46.3 had measured at **zero**: no snapshot came back. That is not a decision, it
   is a formality, and the council was right to say so.

   §53 changed the question. The unsubscribe in every one of those measurements was **rejected by
   Rithmic** for a missing `update_bits` field, so the subscription never dropped and the following
   subscribe was a duplicate on a live stream, which is owed no image. With `cef154e` deployed the
   lever may work. **Step 0.2a measures it.** Only after that is there a real trade to rule on, and
   the decision is then: accept marking-only, or pay a bounded dark window for a genuine re-seed.

   ✅ **`cef154e` IS deployed as of 2026-08-14, verified end to end.** The bridge image was built at
   05:55:00Z, after both `cef154e` (2026-08-13T22:10:04Z) and `c935b0b`, the last touch of
   `SubscriptionManager.cs` (23:00:47Z); `booksmart-rithmic-bridge-1` was created from that image at
   08:26:50Z and is running. So this is not the config-ships-on-a-restart case, the code is in the
   process, and Step 0.2a's precondition is met. The measurement still costs a real dark window on a live
   product, 0.6 s to 23.6 s, so running it is an operator call rather than a session call. Table and
   citations in `docs/heatmap-feasibility.md` §62.2.
   *Not measured and it matters:* that the fixed unsubscribe produces a snapshot on the next subscribe
   is an inference from §46.3's fresh-contract controls, not an observation.
5. **D2's consequence after F14 (D5).** `AggregatedLevel.order_count` is a constant 1 for every level on
   the live path, and `src/booksmart/indicators/liquidity/heatmap.py:643-647` feeds it to iceberg
   detection and resilience scoring. This is pre-existing: MBP already writes `order_count=1` at
   `feeds/rithmic/order_book.py:363` and, since `ca993d8`, is now the *only* writer of the live level view. F14
   completes it rather than causing it. Written up in Risk 2 with root cause and the exact change.
6. **The bridge-side MBO orphan closes in the same rebuild as D10's generation field.** This reverses
   rev 2, which ruled branch B (accept the orphan, never rebuild the bridge). Branch B's entire
   rationale was that closing the orphan "needs a C# change and a `rithmic-bridge` image rebuild,
   whose blast radius is all three products, for a display-surface POC". Decision 7 spends that
   rebuild anyway. Once it is spent the orphan costs about five lines, so carrying it becomes an
   accumulated superseded path rather than a saved cost, and the design principles bind.

   M7 independently killed the branch-B story: S2's bridge clause rested on a mechanism that does not
   hold (the connect loop runs only after a login, the unsubscribe case is unconditional while the
   subscribe case is gated, so the orphan self-closes at the first market break and is silently
   restored by the roll), and asserted against `metrics.MboActive`, one global boolean over all three
   instruments. Branch A deletes that clause instead of rewriting it.
7. **This plan now rebuilds the `rithmic-bridge` image, and that is the one real scope change in rev 3.**
   B1 and B5 together make D10's trigger 5 unsound in both directions, and the fix the council
   prescribes, a monotonic connection generation carried on the **data** path, has nowhere to live:
   `services/rithmic-bridge/src/Models/NormalizedTick.cs` has 25 keys and not one of them carries
   connection identity (`SequenceNumber` at `Key(18)` is MBO-only). One `Key(25)` field, incremented
   on every Rithmic connect and stamped on every tick, is the whole change.

   **What the operator is actually deciding**, stated so it is not smuggled in: a display-surface POC
   now touches the C# bridge, whose blast radius is all three products. The alternative is to ship the
   marking mechanism with a known-unsound trigger, which is what the council rejected. **Recommended:
   take the rebuild.** Two things make it cheaper than it looks. The bridge is being rebuilt right now
   for `cef154e` and `c935b0b`, so the deploy path is warm and freshly exercised. And it collapses
   decision 6 into the same change.

---

## 2. Goal and success criteria

Build a working GPU liquidity heatmap for NQ: a live, contiguous, MBP-derived column stream sampled
server side, carried as a custom binary frame, rendered on a WebGL2 ring texture in a dedicated canvas.
Live only. No history, no LOD pyramid, no overlays.

Done and verified means all of:

- **S1.** `PYTHONPATH=src python -m pytest tests -q` green and `python -m ruff check src scripts tests`
  clean at every phase boundary, against the recorded baseline. `PYTHONPATH=src` is mandatory: without
  it the editable install resolves `booksmart` to the sibling repo.

  ✅ **BASELINE, measured 2026-08-20 by Step 0.0 at `cf56fc2`: `6099 passed, 27 skipped in 490.37s,
  exit 0`, and `python -m ruff check src scripts tests` returns `All checks passed!`.**

  **This one is the commit's number, not the tree's, and that is a real improvement over the line it
  replaces.** Checked before the run and again after it: `git status --porcelain -- '*.py'` was empty
  both times and `HEAD` was `cf56fc2` throughout, so no Python file was dirty and the other session
  committed nothing under the suite. The 2026-08-14 baseline could not say that; it carried four of the
  other session's uncommitted Python files and was therefore only ever readable as the tree's number.

  ⚠️ **The count moved 492 tests in six days, and Step 0.12's STOP would have fired on every one of
  them.** Rev 3's recorded `5607 passed, 27 skipped at 4fd3502` had already moved 148 tests from what
  rev 2 hard-coded; it has now moved 492 more. That is the case for this step existing, made twice, and
  it is why the caveat below is a rule rather than advice.

  **Re-run Step 0.0 rather than trusting this line if the gap is more than a day.** Two sessions share
  this working tree, so the suite grows without any commit of mine touching it.

  **The baseline is recorded by Step 0.0 at the actual start commit, and it travels with its SHA.**
  Rev 2 hard-coded "5459 passed, 27 skipped at `ca993d8`", which the tree had already left: the F16
  work landed seven commits after it, one of which (`c90ecfd`) alone added five tests. A count without
  its SHA reads as a fact and behaves as a trap, because Step 0.12 treats a mismatch as a STOP. Two
  independent later counts, 5185/27 and 5593/27, are on record for two other commits; that spread is
  the point.

  A single unreproducible failure is a **torn read of the shared working tree** until proven otherwise,
  not a flake and not order-dependence. Two sessions write this tree with no branches, and `sys.modules`
  pins a module imported at collection position 1284 through position 4893 of 5507, so the exposure is
  3,609 collected tests wide. Record the wall-clock start of every long run, then
  `git log -S'<symbol>'` on both the source and the test file. This is `tasks/lessons.md`, 2026-08-12,
  and it is what answered the council's open question 4.

- **S2.** MBO stops, on both sides, and it is asserted rather than measured-and-excused. Rewritten for
  M7 and operator decision 6; rev 2's two-clause form is gone with branch B.
  - **Python, asserted.** The NQ process publishes `rithmic.command` with
    `data_types == ["trade","bbo","mbp"]` and holds no NATS subscription matching `rithmic.mbo.*`.
  - **Bridge, asserted per instrument.** No `rithmic.mbo.NQU6.CME` message is published for 60 s after
    the deploy, read from a subscriber. **The assertion is on the subject, not on `mbo_active`**:
    `metrics.MboActive` is one global boolean over all instruments (`Program.cs:136`), so ES or GC keep
    it true and it cannot express NQ's state at all. Rev 2 asserted against it.
  - **And it survives a market break**, which is the arm M7 shows rev 2 could not have passed. The
    bridge's unsubscribe case is unconditional while its subscribe case is gated on `data_types`, so
    the orphan's lifecycle is not static. Re-read the subject after the next routine reopen.

- **S3.** BENCH 3 (**an output of Phase 2 in rev 4**; it was Phase 1's, and Phase 1 is gone): a measured
  10-minute NQ column-stream report. **Every metric
  carries a pass/fail bound**, because rev 2 listed six statistics with no bound on any of them and was
  therefore satisfied by producing the report whatever the values; a sampler achieving 2 Hz with 90
  percent index loss yielded every listed number.

  **It moves to Phase 2 rather than being dropped, and the reason is that its bounds were never Phase 1's
  subject.** Every one of them describes the **50 ms live stream**: 19.5 columns/s, a p99 emission
  interval under 60 ms, missing indices under half a percent. Part A built and shipped the sampler, but it
  runs at 1 Hz into a database, so nothing in Part A produces a number this table can be read against.
  Phase 2 is now the first step that clocks the sampler at 50 ms, so it is where the measurement belongs.
  Two rows change with the format ruling in §0.5: `bytes per column` is no longer read against a predicted
  4,128, because a BKH2 frame is `40 + 4 * level_count` rather than a fixed dense plane, and
  `missing column_idx count` becomes **missing `epoch_ms` grid slots**, counted against the 50 ms grid.

  | Metric | Bound |
  |---|---|
  | achieved column rate | >= 19.5 columns/s sustained over the run |
  | period deviation | p99 of the emission interval <= 60 ms; max <= 150 ms |
  | missing 50 ms grid slots (rev 4) | <= 0.5 percent of expected slots, counted off `epoch_ms` |
  | server-side heat evictions | reported, and 0 with one healthy client (M3) |
  | bytes per column (rev 4) | reported, no predicted value; BKH2 is `40 + 4 * level_count` |
  | in-band occupancy | reported as a distribution |
  | **out-of-band levels** | count, total size and **max distance from mid**, per column (M4) |
  | p99 level size | reported, as the `scale_ref` input |

  The last row is the one rev 2 could not have produced. D7 justified a +/-128 point band by citing a
  peak of 20 to 78 *occupied prices*, which is a count and constrains nothing about how far the
  outermost level sits from mid, and BENCH 3 measured only **in-band** occupancy, which by construction
  excludes every level the band dropped. A band that is too narrow would have produced a heatmap
  missing exactly the distant resting size a liquidity heatmap exists to show, and no instrument in
  rev 2 could have revealed it.

- **S4.** BENCH 4 (an output of Phase 3): a browser measurement over 10 minutes of live NQ giving
  sustained frame rate, worst-frame time, GPU memory, dropped-column count and main-thread time per
  column, **plus a scripted arm that forces a full texture re-derive**. Target from the study: 60 fps
  sustained with no frame over 33 ms. The forced arm exists because the live arm structurally cannot
  reach the design's worst frame.

- **S5.** A book with no confirmed seed renders nothing and says so, visibly, and a book that stays
  unconfirmed past the bounded wait renders in a third state that is neither blank nor clean. Contract
  item 1b, proven by tests and by watching a Rithmic reconnect.

  **Plus a bound rev 2 did not have, and without which S5 was satisfiable by a system that does not
  work (B2): a routine market reopen must reach `SEEDED` within `seed_wait_ms`, observed on a real
  break, not on a fixture.** Rev 2 required only that an unconfirmed book "render in a third state",
  so a book that degraded to `UNCONFIRMED` at 20:15Z and stayed there for the whole session passed.
  On the measured daily path it would have done exactly that, every trading day.

- **S6.** A gap in the column address space renders as a visible scar, not as smooth liquidity, and it
  keeps doing so after the ring has wrapped. Proven by a test that drops columns, by the five wrap-arm
  tests, and by **BENCH 3's server-emitted column indices agreeing with BENCH 4's rendered scars**.

  That last operand is rewritten for M3. Rev 2 compared BENCH 4's dropped-column count against the
  rendered scar count, and **both are client-side numbers**. A column evicted server-side never reaches
  the client and appears in neither, so the two agreed while columns vanished. The comparison only
  works across the boundary the loss happens on, which means the server has to count its evictions.

- **S7.** Every behaviour change in the plan has a test that was seen to fail **on its assertion**, for
  the stated reason, and a mutation that kills it. **A test that fails on a missing module has not been
  seen to fail for its stated reason.** Where a step introduces a new module, the procedure is: write the
  test, create the module with a stub that constructs and returns a wrong value, see the assertion fail,
  implement, mutate. This applies to Steps 1.1, 2.5, 2.7 and 3.1, which rev 1 took as import-error reds.

  **S7 is read at arm granularity in rev 3, which is what it says and not what rev 2 delivered.** The
  design gate swept all 26 steps and found the criterion met per *step* but not per *arm*: Step 1.4 named
  five mutations against Step 1.3's twelve arms, Step 2.4 named two mutations against tests no step wrote,
  and Steps 2.7, 3.3 and 3.4 changed behaviour with no mutation at all. Rev 3 closes each of those by
  writing one mutation per arm rather than one per step. Two places stay honestly coarse and are named
  rather than counted as met: Step 3.6's headless gate carries a single mutation (delete the gap
  injection) for a check with several assertions, and Step 0.7's test deletions have nothing to mutate
  because removing a test is not a behaviour change in the code.

---

## 3. Decisions

### 3.1 The two forks

**D1. F14 is ruled: remove the Python MBO subscription at source.** Ruling unchanged from rev 1; the
rationale is rewritten, because `ca993d8` discharged its strongest argument.

The dependency audit. Written against the tree at `ca993d8`; **every citation below re-verified by Step
0.0 at `cf56fc2`, and the ones that moved are corrected in place.** The dispositions are unchanged: not
one of them turned on a line number.

| Consumer of Python MBO | Where | Disposition |
|---|---|---|
| `OrderBook.process_mbo_event` | `feeds/rithmic/order_book.py:90-…` | **Keep the method.** Synthetic and replay feeds emit only `OrderBookEvent`. Deleting it is a STOP condition. Since `ca993d8` it already returns early at `:100-101` on any feed that has an MBP source, so on the live path it is a no-op today. |
| `heatmap.on_mbo_event` to the three `mbo_*_count` accumulators | `dynamics.py:103-106, 297-306, 355-361, 471-473, 498-500, 725-728` | **Retire the emitted field** `mbo_event_counts_last_interval`. The accumulators stay (synthetic still drives them); the field stops being surfaced. |
| `LiquidityMarkerEvent.sample_count` | `dynamics.py:477`, `sample_count=mbo_add + mbo_del + mbo_mod` | ~~**Repoint, do not orphan.** Replace with `acc.stacking_count + acc.pulling_count`, the count of level observations that actually produced the marker.~~ ⚠️ **Overruled by the Phase 0 council 2026-08-20: REMOVE the field from the live event.** The repoint was correct that the field is a permanent 0 after F14, and wrong about the replacement: `order_count` is *already* `stacking_count + pulling_count` by construction (`dynamics.py:328`, `if delta == 0: continue`), so the repoint shipped a duplicate of a field already on the wire. Removing it also leaves the persisted column NULL on every new row, which is the only marker of the scheme change the history API can actually serve. |
| The prompt line | `prompt_builder.py:1671-1677` | **Delete.** The one LLM-visible cost, exactly as §31.6 predicted. |
| `level_reaction.mbo_delete_at_level` / `mbo_add_at_level` | `level_reaction.py:132-133, 867-868` | Written, **never read anywhere in the repo**. Pre-existing dead accumulators. Leave them (mention, do not delete). |
| The `liquidity.window_flush` log fields | `dynamics.py:487, 498-500` | **Leave.** They report the accumulators, which still work under synthetic and replay. A zero in a log line is a diagnostic, not a claim on a wire. |
| DB columns, `LIQUIDITY_MARKER` wire fields, `ws_contract.json`, TS types | `alembic/versions/0013_data_repository.py:44-46`; `frontend/contract/ws_contract.json` | **Leave the columns. Update the contract and TS types** to stop requiring the three fields. No migration. |
| `MBOHandler` | already dead; `nats_feed.py` decodes MBO inline | Pre-existing dead code. Leave. |
| The recorder | trade/bbo/mbp/options only | Not a consumer. |

The removal is four literals, **verified at their current positions**: `"mbo"` out of the subject loop at
`src/booksmart/feeds/nats_feed.py:346` and `:541`, and out of the `data_types` list at `:363` (subscribe)
and `:801` (`_handle_bridge_restart`). Rev 1 cited `:324/:341/:519/:779`, which was about 22 lines stale.
The comment at `:342-345`, which explains why MBO is kept, goes with them.

**MBO is delivering today. This is measured, and rev 1 had it backwards.** Rev 1 opened Phase 0 with a
step to find out, citing §17's `rp_code 0` and zero template-160 messages. §17 labels that a `[HYPOTHESIS]`
and says it is not confirmed, and §22 measured the opposite one day before rev 1 was written:

```
BENCH 0, 601 s across the 13:35Z open
mbo:NQU6   202,075 msgs   340.8/s   30.2 KB/s
mbp:NQU6   237,551 msgs   400.6/s   32.8 KB/s
mbo:ESU6    77,117 msgs   130.3/s   11.5 KB/s
mbo:GCZ6    17,562 msgs    31.5/s    2.7 KB/s
```

Live confirmation on production NQ over 60.01 s: `mbo_add_count: 7101, mbo_delete_count: 7145,
mbo_modify_count: 2347`. Step 0.1 is deleted; there is nothing left to find out.

Rationale for F14, in order of weight, **after `ca993d8`**:

- **Queue competition with the stream the heatmap depends on.** `NatsFeed` puts every tick type on one
  bounded `asyncio.Queue(maxsize=50_000)` (`nats_feed.py:190`). MBO is **at most** about 37 percent of
  NQ's message volume; that denominator is MBO plus MBP plus BBO and excludes trades, so it is an upper
  bound on the queue share rather than the measured one, and F14 does not turn on it either way. Every
  one of those ~340 messages per second is received, MessagePack-decoded and enqueued,
  then discarded by the early return at `order_book.py:61-62`. Under saturation it evicts MBP, which is
  the heatmap's only input. This is not hypothetical: §38.7 measured 83
  `coverage.ingest_loss_events_overflow` events on GC. This is now F14's leading argument.
- **Replace, do not accumulate.** After F3 ruled MBP-first, an unconditional MBO subscription is a
  superseded path kept alongside its replacement. The design principles bind.
- **The cost is one prompt line, one wire field, and one repointed metadata field.** Every v1 marker
  remains reachable without MBO (§32.6), because marker emission is driven by `_compare_levels` over
  book levels.

**What F14 no longer buys, stated plainly so the argument is not quoted with the wrong support.** Rev 1
led with "MBO and MBP write the same `self._levels` with incompatible semantics, and F14 removes it
structurally". That defect was real (§45), the council reproduced it, and it is **fixed** in `ca993d8` by
precedence: `OrderBook._has_mbp_source` (`order_book.py:49`) latches on the first MBP message of any kind
and is deliberately not reset by `clear()`, so MBO stops writing the level view the moment an MBP source
is proven. Four tests pin it in `tests/feeds/rithmic/test_live_book_single_writer.py`. F14 is therefore a
**bandwidth and clarity** change, not a correctness one, and Phase 0 no longer carries a corruption
argument it cannot support.

**D2. F15 is ruled: neither register option. A new clock-driven `ColumnSampler` module in Python, reading
the same `OrderBook` instance `main.py` already maintains.** Unchanged from rev 1, with one correction and
one addition.

Option A, the existing 60-minute `DepthFrame` ring at `indicators/liquidity/heatmap.py`, is rejected on
source evidence:

- `on_book_update` (`:163-217`) is **event-driven, not clocked**. A quiet book produces no columns and
  the stream is not contiguous.
- It consumes its 100 ms window at `:169` **before** two early returns (`:173-174`, `:190-191`), so a
  returned frame burns the window and the effective cadence is not 100 ms.
- Frames are timestamped `bbo.timestamp`, so a gap is **detectable by inferring the interval but not
  addressable**: the column index carries no wall-clock meaning, and a renderer needs an address to place
  a scar. Rev 1 said "invisible", which is too strong; corrected per council disagreement 4.
- `_apply_distance_clip` (`:311-330`) clips to `mid ± distance_clip_dollars`, which is $1250 for NQ. That
  is a signal band, not a display band, and not the band §36.6 wants normalisation computed over.
- It stores `dict[float, int]`, which cannot become a `Uint16Array` view without a per-column gather.

Option B, sampling at the bridge, is mis-costed by the register's own table. **The C# bridge has no book
class at all**: no `BookState` or equivalent anywhere under `services/rithmic-bridge/src/`, and
`MessageRouter.HandleMbp` at `:253-298` copies levels straight to NATS. "Sample at the bridge" therefore
means building a second book in C#, which would produce two books over one wire.

**The recorded reason the column stream is the right decomposition**, which neither rev 1 nor either
council leg stated: **a column frame is stateless.** That is precisely what makes F10's drop-and-coalesce
legal. A normalised-delta relay would be cheaper on the wire (32.8 KB/s against 82 KB/s) and is still the
wrong shape, because a delta relay is stateful, so a dropped frame is silent corruption rather than an
honest gap, and the entire integrity argument collapses with it. Bandwidth is not why.

### 3.2 Design decisions that follow

**D3. Sampler placement and cadence.** New package `src/booksmart/heatmap/` with `column.py` (pure
encoder, no I/O), `sampler.py` (`ColumnSampler`) and `divergence.py` (D21). Constructed in
`src/booksmart/main.py` next to `order_book = OrderBook()` at `:1862`, because it needs
`product_spec.tick_size` (available at `:1992`); passed to `WebSocketServer(...)` alongside the existing
`order_book`. Cadence **50 ms (20 Hz)**, which is §6's L0 and matches every downstream number in the
study.

**D4. Contiguity is by address, and the address is fully specified.** Rewritten for council item 6.

> 🔀 **SUPERSEDED BY D25, rev 4.** The wire frame is BKH2, and BKH2 carries no `column_idx`. Everything
> below that derives from `day_start_ms` is retired along with it: the two-line derivation, the
> impossible-negative argument, the u32 range note, the rollover paragraph, and the
> `absIdx % 1_728_000 === column_idx` integrity check. **What survives is the one line the rest of the
> plan actually uses**, and it survives because BKH2 already carries `epoch_ms` at offset 8: the
> absolute address is `absIdx = Math.floor(epoch_ms / 50)`, about 3.57e10, exact in a JS `Number`.
> Step 3.2 states the live form, `Math.floor(column.ts / 50)`. The rejected CME-session anchor at the
> bottom of this block also survives, since it is a rejection of a *different* address and rejecting
> `column_idx` does not resurrect it. The integrity check has no replacement and needs none: it
> compared two encodings of one timestamp, and there is now only one.

```
day_start_ms = now_ms - (now_ms % 86_400_000)      # UTC midnight of the sample's own day
column_idx   = (now_ms - day_start_ms) // 50       # range 0 .. 1_727_999
```

- **Source: derived per sample from `now_ms`.** No state, no latched anchor, no timezone database, no
  DST branch. `session_open_ms` as a name is retired; the field is `day_start_ms` and it is a function of
  the sample, not a constructor argument.
- **The negative case is structurally impossible.** `now_ms % 86_400_000 <= now_ms` for any non-negative
  `now_ms`, so `column_idx >= 0` always and the `struct.error` on `<I` the council raised cannot occur.
  Pinned by a test at `day_start`, `day_start + 1` and `day_start + 86_399_999`.
- **Range fits u32 with three orders of magnitude to spare**: 86,400,000 / 50 = 1,728,000 per day.
- **Rollover is unambiguous and costs nothing.** At 00:00:00Z `column_idx` returns to 0. The frame already
  carries `epoch_ms` (u64, offset 12), so the day is on the wire. The client derives an **absolute**
  address `absIdx = Math.floor(epoch_ms / 50)`, about 3.57e10, exact in a JS `Number` (safe to 2^53), and
  uses it as the per-slot generation of D17. The ring slot is `column_idx % 2400`, and since
  `1,728,000 % 2400 === 0` the day boundary lands on slot 0, so the ring is continuous across midnight
  and **no history is discarded there**.
- **Cheap client-side integrity check:** `absIdx % 1_728_000 === column_idx`. A mismatch means an
  inconsistent header; drop the frame.
- **Why not the CME session open.** It would need a timezone database and a DST branch for a field whose
  only job is to be a dense monotonic address. Recorded rejection, not an oversight.

A late event loop emits one column at the current index and the skipped indices are simply never sent.
The renderer sees the hole and scars it. Duplicating the last state across a 2-second stall would invent
2 seconds of book. This also gives live and history one shared monotonic index (§6) for free.

**D5. The frame carries sizes only. No count plane.** Nothing downstream of *this wire* can read a
fabricated `order_count`, because it is not on it.

Claim narrowed per a council minor. Rev 2 said this "discharges integrity contract item 3
structurally", which overstates it in a way worth correcting rather than defending: item 3 requires
that `order_count` be reported unavailable **and carry provenance**, and D5 only removes it from the
heat frame. `feeds/rithmic/order_book.py:363` still writes a fabricated `order_count=1` on every MBP level and every
other consumer still reads it. This decision keeps the heatmap out of that problem; it does not solve
it. Risk 2 holds the actual fix, finished but unapplied.

> 🔀 **D6 IS SUPERSEDED BY D25 (§0.5.3), 2026-08-20. The wire format is BKH2.** The table below is
> BKH1 and describes nothing that exists: there is no BKH1 encoder in `src/`, and `column.py` shipped
> BKH2 with a 40-byte header, a **sparse** payload, no `column_idx`, and four fields BKH1 does not have
> (`level_count`, `dropped`, `tier`, `source_count`). The authoritative frame table is in
> `tasks/book-persistence-plan.md`, with the two codecs at `src/booksmart/heatmap/column.py` and
> `frontend/src/features/heatmap/bkh2.ts`.
>
> **Kept, not deleted, because two of its paragraphs are the argument D25 had to answer.** The dense
> justification below ("a dense plane uploads with one `texSubImage2D` and no scatter", and the aligned
> zero-copy view at offset 32) is the real cost of D25 and it is not dismissed: it is priced at Step 3.7's
> BENCH 4 live arm, which reports decode time separately from upload time for exactly this reason. **The
> third paragraph survives intact and is now more true, not less:** "absolute tick index rather than a
> per-column offset means the client stores in price units and the texture stays a derived cache" is
> `base_tick`, which BKH2 carries unchanged at the same offset.

**D6. Wire format: 32-byte header plus a dense interleaved `(bid_u16, ask_u16)` plane, little-endian.
SUPERSEDED BY D25.**
Verified correct by the council (`struct.calcsize('<IBBHIQiHHi') == 32`; magic `BKH1` decodes as
`0x31484B42`). One bit added.

```
off  size  type   field        notes
  0    4   u32    magic        wire bytes "BKH1"; as <I that is 0x31484B42
  4    1   u8     version      = 1
  5    1   u8     flags        bit0 RESYNC, bit1 UNSEEDED, bit2 SATURATED,
                               bit3 SUSPECT, bit4 DIVERGED, bit5 UNCONFIRMED
  6    2   u16    symbol_id
  8    4   u32    column_idx   day-relative, per D4
 12    8   u64    epoch_ms     sampler wall clock at column close
 20    4   i32    base_tick    absolute tick index of row 0
 24    2   u16    row_count    1024, or 0 for a header-only frame
 26    2   u16    scale_ref    p99 of non-zero in-band level size
 28    4   i32    mid_tick     mid price in ticks, for the price line
 32   ...         payload      row_count x (bid u16, ask u16)
```

Dense, not sparse, because a dense plane uploads with one `texSubImage2D` and no scatter, which is the
point of the whole GPU design. Header length 32 is a multiple of 4, so `new Uint16Array(buf, 32,
row_count * 2)` is aligned with no copy. Absolute tick index rather than a per-column offset means the
client stores in price units and the texture stays a derived cache.

**D7. Band: `row_count = 1024`, `base_tick = round(mid / tick_size) - 512`, recomputed per column, no
quantisation.** 4096 bytes per column, 82 KB/s at 20 Hz. On NQ at 0.25 that is +/-128 points from mid.
A level outside the band is **dropped, never clamped to the edge row**, because clamping piles distant
liquidity onto one row and paints a wall that does not exist.

**The width is unjustified, and rev 2's justification was a unit error (M4).** It read "comfortably
wider than the measured peak simultaneous depth of 20 to 78 occupied prices". Seventy-eight occupied
prices is a **count**. It says nothing about how far the outermost occupied price sits from mid, which
is the only quantity a band width has to clear. The two are not comparable and no arithmetic connects
them.

So the width is **assumed, on no evidence**, and it stays 1024 only until BENCH 3 reports the
**distance-from-mid distribution** S3 now requires. The band is sized from that measurement, and if the
p99 outermost level sits beyond 512 ticks the band changes at Step 1.6, before Phase 2 hardens the wire
format. Dropping rather than clamping is what makes this safe to get wrong once: a too-narrow band
loses distant liquidity honestly and the out-of-band counters say so, where a clamp would have invented
a wall at the edge row and looked like a finding.

✅ **DECIDED 2026-08-26 AS D426, ON THE OPERATOR'S "go ahead with de10": 1024 STANDS, and it is no
longer assumed. Nothing in this plan changes, and that includes step 3.3a's 1024 re-derive threshold
and step 3.3c's 2400 x 2048 texture, so Phase 3's tests are safe to write against both.**

⚠️ **The paragraph above set a trigger this project cannot evaluate, and noticing that is most of the
decision.** It asks for the **p99** of the outermost level. M4 specified three out-of-band statistics,
count, total size and **max** distance, and `scripts/probe_column_stream.py` computes those three, so
no percentile of the outermost distance has ever been collected. The trigger is also **vacuous**
rather than merely unmet: BENCH 3 reports an out-of-band level on **65.76% of columns**, so the p99 of
the outermost distance exceeds 512 ticks on any tape that has ever run. A test that fires whatever the
market does cannot size a band, so the width is decided on what a band can and cannot do instead.

🔑 **Coverage was never available at any width, which is the finding that dissolves the question.**
NQ's snapshot-seeded book spans 500.0 to 295,370.0 (`docs/heatmap-feasibility.md` §73.1), which at
`tick_size = 0.25` is **1,179,480 ticks**. The WebGL2 guaranteed maximum texture dimension is 2048 and
the operator's own device reports 8192, so covering that book is off by **576x at the device
maximum**. Even at BENCH 3's much smaller live reading, a max out-of-band distance of **2838 ticks**
needs a 5,676-row band and an 11,352-row texture, still above 8192. **The band is a window on the
book, not a cover of it**, so "48.6% of GC's levels and 71.0% of NQ's fall outside it" is not a defect
a width can repair.

📐 **Widening is also the single change most likely to breach A-D21's storage ceiling.** At `136 + 4N`
bytes per column and 115,087.5 columns per product per day across three products, the 7-day
uncompressed figure is `(136 + 4N) x 0.00225088` GiB, so the **8 GiB per-table ceiling falls at N =
855 levels per column**. NQ's seeded book already sits at **N = 642**, three quarters of the way, and
carries 1,574 out-of-band levels; **only 213 of them, 13.5%, need to fall inside a doubled band to
cross the ceiling**, and nothing measured rules that out because the distance distribution was never
collected. Keeping 1024 costs a measured 6.086 GiB on NQ and 6.365 GiB on GC. Doubling costs an
unmeasured amount that is plausibly a breach.

⚖️ **A third cost, smaller but real: doubling leaves the guaranteed WebGL2 floor.** `texRows` is
deliberately double `row_count` so price can drift without an immediate re-derive, so `ROW_COUNT =
2048` means a **4096-row texture**, and the GPU-feasibility step below leans on 2048 being the
spec-guaranteed minimum. The POC would become device-dependent to buy a rounding error of an unbounded
tail.

📌 **What the band actually has to clear, stated because the level counts never bore on it.**
`base_tick = mid_tick - ROW_COUNT // 2` is recomputed **every column**, so +/-512 ticks is measured
from the live mid at each 50 ms sample rather than from a session anchor. In percentage terms that is
GC **+/-1.5%**, ES **+/-2.0%** and NQ **+/-0.44%**. Even NQ's, the tightest of the three, is far
beyond the distance at which a trader reads a resting-liquidity wall, and the per-column re-centring
disposes of the "a day's range exceeds the band" objection outright.

**The last sentence above survives intact and is now load-bearing rather than consoling.** Dropping
rather than clamping (A-D8) is what lets a deliberately narrow band be honest, and A-D6 is what lets
it be reversible: widening needs **no migration and invalidates no stored row**, and `band_ticks` is a
stored per-row column, so a later change is checkable in the data rather than inferred from a deploy
date.

⚠️ **Two limits, neither of which moves the width.** ES still owes its seeded image, and
`docker-compose.yml` sets `BOOK_RESEED_ENABLED: "false"` on ES by design, so it arrives as a rollout
step rather than a restart. A4 step 6's compression harvest has not landed, so whether 6.086 to 6.365
GiB uncompressed is comfortable against 8 GiB is genuinely open. **That ratio, not the band, is the
number to watch.** And DE-19 is de-risked rather than closed: both of its readings, a genuinely deep
book and a decimal-scaling slip, give the same width, so it no longer gates this.

**D8. Normalisation is band-scoped by construction (§36.6).** `scale_ref` = p99 of the last 50,000
non-zero in-band level sizes, recomputed every 200 columns (10 s), clamped to `[1, 65535]`. Window and
percentile are **assumed**; BENCH 3 reports the distribution.

*The conclusion stands; one argument for it is withdrawn.* Rev 2 added that band scoping stops "the
714x cross-instrument depth span" leaking into the palette. It cannot occur: each Python process serves
exactly one instrument, which D12 asserts three decisions later, so there is no cross-instrument span
to leak. The 714x figure is also a ratio of level *counts*, not level *sizes*, so it would not bear on
size normalisation even between instruments. Band scoping is right because the palette should be
computed over what is displayed; that is the whole of the reason.

**D9. Saturation is flagged, not silent.** A level above 65,535 clamps and sets bit2. A silent clamp is
the same failure mode as an edge clamp.

**D10. Seeding state lives on `OrderBook`, and it is derived from the condition.** Rewritten for council
item 4 and corrected by §46.3.

Three states, not two:

| State | Meaning | Render |
|---|---|---|
| `SEEDED` | A `SNAPSHOT_IMAGE` has been consumed and nothing has reset the book since. | Normally. |
| `UNSEEDED` | A reset happened and no image has arrived since, within the bounded wait. | Nothing, with an explicit on-canvas state. `UNSEEDED` bit1 set, `row_count = 0`. |
| `UNCONFIRMED` | Still no image after `seed_wait_ms`, but MBP deltas are arriving. | The book, with an explicit "unconfirmed" treatment. Bit5 set, `row_count` normal. |

**Six triggers move the book out of `SEEDED`, and none of them is process uptime:**

1. `_MBP_CLEAR` (update_type 1) on the MBP stream. Handled inside `OrderBook`.
2. `_MBP_NO_BOOK` (update_type 2). Handled inside `OrderBook`. §46.4 confirmed this is Rithmic's
   explicit "no book exists" control message and that it already reaches the book.
3. `OrderBook.clear()`, the reconnect path.
4. `NatsFeed.subscribe()` issuing a subscribe command (`nats_feed.py:363`). Explicit call.
5. **A change in the connection generation stamped on the MBP tick itself.** New in rev 3; it replaces
   rev 2's status-edge trigger outright.
6. **A contract roll.** New in rev 3 for M1.

### Why trigger 5 is not a status edge any more (B1, B5)

Rev 2 read `_last_status["state"]` moving out of the healthy set and back in. That is unsound in both
directions and the council found both.

- **It destroys good books.** Status is *published* every 5 s (`NatsPublisher.cs:373`); the 1 Hz figure
  rev 2 quoted is the bridge's internal metrics sampling (`Program.cs:143`), which Python never sees.
  Status travels on `rithmic.status` while the book travels on `rithmic.mbp.*`, and NATS gives no
  ordering across subjects. So the sequence is: bridge reconnects at T, the fresh-connection
  `SNAPSHOT_IMAGE` arrives at T+0.79 s (§22.2's measured NQ latency) and correctly re-seeds, and the
  healthy-return edge is not observed until as late as T+5 s, whereupon it unseeds a book that is
  right. No second snapshot follows, so the book decays to `UNCONFIRMED` and stays there. **Whenever
  seed latency is under the status cadence, and 0.79 s is the measured value against 5 s, this is the
  common ordering, not a race.**
- **It misses bad books, without bound.** A reconnect completing inside one 5 s publish window is never
  observed at all. A bridge-internal Rithmic reconnect does not disconnect Python's NATS feed, so
  triggers 3 and 4 do not fire either, and triggers 1 and 2 depend on CLEAR and NO_BOOK messages
  measured at **zero occurrences in 166,671** (§48). Nothing marks the book, and it renders `SEEDED`
  on stale contents indefinitely. Rev 2's claim that "triggers 1 to 3 cover what status misses" is
  false for exactly this path, and its stated bound of "under one column period" is wrong by an
  unbounded factor.

**The fix, and it is not free.** The discriminator has to travel on the same subject as the data, so
that "this tick came from a connection I have already seeded" is a comparison rather than an inference
about arrival times. Nothing there carries it today: `NormalizedTick` has 25 keys and none is a
connection identity (`SequenceNumber` at `Key(18)` is MBO-only, and `Ssboe`/`Usecs` are exchange
timestamps, which say nothing about our session). So:

- **C#:** one `[Key(25)] public uint ConnectionGeneration` on `NormalizedTick`, incremented on every
  Rithmic connect and stamped on every published tick. Costs a bridge image rebuild; operator
  decision 7.
- **Python:** `OrderBook` records the generation of the tick that last seeded it. A tick whose
  generation exceeds it marks unseeded, once, and the next `SNAPSHOT_IMAGE` on that generation re-seeds.
  There is no edge detection, no clock and no cross-subject ordering assumption anywhere in it.
- Rev 2's healthy set `("STREAMING", "CONNECTED")` disappears with the trigger. Worth recording that
  **the bridge never emits `"CONNECTED"`** at all: the only values are `"CONNECTING"`
  (`BridgeMetrics.cs:91`) and the three at `Program.cs:130-132`. Harmless in effect, but it is evidence
  that trigger 5's producer was never traced, which is the same omission underneath B1 and B5.

### Trigger 6, the contract roll (M1)

`roll_contract` (`nats_feed.py:512-561`) subscribes the new instrument's subjects first and, by its own
docstring at `:520-521`, leaves the old NATS subscriptions live; `:560` only discards the old key from a
tracking set. `_on_instrument_change` (`main.py:2195-2262`) resets nine subsystems and **never touches
`order_book`**, whose `_levels` is keyed `(price, side)` with no instrument dimension
(`order_book.py:38`). So old-contract and new-contract deltas mutate one book, at prices that on NQ
often sit inside D7's band, and rev 2 fired no trigger for any of it. The heatmap painted the mixture as
confirmed-good until the new contract's snapshot cleared `_levels` between 0.6 s and 23.6 s later.

§53 makes it worse than the docstring reads. `UnsubscribeMarketData(oldSymbol)` is one of the calls that
never worked, so the retired contract was not merely draining a queue, it was **still being produced**
by Rithmic for the life of the bridge session.

The roll therefore calls `mark_unseeded()`, and queued events for the retired symbol are dropped rather
than applied.

### The bounded wait, and why its evidence is now in doubt

Rev 2 justified a bounded wait, rather than the council's pure latch, on §46.3: a second subscribe to an
already-subscribed contract returns no snapshot at all, so a pure latch would render nothing for the
rest of the session, silently and indistinguishably from a dead feed.

**§53 undercut that evidence and the plan has to say so.** Every re-subscribe in §46.3 followed an
unsubscribe from the same probe, and every one of those unsubscribes was rejected by Rithmic with
`rp_code 1010, update bits field is missing`. The subscription never dropped. What §46.3 measured was a
**duplicate subscribe on a stream Rithmic still held**, which is owed no image and gets none, and its
own text records the tell: deltas kept flowing "because they are broadcast to a stream Rithmic still
considers live".

The bounded wait is kept, because a design that hangs forever on a missing message is wrong whether or
not this particular lever works, and §22.2's snapshot-on-every-reconnect is a handful of observations.
But its *rationale* is now "no message is guaranteed", not "we measured that none arrives". **Step 0.2a
settles which.**

`seed_wait_ms = 30_000`, sized from §44.1's measured 0.6 s to 23.6 s seed latency, clearing the measured
worst case by 27 percent. *Not measured and it matters:* that range is a handful of observations, so
30 s is a defensible starting value, not a calibrated one. The sampler counts its own escalations to
`UNCONFIRMED` so the rate is observable in production rather than inferred.

### The absorbing state, which is the half of B2 that survives either measurement

Whatever Step 0.2a returns, `UNCONFIRMED` must not be a one-way door. Rev 2 made it one: `_seeded` is
set True **only** in the `_MBP_SNAPSHOT` branch (`order_book.py:193-206`), and on the measured daily
path a snapshot never arrives, so every trading day the book went `SEEDED` to `UNSEEDED` to
`UNCONFIRMED` and stayed there until the process restarted. The market-hours supervisor logged
"Market feeds disconnected: market_closed" at 20:15:09Z and again at 21:00:12Z with bridge
`reconnects: 0` across both, `disconnect_market_feeds` reaches `reset_market_runtime_state` which calls
`order_book.clear()` (trigger 3), and the reopen calls `feed.subscribe(...)` (trigger 4). Zero type-3
messages were measured in steady state on all three products.

So `seed_state` is a function of the current condition, not a latch, and S5 now carries the bound that
a routine reopen must reach `SEEDED`. If Step 0.2a shows the fixed unsubscribe does produce a snapshot
on the next subscribe, the reopen re-seeds on its own and this is closed by mechanism. If it does not,
the book is genuinely unconfirmed for the session and the *renderer* must keep saying so, which is
honest, but it is then a product-level STOP to take to the operator rather than a state to ship
quietly, because a heatmap that is permanently unconfirmed every session after 20:15Z is not a
heatmap.

Implementation on `OrderBook`: `_seeded: bool`, `_unseeded_since: float | None`, `_seed_generation: int`,
`is_seeded()`, `seed_state(now_mono)` returning one of the three states, and `mark_unseeded()`. `_seeded`
is set True only in the `_MBP_SNAPSHOT` branch at `order_book.py:193-206`, and False in `clear()`
(`:154-165`) and the `_MBP_CLEAR` / `_MBP_NO_BOOK` branch (`:185-191`). Rev 1 cited `:172-185`, `:138`
and `:164`, which `ca993d8` shifted.

Consequence to state plainly: under `FEED_MODE=synthetic` there is no MBP and no snapshot, so the heatmap
renders nothing by design. Frontend tests use checked-in binary fixtures, not the live pipeline.

**D11. On any of the six triggers, `mark_unseeded()` only. Do not `clear()`.** Clearing the shared book
would blank it for the analytics pipeline for up to the measured 23.6 s and emit spurious level-removal
events on the live signal path. `mark_unseeded()` affects the render layer only. Clearing the shared book
on a reconnect is a separate operator decision, because it changes signal behaviour.

**D12. Item 2 mechanism 2 is delivered as marking, not re-seeding, and the marking latches.** Rewritten
for council item 4.

- **Two counters, and specifically not the one rev 2 led with (B4).** Watch
  `_dropped_from_queue_by_type["mbp"]` (`nats_feed.py:193`) and `_deserialize_drops_by_type["mbp"]`
  (`:194`, incremented at `:956` and `:974`). A MessagePack failure corrupts the book exactly as much as
  a queue eviction, which is why rev 1's two-counter set was wrong in the other direction.

  **`_queue_overflow_drops_by_type` is dropped from D12 entirely**, and this is the council's cleanest
  finding. `_enqueue_event` increments it at `:985-988` on the `QueueFull` path **before** deciding what
  to shed. A non-BBO event then evicts the oldest queued event at `:1008-1012`, counted separately and
  by the *evicted* event's type, and re-enqueues at `:1016-1017`, which with `maxsize > 0` cannot fail.
  So an MBP arriving at a full queue **always survives** while stamping
  `_queue_overflow_drops_by_type["mbp"] += 1`. Rev 2 set `SUSPECT` "on any increase in any of the
  three", making it a **guaranteed false positive that fires precisely when the book is intact** and,
  under rev 2's latch, permanent. The mirror error holds too: the event actually evicted is usually a
  trade, so `_dropped_from_queue_by_type["trade"]` rises under MBP pressure with the book fine, which is
  why the two surviving counters are read **per type** and not in aggregate.
- **SUSPECT latches until the book is re-seeded, and B3's complaint is answered by ruling it rather
  than by softening it.** Set on any increase in either surviving counter; cleared **only** when the
  book takes a `SNAPSHOT_IMAGE`. The contract says a level that lost its increment stays wrong until
  re-seed, so marking one column and rendering the next 2,399 as clean would be the same dishonesty
  this design refuses to commit about gaps.

  The council's objection is that a snapshot does not occur in steady state, so the first firing is
  permanent and the flag degenerates from a per-incident marker into a session-lifetime latch. That is
  correct as an observation and the ruling is: **if no re-seed happens, the book really is suspect for
  the session, and a permanent flag is the true statement about it.** A bounded decay back to clean
  would assert something nobody measured, which is the failure mode this whole design exists to refuse.

  Two things make that ruling defensible rather than convenient, and neither was true in rev 2. B4 is
  fixed first, so `SUSPECT` now fires rarely and truthfully instead of on every queue-full event; a
  permanent latch on a spurious trigger would have been indefensible. And Step 0.2a is measuring
  whether a re-seed lever exists at all, so "cleared by re-seed" stops being a clause with no referent.
  If the lever does not exist, the honest response is the same STOP D10 names, not a decay.
- **Attribution is by construction.** `main.py:6065` subscribes exactly one instrument per process
  (`await feed.subscribe([active_instrument])`), so a `"mbp"` drop in the NQ process is NQ's. This is
  also why integrity contract **item 4's Python half is already satisfied**: the four dicts do not need a
  symbol dimension when the process already carries one. Item 4's remaining half is the C# side
  (`IncrementNatsDroppedTicks()` and the uncounted `NatsPublisher.cs:293-300` serialize failure). Rev 2
  put that out of scope because branch B never rebuilt the bridge. **That reason is gone and the ruling
  is not.** Under branch A the image is rebuilt at Step 0.11a, so the counter would now cost one method
  in a file already being edited. It stays out of scope anyway, on the different and weaker ground that
  it is a NATS-publish concern with no bearing on the heatmap's correctness, and widening a plan because
  a door happens to be open is how a POC turns into a sprint. **Finished but unapplied, for the
  operator:** if it is wanted, it is one increment at the `catch` around `NatsPublisher.cs:293-300` plus
  the existing `IncrementNatsDroppedTicks()` call site, pinned by a `dotnet test` arm asserting the
  counter moves on a forced serialize failure. Say so before Step 0.11a and it costs nothing extra.
- It does **not** force a re-seed, for the reason in operator decision 4.

**D13. Transport reuses the existing queue machinery, but heat gets its own one-slot mailbox.** Rewritten
for council item 7 in rev 2, because rev 1's backpressure claim was false; rewritten again for M2 in rev
3, because rev 2's replacement was a 40-deep deque that replays oldest-first.

`_QueuedOutboundMessage.message` (`server.py:195-201`) widens from `str` to `str | bytes`;
`_make_outbound_message` (`:806-813`) and `_broadcast` (`:993`) widen with it; and `_send_to_client`
(`:629`) gains a three-line early branch that sends bytes untouched, before `_encode_binary` (`:620`)
calls `json.loads` on them.

**What rev 1 got wrong:** `self._client_hot[websocket] = deque(maxlen=self._outbound_queue_size)`
(`:570`) is **one** deque shared by every hot type, and `_HOT_EVENT_TYPES` (`:227`) is
`{"TRADE", "PRICE_TICK", "DEPTH_SNAPSHOT"}`. Adding heat at 20 Hz to that deque does not "keep the 256
newest columns"; it keeps the 256 newest hot messages of any type, and heat dominates `DEPTH_SNAPSHOT` at
4/s in any stall. The unnamed consequence runs the other way: a slow client would lose TRADE and
PRICE_TICK frames it previously received. That is a trade-tape regression introduced by a display
feature, and it is not acceptable.

**The fix:** a third per-client slot, `self._client_heat`, created and torn down alongside `_client_hot`
(`:348`, `:510`, `:570`, `:608`). `_enqueue_for_client` (`:825-851`) routes on the event type;
`_drain_client_queue` (`:853`) drains `control`, then `replay`, then `hot`, then `heat`, so heat is the
lowest priority and a stall can never starve the trade tape.

**It is a one-slot mailbox, not a 40-deep deque, and rev 2 had this exactly backwards (M2).** Rev 2
specified `deque(maxlen=40)` and justified it with F10: "a client that stalled for 12.8 s should resume
at the current book, not replay 256 back-dated columns", and "F10's drop-and-coalesce says the newest is
what matters". But `_drain_client_queue` drains with `popleft()` (`:869`, `:871`, `:873`), so a FIFO
deque replays the **oldest** 40 first. Going from 256 to 40 shortened the replay without changing its
direction, which is the opposite of the rule cited to justify it. The sustained case is worse than the
stall it was designed for: a client draining 15 frames a second while 20 arrive holds the deque
permanently full and renders a book permanently 2 s stale, never catching up, with no symptom other
than a heatmap that is quietly always late.

A single overwritten slot is what F10 actually rules. The newest column replaces whatever is pending;
the replaced one is **counted**, not silently dropped, per M3 and S6, and BENCH 3 reports the eviction
count. A healthy client evicts zero.

`HEAT_QUEUE_SIZE` disappears with the deque. If BENCH 4 shows a one-slot mailbox is too aggressive, the
next size up is a small deque drained **newest-first**, not a larger FIFO.

**D14. Heat frames are never buffered or persisted, and the guard is a registry assertion.** Corrected
per council minor.

Rev 1 added the heat type to `_PERSIST_EXCLUDED_TYPES` (`:277`) and proposed
`test_heat_frames_are_never_persisted`. Both are dead: `_broadcast` never calls `_buffer_message`;
`_buffer_message` (`:640-652`) early-returns for a type in neither `_LATEST_ONLY_TYPES` nor
`_history_buffers`; so the `_PERSIST_EXCLUDED_TYPES` line could never execute and the test could never
fail. Rev 1's rationale was also wrong: `DEPTH_SNAPSHOT` is in `_PERSIST_EXCLUDED_TYPES` **because** it is
in `_LATEST_ONLY_TYPES` (`:230`), which is what makes `_buffer_message` reach the persist call at all.

**Replacement:** add nothing to `_PERSIST_EXCLUDED_TYPES`, and guard with a registry assertion that can
actually fail: `HEAT_COLUMN` is in neither `_LATEST_ONLY_TYPES` nor `_history_buffers` nor
`_HISTORY_TYPES` nor `TOPIC_FILTER_BYPASS`. It fails the moment somebody adds it.

**D15. Client discriminates on the 4-byte magic in `decodeFrame`.** Verified by the council:
`msgpack.packb` of a dict never emits `0x42` as byte 0 (it emits `0x8n`, `0xde` or `0xdf`), checked at
n = 0, 1, 15, 16, 100, 70000. `frontend/src/services/ws/codec.ts` gains a magic check before
`msgpackDecode`. **`frontend/src/services/auth/login.ts:80` is a second caller of `decodeFrame`** and must
be checked when the signature changes; `tsc --noEmit` catches it, so it costs a surprise rather than a
defect. The worker posts heat frames on a new `WorkerMessage` variant with the `ArrayBuffer` in the
transfer list, so it moves zero-copy.

**D16. Client-side texture mapping is one memcpy, not a gather.** Verified by the council against 4,225
brute-forced configurations including 2,120 disjoint and 380 exact-touch, zero mismatches.

```
srcStart = max(0, viewportBase - frameBase)
dstStart = max(0, frameBase - viewportBase)
count    = min(rowCount - srcStart, texRows - dstStart)
if (count > 0) scratch.set(payload.subarray(srcStart*2, (srcStart+count)*2), dstStart*2)
```

Zero the reusable scratch first, then one `texSubImage2D` of the scratch into the ring column.

**D17. Texture and ring sizing, with a per-slot generation.** Rewritten for council item 8.

`texRows = 2048` (double `row_count`, so price can drift without an immediate re-derive); ring = 2400
columns = 2 minutes at 20 Hz. GPU: 2048 x 2400 x 4 = 19.7 MB `RG16UI`. CPU ring: one flat
`Uint16Array(2400 * 1024 * 2)` at 9.8 MB, plus parallel `Int32Array` of base ticks, `Float64Array` of
epochs, `Uint8Array` of flags and **`Uint16Array(2400)` of per-slot `scale_ref`**. Re-derive the whole
texture from the CPU ring when the newest column's `base_tick` leaves the middle 1024 rows.

**The `scale_ref` array is new in rev 3 and it is a correctness fix, not a size tweak (M5).** D6 puts
`scale_ref` on the wire per column, at header offset 26, and rev 2's ring then stored every other
per-column field and dropped that one. With raw sizes in an `RG16UI` texture, normalisation is
therefore a single current uniform, so each recompute (every 200 columns, 10 s, per D8) **retroactively
re-colours the entire two-minute visible history**: a wall of liquidity 90 s old brightens or dims
because the p99 moved now. The re-derive path rebuilds the texture from the CPU ring, so the value could
not be recovered later either; it was gone the moment it was not stored. Normalise per column, at sample
time or per texel in the shader, from the slot's own `scale_ref`.

**What rev 1 got wrong:** it used `0xFF` in the flags array as an initial fill meaning "never received",
and nothing re-armed a slot on wrap. After 2,400 columns a skipped index leaves the previous cycle's
payload in place, and the renderer draws two-minute-old liquidity where the scar belongs. A jump of
exactly 2,400 lands on the same modulo slot. Step 3.5's mutation ran on a fresh engine where the initial
fill was intact, so it passed for a reason that does not generalise.

**The fix:** a `Float64Array(2400)` of absolute indices, `slotIdx`, initialised to `-1`.

- On write: `slotIdx[absIdx % 2400] = absIdx`, where `absIdx = Math.floor(column.ts / 50)`.
  `Float64Array` and not `Int32Array` because `absIdx` is about 3.57e10; a JS number holds it exactly.
- On read: a slot contributes only if `slotIdx[slot] === expectedAbsIdx` for the column being drawn.
  Anything else is a hole and renders as a scar.
- On a forward jump of 2,400 or more **in `absIdx`**, or any backward jump **in `absIdx`**, refill
  `slotIdx` with `-1`.

> 🔀 **AMENDED BY D25, rev 4, and the amendment makes this rule simpler rather than weaker.** Both the
> slot and the generation now come from `absIdx`, because BKH2 carries no `column_idx` for the slot to
> be taken from. Two consequences. **The `% 2400` on write is now the same arithmetic as the read**, so
> the pair cannot drift; rev 3 had them keyed on two different indices that agreed only because
> `1,728,000 % 2400 === 0`. **And the midnight case is gone**, so the paragraph that used to end this
> block is retired: it warned that wiring the reset rule to `column_idx` would clear the ring nightly
> at 00:00:00Z, which was a real trap when the two indices existed side by side and is not a trap when
> only one does. That warning is not lost, only relocated to where it can still fire: **Step 3.2's
> mutation arm now points at a backwards `ts` rather than at a midnight rollover**, since a backwards
> jump is the one surviving way to reach the refill branch. The `Float64Array` reason is untouched and
> is now load-bearing in two places rather than one, because `absIdx` is the slot as well as the
> generation.
- The flags `Uint8Array` keeps only its per-column flag byte. It stops being the hole mechanism.

Tested at five arms in Step 3.5: before wrap, after wrap, exactly 2,400, more than 2,400, and an index
reset.

**D18. Palette: one intensity ramp on `bid + ask`, no side hue, for the POC.** Bid and ask never share a
price in a non-crossed book, so one plane's worth of information suffices and it matches the reference
product. Side colouring is a later choice.

**D19. Phase 3 mounts the engine on a dev-only route, not a section.** Keeps F12 genuinely open. Does not
touch `frontend/src/app/sections.ts`.

**D20. `DepthStreamer` / `DEPTH_SNAPSHOT` is not deleted.** Nothing consumes it (`topics.ts` records it as
subscribed nowhere in v2), so this plan replaces nothing in use. It is pre-existing dead code with
five-plus test files and a `ws_contract.json` entry. It does cost a 20 Hz poll and a 4 Hz JSON broadcast
on the live loop for zero subscribers; that is a one-line operator item, not this plan's work.

**D21. Mechanism 3 is scheduled, at §40.5's 750 ms, on its own flag bit.** New in rev 2, for council
item 4.

Mechanism 3 is BBO divergence detection: the reconstructed book's best bid and ask compared against the
independent `rithmic.bbo.{symbol}.{exchange}` stream. It is the **only** mechanism that would have caught
the single real loss event on record, the NATS restart producing a 51,750.8 ms divergence episode, which
increments none of D12's three counters because the messages never arrive to be dropped.

- **Threshold 750 ms**, from §40.5. Across 900 s of healthy tape carrying about 10,200 divergence
  episodes, the longest was 465.8 ms; 750 ms clears it by 61 percent where 500 ms clears it by 7. Both
  produce zero false re-seeds, so the count does not separate them and margin does. The cost is 250 ms of
  extra detection latency against a 51.75 s event, which is one percent of the thing being detected.
- **Sampled at the column cadence**, not per BBO event. 750 ms is 15 column periods, so 50 ms sampling
  loses nothing, and the sampler already reads the book. No new task.
- **Its own bit4 `DIVERGED`, not folded into SUSPECT.** A counted drop and an uncounted divergence have
  different causes and different remedies, and collapsing distinguishable states is what this design is
  built to avoid.
- ⚠️ **`dwell_ms` is RULED at 100, 2026-08-14.** The 750 below is superseded; see the rulings box near the
  top of this file. Build it as `dwell_ms=100`.
- **Module:** `src/booksmart/heatmap/divergence.py`, `BboDivergenceMonitor(book, dwell_ms=750)` reading
  `book.get_bbo()` and the book's best bid and ask off the same object. It belongs to the feed in the
  long run; it is here because the heatmap is its only consumer today. If a second consumer appears it
  moves. **Read the touch with `min()`/`max()` over `_levels`, not `get_depth(1)`**, per a council
  minor: `get_depth` sorts both whole sides to take the top one (`order_book.py:283-290`), which is the
  same O(n log n)-at-20-Hz shape Step 1.4 adds `iter_band` to avoid, and rev 2 reintroduced it one
  decision later.
- **Suppressed while MBP drops are rising (M8).** Under queue overflow an incoming `BBOEvent` is shed
  and the queue left alone (`nats_feed.py:1004-1006`), while an MBP evicts the oldest event and is
  enqueued (`:1008-1017`). So under saturation the reconstructed book stays **current** while
  `get_bbo()` goes **stale**, and the monitor fires `DIVERGED` at the moment of maximum load, on a book
  that is fine. It co-fires with what rev 2 would have flagged as `SUSPECT` from the same overflow. The
  flag is therefore suppressed, and the suppression itself recorded, while **either** counter is rising:
  `_dropped_from_queue_by_type["mbp"]`, which says the book may be corrupt, **or**
  `_queue_overflow_drops_by_type["bbo"]`, which says the quote went stale. The second is the one that
  actually causes the false positive, and it can rise on its own: a burst that sheds quotes without
  evicting a queued MBP moves the BBO counter and leaves the MBP counter flat. Suppressing on the MBP
  counter alone would therefore miss the exact case this bullet exists for. Risk 6 stated this asymmetry
  backwards and is corrected.
- **This does not contradict D12.** D12 drops `_queue_overflow_drops_by_type` from the `SUSPECT` watch
  because its **`"mbp"`** key is a guaranteed false positive: an MBP that stamps it is re-enqueued two
  lines later and survives. Its **`"bbo"`** key has the opposite property, because a shed quote returns at
  `nats_feed.py:1006` and is never re-enqueued, so that key counts a real loss. Same counter, two keys,
  two different truths. Read per key, never in aggregate.
- **It counts its own firings**, per §40.5's requirement that the false-positive rate be observable in
  production rather than inferred from a table.
- *Not measured and it matters:* 750 ms is NQ on one connection. It should be re-measured on ES and GC
  before being treated as a product constant, GC especially, since a thinner book may not interleave
  like NQ's.

**D22. The sampler's clock is an absolute target, not a naive sleep.** New in rev 2, for council item 5.

`asyncio.sleep(d)` sleeps *at least* `d`, so a loop built on `await asyncio.sleep(0.05)` behind a
wall-clock index misses indices by construction:

```
naive sleep(0.05)   wall 12236.5 ms  expected idx 245  emitted 200  MISSING 45 (18.4%)
drift-corrected     wall 10009.3 ms  expected idx 201  emitted 200  MISSING  1 ( 0.5%)
```

Windows timer granularity inflates that magnitude; on Linux at a ~51 ms achieved period it is roughly 2
percent, still 0.4 self-inflicted scars per second on a healthy loop. That poisons S3, S4 and S6, and
Risk 4 in rev 1 attributed the result to event-loop health, which points a diagnostician away from the
plan's own loop.

```python
t0 = time.monotonic()
period = 0.05
k = 0
while self._running:
    k += 1
    delay = t0 + k * period - time.monotonic()
    if delay > 0:
        await asyncio.sleep(delay)
    elif delay < -period:
        # More than one period late. Resynchronise to the clock rather than
        # emitting a burst of back-dated columns.
        k = math.floor((time.monotonic() - t0) / period)
        continue
    ...sample, encode, broadcast...
```

The model rev 1 copied, `_depth_broadcast_loop` (`server.py:1484`), is fine as it stands, because
`DEPTH_SNAPSHOT` carries no wall-clock index. The defect is imported by putting a naive sleep behind an
absolute index.

**The loop lives in exactly one place, and rev 2's version could not have measured itself (G10).** Rev 2
wrote this clock into `_heat_broadcast_loop` in `server.py` at Step 2.4, and gave BENCH 3, at Step 1.6,
the job of answering whether the clock holds on Linux under load. But BENCH 3 runs a *probe*, one phase
earlier, which would have had to write its own loop; nothing said it had to be this one. A probe using a
naive sleep would have measured the probe and certified nothing about production, and the dependency was
stated in prose and absent from the step order.

So the loop moves into `src/booksmart/heatmap/sampler.py` as **`ColumnSampler.run(emit)`** in Step 1.4,
and both `scripts/probe_column_stream.py` and `_heat_broadcast_loop` call it. BENCH 3 then measures the
production loop by construction rather than by an implementer's good judgement.

Pinned by a test on a fake clock: a jump forward of 1 s produces **one** column at the new index, not 20
back-dated ones. BENCH 3 reports the achieved period distribution, which is what actually answers the
council's open question about Linux, and S3 now bounds it rather than merely reporting it.

**D23. The heat topic is registered, and the loop is gated on somebody watching.** New in rev 2, for
council item 7 and a council minor.

`HEAT_COLUMN` is added to `VALID_TOPICS` (`server.py:154`). This is not cosmetic. `_handle_subscribe`
(`:1205-1214`) rejects the **whole** request on one unknown topic and leaves `_client_topics` untouched,
and `_topics_allow` (`:815-823`) returns `True` for every event type when no set was recorded. So a dev
route subscribing to an unregistered heat topic would be rejected, fall through to all-topics, and the
heatmap would render correctly while also receiving every other stream. It works, which is the worst
available symptom.

Separately: rev 1's loop sampled, encoded 4 KB and broadcast at 20 Hz with the topic filter downstream,
so the live trading process paid permanent 20 Hz work for a dev route nobody had open. The loop now
checks for at least one client subscribed to `HEAT_COLUMN` before sampling. One condition, pinned by a
test asserting `sample()` is not called with zero subscribers.

⚠️ **The paragraph above was correct and was NOT IMPLEMENTED, and that is a sharper finding than the
one the council reported. Recorded 2026-08-21, closed at `339f2104`.** Blocker B2 was written up as
Step 2.4a's design contradicting Step 2.8's deploy argument. Both of those disagree with **this**
decision, which is older than either and specifies the fix to the sentence: the gate is *before
sampling*, it is *one condition*, and it is *pinned by a test asserting `sample()` is not called
with zero subscribers*. What shipped at Step 2.4 put the check at `broadcast_heat_column`, which is
after the sampling and gates only the fan-out, and the named test was never written.

🔑 **So the lesson is not that two documents drifted apart. It is that a decision naming its own
acceptance test was implemented without that test, and nothing downstream noticed for four steps.**
The three arms that close it are in `tests/heatmap/test_sampler.py` and the identity arm is
`test_the_cost_gate_is_the_servers_own_subscriber_check` in `tests/heatmap/test_store_wiring.py`.
When a decision here names a test, that test is the deliverable, not a suggestion.

**The client side of the topic is ruled here, because rev 2 left it with no type story at all (G6).**
`ConnectionManager.subscribe` takes `readonly ContractEventType[]`, a union generated from
`frontend/contract/ws_contract.json` (`frontend/src/types/events.ts:2,17`), so the dev route cannot
subscribe to a topic the contract does not name. Two branches were available and rev 2 picked neither.

**Ruled: keep `HEAT_COLUMN` out of `ws_contract.json` and cast at the call site**, following the
existing precedent at `frontend/src/services/ws/topics.ts:26` (`'KILLZONE_UPDATE' as ContractEventType`).
The alternative, adding it to the contract, drags in three obligations for something that is not a
contract event: `contract.test.ts:29`'s `toHaveLength(29)` fails, `:44` demands a
`buildEvent('HEAT_COLUMN', …)` fixture, and `tests/websocket/test_frontend_contract.py:200` demands a
Python serializer fixture. A binary frame discriminated by a 4-byte magic is not a JSON contract event
and should not be described as one to satisfy a type.

> 🔀 **D24 IS HALF REVERSED BY THE OPERATOR RULING OF 2026-08-20, and the half that survives is the
> half that mattered.** Read the row below as written and then read this.
>
> **Struck:** "owns the reader", and "Phase 3 stops being live-only". Phase 3 **is** live-only. The
> operator's words are *"stay live-only, just fix the ingestion seam"*.
>
> **Survives, unchanged and now load-bearing:** the sentence "Phase 3 accepts a history source". D24's
> own paragraph "What Phase 3 does NOT build" is the accurate half and was already right: the producing
> side is part A's, and Phase 3's work is a mount and a source switch. Rev 4 keeps the switch and drops
> the mount.
>
> **What was wrong in my reasoning, named rather than quietly dropped.** D24 rejected this option
> because it "defers the requirement with no document queued to pick it up". That objection was about
> the *queue*, not about the architecture, and the fix for it is to queue a document, which §6 now does.
> Rejecting a design because nobody had written the follow-on yet was the wrong shape of argument.
>
> **What is now measurably better than D24 assumed.** D24 said A7 returns "decoded, dense, upload-ready
> columns in the same layout `mapColumnIntoScratch` already consumes". Half right: A7 does return
> `{ts, header, dense}`, but `mapColumnIntoScratch` does not exist, and the live path as rev 3 wrote it
> consumes a **different** format. That gap is D25 in §0.5, and closing it is the whole of the seam fix.

**D24. Phase 3 accepts a history source and owns the reader. NEW 2026-08-15. Second clause REVERSED
2026-08-20.** This is the sentence
`tasks/book-persistence-plan.md`'s open item O1 has been waiting for, and it is written here rather
than there because this plan owns the engine, the texture, the palette and the F12 mount. Phase 3
stops being live-only: it takes stored columns as a second source alongside the live ring, and
building that reader is Phase 3's work, not a later sprint's.

**Why, and the reason is arithmetic that is already in this document.** The ruling box in §1 sets F12
to span the chart's entire viewable range, initially three days. The live ring holds 2,400 columns at
50 ms, which is 120 seconds. So everything older than two minutes can only come from the store, and
the operator's requirement, "market closed, chart opens, last 3 days visible", is unreachable from
the live path by a factor of about 2,160. The two earlier alternatives are both dead on that same
arithmetic: shipping the store as a data-only capability leaves the picture undrawn, and a Phase 3
that only fixes its ingestion seam without using it defers the requirement with no document queued to
pick it up.

**What Phase 3 does NOT build.** The producing half is already owned: `tasks/book-persistence-plan.md`
A7 delivers `fetchHeatmapHistory`, returning decoded, dense, upload-ready columns in the same layout
`mapColumnIntoScratch` already consumes. Phase 3's added work is a mount and a source switch, not a
decoder and not a second engine. **The two-samplers mistake stays refused**: there is still one
encoder, `column.py`, and one engine, this one.

⚠️ **This decision reverses the exclusions at `:248` and `:1690` for history only.** "Live only. No
history" and the out-of-scope list both stand for the LOD pyramid, the tile cache, zoom and trade
bubbles. History alone moves in. Nothing else on either list is affected, and neither line should be
read as still excluding history after this row.

> 🔀 **REVERSED 2026-08-20 with the second clause. §2's "Live only. No history" and the out-of-scope
> list at the end of Phase 3 stand as originally written, history included.** Nothing moves in. Read
> both lines at face value again.

**Handoff state:** accepted here, so `tasks/book-persistence-plan.md` A-D31 is no longer waiting on a
receiving document. That was the failure this item existed to prevent, where each side believed the
other owned the reader.

> 📌 **Still true after the reversal, and this is the part not to lose.** A-D31 is answered: this
> document is the receiving one and Phase 3's engine is where a stored column lands. What changed is
> only *when* that happens. The failure A-D31 existed to prevent was each side believing the other
> owned the reader, and rev 4 does not reopen it, because the reader is built (A5, `repository.py`)
> and the consumer is named (§6's successor). An unowned reader was the risk; an unused one is a
> schedule.

---

### 3.3 Constraint received from the chart gutter redesign

Applied 2026-08-14, from `docs/chart-gutter-redesign-plan.md` §9, which was written to be pasted here and
never was. It is reproduced below as it stands, with two changes and no others: its two citations into this
document are repointed, and they are repointed **to decision numbers rather than line numbers**, because
citing lines into a living document is exactly what let them drift. It cited `:237-242` for D3 and
`:244-267` for D4; at the time of the paste D3 was at `:379` and D4 at `:386`, so both were about 140 lines
stale and would have pointed a reader at D1's ruling text instead.

**Where it binds, stated honestly, because it is not here.** No step in this plan draws a time axis. Phase
3 mounts the engine on a dev-only route (D19, Step 3.5) and the F12 mount is named out of scope at the end
of Phase 3. So this constraint binds **F12's eventual mount and the gutter redesign's own axis work**, not
any step below. It is recorded here because this is the document that owns the 50 ms column, and because
the alternative is that it lives in one section of one plan that nobody opens again.

Two of its claims were re-verified against the source before the paste: `axes.ts:94` is
`const AXIS_TZ = 'Africa/Harare';`, and `ChartEngine.ts:886-915` does step the axis by whole bar indices
(`i += kstep`) and label them from `vb[i].time * 1000`, so a bar time is a whole number of seconds by the
type and therefore a whole number of 50 ms columns. The `gutter-contention.html:644-648` quote is exact.

> ### Hand-off from the chart gutter redesign: the time-axis step must be a whole number of columns
>
> **The constraint, as ruled.** `gutter-contention.html:644-648`: "The real step is not a free choice: it
> has to be a whole multiple of the heatmap's column bucket, or labels land between columns. That number
> is fixed by the renderer, so this ruling sets the intent and the renderer sets the value."
>
> **The bucket, measured.** **D3** (§3.2) fixes the sampler cadence at **50 ms, 20 Hz**. **D4** (§3.2)
> fixes the addressing, as amended by **D25** (§0.5.3):
>
> ```
> absIdx    = Math.floor(column.ts / 50)     # absolute, straight off the frame's epoch_ms
> ring slot = absIdx % 2400
> ```
>
> 1,728,000 columns per day, unchanged. **D25 does not touch this hand-off**, and the reason is worth
> stating so nobody re-derives it: the constraint below is a property of the 50 ms **bucket**, which is
> D3's, and the day-scoped `column_idx` D25 retired was only ever one way of *addressing* that bucket.
>
> **What the renderer must do.** A time-axis label step must satisfy `step_ms % 50 === 0`. Because the
> heatmap's x unit is the 50 ms column, that is the same as saying the step must be a whole number of
> columns. Every natural step passes: 1 s is 20 columns, 5 s is 100, 15 s is 300, 30 s is 600, 1 min is
> 1,200, 5 min is 6,000.
>
> **The one construction that fails it**, and it is the obvious one to reach for: deriving the step by
> dividing the visible span by a target label count. `span / 8` produces an arbitrary millisecond value,
> which lands a label inside a column rather than on its boundary and puts the label out of register with
> the pixels beneath it. So: **choose the step from a ladder of whole-column values; never compute it as a
> division of the span.**
>
> **Two facts that follow from `absIdx = Math.floor(epoch_ms / 50)` and are easy to get wrong.**
>
> 1. Column boundaries are anchored to the **epoch**, not to the session open. A label at a wall-clock time
>    whose epoch milliseconds are not a multiple of 50 lands inside a column. Every whole second is a
>    multiple of 50 ms, so second-aligned labels are safe and sub-second ones need checking.
> 2. `day_start_ms` uses `now_ms % 86_400_000`, which is a **UTC** day boundary. The chart's own axis
>    renders in `Africa/Harare` (`frontend/src/features/chart/engine/axes.ts:94`, `AXIS_TZ`). If the
>    heatmap draws its own time axis it must use that same constant, or the two axes will disagree by the
>    UTC offset while looking equally plausible.
>
> **What is already satisfied and needs no work.** The candle chart's existing time axis steps in whole
> bars (`frontend/src/features/chart/engine/ChartEngine.ts:886-915`), and a bar duration in this product is
> a whole number of seconds, so it is already a whole number of 50 ms columns. The constraint bites only
> where a new axis is written for the heatmap, or where the heatmap borrows a step computed from a pixel
> budget rather than from a time ladder.
>
> **What this hand-off does not decide.** The actual ladder of steps and which one is chosen at a given
> zoom. That is the renderer's call, exactly as the ruling says. This hand-off fixes only the legality rule
> the choice has to satisfy.

### 3.4 The volume and delta profile sprint shares this surface

Added 2026-08-14, and it is the **third** instance of the failure §3.3 opens with, which is why it is being
recorded rather than left to be noticed again. `docs/vp-dp-sprint-plan.md` (760 lines, `4bb2caf`) owns the
volume and delta profile bands. Until this entry, neither plan referenced the other in either direction,
while both draw into the same right-hand gutter of the same chart.

**What binds here.** The profile is **right-anchored and grows leftward**, with the delta sub-band to its
left and a 1 px zero rule at that sub-band's centre (~~`docs/vp-dp-sprint-plan.md:253-254`~~
**`docs/vp-dp-sprint-plan.md:269-270`**, following options
E and F of the layout study, `gutter-contention.html:1319` and `:1342`, both passing `alignRight = true`).

🛑 **CORRECTED THE SAME DAY, AND THE CORRECTION CHANGES THE CAUSE. `:253-254` WAS NEVER RIGHT.** The first
version of this note said the anchor "moved by exactly 16 lines and D336's sweep is what moved it". The
diff says D336 shifted this region by **8** lines (`git diff --numstat` on `30ae902`, hunks at `+7,3` and
`+23,7`). The other 8 are not drift at all: **at `4bb2caf`, the revision this very section pins, line 253
read "VAH, POC and VAL tags move from the band's left edge"**, which is a different bullet. So the citation
was **false on arrival**, D329's third category, and blaming the sweep for it was a right symptom with a
wrong cause, which is the exact failure D323 exists to name. Only half of one is mine.

⚠️ **The sweep half is still a real cost and is kept:** a fix in one file silently breaks every anchor into
that file below the fix. It is just not what happened to most of this one.
The two `gutter-contention.html` anchors were re-checked at the same time and are
**exact**; `:1319` and `:1342` both read `profileBand(m, true, false, true)`, where the second positional
argument is `alignRight`. (A grep for the literal string `alignRight` finds nothing at either line, because
the calls pass it positionally. That grep is the wrong instrument here, and it returns a false absence.)

✅ **The line count above is the pattern to copy, and it is the answer to the problem D334 opened.** "760
lines, `4bb2caf`" is still exactly right, because it names the revision it was measured at; the file is 875
lines today and the citation did not decay. A window fact CAN be cited later, as long as it carries the
commit it was true at. An unpinned size, count, or state claim is the one that rots.
🔑 **And the pin did more than survive: it is what PROVED the neighbouring anchor was wrong.** Because
`4bb2caf` is named here, `git show 4bb2caf:docs/vp-dp-sprint-plan.md` answers what line 253 held on the day
the citation was written, which no amount of reading the file today can. Without the pin, a wrong anchor
and a drifted anchor are indistinguishable, and the natural guess is drift, which is the wrong one here.

📌 **One thing here is no longer hypothetical.** `frontend/src/features/chart/engine/profileBand.ts` exists,
created at `fdcd293` and 421 lines, so the geometry this section says to coexist with is implemented rather
than planned. The 65 px plus 40 px reservation can now be checked against code instead of against a plan.
That direction is an operator ruling, not a preference. Anything in this document that eventually draws or
reserves gutter width has to leave the profile its right-anchored 65 px plus the delta band's 40 px, and
must not assume the profile grows rightward from the plot edge.

**Where it does not bind.** No step below draws a profile, so this changes no step. It is recorded because
this document is the one opened when the heatmap is built, and the geometry it has to coexist with lives in
a plan that was, until now, unreachable from here.

---

## 4. Steps

Build artifacts, stated once.

- **Python image** (`build: .`, serving `booksmart`, `booksmart-es`, `booksmart-nq`, `watchdog`) is
  rebuilt in Phases 0 and 2. Rev 3 said "Phases 0, 1 and 2"; Phase 1 is gone.
- 🔑 **Frontend. REWRITTEN IN REV 4, because rev 3's instruction is now forbidden on this tree.** Rev 3
  said the frontend is `cd frontend && npm run build` into the `frontend/dist` bind mount. **Never run a
  bare `npm run build` here.** `AGENTS.md` records the measurement: `frontend/dist` is bind-mounted into
  the running caddy container and served at the public TLS edge, `package.json:8` sets no `outDir`, so
  vite's default `dist` **is** the live mount and caddy reads it per request. There is not even the
  cached-until-restart delay the `config/` and `skills/` mounts give you.
  - **To check the frontend compiles and passes**, which is what every gate line in this plan actually
    wants: `npx tsc --noEmit`, `npx vitest run`, `npm run check:no-legacy-client`. These touch nothing.
  - **To produce a `dist`**, only `scripts/deploy.ps1`, which builds into `frontend/dist.next`
    (`:307`), aborts there on failure without touching a container, swaps atomically before `up -d`
    (`:326-355`), keeps the previous build as `frontend/dist.rollback`, and force-recreates caddy
    because the bind-mount inode changed. A bare build also silently breaks the rollback pairing.
  - Every `npm run build` in rev 3's verify and gate lines is replaced accordingly. It appeared at Steps
    2.8, 3.5 and 3.8.

  Phase 2 still spans two clocks, an image and a frontend deploy, and Step 2.8 still orders them inside
  one step so a half-landed Phase 2 degrades to "nothing renders" rather than to something asserting a
  falsehood. D23's subscriber gate means the server loop does not even run without a client.
- **The C# `rithmic-bridge` image IS rebuilt by this plan, once, in Phase 0.** This reverses rev 2.
  Operator decision 7 is the ruling and D10's connection generation is the reason; the MBO orphan
  (decision 6) rides along in the same change. Blast radius is all three products, so it is a Phase 0
  step of its own with its own verification.
- **`config/` and `skills/`** are bind mounts and need only a container restart. This plan touches
  neither.
- **`scripts/` is copied into the Python image by this plan.** `COPY scripts/ scripts/` is added to the
  Dockerfile, whose COPY block currently ends at `:19` with `COPY config/ config/`. See G1 below.

**Probe transport, stated once because rev 2 got it wrong in three places (G1).** Every probe and bench
in this plan runs **inside a container**, not from the host. Both host routes are closed and rev 2 knew
one of them:

- `scripts/` is not in the image, so `docker compose exec booksmart python /app/scripts/...` fails today
  with "can not open file". Rev 2 cited this correctly and drew the wrong conclusion from it.
- The host cannot reach NATS either. `deploy/docker-compose.caddy.yml:29-30` is `nats: ports: !reset []`,
  which wipes `docker-compose.yml:166-167`'s `4222:4222`; §48.1 measured `HostPortBindings={}` on the
  running container. `scripts/probe_mbp_depth.py:109` still defaults `--url` to `nats://localhost:4222`,
  which is why this reads as settled when it is not.

Together those blocked S3 and the Python clause of S2 outright, which are the two success criteria
Phases 0 and 1 exist to produce. Adding the `COPY` line in Phase 0, which rebuilds the image anyway, is
the cheaper of the two fixes and the one this plan takes.

**No bridge *restart* as a way to remove MBO, which is a separate point and still stands.** Rev 1's Step
0.12 restarted the bridge to clear `SubscriptionManager`'s `symbol:exchange` dedupe (`:72`). That was
backwards: the restart is precisely what re-runs `RithmicConnection.cs:101-102`, which subscribes
DepthByOrder for every configured instrument on every connect with no reference to `data_types`. A
restart alone re-adds MBO rather than removing it, while taking GC and ES dark. Phase 0 removes it by
**gating that loop in C#**, then rebuilding, which is a different operation with a different outcome.

### Phase 0: make the Python book MBP-only and give it an explicit seeding state

Ends with production running unchanged except that the NQ process no longer subscribes MBO, and the book
advertises whether it has been confirmed. ~~Python image only.~~ ⚠️ **Not Python only, corrected by the
Phase 0 council 2026-08-20.** Step 0.11a is a C# change in the bridge, and `:1560` above says the phase
removes MBO by *"gating that loop in C#, then rebuilding"*. Rev 3 added 0.11a and left this line alone.
The Python half can deploy on its own; the phase cannot close on it.

> ### 📐 What Phase 0 already has, measured off disk 2026-08-20 at `48eafdd`
>
> Read this before building anything here. **The seeding half of Phase 0 is built and the MBO half is
> not**, which is not what the step list below implies, and it is the same shape as Phase 1's tombstone
> one phase earlier: other work landed inside this plan's scope while the plan was parked. Every row is
> a grep or a file read, not a recollection.
>
> | Steps | State | Evidence |
> |---|---|---|
> | 0.3, 0.4, 0.5 | ~~**NOT built.** F14 has not happened.~~ ✅ **BUILT 2026-08-20**, `7b05242` then `ed68d9e`. | Was: all four subscription sites carried `"mbo"` at `nats_feed.py:487`, `:504`, `:701`, `:961`, and both assertions read `["trade", "bbo", "mbo", "mbp"]` at `tests/test_nats_feed_bridge_restart.py:185` and `:222`. Now `grep -n '"mbo"' src/booksmart/feeds/nats_feed.py` returns only `:1218` and `:1232`, which are the tick decode path. |
> | 0.6, 0.6a, 0.7 | ~~**NOT built.**~~ ✅ **BUILT 2026-08-20**, `ecbc90d` then `b9cba68`. | Was: the prompt line live at `prompt_builder.py:1671-1677`, `dynamics.py:725` emitting `mbo_event_counts_last_interval`, `dynamics.py:477` reading `sample_count=mbo_add + mbo_del + mbo_mod`. All three gone; `:477` is now `acc.stacking_count + acc.pulling_count`. The three `mbo_*_count` keys are out of the contract, the TS type, and both mock producers. |
> | 0.8, 0.9 | **BUILT**, 8 of the 9 arms. | `_seeded` and `_unseeded_since` at `feeds/rithmic/order_book.py:79-80`, `is_seeded()` `:209`, `seed_state()` `:213`, `mark_unseeded()` `:232`. Arms in `tests/feeds/rithmic/test_order_book_seeded.py`, which rev 3 named `test_order_book_seeding.py`. |
> | 0.10, 0.11 | **BUILT for 3 of the 4 triggers**, each pinned by its own arm. | subscribe at `nats_feed.py:512-513`; `_handle_bridge_restart` at `:986-987`; the roll at `main.py._unseed_then_roll`. Pinned in `tests/integration/test_nats_feed_seed_triggers.py`, which drives the production methods rather than calling the hook. The `_last_status` healthy-set check 0.11 says to delete is already absent: `mark_unseeded` has exactly two call sites in `nats_feed.py` and neither is on the status path. |
> | 0.11a | ~~**NOT built**, and it is what blocks the two missing arms.~~ ✅ **BUILT 2026-08-20**, `03d9db2` then `7ff4db4`, `ad9c532`, `b4e7e2e`. | Was: `ConnectionGeneration` appeared **nowhere** in `services/rithmic-bridge/src/`. Now it is on `NormalizedTick` as `[Key(25)]`, advanced in `RithmicConnection.BeginSessionAsync` and stamped in `NatsPublisher.EnqueueTick`, with eight arms in `tests/BookSmart.Tests/{ConnectionGenerationTests,MboOrphanTests}.cs` and five mutations killed. |
>
> 🔑 **The two gaps are one gap.** 0.8's missing ninth arm (a tick with a higher `ConnectionGeneration`
> unseeds, and a type-3 on that generation re-seeds) and 0.11's missing fourth trigger (the generation
> comparison where the MBP tick is decoded) are both D10 trigger 5, and trigger 5 has no wire mechanism
> until 0.11a ships it. **So they are blocked rather than skipped**, and the thing that unblocks them is
> a C# image rebuild. Do not write either arm against `order_book.py:88`'s `_seed_generation`: that is
> the book's own internal counter, incremented at `:292` when a snapshot lands, and it is not the
> bridge's connection generation.
>
> ✅ **The mechanism exists as of `b4e7e2e`, so read "blocked" more narrowly now.** Both arms can be
> WRITTEN against the wire field today, because the Python side decodes `NormalizedTick` positionally
> with a bounds check (`nats_feed.py:1260`, and `:1229` for the type key itself), so a key the
> publisher does not send reads as the default rather than raising.
> What still waits on the rebuild is *live validation*, since no deployed bridge publishes the field
> yet. They are steps 0.8 and 0.11, not 0.11a, so 0.11a did not build them.
>
> ⚠️ **What F14 does NOT do, measured on the bridge source 2026-08-20 after 0.4 shipped, and it is
> narrower than every F14 sentence in this plan implies.** `data_types` gates **one of three** call
> sites for the Rithmic depth-by-order subscription. `Nats/CommandListener.cs:96-97` is the gated one,
> `if (cmd.DataTypes?.Contains("mbo") == true) await _subscriptions.SubscribeDepthByOrder(...)`, and
> that is the site 0.4 closes. The **roll** case at `:148` and the **on-connect** loop at
> `Rithmic/RithmicConnection.cs:123-124` both call `SubscribeDepthByOrder` with no `data_types` check
> at all, once per configured instrument. `MarketDataUpdateBits` at `SubscriptionManager.cs:39-42` is
> `LastTrade | Bbo | OrderBook` with no MBO bit, so depth-by-order is the only MBO source and those two
> sites are the whole of what is left.
>
> **So the Python saving is complete and the Rithmic-side saving is not.** Python opens no
> `rithmic.mbo.*` subscription and decodes no MBO frame, which is what F14 was scoped to do and what
> D1 ruled. The bridge still asks Rithmic for the stream on every connect and every roll, and still
> publishes it to a subject nobody reads. **Do not read a bandwidth or Rithmic-load number off this
> deploy.** Closing the other two sites is a C# change needing a bridge rebuild, it is not in any step
> here, and whether it *should* close is an operator call rather than a coding one: it decides whether
> MBO data exists at all for anything later, and §46 and §53 of the feasibility study both reason about
> a live MBO stream.
>
> ~~**What this makes buildable now: 0.3 through 0.7, in tree, and needing neither a deploy nor a live venue.**~~
> ~~✅ **All of it is built as of 2026-08-20**, so **Phase 0 has no unblocked build work left**: what
> remains is 0.12 the gate and 0.13 the deploy, with 0.2 and 0.2a operator calls and 0.11a a bridge
> rebuild. That is the sentence to read before looking for a next step here.~~
>
> ⚠️ **That sentence was false when written, and the way it was false is the useful part.** The Codex
> leg of the council found unblocked Phase 0 build work it had missed: the `COPY scripts/ scripts/`
> line this plan promises at `:1538` and `:1553` was never added to the `Dockerfile`, so
> `docker compose exec booksmart python /app/scripts/...` could not resolve. It had been checked by
> asking whether **0.11a** was blocked, and 0.11a is genuinely blocked; the rest of the phase was
> never enumerated. A claim about a whole phase does not survive a check of one step in it.
>
> ✅ **Restated, 2026-08-20, after the council fixes.** The `COPY` line is in. What remains in Phase 0
> is **0.12** the gate, **0.13** the deploy, **0.11a** a C# change blocked on a bridge rebuild and on
> the operator call in OPEN 3, and **0.2 / 0.2a** operator calls that gate Phases 2 and 3 rather than
> this one. **Phase 0 does not close on the Python deploy**, because 0.11a is inside it.

**0.0 (new in rev 3).** Record the baseline and re-verify the citations, before anything is edited.
Two jobs, both of which rev 2 assumed instead of doing.

- **Baseline (G7).** Run `PYTHONPATH=src python -m pytest tests -q` and
  `python -m ruff check src scripts tests` at the actual start commit, and write `<count> passed,
  <count> skipped, ruff clean at <sha>` into S1. Rev 2 carried `5459 passed, 27 skipped at ca993d8`,
  a commit the tree left seven commits ago. Step 0.12 treats a mismatch as a STOP, so a stale baseline
  produces a false STOP at the first gate.
- **Citations (G5, G9).** Eleven citations across four files drifted 8 to 150 lines, because F16
  rewrote `dynamics.py` after rev 2 was written. Re-verify each against HEAD and correct it in place:

  | Cited as | Was at rev 2 | Was at rev 3 | **At `cf56fc2`** |
  |---|---|---|---|
  | `dynamics.py` `sample_count = mbo_add + mbo_del + mbo_mod` | `:342` | `:477` | `:477` holds |
  | `dynamics.py` emits `mbo_event_counts_last_interval` | `:575-578` | `:725-728` | `:725-728` holds |
  | `dynamics.py` `liquidity.window_flush` fields | `:358-360` | `:486-500` | `:487` call, `:498-500` fields |
  | `dynamics.py` accumulators | `:79-81 / :181-185 / :234-240` | `:103-106 / :297-306 / :355-361` | holds |
  | `prompt_builder.py` the MBO prompt line | `:1612-1618` | `:1654-1660` | **`:1671-1677`** |
  | `test_prompt_builder_render_fields.py` broken assertion | `:510` | `:578` | `:578` holds |
  | `test_prompt_builder_render_fields.py` the omit test | `:515-518` | `:583-586` | `:583-586` holds |
  | `main.py` `order_book = OrderBook()` | `:1862` | `:1900` | **`:2294`** |
  | `main.py` `product_spec.tick_size` | `:1992` | `:2030` | **`:2034`**, and see below |
  | `main.py` `await feed.subscribe([active_instrument])` | `:5458` | `:5512` (rev 3 first wrote `:5509`, also wrong) | **`:6065`** |
  | `indicators/liquidity/heatmap.py` feeds `defender_order_counts` | `:593-597` | `:601-609` | **`:643-647`** |

  **`dynamics.py:342` is the one that bites**, and it is why this step exists rather than being a note.
  Step 0.7 says "repoint `dynamics.py:342` from `mbo_add + mbo_del + mbo_mod`". Line 342 is now
  `acc.pulling_count += 1`, which is *one of the two values the repoint is meant to write*. A literal
  edit at the cited line is wrong and looks entirely plausible. **Re-verified at `cf56fc2`: line 342 is
  still `acc.pulling_count += 1`, so the trap is still armed.**

  ⚠️ **Rev 4 ran this step at `cf56fc2` and it found a second failure mode the rev 3 table cannot
  express, because that table only has a column for a line number.** Three citations name the **wrong
  file**, and a wrong file is worse than a drifted line: a drifted line lands you in visibly unrelated
  code, while a wrong file with a plausible name sends you to grep, find nothing, and conclude the
  thing was already removed.

  | Cited as | What is actually true at `cf56fc2` |
  |---|---|
  | `OrderBook.process_mbo_event` at `core/order_book.py:51-104`, returning early at `:61-62` | The path is **`src/booksmart/feeds/rithmic/order_book.py`**; there is no `core/order_book.py`. The method is at **`:90`** and the `if self._has_mbp_source: return` is at **`:100-101`**. The claim itself holds. |
  | "`heatmap.py:265,299` already mean by the name" (of `stacking_count` / `pulling_count`) | **Neither identifier appears in `heatmap.py` at all.** The increments are `dynamics.py:340` and `:342`, and the event construction is `dynamics.py:465-466`. The argument for the repoint is unaffected; only its evidence pointer was wrong. |
  | `sample_count` "persisted by `models.py:302`" | ~~**`core/models.py:323`**, `sample_count=event.sample_count`.~~ ⚠️ **That correction is itself wrong, and it is the exact failure this table was written to name: `:323` is inside `absorption_event_to_row`, a different event.** The marker's mapper is `liquidity_marker_event_to_row_dict`, and it is the only writer of `liquidity_dynamics`. **Cite the function, not a line.** As of the council fix it no longer carries a `sample_count` key at all. |

  `level_reaction.py:132-133` and the writes at `:867-868` both hold, inside the cited `:858-868`.

  **On `main.py` `product_spec.tick_size`.** Rev 2 cited it as the place Step 1.5 would *add* a sampler
  construction. Part A shipped that construction, so at `cf56fc2` the line is
  `sampler = ColumnSampler(order_book, product_spec.tick_size)` inside `_start_heatmap_sampler`
  (`:2011-2041`), and it is the site **Step 2.4a edits** rather than a site anything adds to. The
  citation survives with its meaning changed, which is why it gets a row rather than a strikethrough.

  Correct the plan's own claim while here (G9): §49 and §50 are a different set of **decisions**, not a
  different set of **files**. `dynamics.py:480` is `marker_state=marker_state`, three lines below the
  `sample_count` line Step 0.7 edits, inside the same `LiquidityMarkerEvent(...)` constructor. Two
  sessions write this tree with no branches.

Verify: the baseline is written into S1 with its SHA, and every row above is confirmed or corrected.
Measurement and bookkeeping, so red-first does not bind.

**0.1 (deleted).** Rev 1 opened by measuring whether MBO delivers anything. It does; see D1. §22's
BENCH 0 and the live 60 s confirmation are the measurement, they pre-date rev 1 by a day, and nothing
about them has changed.

**0.2** Measure the BBO-versus-book dwell distribution on NQ, if it has drifted. §40 already ran this
twice (300 s and 600 s, plus a clean 600 s arm), so this step is a **confirmation run, not a discovery
run**: 600 s, passive, run in the container alongside `scripts/probe_mbp_depth.py` (the host route is
closed; see the transport note above). Measurement, so red-first does not bind.

⚠️ **REWRITTEN IN REV 4, because ruling 4 of 2026-08-14 moved the number this step tests against and
the step was never re-pointed.** Rev 3's verify line read "a printed percentile table whose healthy
maximum is under 750 ms". The ruled dwell is **100 ms**. A distribution whose healthy maximum is 400 ms
passes rev 3's criterion and makes `dwell_ms=100` fire on healthy tape all day, so the old line does not
merely test a superseded number, it **passes the case it exists to catch**.

**Verify, rev 4:** a printed percentile table whose **p99 is comfortably under 100 ms**, and report the
healthy maximum rather than gating on it. The comparison values are §63.2's, which is the measurement
ruling 4 rests on: 99 percent of real divergence episodes resolve inside **47 ms on GC** and **55 ms on
ES**. NQ has not been measured at this resolution, which is the whole reason to run the step. If NQ's
p99 lands at or above 100 ms, D21's threshold moves here, before anything depends on it, and the move is
an operator call because 100 ms is an operator ruling.

📌 **This also corrects ruling 4's own closing clause**, which says the ruling changes nothing in Phases
0 through 2. It changes this step. The clause was my assessment of the ruling's reach, not part of the
ruling, and it was wrong: I checked for literal `dwell_ms=750` assignments and missed the one place the
number appears as a **test threshold** instead of an assignment. Ruling 4's two citations have also
drifted, `:837` to `:1133` and `:1735` to `:2419`; both are corrected in the box.

**0.2a (new in rev 3, and it gates D10, D12 and operator decision 4).** Measure whether a re-seed lever
exists, now that `cef154e` has deployed.

This is the measurement §53 made available and that neither gate could have asked for. Every
"re-subscribe returns no snapshot" observation in §46.3 was taken through an unsubscribe Rithmic
**rejected** with `rp_code 1010, update bits field is missing`, so the subscription never dropped and
the following subscribe was a duplicate on a live stream. With the fix deployed, the unsubscribe should
be accepted and the next subscribe should be a genuine new subscription, which §46.3's fresh-contract
controls (GCJ7 and GCM7 both returned images) say is owed a snapshot.

Method, on **GC and not on NQ**, because NQ is the product under test and a dark window on it would
contaminate everything downstream:

1. Confirm the fix is actually live before measuring anything: the bridge container's `.Created` is
   after `cef154e`, and an unsubscribe draws `rithmic.dbo_subscription_ok`-style `rp_code "0"` on the
   market-data path rather than `1010`. **A stale container reads as a refuted hypothesis**, which is
   the premise trap this repo names explicitly.
2. Unsubscribe one GC contract, confirm MBP genuinely stops, then re-subscribe and watch 60 s for a
   `SNAPSHOT_IMAGE`.
3. Repeat once on a second contract, so a single silence is not the whole result.

Verify, and record the branch taken in the decision log either way:

- **Snapshot returns.** A re-seed lever exists. Operator decision 4 becomes a real trade (a bounded dark
  window against a genuine re-seed); D12's "cleared by re-seed" has a referent; B2's daily reopen
  re-seeds by mechanism.
- **No snapshot.** The lever does not exist and §46.3's conclusion survives its broken premise. Then
  D10's bounded wait and D12's session-long `SUSPECT` are both correct as written, **and the permanent
  post-20:15Z `UNCONFIRMED` book is a STOP to take to the operator** before Phase 3 renders it.

Measurement, so red-first does not bind. It touches a live venue on a product not under test, so it is
the operator's call to run it, and it is written here as a step rather than performed silently.

**0.3** Red first, in the **existing** `tests/test_nats_feed_bridge_restart.py` (which already carries the
fake-NATS harness this needs; rev 1 proposed creating `tests/feeds/test_nats_feed_bridge_restart.py`,
which does not exist and would have shadowed it): a new test asserting the published `rithmic.command`
payload has `data_types == ["trade","bbo","mbp"]` and that no subject matching `rithmic.mbo.*` is
subscribed. Verify: it fails with the list containing `"mbo"`, not with an error.

**0.4** Remove `"mbo"` from `src/booksmart/feeds/nats_feed.py` at **`:487`, `:504`, `:701`, `:961`**
(rev 3 cited `:346`, `:363`, `:541`, `:801`; all four drifted by about 145 lines), and update the
comment at **`:483-486`** which currently explains why MBO is kept. Leave `:1216` and `:1230` alone:
those are the tick DECODE path mapping a template id to a name, not a subscription. **Update the two existing
assertions this breaks in the same file**, `:185` and `:222`, both
`assert cmds[0]["data_types"] == ["trade", "bbo", "mbo", "mbp"]`. Verify: 0.3 passes; mutate one literal
back and it fails again.

**0.5** Update the fourth broken test: `tests/integration/test_nats_feed.py:876`,
`assert "mbo" in payload["data_types"]`. Invert it, and add an assertion that `trade`, `bbo` and `mbp`
are all still present, so the inversion cannot pass on an empty list. Verify: it passes; mutate the
subscribe payload to an empty list and it fails.

**0.6** Red first, extending the **existing** `tests/test_prompt_builder_render_fields.py`: build a prompt
from a dynamics dict that **still carries** `mbo_event_counts_last_interval` and assert `"MBO events"` is
absent from the output. This is genuinely new. Rev 1 proposed `test_prompt_omits_mbo_event_counts`, which
is a duplicate of `test_f15_markers_omit_mbo_line_when_absent` at `:583-586`; that test covers the field
being *absent from the dict* and is already green, so rev 1's claimed red depended on a detail it omitted.
The new test covers present-in-dict-but-not-rendered, which is what F14 actually changes. Verify: fails on
the rendered line.

**0.6a (new in rev 3).** Red first, for the `sample_count` repoint, which rev 2 shipped with **no red
arm at all** (G3). Rev 2's Step 0.7 carried only a mutation clause pointing at "the marker test
asserting a non-zero count on an MBP-only book", and no step in the plan writes that test. The repoint
is a live-path behaviour change: it changes the value persisted by `models.py` and served to the
frontend. Shipping it on a mutation against a non-existent test is exactly the S7 violation S7 exists to
close.

~~Add an arm to the existing `tests/test_liquidity_indicator.py`, which already carries the harness at
`:341-343`: drive MBP-only level changes, and assert `event.sample_count == acc.stacking_count +
acc.pulling_count` and `> 0`, with all three `mbo_*_count` at zero. Verify: it fails, because
`sample_count` is currently the MBO sum and is 0 on an MBP-only book.~~

⚠️ **SUPERSEDED 2026-08-20 by the Phase 0 council, and the arm as specified above is the reason it had
to be.** `dynamics.py:328` is `if delta == 0: continue`, so every path that reaches the accumulator
increments `order_count` by one and exactly one of `stacking_count` or `pulling_count` by one.
Therefore `order_count == stacking_count + pulling_count` holds unconditionally, the repoint made
`sample_count` a second name for a field already on the wire, and **the assertion this step specifies
is satisfied by that identity for free** - it cannot tell the fix from the defect. Written as
instructed, it was a green test that could never fail. The replacement arm asks for the field to be
absent from the event, the persisted row and the live wire, and keeps the same positive control.
See `docs/heatmap-poc-phase-0-gate.md`.

**0.7** Delete the MBO prompt line in `src/booksmart/ai/prompt_builder.py` (`:1671-1677` at `cf56fc2`; rev 2
cited `:1612-1618`); stop emitting `mbo_event_counts_last_interval` from `dynamics.py` (`:725-728`);
~~**repoint `dynamics.py`'s `sample_count` (`:477`) from `mbo_add + mbo_del + mbo_mod` to
`acc.stacking_count + acc.pulling_count`** per D1's table~~ **- superseded, see 0.6a above: the field
is REMOVED from the live event, not repointed**; remove the three `mbo_*_count` fields from
`frontend/contract/ws_contract.json` (`LIQUIDITY_MARKER` and `liquidity_markers`) and the matching TS
types. **All four line numbers come from Step 0.0's re-verification, not from this sentence.**

**The fourth broken test, disposed of precisely (G12).** Rev 2 said "delete the now-broken assertion at
`tests/test_prompt_builder_render_fields.py:510`". The real target is
`test_f15_markers_render_mbo_counts_line` at `:575-580`, which has **three** assertions and exists for
no other purpose. Deleting the assertions leaves a test that asserts nothing. **Delete the whole
function**; Step 0.6's new test replaces it. `test_f15_markers_omit_mbo_line_when_absent` (`:583-586`)
stays green and is untouched.

**Two vitest fixtures this step breaks, which rev 2 named nowhere (G2).**
`frontend/src/services/mock/fixtures/contract.test.ts:44` asserts **exact set equality** between the
payload keys and the contract, and `:65` does the same for history rows, while the mock producers still
emit all three fields at `frontend/src/services/mock/fixtures/events.ts:265-267` and
`frontend/src/services/mock/history.ts:384-386`. Shrinking the contract fails both. Update the two
producers in this step. `tsc` cannot catch it, because both builders return `Record<string, unknown>` so
there is no excess-property check, and rev 2's verify list had no `npm run test` until Step 2.8 one
phase later, where the failure would have read as a Phase 2 regression.

The Python side is safe and stays as it is: `tests/websocket/test_frontend_contract.py:196` computes
`required - actual`, so a shrunk contract passes.

Leave the `dynamics.py` accumulators, the `liquidity.window_flush` log fields and the `alembic 0013`
columns. Verify: 0.6 and 0.6a pass;
`PYTHONPATH=src python -m pytest tests/websocket/test_frontend_contract.py tests/test_liquidity_indicator.py -q`
passes; `cd frontend && npx vitest run && npx tsc --noEmit` clean. ⚠️ **Rev 4 replaces `npm run test`
here and everywhere: `package.json:11` is `"test": "vitest"`, which is WATCH mode and hangs a gate.**
`npx vitest run` is the one-shot form.

⚠️ **And `npx tsc --noEmit` is VACUOUS, measured 2026-08-21. Read every occurrence of it in this plan
as `npm run typecheck`.** `frontend/tsconfig.json` is solution-style, `"files": []` plus
`references`, and plain `tsc` does not follow project references, so it typechecks nothing at all
and exits 0. Counted with `--listFiles`: **0** files bare, **0** with `-p tsconfig.json`, **1,001**
with `-p tsconfig.app.json`, **1,225** under `tsc -b`. This is the same shape as the `npm run test`
trap one line above, and worse in one way: watch mode hangs and is noticed, while a typecheck of
nothing is silent and looks like a pass. **Every "tsc clean" recorded in this plan before that date
is evidence of nothing**, and a real error was sitting under Phase 2's: `codec.test.ts:35` handed
`decodeFrame` an `ArrayBufferLike`, fixed in `9ba7620b`. The gate is `npm run typecheck`
(`tsc -b --noEmit`), which is what `package.json` already ships and what AGENTS.md already named.

~~Mutate `sample_count` back to the MBO
sum and 0.6a's arm fails.~~ **The field is gone, so the mutation that pins 0.6a's replacement arm is
to re-add `sample_count` to `LiquidityMarkerEvent` and to either mapper.**

**0.8** Red first: `tests/feeds/rithmic/test_order_book_seeding.py`, **nine** arms. A new book is not
seeded; after a type-7 delta still not seeded; after type-3 seeded; after `mark_unseeded()` not seeded;
after type-1 CLEAR not seeded; after type-2 NO_BOOK not seeded; **after `clear()` not seeded**; **a tick
carrying a higher `ConnectionGeneration` than the one that seeded the book leaves it unseeded, and a
type-3 on that generation re-seeds it**; and, on a fake clock, an unseeded book with deltas arriving
reports `UNCONFIRMED` at `seed_wait_ms + 1` and `UNSEEDED` at `seed_wait_ms - 1`.

Two arms are new in rev 3 and both close a real gap. `clear()` is trigger 3 and rev 2 pinned it
**nowhere**: not in Step 0.8's arms, not in Step 0.9's mutations, so a builder could have shipped 0.9
omitting the `clear()` line with every named test green. The generation arm is trigger 5's whole
mechanism.

Rev 2's trigger arithmetic was also inconsistent and is corrected here: D10 lists **six** triggers,
three of which live inside the book (CLEAR, NO_BOOK, `clear()`) and are pinned by this step, and three
of which live outside it (subscribe, generation, roll) and are pinned by Step 0.10. Rev 2 said "five
triggers", then "four arms, one per non-book trigger" for three of them, then "wire the four triggers"
and named three sites.

**Why this red is acceptable and Steps 1.1, 2.5, 2.7 and 3.1 are not.** It fails with
`AttributeError: 'OrderBook' object has no attribute 'seed_state'`, and the council ruled on exactly this
wording. Two specific facts make it legitimate: the module **imports and constructs successfully**, so the
failure is localised to the new call rather than to collection; and the test has nine arms that no
constant implementation can satisfy, with Step 0.9 specifying a mutation that kills it. It is not a
general licence for import-error reds, which S7 now forbids.

**0.9** Add `_seeded`, `_unseeded_since`, `is_seeded()`, `seed_state(now_mono)` and `mark_unseeded()` to
`src/booksmart/feeds/rithmic/order_book.py`: True only in the `_MBP_SNAPSHOT` branch at **`:193-206`**,
False in `clear()` (**`:154-165`**) and the `_MBP_CLEAR` / `_MBP_NO_BOOK` branch (**`:185-191`**). Verify:
0.8 passes; mutate the snapshot branch to leave `_seeded` alone and it fails; mutate `seed_wait_ms` to 0
and the `UNSEEDED at seed_wait_ms - 1` arm fails.

**0.10** Red first, extending `tests/test_nats_feed_bridge_restart.py`: four arms, one per feed-level
trigger. `_handle_bridge_restart` marks unseeded; a `subscribe()` marks unseeded; **a tick whose
`ConnectionGeneration` exceeds the book's seed generation marks unseeded, exactly once, and a second
tick on the same generation does not re-mark**; **a `roll_contract` marks unseeded and events queued for
the retired symbol are dropped rather than applied**. Each also asserts `level_count()` is **unchanged**,
proving it marked rather than cleared (D11).

**No status-transition arm, and its absence is the point.** Rev 2's two status arms
(`STREAMING -> DISCONNECTED` and `DISCONNECTED -> STREAMING`) are deleted with the trigger, per B1 and
B5. Add one arm that pins their replacement's whole reason for existing: **a snapshot arriving before a
late healthy-return status message leaves the book `SEEDED`.** Under rev 2 that sequence unseeded a
correct book, and it is the common ordering, not a race.

Verify: all five fail on the seeded assertion.

**0.11** Wire the four feed-level triggers in `src/booksmart/feeds/nats_feed.py`: the existing
`_handle_bridge_restart` (`:773`), the subscribe path (`:363`), a generation comparison where the MBP
tick is decoded, and `roll_contract` (`:512-561`). **Delete the `_last_status` healthy-set check
entirely**; it is trigger 5's old home and nothing replaces it there. Verify: 0.10 passes. Mutations,
one per trigger, because rev 2 mutated three of its four arms and left `_handle_bridge_restart`
unpinned: delete each trigger in turn and confirm exactly its own arm dies.

**0.11a (new in rev 3).** ✅ **BUILT 2026-08-20 at `b4e7e2e`**, authorised by the operator ruling of
that date; calls in **D316**, progress log `tasks/heatmap-0-11a-2026-08-20.md`. Suite `246 passed, 0
failed` from a `238` baseline and a `7 failed` red state, five mutations all killed. Two departures
from the text below, both recorded rather than silent: the connect loop's `SubscribeDepthByOrder` is
**deleted rather than gated**, because a configured instrument is a symbol and an exchange and
carries no `data_types` to consult; and the connect-loop body was extracted into
`RithmicConnection.BeginSessionAsync` first, because the original block is unreachable from a test
without a real socket and a real login. The step as written:

The C# change, per operator decision 7. Two edits in one image:

- **`NormalizedTick` gains `[Key(25)] public uint ConnectionGeneration`**, incremented on every Rithmic
  connect and stamped on every published tick. This is D10 trigger 5's mechanism and the reason the
  rebuild is spent at all.
- **The MBO orphan closes in the same change** (decision 6): gate `RithmicConnection.cs:101-102`'s
  connect-loop `SubscribeDepthByOrder` and `CommandListener.cs:112-125`'s `roll` case on `data_types`,
  matching the `subscribe` case at `:92-99`, which is already gated.

Verify: `dotnet test services/rithmic-bridge` green, with a test asserting the generation increments
across a reconnect and is present on a published MBP tick, and a test asserting the connect loop does
not subscribe DepthByOrder when `data_types` excludes `"mbo"`. Mutate the increment away and the first
dies; remove the gate and the second dies.

**STOP condition, stated because this step is where it would fire.** If a Rithmic protobuf shape has
changed and the bridge is misaligned with it, stop and ask. This step adds a NATS wire field, which is
ours, and touches no protobuf; if that turns out to be false, it is no longer this step.

**0.12** Full gate: `PYTHONPATH=src python -m pytest tests -q`,
`python -m ruff check src scripts tests`, and `dotnet test services/rithmic-bridge`. Verify: green
against **Step 0.0's recorded baseline and its SHA**, adjusted for the tests added and removed above. A
red test that pre-dates this work is a STOP condition **unless** it is a torn read under S1's rule,
which is checked before it is escalated.

**0.13** Deploy. Two images this time, and the bridge is the one with the blast radius.

> ⚠️ **CORRECTED IN REV 4, twice, and both corrections are about the deploy command rather than about
> the plan.**
>
> **`scripts/deploy.ps1` is NOT blocked.** Rev 3 said it was and wrote the compose form out to work
> around it. Operator ruling 2026-08-16 removed that entry from `AGENTS.md`'s blocked-probe list and
> made deploying yours to run. The compose form below is kept because this phase wants **two named
> services and an ordering between them**, which `deploy.ps1` does not express; it is no longer a
> workaround for a refusal.
>
> 🔑 **The compose form as rev 3 wrote it is WRONG on this host and recreates two services it does not
> name.** The running stack includes `deploy/docker-compose.caddy.yml`, which applies
> `ports: !reset []` to `nats` and `timescaledb`. An invocation without that overlay resolves to
> different service definitions for both, so `up -d` recreates them, taking every consumer through a
> reconnect. This is **D302**, and the dry run is what shows it: the correct form reports `Recreate` on
> the named service alone and `Running` on `nats`, `timescaledb` and the bridge. **Always dry-run
> first**, and read the verb per service before running it for real.
>
> ⛔ **And never `docker compose config` on this stack.** It inlines every value of every `env_file`
> into the rendered output, so the bare form prints `.env.prod` in full. `AGENTS.md` carries the
> measurement and the two transcripts it already happened in. `up --dry-run` prints a plan, not a
> render, and is safe.

```bash
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml \
  --env-file .env.prod -p booksmart build booksmart-nq rithmic-bridge
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml \
  --env-file .env.prod -p booksmart up -d --dry-run --force-recreate rithmic-bridge
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml \
  --env-file .env.prod -p booksmart up -d --force-recreate rithmic-bridge
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml \
  --env-file .env.prod -p booksmart up -d --force-recreate booksmart-nq
```

The bridge goes first and alone, because it takes all three products through a reconnect plus the
measured 0.6 s to 23.6 s seed window. Wait for `rithmic.status` to report `connected=true` before
recreating anything else; **the healthcheck does not mean ready** (it only proves the status loop is
touching `/tmp/bridge-health`), and nothing in compose waits on it either, since all three product
services declare `rithmic-bridge` with `condition: service_started`.

Verify, and this is S2 in full:
- Read `rithmic.command` from a subscriber in the container: the NQ subscribe payload carries
  `data_types == ["trade","bbo","mbp"]`. **This is the clause S2 fails on.**
- **No `rithmic.mbo.NQU6.CME` message for 60 s.** Asserted on the subject, per S2. Do **not** assert on
  `mbo_active`: it is one global boolean over all instruments, so ES or GC hold it true.
- The NQ process's tick counters show mbo at zero and mbp still climbing.
- **`ConnectionGeneration` is present and non-zero on a live MBP tick**, and increments across a bridge
  restart. Without this the D10 trigger is wired to a field that is always 0, which fails silently and
  reads as "no reconnects happened".
- Confirm the container was actually recreated (`.Created`, not the uptime column): auto-heal restarts
  containers without recreating them, so an image change can look deployed and not be.

**Dependency:** D1 in the defect register (the empty-frame discard at `nats_feed.py:1186`) is **resolved
and no longer blocks S5.** §46.4 measured that Rithmic signals an empty book with `NO_BOOK`
(`update_type == 2`), which the condition `if not bids and not asks and update_type not in (1, 2):`
already exempts and propagates. A GCQ7 subscribe in the maintenance break returned exactly one `NO_BOOK`
and it reached the book; three production containers count zero `mbp.empty_frame_discarded` over full
logs. Stated honestly: that is a strong negative, not a proof, because the exchange-halt case is
untested. The discard stays as instrumentation.

### Phase 1: TOMBSTONE. Built by part A. Do not build any of it.

> 🪦 **Phase 1 was superseded by operator ruling 3 of 2026-08-14 and has since been BUILT AND SHIPPED by
> `tasks/book-persistence-plan.md` part A. Every step below is history. Read it for what a decision
> meant, never as work to do.** The steps are kept rather than deleted because rev 3's §0 tables, S7 and
> several later steps cite them by number, and renumbering a shipped plan breaks every reference into it.
>
> **What exists on disk instead**, measured 2026-08-20:
>
> | rev 3 said | what part A shipped |
> |---|---|
> | 1.1, 1.2: `column.py`, BKH1, 32-byte header, dense plane | `src/booksmart/heatmap/column.py`, **BKH2**, 40-byte header, sparse payload. See **D25** in §0.5 |
> | 1.3, 1.4: `sampler.py`, `ColumnSampler(...)`, `sample(now_ms) -> bytes`, `run(emit)` | `src/booksmart/heatmap/sampler.py`, that exact signature, written to 1.4 deliberately (A-D27), plus five tiers and a keyword-only tail |
> | 1.4: `divergence.py` | **not built.** D21's divergence flag is not in part A. It is now Phase 2's, at Step 2.4b |
> | 1.5: wire into `main.py`, pass into `WebSocketServer(...)` | `main.py:2011-2041` constructs and runs the sampler. It is passed to the **writer**, not to `WebSocketServer`; `main.py:3098` passes `heatmap_repo` only. Phase 2 does the server half |
> | 1.6: `scripts/probe_column_stream.py`, BENCH 3 | **not built, and it is the one real debt.** See below |
>
> ⚠️ **BENCH 3 and success criterion S3 are the survivors, and they move to Phase 2.** Part A runs the
> sampler at **1 Hz into a database**. Every bound in S3's table describes the **50 ms live stream**:
> 19.5 columns/s, a p99 emission interval under 60 ms, missing grid slots under half a percent. Nothing
> part A produces can be read against them. Phase 2 is the first step that clocks the sampler at 50 ms,
> so BENCH 3 is Step 2.9 and S3 is Phase 2's criterion. Two of its rows change with D25; §2's S3 entry
> carries the change.
>
> ⚠️ **And Step 1.4's twelve mutation arms are NOT discharged by part A having shipped.** Part A wrote
> its own tests against its own decisions, which overlap these but are not the same set. Anything in the
> list below that Phase 2 or Phase 3 depends on gets re-verified at the point of use, not assumed.

<details>
<summary>Rev 3's Phase 1, kept verbatim as the record. Not a work list.</summary>

Ends with measured column frames off a live NQ tape. Python image, or host-run script.

**1.1** Red first: `tests/heatmap/test_column_codec.py`, pinning every header field by literal offset with
`struct.unpack_from("<...", buf, N)`; magic bytes exactly `b"BKH1"`, header length 32,
`len(payload) == row_count * 4`, `len(header) % 4 == 0`, and the six flag bits at their assigned
positions. **Per S7, create `src/booksmart/heatmap/column.py` with a stub `encode_column()` returning a
constructible but wrong buffer, and see the assertions fail.** Do not accept a collection error as the
red.

**1.2** Write `column.py` properly: `ColumnFrame` dataclass, `encode_column()`, `decode_column()` (decode
is for tests and the probe only). Pure, no I/O, no `OrderBook` import. Verify: 1.1 passes; mutate one
offset by 1 and it fails; mutate the magic by one byte and it fails.

**1.3** Red first: `tests/heatmap/test_column_sampler.py`, one test each, against a stub sampler per S7:
a level at exactly `base_tick` lands at row 0; a level at `base_tick + 1023` lands at row 1023; **a level
one tick outside the band is absent, not on the edge row**; a 70,000-lot level clamps to 65,535 and sets
`SATURATED`; an unseeded book yields `row_count == 0` with `UNSEEDED` set; an unconfirmed book yields a
normal `row_count` with `UNCONFIRMED` set; a fake clock advanced 150 ms yields `column_idx + 3`, not `+1`;
`column_idx` at `day_start`, `day_start + 1` and `day_start + 86_399_999` is 0, 0 and 1,727,999 and never
negative; an increase in **each of the three** drop counters sets `SUSPECT`; `SUSPECT` **stays set** on
the following column and clears only on a `SNAPSHOT_IMAGE`; a BBO disagreement held for 800 ms sets
`DIVERGED` and one held for 700 ms does not. Verify: each fails for its own stated reason.

**1.4** Write `src/booksmart/heatmap/sampler.py` and `divergence.py`:
`ColumnSampler(order_book, tick_size, row_count=1024, interval_ms=50, drop_counters=..., divergence=...)`
with `sample(now_ms) -> bytes` **and `run(emit)` carrying D22's drift-corrected clock**, which is the
single home of that loop per G10; both the probe and `_heat_broadcast_loop` call it. Add a band-scoped
query `OrderBook.iter_band(lo_price, hi_price)` walking `self._levels` once with no sort (`get_depth`
sorts the whole book to take the top N, which is the wrong shape and O(n log n) at 20 Hz).

Keep the 50,000-sample ring for `scale_ref`, requantiled every 200 columns. **`scale_ref` goes on the
wire per column and the client stores it per slot** (M5); the sampler side of that is already D6's
header field, so nothing changes here except that it must not be treated as a global.

**Count what the band drops** (M4): per column, the number of out-of-band levels, their total size, and
the maximum distance from mid in ticks. These are BENCH 3's inputs and they are the only instrument that
can falsify D7's width. Rev 2 dropped out-of-band levels and counted nothing.

Verify: 1.3 all pass. Mutations, one per arm, because rev 2 named five for twelve arms and left seven
unpinned. Arm 1: shift the row calculation by one and `base_tick` no longer lands at row 0. Arm 2: the
same shift kills `base_tick + 1023`. Arm 3: drop-outside-band to a clamp. Arm 4: raise the clamp ceiling
above 65,535 and `SATURATED` never sets. Arm 5: emit a normal `row_count` when unseeded. Arm 6: emit the
`UNSEEDED` bit for `UNCONFIRMED`. Arm 7: wall-clock index to `self._idx += 1`. Arm 8: use local midnight
rather than UTC and the day-boundary values move. Arm 9: drop either surviving counter. Arm 10: latch
`SUSPECT` per column instead of until re-seed. Arm 11: clear `SUSPECT` on any MBP message rather than on
a snapshot. Arm 12: `dwell_ms` to 0.

**1.5** Wire the sampler in `src/booksmart/main.py` beside `order_book = OrderBook()` (`:1900` at HEAD;
rev 2 cited `:1862`), taking `product_spec.tick_size` (`:2030`), and pass it into `WebSocketServer(...)`.
No loop yet; construction only. Verify: `PYTHONPATH=src python -m pytest tests -q` green;
`FEED_MODE=synthetic python -m booksmart` starts and logs `heatmap.sampler_constructed` with `row_count`
and `tick_size`. **The event key is named** because rev 2 said only "logs the sampler's construction",
against a repo convention of stable `structlog` keys (G14).

**1.6** Add `scripts/probe_column_stream.py`: attach a `ColumnSampler` to a live NQ book over NATS via
**`ColumnSampler.run(emit)`, not its own loop** (G10), run 10 minutes, and print every metric S3 bounds:
bytes per column, columns per second, the achieved period distribution (p50/p90/p99/max of the interval
between emissions), missing `column_idx` count, in-band occupancy percentiles, the level-size
distribution behind `scale_ref`, **the out-of-band level count, total size and max distance from mid**
(M4), and **the server-side heat eviction count** (M3).

**Run it in the container**, per the transport note above; Phase 0 has added `COPY scripts/ scripts/` to
the image, and the host cannot reach NATS. **Verify: BENCH 3**, against S3's bounds rather than as a
report. Paste it. Success criterion S3.

This converts D7's assumed 1024 rows and D8's assumed p99 window into measured choices. If the
distance-from-mid distribution says 1024 rows is wrong, change it here, before any GPU work depends on
it. The period distribution answers whether D22's clock holds on Linux under load, which is the
council's open question 1, and it now measures the production loop rather than the probe's.

*Open and not answered by this step:* whether `scale_ref`'s p99 window is **stable across the session
open**, when in-band level sizes change regime within seconds. BENCH 3 reports a distribution over the
whole 10 minutes, not its stationarity, so the plan's own instrument cannot answer it. Recorded in §6.

**Still open as written, but no longer unmeasured, 2026-08-14.** `scripts/probe_scale_ref.py` measured
stationarity directly on live tape, 600 s per product: NQ moved 1.84x across the whole run and 1.25x after
warm-up, GC 1.56x after warm-up with a single 4.56x excursion that was gone by the next recompute. **The
synthetic 5.8x sustained swing did not reproduce.** What that does *not* cover is this paragraph's actual
question: the window was 05:05 to 05:17 ET, overnight, four and a half hours before the open, and the
regime this asks about is a wall placed and pulled at the open. So the overnight baseline is now known and
the open is still unmeasured. Detail and caveats in `docs/heatmap-feasibility.md` §64.

**1.7** Gate: `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check src scripts tests`.

</details>

### Phase 2: transport, the 50 ms live tail, and a decoded column in the browser

Ends with verified BKH2 columns arriving in the browser at 20 Hz, decoding through the codec that
already exists, and BENCH 3 measured against S3's bounds. Python image plus a frontend deploy.

> **Rev 4 changes this phase in three ways and leaves its scope alone.** The format becomes BKH2 (D25),
> which **deletes** Steps 2.5 and 2.6's client codec rather than rewriting it; the seam fix arrives as
> new Step 2.4a and D21's divergence flag as new Step 2.4b, both red-first; and BENCH 3 arrives from the
> dead Phase 1 as new Step 2.9. Steps 2.1 through 2.4 stand as rev 3 wrote them.

> ⚠️ **Rev 5 DOES change the scope, and this is the one amendment on this page that widens a phase
> rather than correcting it. D357.** The two sentences above and below this block contradicted each
> other: the exit criterion at `:2360` requires columns *"arriving in the browser"*, and `:2610` says
> nothing under `frontend/` subscribes to `HEAT_COLUMN` until Step 3.5. Both cannot hold, and the
> second was the one the code implemented, so the phase would have shipped a transport nothing could
> exercise and Step 2.8's acceptance read would have passed by observing **nothing**.
>
> **So Phase 2 also builds the consumer**: a `HEAT_COLUMN` subscription in `topics.ts`, a
> `WebSocketDataSource.onHeatFrame` callback, a product-keyed mailbox registry, and an integration
> test that drives a frame from the transport to a decoded column. **Rendering is NOT pulled
> forward** - Phase 3 still owns the canvas - so the exit is a decoded column proved to have
> arrived, which is what `:2360` asked for all along.
>
> **The subscription is OFF by default and asked for with `?heat=1`** (D362). Asking is what makes
> the server walk the book twenty times a second, and there is no renderer until Phase 3, so an
> always-on subscription would arm every dashboard on every route for nothing. Step 2.8's verify
> line and Step 3.5 below are both amended to match.

**2.1** Red first: `tests/websocket/test_binary_frame_relay.py::test_bytes_message_is_sent_unwrapped`, a
`_QueuedOutboundMessage` carrying `bytes` reaches `websocket.send` byte-identical. Verify: fails, because
`_encode_binary` (`server.py:620-627`) calls `json.loads` on bytes, raising `UnicodeDecodeError`.

**The JSON-subprotocol arm is a positive control and is labelled as one.** `_send_to_client:629-638` takes
the `else` branch for a JSON client and `await websocket.send(bytes)` already emits a byte-identical
binary frame under websockets 14.2. Rev 1 presented it as a second red arm; it is green today and its job
is to prove the test can pass at all. Per the "positive control can be the defect" rule, it is built from
the real producer's output, not by loosening the binary arm until it admits something.

**2.2** Widen `_QueuedOutboundMessage.message` to `str | bytes` (`server.py:195-201`),
`_make_outbound_message` (`:806-813`) and `_broadcast` (`:993`) to match, and add the early bytes branch
to `_send_to_client` (`:629`). Verify: 2.1 passes; re-add the transcode and it dies.

**2.3** Red first: `tests/websocket/test_heat_stream.py`, seven arms. Rev 2 had four.
`test_heat_frames_are_topic_filtered`: a client without `HEAT_COLUMN` receives none.
`test_heat_topic_is_registered`: `"HEAT_COLUMN" in VALID_TOPICS`, and `_handle_subscribe` with
`["HEAT_COLUMN"]` returns `ok=True` rather than `unknown_topic`.
`test_heat_never_enters_a_replay_registry`: `HEAT_COLUMN` is in none of `_LATEST_ONLY_TYPES`,
`_history_buffers`, `_HISTORY_TYPES`, `TOPIC_FILTER_BYPASS` (D14).
`test_heat_does_not_evict_the_trade_tape`: 300 heat frames and 1 TRADE enqueued to a client that is not
draining leaves the TRADE deliverable (D13).

**Arms 5 and 6, added in rev 3 (G11).** Step 2.4's mutation clause named two tests that no step in rev 2
created, so both mutations pointed at nothing: `test_sample_is_not_called_with_zero_subscribers` (D23's
gate), and `test_a_one_second_clock_jump_emits_one_column` on a fake clock (D22's resync).

**Arm 7, added for M2:** `test_heat_mailbox_keeps_the_newest`. Enqueue columns 1, 2 and 3 to a client
that is not draining, then drain, and assert the client receives **column 3 only**, with two evictions
counted. Under rev 2's `deque(maxlen=40)` drained with `popleft()` the client would have received 1, 2,
3 in that order, oldest first, which is the opposite of the F10 rule D13 cited to justify it.

Verify: all seven fail.

> 🔴 **CORRECTION 2026-08-21, found while writing Step 2.3's red arms. Step 2.4 as written below
> contradicts Step 2.4a and D24, and 2.4a wins because it is later and because D24 is a decision
> rather than a step.** Rev 4's preamble says "Steps 2.1 through 2.4 stand as rev 3 wrote them", which
> is true of 2.1 to 2.3 and false of 2.4. Three things change and the rest of the step stands.
>
> **1. There is no `_heat_broadcast_loop`, because it would be the second sampler.** Rev 3 needed two
> samplers, one at 1000 ms for the store and one at 50 ms for the live tail, and put the second one
> inside `server.py`. 2.4a's closing line is explicit that this is refused: *"Two samplers on one book
> is refused, per D24's closing line, and 2.4a is what makes one sampler possible."* The one sampler is
> `main.py`'s, at `_start_column_sampler`. So `server.py` gains an entry point,
> **`broadcast_heat_column(frame: bytes)`**, and `main.py`'s existing `emit` fans out to it. Everything
> else 2.4 asks of `server.py` is unchanged: the topic, the one-slot mailbox, the routing and the drain
> order.
>
> **2. D23's gate moves from `sample()` to the live emit, which is where 2.4a already puts it.** With
> one sampler the store needs the sample whether or not anybody is watching, so *"`sample()` is not
> called with zero subscribers"* is unsatisfiable as written. 2.4a's own sentence is the correct
> statement: *"the store emit stays gated on `HEATMAP_STORE_ENABLED`, the live emit on D23's subscriber
> gate."* Arm 5 of Step 2.3 is therefore
> **`test_live_emit_is_not_called_with_zero_subscribers`**, same gate, one layer down.
>
> **3. D23's cost argument survives at the flag, not at the frame.** D23 exists so the live process
> does not pay 20 Hz for a dev route nobody has open, and a per-frame emit gate does not deliver that
> on its own, because the book walk happens before the emit. So the sampler's START gains a second
> condition and the interval gains a setting:
>
> | setting | default | what it does |
> |---|---|---|
> | `HEATMAP_SAMPLE_INTERVAL_MS` | `1000` | the sampler's cadence, 2.4a's words verbatim. The POC sets **50 for NQ only** |
> | `HEATMAP_LIVE_ENABLED` | `false` | whether the live tail is served at all. The POC sets it **true for NQ only** |
>
> `_start_column_sampler` starts the task when `heatmap_writer is not None` **or**
> `HEATMAP_LIVE_ENABLED`, and returns `None` otherwise, which is today's behaviour unchanged for a
> product with both off. Three states, all reachable: store on and live off samples at 1000 for the
> store alone; live on samples at 50 with the live emit still gated per frame on a subscriber; both off
> starts nothing. **The reason this is two settings and not one** is that the cadence and the audience
> are different questions: the store may want 1 Hz on a product that serves no live tail, and folding
> them into a single `interval_ms=0 means off` would make the POC's NQ value silently also a store
> change.
>
> **What did NOT change:** `run(emit)` stays the single home of the clock per G10, so BENCH 3 still
> measures the production loop by construction; the probe still calls it; `TIER_SECONDS` is still
> untouched; the mailbox is still one slot with an eviction counter.

**2.4** Add `_heat_broadcast_loop` to `src/booksmart/websocket/server.py`, **calling
`ColumnSampler.run(emit)` rather than writing its own clock** (G10, D22). Gate it on at least one client
subscribed to `HEAT_COLUMN` (D23). Add `HEAT_COLUMN` to `VALID_TOPICS` (`:154`); add `self._client_heat`
alongside `_client_hot` at `:348`, `:510`, `:570` and `:608` **as a one-slot mailbox with an eviction
counter, not a deque** (M2, M3); route it in `_enqueue_for_client` (`:825-851`) and drain it last in
`_drain_client_queue` (`:853`). Do **not** add it to `_HOT_EVENT_TYPES`, `_LATEST_ONLY_TYPES`,
`_PERSIST_EXCLUDED_TYPES`, `_HISTORY_TYPES` or `TOPIC_FILTER_BYPASS`. Start the task next to
`self._depth_task` at `:480` and cancel it beside `:517-523`.

Verify: 2.3's seven arms pass. Mutations, one per arm: route heat onto `_client_hot` and the trade-tape
arm dies; remove `HEAT_COLUMN` from `VALID_TOPICS` and the registration arm dies; bypass the topic filter
and arm 1 dies; register it in `_LATEST_ONLY_TYPES` and arm 3 dies; remove the subscriber gate and arm 5
dies; replace `run(emit)` with `sleep(0.05)` and arm 6 dies; **make the mailbox a FIFO deque and arm 7
dies** on receiving column 1 first.

**2.4a NEW IN REV 4. The ingestion seam. This is the step the operator's ruling names, and nothing after
it is safe until it lands.**

**The defect, measured, and reproduced in §0.5.4 with its output pasted.** `sample()` stamps its returned
frame with `_bucket_close_ms(now_ms, 0)`, which floors to whole seconds (`sampler.py:265-269`), and emits
that same frame to tier 0 on every call (`sampler.py:158-159`). At `interval_ms=1000` the sample grid and
the tier-0 grid coincide, which is why part A never sees it. At 50 ms, four consecutive samples return one
distinct `epoch_ms` between them.

🔑 **Why this is a blocker and not a tidy-up: raising `interval_ms` to 50 without it CORRUPTS THE STORE.**
Tier 0 would take twenty rows a second all claiming the same bucket close, on a live production table that
part A already writes. So this is not "the renderer would see a stuttering clock"; it is a write path
defect that a POC flag would introduce into shipped code.

**Red first**, `tests/heatmap/test_sampler.py`, four arms, each on the real `ColumnSampler` and none on a
stub:
1. At `interval_ms=50`, four samples 50 ms apart return four **distinct** `epoch_ms`, on the 50 ms grid.
2. At `interval_ms=50`, twenty samples across one second emit **exactly one** tier-0 frame, at that
   second's close, with `source_count == 20`.
3. At `interval_ms=1000`, everything part A pins is unchanged: one sample emits one tier-0 frame at the
   second close with `source_count == 1`. **This is the positive control and it is built from part A's
   own existing assertions**, not by loosening arm 2 until it admits the old behaviour.
4. The live frame is **not** handed to the store emit at all. A sampler at 50 ms with a recording `emit`
   yields no tier-0 row per sample.

✅ **What is already correct, verified at `cf56fc2` by Step 0.0, and it narrows the fix to two lines.**
`run()` is not part of the defect. It anchors the grid with
`first_ms = ((now_ms // self._interval_ms) + 1) * self._interval_ms` (`sampler.py:179`) and samples at
`first_ms + k * self._interval_ms` (`:190`), so the **clock already honours `interval_ms`** and D22's
absolute-target discipline needs no change. The whole defect is that the *stamp* and the *tier-0 emit*
ignore the clock: `_bucket_close_ms(now_ms, 0)` reads `self._tiers[0]`, which is `TIER_SECONDS[0] == 1`,
whatever the sampler is clocked at. An implementer who reads "the sampler is second-granular" and goes
to rewrite the run loop will change working code and leave the bug in place.

**Then implement.** The live frame is stamped on the sampler's own `interval_ms` grid and returned; tier 0
becomes an accumulator like tiers 1 to 4, closing on its own second boundary through `_accumulate`
(`sampler.py:271`, which today starts at `range(1, len(self._tiers))`). **The
stored tier ladder is NOT renumbered**: `tier` is a column in `heatmap_columns` and a cursor field in
`fetchHeatmapHistory`, so inserting a 50 ms tier below tier 0 would be a migration, and it would break
every page cursor already in flight. `TIER_SECONDS` is untouched.

**Mutations, one per arm.** Arm 1: restore `_bucket_close_ms(now_ms, 0)` for the return value and the four
timestamps collapse to one. Arm 2: emit tier 0 per sample and `source_count` reads 1 with twenty rows.
Arm 3: make the new grid unconditional rather than a function of `interval_ms` and the 1 Hz behaviour
shifts under part A's own tests. Arm 4: re-add the per-sample tier-0 emit and the arm dies on row count.

**Then wire the cadence.** `main.py:2034` constructs `ColumnSampler(order_book, product_spec.tick_size)`
at the default 1000. The interval becomes a setting, default **1000**, and the POC sets it to **50 for NQ
only**, which is the product every one of S2, S3 and S4 is already scoped to. **One sampler, two emit
gates**: the store emit stays gated on `HEATMAP_STORE_ENABLED` (`main.py:1858`), the live emit on D23's
subscriber gate. Two samplers on one book is refused, per D24's closing line, and 2.4a is what makes one
sampler possible.

**Cost, named because it is real and lands on the live path:** at 50 ms the book is walked twenty times a
second instead of once, on NQ. `sample()` calls `get_resting_levels()` and `_to_ticks()` per call. BENCH 3
at Step 2.9 reports it.

**2.4b NEW IN REV 4. `divergence.py`, which rev 3 gave to Step 1.4 and part A did not build.** D21's
`DIVERGED` flag has no producer on disk. It is a POC concern rather than a store concern, which is
presumably why part A left it, and Phase 2 is where it lands because the flag rides the same frame. Build
it to D21 **as amended by ruling 4 of 2026-08-14: `dwell_ms` is 100, not 750**, and to M8's suppression
rule, which suppresses `DIVERGED` while either `_dropped_from_queue_by_type["mbp"]` or
`_queue_overflow_drops_by_type["bbo"]` is rising. Red first, with rev 3's Step 1.3 arm as written: a BBO
disagreement held past the dwell sets the flag and one held under it does not. Mutation: `dwell_ms` to 0.

**2.5 REPLACED IN REV 4 BY D25. The client codec is already built; this step is a deletion, not a
rewrite.**

Rev 3 wrote a BKH1 client decoder here: `columnFrame.test.ts`, a checked-in `__fixtures__/column.bin`, a
Python byte-identity test to stop the two languages drifting. **None of it is written.** `bkh2.ts` and
`bkh2.test.ts` exist, decode to `{header, dense}`, and are already pinned. The byte-identity concern is
answered better than rev 3 answered it, because both sides now decode the *same* format from the *same*
frame table rather than two formats kept in step by a fixture.

What survives from 2.5 is one arm, and it is worth keeping: **`frontend/src/services/ws/codec.test.ts`,
"a binary column frame is returned raw, not msgpack-decoded"**, written against the `BKH2` magic. Red
first. Mutation: remove the magic check from `codec.ts` and it dies.

**2.6 REWRITTEN IN REV 4.** The transport half stands; the decoder half is gone.

Add the `BKH2` magic check to `frontend/src/services/ws/codec.ts`; add a heat variant to `WorkerMessage`
in `frontend/src/services/ws/protocol.ts:197-199`; give `post()` in
`frontend/src/services/ws/worker.ts:50-52` an optional transfer list and post the `ArrayBuffer`
transferably from `sock.onmessage` (`:160-175`). **Check
`frontend/src/services/auth/login.ts:80`, the second caller of `decodeFrame`** (D15).

Then call `decodeBkh2` on the received buffer and carry the result as `{ts: header.epoch_ms, header,
dense}`, which is **exactly `HeatmapHistoryColumn`**, the type `fetchHeatmapHistory` already returns.
That single line is the seam on the client side: after it, `joinColumns(history, live, tJoinMs)` type
checks with no adapter and no second column type.

**Three things rev 3 specified here are now gone with BKH1**, and none of them is a loss:
- The `new Uint16Array(buf, 32, rowCount * 2)` zero-copy view, and with it both of rev 3's payload-offset
  mutations. `decodeBkh2` allocates its plane; the offset it could be wrong about is checked by
  `bkh2.test.ts`, and an out-of-band row raises rather than rendering a plausible half-empty column.
- The `absIdx % 1_728_000 === column_idx` check from D4. `epoch_ms` is absolute and needs no modulo.
- The `column.bin` fixture and its Python byte-identity test.

Verify: 2.5's codec arm passes; `npx tsc --noEmit` clean; `npx vitest run` green. **Mutation, and it is
the one that matters now:** have the worker hand the engine a raw `ArrayBuffer` instead of a decoded
column and the `joinColumns` type check fails at compile time. That is the seam being load-bearing rather
than documented.

**2.7** Red first: `frontend/src/features/heatmap/heatMailbox.test.ts`, driving 10 frames into a mailbox
bounded at 4 leaves the 4 newest, in order. Per S7, stub the mailbox first so the red is on the assertion.

Then wire it into `frontend/src/services/ws/ConnectionManager.ts` by **adding `case 'heat':` to the
`onWorkerMessage` switch at `:111-141`, alongside `case 'event'` at `:126-128`** (G4).

Rev 2 said "add the mailbox to dispatch (`:144-163`) before the `eventType` string check at `:150-151`",
and that is wrong twice over, read on disk at HEAD. `dispatch` is not where worker messages arrive: it
takes a `Record<string, unknown>` and is called from exactly one place, `case 'event'` at `:127`. A heat
variant would fall off the end of the switch at `:141` and be discarded **before** `dispatch` was ever
entered, so a branch placed inside `dispatch` is unreachable code and the frames vanish silently, with the
codec, the transfer and the mailbox all working. The `eventType` check at `:150-151` is a red herring: it
guards the event path and the heat path does not pass through it.

**Why this mailbox keeps four and D13's server mailbox keeps one.** They are not the same rule and the
asymmetry is deliberate. On the server, a client that is not draining is slow, and handing it a backlog of
stale columns is worse than handing it the newest; D13 rules one slot for that reason. On the client the
bytes have already arrived, so applying all four in arrival order costs nothing and fills four ring slots
that would otherwise render as scars. Newest-wins on the wire, in-order on the ring.

Verify: 2.7 passes; the ten-frame arm passes end to end through `ConnectionManager`. Mutation (G14):
delete `case 'heat':` from the switch and an arm asserting the mailbox receives a posted heat message
through `onWorkerMessage` dies. That arm is what pins the G4 defect, so write it as part of 2.7 rather
than testing the mailbox in isolation.

**2.8** Gate and deploy. **The frontend line is rewritten in rev 4**, per the build-artifacts note at the
head of §4: a bare `npm run build` writes straight into the live caddy mount and is forbidden on this
tree.

Gate: `PYTHONPATH=src python -m pytest tests -q`; `python -m ruff check src scripts tests`;
`cd frontend && npx vitest run && npm run typecheck && npm run check:no-legacy-client`.
**`npm run typecheck` and not `npx tsc --noEmit`**, per the correction at §0.6: the bare form
typechecks zero files and exits 0, so it would have passed this gate on a tree that does not compile.

Then deploy. Two artifacts on two clocks, and the order is the point: **the Python image first, the
frontend second.** A Python image carrying `HEAT_COLUMN` with no client to subscribe emits nothing,
because D23 gates the loop on a subscriber, so that half-landed state is inert. The reverse order ships a
dev route that subscribes to a topic the server does not serve.

⚠️ **That paragraph was FALSE when it was written, and the council caught it as blocker B2 on
2026-08-21. It is true now because the code changed, not because the argument was re-read.** D23's
gate sat at `broadcast_heat_column`, which skips only the per-client fan-out, and
`main.py:2075-2077` said so in its own comment: *"one sampler serves both paths, so the book walk
happens either way and the only work left to skip is the per-client fan-out"*. So the half-landed
state was not inert. It was the 50 ms book walk twenty times a second, and the 150 to 600 ms
event-loop stalls of blocker B1, buying **zero** delivered frames, because nothing under `frontend/`
subscribes to `HEAT_COLUMN` until Step 3.5 (`:2769-2771`).

**Both halves were internally consistent, which is why per-phase review passed each one.** Step
2.4a's design is right about where D23's gate is; Step 2.8's deploy argument is right about what
inert would require. Nothing read the two together until a gate was given both.

🔑 **And the council's framing of this as a contradiction between two steps understates it. D23
itself, at `:1532-1535`, is older than both and already specified the fix in one sentence**,
including the acceptance test that was never written. See the note there. This paragraph was not
one of two defensible readings; it was the one that matched the decision, and the code was the half
that had drifted.

⚠️ **The clause "nothing under `frontend/` subscribes to `HEAT_COLUMN` until Step 3.5" is now
SUPERSEDED, and it is left standing above because the paragraph is a record of what was measured on
2026-08-21 rather than a live statement. D357 and D362.** Phase 2 builds the subscription, so the
half-landed state that paragraph describes can no longer occur in the direction it feared. **The
deploy order it argues for is UNCHANGED and is the reason this note is here rather than a rewrite**:
Python image first, frontend second. What changed is why. It used to be that a frontend-first deploy
would ship a route asking for a topic the server does not serve; now it is also that a
Python-image-first deploy is genuinely inert, because the browser half arrives with the frontend and
the subscription is off until a page passes `?heat=1`. Both directions of the old argument now hold
for the first time.

🔑 **The fix is the reviewer's option (b), applied at `339f2104`:** `ColumnSampler.run` takes
`live_wanted` and skips `sample()` entirely when the store arm is off and the predicate says nobody
is listening, and `_start_column_sampler` binds it to the server's own `has_heat_subscribers`. The
gate is the **wire arm alone**, because D345 puts the store behind its own setting and GC and ES
must keep persisting whatever the wire wants. This also closes the council's M6, which is the same
gate seen from the flag's side. **Step 2.9 is unaffected**: BENCH 3 attaches through
`ColumnSampler.run(emit)` with an `emit` supplied, and the gate never fires on that arm.

Python image, using Step 0.13's block with `rithmic-bridge` dropped and the overlay kept (G14, D302):

```bash
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml \
  --env-file .env.prod -p booksmart build booksmart-nq
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml \
  --env-file .env.prod -p booksmart up -d --dry-run --force-recreate booksmart-nq
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml \
  --env-file .env.prod -p booksmart up -d --force-recreate booksmart-nq
```

Frontend: `scripts/deploy.ps1`, which is the only thing allowed to produce a `dist` here. It builds into
`dist.next`, aborts there on failure without touching a container, swaps atomically, and keeps the
previous build as `dist.rollback`. Do not shortcut it.

The bridge is untouched from here to the end of the plan; Phase 0 is the only phase that rebuilds it.
Confirm the recreate landed with `.Created`, as in Step 0.13.

Verify: **on NQ, with `?heat=1` on the URL**, frames arriving at ~20 Hz, decoding through
`decodeBkh2` without throwing, with `header.tier == 0` and `epoch_ms` advancing 50 ms per frame.
**That last clause is 2.4a's acceptance read on the wire rather than in a test**, and it is the one
that fails if the seam fix regressed.

⚠️ **The two conditions in bold were added under D357 and D362, and without them this read passes by
observing nothing, which is exactly the failure the council found in it.** The live tail is declared
on NQ alone (`docker-compose.yml`, D359's rollout shape), so a GC or ES tab is correct to be silent.
The subscription is off until a page asks, because asking is what makes the server walk the book
twenty times a second. Neither condition is discoverable from the console: a silent tab looks
identical whether the flag is off, the product is wrong, or the transport is broken. Read the
mailbox rather than the console if the frames are not obvious - `heatMailboxes.drain('nq')` returns
decoded columns and distinguishes "nothing arrived" from "arrived and would not decode", which the
console cannot see. ⚠️ **And the console cannot see the decode either, which halves this read and is
worth knowing BEFORE standing in front of it.** `heatMailboxes` is a module singleton and is
attached to `window` nowhere, so nothing in a built bundle can call `drain` from a console. What the
browser can actually show is **arrival**: DevTools, Network, the WS connection, Messages, binary
frames at about 20 Hz. `tier == 0` and the 50 ms `epoch_ms` step need the codec, and the instrument
for those is the integration test committed in this phase, which drives a frame through the real
`WebSocketDataSource` and the real `ConnectionManager` into a decoded column.
⚖️ **Deliberately NOT fixed by exposing the registry on `window`.** A one-line `import.meta.env.DEV`
hook is false in the deployed build and so would not help here at all, and an unconditional one adds
a global to production for a POC read. The split above is the honest description of what this step
can verify live; Phase 3's canvas is what makes the decode visible without a test.

Also record whether `permessage-deflate` is active: `websockets.serve` at `server.py:458-470` sets no
`compression`, so the library default applies. ⚠️ **Rev 3's reasoning here inverts under D25 and the
conclusion with it.** Rev 3 expected "a 4 KB mostly-zero payload compresses hard". A BKH2 frame is
`40 + 4 * level_count` of dense sparse entries with no zero run to exploit, so the ratio will be far
worse and the CPU may not be worth paying at 20 Hz. Measure it rather than assuming either way;
`compression=None` is the knob.

✅ **MEASURED 2026-08-21, and the answer is to leave the knob alone. Table and control in
`tasks/heatmap-phase-2-2026-08-21.md` §"permessage-deflate stays on".** The paragraph above is right
about the frame and wrong about the conclusion, and the thing it does not account for is **context
takeover**. Within one frame BKH2 compresses only to **0.75 to 0.83**, exactly as predicted. But the
extension keeps the LZ77 window ACROSS frames by default, and at 20 Hz the previous column is the
dictionary, so the measured ratio is **0.107 to 0.120** at 10 to 57 us per frame, about **0.1% of
one core**. `compression=None` would surrender eight ninths of the saving and cost two to three
times the CPU. Frames were synthetic; BENCH 3 confirms on live tape.

**2.9 NEW IN REV 4. BENCH 3, inherited from the dead Phase 1, and success criterion S3.**

Rev 3's Step 1.6 built `scripts/probe_column_stream.py` for this and part A never did. It belongs here
because Phase 2 is the first step that clocks the sampler at 50 ms, which is what every one of S3's
bounds is about.

Attach to a live NQ book **via `ColumnSampler.run(emit)`, not a second loop** (G10), run 10 minutes, and
print every metric S3 bounds. **Run it in the container**, per the transport note at the head of §4:
`scripts/` is in the image after Phase 0 and the host cannot reach NATS.

Two rows change from rev 3's table, both with D25:
- `bytes per column` is no longer read against a predicted 4,128. A BKH2 frame is `40 + 4 * level_count`,
  so report the distribution and its p99, which is what the transport budget actually needs.
- `missing column_idx count` becomes **missing 50 ms grid slots**, counted off `epoch_ms`. There is no
  `column_idx` and no modulo.

  ⚠️ **AMENDED 2026-08-21 for the council's N5, which gives this row its host baseline.** The B1 run
  emitted **1,541 frames against 1,600** in 80 seconds at 20 Hz, so **3.7% of grid slots were already
  missing on a host doing nothing but the harness and a 10 ms ticker**. That is `run()`'s
  `delay < -period` branch re-anchoring and emitting nothing for the slots it skipped, which is the
  correct behaviour and not a defect; what it means for BENCH 3 is that a container number is only
  readable against it. **A rate at or under 3.7% is the cadence's floor on this hardware and not a
  finding. A materially higher one is the container costing something the host does not**, and that
  is the answer this row exists to give before the deploy rather than after. The 1000 ms control arm
  missed **zero**, so the loss is specific to 20 Hz and not to the harness.

One row is added, because 2.4a introduced the cost and nothing else would see it: **book walks per
second**, and the wall time `sample()` spends in `get_resting_levels()` and `_to_ticks()` at 20 Hz.

⚠️ **AMENDED 2026-08-21 for the council's M2. The paragraph above names the two methods that are not
the cost, and it is kept because the reason it is wrong is the finding.** Measured while closing
blocker B1: `_to_ticks` is 2,797.7 ms of 15,624.2 ms of `sample()`, and `get_resting_levels` is a
bare return on the harness book and not worth timing separately. Together they are under 20%.
`_accumulate` is 36.6% and `_recompute_scale_ref` was **about 8% of the CPU and 100% of the stall**,
and neither is in the instrument as specified. So this row, run exactly as written, would have
reported a healthy number and passed S3 while the event loop was late by 196 ms.

**The row is therefore whole-`sample()` wall time with a per-method breakdown, plus the event-loop
lateness of a co-resident ticker.** Lateness is the half that matters and it is not a CPU number:
B1 cost 30 slots over 100 ms in 80 seconds while total CPU moved by about one point, so a
percentage-of-core row cannot see it. Report `lag_max_ms`, `lag_p99_ms` and the count of slots over
100 ms against a control arm at 1000 ms, which is what makes an absolute number readable.
`scratchpad/bench_b1.py` is the working shape and already carries the control.

**And carry B1's caveat into S3 rather than letting BENCH 3 rediscover it.** After the fix the 50 ms
arm still costs **11.33% of a core against 1.05% at 1 Hz**. That is the intrinsic 20x cadence cost
this plan does budget at `:2500-2502`; what B1 changed is the stall, not the cost. If S3 has a CPU
bound, it is that number the bound has to be set against.

> 🔑 **Why a per-phase review could not have caught this.** 2.4a introduced a cost and 2.9 specified
> the instrument for it, and the two were written against different mental models of where the cost
> was. Each step is internally consistent, so a reviewer reading either one alone passes it. This is
> the same shape as B2 and it is the argument for the phase-end council existing at all.

**Verify: BENCH 3, read against S3's bounds rather than filed as a report.** Paste it. Success criterion
S3. If the distance-from-mid distribution says 1,024 rows is the wrong band, change it here, before any
GPU work depends on it.

### Phase 3: `HeatmapEngine`, WebGL2, live ring, on a column source

Ends with a rendered live heatmap and BENCH 4. Frontend only, no image rebuild.

> 🎚️ **This phase's gate is `opus-phase-reviewer` at `max` effort, not the definition's `xhigh`.**
> Operator ruling 2026-08-21, registered in `tasks/operator-rulings.md`. It stays a single leg and
> does not become a council: Phase 3 rebuilds no image and deploys through `deploy.ps1` alone, which
> is what put it below the council bar in the first place. What the ruling raises is the tier of the
> one leg it gets, because Phase 3 is the first phase whose output is a rendered picture rather than
> a value a test can assert on, so a defect here is one the suite structurally cannot catch.
> ⚠️ **Effort binds on the `agent()` call, not on the agent definition**, so a dispatch that omits
> `effort: "max"` runs at `xhigh` and nothing reports the difference.

> 🔑 **THIS IS THE PHASE THE OPERATOR RULING GOVERNS. Live only.** No store query, no tier selection from
> the visible span, no paging on zoom, no LOD pyramid. The ring is the live tail and ruling 2 says so.
> **The one thing Phase 3 owes the future is Step 3.0**: the engine takes a *column*, not a socket frame,
> so `fetchHeatmapHistory` and `joinColumns` become a source later instead of a rewrite. Every other step
> in this phase is a live-rendering step and is measured by S4 and BENCH 4.
>
> **The test for whether the seam is real is a compile error, not a paragraph.** If a later sprint can
> feed the engine from `fetchHeatmapHistory` by writing one call and changing no engine code, the seam
> held. Step 3.0's contract test is what makes that checkable now rather than discoverable then.

**3.0 NEW IN REV 4. The seam. The engine's input type, and nothing else.**

`HeatmapEngine` consumes `HeatmapHistoryColumn`, the type `fetchHeatmapHistory.ts` already exports and
already returns: `{ts: number, header: Bkh2Header, dense: Uint16Array}`. It does **not** consume an
`ArrayBuffer`, a `MessageEvent`, a `WorkerMessage`, or anything else that names a transport. Step 2.6
already produces that shape from the live socket, so the live path is one implementation of the source
and the history fetch is the other.

**The type moves out of `fetchHeatmapHistory.ts` and into its own module**,
`frontend/src/features/heatmap/column.ts`, re-exported from where it is today so nothing breaks. It is
about to be the input of a renderer that has no business importing a fetcher, and leaving it where it is
would make the engine depend on the history client, which is the coupling this step exists to prevent.

Red first: `frontend/src/features/heatmap/engine/columnSource.contract.test.ts`, three arms, no GL.
1. A live column built from a `decodeBkh2` result and a history column from `fetchHeatmapHistory` are
   **the same type**, asserted by passing both through one function typed to the source.
2. `joinColumns(historyColumns, liveColumns, tJoin)` accepts both arrays and returns one ascending array,
   with no cast and no adapter at the call site.
3. `HeatmapEngine`'s public ingest method accepts that array and imports nothing from
   `services/ws` or from `fetchHeatmapHistory`.

Arm 3 is the load-bearing one and the other two exist to make it meaningful. **Mutation:** give the
engine an ingest method taking `ArrayBuffer` and decoding internally; arms 1 and 3 both die, arm 3 on the
import assertion. That mutation is exactly the rework the ruling forbids, so it is the one worth pinning.

⚠️ **What this step deliberately does NOT do**, so nobody reads the seam as permission to build the
reader: it does not call `fetchHeatmapHistory`, does not add a route parameter for a span, does not select
a tier, and does not render anything older than the ring. The successor named in §6 does all of that.

**3.1** Red first: `frontend/src/features/heatmap/engine/mapColumn.test.ts` for the pure function
`mapColumnIntoScratch(column, viewportBaseTick, texRows, scratch)`: full overlap, partial at the low end,
partial at the high end, no overlap at all, and the scratch zeroed outside the run. No GL. Per S7, stub
the module so the red is on the assertion. Implement per D16, then mutate `dstStart` by one to kill it.

**Changed in rev 4:** the first parameter is `column`, not `frame`. It reads `column.header.base_tick`
and `column.dense`, both of which `decodeBkh2` already produced, so this function never sees bytes. That
is Step 3.0 applied at the first place it bites.

**3.2** Red first: `frontend/src/features/heatmap/engine/ring.test.ts`, the five wrap arms of D17, on the
pure ring logic with no GL: a slot written before wrap reads back; a slot written after wrap reads back;
a jump of **exactly 2,400** clears rather than aliasing onto the same modulo slot; a jump of **more than
2,400** clears; an index reset (a backwards jump) clears. Each asserts that
a stale slot reads as a **hole**, not as data. Implement `slotIdx: Float64Array(2400)` per D17. Mutate:
drop the `slotIdx` equality check on read and the exactly-2,400 arm dies; use `Int32Array` and the
absolute-index arms die on overflow.

**Changed in rev 4 by D25, and the change removes a failure mode rather than a test.** The slot index is
now derived from the column's own `ts`, as `Math.floor(column.ts / 50)`, not from a `column_idx` field;
BKH2 carries no such field and `epoch_ms` is absolute. Rev 3's fifth arm read "an index reset (backwards
jump, **which is also the midnight case**)". There is no midnight case any more: a day-scoped index wraps
to zero once every 24 hours and an absolute one never does. The arm stays, re-pointed at a **backwards
`ts`**, because a clock step backwards is real and a stale slot must still read as a hole when it happens.
`Float64Array` stays and its reason strengthens: `Math.floor(epoch_ms / 50)` is about 3.5e10 today, which
overflows `Int32Array` by three orders of magnitude, where a day-scoped index never would have.

**3.3** Rev 2 wrote this as a single implement-then-verify step whose verify line ended "unit tests for the
re-derive trigger pass", and no step in the plan ever created them. G8 splits it in two, red first.

**3.3a** Red first: `frontend/src/features/heatmap/engine/reDerive.test.ts`, on the pure predicate, no GL.
Four named arms: a `base_tick` inside the middle 1024 rows does not re-derive; one exactly on the
boundary row does not (the comparison is strict); one row past it does; and a re-derive resets the
departure reference so the next column measures from the new base, not the old one. Mutation: change the
threshold from 1024 to **2048** and the "one row past" arm dies. That mutation is the whole point of the
file, because a threshold of 2048 is exactly the value a reader would guess from the texture height and it
silently disables re-derive on a live feed.

**3.3b** Red first: `frontend/src/features/heatmap/engine/renderState.test.ts`, on a **stub GL context**
that records calls, so the states are distinguishable without a GPU. Three arms, each asserting a
different observable: `UNSEEDED` issues no `texSubImage2D` and paints the explicit empty state;
`UNCONFIRMED` uploads the column but takes the distinct treatment; **a missing 50 ms grid slot** leaves
the slot readable as a hole and paints a scar. The bar is that the three are told apart from each other,
not merely that each runs. Mutation: collapse `UNCONFIRMED` into the normal path and its arm dies.

**Changed in rev 4 by D25:** "a missing `column_idx`" becomes "a missing grid slot", read off `ts`. The
three flag names are unchanged and are `bkh2.ts`'s exported constants, `FLAG_UNSEEDED`,
`FLAG_UNCONFIRMED`, `FLAG_SUSPECT` and `FLAG_DIVERGED`, so the render rule reads the same bit the sampler
sets rather than a name re-declared on the client.

**3.3c** Write `frontend/src/features/heatmap/engine/HeatmapEngine.ts`: its own `<canvas>`, WebGL2 context,
`RG16UI` ring texture 2048 x 2400, `texelFetch` in the fragment shader, one `texSubImage2D` per column,
the CPU ring of 3.2, re-derive on base-tick departure per D17, palette per D18, `UNSEEDED` rendering
nothing with an explicit on-canvas state, `UNCONFIRMED` rendering the book with a distinct treatment, and
a missing grid slot, `SUSPECT` and `DIVERGED` rendering as scars. Its ingest method takes the column type
of Step 3.0 and it imports no transport. Verify: `npx tsc --noEmit` clean; 3.0, 3.1,
3.2, 3.3a and 3.3b pass.

**3.4** Red first: `frontend/src/features/heatmap/heatmapLayout.contract.test.ts`, modelled on the existing
`frontend/src/features/chart/chartLayout.contract.test.ts`: `HeatmapEngine` creates exactly one canvas, it
does not query or attach to the `ChartEngine` canvas element, and mounting both leaves two independent
contexts. Verify: fails first. This is the mechanical half of the single-canvas rule; operator decision 2
is the judgement half. Mutation (G14): have `HeatmapEngine` adopt an existing canvas by
`querySelector('canvas')` instead of creating its own, and both the one-canvas arm and the
two-contexts arm die.

**3.5** Add a dev-only route rendering the engine, reachable by URL and **not** registered in
`frontend/src/app/sections.ts`.

⚠️ **HALF OF THIS STEP IS ALREADY DONE, and the half that is done is the opposite of what the step
says. Amended under D357 and D362; the superseded sentence is kept below rather than deleted.** It
read: *"reachable by URL and **not** registered in `frontend/src/app/sections.ts` or
`frontend/src/services/ws/topics.ts`. The route subscribes to `HEAT_COLUMN`, which per D23 is
deliberately absent from `ws_contract.json`, so the subscription is written `'HEAT_COLUMN' as
ContractEventType`, with a comment naming the decision."* The
subscription moved into Phase 2, and it went **into** `topics.ts` rather than beside it: `HEAT_TOPIC`
carries the cast and the comment naming D23, and `activeProductTopics(section, { heat })` is read by
both production `replaceTopics` call sites. Two call sites answering the same question independently
is the shape of blocker B2, which this plan has already paid for once.

**The `sections.ts` half stands unchanged**, and so does the reason: a dev-only route has no place in
the section matrix. **What 3.5 still owes is the RENDERER and nothing else** - mount the engine on
that route and drain `heatMailboxes` for the active product. The topic, the callback, the registry
and the integration test all exist. **The route must pass `?heat=1`** or it will render an empty
canvas and look like a codec fault: the subscription is off by default because asking for it is what
makes the server walk the book twenty times a second, and until this step there was nothing to draw.

The house pattern the old sentence cited is unchanged and is now followed in `topics.ts` itself:
`topics.ts:26` carries `'KILLZONE_UPDATE' as ContractEventType,` with the comment "appended to the
contract by P3-0" (G6).

Verify: `npm run typecheck` is clean, `npx vitest run` is green, and `npm run check:no-legacy-client`
passes. ⚠️ **`npx tsc --noEmit` was the verify line here; it typechecks ZERO files in this project
and passes on any tree at all, so it is written out rather than left to the blanket correction at
`:2079`** (D349). Named here because this step's verify line is the one a Phase 3 implementer reads
first. ⚠️ **Rev 3's verify line here said `npm run build` succeeds, and that is now forbidden**: vite's
default `dist` is the live caddy mount, so a verification build would publish an unfinished dev route to
the public TLS edge. `npx tsc -b` and `npx tsc --noEmit` compile without emitting into it. See the
build-artifacts note at the head of §4.

**3.6** Add a Playwright gate in the style of `frontend/scripts/headless-check.mjs`, as
**`frontend/scripts/headless-heatmap.mjs`** with the npm script **`"headless:heatmap": "node
scripts/headless-heatmap.mjs"`**, following the `headless-p3.mjs` / `headless:p3` convention already in
`package.json` (G14: rev 2 described this gate but never named a file, a script or a caller, and none of
the `headless:*` scripts is reached by `npm run test`, so an unnamed gate is a gate nobody runs). It loads
the dev route, feeds a recorded fixture stream, and asserts a non-blank canvas, zero `getError()` results,
and that an injected 5-column gap produces the expected scar. **Feed at least 2,401 columns**, so the scar
assertion runs after the ring has wrapped rather than on a fresh engine where D17's initial fill is intact.
Verify: `npm run headless:heatmap` passes; delete the gap injection and the scar assertion fails.

Note on the council's open question 3: headless Chromium reports `maxTex: 8192` and
`texStorage2D(RG16UI, 2400, 2048)` returns `getError() == 0`, so the guaranteed WebGL2 minimum of 2048 is
not the binding constraint here. The operator's actual GPU is still untested; BENCH 4 is where that lands.

**3.7 BENCH 4.** Two arms, and the second is why rev 2 exists.
- **Live arm.** Ten minutes of live NQ on the dev route: sustained fps, worst frame time, GPU memory,
  dropped-column count, main-thread ms per column, and whether `permessage-deflate` costs measurable
  server CPU.

  ⚠️ **`main-thread ms per column` is read against D25 by name in rev 4, not as a general statistic.**
  D25 gave up BKH1's zero-copy `Uint16Array` view for BKH2's sparse decode, which allocates a
  2,048-entry plane and fills it per frame, twenty times a second. That trade was taken on the seam
  argument and its cost was **not** measured, so this is the line that settles it. Report the decode
  time separately from the upload time; they have different fixes if either hurts. If the decode is the
  problem, the answer is a reused scratch plane inside `decodeBkh2`, **not** a second wire format,
  because a second format is the thing D25 exists to prevent.
- **Forced-re-derive arm.** Scripted: inject a `base_tick` jump of 600 rows to force the full 19.7 MB
  texture re-derive, measure that frame, and report it separately. D17 re-derives when the newest
  `base_tick` leaves the middle 1024 rows, which on NQ at 0.25 is 128 points, so a ten-minute live window
  will essentially never trigger it. Without this arm, S4's "no frame over 33 ms" would be certified
  without ever running the frame most likely to break it.

Verify: paste both reports. Success criteria S4 and S6. This is the POC's verdict.

**3.8** Final gate: full Python suite, ruff, `dotnet test services/rithmic-bridge` (Phase 0 changed C#
under decision 7), `npx vitest run`, `npx tsc --noEmit`, `npm run check:no-legacy-client`,
and **`npm run headless:heatmap`**. Verify: all green, output pasted. The headless line is named here on
purpose: vitest does not reach it, so leaving it off this list is what makes 3.6 a gate in name only.

⚠️ **`npm run build` is struck from this list in rev 4** for the reason at Step 3.5 and at the head of
§4. A gate that publishes to the live edge is not a gate. The compile is covered by `npx tsc --noEmit`,
and the only build allowed to produce a `dist` here is `scripts/deploy.ps1`'s.

Compare the Python figures against the baseline Step 0.0 recorded, by count and by SHA. A step that
changes the skip count is as much a regression as one that changes the pass count.

Out of scope and named so it is not forgotten: the LOD pyramid, tile cache, **history**, zoom, trade
bubbles, and the F12 mount. **The F12 mount inherits §3.3's constraint**: whatever draws a time axis over
the columns picks its step from a ladder of whole-column values, never from a division of the visible span.
Nothing in Phase 3 draws one, so nothing above enforces it.

**History is back on this list in rev 4**, where D24 had moved it off on 2026-08-15. The operator ruling
of 2026-08-20 restores it, and §6 names the document that picks it up, so it is queued rather than
merely excluded. That distinction is the whole of what D24 was right to worry about.

---

## 5. Risks and escalation

**Implementation must run at `xhigh`.** The plan touches the live emission path in three separate places:
it removes a live subscription the ingest loop depends on (Phase 0), it deletes a field from the
specialist prompt that feeds the live signal path (Phase 0), and it adds a 20 Hz task and a new byte path
to the running WebSocket server (Phase 2). It also touches concurrency (a new asyncio loop sharing the
book with the analytics pipeline, and a widened per-client queue type). It does **not** touch schema
migrations and performs no irreversible data operation: the `alembic 0013` MBO columns are deliberately
left in place and no migration is written.

**The blast radius grew in rev 3, and this is the largest single change in the plan.** Under operator
decision 7 Phase 0 rebuilds the `rithmic-bridge` image, which serves **all three products**, where rev 2
touched Python and the frontend only. Two things follow. The bridge is deployed **first and alone**, and
`rithmic.status` is watched to `connected=true` before any product container is recreated (Step 0.13), so
a bridge fault is diagnosed against an otherwise unchanged stack. And `dotnet test
services/rithmic-bridge` joins the gate at Steps 0.12 and 3.8, because nothing else in this plan would
have run it.

### 5.1 The bridge-side MBO orphan closes here, and rev 2's stopgap entry is withdrawn

Rev 2 recorded this as council item 2 **branch B**: leave the bridge publishing MBO to a subject with no
subscriber, and file a decision-log entry accepting it. Rev 3 takes **branch A** instead, under operator
decision 6, and the whole of that entry is withdrawn rather than amended.

**Why it changed.** Branch B rested on one argument: closing the orphan needs a C# change and a
`rithmic-bridge` image rebuild, whose blast radius is all three products, for a display-surface POC.
Operator decision 7 removes that argument, because B1 and B5 already force the rebuild. `NormalizedTick`
carries no connection identity at all (read in full: `[Key(18)] SequenceNumber` is MBO-only, `[Key(23)]
MbpUpdateType`, `[Key(24)] OpenInterest`, and nothing else), so D10's trigger 5 cannot be built without a
new C# field and a new image. Once the image is being rebuilt anyway, the orphan's cost is one gate in the
same file, and the design principles' "replace, do not accumulate" applies plainly.

M7 killed branch B's mechanism independently, which is worth recording because it means branch B was not
merely more expensive than it looked. Rev 2's S2 proposed to certify the orphan's continued operation
against `metrics.MboActive`, which is **one global boolean over all instruments** (`Program.cs:136`), so
it reads true whenever ES or GC hold an MBO subscription and can never express the state of NQ alone. The
success criterion that would have watched branch B could not have watched it.

**What Phase 0 therefore does**, at Step 0.11a, in the same change as the `ConnectionGeneration` field.
✅ **Done at `b4e7e2e`**; the line citations below are as measured before the edit and resolve with
`git show f63d05b:<path>`:

- ~~Gate~~ **Delete** `RithmicConnection.cs:101-102`, the connect loop, which called
  `SubscribeDepthByOrder` for every configured instrument with no reference to `data_types`. Deleted
  rather than gated, because a configured instrument is a symbol and an exchange: there is no
  `data_types` on it to consult, so a gate there could only be a gate on nothing.
- Gate `CommandListener.cs:119-121`, the `roll` case, which calls `UnsubscribeDepthByOrder(old)` then
  `SubscribeDepthByOrder(new)` with no check, so every front-month roll re-adds MBO even if the connect
  loop were fixed alone.
- Leave `CommandListener.cs:96-97` alone. The `subscribe` case **is** already gated
  (`if (cmd.DataTypes?.Contains("mbo") == true)`). Two ungated paths, not three.
- Leave `SubscriptionManager.ResubscribeFuturesAsync:384-385` alone. It replays from `_desiredMbo`, which
  is populated only by `SubscribeDepthByOrder` and cleared by `UnsubscribeDepthByOrder`, so it is
  state-driven rather than ungated and self-corrects once the two sites above stop adding.
- `NatsPublisher.PublishMbo:195` stays unconditional. With nothing subscribed it is never called, and
  adding subscriber gating there would be a second mechanism for the same outcome.

**Verification, and why the old removal trigger is now the acceptance test.** `mbo_active == false` on
`rithmic.status` for all three products with `mbo_count` flat, published today by `BridgeMetrics.cs:109`,
needs no new instrumentation. Rev 2 wrote it as the trigger for eventually removing a stopgap; it is now
simply what Step 0.13 asserts after deploy. Step 0.13 records the pre-change value so the delta is
measurable, and the global-boolean limitation M7 found is not a problem here, because branch A turns MBO
off for **all** three products, which is exactly what one global boolean can express.

**What stays rejected.** Emptying `RITHMIC_INSTRUMENTS` to disarm the connect loop, which the council
raised as an open question. It is non-viable: the same loop calls `SubscribeMarketData` on the same
iteration, so emptying the list kills trade and BBO for every product. That closure survives the change of
branch, since it was never an argument about cost.

**The decision-log entry that is still owed** is a different one, and it is filed into
`docs/work-inventory.md`'s DECISION LOG when Phase 0 actually ships, not before: a decision inside an
unapproved plan has not been taken yet, and a second session is actively editing that file. It records
that the heatmap POC rebuilt the `rithmic-bridge` image, added `ConnectionGeneration` to `NormalizedTick`,
and retired MBO across all three products. Allocate its number immediately before the edit, not now, per
the three-file numbering rule.

### 5.2 Specific risks

1. **Risk 1 of rev 1 is closed, not carried.** It read: if MBO is delivering today, the `_levels`
   collision has been actively corrupting the live NQ book, and that is a STOP-and-report finding. MBO
   *is* delivering (D1), so it fired. It was reported (§45), fixed red-first (`ca993d8`), and pinned by
   four tests. Nothing here is waiting on the operator. What survives is a rewritten D1 rationale, since
   the fix removed F14's strongest argument.

2. **After F14, `AggregatedLevel.order_count` is a constant 1 on the live path.**
   `indicators/liquidity/heatmap.py:643-647` feeds it to `defender_order_counts` for iceberg detection
   and resilience scoring, and the developer manual
   (`docs/documentation/developer-manual/dm-10-liquidity-analytics.md:135, 172, 376`) describes both as
   depending on it. This is pre-existing: MBP already writes 1 at `feeds/rithmic/order_book.py:363`, and since
   `ca993d8` it is the only writer of the live level view, so F14 completes the condition rather than
   causing it. **Finished but unapplied, for the operator:** the correct change is for `_set_mbp_level`
   to write `order_count=0` as an explicit "unknown", and for the clusterer to skip resilience and
   iceberg scoring when the count is 0 rather than compute a number from a fabricated 1; the pinning test
   is a clusterer case asserting `iceberg_flag is None` (not `False`) when counts are unknown. Not
   applied here: it is a signal-path behaviour change, unrelated to the request, and the
   no-autonomous-bug-fix rule binds.

3. **Contiguity depends on the event loop, and rev 2 has removed the self-inflicted half.** D22's
   absolute-target clock means a missing-index rate above a couple of percent is genuinely about
   event-loop health rather than about the sampler's own sleep. Rev 1's naive sleep would have produced
   roughly 0.4 self-inflicted scars per second on a perfectly healthy loop and pointed the diagnosis in
   the wrong direction. BENCH 3's period distribution is the arm that distinguishes them; read it before
   adjusting the cadence.

4. **BENCH 3 can invalidate D7 and D8.** That is what it is for. If occupancy says 1024 rows is wrong,
   change it at Step 1.6 before Phase 2 hardens the wire format. Changing `row_count` after Phase 3 means
   re-cutting the fixtures and the texture sizing.

5. **The 750 ms dwell is NQ-only.** D21 ships it as a starting value with a firing counter. If ES or GC
   ever consume mechanism 3, it is re-measured first, GC especially: it is the thinner book and its
   interleaving may not resemble NQ's.

   ✅ **CLOSED 2026-08-14, and the re-measurement this asked for has been done.** ES and GC were both
   measured, which is what this item wanted before either consumed mechanism 3. GC ran 3,467 comparisons
   with 583 disagreements over 394 episodes, p99 46.8 ms, max 1,188.1 ms; ES ran 4,116 with 171 over 87
   episodes, p99 55.4 ms, max 55.4 ms. So GC's book does *not* resemble NQ's, exactly as suspected, but
   the conclusion runs the other way from what the caveat expected: the false-fire count is flat at 1 on
   GC and 0 on ES across the whole 100 ms to 1000 ms range, because p99 sits below 56 ms on both and every
   candidate threshold clears the noise by a wide margin. **The value is ruled at 100 ms for all three
   products**, not NQ-only. The firing counter still ships, since a threshold nothing in the data
   distinguishes is one that should be watched rather than trusted. Feasibility §63.2.

6. **Correlated loss, stated the right way round (M8).** Rev 2 had this backwards. It read: BBO and MBP
   share the Python queue, so a saturated queue "can drop both and leave the divergence check agreeing
   while both are stale". Read at `nats_feed.py:1004-1017`, the queue does not treat the two alike. An
   incoming `BBOEvent` is **shed** and the queue left untouched (`:1004-1006`); anything else **evicts the
   oldest queued event and is enqueued in its place** (`:1008-1017`), which with `maxsize > 0` cannot fail.
   So under saturation the incoming MBP always survives and the incoming quote never does.

   The two real failures are therefore asymmetric, and neither is the one rev 2 described:
   - **The quote goes stale while the book stays current.** The divergence check then compares a stale
     `get_bbo()` against a fresher reconstruction and fires `DIVERGED` at peak load on a book that is
     fine. This is the common case and it is a **false positive**, not a silent agreement. D21 suppresses
     it.
   - **An older MBP is evicted as the victim.** That one is a genuine book corruption, it is counted in
     `_dropped_from_queue_by_type["mbp"]`, and it sets `SUSPECT`. The check working here is the check
     doing its job.

   §38.7 measured the saturation itself, with 83 `coverage.ingest_loss_events_overflow` events on GC, so
   the condition is live and not hypothetical. What remains genuinely undetected is the case in Risk 7, a
   lost increment away from the touch, which no counter and no quote comparison can see. Stated, not
   solved.

7. **Deep-book staleness still has no detector, and this plan does not add one.** None of the three
   mechanisms bounds staleness away from the touch. A level twenty ticks out that lost its increment stays
   wrong until the next re-seed, with no signal at all. The renderer must not imply per-level freshness.

8. **Blocked probes, and the list rev 2 carried was two-thirds wrong (G13).** It said production DB reads
   via `docker compose exec psql`, `scripts/deploy.ps1` and `schtasks /Create` were all refused by the
   permission layer. Re-measured 2026-08-13: `docker compose exec psql` runs and returns rows, and
   `schtasks /Query` runs from PowerShell (Git Bash rewrites `/TN` into a path, which reads as a refusal
   and is not one). ~~**`scripts/deploy.ps1` is blocked; nothing else this plan needs is.**~~ ⚠️ **That
   last survivor expired too, on 2026-08-16, and this risk is now the LAST place in the plan still
   asserting it: §0.13 was corrected in rev 4 and this one was not, so the plan has been carrying both
   answers since. `deploy.ps1` is not blocked by any rule here and deploying is yours to run. Nothing
   this plan needs is blocked by a rule.** ⚠️ **The classifier is a separate gate and still denies the
   deploy on some attempts and not others**: `tasks/book-persistence-plan.md:1004-1009` records three
   attempts from one commit where the first ran and the next two were refused. Treat a refusal as a
   retryable event rather than a fact about the command, and record the attempt count. Full form in
   `AGENTS.md`'s `deploy.ps1` entry. The rule itself
   stands: if Step 0.2, 0.2a or 1.6 hits a refusal, name the blocked command and hand it to the operator
   rather than substituting inference. Add one clause to it, which is what made the old list wrong for so
   long: **re-test a probe before repeating that it is blocked.** A wrong database name (`booksmart`, not
   `booksmart_data`), an MSYS path rewrite and a real refusal are indistinguishable from the error text
   alone, and this plan's own Step 0.2a has the same shape (a stale container reads as a refuted
   hypothesis).

---

## 6. Recorded rejections and expired arguments

**A separate heatmap process** subscribing to `rithmic.mbp.NQU6.CME`, running the sampler and serving its
own socket. Neither the feasibility study nor rev 1 considered it, and the council raised it. It is
genuinely materially different: it moves the 20 Hz task and the new byte path off the process that emits
trading signals, and makes the feature turn-off-able without redeploying the signal path, while reusing
the same `OrderBook` class, so it is not a second reconstructor in the sense F15 rejected. **Rejected for
the POC** because it costs a service, a Caddy route and an auth path, for a feature whose verdict is not
yet in. It is the natural shape if the POC succeeds and the 20 Hz cost measured in BENCH 4 turns out to
matter. Recorded rather than left silent.

**Anchoring `column_idx` to the CME session open** rather than UTC midnight. Rejected in D4: a timezone
database and a DST branch for a field whose only job is to be a dense monotonic address, when `epoch_ms`
is already on the wire and makes the rollover unambiguous. **Still rejected after D25 retired
`column_idx` itself**, and more firmly: the address is now `epoch_ms` alone, so a session anchor would
have to be added back as a field the wire does not carry.

**Restarting the bridge as part of Phase 0.** Rejected in rev 1 and rev 2, on the ground that a restart
**re-adds** MBO rather than removing it (rev 1's Risk 5 had that backwards) and costs GC and ES a dark
window. **Rev 3 restarts it anyway**, and the reason the old objection no longer applies is that the
restart now carries the gate: after Step 0.11a the connect loop no longer subscribes DepthByOrder, so the
restart is what *removes* MBO instead of re-adding it. The dark window is real and unchanged; it is paid
once, deliberately, with the bridge deployed first and alone so it can be watched. Recorded here rather
than quietly dropped, because the sentence above was a correct rejection of a different proposal.

**An expired argument worth naming.** F8's best structural ground was that the frontend could be built
before F3 was ruled. F3 has since been ruled MBP-first, and F8 was never re-examined against that. Not
load-bearing for this plan, but it should not be quoted as if it still stood unexamined.

**Council open questions, current status.**

| Question | Status |
|---|---|
| Does the naive-sleep drift hold at ~2 percent on Linux? | Moot for the design (D22 removes the naive sleep) but still measured, by BENCH 3's period distribution. |
| Could `RITHMIC_INSTRUMENTS` be emptied to disarm the connect-loop MBO subscribe? | **Closed: no.** The same loop calls `SubscribeMarketData`, so emptying it kills all market data. Recorded in §5.1. The value was never read; the redaction rule binds and reading it was never necessary. |
| Is the 2,400-column texture safe on the operator's real GPU? | Open. Headless reports 8,192 and accepts the allocation. BENCH 4 is where real hardware lands. |
| Is the full-suite failure pollution or ordering? | **Closed: neither.** A torn read of the shared working tree; `sys.modules` held a module stale across 3,609 collected tests while the other session committed source and test together. `tasks/lessons.md`, 2026-08-12, and §46.6. |

**Open measurements this revision adds.** Rev 3 does not answer these, and each one is wired to the step
that answers it, so none can be closed by assertion.

| Question | Where it is answered | Why it is open |
|---|---|---|
| **Does a re-subscribe return a fresh `SNAPSHOT_IMAGE` now that unsubscribe actually works?** | Step 0.2a, on GC, with a precondition confirming the fixed bridge is the running one | §46.3 measured "no snapshot on re-subscribe" through an unsubscribe that Rithmic rejected every time with `rp_code 1010`, so it measured a duplicate subscribe on a live subscription. The whole re-seed lever rests on this, and with it B2, B3, M6 and M1's self-healing. If no lever exists, STOP. |
| ✅ **Is `scale_ref` stationary within a session?** ANSWERED for M5's purpose, 2026-08-14, on overnight tape. | `scripts/probe_scale_ref.py`, 600 s per product; feasibility §64 | Neither branch of the original framing was right. `scale_ref` **cannot** move every column, because by construction it recomputes only once per 200 columns. Measured, it changes about once every 35 s on GC and once every two minutes on NQ, so **M5's per-slot ring copy is nearly free** and stays. Stationarity itself is good overnight (NQ 1.25x, GC 1.56x after warm-up) and the synthetic 5.8x swing did not reproduce. Still open: the session open specifically, which this window did not cover. |
| **How wide is the live NQ book, in points from mid?** | **Step 2.9** in rev 4, from BENCH 3's out-of-band count, total size and max distance from mid. Rev 3 said Step 1.6; Phase 1 is gone and BENCH 3 moved to Phase 2 | D7's +/-128 point band had its justification withdrawn as a unit error: a level *count* cannot justify a price *span*. The width is currently assumed on no evidence, and D7 is changed at Step 1.6 if the distribution says so, before Phase 2 hardens the wire format. |
| **What does the book do at a front-month roll?** | Step 0.2's container run, if a roll falls in the window; otherwise the first live roll after deploy | D10's trigger 6 marks unseeded on a roll, but nobody has watched whether the bridge's `roll` path produces a `SNAPSHOT_IMAGE` on the new contract or leaves the book to rebuild from increments. Trigger 6 is written to be correct either way; the measurement decides whether the bounded wait ever fires there. |

---

### 6.1 The successor. What picks up history, NEW IN REV 4

**This section exists because of D24's own objection, and that objection was the good part of a decision
the operator has since reversed.** D24 rejected a live-only Phase 3 on the ground that it "defers the
requirement with no document queued to pick it up". The architecture argument was wrong; the queueing
argument was not. So the queue is written here rather than assumed.

**The successor is `docs/heatmap-history-mount.md`, and it does not exist yet.** It is not written now,
deliberately: rev 4's own Step 3.7 and BENCH 4 produce the numbers that decide its shape, so writing it
before the POC has a verdict repeats the mistake the PARK note caught, where rev 3's Phase 3 was written
against an interface nobody had built.

**What it will own**, so its scope is not re-derived from scratch:

| item | why it is the successor's and not Phase 3's |
|---|---|
| Calling `fetchHeatmapHistory` and joining through `joinColumns` at `t_join` | Both are built and pinned. Phase 3 makes them *fit* (Step 3.0); using them needs a span, which needs a viewport, which needs the F12 mount |
| Tier selection from the visible span | `TIER_SECONDS` is `(1, 4, 16, 64, 256)` and the server selects on the first request. The client half is a function of a pixel budget the dev route does not have |
| Paging on zoom, and the cursor discipline `fetchHeatmapHistory` already documents | The `nextBefore` plus `tier` pairing exists precisely so a narrower second page cannot silently return a finer tier. Nothing in Phase 3 zooms |
| The F12 mount: heatmap behind the main chart, spanning the chart's entire viewable range | Ruled 2026-08-14. It also carries §3.3's time-axis constraint, which nothing in this plan enforces because nothing in this plan draws an axis |
| The LOD pyramid and the tile cache | Out of scope of this plan since rev 1, and unchanged |

**Its trigger is BENCH 4 returning a verdict**, not a date. If S4 fails, the successor is moot and the
POC's own §6 first entry (the separate heatmap process) is the branch that matters instead.

⚠️ **The one thing that would make this section a lie is if nothing ever points at it.** It is recorded
in `tasks/operator-rulings.md` under 2026-08-20 and belongs on `docs/implementation-order-2026-08-15.md`
as a tier-3 entry when the POC has a verdict. Until then the pointer here is the whole of the queue, and
that is stated plainly rather than dressed up as a schedule.
