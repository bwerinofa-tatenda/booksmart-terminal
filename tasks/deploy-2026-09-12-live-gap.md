# What the 2026-09-12 deploy left live

STATUS: CLOSED 2026-09-14. DEPLOYED `4063a247` AT 19:22:15Z, VERIFIED IN THE CONTAINERS; FREEZE OFF SENT. Post-reopen read: no `(-1 DTE)` front line in any directive; ES exercised both paths, and NQ's first directive after its Monday RTH options poll (14:00Z) reads `front block 2026-09-14 (0 DTE)`, NEXT (a).
LAST UPDATED: 2026-09-14 15:07:27Z (DB `now()`), the NQ read in NEXT (a). Earlier: 00:17:08Z (`[DateTime]::UtcNow`), the post-reopen directive read, in the paragraph after the post-deploy table.
Earlier: 2026-09-13 19:25Z, the deploy and its post-deploy checks, below. The operator answered the gate question
through c5's session; the rest of the recheck still holds. Measured at 14:05Z: HEAD `780af280`;
`git diff --name-only 46a975ec HEAD` over the Dockerfile-derived paths plus `tests config skills`
returns 0 against 14 across all paths; 0 porcelain lines over the shipped paths, mounts, `frontend`,
`deploy` and the compose file, against 19 whole-tree; host memory 3,111 MB free physical and
8,119 MB free virtual. The report still has no priority 2 and was last written at 09:15:12Z.
⛔ **Run 3 died** (c5, about 14:10Z): HTTP 429 on the account session limit, which reset at 14:00Z,
before it wrote anything under priority 2; the partial report is `cc34ecea`. **Run 4** went out at
about 14:10Z from c5: `opus-reviewer` at max, one leg, priority 2 only. It re-runs run 3's scratch
probes rather than trusting them, and it runs neither a full suite nor docker. It writes `Priority 2 verdict: CLEAN`
or `NOT CLEAN` into the same report and stops; c5 expects it around 15:30Z and messages the
adjudicated verdict. Liveness: `Select-String -Path <report> -Pattern 'Priority 2 verdict'`.
⛔ **cc claimed the host again** at about 14:08Z (a mutation pass of about 2 minutes, then a Cline leg
and one full suite for the contract freeze fixes): no docker builds and no full suites until cc's
explicit release. Those fixes may commit into `scripts/`, which re-opens the suite-coverage diff.
⛔ **cc's second Cline leg started at about 14:41Z**, in worktree `booksmart-contract-freeze-fix`
(the D564 round 1 gate fixes). cc's message: the host claim stands, so no docker builds and no full
suites until `tasks/work-convergence-2026-09-12.md` logs the leg as landed. That log is the commit
`tasks(freeze): log the landed round 1 fixes` (its plan, `:680`), checked with
`git log --oneline -20 --grep "landed round 1 fixes"`. The leg's red and green commits change
`scripts/contract_freeze.py` and `tests/scripts/test_contract_freeze.py` (`:634-646`), both inside the
coverage pathspec, so once they land, `46a975ec`'s 8107-pass run no longer covers the deploy HEAD
and ruff `--no-cache` plus the full suite re-run on that HEAD before the build (NEXT (3)).
✅ **cc's second claim cleared at 15:00:42Z** (commit stamp `17:00:42+02:00`): `1684fdbb tasks(freeze): log the
landed round 1 fixes`, on main. It logs red `e937ff01` and green `850f3cd6`, 27 of 27 mutants killed,
and cc's full suite in a worktree at `850f3cd6`: `8125 passed, 1 skipped, 26 deselected` with ruff
clean. After it only `7c9bdc9f` (cc's round 2 review dispatch, a `tasks/` file) landed, and
`git diff --name-only 850f3cd6 main` over the shipped paths returned 0 at 15:02Z. cc's round 2
`opus-phase-reviewer` runs in worktree `cfr2-wt` at `1684fdbb` and holds no host claim.
The watch `bztkpov35` caught the landing log at 15:01:17Z and exited; `bncnhhz7q` before it had been
killed on low memory, and the operator then freed memory (4,598 MB free physical at 15:02Z).
✅ **The deploy's suite gate is GREEN at `7c9bdc9f`**, run early by this session so a failure would
surface hours before 21:15Z. Clean detached worktree `<scratchpad>\deploy-verify`, 0 porcelain lines:
`python -m ruff check --no-cache src scripts tests` printed `All checks passed!` (exit 0), and
`PYTHONPATH=src python -m pytest tests -q -p no:cacheprovider` printed
`8125 passed, 1 skipped, 26 deselected, 242 warnings in 219.35s` (exit 0), 15:02:38Z to 15:06:24Z.
The worktree is removed. At deploy time `git diff --name-only 7c9bdc9f <deploy HEAD> -- src scripts
tests config skills alembic alembic.ini pyproject.toml Dockerfile` decides: 0 means this run covers
the deploy, anything else re-runs both. At 15:03Z it was 0 against `b0f6f421`.
⛔ **Priority 2 verdict: NOT CLEAN** (written 15:05Z; watch `b63sj7yku` caught it at 15:08:40Z and
exited; no background job runs from this session now). One major, C3, and no blocker: the GC BLOCK
line is built at `mech_inputs.py:293` from a ledger the stale gate at `:285-292` has just rejected,
so a stale ledger renders a block that terminates today as "the largest listed block expiring after
today" (report `:73-105`). Minors C4 and C1. P3 and mutant M1 (the two-line C3 fix) had not run yet.
**The gate is not met, so the deploy holds.** The operator went with gating the redeploy on a clean
priority 2 as I recommended it (via c5, about 10:17Z), so this hold is on that call.
**C3 is already live, measured at 15:09Z:** `git merge-base --is-ancestor 4bff57c6 50253eaa` exits 0
and `git diff --name-only 4bff57c6 50253eaa -- src` is empty, so the running image (built from
`4bff57c6`) carries the range base's code. Inside `booksmart-booksmart-1`, `grep -c
front_context_stale` on `mech_inputs.py` returns 0 and `grep -c "largest listed block"` on
`mech_directive.py` returns 1, the same as `git show 50253eaa:` (0 and 1; `0de67d95` returns 1 for
the first). The report's P2 finds every BLOCK line identical at both endpoints, so the deploy neither
introduces nor worsens C3, beyond step 11's flag-off narrative binding. It does remove the live
`(-1 DTE)` front lines.
**My recommendation, sent to c5 at 15:10Z (c5 owns the review and the 20:00Z deploy-or-hold call):**
land the C3 fix (M1 plus the red test the report names) before the deploy and ship them together, then
re-run the suite on the new HEAD and do the freeze handshake. If the fix isn't landed and verified by
about 20:30Z, deploy without it, since production already carries C3. No handshake starts until c5
answers. If c5's message never comes, re-read the report's STATUS and `## Priority 2` and ask c5
again (`ListAgents` first).
✅ **c5 ruled at about 19:08Z: DEPLOY WITHOUT THE C3 FIX** (c5's session sat on the account limit
until 19:00Z; this one was silent from 15:11Z to 19:10Z too). c5's reasons, as messaged: C3 is
pre-existing (identical at `50253eaa`, live since `8f3e1021`, an ancestor of `4bff57c6`); the deploy's
src equals the reviewed range, since `git diff --name-only 0de67d95 HEAD` over the shipped paths
returns only `tests/scripts/test_contract_freeze.py`, which the `7c9bdc9f` suite covers; holding keeps
C3 and the `(-1 DTE)` lines live, while deploying removes the second and leaves C3 as it is; C1 is by
design, C2 improves on the base, C4 is pre-existing and minor. The 20:30Z wait was not taken because
the fix has not started, a Cline leg claims the host and cannot overlap the build, and a max review
would run past it. The C3 fix goes red-first through Cline after FREEZE OFF, then a max review, then
the next deploy. Run 4 died on HTTP 429 after P3; M1 was never applied and c5 is not re-running it.
**`DEPLOY FREEZE ON` sent at 19:12Z** to cc, 83, 9d and c5, the four live peers in `ListAgents` at
19:10Z. The ask: no uncommitted change to any tracked file anywhere (`deploy.ps1:466` refuses on
`git status --porcelain --untracked-files=no`), no untracked file under a shipped path, and no
commits, mutation passes, Cline legs, docker builds, or full suites until FREEZE OFF. c5 first pushes
its `tasks/` records (about 15 minutes), then answers. Waiting on `TREE CLEAN` from all four; at
19:10Z `origin/main` = HEAD = `a216da52`, shipped-path diff from `7c9bdc9f` 0, host 4,229 MB free
physical. **`TREE CLEAN` so far:** 83 (19:12Z, nothing running; its two untracked files are under
`tasks/`) and cc (19:13Z, nothing in flight; its round 2 reviewer died on a 429 at about 15:11Z and
`cfr2-wt` is idle; its partial report is untracked under `docs/`). Both flagged the same two tracked
modifications, `tasks/mech-calendar-plan-2026-09-08.md` and the review report, which are c5's pending
commits. 9d, before c5: nothing uncommitted on `main` and nothing in flight; it keeps writing an untracked
plan file in its separate `booksmart-ba-fade` worktree, which no deploy reads. c5, after its push (commit
stamp 19:14:55Z): pushed `b537121a` (the plan, the review report and the rulings register, `tasks/` only), tracked porcelain
empty, no untracked file under a shipped path, nothing in flight, and until FREEZE OFF only untracked
briefs under `tasks/`. **All four answered `TREE CLEAN`.**
**Final pre-deploy check, 19:16Z, measured:** `git status --porcelain --untracked-files=no` prints
nothing; `git rev-parse HEAD origin/main` both `b537121a` after a fetch; `git show --stat b537121a`
lists the three `tasks/` files only; `git diff --name-only 7c9bdc9f HEAD` over the shipped paths prints
nothing, so the green `7c9bdc9f` suite covers the deploy HEAD; no `CHERRY_PICK_HEAD`, `MERGE_HEAD`,
`REVERT_HEAD`, `index.lock` or rebase directory in `.git`; 4,049 MB available; all 8 containers up,
image `2026-09-12T19:14:21Z`; `frontend/` holds `dist` and `dist.rollback` and no `dist.next`.
Next is the deploy, bare, from the commit that records this paragraph.
✅ **Deploy DONE: `deploy.ps1` exited 0 at 19:22:15Z**, printing `Deployed 4063a247 (DB migrated to head,
app healthy)`. Migration gate `0046 (head)`; SPA swapped, previous build kept as `dist.rollback`; every
app container, the bridge, the watchdog and caddy recreated, `timescaledb` and `nats` left running (as
the hash rows predicted); health gate passed on 5 containers; caddy edge check passed. `DEPLOY FREEZE
OFF` sent to cc, 83, 9d and c5 at about 19:22Z.
**Post-deploy checks, 19:22Z to 19:24Z, measured:**

| Check | Result |
|---|---|
| Images | `booksmart-booksmart`, `-es`, `-nq` and `watchdog` created `2026-09-13T19:19:38Z`; all five repos carry a `:4063a247` tag (the bridge layers were all cached, so its image is still `2026-09-12T19:14:27Z`) |
| Running image IDs | GC `e2fa5129`, ES `2067b74a`, NQ `b4cc7480`, equal to the manifest lists the build exported |
| Containers | all 8 up; GC, ES, NQ created 19:19:50Z, started 19:20:06Z, `RestartCount` 0 |
| New code inside GC, ES, and NQ | `grep -c -e _MIDNIGHT -e front_context_stale` gives `expiration_ledger.py` 2 and `mech_inputs.py` 1, equal to `git grep -c` at `4063a247`; the old image returned 0 for `front_context_stale` (15:09Z row above) |
| `AI_NARRATIVE_ENABLED` | 0 `AI_NARRATIVE*` names in all three product containers, so the narrative layer is off |
| Product and watchdog logs | `--tail 400` to a file: 0 lines matching `Traceback`, `ERROR`, `CRITICAL`, `Exception` or an error level in GC, ES, NQ or the watchdog; newest lines at about 19:22Z; watchdog `telegram_connected` |
| Bridge | logged in (`rp_code 0`) at 19:20:18Z; heartbeat loop carries `stale_threshold_ms 90000`; RTT about 225 ms; front months `GCZ6`, `ESU6`, `NQU6`. Two error kinds at startup, both transient: `Name or service not known (rprotocol-nyc.rithmic.com:443)` at 19:20:11Z and 19:20:15Z, resolved on the next attempt; and `HISTORY_PLANT busy: rp_code=[13, permission denied]` from `LiveBarClient` at 19:20:27Z and 19:20:33Z while the products' startup history replays held the plant, which is the known one-session limit (`tasks/decisions-execution-2026-08-18.md:184-185`); live bar logged in at 19:20:41Z and reset its backoff as stable at 19:21:41Z |

Still open from this deploy: the first ES and NQ directive after the 22:00Z reopen, read for no
`(-1 DTE)` front line.
✅ **Post-reopen read, 2026-09-14 at about 00:16Z, measured.** The `EXPIRY:` line of every
`booksmart_data.staging_mech_directives` row created from 21:00Z, from `digest_text`, tallied by
instrument and front-line shape. The line first appears at 22:00Z, so this deploy is its first
exposure in production; no row before it carries `EXPIRY:`.

| Instrument | Rows from 22:00Z to 00:00Z | Front lines |
|---|---|---|
| ES | 4 | 22:00Z twice `unknown (expiration_ledger_missing)`; 23:00Z `2026-09-14 (1 DTE) settlement time unknown`; 00:00Z `unknown (front_context_stale)` |
| NQ | 4 | all four `unknown (expiration_ledger_missing)` |
| GC (control) | 4 | 22:00Z twice `unknown (expiration_ledger_missing)`; 23:00Z `2026-09-14 (1 DTE) settles 17:30 UTC`; 00:00Z `unknown (front_context_stale)` |

**No row carries `(-1 DTE)`.** ES exercised both halves of the fix: a fresh ledger rendered a
non-negative DTE at 23:00Z, and at 00:00Z the ledger polled on the previous UTC date was withheld as
`front_context_stale` (`mech_inputs.py:286-292`) instead of rendering the `-1 DTE` line it would have
rendered before. Two readings of the rest, each with its healthy case stated:
- **NQ's `expiration_ledger_missing` is the expected overnight value this week, not a fault.**
  `booksmart_data.options_snapshots` since 2026-09-11 holds 6 NQ rows, the last at Friday 18:05Z, and
  none carries a ledger. Across the whole table the first ledger is ES at 22:00:15Z Sunday (ES 4 rows
  to 23:40Z, GC 5 from 22:02Z), so no NQ poll has run since ledgers started being stored. NQ's CBOE
  poll runs in RTH only (`nq.py:87` `rth_only=True`), so its first ledger lands at the first Monday
  poll, from about 13:15Z. The NQ half of this check can only be read after that.
- **ES's `settlement time unknown` is c5's, not this note's.** It is the `settles_utc`-is-None branch
  at `mech_directive.py:1154-1158`, which the mech-calendar step 10-11 review already names
  (`tasks/mech-calendar-step10-11-review-2026-09-13.md:146`, `:158`, `:272`) and whose priority 2 fix
  is c5's Cline leg in `wt-p2fix`. Recorded, not re-diagnosed.
- The two rows per instrument at 22:00Z are pre-existing: the same query shape on 2026-09-09 returns
  two ES and two NQ rows in the 22:00Z hour.
Dispatch record: the deploy ran from `4063a247`, bare, `CADDY_DOMAIN` read from
`booksmart-caddy-1` in the same PowerShell call, as this session's background task `bjze3c8eo`
(output `<scratchpad>\..\tasks\bjze3c8eo.output`). DNS for the six build hosts was OK at 19:18:59Z.
By 19:19Z it had passed the AI preflight, the dirty-tree gate and the `:rollback` snapshot, and was in
the SPA build. FREEZE OFF waited for the script to finish rather than for that capture, because
`compose build` at `:511` reads the working tree, so a peer edit under a shipped path before then
would have shipped under this commit's tag.
**Recheck rows re-run by this session, 19:12Z to 19:14Z, HEAD `ebf77930`, all green:**

| Check | Result |
|---|---|
| Tracked-dirty, whole tree (`deploy.ps1:466`'s own command) | the two c5 `tasks/` files only, pending c5's commit |
| Porcelain over shipped paths and mounts, untracked included | 0 lines, against 20 whole-tree |
| Shipped-path commits since the image (Dockerfile-derived paths) | 8: `a2d014e6`, `8344f525`, `142d3c50`, `6430b971`, `465f70f0`, `3da49b45`, `46a975ec`, `850f3cd6` |
| `alembic`, `services`, `frontend`, `deploy`, compose, `deploy.ps1` since the image | none |
| `config/` and `skills/` changed since `4bff57c6` | none, so no mount is ahead of or behind the image |
| Suite coverage | `git diff --name-only 7c9bdc9f HEAD` over the shipped paths is 0, so the green `7c9bdc9f` run covers this HEAD |
| `.env.prod` staged | written 2026-09-08T20:02:37Z; all five `env_file` containers created 2026-09-12T19:14:38Z to `:39Z`; nothing staged |
| Infra recreate | overlay `config --hash` for `nats` `f6b69f63eb69` and `timescaledb` `907a889d2e40` equal the running labels, so `deploy.ps1:254` recreates neither |
| Containers | all 8 `running` |
| `AI_NARRATIVE_ENABLED` | 0 names in `.env.prod` (redacted grep), 0 in both compose files, 0 in all three product containers |
| Host memory | 4,100 MB available; commit 21.8 of 31.4 GB |
| `frontend/dist.next` leftover | absent |
| Autoheal task | `Ready` |
| Market | closed until the 22:00Z Sunday reopen, so this deploy costs no tape |
DONE (2026-09-13): deploy `4063a247` at 19:22:15Z, verified (paragraph above); note commits `4063a247`
(TREE CLEAN) and `d3e7d6dc` (dispatch).
DONE (2026-09-14, 15:07:27Z by DB `now()`): (a) below, run as written by 7b. Three `NQU6:CME` rows
from 13:00Z. 13:00Z: `EXPIRY: front block unknown (expiration_ledger_missing)`, written before the
13:15Z poll could store a ledger. 14:00Z: `EXPIRY: front block 2026-09-14 (0 DTE) settlement time
unknown`, then traded volume at 0.34 times its 20-session norm. 15:00Z: the same front block at 0 DTE,
volume 1.12 times its norm. So the first row after a stored ledger shows a dated front block with a
non-negative DTE, and "settlement time unknown" is the shape ES's 23:00Z row had. The note closes;
(b) and (c) were never this note's.
NEXT: none.
NEXT (2026-09-14 00:19Z, done): (a) After NQ's first Monday RTH options poll (from about
13:15Z), re-run the tally in the post-reopen paragraph above for `NQU6:CME` from 13:00Z:
`select created_at, (regexp_match(digest_text, 'EXPIRY:[^\n]*'))[1] from booksmart_data.staging_mech_directives where instrument = 'NQU6:CME' and created_at >= '2026-09-14 13:00:00+00' order by created_at;`
The first row after a stored NQ ledger must show a dated front block with a non-negative DTE; record
it and close this note. The ES half is done. **Owner and time, 2026-09-14:** 7b reads it at about
14:01Z, after the 14:00Z directive, the first written after the 13:15Z poll can store a ledger.
It is a FINISH item under `tasks/usage-close-2026-09-14.md`; if 7b has no usage left, any session
runs the query as written. (b) The heatmap O-A paired probe missed the Sunday
window and moves to the Monday 22:00Z daily reopen, tracked in the NEXT of
`tasks/heatmap-price-per-row-2026-09-10.md`, not here. (c) Not this session's: the C3 fix (c5,
red-first through Cline, then a max review and the next deploy).
NEXT (19:25Z, done): read the first ES and NQ directive after the 22:00Z reopen for a `(-1 DTE)`
front line; ES done, NQ waits on (a).
Everything from here to DECIDED is the earlier record, kept as written.
DONE (earlier): deploy `4bff57c6`, image `2026-09-12T19:14:21Z`; D563 at `625076c0`; this note `d67fc1ed`;
ruling `50253eaa`; c4 landed the branch, `origin/main` `2aee5024`; recheck below, all measured rows
green; no shipped-path file changed after `2aee5024` (row below).
NEXT: (1) Wait for **run 4** of the review to write priority 2 (STATUS above; run 3 is dead and
what follows is its record). Run 3 was `opus-reviewer` at max, sent
fresh at 09:03Z by the session that took over from c4 (its name is not known here), subject
`50253eaa..0de67d95`, brief `tasks/mech-calendar-step10-11-review-brief-2026-09-13.md`, report
`tasks/mech-calendar-step10-11-review-2026-09-13.md`. Liveness: `Select-String -Path <report>
-Pattern '^#{2,3} Priority 2|^STATUS|^LAST UPDATED|^Verdict'` and the file's `LastWriteTimeUtc`.
(2) Also wait for booksmart-terminal-cc's host claim to clear. At about 09:24Z cc started the D564
Cline leg in `booksmart-contract-freeze` and asked every session to hold docker builds and full
suites until `tasks/work-convergence-2026-09-12.md` logs the leg finished in its STATUS block. A
deploy is a docker build, so it waits. ✅ **Released at 10:03:43Z by cc's explicit message.** cc's runs
in a worktree detached at `46a975ec`: 17 of 17 freeze-gate mutants killed; full suite 8107 passed,
1 skipped, 26 deselected in 226.73 s; ruff `--no-cache` clean. At 10:04Z `git diff --name-only
46a975ec HEAD` over `src scripts tests config skills alembic alembic.ini pyproject.toml Dockerfile`
returned 0 (HEAD `0ecda9d0`; only two `tasks/` files moved), and no test reads a real `tasks/` file
(the hits in `tests/` are synthetic repos and diff strings). Coding decision: at deploy time that same
diff against the deploy HEAD decides; 0 means cc's result covers the deploy, anything else re-runs
ruff and the suite. Canvass answers, 09:2xZ: cc says the claim also covers a
mutation pass (about 100 s) over `tests/scripts/test_contract_freeze.py` and a full pytest suite plus
ruff in a scratch worktree, and it clears only on an **explicit release message from cc**, not on the
STATUS line alone. cc will commit `scripts/contract_freeze.py` (new), `scripts/hooks/pre-commit` and
`tests/scripts/test_contract_freeze.py` before its plan step 4 ends; `scripts/` is in the Dockerfile
COPY, so those ship with this deploy and the "0 shipped-path files changed after the gates" row
below goes stale when they land. 83 answered clean: nothing in flight that a deploy touches. 9d answered clean at 09:35Z: 0 lines of
porcelain over the shipped paths and mounts at `7df8b82d`; its D565/D566 code is only in worktree
`booksmart-ba-fade` (branch `ba-fade-promoted`, `95d4be72`) and does not merge before `DEPLOY FREEZE
OFF` unless the operator orders it; it commits `tasks/` files only until then; no container probe; its
suites, mutation pass and Cline legs wait on cc's release and never run inside the freeze. Its
`a2d014e6` (`scripts/score_ledger_output.py`, no import under `src`) is already counted in the
shipped-path rows below. c5 answered at about 10:00Z: it owns run 3 (dispatched 09:03Z, reading
`0de67d95`) and the five calendar commits; nothing uncommitted in the shipped paths; fixes it accepts
from run 3 would land in `src/` and `tests/` and it messages this session first; no container probe,
no build; run 3's mutation passes run in its worktree `wt-step10` with file-scoped pytest; its full
gate on `main` runs after run 3, any fixes and cc's release. If run 3 dies, c5 commits the partial and
sends run 4 (`tasks/mech-calendar-plan-2026-09-08.md:42`). ⛔ **c5 also named a gate this note did
not carry**: that plan's DECIDED (xvii) at `:564` says a redeploy of steps 10 and 11 needs the review's
PASS, the deploy owner's recheck and an operator order. My recommendation the operator took at 09:21Z
moved the review half to priority 2, but neither the recommendation nor the ruling's destination
reconciled it with (xvii), so the plan's owner was never told. The deploy therefore also waits on the
operator answering, with (xvii) in front of them, whether priority 2 or the full pass gates it. See
OPEN. ✅ **Answered**: at about 10:17Z the operator told c5, in c5's session, "on second though with
the open item, we can go with your recommendation". c5 recorded it as its own recommendation under
D298, appended it to `tasks/operator-rulings.md`, and amended (xvii) at
`tasks/mech-calendar-plan-2026-09-08.md:564`. The redeploy gates on a clean priority 2 (no blocker,
no major, as c5 adjudicates it); the whole pass gates turning `AI_NARRATIVE_ENABLED` on. Background
watchers: `b9zgetk3s` exited at its 55 min cap at 10:24Z with no change, and its successor
`b61qv1q3m` was killed on low system memory. Neither is re-armed; c5's verdict message is the
trigger. (3) On a clean priority 2, cc's explicit release and an answer from every live peer: send
`DEPLOY FREEZE ON` to every live peer in `ListAgents`
(`tasks/todo.md:1615-1621`; at 14:04Z that was cc, 83, 9d and c5) and wait for `TREE CLEAN` from each.
6f, which ran the recheck table below, isn't a live session any more, so this session re-runs every
measured row of that table itself at deploy time rather than asking 6f. Then re-run the uncommitted-shipped-path,
staged-env, infra-hash, memory and shipped-path-commit checks, re-deriving shipped-path commits since
the image so cc's scripts commits are counted; re-run ruff `--no-cache` and the full suite on the
HEAD being deployed unless cc's suite ran on that exact HEAD; set `$env:CADDY_DOMAIN` from the caddy
container and run `scripts/deploy.ps1` bare in the same PowerShell call; send `DEPLOY FREEZE OFF`
once it has captured. (4) In `booksmart-booksmart-es-1` and `-nq-1`: `front_context_stale` and
`_MIDNIGHT` present, `AI_NARRATIVE_ENABLED` unset, all 8 containers up. (5) After 22:00Z, the first
ES/NQ directive. Cut-off: if priority 2 is not in by 20:00Z, c5 makes the deploy-or-hold call and
records it (next paragraph). A deploy starts no later than about 21:15Z, because `deploy.ps1` builds
before it recreates and a recreate after the 22:00Z reopen costs tape; past that the only call is
hold, to Monday's 21:00-22:00Z break.
DECIDED: the operator released the bias-ledger-accumulator hold on 2026-09-13 and c4 landed the
branch. Later the same day the operator went with my recommended next steps (D298;
`tasks/operator-rulings.md`, last section): the redeploy gates on a clean priority 2, not on the full
verdict, because priorities 3 to 5 reach only the flag-on narrative layer and 6 is test strength, so
3 to 6 gate turning `AI_NARRATIVE_ENABLED` on. That replaces my earlier recommendation to finish the
review first. The operator added that deploy safety is checked with the other sessions before any
deploy. **Who makes the 20:00Z call moved.** The 09:21Z entry returned it to the operator. At 14:08Z
the operator told c5, verbatim in `tasks/operator-rulings.md` ("finish the calendar implementation
before the 22:00Z reopen"), to continue autonomously on c5's recommendations. c5 reads that as
covering the redeploy its plan gates, and so do I, so c5 makes and records the call. What stays
with this session: cc's release, the freeze handshake, the pre-deploy checks and the deploy itself. No heavy agent work from this session until priority 2 lands, because run 2 died on the
account usage limit. This session lands nothing of c4's.
OPEN: ~~the review half of the deploy gate conflicts with (xvii) and needs the operator's explicit
call~~ ✅ resolved at about 10:17Z (NEXT (2)). The miss that opened it stays mine (D298): the
recommendation changed a gate recorded in another session's plan without naming it. The exposure
window below is labelled mechanism, not measured. Priorities 2 to 6 of the review.
If run 3 dies, its owner cannot be identified by name, so this session tells the operator and
re-dispatches only on the operator's go.

## Deploy-safety recheck, 2026-09-13

| Check | Label | Result |
|---|---|---|
| Host memory | measured | 3,717 MB free physical, 11,818 MB free virtual, 05:17Z |
| DNS, six build hosts | measured | all OK after `Clear-DnsClientCache` |
| `.env.prod` staged | measured | written 2026-09-08T20:02Z, every `env_file` container created 2026-09-12 19:14Z; nothing staged |
| Infra recreate | measured | overlay `config --hash` equals the running label for `timescaledb` and `nats` |
| Uncommitted in shipped paths and mounts | measured | none; whole-tree porcelain count 17 as the control |
| Shipped-path commits since the image, before landing | measured | `a2d014e6` only, a script and docs |
| Bridge, frontend, deploy, compose since the image | measured | none |
| New flag | measured | `AI_NARRATIVE_ENABLED` defaults false, unset in `.env.prod`, the compose files and all three running containers |
| Flag-off live-path change | mechanism | only `directive_producer`, which reads `result.directive is not None` in place of `provider == "mech"`; the one brief constructor stamping `provider="mech"` (`orchestrator.py:2259` at `cabc93f9`) now carries the directive, and the value gates `mech_produced` at `:1394` |
| Market | observed | closed until the Sunday 22:00Z reopen, so a deploy before then costs no tape |
| Calendar steps 0 to 9 | measured | already in `4bff57c6` (`b2f90122`, `b0fe5b41` are ancestors), contrary to the plan's "nothing is deployed" |
| Landed `main` | measured | `origin/main` = HEAD = `2aee5024`, c4's ten commits plus this note |
| Shipped-path commits since the image, after landing | measured | five code commits from the branch (`8344f525` fix, `142d3c50`, `6430b971`, `465f70f0`, `3da49b45`) plus `a2d014e6` |
| Migrations, bridge, frontend, compose, deploy script since the image | measured | none of each |
| Uncommitted in shipped paths and mounts, after landing | measured | none; whole-tree porcelain count 17 as the control |
| Gates on `2aee5024`, run by this session | measured | ruff `--no-cache` clean; pytest 8079 passed, 1 skipped, 26 deselected, exit 0, 196.69 s; matches c4's run on `0de67d95` |
| Code review of steps 10 and 11 | pending | the first leg, `opus-phase-reviewer` at xhigh, was stopped by the operator; the rerun is one `opus-reviewer` leg at max (D252) over `50253eaa..0de67d95`, brief `99e7e8f0`, report to `tasks/mech-calendar-step10-11-review-2026-09-13.md`; a pass is no blocker and no major. At 09:01Z the report was last written 06:05:54Z, `Verdict: pending`, priority 1 done and priorities 2 to 6 outstanding. Run 2 died on the account usage limit (HTTP 429 at about 06:06Z per the report; commit `97d36fa6`). ⚠️ This row read "presumed dead with its parent" until 09:2xZ: the death was right and the cause was wrong. Run 3, the same single leg at max, went out fresh at 09:03Z from priority 2, and since 2026-09-13 the deploy gate is its priority 2 (STATUS, DECIDED) |
| Shipped-path files changed after the gates | measured | `git diff --name-only 2aee5024 HEAD` over the Dockerfile-derived paths at 09:19Z: 0, against 7 across all paths as the control, so the gates on `2aee5024` still describe what a build ships. ⛔ **Stale since 09:53Z**: cc's `46a975ec` (`scripts/contract_freeze.py`, `scripts/hooks/pre-commit`) is a shipped-path commit after the gates, with `30340d22` (its test) before it |
| Shipped-path commits since the image, after cc's freeze leg | measured | 09:55Z, derived paths over local HEAD `46a975ec`: the six rows above plus `46a975ec`, so seven. Local `main` is 3 ahead of `origin/main` (`30340d22`, `46a975ec`, `1323558a`), not yet pushed by their owners. cc runs its mutation pass, full suite and ruff in a scratch worktree detached at `46a975ec` and says to re-run the suite on whatever HEAD is deployed; its release message will carry `46a975ec` and the results |
| Narrative flag where the orchestrator is built | measured | defaults `False` at `orchestrator.py:441` and `config.py:332`, passed only at `main.py:3434`, so a wiring gap leaves the narrative layer off |
| Flag-off `directive_producer` equivalence, re-labelled | measured by the review leg | a driven differential in `git archive` trees of `50253eaa` and `0de67d95`, 10 scenarios, zero differences in producer, brief text or persisted rows beyond the new field and the wall clock; the harness carried no expiration ledger, so it does not cover the rev89 paths (report, "Priority 1") |

## The defect

Two false facts on ES and NQ, both rendered by `_expiry_line` in `src/booksmart/ai/mech_directive.py`
(`:1148-1176` in the deployed image) as:

```
EXPIRY: front block {front_expiration} ({front_dte} DTE) settles {front_settles_utc:%H:%M} UTC; {volume}; {gamma}
```

1. **A settle of 00:00 UTC that is not a settle.** A CBOE expiry arrives as midnight UTC, which is the
   parse's encoding of a date. The ledger takes it as the settle instant. Per `5c0f6439`'s message
   (not re-measured here), GC is unaffected because its quotes carry the 17:30 UTC walltime.
2. **A stale front block with a negative DTE.** The front context carries its poll time. When that
   falls on an earlier UTC date than the brief, the front facts are counted forward instead of withheld.
   NQ polls RTH only and ES pauses over the weekend, so both carry a Thursday or Friday ledger into the
   next session.

The function's own docstring states the rule both break: every None fact reads as unknown with its
reason, never as a number.

**The surface is an LLM input, not display text.** `market_briefs.content` carries no `EXPIRY` or
`settle` string in any of 263 briefs over 5 days (ES 88, GC 87, NQ 88). The line is rendered by
`mech_directive.py`, whose output is the directive handed to the specialist prompt.

## Evidence

| Claim | Label | Command | Result |
|---|---|---|---|
| The fix is not in the deployed commit | measured | `git merge-base --is-ancestor mech-calendar-rev89-fixes 4bff57c6` | exit 1; the owner is still committing to the branch (5 ahead of `main` at 2026-09-13 01:03 +0200, newest `2e908bd4`) |
| The fix is not in the running container | measured | `docker exec booksmart-booksmart-es-1` count of `front_context_stale` and `no_front_expiration` in `/app/src/booksmart/ai/mech_inputs.py` | 0 and 1; the 1 is the positive control |
| The midnight guard is not in the running container | measured | same, `_MIDNIGHT` in `/app/src/booksmart/options/expiration_ledger.py` | 0 |
| No brief carries an EXPIRY or settle string | measured | `booksmart_data.market_briefs`, `content ilike '%EXPIRY%' or '%settle%'`, 5 days | 0 rows of 263 |
| The fact lines render in the mech directive | measured | grep of `/app/src` for the `CalendarFacts` front fields | `ai/mech_directive.py`, `ai/mech_inputs.py`, `options/repository.py`, `options/engine.py` |
| Zero briefs since Friday's close is healthy | observed | last `generated_at` per product; DB clock | 2026-09-11 21:03Z for all three; DB reads 2026-09-12 19:29Z, a Saturday |
| First exposure is the first ES/NQ directive after the Sunday 18:00 ET reopen, until a fresh poll lands | mechanism | reasoning in `5c0f6439`'s message; not run | refuted if a post-reopen directive shows a non-negative DTE and a non-midnight settle before a fresh poll |

## The fix

`5c0f6439 fix(calendar): withhold a midnight settle and a stale front`, red at `e6a64252`, on
`mech-calendar-rev89-fixes`. It touches `src/booksmart/ai/mech_inputs.py` and
`src/booksmart/options/expiration_ledger.py`. Owner: booksmart-terminal-c4, which reports it to the
operator. It reaches production only through the next `scripts/deploy.ps1`, because `src/` is inside
the Dockerfile-derived set and is not a live mount.
