# Open items carried out of 2026-08-21

Written because the operator asked for the outstanding work to be recorded somewhere it will
not be lost. Two of these are mine and blocked on one window; one is not mine at all and is
here so the session that owns it can see it.

**Check this file before starting new work on the feed or the bridge.**

---

## 1. Bridge rebuild: ✅ CLOSED, both fixes deployed 2026-08-22 in `74eb7e2f`

**This section's title read *"two fixes written, committed, not deployed"* until 2026-08-23, and
that is struck rather than softened.** The rebuild window this item was held on arrived as part of
the heatmap Phase 2 deploy, so both fixes shipped on someone else's schedule rather than on their
own. Verified by ancestry rather than by reading the bridge source:
`git merge-base --is-ancestor` puts every commit in both rows below inside the deployed range.

Full reasoning and the measurements in `tasks/feed-lag-2026-08-21.md`; the decision row is
**D351** in `docs/work-inventory.md`.

| | Change | File | Status |
| --- | --- | --- | --- |
| **A** | Optional `update_bits` on `subscribe_options_underlying`, trade-only taps pass **2049** instead of 2051 | `CommandListener.cs` gains `ResolveOptionUpdateBits`; Python sends it from a shared `_chain_subscribe_command` | ✅ **Live**, `2a9ae0aa` `0c347081` `7600d5d1` `75578f5f` `8db49551` `3a56ea74` |
| **E** | `ReadFrameAsync`: hoist the 64 KiB buffer and `MemoryStream` to fields, drop one array copy, discard unknown fields on the template-id parse | `services/rithmic-bridge/src/Rithmic/RithmicConnection.cs` | ✅ **Live**, `896ed79f` |

**A is confirmed on the wire, not merely shipped**, and M4 below is what makes that distinction
matter. At the 2026-08-23 22:00Z Globex reopen the bridge logged `update_bits: 2049` on the
options chain subscribe. M4's failure mode was a resolver and a log line that both said 2049
while the encoded frame carried 2051, so a log reading alone would prove nothing; what closes it
is that the two tests `199048af` added decode the template-105 frame itself, and they are in the
shipped range. E carries no runtime signature by design, being behaviour-preserving.

**~~The C# half of both is uncompiled.~~ It compiles and the suite is green**, 254 passed / 0
failed / 0 skipped, 0 build warnings. Route and caveats two sections down. Both halves of A
are mutation-checked; E is behaviour-preserving and carries no test by design.

**Mutation results, all four applied to the shipped code and reverted:**

| | Mutant | Outcome |
| --- | --- | --- |
| M1 | `is > 0` becomes `is not null`, so an explicit `0` is honoured | killed by `ResolveOptionUpdateBits_ZeroFallsBack...` |
| M2 | the resolver ignores the request and always returns 2051 | killed by `ResolveOptionUpdateBits_HonoursATradeOnlyRequest` |
| M3 | `uint? UpdateBits` becomes a bare `uint` | killed by both nullable tests, and the xUnit analyzer flags it |
| M4 | the call site passes the constant instead of the resolved value | **SURVIVED**, then killed by two new tests, `199048af` |

**M4 is the one worth reading.** It left all 252 tests green while making the entire fix inert:
the resolver returns 2049, the log line says the chain was overridden to 2049, and the frame on
the wire carries 2051. A traffic cut that reports itself as applied and is not, which is the
same shape as the defect in the next section. `DispatchCommand` is now `internal` and two tests
decode the template-105 frame and read `update_bits` off it, so nothing between the parsed
command and the encoded request can be bypassed quietly.

M3 also confirmed the rationale for `uint?` rather than assuming it: with a bare `uint`, an
explicit `"update_bits": null` throws
`JsonException: The JSON value could not be converted to System.UInt32`, and that parse sits
upstream of `DispatchCommand`, so the whole subscribe is dropped as `nats.command_parse_error`.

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

On the Python side one mutant survived and was deliberately not force-killed: dropping the `if`
guard around the flag clear is **equivalent**, because `_publish_status` returns early on an
unchanged status. Recorded rather than pinned with a contrived call-count assertion. That is a
different case from C# M4 above, which was a real hole and was closed.

**A removes 99.8-99.99% of option traffic and costs UOA nothing measurable.** Every strike and
expiration stays subscribed on all three products. The four checks behind "nothing measurable"
are in the feed-lag file; the load-bearing one is that **2,616 of 2,616 option trades carried
an exchange aggressor**, and `uoa/types.py:151` prefers that aggressor over the bid/ask
inference, so the quote path feeds `state.bid`/`state.ask`, which nothing reads.

**E raises the throughput ceiling and changes no behaviour.** The loop is single-reader, so
hoisting is safe.

### What actually blocks the deploy, re-measured 2026-08-21 19:55Z

✅ **ALL FOUR BLOCKERS ARE SPENT. The deploy ran on 2026-08-22 and shipped `74eb7e2f`.** Read
everything below as the record of how the gate was found and cleared, not as a gate. It is kept
whole rather than trimmed because the two corrections inside it are the reusable part: N8 was
never the binding check (`scripts/deploy.ps1:466` is, and it is whole-tree), and a dirty path on
a tree three sessions share clears by its owner committing rather than by anyone waiting.

The paragraph that used to sit here named the missing host .NET SDK as the gate. **That is
wrong and is corrected below**, because it would have had a later session waiting on a
condition that never blocked anything. The four real blockers, in the order they bind:

**1. ~~The code is not written.~~ CLOSED 2026-08-21 20:44Z.** This was the only blocker with
no external gate, and it is the only one I could close alone. A and E are committed through
`896ed79f`. Every remaining blocker belongs to someone or something else.

**2. ~~The other session has the deploy explicitly blocked, and it is not separable from mine.~~
❌ CLOSED 2026-08-22, and it was never live by the time it was first quoted here.** The heatmap
session read both candidate lines in its own file and neither held: the heading
`### 2.8 part 3, the deploy, still BLOCKED` sat over a body whose first sentence said both
reasons were gone, and the second instance was inside `~~strikethrough~~` with its supersession
four lines below it. Corrected in **`033911fa`**, which moves the supersession into the heading
and above the dead text. Both council legs are ACCEPT-WITH-FIXES with every finding closed and
mutation-pinned; the last blocker of any kind was opus FINAL-O12, on the DEPLOY ACTION rather
than on that phase's code, cleared by `1fe5828a` plus `384e3761`. 🔑 **A heading is where a
searcher stops and `~~strikethrough~~` does not survive a grep**, so five citations of a dead
block cost the same as five readings of a too-small gate, two paragraphs down: both are a
document reporting a state it no longer holds, and neither is caught by re-reading the line.
The separability argument below still stands and is now the whole of what remains. Recorded as
originally written:
`tasks/heatmap-phase-2-2026-08-21.md:539` read *"2.8 part 3, DEPLOY, BLOCKED. Do not run it"*,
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

**Re-run a third time, at `HEAD=0702dd73`. Still failing, and on a different file again:**

```
 M frontend/src/features/options/optionsHistory.test.tsx
 M frontend/src/features/orderflow/lastSession.test.ts
 M frontend/src/services/ws/topics.ts
?? frontend/src/test/must.ts
```

`server.py` is committed and gone from the list; `frontend/src/services/ws/topics.ts` has taken
its place and is equally a non-test path. **Three readings, three different answers, and that is
the finding rather than the individual file.** N8 was written as a precondition to satisfy, which
reads as though there is a file to wait on. On a tree two sessions share with no branches there
usually is not: the other session commits and re-dirties continuously, so the check is a snapshot
of whether *this instant* is safe, and it is only meaningful when run in the same turn as the
build. Do not chase the named file. Re-run the command.

**Readings four and five, 2026-08-22 at `HEAD=783782ff`, and they settle it.** Four was 35 staged
deletions under `src/booksmart/indicators/iceberg/` plus four dirty `indicators/` paths; five, an
hour later, is `src/` clean and four dirty non-test frontend paths (`features/orderflow/
tapeEvent.ts`, `services/mock/fixtures/events.ts`, `services/mock/history.ts`, `types/events.ts`)
from the tape/marker work around `e2711f69`. **Five readings, five different sets, and not once a
pass.** The iceberg set was resolved by its own owner in `1fe5828a` (38 files, 3,814 deletions,
written up in `tasks/iceberg-suite-deletion-2026-08-22.md`), which is the right outcome and also
the illustration: the way a dirty path clears is that the session holding it commits, not that
anyone waits.

🔑 **AND N8 WAS NEVER THE GATE THAT MATTERED. Corrected 2026-08-22, and this is the correction
that actually moved the deploy.** N8 is the heatmap session's own precondition, scoped
`-- src frontend/src`. The binding gate is `scripts/deploy.ps1:466`, which is
`git status --porcelain --untracked-files=no` over the **whole tree**, exiting 1 unless `-Force`.
So it catches `docs/` and `tasks/`, which N8 cannot see, and reading N8 alone had me reporting a
blocker set that was too small for five readings running.

**Nine files failed it, and none belonged to any live session.** Six documentation files at mtime
`2026-08-17T04:24:26.98Z`, and `frontend/src/test/must.ts` plus its two consumers at
`2026-08-20T03:17:17.36Z`. Within each set every mtime is identical to the millisecond while the
ctimes are days apart and distinct, so the write preserved the inode and was a script pass rather
than the `Edit` tool. 🔑 **And `must.ts` itself has ctime and mtime 3 ms apart while both of its
consumers were rewritten two days later, which reads as created once and never touched since.** So
the listing already answered both questions the three-session inquiry was opened to settle - one
unit or three files, and written by a tool or by a session - before anyone was asked. Read the two
stamps ACROSS a set and not only within one file; the tell already in `AGENTS.md`'s premise-trap
list covers a single file, and the set-level form is what was missing. Three sessions each cleared
themselves against their own commits and their session-start snapshots. **Committed on the operator's ruling of 2026-08-22 as `e99b578a` and
`d2d04f02`**, recommendation mine; register row in `tasks/operator-rulings.md`.

⚠️ **Two things the gate could not have told anyone, and both are worth carrying.** First,
`must.ts` was **untracked** and is imported by exactly its two consumers, so committing the
tracked pair alone would have shipped a tree that fails `tsc -b` on a clean checkout, invisible to
a gate that passes `--untracked-files=no`. Second, `npx eslint .` reading **exit 0** was
conditional on that uncommitted work: 15 of the 16 standing errors were closed only in the working
tree, so a clean checkout still had them. **A green lint reading is a claim about the tree, not
about the repository**, and the discriminator is free, which is `git status` next to it.
✅ **That conditionality is now PERMANENTLY closed rather than merely satisfied, because
`d2d04f02` tracked `must.ts`**: the reading no longer depends on anything uncommitted, so it
survives a clean checkout. Stated the same way in the shared memory `booksmart-terminal-test-env`
so "conditional" cannot be read there as still-perishable.

Gate now, verbatim: `git status --porcelain --untracked-files=no` returns empty. `npm run
typecheck` exit 0, `npx eslint .` exit 0.

⚠️ **AGENTS.md says "two sessions share this working tree" and that is now an undercount.** Three
were active on it simultaneously on 2026-08-22: this one, the heatmap Phase 2 session, and the
book-persistence / D358 build session, which reached me by cross-session message asking whether
the staged deletions were mine. Nothing about the hazard changes except its rate, which is the
part that matters for a snapshot check: with three writers a clean N8 reading is perishable
inside a single turn.

**3. Memory. Still binding, though it has recovered.** 1,625 MB on the last reading, 1,481 MB at
21:09Z, against 714 MB at 20:44Z and 579 MB at its worst. The full Python suite was holding roughly 1.4 GB of that and
released it on finishing. This binds hard now that A is written: `CommandListener.cs` and `RithmicConnection.cs`
both invalidate the `COPY src/ ./` layer at `services/rithmic-bridge/Dockerfile:9`, so
`dotnet publish` reruns from scratch, and AGENTS.md records a build of that order bouncing the
Docker engine mid-RTH on 2026-08-18. **Read `Memory\Available MBytes` immediately before the
build and abort under 1,800 MB.** The live trading stack and the other session share this host,
so there is no version of this where a bounced engine costs only my work.

**4. RTH. Expired.** GC RTH closed 17:30Z and ES/NQ cash at 20:00Z.

### The C# is compiled and tested. This section is now the record of how, not a gate

**RESOLVED 2026-08-21 21:05Z. The bridge suite runs 254 passed, 0 failed, 0 skipped in 7s**, and
the C# of both fixes compiles clean with 0 warnings and 0 errors. This is the run:

```
docker run --rm --memory=1500m --memory-swap=3000m \
  -v "<repo>\services\rithmic-bridge:/src" -w /src \
  mcr.microsoft.com/dotnet/sdk:8.0 dotnet test --nologo -v quiet
```

Mount only `services/rithmic-bridge`, not the whole repo: the solution needs nothing above it.
Run it from **PowerShell**, because the Bash tool's MSYS layer rewrites the container-side
`/src` into a host path. `--memory` is a hard cap, so this cannot take the host down the way a
full deploy build can; `dotnet test` builds the solution itself, so no host SDK is involved.

**The host SDK still does not exist and still does not matter.** `dotnet --list-sdks` returns
empty at exit 0, which reads like a PATH problem and is not one. It blocks neither the deploy
(`services/rithmic-bridge/Dockerfile:1` is `FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build`)
nor the tests (the container above has one).

**The deploy still never runs these tests**, because the bridge Dockerfile copies `src/` alone
and the test project is not in the image. So the command above is the only thing that runs
them, and it has to be run deliberately after any bridge change.

⚠️ **The run writes Linux `bin/` and `obj/` into the shared working tree.** Both are gitignored
and dockerignored, so nothing leaks into a commit or an image, and the host cannot build
anyway. It does mean a `TestResults/` directory appears if you pass `--logger trx`; delete it.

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

### Rode the same deploy, and is now live

`bridge.feed_age_seconds` and its CRITICAL 180s alarm (`f2c4bd38`, `868d21c6`) are ✅ **deployed**,
in the same `74eb7e2f` run as A and E. Both are ancestors of it. This paragraph used to close with
*"until then nothing alarms on feed lag, so the 2026-08-21 failure can recur unseen at the next
cash open"*, and that gap is now shut: the alarm is armed for the 2026-08-24 cash open, which is
the first one it covers.

### If A is refused

Narrowing ES/NQ expirations via `weekly_max_days_to_expiry` works today with no rebuild,
because template 105 is per underlying **and** expiration. Top four roots are 42.6% of option
traffic, top ten are 74.1%. Strike-band narrowing does **not** work; that knob sits downstream
of the bottleneck.

---

## 2. ~~Not mine: a heatmap test fails only in the full suite~~ CLOSED

**Closed 2026-08-21 20:53Z by the other session, not by me.** `019915c3 fix(heatmap): contain
a bad cadence inside the sampler helper` fixed it, and the full suite now runs **6277 passed,
27 skipped, 0 failed** in 606s at `47124a95`. The section below is kept as written because it
records what was measured while it was still failing, and because the reasoning about why it
was not from the feed work is what kept it from being chased.

---

### Original entry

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

## Suite state

| When | Command | Result |
| --- | --- | --- |
| 19:55Z | `PYTHONPATH=src python -m pytest tests -q` | 6243 passed, **1 failed**, 27 skipped |
| 20:53Z, at `47124a95` | same | **6277 passed, 0 failed, 27 skipped**, 606s |
| 20:45Z | `python -m ruff check src scripts tests` | clean |

The failure is gone and the count is up 34, both from the other session's commits plus the
seven Python tests written here. Ruff was **not** clean mid-session: `G201` at
`src/booksmart/main.py:2083`, blamed to `45695ca9`, which is theirs and was dirty at the time.
It is clean now without my touching it.

The C# suite has **not** run. That is the one verification still owed, and it is item 1 of
NEXT in `tasks/feed-lag-2026-08-21.md`.
