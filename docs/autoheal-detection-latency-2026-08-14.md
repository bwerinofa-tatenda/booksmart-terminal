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

**2. The stack was still working when the recovery took it down.** Measured during the wedge, with
the engine API returning 500:

| probe | result |
|---|---|
| `vmmemWSL` working set | alive, 5,218 MB |
| `curl -sk https://localhost/` | **200** |
| `com.docker.backend` PID 29488 | ESTABLISHED to `149.154.166.110:443` (Telegram) |
| listener on 5432 / 4222 | **none** |

So the containers were running and one of them was holding a live Telegram connection while
`docker ps` could not answer. This was a control-plane fault: no `exec`, no `logs`, no deploy, and
the two published port proxies gone, but the product processes reach Postgres and NATS over the
internal Docker network inside the VM, not through those host proxies. `wsl --shutdown` then
restarted a working stack for 61 s, in RTH.

Stated honestly: I have **no healthy-window baseline for 5432 and 4222 on this host**, so I cannot
say whether those proxies died with the engine or were never published here. Everything else in
that table is a direct measurement taken while the fault was live.

**What this argues, and it is a question for the operator, not a change:** the recovery is
indiscriminate. It treats "the engine API is wedged" and "the stack is down" as the same event, and
in #33 they were not. A cheap discriminator already exists in the script - `Get-HealthCode` against
`https://localhost/`, which returned 200 throughout - and is currently consulted only *after*
recovery, at `:339`. Consulting it *before* `wsl --shutdown` would let a control-plane-only fault be
logged and escalated instead of restarted. That is a real change to firing behaviour and belongs
with change 2 above as an operator decision.

## Related

`docs/rth-open-bar-outage-2026-08-14.md`, which concluded that bar staleness must **not** be wired
to this script's recovery. Nothing here changes that; if anything it strengthens it, since the
component that would have consumed that signal is itself not firing reliably.

Bars were absent for the full #32 outage and resumed at 16:16 with a 1.9 min lag; all eight
containers came back. On frequency: #30 at 11:13Z, #31 at 13:51Z, #32 at 15:14Z, #33 at 17:56Z, so
the gaps are 2.6 h, 1.4 h, 2.7 h. **Four wedges in under seven hours is the finding; "the intervals
are shortening" is not, and I withdraw it** - I said it after #32, on three points, and #33 broke it.
