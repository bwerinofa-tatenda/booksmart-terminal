# Keeping it alive + census research (against 777361c0)
STATUS: complete (2026-10-02, read-only leg; nothing in the tree changed except this file)

Evidence convention: `file:line` cites the working tree at `777361c0`. "cmd" means a command run
in this leg; the command is given. Live-state readings (scheduled tasks, container list, backup
directory) were taken at 2026-10-02 14:56Z with read-only commands.

Tally: 31 claims checked. 14 hold, 15 changed, 2 gone, 0 unsettled inside the district. Six edges
checked: 4 hold, 1 changed, 1 holds with a wording fix. Three items could not be settled from the
tree and are listed at the end.

---

## Node: profiles (Product profiles)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| One codebase serves three markets through a per-product profile | holds | Each process loads exactly one profile named by `BOOKSMART_PROFILE`, which is required; there is no implicit gold boot | `src/booksmart/products/profiles.py:364-378`; `docker-compose.yml:6,106,170` |
| "Each product carries its own thresholds, its own session rules and its own skill paths" | changed (imprecise) | Three layers, not one. The **profile** (`config/profiles/*.yaml`) carries product id, template path, mode, the Telegram thread whitelist and feature flags. The **template** (`config/templates/*.yaml`) carries thresholds and skill paths. The **product spec** in code (`products/gc.py`, `es.py`, `nq.py`) carries session hours and symbology | `profiles.py:92-140`; `products/templates.py:45-262`; `products/base.py:21,688` |
| Built: `src/booksmart/products/` with three YAML templates in `config/templates/` | holds, incomplete | Also three profiles in `config/profiles/`: `gc.yaml`, `es-draft.yaml`, `nq-draft.yaml`. The node never names them, and they are what compose selects | cmd `ls config/profiles config/templates` |
| A test pins the template count at exactly three | holds | `assert len(templates) == 3` over `TEMPLATES_DIR.glob("*.yaml")` | `tests/test_svi.py:742-752` |
| files: `products/profiles.py`, `config/templates/` | changed | Add `config/profiles/`, `src/booksmart/products/templates.py`, `src/booksmart/products/registry.py` | above |
| cond warn: `config/` is bind-mounted live; deleting a template ahead of the image caused an incident | holds | Mounted into the three products **and** the watchdog (`./config:/app/config`). AGENTS.md "Premise traps" still carries the 2026-08-14 incident | `docker-compose.yml:88,161,268,288` |

New facts a `cond` should carry:

- **The thread map is a whitelist** (`note`). A delivery category missing from a profile is suppressed at the bot's send point. All three profiles whitelist only `briefs`, `signals`, `news`, `monitoring`, `monitoring_critical`. `profiles.py:18-22,381-406`; `config/profiles/*.yaml:14-18`.
- **Naming an unknown category crash-loops the product** (`warn`). `_parse_threads` raises on a category the running image does not know, and the file is on the live mount, so a profile edit ahead of its image takes all three products down at their next process start. `profiles.py:244-253`.
- **All three profiles are `mode: live`, `emission_decision: enforce`, `archetype_construction: shadow`** (`note`). The last one is the single shadow setting left (AGENTS.md, D615). `enforce` for construction is refused at load. `profiles.py:218-225`; `config/profiles/*.yaml`.
- The ES and NQ files are still named `-draft` though both are live. Naming only; a reader should not take "draft" as "not running".

Edges:
- `profiles -> prompt` "template": **holds**. `prompt_builder.py:260-262` calls `load_product_template(spec)`, which resolves the profile's template (`templates.py:436-460`).
- `profiles -> feeds` "per product": **holds in substance**. `core/active_instrument.py:235-237` reads the profile to pick the product spec the feed subscribes for; `main.py:2374-2377` loads profile then template at boot. A truer picture is `profiles -> runtime` (the boot applies the template to every indicator through `apply_template`, `templates.py:584`), with feeds one consumer among many.
- Missing edges: `profiles -> telegram` (the thread whitelist decides what is delivered at all) and `profiles -> mon` (the watchdog loads the profile, `monitoring/watchdog.py:51-53`).

Proposed text:
- does: "What makes one codebase serve three markets. Each process is started with one profile, which names its product, its Telegram topics and its feature switches, and points at a template holding that product's thresholds and skill files."
- built: "Three profiles in config/profiles/ (gc, es-draft, nq-draft; all three are live despite the names), each pointing at one of three templates in config/templates/. Session hours and contract symbology live in code, in src/booksmart/products/. A test pins the template count at exactly three. The profile's Telegram map is a whitelist: a category it does not list is never sent."
- files: `config/profiles/`, `config/templates/`, `src/booksmart/products/profiles.py`, `src/booksmart/products/templates.py`, `src/booksmart/products/registry.py`
- cond: keep the existing warn; add the unknown-category warn and the whitelist note above.

---

## Node: sched (Scheduler)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Runs things that happen at a time: session opens, briefs, rolls, housekeeping | holds | See the job list below | `main.py` job registrations |
| "An APScheduler instance started from main.py alongside the socket server and monitoring" | holds | The wrapper class is `Scheduler` in `core/scheduler.py` (APScheduler `AsyncIOScheduler`, coalesce on, one instance per job, 60 s misfire grace). Built at `main.py:3747`, started at `main.py:6490` right after `monitoring.start()` | `core/scheduler.py:27-48`; `main.py:3747,6488-6490` |
| "It drives the killzone check every thirty seconds" | **gone** | No scheduler job touches killzones. The 30-second session poll is two plain asyncio loops in `main.py` that sleep 30 s: `killzone_ws_loop` (publishes the current session to the bus for the dashboard) and `session_monitor` (detects a session change, resets session delta, refreshes levels and candles) | `main.py:5904-5924`, `main.py:6077-6125`; cmd grep of every `scheduler.add_` in `src/` shows no killzone job |
| "the daily calendar refresh" | holds | `calendar_daily`, cron 00:mm UTC, minute staggered per product | `main.py:125-130` |
| "the pre-killzone briefs, which are rebuilt as jobs whenever the session state changes" | **gone** | There are no pre-killzone brief jobs. Briefs are an hourly cron (`hourly_market_brief`, hours 0-23), a session-open brief (22:00/23:00 UTC by daylight time), and a Sunday weekly brief (10:00 UTC), plus two catch-up interval jobs. Only the name `pre_killzone_safety_rebuild_minutes` survives, as the interval of the weekly-brief catch-up | `main.py:24,30,5192-5250` |
| files: `src/booksmart/main.py` | changed | Add `src/booksmart/core/scheduler.py` | above |
| cond: empty | changed | See below | |

The real job list (cmd: `Grep "scheduler\.add_" src/booksmart`):

| job id | when (UTC) | what | line |
|---|---|---|---|
| `hourly_market_brief` | every hour :00 | the market brief | `main.py:5199` |
| `session_open_brief_dst/_std` | 22:00 and 23:00, one discards itself | session-open brief | `main.py:5205-5210` |
| `weekly_brief_sunday_midday_cat` | Sun 10:00 | weekly brief | `main.py:5192` |
| `weekly_brief_catch_up` | every 15 min | regenerate a missed weekly brief | `main.py:5240` |
| `live_bias_catch_up` | every 5 min | regenerate when no current bias exists | `main.py:5246` |
| `options_fetch` | interval, phase-offset per product | CBOE options poll (ES, NQ) | `main.py:4461` |
| `calendar_daily`, `weekly_macro_schedule`, `breaking_news_dst/_std`, macro-actual date jobs | 00:mm, Mon 00:10, 21/22:00, release days | economic calendar | `main.py:125-152,4536` |
| `signal_attempts_digest`, `specialist_findings_digest` | 00:10, 00:12 | daily digests to Telegram | `main.py:4574,4594` |
| `svi_reset_*`, `delta_reset_*` | 21:00/22:00 | session resets | `main.py:4744-4745,4806-4807` |
| `uoa_eod_*`, `oi_eod_*` | 21:05/22:05, 21:12/22:12 | end-of-day options volume and open interest | `main.py:4666-4667,4703-4704` |
| `roll_gate_dst/_std` | 21:15/22:15 | the volume-crossover contract roll gate | `main.py:179-180,5011` |
| data coverage audit | 02:00 | coverage audit | `main.py:5005` |
| retention reconcile | Sun 02:15 | retention policy reconcile and plain-table prune | `main.py:5012` |

Edges:
- `sched -> briefs` "on the clock": **holds** (`main.py:5192-5250`).
- `sched -> kz` "every 30s": **changed**. The scheduler never calls the killzones. Direction and owner are wrong: a plain loop in the runtime polls the killzone clock every 30 s. Redraw as `runtime -> kz` ("polls every 30s"), or drop it. The only scheduler-to-killzone link is a helper import: the paired `_dst`/`_std` jobs use `killzones.scheduler._is_dst_active` to decide which of the two fires is real (`main.py:164-166`).
- Missing edges that exist: `sched -> optfeeds` (options poll), `sched -> news` (calendar refresh), `sched -> svi` and `sched -> delta` (session resets), `sched -> uoa` (end-of-day volumes), `sched -> telegram` (daily digests).

Proposed text:
- does: "Runs the things that happen at a time rather than on an event: the hourly and session-open briefs, the daily session resets, the options poll, the calendar refresh, the contract roll check and housekeeping."
- built: "An APScheduler instance wrapped by Scheduler in core/scheduler.py and started from main.py next to monitoring. About twenty jobs. It has no time zone, so every job tied to the CME session close is registered twice, at 21:xx and 22:xx UTC, and the one that daylight saving makes wrong discards itself. A missed brief or reset is caught by a missed-job listener and run late rather than skipped."
- files: `src/booksmart/core/scheduler.py`, `src/booksmart/main.py`
- cond (note): "The paired 21:00 and 22:00 jobs are deliberate. Removing the 'duplicate' breaks every session-close job for half the year." Evidence `main.py:155-166`.
- cond (note): "The roll gate runs here daily, but all three products currently carry a hand-written contract pin that wins over it, so the job moves nothing." Evidence `docker-compose.yml:26,113,177` and `:77,150,257` (GC armed but pinned; ES and NQ off and pinned).

---

## Node: mon (Monitoring)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Watches heartbeats, metrics, alerts | holds | | `monitoring/service.py:1-10` |
| Built: `src/booksmart/monitoring/`, structured JSON logging on stable event keys | holds, thin | Nine files. `service.py` (1,441 lines) is the in-process collector; `watchdog.py` is a separate process; `consumer_stall.py` names the await a stuck feed consumer is parked on; `heap_census.py` counts what the process is holding; two digest modules | cmd `wc -l src/booksmart/monitoring/*.py`; `service.py:37-38`; `main.py:6567-6569` |
| cond: empty | changed | See below | |

What it does today, each read from the file:
- Every 30 s it collects process, feed, bridge, options, recorder and database readings, writes them to `system_metrics`, and checks about twenty threshold rules; a rule must hold for 120 s before it alerts, then stays quiet for 10 min (`service.py:126-338,576-623,1198-1265`).
- A Telegram heartbeat every 5 min during market hours (`service.py:339,625-632`).
- Feed, bridge and options rules are switched off while the market is closed (`service.py:606-622`).
- Two tape alarms that read the stored record rather than a process's opinion of itself: `db.tape_stalled` (bars arriving, tape not, 3 h) and `db.tape_dark_against_peers` (this product dark 45 min while another product prints; D580) (`service.py:70-123,144-161`).
- CRITICAL alerts route to their own topic (`monitoring_critical`, 24088) and fall back to the monitoring topic if unset (AGENTS.md Conventions; `config/profiles/*.yaml:18`).

Edges:
- `mon -> telegram` "alerts": **holds** (`service.py:1291-1295`, `_bot.broadcast_monitoring`).
- Missing: `mon -> pg` (every cycle persists to `system_metrics`, `service.py:596-599`, and reads tape freshness back, `:913-1019`); `pg -> watchdog` (the dead-man reads the heartbeat row).

Proposed text:
- does: "Watches the system watching the market. Every 30 seconds it measures the feed, the bridge, the database and its own process, stores the readings, and sends an alert when one stays bad for two minutes. It also posts a heartbeat every five minutes while the market is open."
- built: "src/booksmart/monitoring/. MonitoringService runs inside each product process. Two of its alarms read the stored tape instead of trusting any process: one fires when bars arrive but the tape does not, the other when this product is dark while another product is still printing. A separate watchdog process is the dead-man switch (see its own node)."
- cond (warn): "A stale heartbeat only proves the product process stopped writing. It does not prove the market data is good; the tape alarms are the ones that do." (mechanism, from the two rules above.)

---

## Node: heal (Auto-heal)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| "A scheduled task on the host that restarts containers when they wedge" | **changed** | It does not watch containers. It probes the **Docker engine** (`docker ps -q`), and when the engine stops answering while Docker Desktop is running, it runs `wsl --shutdown`, waits for Docker Desktop to rebuild the VM, and lets the containers come back on their own restart policy. The only container it restarts by name is caddy, and only if `https://localhost/` does not return 200 afterwards | `scripts/docker_autoheal.ps1:10-22,186-194,353,405-415` |
| `scripts/docker_autoheal.ps1`, run by a Windows scheduled task every five minutes | holds | Task `BookSmartDockerAutoHeal`, state Ready, repetition `PT5M`, policy IgnoreNew | cmd `Get-ScheduledTask -TaskName BookSmartDockerAutoHeal` |
| "through a launcher that keeps it invisible" | holds | The action is `wscript.exe //B //Nologo "...\scripts\run_hidden.vbs" "...\scripts\docker_autoheal.ps1"`. `-WindowStyle Hidden` does nothing on this host | same cmd; `scripts/run_hidden.vbs:1-33,64` |
| files: `scripts/docker_autoheal.ps1` | changed | Add `scripts/run_hidden.vbs`, `scripts/market_window.ps1` (dot-sourced; defines the weekend window) | `docker_autoheal.ps1:125` |
| cond warn: file is read live; a run that reads it mid-edit dies; disable the task around an edit | holds | AGENTS.md "Premise traps" states the same today | AGENTS.md; no later record closes it |
| cond note: "It restarts and never recreates, so uptime is not evidence a container picked up a new image" | holds, reword | It restarts the engine, not containers. The conclusion stands: containers resume with the image they had | `docker_autoheal.ps1:353-403` |

Facts the node lacks (all `note` unless marked):
- **Four guards before it acts**: 3 failed probes 20 s apart; Docker Desktop must be running (a stopped Desktop is treated as deliberate); not between Friday 21:00Z and Sunday 21:00Z (D247); not within 30 min of the last recovery (`docker_autoheal.ps1:35-51,310-334`).
- **It fires during the trading session on purpose** (`warn`). A recovery drops live ingest for the 60 to 90 s the stack takes to return (D129) (`docker_autoheal.ps1:24-28`).
- **It writes one log line per run** to `C:\booksmart-logs\docker-autoheal.jsonl`, which is the only measurement of how often the engine wedges (`:112-114,252-276`).
- It waits for 8 running containers before checking the edge (`:400`). The stack is 8 containers today (cmd `docker ps`): three products, watchdog, bridge, nats, timescaledb, caddy. A ninth service would not break it; a removed one would make it wait the full 180 s.
- Last run 2026-10-02 14:54Z, result 0 (cmd `Get-ScheduledTaskInfo`).

Edges: none on the map. Real ones: `heal -> caddy` (conditional restart) and a host-level relation to every container (engine restart).

Proposed text:
- does: "A scheduled task on the Windows host that rescues Docker itself. When the Docker engine stops answering while its containers are still running, it restarts the engine's virtual machine, and the containers come back on their own."
- built: "scripts/docker_autoheal.ps1, run every five minutes by the scheduled task BookSmartDockerAutoHeal through wscript.exe and scripts/run_hidden.vbs, which is what keeps a console window off the desktop. It needs three failed probes, refuses to act at the weekend or within thirty minutes of its last recovery, and restarts the web edge only if the site does not answer afterwards. It runs on the host because anything inside Docker dies with Docker."
- cond: keep both existing entries (reword the second to "It restarts the engine and never recreates a container"); add the trading-session warn.

---

## Node: deploy (Deploy)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| "The only safe way to ship" | changed (overstated) | It is the only way to ship the **image**. Six paths go live without it (see census) | AGENTS.md "What a deploy ships"; compose mounts |
| Builds, migrates from the freshly built image, then recreates, in that order | holds | `compose build` (`:511`), `run --rm --no-deps booksmart alembic upgrade head` (`:573`), `up -d` (`:585`) | `scripts/deploy.ps1` |
| Frontend built into a staging directory, so a failed build never touches a container | holds | `npm run build -- --outDir dist.next` | `deploy.ps1:310-351` |
| Previous build kept for rollback | holds | `frontend/dist.rollback`; images also snapshotted to `:rollback` from the **running** containers before the build | `deploy.ps1:353-382,483-504` |
| Swap happens just before the containers come up | holds | `Swap-SpaDist` at `:583`, `up -d` at `:585`, then caddy is force-recreated so it sees the renamed directory | `deploy.ps1:583-591,399-407` |
| cond note: the staging indirection is the safety property | holds | AGENTS.md says the same | |

Not on the node and true today:
- **It rolls itself back.** After `up -d` it watches five containers for about 85 s and, on a crash loop in any one, retags `:rollback`, restores the previous frontend and brings the stack up again (`deploy.ps1:593-664`). The rollback is stack-wide: an NQ-only crash reverts gold too (`:36-39`).
- **A rollback does not undo a migration** (`warn`). The database stays at head, so a non-additive migration can leave the old image crash-looping; the script re-watches and stops the stack if so (`:649-659`).
- **Pre-flight gates**: `CADDY_DOMAIN` must be set in the shell (`:125-150`), the AI route check refuses a deploy with the most expensive model on the every-minute path (`:206-231`), tracked tree must be clean unless `-Force` (`:466-475`).
- **It prints the open items from `docs/deploy-notes.md`** before and after (`:57-115,453,723`).
- **The public edge is checked but never gates** (`:667-703`): a dead caddy is a warning, not a rollback.
- **It recreates on change, so a staged `.env.prod` edit fires here** (`warn`, AGENTS.md "Premise traps", D305).
- It deploys five services by name (three products, `watchdog`, `rithmic-bridge`) (`:44-50`).

Edges: none on the map. Real ones: `deploy -> pg` (migration), `deploy -> caddy` (dist swap and recreate), `deploy ->` the five app services.

Proposed text:
- does: "The only way to ship the image. It builds, migrates the database from the freshly built image, then recreates the containers, in that order, and puts the previous version back by itself if the new one will not stay up."
- built: "scripts/deploy.ps1. It snapshots the running images for rollback, builds the dashboard into a staging directory, builds the images, migrates, swaps the dashboard in, brings the stack up, then watches five containers for about 85 seconds. A crash loop in any of them rolls the whole stack and the dashboard back. Config, skill files, the built dashboard and three other paths never pass through it: they are mounted live."
- cond: keep the existing note; add the migration warn and the `.env.prod` warn.

---

## Node: tests (Tests and gates)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| "320 test files" | changed | 450 `test_*.py` files under `tests/` (472 Python files with support code); about 7,600 `def test_` functions before parametrisation. Plus 201 frontend test files and 19 C# test files, which the node never counted | cmd in census |
| "commit hooks that refuse badly formatted work" | changed (understated) | Two hooks, six checks (below) | `scripts/hooks/pre-commit`, `scripts/hooks/commit-msg` |
| pytest with async auto mode | holds | `asyncio_mode = "auto"` | `pyproject.toml:58` |
| ruff for lint | holds | | `pre-commit:65-81` |
| tracked git hooks installed with one config line per clone | holds | `git config core.hooksPath scripts/hooks`; set on this clone | `pre-commit:13-15`; cmd `git config core.hooksPath` |
| cond warn: "There is no CI. No workflow directory exists" | holds | `.github` does not exist | cmd `ls -d .github` -> not found |
| cond warn: "The commit hook checks staged Python for lint only; it never runs the tests" | changed | It still never runs the tests, but it runs five gates, not lint only | `pre-commit:1-90` |
| files: `tests/`, `scripts/hooks/` | changed | Add `tests/conftest.py`, `pyproject.toml`, and the gate scripts | below |

The gates as they stand:

| # | gate | scope | file |
|---|---|---|---|
| 1 | encoding damage (a file read as cp1252 and written back as UTF-8) | every staged path | `scripts/check_encoding.py`, `pre-commit:47-55` |
| 2 | frozen plan contract (D564) | staged Markdown | `scripts/contract_freeze.py`, `pre-commit:57-61` |
| 3 | ruff | staged Python only, working-tree content | `pre-commit:63-81` |
| 4 | comment budget (D429) | added lines | `scripts/comment_budget.py`, `pre-commit:83-85` |
| 5 | test hygiene: no timed sleep, no assert on private state (D497) | added lines under `tests/` | `scripts/test_hygiene.py`, `pre-commit:87-90` |
| 6 | commit message: subject 72, summary 50, body 72, no em dash, no AI footer | every commit | `scripts/hooks/commit-msg`, `commit_msg_check.py:28-30` |

Gates 3 to 5 are skipped when no Python file is staged (`pre-commit:66`); 1 and 2 sit above that exit on purpose. Each gate has its own test under `tests/scripts/` (`test_check_encoding.py`, `test_contract_freeze.py`, `test_comment_budget.py`, `test_test_hygiene.py`) and `tests/test_commit_msg_hook.py`.

Suite shape:
- Every test gets a size and a timeout from a collection hook: small 30 s, medium 300 s, large 900 s. `tests/integration` defaults to medium, `tests/e2e` to large, everything else small; an explicit marker wins and two sizes raise (`tests/conftest.py:9-48`).
- The default run is `-m "not large"` with `--strict-markers` (`pyproject.toml:75`). The comment there counts 25 large tests that need a running stack.
- "Small" is a claim for tests written from 2026-09-02, not a description of the older suite (`pyproject.toml:76-78`).
- `PYTHONPATH=src` is mandatory, or the suite tests the sibling repo (AGENTS.md Commands).

Proposed text:
- does: "About 450 Python test files, 200 dashboard test files and the bridge's own C# tests, plus commit hooks that refuse a commit on six separate checks."
- built: "pytest in async auto mode. Every test is sized small, medium or large, and the size sets its timeout (30 s, 5 min, 15 min); the default run leaves out the large ones, which need the stack up. The pre-commit hook runs five gates in order: encoding damage, frozen plan contracts, ruff on staged Python, a comment budget and a test-hygiene check. A second hook checks the commit message. Hooks are tracked and installed with one config line per clone."
- files: `tests/`, `tests/conftest.py`, `pyproject.toml`, `scripts/hooks/`, `scripts/check_encoding.py`, `scripts/contract_freeze.py`, `scripts/comment_budget.py`, `scripts/test_hygiene.py`
- cond (warn): "There is no CI. No workflow directory exists, so the tests run locally or not at all. The hooks never run pytest, and the bridge's C# tests are not run by the image build either."
- cond (note): "Ruff in the hook reads staged files only. The whole-tree check needs --no-cache or it reports clean on a tree that is not." (AGENTS.md Commands.)
- cond (note): "The prose gate (Vale) is not in any hook; it is run by hand." Evidence: no `vale` in `scripts/hooks/pre-commit`.

---

## Missing components

Services, from `docker-compose.yml` and `deploy/docker-compose.caddy.yml` (8 services; cmd `docker ps` shows all 8 up):

| service | node on the map? |
|---|---|
| `booksmart`, `booksmart-es`, `booksmart-nq` | yes, as the whole map (one process per product) |
| `rithmic-bridge` | yes (`bridge`) |
| `nats` | yes (`nats`) |
| `timescaledb` | yes (`pg`) |
| **`watchdog`** | **no** |
| **`caddy`** | **no** |

`docker-compose.dev.yml` and `docker-compose.staging.yml` define no service the base file lacks.

### 1. Watchdog (dead-man switch): runs, no node
A separate small container that reads the heartbeat row the product process writes every 30 s, and sends a "dead man" alert to Telegram if it is more than two minutes old while the market is open. It exists so that a product process that has stopped cannot be the one responsible for reporting that it stopped.
- Files: `src/booksmart/monitoring/watchdog.py`, `src/booksmart/monitoring/__main__.py`, `docker-compose.yml:273-292`.
- Mechanics: checks every 60 s, stale past 120 s, 10 min cooldown, skips when the market is closed; sends through a raw `telegram.Bot` (`watchdog.py:32-34,84-86,131-146`).
- Edges: `mon -> pg` (heartbeat row), `pg -> watchdog` (read), `watchdog -> telegram` (alert), `profiles -> watchdog`.
- cond (**warn**): **there is one watchdog and it watches gold only.** The service is started with `BOOKSMART_PROFILE: config/profiles/gc.yaml` (`docker-compose.yml:278`) and the query filters on that product's instrument (`watchdog.py:36-39,53-57`). ES and NQ have no dead-man switch. The code comment at `watchdog.py:47-50` describes a per-product watchdog; compose runs one.
- cond (note): it runs inside Docker and detects through the database, so a Docker engine wedge takes it out along with what it watches. That is why auto-heal lives on the host (`docker_autoheal.ps1:17-22`).

### 2. Caddy (the public edge): runs, no node
The only service that publishes a port to the outside. It terminates TLS, serves the built dashboard from `frontend/dist`, and forwards `/ws/gc`, `/ws/es` and `/ws/nq` to the three product processes' unpublished socket ports.
- Files: `deploy/Caddyfile`, `deploy/docker-compose.caddy.yml`.
- Edges: `caddy -> ws` (three reverse proxies, `Caddyfile:75-83`), `caddy -> frontend` (static files, `:87-90`), `deploy -> caddy` (swap and recreate), `heal -> caddy` (conditional restart). Today's `ws -> frontend` edge really passes through caddy.
- cond (warn): `frontend/dist` is bind-mounted and served per request, so a bare `npm run build` publishes straight to the public edge (AGENTS.md; `docker-compose.caddy.yml:54`).
- cond (note): the overlay also removes the host ports for NATS and Postgres (`ports: !reset []`, `:29-33`), which is why a host probe of `localhost:4222` hangs.
- cond (note): the session token rides in a WebSocket header that caddy would log in clear; a global log filter deletes it (`Caddyfile:12-40`).
- cond (note): image pinned to a digest (`docker-compose.caddy.yml:38`).

### 3. Database backup: runs, no node
A second scheduled task, `BookSmartPgBackup`, runs nightly at 03:17 local time and writes a compressed dump of the application tables (not the raw tape, which is refilled from the feed) to `D:\booksmart-backups`, keeping 7 days.
- Files: `scripts/pg_backup.ps1`.
- Edges: `pg -> backup`.
- State (cmd `Get-ScheduledTaskInfo`, `Get-ChildItem D:\booksmart-backups`): last run 2026-10-02 01:17Z, result 0; six dumps present, newest `booksmart_20261002_0317.sql.gz`, 311 MB.
- cond (**warn**, measured): **the task runs the copy in the sibling repo, not this one.** Its action is `powershell.exe -NoProfile -Command "$env:BACKUP_DIR='D:\booksmart-backups'; & 'C:\Users\Tatenda Bwerinofa\Projects\booksmart\scripts\pg_backup.ps1'"`. The two files differ (SHA-256 `2C98105A...` there, `9FA2C47F...` here). The script anchors itself to its own repo root (`pg_backup.ps1:92-93`), so it also resolves the sibling's compose project and env file. An edit to `scripts/pg_backup.ps1` in this tree therefore changes nothing that runs. AGENTS.md says this file is "the same shape on a daily trigger" as the auto-heal script; that sentence does not match the task as registered.
- cond (note): it launches through plain `powershell.exe`, not through `run_hidden.vbs`.

### 4. Prose gate (Vale): a tool, not a running component
`scripts/vale_changed.py` with `.vale.ini` lints only the lines a change added to Markdown. It is run by hand and by no hook, so it belongs as a line on the `tests` node rather than as a node of its own.

### 5. Inside the product process, no node (other districts own these; flagged by the census)
- `src/booksmart/episodes/`: live. See census.
- `src/booksmart/indicators/candles/`: live. See census.
- The contract roll machinery (`core/roll_gate.py`, `core/contract_calendar.py`, `core/active_instrument.py`, `core/contract_state.py`): live, scheduled daily, no node names it.

---

## Proposed inside steps

### deploy (replaces nothing; the node has no `inside` today)
1. **Pre-flight.** Prints the open deploy notes, then refuses if the public hostname is unset, the AI route is unsafe, Docker is down or tracked files are uncommitted.
2. **Snapshot.** Tags the images the running containers use as `:rollback`, before anything is built.
3. **Build.** Builds the dashboard into a staging directory, then the images; a failure here has touched nothing that runs.
4. **Migrate.** Brings the database to the newest schema using the new image, while the old containers are still serving.
5. **Swap and start.** Moves the new dashboard into place, keeps the old one, brings the stack up and recreates the web edge.
6. **Watch.** Watches five containers for about 85 seconds; a crash loop puts the previous images and dashboard back.

### heal
1. **Probe.** Asks the Docker engine for its container list, up to three times, 20 seconds apart.
2. **Rule out the innocent cases.** Stops if Docker Desktop is not running, if the market is shut for the weekend, or if it already recovered in the last 30 minutes.
3. **Restart the engine.** Shuts down the Linux virtual machine Docker runs in; Docker Desktop rebuilds it, and is relaunched if it has not within two minutes.
4. **Wait for the stack.** Waits until the containers are back up.
5. **Check the edge.** Requests the site; restarts only the web edge if it does not answer.
6. **Record.** Appends what happened and how long the outage lasted to a log on the host.

### tests (the commit path)
1. **Encoding.** Refuses a commit that turned a file's special characters into garbage.
2. **Contract.** Refuses an edit to a plan's frozen contract block.
3. **Lint.** Runs ruff on the staged Python files.
4. **Comment budget.** Refuses a diff that adds more commentary than its limits allow.
5. **Test hygiene.** Refuses a new test line that sleeps or asserts on private state.
6. **Message.** Checks the commit message's length and form.

---

## Census (header strip)

All commands run from the repo root, after `git rev-parse --short HEAD` printed `777361c0`.

| strip item | August | now | command |
|---|---|---|---|
| Python modules under `src/booksmart` | 228 | **230** files (195 without `__init__.py`) | `git ls-files 'src/booksmart/*.py' \| wc -l`; same with `\| grep -v '__init__.py$'`. On-disk `find` agrees (230) |
| C# files in the bridge | 79 | **41** tracked (22 source, 19 test) | `git ls-files 'services/rithmic-bridge/*.cs' \| wc -l`; `find services/rithmic-bridge -name '*.cs' -not -path '*/bin/*' -not -path '*/obj/*' \| wc -l` agrees (41) |
| Test files | 320 | **450** `test_*.py` under `tests/` (472 `.py` in all) | `git ls-files 'tests/*.py' \| grep -E '(^\|/)test_[^/]*\.py$' \| wc -l` |
| Decisions on record | 277 | highest number **D621**; **595** distinct row-leading numbers in the file | `grep -oE '\*\*D[0-9]+\*\*' docs/work-inventory.md \| grep -oE '[0-9]+' \| sort -n \| tail -1`; `grep -oE '^\| \*\*D[0-9]+\*\*' docs/work-inventory.md \| sort -u \| wc -l` |
| TypeScript files | 366 | **466** `.ts`/`.tsx` under `frontend/src` (265 source, 201 tests) | `git ls-files 'frontend/src/*.ts' 'frontend/src/*.tsx' \| wc -l`; `... \| grep -cE '\.test\.tsx?$'` |
| Migrations | 36 | **48** (newest `0048_uoa_events_session_volume.py`) | `git ls-files 'alembic/versions/*.py' \| wc -l` |
| Ships ungated | 4 paths | **6** per AGENTS.md; 7 by the compose mounts | `grep -nE '^\s+- (\./\|D:/)' docker-compose.yml deploy/docker-compose.caddy.yml` |

Notes on three of these:
- **C# 79 to 41 is very likely a counting difference, not a deletion.** Counting with `bin/` and `obj/` included gives 81 today (`find services/rithmic-bridge -name '*.cs' \| wc -l`). The 34 `.proto` files generate their C# at build time and are not tracked. I can't prove what August counted.
- **Decisions.** 621 is the top of the sequence; D195 to D218 have rows only in `docs/tape-svi-sprint-2026-08-06.md` (AGENTS.md), and duplicates exist, so 595 rows and 621 as the highest number are both right. "Up to D621" is the honest strip value.
- **Python test functions**: about 7,600 (`grep -rEc '^\s*(async )?def test_' tests --include='*.py'` summed), before parametrisation.

Paths that go live without a build (AGENTS.md "What a deploy ships" lists six; each confirmed against a mount or a task):

| path | goes live | evidence |
|---|---|---|
| `config/` | next process start | `docker-compose.yml:88,161,268,288` |
| `skills/` | next process start | `docker-compose.yml:87,160,267` |
| `frontend/dist` | per request | `deploy/docker-compose.caddy.yml:54` |
| `scripts/docker_autoheal.ps1` | next five-minute tick | scheduled task action (cmd above) |
| `deploy/Caddyfile` | caddy reload or recreate | `deploy/docker-compose.caddy.yml:48` |
| `.env.prod` | container create | `docker-compose.yml:4,104,168,276,315` (five services) |

A seventh of the same kind that AGENTS.md does not list: `deploy/nats-server.conf`, mounted read-only into nats (`docker-compose.yml:304`), live at the next nats start. And `scripts/run_hidden.vbs` and `scripts/market_window.ps1` are read by the same five-minute task as the auto-heal script. `scripts/pg_backup.ps1` in this tree is **not** on the list in practice (see Missing components 3).

### Top-level packages under `src/booksmart/`

Cmd: `for d in src/booksmart/*/; do find "$d" -name '*.py' -not -path '*/__pycache__/*' | wc -l; done`. Coverage judged from each node's `files` array (cmd `grep -oE '"files":\[[^]]*\]' viz/booksmart-atlas.html`).

| package | .py files | covered by |
|---|---|---|
| `ai` | 21 | ctx, orch, prompt, spec, model, fusion, veto |
| `backfill` | 3 | backfill |
| `briefs` | 3 | briefs |
| `core` | 17 | partly: bus (`event_bus.py`, `types.py`), pg (`models.py`). **Not covered**: `scheduler.py` (belongs on `sched`), and the contract-roll group `roll_gate.py`, `contract_calendar.py`, `active_instrument.py`, `contract_state.py` |
| `episodes` | 13 | **none** |
| `feeds` | 21 | feeds, bars |
| `heatmap` | 5 | hmap |
| `indicators` | 42 | svi, delta, liq, vp, absorb, large, conc. **`candles/` not covered.** The `ice` node cites `indicators/iceberg/engine.py`, which no longer exists (iceberg moved to `indicators/liquidity/refill.py`, AGENTS.md D358) |
| `journal` | 11 | journal |
| `killzones` | 2 | kz |
| `monitoring` | 9 | mon |
| `news` | 3 | news |
| `options` | 27 | optfeeds, uoa |
| `products` | 9 | profiles (also cited by kz) |
| `recorder` | 4 | recorder |
| `research` | 6 | **none** |
| `signals` | 18 | signals |
| `telegram` | 5 | telegram |
| `websocket` | 7 | ws |

Top-level modules: `__init__.py`, `__main__.py`, `config.py`, `main.py` (6,934 lines; the `runtime` and `sched` nodes).

Uncovered, described from their own code:
- **`episodes/`** (running). Turns live events into rows in an episode log: it matches a break to the level it broke and records how the pattern resolved, through five detectors (`break_accept`, `failed_auction`, `flow_absorption`, `loading`, `stop_run_reclaim`, plus `level_resolution`). `ledger.py` keeps a per-product long case and short case, each a score that resolved episodes move and time decays. Wired at `main.py:2651-2652,2758,2776` (`episode_runner.subscribe(event_bus)`). Evidence: `episodes/runner.py:1-45`, `episodes/ledger.py:1-19`.
- **`indicators/candles/`** (running; D617). A candle reader refreshed from the session loop (`main.py:2665,6125`) whose lean feeds the mechanical dimensions (`ai/mech_dimensions.py:30`). AGENTS.md lists it as the eighth indicator directory.
- **`research/`** (not running). "Offline measurement over stored history. No live component imports this." (`research/__init__.py:1`). Only scripts under `scripts/` import it (cmd grep). Not a node candidate under the brief's "only things that run" rule.
- **Contract roll group in `core/`** (running). The daily roll gate and the active-instrument resolution; scheduled at `main.py:179-180`. All three products are pinned by a compose override today, so the gate is inert (`docker-compose.yml:26,113,177`).

### FX desk
**Not in the tree as running code.** `git ls-files | grep -iE 'fxdesk|fx_desk|fx-desk|/fx/'` returns nothing, `ls -d src/booksmart/fx*` finds nothing, and no compose service names it. The product registry holds exactly GC, ES and NQ (`products/registry.py:74-76`). The August exclusion still stands.

---

## Anything else a redraw should know

1. **The strip's "Products 3: GC ES NQ" still holds**, and all three are live (`mode: live` in every profile).
2. **The stack is 8 containers**, and the map draws 6 of them. Watchdog and caddy are the two with no node.
3. **`services/mt5-journal-ea/`** exists beside the bridge (an MT5 expert advisor, `TradesExport.mq5`). It is not a compose service; it feeds the journal from a trading terminal. The journal leg owns it; noted so the census of `services/` is complete.
4. **The `heal` node's `does` is the largest single correction in this district**: it heals the Docker engine, not containers.
5. **The `sched -> kz` edge should move to the runtime.** Two plain 30-second loops in `main.py` do that work.
6. **The alive district has almost no edges on the map** (five in total). The real ones proposed above: `sched -> optfeeds/news/svi/delta/uoa/telegram`, `mon -> pg`, `pg -> watchdog -> telegram`, `deploy -> pg`, `deploy -> caddy`, `heal -> caddy`, `caddy -> ws`, `profiles -> telegram`.

### Could not settle from the tree
- **What the August C# count of 79 included.** Settled by whoever ran it, or by `git show 2f46876` and the same two `find` commands on that revision.
- **Whether the backup task pointing at the sibling repo is intended.** It is measured, and the backups are landing; whether to repoint it is the operator's call. Until then the atlas should describe it as it runs.
- **The "two runs died mid-edit" history on the `heal` node.** I did not find the incident row; AGENTS.md still states the rule it produced, and nothing later closes it. `grep -n "docker_autoheal" docs/work-inventory.md` for D248 and its neighbours would give the row.
