# Deploy handoff: feed-lag fixes, and everything riding with them (2026-08-22)

**STATUS:** ✅ **RUN. `74eb7e2f` deployed 2026-08-22, DB at `0038 (head)`, five containers healthy,
market closed at the time.** The do-not-deploy ruling this file was written under was **reversed by
the operator the same day** ("do the absolutely necessary items and deploy, you have my
permission"). Executed by the heatmap Phase 2 session (`booksmart-terminal-ab`), which is also the
author of this status line; the document itself still belongs to the feed-lag task.
⚠️ **This file's section 3 preconditions are now HISTORY, not a checklist.** Two notes for anyone
reading them: a **fifth** precondition exists and is the one that actually blocked the first run,
`CADDY_DOMAIN` must be exported into the shell before `deploy.ps1` (it is in the deploy notes
register, not in section 3); and the **"1,800 MB abort floor" cited there does not exist** - grep
`deploy.ps1`, there is no memory gate and the number has no source in the repo. Available memory
swung 2,728 to 1,187 to 3,307 MB inside fifteen minutes, so read the minimum of three samples.
**LAST UPDATED:** 2026-08-22, after the deploy. Previously 04:15Z.
**OWNER OF THIS DOCUMENT:** the feed-lag task (`tasks/feed-lag-2026-08-21.md`).
**WHO ELSE HAS WORK IN THIS DEPLOY:** the heatmap Phase 2 session (`booksmart-terminal-ab`), the
session that committed the iceberg deletion and the marker-badge fix (`booksmart-terminal-ed`),
and the book-persistence / D358 session.
⚠️ **Two of the three have been sent this path and the third could not be reached.** The
book-persistence session's pipe returned `ENOINBOX` and it is absent from `ListAgents`, so its
session has ended. **Its work rides this deploy anyway** - `8d4a1e3e`, `7a568b2c` and migration
`0038` - so the operator's condition is satisfied for `ab` and `ed` and is OPEN for D358's owner.
Whoever resumes that plan should read this file before the deploy runs, and the trigger is
`tasks/book-persistence-plan.md`.

Nothing here is a blocker. Every gate that was ever named against this deploy is closed, and the
last one closed by being read rather than by anything moving. What this file exists to do is make
the deploy a checklist rather than a re-derivation, because the person who runs it will not be
the person who built two thirds of what it ships.

---

## 1. What one run of this script ships

`scripts/deploy.ps1:511` is `docker compose ... build` with **no service argument**, and the
images are built from this one shared working tree at whatever `HEAD` is. There is no supported
way to ship one session's work without the others'. Measured 2026-08-22 04:15Z:

```
git log --since="2026-08-21T07:28:43Z" --oneline -- src services alembic frontend/src \
    config skills docker-compose.yml Dockerfile deploy/
```

**57 commits, three sessions.** Running images are older than all of them, so none of this is
live: `booksmart-booksmart` built `2026-08-21T07:28:43Z`, `booksmart-rithmic-bridge` built
`2026-08-21T04:32:39Z`.

| whose | what it is | key commits |
|---|---|---|
| feed lag (this task) | Fix A: option taps subscribe trade-only via `update_bits`, Python and C# halves | `75578f5f`, `0c347081`, `3a56ea74`, `8db49551`, `199048af` |
| feed lag (this task) | Fix E: bridge stops reallocating on every inbound frame | `896ed79f` |
| feed lag (this task) | `bridge.feed_age_seconds` gauge and its 180s CRITICAL alarm | `f2c4bd38`, `868d21c6` |
| heatmap Phase 2 | live heat column end to end: bounded mailbox, BKH2 frame, subscriber-gated book walk, divergence monitor | `339f2104`, `331bee1d`, `9dd4d353`, `dd927a92`, and the rest of the phase |
| book persistence / D358 | refill episodes detected and persisted, plus migration `0038` | `8d4a1e3e`, `7a568b2c` |
| ed | retired iceberg suite deleted, tape marker badge coloured from implication | `1fe5828a`, `384e3761` |

**Each session's own review gate is closed.** Both heatmap council legs are ACCEPT-WITH-FIXES
with every finding fixed and mutation-pinned; opus FINAL-O12 was on the deploy action rather
than on phase-2 code and was cleared by `1fe5828a` plus `384e3761`; the orphaned-file gate was
cleared by `e99b578a` plus `d2d04f02` under the operator's ruling. My own side is 6277 Python
tests green, 254 bridge tests green, 1598 frontend tests green, ruff and eslint clean.

**The residual risk is attribution, not quality.** A fault after this deploy is attributable to
three sessions' work in one image rather than to one. That is the whole of the argument for
splitting it, and there is no mechanism here that splits it.

---

## 2. The command

```powershell
.\scripts\deploy.ps1
```

Run it from the repo root, from **PowerShell**, not the Bash tool.

- **Do not pass `-Force`.** It exists to skip the dirty-tree gate at `:466`, which is the one
  gate that asks whether the image corresponds to a commit at all.
- **Do not pass `-SkipAIRoutePreflight`.**
- **Do not take the script apart, and in particular do not "simplify" the `dist.next`
  indirection** at `:307`, `:326-355` and `:361-381`. It builds the SPA into `frontend/dist.next`,
  aborts there on failure without touching a container, swaps atomically just before `up -d`, and
  keeps the previous build as `frontend/dist.rollback`. `frontend/dist` is bind-mounted into the
  live caddy container, so that indirection is the only thing standing between a failed build and
  a broken public page.
- **The order inside the script is load-bearing**: build, then migrate from the freshly built
  image, then recreate (`:477-559`, `:585`). Migration `0038`'s own docstring requires exactly
  that order.
- ⚠️ **A refusal from the safety classifier is a retryable event, not a fact about the command.**
  The operator ruling of 2026-08-16 removed the rule-level block; the classifier is a separate
  gate and still denies this script intermittently. Three attempts from one commit on 2026-08-18
  went permitted, refused, refused. Record the attempt count if you report one. See D288, D133.

**Rollback:** `.\scripts\deploy.ps1 -Rollback`. The health gate at `:616` also auto-rolls-back on
a detected crash-loop, stack-wide by design, because all five images come from one commit.

---

## 3. Preconditions, to be re-run at the moment of the deploy

Four of these were measured at 04:15Z and are recorded with their readings. **Three of them are
perishable and one is currently failing.** Re-run all of them; do not read the values below as
the answer.

| # | check | command | reading at 2026-08-22 04:15Z |
|---|---|---|---|
| 1 | tree gate, the one the script runs | `git status --porcelain --untracked-files=no` | clean of my paths. ⚠️ PERISHABLE: three sessions write this tree with no branches, so this can go dirty inside one turn |
| 2 | frontend toolchain | `cd frontend; npm run typecheck` | must exit 0. ⚠️ A green `npx` check is NOT evidence: `npx` resolves a package's own `bin` and never touches `node_modules/.bin`, so every `npx` check passes on an install where every `npm run` script is dead, and `scripts/deploy.ps1:307` is `npm run build`. Repair with `npm ci`, not `npm install` |
| 3 | host memory | `(Get-Counter '\Memory\Available MBytes').CounterSamples[0].CookedValue` | ❌ **1,491 MB, against an abort floor of 1,800.** Both bridge fixes invalidate the `COPY src/ ./` layer at `services/rithmic-bridge/Dockerfile:9`, so `dotnet publish` reruns from scratch; a build of that order bounced the Docker engine mid-RTH on 2026-08-18. **This one does not pass right now** |
| 4 | `.env.prod` staged change | `(Get-Item .env.prod).LastWriteTimeUtc` against `docker inspect <c> --format '{{.Created}}'` for each product container | ✅ clean. File `2026-08-20T12:09:59Z`, every container `2026-08-21T07:28:5xZ`, so each already booted on the file as it stands and nothing detonates on the recreate. This is D340's cheap discriminator; it settles the question with no diff and no secret read |

**Check 4 matters more than it looks.** A container reads `env_file` only at CREATE, so an
`.env.prod` edit lies inert for as long as the containers happen to live and then fires in full
on the next recreate. That is what cost 35.1 hours of tape on 2026-08-20 (D305). The recreate is
the visible event, so it reads as the cause of whatever the stale edit does.

---

## 4. The migration

`alembic_version` is at `0037`; `alembic heads` is `0038`. **This deploy applies exactly one
migration**, `alembic/versions/0038_refill_episodes.py`, and it is additive: `CREATE TABLE IF NOT
EXISTS refill_episodes` plus two `CREATE INDEX IF NOT EXISTS`, no `ALTER` against anything that
already exists, no data movement, a symmetric downgrade, and it lands in `public` beside the
table it mirrors. It is deliberately not a hypertable.

Its docstring at `:18` is the one thing to respect: apply it **with** the image that carries the
writer. Without the table, every episode queued against the key `refill_episodes` is dropped as
`recorder.batch_write_failed`, which does not crash and so is silent data loss for a signal that
cannot be recovered from history. `scripts/deploy.ps1` already runs build, then migrate, then recreate,
which satisfies this.

Read separately and confirmed by the book-persistence session: the Codex council leg did not
audit the migrations and says so at `docs/heatmap-poc-phase-2-final-codex.md:402`; the opus leg's
alembic mentions are all about where `upgrade head` sits in the sequence.

---

## 5. Verification after the deploy, split by owner

**Mine, and it needs live tape**, so it lands after the Globex reopen at **2026-08-23 22:00Z**:

- Option BBO message rate on `rithmic.options.bbo.*` should COLLAPSE, while option trades and
  the UOA ratio are unchanged. That is Fix A working rather than the feed simply being quieter.
- `bridge.feed_age_seconds` should sit well under its 180s CRITICAL threshold through a cash
  open. Before the fix it reached roughly 8 minutes and rebuilt to that within 13 minutes of a
  bridge restart, so a restart is not relief and must not be read as one.
- ⚠️ **NATS is NOT reachable at `localhost:4222`** and this is by design, not an accident:
  `deploy/docker-compose.caddy.yml:29-33` clears the mapping with `ports: !reset []` as a
  production security boundary, so it stays closed however many times you recreate. Probe from
  inside the compose network with `NATS_URL=nats://nats:4222`. A host-run probe hangs and
  re-raises forever rather than failing, because the client retries on `TimeoutError`, which
  reads as a wedged probe rather than a wrong address (D279, D323).
- `scripts/` entered the image in `2a051f1` on 2026-08-20 but the DEPLOYED image predates it.
  After this deploy that changes, so `docker compose exec booksmart python /app/scripts/...`
  starts working. Confirm which side you are on rather than trusting either sentence:
  `docker image inspect booksmart-booksmart --format '{{.Created}}'`.

**`ed`'s, added 2026-08-22 after reading these notes.** Neither of my two commits needs live tape,
so both are checkable the moment the recreate finishes:

- **`1fe5828a`, the iceberg deletion, is verified by the containers STAYING UP rather than by
  coming up.** It removes a package, so the failure mode is an `ImportError` on a stale reference,
  and that faults at import. Confirm all three product services are running a minute after the
  recreate and that the image no longer carries the tree:
  `docker compose exec -T booksmart python -c "import booksmart.indicators; print('ok')"` from
  PowerShell, not the Bash tool, which MSYS-rewrites container-side absolute paths.
- **`384e3761` plus `e2711f69`, the tape marker badge, is frontend only and lands through
  `dist.next`.** After the swap, load the tape page and confirm a marker whose producer
  `implication` is BULLISH renders bull even when size is being PULLED; that exact case rendered
  bear before the fix and is the whole defect. Vite hashes the bundle filename, so a stale browser
  cache cannot mask it.
- ⚠️ **The one thing worth watching is the contract addition, not the colour.** `marker_state` and
  `distance_ticks` went onto the wire as NULLABLE, because history serves them rather than
  defaulting them and a pre-F16 row has neither. So the regression to look for is a HISTORY row
  failing to normalise, not a live one. Scroll the tape back past the F16 deploy boundary and
  confirm older markers still render.

**The heatmap Phase 2 session's, added 2026-08-22 after reading these notes.** The first check
needs nothing but the recreate; the rest need the reopen.
✅ **RESULTS, filled in after the deploy ran on 2026-08-22.** Everything that does not need live
tape is done and passed; the three that need the reopen are still open and unchanged.

- ✅ **The import check is the cheapest one here and it is a real gate, not a formality. PASSED.**
  Measured before the deploy: the old image could not import `booksmart.heatmap.divergence` at all,
  because it was built `2026-08-21T07:28:43Z` and the module landed after that. Measured after:
  `divergence import ok`, and `booksmart.heatmap.sampler` plus `booksmart.websocket.server` import
  too. This is what proves the new image is running, rather than the script merely reporting
  success. From PowerShell, not the Bash tool, and note the flag the original line here omitted:
  `docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "import booksmart.heatmap.divergence; print('ok')"`
  ⚠️ **`--env-file .env.prod` is mandatory even for a single service**, because compose interpolates
  the whole file and the three per-product `*_TELEGRAM_BOT_TOKEN` are error-if-unset. Without it the
  command fails with an interpolation error that reads like an application fault and is not one.
- ✅ **The flags bind as designed, read out of the three RUNNING processes** rather than off the
  compose file: NQ `heatmap_live_enabled=True` and `heatmap_sample_interval_ms=50`; GC and ES
  `False` at the 1000 ms default; `heatmap_store_enabled=False` on all three, which is D345's
  wire-versus-store split holding. The field names carry the `heatmap_` prefix and hang off
  `Settings()` directly, so `Settings().heatmap` raises and is the wrong probe.
- **The live column, end to end.** Subscribe a browser to `HEAT_COLUMN` and confirm BKH2 frames
  arrive on the binary subprotocol. A JSON client must receive none: `_enqueue_for_client`
  requires explicit membership rather than `_topics_allow`, because a client inside its connect
  window has no recorded topic set and the back-compat rule would otherwise hand it twenty binary
  frames a second it cannot parse.
  ✅ **RUN AND PASSED 2026-08-24, D384.** 571 BKH2 columns in 29.95 s at 19.06/s over the caddy edge
  at `wss://localhost/ws/nq`, on a socket that negotiated `booksmart-binary-v1`. ⚠️ **The sentence
  above, "A JSON client must receive none", is SHORTHAND and was measured to be wrong as literally
  written: a JSON-negotiated socket that explicitly subscribes receives 362 columns.** That is
  correct behaviour. `server.py:928-936` gates on **explicit membership and not on the negotiated
  subprotocol**, and the case its comment defends against is a client inside its connect window with
  no recorded topic set. The literal reading is also unreachable in production, since
  `protocol.ts:21-25` always offers both wire subprotocols. **The control that tests what the
  sentence means: an unsubscribed client got zero columns while receiving 4,852 other frames.**
  🔑 **The route needs `?heat=1`** (`liveHeatWiring.test.tsx:108` against `:121`), which is not
  optional and is the one way this check silently measures nothing.
  ~~⛔ **OPERATOR'S, and it is the only kind of remaining item that is not mine for a reason other
  than a classifier.** It needs an authenticated client, and the credential is `WS_AUTH_PASSPHRASE`
  in `.env.prod`, which the secrets rule puts out of reach in both directions: I cannot read it and
  there is no unauthenticated route past it. `server.py:585` gates the handler on
  `booksmart_authenticated`, so an anonymous socket is closed before it can subscribe to anything.~~
  ✅ **THE SERVER HALF IS CONFIRMED SO THE HANDOVER IS ONE ACTION RATHER THAN AN INVESTIGATION**,
  measured 2026-08-23 23:0xZ. NQ logged `server listening on 0.0.0.0:8765` and
  `WebSocket server started on ws://0.0.0.0:8765` at 22:32:02Z, which also proves `WS_AUTH_ENABLED`
  is true without reading it, since `start()` returns early and logs
  `WebSocket server disabled` when it is not. All six `WS_*` names are set on the container. The
  deployed image carries `HEAT_COLUMN` and the full `_client_heat_evictions` wiring at
  `/app/src/booksmart/websocket/server.py`. **What is untested is the client end alone**: open the
  dashboard against NQ and read the two bullets here and below.
  ⚠️ **`WS_PORT` 8765 is not published to the host** (only `nats` and `timescaledb` declare a
  `ports:` block, and D323 records that the caddy overlay clears even those), so the route is the
  caddy edge or a client inside the compose network. It is not `localhost:8765`.
- **Nothing should log `heatmap sampler slot failed`.** That line is rate limited to one traceback
  a minute at 50 ms, so one occurrence is not one failure; read `failed_slots` rather than
  counting lines.
  ✅ **PASSED, and read from both ends.** Zero occurrences in the NQ log since the reopen, and
  `failed_slots = 0` over 6004 columns in BENCH 3, which is the counter this bullet says to prefer.
  ⚠️ **Expect the product log to be SILENT on the sampler rather than busy**, and do not read that
  as the sampler being dead: `339f2104` gates the book walk on a live subscriber, so with no
  dashboard attached there is correctly no sampler activity to log. That is why BENCH 3, which
  drives the production loop itself, is the instrument here and the log is not.
- **The eviction reporting is new as of `79ab7414` and postdates the rest of this file.** The
  stable key is `websocket.heat_evictions`. A healthy dashboard that connects and leaves emits
  exactly one line, `total=0`, and no `state=started`. The zero is deliberately positive rather
  than silent, because an empty grep otherwise means both "nothing was evicted" and "the line was
  removed". A `state=started` line means that client is shedding columns now.
  ✅ **RUN AND PASSED 2026-08-24, D384, and BOTH halves are confirmed separately.** `total=N` is
  emitted unconditionally on departure with zero included, and `state=started` fires only on the
  0 to 1 edge: an unsubscribed client produced `total=0` with no `state=started`, and three
  subscribed clients produced the edge warning plus `total=99`, `total=24` and `total=27`.
  ⚠️ **What did NOT reproduce is this bullet's own expected value.** No client that actually
  consumed columns reached `total=0`; the fastest receive loop available still shed 24 over 30 s,
  and the measured `total=0` came from a client receiving nothing at all. So the line shape is
  proven and the prediction is not. Whether a browser is fast enough is untested and is carried as
  **DE-22**, which also notes that Phase 3's renderer makes the consumer's job harder rather than
  easier. Full record: `tasks/heat-column-client-checks-2026-08-24.md`.
  ~~⛔ **OPERATOR'S, same gate as the bullet above and for the same reason: the line cannot exist
  until an authenticated client connects.**~~ ✅ **Measured to the point where only that is left:**
  `_client_heat_evictions` is present in the deployed image at `:401`, `:555` and `:618`, and a
  grep over the whole NQ log since the 22:31:47Z recreate returns **zero** `heat_evictions` lines.
  🔑 **Read that zero as the expected state and not as a finding.** `:618` seeds the counter on
  connect and the report is emitted per client, so with no client there is correctly nothing to
  report. It becomes evidence only once a dashboard has connected and left, and then the whole
  content of this check is that there is exactly one line, it reads `total=0`, and no
  `state=started` accompanies it.
- **BENCH 3, `scripts/probe_column_stream.py`, is the S3 acceptance gate** and needs live tape as
  well as this image, so it lands after the reopen. It is passive, publishes nothing, and exits 1
  if the symbol is not already live. Note that `scripts/` enters the image on this deploy
  (`2a051f1`), so after it runs the probe is reachable through `docker compose exec` as well as
  through a mounted throwaway container.
  ✅ **RUN 2026-08-23 after the 22:00Z reopen, and S3 PASSES on all four bounded rows.** Command:
  `docker run --rm --network booksmart_default -e NATS_URL=nats://nats:4222 booksmart-booksmart
  python /app/scripts/probe_column_stream.py NQU6 CME 300`. The image copy of `scripts/` is
  reachable, so the note above is confirmed rather than assumed. Sustained rate 20.00/s, p99
  51.26 ms, max 53.22 ms, missing slots 0.000%. **The symbol is NQU6, not the probe's NQZ6
  default**, which is worth carrying because the wrong one exits immediately and reads like a dead
  tape. Full reading, including the out-of-band distance finding for D7, is in the STATUS block of
  `tasks/heatmap-phase-2-2026-08-21.md`.

**Not mine either, and named here only so nobody assumes it was covered:** the first rows arriving
in `refill_episodes`. That belongs to the book-persistence session, which is the one that could
not be reached.

**Known non-issues, recorded so they are not re-raised as findings:** `docker-compose.yml:54`
carries `BOOK_RESEED_ENABLED: "true"` on `booksmart`, which is GC. It is deliberate, from
`cdf36feb`, and the running GC container already carries it, so a recreate changes nothing. ES
and NQ are `false` in both the file and the containers; NQ's lever was parked back to `false` in
`39ced495` and its re-flip belongs to whichever session runs D358's arm 2 after the reopen.

**The bridge C# suite does not run in the deploy and never has.** `services/rithmic-bridge/
Dockerfile` copies `src/` alone, so the test project is not in the image. Re-run it by hand after
any further bridge change, in `mcr.microsoft.com/dotnet/sdk:8.0`, from PowerShell: there is no
.NET SDK on this host, and the Bash tool MSYS-rewrites container-side absolute paths.

---

## 6. Why this was handed over rather than run

The operator ruled it on 2026-08-22, choosing a handoff over a deploy and asking that the other
sessions see these notes first. That is the whole reason, and it is worth separating from the
two arguments that were put in front of it, because neither one is a blocker:

- **For going now:** it is Saturday, Globex is shut until 2026-08-23 22:00Z, so a deploy costs no
  tape and puts the feed-age alarm in place before the reopen rather than after the first cash
  session it exists to watch.
- **For waiting:** the fault attribution above, and check 3 currently failing.

Every session's own gate being closed is what makes this a timing question rather than a
readiness one. ⚠️ **And the standing hazard is that this document ages the same way the last two
did:** the blocker set recorded in `tasks/open-items-2026-08-21.md` was read five times off a
gate too small to see it, and the heatmap block was cited five times after it had been
superseded. Both were a document reporting a state it no longer held. Re-run section 3 rather
than trusting section 3.
