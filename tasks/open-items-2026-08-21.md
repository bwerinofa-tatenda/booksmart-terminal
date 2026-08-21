# Open items carried out of 2026-08-21

Written because the operator asked for the outstanding work to be recorded somewhere it will
not be lost. Two of these are mine and blocked on one window; one is not mine at all and is
here so the session that owns it can see it.

**Check this file before starting new work on the feed or the bridge.**

---

## 1. Bridge rebuild: two fixes written up, neither applied

Both are **mine to take** and both are held on the same gate, which is the rebuild window, not
a decision. Full reasoning and the measurements in `tasks/feed-lag-2026-08-21.md`; the
decision row is **D351** in `docs/work-inventory.md`.

| | Change | File | Status |
| --- | --- | --- | --- |
| **A** | Optional `update_bits` on `subscribe_options_underlying`, trade-only taps pass **2049** instead of 2051 | `services/rithmic-bridge/src/Nats/CommandListener.cs:19` hardcodes it; Python sends it from `nats_options_feed._do_subscribe_chain` | Designed, not written |
| **E** | `ReadFrameAsync`: hoist the 64 KiB buffer and `MemoryStream` to fields, drop one array copy, parse the payload once instead of twice | `services/rithmic-bridge/src/Rithmic/RithmicConnection.cs:421-450` | Designed, not written |

**A removes 99.8-99.99% of option traffic and costs UOA nothing measurable.** Every strike and
expiration stays subscribed on all three products. The four checks behind "nothing measurable"
are in the feed-lag file; the load-bearing one is that **2,616 of 2,616 option trades carried
an exchange aggressor**, and `uoa/types.py:151` prefers that aggressor over the bid/ask
inference, so the quote path feeds `state.bid`/`state.ask`, which nothing reads.

**E raises the throughput ceiling and changes no behaviour.** The loop is single-reader, so
hoisting is safe.

### What actually blocks the deploy, re-measured 2026-08-21 19:55Z

The paragraph that used to sit here named the missing host .NET SDK as the gate. **That is
wrong and is corrected below**, because it would have had a later session waiting on a
condition that never blocked anything. The four real blockers, in the order they bind:

**1. The code is not written.** A and E are designs. Nothing else on this list matters until
there is a diff, and this is the only blocker with no external gate.

**2. The other session has the deploy explicitly blocked, and it is not separable from mine.**
`tasks/heatmap-phase-2-2026-08-21.md:539` reads *"2.8 part 3, DEPLOY, BLOCKED. Do not run it"*,
held on two council blockers and a plan amendment. That reaches this work because
`scripts/deploy.ps1:511` is `docker compose ... build` with **no service argument**, and the
Python image is built from the shared working tree at whatever `HEAD` is. So a deploy run for
the bridge fixes also ships their phase-2 heatmap work at whatever revision it has reached.
Their own **N8** precondition is the right check and it runs in the same turn as the build,
never earlier:

```
git status --porcelain -- src frontend/src
git rev-parse HEAD
```

Any non-test path in the first output stops the deploy. Measured 19:55Z it was three
frontend paths and all three were test-only, so N8 passed; `HEAD` moved twice in ten minutes
while that was being checked, so **re-run it, do not quote this result.** Record the sha next
to the image's `.Created` stamp.

**3. Memory.** 1,919 MB available of 15.7 GB at 19:55Z. This binds only once A is written:
editing `CommandListener.cs` invalidates the `COPY src/ ./` layer at
`services/rithmic-bridge/Dockerfile:9`, so `dotnet publish` reruns, and AGENTS.md records a
build of that order bouncing the Docker engine mid-RTH on 2026-08-18. Read
`Memory\Available MBytes` immediately before the build.

**4. RTH. Expired.** GC RTH closed 17:30Z and ES/NQ cash at 20:00Z.

### The missing host SDK is a verification gate, not a deploy gate

`dotnet --list-sdks` does return empty at exit 0, and that still reads like a PATH problem and
still is not one. But it does **not** block the deploy: `services/rithmic-bridge/Dockerfile:1`
is `FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build`, so `docker compose build` compiles the
bridge inside Docker and never looks for a host SDK.

What it costs is the ability to run the xUnit suite against the C# change before shipping it.
That is worth naming rather than shrugging at, because AGENTS.md records that the test project
is not in the image build at all - the Dockerfile copies `src/` alone - so **the deploy
compiles the bridge and never runs its tests either way.** A and E therefore ship with no C#
test coverage unless the suite is run deliberately through
`docker run --rm -v <repo>:/src -w /src/services/rithmic-bridge mcr.microsoft.com/dotnet/sdk:8.0 dotnet test`,
which costs the same order of memory as blocker 3 and so lands under the same window.

### Today the bridge layers are cached, so the alarm could go alone

No bridge source is modified, so a deploy right now rebuilds the bridge from cache and is
cheap. If the feed-lag alarm is wanted live before A and E are written, that is the route -
it is still subject to blocker 2, which is a conversation with the other session rather than
a build.

### Already committed, also waiting on that deploy

`bridge.feed_age_seconds` and its CRITICAL 180s alarm are committed and **not deployed**
(`f2c4bd38`, `868d21c6`). They ship in the same `scripts/deploy.ps1` run. Until then nothing
alarms on feed lag, so the 2026-08-21 failure can recur unseen at the next cash open.

### If A is refused

Narrowing ES/NQ expirations via `weekly_max_days_to_expiry` works today with no rebuild,
because template 105 is per underlying **and** expiration. Top four roots are 42.6% of option
traffic, top ten are 74.1%. Strike-band narrowing does **not** work; that knob sits downstream
of the bottleneck.

---

## 2. Not mine: a heatmap test fails only in the full suite

`tests/heatmap/test_sampler.py::test_the_store_path_is_not_gated_on_a_wire_subscriber`

| | |
| --- | --- |
| Full suite | **fails** (1 of 6244) |
| That test alone | passes |
| `tests/heatmap/` as a directory | passes, 109 of 109 |

So it is a cross-suite ordering effect, not a broken assertion.

**It is not from the feed-lag work.** The test imports only
`booksmart.feeds.rithmic.order_book` and `booksmart.heatmap.*`, and `src/booksmart/heatmap/`
mentions neither file that work changed (`feeds/nats_feed.py`, `monitoring/service.py`).

**It is in the other session's live area.** They were committing that exact surface while this
was being measured: `339f2104 fix(heatmap): gate the book walk on a live subscriber` and
`b36783d5 test(ws): red on heat frames reaching a silent client`. Their task file is
`tasks/heatmap-phase-2-2026-08-21.md`.

Left alone deliberately, on the rule that adjacent code is not mine to change and a test
already failing before a piece of work started is a STOP rather than a cleanup. Recorded here
so it is not mistaken later for something the feed work broke.

**Reproduce with:** `PYTHONPATH=src python -m pytest tests -q`

---

## Suite state at the time of writing

`PYTHONPATH=src python -m pytest tests -q` -> **6243 passed, 1 failed, 27 skipped**, the one
failure being item 2. `python -m ruff check src scripts tests` -> clean.
