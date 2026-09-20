# Platform freezes at the New York open, operator report 2026-09-18

## STATUS

- **LEG F7 DONE (2026-09-20), report `tasks/gold-roll-date-research-2026-09-20.md` committed raw
  with this edit. NO PLAN CHANGE.** Finding: a first page about 2026-11-20 is inside the
  supported window. Exchange first notice 2026-11-30 and last trade 2026-12-29 are **computed**
  from the contract rule and match a secondary roll calendar; cmegroup.com timed out on every
  fetch, so neither was read from CME. Broker guidance puts "be out" about 2026-11-25. The
  repo's own analog, read by this session at `tasks/resume-state-2026-08-03.md:60-62`: at the
  August-to-December roll the `GCQ6` tape was decay tape from Jul 29, two business days before
  its Jul 31 first notice, and the clean slice ended Jul 28. By analogy `GCZ6` decays from about
  2026-11-24 or 11-25 (Thanksgiving is 11-26), so the move belongs between the page and
  2026-11-24, after checking `GCG7` volume against `GCZ6` on the day. DECIDED: B6's five-day
  threshold stays. For the DF7 durable-roll row (trigger 2026-11-13): the leg found no recorded
  reason why `GCContractCalendar.calculate_first_notice` (`core/contract_calendar.py:589-617`)
  uses two months prior where the exchange uses one, so the plan's "early by intent" (W5) is a
  characterisation, not a recorded decision; an armed GC roll gate on that formula would roll
  about five weeks before the tape moves. GC is excluded from phase C, so nothing ships on it.
- **SUPERSEDED: OPERATOR ANSWERS (2026-09-20T16:11:30Z), and one leg running.** (1) In a freeze only the
  data stops, the price chart stops updating, and the tab stays responsive. (2) The browser is on
  the same Windows host as Docker. Both feed phase D: a live tab with dead data points at the
  feed path rather than the renderer, and the dashboard competes with the containers for the
  host's CPU and memory at the open. Verbatim in `tasks/operator-rulings.md`, last entry.
  (3) The operator asked which "expiry page" I meant (phase B's CRITICAL Telegram alert, B6,
  `days_to_expiry < 5`, first firing about 2026-11-20 for the pinned `GCZ6`) and authorised a
  Sonnet research leg. **Leg F7 (research, `general-purpose` on Sonnet, read-only) DISPATCHED**
  against `ebb9a079`; report path `tasks/gold-roll-date-research-2026-09-20.md`; scope: CME's
  December 2026 gold dates, when volume and open interest historically cross from December to
  February gold, what this repo recorded at the August-to-December roll in July, and whether a
  page on 2026-11-20 leaves enough time; check with `ls` of the report path. Phase A still has
  no go-ahead and the Sunday open is 22:00Z today.
- **STATUS (2026-09-19T06:40:29Z): PLAN COMPLETE, AWAITING THE OPERATOR'S READ.** Leg F6
  returned with all nine round-2 rulings landed (plan 4,314 lines, `## Review round 2,
  disposition` at its foot). Closed by command by this session, no third review (D564):
  instrument `rows=43`, `not_resolved=0`, rc 0; ruff clean; `git worktree list` 12;
  `**FROZEN:** YYYY-MM-DD` undated at plan line 130; J5's fix read in place (A3's final check
  reads write timing with `GCZ6` as the concurrent control, healthy output `GCZ6 | 119 | 118 |
  2026-09-18 20:59:00+00` pasted, the closed-market case stated); "Read this first" read whole
  and true, naming both `Dnnn` rows. **NEXT: nothing in this file until the operator has read
  the plan.** Then, in order: Gate 0 (the Cline CRLF probe), the operator dates `FROZEN`, GLM
  legs per phase, this session's full gates (including the whole `tests/test_monitoring.py`,
  which J1 moved off the implementer), per-phase review, the two `Dnnn` rows at apply time,
  ledger and lessons entries, deploy. **Phase A alone can be live for Monday 13:30Z and needs
  the operator's go-ahead before Sunday 2026-09-20 22:00Z.** Work continues in
  `tasks/options-bugs-2026-09-18.md` (package B plan).
  DECIDED: no new lessons row for leg F6's Bash stdout loss after a passing probe; it is the
  third mode `AGENTS.md` already records, and that entry already says no probe answer holds for
  the life of a session. The leg re-ran every Bash-sourced count in PowerShell.
- **SUPERSEDED STATUS (2026-09-19T06:12:11Z):** leg F5 (review round 2, the last) RETURNED **FIX-FIRST**: 1
  blocker (J5: phase A's final check reads the `source = 'live'` label, which a nightly heal
  rewrites, so a healthy recreate reads as a failed one), 5 majors, 3 minors; 19 of 21
  disposition rows hold; report `tasks/platform-freeze-fix-plan-review-r2-2026-09-18.md` (641
  lines) committed raw with this edit; adjudicated at the foot of this file, all nine accepted,
  ruling DF11. **Leg F6 (final plan fix, `opus-planner`) DISPATCHED**, reading the commit that
  carries this edit; edits the plan only; scope "BRIEF (leg F6)"; check with
  `git diff --stat HEAD -- tasks/platform-freeze-fix-plan-2026-09-18.md`. Review rounds are
  spent: after F6 this session closes the plan by command (instrument, ruff, FROZEN placeholder,
  a read of each J fix), then package B of `tasks/options-bugs-2026-09-18.md`.
- **SUPERSEDED STATUS (2026-09-19T05:34:09Z):** leg F4b RETURNED, plan `STATUS: complete`: 3,911 lines, 14
  deliverables, 21 steps (Gate 0, A1-A3, B1-B6, C1-C3, D1-D8), all 17 findings and DF6 to DF10
  landed with a disposition table, open question 4 written as W19 (eight non-test ESU6/NQU6
  mentions, all comment or mock; phase A constructs every consumer fresh). Verified by this
  session: instrument `rows=42`, `not_resolved=0`, rc 0; ruff clean; `git worktree list` back to
  12; `**FROZEN:** YYYY-MM-DD` undated at plan line 72. The leg found two defects round 1 missed
  (a 64.2 s vitest command against the 30 s kill, now file-scoped; a phase C preamble still
  promising GC the deleted arm) and re-measured that ES and NQ are STILL dark on ESU6/NQU6 with
  `ROLL_GATE_ENABLED=false` and no pin. **Leg F5 (plan review round 2, THE LAST, `opus-reviewer`,
  single leg) DISPATCHED**, reading the commit that carries this edit; scope: a delta review of
  the round-1 fixes plus all new text (phase C, W19, the disposition table, Gate 0, B5, B6);
  report path `tasks/platform-freeze-fix-plan-review-r2-2026-09-18.md`; check with `ls` of that
  path. After it: adjudicate, one final fix leg if needed, this session's close check, then
  package B of `tasks/options-bugs-2026-09-18.md`. No implementation before the operator reads.
- **SUPERSEDED STATUS (2026-09-19T04:49:45Z):** **leg F4 DIED with the host session**, last write
  2026-09-18T23:20:25Z, no hand-back. It left a resumable plan: its STATUS block at the top of
  `tasks/platform-freeze-fix-plan-2026-09-18.md` lists what landed (CONTRACT, Read this first,
  Premises, DP13 to DP16, Gate 0, steps A3, B4, B5, B6, the fixed instrument) and what did not
  (the phase C rewrite for DF6, phase D's H15 and H17, the Risks recount, the Anchor check
  re-run, the disposition table, open question 4's write-up). Its partial work is committed
  with this edit so it survives. **Leg F4b (fresh `opus-planner`, not a resume) DISPATCHED**,
  reading the commit that carries this edit, same two files, same brief, starting from that
  STATUS block's OPEN line. A scratch worktree `wt-f4b5` (detached at `6a137f5e`) is left in
  this session's scratchpad for it; `git worktree list` holds 13 entries now and must return
  to 12. Check: `git diff --stat HEAD -- tasks/platform-freeze-fix-plan-2026-09-18.md`.
- **SUPERSEDED STATUS (2026-09-18T22:42:45Z):** leg F3 (review round 1) RETURNED **FIX-FIRST**: 2 blockers,
  13 majors, 2 minors, 11 refuted; report
  `tasks/platform-freeze-fix-plan-review-2026-09-18.md` (945 lines) committed raw with this
  edit; adjudicated at the foot of this file, all 17 accepted, with rulings DF6 to DF10.
  **Leg F4 (plan fix, `opus-planner`) DISPATCHED**, reading the commit that carries this edit;
  it edits `tasks/platform-freeze-fix-plan-2026-09-18.md` and
  `tasks/platform-freeze-find-count.py` only; check with
  `git diff --stat -- tasks/platform-freeze-fix-plan-2026-09-18.md`; scope "BRIEF (leg F4)".
  After it: review round 2 (the last), a final fix leg if needed, then package B.
- **SUPERSEDED STATUS (2026-09-18T21:57:52Z):** leg F2 RETURNED: plan
  `tasks/platform-freeze-fix-plan-2026-09-18.md` (3,123 lines, 22 steps, phases A to D) and its
  anchor instrument `tasks/platform-freeze-find-count.py` (`rows=43`, `not_resolved=0`, run by
  this session; ruff clean), committed raw with this edit. **Leg F3 (plan review round 1,
  `opus-reviewer`, single leg) DISPATCHED**, reading the commit that carries this edit; report
  path `tasks/platform-freeze-fix-plan-review-2026-09-18.md`; check with `ls` of that path;
  scope: the whole plan, with four named targets (the 2026-10-23 GC pin date, DP9's GC
  exclusion, the refutation of F1's live-bars premise, phase A's "nothing is contaminated").
  After it: adjudicate, ONE fix leg if needed, then package B.
- **SUPERSEDED STATUS:** leg F1 returned and is adjudicated below; **leg F2 (fix plan,
  `opus-planner`) DISPATCHED**, reading the commit that carries this edit. **ES and NQ are STILL DARK** and stay
  dark until the pin in the adjudication is applied; nothing changed in production. The market is
  closed until Sunday 2026-09-20 22:00Z.
- **LAST UPDATED:** 2026-09-18T21:03:20Z
- **DONE:** evidence capture `tasks/platform-freeze-2026-09-18-evidence-nyopen.log` (`c524b15b`);
  leg F1 report `tasks/platform-freeze-2026-09-18-diagnosis.md`, committed raw with this edit;
  full container logs archived OUTSIDE the repo at `D:\booksmart-data\log-archive\2026-09-18\`
  (GC 14.6 MB, ES 18 MB, NQ 12.6 MB, bridge 9.8 MB, caddy; 09-14T16:35Z to 09-18T21:02Z), so a
  recreate no longer destroys the evidence.
- **NEXT (leg F2):** plan path `tasks/platform-freeze-fix-plan-2026-09-18.md`; check with
  `ls tasks/platform-freeze-fix-plan-2026-09-18.md`; scope is "BRIEF (leg F2)" below. After it:
  one review round (`opus-reviewer`), fold, then the package B legs of
  `tasks/options-bugs-2026-09-18.md`, then hand every plan to the operator and STOP.
  **No implementation leg and no FROZEN date before the operator's read.**
- **SUPERSEDED NEXT:** dispatch leg F1 (diagnosis, read-only, Opus) with "BRIEF (leg F1)" below, as soon as
  leg 6 of `tasks/options-bugs-2026-09-18.md` hands back. Report path:
  `tasks/platform-freeze-2026-09-18-diagnosis.md`. Check: `ls` of that path. After it:
  adjudicate, then ONE planning leg for the fix. **The operator ruled that work stops after
  planning: no implementation leg is dispatched until the operator has read the plans.**
- **DECIDED:** this is its own task file, linked from the options file, because it has its own
  diagnosis and its own plan. Container logs are not rotated (`json-file`, no `max-size`), so the
  13:30Z evidence survives until a container is recreated: **do not recreate or deploy before
  the diagnosis leg has read what it needs.** A restart keeps the log; a recreate destroys it.
- **OPEN:** the cause of GC's lag and intermittent freezing. It is the chronic WebSocket
  reconnect and replay churn, whose closer is unmeasured and unmeasurable after the fact (no
  close line on the server, caddy access log off, no client telemetry). Two questions asked of
  the operator and unanswered: does the whole tab stop responding or only the data, and is the
  browser on the Docker host. The ES and NQ cause is closed: see the adjudication.
  ⚠️ The "First evidence" table below is kept as written and is WRONG as a signal: leg F1's
  controls show the heartbeat slowness and the reconnect count are both background (09-16 had
  48 reconnects against today's 57, and today's open had 1 `heartbeat_slow` against 21 to 24 on
  the control days).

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

## Adjudication of leg F1 (2026-09-18T21:03Z)

Report: `tasks/platform-freeze-2026-09-18-diagnosis.md` (336 lines, F1 to F16), committed raw.

| # | Finding | Verdict | Basis |
|---|---|---|---|
| R1 | ES and NQ went dark at 13:30:00Z because ESU6 and NQU6 ceased trading (third Friday, 09:30 ET) and nothing could roll them: roll gate disarmed, no override, `_on_feed_front_month_change` observability-only since D9 | **ACCEPTED, re-measured by this session** | `docker inspect` env: GC `RITHMIC_CONTRACT_OVERRIDE=GCZ6:COMEX` and `ROLL_GATE_ENABLED=true`; ES and NQ `ROLL_GATE_ENABLED=false`, no override. `public.trades` from 13:30Z: ESU6 1 row (14:18:56Z), NQU6 1 row (14:19:16Z); on 09-17 the same 50 minutes hold 50 of 50 for all three instruments |
| R2 | The bridge published ESZ6 and NQZ6 at 10:39:28Z and the products logged `push_disagrees_with_confirmed` at `info` and did nothing | accepted on the leg's pasted lines | not re-run |
| R3 | `days_until_roll=84` is computed for the calendar's front month, never for the served contract | accepted, mechanism | `core/active_instrument.py` `_build_info`; the planner re-anchors it |
| R4 | Refuted by control: backend overwhelmed (GC timer gaps max 61 s, same as controls); reconnect storm as today's cause (09-16 had 48 against 57); bridge heartbeat (1 slow against 21 to 24) | accepted | the leg's controls; not re-run |
| R5 | GC's lag and intermittent freezing is the chronic reconnect and replay churn; who closes the sockets is unmeasurable after the fact | accepted as OPEN, not as a cause | no close line on the server; caddy access log off by design |
| R6 | Host at 13:30Z: never sampled | OPEN | needs the Monday sampler |

**What the operator experienced, reconciled.** ES and NQ were not slow, they were dead, and still
are. GC's backend was healthy; its symptom is the churn in R5, which predates today.

### Decisions taken (coding decisions, mine)

- **DF1. Restore ES and NQ with the override pin GC already runs on**: `RITHMIC_CONTRACT_OVERRIDE`
  `ESZ6:CME` and `NQZ6:CME` in the two compose service blocks, applied by a targeted recreate of
  those two services only, never by `deploy.ps1` (which would also ship every unreleased commit).
  This is a **recorded stopgap**, so it gets a `Dnnn` row at apply time with an owner and a
  removal trigger: removed when DF3 ships, and re-cut or removed no later than 2026-12-11
  whatever else happens. **Finished but unapplied**: it waits for the operator's read like every
  other step. Takes effect on a container recreate. The market reopens Sunday 2026-09-20 22:00Z.
- **DF2. Make expiry loud, on all three products.** Served-contract days-to-expiry in the boot
  line and as a metric, a CRITICAL alert under a threshold, and `push_disagrees_with_confirmed`
  promoted to an alert. GC is in scope on purpose: it is hand-pinned to GCZ6 and gold's liquidity
  leaves December in late November, which is the same outage with a later date. D563 (the
  alerting plan) stays pinned; these two alerts belong to this contract.
- **DF3. A durable roll for every product, planned now.** The design is open until the planner
  has MEASURED whether the volume-crossover gate can ever see a back month while the platform
  subscribes to one contract at a time (leg F1's deadlock premise, labelled unverified there).
  Options to weigh, with a recommendation: a calendar-rule roll for the index products, a
  dual subscription through the roll window feeding the existing gate, or pin plus alert only.
  The last one is a stopgap by this repo's own design rule and needs a reason that survives
  the Premises table.
- **DF4. GC churn: instrument first, no speculative fix.** Server-side close code and reason,
  client-side close code plus a `longtask` observer, and the host sampler. A replay bound ships
  only if the planner measures replay as an amplifier.
- **DF5. Phases ship independently**, in this order: A restore (no code), B loud (DF2),
  C durable roll (DF3), D churn instrument (DF4). A must not wait for B to D.

## BRIEF (leg F2, fix plan, `opus-planner`)

Read this file whole, then `tasks/platform-freeze-2026-09-18-diagnosis.md` whole. The
adjudication above is binding: DF1 to DF5 are decided, and you plan them. Where a decision says
the design is open (DF3) you measure first, then give options with a recommendation.

**Write the plan to `tasks/platform-freeze-fix-plan-2026-09-18.md`.** Shape, all binding:
`## CONTRACT` first (numbered deliverables, the checks that decide done, anti-goals) carrying the
literal placeholder `**FROZEN:** YYYY-MM-DD`, which you do NOT date; a STATUS block; a
`## Premises` table, one claim per row with its label (measured, mechanism, observed), the
command or `file:line`, and the date run, reasons for NOT doing work included; then the steps.
The implementer is GLM 5.3 Flash through Cline: every step carries the exact text to find and
its replacement (each anchor verified to match exactly once at HEAD; reuse the approach of
`tasks/options-fixes-a-find-count.py`), the red test and the assertion that must fail, committed
before the green, the mutant applied at the seam the user observes, a file-scoped verification
command that runs in **under 30 s**, and the anti-goals. Full suites, `npx tsc -b`, builds and
every production action belong to the dispatching session and are written as such.

**Phase A premises you must settle by measurement, not by reading:**

1. What a contract switch through the override does to seeded state: the persisted `confirmed`
   row, the history reseed, the volume profile, key levels, and `minute_bars`, where ESU6 and
   ESZ6 differ by the basis (tens of points on ES, hundreds on NQ). Read the memory records
   `contract-roll-contaminates-history-pools.md` and `gc-roll-premature-flag-fix-2026-07-23.md`
   under `~/.claude/projects/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/memory/`
   for how GC's repoint to GCZ6 went. If the switch leaves contaminated state, the plan says
   how it is cleared and what the operator sees until it is.
2. The exact recreate command, using the same compose files the running stack names in
   `com.docker.compose.project.config_files`, scoped to `booksmart-es` and `booksmart-nq`.
3. The ordering checks before that recreate: `.env.prod` last write against each of the two
   containers' `Created` (names only, never values); `config/` and `skills/` payload mtimes
   against the running image, since a recreate is a process start; image unchanged.
4. The verification after it, and when it can first be seen: the bridge subscribes ESZ6 and
   NQZ6, and `public.trades` gains rows for them from Sunday 2026-09-20 22:00Z.
5. The options arms of ES and NQ are CBOE and should not care; confirm. Find every other
   consumer keyed on the September symbols (the NQ options command carried `NQU6`).

**Phase D includes an operator runbook for Monday 2026-09-21 13:30Z** (DevTools WS tab,
Performance recording, the host sampler), because nothing in phase D can be live by then unless
the operator approves implementation over the weekend. Say which steps could be.

**Hard rules.** Read-only outside the plan file: no restart, recreate, deploy, config or source
edit. D484 three-part tool preflight first; measure from PowerShell or Python
`subprocess.run(capture_output=True, encoding="utf-8", errors="replace")`, never a Bash
pipeline. Never open `.env.prod` or `.env.staging`, never a bare `docker compose config`, redact
any environment dump to the keys you need. Container execs from PowerShell. `PYTHONPATH=src`.
Database `booksmart`; ask `information_schema` for a table's schema. Do not allocate a `Dnnn`;
write `Dnnn (allocated at apply time)`. Update the plan's STATUS block as you go so a dead leg
leaves a resumable file. Return a one-screen summary: phases, step count, the DF3
recommendation with its measurement, and anything you could not settle.

## Adjudication of leg F3, plan review round 1 (2026-09-18T22:42Z)

Report: `tasks/platform-freeze-fix-plan-review-2026-09-18.md`, committed raw. Verdict FIX-FIRST,
single leg. **All 17 findings are accepted.** The rulings below settle the ones that needed a
decision; every other finding is fixed the way the report proposes.

| Ruling | Settles | Decision (coding decisions, mine) |
|---|---|---|
| **DF6** | H3, H9, and C4 as a whole | **Step C4 is deleted from the plan, with its deliverable.** The review shows its branch is unreachable on every product (`_deadline_reached` dominates on ES and NQ; the override returns first on GC), so it is speculative code, and its degraded crossover ("the candidate printed at all") is the one path in the plan that could put a live product on a wrong contract. C3's tests are rewritten on index symbols (ESU6 to ESZ6); no test in this plan may assert a roll onto `GCV6`. The HISTORY_PLANT question stays in OPEN as a note, no longer a blocker: the calendar deadline fires a week before expiry, so the gate never needs an expired contract's bars. |
| **DF7** | H1 | **The repo GC calendar is roll-style and the plan says so in `## Premises`**, two rows as the report words them, plus a third: for GCZ6 the repo `expiry_date` is 2026-11-25, exchange first notice is 2026-11-30 and exchange last trade is 2026-12-29 (label each; the exchange dates are mechanism, from the COMEX specification, not measured). **B6 keeps `expiry_date` as its anchor on all three products**, and the plan states in words what that date means per product: on ES and NQ it is the day trading ceases; on GC it is five days before first notice, which is when a served December contract has to be gone. A page on 2026-11-20 for a GC still serving GCZ6 is therefore the alert working, not crying wolf; the review's alternative (`first_notice_date`, 2026-10-30) is a month early against liquidity and is rejected. Not measured and it matters: the date gold's volume actually crosses from December to February. Every `2026-10-23` in the plan is rewritten as "the repo calendar's roll window for GCZ6 opens 2026-10-23; exchange first notice is 2026-11-30", and **the operator is never told to remove GC's pin**: GC's pin is re-cut to the next liquid month when B6 pages, and removing it without a replacement lands GCG7 after 2026-10-30 (H5). A durable GC roll (a liquid-month list, measured crossover timing) is an anti-goal of this plan and becomes a `docs/work-inventory.md` row with a trigger date of 2026-11-13, written at apply time. |
| **DF8** | H13 | **The disagreement check runs ahead of the override return, as observability only**: it moves no contract and writes no state. A stale pin is exactly the case the alert exists for, and all three products are pinned through phases A and B. The gauge clears when the bridge and the served contract agree again (no latch). **Severity is WARNING, never CRITICAL**, because the bridge's front-month flag carries no liquidity gate (D9); the CRITICAL is B6's. |
| **DF9** | H7 and open question 1 | The plan cannot settle how Cline's edit tool treats CRLF without a dispatch, and the operator ruled no implementer dispatch before their read. So it becomes **a gate at the top of the plan's implementation section**: before the first real leg, the dispatching session runs one throwaway Cline edit on a CRLF scratch file outside the tree and reads the bytes back. The instrument additionally reports, per FIND block, whether the target file is CRLF, so the exposure is visible. The same gate applies to package A; recorded here, not edited into that plan. |
| **DF10** | open questions 2 and 3 | A deadline roll onto a contract that does not trade is caught by the existing `feed.last_tick_age_seconds` CRITICAL, which fired four times on NQ on 2026-09-18; the plan says so in one Premises row and adds nothing. **A contract check that throws must be visible**: `_collect_contract_metric` narrows its `except` and, on failure, fails loud on the monitoring topic. The planner picks the mechanism (a sentinel the `lt` rule catches, or a second gauge) and pins it with a red test. |

Accepted without a ruling: H2 (both `-f` files in the recreate command), H4 (the instrument
counts EARLIER fences only), H5, H6 (the `config/` and `skills/` ordering check in A3's Before
list), H8, H10 (`contract_state.py` learns the `calendar_deadline` source), H11 (no implementer
command over 30 s; the 37.2 s one becomes a grep), H12 (the alert is pinned by a test that fires
it through the monitoring seam, not by the shape of `_THRESHOLDS`), H14 (the eight test files
join the checks, split so each command stays under 30 s), H15, H16 (say it), H17 (no `&&`; one
command per line, PowerShell 5.1). Open question 4 (the ESU6 and NQU6 consumer enumeration) is
finished by leg F4, not carried.

**Phase A stands on its own after H2 and H6**, and the review measured today's H6 exposure as
nil. It still waits for the operator's read.

## BRIEF (leg F4, plan fix, `opus-planner`)

Read this file's two adjudication sections, then the review report whole, then fix the plan.
You edit exactly two files: `tasks/platform-freeze-fix-plan-2026-09-18.md` and
`tasks/platform-freeze-find-count.py` (docstring cap 15 lines, a block comment cap 3; the
pre-commit gate refuses more). Everything in leg F2's brief still binds, including the undated
`**FROZEN:** YYYY-MM-DD` literal and the read-only and secrets rules.

1. Apply DF6 to DF10 and all 17 findings. Renumber deliverables and steps after C4 goes, and
   keep the CONTRACT's checks in step with them; the CONTRACT is unfrozen, so edit it freely now.
2. Add a `## Review round 1, disposition` table: one row per finding H1 to H17 and per open
   question, with where in the plan it was fixed.
3. Re-prove what you change. Every new or altered red test is run in a scratch worktree under
   your scratch directory and its failure pasted; every altered FIND is re-counted; the fixed
   instrument must print `not_resolved=0` and you must show it now FAILS on a planted FIND that
   appears only in a later fence (H4's shape), then remove the plant.
4. Finish open question 4: enumerate every consumer keyed on ESU6 or NQU6 (grep `src/`,
   `config/`, `skills/`, `scripts/`, and the persisted tables) and say for each whether phase A
   moves it, with the command.
5. Keep the "Read this first" summary true to the plan after the edits, because the operator
   reads that first.

Return a one-screen summary: what changed per ruling, the new step and deliverable counts, the
instrument's output, and anything you could not do.

## Adjudication of leg F5, plan review round 2 (the last), 2026-09-19

Report: `tasks/platform-freeze-fix-plan-review-r2-2026-09-18.md` (641 lines), committed raw with
this section, reviewed at `86ccacb7`. Verdict FIX-FIRST: 1 blocker, 5 majors, 3 minors. 21
disposition rows walked, 19 hold. Eight claimed test outcomes reproduced, phase A's production
commands correct item by item except the final verification. **All nine findings accepted.**
Review rounds are spent (D564), so after the fix leg this session closes the plan by command and
no third review runs.

| id | sev | ruling |
|---|---|---|
| J5 | blocker | Accepted as written. Phase A's final check reads row TIMING (`created_at - timestamp < interval '3 minutes'`), never `source = 'live'`, and says beside it what a healthy product returns. This is the 2026-09-06 "absence is not a finding" rule, and the reviewer's control (GC healthy, last `live` row 37 days old) is the proof. Every other place the plan reads `source = 'live'` as a health signal (`:661`, `:165`, W13) is reworded the same way; W13's counts stay as a record and gain one line saying what they measure. |
| J1 | major | Accepted. B6's verify is split so no implementer-facing command exceeds 20 s measured, leaving headroom under the 30 s kill; the full `tests/test_monitoring.py` run moves to this session's gate list. Re-time every pytest line in B6, the phase B runbook and `:2891` and paste the timings. |
| J2 | major | Accepted. The Q3 disposition row is rewritten to say what the plan does: DF10 is obeyed in full (narrowed except, second gauge, CRITICAL rule, two red arms). |
| J3 | major | Accepted. B5's import becomes a FIND/REPLACE pair the instrument counts, and B5's red is re-proven to fail for the stated reason with the import in place. |
| J6 | major | Accepted. "Read this first" says two `Dnnn` rows at apply time: the DF1 stopgap pin with its 2026-12-11 removal date, and DF7's gold durable-roll row with its 2026-11-13 trigger. |
| J7 | major | Accepted, ruling **DF11**: deliverable 10 becomes "the WebSocket server logs every disconnect once, with close code, reason and connection duration, from the `finally` arm so a clean close is recorded too". `wasClean` stays with deliverable 11, which is where the browser can see it. "Frames sent" is dropped, not deferred: DF4's question is why the socket drops, and the replay size per reconnect is already in the logs (leg F1 measured a median of 1,386 frames from them). |
| J4, J8, J9 | minor | Accepted as written: `:751` names deliverable 12, `:117-118` says six files, C3 cites identifiers rather than pre-phase-A line numbers. |

Kept from the reviewer's "beyond the brief": the sequential applier result (`applied_bad=0`, all 42
blocks arrive CRLF) and the gate scanner result (`gate_problems=0`) go into the plan's Anchor
check as one paragraph each, citing the review report for the method. The instruments themselves
stayed in the reviewer's scratchpad and are not rebuilt.

## BRIEF (leg F6, final plan fix, `opus-planner`)

Apply the nine rulings above to `tasks/platform-freeze-fix-plan-2026-09-18.md`. Edit that file
and, only if a FIND is added or changed, nothing else except re-running
`tasks/platform-freeze-find-count.py`. Append a `## Review round 2, disposition` table, one row
per J-finding with the plan line that fixes it. Re-prove B5's red in a scratch worktree under
your scratchpad and remove the worktree (`git worktree list` holds 12 entries and must end at
12). Paste measured timings for every command J1 touches. Keep `**FROZEN:** YYYY-MM-DD` undated
and keep the top STATUS block current after each ruling you land. Finish with the instrument's
last two lines.
