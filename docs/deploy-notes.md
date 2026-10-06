# Deploy notes

Everything that must be **done before** or **checked after** a deploy. `scripts/deploy.ps1`
prints the open items here automatically — the `BEFORE` block as the first thing the deploy
does, the `AFTER` block once the health gate passes — so none of it depends on anyone
remembering at the moment it matters.

**Format is parsed, not decorative.** The script reads `- [ ]` bullets under the `## BEFORE`
and `## AFTER` headings and ignores everything else in the file. Indented continuation lines
print with their bullet. A note is *standing* — it prints on every deploy until you retire it
by ticking the box (`- [x]`) or deleting the line.

**This only fires on `.\scripts\deploy.ps1`.** A raw `docker compose ... up -d --build`
bypasses it entirely. Deploy through the script.

Last audited against the running stack: **2026-07-28**, immediately after deploying `d48dd96-dirty`.
All four app containers are hash-identical to the working tree (207/207 `.py` files under `src/`).
Note what the previous audit could not see: the three products were on **different images** going in
— GC 39h old on `7b02584-dirty`, ES and NQ 11h old — because a service-scoped rebuild had touched
ES/NQ alone. Audit per container, not per stack.

---

## BEFORE

- [x] **✅ CLOSED 2026-08-13 by the `3456347-dirty` deploy, verified rather than assumed.** The
  probe below is the one that was red; it is now green on all three products, run against the new
  containers: ES `regime_pressure_threshold = 0.065`, NQ `0.075`, GC `None` (no key in its
  template, so the dataclass default stands). Health gate passed on 5 containers, and
  `timescaledb` and `nats` stayed `Running` rather than being recreated, so no tape was paid for
  it. 📌 **The reusable part is the shape, not this key.** A bind-mounted config and an image-baked
  schema are two halves of one change that go live at different times, and the yaml half is
  always the faster one. Land them in one deploy, or the window between them is a period where
  every product carrying the new key cannot start. Original note follows.

  **🔴 LIVE HAZARD opened 2026-08-13: ES and NQ cannot start on the image now running.
  Do not restart either product until the T9 code ships.** `config/` is a bind mount and
  `src/` is not, so the two halves of the in-flight T9 change went live at different times.
  `config/templates/{es,nq}-draft.yaml` gained `svi.regime_pressure_threshold` at 05:40 UTC;
  the schema that accepts it lives in `src/booksmart/products/templates.py` and is not in the
  deployed `395f2ea`. It was an uncommitted edit when this note was opened; it is committed at
  `57e20c7` as of 05:50 UTC, with its tests and the measurement behind the numbers, so what is
  left is a rebuild rather than a decision. Measured in the running container, not inferred:
  ```bash
  docker exec booksmart-booksmart-es-1 python -c "from booksmart.products.profiles import load_profile; from booksmart.products.templates import load_template; load_template(load_profile('config/profiles/es-draft.yaml').instance.template)"
  ```
  raises `TemplateError: unknown key(s) ['regime_pressure_threshold'] in template section
  'svi'`, and NQ raises the same on `nq-draft.yaml`. **Control:** GC's `config/profiles/gc.yaml`
  carries no such key and loads fine in `booksmart-booksmart-1`, which is what rules out an
  unrelated image fault.
  **The three processes started at `05:24:18Z` read their templates before the yaml was
  written, so all three are running normally right now.** The hazard is the *next* process.
  Both containers carry `restart: unless-stopped`, so a crash or a watchdog restart becomes a
  crash loop rather than a recovery, and T15 (`booksmart-es` SIGKILL 137, undiagnosed) is why
  that is a live risk rather than a theoretical one.
  **Ship the code and the yaml together, or revert the yaml.** Tick this box only once
  `templates.py` is in the deployed image. The code half is now committed, so the next image
  build closes this whichever way the deploy is driven; until that build lands the probe above
  is still the check, and it still raises.

- [x] **RETIRED 2026-08-10: the GC roll pin is COMMITTED, so it is no longer what makes the tree dirty.**
  Every clause of the original note was false by the 2026-08-10 deploy of `faad4a3-dirty`.
  `git status --porcelain --untracked-files=no` does not list `docker-compose.yml`;
  `git log -S RITHMIC_CONTRACT_OVERRIDE -- docker-compose.yml` puts the string in `44fbdbe`; and the
  live value is `GCZ6:COMEX` at `docker-compose.yml:26`, not the `GCQ6:COMEX` the note named. It is
  present in the running GC container, checked through a redacting `sed`.
  Note which way round the risk actually runs. `GCQ6` is the value that went stale *as an
  uncommitted edit* and took GC dark for four days, so a pin that can only exist as a working-tree
  edit is the more dangerous arrangement, not the safer one: a stray `git checkout` or `git stash`
  un-pins GC silently. Committed, it is reproducible and reviewable.
  **The removal trigger is unchanged and still open.** The durable volume-crossover roll fix is 0%
  implemented (`docs/gc-roll-volume-crossover-plan-2026-07-23.md`; see the work-inventory entry).
  What is retired here is the deploy-time ACTION, not the pin. Original note: the tracked tree is
  intentionally dirty because `docker-compose.yml:11` carries the pin, it must never enter git
  history, and `deploy.ps1` will refuse until you pass `-Force`.

- [x] **✅ DONE 2026-08-21 05:28:57Z. The bridge is ALREADY deployed alone and verified, so DO NOT
  run the two commands below.** Image `sha256:3aab8fdb`, built 04:32:39Z from `b4e7e2e`, recreated in
  3.8 s with nats, timescaledb, watchdog, caddy, and all three products untouched. Afterwards the
  bridge reads **0 restarts, healthy, 0 errors, 0 exceptions**, `rithmic.connected` once and
  `rithmic.subscribe_market_data` three times, one per instrument. A full `up -d --dry-run` now
  reports the bridge as `Running`, which is what says this script will leave it alone. **Read the
  corrected check at the end of this bullet before ticking anything**, because its expected value
  moved. The rest is kept as the standing rule for the next bridge change.
  **🔴 The bridge goes up FIRST and ALONE, and this script does the opposite by default.**
  Opened 2026-08-20 with heatmap step 0.11a, at `b4e7e2e`. `services/rithmic-bridge` now stops
  asking Rithmic for depth-by-order and stamps a `ConnectionGeneration` on every published tick, so
  the next build changes the one image **all three products** feed from.
  `docs/heatmap-poc-plan.md:2011-2015` and `:2594-2600` require the bridge recreated on its own,
  with `rithmic.status` watched to `connected=true`, before any product container is touched. Two
  reasons, and the second is the one that costs you a diagnosis: the recreate takes all three
  products through a reconnect plus a measured 0.6 s to 23.6 s seed window, and doing it alone is
  what lets a bridge fault be read against an otherwise unchanged stack.
  **`deploy.ps1` takes no service list** at either `:511` (`build`) or `:585` (`up -d`), so a plain
  run ships the bridge and all three products in one motion. This is not something the script can be
  told; do it by hand first, then run the script:
  ```powershell
  docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml --env-file .env.prod -p booksmart build rithmic-bridge
  docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml --env-file .env.prod -p booksmart up -d --force-recreate rithmic-bridge
  ```
  **The healthcheck is not readiness.** It only proves the status loop is still touching
  `/tmp/bridge-health`, and nothing in compose waits on it either way, since all three product
  services declare `rithmic-bridge` with `condition: service_started`. Watch the subject.
  ⚠️ **And watching it needs the compose network.** NATS is not reachable on `localhost:4222` from
  this host: the running container predates the `ports:` block, and a client pointed there retries
  forever rather than failing, which reads as a wedged probe rather than a wrong address. Run the
  subscriber inside the network with `NATS_URL=nats://nats:4222`. Measurement in **D279**.

  🤖 **Read this bullet BEFORE you start the script, not out of its output afterwards, and that
  distinction is the whole of whether it works.** The notes print ahead of the build, but a run
  driven by one tool call hands its whole console back at once, so by the time the bullet is on
  screen the deploy has finished and the ordering is already spent. No hook can stop it for you.
  **If you are reading it after the fact, do the check instead of the sequence**, because a bridge
  that starts, stays up, and subscribes to nothing passes the health gate and looks identical to a
  healthy one. These are the bridge's own event names, read off `SubscriptionManager.cs`:
  ```powershell
  docker logs --since 10m booksmart-rithmic-bridge-1 |
      Select-String "rithmic.connected|rithmic.subscribe_market_data|rithmic.subscribe_depth_by_order"
  ```
  `rithmic.connected` plus one `rithmic.subscribe_market_data` per configured instrument is the
  healthy shape.
  🛑 **CORRECTED 2026-08-21 05:35Z, and the correction is the whole value of having deployed the
  bridge on its own. This bullet used to say "zero `rithmic.subscribe_depth_by_order` is step
  0.11a's own result on live". THAT IS WRONG BEFORE THE PRODUCTS DEPLOY, and reading it as written
  sends you chasing a bug that is not there.** Measured on the live bridge at 05:29Z, minutes after
  the recreate: **three** of them, one per instrument, and every one is correct. F14 has two halves
  and they ship in different images. The bridge half stops the connect loop asking on its own, which
  0.11a did and which is confirmed by there being no `subscribe_depth_by_order` without a matching
  command. The Python half stops the products ASKING, and it is `ed68d9e` at 2026-08-20 14:35:58Z,
  which is **two hours and ten minutes AFTER** the product image now running was built at 12:25:12Z.
  So the three products still send `data_types: ["trade","bbo","mbo","mbp"]`, the `subscribe` gate
  correctly honours what it is sent, and the bridge subscribes. Nothing is faulty.
  🔑 **So the expected value depends on which side of the PRODUCT deploy you are on**, and it is the
  product image that decides it, not the bridge:

  | when | `subscribe_depth_by_order` | reading |
  |---|---|---|
  | products older than `ed68d9e` | **one per instrument** | correct, F14 half-shipped |
  | products at or after `ed68d9e` | **zero** | correct, F14 complete |
  | any count with no matching `subscribe` command | any | a real fault, the connect loop is asking again |

  The last row is the one that was always worth checking and the only one the old sentence got
  right. Confirm the side you are on with `docker image inspect booksmart-booksmart --format
  '{{.Created}}'` against `git log -1 --format=%cI ed68d9e` before treating a count as a defect.

  Retire this box once a bridge carrying `b4e7e2e` or later is confirmed running in production.

- [ ] **Do NOT try to clean the tree. A second Claude session works in this same working tree.**
  There are no branches, so nothing will warn you, and committing its files lands another session's
  half-finished work. The correct action is always `-Force`, never `git add`/`git commit`/`git stash`
  to make the gate happy. Expect a `:<sha>-dirty` image tag and a warning that the image will not
  match `HEAD`; that warning is normal here, not a reason to stop.
  **Do not trust a hardcoded list of which files those are.** This note used to name exactly three
  (`docker-compose.yml`, `docs/frontend-v2-sprint-state.md`, `docs/signal-lab-research-sprint.md`).
  By 2026-08-10 all three were clean and eight different files were dirty, so following the list
  would have had you "restore" files nobody had touched. Read it at deploy time instead:
  ```powershell
  git status --porcelain --untracked-files=no
  ```
  Anything you did not edit yourself belongs to the other session. Leave it alone. If you must
  commit your own work from a shared tree, stage by path, never `git add -A`.

- [ ] **A `-dirty` image SHIPS the other session's uncommitted code. Read what is in it before you build.**
  The note above is right that a dirty tree is normal here and that `-Force` is the correct action.
  This is the other half of the same fact. `build: services/rithmic-bridge` and the app Dockerfile
  both copy from the **working tree**, never from `HEAD`, so whatever another session has open at that
  moment compiles into the image you deploy. On 2026-08-12 that was `src/Nats/NatsPublisher.cs`,
  `src/Program.cs` and two untracked files in the bridge, none of them mine, all mid-change.
  A compile error is the loud, safe failure; the build stops. The one to worry about is code that
  compiles and is half-finished, and on the bridge that is the live Rithmic path.
  Read what would ship, per service, before building:
  ```powershell
  git status --porcelain --untracked-files=all -- services/rithmic-bridge
  git status --porcelain --untracked-files=all -- src/booksmart
  ```
  If the answer is only your own work, deploy normally. If it is not, the cheap fix is to wait for the
  other session to commit, which usually costs minutes. Building from a clean export
  (`git archive HEAD <path>` into a temp directory, then `docker build` there) proves an image builds
  without touching the shared tree, but deploying that way bypasses `deploy.ps1` and with it the notes
  register, the `:rollback` snapshot, the health gate and the auto-rollback. D133 ruled that trade is
  worse than the delay. Use the clean export to verify, not to deploy.

- [x] **RETIRED 2026-07-30 — DeepSeek is funded again, measured not assumed.** GC's logs carry both
  legs live within the same 10 minutes: `deepseek-v4-pro` (the micro path, which had fallen to 0
  calls/day) at 09:10:31Z and `deepseek-v4-flash` (the veto primary, which had been 402ing) at
  09:00:28Z. Re-open this note only on fresh evidence of 402s, not on suspicion. Original note:
  **DeepSeek has no balance — the AI preflight cannot see this.** The account ran dry on
  2026-07-22: the micro path fell from 260 `deepseek-v4-pro` calls/day to 0, and ran on
  `qwen3.7-plus@alibaba` (paid) ever since, with briefs falling back to the free OpenRouter
  Nemotrons.

- [ ] **A green AI preflight means the key is non-empty — not that the account is funded.**
  `Assert-ProdAIRoute` checks `DEEPSEEK_API_KEY` is set and nothing more. Balance, rate limits and
  402s are all invisible to it. This is the durable half of the note retired above: the deploy will
  pass preflight against a dry account. Confirm spend-dependent behaviour from the logs, not the gate:
  ```powershell
  docker logs booksmart-booksmart-1 --since 2h 2>&1 | Select-String "deepseek" -SimpleMatch |
      Select-Object -Last 5
  ```

- [ ] **This host's DNS resolver is INTERMITTENT, and a build failure it causes reads exactly like
  the memory failure. Check it before you blame RAM.** Measured 2026-08-20 19:45Z. The configured
  resolver is the router at `192.168.1.1`; `objects.githubusercontent.com` answered on the first
  query and then failed on the next two in a row, while `8.8.8.8` answered every time. A `git push`
  failed with `Could not resolve host: github.com` seconds after `Resolve-DnsName` had returned an
  address for it. `npm ci` and `docker compose build` both pull over the network, so an intermittent
  resolver aborts the build mid-run. **The two failures are easy to confuse and the cost of confusing
  them is a wasted deploy window**, because the 2026-08-18 build failure on this host WAS memory and
  is written up at length, so a second failed build invites the same explanation. A memory failure
  names gRPC or the engine; a resolver failure names a hostname. Run this first and read the FAIL
  count, not the first line:
  ```powershell
  Clear-DnsClientCache
  foreach ($n in 'registry.npmjs.org','auth.docker.io','production.cloudflare.docker.com','github.com') {
      $ok='FAIL'; try { Resolve-DnsName $n -ErrorAction Stop | Out-Null; $ok='OK' } catch {}
      Write-Output "$n -> $ok"
  }
  ```
  Any FAIL means do not start the build. The remedy is a host network setting and belongs to the
  operator, so hand it over rather than changing the adapter's DNS servers yourself.

- [ ] **Never let `.env.prod` reach a terminal, a transcript, or a file tool.**
  Inspect variable *names* only: `grep -n "PATTERN" .env.prod | sed 's/=.*/=<redacted>/'`.
  Change one value with a targeted in-place `sed -i` on that key. Same rule for container env:
  pipe `docker inspect` output through a redacting `sed`.

---

- [ ] **`CADDY_DOMAIN` must be in the shell env — it is deliberately NOT in `.env.prod`.**
  `deploy.ps1` composes the caddy overlay, whose interpolation hard-fails without it
  (`required variable CADDY_DOMAIN is missing a value`). Local form: `$env:CADDY_DOMAIN='localhost'`
  before invoking. The first real `deploy.ps1` run (2026-07-26) failed exactly here.

- [x] **RETIRED 2026-07-29 — #125 landed (`79dcd0f`).** `$Services` (`deploy.ps1:44-50`) now carries all
  five app services on one row each, so the snapshot / recovery tag / health gate / `-Rollback` paths
  all cover ES and NQ. The script runs from the working tree, so this was true the moment the commit
  existed, image or not. The manual snapshot below is no longer needed. Original note:
  **`-Rollback` only reverts GC. ES and NQ have no rollback image unless you make one (#125).**
  `$Services` (`deploy.ps1:29-33`) lists `booksmart`, `watchdog`, `rithmic-bridge`. It drives the
  pre-build `:rollback` snapshot, the `:<sha>` recovery tag, the crash-loop health gate *and* the
  `-Rollback` path — but `up -d` replaces `booksmart-es`/`booksmart-nq` anyway, and those run their
  own image repos. Two of three products deploy unguarded. Until #125 lands, snapshot them by hand
  **before** the build:
  ```powershell
  foreach ($p in @(@("booksmart-booksmart-es-1","booksmart-booksmart-es"),
                   @("booksmart-booksmart-nq-1","booksmart-booksmart-nq"))) {
      docker tag (docker inspect $p[0] --format "{{.Image}}") "$($p[1]):rollback"
  }
  ```

- [ ] **Recreating `timescaledb` costs tape, and the trade half never comes back.** Measured
  2026-08-11, recreating `timescaledb` + `nats` to land their port mappings: the DB was refusing
  connections for a few seconds and the batch writer dropped **ES 64 rows and NQ 377 rows before
  commit**, with a CRITICAL `coverage.ingest_loss_events_overflow` on GC. That is inventory item
  **#156** doing exactly what it says: `_drain()` removes rows before any statement runs and the
  except branch counts and continues, with no retry and no dead-letter. `minute_bars` heal on their
  natural-key upsert, **trades do not**. `data_coverage` force-closes and preserves the window as a
  gap, so the hole is visible rather than silent, but it is a permanent hole.
  Do infra recreates in the 17:00-18:00 ET maintenance break, not mid-RTH, unless the reason is
  urgent. The apps otherwise recover on their own: the container keeps its IP (`172.18.0.2`), NATS
  resubscribes automatically, and writes resume without intervention.

- [ ] **Infra brought up WITHOUT the caddy overlay gets recreated by the next `deploy.ps1`. That is
  what triggers the note above.** Measured 2026-08-12. `deploy.ps1:16` always composes
  `-f docker-compose.yml -f deploy/docker-compose.caddy.yml`, and the overlay is not inert for
  infra: it applies `ports: !reset []` to `nats` and `timescaledb`
  (`deploy/docker-compose.caddy.yml:29-33`) as the P10 §6.6 security boundary, because NATS runs
  with no auth and Timescale on the default password, so neither may publish a host port in
  production. The two invocations therefore resolve to genuinely different service definitions,
  produce different `com.docker.compose.config-hash` labels, and compose recreates on the mismatch.
  Compose is behaving correctly. The tape still goes in the hole.
  It cost roughly **65,050 rows on 2026-08-12** (GC 6,137 / ES 19,707 / NQ 39,206 dropped before
  commit), far above the 441 of the 2026-08-11 precedent, because Postgres ran crash recovery
  (`Consistent recovery state has not been yet reached`) and stretched the refusal window to about
  12 s. Read that as an upper bound rather than a measurement: those are cumulative in-process
  counters since the roughly 14:12 start, and they were not proved zero beforehand.
  Check before you deploy. Any mismatch means that service WILL be recreated:
  ```bash
  export CADDY_DOMAIN=localhost
  for s in timescaledb nats; do
    want=$(docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml \
             --env-file .env.prod -p booksmart config --hash=$s | awk '{print $2}')
    have=$(docker inspect booksmart-$s-1 \
             --format '{{index .Config.Labels "com.docker.compose.config-hash"}}')
    [ "$want" = "$have" ] && echo "$s OK" || echo "$s WILL BE RECREATED"
  done
  ```
  Run it in Bash, not PowerShell: PS 5.1 strips the inner double quotes and `docker` fails with
  `template parsing error: function "com" not defined`.
  **That loop is scoped to those two services on purpose. Do not extend it to `booksmart` or
  `rithmic-bridge`. Measured 2026-08-20.** Run against the two build services, the same comparison
  reports the overlay form differing on both, which reads as "the overlay recreates the bridge and
  the app as well". It does not: `up -d --dry-run` on the overlay form returned `Running` for all
  four containers in the same minute. So for a service carrying a `build:` block, the hash covers
  something compose does not compare when it decides to recreate. The exact field is not
  established here and does not need to be, because the question was never the hash's to answer:
  **`docker compose ... up -d --dry-run <service>` reports the decision itself rather than an input
  to it**, needs no per-service loop, and is the instrument to reach for first. The hash loop stays
  because it is cheap and it is correct for the two infra services, which are the two that cost
  tape. Full record: **D302**.
  The `docker inspect` half does run in PowerShell, which matters when Bash is unavailable:
  `(docker inspect booksmart-nats-1 | ConvertFrom-Json).Config.Labels.'com.docker.compose.config-hash'`
  reads the JSON instead of the Go template, so PS 5.1 never sees the inner quotes.
  **The direction of the hazard is the bare `up -d`, not the deploy.** Bringing infra up from the
  base file alone re-publishes `5432`, `4222` and `8222` to the host, which is the exact hole P10
  §6.6 closed; the next `deploy.ps1` then shuts it again and charges you the tape twice. If you
  need host-side psql or a NATS port, take it in the maintenance break and put it back the same
  way. Verified closed 2026-08-12 after deploying `f38ac91-dirty`: `docker ps` shows bare
  `5432/tcp` and `4222/tcp` with no publish prefix, and nothing is LISTENING on the host.

- [ ] **`docker compose up -d` HARD-FAILS on the caddy overlay, and that is T13 confirmed, not
  latent.** `deploy/docker-compose.caddy.yml:43` is
  `CADDY_DOMAIN: ${CADDY_DOMAIN:?set CADDY_DOMAIN to your public hostname}`. The `:?` form is
  error-if-unset, so compose aborts the whole command rather than interpolating empty. Verified
  2026-08-11: `CADDY_DOMAIN` is absent from `.env.prod` and absent from the shell environment, so
  **set it in the shell before any command that includes the overlay**. The base
  `docker-compose.yml` also carries three error-if-unset vars (the per-product
  `*_TELEGRAM_BOT_TOKEN`), and compose interpolates the entire file even for a service-scoped `up`,
  so `--env-file .env.prod` is mandatory even when targeting one service.
  Two flags to leave OFF for an infra-only recreate: `--build` (it would ship whatever the tree
  currently is), and `--remove-orphans` (caddy is defined only in the overlay, so with the base file
  alone compose treats it as an orphan and would delete the running reverse proxy).

- [ ] **This image holds the Intel page's bias, and the bias reads `OPENCODE_API_KEY`.** The
  name must be in `.env.prod` before the containers are created, written as one line by a
  targeted write that never opens or prints the file. That write stages a recreate of every
  service that declares `env_file: .env.prod`, the bridge included, so read step L7 of
  `tasks/intel-redesign-part2-plan-2026-10-05.md` before `up`: a dry run that shows
  `Recreate` for `timescaledb` or `nats` is a stop. A deploy without the key is safe: each
  bias run is stored as failed and nothing else changes, and the three products can be
  recreated alone once the key is there.

## AFTER

- [x] **T19 / #161 (`cc25aef`) — startup backfill should collapse from ~27 minutes to seconds.
  The prediction is on record and it is falsifiable.** `_live_trades_present` now runs before
  `_fetch_bars`, so a range the live tape already owns is skipped without a history request. On the
  2026-08-12 18:42 start GC fetched 160 chunks in 1600.5 s and discarded 159 of them; ES 164/162,
  NQ 162/161. The counter that makes this readable is new, so its absence means the old image:
  ```bash
  docker compose -p booksmart logs --tail 200 booksmart booksmart-es booksmart-nq \
    | grep backfill.summary
  ```
  Expect `chunks_skipped_live` at roughly the old `chunks_fetched` (about 159 / 162 / 161),
  `chunks_fetched` in the low single digits, and `duration_seconds` an order of magnitude lower.
  No `chunks_skipped_live` field at all → the old image is running and the rest of this note is void.
  Then confirm SVI actually warms sooner, which is the point of the change rather than a side effect.
  `seed.complete` should follow container start by well under a minute instead of 27:
  ```bash
  docker compose -p booksmart logs --tail 400 booksmart | grep -E "seed.start|seed.complete"
  ```
  **The failure to watch for is the opposite one.** If `chunks_fetched` stays high AND
  `chunks_skipped_live` is 0, the ranges are genuinely unrepaired and the backfill is doing real
  work; that is not this change misfiring, it is a different tape state, so read the numbers before
  concluding anything. And `data_coverage` must not gain `source=backfill` rows over ranges the live
  tape owns; the hoist skips coverage on exactly those ranges, so a jump in backfill coverage rows
  would mean the honesty guard was lost:
  ```bash
  docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart -tAc \
    "SELECT instrument, count(*) FROM public.data_coverage
     WHERE source = 'backfill' AND data_type = 'trade'
       AND created_at > now() - interval '1 hour' GROUP BY instrument;"
  ```

  ✅ **RAN 2026-08-13, and the prediction held with room.** Deployed as `395f2ea-dirty`, all
  three products up at `05:24:18Z`. `backfill.summary` on the first start of the new image:
  GC `gaps=162 chunks_fetched=1 chunks_skipped_live=161 duration_seconds=6.393`, ES
  `167 / 3 / 164 / 16.647`, NQ `166 / 3 / 163 / 11.480`, against 1600.5 / 1634.3 / 1596.4 s,
  so **250x / 98x / 139x**. `chunks_failed=0` and `synthetic_trades=0` on all three.
  `seed.complete` follows container start by **44 s (GC), 56 (ES), 36 (NQ)** where it was
  about 1651. ✅ **The honesty guard held, and it is the check that mattered:**
  `data_coverage` gained **zero** `source=backfill, data_type=trade` rows in the hour after
  the deploy, only `backfill/minute_bar` and live rows, so no live-owned range was stamped
  repaired to buy the speed.

- [x] **Confirm the deploy actually landed — image vs HEAD, not exit code.**
  A zero exit does not prove the running image contains your commit. This diff is the only
  proof, and it should print nothing:
  ```bash
  docker exec booksmart-booksmart-1 sh -c "cd /app/src && find . -name '*.py' -exec md5sum {} +" \
    | sed 's/ \*\?\.\// /' | awk '{print $2" "$1}' | sort > /tmp/c.txt
  (cd src && find . -name '*.py' -exec md5sum {} +) \
    | sed 's/ \*\?\.\// /' | awk '{print $2" "$1}' | sort > /tmp/h.txt
  join /tmp/c.txt /tmp/h.txt | awk '$2!=$3{print "STILL UNDEPLOYED: "$1}'
  ```
  Note `/app/src` is **not** a bind mount (only `skills`, `config` and `D:/booksmart-data`
  are), so this genuinely compares the image against the working tree.

  ✅ **RAN 2026-08-13. The image is exactly `395f2ea`, and the check needs a caveat on this
  tree.** All 222 `.py` files under `/app/src` were hashed against the working tree: 220 match
  byte for byte and 2 differ, `indicators/svi/config.py` and `products/templates.py`. Both are
  the OTHER session's uncommitted edits, written at 05:35 and 05:36 UTC, eleven minutes after
  the deploy. Hashed against `395f2ea` instead, both match the container exactly, so nothing
  is undeployed. 📌 **The command as written compares the image to a tree a second session is
  actively editing, so it reports that session's work in progress as `STILL UNDEPLOYED`.**
  Diff against the deployed commit rather than the working tree, or read every hit against
  `git status` before believing it.

- [ ] **T3 (`69d9d9b`) changes what ends a bridge session. Read three log events, not one.**
  The bridge no longer reconnects on a slow heartbeat reply; it reconnects when NO frame of any
  kind has arrived for 1.5x the server-supplied interval, so 90s at the usual 60s. Three events
  say whether that landed and whether it was right:
  ```bash
  docker compose logs --since 2h rithmic-bridge \
    | grep -E "heartbeat_loop_started|heartbeat_timeout|heartbeat_unanswered"
  ```
  `heartbeat_loop_started` must appear once per connection and now carries `StaleThresholdMs`;
  if that field is missing, the old image is still running and the rest of this note is void.
  `heartbeat_timeout` should get RARER, because a link carrying ticks can no longer be torn down
  for a late reply. It must not vanish entirely over a period that includes a real outage; that
  would mean the watchdog stopped watching rather than stopped over-firing.
  `heartbeat_unanswered` is new and is the diagnostic the old timeout used to provide. Seeing it
  without a nearby `heartbeat_timeout` is the intended case: the reply was late, the tape kept
  flowing, the session survived. A long run of it with no frames at all is the shape to escalate.
  Measured basis for the change: 852 heartbeats over 19.7h ran p50 33.2ms, p99 18.0s, max 101.2s,
  with five replies past 30s that still arrived.

- [x] **MEASURED 2026-08-10T03:30Z, and the prediction below was answered by a route it did not
  anticipate. The deploy never ran, so ROUND ONE was live through the whole reopen.** Read this
  before acting on the note underneath it.

  **Round one declined nothing.** Zero `feed_stale` and zero `slot DECLINED` lines on all three
  products across the full retained log, `2026-08-09T11:25Z` to `2026-08-10T03:31Z`, which spans
  both the ES/NQ 20:30 halt and the 22:00 Globex reopen. Positive control: 3025 / 3092 / 3590 total
  log lines and **34 specialist live-loop evaluations per product** in that window, so this is a real
  absence and not an empty-output false pass.

  **The mechanism is that the slot never reaches the gate.** The 22:00 slot logs
  `Specialist live loop: skip slot=2026-08-09T22:00:00+00:00 reason=no_current_bias`, so it is
  short-circuited by the brief-currency check well before the feed-stale gate is consulted. The
  council said exactly this and called R2's benefit at the reopen "observability"; the claim that
  round one would have muted all three products at 22:00 was an overstatement of it, and the
  measurement refutes it.

  **What this does and does not change.** Round two is still correct and still worth shipping: it
  adds the break-boundary exemption and, in the other direction, an uptime bound so a feed that has
  never ticked eventually declines instead of passing forever. But the *urgency* attached to this
  deploy was not a property of the system. Do not re-derive it. The remaining reason to deploy is
  ordinary: #151's two halves need to ship together.

  Original note, kept because its check is still the right one to run after the deploy:

- [ ] **#150: the feed-stale gate runs for the FIRST time at the 22:00 UTC reopen. Watch that slot.**
  The gate shipped at `49004b6` and has not executed once, because Globex was shut the whole time
  between. `3d6b12a` then added two exemptions it was missing. Nothing about either commit has been
  observed in production, so this is the check that replaces the observation nobody could make.
  The prediction is on record and it is falsifiable: at the 22:00 UTC slot the gate declines
  **nothing** on any of the three products, because the reopen is inside the 120 s break-boundary
  exemption. Round one would have declined all three. Run this a few minutes after 22:00 UTC:
  ```bash
  docker compose logs --since 2026-08-09T21:55:00Z booksmart booksmart-es booksmart-nq \
    | grep "slot DECLINED" | grep feed_stale
  ```
  **Correct result is no output at all.** Note the trailing `Z`: a naked timestamp is read as
  LOCAL time by `docker logs`, which silently shifts the window.
  Any `age=never` line means the process-uptime bound fired, so that container restarted within
  120 s of the slot and never received a tick. Any `age=<number>s` line at 22:00 means the
  break-boundary exemption did NOT work and the prediction above is refuted: capture the line and
  stop, because every such slot is a directional signal that was muted.
  Then confirm the opposite failure is not happening either. Through the session, the gate should
  decline **something** during a genuine outage and nothing otherwise, so a run of hours with zero
  `slot DECLINED` lines AND zero emissions means look at the emission path, not at this gate.

- [x] **#151: the bridge image and the booksmart image carry two halves of one change. Ship both.**
  `5ab596b` splits `trade_dropped_invalid` in the C# bridge; `c185bdd` teaches the Python side to
  read the five new counters. Neither half is useful alone, and each fails **quietly** in its own
  direction: rebuild only `booksmart` and the five keys read `0` forever, because the bridge never
  publishes them and `.get(name, 0)` supplies the default; rebuild only `rithmic-bridge` and the
  counters are correct but nothing exports them. Zero is the same value a healthy feed would show
  for a genuinely absent condition, so neither failure announces itself. Confirm both services were
  rebuilt in this deploy before reading anything below.

  ✅ **RAN 2026-08-12. T1 is answered and the bridge is NOT where the tape is lost.** Full numbers
  and the reproduction live in `docs/work-inventory.md` under **T1 (D169)**. Both halves were
  confirmed present in the running images first (bridge image built 08-10 04:27Z, booksmart
  08-10 09:00Z, each after its own commit). The check as originally written below had three defects,
  fixed here so the next reader does not lose the time again.

  **Do not use `--since`.** On this host it returned **0 lines total**, not 0 matches, which reads as
  "the event is not emitting" when the event is perfectly healthy. `--tail` above roughly 200 is also
  unsafe on `booksmart`: it crosses a log-rotation boundary and silently drops the NEWEST lines
  (`--tail 200` ended 08-12 12:09; `--tail 2000` ended 08-11 16:46, omitting today entirely).

  ```bash
  # Every counter at one instant, including options_trade_count and options_subscribed_count,
  # which the Python log event does NOT carry. One-shot rithmic.status subscriber.
  docker compose -p booksmart exec -T booksmart python -

  # The Python-side series, for rates over time. Keep --tail at or below 200 on this service.
  docker compose -p booksmart logs --tail 200 booksmart | grep pipeline_observability | tail -1
  ```

  **First, the identity.** It closes exactly: residual **0**, measured on `rithmic.status`. But it
  cannot be closed from the log line this note originally pointed at, because
  `large_trade.pipeline_observability` omits `options_trade_count`. A frame that never decoded is
  *not* in this population; it appears only as `rithmic.decode_error`, measured at **0** across a
  contiguous 18.4 h window, alongside `unhandled_template` at 0 and NATS drops and publish errors
  at 0.

  **Second, the T1 answer, and the interpretation rule that used to sit here was wrong.** It assumed
  these counters describe the futures tape. They do not. `HandleTrade` (`MessageRouter.cs:145-147`)
  handles every `LastTrade` frame, futures and options alike, and the split happens only later in
  `PublishTrade` (`NatsPublisher.cs:129-137`), so the option chain is pooled into
  `trade_frames_received` and into all five drop counters. The GC chain is re-subscribed by underlying
  and expiration roughly every 5 minutes, and each strike that has never traded returns price 0 and
  size 0, landing in `flagged_no_data`. That accounts for **66.5 percent of all frames**. Strip it and
  the bridge accepts **59.8 percent** of genuine futures frames, dropping 37.3 percent as frames the
  vendor itself un-flagged as prints. So a large `flagged_*` does **not** make the bridge the culprit.
  Check whether it moves as a *rate* before reading it as loss; it does not, sitting at exactly 0
  between chain bursts.

- [x] **#139 — the two `HEATMAP_` env overrides must be GONE from all three product containers.**
  They were removed from `.env.prod` on 2026-07-29 but that file resolves at container **CREATE**,
  so the change was inert until this deploy recreated them. An env var outranks the template
  (`config.py:_pick`, env > template > default), so while either survives, the yaml values below
  are dead letters and #143/D168 did nothing. Run **exactly this** — the `sed` is not optional,
  it is what keeps the rest of the environment out of your terminal:
  ```bash
  for c in booksmart-booksmart-1 booksmart-booksmart-es-1 booksmart-booksmart-nq-1; do
    echo "== $c"
    docker inspect $c --format '{{range .Config.Env}}{{println .}}{{end}}' \
      | sed 's/=.*/=<redacted>/' | grep HEATMAP_
  done
  ```
  **Correct result is no `HEATMAP_` lines at all** (just the three `==` headers). Any line printed
  → the container was not recreated, or the key is still set. Do not print the file to find out.

  ⚠️ **THAT PASS CRITERION EXPIRED ON 2026-08-24 AND IS NOW UNREACHABLE. Corrected in place
  2026-09-01, kept rather than deleted because the check reads as FAILING when it is passing, and
  the next session will re-derive this the same way I just did.** Row 9a put
  `HEATMAP_STORE_ENABLED: "true"` into all three product `environment:` blocks
  (`docker-compose.yml:53`, `:129`, `:188`), and NQ carries two more from the live-wire work
  (`:205` `HEATMAP_LIVE_ENABLED`, `:206` `HEATMAP_SAMPLE_INTERVAL_MS`, with `:202` explaining that
  the wire and the store are different things). Those are compose `environment:` values, which per
  **D340** outrank `env_file` permanently. So "no `HEATMAP_` lines at all" cannot be true again,
  however many times the containers are recreated, and a session running the command verbatim gets
  a false alarm.

  ✅ **CLOSED 2026-09-01 after the `5f29deb4` deploy, on two measurements rather than on the line
  count.** First, the source of every surviving name is compose and not the env file: `.env.prod`
  mentions `HEATMAP_` five times, at `:166-170`, and **all five are `#`-commented**
  (`HEATMAP_TOP_N_PER_SIDE`, `HEATMAP_HILO_SESSION_DAYS`, `HEATMAP_HILO_DAILY_DAYS`,
  `HEATMAP_HILO_WEEKLY_WEEKS`, `HEATMAP_HILO_MONTHLY_MONTHS`), so no `HEATMAP_` key is set there at
  all, and **not one of those five is any of the three names actually in the containers**. Second,
  and this is the half that settles it, the consequence check below returns `45`, which by its own
  wording is what "an env override survived" would have refuted. Names only, redacted at the point
  of use; the file was never opened.

  🔑 **The rewritten criterion, for anyone running this again: the set must be exactly
  `HEATMAP_STORE_ENABLED` on all three, plus `HEATMAP_LIVE_ENABLED` and
  `HEATMAP_SAMPLE_INTERVAL_MS` on NQ alone. A SIXTH name, or either NQ name appearing on GC or ES,
  is the finding.** `grep` does not exist in PowerShell, so the block above is Bash-only; the
  PowerShell form redacts before it filters:
  ```powershell
  foreach ($c in 'booksmart-booksmart-1','booksmart-booksmart-es-1','booksmart-booksmart-nq-1') {
    "== $c"
    docker inspect $c --format '{{range .Config.Env}}{{println .}}{{end}}' |
      ForEach-Object { $_ -replace '=.*','=<redacted>' } |
      Where-Object { $_ -like 'HEATMAP_*' }
  }
  ```

- [x] **D168 — ES `min_cluster_volume` must read 45 in the running process.**
  `clustering.py:448` gates a persistent zone on `avg_total_volume >= min_cluster_volume`, so this
  is the block detector's admission test; at the old 500 an ES level had to carry 100× GC's volume
  to register at all. `./config` is a bind mount, so the yaml is already in the container — this
  checks that nothing upstream overrides it:
  ```bash
  docker exec booksmart-booksmart-es-1 python -c "from booksmart.products.profiles import load_profile; from booksmart.products.templates import load_template; from booksmart.config import load_heatmap_config; print(load_heatmap_config(load_template(load_profile('config/profiles/es-draft.yaml').instance.template)).min_cluster_volume)"
  ```
  Must print `45`. Prints `500` → the image is stale; prints anything else → an env override
  survived, see the `HEATMAP_` check above. Expect ES to start showing block-classified levels
  where it showed none; that is the intended effect, not a regression.

  ✅ **PASSED 2026-09-01 after the `5f29deb4` deploy: prints `45`.** Run from PowerShell, since a
  container-side absolute path is rewritten by MSYS when the same command goes through Git Bash.
  This is also what closes #139 above: the note's own wording makes any value other than `45` the
  signature of a surviving env override, so a correct read here rules one out by consequence
  rather than by counting environment lines.

- [ ] **NO-LLM SWITCH (`51ce0ab`) — every directional signal must carry a stop. Check this first.**
  This deploy takes the LLM off the signal path (`AI_BRIEF_MODE` now defaults to `mech`) and darkens
  the specialist lane (`AI_SPECIALIST_ENABLED=false`). The brain was the ONLY producer of the trade
  plan, so a new mechanical filler supplies stop/targets from the live 15-minute range. **It is
  wired into exactly one call site and its reachability under `mech` mode was never verified**, so
  the failure mode is signals emitting with no stop at all. Read a few directional signals:
  ```bash
  docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart -tAc \
    "SELECT instrument, signal_type, payload->>'stop_loss' AS stop_loss
     FROM booksmart_data.signals
     WHERE signal_type IN ('LONG','SHORT')
       AND generated_at > now() - interval '6 hours'
     ORDER BY generated_at DESC LIMIT 10;"
  ```
  Every row must have a non-NULL `stop_loss`. **A NULL means the filler is unreachable — set
  `AI_BRIEF_MODE=shadow`, recreate, and report it.** Full risk list, including two unverified key
  guesses and an unresolved question about whether specialists feed the live loop:
  `docs/no-llm-switchoff-2026-07-30.md`. The `brief_mode` fixtures and clean-default snapshot have
  now been reconciled; the test suite must be green, and any red failure is unexpected.

- [ ] **#141 — `up -d` ZEROES the overflow counters. A fresh 0 is not a fix.**
  `queue_overflow_drops` is an in-process integer initialised in `nats_feed.py:169`, so every
  recreate resets it to 0 and it climbs again only under load. **This deploy contains no fix for
  #141** — the ruling is still open. Reading a low or zero count in the first hours and concluding
  the drops stopped is the specific mistake to avoid; ES was measured losing 507 trades
  permanently in 3 hours. Judge it against elapsed uptime, not against zero:
  ```bash
  docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart -tAc \
    "SELECT DISTINCT ON (instrument)
            instrument, time, value AS queue_overflow_drops
     FROM public.system_metrics
     WHERE component = 'feed'
       AND metric_name = 'queue_overflow_drops'
       AND time > now() - interval '6 hours'
     ORDER BY instrument, time DESC;"
  ```

- [ ] **#68 — read the feed-consumer watchdog's own lines; silence here is the GOOD outcome.**
  The probe shipped in `79e213a` and reports the parked `await` chain when the consumer takes no
  events. Two distinct lines matter:
  ```bash
  docker logs booksmart-booksmart-es-1 --since 30m 2>&1 | grep "Feed consumer"
  ```
  `watchdog armed` = the probe is running (this one must appear, or the probe never started).
  `has taken no events` = it caught a stall and the multi-line stack after it names the frame —
  **capture that stack verbatim, it is the entire point of #68.** Armed with nothing after it
  means no stall occurred, which is a real result and not a failed check.

- [x] **RETIRED 2026-07-29 — #126 landed (`79dcd0f`).** `deploy.ps1:667` now dials
  `http://127.0.0.1:2019/config/`, matching caddy's v4-only admin bind, so the smoke is a real signal
  again and a warning here means something. The edge check below is still the better proof that the
  swapped SPA is being served — keep running it, just not because the smoke is broken. Original note:
  **The caddy smoke ALWAYS warns. Ignore the warning; check the edge yourself (#126).**
  `deploy.ps1:634` dials `http://localhost:2019/config/` inside the caddy container. `localhost`
  resolves to `::1` there while caddy binds its admin API on `127.0.0.1`, so it is refused on every
  deploy regardless of caddy's health. Until #126 lands, verify the edge directly — this is the
  check that actually proves the swapped SPA is being served:
  ```powershell
  curl.exe -sk -o NUL -w "HTTP %{http_code}`n" https://localhost/
  curl.exe -sk https://localhost/ | Select-String -Pattern "index-[A-Za-z0-9_-]+\.js" -AllMatches |
      ForEach-Object { $_.Matches.Value }   # must match frontend/dist/assets/index-*.js
  ```

- [x] **S41 — the news country filter must start persisting rows.**
  The deployed image filtered on `COUNTRIES = {"USD"}`; HEAD widens it to
  `{"USD","EUR","GBP","JPY"}`. `booksmart_data.news_items` sat at **0 rows** because the
  measured week's 11 high-impact events were all CAD/NZD/GBP/AUD/EUR and none survived the
  filter, so `_persist_events` was handed an empty list every refresh. After deploy:
  ```bash
  docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart \
    -tAc "SELECT count(*), max(fetched_at) FROM booksmart_data.news_items;"
  ```
  Still 0 an hour past the next calendar refresh → S05 Phase 2 is still broken; do not close it.

- [x] **S45 — stdlib log records must carry timestamp/level/logger.**
  The deployed `core/logging.py` has no `foreign_pre_chain`, so 92,192 of 93,248 lines render
  as a bare `{"event": ...}` with no way to date them. After deploy this should be ~50/50, not
  ~1/50:
  ```bash
  docker logs booksmart-booksmart-1 --tail 50 | grep -c '"timestamp"'
  ```

- [x] **M0b — VERIFIED 2026-07-28. Retired, but note the query below is the wrong shape.**
  It reads 11 rows / 6 messages, which looks like a partial failure and is not. The 5 NULLs are
  `NO_CURRENT_SPECIALIST_BIAS` and `SPECIALIST_LIVE_SLOT_UNSERVED` — mechanical outcome classes with
  no exception to record. Every row whose `error_class` is a real exception carries a message (6/6).
  Group by `error_class` before judging: `... GROUP BY error_class, (error_message IS NOT NULL)`.
  `signals/attempts.py` is byte-identical between the running image and HEAD, so M0b shipped in
  the 2026-07-25 07:57 image. All 1,038 `PIPELINE_ERROR` rows still have `error_message IS NULL`
  because the last attempt of any kind was 2026-07-24 20:52 UTC — eleven hours *before* that
  image existed. They predate the fix; they are not evidence it failed. The first
  `PIPELINE_ERROR` after the next session is the verdict:
  ```bash
  docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart -tAc \
    "SELECT count(*), count(error_message) FROM booksmart_data.signal_attempts
     WHERE outcome='PIPELINE_ERROR' AND created_at > now() - interval '6 hours';"
  ```
  Rows present but `count(error_message)` still 0 → **M0b is broken**, and that is a defect to
  raise, not a thing to keep waiting on. This matters: `PIPELINE_ERROR` ran at 14% of attempts
  on 07-21 and ~70% on 07-23/07-24, and nothing currently explains the jump.

- [ ] **S09 — the veto now fails CLOSED on GC. Watch that it does not mute the product.**
  GC runs `emission_decision: enforce`, so a veto that cannot run now blocks the signal instead
  of passing it. The chain is short — `deepseek-v4-flash` primary, then `qwen3.7-plus@alibaba`,
  then a free OpenRouter Nemotron — and if every leg fails, GC stops emitting **silently**. The
  402s that motivated this note are resolved (see the retired DeepSeek note above), so the risk is
  now an outage rather than an empty balance; the failure mode and this check are unchanged.
  ```bash
  docker logs booksmart-booksmart-1 --since 2h 2>&1 | grep -c "could NOT RUN"
  ```

- [ ] **S42 — expect fewer GC emissions.** The emission band floor moved 2.0 → 2.5. A drop in
  emission count is the intended behaviour, not a regression. Do not chase it.

- [ ] **Re-read the Telegram monitoring thread for the first few minutes.** Heartbeat and
  startup errors surface there before they surface anywhere queryable.

- [ ] **The Intel page's bias: the key's name is in each product container, and each product's
  first bias run is answered.** Step L9 of `tasks/intel-redesign-part2-plan-2026-10-05.md` has
  the commands. Read the name `OPENCODE_API_KEY` in the three product containers through a
  redaction, names only. Then read `booksmart_data.outlook_runs`: each product's first
  scheduled `30m` row has `status` `answered`. A row with another status and an `error`
  means the key or the route, not the page. A row is readable 150 s or more after a
  half-hour close inside market hours, so after a deploy in the daily break the first one
  follows the 18:30 New York close.
