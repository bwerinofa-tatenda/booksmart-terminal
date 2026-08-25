# CVD header badge: per-product calibration (D386)

## Status

- **STATUS:** DONE in the tree. One half STAGED and not deployed. Deploy is
  UNBLOCKED by every peer and BLOCKED by host memory; see NEXT.
- **LAST UPDATED:** 2026-08-25. The peer canvass closed and 68 answered on the
  flag question.
- **DONE:**
  - `2c144f2d` spec + STATUS block
  - `4b2a5b07` red: 14 failures naming `reward.delta_state`,
    `reward.DIRECTIONAL_DELTA_FLOOR_30M` and the wire field
  - `29e90e46` green: `reward.py`, `templates.py`, `serializers.py`. Eight
    mutants applied and all killed; null control green. Full suite 6564
    passed / 27 skipped, ruff clean.
  - `3cfb26e7` STATUS after the backend half
  - `efb6ffb6` frontend red: `guards.test.ts`, `FlowModules.test.tsx`
  - `ce06c232` frontend green: `events.ts`, `guards.ts`, `DeltaModule.tsx`,
    the mock fixture, and `FlowPage.test.tsx`'s two DELTA payloads, which had
    to gain the field because a frame without it now reads WARMING UP rather
    than comparing the number client side. 145 files / 1607 tests pass.
  - `d11d30a6` the mutation pass found one unheld guard and closed it. Six
    mutants killed (word-set check, guard never reads the field, sellers
    branch inverted, BALANCED collapsed into the default, no-row collapsed
    into WARMING UP, null state collapsed into the dash), then a seventh
    survived: swapping the SELLERS_PAYING variant to `bull` while leaving
    the wording alone, because all three assertions read `textContent` and
    none read the class. The paying-side arm now asserts text and variant
    together and carries a BALANCED case. Re-mutated and killed; null
    control green, tree clean between arms.
  - `e2cef885` the **D386** row. Seven code sites already cited that number
    and none of them resolved until it existed.
  - `dcd8512a` `CVD` into the Vale vocabulary plus its style-guide entry,
    which is what the two heading alerts on the gate were. `.vale.ini` says
    the vocabulary and the guide change together, so they did. Probed before
    adopting rather than assumed: the alert stands with the term absent and
    clears with it present, and the trigger is the token `CVD` rather than
    the `(D386)` it sits beside.
  - **Gates, all green:** `pytest tests -q` **6564 passed / 27 skipped** in
    522s, `ruff check src scripts tests` clean, `npx vitest run` **145 files
    / 1607 tests**, `npx tsc -b --noEmit` clean, `check:no-legacy-client`
    clean, `vale_changed.py --base 2c144f2d~1` **0 on changed lines** with
    753 suppressed as pre-existing.
- **NEXT:** nothing in the tree. The only remaining work is the staged YAML
  under OPEN, which is gated on a rebuild.

  ⛔ **BLOCKED ON HOST MEMORY. Every peer gate is CLEARED; the deploy did not
  run because this host cannot safely build. 2026-08-25T23:20Z.**

  The peer canvass is closed and no session is blocking. 2b went green at
  `74e11450` and gave an explicit GO with their own mutation evidence; 68 has
  released their hold; 3d withdrew from the timing question. All of the
  following were measured green immediately before the attempt: tracked tree
  clean, `tsc -b --noEmit` exit 0, my own 47 tests passing, all five
  `:rollback` image tags present, `alembic` head and database both 0041 so the
  migrate step is a no-op, nothing staged in `.env.prod`, DNS resolving on all
  four build hosts, and `timescaledb` and `nats` config hashes matching so no
  infra recreate would drop tape.

  **What stopped it:** total physical 16,075 MB with **741 MB free**, and
  `Memory Compression` holding 1,299 MB. The WSL VM is capped at 11 GB by
  `~/.wslconfig` and is currently claiming only 1,571 MB, so the memory a
  build needs is not reserved and would have to come out of a host that has
  none. The cap's own rationale budgets 5 GB of this 16 GB machine to Windows;
  non-Docker processes are using about 14.5 GB. That is the documented
  condition behind the 2026-08-18 engine bounce and the I/O wedges the cap was
  raised to fix. **Not D290's wedge recurring** - checked, `vmmemWSL` is 1.5 GB
  rather than 11.6 GB. Ordinary contention, and five `claude` processes are
  about 2.3 GB of it.

  **DEFERRED, and there is no clock on it. Operator, 2026-08-25T23:55Z:** they
  have work to finish in several other Claude sessions before those can be
  closed, and closing them is what frees the memory. So the host does not clear
  tonight and may get tighter first, since active sessions cost more than idle
  ones. **Do not re-attempt the deploy on a timer, and do not poll the
  operator.** Wait until they say the sessions are closed, then re-measure.

  Nothing is broken while this waits. The badge renders today on the old
  product-blind 300, so this deploy is an improvement and not a fix. The one
  thing that must not happen is the YAML landing without the image, which is
  why the two are a single sitting rather than two steps.

  **NEXT, for a cold reader:** re-measure with the block below. Deploy when
  Available MBytes is 3 GB or more, then apply the staged YAML in the same
  sitting and run the episode watch.

  ```powershell
  [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1KB)
  $env:CADDY_DOMAIN = 'localhost'   # deploy.ps1 aborts without it; not in .env.prod
  .\scripts\deploy.ps1
  ```

  ⚠️ **`deploy.ps1` aborts before doing anything if `CADDY_DOMAIN` is unset in
  the shell.** It is deliberately absent from `.env.prod`. The live value comes
  from the running edge:
  `(docker inspect booksmart-caddy-1 | ConvertFrom-Json).Config.Env | Where-Object { $_ -like 'CADDY_DOMAIN=*' }`.

  **Peer commitments, discharged:** 68 was sent a build-start message and then
  a correction saying the build did not start and their hold is released. If a
  resume restarts this deploy, 68 gets a fresh start-and-finish pair; do not
  assume the old pair covers it.
- **DECIDED:** D-B1 to D-B6 below. Do not re-argue them on a resume. Two
  more taken during the close:
  - **The badge's COLOUR is now pinned, not only its wording.** The mutation
    pass found the variant unheld; a `bear`-to-`bull` swap on the sellers
    branch survived every arm. Fixed rather than reported (`d11d30a6`).
  - **`## STATUS` became `## Status`** so the heading passes the gate. The
    field names inside the block keep their capitals, and `**STATUS:**` is
    still what a resume greps for. Eight task files use the old heading and
    two the new one; nothing mechanical reads either.
- **OPEN:**
  - **The ES 480 and NQ 290 half of the recommendation is FINISHED BUT NOT
    APPLIED, and it is the one thing this task does not close.** The three
    `config/templates/*.yaml` edits are written verbatim at the foot of this
    file and must not land before the image carries
    `RewardFloorsTemplate.directional_30m`, because `config/` is a live bind
    mount and the strict loader crash-loops on a key the running code does
    not know. Both products read gold's 200 until then. **The operator's
    decision is one word: deploy, or wait.** What makes it theirs rather
    than mine is not the edit, which is two lines a product, but the
    rebuild. See "Deploy ordering", including the measured cost of the gap
    between the two steps and the peer canvass of 2026-08-25.
  - When that edit lands, `tests/indicators/test_delta_reward.py`'s autouse
    `_gc_floors` fixture starts rebinding the scalar through
    `configure_reward_floors` and must save and restore it, the way
    `test_analysis_template.py`'s `_restore_module_state` already does. Today
    gc-default carries no key, so the fixture cannot move it and the line
    would be dead.

## Request

Operator, 2026-08-24: *"continue with the recommendations"*, against section 5 of
`docs/cvd-badge-calibration-2026-08-24.md`. **Operator went with a decision I
recommended**; the recommendation and its blast radius stay mine (ruling
2026-08-20).

The recommendation had two halves:

1. Adopt **GC 200 / ES 480 / NQ 290**, defined as the two-thirds quantile of
   absolute 30-minute net delta on the product's own front month.
2. The number lives backend-side, not in the frontend. A per-product scalar
   beside the existing floors in `indicators/delta/reward.py`, seeded from the
   templates, computed in `serialize_delta`, rendered by `DeltaModule`.

## What is being replaced

`frontend/src/features/flow/modules/DeltaModule.tsx:19-20` compares the 30m
row's signed delta against a hardcoded, product-blind `±300`. The `D15` its
docstring cites does not resolve: `D15` in `docs/work-inventory.md:190` is the
`.gitignore` widening to `.env.prod*`. No decision has ever stood behind the
300. D386 is that decision.

This is the same defect shape as D381 one commit earlier, where the frontend
owned its own uncalibrated Axis-R floor table. The fix is the same shape too.

## Decisions

**D-B1. The scalar lives in `reward.py` and nothing outside that module names
it.** `configure_*` mutates dicts in place because `from X import DICT` takes a
reference; a scalar cannot be mutated in place, only rebound, and a rebind does
not reach an importer that took a copy. That is the R3 binding trap
`configure_bias_tracker` documents. So the only reader of
`DIRECTIONAL_DELTA_FLOOR_30M` is a function *inside* `reward.py`, which reads
the module global at call time. `serializers.py` imports the function, never the
value. This makes the trap structurally unreachable rather than merely
documented, and a mutation test pins it.

**D-B2. It goes in the existing `reward_floors` section, not a new one.** A new
section costs a dataclass, an `AnalysisTemplate` field, a `_section` call, a
`configure_*` function and a call site, for one number read by the same
mechanism into the same module. The key is named `directional_30m` so it cannot
be mistaken for a p95 reward floor, and it carries the statistic in an inline
comment. `configure_reward_floors` gains two lines and its docstring says the
section holds two different kinds of floor.

**D-B3. The wire ships a doctrine word, not UI copy.** `delta_state` is
`BUYERS_PAYING | SELLERS_PAYING | BALANCED`, or `null` when the row cannot be
judged. Same shape as `axis_r`: the browser maps the word to display text and
never recomputes the comparison.

**D-B4. The field is on the 30m row only.** The floor is calibrated on 30m and
the badge reads 30m. Emitting it on all seven rows with six nulls would make
"null" mean both "not this timeframe" and "cannot judge". On the row the badge
reads, null is unambiguous. The frontend guard parses an absent key to null, so
the type stays uniform.

**D-B5. The under-filled gate moves to the backend.** `axis_r` already returns
null for `window_fill_pct < 0.5`; `delta_state` does the same, so 0.5 is stated
once. The badge renders `WARMING UP` for a present row with a null state and
`—` for no row at all, which is the distinction the frontend already owns.

**D-B6. Boundaries stay inclusive.** `delta >= floor` and `delta <= -floor`,
matching the code being replaced. `delta == 0` falls through to BALANCED.

## Deploy ordering (the hazard, read before editing any YAML)

`products/templates.py:259-264` rejects an unknown key with `TemplateError`
("spine stop-on-contradiction"). `config/` is a live bind mount on all three
product services, so a YAML edit is inside the running containers the instant
the `Edit` returns.

Therefore:

| image | YAML | result |
|---|---|---|
| new | key absent | falls back to the in-code default. Safe. |
| new | key present | uses the value. Safe. |
| **old** | **key present** | **`TemplateError` on next template load. Crash loop.** |

That third row is the 2026-08-14 incident exactly, and the autoheal task
restarts containers every five minutes. **So code ships first and the YAML edit
follows the rebuild.** Not the other way round.

**I am not running the deploy.** The 2026-08-16 ruling makes `deploy.ps1` mine
to run and the database is already at `0041`, so no migration is pending. What
stops it is what the build would carry, and on 2026-08-25 that was measured
rather than assumed.

### Peer canvass, 2026-08-25

Four peer sessions were live, three of them on this repo. All three were asked
the same three questions before any decision was taken.

| session | verdict | what they hold |
|---|---|---|
| `booksmart-terminal-2b` | **HOLD** | `websocket/history_api.py` mid-implementation |
| `booksmart-terminal-3d` | no objection, argues for tonight | nothing in flight, read-only SQL |
| `booksmart-terminal-68` | no reply within the window | unknown |

**2b's hold is the binding one and it is a real hazard, not a preference.** The
tree registers a new `trades` history domain over `public.trades`, but the
commit carrying its mandatory-parameter validation and its `source='live'` and
`min_volume` filters is not written yet. Shipping that intermediate state
exposes a public history domain running an unfiltered scan over an 18M-row
hypertable at `limit` up to `MAX_LIMIT` 5000, which 2b measured at 1,433 ms
unbounded. `deploy.ps1:466-471` refuses a dirty tracked tree, so deploying
through it would mean `-Force` over exactly that. 2b expects to be green within
the hour and will message when clean.

**A second reason that is independent of 2b, and it survives their tree going
green.** The unshipped range carries the episodes subsystem (`7c40cd30`,
`09018a00`, `208a941e`, `5d303427`). `EpisodeRunner` is constructed and
`subscribe(event_bus)`-ed in `main.py` with **no flag in front of it**, so a
rebuild starts it in production. Its own comment argues the blast radius is
small, that it publishes nothing and reaches no delivery path, and shares only
the batch writer. That is probably right, but it landed at 14:36Z and had
"three detector defects" and "three runner defects" closed at 17:43Z and
18:02Z the same day. It is not mine, it makes the system more active, and
AGENTS.md carries a standing flag on exactly that.

### Three premises corrected by the canvass

1. **The running image is `2026-08-24T11:17:13Z`, not `2026-08-20T12:25:12Z`.**
   The 08-20 figure is AGENTS.md's and had gone stale; a deploy ran yesterday
   morning. I had repeated it into the D386 row and into all three peer
   messages before measuring it. `3d` caught it independently at the same time.
2. **The lag is 11 image-content commits, not 25.** D334's 25 is a consequence
   of the same stale date. Measured both ways so neither number gets carried
   wrongly: **69** commits since the build in total, **11** of them touching
   `src alembic config skills scripts pyproject.toml Dockerfile`.
3. **`scripts/` IS in the running image.** `2a051f1` added the `COPY` on
   08-20T19:29Z, before the 08-24T11:17Z build. `ls -d /app/scripts` inside
   `booksmart-booksmart-1` returns the directory with 91 entries, where
   AGENTS.md still says it answers `No such file or directory`.

### One live hazard checked and cleared

`aa45128a` added `neutral_threshold` to all three `config/templates/*.yaml`
seven minutes AFTER the image was built. That is the live bind mount in front
of an image that might not know the key, which is the 2026-08-14 crash-loop
shape exactly. **Probed rather than assumed, from inside the container:** the
running schema does know the key, and `load_template` succeeds on all three
files. So it is safe and nothing needs doing. Worth recording because ES and NQ
were created at 11:17Z and hold the old template cached, so a failure here
would only have appeared at their next restart.

`.env.prod` is also not staged, per `3d`: last written 2026-08-20T12:09:59Z,
and all five services declaring `env_file` were created 2026-08-24. So no
dormant D305 edit detonates on a recreate.

Until the YAML lands, all three products read the in-code default of 200, which
is gold's calibrated value. ES and NQ therefore inherit gold's number for that
window, the same way they inherit every other default in this module.

**That window is a small regression on ES and NQ, and the first draft of this
paragraph called it a lateral move, which the report's own numbers refute.**
Corrected here rather than left, because the claim decides how urgent the
second half of the deploy is. Agreement rises with the size of the delta on all
three products, so lowering a floor always costs accuracy; the question is only
how much. GC improves, 300 to 200 being the whole point. **ES gets worse: 200
sits below its median of 278, so more than half of all filled windows would be
called directional, against 47.7% at 300 and 33.4% at the calibrated 480.** NQ
gets worse by less: 200 sits between its median of 180 and its tercile of 291,
so between a third and a half of windows, against 32.5% at 300.

**So the YAML edit follows the rebuild IMMEDIATELY, in the same sitting, not
whenever the next session gets to it.** It is a live bind mount, so it takes
effect on the next template load with no restart, and the exposure is minutes.
Nothing here is dangerous, the badge is cosmetic and no signal, order, or stop
reads `delta_state`. What makes it worth stating is that "code first, YAML
after" reads as a two-item order with no clock on it, and on ES the gap between
the items is the one interval in this whole change where the terminal is worse
than it is today.

### The episode layer rides along, unflagged, and this is the watch for it

The rebuild's real payload is not this badge. It carries the episode-recording
layer to live tape for the first time: `main.py:2627-2633` constructs
`EpisodeRunner` and subscribes it with **no flag in front of it**, so the
rebuild starts it in production. `booksmart-terminal-68` owns it and ruled
against adding a flag, on the operator's standing no-shadow-launch ruling: a
flag defaulting off IS the shadow launch that ruling rejects, and one
defaulting on is not a flag. That is their call and it is taken.

**The kill switch, verified end to end here rather than taken on their word,
because the whole no-flag case rests on it existing:** `main.py:1901` binds
`batch_writer = writer if settings.recorder_enabled else None`, `:2631` passes
that same object into the runner, and `episodes/store.py:34` returns before
`.add` when it is `None` - a clean no-op, not a synchronous-write fallback. So
`RECORDER_ENABLED=false` stops every episode row.

⚠️ **But it is NOT a toggle, and an incident plan that says "just turn it off"
is wrong. Found by 68, verified here.** `RECORDER_ENABLED` is set nowhere:
absent from `.env.prod`, absent from both compose files, and `config.py:533`
defaults it `True`. Pulling it means ADDING a key to `.env.prod` and then
RECREATING, because `env_file` is read at create. That is **a STOP condition**
(writing `.env` from code), it is D305's delayed-action shape, and it leaves a
permanent key someone has to remember to remove. **Trap while you are in
there:** `.env.prod:37` does carry `RECORDER_MBP_ENABLED`, a different key that
reads like the lever under pressure.

🔑 **THE ACTUAL LEVER IS `.\scripts\deploy.ps1 -Rollback`, and it is better
than both the env write and a revert-plus-rebuild.** The script maintains an
image-tag rollback as a first-class path (`:409-445`): it retags
`:rollback` to `:latest` for every service and runs `up -d`, with **no
rebuild**, and it restores the SPA in the same move (`dist.rollback` to `dist`,
`:386-396`) so the frontend never outlives the backend it was built against.
The snapshot is taken **from the running containers before the build**
(`:483-498`), so tonight's deploy captures today's image as the target
automatically. Confirmed present: `booksmart-booksmart:rollback` resolves to
`1dbc08c02627`, and `:latest` is `bce3ba18cc7b`, built `2026-08-24T11:17:13Z`,
which is the running one.

**The lever needs TWO facts, and only one of them is durable. Do not record
them apart.** Tag presence is necessary and not sufficient: `:649` warns that
an image rollback does not downgrade the schema, so the lever is safe only
while `alembic/versions` and the database agree. Both held on 2026-08-25, tags
across all five services and both ends reading `0041`. **The tags stay true;
the schema agreement stops being true the moment anyone lands a migration**,
and a note reading "tags present, guard satisfied" would survive that change
while silently ceasing to be true. Correction owed to 68.

So check the pair as one thing, never the tags alone:

```powershell
$svcs = 'booksmart-booksmart','booksmart-booksmart-es','booksmart-booksmart-nq',
        'booksmart-rithmic-bridge','booksmart-watchdog'
foreach ($r in $svcs) {
    docker image inspect "${r}:rollback" --format "$r OK" 2>$null
    if ($LASTEXITCODE -ne 0) { Write-Output "$r MISSING - lever unavailable" }
}
$head = (Get-ChildItem alembic/versions/*.py | Sort-Object Name)[-1].Name.Split('_')[0]
$db = docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
        psql -U booksmart -d booksmart -tAc "select version_num from alembic_version;"
if ($head.Trim() -eq $db.Trim()) { "schema agrees at $head - rollback safe" }
else { "SCHEMA DRIFT head=$head db=$db - ROLLBACK NOT SAFE, use revert instead" }
```

There is also an automatic health gate that auto-rolls-back on a crash-loop
(`:593-661`), so the crash-loop case is handled unattended. The flood case is
not a crash, so it will not trip that gate; the flood is mine to watch for.

⚠️ **`booksmart-terminal-3d` audited the recorder flag as a lever and found
three things against it** (`docs/episode-kill-switch-audit-2026-08-25.md`,
`3a32eb16`). The rollback above already answers two of them, and the third
applies to rollback as well, which is why it changes the TRIGGER rather than
the lever:
1. **The flag suppresses rows, not execution.** `EpisodeRunner` is constructed
   and subscribed unconditionally, so the detector still runs on the hot path.
   A rollback removes the code, so this one is answered.
2. **Any lever needs a container recreate, and per ledger 8.13a that opens a
   3h45m ATR blind window.** This is true of the rollback too. Emission is
   ATR-conditional, so the response costs signals for most of a session.
3. **`batch_writer` is the whole tape's switch, not the episode layer's.**
   Verified here: 101 references across 8 files, including `backfill/`,
   `monitoring/`, `recorder/capture.py` and `recorder/coverage.py`. Setting it
   `None` reproduces the 30h persistence outage deliberately to suppress one
   table. The rollback does not touch it, so this one is answered too.

🔑 **So the trigger is a THRESHOLD, not "any nonzero", because finding 2 means
the cure costs more than a small dose of the disease.** A handful of
tracebacks is a note in the morning: record the count, message 68, leave it
running. Roll back only if the log SIZE is climbing fast enough to matter,
which the baseline above makes easy to judge. Pulling a 3h45m ATR blackout to
suppress a dozen stack traces would be the expensive mistake here.

✅ **One thing tonight's timing does buy, and it is the strongest remaining
argument for not deferring:** the recreate cost in finding 2 is at its annual
cheapest right now, because all three products are ALREADY dark on ATR from
the natural nightly break. If this layer has to be rolled back, tonight is the
cheapest night to do it. Deferring to tomorrow makes both the deploy and its
possible rollback more expensive.

⚠️ `deploy.ps1` is subject to the unstable safety-classifier refusal (D133,
D288), so `-Rollback` may be denied on any given attempt. It is a retryable
event, not a fact about the command. The manual equivalent is
`docker tag booksmart-<svc>:rollback booksmart-<svc>:latest` per service then
`up -d`, which is what the script does anyway.

**The residual risk is operational, not correctness.** `event_bus.py:74-79`
catches per handler, so a raising episode handler cannot break the publisher or
any other subscriber. But `on_trade` is subscribed to `TradeEvent`, which fires
per print, so a persistent raising bug there floods structlog with one traceback
per trade. On GC in active tape that is a log flood, not a crash.

```
docker compose --env-file .env.prod -p booksmart logs --tail 200 \
    booksmart booksmart-es booksmart-nq \
    | grep -cE "Error in event handler|Async handler error"
```

Expected zero. Nonzero means `.\scripts\deploy.ps1 -Rollback` and a message to
68; do not debug it, it is theirs. **Four corrections are already baked into
that command and each one silently returns zero without them:**

- **All three product containers, not one.** `EpisodeRunner` is one instance
  per product process, so naming `booksmart` alone watches GC and misses ES
  and NQ entirely.
- **The `--env-file .env.prod -p booksmart` form.** Bare `docker compose logs`
  dies here on `required variable NQ_TELEGRAM_BOT_TOKEN is missing a value`.
- **`--tail 200`, deliberately small.** Asking for more lines than the current
  log file holds returns only the ROTATED file, so a generous capture reads
  clean while looking at yesterday. Confirm the newest timestamp is near now.

- **BOTH log strings, which is why it is `grep -cE` with an alternation.**
  `event_bus.py` reports sync and async handler failures under different
  messages, `"Error in event handler %s for %s"` at `:75` and `"Async handler
  error for %s"` at `:86`. All six handlers wired at `runner.py:150-155` are
  sync `def` today, so matching the first alone is correct **now** and goes
  silently blind the day someone makes one `async def`. Matching both survives
  that refactor; a caveat in a task file does not. Found here, fixed by 68.

🔑 **Run a SIZE check beside the grep, because nothing rotates these logs and a
size delta catches a flood the grep never heard of.** Measured 2026-08-25:
the json-file driver is in use with **no rotation configured anywhere** - no
`logging:` block in either compose file, no `log-opts` in the daemon config,
and `HostConfig.LogConfig` carries a bare `json-file` with an empty option map.
GC's live log is a single 970,251-byte file with no rotated sibling after about
six and a half hours up, so the **normal baseline is roughly 150 KB an hour**.
A traceback per print sits orders of magnitude above that, which makes size the
more sensitive instrument as well as the more general one. It matters more here
than it would elsewhere because the Docker VHDX is not sparse: a prune does not
return the bytes, and only `diskpart compact vdisk` behind a full outage does.

```powershell
docker run --rm -v /var/lib/docker/containers:/c:ro alpine \
    sh -c "du -sh /c/*/*-json.log" | sort -h | tail -5
```

The grep answers "is it the failure we predicted"; the size answers "is
anything at all pouring into the logs". Only the second one covers a mode
nobody modelled, and the whole reason this layer is worth watching is that it
is meeting live tape for the first time.

**Note for anyone running the suite around this deploy:** 68 pushed a
deliberate red commit, `d160bc45`, the red half of their batch 4 - 9 arms
failing each for the reason it names, 108 pre-existing green. It is assertion
red rather than import red, so it does not halt collection for the whole suite,
and `deploy.ps1` runs no tests, so it cannot reach the build. Do not "fix" it.

## Steps

1. Spec + STATUS block. -> verify: file committed.
2. **RED** backend: `delta_state` behaviour, the template field, the wire field.
   -> verify: three test files fail for the stated reason, committed alone.
3. **GREEN** backend: `reward.py`, `templates.py`, `serializers.py`.
   -> verify: `PYTHONPATH=src python -m pytest tests -q` green; mutate each new
   guard and confirm the new test is what fails.
4. **RED** frontend: guard parses `delta_state`; the badge reads the wire field
   and not a client-side comparison. -> verify: `npx vitest run` fails.
5. **GREEN** frontend: `events.ts`, `guards.ts`, `DeltaModule.tsx`.
   -> verify: vitest green, `npx tsc -b --noEmit` clean, mutations killed.
6. Close: full pytest, ruff, vitest, tsc, `check:no-legacy-client`,
   `python scripts/vale_changed.py`, the D386 row, the docstring citation fixed.
   -> verify: all six green, output shown.
7. **STAGED, gated on the rebuild:** the three YAML edits plus
   `tests/fixtures/golden_config_gc.json`.

## Completion criteria

- The `±300` comparison exists nowhere in `frontend/src`.
- `DeltaModule.tsx` cites D386, and D386 resolves.
- Every new guard has a killed mutant.
- The staged YAML edit is written out verbatim below, so applying it after the
  rebuild is a paste rather than a re-derivation.

## Staged YAML edit (apply only after the image carries `directional_30m`)

```yaml
# config/templates/gc-default.yaml:133
reward_floors:                     # indicators/delta/reward.py REWARD_*_FLOOR* + DIRECTIONAL_DELTA_FLOOR_30M
  delta:          { 5m: 200, 10m: 400, 15m: 500, 30m: 600, 1h: 800, 4h: 1600, 8h: 1600 }
  returns_points: { 5m: 5.0, 10m: 10.0, 15m: 12.5, 30m: 15.0, 1h: 20.0, 4h: 40.0, 8h: 40.0 }
  directional_30m: 200             # q2/3 of |30m net delta|, D386

# config/templates/es-draft.yaml:152   -> directional_30m: 480
# config/templates/nq-draft.yaml:160   -> directional_30m: 290
```

`tests/fixtures/golden_config_gc.json` gains `"reward_directional_30m": 200`,
and `test_analysis_template.py` asserts it alongside the other two floors.
