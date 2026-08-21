# Open items carried out of 2026-08-21

Written because the operator asked for the outstanding work to be recorded somewhere it will
not be lost. Two of these are mine and blocked on one window; one is not mine at all and is
here so the session that owns it can see it.

**Check this file before starting new work on the feed or the bridge.**

---

## 1. Bridge rebuild: two fixes written, committed, not deployed

Both are **mine to take** and both are held on the same gate, which is the rebuild window, not
a decision. Full reasoning and the measurements in `tasks/feed-lag-2026-08-21.md`; the
decision row is **D351** in `docs/work-inventory.md`.

| | Change | File | Status |
| --- | --- | --- | --- |
| **A** | Optional `update_bits` on `subscribe_options_underlying`, trade-only taps pass **2049** instead of 2051 | `CommandListener.cs` gains `ResolveOptionUpdateBits`; Python sends it from a shared `_chain_subscribe_command` | **Written**, `2a9ae0aa` `0c347081` `7600d5d1` `75578f5f` `8db49551` `3a56ea74` |
| **E** | `ReadFrameAsync`: hoist the 64 KiB buffer and `MemoryStream` to fields, drop one array copy, discard unknown fields on the template-id parse | `services/rithmic-bridge/src/Rithmic/RithmicConnection.cs` | **Written**, `896ed79f` |

**The C# half of both is uncompiled**, and that is a standing condition rather than an
oversight: `dotnet restore` has no network inside the SDK container and the host has no SDK,
so the first compile either fix gets is the one inside `docker compose build`. The Python half
of A is tested and mutation-checked.

### A had a prerequisite defect, and it was the same failure class as the task itself

`_on_option_bbo` was the only path clearing `_awaiting_first_quote`. `_on_option_trade` filled
`_quotes` and `_last_update` and left the flag standing, and `is_healthy` reads the flag before
it looks at either. A removes BBO from the ES and NQ taps outright, so both products would have
reported *"Waiting for first live options quote"* for the life of the process while UOA ran
fine underneath - a dark-feed report on a feed that is not dark, which is where this whole task
started. Found before a line of A was written, pinned red in `2a9ae0aa`, fixed in `0c347081`.

Second finding on the same fix: `resubscribe_after_bridge_restart` built the subscribe command
independently of `_do_subscribe_chain`. Bits carried on only the initial path come back as full
quote traffic at the next bridge restart, which is the moment nobody looks because the feed
reads as recovered. One shared builder now, pinned by a third test.

One mutant survived and was deliberately not force-killed: dropping the `if` guard around the
flag clear is **equivalent**, because `_publish_status` returns early on an unchanged status.
Recorded rather than pinned with a contrived call-count assertion.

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

**1. ~~The code is not written.~~ CLOSED 2026-08-21 20:44Z.** This was the only blocker with
no external gate, and it is the only one I could close alone. A and E are committed through
`896ed79f`. Every remaining blocker belongs to someone or something else.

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

Any non-test path in the first output stops the deploy. **It has now flipped, and it flipped
without anyone touching it, which is the point of re-running it rather than quoting it.** At
19:55Z the output was three frontend paths, all test-only, so N8 passed. At 20:44Z it is:

```
 M frontend/src/features/options/optionsHistory.test.tsx
 M frontend/src/features/orderflow/lastSession.test.ts
 M src/booksmart/websocket/server.py
?? frontend/src/test/must.ts
```

`src/booksmart/websocket/server.py` is a non-test path, so **N8 fails and the deploy stops.**
It is the other session's file and their in-flight edit; nothing here waits on me. Record
`HEAD` next to the image's `.Created` stamp when it does run, and re-run the two commands in
the same turn as the build.

**3. Memory. Binding now, and worse than it was.** 714 MB available of 15.7 GB at 20:44Z,
commit at 77.2%, against 1,919 MB at 19:55Z. It has oscillated between 579 and 2,769 MB all
session. This binds hard now that A is written: `CommandListener.cs` and `RithmicConnection.cs`
both invalidate the `COPY src/ ./` layer at `services/rithmic-bridge/Dockerfile:9`, so
`dotnet publish` reruns from scratch, and AGENTS.md records a build of that order bouncing the
Docker engine mid-RTH on 2026-08-18. **Read `Memory\Available MBytes` immediately before the
build and abort under 1,800 MB.** The live trading stack and the other session share this host,
so there is no version of this where a bounced engine costs only my work.

**4. RTH. Expired.** GC RTH closed 17:30Z and ES/NQ cash at 20:00Z.

### The missing host SDK is a verification gate, not a deploy gate

`dotnet --list-sdks` does return empty at exit 0, and that still reads like a PATH problem and
still is not one. But it does **not** block the deploy: `services/rithmic-bridge/Dockerfile:1`
is `FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build`, so `docker compose build` compiles the
bridge inside Docker and never looks for a host SDK.

What it costs is the ability to run the xUnit suite against the C# change before shipping it.
That is worth naming rather than shrugging at, because AGENTS.md records that the test project
is not in the image build at all - the Dockerfile copies `src/` alone - so **the deploy
compiles the bridge and never runs its tests either way.** A and E ship with their six new
xUnit tests unexecuted unless the suite is run deliberately.

**~~The container has no network.~~ REFUTED 2026-08-21 20:52Z, measured twice.** A single
`NU1301: Unable to load the service index for source https://api.nuget.org/v3/index.json`
earlier in the session was written up as a property of the container. It is not one:

```
docker run --rm --memory=256m mcr.microsoft.com/dotnet/sdk:8.0 sh -c "getent hosts api.nuget.org"
-> 2.20.13.132 / 2.20.13.137, resolved
docker run --rm --memory=256m mcr.microsoft.com/dotnet/sdk:8.0 \
  sh -c "curl -s -o /dev/null -w 'HTTP=%{http_code}' --max-time 25 https://api.nuget.org/v3/index.json"
-> HTTP=200
```

DNS and TLS both work, so `dotnet restore` has a live feed and **the cache mount below is not
needed.** The NU1301 was transient, which was the wrong half of a right instinct: it was
correctly reported as observed and incorrectly generalised into "the container has no network"
off one observation. This is the same shape as the blocked-probe list in AGENTS.md - re-test a
"blocked" thing before repeating that it is blocked.

**The one remaining gate on the xUnit run is therefore memory alone**, which is blocker 3.

**The offline fallback would not have closed it either, and the gap is exactly one package.**
Kept here because it is the fallback if the network goes again. The host
cache at `C:\Users\<user>\.nuget\packages` holds 45 packages covering every direct and
transitive reference of both projects at the right version, with one exception:

| Package | csproj wants | Host cache holds |
| --- | --- | --- |
| `MessagePack` | 2.5.301 | 2.5.187 |
| `MessagePack.Annotations` | 2.5.301 | 2.5.187 |
| everything else, 43 of 45 | | matches |

The cache predates `9a72bdd2` (2026-08-12), which bumped MessagePack off eleven advisories.
So a mounted-cache restore fails on that one package, and **it fails on the src project, which
both C# fixes live in** - the test project's own references are all cached.

```
docker run --rm --memory=2g --memory-swap=3g \
  -v "<repo>:/src" \
  -v "C:\Users\<user>\.nuget\packages:/root/.nuget/packages" \
  -w /src/services/rithmic-bridge mcr.microsoft.com/dotnet/sdk:8.0 dotnet test --nologo
```

Drop the second `-v` now that the network is measured working; keep it only if a restore fails
again. **Neither form has been started**, because the memory guard fired every time: 514, 649,
686, 688 and 714 MB across the attempts, against an abort floor of 1,800.

### The bridge layers are no longer cached, so the cheap route has closed

This section used to say a deploy would rebuild the bridge from cache because no bridge source
was modified. **That stopped being true at `3a56ea74`.** Both C# files sit under
`COPY src/ ./`, so the publish now reruns in full and blocker 3 applies to any deploy from
here, including one meant only to ship the alarm. There is no longer a cheap version of this
run.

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
