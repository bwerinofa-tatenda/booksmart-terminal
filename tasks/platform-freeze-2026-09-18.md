# Platform freezes at the New York open, operator report 2026-09-18

## STATUS

- **STATUS:** reported; first evidence captured; diagnosis leg briefed and QUEUED behind the
  options plan-fix leg (one leg at a time, ruling 2026-09-07); nothing changed in production
- **LAST UPDATED:** 2026-09-18T20:10:55Z
- **DONE:** evidence capture `tasks/platform-freeze-2026-09-18-evidence-nyopen.log` (141 filtered
  lines, 13:15Z to 14:15Z, ES, NQ, GC and bridge containers), committed with this file.
- **NEXT:** dispatch leg F1 (diagnosis, read-only, Opus) with "BRIEF (leg F1)" below, as soon as
  leg 6 of `tasks/options-bugs-2026-09-18.md` hands back. Report path:
  `tasks/platform-freeze-2026-09-18-diagnosis.md`. Check: `ls` of that path. After it:
  adjudicate, then ONE planning leg for the fix. **The operator ruled that work stops after
  planning: no implementation leg is dispatched until the operator has read the plans.**
- **DECIDED:** this is its own task file, linked from the options file, because it has its own
  diagnosis and its own plan. Container logs are not rotated (`json-file`, no `max-size`), so the
  13:30Z evidence survives until a container is recreated: **do not recreate or deploy before
  the diagnosis leg has read what it needs.** A restart keeps the log; a recreate destroys it.
- **OPEN:** everything about cause. The evidence below is observation, not diagnosis.

## The report, operator's words 2026-09-18

```text
when NY opens(15:30pm my time) the platform freezes, nq and es especially(gc has a serious lag and intermittent freezing) - it seems like its being overwhelmed. I want the root cause found and a fix planned, I couldnt reliably trade with the platform today - this is a major problem becuase I rely on this platform for trading
```

15:30 operator time is 13:30Z, which is 09:30 ET, the cash open.

## First evidence, measured 2026-09-18 20:10Z to 20:20Z (observed, not explained)

All from `docker logs --since 2026-09-18T13:15:00Z --until 2026-09-18T14:15:00Z`, bucketed on the
log lines' own UTC stamps.

| Observation | Window 13:15Z to 14:15Z | Control 11:15Z to 12:15Z |
|---|---|---|
| WebSocket `connection open` lines, ES | 15 | 1 |
| same, NQ | 15 | 1 |
| same, GC | 15 | 2 |
| NQ `monitoring.alert_fired`, `feed.last_tick_age_seconds` CRITICAL | 4 (201 s at 13:36:11Z, 188 s at 13:48:33Z, 559 s at 13:58:48Z, 194 s at 14:08:51Z) | not counted |
| ES and GC `alert_fired` | 4 and 0 | not counted |
| bridge `rithmic.heartbeat_slow` | 6 (5.0 s at 13:45:33Z; 19.1 s, 15.3 s, 7.7 s, 8.1 s, 9.6 s from 14:07:47Z to 14:09:37Z) | not counted |

- The 15 reconnects carry the SAME second on all three products: 13:25:06, 13:27:18, 13:30:17,
  13:30:21, 13:30:24, 13:30:36, 13:30:52, 13:31:24, 13:32:02, 13:32:09, 13:33:50, 13:34:50,
  13:35:39, 13:36:52, 13:38:55. Three independent servers do not drop one client in the same
  second by coincidence, so whatever closes the sockets sits on the shared side: the browser,
  the network path, caddy, or the host.
- The NQ alert text says the link was up and the source silent, for up to 559 s, in the first
  forty minutes of the cash session.
- The Rithmic heartbeat round trip reached 19 s against a 60 s interval.
- The product containers logged no warning or error other than those alerts.

## Prior record that competes with any new theory (diagnose Phase 0 head start)

- Memory `feed-latency-is-a-path-loss-ceiling.md`: chronic feed lateness on US afternoons, peaks
  of 1,440 s to 2,791 s, while `last_tick_age` reads near zero.
- `tasks/feed-latency-2026-08-31.md`: about 73% of all feed messages are GC option quotes,
  roughly 2,400 strikes, through the one shared bridge.
- Memory `wedge-root-cause-is-a-bounded-buffer.md`: a wedge fixed and validated as D444.
- Memory `stored-trade-frontier-lags-in-rth.md` and `soak-bridge-gateway-outages-2026-07-23.md`.
- D563, the alerting plan, is pinned by operator ruling until the operator brings it back.

## BRIEF (leg F1, diagnosis, read-only)

The `diagnose` skill binds, all phases. Phase 0 first: grep `tasks/` and `docs/` for the
symptom's own identifiers (`heartbeat_slow`, `last_tick_age_seconds`, `connection open`,
`slow consumer`, `FEED STALE`), and read the five prior records listed above. A prior claim is
a competing hypothesis with a head start: rank it, do not adopt it and do not wave it off.

**The question.** At the New York cash open (13:30Z) the operator's dashboard freezes on ES and
NQ and lags with intermittent freezes on GC, badly enough that they could not trade on
2026-09-18. Find the root cause, or causes, by layer. There are at least four layers and the
first evidence implicates more than one, so do not stop at the first fault you find:

1. **Rithmic gateway to bridge.** Heartbeat round trips of 5 s to 19 s; NQ silent for up to
   559 s with the link up. Is the gateway path starved, is the bridge's read loop backed up, or
   is the bridge itself CPU or memory bound at the open? What is the message rate by subject
   at 13:30Z against 11:30Z, and what share is GC option quotes?
2. **Bridge to NATS to the three Python consumers.** Slow-consumer events, pending bytes,
   event-loop lag, persistence backlog. Does each product's loop keep up at the open?
3. **Python WebSocket server to the browser, through caddy.** Why do all three sockets close in
   the same second, fifteen times in fourteen minutes? Find the close codes and who closed:
   ping timeout, a send-queue limit, caddy, or the client. Read the server's ping and queue
   settings and the caddy log for the window. How large and how frequent are the frames the
   server sends at the open, per product?
4. **The frontend.** If the browser's main thread stalls, it misses pongs and every socket
   drops at once, which matches the identical stamps. What does the client do per message
   (parse, store update, render), is there any batching or back-pressure, and what does a
   reconnect cost (replay, `get_history` refetch)? Could a reconnect storm sustain itself?
5. **The host.** One Windows machine runs the whole stack, and possibly the browser. Look for
   any record of CPU, memory or disk pressure at 13:30Z: `system_metrics` (a dotted key is TWO
   columns, `component` and `metric_name`), `process.heap_census` lines, the autoheal run
   records, Docker and WSL memory limits.

**Controls, mandatory.** The same 13:15Z to 14:15Z window on 2026-09-16 and 2026-09-17 (is this
every open, or today), and a quiet hour on each day. For every absence you report, state what
the healthy case returns for that same query. For every incident claim, the refuting query and
its result.

**Hard rules.** Read-only: no restart, no recreate, no deploy, no config edit, no source edit.
Logs are unrotated and a recreate destroys them. D484 toolset preflight first; take measurements
from PowerShell or Python `subprocess.run(capture_output=True, encoding="utf-8",
errors="replace")`, never through a Bash pipeline. `docker logs`: start small, confirm the newest
stamp, bucket on the line's own UTC stamp, redirect with `cmd /c "... > file 2>&1"`. Container
execs from PowerShell. The database is `booksmart`; ask `information_schema` for a table's
schema. NATS is not reachable from the host; probe from inside the compose network. Never open
`.env.prod` or `.env.staging`; never a bare `docker compose config`; redact any environment
dump. `PYTHONPATH=src`. Write nothing in the tree except the report.

**Deliverable**, written early and updated as you go, at
`tasks/platform-freeze-2026-09-18-diagnosis.md`: a STATUS line; a verdict per layer with the
command and its output; three to five ranked, falsifiable hypotheses with the control that
separates them; each root cause labelled measured, mechanism or observed; what cannot be
measured after the fact, with the exact instrument to have running for the next open
(Monday 2026-09-21, 13:30Z); and candidate fixes with their tradeoffs and what each takes
effect on. Candidate fixes only, not a plan. Return a one-screen summary.
