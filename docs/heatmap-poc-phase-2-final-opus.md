# Heatmap POC Phase 2, final council gate, opus leg

```
STATUS: complete
LAST UPDATED: THE WHOLE LEG IS ON DISK. Verdict banner written (ACCEPT-WITH-FIXES, 1 blocker on the
      deploy action, 2 major, 9 minor), slices 1 to 7 written, the 24-mutant battery written row by
      row, the consolidated findings index and the what-I-verified and open-questions sections
      written. This `complete` flip is the last edit of the run.
LEGS: opus: blind review COMPLETE (this file) / codex: run by the CALLER, not visible here.
      This leg never opened docs/heatmap-poc-phase-2-final-codex.md. The COUNCIL verdict is the
      caller's to consolidate; what is in this file is one leg's.
      Attempt 1 died on API 529s with nothing written. Attempt 2 (ac6f5790462b66779) died on a
      session limit after slice 1. Attempt 3 wrote slices 2 to 7.
CONFIRMED: 11 findings verified, 9 refuted, 1 corrected DOWN.
      FINAL-O12 blocker (deploy action, not the code): 35 staged uncommitted deletions of
      src/booksmart/indicators/iceberg/** in the shared working tree; docker compose build copies
      the working tree, and deploy.ps1's dirty gate names -Force as its own remedy.
      FINAL-O1 major (BENCH 3, the phase's acceptance instrument, unbuilt and deferred behind the
      deploy). FINAL-O10 major (liveHeatWiring.test.tsx:112-113 pins the FINAL-O5 defect in place
      and turns RED on the fix slice 3 recommended; that recommendation is withdrawn).
      Minors: FINAL-O2 (corrected from major once the diff BODY was read - the BOOK_RESEED flip is
      documented in the file with a D354 citation, so what survives is one commit doing two things
      and two behaviour changes landing on NQ in one recreate), O3, O4, O5, O6, O7, O8, O9, O11.
      REFUTED, all kept with reasons: R1, R2 (slice 1), R3-R8 (slice 3), M4 (slice 5).
OUTSTANDING: nothing for this leg. For the CALLER: consolidate against the codex leg, and clear
      FINAL-O12 with whoever owns the iceberg deletions before any deploy.
      CLEANUP: DONE. The probe test is deleted from both trees and the pinned worktree at 2f44f7e6
      is clean (`git status --porcelain` empty). The worktree is INHERITED - do not remove it, the
      caller owns it.
      Baselines this leg established itself: backend heatmap+compose 146 passed / 7.64s; backend
      heatmap+websocket 404 passed; frontend heatmap+ws+products 16 files / 173 tests / 12.5s.
```

> ✅ **VERDICT: ACCEPT-WITH-FIXES. The fix set is sound and the deploy may proceed - but NOT from
> the working tree as it stands today.** No blocker was found in the 15-path fix set itself. One
> blocker was found on the DEPLOY ACTION, and it belongs to the other session sharing this tree
> rather than to this work: 35 staged, uncommitted source deletions. See FINAL-O12.
>
> **Counts: 1 blocker (on the deploy action, not the code), 2 major, 9 minor.**
> **Cull: 20 raw candidates raised by this leg, 11 verified, 9 refuted, and 1 of the 11 corrected
> DOWN a severity after the diff body refuted the reason it was major.**
>
> **The one sentence on the deploy.** Commit or stash the other session's 35 staged deletions first,
> re-run `git status --porcelain --untracked-files=no` until it is empty, and then
> `.\scripts\deploy.ps1` is safe in its own order; do **not** clear the dirty gate with `-Force`,
> which is what its own error message suggests and which would ship another session's half-finished
> surgery inside the image (FINAL-O4 plus FINAL-O12).
>
> **Both council legs: this file is the OPUS leg only.** It is blind to the codex leg by
> construction and has not opened `docs/heatmap-poc-phase-2-final-codex.md`. The council verdict is
> the caller's to consolidate; this is one leg's.
>
> ⚠️ **Provenance, kept because it is part of the record.** This leg was attempted three times.
> Attempt 1 died on repeated API 529s with nothing written. Attempt 2 (`ac6f5790462b66779`) was
> killed by a session limit after writing slice 1, the 28-row prior-finding closure audit, which is
> below and was not redone. Attempt 3 wrote slices 2 to 6. The slice numbering therefore changes
> between slice 1's own text and everything after it, and slice 1's OUTSTANDING line uses the
> attempt-2 numbering.

**Revision under review:** `2f44f7e6dcdc8c28ddc4b9b578c9f6bd6838411b`
**Fix set:** 17 commits `0f1ae357..2f44f7e6`, 15 paths, 1,419 insertions / 103 deletions.
**Role:** this is the OPUS leg of a two-model council. It is blind to the codex leg by construction.
The caller consolidates.

**Main-tree baseline, recorded before any work started** (so drift caused by this gate is
distinguishable from the other session's):

```
$ git diff -- src frontend/src docker-compose.yml | git hash-object --stdin
ed08a9a18f6cba9c4e4c2f84b91b52f6d2cde9a9

$ git status --porcelain -- src frontend/src docker-compose.yml
 M frontend/src/features/options/optionsHistory.test.tsx
 M frontend/src/features/orderflow/lastSession.test.ts
?? frontend/src/test/must.ts
```

Those three belong to the OTHER session, not to this fix set. The fingerprint is re-checked at the
end of this report.

---

## Slice 1 - prior-finding closure audit, against the code

Audited against the source at `2f44f7e6`, not against `tasks/heatmap-phase-2-2026-08-21.md`. Where
the log and the code disagree the code wins, and the disagreement is stated.

Sources: `docs/heatmap-poc-phase-2-council-opus.md` (B1, B2, M1-M6, N1-N9),
`docs/heatmap-poc-phase-2-council-codex.md` (BLOCKER, MAJOR, MINOR 1, MINOR 2),
`docs/heatmap-poc-phase-2-rereview-opus.md` (F1-F6),
`docs/heatmap-poc-phase-2-rereview-codex.md` (BLOCKER 1, MAJOR 1, MAJOR 2). 28 ids in total; the
brief's "22" undercounts, because it does not separate the two codex rounds' same-named ids.

| id | claim | verdict | evidence at `2f44f7e6` |
|---|---|---|---|
| B1 | `_recompute_scale_ref` appends per SAMPLE, so 60 s = 1,200 entries at 50 ms and `sorted()` stalls the loop | **closed, mechanism** | `sampler.py:426` gates the append on `self._scale_samples[-1][0] != epoch_s`, so one entry per SECOND at any cadence. Deque bounded at `scale_window_seconds`+1 by `:436-438`. Residual cost re-measured in slice 3. |
| B2 | 20 Hz cost paid with no possible subscriber; the plan's "inert" deploy-order argument is false | **closed** | `sampler.py:322` `if emit is None and live_wanted is not None and not live_wanted(): continue`, per slot, before `self.sample()`. Wired at `main.py:2117-2119` to `ws_server.has_heat_subscribers`. |
| M1 | a client that never sent `subscribe` receives HEAT_COLUMN once any other client subscribes | **closed** | `server.py:911-920` re-checks explicit membership rather than trusting `_topics_allow`, which returns True for `topics is None` (`:890-892`). `has_heat_subscribers` (`:1121-1123`) counts only recorded sets. |
| M2 | BENCH 3 measures the two methods that are not the cost | **NOT closed - deliberately deferred behind the deploy** | `scripts/probe_column_stream.py` does not exist (`ls` -> No such file). The log at `tasks/heatmap-phase-2-2026-08-21.md:526,807,1417` puts 2.9/BENCH 3 *after* the deploy on purpose. See FINAL-O1. |
| M3 | `has_heat_subscribers` unpinned; the natural wrong implementation passes | **closed** | `tests/websocket/test_heat_stream.py:99-147` drives the wrong implementation (`any(self._topics_allow(...))`) by name and pins both directions (`:142` False, `:147` True). |
| M4 | drain order unpinned; draining heat FIRST passes the suite | **closed** | `server.py:964-976` orders control, replay, hot, heat. Pinned by `test_heat_stream.py:233` (`test_heat_does_not_evict_the_trade_tape`) and `:280`. |
| M5 | `_accumulate` does observable-free work with no store consumer - the POC's own NQ config | **closed** | `sampler.py:222` `if emit is not None:` guards the whole ladder. Pinned by `tests/heatmap/test_sampler.py:449`. |
| M6 | `HEATMAP_LIVE_ENABLED` gates the sampler's start, not its cost | **closed** | superseded by B2's per-slot gate; `server.py:1136-1144` docstring corrected to say so. |
| N1 | `HEATMAP_SAMPLE_INTERVAL_MS=0` crash-loops the product | **closed** | `sampler.py:115-119` raises, and `main.py:2085-2097` contains the raise so it costs the heatmap and not the product. Pinned `test_sampler.py:1414`, `test_store_wiring.py:439,492`. |
| N2 | an interval that does not divide 1000 silently corrupts the roll-up | **closed** | same guard, `1000 % interval_ms != 0`. Pinned `test_sampler.py:1441,1461`. |
| N3 | sampler docstring still reasons from the 1 Hz window | **closed** | `sampler.py:135-140` and `:417-425` both restate the window in seconds and name B1. |
| N4 | one exception from `live`/`emit` kills the stream for the process's life | **closed** | `sampler.py:297-352` per-slot try/except with `continue`. Pinned `test_sampler.py:1483,1545`. |
| N5 | 3.7% of grid slots missed at 20 Hz under a 10 ms co-resident ticker | **CARRIED, not closed** | log `:8-10,535` carries it deliberately into BENCH 3. Re-measured independently in slice 3. |
| N6 | `frameToWorkerMessage` / `HeatMailbox.accept` discard `byteOffset`/`byteLength` | **closed** | `frontend/src/services/ws/protocol.ts:250-252` takes `slice()` when the view does not span its buffer; `heatMailbox.ts:39-40` documents that its parameter is an ArrayBuffer so there is no offset to lose. |
| N7 | the disconnect guard in the heat branch is unreachable and its mutant survives | **closed** | guard deleted; `server.py:861-885` `_forget_client` drops `_client_topics` FIRST, which is what makes `self._client_heat[websocket]` at `:926` safe without a guard. Pinned `test_heat_stream.py:165-180`. |
| N8 | the deploy builds from the shared working tree, not from a fixed revision | **CARRIED, still true** | log `:1020` turns it into a deploy-time precondition. It is a live constraint on the deploy, answered in slice 2. |
| N9 | `heatMailbox.test.ts`'s manager arm uses one product, so a wrong-key mutant dies on a constant | **closed** | `frontend/src/features/heatmap/heatMailbox.test.ts:179` `keys each frame by the connection it arrived on, not by a shared id`. |
| codex-1 BLOCKER | the production browser has no heat subscriber and no consumer | **closed** | the whole frontend half of this fix set: `topics.ts:69-100`, `heatMailboxes.ts`, `WebSocketDataSource.ts:28,47`, `providers.tsx:67,98,100`, `ProductProvider.tsx:38,68,73`. |
| codex-1 MAJOR | BENCH 3 unbuilt and unrun, and it is the acceptance gate | **NOT closed - deferred behind the deploy** | same as M2. FINAL-O1. |
| codex-1 MINOR 1 | a queued frame is delivered after HEAT_COLUMN is unsubscribed | **closed** | `server.py:1361-1380` drops the pending heat slot on a subscribe that no longer names HEAT_COLUMN, after validation. Pinned `test_heat_stream.py:357,381,403` (all three arms: drop, keep, rejected-subscribe). |
| codex-1 MINOR 2 | the sample interval is unvalidated | **closed** | same as N1/N2. |
| F1 | the B2 gate carries `BboDivergenceMonitor`'s dwell across an unobserved gap | **closed** | `sampler.py:323-324` polls `_extra_flags()` on the skipped slot and discards the answer. Pinned `test_sampler.py:1090`. |
| F2 | `.env.prod` cannot express a one-product rollout | **closed** | `docker-compose.yml` NQ block declares `HEATMAP_LIVE_ENABLED: "true"` and `HEATMAP_SAMPLE_INTERVAL_MS: "50"` per service. Pinned `tests/test_compose_rollout_flags.py`. |
| F3 | the N1/N2 guard converts a config typo into an unrecoverable boot crash on every product | **closed** | `main.py:2085-2097` try/except returning None. Pinned `test_store_wiring.py:439,471,492`. |
| F4 | `broadcast_heat_column`'s docstring asserts the model B2/M6 refuted | **closed** | `server.py:1136-1144` rewritten and names the correction explicitly. |
| F5 | two `emit is not None` guards inside `_accumulate` can never be false | **closed** | `_accumulate` (`sampler.py:461-530`) calls `emit(...)` unconditionally at `:492` and `:515`; the single live guard is at the call site, `:222`. |
| F6 | N4's containment has no ceiling, no re-log, no counter, and it removed A-D32's shutdown report | **closed** | `sampler.py:159` `self.failed_slots`, `:165` `_RELOG_EVERY_SLOTS = 1200`, `:345` the re-log bound, `:356-371` the `finally` shutdown report. Pinned `test_sampler.py:1323,1345,1374`. |
| codex-2 BLOCKER 1 | the production browser still cannot create a heat subscriber or consume a frame | **closed** | as codex-1 BLOCKER. |
| codex-2 MAJOR 1 | a transient store-callback failure silently corrupts every coarser tier containing that slot | **closed** | `sampler.py:478-530` per-tier try/except, first failure re-raised so N4 still logs and counts. Pinned `test_sampler.py:1605,1669`. |
| codex-2 MAJOR 2 | the live-subscriber guard is correct but unpinned against being captured once | **closed** | `test_sampler.py:1000` (`test_run_still_samples_once_a_subscriber_arrives`) and `:1017` (`..._resumes_on_the_shared_grid`), plus `test_store_wiring.py:583` `assert gate.__func__ is type(ws_server).has_heat_subscribers`. |

**Closure audit result: 25 of 28 closed in code. Three are not closed, and all three are recorded
as deliberate:** M2 / codex-1 MAJOR (BENCH 3 unbuilt, moved behind the deploy), N5 (3.7% slot miss,
folded into BENCH 3), N8 (the build reads the working tree, turned into a deploy precondition).
None of the 25 "closed" claims in the log was found to be false against the code.

---

## Findings

(slice 2 onward)

## Refuted candidates

| id | candidate | why it is refuted |
|---|---|---|
| R1 | An unauthenticated / login-only socket could arm the 20 Hz book walk permanently: `_handle_subscribe` writes `_client_topics[ws]` (`server.py:1361`) and the login-only branch (`:581-594`) never calls `_forget_client`, so a leaked topic set carrying HEAT_COLUMN would make `has_heat_subscribers()` True forever with no client to deliver to. | Refuted at `server.py:1291`: `subscribe` is refused with `unauthorized` before reaching `_handle_subscribe`, and `_handle_login` (`:1397-1415`) issues a token WITHOUT setting `booksmart_authenticated`, so a login-only connection can never promote itself in place. The flag is set at handshake (`:1246-1259`) only. |
| R2 | `stop()` clears `_client_heat` (`server.py:550`) BEFORE `_client_topics` (`:554`), the opposite order to `_forget_client`, so it reopens the N7 window: `has_heat_subscribers` True with the mailbox already gone, and `self._client_heat[websocket]` at `:926` raises KeyError. | Refuted: `:542` clears `self._clients` first, so `broadcast_heat_column`'s fan-out loop (`:1151`) iterates an empty tuple; and `:548-554` contain no `await`, so no other coroutine can observe the intermediate state. |

## Open questions

(slice 2 onward)

---

## Slice 2 - the deploy-order answer

Read against `scripts/deploy.ps1` at `8f427223` (the script is not in the fix set; it is the
instrument that executes it). Every claim below carries the command that produced it.

### 2a. The brief's premise is wrong: this is not "Python image first, frontend second"

There is no separable two-step. `deploy.ps1` is one script and the real order is:

| # | step | line | what is live after it |
|---|---|---|---|
| 1 | `Show-DeployNotes BEFORE`, `Assert-CaddyDomain`, `Assert-ProdAIRoute`, `Assert-Docker` | `:453-456` | nothing changed |
| 2 | dirty-tree gate on `git status --porcelain --untracked-files=no` | `:466-472` | nothing changed |
| 3 | snapshot `:rollback` from the RUNNING containers | `:486-501` | nothing changed |
| 4 | **`Build-Spa`: `npm ci` + `vite build --outDir dist.next`** | `:506` / `:311-347` | nothing changed. New SPA sits in `frontend/dist.next`, which caddy does not mount |
| 5 | `docker compose build` (Python image + bridge + watchdog) | `:508` | nothing changed. `:latest` has moved per repo but no container was recreated |
| 6 | tag `:$imageTag` | `:517-522` | nothing changed |
| 7 | `Ensure-DeployInfrastructure` then `up -d timescaledb nats` plus `pg_isready` | `:539` / `:251-260` | infra only; see 2c |
| 8 | `alembic current` (informational), 0017 drop gate, **`alembic upgrade head` from the freshly built image** | `:546-573` | **DB schema moved. Irreversible.** App still on the OLD image |
| 9 | **`Swap-SpaDist`**: `dist` to `dist.rollback`, `dist.next` to `dist` | `:582` / `:349-379` | **new SPA is at the live mount path.** Caddy still holds the old inode, so it still SERVES the old SPA |
| 10 | `docker compose up -d` (all services) | `:584` | **new Python image live on GC, ES, NQ, watchdog, bridge** |
| 11 | `Recreate-Caddy` (`up -d --force-recreate caddy`) | `:590` / `:400-406` | **new SPA live at the public TLS edge** |
| 12 | health gate ~85 s, stack-wide auto-rollback | `:592-664` | reverts images AND SPA together on a crash-loop |
| 13 | caddy edge check, ingest-loss advisory, `AFTER` notes | `:666-720` | advisory only |

**So the backend goes live BEFORE the frontend** (step 10 before step 11), which is the safe
direction for this particular change: a new server serving an old SPA simply never sees a
`HEAT_COLUMN` subscribe. The reverse ordering, an old server receiving one, does not occur on the
success path. The SPA build is nevertheless FIRST (step 4), which is what makes a frontend compile
error abort before any container is touched.

### 2b. What each partial or failed step leaves live

Measured by reading each exit path rather than by trusting the comments.

| fails at | live afterwards | recoverable how |
|---|---|---|
| 1-3 preflight, dirty gate | untouched | re-run |
| 4 `Build-Spa` (`npm ci` or `tsc -b` or `vite build`) | untouched. `dist.next` removed at `:320` on the next attempt | re-run. **Fails safe, and this is the gate that catches the other session's frontend edits** |
| 5 `compose build` | untouched, `:rollback` intact (`:509-512`) | re-run |
| 7 infra / `pg_isready` timeout | timescaledb+nats may have been recreated; app untouched | re-run |
| 8 `alembic upgrade head` | **DB at head or PART-WAY**, app still on the OLD image | not automatic. A non-additive migration here is the one unrecoverable step in the script |
| 9 `Swap-SpaDist` mid-rename | `dist` may be GONE (moved to `dist.rollback`, second move failed). Explicitly caught at `:370-376` | `deploy.ps1 -Rollback` |
| **10 `up -d`** | **new SPA at `frontend/dist`, caddy NOT yet recreated, backend in an unknown mixed state** | `-Rollback`. See FINAL-O3 |
| 11 `Recreate-Caddy` | warning only (`:403-405`); caddy keeps serving the OLD SPA against the NEW backend | manual `docker restart booksmart-caddy-1` |
| 12 health gate | auto-rollback retags all five repos, `Restore-SpaDist`, `up -d`, `Recreate-Caddy`, then RE-WATCHES for 45 s (`:648-657`). Images roll back; **the DB does not** | mostly automatic |

The auto-rollback at step 12 is stack-wide by design (`:32-40`): an NQ-only crash-loop reverts GC and
ES too. For this fix set that is the correct default and worth stating, because NQ is the only armed
product: **an NQ heat regression reverts all three products.**

### 2c. `.env.prod` is NOT staged, and that was measured rather than assumed

D305's delayed-action trap is the one hazard that would make this recreate detonate an edit nobody in
this session made. It does not apply. Cheap discriminator first, per D340:

```
$ stat -c '%y' .env.prod
2026-08-20 14:09:59.895892600 +0200      (= 2026-08-20T12:09:59Z)

$ docker inspect <c> --format '{{.Created}}'
booksmart-booksmart-1       2026-08-21T07:28:57.998992638Z
booksmart-booksmart-es-1    2026-08-21T07:28:57.996148868Z
booksmart-booksmart-nq-1    2026-08-21T07:28:57.969024323Z
booksmart-rithmic-bridge-1  2026-08-21T07:28:56.743613526Z
booksmart-watchdog-1        2026-08-21T07:28:56.793378642Z
booksmart-caddy-1           2026-08-21T07:29:22.648022716Z
```

Every container that declares `env_file` was created about 19 hours AFTER the last write to
`.env.prod`, so each already booted on the file as it now stands and nothing is pending. No diff was
run and no value was printed.

`nats` (2026-08-12) and `timescaledb` (2026-08-14) DO predate the file and are the two containers
step 7 touches - but `grep -n "env_file" docker-compose.yml` returns them not at all (`:4`, `:88`,
`:140`, `:214`, `:253` only), so neither can pick anything up from it. **Clear in both directions.**

### 2d. N8, concretely: what "the build reads the working tree" costs today

Two independent reads of the tree, and they are gated differently.

**Read 1, the Python image.** `docker compose build` uses the repo root as build context.
`Dockerfile:11-27` copies `pyproject.toml`, `src/`, `alembic/`, `alembic.ini`, `skills/`, `config/`
and `scripts/`. `.dockerignore` excludes `docs`, `tests`, `.git`, `node_modules`, `client`, and all
`.env*` variants. So `docs/` and `tasks/` edits cannot reach the image.

**Read 2, the SPA.** `Build-Spa` runs `npm ci` then `vite build` in `frontend/`, and
`package.json:8` is `"build": "tsc -b && vite build"`. `tsconfig.app.json` ends `"include": ["src"]`,
so **`tsc -b` type-checks every `*.test.ts(x)` under `frontend/src` as well as production code.**
That is the sharp edge of N8 on the frontend half: another session's in-flight test file cannot
change the shipped bundle (vite builds the import graph from `index.html`, and test files are not in
it), but it CAN abort the whole deploy at step 4.

Measured now, in the main tree, which is the tree the deploy would build from:

```
$ git status --porcelain -- src frontend/src alembic config skills scripts Dockerfile pyproject.toml alembic.ini
 M frontend/src/features/options/optionsHistory.test.tsx
 M frontend/src/features/orderflow/lastSession.test.ts
?? frontend/src/test/must.ts

$ cd frontend && npm run typecheck        # tsc -b --noEmit
EXIT=0
```

So D363's widened precondition is **not clean**, but all three paths are test paths, which N8's own
rule ("any non-test path stops the deploy") lets through; `frontend/src/test/must.ts` is imported by
exactly those two test files and by nothing else (`grep -rn "test/must" frontend/src` returns 2, both
`*.test.*`). And the tree type-checks at exit 0, so step 4 would pass. **N8 is satisfied right now**,
by measurement rather than by reading the log.

**But the ordinary dirty-tree gate is NOT satisfied, and it is a different gate:**

```
$ git status --porcelain --untracked-files=no
 M docs/documentation/developer-manual/dm-18-prompt-builder.md
 M docs/prompt-pack.md
 M docs/risk-manual/PLAN.md
 M docs/trader-manual/PLAN-v2-restructure.md
 M docs/trader-manual/RESUME-STATE.md
 M frontend/src/features/options/optionsHistory.test.tsx
 M frontend/src/features/orderflow/lastSession.test.ts
 M tasks/book-persistence-plan.md
 M tasks/mech-input-path-diagnosis-2026-08-11.md
```

Nine tracked files are modified, so `deploy.ps1:466-472` **exits 1 and refuses to deploy** unless
`-Force` is passed. Seven of the nine are `docs/` and `tasks/` and cannot reach either artifact. See
FINAL-O4.

### Slice 2 findings (2e)

**FINAL-O2 [major] `docker-compose.yml:190` (commit `8f7f6604`): the heatmap compose commit also
flips an unrelated production lever on the same product, and its message does not say so.**

`git show 8f7f6604` is titled *"feat(compose): stage the live column tail on NQ"*, 22 insertions and
**1 deletion**. That one deletion is not a heatmap line:

```
-      BOOK_RESEED_ENABLED: "false"
+      BOOK_RESEED_ENABLED: "true"
```

The commit body is five paragraphs, all of them about `HEATMAP_LIVE_ENABLED`,
`HEATMAP_SAMPLE_INTERVAL_MS` and D345. It mentions `BOOK_RESEED_ENABLED` nowhere.
`git log -S'BOOK_RESEED_ENABLED: "true"' 0f1ae357..2f44f7e6 -- docker-compose.yml` returns exactly
this commit, so it is not the other session's and it is not out of scope: it is inside the fix set,
in one of the fix set's own 15 paths.

Why it matters, in descending order of consequence:

1. **The revert is booby-trapped.** If the heat rollout has to be backed out, `git revert 8f7f6604`
   is the obvious move and it silently disarms another workstream's step 13 arm 2 (D354, D359).
   Hand-editing only the heat lines does the opposite and leaves it armed. Neither outcome is
   signposted anywhere a person doing an incident rollback would look.
2. **NQ gets two new variables in one recreate.** After this deploy NQ carries both a 20 Hz book
   walk and an armed re-seed lever. Any NQ-side anomaly then has two candidate causes, and the
   health gate's auto-rollback is stack-wide, so it condemns GC and ES too.
3. **The one new test on this file was written not to see it.** `tests/test_compose_rollout_flags.py`
   says so in its own docstring at `:24-26`: *"It deliberately does NOT pin the VALUES."* D359 states
   the same conclusion from the other side - *"the flip edits no test"*. So the fix set's own compose
   guard is structurally blind to this class of change.

**Refutation attempted and it only reduces the severity, it does not remove the finding.** Arming NQ
is sanctioned: D359 rules step 13 arm 2 to be exactly this edit plus a recreate, and GC has run
armed since 08-18. And the deploy itself will not fire the lever, which I checked rather than
assumed: `src/booksmart/feeds/book_reseed.py:12-21` records that a GRACEFUL stop publishes an
unsubscribe, so the next boot's subscribe is a first subscription Rithmic owes an image to, the book
seeds on its own, and `ensure_book_seeded` takes the skip branch. `up -d` is graceful. So the deploy
is benign and the lever acts only on the next SIGKILL, OOM, or hard crash of NQ. **Major, not
blocker.** The defect is that a gate authorising a production action is being asked to authorise one
more thing than the commit record discloses.

**FINAL-O3 [minor, PRE-EXISTING in `deploy.ps1`, not introduced here] `scripts/deploy.ps1:584-588`:
a failed `up -d` leaves the NEW SPA sitting at the live mount path with no `Restore-SpaDist`.**

```powershell
docker compose $ComposeFiles --env-file $EnvFile -p $Project up -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: up -d failed. Restore last stable with: .\scripts\deploy.ps1 -Rollback"
    exit 1
}
```

Every other failure path either has not swapped yet or restores. This one has swapped (step 9) and
exits without restoring. Caddy has not been recreated, so nothing is served differently *yet* - the
container still holds the pre-rename inode. But the new bundle is now at `frontend/dist`, armed to
go live on any caddy restart, and one runs unattended on this host: `scripts/docker_autoheal.ps1:406-412`
issues `docker restart booksmart-caddy-1` on its wedge-recovery path. So the window between a failed
`up -d` and an operator running `-Rollback` can publish the new SPA against a backend that is
whatever the failed `up -d` left behind.

Minor rather than major for two reasons: the autoheal restart is conditional on a wedge plus a failed
HTTP probe rather than unconditional on its 5-minute tick, and the new SPA degrades gracefully
against an old server on this particular change (see slice 3). It is reported because this is the
first deploy in which the two artifacts are coupled by a protocol topic, so the failure mode acquires
a consequence it did not previously have. One line, `Restore-SpaDist`, before the `exit 1` closes it.

**FINAL-O4 [minor] `scripts/deploy.ps1:466-472`: the dirty-tree gate cannot distinguish a
documentation edit from a source edit, so it fires today on seven `docs/`+`tasks/` files and the
remedy it names is `-Force`.**

`git status --porcelain --untracked-files=no` is whole-tree. `.dockerignore` excludes `docs` and
`tests` from the image, and the SPA is built from `frontend/` alone, so seven of the nine currently
dirty files provably cannot reach either artifact. The deploy nonetheless exits 1. The gate's own
message offers `-Force`, which does not narrow the check - it removes it, and additionally re-tags
the image `:$sha-dirty` so it corresponds to no commit at all (`:474-483`).

This is not a defect in this fix set, and it is worth a line only because of where it lands: the
operator about to run this deploy will hit the refusal, and the path of least resistance out of it is
the flag that switches off the one mechanism standing between this build and another session's
in-flight `src/`. The safe route is to commit or stash the seven documentation files (they belong to
the other session, so `git commit -- <paths>` per this repo's shared-tree rule), re-run the widened
D363 precondition, and deploy WITHOUT `-Force`.

### 2f. Slice 2 verdict on the deploy

**The order is safe as the script defines it, and the script's own ordering must not be taken apart.**
Backend precedes frontend, the SPA build precedes every container action, the migration runs from the
freshly built image while the old one is still serving, and the swap is atomic with a retained
rollback. The two irreversible actions are `alembic upgrade head` (step 8) and nothing else; the
image and the SPA both roll back.

**Preconditions that are actually open right now**, in the order they bite:

1. The tree is dirty on nine tracked files, so the deploy refuses. Clear them without `-Force`
   (FINAL-O4).
2. Decide FINAL-O2 before running, not after: either split `BOOK_RESEED_ENABLED` out so the heat
   rollout can be reverted alone, or record in `docs/deploy-notes.md` that this deploy also arms NQ's
   re-seed lever and that a revert of `8f7f6604` disarms it.
3. Re-run the widened D363 precondition **in the same turn as the build**, not before it; it passes
   at this instant and the tree is shared.

---

## Slice 3 - the frontend consumer, the half no leg has seen

All line numbers are against the pinned worktree at `2f44f7e6`. Five files are in scope
(`topics.ts`, `heatMailboxes.ts`, `WebSocketDataSource.ts`, `providers.tsx`, `ProductProvider.tsx`)
plus the three unchanged files they reach (`heatMailbox.ts`, `bkh2.ts`, `ConnectionManager.ts`) and
the server's `_handle_subscribe`.

**Eight candidates were raised. Two survived. Six were refuted and are in the table at the end.**

### 3a. Is the `?heat=1` opt-in correct in both directions? Yes.

`topics.ts:84-86` is `new URLSearchParams(search).get('heat') === '1'`, strict. So `?heat=0`,
`?heat=true`, `?heat`, `?HEAT=1` and an absent parameter are all false, which
`topics.test.ts:29-46` pins in four arms. `HEAT_TOPIC` is added by exactly one expression,
`topics.ts:99`, reachable only through `activeProductTopics(..., { heat: true })`. `BASE_TOPICS`,
every `SECTION_TOPICS` entry, `WATCHLIST_TOPICS` and `PEEK_TOPICS` carry it nowhere. A full sweep
(`grep -rn "liveHeatRequested\|HEAT_TOPIC\|activeProductTopics\|heatMailboxes" frontend/src`) returns
exactly two production call sites, `providers.tsx:110` and `ProductProvider.tsx:68`, and no other
module in the tree names the topic. **The off-by-default half holds.**

Turning it OFF also works, which is the half that is easy to miss: `heat` is in the
`ProductProvider` effect's dependency array (`:73`), so navigating from `/nq/chart?heat=1` to a URL
without the parameter re-runs the effect and `replaceTopics` REPLACES the set without the topic,
which stops the server's book walk. It is not one-way.

### 3b. Are topics scoped to the active product? On the route effect yes; on the BOOT connection no

This is FINAL-O5 and it is the one finding in this slice that is a code defect. It is measured
rather than reasoned.

`providers.tsx:110-113` opens the boot connection against a constant:

```tsx
const DEFAULT_PRODUCT: ProductId = 'gc';        // providers.tsx:22
...
const bootTopics = activeProductTopics(bootSectionRef.current, { heat: bootHeatRef.current });
void source.replaceTopics(DEFAULT_PRODUCT, bootTopics).catch(tolerateTopicError);
```

`bootHeatRef` is read from the ROUTE (`liveHeatRequested(useLocation().search)`, `:67`) but the
product it is applied to is the constant `'gc'`, not the routed product. So a route naming NQ still
asks GC for the column.

**Measured, with a probe test written against the shipped code in the pinned worktree**
(`frontend/src/features/heatmap/zzProbeBootHeat.test.tsx`, deleted after the run). It renders
`AppRoutes` at `/nq/chart?heat=1` and records every `replaceTopics` call:

```
PROBE_CALLS [{"i":0,"product":"gc","heat":true,"n":18},
             {"i":1,"product":"nq","heat":true,"n":18},
             {"i":2,"product":"gc","heat":false,"n":1},
             {"i":3,"product":"es","heat":false,"n":3}]
PROBE_SUMMARY gcHeatCalls=1 nqHeatCalls=1
AssertionError: expected 1 to be +0        <- expect(gcHeat.length).toBe(0)
```

Call 0 is the boot connection asking GC for 18 topics including `HEAT_COLUMN`. Call 2 is
`ProductProvider` correcting it to `WATCHLIST_TOPICS` (one topic, `PRICE_TICK`). Calls 1 and 3 are
correct.

**This contradicts D362's own third design call**, quoted from `docs/work-inventory.md:395`:
*"Third, the ACTIVE product only. A watchlist connection renders one price and a peek connection
renders a peer's summary; carrying the topic on either would arm a second and third sampler for
surfaces that cannot show a column."* On `/nq/chart?heat=1` the boot call carries it on precisely a
watchlist connection.

**Why it is MINOR today and not major**, established rather than assumed:

- GC is not armed. `docker-compose.yml:46` has `HEATMAP_STORE_ENABLED: "false"` and declares no
  `HEATMAP_LIVE_ENABLED`; `config.py:568,578` default both to `False`; `main.py:2052-2053` is
  `if heatmap_writer is None and not live_enabled: return None`. So GC starts no `ColumnSampler` at
  all and a heat subscription on it costs nothing.
- The correction always lands before the socket does. `ManagedConnection.replaceTopics`
  (`ConnectionManager.ts:210-221`) returns early when `snapshot.state !== 'connected'`, writing
  `desiredTopics` locally; the subscribe is not sent until `:126` on connect. Call 0 and call 2 are
  both local writes in the same render pass, so the set that reaches the wire is call 2's.

**Why it is still a finding.** Three reasons, in order:

1. **The rule it breaks is the one that prices the whole feature.** Asking is what makes a product
   walk its book 20 times a second. The moment a second product is armed - which is the next step of
   this very rollout - loading the OTHER product's page with `?heat=1` arms both.
2. **The window is not provably zero, only very small.** A passive effect that calls `setDs` is
   flushed in React's scheduler, and the worker's `connected` message is a separate macrotask, so
   an interleaving is possible in principle. It needs a socket handshake to complete faster than one
   React scheduler tick, which no real server will, but the guarantee is timing rather than
   structure.
3. **The test written to pin this rule cannot fail on it.** `liveHeatWiring.test.tsx:129-140` is
   named *"does not ask for it on a watchlist connection"* and routes to `/gc/chart?heat=1`, where
   `DEFAULT_PRODUCT` and the routed product are the same string, so its
   `expect(others).not.toContain('HEAT_COLUMN')` is vacuous for the only routes that violate the
   rule. Changing that one route literal to `/nq/chart?heat=1` turns the existing assertion red,
   which is exactly what the probe above did.

**Suggested fix.** Give `DataSourceProvider` the routed product the same way it already takes the
routed section - `isProductId(params.product) && isProductEnabled(params.product) ? params.product :
'gc'`, captured in a ref beside `bootSectionRef` - or, smaller and equally sufficient, pass
`{ heat: false }` on the boot call and let `ProductProvider` be the only thing that ever asks for the
column. The second is one word and removes the two-answers-to-one-question shape that
`topics.ts:88-93` says the function exists to prevent. Then re-point
`liveHeatWiring.test.tsx:134` at `/nq/chart?heat=1`.

### 3c. Can the mailbox registry grow without bound, leak across a product switch, or survive a reconnect wrongly? No, no, and it survives correctly

Refuted in all three directions; see R4, R5, and R6 in the table. The short of it: `HeatMailbox` is
capacity 4 newest-wins (`heatMailbox.ts:20,42-44`), `HeatMailboxes.byProduct` is keyed by a
three-member `ProductId` union so it has three reachable keys, and the ceiling for the whole registry
is 3 x 4 x (2048 x 2 bytes) = about 48 KB. `decodeBkh2` copies into a freshly allocated
`Uint16Array` (`bkh2.ts:98`), so a held column is not a view onto the transferred buffer.
`ConnectionManager.ts:211` writes `desiredTopics` before sending and `:126` re-issues the stored set
on every reconnect, so `?heat=1` survives a drop.

One deliberate design point worth recording because it looks like a leak and is not:
`HeatMailboxes.rejected` (`heatMailboxes.ts:32`) is never reset, including by `clear()`. That is the
opus-F6 containment shape restated on the browser side, and `heatMailboxes.ts:14-18` says so.

### 3d. What happens against an older server that rejects the topic? It degrades, and the degrade is documented

Refuted as a break; see R8. `server.py:1337-1359` rejects the WHOLE subscribe on any unknown topic
and leaves the existing set untouched, which its own docstring states. On a fresh connection there is
no existing set, so `_client_topics` has no entry for that socket, and `_topics_allow` returns True
when `topics is None` (`:890-892`) - the all-topics fallback that `subscribeSafety.ts:9-13` already
documents for `KILLZONE_UPDATE`. `tolerateTopicError` (`:22`) swallows `RpcServerError` for
`subscribe`. So a new SPA against an old server keeps working on the unfiltered firehose and gets no
heat, which is the correct degrade.

It is also barely reachable: the topic is only ever requested when a human types `?heat=1`, and no
route, link or headless script does (`grep -rln "heat=1" frontend/scripts` returns nothing). **This
is what makes FINAL-O3's mixed-version window benign**, and it is the answer slice 2 deferred here.

### Slice 3 findings (3e)

**FINAL-O5 [minor] `frontend/src/app/providers.tsx:113`: the boot connection asks
`DEFAULT_PRODUCT` for `HEAT_COLUMN`, not the routed product.** Full write-up and measurement at 3b.
Wrong by D362's own third design call; costs nothing today because GC starts no sampler and
`ProductProvider` corrects the set before it reaches the wire; becomes real the moment a second
product is armed. The test that names the rule routes only to `/gc/...` and cannot fail on it.

**FINAL-O6 [minor] `frontend/src/features/heatmap/liveHeatWiring.test.tsx:151-161`: the plan names
this test as the instrument for two acceptance conditions it does not check.**

`docs/heatmap-poc-plan.md:2677-2679` sets the Phase 2 verification as *"frames arriving at ~20 Hz,
decoding through `decodeBkh2` without throwing, with `header.tier == 0` and `epoch_ms` advancing
50 ms per frame"*, and `:2694-2697` then says that because the console cannot see the decode,
*"the instrument for those is the integration test committed in this phase"*.

The test drives ONE frame with `epoch_ms = 1_234` and asserts
`heatMailboxes.drain('gc').map((column) => column.ts)` equals `[1_234]`. It never reads
`header.tier`, and with one frame there is no 50 ms step to observe.
`grep -rn "tier" frontend/src/features/heatmap/*.test.*` shows `tier` asserted only in
`bkh2.test.ts` (the codec in isolation, at values 0 and 3) and `fetchHeatmapHistory.test.ts` (the
history request), neither of which is on the live path.

So both live-acceptance conditions are pinned nowhere: unobservable in the browser by the plan's own
admission, and absent from the test the plan delegates them to. `drain()` returns
`{ ts, header, dense }`, so `expect(columns[0].header.tier).toBe(0)` is reachable, and driving a
second frame at `1_284` closes the step. **Two assertions.** Minor rather than major because nothing
production-facing is wrong - what is wrong is that the phase cannot demonstrate its own exit
criterion, which is what this deploy is for.

### Slice 3 refuted candidates

Kept in full with the reason, per the gate contract. R3 to R8: six raised, six refuted, and three of
them were refuted by the code doing the right thing for a reason I had not expected.

| id | candidate | why it is refuted |
|---|---|---|
| R3 | The phase's exit criterion has no operator-reachable observation point: `heatMailboxes` is a module singleton (`heatMailboxes.ts:73`), is attached to `window` nowhere (`grep -rn "__booksmart\|window\.booksmart" frontend/src` returns 0), logs nothing on success, and in a vite production build module scope is unreachable from the console. So "verify a decoded column in the browser" would again pass by observing nothing, which is the exact failure D357 says it fixed. | Refuted as a FINDING, because the plan already knows and has ruled on it. `docs/heatmap-poc-plan.md:2688-2700` states it in terms: *"the console cannot see the decode either, which halves this read"*, names DevTools Network binary frames as what the browser CAN show, and rejects a `window` hook explicitly (*"a one-line `import.meta.env.DEV` hook is false in the deployed build"* and *"an unconditional one adds a global to production for a POC read"*). It is a recorded decision, not a gap. What survives of it is narrower and is filed as FINAL-O6: the test the plan delegates the other half to does not perform it. |
| R4 | `heatMailboxes` is a module singleton filled at 20 Hz and drained by nothing until Phase 3, so a tab left open on `?heat=1` grows without bound, and `byProduct` accumulates an entry per product ever seen. | Refuted twice over. `heatMailbox.ts:20` is `HEAT_MAILBOX_CAPACITY = 4` and `:42-44` slices to the newest four on every accept, so a mailbox holds four columns whether or not anything drains. `byProduct` is `Map<ProductId, HeatMailbox>` and `ProductId` is a three-member union (`registry.ts:6-11`), so it has three reachable keys. Ceiling for the whole registry is 3 x 4 x 4,096 bytes = about 48 KB, and `providers.tsx:100` clears it on teardown. |
| R5 | A held column is a view onto the ArrayBuffer the worker transferred. `protocol.ts:255` hands over `decoded.buffer` zero-copy on the whole-buffer path, and if the socket reader reuses that buffer, all four held columns would silently show the newest data. | Refuted: `decodeBkh2` does not retain the input. `bkh2.ts:98` allocates `const dense = new Uint16Array(header.row_count * 2)` and `:114` copies each level into it; the header is read field by field into a plain object at `:73-86`. Nothing in `DecodedColumn` references `frame.buffer`. The transfer is also genuinely a transfer (`transfer: [frame]`, `protocol.ts:256`), so the worker's reference is detached and there is no writer left. |
| R6 | `?heat=1` is lost silently on a reconnect: `replaceTopics` is driven by a React effect that does not re-run on a socket drop, so after a reconnect the operator's tab looks armed and is not. | Refuted at `ConnectionManager.ts:210-216` and `:126`. `replaceTopics` writes `this.desiredTopics` FIRST, before any connectivity check, and returns optimistically when not connected; the reconnect path is `if (this.desiredTopics.length > 0) this.sendSubscribe(this.desiredTopics)`. So the desired set is re-asserted on every reconnect without the effect re-running, which is what `subscribeSafety.ts:14-15` claims and, unusually, is true. |
| R7 | The boot subscribe and `ProductProvider`'s corrective subscribe race, so on a fast connect the wrong product could be left permanently armed with `HEAT_COLUMN`. | Refuted structurally, not by timing. `providers.tsx:150` is `if (!ds) return <div className="ds-boot" aria-hidden="true" />;`, so `ProductProvider` is not mounted at all until `setDs` has run, which is inside the boot effect AFTER `replaceTopics`. The order is therefore fixed by the component tree rather than by scheduling. Both calls are local `desiredTopics` writes (R6), and the socket cannot be `connected` within the same render pass. The residual timing gap is stated under FINAL-O5 point 2 rather than dropped. |
| R8 | A new SPA against an older server breaks the dashboard: the server rejects the whole `subscribe` on an unknown topic, so the client ends with no topics at all and the board goes dark. | Refuted in both halves. The rejection is whole-request and leaves the previous set untouched (`server.py:1337-1359`, and its docstring says so), but on a fresh connection there IS no previous set, so `_client_topics` holds no entry and `_topics_allow` returns True for `topics is None` (`:890-892`) - the client gets the unfiltered firehose rather than nothing. `tolerateTopicError` (`subscribeSafety.ts:22`) swallows exactly this rejection and `:9-13` documents the fallback. And the path needs a human to type `?heat=1`: no route, link, or headless script uses it. |

---

## Slice 4 - the B1 re-measurement, and what still runs per sample at 20 Hz

The first council's blocker B1 was that `_recompute_scale_ref` appended one entry per SAMPLE, so at
50 ms a 60 s window held 1,200 entries and the periodic `sorted()` stalled the event loop, measured
at heartbeat p99 17.85 ms rising to 334.72 ms. Slice 1 read the mechanism as closed at
`sampler.py:426`. This slice establishes it by measurement rather than by reading, and then prices
what is left.

**Instrument.** Two benchmarks run against the pinned worktree at `2f44f7e6` with `PYTHONPATH=src`,
python 3.12.10, on this host. A real `OrderBook` filled through `replace_mbp_levels`, a real
`ColumnSampler` at `row_count=1024`, a real `BboDivergenceMonitor` with a `drop_counts` callable, and
the sampler warmed with 90 seconds of traffic at the arm's own cadence before anything is timed. No
container was touched and nothing was written into the repo.

### 4a. B1 is closed, and it is closed harder than the plan claims

The claim to test is not "the append moved". It is that the `sorted()` cost no longer depends on the
cadence. Same book, same warm-up in SECONDS, one arm at 1000 ms and one at 50 ms:

| levels | Hz | deque entries | pool size | `sorted()` spike | `scale_ref_recomputes` | `scale_ref` |
|---|---|---|---|---|---|---|
| 20 | 1 | 60 | 1,200 | 77.7 us | 11 | 16 |
| 20 | 20 | 60 | 1,200 | 78.8 us | 11 | 16 |
| 100 | 1 | 60 | 6,000 | 380.6 us | 11 | 16 |
| 100 | 20 | 60 | 6,000 | 459.2 us | 11 | 16 |
| 500 | 1 | 60 | 30,000 | 2,126.7 us | 11 | 16 |
| 500 | 20 | 60 | 30,000 | 2,073.0 us | 11 | 16 |
| 2,000 | 1 | 60 | 61,380 | 5,544.5 us | 11 | 16 |
| 2,000 | 20 | 60 | 61,380 | 4,079.0 us | 11 | 16 |

**Every row pairs.** Entries, pool, recompute count and the resulting `scale_ref` are identical at
1 Hz and 20 Hz; the spike differs only by measurement noise, and at 2,000 levels the 20 Hz arm was
the faster of the two. So the twenty-fold difference the blocker was about is gone, not reduced.
`scale_ref_recomputes == 11` in both arms confirms the `sorted()` fires on the ten-second bucket and
not on the sample.

**The counterfactual, measured on the same books**, because "it is 20x smaller" should be shown
rather than asserted. Building the deque the pre-fix way (one entry per sample, 60 s at 20 Hz =
1,200 entries) and sorting the same pooled sizes:

| levels | shipped pool / sort | pre-fix pool / sort |
|---|---|---|
| 20 | 1,200 / 78.8 us | 24,000 / 1,008.7 us |
| 100 | 6,000 / 459.2 us | 120,000 / 5,982.1 us |
| 500 | 30,000 / 2,073.0 us | 600,000 / 31,294.8 us |
| 2,000 | 61,380 / 4,079.0 us | 2,400,000 / 138,619.3 us |

31 ms and 139 ms of synchronous `sorted()` on the event loop are the right order for a heartbeat p99
that went to 334.72 ms. The mechanism and its magnitude both reproduce.

**One property the plan does not claim and that is worth recording, because it is what makes the
residual safe.** The pool has a hard ceiling that does not depend on the book. The in-band filter at
`sampler.py:429-433` keeps only ticks in `[mid - row_count/2, mid + row_count/2)`, so an entry holds
at most `row_count` sizes and the pool is bounded by `scale_window_seconds * row_count` = 60 x 1,024
= **61,440**. The 2,000-level row measures 61,380, which is that ceiling. A book ten times deeper
would not move it. So the worst case for the spike is about **4 to 5.5 ms, once every 10 s**, at any
book size, and it is a spike rather than a stall.

### What runs per sample at 20 Hz, priced (4b)

Median and worst of 400 timed calls per cell, microseconds:

| levels | `sample()` median | `sample()` max | skipped slot | `_recompute_scale_ref` cheap path | append branch (1/s) |
|---|---|---|---|---|---|
| 20 | 34.8 | 145.0 | 3.5 | 0.30 | 3.0 |
| 100 | 153.3 | 674.7 | 8.9 | 0.30 | 11.4 |
| 500 | 728.9 | 2,487.7 | 37.8 | 0.30 | 49.9 |
| 2,000 | 3,095.8 | 7,391.5 | 151.8 | 0.30 | 228.0 |

Read the columns in this order:

- **`_recompute_scale_ref` on the ordinary slot is 0.30 us and does not move with the book**, which
  is the `epoch_s // 10` compare and nothing else. It is 0.04% of a 500-level sample. B1's residual
  per-sample cost is effectively zero, and the answer to "what is left of B1" is: the once-a-second
  append and the once-per-ten-seconds sort, both priced above.
- **`sample()` is the cost, and it is the book walk.** At 500 levels 728.9 us x 20 Hz = 14.6 ms per
  second, **1.46% of one core**; at 2,000 levels 3.1 ms x 20 = 62 ms/s, **6.2%**. The worst single
  call is 2.5 ms and 7.4 ms respectively, and that is the number the event loop feels, because the
  loop carrying this also carries the NATS consumers, the scheduler, the Telegram sender, and the
  signal path. A 7.4 ms slot is not a stall on the B1 scale, but it is not free either.
- **Nothing NEW runs inside `sample()`.** `git diff 0f1ae357 2f44f7e6 -- src/booksmart/heatmap/
  sampler.py` changes `run()` (the try/except, the streak counter, the `finally` report, the
  `extra_flags` call on the skip path) and `_accumulate` (a per-tier try/except). `sample()` itself
  is untouched between the two revisions. The per-tier `try` is zero-cost in 3.11+ when nothing
  raises, and on NQ `_accumulate` does not run at all.
- **`_accumulate` is skipped on the deployed NQ config**, which matters for reading the plan's
  carried number. `docker-compose.yml:165` is `HEATMAP_STORE_ENABLED: "false"`, so
  `main.py:2052-2053` leaves `heatmap_writer is None`, so `emit is None`, so `sample()` returns
  before `self._accumulate(...)`. The plan measured `_accumulate` at 36.6% of `sample()`, so the
  11.33%-of-a-core figure it carries was taken with the store arm on and **overstates the arm being
  deployed by about a third**. That error is in the safe direction and is not a defect; it is stated
  here so nobody reconciles a live reading against it and goes hunting the difference.

### The skipped-slot path is O(levels), not O(1), and the comment says otherwise (4c)

This is FINAL-O9 and it is the only thing in this slice that is wrong in code rather than in a
document.

`sampler.py:108-112` prices the F1 fix as *"Cost is two BBO reads and a counter compare, against the
O(levels) book walk B2 is saving"*. Two BBO reads reads as constant. It is not:

| levels | `get_bbo()` | `best_bid_ask()` | `monitor.check()` | `get_resting_levels()` |
|---|---|---|---|---|
| 20 | 0.10 us | 2.00 us | 3.10 us | 3.00 us |
| 100 | 0.10 us | 6.40 us | 7.20 us | 13.20 us |
| 500 | 0.10 us | 27.60 us | 28.80 us | 108.30 us |
| 2,000 | 0.20 us | 141.60 us | 140.20 us | 456.90 us |

`get_bbo()` is the O(1) one, a stored attribute (`order_book.py:394-395`). `best_bid_ask()` is
`max(...)` then `min(...)` over `self._levels` (`order_book.py:405-406`), so it is **two full passes
over the whole book**, and `monitor.check()` tracks it exactly. The skipped-slot column in 4b is the
same shape: 3.5, 8.9, 37.8, 151.8 - linear in levels, not constant.

**B2 is still right and still a large win**: 37.8 us against 728.9 us at 500 levels is a 95% saving,
and the fix should stay exactly as it is. What is wrong is the price on the label, and the label is
what the next reader will use to decide whether the gate can be moved or removed. The concrete cost
the sentence hides: on a product with `HEATMAP_LIVE_ENABLED` on and **nobody connected**, the
process still spends 20 x 151.8 us = 3.0 ms per second at 2,000 levels walking the book to feed a
divergence monitor whose answer is discarded. That is 0.3% of a core, permanently, for a surface
nobody is watching. It is a defensible trade and F1 argues it well; it is not "two BBO reads".

### 4d. A dead pass in the branch B1 was rewritten to make cheap

FINAL-O8. `sampler.py:426-433`:

```python
if not self._scale_samples or self._scale_samples[-1][0] != epoch_s:
    sizes = [size for size in keyed.values() if size > 0]
    if mid_tick is not None:
        base = mid_tick - self._row_count // 2
        sizes = [ ... in-band comprehension ... ]
```

When `mid_tick is not None`, which is the normal case on a live book, the first comprehension is
built in full and thrown away. Measured as part of the append column: 49.9 us at 500 levels and
228.0 us at 2,000, of which roughly half is the discarded pass. Once per second, so about 0.005% of
a core - genuinely small. It is reported because it sits in the exact branch this fix set rewrote to
be cheap, an `if/else` removes it, and a reviewer who lets a wasted O(n) pass through in that branch
has no principled place to stop.

### 4e. The plan's CPU number is stated against a budget that does not exist

FINAL-O7. `docs/heatmap-poc-plan.md:2763-2765` reads:

> After the fix the 50 ms arm still costs **11.33% of a core against 1.05% at 1 Hz**. That is the
> intrinsic 20x cadence cost this plan does budget at `:2500-2502`; what B1 changed is the stall,
> not the cost. If S3 has a CPU bound, it is that number the bound has to be set against.

`:2500-2502` is the tail of **phase 2.3's verify block** - the mutation list ending *"make the
mailbox a FIFO deque and arm 7 dies"*. It is not a budget and there is nothing near it that is.
`grep -n "budget" docs/heatmap-poc-plan.md` returns six lines: `:382` (a gate's spend limit), `:575`
(a pixel budget), `:1692` (a pixel budget), `:2730` (a transport budget), `:3220` (a pixel budget)
and `:2764` itself. `grep -n "% of a core"` returns `:2764` alone. **The plan budgets no CPU
anywhere**, so the sentence appeals to itself.

Why it is worth a finding rather than a typo. The very next clause defers the ceiling to S3 - *"If
S3 has a CPU bound"* - so the citation is the only thing standing in for an accepted bound at the
moment of the deploy. Strip it and the honest statement is: this deploy raises one product's steady
CPU by a measured multiple, against no agreed ceiling, and the phase that would set one has not run.
That is a fine thing to accept deliberately for a POC on one product. It should be accepted
deliberately.

### Slice 4 verdict on B1 (4f)

**B1 is closed.** The append is per second, the deque holds 60 entries at any cadence, the pool is
bounded by `scale_window_seconds * row_count` independently of book depth, the `sorted()` fires 11
times in 90 s at both 1 Hz and 20 Hz, and the residual per-sample cost of the whole mechanism is
0.30 us. Nothing new runs inside `sample()`. Three minors come out of the slice, none of which
blocks the deploy: a mispriced comment (O9), a dead pass (O8), and a plan sentence citing a budget
that is not there (O7).

---

## Slice 5 - the mutation battery

`pin-the-defect` applied to the fix set: a green test only proves the test and the code agree, so
every guard that matters gets a mutation applied, run, and reverted. **Written one row at a time, as
each mutant is killed or survives**, so an interruption leaves the battery readable rather than
empty.

**Baseline, pinned worktree at `2f44f7e6`.** `PYTHONPATH=src python -m pytest tests/heatmap
tests/test_compose_rollout_flags.py -q` gives **146 passed in 7.64s**. The worktree is clean apart
from this leg's own probe file, which is deleted before the leg reports.

A mutant is **KILLED** when a test fails and the failure names the mutated behaviour. A mutant that
**SURVIVES** is the finding: the behaviour it changed is pinned by nothing.

| id | mutation | result |
|---|---|---|
| M1 | `sampler.py:426`, the B1 gate `if not self._scale_samples or self._scale_samples[-1][0] != epoch_s:` becomes `if True:`, which is the exact pre-fix per-sample append | **KILLED.** `tests/heatmap/test_sampler.py::test_scale_window_holds_one_entry_per_second_at_any_cadence[50]` fails; 1 failed, 145 passed. The blocker fix is pinned by a test named after the property, and it is parameterised on cadence so it fails on the 50 ms arm specifically rather than on both. |
| M2 | `docker-compose.yml:190`, NQ `BOOK_RESEED_ENABLED: "true"` becomes `"false"`, which is the exact reversal of the undeclared change in commit `8f7f6604` | **SURVIVES.** 15 passed, 0.36s. And it is definitive rather than a gap in the arm I chose: `grep -rln "BOOK_RESEED" tests/` returns `tests/test_compose_rollout_flags.py` and nothing else, so no test anywhere reads the value. This is FINAL-O2 confirmed by mutation. The test's own docstring at `:24-26` says it deliberately does not pin values, so the survival is by design; what is not by design is that the one flag whose value changed silently in this fix set is inside the set it declines to pin. |
| M3 | `docker-compose.yml:183`, delete `HEATMAP_SAMPLE_INTERVAL_MS: "50"` from NQ, leaving `HEATMAP_LIVE_ENABLED` unpaired | **KILLED.** `test_the_live_tail_and_its_cadence_are_declared_together[booksmart-nq]` fails; 1 failed, 14 passed. The pairing guard is load-bearing and it names the product in the parameter id. |
| M4 | `docker-compose.yml:117`, arm ES as a SECOND live carrier by adding `HEATMAP_LIVE_ENABLED: "true"` and `HEATMAP_SAMPLE_INTERVAL_MS: "50"` to its block | **SURVIVES, and by design.** 15 passed, 0.28s. I raised this as a candidate and then refuted it against the file: `tests/test_compose_rollout_flags.py:84-86` states in a comment *"What is pinned is the PAIRING and the FORMAT, not which products carry it, for the same reason the block above gives: which product is being rolled moves at every step."* The guard that does exist is `test_the_live_tail_is_declared_somewhere`, which is at-least-one and not exactly one. That is the right call for a test that has to survive every step of a rollout. Recorded because the cost is not free: slice 4 measures a second carrier at 1.5 to 6.2% of a core, so the review of the compose diff is the only thing standing between one carrier and two. |
| M5 | `docker-compose.yml:46`, GC `HEATMAP_STORE_ENABLED: "false"` becomes unquoted `false`, which compose reads as a YAML boolean | **KILLED.** `test_staged_flag_is_declared_on_every_product[HEATMAP_STORE_ENABLED-booksmart]` fails; 1 failed, 14 passed. |
| M6 | `docker-compose.yml:183`, cadence `"50"` becomes `"30"`, which does not divide 1000 | **KILLED.** `test_the_declared_cadence_divides_a_second_exactly` fails; 1 failed, 14 passed. This is the compose-side half of the `ColumnSampler.__init__` guard at `sampler.py:117-121`, so the bad value is caught before a container is created rather than at boot. |
| M7 | `docker-compose.yml:182-183`, delete the live tail from NQ entirely, leaving no product carrying it | **KILLED.** `test_the_live_tail_is_declared_somewhere` fails; 1 failed, 14 passed. So the file cannot silently lose the whole rollout, which is the property M4 shows is pinned in place of exactly one. |
| M8 | `sampler.py:205`, the LIVE frame's `tier=0` becomes `tier=1` | **SURVIVES.** `tests/heatmap` 131 passed, 6.83s, nothing failed. This is the mutant FINAL-O6 predicted and it lands on the BACKEND side as well as the frontend one. The tier assertions that do exist are elsewhere and none of them reaches this line: `test_column.py:81,210` encode a frame directly with `tier=0` passed in, `test_column_repository.py:155` reads tier off STORED rows, and `test_sampler.py`'s `_by_tier` filters on the tier ARGUMENT `_accumulate` hands to `emit`, not on the header byte `:205` writes. So `header.tier == 0` on the live wire, which `docs/heatmap-poc-plan.md:2677-2679` names as a Phase 2 acceptance condition, is pinned by no test on either side of the socket. FINAL-O6 is upgraded from *the plan's named instrument does not check it* to *nothing anywhere checks it, and a mutation proves it*. |
| M9 | `sampler.py:324`, delete the `self._extra_flags()` call on the SKIPPED slot, which is the whole of re-review F1 | **KILLED, twice.** `test_the_subscriber_gate_does_not_freeze_the_divergence_monitor` and `test_a_raising_extra_flags_does_not_end_the_run_on_a_skipped_slot` both fail; 2 failed, 129 passed. Two arms for two different properties: that the monitor keeps being polled, and that a raise from it is contained. The second arm exists because the call was deliberately placed INSIDE the try, and it is pinned separately from the first. |
| M10 | `websocket/server.py:1121`, `has_heat_subscribers` returns `True` unconditionally, defeating the B2 per-slot gate | **KILLED, three times.** `test_a_lone_unsubscribed_client_does_not_open_the_gate`, `test_a_departing_client_stops_subscribing_before_it_loses_its_mailbox` and `test_live_emit_is_not_called_with_zero_subscribers` all fail; 3 failed, 401 passed over `tests/heatmap tests/websocket`. The third arm is the one that matters, since it asserts the absence of a call rather than the presence of a value, and the second covers the ordering case a naive gate would miss. B2 is the best-pinned fix in the set. |
| M11 | `sampler.py:343`, delete `self.failed_slots += 1`, which is re-review F6's cumulative counter | **KILLED, twice.** `test_the_failed_slot_count_is_cumulative_and_readable` and `test_a_sampler_that_stops_after_failures_says_so` both fail; 2 failed, 129 passed. The second arm reaches the `finally` shutdown report, so the counter is pinned at both the place it is written and the place it is read. |
| M12 | `sampler.py:165`, `_RELOG_EVERY_SLOTS` 1200 becomes 999999, so a persistent failure logs once and then never again, which is exactly the N4 behaviour F6 was raised against | **KILLED.** `test_a_permanently_failing_slot_re_logs_on_a_bound` fails; 1 failed, 130 passed. Worth noting because the mutation is a value rather than a branch, and a bound asserted only at its own value would have survived a change to 999999 while dying on 1. |
| M13 | `sampler.py:459`, `_live_stamp_ms` floors on 1000 rather than `self._interval_ms`, which is the original 2.4a defect restored | **KILLED, four times.** `test_live_frame_is_stamped_on_the_sample_grid`, `test_run_hands_the_live_frame_to_the_live_callback`, `test_a_subscriber_arriving_mid_run_resumes_on_the_shared_grid` and `test_one_bad_wire_slot_does_not_end_the_column_stream` all fail; 4 failed, 127 passed. |
| M14 | `topics.ts:85`, `get('heat') === '1'` becomes `!== null`, so `?heat=0` and a bare `?heat` arm the column | **KILLED.** `topics.test.ts > the live column opt-in > is off for a value that is not 1` fails; 1 failed, 172 passed. Frontend baseline is 16 files / 173 tests / 12.5s over `src/features/heatmap src/services/ws src/products`. |
| M15 | `topics.ts:99`, the ternary is removed so `activeProductTopics` always appends `HEAT_TOPIC` | **KILLED, three times.** `liveHeatWiring.test.tsx > does not carry it on the same route without the flag` plus two arms of `topics.test.ts`; 3 failed, 170 passed. The off-by-default property is pinned at both the unit and the integration level. |
| M16 | `ProductProvider.tsx:68`, drop `{ heat }` so the ACTIVE product never asks for the column | **KILLED.** `liveHeatWiring.test.tsx > carries HEAT_COLUMN on the active product when the route asks for it` fails; 1 failed, 172 passed. |
| M17 | `providers.tsx:111`, the boot call's `heat: bootHeatRef.current` becomes `heat: false`, which is the one-word fix slice 3 offered for FINAL-O5 | **KILLED, and the kill REFUTES MY OWN RECOMMENDATION.** The failing arm is `liveHeatWiring.test.tsx > carries HEAT_COLUMN on the active product when the route asks for it`; 1 failed, 172 passed. See FINAL-O10 below: `:112-113` is `for (const call of gc) expect(call[1]).toContain('HEAT_COLUMN')`, so EVERY gc call must carry the topic, and the boot call is always a gc call. Slice 3's second suggested fix is therefore not a one-word change; the first one, giving `DataSourceProvider` the routed product, leaves this arm green because on `/gc/chart?heat=1` the routed product IS gc. Slice 3's text is corrected by FINAL-O10 rather than edited, so the wrong recommendation and its refutation both stay on the record. |
| M18 | `heatMailbox.ts:43`, `slice(-CAPACITY)` becomes `slice(0, CAPACITY)`, turning newest-wins into oldest-wins | **KILLED.** `heatMailbox.test.ts > keeps the four newest of ten, in arrival order` fails; 1 failed, 172 passed. This is the FIFO mutant the plan predicts at `:2502` and it dies where the plan says it should. |
| M19 | `heatMailboxes.ts:60`, `clear()` becomes a no-op | **KILLED.** `heatMailboxes.test.ts > clears every product` fails; 1 failed, 172 passed. Killed by the unit test only; the integration wiring never observes a teardown, which M20 below probes directly. |
| M20 | `providers.tsx:100`, delete `cleanups.push(() => heatMailboxes.clear())`, so the module singleton keeps its columns across a `DataSourceProvider` teardown | **SURVIVES.** 16 files / 173 tests, all passed. The teardown is pinned by nothing: `heatMailboxes.test.ts` pins the METHOD (M19 kills it there) and no test observes the method being WIRED. This is FINAL-O11, and it is the shape this project's own lesson names, a cache invalidation sitting next to a guard and inheriting none of the guard's coverage. The consequence is staleness rather than a leak, because the registry is capacity-bounded at 3 x 4 columns: after a datasource swap or an HMR remount the registry still holds the previous source's columns, and Phase 3's render loop is what will drain them. |
| M21 | `providers.tsx:98`, `heatMailboxes.accept(product, frame)` becomes `accept('nq', frame)`, misrouting every column to a fixed product | **KILLED.** `liveHeatWiring.test.tsx > a live column arriving in the browser > reaches the mailbox decoded, through the shipped wiring` fails; 1 failed, 172 passed. The per-product routing of an ARRIVING frame is pinned, which is worth separating from FINAL-O5: what is unpinned is which product is SUBSCRIBED, not which mailbox a frame lands in. |
| M22 | `main.py:2053`, the start gate `if heatmap_writer is None and not live_enabled` becomes `or`, so a live-only product starts no sampler, which is D345's whole point inverted | **KILLED, twelve times.** 12 failed, 119 passed, including `test_the_cost_gate_is_the_servers_own_subscriber_check`, `test_the_divergence_monitor_watches_the_same_book`, `test_no_drop_counts_when_the_feed_does_not_carry_them` and `test_started_sampler_attaches_the_callback_it_is_given`. The store arm and the wire arm being independent is the best-covered single line in the set. |
| M23 | `sampler.py:115`, the constructor guard `if interval_ms <= 0 or 1000 % interval_ms != 0` becomes `if False`, so a cadence that does not divide a second is accepted | **KILLED, five times**, including `test_an_interval_that_does_not_divide_a_second_is_refused`, `test_a_bad_interval_costs_the_heatmap_and_not_the_product` and `test_a_bad_interval_is_logged_with_its_traceback`; 5 failed, 126 passed. The second and third of those are the ones worth having: they pin the CONTAINMENT of the bad value, not just its rejection, so a bad `HEATMAP_SAMPLE_INTERVAL_MS` costs the heatmap and not the product. Together with M6 the value is gated on both sides of the container boundary. |
| M24 | `sampler.py:521-523`, the per-tier `except` re-raises immediately instead of banking `first_failure`, so one tier's raise ends the loop and the later tiers never ingest the slot, which is re-review codex MAJOR 1 restored | **KILLED.** `test_a_failing_tier_does_not_cost_the_other_tiers_their_slot` fails; 1 failed, 130 passed. Note the shape the fix keeps and the test pins with it: the banked exception is still re-raised at `:530` so `run()`'s N4 containment logs and counts the slot, which is the half of MAJOR 1 that did the damage. |

**Battery tally: 24 mutants applied, 20 killed, 4 survived.** Every mutant was reverted with
`git checkout --` and the worktree verified clean before the next one. Of the four survivors, one
(M4) is a deliberate design call stated in the test's own comment and is refuted as a finding; the
other three are FINAL-O2 confirmed, FINAL-O6 upgraded, and FINAL-O11 raised.

**What the battery says about the fix set as a whole.** The nine named fixes from the first council -
B1, B2, N4, F1, F6, codex MAJOR 1, the 2.4a stamp, D345's two arms and the interval guard - are
**all** pinned, several of them by two to twelve arms, and the tests fail on the property rather than
on an incidental. That is a genuinely strong suite and better than this project's average. The gaps
are all in one place: **the things the plan named as ACCEPTANCE conditions rather than as fixes**
(the live frame's `tier`, the 50 ms stamp step observed across two frames), plus one wiring teardown.

### FINAL-O10 [major] `frontend/src/features/heatmap/liveHeatWiring.test.tsx:112-113`: the arm meant to pin the topic rule instead pins the FINAL-O5 defect in place

```tsx
const gc = spy.mock.calls.filter((call) => call[0] === 'gc');
expect(gc.length).toBeGreaterThan(0);
for (const call of gc) expect(call[1]).toContain('HEAT_COLUMN');
```

`for (const call of gc)` requires **every** call naming `gc` to carry the topic. `providers.tsx:113`
always issues one call against the constant `DEFAULT_PRODUCT = 'gc'`, on every route, so on this
test's route (`/gc/chart?heat=1`) the boot call is inside `gc` and must carry the topic for the arm
to pass. Measured: M17 applies the exact fix slice 3 recommended, `heat: false` on the boot call,
and this arm goes **red**.

**So the two arms of this file disagree with each other, and only the choice of route hides it.**
Arm 1 says every `gc` call carries `HEAT_COLUMN`. Arm 3 says every non-`gc` call does not. The rule
they are both trying to express is *only the ACTIVE product carries it* (D362's third design call),
and neither arm measures active-ness - they both measure the string `'gc'`, which coincides with the
active product only because both arms route to `/gc/...`. On `/nq/chart?heat=1` the boot call is a
`gc` call that carries the topic: it satisfies arm 1 and violates the rule, and arm 3 catches it
(that is what the slice 3 probe measured).

**This is the failure mode `AGENTS.md` names in its red-before-green paragraph** - *"two green,
reviewed tests here came to encode the very bug they guarded"* - and it is worse than an absent test,
because the next engineer who fixes `providers.tsx` will see arm 1 turn red and has a fair chance of
"fixing" the test back toward the defect.

**Severity.** Major as a test defect, and it does **not** block this deploy: nothing production-facing
changes, GC starts no sampler, and `ProductProvider` corrects the set before it reaches the wire
(slice 3b). It is major because it is load-bearing in the wrong direction, and because it is the one
finding here that will actively resist its own fix.

**Fix, and this is a correction to what slice 3 recommended.** Take the FIRST of slice 3's two
options, not the second: give `DataSourceProvider` the routed product, the way it already takes the
routed section. That leaves arm 1 green, because on `/gc/chart?heat=1` the routed product IS `gc`.
Then re-point arm 3 at `/nq/chart?heat=1`, where it becomes a real assertion rather than a vacuous
one. Slice 3's `{ heat: false }` suggestion is withdrawn: M17 shows it needs a test edit in the same
commit, which is exactly the shape that lets a defect be argued back in.

### FINAL-O11 [minor] `frontend/src/app/providers.tsx:100`: the mailbox teardown is wired by nothing that is tested

`cleanups.push(() => heatMailboxes.clear())` can be deleted with the whole frontend suite still
green (M20: 16 files, 173 tests, all passed). `heatMailboxes.test.ts` pins the METHOD, so M19 dies
there; nothing observes the method being CALLED on teardown.

This is the exact pattern recorded in this project's own lessons as *a cache next to a guard is a
guard*: an invalidation placed beside a well-tested object inherits none of that object's coverage,
and the tell is that it reads as housekeeping rather than as behaviour.

**Consequence is staleness, not a leak.** The registry is capacity-bounded at 3 products x 4 columns
(slice 3c), so nothing grows. What survives a teardown is up to twelve decoded columns from the
previous data source, and `DataSourceProvider` tears down exactly when the source changes: a
mock-to-live swap, or an HMR remount in dev. Today nothing drains the registry, so the staleness is
invisible; Phase 3's render loop is what will drain it, which is one phase away.

**Fix.** One assertion in `liveHeatWiring.test.tsx`: drive a frame into the mailbox, unmount the
tree, and assert `heatMailboxes.drain('gc')` is empty. `render()` already returns `unmount`.

---

## Slice 6 - the brief's three closing questions

### The compose change is right under D345, and M22 pins it (6a)

D345 puts the STORE (`HEATMAP_STORE_ENABLED`) and the WIRE (`HEATMAP_LIVE_ENABLED` plus
`HEATMAP_SAMPLE_INTERVAL_MS`) behind separate settings, neither implying the other. The NQ block
declares `HEATMAP_STORE_ENABLED: "false"` at `:165` and the wire pair at `:182-183`, which is the
two arms expressed independently, and `main.py:2053` starts a sampler when EITHER is on
(`if heatmap_writer is None and not live_enabled: return None`). M22 turns that `and` into `or` and
twelve tests die, so the independence is the best-covered line in the set.

**Declaring it in `docker-compose.yml` rather than in `.env.prod` is the right call and the file
argues it in place.** `.env.prod` is shared by all three products, so it cannot express a
one-product rollout at all, and it is D305's delayed-action path: the edit sits inert for as long as
the containers live, then fires on all three at the next recreate, in a different session from the
one that wrote it. Declared per service, the rollout is legible in the tree, GC and ES are provably
untouched by inspection rather than by container age, and it takes effect exactly when this service
is recreated. This is the F2 fix and it is correct.

**One forward hazard, not a finding today.** The per-slot subscriber gate at `sampler.py:322` reads
`if emit is None and live_wanted is not None and not live_wanted()`, so it is armed only while the
STORE is off. Turning `HEATMAP_STORE_ENABLED` on for NQ while the 50 ms cadence stays would make
the book walk unconditional at 20 Hz with nobody watching, which slice 4 prices at 1.5 to 6.2% of a
core plus `_accumulate`'s 36.6% on top. That is D345's stated design rather than a defect
(`server.py`'s `broadcast_heat_column` docstring says so in terms), and the store row rate does not
change because `_accumulate` still buckets by tier period. It is worth knowing before somebody
enables the store on a product that is already at 50 ms.

### 6b. Can a partial recreate leave a product in a state the code does not expect? No

Four states were checked rather than reasoned about in the abstract.

1. **The compose diff touches the NQ service block and nothing else.** `git show 8f7f6604 --
   docker-compose.yml` is 22 insertions and 1 deletion, all inside `booksmart-nq`. GC and ES are
   untouched by inspection, which is the property F2 was after.
2. **In practice it is not partial at all.** `deploy.ps1:508` runs `docker compose build` and
   `:584` runs `up -d`, so a new image recreates every service that uses it. GC and ES come back on
   the new code with `heatmap_live_enabled` False and `heatmap_writer` None, so
   `_start_column_sampler` returns None and no sampler exists on them. That is the same state they
   are in now.
3. **There is no cross-product state to corrupt.** The sampler, the WebSocket server, and the
   divergence monitor are per process; NATS subjects are per symbol; the heatmap store is off on all
   three, so no product writes a heatmap row. The only shared surface is the SPA bundle and the
   database, and neither carries per-product heatmap state.
4. **The genuinely mixed state is SPA-new against container-old**, because `Swap-SpaDist` runs at
   `:582` and `up -d` at `:584`. In that window a browser on `?heat=1` sends `subscribe` with
   `HEAT_COLUMN` to a server that does not know it; the server rejects the WHOLE request
   (`server.py:1337-1359`), the fresh connection therefore has no `_client_topics` entry, and
   `_topics_allow` returns True for `topics is None`, so the client falls back to the unfiltered
   firehose and the dashboard keeps working with no heat. `tolerateTopicError` swallows the
   rejection. It also needs a human to type `?heat=1` during that window. This is R8 and it is the
   correct degrade.

So the answer is no. The worst reachable state is a product that accepts the topic and never emits a
frame, which is exactly what an unarmed product should do.

### 6c. Is red-before-green honoured commit by commit? Yes, and it is unusually clean

Checked by file set rather than by subject line, because a subject can claim anything. Every red
commit in the heatmap chain touches **test files only**:

| red (tests only) | green (source) | what it pins |
|---|---|---|
| `98addeca` `tests/heatmap/test_sampler.py` +64 | `35808b82` `sampler.py` | codex MAJOR 1, tier isolation |
| `29ab90f9`, `f3eb4600` | `d6fa09ca` | F1, the monitor across a gap |
| `80be27b6` | `019915c3` | the bad cadence contained in the helper |
| `bb0d727a` `test_sampler.py` +107 | `5ab92006` `sampler.py` | F6, N4's three silences |
| `fb7b61e8` `test_compose_rollout_flags.py` +90, one file | `8f7f6604` `docker-compose.yml`, one file | the live tail staged on NQ |
| `5a6061f2` three frontend test files, +373, no source | `1ed55c8c` six source files | the browser asking for the column |

**Two green commits also touch tests, and both were checked rather than assumed.** `35808b82` adds
31 lines to `test_sampler.py` alongside the fix, which is a new arm rather than an edit to the red
one. `1ed55c8c` changes 9 lines of `liveHeatWiring.test.tsx`, and this is the one that mattered to
check, because it is FINAL-O10's file: the diff is **entirely TypeScript typing** (`unknown` becomes
`WorkerMessage`, the fake factory gains a `WorkerHandle` return type) and **no assertion is
touched**. So arm 1's `for (const call of gc) expect(call[1]).toContain('HEAT_COLUMN')` was written
in the red commit and was red before the fix existed.

**That refines FINAL-O10 rather than excusing it.** The arm is not a test derived from the
implementation, which is the failure this repo's red-before-green rule exists to prevent. It is a
test written against a **wrong specification**: it expresses *only the active product carries it* by
matching the string `'gc'`, and `'gc'` is also the boot constant. Red-first cannot catch that, and
neither can mutation testing, because the mutant that exposes it is a change of ROUTE in the test
rather than a change in the source. It took running the shipped code at a different URL. That is the
one thing in this fix set that only a council could have found, and it is the argument for this gate.

### 6d. FINAL-O2 is CORRECTED DOWN, and the correction is part of the deliverable

Slice 2 recorded FINAL-O2 as major: *commit `8f7f6604` also flips `BOOK_RESEED_ENABLED` to true on
NQ and its message does not say so*. Reading the diff body rather than the stat refutes the part
that made it major. The flip carries three lines of comment **in the file**, citing a decision:

```yaml
# "false" was step 13 ARM 1, the control, and it RAN on 2026-08-21 (D354).
# This is now ARM 2, the treatment, so the GC block's "step 13 keeps a
# second at false" is describing arm 1 and is not a drift to revert.
BOOK_RESEED_ENABLED: "true"
```

`docs/work-inventory.md:386` is D354 and it is real: arm 1 ran on NQ at 14:50:01Z on 2026-08-21, and
its recorded finding is that arm 1 cannot read its own criterion because the level count comes from
`book.reseed_requested`, which only fires with the lever ON. So arm 2 is a planned, recorded step
and not a silent change. **FINAL-O2 drops from major to minor.**

What survives, and it is the part a whole-plan gate exists to say: **this deploy lands two
independent behaviour changes on one product in one recreate.** The 20 Hz live column and reseed arm
2 both arrive on NQ together, so if NQ misbehaves afterwards there are two suspects and the
diagnosis starts one step behind. The commit-message half also still stands on its own terms: one
commit does two unrelated things, which this repo's own standard says is two commits, and M2 shows
the value is invisible to the suite either way.

**Recommended, and it is cheap:** say so in the deploy note. One sentence naming both changes and
which log line distinguishes them (`book.reseed_requested` for arm 2, `heatmap_sampler` for the
column) turns a confounded post-deploy into a two-way read.

---

## Slice 7 - the deploy precondition this gate found by looking at the tree

### FINAL-O12 [blocker, on the DEPLOY ACTION rather than on the fix set] the working tree carries another session's 35 staged, uncommitted source deletions

Measured in the main tree at the moment this leg closed, not reasoned:

```
$ git status --porcelain | grep -c "^D "
35
$ find src/booksmart/indicators/iceberg -name "*.py" | wc -l
0
$ git ls-tree -r HEAD --name-only src/booksmart/indicators/iceberg | wc -l
34
```

Every `.py` file under `src/booksmart/indicators/iceberg/` is **deleted from the index and gone from
disk**, while HEAD still carries 34 of them. Only `__pycache__` and empty subdirectories remain.
This is not part of the heatmap fix set and no commit in `0f1ae357..2f44f7e6` touches that package;
the last commit that did is `83761025`, 2026-07-26. It is the other session working on the shared
tree, which this repo's own notes name as the standing hazard of having no branches.

**Why it blocks the deploy specifically.** `deploy.ps1:508` runs `docker compose build`, and the
Dockerfile copies `src/` from the **working tree**, not from a commit. A deploy run now would build
an image with the iceberg package absent, and the image tag would not correspond to any commit.

**The gate that catches it, and the gate that lets it through.** `deploy.ps1:466-472` refuses on a
dirty tracked tree, which is the gate doing exactly its job. Its message is
*"Commit first or re-run with -Force."*, and `-Force` warns, tags the image `:$sha-dirty` and
**continues** (`:472-475`). So the one documented escape from this gate is the thing that would ship
another session's half-finished surgery. That is FINAL-O4 composed with this, and the composition is
worse than either half.

**What I could and could not establish.** The deletion is self-consistent as far as it goes: nothing
under `src/` imports `indicators.iceberg` (`grep -rn "indicators.iceberg" src/` returns zero), and
the two test files matching "iceberg" match it in **docstrings only**, so the suite is not red from
it. So this is plausibly a legitimate replace-do-not-accumulate, quite possibly superseded by the
new `indicators/liquidity/refill.py` in this same range. **I cannot confirm that and must not assume
it**, because the other session's intent is not in the tree and a half-applied deletion looks
identical to a finished one until it is committed.

**Clearing it is one check, not a judgement call.** `git status --porcelain --untracked-files=no`
must be empty before `deploy.ps1` runs. Do not clear it with `-Force`, and do not `git stash` it,
which this repo forbids on a shared tree for exactly this reason. Hand it back to whoever owns those
deletions.

---

## Consolidated findings index

**Cull: 20 raw candidates, 11 verified, 9 refuted, 1 corrected down.** Refuted candidates are kept
in full with their reasons at R1-R2 (slice 1), R3-R8 (slice 3) and M4 (slice 5). FINAL-O2 is the
corrected one: raised as major in slice 2, refuted down to minor in slice 6d once the diff body was
read rather than the diff stat.

| id | severity | site | one line | where |
|---|---|---|---|---|
| FINAL-O12 | **blocker** (deploy action) | working tree | 35 staged uncommitted deletions of `src/booksmart/indicators/iceberg/**` from the other session; `docker compose build` copies the working tree | slice 7 |
| FINAL-O1 | **major** | `scripts/probe_column_stream.py` (absent) | BENCH 3, the phase's own acceptance instrument, is unbuilt and unrun, and the log defers it behind the deploy on purpose | slice 1 (M2, codex-1) |
| FINAL-O10 | **major** | `liveHeatWiring.test.tsx:112-113` | `for (const call of gc) expect(...).toContain('HEAT_COLUMN')` requires the boot call to carry the topic, so the test pins the FINAL-O5 defect in place and turns red on the fix | slice 5, M17 |
| FINAL-O2 | minor (was major) | `docker-compose.yml:190`, commit `8f7f6604` | the same commit flips `BOOK_RESEED_ENABLED` to true on NQ; documented in the file with a D354 citation but not in the message, and the deploy therefore lands two behaviour changes on one product in one recreate | slices 2, 5 (M2), 6d |
| FINAL-O3 | minor, pre-existing | `deploy.ps1:584-588` | a failed `up -d` leaves the new SPA at the live mount path with no `Restore-SpaDist`; benign because the degrade is the unfiltered firehose | slices 2, 3d |
| FINAL-O4 | minor | `deploy.ps1:466-472` | the dirty-tree gate names `-Force` as its own remedy, which is the wrong instinct to install; composed with O12 it is how the blocker gets through | slices 2, 7 |
| FINAL-O5 | minor | `providers.tsx:113` | the boot connection asks `DEFAULT_PRODUCT = 'gc'` for `HEAT_COLUMN` rather than the routed product; measured with a probe at `/nq/chart?heat=1` | slice 3b |
| FINAL-O6 | minor | plan `:2677-2679` vs the tests | `header.tier == 0` and the 50 ms `epoch_ms` step are named as Phase 2 acceptance conditions and are pinned by no test on either side of the wire | slice 3e, upgraded by M8 |
| FINAL-O7 | minor | plan `:2763-2765` | the carried 11.33%-of-a-core caveat cites a CPU budget at `:2500-2502` that is phase 2.3's mutation list; the plan budgets no CPU anywhere | slice 4e |
| FINAL-O8 | minor | `sampler.py:426-433` | `sizes` is built twice on the append branch and the first list is discarded whenever `mid_tick` is set | slice 4d |
| FINAL-O9 | minor | `sampler.py:108-112` | the skipped-slot cost is stated as "two BBO reads and a counter compare"; `best_bid_ask` is two full passes over `_levels`, so the path is O(levels), measured 3.5 to 151.8 us | slice 4c |
| FINAL-O11 | minor | `providers.tsx:100` | `cleanups.push(() => heatMailboxes.clear())` can be deleted with the whole frontend suite green | slice 5, M20 |

### What I verified, and what I could not

**Ran, in the pinned worktree at `2f44f7e6` unless stated:**

- `PYTHONPATH=src python -m pytest tests/heatmap tests/test_compose_rollout_flags.py -q` -> **146
  passed, 7.64s** (baseline).
- `PYTHONPATH=src python -m pytest tests/heatmap tests/websocket -q` -> **404 passed** (baseline for
  the M10 arm).
- `npx vitest run src/features/heatmap src/services/ws src/products` -> **16 files, 173 tests,
  12.5s** (baseline). Never `npm run build`, never `npm run test`.
- **24 mutants**, each applied with `sed`, run, and reverted with `git checkout --`, with the
  worktree confirmed clean between them. 20 killed, 4 survived.
- **Two benchmarks** written for this gate, timing `sample()`, the skipped-slot path,
  `_recompute_scale_ref` on all three of its paths, `best_bid_ask`, `get_bbo`,
  `get_resting_levels`, and the pre-fix `sorted()` counterfactual, at 20 / 100 / 500 / 2,000 levels
  and at both 1 Hz and 20 Hz.
- **One probe test** rendering `AppRoutes` at `/nq/chart?heat=1` against the shipped code, which is
  what turned FINAL-O5 from a reading into a measurement. Deleted afterwards; the worktree is clean.
- **Commit-by-commit red-before-green**, checked by file set rather than by subject line, including
  reading the one green commit that also touches the test file FINAL-O10 lives in.

**Could not check, and it matters:**

- **Nothing was measured against a live container or live tape.** Every number here is this host,
  python 3.12.10, synthetic books. The absolute microseconds will differ inside the container; the
  1 Hz-versus-20 Hz PAIRING that closes B1 is a ratio and should not.
- **The realistic NQ book depth is unknown to me**, so slice 4 reports a range (20 to 2,000 levels)
  rather than one number. The CPU figures scale linearly with it, so which row of those tables
  applies in production is not settled here. That is BENCH 3's job, and BENCH 3 is FINAL-O1.
- **The other session's intent behind the 35 staged deletions.** Stated as unresolved in FINAL-O12
  rather than assumed either way.
- **The codex leg.** Not read, by construction.

### Open questions

1. **Does `HEATMAP_SAMPLE_INTERVAL_MS=50` change the STORE's row rate if the store is later turned
   on for NQ?** Reading `_accumulate` says no, because every tier buckets by its own period and
   tier 0 still closes once a second with `source_count == 20`. I did not measure it against the
   table, and the answer decides whether enabling the store on an already-50 ms product is a CPU
   change alone or a storage change too.
2. **Is the reseed arm-2 reading obtainable from this deploy at all?** D354's arm 2 wants an
   UNGRACEFUL restart, and `docker compose up -d` stops the container gracefully. If arm 2 needs a
   `docker kill`, then this deploy arms the lever without producing the measurement, and the two
   changes on NQ are confounded for nothing. That is a question for whoever owns D354, not a defect.
3. **Whether the `_scale_samples` append tolerates a backward clock step.** The gate is
   `self._scale_samples[-1][0] != epoch_s`, an inequality rather than a `>`, so an NTP step
   backwards appends an out-of-order entry and the `cutoff` prune is computed from the new, earlier
   second. The deque is still bounded and `scale_ref` is a p99 over a pool, so the effect is
   bounded and transient. I could not construct a case where it produces a wrong frame, and I could
   not prove it cannot.
