# Autoheal took 60 minutes to see wedge #32, and wrote nothing while it waited

**Status: measured, root cause partly established, nothing changed.** `scripts/docker_autoheal.ps1`
is untouched. Saving that file changes production behaviour at the next 5-minute tick, so the
changes this argues for are described and unapplied.

**Why it matters.** Wedge #32 took the whole stack down at 15:14:52Z and it was not recovered until
16:16:11Z, an hour, inside RTH. The recovery itself took 54 seconds. Every one of those 60 minutes
was detection latency, and the autoheal log was completely silent throughout, so nothing anywhere
would have told the operator the safety net had not engaged.

## Measured

| | wedge #31 | wedge #32 |
|---|---|---|
| engine last healthy | 13:39:48Z | 15:14:52Z |
| `wedge-detected` written | 13:51:56Z | 16:15:07Z |
| **detection latency** | **12.1 min** | **60.25 min** |
| `recovered` | 13:52:57Z | 16:16:11Z |
| recovery duration | 54 s | 54 s |

Between `recovered` at 13:52:57Z and `wedge-detected` at 16:15:07Z the autoheal wrote **zero log
lines**, including the hour in which the engine was demonstrably returning
`500 Internal Server Error`. A direct `docker ps` from this session at 16:13:52Z hung 62,414 ms and
then returned that 500, so the wedge was plainly detectable during the silence.

Corroborating state, read at 16:17Z:

```
docker-autoheal-state.json   lastRunStartedUtc  2026-08-14T16:09:30Z
schtasks /Query              Last Run Time      2026-08-14 16:14:43Z
                             Last Result        -2147020576  (0x800710E0)
                             Status             Running
                             Repeat: Every      5 minutes
```

## What is established

**Launches are being dropped, and the two timestamps above are the proof.** The scheduler recorded a
launch at 16:14:43Z, but the script's own `lastRunStartedUtc`, which the header says is written
before any probing, still reads 16:09:30Z. So the 16:14:43Z launch never executed the script. That
is the documented IgnoreNew policy (header line 79) refusing a new instance while the 16:09:30Z one
was still running, and `0x800710E0` is the code for that refusal.

**And a wedged run overruns its own schedule by design.** The run that fired started 16:09:30Z,
wrote `wedge-detected` at 16:15:07Z and finished recovery at 16:16:11Z: 6 min 41 s against a 5
minute tick. When the engine is wedged, probes burn their full timeouts (`probeSeconds` 144), so
the run always exceeds the interval and the next tick is always refused. The cadence halves exactly
when it is needed most.

## What is NOT established, stated plainly

Dropped alternate launches account for roughly halving the cadence, **not for 55 minutes of
silence**. The other two paths that could suppress a firing both write a log line of their own, and
neither appeared: the cooldown guard writes `skipped` with `reason=cooldown`, and the desktop-down
guard writes `skipped` with `reason=Docker Desktop is not running`. Nothing was written at all.

I could not close this. The Task Scheduler Operational log is **not enabled** on this host, so the
launch history is unrecoverable, and `lastRunStartedUtc` holds a single value that the successful
run overwrote. The honest state is: launches were being refused, and something kept the gap far
longer than refusals alone explain.

## The structural gap that made it unanswerable

**A healthy run writes nothing to the append-only log, and the field that would disambiguate lives
only in a single-value state file.** The script header is explicit that `lastRunStartedUtc` exists
precisely to separate "the engine is down and the script is fine" from "the TASK is not running,
look at the scheduler", and records that not having it once cost 45 minutes and two wrong
conclusions during a live wedge on 2026-08-10.

That diagnosis works **only while the wedge is still happening**. Both fields are single-valued and
overwritten every run, so an hour later the evidence is gone, which is exactly the position this
investigation ended in. The fix for 2026-08-10 was correct and did not go far enough: the pair
needs to be in the append-only log, not only in the state file.

## Changes this argues for, none made

1. **Emit a run-start line to the JSONL on every run**, healthy or not. It makes detection latency
   reconstructable after the fact and turns "the task was not running" from an inference into a
   record. Highest value, no behaviour change, cheapest of the three.
2. **Stop losing alternate ticks.** A wedged run takes ~6m41s against a 5-minute interval, so
   refusals are guaranteed in exactly the condition the task exists for. Either lengthen the
   interval past the worst-case run, or cut the probe budget so a wedged run fits inside 5 minutes.
   This is a real change to firing behaviour and wants an operator decision, not a default.
3. **Enable the Task Scheduler Operational log** on this host, so the next occurrence has a launch
   history to read.

## Outcome, 2026-08-14 22:20Z. One shipped, one blocked at the ACL, one wrong as written

The operator approved all three. Below is what each actually became, because the second one did
not survive being read against the script.

**1 is DONE and confirmed on a real scheduled run.** `2709c0a`, pinned red-first by five Pester
tests at `2a6b8a3` (0/5 before, 5/5 after; the seam is the script's own `-DryRun` / `-LogPath` /
`-StatePath`, so they drive the real script end to end and never reach `wsl --shutdown`). The run
at `22:19:44.57Z` wrote `previousRunStartedUtc: 22:14:44.29Z`, 5 min 00.3 s apart, so the launch
history now reads off the log with no `schtasks` and no state file. The same commit stamps
`elapsedSeconds` on every record, inside `Write-Event` rather than at each call site, so a record
added later cannot omit it.

**One consequence, which will catch the next thing wired to this file.** The log used to be silent
between incidents, so "a new line appeared" was a usable alert condition on its own. It is now a
5-minute heartbeat. Anything watching for new lines has to filter on `event` instead: the records
worth waking someone for are `wedge-detected`, `recovered`, `recovery-failed`, `recovery-partial`,
`abort`, `state-unreadable` and `desktop-relaunch-failed`. `run-start` and `skipped` are routine by
design. This bit a session-local watcher within twenty minutes of the change landing.

**3 is BLOCKED and needs an elevated shell.** Measured, not assumed:

```
wevtutil gl Microsoft-Windows-TaskScheduler/Operational   ->  enabled: false
wevtutil sl Microsoft-Windows-TaskScheduler/Operational /e:true
    Failed to save configuration or activate log ... Access is denied.   (exit 5)
```

The channel's own ACL is why: `channelAccess` grants `0x7` to `BA` (Builtin Administrators) and
`0x3` to `IU`, so a non-elevated session can read the configuration and not write it. **Operator
step, one line in an elevated PowerShell**, and it needs no restart of anything:

```powershell
wevtutil sl Microsoft-Windows-TaskScheduler/Operational /e:true
wevtutil gl Microsoft-Windows-TaskScheduler/Operational | Select-String "enabled"
```

**2 is WRONG AS WRITTEN, and both options it offers are unusable.** Recorded rather than quietly
substituted, because what was approved was a recommendation.

- *"Cut the probe budget so a wedged run fits inside 5 minutes" is not achievable.* The probe loop
  is bounded at `Probes*20 + (Probes-1)*ProbeIntervalSec` = 100 s and measured 144 s. The recovery
  after it is bounded at roughly 838 s: `wsl --shutdown` 120, engine wait 420, container settle 180,
  health check 20, caddy restart 98. No probe budget makes a *recovering* run fit a 5-minute tick,
  because the probe loop was never what overran it.
- *Cutting the per-probe timeout is the wrong trade anyway.* The 20 s is what separates `timeout`
  from `error`, and a direct `docker ps` was measured hanging **62,414 ms** before returning its
  500. Under memory pressure this engine goes slow before it goes wedged, so a shorter timeout buys
  false positives, and one false positive is an unnecessary `wsl --shutdown` across the whole stack.
- *"Lengthen the interval" directly worsens detection latency*, which is the number this document
  exists to reduce.

**What actually blocks the decision is a missing measurement, and that is what shipped instead.**
The run that started 16:09:30Z wrote `wedge-detected` at 16:15:07Z: 337 s, of which `probeSeconds`
accounts for 144. **193 s are unaccounted, and where they sit decides the question.** If they are
inside the probe path, a cooldown-suppressed run (which otherwise exits in about 100 s) also
overruns its tick, and the halved cadence is real and persistent rather than confined to an active
recovery. If they are outside it, then dropped launches are `IgnoreNew` behaving correctly and are
worth about 5 minutes of a 60 minute gap, which is what the section above already says.

`elapsedSeconds` on every record is what answers it. The firing-behaviour change comes back with a
number behind it, at the next wedge.

### Defect in that change, found after it shipped, and NOT fixed here

`2709c0a` introduced `elapsedSeconds` as a field `Write-Event` stamps for every record, and did not
check whether any caller already used that name. One does. `docker_autoheal.ps1:347` passes its own:

```powershell
Write-Event 'recovery-failed' @{ reason = "engine API did not return"; elapsedSeconds = [int]$sw.Elapsed.TotalSeconds; escalated = $escalated }
```

`Write-Event:131` merges the caller's hashtable **over** the stamped fields, so the caller wins
silently. `$sw` starts at `:320`, at the top of the recovery phase, so on this one record
`elapsedSeconds` means seconds since recovery began, not seconds since the run began. The two
anchors differ by the whole probe phase, measured at 144 s.

**Why it matters more than a naming clash.** The field exists so that the gap between any two lines
of one run is readable, which is how the missing 193 s gets located. `recovery-failed` is a
post-mortem record by definition; subtracting it from `wedge-detected` gives a number that looks
like a recovery duration and is short by the probe phase. Nothing in the record says which anchor
was used.

Not caught by the five tests, and honestly so: they assert the field is *present* on every record,
and it is. No test asserts it means the same thing on every record, and the only record that can
disagree needs a wedge plus a 420 s engine-wait timeout to reach.

**The exact change**, one line each, finished but unapplied:

```powershell
# scripts/docker_autoheal.ps1:347 - rename the caller's key, it is a different clock
Write-Event 'recovery-failed' @{ reason = "engine API did not return"; engineWaitSeconds = [int]$sw.Elapsed.TotalSeconds; escalated = $escalated }
```

```powershell
# scripts/docker_autoheal.ps1:131 - make the collision impossible rather than resolved by order
if ($Data) { foreach ($k in ($Data.Keys | Sort-Object)) {
    if ($rec.Contains($k)) { throw "Write-Event: '$k' is stamped by Write-Event; the caller must not pass it" }
    $rec[$k] = $Data[$k]
} }
```

**The test that pins it**, against `Write-Event` rather than against the wedge path, so it needs no
wedge to run:

```powershell
It "refuses a caller key that would overwrite a stamped field" {
    # Guards the reserved name rather than the one caller, so the next stamped
    # field added to Write-Event cannot be shadowed the same way.
    ...  # drive the script with a caller hashtable carrying elapsedSeconds; expect a throw
}
```

`recovery-failed` fires only when the engine never returns inside 420 s, which has not happened in
34 recoveries, so nothing recorded so far is wrong. The defect is in what the next bad night reads.

### Close, 2026-08-15 05:40Z. All three items resolved

**The defect above is fixed**, `f3f703f`, red first at `cb890af`, mutated back to `elapsedSeconds`
and the guard fails, so it is load-bearing. `recovery-failed` now reports `engineWaitSeconds`, which
also brings it into line with `recovered` and `recovery-partial`; those already report `totalSeconds`
off the same stopwatch, so the three recovery records share one vocabulary instead of two.

**Deviation from the recommendation written above, stated because it was the recommendation and not
a detail.** The second block, the runtime `throw` inside `Write-Event`, was **not** implemented. On
implementing it, the test that pins it proved unreachable through the only seam this script has:
`Write-Event` is not exported, the script is driven end to end through `-DryRun` / `-LogPath` /
`-StatePath`, and no dry run reaches a call site that could pass a reserved key. Shipping it anyway
would have put an unexercised branch in the recovery path to catch, at run time, exactly what a
source-level guard catches at edit time. So the guard is an AST test instead: it parses the script,
finds every `Write-Event` call, and fails on any hashtable key in `ts`, `event` or `elapsedSeconds`.
It asserts a non-zero call count first, or a rename of `Write-Event` would make it pass vacuously.
That covers the general case the `throw` was for, which is the *next* stamped field being shadowed,
not just this one caller.

**Item 2, firing behaviour: NO CHANGE, and the trigger to reopen it is named.** All three options it
offered are refuted above. The measurement that would replace them, where the unaccounted 193 s sit,
needs a wedge to produce, and there has been no wedge in the seven hours since the image rebuild
(`docs/docker-wedge-root-cause-2026-08-14.md` §12) against a prior cycle of one every 1.4 to 2.7
hours. So the condition item 2 exists to handle may no longer occur, and the two available levers
both cost detection latency permanently to buy relief from it. Lengthening the interval is a direct
worsening of the number this document exists to reduce; cutting the probe timeout buys false
positives, and one false positive is an unnecessary `wsl --shutdown` across the live stack.

Reopen it when a `wedge-detected` record next appears with `elapsedSeconds` on it. That record
answers the question in one subtraction, and it is now stamped on every line, so the reopening costs
nothing to wait for. Deciding now would be tuning against a condition with no current evidence and
no measurement.

**Item 3, the Task Scheduler Operational log: SUPERSEDED by item 1.** It was raised to give the next
occurrence a launch history to read. Item 1 delivers that off the JSONL: consecutive `run-start`
records carry `previousRunStartedUtc`, measured 5 min 00.3 s apart on a real scheduled run, so a
dropped launch shows as a gap of twice the interval with no Windows event log involved. What the
channel would still add is the *reason* for a dropped launch, `IgnoreNew` against anything else,
which is a second-order detail behind a fact the log already carries. The elevated one-liner at the
top of this section remains correct and remains optional; nothing waits on it.

## Wedge #33, and it has a different shape

Detected 17:56:29Z, `downSeconds` 351, `probes: timeout,timeout,timeout`, `probeSeconds` 100.
Recovered 17:57:38Z, `containersRunning` 8, `engineBackSeconds` 51, `totalSeconds` 61,
`recoveryCount` 33. **Detection latency 5.85 min**, the best of the three, so the latency problem
above is not monotonic and #32 remains the outlier rather than the trend.

**Two things about #33 are new.**

**1. The engine flapped, and one good probe erases a whole run.** At 17:50:37Z the script stamped
`lastHealthyUtc` from a genuinely successful `docker ps -q`, between two host probes of mine that
each hung and returned `500 Internal Server Error` (17:50:14Z after 62.2 s, 17:54:31Z after 57.1 s).
Reading the source rather than inferring: `Get-EngineState` (`:155-161`) allows `docker ps -q` 20 s,
so a call that takes ~60 s to yield a 500 is classified `timeout`, which is correct. But the probe
loop **breaks on the first `ok`** (`:219`), and a run containing one `ok` exits 0 at `:233` writing
**nothing** at all, because healthy runs are deliberately unlogged (`:224-231`). So a single lucky
probe cancels that entire run's wedge verdict and leaves no record that it happened. Here it cost
one cycle, about 6 minutes.

**This does not explain #32.** That record carried `downSeconds: 3615`, which means
`lastHealthyUtc` had not advanced for 60 minutes, so there were no successful probes inside it. The
55 minutes of silence above stays unexplained.

**2. ⚠️ RETRACTED, and the retraction is the finding. The stack was NOT working.** This section
first claimed #33 was a control-plane-only fault and that `wsl --shutdown` restarted a healthy
stack. That was wrong, it was committed and pushed in `b85b2b0`, and the recommendation it carried
would have suppressed a correct recovery. Both halves are corrected below.

**What I measured first, and why it misled me.** While the engine API was returning 500:
`vmmemWSL` alive at 5,218 MB; `curl -sk https://localhost/` returning **200**; `com.docker.backend`
PID 29488 holding an ESTABLISHED connection to `149.154.166.110:443`, a Telegram address; and no
listener on 5432 or 4222. I read "containers up and one of them is talking to Telegram" off that.
Neither signal supports the weight I put on it. **Caddy serves the built SPA from its own
container and answers 200 without any backend behind it**, and **an ESTABLISHED TCP socket survives
an application stall indefinitely**, because nothing tears it down until a keepalive or a write
fails. Both are liveness proxies for the wrong layer.

**What the authoritative instrument says.** Grouping `public.minute_bars` by
`date_trunc('second', created_at)` separates the two writers by structure rather than by lag: the
live writer emits exactly one bar per write-second at timestamp + 60 s, and a replay emits many
bar-minutes sharing one `created_at`. For GCZ6:

| write second | bars | covering |
|---|---|---|
| ... 17:39:00 | 1 | clean +60 s live writes throughout |
| 17:40:13 | 1 | 17:39, **+73 s, slip begins** |
| 17:41:02 | 1 | 17:40, +62 s |
| 17:42:28 | 1 | 17:41, +88 s |
| 17:42:59 | 1 | 17:42, **last write before the stall** |
| 17:52:01 | 1 | 17:43, +541 s, after a 9 min 02 s hole |
| 17:52:34 / 17:52:35 | 1 + 1 | 17:52, 17:53 |
| **17:58:00** | **12** | **17:44 to 17:57, one post-restart replay batch** |
| 18:00:00 onward | 1 | 17:59 onward, live restored |

So the bar pipeline degraded from 17:40 and was dead from 17:42:59. The 17:44 to 17:57 rows exist
only because the replay reconstructed them after the restart, and the 17:58 bar was never written
by anything. All three instruments share the 17:58:00.385 batch stamp to the microsecond.

**Consequences, both of which matter more than the original claim did.**

- **The recovery was correct.** It restarted a stalled stack, not a working one. The "recovery is
  more disruptive than the fault" line is withdrawn entirely.
- **The discriminator I proposed would have caused harm.** Gating `wsl --shutdown` on
  `Get-HealthCode` against `https://localhost/` would have read 200 throughout #33 and declined to
  recover a genuinely dead pipeline. **`https://localhost/` is not a data-plane liveness signal and
  must not be used as one.** That recommendation is retracted, not deferred.
- **Detection latency is worse than the 5.85 min above, measured against the right event.** The
  application stalled at 17:42:59 and the wedge was detected at 17:56:29: **13.5 minutes**.
  `lastHealthyUtc` measures when the Docker API last answered, which is not when the product last
  worked, and the two differed by 7.6 minutes here.
- **The engine flap and the app stall are not the same event.** The engine answered a probe at
  17:50:37, seven minutes into a dead bar pipeline. Any detector keyed to engine health is blind to
  this by construction.

**Open lead, not a claim.** The 17:40 slip-then-stall signature resembles the 13:28 RTH-open bar
loss in `docs/rth-open-bar-outage-2026-08-14.md`, which also began with the bar writer degrading
while the tick path kept running. Whether they share a cause is untested.

## Wedge #34 kills the bar-staleness detector, for a second and independent reason

Detected 19:37:12Z, `downSeconds` 445, `probes: timeout,timeout,timeout`, `probeSeconds` 110.
Recovered 19:38:19Z, 8 containers, `totalSeconds` 58, `recoveryCount` 34. Detection latency 7.4 min.

#33 suggested a hypothesis worth testing: the bar writer died at 17:42:59 and the wedge was not
detected until 17:56:29, so bar staleness **led** the engine fault by 13.5 minutes and would have
been an earlier signal. #34 is the control, and it refutes it outright.

| | #33 | #34 |
|---|---|---|
| engine `lastHealthy` | 17:34:44Z | 19:29:47Z |
| last live bar write | **17:42:59Z** | **19:37:00Z** |
| `wedge-detected` | 17:56:29Z | 19:37:12Z |
| bar signal leads detection by | **13 min 30 s** | **12 s** |

In #34 the live writer produced bar after bar at the normal +60 s cadence through 19:37:00, which is
twelve seconds before detection, and it kept producing for seven and a half minutes *after* the
engine's last successful probe at 19:29:47. There was no early warning in the bar path at all.

**So bar staleness leads the wedge in one case and lags it in the next, and nothing observable
distinguishes the two in advance.** A detector keyed to it would have fired 13.5 minutes early once
and never in the other case. This is a second, independent reason not to build the authorized
bar-staleness trigger, and it is stronger than the first: the original objection in
`docs/rth-open-bar-outage-2026-08-14.md` was a false-positive rate argument, and this one is that
the signal does not carry the information at all.

**A note on what #34 actually was.** The engine's probe was failing from 19:29:47 while the product
kept writing bars normally until 19:37:00. That *is* the control-plane-only shape I wrongly claimed
for #33 and retracted above. It exists; it was simply a different wedge. That does not revive the
`Get-HealthCode` gate, because the two shapes are indistinguishable at the moment a decision must be
made, and gating on the one that happened to be benign would have suppressed the #33 recovery.

## Weekend gate, 2026-08-15. Operator ruling, D247

The operator asked for the autoheal to be paused at weekends and chose, from four options offered,
to gate the **recovery** and not the run. `wsl --shutdown` is refused between Friday 21:00Z and
Sunday 21:00Z. Nothing else changes: the run still probes, still writes its `run-start` record, and
`lastHealthyUtc` still advances on every healthy tick, so a weekend outage stays datable to the
minute. Pausing the run instead would have saved one `docker ps` every five minutes and erased the
only evidence dating this same weekend's 09:09:54Z stop.

This is a new ruling rather than a reading of D129. The script's own FIRING POLICY block says in as
many words that its any-time policy is deliberate and must not be narrowed without one, so the
narrowing and the ruling that authorises it are now both in the header.

**The window is not the calendar weekend, and that difference is the whole of the design.** The
tape stops at the CME weekly close, 16:00 CT, which is 21:00Z. This host runs UTC+2 with no
daylight saving, so a calendar weekend would open the window at 22:00Z on Friday, a full hour after
the market had already gone, and close it at 22:00Z on Sunday, exactly as the reopen begins. The
close time was measured rather than assumed: the newest row in both `public.trades` and
`public.minute_bars` is `2026-08-14 21:00:00+00` for all three products.

The closing edge is deliberately an hour early. Globex reopens Sunday at 22:00Z, and handing
recovery back on that exact minute leaves no margin at the one moment a memory-driven wedge is most
likely, which is first load after roughly 49 idle hours.

**Where the gate sits is load-bearing.** It is below the DESKTOP-DOWN branch and above COOLDOWN,
because "somebody stopped Docker Desktop" is the more specific diagnosis of the two and a stopped
Desktop is not a wedge in any week. That ordering is visible in the live log right now: with Docker
Desktop down all weekend, every tick records the desktop-down reason and the market gate has not
yet been reached once.

**Two things it does not cover.** CME holiday closures make a day-of-week rule wrong a handful of
times a year, and the products' holiday calendar is Python-side with no PowerShell equivalent; the
error runs the safe way round, because the guard reads open on a holiday and a wedge is still
recovered. CME's boundary also shifts an hour with US daylight saving while this host's never does,
and that drift is absorbed by the same margin: the worst case moves the reopen to 23:00Z, which is
inside the window already declined.

### The testability split, and why it was forced

The gate has no behavioural seam. Reaching it needs the engine unresponsive **and** Docker Desktop
still running at the same moment, which no dry run can manufacture, so a test asserting on it would
pass or fail according to what the engine happened to be doing while it ran. Same shape as the
reserved-field guard in the section above, and the same resolution: the predicate moves into
`scripts/market_window.ps1` where it is unit-testable on both edges, and an AST guard pins that
`Test-MarketClosed` is called ahead of the only `wsl.exe` invocation in the file.

Red first and committed separately, at `8ec0a7d`: 6 passed, 4 failed, the three predicate tests
unable to find `market_window.ps1` and the wiring guard finding no `Test-MarketClosed` call. Green
at `4fe0dab`: 10 passed, 0 failed. Four mutants, four kills, one distinct test each.

| mutant | killed by |
|---|---|
| Friday edge 21:00Z to 22:00Z | opens the window at the CME weekly close, not at midnight |
| Sunday edge 21:00Z to 22:00Z, margin removed | closes the window an hour before the session reopens |
| Saturday reports open | holds all of Saturday closed and the whole trading week open |
| gate relocated below `wsl --shutdown` | consults the market window before it can reach `wsl --shutdown` |

Both files restored bit-identical afterwards, verified by hash, and the scheduled task was disabled
for the duration of the mutation run and confirmed back at `Ready`.

### The console popup, and what actually fixed it

⚠️ **This section replaces what `9d34472` said, and that version was wrong.** It recorded
`-WindowStyle Hidden` as the fix. The operator's reply is the refutation: "i still see the terminal
popping up here and there". The flag was applied, it is still applied, and it never had any effect.

Separately reported by the operator: the autoheal put a window on screen every five minutes. With
the engine down that is not a flash, because three probes at 20 s timeouts hold the window open for
about 41 seconds a tick.

**The window was never the task's own PowerShell.** Sampling process creation across one scheduled
tick showed `OpenConsole.exe` out of the WindowsTerminal package, spawned by `svchost`, in the same
second as the task's `powershell.EXE`, and that `powershell.EXE` already carried `-WindowStyle
Hidden`. `HKCU:\Console\%%Startup` has `DelegationConsole` and `DelegationTerminal` both set to
`{00000000-0000-0000-0000-000000000000}`, which means "let Windows decide", and this build
(10.0.26200) decides Windows Terminal. `-WindowStyle` is honoured by the classic console host and
**ignored by Windows Terminal**, so the flag was live and doing nothing at all.

The control was already inside the same capture and is what makes this a finding rather than a
story: console processes started by other tooling on this host during the same window got a plain
`conhost.exe` and never an `OpenConsole`. Only the scheduled task got one.

The fix is `scripts/run_hidden.vbs`, and the task action now reads:

```
wscript.exe //B //Nologo "<repo>\scripts\run_hidden.vbs" "<repo>\scripts\docker_autoheal.ps1"
```

Task Scheduler allocates no console for a GUI-subsystem binary, so with `wscript.exe` as the action
there is no console to attach and nothing for Windows Terminal to host. The PowerShell it then
starts is created with `SW_HIDE`. `//B` suppresses script errors and prompts, so a fault inside the
launcher cannot put a modal dialog on the desktop, which is the one way this file could cause the
problem it exists to solve.

Two alternatives were rejected on merit, recorded so neither is retried. Running the task as
"whether user is logged on or not" puts it in session 0 and removes the window outright, but the
escalation at `scripts/docker_autoheal.ps1:369` launches the Docker Desktop GUI, which needs the
interactive desktop session. Repointing `DelegationConsole` at conhost
(`{B23D10C0-E52E-411E-9D5B-C09FDF709C7D}`) would fix this task by changing how every console
application on the machine behaves, which is the operator's preference to set.

Verified twice, because "the mechanism is gone" and "the window is gone" are different claims:
`OpenConsole/WindowsTerminal processes created: 0` across a triggered run, and a separate window
enumerator watching the same 70 seconds reported `new visible windows during the run: 0` against a
30 window baseline. The run itself completed normally, `run-start` 11:15:57.4820012Z to `skipped`
11:16:38.1322667Z.

The launcher is pinned by four tests under `Describe "hidden launcher"`: it blocks until its target
finishes, it returns the target's exit code rather than its own, it fails loudly with no target, and
a source guard asserts `.Run(cmd, 0, True)`. Mutation: `bWaitOnReturn` `True` to `False` kills three
of the four; `intWindowStyle` `0` to `1` is caught **only** by the source guard, which is why that
guard exists, since restoring the visible window changes no behaviour any test could otherwise see.

`BookSmartPgBackup` has the same shape on its 03:17 daily trigger and was left alone, since it was
not what was reported. It also points at `Projects\booksmart\scripts\pg_backup.ps1`, in the sibling
repo rather than this one.

### The hazard this work exposed, and it is not in AGENTS.md

**`scripts/docker_autoheal.ps1` is a live program.** The Scheduled Task reads it from this working
tree every five minutes, so an `Edit` to it is a deploy with nothing in front of it, in the same
class as the `config/` and `skills/` bind mounts and not currently named anywhere as such.

It was measured, not reasoned. Two scheduled runs launched while the file was being edited and both
died after writing `run-start` and before writing anything else: 10:09:45Z and 10:14:46Z have no
closing record, while 10:04:50Z closed normally at 10:05:33Z and every run after the edits settled
closed normally again (10:18:56Z to 10:19:37Z, 10:19:43Z to 10:20:24Z). Both files parse clean, so
the fault was transient and in the reading, not the text. Cost: roughly 41 seconds of lost recovery
capability per affected tick, which is small here only because Docker Desktop was already down.

The `run-start` record is what made this visible at all, which is the second time that field has
paid for itself.

## Related

`docs/rth-open-bar-outage-2026-08-14.md`, which concluded that bar staleness must **not** be wired
to this script's recovery. Nothing here changes that; if anything it strengthens it, since the
component that would have consumed that signal is itself not firing reliably.

Bars were absent for the full #32 outage and resumed at 16:16 with a 1.9 min lag; all eight
containers came back. On frequency: #30 at 11:13Z, #31 at 13:51Z, #32 at 15:14Z, #33 at 17:56Z, #34
at 19:37Z, so the gaps are 2.6 h, 1.4 h, 2.7 h, 1.7 h. **Five wedges in 8.4 hours is the finding;
"the intervals are shortening" is not, and I withdraw it** - I said it after #32, on three points,
and #33 and #34 both broke it. Detection latency across the five, in order: 12.1 min, 60.25 min,
5.85 min, 7.4 min. Recovery duration is essentially constant at 54 to 61 s.
