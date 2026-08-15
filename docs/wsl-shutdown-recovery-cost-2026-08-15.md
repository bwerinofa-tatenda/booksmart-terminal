# What a `wsl --shutdown` recovery actually costs, measured 2026-08-15

**Status: one measured instance, recorded because it contradicts a load-bearing comment.**
Written by the heatmap session. It is not a task and nothing is asked of anyone; the number is
here so the next person to tune the autoheal threshold is not working from the wrong cost.

⚠️ **This document does not touch `scripts/docker_autoheal.ps1`,
`docs/autoheal-detection-latency-2026-08-14.md` or `docs/docker-wedge-root-cause-2026-08-14.md`.**
All three were being edited by the concurrent session on the morning of 2026-08-15, two of them
within twenty minutes of the event below. The correction belongs in the script's comment, but the
edit is that session's to make, not this one's.

---

## The claim being corrected

`scripts/docker_autoheal.ps1:26`, in the header that justifies the recovery's cost:

> `wsl --shutdown` drops live ingest for the ~60-90 s the stack takes to come back.

Measured on 2026-08-15: **about 11 minutes**, not 60 to 90 seconds. That is roughly seven to
eleven times the figure the comment carries.

## The timeline, all from `docker inspect` and `/proc/uptime`

| Time (UTC) | Event | Source |
|---|---|---|
| 05:55:35.635 | `booksmart-caddy-1` finishes, exit 0. Teardown begins | `.State.FinishedAt` |
| 05:55:39 to 05:55:46 | es, nq, gc, rithmic-bridge, nats finish. Bridge exit 143 (SIGTERM) | `.State.FinishedAt` |
| 05:56:05.656 | `booksmart-watchdog-1` finishes, exit 137 (SIGKILL after the 10 s grace) | `.State.FinishedAt` |
| 05:56:06.444 | `booksmart-timescaledb-1` finishes, exit 0. Stack fully down | `.State.FinishedAt` |
| 05:56:46 | docker-desktop WSL VM is rebuilt | `/proc/uptime` inside the distro, read back from a later clock |
| **05:59:44.79** | **autoheal probes and records `lastHealthyUtc`, with zero containers running** | `docker-autoheal-state.json` |
| ~06:04:19 | `timescaledb` and `nats` come up, health starting | polled `docker ps` |
| 06:06:30.03 | the three product containers start. Stack fully up | `.State.StartedAt` |

**Ingest down: 05:55:35Z to 06:06:30Z, 10 minutes 55 seconds.**
VM boot to first container: 7 minutes 33 seconds. VM boot to all up: 9 minutes 44 seconds.

The long pole is not the VM. It is the 7.5 minutes between the engine answering and the first
container being restored, which no part of the recovery script is watching.

## Three things the numbers change

**1. The cost side of the autoheal threshold is wrong by an order of magnitude.** The state file
reads `recoveryCount: 34`. At the documented 60 to 90 s that is under an hour of lost ingest across
the life of the script; at the measured figure it is several hours. This does not licence
multiplying 34 by 11 minutes, because nothing here measures the other 33 and host load plainly
affects restoration; it does mean the cheap-recovery premise needs re-measuring before it is used
to argue for a more eager trigger.

**2. autoheal reports healthy through the entire outage, by construction.** `Get-EngineState`
(`:172-178`) runs `docker ps -q` and returns `ok` on exit 0. That command exits 0 when the engine
is answering and **nothing is running**, so a fully-down stack is indistinguishable from a healthy
one on the probe path. The 05:59:44Z row above is that case observed live. This is arguably by
design, since the script's stated subject (`:11-14`) is the engine wedge and not stack liveness,
and the thing that would normally watch the stack is the `watchdog` container, which is inside the
stack and therefore down too. Recorded as an observation, not filed as a defect.

**3. This event was not autoheal.** Worth stating because the timing invites the opposite
conclusion: `docker_autoheal.ps1` was edited at 05:35:43Z and its Pester tests at 05:31:41Z, the
teardown followed at 05:55:35Z, and the task fires every five minutes. The state file settles it in
one read: `lastRecoveryUtc` is **2026-08-14T19:38:19Z**, about ten hours earlier, and every event
in `docker-autoheal.jsonl` from 03:59Z onward is a bare `run-start` with `elapsedSeconds: 0`. No
recovery, no `wsl --shutdown`, no `recovery-failed`. Something else issued the shutdown.

## One thing it settles, for free

The restart brought the **deployed image** (`7111821`, built 2026-08-14T22:21:35Z) up against the
**current on-disk** `config/` and `skills/`, which are live bind mounts. All three product
containers report `running`, `restarts=0`, and their logs carry no `ValueError unresolved skill
token(s)`, no `FileNotFoundError`, and no template resolution error. So the present state of those
two directories is confirmed good against the running image by an actual start, rather than by
reading the code. That is the check AGENTS.md asks for before editing either directory, and it has
now been paid for by someone else's restart.

It does **not** clear the `{{svi_gate}}` item in `docs/session-2026-08-14-open-items.md` §24. That
one turns on reverting `6f5ce22` to put the token back, and the commit that fills it, `47e22aa`, is
still not in the deployed image (`git merge-base --is-ancestor 47e22aa 7111821` is false). It stays
blocked on a second rebuild.
