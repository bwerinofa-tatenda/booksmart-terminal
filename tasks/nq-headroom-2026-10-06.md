# NQ's loop thread needs less of a core

## STATUS

- **STATUS:** blocked at the first measurement. No design exists and no code is written.
- **LAST UPDATED:** 2026-10-06T09:59:24Z
- **DONE:** the operator's go is recorded in `tasks/operator-rulings.md` (2026-10-06, the NQ
  headroom fix).
- **NEXT:** the operator runs the first check of "The measurement that is blocked" from the
  prompt with `!`, because the classifier refused it a second time after the operator's reply:
  `docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq sh -c "which py-spy; cat /proc/sys/kernel/yama/ptrace_scope; grep CapEff /proc/1/status; ls /proc/1/task | wc -l"`.
  Its output decides the profile command. The design starts from the profile and nothing else.
- **DECIDED:**
  - The route is the live profile. The operator went with a decision I recommended (2026-10-06).
  - No change is designed before the profile. The offline harness accounts for under a third of
    the thread's load (P3), so a change chosen from it would be a guess at the other two thirds.
  - The contract isn't written yet, because its deliverable depends on what the profile shows. It
    is written and frozen before any product code.
- **OPEN:**
  1. The profile of the live NQ process. The safety classifier refused a read inside the
     container (`docker compose exec` on `booksmart-nq`, 2026-10-06T09:58Z), and this session
     doesn't work around a refusal.
  2. Whether NQ's 50 ms heatmap sampler may slow down. It is the one known difference in work
     between NQ and the other two products (P4), and changing it changes what the trader sees, so
     it is the operator's call.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | With the host calm, NQ's loop thread is on-CPU 62.0% of the time, against 27.1% for ES and 33.4% for GC. | measured | `docs/queue-bursts-diagnosis-2026-10-06.md`, the means table, 59 rounds from 13:30Z to 14:25Z on 2026-10-05 | 2026-10-06 |
| P2 | A slowdown of 1.35 to 1.6 times in single-thread speed took NQ's thread to 97 to 99.6% and filled its queue on ordinary input. | measured | the same report, the H2 table | 2026-10-06 |
| P3 | In the offline harness at 1,500 events a second, the sampler takes 6.8% of wall time, the heatmap indicator 2.3%, and the depth streamer 0.2%. The per-event work adds a few points more. | measured | `tasks/queue-overflow-diagnosis-2026-10-04/out-full.txt`, scenario S2 | 2026-10-04 |
| P4 | NQ's column sampler runs every 50 ms and costs 6.8 to 12.8% of wall time in the harness; at 1,000 ms it costs 0.4 to 0.6%. | measured | the same file, scenarios S2, S5, D2, and S6 | 2026-10-04 |
| P5 | The harness ran before the batched consumer (D622) shipped and has no recorder, no WebSocket client, and no options feed. | mechanism | `tasks/queue-overflow-diagnosis-2026-10-04/harness2.py`, the `build` and `consumer` functions | 2026-10-06 |

Not measured, and it matters: which functions hold the other 40 or so points of NQ's 62%. P3 and
P1 come from different days and different loads, so the gap between them is an estimate.

## The measurement that is blocked

A sampling profile of the running NQ process for 60 s in a quiet hour and 60 s in cash hours,
grouped by function. It needs a sampler that attaches from outside the process, because the
process can't be restarted under a profiler without a deploy. Two questions come first, and the
refused command asked both:

1. Does the image hold a sampler (`py-spy`), and may a process in the container attach to
   another (`/proc/sys/kernel/yama/ptrace_scope`, the effective capabilities of pid 1)?
2. How many threads does the process have, and is the load on the main one?

If the image has no sampler, the routes are: install `py-spy` in the running container (it is
gone at the next recreate) and run it with `--nonblocking`, or add a profiler switch to the
product and ship it with a deploy. Each acts on the running system, so each is the operator's
choice.

## What a fix can change, from what is known

| Lever | Known cost today | What it changes for the trader | Needs the profile |
|---|---|---|---|
| Slow NQ's column sampler from 50 ms | 7 to 13 points in the harness | NQ's heatmap columns arrive less often | No, but OPEN 2 |
| Lower the work per quote or book update | Not known | Nothing, if done right | Yes |
| Move work off the loop thread | Not known | Nothing | Yes |
| Keep host CPU and memory free in cash hours | Not a code change | Nothing | No |
