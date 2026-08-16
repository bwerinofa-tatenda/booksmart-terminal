# C1 gate 1: bridge `reseed` (inert on arrival)

```
STATUS: complete
LAST UPDATED: all findings verified, refutations run, report written in full
LEGS: opus: blind review COMPLETE and written here
      fable: NOT DISPATCHED. This agent carries no Agent tool and cannot dispatch a second leg.
      SHAPE: SINGLE STRONG LEG at max, per A-D33 as amended by D252. THIS IS NOT A COUNCIL.
             Do not later cite it as one. A second leg was never run and never failed; it was
             never launchable from inside this agent.
CONFIRMED: G1, G2 (majors); m1, m2, m3, m4, m5 (minors)
REFUTED: 10 candidates, listed in full below with the evidence that killed each
OUTSTANDING: nothing. Deploy (C1 step 4) is out of this review's scope by the dispatch.
```

**Verdict: FIX-FIRST.** No blocker. Two majors, both test-adequacy on the live market-data path,
both with the exact missing test already written and demonstrated below. The shipped code is
correct; what is wrong is that two of its load-bearing guards are unheld by any test, and one of
them is the guard C2's STOP gate depends on.

**Subject:** schedule row 3 of `tasks/book-persistence-plan.md`, Part C phase C1 steps 2 and 3.

**Commits reviewed:**
- `3544740` test(bridge): pin the reseed frame sequence (the red test, alone)
- `bcf88f5` feat(bridge): add the reseed market-data action

**Cull: 17 raw findings -> 7 verified, 10 refuted.**

**Note on tracking:** `.gitignore:84` is `docs/*` and this file has no negation, so it is untracked
until `!docs/book-persistence-c1-gate-1.md` is added. This agent is read-only and did not add it.

---

## Method, and why nothing in the repo was touched

Two sessions share this working tree (AGENTS.md), and the other one committed five times during this
review (`8ce2ea8` through `c219afa`). So every mutation was applied to a **copy** of
`services/rithmic-bridge` in the session scratchpad, never in place:

```
<scratch>\bridge   working copy for mutation
<scratch>\red      tree at 3544740, for the red-before-green check
<scratch>\pre      tree at 4afddfc, for the pre-C1 baseline
```

Runner, per the dispatch:
```
docker run --rm -v '<dir>:/src' -v gatenuget:/root/.nuget/packages -w /src \
  mcr.microsoft.com/dotnet/sdk:8.0 dotnet test . --nologo
```

`git status --porcelain services/` is empty before and after. `git diff bcf88f5 HEAD -- services/` is
empty, so the bridge tree at HEAD is byte-identical to `bcf88f5` and every measurement below applies
to the commit under review even though HEAD has moved.

## Mechanical gates, all run

| gate | result |
|---|---|
| `dotnet test services/rithmic-bridge` on the real tree | **215 passed, 0 failed** |
| same on the scratch copy | 215 passed, 0 failed |
| pre-C1 baseline at `4afddfc` | **211 passed, 0 failed** (the plan's carried figure is correct) |
| red stage 1: build at `3544740` | **4 x `error CS1061` on `ReseedMarketData`**, exit 1 |
| red stage 2: `3544740` + a no-op stub | **3 failed, 212 passed**; the one that passes is `Reseed_LeavesDesiredFuturesIntact` |
| `git show --numstat` both commits | 124/0, 17/0, 71/0. **Pure additions, zero deletions.** |

211 -> 215 is exactly "211 plus the four new tests", as the plan's step 3 verify line requires.

## Mutation matrix (re-derived and re-run by me, not taken from the implementer's report)

| id | mutation | result | verdict |
|---|---|---|---|
| A | `if (wasActive)` -> `if (true)` | `Reseed_OnUnknownSymbol_SendsOnlySubscribe` failed, 1/214 | KILLED, exactly the named test |
| B | swap the two `Request` enums between the legs | `Reseed_OnActiveSymbol_...`, `Reseed_OnUnknownSymbol_...`, `Reseed_WithDelayMs_...` failed, 3/212 | KILLED, superset of the named test |
| C | body -> `UnsubscribeMarketData` + delay + `SubscribeMarketData` | **0 failed, 215 passed** | **SURVIVED** |
| D | delete `lock (_subsLock) _activeSubscriptions.Add(key);` | **0 failed, 215 passed** | **SURVIVED** |
| E | `if (delayMs > 0)` -> `if (delayMs < 0)` | `Reseed_WithDelayMs_...` failed, 1/214 | KILLED |
| F | drop `UpdateBits` from `SendMarketDataRequestAsync` | `Reseed_OnActiveSymbol_...` failed, 1/214 | KILLED |

A, B and E reproduce the implementer's reported mutations 2, 3 and 4 exactly, to the failing test
name and to the pass/fail counts. Their mutation 1 (partial borrow, unsubscribe leg only) was not
re-run because C subsumes it and C is the shape a maintainer would actually write.

---

## VERIFIED FINDINGS

### G1 [major] M10's guard does not kill the natural wrong implementation

`services/rithmic-bridge/tests/BookSmart.Tests/SubscriptionManagerTests.cs`,
`Reseed_LeavesDesiredFuturesIntact`.

**Problem.** Mutation C replaces the whole body of `ReseedMarketData` with:

```csharp
await UnsubscribeMarketData(symbol, exchange, ct);
if (delayMs > 0) await Task.Delay(delayMs, ct);
await SubscribeMarketData(symbol, exchange, ct);
```

**All 215 tests pass**, including `Reseed_LeavesDesiredFuturesIntact`, which the plan
(`tasks/book-persistence-plan.md:2643-2645`) and the commit message both call "the one that protects
a live product from going dark".

**Why it's wrong.** `SubscribeMarketData` re-adds `_desiredFutures[key]` at
`SubscriptionManager.cs:122`, so by the time the test reaches `ClearAll()` and
`ResubscribeFuturesAsync()` the desired set is whole again. The test asserts the desired set **after
the reseed returns**. M10's hazard is about the desired set **during** the reseed and **after a
failed send**:

- `UnsubscribeMarketData` removes the key from `_desiredFutures` at `:193`, before the send.
- `SendOrRollbackAsync` restores only `_activeSubscriptions` at `:209`, deliberately (`:91-96`).
- So a thrown unsubscribe send under mutation C leaves `_desiredFutures` permanently one symbol
  short, and the next reconnect replays without it. That is a live product dark until a bridge
  restart, which is M10 verbatim.
- With no throw at all, a reconnect landing between the two calls replays the same short set.

The test is also green against a **no-op stub** (red stage 2 above), so before mutation it had
demonstrated nothing at all. Its only demonstrated discrimination is against the implementer's
mutation 1, a partial borrow that nobody would write.

**Suggested fix.** Add the test below. It passes against the shipped code and is the only test that
fails under mutation C (measured: `Failed: 1, Passed: 216, Total: 217`).

```csharp
[Fact]
public async Task Reseed_LeavesDesiredFuturesIntact_WhenTheUnsubscribeSendThrows()
{
    await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);
    _sentFrames.Clear();

    _sendThrows = true;
    await Assert.ThrowsAsync<IOException>(() =>
        _subscriptions.ReseedMarketData("GCZ6", "COMEX", 0, CancellationToken.None));
    _sendThrows = false;

    _subscriptions.ClearAll();
    _sentFrames.Clear();
    await _subscriptions.ResubscribeFuturesAsync(CancellationToken.None);

    var symbols = _sentFrames
        .Select(f => RequestMarketDataUpdate.Parser.ParseFrom(f))
        .Select(r => r.Symbol)
        .ToHashSet();
    Assert.Contains("GCZ6", symbols);
}
```

### G2 [major] Nothing pins the re-activation, and C2's STOP gate depends on it

`services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:260`,
`lock (_subsLock) _activeSubscriptions.Add(key);`

**Problem.** Mutation D deletes that one line. **All 215 tests pass.** No test asserts
`_activeSubscriptions` state after a reseed, in any form.

**Why it's wrong.** Three consequences, none of them caught:

1. **C2's deciding measurement returns a false negative.** The probe
   (`tasks/book-persistence-plan.md:2680-2685`) publishes `reseed` **twice**. Without the re-add the
   second `reseed` sees `wasActive == false`, skips the UNSUBSCRIBE and sends a bare SUBSCRIBE on a
   stream Rithmic never stopped. Rithmic is owed no image, image #2 is absent, and the STOP gate at
   `:2690-2693` fires with the conclusion "Rithmic withholds the image per session" for a purely
   bridge-side reason. That is the single decision the whole of Part C exists to make, and it would
   be answered wrongly in the direction that abandons a working design.
2. **The probe teardown silently no-ops.** `UnsubscribeMarketData` returns early at `:196` when
   `wasActive` is false, so the probe's `finally` `unsubscribe` puts nothing on the wire and `MESU6`
   keeps streaming on the shared production bridge connection.
3. **In C3 production a roll after a reseed leaks.** Same early return: the roll's
   `UnsubscribeMarketData(oldSymbol)` sends nothing and the old contract streams on.

**Suggested fix.** Add the test below. It passes against the shipped code and is the only test that
fails under mutation D (measured: `Failed: 1, Passed: 216, Total: 217`). It also pins C2's two-leg
sequence directly, which nothing else does.

```csharp
[Fact]
public async Task Reseed_Twice_StillSendsUnsubscribeOnTheSecondPass()
{
    await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);
    await _subscriptions.ReseedMarketData("GCZ6", "COMEX", 0, CancellationToken.None);
    _sentFrames.Clear();

    await _subscriptions.ReseedMarketData("GCZ6", "COMEX", 0, CancellationToken.None);

    Assert.Equal(2, _sentFrames.Count);
    Assert.Equal(RequestMarketDataUpdate.Types.Request.Unsubscribe,
        RequestMarketDataUpdate.Parser.ParseFrom(_sentFrames[0]).Request);
    Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe,
        RequestMarketDataUpdate.Parser.ParseFrom(_sentFrames[1]).Request);
}
```

### m1 [minor] `delay_ms` is the only non-nullable value type on `BridgeCommand`, so an explicit null kills the whole command

`services/rithmic-bridge/src/Nats/CommandListener.cs:582-583`.

Measured, not reasoned. Four throwaway tests against the shipped code:

- `{"action":"reseed","symbol":"MESU6","exchange":"CME"}` -> `DelayMs == 0`. Fine.
- `{... ,"delay_ms":null}` -> **throws `JsonException`**. The parse is at `:64`, upstream of
  `DispatchCommand`, so the exception is caught at `:72-75` and logged as `nats.command_parse_error`;
  the whole command is dropped, not just the field.
- `{... ,"delay_ms":-5}` -> parses to `-5`, and `if (delayMs > 0)` skips it. No exception. Safe.
- A round-tripped `BridgeCommand` now serialises `"delay_ms":0`.

Every other optional numeric on `BridgeCommand` is nullable (`int?`, `long?`, `double?`) and
tolerates an explicit null. The frozen spec at `:2656` names `public int DelayMs` verbatim, so the
implementer followed it exactly and this is a spec defect rather than an implementation one. It only
bites when C3's `book_reseed.py` starts publishing: a setting that is `None` serialises to
`"delay_ms": null` and the reseed is dropped with no reseed-specific log. Either make it `int?` and
read `cmd.DelayMs ?? 0`, or make C3's publisher omit the key when it has no value.

### m2 [minor] The delay head-of-line blocks the command loop, against this file's own documented rule

`services/rithmic-bridge/src/Nats/CommandListener.cs:111-121`.

`case "reseed"` is awaited inline in `DispatchCommand`, which is awaited inline in the
`await foreach` at `:70`, so `await Task.Delay(delayMs, ct)` at `SubscriptionManager.cs:254` stalls
every other command on `rithmic.command` for its duration, including `roll` and `unsubscribe`. The
same file already states the rule and takes the other branch at `:157-158`: "Run off the command loop
like history_replay: a 30s symbol search must not head-of-line block subscribe/roll commands behind
it."

Bounded in practice: C3 publishes 0 and C2's escape hatch is 500 ms (C-D4), so this is currently a
half-second at worst. It is worth a comment saying so, because the field is an unbounded `int`
arriving over NATS and nothing clamps it.

### m3 [minor] The C0 baseline was recorded AFTER C1, and the C# number was carried from a document rather than measured

Commit timestamps: `3544740` 14:26:48, `bcf88f5` 14:28:36, `922885b` (the baseline) **14:32:14**.

Plan step 1's verify line (`:2631-2633`) says the numbers go into the working notes **before C1
starts**, and that "if anything is already red, STOP" - an AGENTS.md STOP condition that cannot be
evaluated without the step. It was evaluated after the fact, and `922885b` says so plainly: "The C#
figure of 211 is carried from the plan, not re-taken, because this host has no .NET SDK, and C1 has
already invalidated it."

The stated reason does not survive: the SDK container path in the dispatch is exactly how I took the
number, and it works. **I have now taken it: 211 passed, 0 failed at `4afddfc`.** So the carried
figure was right, nothing was red, and the STOP would not have fired. No substantive harm; the
remedy is one measured line in `tasks/book-persistence-baselines-2026-08-16.md` replacing the carried
one, with the container command beside it.

### m4 [minor] Neither log string is pinned, and success criterion 3 rests on both

`SubscriptionManager.cs:266-267` (`rithmic.reseed_market_data`) and `CommandListener.cs:117-118`
(`nats.command_reseed`). Success criterion 3 (`:2569-2572`) and risk row m1 (`:1983`) both turn on
these exact strings, and the plan's own framing is that "both strings are named so a criterion cannot
be written against a string that does not exist". No test asserts either one; a typo in a rename
would pass 215/215 and surface only as a criterion that can never be met on a live product.

Half of this is structural and not fixable here: `CommandListener` is never constructed in the test
project (confirmed: `grep -rn "new CommandListener" services/rithmic-bridge/tests/` returns nothing),
which is C-D1's premise. `rithmic.reseed_market_data` is reachable in principle through a Serilog
sink, but `_log` is a static `Log.ForContext`, so pinning it means a global sink swap. Recording the
exposure is the proportionate answer; C1 step 4's deploy verification is where it actually gets
caught.

### m5 [minor] A reconnect racing a reseed can duplicate a SUBSCRIBE and, on a throw, clear a key the reconnect legitimately set

`SubscriptionManager.cs:245` and `:260-264`.

`ReseedMarketData` takes the key out of `_activeSubscriptions` and puts it back. NATS commands cannot
interleave (one `await foreach`), but `RithmicConnection.RunAsync` runs on its own task and calls
`ClearAll()`, `SubscribeMarketData` and `ResubscribeFuturesAsync` on reconnect. A reconnect landing
inside the reseed window therefore adds the key and sends its own SUBSCRIBE; the reseed then resumes,
its `Add` is a silent no-op (the return value is discarded, unlike `SubscribeMarketData:123`), and it
sends a second SUBSCRIBE. If that send throws, its rollback at `:264` removes a key the reconnect had
correctly set, leaving the bridge believing a live stream is not subscribed.

Self-healing: `_desiredFutures` is untouched throughout, so the next reconnect restores the belief.
Low impact and I am not asking for a redesign. The shape that removes the window is
`_activeSubscriptions.Contains(key)` instead of `Remove`, with a single `Add` afterwards and the
rollback conditioned on `!wasActive`; it is not obviously simpler, so it is a judgement call rather
than a defect. No test covers any of it.

---

## REFUTED, with what killed each

1. **The new case breaks "inert on arrival".** REFUTED. `grep -rn "reseed"` over `src/`, `scripts/`
   and `frontend/src/` finds no publisher of `action="reseed"`; every `rithmic.command` publisher in
   the repo (`nats_feed.py` x4, `historical.py`, `nats_options_feed.py`, four `scripts/probe_*` and
   `scripts/test_discovery*`) sends `subscribe`, `unsubscribe`, `roll`, `get_front_month`,
   `history_replay` or the options actions. `ReseedMarketData` and `SendMarketDataRequestAsync` have
   exactly one caller each, both new. All three files are pure additions (0 deletions), so no
   existing path changed. **Inert on arrival: CONFIRMED.**
2. **Adding `delay_ms` changes existing command handling.** REFUTED with one surviving edge worth
   stating: `{"action":"subscribe", ..., "delay_ms":null}` would have been ignored before and now
   throws at parse. No publisher sends the key at all, so it is unreachable today. Covered forward by
   m1.
3. **`delay_ms:0` now leaks into published NATS payloads.** REFUTED. All three
   `JsonSerializer.Serialize(cmd, ...)` sites (`:208`, `:283`, `:475`) are Serilog warning lines on
   invalid-command paths. Nothing publishes a `BridgeCommand`.
4. **A negative `delay_ms` throws `ArgumentOutOfRangeException` out of `Task.Delay`.** REFUTED by
   measurement: it parses to `-5` and `if (delayMs > 0)` skips the delay entirely.
5. **Cancellation between the two frames leaves a product unsubscribed.** REFUTED. `ct` is
   `CommandListener._cts.Token`, linked from `Program.cs:115`'s app token and cancelled only by
   shutdown or `DisposeAsync`. The socket dies with the process, so there is nothing to leave dark.
6. **A thrown SUBSCRIBE send takes a product dark with no recovery.** REFUTED, and this was the
   candidate blocker. `SendFrameAsync` (`RithmicConnection.cs:400-421`) throws only from
   `_ws.SendAsync` on a broken socket or from `_sendLock.WaitAsync(ct)` on shutdown. A broken socket
   faults `ReadLoopAsync`, which is caught at `:130-134`, disposed at `:135-144` and reconnected at
   `:148-152`; the reconnect runs `ClearAll()` then `ResubscribeFuturesAsync()` off `_desiredFutures`,
   which the reseed never touched. Recovery is structural. C-D2's design intent holds in the shipped
   code.
7. **The `case "reseed"` body violates C-D1's "one call and nothing else".** REFUTED as a finding.
   The same spec (step 3, `:2658`) requires `nats.command_reseed` to be logged there, so the two
   clauses cannot both be met literally; the implementer took the only reading that satisfies success
   criterion 3, and the substantive half of C-D1 (no `_liveBars` token on either leg, per C-D3 and
   M11) is met exactly.
8. **`Reseed_OnActiveSymbol` does not actually assert "no template 117 frame" as the plan requires.**
   REFUTED. `Assert.Equal(2, _sentFrames.Count)` plus `TemplateId == 100` on both is equivalent: an
   MBO frame would be a third frame or would decode with `TemplateId == 117`. The test's own comment
   says so and it is right.
9. **Red-before-green is a claim, not a fact.** REFUTED by running it. `3544740` contains one file
   (`--stat`: `1 file changed, 124 insertions`), and building that tree gives four
   `error CS1061: 'SubscriptionManager' does not contain a definition for 'ReseedMarketData'` at
   lines 541, 581, 606, 631. Adding a no-op stub with the right signature then gives
   `Failed: 3, Passed: 212`, with `Reseed_LeavesDesiredFuturesIntact` the one that passes. Both
   stages of the commit message's claim reproduce exactly.
10. **`SendMarketDataRequestAsync` is a third copy of the template-100 builder and should have
    replaced the two existing ones.** REFUTED. Folding `SubscribeMarketData:131-138` and
    `UnsubscribeMarketData:198-205` into it would widen the blast radius on the live market-data path
    for no behaviour gain, which AGENTS.md "minimal blast radius" and global §3 both forbid. The one
    thing that could drift, `MarketDataUpdateBits`, is a shared constant with a comment at `:32-38`
    explaining why.

## The seam: no regression

The dispatch's fifth question answers clean. `SubscriptionManager`'s constructor is unchanged
(`:69-75`, still `Func<byte[], CancellationToken, Task> sendFrame` plus the optional `isConnected`).
No second seam, no new injection point, no `internal` or `virtual` added, no `InternalsVisibleTo`
change (the existing one predates this work), no test double, no interface extracted.
`ReseedMarketData` is `public` because `CommandListener` calls it, exactly like its two siblings;
`SendMarketDataRequestAsync` is `private`. Both tests drive the existing capturing `sendFrame`
(`SubscriptionManagerTests.cs:25-33`), which is what the plan's working note at `:2119-2126`
requires.

## Blast radius, and what is missing

Three files, all under `services/rithmic-bridge/`. **No Python file touched**, so no STOP condition
fires. No orphans: both new members have a caller. Everything the frozen spec's steps 2 and 3 ask for
is present, with the signature, the placement next to `UnsubscribeMarketData`, both log strings, the
`[JsonPropertyName("delay_ms")]` field verbatim, the symbol/exchange guard on the case, and the test
count landing at 211 + 4.

One thing is present that the spec did not ask for, and it is an improvement: the elapsed-time
assertion in `Reseed_WithDelayMs_StillSendsBothFramesInOrder`. The plan asks only for "both frames,
correct order", which a silently ignored delay survives. Mutation E confirms the assertion is what
kills that mutant. Keep it.

Step 4 (deploy) is not done and is outside this review's scope by the dispatch.

## Open questions

- **`SendFrameAsync` returns silently when the socket is not open** (`RithmicConnection.cs:402`), so
  a reseed issued while disconnected sends nothing, logs `rithmic.reseed_market_data` as though it
  had, and adds the key to `_activeSubscriptions`; the next `ClearAll()` wipes the drift, so nothing
  is corrupted. This is the pre-existing pattern shared with `SubscribeMarketData` and
  `UnsubscribeMarketData` and is not a defect introduced here. For C2 it is covered by the plan's own
  positive control (image #1 must arrive). Flagged only so a C2 run that sees neither image checks
  `rithmic.status connected=true` before concluding anything about Rithmic.
- **Whether Rithmic answers a genuine unsubscribe-then-subscribe with a second `SNAPSHOT_IMAGE`**
  remains unmeasured. That is C2's whole subject and nothing in C1 speaks to it. Correctly out of
  scope here.
