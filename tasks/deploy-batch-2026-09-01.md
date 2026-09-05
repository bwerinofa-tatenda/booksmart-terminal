# Deploy batch, 2026-09-01 - manifest, acceptance criteria and window procedure

The batched deploy window ruled by the operator on 2026-09-01
(`tasks/operator-rulings.md`): the backlog ships as ONE window at the end, from THIS session,
once the peer session is done and the remaining build work has landed. This file is condition 1
of that ruling, which is mine and was ratified: **the manifest is written AS work lands, not
reconstructed at the window**, and the acceptance criteria are written down BEFORE the window
opens.

## STATUS

✅ **SHIPPED. The window opened at 2026-09-01T21:00Z inside the CME break and closed at 21:22Z.
Deployed `5f29deb4`, clean rather than `-dirty`. DEPLOY STAMP `2026-09-01T21:15:03.035471451Z`.**
Everything below this block is the pre-deploy record and is kept as written.

| gate | result |
| --- | --- |
| Memory at 21:00:24Z | Available **1,474 MB**, committed **80.4%**, both inside their abort lines |
| Autoheal | `Disabled` for the window, `Ready` after |
| Config edits | `git cherry-pick 273ceda3` -> `61df6534` |
| 24-file config gate | **777 passed in 16.73s** |
| Full suite | **7,304 passed, 27 skipped** |
| Migration gate | DB found at `0041`, upgraded to head; `0042` and `0043` both applied |
| Health gate | PASSED on 5 containers; caddy edge check PASSED |
| `RestartCount` after | **0 on every container** |
| `timescaledb` / `nats` | **NOT recreated**, still at `2026-08-31T07:19:50Z`, no tape hole |
| SPA | built into `dist.next`, swapped, `dist.rollback` retained |
| W0 | **PASSED**, GC 0.36 / ES 0.40 / NQ 0.32, half-life 3600.0 in all three processes |
| Bridge | recreated 21:15:02Z, heartbeats at 225 ms rtt, session stable 21:17:41Z |

🔑 **§2.1's headline is now measured as FIXED rather than argued.** `EPISODE_CODE_PREFIX` resolves
inside the running image at `/app/src/booksmart/signals/repository.py:144`, where the identical
grep returned exit 1 before the window. The D458 cooldown anchor can no longer latch onto an `EP%`
emission, which was the armed defect this deploy existed to disarm. Both migrations confirmed from
the catalog rather than the deploy log: `to_regclass('public.ledger_gate_decisions')` resolves and
`pattern_episodes.observed` exists.

⚠️ **One preflight cost an attempt and belongs in the window procedure rather than in a memory:
`CADDY_DOMAIN` is deliberately absent from `.env.prod` and the caddy overlay's `:?` interpolation
is error-if-unset, so `deploy.ps1` aborts without it.** Shell state does not survive between tool
calls, so it must share the call with the script. The abort was clean and touched nothing, which
is the preflight doing its job. Read the live value back from the running edge:
`((docker inspect booksmart-caddy-1 | ConvertFrom-Json).Config.Env | Where-Object { $_ -like 'CADDY_DOMAIN=*' }) -replace '^CADDY_DOMAIN=',''`

⚠️ **A HOLD was raised by a peer session mid-window and NOT taken, on measurement rather than
judgement.** Its dirty read of `docs/work-inventory.md` and `tasks/cob-regime-badge-2026-09-01.md`
was the COB session mid-commit; those landed as `907259fc` and `5f29deb4`, both `docs(cob):` with
no code. `git log --since="4 hours ago" -- frontend/` and `git status --porcelain -- frontend/`
were both empty. The substantive half is settled by the COB plan itself:
`tasks/cob-regime-badge-2026-09-01.md:14` reads "FINAL, ready for implementation. No code written,
no test written", `:26` reads "No src/ or frontend/src path is touched, so nothing is deployable
yet", and its §3.5 is titled "Every new wire field is optional, and both deploy directions degrade
safely". There was nothing to omit, and holding would have meant waiting on an implementation that
has not begun, against the ruling to deploy once.

- **STATUS (pre-deploy):** rejected by both council legs, **corrections APPLIED and the section 6 blocker
  fixed**. Window NOT scheduled, nothing deployed, waiting on the peer session. The code was
  never the problem: every mechanical gate passes and **the suite is now fully green**. What was
  wrong was **this manifest's model of what the deploy changes**, and sections 1, 2, 2.1, 2.4,
  2.5, 2.7, 3, 4, 5, 6 and 7 are rewritten against it.
- **LAST UPDATED:** 2026-09-01T21:22Z, deployed.
- **CORRECTED, so a re-review does not re-find these:** the four config arms are already live
  (§2); the emission gate is armed WITH a live Telegram path and the deploy adds the board leg
  plus three correctness fixes (§2.1); criterion 4 deleted, it could neither pass nor fail
  (§4); the ES rate demoted from acceptance to D475 calibration (§2.4); the >180s bucket
  restored and a WARNING volume bound added (§2.5); `deploy/Caddyfile` added as a sixth live path
  (§2.7); the migration attribution fixed and the `cob`-forced-ON interaction stated (§3);
  §5 marked a one-way door against the rollback and moved out of this window; §7 given the
  ordering rule and the honest scope of what rollback covers.
- **DONE:** the measurement below; the manifest rows for everything pending. **Item 10, the
  options discovery retry, is IN**: red `17b94d25`, green `97858543`, D487, five mutants and
  five kills. That was the last build item for this batch. Then the council, both legs, reports
  committed at `3bbd76f5`; then this manifest corrected against them at `ba698002`.
- ⚠️ **CORRECTED at first review, and the method is the finding: the first draft was missing
  `fef9060c` entirely** (§2.4), which is a live `config/` arm changing ES 5m large-trade alert
  volume. **Reading the manifest back would never have found it.** What found it was counting
  its rows against the measured set - 27 rows against 28 commits - and then deriving the
  bind-mount set with `git log -- config skills` rather than trusting the prose. **Re-run both
  reconciliations at the window**, not just the total.
- ⛔ **THE FINDING THAT OUTRANKS EVERY OTHER LINE IN THIS FILE, and it inverts the window's
  urgency: production is ALREADY in the half-state this deploy was written to create.** The four
  `config/` arms went live at the 2026-08-31 restarts, so the emission gate is armed at its final
  thresholds on all three products, and `deliver=bot.broadcast_signal` was ALREADY the wiring in
  the running image, so the Telegram path is live too. What is NOT deployed is the set of fixes
  that make an emission behave: `64b04b51` (an emission becomes the cooldown anchor on the next
  restart and suppresses a real AI signal), `eedcd42c` (the Lab shows a permanent ACTIVE with no
  geometry) and `d4ee1380` (the board frame arrives unpopulated). **So this deploy is the FIX for
  a live defect, not the introduction of a new one**, and the exposure ends at the first emission
  rather than at the window. Measured 2026-09-01: 77 checks, **zero** emissions, max conviction
  GC 0.264/0.36, NQ 0.251/0.32, ES 0.448/0.88. Nothing has fired yet, which is luck.
- **THE COUNCIL is done. Reports at `3bbd76f5`, corrections at `ba698002`. Verdicts:
  Opus REJECT, Codex REJECT.** Kept here rather than trimmed because every warning under it is
  about how to RUN the next council, not about this manifest. Opus returned 4 blockers,
  5 majors, 5 minors, 5 self-refuted hypotheses and 19 confirmed-correct; Codex returned 5
  blockers, 4 additional findings and 7 confirmed-correct. Both were dispatched 2026-09-01
  against commit **`7b21df8f`**, so every line number and sha in their findings resolves with
  `git show 7b21df8f:<path>` and NOT against the working copy, which has moved. **Scope given to
  both:** are the claims true, are the section 4 acceptance criteria binary and checkable, and
  what is missing, with the `fef9060c` omission handed over as the worked precedent. Read-only,
  findings not edits. The corrections they call for are listed at the end of this block.
  - Opus leg report: `docs/deploy-batch-review-2026-09-01-opus.md`
  - Codex leg report: `docs/deploy-batch-review-2026-09-01-codex.md`
  - ⚠️ **The two legs were blind in OPPOSITE directions, and that is the whole return on running
    two.** Codex was denied Docker outright - no runtime state, no logs, no mounts, no container
    times - so it reviewed the TREE, and its one blocker that is wrong is wrong for exactly that
    reason (it reads `b89b8471`'s Caddyfile change as shipping at the window; the running caddy
    config already carries the scoped matcher). Opus had Docker and `psql` and reviewed the
    RUNNING SYSTEM, and its four blockers all turn on facts Codex could not reach. **Neither leg
    alone would have rejected this manifest on the right grounds.** A single-leg council here
    would have returned a confident, well-evidenced, half-blind APPROVE.
  - ⚠️ **The Codex leg COULD NOT WRITE ITS OWN REPORT, and the file above is a transcription by
    the caller.** Dispatched without `--write` because the brief said read-only, it reviewed for
    22 minutes, tried `apply_patch`, and was refused with `writing is blocked by read-only
    sandbox`. Its findings existed only inside the job result. **A read-only dispatch must still
    carve out the report path**, or the leg cannot leave the artifact the dispatch exists to
    produce. Next council: scope `--write` to `docs/<subject>-<gate>.md`, or say in the brief
    that the caller persists the result payload.
  - ⚠️ **The Codex leg does NOT run inline. It hands off to its own background runtime and the
    dispatching agent returns immediately**, in about two minutes and one tool call, which looks
    exactly like a completed review and is not one. Its work is
    **`task-mti8flez-g6mc0z`**, polled with `/codex:status task-mti8flez-g6mc0z`. **That id is
    the only handle to the leg**: lose it and the running review is unreachable even though it
    is still working. The dispatching subagent cannot chase it either - `codex:codex-rescue` is
    a stateless forwarder whose own scope forbids `status`, `result` and `cancel`, so asking it
    to poll returns a refusal, not a report. Polling is the caller's job.
  - ⚠️ **And polling it from a shell answers `No job found` unless `CLAUDE_PLUGIN_DATA` is set,
    which is a CONFIDENT FALSE NEGATIVE on a job that is running fine.** The job store is
    `path.join(process.env.CLAUDE_PLUGIN_DATA, "state")` and falls back to
    `os.tmpdir()/codex-companion` when the variable is absent
    (`plugins/cache/openai-codex/codex/1.0.4/scripts/lib/state.mjs:41-43`). The slash command
    inherits it; a bare `node codex-companion.mjs status` does not, so it reads an empty store
    from a different day and reports the leg missing. The shell form that works:

    ```powershell
    $env:CLAUDE_PLUGIN_DATA = "$env:USERPROFILE\.claude\plugins\data\codex-openai-codex"
    node "$env:USERPROFILE\.claude\plugins\cache\openai-codex\codex\1.0.4\scripts\codex-companion.mjs" status <job-id>
    ```

    Same shape as the blocked-probe class in `AGENTS.md`: a wrong store, an MSYS path rewrite and
    a real refusal are indistinguishable from the error text alone. Measured 2026-09-01; the
    tmpdir store answered `No job found` while the plugin-data store answered `running, 3m 52s`.
  - **Whether either got far enough to leave anything behind:**
    `ls docs/deploy-batch-review-2026-09-01-*.md`. An empty result after an interruption means
    the review was LOST, not that it was never asked for. Both paths are already un-ignored in
    `.gitignore`, so a written report is trackable the moment it lands.
- ✅ **SETTLED, and it was the last decision blocking the shape of this file: option (c), accept
  the exposure and watch.** Recommended by me, ratified by the operator 2026-09-01, so per D298 it
  is recorded as mine. The peer session is still working, so no deploy now. **§0 carries the watch
  command, the baseline and the four triggers that reopen it**; the register row is in
  `tasks/operator-rulings.md`.
  ⚠️ **The option (b) offered alongside it, disarming the gate, was NEVER AVAILABLE**, and
  offering it was a D298 diligence failure: the operator's own ruling of the same day says no
  product is disarmed and that the refusal generalises. The real choice was always (a) against
  (c). It cost nothing because (c) was taken.
- ✅ **NEXT (2) is DONE. The section 6 blocker is fixed and the suite is green.**
  `tests/test_historical_levels.py::TestCoverageMeta::test_flags_short_history_month` was a time
  bomb that went red when the month rolled to September: the arm pins `_NOW` at 2026-06-12 but
  calls `refresh()`, which takes no `now` and reads the real clock, so its fake repo stopped
  matching once June left the three-month lookback. Red `282d7db0`, boundary arm `68889f84`,
  both test-only and both pushed. **Full suite 7211 passed, 27 skipped, 0 failed** (was 1 failed,
  7209 passed). Neither commit touches a Dockerfile-derived path, so **the batch count is
  unchanged at 28** by those two.

  ⚠️ **BUT THE COUNT HAS SINCE MOVED TWICE, AND ONLY ONE OF THEM IS MINE. Re-derived against the
  same image (`2026-08-27T22:24:48Z`), it is 29 committed and 30 with the probe below.** The peer
  session landed `3c633067` (*feat(p8): track the bias-ledger replay as an instrument*) in the
  derived set, which took it from 28 to 29 with nothing deployed and nothing rebuilt; and
  `scripts/probe_gateway_systems.py` (D489) makes 30, because `scripts/` is in the set via
  `Dockerfile:27`. 🔑 **This is exactly the rot AGENTS.md warns about, observed live: a lag rots
  from both ends, and here it rotted purely because two sessions kept committing.** Do not carry
  30 forward either. **Re-derive at the window**, and note that the manifest now needs a row for
  `3c633067`, which is the peer's to write. The probe ships as an unreferenced script inside the
  image that nothing imports and nothing invokes.
  ⚠️ **The fix is NOT the direction this block previously said was the only survivor.** Gating
  the fake on the newest window only moves the bomb: on the first of a month, before that month
  has a completed trading date, the newest window returns nothing, so it fails again.
  `@pytest.mark.freeze_time` is permanent, is already this suite's convention in four other
  files, and leaves the fake untouched, because `_coerce_utc(None)` reads
  `datetime.now(timezone.utc)`, which freezegun patches. Threading `now` into `refresh()` stays
  withdrawn for the reason the Codex leg gave: `refresh` is production code.
  🔑 **The second commit exists because the mutation pass found a real hole, not to be thorough.**
  Mutating `covered < months` to `covered <= months` passed all 22 tests in the file: every
  coverage arm asserts the SHORT case and none asserted the complete one, so the suite could not
  tell short history from exactly complete history. That boundary is shared by all four horizons
  and is what gates the coverage warning in `_log_coverage`. Four other mutants were killed by
  arms already present; a fifth is equivalent, because `_shift_month` already returns
  `date(year, month + 1, 1)`, so dropping `replace(day=1)` from the month anchor changes nothing.
- **NEXT (3):** top up the manifest as commits land; at the window re-run all three
  reconciliations (the total, `git log -- config skills`, and `git log -- deploy`) plus the
  `StartedAt` measurement, then open the window.
- **DECIDED:** the strike trim is EXCLUDED (its rollback IS the deploy ordering); item 10 is
  IN; the window runs from this session, reversing D480's routing; **section 5 is excluded from
  this window** and gets its own, because it is a one-way door against the rollback.
- **OPEN:** the four config arms' expected-behaviour rows are written from their commits and
  their `Dnnn` rows, not from the peer session; anything they hold that is not in the record is
  not captured here. The frontend acceptance rows are theirs to supply.

## 0. The watch, while the window waits

The operator ratified option (c) on 2026-09-01: accept the live emission exposure and ship it at
the batched window, rather than deploying out of order. **A decision to watch is worth nothing
without an instrument, so this is the instrument.** Run it at the start of any session that
touches this batch, and again at the window.

```powershell
foreach ($c in @('booksmart-booksmart-1','booksmart-booksmart-es-1','booksmart-booksmart-nq-1')) {
  $log   = docker logs --tail 4000 $c 2>&1
  $lines = $log | Select-String -Pattern 'emission_check'
  $convs = $lines | ForEach-Object { if ($_ -match '"conviction":\s*([0-9.]+)') { [double]$matches[1] } }
  $emit  = ($log | Select-String -Pattern 'episode_emitted' | Measure-Object).Count
  Write-Output ("{0} n={1} max={2} emitted={3}" -f $c, $convs.Count,
    ($convs | Measure-Object -Maximum).Maximum, $emit)
}
```

⚠️ **The `--tail 4000` is deliberate, and widening it is the `docker logs` trap in `AGENTS.md`.**
Ask for more lines than the current log file holds and `docker logs` silently returns only the
ROTATED file, handing back fewer lines than requested so the capture still looks complete. Print
the newest timestamp and confirm it is near now before widening.

**Baseline, 2026-09-01, taken immediately before the operator's answer:** 80 checks, **zero**
emissions.

| product | n | mean | max | gate | max as % of gate |
| --- | --- | --- | --- | --- | --- |
| GC | 40 | 0.053 | 0.264 | 0.36 | 73% |
| ES | 23 | 0.134 | 0.448 | 0.88 | 51% |
| NQ | 17 | 0.101 | 0.251 | 0.32 | 78% |

⚠️ **Read that as a sample, not a guarantee.** Conviction is a function of the tape and this was
measured in quiet conditions, so a genuine regime event can move it faster than the maxima above
suggest. That is why the ruling is *watch* rather than *ignore*.

**Any one of these four reopens the window decision:**

1. **`emitted` is not zero.** The exposure is realised. Deploy rather than keep waiting; the
   deploy is the fix.
2. **`max` closes on the gate** on any product.
3. **The wait runs past a day or two.** The cost of waiting is linear in its length.
4. ⛔ **Migration 0042 lands** from the peer session's
   `tasks/episode-instrumentation-2026-09-01.md` (planned, not started; the migration sits at its
   EI-5 `xhigh` checkpoint). **This is the one that changes the risk CLASS rather than the
   amount**, because §1's zero-migration finding is the whole reason a 28-commit batch is
   revert-safe. At that point, shipping the revert-safe 28 first and giving the migration its own
   window is the better trade.

## 1. The measurement (recompute at the window; this rots from both ends)

Taken 2026-09-01. Image built **`2026-08-27T22:24:48Z`**, `frontend/dist` built
**`2026-08-27T22:24:33Z`**, so both halves are five days behind.

| | count | note |
| --- | --- | --- |
| Python image paths (Dockerfile-derived) | **28** | the manifest in section 2 |
| **Alembic migrations in the range** | **2** | was 0; `0042` and `0043`, both additive. See below |
| Frontend commits (`deploy.ps1` rebuilds `dist` in the same window) | **261** | section 3 |
| **Bind-mounted, OUTSIDE both sets** | **1** | `b89b8471`, `deploy/Caddyfile`; section 2.7 |
| **A SECOND IMAGE, outside both sets** | **2** | the C# `rithmic-bridge`; section 2.8 |
| All paths, any file | rots hourly | ignore; counts `docs/` and `tasks/` |

⚠️ **Recomputed 2026-09-01T20:33Z, and the Python row has moved from 28 to 45 with nothing
deployed and nothing rebuilt.** Three sessions kept committing, which is the failure this table's
own header predicts, so read the command rather than the figure: the derivation in AGENTS.md
against the same image of `2026-08-27T22:24:48Z`. Frontend is unchanged at 261, the two-commit
intersection still holds, and the distinct union across all four rows is **307**. Section 2's
subsections are the manifest and they are complete for what they cover; it is the COUNT in its
heading that is stale, not the rows.

⚠️ **The 28 and the 261 are NOT disjoint. They intersect in two commits, `ae9bed1c` and
`2d2f8514`, so the batch is 287 distinct commits and not 289.** Both ship backend and frontend
files in one commit, which is why section 7's two rollback levers do not cover them: a targeted
revert of either needs an image rebuild AND a frontend rebuild, and `dist.rollback` restores the
whole previous build rather than one commit's worth. It also means two frontend changes have
their acceptance rows in section 2.3 rather than in section 3.

⚠️ **The "all paths" row used to carry a number, 568, and it was already 581 on the day it was
written.** It is now 585. A count over every path moves with every commit from either session,
so it can only ever be wrong; the row stays as a reminder that the useful counts are the
path-scoped ones above.

⚠️ **And the Dockerfile-derived set is the ANSWER TO ONE QUESTION ONLY, which is what a rebuild
would ship.** It does not bound what CHANGES at the window, because every bind-mounted path is
outside it by construction. That is how `deploy/Caddyfile` went unnoticed through a first draft
and a first review, and it is the general form of the error section 2 opens with.

`.env.prod` is **clean** by the D340 cheap discriminator: mtime `2026-08-20T12:09:59Z`, a week
before the image, so every container already booted on the file as it stands. Nothing is staged
to fire at the recreate. Re-run it at the window over the five services that declare
`env_file`, per the 2026-08-27 correction (the stateful infrastructure containers declare none
and will always look stale).

⚠️ **The zero migrations is what made a batch this size defensible, and it is no longer zero.
Two landed on 2026-09-01, both mine, and this paragraph's own instruction says to re-read the
decision rather than carry the old sentence forward.** Re-read, and the batch is still
defensible, for a reason that has to be measured rather than assumed:

| migration | what it does | reversible? |
| --- | --- | --- |
| `0042` `4cae1ba8` | `ALTER TABLE pattern_episodes ADD COLUMN IF NOT EXISTS observed JSONB` | yes, and it drops nothing |
| `0043` `c5b21979` | `CREATE TABLE IF NOT EXISTS ledger_gate_decisions` plus two indexes | yes, and it touches no existing table |

**Both are purely additive, both are `IF NOT EXISTS`, and both carry a real `downgrade()`.**
`0042`'s column is nullable with no default, so a NULL says the row predates it and the running
old code ignores it; `0043` is a table nothing else has heard of. That is exactly the
backward-compatible shape `deploy.ps1:527-538` assumes when it migrates from the freshly built
image while the old containers are still up.

🔑 **So the risk class moved, but not to the class the warning was written about.** A revert of
the code leaves an unused nullable column and an unused table behind, which costs nothing and
needs no unwind. **What is no longer true is the flat claim in section 7 that there is "no
migration to unwind"**, and what would change this reading entirely is a third migration that
DROPs or ALTERs an existing column. Re-run the count at the window; it is one command.

## 2. The Python half (28 commits)

⚠️ **Four commits touch the live `config/` bind mount, and THREE of them are emission arms.**
The fourth, `fef9060c`, is ES's large-trade bar and has its own subsection at 2.4. Derived, not
counted by eye: `git log --oneline --since="$img" -- config skills`.

⛔ **ALL FOUR ARE ALREADY IN FORCE. This paragraph used to end "so all four fire together at the
recreate", and that sentence was the manifest's central mechanism claim and it was false.** Both
council legs rejected the manifest over it. The product containers were RESTARTED on 2026-08-31,
after every one of the four config commits, so each restart re-read the mount:

| container | last started | | config commit | committed (UTC) |
| --- | --- | --- | --- | --- |
| GC `booksmart-booksmart-1` | **2026-08-31T07:20:54Z** | | `3f89faba` GC breaker | 2026-08-27T22:33:57Z |
| NQ `booksmart-booksmart-nq-1` | **2026-08-31T07:20:55Z** | | `a9214d83` thresholds | 2026-08-28T09:20:07Z |
| ES `booksmart-booksmart-es-1` | **2026-08-31T08:36:40Z** | | `ec9481f5` ES+NQ enable | 2026-08-28T12:41:24Z |
| | | | `fef9060c` ES 5m bar | **2026-08-31T08:12:49Z**, 24 min before the ES restart |

Read from the three live processes on 2026-09-01: GC `enabled=true threshold=0.36`, ES `true
0.88`, NQ `true 0.32`. Those are the values this manifest expected only AFTER the deploy.

🔑 **The control that settles the fourth arm without any inference about caching:**
`conviction_threshold: 0.88` and `followthrough_5m_threshold: 1500` are in the SAME file,
`config/templates/es-draft.yaml`. The live ES process demonstrably parsed that file after both
edits, because it prints `0.88`. The same parse returned `1500`.

🔑 **The general error, because it is the one to carry forward: the image date bounds the CODE
and bounds nothing that is MOUNTED.** This manifest derived what ships by diffing commits
against the image, which is exactly right for the 28 and exactly wrong for every bind-mounted
path. A mounted path goes live on its own schedule - the next process start for `config/` and
`skills/`, the next request for `frontend/dist`, the next five-minute tick for the autoheal
script, a config reload for the Caddyfile. **Ask what each path takes effect on, then measure
the running system.** `docker inspect <c> --format '{{.Created}}|{{.State.StartedAt}}'` is the
whole check and it was never run.

### 2.1 THE HEADLINE: the emission gate is ALREADY LIVE; this deploy lands the fixes that make an emission behave

⛔ **This heading used to read "episode emissions go live on all three products for the first
time", and it was wrong about which half is new.** The gate is armed, at its final thresholds,
on all three products, and it has been since the 2026-08-31 restarts. Telegram delivery is live
too: `8b21ba2c`'s diff replaces `deliver=bot.broadcast_signal` with
`fan_out(bot.broadcast_signal, _ws_deliver)`, so the Telegram argument is the PRE-EXISTING value
and what the commit adds is the board leg. Confirmed inside the running container, where
`/app/src` is image content rather than a mount: `main.py:3430` reads `deliver=bot.broadcast_signal`
and `grep -c "def fan_out"` returns **0**.

⛔ **So production is in a half-state right now, and three of the fixes that make an emission
behave are the ones NOT deployed.** Each row below that this manifest listed as a post-deploy
improvement describes a defect that is live today:

| sha | the row said | what that means about production TODAY |
| --- | --- | --- |
| `64b04b51` | "an emission no longer suppresses a real AI signal after a restart" | an emission **does** become the cooldown anchor and suppress a real AI signal |
| `eedcd42c` | "the Lab shows EMISSION, not a permanently ACTIVE signal" | the Lab **does** show a permanent ACTIVE with no geometry |
| `d4ee1380` | "reaches the chart and board fully populated" | it **does** arrive looking like a failed-load signal |

The cooldown one is the one that touches the trading path, and it is verified against the
deployed code rather than argued: `get_latest_signal` in the running image filters on
`product_scope` alone, with no EP-prefix exclusion, while HEAD adds
`~SignalModel.signal_code.startswith(EPISODE_CODE_PREFIX)`. A missing trading signal, caused by
config that shipped ahead of the image that reads it.

🔑 **This is the 2026-08-14 `{{svi_gate}}` shape, and section 5 below cites that incident as a
hazard for a FUTURE edit without noticing it has already happened here.**

⛔ **"IT HAS NOT BITTEN" IS NO LONGER TRUE. Re-measured 2026-09-01T20:40Z against the STORE
rather than against the log, and six emissions have fired today on all three products.** The
paragraph this replaces read "zero emissions on all three products... nothing came within 20% of
firing", off 77 `episodes.emission_check` log lines over roughly 11 hours. It was honest and it
was overnight, and its own closing caveat is what came true: conviction rises in RTH.

| product | emissions today | when (UTC) |
| --- | --- | --- |
| ES `ESU6` | **3**, the per-session cap | 14:21:03, 14:21:54, 14:24:00 |
| NQ `NQU6` | **2** | 15:48:54, 15:55:54 |
| GC `GCZ6` | **1** | **20:18:26**, three minutes before the first window opened |

Six more fired on 2026-08-28, so twelve rows carry the `EP` prefix in total. The read is one
query: `select instrument, signal_code, signal_type, confidence, generated_at from
booksmart_data.signals where signal_code like 'EP%'`. All twelve are `LOW`, which is the tier an
emission stores at.

⛔ **So D458's cooldown-anchor defect is ARMED right now, on all three products, and the chain is
measured end to end rather than argued.**

1. **The fix is absent from the running image.** `docker compose exec booksmart grep -n
   "EPISODE_CODE_PREFIX" /app/src/booksmart/signals/repository.py` returns **nothing**, exit 1.
   HEAD has the `~SignalModel.signal_code.startswith(EPISODE_CODE_PREFIX)` arm; production does
   not have the name at all.
2. **An emission is in scope for the anchor read.** `product_scope` is
   `column.like(f"{root}%")` (`product_scope.py:43-44`), so a bare `GCZ6` and a qualified
   `GCZ6:COMEX` both match `GC%`. The instrument key differs between the two writers, and it
   does not save anything.
3. **The emission is the newest in-scope row on every product.** Latest `GC%` is
   `EP010926NY1` SHORT LOW at 20:18:26Z; latest `ES%` is `EP010926NY3`; latest `NQ%` is
   `EP010926NY2`. GC's last real AI signal is `310826NY2`, from 2026-08-31.

🔑 **The trigger is a RESTART, because the consumer is `_rehydrate_directional_cooldown`, and
that is what turns this from a correction into an argument about timing.** Every product is now
one old-image restart away from anchoring its directional cooldown on a LOW emission.

⚠️ **The sentence that used to close that paragraph, "and the autoheal task restarts containers
on a five-minute tick without asking anyone", is WRONG and is corrected here rather than
deleted, because it is what the hold below was partly argued on.** Raised by the peer session
and verified against the script: `docker_autoheal.ps1:289-305` is
`if ($seen -contains 'ok') { Save-State; exit 0 }`, so a healthy probe writes state and touches
no container. **The five-minute tick is a PROBE, not a restart.** There are two restart paths
and neither is scheduled: the `wsl --shutdown` recovery needs EVERY probe to fail, meaning a
wedged engine, and is then gated three more times at `:310` desktop-running, `:325`
market-closed and `:330` cooldown; and `:407-412` restarts **caddy alone** on a failed HTTP
check, which is not a product container and so never runs the boot-time cooldown restore.

**What that changes and what it does not.** The exposure is unchanged: the emissions are stored,
they are the newest in-scope row on all three products, and the restore reads them at boot. What
changes is the arithmetic of waiting. The trigger is a **wedge or a deliberate restart**, not a
schedule, so a 25-minute hold is not 5 dice rolls; it is the standing wedge probability over 25
minutes. That is a weaker argument for haste than the sentence above claimed, and it is still an
argument for tonight rather than for next week.

⛔ **And the same reading raises something the hold was silently assuming. `Test-MarketClosed`
is the WEEKEND window only** - `market_window.ps1:50-54` is Friday from 21:00Z, all Saturday,
Sunday before 21:00Z, `return $false` otherwise. **Today is Tuesday, so the daily CME break is
not market-closed to this script and the `:325` gate does not fire during the window.** Autoheal
is fully armed at 21:00Z. If the engine wedges while `deploy.ps1` is recreating containers, the
recovery path attempts `wsl --shutdown` on top of the deploy, and a build is what bounced the
engine on 2026-08-18 at 85.8% committed bytes. **The break buys no free protection here. Step
9's `Disable-ScheduledTask` and its re-enable in a `finally` are doing all of that work**, which
makes step 1 load-bearing rather than tidy.

🔑 **So the risk direction still inverts, on the standing exposure rather than on a tick rate:
the deploy is the FIX for a defect that is armed on all three products right now.** That is an
argument for running it tonight rather than merely soon. The one thing it is NOT an argument for
is skipping the window's own gates, because the deploy's restart is itself the trigger and only
the new image makes that restart safe.

The group is still three config arms plus nine code commits.

| sha | what | expected visible change |
| --- | --- | --- |
| `3f89faba` | config(gc): arm the bias-ledger emission breaker | **already live** since 08-31 |
| `a9214d83` | config: conviction thresholds per product, GC **0.36**, ES **0.88**, NQ **0.32**, from the shipped 0.60 | **already live** since 08-31; D464 |
| `ec9481f5` | config: `emission_enabled` on ES and NQ | **already live** since 08-31; D465 |
| `f6b77ef3` | fix(ledger): refuse an epsilon outrunning the fresh window | config validation, D457; a bad ledger config now raises at load rather than pruning a live invalidation |
| `8b21ba2c` | feat(bias): send an emission to the board and to Telegram | **the BOARD leg only; Telegram was already wired** and is live now |
| `66831801` | fix(bias): name the failing leg on the delivery log | `episodes.emission_delivery_failed` names Telegram or WS |
| `7abee443` | docs(bias): record that the ws leg cannot fail | comment only |
| `d4ee1380` | fix(ws): forward the bias keys on the live signal frame | a live emission reaches the chart and board fully populated instead of looking like a failed-load signal |
| `eedcd42c` | fix(signals): show emissions in the lab under their own key | Signal Lab shows EMISSION, not a permanently ACTIVE signal with no geometry; D460 |
| `64b04b51` | fix(signals): keep emissions out of the cooldown anchor | an emission no longer suppresses a real AI signal after a restart; D458 |
| `2e686fbe` | fix(scripts): filter emissions out of both replay harnesses | offline studies only; D462 |
| `d2a9ad49` | feat(p8): census the episode population per detector | offline research script; no runtime path |

⛔ **There used to be a "crisp acceptance check for this whole group" here, and it was worse
than no check: it could neither pass nor fail.** It read "`emission_check` reports `thr=0.36` on
GC, `thr=0.88` on ES, `thr=0.32` on NQ; any 0.6 means the config arms did not take", and it is
struck out for two independent reasons, each fatal on its own.

1. **The field does not exist.** The structlog key is `threshold` and production logs JSON
   (`config.py:451`). `grep -rn "thr=" src/` matches only a `__pycache__` blob, and a live log
   capture of 4,000 lines per container returns **0** matches on all three. Note the substring
   trap: `"threshold"` does not contain `thr=`, because `thr` is followed by `e`, so a grep
   written from that criterion returns nothing for `thr=0.36` AND nothing for `thr=0.6`. Both
   arms are silent. **The provenance is the instructive part:** `thr=0.6` is real prose from
   `ec9481f5`'s own commit body, where it is the author's abbreviation. It was lifted into a
   binary criterion as if it were a literal log string. The log line exists; the field it names
   does not. That is "verify that it exists, not that it is correct" one level down.
2. **Even corrected, it cannot fail.** Those values print RIGHT NOW, so the check passes before
   the window opens, and would still pass if `deploy.ps1` recreated no container at all.

The runnable form of the corrected command, kept here because it is the right way to read a
threshold off a live process and it will be wanted at the window for a different purpose:

```powershell
docker logs --tail 4000 booksmart-booksmart-1 |
  Select-String '"event": "episodes.emission_check"' | Select-String '"threshold": 0.36'
```

⚠️ **Zero emissions on day one is the EXPECTED case, not a failure.** The thresholds target each
product's own p99, which is roughly one emission per product per day, and the three-per-session
cap is a backstop rather than the mechanism. **ES's 0.88 is the least trustworthy of the three**
because its tail is a single 72-minute burst; its recalibration trigger is a second independent
burst, which this deploy does not supply.

### 2.2 News pipeline (backend)

| sha | what | expected visible change |
| --- | --- | --- |
| `acc3ef53` | window readers behind the chart snapshot | none alone |
| `ba4e4217` | broadcast the news window as a `NEWS_STATE` snapshot every 60s, on change only | the chart receives news events |
| `20f29bed` | fingerprint revisions, hold a degraded read | a revised forecast reaches an open chart; a store outage holds the last good window instead of painting an empty one |
| `a42c143c` | read the actual from its own release row | **fixes a wrong-month "surprise"**: the scrape had been returning the previous release's number, and the mark colours a beat green and a miss red; D478 |

### 2.3 Display and prompt fidelity

| sha | what | expected visible change |
| --- | --- | --- |
| `ae9bed1c` | give every mechanical finding a one-line | INTEL > SPECIALISTS cards stop rendering an empty one-line on all six dimensions (broken since 2026-08-05); ConfidenceBar removed |
| `2d2f8514` | name the cause of a blank zero-gamma | the cell reads `NO FLIP` instead of an em dash when the book keeps one sign |
| `b582e884` | say which blank the flip level is | the AI prompt distinguishes "no flip in profile range" from `n/a` |
| `3d96a50f` | admit the sydney abbreviation when grouping | the SYD killzone stops being dropped from the Lab selector and stops bucketing as UNKNOWN in the replay study |
| `95e23ff1` | open the COB display path past the signal floor | the chart resting column shows blocks down to size 1, up to 120, where the AI path keeps its locked floor; D483 |

### 2.4 ES large-trade gating: the fourth config arm

| sha | what | expected visible change |
| --- | --- | --- |
| `fef9060c` | config(es): the 5m follow-through bar drops 4000 to 1500 | **ES 5m large-trade alerts go from rare to routine**; D475 |

⚠️ **This one changes live alert VOLUME on a product, and it was missing from the first draft
of this manifest entirely.** The stage gates signed net volume, which cancels opposing flow and
so grows sub-linearly in window length (ES measures 1.17x from 60s to 300s), while the old 4000
was exactly 5x the 1m bar of 800 and so linear. It fired **once in ten days** against the 1m
stage's 67. At 1500 the replayed 5m fire count is **0.68 of its own 1m stage**, inside the
0.58-0.70 band GC and NQ sit in.

🔑 **So the expectation is a rate, not a single alert**: ES 5m follow-through alerts should
appear at roughly two thirds the rate of ES 1m ones. Near-silence means the config did not take;
a flood well past the 1m rate means the calibration is wrong and 1500 is too low.

⛔ **But this is NOT a deploy acceptance criterion, and it used to be listed as one.** The
paragraph ended by quoting the commit's own body - "the running ES container keeps 4000 until it
is restarted, which is why this fires at the recreate rather than already being live". That
sentence was true when written at 08:12:49Z and was overtaken 24 minutes later by the ES restart
at 08:36:40Z. **1500 has been in force for a day.** A rate measured after the window measures a
config that was already live and cannot separate "the deploy took" from "nothing happened".
Keep it as a **D475 calibration follow-up**; score it against the deploy and it scores nothing.

🔑 **The general lesson, and it is cheap: a commit body's tense is a claim about the moment it
was written, not a standing fact.** Quoting one into a manifest freezes a sentence that the next
restart can falsify, with nothing in the quote to say so. Re-measure, or date the quote.

### 2.5 Monitoring (this session)

| sha | what | expected visible change |
| --- | --- | --- |
| `f9344157` | feed-age WARNING tier, per-rule alert state, product tag, options reason | **new WARNING pages**, and every alert names its product |
| `e4654a96` | close the criticals plan | the rule comment cites D485; no behaviour |
| `97858543` | keep retrying discovery while a cached options chain is served | **the options-down CRITICAL clears itself**: today it stands until the next roll or spot drift; D487 |

⚠️ **Expect WARNINGs that have never fired before, and do not read them as a fault.** Eight days
of `bridge.feed_age_seconds` samples, per product: 45-60s **93**, 60-90s **157**, 90-180s
**209**, and **above 180s: 4,165**. The feed is chronically late in US afternoons.

⛔ **That last bucket used to be omitted, and it is 91% of the elevated distribution.** It is
not incidental: the new rule carries `"ceiling": 180` and `service.py:1140-1142` sets `violated
= False` above it, so **the 4,165 samples are exactly the ones the WARNING is silent for**.
Quoting 157+209 alone presents the WARNING band as the operating regime when it is 366 of 4,624
elevated samples, about 8%. An independent re-measurement against `public.system_metrics` over
the same 8 days reproduces the shape: ES 389 in-band against 4,379 above ceiling, GC 388/4,286,
NQ 390/4,335, median gap 36.2s on all three.

🔑 **Expected WARNING volume, because "expect some" is not a criterion.** Counting consecutive
in-band runs with a 120s gap guard: 28-29 runs of at least 120s sustain per product over 8 days,
longest 1,319-1,399s. That is about 3.6 qualifying runs per product per day, so roughly **11 new
pages a day across the three products** on a topic that has had zero from this key - and more,
because `service.py:1171-1172` deletes the sustain state and starts a cooldown after firing, so
one 1,300s run can fire more than once.

CRITICALs still go to the monitoring topic until the profile YAML lands (§5).

### 2.6 No behaviour

`5d9d96d2`, `6c9d266d`, `5e02ccf9`: wave-3 lane-B docstring trims under the D429 comment
budget. Token identity all STRING, citation multiset unchanged, docstring counts unchanged.

### 2.7 Outside the image path entirely: `deploy/Caddyfile`

| sha | what | state |
| --- | --- | --- |
| `b89b8471` | fix(caddy): scope HSTS to the public domain, `@public not host localhost` | **already live**; D470 |

⛔ **This commit was absent from the manifest and from the rollback plan, and it was invisible to
the reconciliation that caught `fef9060c`.** `deploy/` is not in the Dockerfile-derived path
list, so neither the 28-row count nor the `config skills` bind-mount derivation could ever have
surfaced it. It is the sixth live-from-the-tree path, after `config/`, `skills/`,
`scripts/docker_autoheal.ps1`, `frontend/dist` and `.env.prod`, and the only one that reaches
the public TLS edge:
`deploy/Caddyfile -> /etc/caddy/Caddyfile`, read-only into `booksmart-caddy-1`.

✅ **It is already in force, so it is not a window risk.** The commit body says "Not live yet.
The reload was denied by the safety classifier", and that is stale: caddy's log carries a
`POST /load` with `Caddy-Config-Source-File: /etc/caddy/Caddyfile` at **2026-08-29T05:25:48Z**,
25 minutes after the commit, and the config has survived three restarts since. Measured from the
running process rather than the file, via the in-container admin API, which returns
`{"handler":"headers", ...,"Strict-Transport-Security":["max-age=31536000"]}` under
`"match":[{"not":[{"host":["localhost"]}]}]`. The scoped matcher is live.

🔑 **Two things worth keeping.** The stale "reload was denied" line is the classifier-instability
rule in action: a refusal is a retryable event, somebody retried, and nothing went back to
correct the commit body. And the admin API binds **127.0.0.1, not `localhost`** - a probe using
the name gets `Connection refused` and reads as "admin is off", which it is not.
`scripts/deploy.ps1:689` already documents this; I hit it anyway.

⚠️ **What still matters at the window:** `Recreate-Caddy` (`deploy.ps1:399-403`) force-recreates
caddy on the dist swap, so the Caddyfile is re-read then. It validates and is already running,
so that is a no-op - but it belongs in section 7, because **no rollback path restores it**.

### 2.8 A SECOND IMAGE entirely: the C# `rithmic-bridge` (2 commits)

| sha | what | does it ship? |
| --- | --- | --- |
| `98ac91af` | test(options): pin the per-symbol option subscribe command | **no**, test project only |
| `342d568a` | feat(bridge): add a per-symbol option subscribe command | **yes**, 85 lines into the bridge image |

⚠️ **This is section 2.7's error one image over.** The Dockerfile-derived set answers what a rebuild
of the PYTHON image would ship, so a second service carrying its own Dockerfile falls outside it by
construction, exactly as every bind-mounted path does. `deploy.ps1:511` builds every compose service,
so the window rebuilds the bridge whether or not the manifest noticed. Its running image is
`2026-08-25T18:13:18Z`, two days older than the Python one.

**`98ac91af` ships nothing, and that is measured rather than assumed.**
`services/rithmic-bridge/Dockerfile:5` and `:9` copy `src/BookSmart.csproj` and `src/` alone, so
`tests/BookSmart.Tests/CommandListenerTests.cs` never enters the runtime image. `Dockerfile.test` is
the file that does `COPY . .`, and the deploy never uses it, which is the same fact as AGENTS.md's
"the deploy compiles the bridge and never runs its xUnit suite".

**`342d568a` is the one that ships, and it is not mine.** It belongs to the option-strike-trim
session (`tasks/options-strike-trim-2026-08-31.md`): a `symbols` field, the `OptionSymbolUpdateBits`
constant and two dispatch cases in `CommandListener.cs`, plus `SubscribeOptionSymbolsAsync`,
`UnsubscribeOptionSymbolsAsync` and `SendOptionSymbolRequestsAsync` in `SubscriptionManager.cs`.
Green in the SDK container before it was committed: 265 passed, 0 failed, 0 skipped.

✅ **It is authorised to ride**, by that plan's DECIDED 6, and on the wire it is inert. Nothing calls
`subscribe_options_symbols` or `unsubscribe_options_symbols`, because the Python caller is that
plan's item 3 and is deliberately unwritten. No subscription changes, no traffic changes.

⚠️ **The risk is the RECREATE, not the code, and the green does not reach it.** The suite says the
code compiles and that nine tests describing its intended wire behaviour pass. It does not say
Rithmic accepts the frames, because no test here talks to Rithmic. So the accurate line is: **the
bridge reconnects to Rithmic in order to install code whose only exercise so far is a unit suite.**
The code being inert does not make the reconnect inert. Section 6 carries it as its own checklist
line rather than inheriting it from the Python half.

✅ **A non-compiling bridge cannot reach production.** `deploy.ps1:511-515` builds every service
BEFORE any container is touched and aborts on a non-zero exit with "running containers untouched,
rollback tags intact". The bridge is in the rollback repo list too (`:49`,
`booksmart-rithmic-bridge`), so it takes a `:$sha` tag and section 7's lever covers it.

⛔ **What must NOT ride, and it fails silently if it does.** That plan's DECIDED 5 holds its section
3 item 1, the chain-subscribe bits change in `_chain_subscribe_command`. Item 1 without item 3 sends
the main GC chain subscribe at `1|2048`, which stops ALL option BBO while nothing has yet bought it
back per symbol: a total GEX blackout, with nothing raised. **Measured on this range and it is
clean**: `git log -p --since=<image> -- src/booksmart/options/feeds/nats_options_feed.py` matches no
added line carrying `update_bits`, `UPDATE_BITS` or `2048`. Re-run it at the window. It is one
command, and it separates a quiet deploy from a dark options dimension.

## 3. The frontend half (261 commits)

⚠️ **This is effectively a whole frontend release and it is the larger half of the batch by
volume.** `deploy.ps1` builds it into `frontend/dist.next` and swaps atomically, so it carries
its own rollback (`frontend/dist.rollback`); a bare `npm run build` must never be used, because
`frontend/dist` is bind-mounted into the running caddy container on the public TLS edge.

**Feature groups visible in the log.** The acceptance rows here are the peer session's to
supply; what is captured is the shape and the two structural risks.

- **Liquidity heatmap behind the candles**, a new WebGL render surface: engine mount, ring
  buffer, texture staging, fetch and refetch loops, column budget, viewport anchoring.
  ✅ **Default OFF** (`CHART_DEFAULTS.heatmap = false`), so it is opt-in and cannot break a chart
  nobody turned it on for.
- **Marker hover cards** on the chart: hover resolution, placement off the mark and off the
  gutter, clearing rules, per-shape hit radii, card content per mark kind.
- **Bias surface**: emission capsules in the pad band, tethers to the level, its own overlay
  ring, burst collapsing, an EMISSION column and conviction meter on the signal board.
  **`pinsGear.bias` default false**, so the chart pin is opt-in; the board column is content-gated.
- **News marks**: tablets in the axis band, news cards, beat/miss colouring, cover handling
  against capsules. **`pinsGear.news` default true**, so these appear by default.
- **COB resting column**: **defaults ON** (`cob: true`), pairs with `95e23ff1` above.
- Smaller: structure terminal badges, timeline finding-row opacity, fusion directive-count
  attribution, panel unwritten-rule separation.

🔑 **Structural risk 1, and it is per-browser and one-way: the persisted chart settings
MIGRATE on first load.** The commits that SET the shipped values are **`0d1e628d`**
(`OVERLAY_DEFAULTS_REV = 3`) and **`56483a81`** (`CHART_SETTINGS_VERSION = 2`); `50671623` and
`11db83d0` move the store version and derive it from the defaults rev, and `b4990e48` and
`568d875f` are **test-only** and set nothing. The first draft named the four and omitted the two
that matter, which both legs caught independently.

⛔ **"A trader who had customised toggles may find them reset" is vaguer than the truth, and the
precise version is worse.** The deployed bundle carries `OVERLAY_DEFAULTS_REV = 2`; HEAD carries
`3`. `overlaySettings.ts:211,223` reads `const revCurrent = p.defaultsRev === OVERLAY_DEFAULTS_REV`
then `cob: revCurrent ? bool(p.cob, d.cob) : d.cob`. So a stored blob at rev 2 has its `cob`
value **ignored and forced to the default, which is `true`**. Everything else survives: `lqm` is
protected by its own `LQM_REBASE_REV = 2` floor, `pinsGear.bias` resolves `false` and
`pinsGear.news` `true` through the `pn` spread, and `migrateChartSettings` preserves every
scalar per product, defaulting only the new `heatmap` to `false`.

🔑 **So: exactly one toggle resets, `cob`, and it resets ON. And it lands into a change two
sections away that nothing here connected to it.** §2.3's `95e23ff1` adds
`display_cob_config(config)` returning `replace(config, block_min_size=1, max_blocks=120)`, up
from a five-block cap at the signal floor, and the client floor it defers to defaults to
`cobGear.minBlockSize: 0`. **Net effect for a trader who deliberately turned the COB column off
because it was noisy: the deploy turns it back on, and it now draws up to 120 blocks down to
size 1 instead of 5 above the signal floor.** Two changes, each accurate in its own section,
interacting in a way neither section mentioned. **Worth a heads-up to yourself before the window
rather than a surprise after it.**

🔑 **Structural risk 2: the heatmap takes a WebGL context.** A refused or lost context is
handled (`0e942ecf` releases a refused context, `5b927c0a` pins it), and the feature is default
off, so the exposure is limited to anyone who enables it.

## 4. Acceptance criteria, written BEFORE the window

Binary checks, in order. This is the list the post-deploy read is scored against, so it does
not grow afterwards.

⛔ **REWRITTEN after the council. Four of the original twelve scored nothing**, and the reason
was the same in every case: they were written against the manifest's wrong model of what the
deploy changes, so they test something that is already true, or something with no observable, or
something that can only be answered outside the gate. **The test a criterion has to pass before
it goes on this list is not "is it true" but "can it FAIL, at the moment I score it".**

1. `deploy.ps1` exits 0; health gate green on all five containers.
2. **The caddy edge is green, read from the WARNINGS rather than from the exit code.** The edge
   check at `deploy.ps1:667-701` is **advisory** on both arms ("Advisory only; app deploy not
   blocked"), so the script exits 0 with a dead public edge. Score `CADDY EDGE DOWN` and
   `CADDY SMOKE FAILED` as failures of this criterion.
3. DB reports `(head)`. **The migration step is expected to be a no-op** (zero migrations in
   the range); a migration actually running means section 1 was recomputed wrong.
4. All three product containers import and log startup with no `ValueError` from a template or
   profile parse. ✅ Pre-verified: all three profiles load and all three ledger configs construct
   under the new code, the latter at 4.64x margin on the epsilon rule (`f6b77ef3`).
5. **`fan_out` is present in the running image and the board leg is wired**, which is what this
   deploy actually adds to the emission path:
   `docker exec booksmart-booksmart-1 grep -c "def fan_out" /app/src/booksmart/signals/episode_emission.py`
   returns **1**, against **0** today. This REPLACES the old criterion 4, which greped a field
   name that does not exist and, once corrected, could not fail because the thresholds it
   checked are already live (§2.1).
6. **The cooldown-anchor fix is in the running image**, which is the live defect this window
   closes:
   `docker exec booksmart-booksmart-1 grep -c EPISODE_CODE_PREFIX /app/src/booksmart/signals/repository.py`
   returns non-zero, against **0** today.
7. `bridge.feed_age_seconds` returns to the range section 2.5 measures; no CRITICAL storm in the
   first hour.
8. The frontend loads; the chart renders; news tablets present; the COB resting column present;
   the heatmap absent unless toggled on. ⚠️ **Read criterion 8 against §3: `cob` is FORCED ON by
   the migration**, so its presence is the migration working, not a preference surviving.
9. The critical topic 24088 is still EMPTY, and criticals still arrive in the monitoring topic.
   That is correct until §5 lands. ✅ **§5 landed 2026-09-05 (`563760be`, D510), so this criterion
   is SPENT: 24088 now receives CRITICALs and an empty topic is no longer the expected read.** It
   stayed empty for four days after this line was written, which is what the operator reported.
10. Zero emissions is a pass. Do not treat an emission's absence as a failed deploy.

**Read over the first full session rather than at the gate**, because they are rates or are
conditional on an event the gate window does not guarantee:

11. **A monitoring alert, when one fires, carries its product tag in the header.** Moved down
    from the gate list: it is conditional on an alert firing, which the gate window does not
    guarantee, so scored at the gate it is either skipped or passed vacuously.
12. **A feed-age WARNING fires, at roughly 3-5 per product per day** (§2.5). Two-sided, and it
    used to be one-sided: silence over a week means the tier is not wired rather than that the
    feed got better, and **materially more than 5 per product per day means the sustain window
    or the 180s ceiling is wrong.** The measured base rate is ~3.6 qualifying runs per product
    per day; nothing bounded the upper side before, on a page that can fire more than once per
    run.
13. **An options-down CRITICAL, if one occurs, clears itself** rather than standing until the
    next roll (§2.5, D487). ⚠️ Conditional on one occurring, and `97858543` makes the retry
    persistent rather than guaranteeing the clear, so a non-clearing CRITICAL needs its cause
    read before it is scored a failure.

**Not acceptance criteria, moved out and recorded here so they are not silently re-added:**

- **ES 5m alert rate at two thirds of the 1m rate** (§2.4). The 1500 bar has been live since
  2026-08-31T08:36Z, so this cannot separate "the deploy took" from "nothing happened". It is a
  **D475 calibration follow-up** and is worth reading, on its own terms, on its own schedule.
- **The three thresholds reading 0.36 / 0.88 / 0.32.** Already true on all three products, and
  would stay true if no container were recreated. See §2.1.

## 5. After the image is live, and only then

`monitoring_critical: 24088` under `delivery.threads` in
`config/profiles/{gc,es-draft,nq-draft}.yaml`.

⚠️ **THE ORDER IS LOAD-BEARING.** The strict check is in **`_parse_threads`**
(`products/profiles.py:244-253`), which `_parse_delivery` calls at `:274`; it raises
`ProfileError`, which subclasses `ValueError`, on any category outside `DELIVERY_CATEGORIES`.
`config/` is a live bind mount and a watchdog restarts processes, so writing the key against an
image that predates the category crash-loops all three products on their next process start.
Same shape as the 2026-08-14 `{{svi_gate}}` incident - which §2.1 now records has ALREADY
happened once in this batch, with the emission arms.

🔑 **The precondition is `f9344157`, in §2.5.** That is the commit that adds the category and
moves the count from 15 to 16. Nothing linked the two before, which is what made the next
paragraph invisible.

⛔ **AND THE EDIT DISARMS THE ROLLBACK. This is the finding that makes §5 a one-way door.**
Verified end to end: the running image does not know the category
(`grep -c monitoring_critical` returns **0** in both `profiles.py` and `bot.py`); an unknown
category is a hard raise; `config/` is a mount, so an image rollback does not roll back the
config; and **neither rollback path in `deploy.ps1` touches `config/`** - `-Rollback`
(`:409-445`) retags `:rollback` to `:latest`, restores the SPA, `up -d`, recreates caddy, and
that is all. So once this edit is made, `deploy.ps1 -Rollback` brings up an image that cannot
parse the profile, all three products raise at load, and the script's own recovery arm
(`:652-658`) then finds the rolled-back stack unhealthy, prints `ROLLBACK ALSO FAILED` and
**stops the whole stack**. The same applies to §7's other offer: `git revert` of `f9344157`
while the key is present crash-loops all three for the identical reason.

🔑 **The exposure window runs from this edit until the NEXT successful deploy**, after which
`:rollback` is snapshotted from a container that does know the category. That is exactly the
period this manifest governs.

⚠️ **And activation is not automatic.** `deploy.ps1` recreates the containers BEFORE this edit
is made, so the new processes have already cached a profile without the key. Nothing picks it up
until the next process start, which is otherwise an unpredictable watchdog restart or the next
deploy. **So the edit is followed by a deliberate restart of the three products**
(`docker compose -p booksmart restart booksmart booksmart-es booksmart-nq`), and then a routing
check, or the key sits inert and criterion 9 keeps passing for the wrong reason.

🔑 **Given all three of those, this belongs in its own small window with its own rollback line,
after the batch has settled**, rather than as a tail on the largest deploy in the project's
history. Recommended, and it is a recommendation rather than a decision because it changes the
operator's window plan.

## 6. Pre-window checklist

✅ **BLOCKER CLEARED 2026-09-01. The suite is 7,211 passed, 27 skipped, 0 failed.** Red
`282d7db0`, boundary arm `68889f84`, both test-only, both pushed. The rest of this section is the
diagnosis as it stood, kept because the measured table below is the evidence for the fix, with
the one paragraph that is now wrong corrected in place.

⛔ **What it said when found, and it was correct then: a pre-existing red is a STOP condition, so
`tests/test_historical_levels.py::TestCoverageMeta::test_flags_short_history_month` was diagnosed
and handed over rather than fixed.** It started failing at midnight when the date rolled. The
suite was 1 failed, 7,209 passed, 27 skipped. Nothing in this batch caused it and the product is
fine; the test was time-bombed.

**Diagnosed, so the decision is one word rather than a sprint.** The test pins `_NOW =
2026-06-12` but calls `provider.refresh()`, which takes no `now` and reads the real clock. Its
fake repo returns bars only for windows whose ET month equals `_NOW`'s. Measured directly:

| clock | months the 3-month refresh requests | June present |
| --- | --- | --- |
| 2026-08-31 | June, July, August | yes, so `actual_months == 1` and it passes |
| 2026-09-01 | July, August, September | **no, so `actual_months == 0` and it fails** |

So it survived exactly three months and expired on schedule.

⚠️ **The fix this paragraph recommended is NOT the fix that shipped, and the reason is worth
keeping: gating the fake on the newest window the repo is asked for only moves the bomb.** On the
first of a month, before that month has a completed trading date, the newest window returns
nothing and the arm fails again - which is precisely the day it failed on. What shipped is
`@pytest.mark.freeze_time("2026-06-12 20:00:00")`, which makes `_NOW` true rather than working
around its being false. It is permanent, it is already this suite's convention in four other
files, and it needs no change to `OneMonthRepo`, because `_coerce_utc(None)` reads
`datetime.now(timezone.utc)` and freezegun patches exactly that. The other option stays withdrawn
for the reason the Codex leg gave: `refresh` is production code on `HistoricalLevelProvider`, so
threading a `now` into it changes `src/`, which is a different risk class and a different review.

🔑 **The mutation pass then found a hole the fix had not created and nothing else would have
caught.** `covered < months` mutated to `covered <= months` passed all 22 tests in the file:
every coverage arm asserted the SHORT case and none asserted the complete one, so the suite could
not distinguish short history from exactly complete history. That is the same expression in all
four horizons and it is what gates the coverage warning, so a mutant living there means the
warning's boundary was unpinned everywhere. `test_complete_history_is_not_short` kills it.

### 6a. Preconditions measured 2026-09-01T20:35Z, and one of them FAILS

| precondition | abort line | reading | verdict |
| --- | --- | --- | --- |
| `\Memory\Available MBytes` | under ~800 | **1,556** | pass, nearly twice the floor |
| `\Memory\% Committed Bytes In Use` | over ~85% | **85.8%** | **FAIL**, 0.8 points over |
| DNS, four registry names after `Clear-DnsClientCache` | any FAIL | **4 of 4 OK** | pass |
| Tracked tree clean | any dirt | **empty** | pass, at `342d568a` and `58c33b85` |
| `.env.prod` staged-write, D340 discriminator | file newer than any container | mtime `2026-08-20T12:09:59Z`, all five `env_file` containers created `2026-08-27T22:25:0xZ` | pass, nothing staged |
| §2.8 DECIDED 5 chain-bits grep | any added `update_bits`/`2048` | **no match** | pass |

**Thresholds are not invented here.** They are the ones this host already aborted and proceeded
on: `tasks/absorption-sweep-fix-plan.md:711-726` (a deploy aborted at 741 MB, and a build bounced
the Docker engine at 844 MB and falling) and `tasks/apply-d289-d291-2026-08-20.md:77-85`, which
is the table this one copies, counters included. `Win32_OperatingSystem.FreePhysicalMemory` is
deliberately not used, so the readings are comparable across sessions.

🔑 **DECISION: hold for the 21:00Z CME break, about 25 minutes out. Mine, and it is recorded here
because a deploy that does not happen leaves nothing behind to explain itself.** Two independent
reasons, and either alone would be thin:

1. **Commit charge is over its abort line.** 85.8% against ~85%. Available memory is comfortable,
   so this is not the 2026-08-18 shape, but the gate is a gate and a build is the single largest
   memory event this host sees. Re-read both counters immediately before starting, per the same
   instruction that paragraph closes with.
2. **The break makes §2.8's own risk free.** The bridge reconnects to Rithmic to install code
   whose only exercise is a unit suite. Inside the CME break there is no tape to lose, so the one
   risk the bridge half actually carries costs nothing there and costs a live reconnect anywhere
   else.

⚠️ **What the hold does NOT buy, so it is not repeated indefinitely:** memory does not free itself
on a schedule, and three sessions are live on this host. If both counters are still failing at the
break, the reading goes to the operator with the number rather than the window being pushed again.

✅ **RE-READ 2026-09-01T20:51:57Z, and reason 1 is CLEARED. Both counters now pass.**

| counter | abort line | at 20:35Z | at 20:52Z | verdict |
| --- | --- | --- | --- | --- |
| `\Memory\Available MBytes` | under ~800 | 1,556 | **2,331** | pass, and improved |
| `\Memory\% Committed Bytes In Use` | over ~85% | **85.8% FAIL** | **79.1%** | **pass**, 5.9 under |

**What freed it is legible rather than mysterious, which matters because a number that moves for
no reason is not a gate you can lean on.** The peer session's .NET SDK container ran a restore and
a test pass in that window and has since exited, and that session has said it is not committing
again tonight. So the charge fell because the largest transient consumer on the host went away,
not because Windows trimmed something.

🔑 **Reason 2 stands unchanged and is what the remaining wait is for**, so the hold is not
cancelled early: the bridge's Rithmic reconnect is free inside the break and costs a live
reconnect outside it. That is eight minutes from this reading, not twenty-five.

⚠️ **And re-read them once more immediately before `deploy.ps1` anyway.** This reading is the
second of three, not the last: the first failed, this one passes, and only the one taken inside
the window governs. Three sessions share the host and the counter has moved 6.7 points in
seventeen minutes, which is the measured argument against carrying any reading forward.

- [x] That red resolved, so the window opens on a known suite state. Done: 7,211 passed,
      27 skipped, 0 failed.
- [ ] Peer session finished and its work committed. Tree clean, or `-Force` taken as a recorded
      decision with the divergence measured first, per D344's shape.
- [ ] Recompute section 1. Both counts, the migration count, **and `git log --since -- deploy`**,
      which is outside the Dockerfile-derived set and is what hid `b89b8471` (§2.7).
- [ ] **Re-run `docker inspect <c> --format '{{.Created}}|{{.State.StartedAt}}'` on all three
      products.** This is the check whose absence produced both council blockers. A further
      restart does not change the conclusion; a rebuild changes which code is paired with it.
- [ ] **Re-read the live thresholds and the emission count** (§2.1's command). If an emission has
      fired since this was written, the cooldown-anchor exposure has already been realised and
      the deploy's urgency changes.
- [ ] `.env.prod` discriminator over the five `env_file` services only.
- [ ] `Memory\Available MBytes` and the commit limit. A build bounced the Docker engine mid-RTH
      on 2026-08-18; do not start one on a starved host.
- [ ] Off-RTH.
- [ ] `Disable-ScheduledTask -TaskName BookSmartDockerAutoHeal`, re-enabled in a `finally` and
      confirmed back at `Ready`.
- [ ] `deploy.ps1`'s build then migrate then recreate order left intact. Do not take it apart.
- [ ] A classifier refusal is a retryable event: retry, count the attempts, report the count,
      build no theory about which commands are refused.
- [ ] **Score the caddy edge from the WARNINGS, not the exit code** (criterion 2). Both arms of
      `deploy.ps1:667-701` are advisory, so the script exits 0 with a dead public edge.
- [ ] **§5 is NOT part of this window.** It is a one-way door against the rollback and needs its
      own restart to activate. Its own window, after this one settles.
- [ ] **The bridge reconnects to Rithmic to install code whose only exercise is a unit suite**
      (§2.8). Its own line, not inherited from the Python half: the new commands are inert, the
      reconnect is not. Watch `rithmic.status` for `connected=true` rather than the healthcheck,
      which only proves the status loop is touching its file.
- [ ] **Re-run §2.8's DECIDED 5 grep.** One command, and it is what separates a quiet deploy from
      a silent GEX blackout.

## 7. Rollback

⛔ **READ THIS FIRST: rollback covers the IMAGE and the SPA, and nothing else.** Everything
bind-mounted survives a rollback untouched - the four `config/` arms, `deploy/Caddyfile`, and
the §5 profile edit. Since all of those are **already live** (§2, §2.7), a rollback does not
return the system to its pre-window state; it returns the CODE to its pre-window state while
leaving every mounted change in force. That is a different thing and the section used to imply
otherwise.

⛔ **ORDERING RULE, and it is the one that saves the stack: revert the §5 profile YAMLs BEFORE
any image rollback, and never `git revert f9344157` while `monitoring_critical` is present.**
Either one alone crash-loops all three products, and `deploy.ps1`'s recovery arm then stops the
whole stack. Full mechanism in §5.

- **Python:** the `:rollback` image tag, or `git revert` of the named commit. ⚠️ **"No migration
  to unwind" is stale**: `0042` and `0043` land in this window (§1). Neither needs unwinding,
  because both are additive and leave an unused column and an unused table behind on a revert,
  but the correct instruction is to LEAVE them applied rather than to believe there are none.
  ⚠️ Two of the 28 (`ae9bed1c`, `2d2f8514`) also ship frontend files, so a targeted
  revert of either needs a frontend rebuild as well; neither lever below delivers it alone.
- **Bridge:** `booksmart-rithmic-bridge:rollback`, the same lever, because `deploy.ps1:49` carries
  the bridge in the tag-and-rollback service list. Rolling it back is a second Rithmic reconnect,
  so it costs what the deploy cost; §2.8.
- **Frontend:** `frontend/dist.rollback` holds the previous build; caddy is force-recreated on
  the swap because the bind-mount inode changes. It restores the whole previous build, not one
  commit's worth. ✅ Pairing verified: `dist.rollback/index.html` is 2026-08-26T06:24:39Z against
  `dist/index.html` at 2026-08-27T22:24:33Z, which is correct one-deploy-back.
- **Config:** the four arms (three emission, one ES large-trade) revert by editing the YAML
  back, live on the mount, effective on each process's next start. **Not covered by any rollback
  switch, and already in force, so reverting them is a deliberate act with its own restart.**
- **Caddyfile:** `b89b8471` reverts the same way, by editing `deploy/Caddyfile` back and
  force-recreating caddy. Also not covered by any rollback switch. Already in force since
  2026-08-29 (§2.7).
- ⚠️ **The health gate's auto-rollback is STACK-WIDE, and with 28 commits landing at once that
  is the outcome to expect if anything crash-loops.** `deploy.ps1:36-39` is explicit: a
  crash-loop in NQ alone reverts GC and ES too, on the reasoning that all five images are built
  from one tree at one commit, so a crash in any of them condemns the commit rather than the
  container. **There is no partial success in this window.** Verified in the script rather than
  assumed, along with the `:rollback` tag and the `-Rollback` switch this section relies on.
- ⚠️ **Persisted browser settings do not roll back.** A migrated store stays migrated.
