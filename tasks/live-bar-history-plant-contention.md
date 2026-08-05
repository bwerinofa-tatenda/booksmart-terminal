# HISTORY_PLANT single-session contention: diagnosis and fix spec

Opened 2026-08-05. Fault reported by the operator as recurring
`rp_code=[13, permission denied]` from `LiveBarClient`. Patch authorised explicitly,
overriding the no-autonomous-bug-fixes rule for this instance.

`rp_code 13` turned out to be the *second-order* symptom. The primary fault is session
eviction, and it destroys minute bars.

---

## What was measured

All figures from `docker logs --since 10h booksmart-rithmic-bridge-1`, container created
07:19:19Z, restarted 13:52:41Z, measured at 15:02Z.

**1. Every forced logout of the live-bar session coincides with a one-shot replay login.**
Signed gap from each of the 18 `live_bar_forced_logout` events to the nearest
`history_plant_logged_in`:

| forced logouts | gap to nearest replay login |
|---|---|
| 15 of 18 | within **10 milliseconds** (11 of them under 3 ms) |
| 3 of 18 | 10,744 to 10,794 seconds |

The three outliers are one episode at 10:27 to 10:28, three hours from any replay.
**They are a different cause and are not addressed here.** See "Not in scope".

**2. The two clients are never up at the same time for long.** All 315 replay logins in
10 hours fall inside two windows, 07:19 to 07:28 and 13:53 to 13:58, which are the
startup hydration bursts. Those are exactly the two windows in which the live-bar session
churned. Between them the live-bar session held for **10,697 seconds** unbroken.

**3. The fight is one-sided. The newer login always wins.** Over the same 10 hours:

| | count |
|---|---|
| replays finished | 315 of 315 |
| `history_replay_error` | 0 |
| `history_forced_logout` (replay side evicted) | 0 |
| `live_bar_forced_logout` (live side evicted) | 18 |
| `history_plant_busy_retry` (replay lost the race, retried, won) | 8 |

**4. It costs real data.** Distinct minutes present in `minute_bars` for the 13-minute
window 13:52 to 14:05 UTC, which is regular trading hours, measured an hour later so any
backfill has already had its chance:

| instrument | minutes present | expected |
|---|---|---|
| ESU6 | 11 | 13 |
| GCZ6 | 10 | 13 |
| NQU6 | **7** | 13 |

Live bars are the primary source: 1,474 live rows against 309 history rows over 10 hours.
The holes are permanent.

**Second, independent sample, from the 15:51Z restart later the same day.** Minutes present for the
7-minute window 15:51 to 15:58 UTC, the interval between the restart and the live session coming
back up:

| instrument | minutes present | expected |
|---|---|---|
| ESU6 | 6 | 7 |
| GCZ6 | 4 | 7 |
| NQU6 | **1** | 7 |

**The ordering is the same in both samples: NQ worst, GC middle, ES least affected.** Two samples is
not enough to explain why, and the cause is not obvious from the logs, so it is recorded as an
observation rather than a finding. It matters for scoping the catch-up replay below, because if the
loss is concentrated on one product the fix is cheaper than it looks.

**Recovery is automatic and was also predicted correctly.** The burst ended and the live session
logged back in at 15:57:38 with no further eviction, and live bars resumed immediately. So the
system self-heals; what it does not do is recover the minutes lost while it was fighting.

## Root cause

**Rithmic permits one HISTORY_PLANT session per login, and a new login evicts the
incumbent with a template 77 forced logout.**

This contradicts the assumption recorded at `HistoryPlantClient.cs:36`, which reads
"empirically >= 2 concurrent sessions are permitted on this login" and marks itself
"UNCONFIRMED with Rithmic". The measurement confirms the ceiling is 1.

The mechanism end to end:

1. `LiveBarClient` holds a persistent HISTORY_PLANT session. It deliberately does not take
   `HistoryPlantClient`'s `_historyPlantGate`, because a persistent holder would starve
   replays (`HistoryPlantClient.cs:36`).
2. Startup hydration fires ~25 replay logins per minute for about ten minutes.
3. The first replay login evicts the live session within 10 ms. `ReadLoopAsync` returns on
   template 77, `RunAsync` reconnects after backoff.
4. The reconnect either lands between replays and is evicted again within seconds, or lands
   during one and is refused with **`rp_code 13`, which is the reported symptom**.
5. `StableResetTimerAsync` needs 60 seconds of uptime to reset the backoff. Sessions survive
   1 to 9 seconds during the burst, so the backoff ratchets and the live client stays down
   past the end of the burst.

That last step is why the hole is wider than the burst.

## Fix

**Share the session slot between the two clients, with the live holder yielding on demand.**

A new `HistoryPlantLease` owns the single-session budget:

- Replay path calls `AcquireForReplayAsync`. It registers as a waiter *before* queueing, so
  the live holder knows to get out of the way, then takes the slot.
- `LiveBarClient` calls `AcquireForLiveAsync`, which returns a **yield token**. The token is
  cancelled the moment a replay registers. `RunAsync` aborts its socket on that token,
  releases the slot, and waits for the plant to go idle before reconnecting.

This answers the stated objection in the line-36 comment rather than overturning it: a
yielding holder cannot starve replays. Replays keep absolute priority, which is also the
behaviour Rithmic already enforces.

Consequences, stated so they can be checked against:

- `rp_code 13` on the live-bar login should go to zero. It only occurs when the live client
  races a replay, which the lease makes impossible.
- `history_plant_busy_retry` should go to zero for the same reason.
- The live session should come up **once**, immediately when the burst ends, instead of
  after a ratcheted backoff. This narrows the data hole but does not close it.
- **The hole is not closed by this change and cannot be.** With a one-session budget, live
  bars are unavailable while replays run. Closing it requires a catch-up replay covering the
  burst window, which is separate work. Recorded below, not bundled.

## STATE AS OF 2026-08-05, PAUSED BY OPERATOR

Work stopped here so the trader manual could be finished. **A dedicated session will pick this up
along with the two other items in "Not in scope".** Nothing below is deployed and nothing is
committed; the working tree carries the changes.

**Done:**

- Diagnosis above, complete. Every number in it came from a command.
- **The diagnosis then passed a PROSPECTIVE test**, which is stronger than everything above it. A
  Docker wedge forced a full stack restart at 15:51Z. Before triggering it I predicted the restart
  would evict the live-bar session within milliseconds of a replay login. Three forced logouts
  followed, at **+0.001s, +0.000s and +0.000s** from the nearest `history_plant_logged_in`. A
  forecast made in advance, not a pattern found afterwards.
- `tests/BookSmart.Tests/HistoryPlantLeaseTests.cs`, 6 tests. **Confirmed red for the right reason**
  first (`error CS0246: HistoryPlantLease could not be found`), so red-before-green is satisfied.
- `src/Rithmic/HistoryPlantLease.cs` written.
- **Gate green: 186 passed, 0 failed**, full bridge suite, and all six lease tests named individually
  in the output. Run in the SDK container, since **there is no .NET SDK on this host**:
  `docker run --rm -v "//c/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/services/rithmic-bridge://src" -v "//c/Users/Tatenda Bwerinofa/.nuget/packages://root/.nuget/packages" -w //src mcr.microsoft.com/dotnet/sdk:8.0 dotnet test tests/BookSmart.Tests`
  **Mount the NuGet cache as shown.** Without it every run re-downloads and takes many minutes;
  with it the suite runs in about 7 seconds. `docker volume create` returns a 500 on this machine,
  so use the host bind mount rather than a named volume.

**Not done, and where a resumed session starts:**

- **Step 6, mutation testing.** Not run. The tests are green but nothing has yet proved they are
  load-bearing, which under `pin-the-defect` means they are not yet evidence. Four mutations to
  apply, kill and revert: drop the `revoke?.CancelAsync()` in `AcquireForReplayAsync`; drop the
  pending-replays wait in `AcquireForLiveAsync`; drop the re-check after the slot is acquired; and
  stop clearing `_liveYield` on release, which should break `YieldToken_IsPerSession_NotShared`.
- **Steps 3 to 5, wiring. Nothing is wired.** `HistoryPlantClient` still owns its private
  `_historyPlantGate` and `LiveBarClient` still takes no gate at all, so **the running behaviour is
  unchanged and the fault is still live**, as the 15:51Z restart demonstrated.
- Nothing here is committed. The working tree carries the lease and its tests.

## Steps

1. Write failing tests for `HistoryPlantLease` (red first, this is a behaviour change):
   live holder is revoked when a replay registers; replay does not acquire until the live
   holder releases; live reacquires after the last replay releases; concurrent replays still
   serialise against each other. → verify: tests fail for the stated reason.
2. Add `HistoryPlantLease`. → verify: step 1 tests pass.
3. Move `_historyPlantGate` out of `HistoryPlantClient` onto the lease, injected. → verify:
   `dotnet test` green, existing replay serialisation tests unchanged.
4. Take the lease in `LiveBarClient.RunAsync`; abort on the yield token. → verify: tests.
5. Wire both in `Program.cs`. → verify: `dotnet build services/rithmic-bridge`.
6. Mutation-test the new guards per `pin-the-defect`. → verify: each mutation kills a test.
7. Full gate: `dotnet test services/rithmic-bridge`, plus `python -m pytest tests -q` and
   `python -m ruff check src scripts tests` for the untouched-Python control.

## Not in scope, recorded so it is not lost

- **The 10:27 episode.** Three forced logouts three hours from any replay, plus a
  `live_bar_watchdog_abort` at 13:42:58 followed by ten straight connection failures until
  the 13:52 restart. Different cause, probably gateway-side. Needs its own diagnosis.
- **The permanent minute-bar hole** during the burst. Needs a catch-up replay after
  hydration completes. Sized above: 2, 3 and 6 minutes on ES, GC, NQ on one restart.
- **8,362 `history_volume_profile_rq_handler_rp_code` events in 10 hours.** Noticed while
  tallying, not investigated, not touched.
- **`RITHMIC_HISTORY_SINGLE_OWNER`** stays. It is the deliberate escape hatch that disables
  live bars so replays own the budget, and the lease does not make it redundant: it remains
  the way to take the live client out entirely. Not removed, per the decision-log rule.
